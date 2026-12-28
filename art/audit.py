"""Look every model over. Usage: blender -b blend/NAME.blend -P audit.py -- [OUT_DIR [CELL]]

Prints one line per fault, and with OUT_DIR also draws NAME.png there: every model from the front,
and from behind. Exits with an error if anything is wrong, so it can guard a release.
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree

a = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
name = os.path.splitext(os.path.basename(bpy.data.filepath))[0]
obs = sorted((o for o in bpy.data.objects if o.type == 'MESH' and o.get('uk')), key=lambda o: o.name)
faults = 0
# Models whose parts are meant to hang apart: things set down side by side, light and magic, and vines
# that hang from rocks. Drivers are put together from pieces in game.
APART = '''coast/castle coast/umbrella0 coast/umbrella1 coast/umbrella2 coast/tikibar rocks/vines0 rocks/vines1 rocks/vines2 jungle/lotus
    swamp/shroom0 swamp/shroom1 swamp/shroom2 desert/column1 circuit/cpu circuit/mover space/block sky/column neon/block items/pulse
    items/decoy items/shieldgen'''.split()
CAST = 'ferris tux gopher konqi zero godette gnu wilber duke suzanne fennick cog zib lottie finley trixie'.split()


def fault(o, s):
    global faults
    faults += 1
    print(f'FAULT {name:9} {o.name:22} {s}')


def islands(bm):
    seen, out = set(), []
    for v in bm.verts:
        if v.index in seen:
            continue
        seen.add(v.index)
        todo, got = [v], []
        while todo:
            q = todo.pop()
            got.append(q)
            for e in q.link_edges:
                w = e.other_vert(q)
                if w.index not in seen:
                    seen.add(w.index)
                    todo.append(w)
        out.append(got)
    return out


def check(o):
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bm.verts.ensure_lookup_table(); bm.faces.ensure_lookup_table()
    size = max(o.dimensions) or 1
    if not bm.faces:
        return fault(o, 'is empty')
    n = sum(not v.link_faces for v in bm.verts)
    if n:
        fault(o, f'{n} loose vertices')
    bad = sum(f.calc_area() < 1e-10 for f in bm.faces)
    if bad > 0.01 * len(bm.faces):
        fault(o, f'{bad} of {len(bm.faces)} faces have no area')
    if any(not math.isfinite(x) for v in bm.verts for x in v.co):
        fault(o, 'has broken coordinates')
    if not o.data.materials or any(m is None for m in o.data.materials):
        fault(o, 'has a missing material')
    # Two faces in the same place flicker
    seen, twins = {}, []
    for f in bm.faces:
        c = f.calc_center_median()
        k = (round(c.x / size * 2e4), round(c.y / size * 2e4), round(c.z / size * 2e4), round(f.calc_area() / size ** 2 * 1e6))
        if k in seen and f.normal.dot(seen[k][0]) > 0.9 and f.material_index != seen[k][1]:
            twins.append(Ci @ c)
        seen[k] = f.normal, f.material_index
    if len(twins) > 2:
        fault(o, f'{len(twins)} faces lie on top of another, near {tuple(round(x, 2) for x in twins[0])}')
    parts = islands(bm)
    # A closed piece whose volume is negative is inside out
    for p in parts:
        fs = {f for v in p for f in v.link_faces}
        if all(len(e.link_faces) == 2 for f in fs for e in f.edges) and len(fs) > 3:
            vol = sum(l[0].vert.co.dot(l[1].vert.co.cross(l[2].vert.co)) / 6 for f in fs for l in [[f.loops[0], f.loops[i], f.loops[i + 1]] for i in range(1, len(f.loops) - 1)])
            if vol < -1e-7 * size ** 3:
                c = sum((v.co for v in p), V()) / len(p)
                fault(o, f'a piece of {len(fs)} faces near {tuple(round(x, 2) for x in Ci @ c)} is inside out')
    # Pieces that touch nothing else hang in the air
    if 1 < len(parts) < 1500:
        tris = [[l.vert.index for l in f.loops] for f in bm.faces]
        owner = {v.index: i for i, p in enumerate(parts) for v in p}
        fo = [owner[t[0]] for t in tris]
        root = list(range(len(parts)))
        def find(i):
            while root[i] != i:
                root[i] = root[root[i]]; i = root[i]
            return i
        tree = BVHTree.FromPolygons([v.co for v in bm.verts], tris)
        for i, j in tree.overlap(tree):
            x, y = find(fo[i]), find(fo[j])
            if x != y:
                root[x] = y
        slack = 0.015 * size
        for p in parts:
            i = owner[p[0].index]
            for v in p[:: max(1, len(p) // 60)]:
                for co, no, fi, d in tree.find_nearest_range(v.co, slack):
                    x, y = find(i), find(fo[fi])
                    if x != y:
                        root[x] = y
        lots, loose = {}, []
        for p in parts:
            lots.setdefault(find(owner[p[0].index]), []).append(p)
        big = max(lots, key=lambda k: sum(len(p) for p in lots[k]))
        for k, ps in lots.items():
            if k == big:
                continue
            vs = [v.co for p in ps for v in p]
            c = Ci @ (sum(vs, V()) / len(vs))
            # Standing on the ground is fine
            if min((Ci @ v).y for v in vs) > 0.03 * size + min((Ci @ v.co).y for v in bm.verts):
                mine = {fi for fi, f in enumerate(fo) if find(f) == k}
                rest = BVHTree.FromPolygons([v.co for v in bm.verts], [t for i, t in enumerate(tris) if i not in mine])
                gap = min(rest.find_nearest(v)[3] for v in vs)
                loose.append((c, len(vs), gap))
        if loose and name not in CAST and f'{name}/{o.name}' not in APART:
            c, n, gap = max(loose, key=lambda l: l[2])
            fault(o, f'{len(loose)} pieces float free, worst near {tuple(round(x, 2) for x in c)}, {n} vertices, gap {gap:.2f} of {size:.1f}')
    col = o.data.attributes.get('Col')
    if col and len(col.data):
        dark_ = sum(max(d.color[:3]) < 0.004 and d.color[3] < 0.01 for d in col.data)
        if dark_:
            fault(o, f'{dark_} vertices lost their colour')
    bm.free()


print(f'{name}: {len(obs)} models')
for o in obs:
    check(o)

if a:
    cell = int(a[1]) if len(a) > 1 else 300
    for o in bpy.data.objects:
        o.hide_render = True
    studio((cell, cell), (0, 0, 0), (0, 0, 1), 60, 12, False, 1.2)
    sc = bpy.context.scene
    sc.render.threads_mode, sc.render.threads = 'FIXED', 4
    os.makedirs(f'{a[0]}/{name}', exist_ok=True)
    for i, o in enumerate(obs):
        o.hide_render = False
        vs = [Ci @ (o.matrix_world @ V(c)) for c in o.bound_box]
        lo, hi = V(map(min, zip(*vs))), V(map(max, zip(*vs)))
        mid, r = (lo + hi) / 2, (hi - lo).length / 2
        sc.camera.data.clip_end, sc.camera.data.clip_start = r * 20 + 10, r * 0.02
        for k, d in enumerate(((0.62, 0.42, -0.85), (-0.62, 0.42, 0.85))):
            aim(mid + V(d).normalized() * r * 3.55, mid)
            shoot(f'{a[0]}/{name}/{i:03}.{o.name}.{k}.png')
        o.hide_render = True
sys.exit(1 if faults else 0)
