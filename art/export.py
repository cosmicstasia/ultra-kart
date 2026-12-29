"""blender -b art/blend/NAME.blend -P art/export.py -- OUT_DIR

Pack every tagged object into OUT_DIR/NAME.ukm, with ambient occlusion in the vertex
colours and a decimated `NAME.far` version of anything heavy.
"""
import bpy, sys, os, math, struct, zlib, random
import numpy as np
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree

out = sys.argv[sys.argv.index('--') + 1]
name = os.path.splitext(os.path.basename(bpy.data.filepath))[0]
random.seed(4)
DIRS = []
while len(DIRS) < 40:
    d = V((random.gauss(0, 1), random.gauss(0, 1), random.gauss(0, 1))).normalized()
    if all(d.dot(e) < 0.93 for e in DIRS):
        DIRS.append(d)


LIVE = ('karts ferris tux gopher konqi zero godette gnu wilber duke suzanne fennick cog zib lottie finley trixie').split()


def finish(m):
    """(rgb, roughness byte, code byte). Codes: 0-100 metal %, 110 paint, 120 trim, 130 wheel rims,
    135 skin, 140 fur, 145 cloth, 200 glow."""
    b = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
    r, me, g = (b.inputs[k].default_value for k in ('Roughness', 'Metallic', 'Emission Strength'))
    col = m.diffuse_color[:3]
    l = b.inputs['Base Color'].links
    if l and l[0].from_node.type == 'MIX':
        col = [i for i in l[0].from_node.inputs if i.type == 'RGBA'][0].default_value[:3]
    elif not l:
        col = b.inputs['Base Color'].default_value[:3]
    if m.name.startswith('PAINT'):
        return (1, 1, 1), int(r * 255), 110
    if m.name.startswith('TRIM'):
        return (1, 1, 1), int(r * 255), 120
    if m.name.startswith('RIM'):
        return (1, 1, 1), int(r * 255), 130
    for k, c in (('SKIN', 135), ('HAIR', 135), ('FUR', 140), ('CLOTH', 145)):
        if m.name.startswith(k):
            return col, int(r * 255), c
    if g > 0:
        return col, int(min(g / 12, 1) * 255), 200
    return col, int(r * 255), int(me * 100)


def srgb(x):
    x = np.clip(x, 0, 1)
    return np.where(x <= 0.0031308, x * 12.92, 1.055 * x ** (1 / 2.4) - 0.055)


