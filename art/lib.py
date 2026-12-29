"""Modelling helpers for Ultra Kart's Blender scripts.

Shapes are described in game space: X right, Y up, -Z forward. Blender is Z-up, so
finished meshes are turned to face Blender's +Y. Sizes are metres.
"""
import bpy, bmesh, math, random, sys, os
from mathutils import Vector as V, Matrix, Euler, noise

C = Matrix(((1, 0, 0), (0, 0, -1), (0, 1, 0)))      # game -> Blender
Ci = C.transposed()
TAU = math.tau
HERE = os.path.dirname(os.path.abspath(__file__))


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def lin(h):
    f = lambda c: c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
    return tuple(f(((h >> s) & 255) / 255) for s in (16, 8, 0))


def mixc(a, b, t):
    return tuple(x + (y - x) * t for x, y in zip(a, b))


def smooth(a, b, x):
    t = max(0.0, min(1.0, (x - a) / (b - a)))
    return t * t * (3 - 2 * t)


def fbm(p, k=1.0, o=4):
    return noise.fractal(V(p) * k, 1.0, 2.0, o) * 0.5 + 0.5


def rot(x=0, y=0, z=0):
    return Euler((math.radians(x), math.radians(y), math.radians(z)), 'YXZ').to_matrix()


# ---- materials -------------------------------------------------------------
# PAINT and TRIM take their colour from the player's livery in game. In Blender
# they show stand-ins. The "Col" attribute multiplies every base colour.

def M(name, col=0xFFFFFF, rough=0.5, metal=0.0, glow=0.0):
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes.get('Principled BSDF') or next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
    c = (*lin(col), 1)
    b.inputs['Roughness'].default_value = rough
    b.inputs['Metallic'].default_value = metal
    a = nt.nodes.new('ShaderNodeVertexColor')
    a.layer_name = 'Col'
    mx = nt.nodes.new('ShaderNodeMix')
    mx.data_type, mx.blend_type = 'RGBA', 'MULTIPLY'
    ins = [i for i in mx.inputs if i.type == 'RGBA']
    mx.inputs[0].default_value = 1
    ins[0].default_value = c
    out = next(o for o in mx.outputs if o.type == 'RGBA')
    nt.links.new(a.outputs['Color'], ins[1])
    nt.links.new(out, b.inputs['Base Color'])
    m.diffuse_color = c
    if glow:
        nt.links.new(out, b.inputs['Emission Color'])
        b.inputs['Emission Strength'].default_value = glow
    return m


def paint(): return M('PAINT', 0xF2541B, 0.2)
def trim(): return M('TRIM', 0xFFE9C9, 0.25)
def dark(): return M('dark plastic', 0x1B1D24, 0.6)
def rubber(): return M('rubber', 0x15161A, 0.85)
def chrome(): return M('chrome', 0xD9DEE6, 0.18, 1.0)
def steel(): return M('steel', 0x9AA2AE, 0.35, 1.0)
def black(): return M('black gloss', 0x0B0B10, 0.12)
def white(): return M('white gloss', 0xFBFBFB, 0.25)


# ---- mesh creation ---------------------------------------------------------

def mk(vs, fs, m, smooth_=True, name='part'):
    me = bpy.data.meshes.new(name)
    me.from_pydata([C @ V(v) for v in vs], [], fs)
    me.materials.append(m)
    me.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT')
    me.attributes['Col'].data.foreach_set('color', [1.0] * (4 * len(vs)))
    if smooth_:
        me.shade_smooth()
    o = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(o)
    return o


def mod(o, kind, **kw):
    m = o.modifiers.new(kind, kind)
    for k, v in kw.items():
        setattr(m, k, v)
    return m


def bake(o):
    """Apply all modifiers."""
    dg = bpy.context.evaluated_depsgraph_get()
    dg.update()
    me = bpy.data.meshes.new_from_object(o.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg)
    o.modifiers.clear()
    old = o.data
    o.data = me
    bpy.data.meshes.remove(old)
    return o


def angle_shade(o, deg=35):
    o.data.shade_smooth()
    o.data.set_sharp_from_angle(angle=math.radians(deg))
    return o


