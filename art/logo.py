"""The logo and the app icon. Usage: blender -b -P logo.py -- logo|icon OUT.png WIDTH [SAMPLES]

Works in Blender's own axes: X right, Z up, and the letters face -Y.
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *

FONT = f'{HERE}/../src/fonts/LilitaOne-Regular.ttf'
NAVY, WHITE = 0x12163A, 0xFFFFFF


def flat(name, c):
    """One even colour that ignores the lights, for outlines."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    e, o = nt.nodes.new('ShaderNodeEmission'), nt.nodes.new('ShaderNodeOutputMaterial')
    e.inputs[0].default_value = (*lin(c), 1)
    nt.links.new(e.outputs[0], o.inputs[0])
    return m


def face(name, stops, side, z0, z1):
    """Glossy paint that runs through `stops` from z0 up to z1 on the front, and is `side` on the edges."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    N, L = nt.nodes.new, nt.links.new
    b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
    g, p, n = N('ShaderNodeNewGeometry'), N('ShaderNodeSeparateXYZ'), N('ShaderNodeSeparateXYZ')
    L(g.outputs['Position'], p.inputs[0])
    L(g.outputs['Normal'], n.inputs[0])
    r, f, mx = N('ShaderNodeMapRange'), N('ShaderNodeMapRange'), N('ShaderNodeMix')
    ramp = N('ShaderNodeValToRGB')
    r.inputs[1].default_value, r.inputs[2].default_value = z0, z1
    L(p.outputs[2], r.inputs[0])
    L(r.outputs[0], ramp.inputs[0])
    el = ramp.color_ramp.elements
    while len(el) < len(stops):
        el.new(0.5)
    for e, (at, c) in zip(el, stops):
        e.position, e.color = at, (*lin(c), 1)
    f.inputs[1].default_value, f.inputs[2].default_value = -0.35, -0.75
    L(n.outputs[1], f.inputs[0])
    mx.data_type = 'RGBA'
    ins = [i for i in mx.inputs if i.type == 'RGBA']
    L(f.outputs[0], mx.inputs[0])
    ins[0].default_value = (*lin(side), 1)
    L(ramp.outputs[0], ins[1])
    out = next(o for o in mx.outputs if o.type == 'RGBA')
    L(out, b.inputs['Base Color'])
    L(out, b.inputs['Emission Color'])
    b.inputs['Emission Strength'].default_value = 0.45
    b.inputs['Roughness'].default_value = 0.22
    return m


def warp(o, f):
    for v in o.data.vertices:
        v.co = V(f(v.co))
    o.data.update()
    return o


def word(s, size, at, m, y=0.0, deep=0.1, bev=0.03, grow=0.0, gap=1.0):
    """Upright lettering starting at (x, z)=at. `grow` swells the outline.

    The font's own swelling folds over itself in narrow gaps, so this overlaps shifted copies instead,
    which only suits a flat colour."""
    cu = bpy.data.curves.new(s, 'FONT')
    cu.font = bpy.data.fonts.load(FONT, check_existing=True)
    cu.body, cu.size, cu.space_character = s, size, gap
    cu.extrude, cu.resolution_u = deep, 16
    cu.bevel_depth, cu.bevel_resolution = bev, 5
    o = bpy.data.objects.new(s, cu)
    bpy.context.scene.collection.objects.link(o)
    me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    bpy.data.objects.remove(o)
    o = bpy.data.objects.new(s, me)
    bpy.context.scene.collection.objects.link(o)
    o.data.materials.clear()
    o.data.materials.append(m)
    warp(o, lambda p: (p.x + at[0], y - p.z, p.y + at[1]))
    if not grow:
        return o
    obs = [o]
    for i in range(48):
        a = i / 48 * TAU
        obs.append(warp(copy(o), lambda p: (p.x + grow * math.cos(a), p.y, p.z + grow * math.sin(a))))
    return join(obs)


def slab(pts, m, y=0.0, deep=0.08, bev=0.025):
    """A flat shape with outline `pts` in (x, z), counter-clockwise."""
    n = len(pts)
    vs = [(x, y + s * deep, z) for s in (-1, 1) for x, z in pts]
    fs = [tuple(range(n)), tuple(n + i for i in reversed(range(n)))] + [(i, n + i, n + (i + 1) % n, (i + 1) % n) for i in range(n)]
    me = bpy.data.meshes.new('slab')
    me.from_pydata(vs, [], fs)
    me.materials.append(m)
    o = bpy.data.objects.new('slab', me)
    bpy.context.scene.collection.objects.link(o)
    fix(o)
    if bev:
        mod(o, 'BEVEL', width=bev, segments=4, limit_method='ANGLE', angle_limit=math.radians(40))
        bake(o)
    return angle_shade(o, 35)


def swell(pts, r):
    """Push a convex outline out by r, with mitred corners."""
    n, out = len(pts), []
    for i in range(n):
        a, b, c = (V((*pts[(i + k) % n], 0)) for k in (-1, 0, 1))
        u, w = (b - a).normalized(), (c - b).normalized()
        nu, nw = V((u.y, -u.x, 0)), V((w.y, -w.x, 0))
        h = (nu + nw).normalized()
        q = b + h * min(r / max(h.dot(nu), 0.2), 2.2 * r)
        out.append((q.x, q.y))
    return out


def streak(x0, x1, z, h):
    """A speed line: thick at the right end, a point at the left."""
    return [(x0, z + h * 0.35), (x1, z), (x1, z + h)]


def lights(sc, sky=0.9):
    w = bpy.data.worlds.new('w')
    sc.world = w
    w.use_nodes = True
    bg = next(n for n in w.node_tree.nodes if n.type == 'BACKGROUND')
    bg.inputs[0].default_value, bg.inputs[1].default_value = (0.8, 0.88, 1, 1), sky
    for d, e in (((0.4, 1, -0.9), 1.6), ((-0.5, 0.5, 0.6), 0.5)):
        l = bpy.data.lights.new('sun', 'SUN')
        l.energy, l.angle = e, 0.3
        o = bpy.data.objects.new('sun', l)
        o.rotation_euler = V(d).to_track_quat('-Z', 'Y').to_euler()
        sc.collection.objects.link(o)


def frame(res, centre, wide, turn, samples):
    """Look at the lettering from slightly below, so its underside shows."""
    sc = bpy.context.scene
    sc.render.engine = 'CYCLES'
    sc.cycles.samples, sc.cycles.use_denoising = samples, True
    sc.render.resolution_x, sc.render.resolution_y = res
    sc.render.film_transparent = True
    sc.view_settings.view_transform = 'Standard'
    cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam'))
    sc.collection.objects.link(cam)
    sc.camera = cam
    cam.data.type, cam.data.ortho_scale = 'ORTHO', wide
    d = V((turn, 1, 0.30)).normalized()
    cam.location = V((centre[0], 0, centre[1])) - d * 20
    cam.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    lights(sc)


def lean(o, k=0.22, taper=0.045, x0=0.0):
    """Slant everything forward, and make it bigger towards the right."""
    def f(p):
        s = 1 + taper * (p.x - x0)
        z = p.z * s
        return (p.x + k * z, p.y, z)
    return warp(o, f)


def backed(o_pts, grow, navy, rim):
    """Navy and white outlines behind a flat shape."""
    return [slab(swell(o_pts, grow), navy, 0.06, 0.05, 0), slab(swell(o_pts, grow + 0.08), rim, 0.16, 0.03, 0)]


def lettering(s, size, at, m, navy, rim, w, gap=1.0):
    return [
        word(s, size, at, m, y=-0.16, deep=0.13, bev=0.035, gap=gap),
        word(s, size, at, navy, y=0.06, deep=0.05, bev=0, grow=w, gap=gap),
        word(s, size, at, rim, y=0.16, deep=0.03, bev=0, grow=w + 0.08, gap=gap),
    ]


def chequers(x0, z0, sq, n, rows=2):
    """Chequered strip, and its outline."""
    a, b = flat('chequer a', 0x20254F), flat('chequer b', WHITE)
    obs = []
    for i in range(n):
        for j in range(rows):
            x, z = x0 + i * sq, z0 + j * sq
            obs.append(slab([(x, z), (x + sq, z), (x + sq, z + sq), (x, z + sq)], a if (i + j) % 2 else b, -0.01, 0.01, 0))
    return obs, [(x0, z0), (x0 + n * sq, z0), (x0 + n * sq, z0 + rows * sq), (x0, z0 + rows * sq)]


def logo():
    ice = face('ultra', [(0.0, 0x2E9BFF), (0.6, 0xC4E8FF), (1.0, 0xFFFFFF)], 0x1F55C4, 1.4, 2.35)
    hot = face('kart', [(0.0, 0xEE2A12), (0.5, 0xFF8A10), (1.0, 0xFFD21E)], 0x9A1717, -0.1, 1.5)
    navy, rim, w = flat('navy', NAVY), flat('rim', WHITE), 0.115
    obs = lettering('ULTRA', 1.47, (0.60, 1.40), ice, navy, rim, w, 1.03) + lettering('KART', 2.0, (0.55, 0.0), hot, navy, rim, w, 1.02)
    for x0, z, h in ((-0.9, 0.98, 0.26), (-1.55, 0.56, 0.28), (-0.75, 0.14, 0.26)):
        p = streak(x0, 0.5, z, h)
        obs += [slab(p, hot, -0.16, 0.10, 0.02)] + backed(p, w, navy, rim)
    strip, p = chequers(0.62, -0.42, 0.155, 24)
    obs += strip + backed(p, w * 0.7, navy, rim)
    # Close the gaps between the letters
    obs.append(slab([(0.6, -0.2), (4.1, -0.2), (4.1, 1.3), (3.8, 2.1), (0.75, 2.1), (0.6, 1.2)], navy, 0.08, 0.02, 0))
    for o in obs:
        lean(o)
    return (1.80, 1.0), 7.1, 0.56, 0.10


def icon():
    """A leaning U at speed, on a rounded tile."""
    tile = face('tile', [(0.0, 0x1B2A8C), (1.0, 0x18A5E8)], 0x101850, -1.0, 1.0)
    hot = face('kart', [(0.0, 0xEE2A12), (0.5, 0xFF8A10), (1.0, 0xFFD21E)], 0x9A1717, -0.62, 0.72)
    navy, rim, w = flat('navy', NAVY), flat('rim', WHITE), 0.085
    r, pts = 0.42, []
    for cx, cz, t0 in ((1 - r, r - 1, -90), (1 - r, 1 - r, 0), (r - 1, 1 - r, 90), (r - 1, r - 1, 180)):
        pts += [(cx + r * math.cos(math.radians(t0 + k * 7.5)), cz + r * math.sin(math.radians(t0 + k * 7.5))) for k in range(13)]
    obs = lettering('U', 1.75, (-0.33, -0.62), hot, navy, rim, w)
    for x0, z, h in ((-0.58, 0.14, 0.19), (-0.64, -0.15, 0.2), (-0.48, -0.44, 0.19)):
        p = streak(x0, -0.2, z, h)
        obs += [slab(p, hot, -0.16, 0.10, 0.015)] + backed(p, w * 0.8, navy, rim)
    obs.append(slab([(-0.1, -0.3), (0.3, -0.3), (0.3, 0.52), (-0.1, 0.52)], navy, 0.08, 0.02, 0))
    for o in obs:
        lean(o, 0.2, 0.0)
    # Seen from below it would look squat, so stretch it back to a square
    slab([(x, z * 1.044) for x, z in pts], tile, 0.4, 0.05, 0.03)
    return (0.0, -0.13), 2.06, 1.0, 0.0


reset()
kind, out, wide, *rest = sys.argv[sys.argv.index('--') + 1:]
centre, span, tall, turn = {'logo': logo, 'icon': icon}[kind]()
frame((int(wide), round(int(wide) * tall)), centre, span, turn, int(rest[0]) if rest else 128)
shoot(os.path.abspath(out))