def pack(o, nm, ao_reach, ratio=None):
    if ratio:
        d = o.modifiers.new('d', 'DECIMATE')
        d.ratio = ratio
    # Big faces win the shading, so flat walls stay flat and every bevelled edge reads as rounded
    w = o.modifiers.new('w', 'WEIGHTED_NORMAL')
    w.keep_sharp, w.weight = True, 60
    dg = bpy.context.evaluated_depsgraph_get()
    dg.update()
    me = bpy.data.meshes.new_from_object(o.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg)
    o.modifiers.remove(w)
    if ratio:
        o.modifiers.remove(o.modifiers['d'])
    me.calc_loop_triangles()
    nv, nl, nt = len(me.vertices), len(me.loops), len(me.loop_triangles)
    co = np.empty(nv * 3, np.float32); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3)
    lv = np.empty(nl, np.int32); me.loops.foreach_get('vertex_index', lv)
    ln = np.empty(nl * 3, np.float32); me.corner_normals.foreach_get('vector', ln); ln = ln.reshape(-1, 3)
    # Sculpted parts bring the normals of the smooth form they were cut from
    sn = me.attributes.get('Nrm')
    if sn:
        buf = np.empty(nv * 3, np.float32); sn.data.foreach_get('vector', buf); buf = buf.reshape(-1, 3)[lv]
        k = np.linalg.norm(buf, axis=1, keepdims=True)
        # Not where a crease has folded the far version over
        ok = (k[:, 0] > 0.5) & (np.sum(buf * ln, 1) > 0.25)
        ln[ok] = (buf / np.maximum(k, 1e-6))[ok]
    tl = np.empty(nt * 3, np.int32); me.loop_triangles.foreach_get('loops', tl)
    tm = np.empty(nt, np.int32); me.loop_triangles.foreach_get('material_index', tm)
    a = me.attributes.get('Col')
    col = np.ones((nl, 4), np.float32)
    if a:
        buf = np.empty(len(a.data) * 4, np.float32); a.data.foreach_get('color', buf); buf = buf.reshape(-1, 4)
        col = buf[lv] if a.domain == 'POINT' else buf
    # Parts joined in without the attribute read as all zero, which would mean black and blown about
    # by the wind. Karts never sway, and nothing sways more than half.
    al = col[:, 3:4].copy()
    bad = (al < 0.999) if name in LIVE or nm.startswith('boat') else (al < 0.5)
    fixed = np.where(al > 0.02, col / np.maximum(al, 0.02), 1.0)
    fixed[:, 3] = 1
    col = np.where(bad, fixed, col)
    # Occlusion per vertex, from rays against the model itself
    ao = np.ones(nv, np.float32)
    if ao_reach > 0:
        tree = BVHTree.FromPolygons([V(c) for c in co], [tuple(lv[t] for t in tl[i * 3:i * 3 + 3]) for i in range(nt)])
        vn = np.empty(nv * 3, np.float32); me.vertex_normals.foreach_get('vector', vn); vn = vn.reshape(-1, 3)
        for i in range(nv):
            n = V(vn[i]); p = V(co[i]) + n * ao_reach * 0.012
            hit = tot = 0.0
            for d in DIRS:
                k = d.dot(n)
                if k <= 0.05:
                    continue
                tot += k
                h = tree.ray_cast(p, d, ao_reach)
                if h[0] is not None:
                    hit += k * (1 - h[3] / ao_reach) ** 0.7
            ao[i] = 1 - 0.85 * hit / max(tot, 1e-6)
        # One smoothing pass hides sampling noise
        e = np.empty(len(me.edges) * 2, np.int32); me.edges.foreach_get('vertices', e); e = e.reshape(-1, 2)
        s, c = ao.copy() * 2, np.full(nv, 2.0)
        np.add.at(s, e[:, 0], ao[e[:, 1]]); np.add.at(s, e[:, 1], ao[e[:, 0]])
        np.add.at(c, e[:, 0], 1); np.add.at(c, e[:, 1], 1)
        ao = s / c
    fin = [finish(m) for m in me.materials] or [((1, 1, 1), 128, 0)]
    fm = tm[np.repeat(np.arange(nt), 3)]
    rgb = np.array([f[0] for f in fin], np.float32)[fm]
    code = np.array([f[2] for f in fin], np.uint8)[fm]
    rgh = np.array([f[1] for f in fin], np.uint8)[fm]
    glow = (code == 200)[:, None]
    shade = np.where(glow, 1, ao[lv[tl]][:, None])
    c = rgb * col[tl][:, :3] * shade
    rec = np.zeros(nt * 3, np.dtype([('p', '<f4', 3), ('n', '<i2', 3), ('c', 'u1', 4), ('f', 'u1', 2)]))
    p = co[lv[tl]]; n = ln[tl]
    rec['p'] = np.stack([p[:, 0], p[:, 2], -p[:, 1]], 1)
    rec['n'] = np.round(np.stack([n[:, 0], n[:, 2], -n[:, 1]], 1) * 32767)
    rec['c'][:, :3] = np.round(srgb(c) * 255)
    rec['c'][:, 3] = np.round(np.clip(col[tl][:, 3], 0, 1) * 255)
    rec['f'][:, 0], rec['f'][:, 1] = rgh, code
    uniq, idx = np.unique(rec, return_inverse=True)
    # Order vertices by first use, which GPUs' vertex caches like
    idx = idx.reshape(-1)
    _, first = np.unique(idx, return_index=True)
    order = np.argsort(first); remap = np.empty_like(order); remap[order] = np.arange(len(order))
    uniq, idx = uniq[order], remap[idx]
    pv = o.location
    head = struct.pack('<B', len(nm)) + nm.encode() + struct.pack('<3fII', pv.x, pv.z, -pv.y, len(uniq), len(idx))
    print(f'  {nm:18} {len(uniq):6} verts {nt:6} tris')
    bpy.data.meshes.remove(me)
    return head + uniq.tobytes() + idx.astype('<u4').tobytes()


# Karts and drivers get a distant version of every sizeable part
blobs = []
for o in sorted((o for o in bpy.data.objects if o.type == 'MESH' and o.get('uk')), key=lambda o: o.name):
    reach = o.get('ao', max(o.dimensions) * 0.35)
    blobs.append(pack(o, o.name, reach))
    r = o.get('far', 0) or (0.16 if (name in LIVE) and len(o.data.polygons) > 900 else 0)
    if r:
        blobs.append(pack(o, o.name + '.far', reach, r))
raw = struct.pack('<I', len(blobs)) + b''.join(blobs)
os.makedirs(out, exist_ok=True)
with open(f'{out}/{name}.ukm', 'wb') as f:
    f.write(zlib.compress(raw, 9))
print(f'{name}: {len(blobs)} models, {len(raw) / 1e6:.1f} MB, {os.path.getsize(f"{out}/{name}.ukm") / 1e6:.2f} MB packed')