def ell(c, r, m, r_=None, seg=20):
    """Ellipsoid. r_ is an optional rotation matrix."""
    r = (r, r, r) if isinstance(r, (int, float)) else r
    q, c = r_ or Matrix.Identity(3), V(c)
    rows = max(5, seg // 2)
    vs = [c + q @ V((0, -r[1], 0))]
    for i in range(1, rows):
        a = -math.pi / 2 + math.pi * i / rows
        for j in range(seg):
            b = TAU * j / seg
            vs.append(c + q @ V((math.cos(a) * math.cos(b) * r[0], math.sin(a) * r[1], math.cos(a) * math.sin(b) * r[2])))
    vs.append(c + q @ V((0, r[1], 0)))
    fs, at = [], lambda i, j: 1 + (i - 1) * seg + j % seg
    for j in range(seg):
        fs.append((0, at(1, j), at(1, j + 1)))
        fs.append((len(vs) - 1, at(rows - 1, j + 1), at(rows - 1, j)))
        for i in range(1, rows - 1):
            fs.append((at(i, j), at(i + 1, j), at(i + 1, j + 1), at(i, j + 1)))
    return mk(vs, fs, m)


def box(c, h, m, bev=0.02, r_=None, seg=2, taper=(1, 1)):
    """Bevelled box, h = half extents. taper scales the top (y+) in x and z."""
    q, c = r_ or Matrix.Identity(3), V(c)
    vs = []
    for y in (-1, 1):
        for x, z in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
            k = taper if y > 0 else (1, 1)
            vs.append(c + q @ V((x * h[0] * k[0], y * h[1], z * h[2] * k[1])))
    fs = [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)]
    o = mk(vs, fs, m)
    if bev:
        mod(o, 'BEVEL', width=min(bev, min(h) * 0.98), segments=seg, limit_method='NONE')
        bake(o)
    return angle_shade(o, 50)


def spline(pts, n):
    """Catmull-Rom through tuples of any length."""
    pts = [V(p) for p in pts]
    out = []
    for i in range(len(pts) - 1):
        a, b, c, d = pts[max(i - 1, 0)], pts[i], pts[i + 1], pts[min(i + 2, len(pts) - 1)]
        for k in range(n):
            t = k / n
            out.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return out + [pts[-1]]


def tube(pts, rad, m, sides=12, sub=4, cap=True, flat=1.0):
    """Round-ended swept tube. rad is one radius or one per point; flat squashes it."""
    rad = [rad] * len(pts) if isinstance(rad, (int, float)) else rad
    s = spline([(*p, r) for p, r in zip(pts, rad)], sub if len(pts) > 2 else 1)
    P, R = [V(p[:3]) for p in s], [max(p[3], 0.0015) for p in s]
    if cap:
        a, b = (P[0] - P[1]).normalized(), (P[-1] - P[-2]).normalized()
        k = [(0.92, 0.38), (0.62, 0.78), (0.2, 0.98)]
        P = [P[0] + a * R[0] * h for _, h in reversed(k)] + P + [P[-1] + b * R[-1] * h for _, h in k]
        R = [R[0] * q for q, _ in reversed(k)] + R + [R[-1] * q for q, _ in k]
    up, vs, n = V((0, 1, 0)), [], len(P)
    for i in range(n):
        t = (P[min(i + 1, n - 1)] - P[max(i - 1, 0)]).normalized()
        if abs(t.dot(up)) > 0.95:
            up = V((0, 0, 1)) if abs(t.z) < 0.9 else V((1, 0, 0))
        x = up.cross(t).normalized()
        y = t.cross(x)
        up = y
        vs += [P[i] + (x * math.cos(TAU * j / sides) + y * math.sin(TAU * j / sides) * flat) * R[i] for j in range(sides)]
    fs = [(i * sides + j, i * sides + (j + 1) % sides, (i + 1) * sides + (j + 1) % sides, (i + 1) * sides + j)
          for i in range(n - 1) for j in range(sides)]
    fs += [tuple(reversed(range(sides))), tuple((n - 1) * sides + j for j in range(sides))]
    return angle_shade(mk(vs, fs, m), 50)


def lathe(prof, m, axis='y', seg=32, c=(0, 0, 0), r_=None, closed=False, deg=35):
    """Spin a (radius, along) profile about an axis."""
    q, c = r_ or Matrix.Identity(3), V(c)
    vs, n = [], len(prof)
    for j in range(seg):
        a = TAU * j / seg
        for r, h in prof:
            r = max(r, 1e-4)
            p = V((r * math.cos(a), h, r * math.sin(a)))
            if axis == 'x':
                p = V((p.y, p.x, -p.z)) if False else V((h, r * math.cos(a), r * math.sin(a)))
            elif axis == 'z':
                p = V((r * math.cos(a), r * math.sin(a), h))
            vs.append(c + q @ p)
    fs = []
    for j in range(seg):
        for i in range(n if closed else n - 1):
            a, b = j * n + i, j * n + (i + 1) % n
            d, e = (j + 1) % seg * n + i, (j + 1) % seg * n + (i + 1) % n
            fs.append((a, d, e, b))
    o = mk(vs, fs, m)
    return angle_shade(fix(o), deg)


def fix(o):
    """Merge doubles and point faces outwards."""
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1.5e-4)
    bmesh.ops.dissolve_degenerate(bm, edges=bm.edges, dist=1e-5)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    # Hollow rings can come out backwards: a closed shape has to hold a positive volume
    if all(len(e.link_faces) == 2 for e in bm.edges) and bm.calc_volume(signed=True) < 0:
        bmesh.ops.reverse_faces(bm, faces=bm.faces)
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
    bm.to_mesh(o.data)
    bm.free()
    return o


def curvy(prof, n=5):
    """Round off a lathe profile."""
    return [(max(p[0], 0.001), p[1]) for p in spline([(r, h, 0) for r, h in prof], n)]


def behind(obs, front, back, low=-99.0, high=99.0):
    """Give a building a back: copies of the flat things on its front wall (at z = front), turned round
    onto the wall at z = back. Only things between the heights low and high count."""
    out = []
    for o in obs:
        z = [(Ci @ v.co) for v in o.data.vertices]
        z0, z1, y = min(p.z for p in z), max(p.z for p in z), sum(p.y for p in z) / len(z)
        if z1 - z0 < 0.36 and front - 0.32 < (z0 + z1) / 2 < front + 0.05 and low < y < high:
            n = copy(o)
            n.data.transform(Matrix.Diagonal((-1, -1, 1, 1)))
            n.data.transform(Matrix.Translation((0, -(front + back), 0)))
            out.append(n)
    return out


def land(obs, c, d):
    """Where a line towards c from far out along d first meets one of the objects, or None."""
    c, d, best = V(c), V(d).normalized(), None
    for o in obs:
        ok, p, *_ = o.ray_cast(C @ (c + d * 20), C @ -d)
        if ok and (best is None or (Ci @ p - c).dot(d) > (best - c).dot(d)):
            best = Ci @ p
    return best


def flame(c, w, h, cols, name='flame'):
    """Tongues of fire, one inside another, standing on c."""
    out = []
    for k, col in enumerate(cols):
        t = 1 - 0.27 * k
        prof = [(w * t * math.sin(math.pi * u ** 0.62) ** 0.9 * (1 - 0.35 * u) + 0.001, h * (t * u + 0.02 * k)) for u in [i / 12 for i in range(13)]]
        o = lathe(prof, M(f'{name}{k}', col, 0.4, 0, 4 + k), 'y', 18, V(c) + V((0, 0, -0.16 * w * k)), deg=80)
        out.append(deform(o, lambda p: p + V((0.16 * w * math.sin((p.y - c[1]) / h * 5 + k), 0, 0)) * smooth(0, 1, (p.y - c[1]) / h)))
    return out


def torus(c, R, r, m, r_=None, seg=28, sides=10, squash=1.0):
    """Ring lying in the XZ plane."""
    prof = [(R + r * math.cos(TAU * k / sides), r * squash * math.sin(TAU * k / sides)) for k in range(sides)]
    return lathe(prof, m, 'y', seg, c, r_, closed=True, deg=60)


def loft(secs, m, n=28, sub=5):
    """Car-body skin. Each section: (z, y centre, half width, half height, squareness 0..1[, x])."""
    s = spline([tuple(q) + (0,) * (6 - len(q)) for q in secs], sub)
    vs = []
    for z, y, w, h, e, x in s:
        k = 1 - 0.72 * max(0, min(1, e))
        for j in range(n):
            a = TAU * (j + 0.5) / n
            cx, sy = math.cos(a), math.sin(a)
            vs.append((x + math.copysign(abs(cx) ** k, cx) * w, y + math.copysign(abs(sy) ** k, sy) * h, z))
    R = len(s)
    fs = [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(R - 1) for j in range(n)]
    fs += [tuple(range(n)), tuple((R - 1) * n + j for j in range(n))]
    return angle_shade(fix(mk(vs, fs, m)), 40)


def plate(poly, th, m, r_=None, c=(0, 0, 0), bev=0.008, seg=2):
    """Extrude a 2D outline (x, y) by th along z, centred, then place it."""
    q, c, n = r_ or Matrix.Identity(3), V(c), len(poly)
    vs = [c + q @ V((x, y, s * th / 2)) for s in (-1, 1) for x, y in poly]
    fs = [tuple(range(n)), tuple(n + i for i in reversed(range(n)))]
    fs += [(i, n + i, n + (i + 1) % n, (i + 1) % n) for i in range(n)]
    o = fix(mk(vs, fs, m))
    if bev:
        mod(o, 'BEVEL', width=bev, segments=seg, limit_method='ANGLE', angle_limit=math.radians(40))
        bake(o)
    return angle_shade(o, 35)


def cut(a, b, deg=32, bev=0.0):
    """Subtract b from a. Cut faces keep b's material."""
    fix(b)
    mod(a, 'BOOLEAN', operation='DIFFERENCE', solver='EXACT', object=b, material_mode='TRANSFER')
    bake(a)
    bpy.data.objects.remove(b)
    if bev:
        mod(a, 'BEVEL', width=bev, segments=2, limit_method='ANGLE', angle_limit=math.radians(deg))
        bake(a)
    return angle_shade(a, deg)


def join(obs):
    obs = [o for o in obs if o]
    with bpy.context.temp_override(active_object=obs[0], object=obs[0], selected_objects=obs, selected_editable_objects=obs):
        bpy.ops.object.join()
    return obs[0]


def fuse(obs, m, vox=0.018, it=10, tris=None):
    """Melt overlapping shapes into one smooth skin."""
    o = join(obs)
    mod(o, 'REMESH', mode='VOXEL', voxel_size=vox, use_smooth_shade=True)
    mod(o, 'SMOOTH', factor=0.5, iterations=it)
    bake(o)
    if tris:
        n = sum(len(p.vertices) - 2 for p in o.data.polygons)
        if n > tris:
            mod(o, 'DECIMATE', ratio=tris / n)
            bake(o)
    o.data.materials.clear()
    o.data.materials.append(m)
    if 'Col' in o.data.attributes:
        o.data.attributes.remove(o.data.attributes['Col'])
    o.data.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT')
    o.data.attributes['Col'].data.foreach_set('color', [1.0] * (4 * len(o.data.vertices)))
    o.data.shade_smooth()
    return o


def tint(o, f):
    """f(game position, game normal, colour) -> rgb or rgba, per vertex."""
    me = o.data
    a = me.attributes['Col']
    if a.domain != 'POINT':
        with bpy.context.temp_override(object=o, active_object=o):
            bpy.ops.geometry.color_attribute_convert(domain='POINT', data_type='FLOAT_COLOR')
        a = me.attributes['Col']
    for v, d in zip(me.vertices, a.data):
        c = f(Ci @ v.co, Ci @ v.normal, tuple(d.color))
        d.color = (*c, d.color[3]) if len(c) == 3 else c
    return o


def region(p, c, r, soft=0.15):
    """1 inside an ellipsoid, fading to 0 over `soft` of its radius."""
    d = math.sqrt(sum(((a - b) / k) ** 2 for a, b, k in zip(p, c, r)))
    return smooth(1 + soft, 1 - soft, d)


def deform(o, f):
    for v in o.data.vertices:
        v.co = C @ V(f(Ci @ v.co))
    o.data.update()
    return o


def move(o, at=(0, 0, 0), r_=None, s=1.0):
    q = r_ or Matrix.Identity(3)
    s = (s, s, s) if isinstance(s, (int, float)) else s
    return deform(o, lambda p: q @ V((p.x * s[0], p.y * s[1], p.z * s[2])) + V(at))


def copy(o):
    n = o.copy()
    n.data = o.data.copy()
    bpy.context.scene.collection.objects.link(n)
    return n


def both(f):
    """Build something on each side: f(-1) and f(1)."""
    r = []
    for s in (-1, 1):
        a = f(s)
        r += a if isinstance(a, list) else [a]
    return r


def tidy(o):
    """Clear up after cuts: slivers with no area, and faces lying exactly on top of one another."""
    bm = bmesh.new(); bm.from_mesh(o.data)
    size = max(o.dimensions) or 1
    bad = [e for f in bm.faces if f.calc_area() < 1e-9 * size * size for e in f.edges]
    if bad:
        bmesh.ops.dissolve_degenerate(bm, dist=2e-5 * size, edges=list(set(bad)))
    twins = []
    for fine in (1e4, 2e4):
        seen, same = {}, []
        for f in bm.faces:
            c = f.calc_center_median() / size * fine
            key = (round(c.x), round(c.y), round(c.z), round(f.calc_area() / size ** 2 * 1e6))
            if key in seen and f.normal.dot(seen[key][0]) > 0.9 and f.material_index != seen[key][1]:
                same.append(f)
            else:
                seen[key] = f.normal.copy(), f.material_index
        if same:
            bmesh.ops.delete(bm, geom=same, context='FACES')
        twins += same
    if bad or twins:
        bm.to_mesh(o.data)
    bm.free()


def group(name, obs, pivot=(0, 0, 0), at=None):
    """Finish a model: one object called `name` with its origin at `pivot`."""
    o = join([x for x in obs if x])
    o.name = o.data.name = name
    # Parts joined in without the colour attribute read as nothing at all
    a = o.data.attributes.get('Col')
    for d in a.data if a else ():
        if d.color[3] < 0.02:
            d.color = (1, 1, 1, 1)
    tidy(o)
    bm = bmesh.new(); bm.from_mesh(o.data)
    if lone := [v for v in bm.verts if not v.link_faces]:
        bmesh.ops.delete(bm, geom=lone, context='VERTS')
        bm.to_mesh(o.data)
    bm.free()
    piv = C @ V(pivot)
    o.data.transform(Matrix.Translation(-piv))
    o.location = piv if at is None else C @ V(at)
    o['uk'] = 1
    return o


def save(name):
    os.makedirs(f'{HERE}/blend', exist_ok=True)
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=f'{HERE}/blend/{name}.blend', compress=True)


# ---- preview renders -------------------------------------------------------

def studio(res, eye, look, lens=60, samples=48, transparent=False, sky=1.0, exposure=0.0):
    sc = bpy.context.scene
    sc.render.engine = 'CYCLES'
    sc.cycles.device = 'CPU'
    sc.cycles.samples = samples
    sc.cycles.use_denoising = True
    sc.render.resolution_x, sc.render.resolution_y = res
    sc.render.film_transparent = transparent
    sc.view_settings.view_transform = 'Standard'
    sc.view_settings.exposure = exposure
    w = sc.world or bpy.data.worlds.new('w')
    sc.world = w
    w.use_nodes = True
    bg = next(n for n in w.node_tree.nodes if n.type == 'BACKGROUND')
    bg.inputs[0].default_value = (0.62, 0.78, 1, 1)
    bg.inputs[1].default_value = 0.75 * sky
    for n, d, e, c in (('key', (-0.5, -0.7, 0.55), 3.4, (1, 0.94, 0.85)), ('rim', (0.7, -0.25, -0.8), 2.4, (0.8, 0.9, 1))):
        l = bpy.data.lights.new(n, 'SUN')
        l.energy, l.color, l.angle = e, c, 0.2
        o = bpy.data.objects.new(n, l)
        o.rotation_euler = (C @ V(d)).to_track_quat('-Z', 'Y').to_euler()
        sc.collection.objects.link(o)
    cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam'))
    cam.data.lens = lens
    sc.collection.objects.link(cam)
    sc.camera = cam
    aim(eye, look)


def aim(eye, look):
    cam = bpy.context.scene.camera
    cam.location = C @ V(eye)
    cam.rotation_euler = (C @ (V(look) - V(eye))).to_track_quat('-Z', 'Y').to_euler()


def shoot(path):
    bpy.context.scene.render.filepath = path
    bpy.ops.render.render(write_still=True)
