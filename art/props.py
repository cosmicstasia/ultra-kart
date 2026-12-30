"""Scenery, obstacles and items. Usage: blender -b -P props.py -- SET [PREVIEW.png]"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *
from detail import *

R = random.Random(7)


def rr(a, b): return R.uniform(a, b)


def sway(o, f):
    """Mark how far wind moves each vertex, in metres: f(position)."""
    return tint(o, lambda p, n, c: (*c[:3], 1 - max(0, min(1, f(p)))))


def rock(c, r, m, seed, seg=18, k=0.55, flat=0.0, facet=0.45, deg=34):
    r = (r, r, r) if isinstance(r, (int, float)) else r
    o = ell((0, 0, 0), 1, m, None, seg)
    def f(p):
        d = p.normalized()
        h = 1 + k * (noise.noise(d * 1.6 + V((seed * 7.1, seed, 3))) + 0.45 * noise.noise(d * 3.7 + V((seed, 5, seed * 3))))
        q = d * h
        # Knock flat facets into it
        for i in range(5):
            a = V((math.sin(seed * 9 + i * 2.4), math.cos(seed * 5 + i * 1.7) * 0.6, math.cos(seed * 3 + i * 2.1))).normalized()
            e = q.dot(a) - 0.88
            if e > 0:
                q -= a * e * facet
        return V(c) + V((q.x * r[0], max(q.y, -flat - 0.2) * r[1], q.z * r[2]))
    return angle_shade(deform(o, f), deg)


def shade_rock(o, lo, hi, top, k=0.6):
    a, b, t = lin(lo), lin(hi), lin(top)
    return tint(o, lambda p, n, c: mixc(mixc(a, b, fbm(p, 0.9)), t, k * smooth(0.55, 0.9, n.y)))


def puff(c, r, m, seed, seg=16, k=0.16):
    """A round clump made of smaller rounds."""
    r = (r, r, r) if isinstance(r, (int, float)) else r
    L = random.Random(seed * 31 + 5)
    ds = [V((L.gauss(0, 1), L.gauss(0.2, 1), L.gauss(0, 1))).normalized() for _ in range(16)]
    def f(p):
        d = p.normalized()
        q = d * (1 - k + k * 1.9 * max(0, max(d.dot(e) for e in ds) - 0.62) / 0.38)
        return V(c) + V((q.x * r[0], max(q.y, -0.55) * r[1], q.z * r[2]))
    return angle_shade(deform(ell((0, 0, 0), 1, m, None, seg), f), 75)


def blob(c, r, m, seed, lo, hi, seg=16, y0=None, y1=None, leafy=1.0):
    """Clump of foliage, lighter on top, with leaves standing off it."""
    o = puff(c, r, m, seed, seg + 4)
    a, b = lin(lo), lin(hi)
    y0, y1 = y0 if y0 is not None else c[1] - 1, y1 if y1 is not None else c[1] + 1.4
    tint(o, lambda p, n, q: mixc(a, b, smooth(y0, y1, p.y) * 0.6 + 0.4 * smooth(-0.4, 0.9, n.y)))
    if leafy:
        q = max(r) if isinstance(r, tuple) else r
        size = 0.12 + 0.145 * q
        o = join([o, leaves(o, m, lo, hi, int(leafy * 11.5 * (q / size) ** 2) + 24, size, y0, y1, seed=seed)])
    return sway(o, lambda p: 0.012 * max(0, p.y))


def leafblade(base, d, l, w, droop, m, up=0.6, n=7, fold=0.35, col=(0x2F8F3A, 0x8CCB45), swayk=0.12):
    """A folded frond from base heading along horizontal direction d."""
    base, d = V(base), V(d).normalized()
    s = V((-d.z, 0, d.x))
    vs, fs = [], []
    for i in range(n + 1):
        t = i / n
        c = base + d * l * t + V((0, up * l * t - droop * l * t * t, 0))
        ww = w * (math.sin(math.pi * (0.08 + 0.92 * t) ** 0.8) ** 0.8 if t < 1 else 0) + 0.004
        vs += [c - s * ww - V((0, ww * fold, 0)), c, c + s * ww - V((0, ww * fold, 0))]
    n3 = len(vs)
    vs += [v - V((0, 0.02, 0)) for v in vs]
    for i in range(n):
        for j in (0, 1):
            a, b, c, e = i * 3 + j, i * 3 + j + 1, i * 3 + j + 4, i * 3 + j + 3
            fs += [(a, b, c, e), (n3 + e, n3 + c, n3 + b, n3 + a)]
    o = mk(vs, fs, m)
    lo, hi = lin(col[0]), lin(col[1])
    tint(o, lambda p, q, c: (*mixc(lo, hi, min(1, (p - base).length / l)), 1 - min(0.9, swayk * ((p - base).length / l) ** 1.5 * l * 0.6)))
    return angle_shade(o, 60)


def frond(top, a, l, up, m, col):
    """Palm frond: a rib with rows of leaflets."""
    d, out = V((math.cos(a), 0, math.sin(a))), []
    s = V((-d.z, 0, d.x))
    at = lambda t: V(top) + d * l * t + V((0, l * (up * t - 0.95 * t * t), 0))
    vs, fs = [], []
    n = 13
    for i in range(1, n + 1):
        t = i / n
        p, tan = at(t), (at(min(1, t + 0.02)) - at(t - 0.02)).normalized()
        ln = 0.95 * math.sin(math.pi * min(1, 0.16 + 0.86 * t)) ** 0.7 + 0.12
        for k in (-1, 1):
            b = len(vs)
            e = p + (s * k * 0.86 + tan * 0.55 - V((0, 0.42, 0))).normalized() * ln
            mid = p.lerp(e, 0.45) + V((0, 0.05, 0))
            w = tan * 0.095
            vs += [p - w * 0.5, p + w * 0.6, mid + w, e, mid - w]
            fs += [(b, b + 1, b + 2, b + 4), (b + 4, b + 2, b + 3)]
    m2 = len(vs)
    vs += [v - V((0, 0.012, 0)) for v in vs]
    fs += [tuple(m2 + i for i in reversed(f)) for f in fs]
    o = mk(vs, fs, m, False)
    lo, hi = lin(col[0]), lin(col[1])
    tint(o, lambda p, q, c: (*mixc(lo, hi, 0.25 + 0.75 * min(1, (p - V(top)).length / l) * rr(0.8, 1.1)), 1 - 0.30 * min(1, (p - V(top)).length / l) ** 1.4))
    rib = tube([at(t) for t in (0, 0.25, 0.5, 0.75, 1)], [0.05, 0.04, 0.03, 0.02, 0.005], M('rib', 0x9DB54A, 0.6), 5, 2, cap=False)
    sway(rib, lambda p: 0.30 * min(1, (p - V(top)).length / l) ** 1.4)
    return [o, rib]


def lamp_glow(name, c, g=6): return M(name, c, 0.4, 0, g)


def windows(o_, w, h, cols, rows, z, m, r_=None, gap=0.3, c=(0, 0, 0)):
    return [box(V(c) + (r_ or Matrix.Identity(3)) @ V(((i - (cols - 1) / 2) * w, (j + 0.5) * h, z)), (w * (1 - gap) / 2, h * (1 - gap) / 2, 0.05), m, 0.02, r_, 1) for i in range(cols) for j in range(rows)]


def door(c, w, h, m, frame):
    c = V(c)
    return [box(c + V((0, h, 0)), (w + 0.1, h + 0.1, 0.08), frame, 0.04), box(c + V((0, h - 0.03, -0.06)), (w, h, 0.07), m, 0.03), ell(c + V((w * 0.7, h, -0.16)), 0.05, M('gold', 0xF7C948, 0.2, 1.0), None, 8)]


def G(n, obs, far=0.0, ao=None, pivot=(0, 0, 0)):
    o = group(n, obs, pivot)
    if far:
        o['far'] = far
    if ao is not None:
        o['ao'] = ao
    return o


# ---- shared trackside --------------------------------------------------------

def common():
    p, wd = M('banner', 0xF2542D, 0.45), M('banner white', 0xF6F7FA, 0.45)
    parts = [box((0, 6.75, 0), (10, 0.95, 0.32), p, 0.25, None, 4)]
    for s in (-1, 1):
        for z in (-0.55, 0.55):
            parts += [tube([(10.0 * s, -3, z), (10.0 * s, 7.6, z)], 0.17, wd, 12)]
        for k in range(8):
            parts += [tube([(10 * s, 0.2 + 0.95 * k, -0.55 if k % 2 else 0.55), (10 * s, 1.15 + 0.95 * k, 0.55 if k % 2 else -0.55)], 0.055, steel(), 6)]
        parts += [box((10 * s, 0.1, 0), (0.7, 0.5, 1.0), dark(), 0.1), ell((10 * s, 7.95, 0), 0.62, p, None, 24), lathe([(0.001, 1.7), (0.05, 1.6), (0.10, 0.5)], wd, 'y', 10, (10 * s, 7.6, 0))]
        parts += [box((3.1 * s + 2.2 * k * s, 6.75, z), (0.9, 0.62, 0.03), wd if k % 2 else M('banner yellow', 0xFFC21A, 0.45), 0.05) for k in range(3) for z in (-0.34, 0.34)]
    for r in range(3):
        for k in range(40):
            parts += [box(((k + 0.5) * 0.5 - 10, 5.98 - r * 0.3, 0), (0.25, 0.15, 0.36), black() if (r + k) % 2 else wd, 0, None)]
    parts += [ell((-1.5 + k * 0.75, 6.75, z), 0.27, lamp_glow(f'start {k}', c, 5), None, 16) for k, c in enumerate((0xFF3B22, 0xFF3B22, 0xFFB01A, 0xFFB01A, 0x39F06A)) for z in (-0.3, 0.3)]
    parts += [box((-9 + 2 * k, 7.85, 0), (0.22, 0.14, 0.2), dark(), 0.05) for k in range(10)] + [box((-9 + 2 * k, 7.85, z), (0.17, 0.1, 0.02), lamp_glow('flood', 0xFFF6DC, 7), 0.02) for k in range(10) for z in (-0.21, 0.21)]
    G('gantry', parts, ao=1.2)
    # Grandstand with a wiggling crowd. Seats climb towards +X.
    parts = []
    for r in range(6):
        parts += [box((r * 1.1, r * 0.7 - 1.0, 0), (0.55, 1.3 + 0.0 * r, 10.5), M('stand', 0xC9D0DB, 0.7) if r % 2 else M('stand2', 0xAEB8C6, 0.7), 0.04, None, 1), box((r * 1.1 + 0.15, r * 0.7 + 0.52, 0), (0.24, 0.05, 10.3), p, 0.03, None, 1)]
        for k in range(19):
            if R.random() < 0.14:
                continue
            o = (r * 1.1 + 0.05, r * 0.7 + 0.57, (k - 9) * 1.08 + rr(-0.15, 0.15))
            people = fan(o, R)
            ph = 0.05 + 0.10 * R.random()
            parts += [sway(join(people), lambda q: ph)]
    parts += [tube([(5.95, -1, z), (5.95, 7.4, z)], 0.14, wd, 10) for z in (-9.8, -3.3, 3.3, 9.8)]
    parts += [tube([(6.6, 7.3, z), (5.95, 7.4, z), (3.0, 7.75, z), (-0.8, 7.35, z)], 0.10, wd, 8) for z in (-9.8, -3.3, 3.3, 9.8)]
    n = 14
    vs = [(-1.0 + 7.8 * i / 6, 7.45 + 0.42 * math.sin(math.pi * i / 6) + h, -10.6 + 21.2 * j / n) for h in (0, 0.12) for i in range(7) for j in range(n + 1)]
    q = 7 * (n + 1)
    fs = [(h * q + i * (n + 1) + j, h * q + i * (n + 1) + j + 1, h * q + (i + 1) * (n + 1) + j + 1, h * q + (i + 1) * (n + 1) + j) for h in (0, 1) for i in range(6) for j in range(n)]
    fs = [f if k < 6 * n else tuple(f) for k, f in enumerate(fs)]
    roof = mk(vs, [f[::-1] if k < 6 * n else f for k, f in enumerate(fs)], wd)
    bm = bmesh.new(); bm.from_mesh(roof.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    up = [f for f in bm.faces if f.calc_center_median().z > 0]
    for f in up:
        if (f.normal.z > 0) != (f.calc_center_median().z > 7.5 + 0.0 and f.verts[0].index >= q):
            f.normal_flip()
    bm.to_mesh(roof.data); bm.free()
    a, b = lin(0xF2542D), lin(0xF6F7FA)
    parts.append(tint(roof, lambda p_, n_, c: a if int((p_.z + 20) / 1.514) % 2 else b))
    G('stand', parts, far=0.25, ao=1.5)


# ---- rocks and machines that every track shares ------------------------------

def rocks():
    """Bare stone, coloured by whatever ground it stands on."""
    rm, fol = M('rock', 0xFFFFFF, 0.92), M('foliage', 0xFFFFFF, 0.85)
    for k in range(3):
        G(f'rock{k}', [cliff_stone(rock((0, 0.35, 0), (1.3, 1.0 + 0.3 * k, 1.1), rm, k * 2.3 + 1, 26), 0.6)], far=0.35)
    # A leaning tooth of rock
    for k in range(2):
        R.seed(80 + k)
        obs = [ell((0.5 * y * (0.3 - 0.2 * k) + rr(-0.4, 0.4), y, rr(-0.4, 0.4)), ((3.4 - 0.27 * y) * rr(0.85, 1.1), 1.9, (2.8 - 0.22 * y) * rr(0.85, 1.1)), rm, None, 12) for y in range(0, 11 + 3 * k, 2)]
        obs += [ell((rr(-3.4, 3.4), rr(0, 1.8), rr(-3, 3)), rr(1.2, 2.2), rm, None, 10) for _ in range(5)]
        o = fuse(obs, rm, 0.42, 3)
        rough(o, 0.6, 0.45)
        mod(o, 'DECIMATE', ratio=min(1, 3600 / max(1, sum(len(p.vertices) - 2 for p in o.data.polygons)))); bake(o); angle_shade(o, 38)
        G(f'crag{k}', [cliff_stone(o, 1.5)], far=0.3, ao=3)
    # Natural arches for the caves. The road passes along Z, between x = +-13
    for k in range(3):
        R.seed(40 + k)
        obs = []
        for j in range(27):
            u = j / 26
            a = math.pi * u
            x, y = 16.6 * math.cos(a), 11.2 * math.sin(a) ** 0.72
            if k == 2 and x > 11 and 1.5 < y < 8.5:
                continue
            for z in (-2.6, 0, 2.6):
                obs.append(ell((x + rr(-0.5, 0.5), y + rr(-0.4, 0.5), z + rr(-0.4, 0.4)), (rr(2.9, 3.6), rr(2.2, 2.9), rr(2.0, 2.7)), rm, None, 12))
        for s in (-1, 1):
            obs += [ell((s * 18.3, y, rr(-1, 1)), (4.2, 3.2, 4.2), rm, None, 12) for y in ((-1.5, 2, 5, 8) if not (k == 2 and s > 0) else (-1.5, 10.5))]
        if k == 2:
            obs += [tube([(16.5, -2, 1.5), (15.9, 4, 1.2), (16.8, 10, 1.5)], [2.1, 1.35, 2.2], rm, 12, 4)]
        o = fuse(obs, rm, 0.55, 5)
        rough(o, 0.62, 0.33)
        mod(o, 'DECIMATE', ratio=min(1, 7000 / max(1, sum(len(p.vertices) - 2 for p in o.data.polygons)))); bake(o); angle_shade(o, 42)
        cliff_stone(o, 9)
        parts = [o]
        G(f'cave{k}', parts, far=0.25, ao=6)
        # Ivy hanging from the roof, a model of its own so it keeps its colours
        parts = []
        for j in range(22):
            x = rr(-12, 12)
            y = 11.2 * max(0.1, 1 - (x / 16.6) ** 2) ** 0.36 - 1.2
            L, z = rr(0.8, 2.6), rr(-4.2, 4.2)
            parts.append(tint(tube([(x, y + 0.9, z), (x + rr(-0.1, 0.1), y - L * 0.5, z), (x + rr(-0.2, 0.2), y - L, z)], [0.07, 0.05, 0.02], fol, 5, 2), lambda p, n, c: lin(0x35762F)))
            for i in range(int(L * 6)):
                u, a, g = (i + 0.5) / int(L * 6), i * 2.4 + j, rr(0.75, 1.15)
                r = 0.26 * (1.1 - 0.6 * u)
                parts.append(tint(ell((x + r * math.cos(a), y - L * u, z + r * math.sin(a)), (0.21 * (1.2 - 0.5 * u), 0.05, 0.16), fol, rot(35 * math.sin(a), math.degrees(-a), -35), 6), lambda p, n, c: tuple(v * g for v in lin(0x5DAA3F))))
        G(f'vines{k}', parts, far=0.3, ao=0.5)
    # Sea stacks
    for k in range(2):
        R.seed(60 + k)
        obs = [ell((rr(-0.8, 0.8), y, rr(-0.8, 0.8)), (rr(3.6, 4.6) * (1.15 - 0.045 * y), 2.2, rr(3.4, 4.4) * (1.15 - 0.045 * y)), rm, None, 14) for y in (0, 2.4, 4.8, 7.2, 9.4, 11.4)[:6 - k]]
        if k:
            obs += [ell((5.6, y, 0.5), (2.4, 2.0, 2.4), rm, None, 12) for y in (0, 2.2, 4.4)]
        o = fuse(obs, rm, 0.5, 4)
        rough(o, 0.7, 0.36)
        mod(o, 'DECIMATE', ratio=min(1, 5000 / max(1, sum(len(p.vertices) - 2 for p in o.data.polygons)))); bake(o); angle_shade(o, 42)
        cliff_stone(o, 7)
        top = 13.0 - 2.2 * k
        parts = [o] + [blob((rr(-2, 2), top - 0.6, rr(-2, 2)), rr(0.7, 1.2), fol, j, 0x2E7E3A, 0x86C650, 10) for j in range(5)]
        G(f'stack{k}', parts, far=0.3, ao=4)


def machines():
    """What a track's machines look like unless its own set says otherwise. Each acts at the origin."""
    st, dk, ylw, wd = M('machine steel', 0x8E97A6, 0.4, 0.7), dark(), M('machine yellow', 0xFFC21A, 0.4), white()
    hot = lamp_glow('machine hot', 0xFF7A2A, 5)
    G('mast', [tube([(0, -1.5, 0), (0, 7.0, 0)], [0.11, 0.07], wd, 10), ell((0, 7.1, 0), 0.15, M('gold', 0xF7C948, 0.2, 1.0), None, 12)], far=0.4)
    # Lantern on a bracket, front towards -Z
    parts = [box((0, 0.35, 0.1), (0.1, 0.35, 0.06), dark(), 0.02), tube([(0, 0.6, 0.05), (0, 0.72, -0.35), (0, 0.55, -0.55)], 0.035, dark(), 7, 4), lathe([(0.001, 0.52), (0.1, 0.47), (0.24, 0.34), (0.2, 0.33), (0.2, -0.05), (0.24, -0.07), (0.12, -0.14), (0.001, -0.14)], dark(), 'y', 6, (0, 0, -0.55)), ell((0, 0.13, -0.55), (0.215, 0.2, 0.215), lamp_glow('lantern', 0xFFB75E, 7), None, 12)]
    G('lantern', parts, ao=0.4)
    # A slamming block, three metres either way, with a worried face
    p = [box((0, 1.9, 0), (2.95, 1.75, 1.95), st, 0.28, None, 3), box((0, 0.28, 0), (3.0, 0.28, 2.0), dk, 0.1), tube([(0, 3.6, 0), (0, 12, 0)], [0.55, 0.5], chrome(), 18, 1)]
    p += [plate([(-0.5, -0.5), (0.0, -0.5), (0.5, 0.5), (0.0, 0.5)], 0.06, ylw if k % 2 else dk, None, (-2.4 + 0.53 * k, 0.72, z), 0.01) for k in range(10) for z in (-1.99, 1.99)]
    p += [x for z, q in ((-1.98, 1), (1.98, -1)) for s in (-1, 1) for x in (ell((0.95 * s, 2.45, z), (0.52, 0.56, 0.16), wd, None, 20), ell((0.82 * s, 2.35, z - 0.12 * q), (0.24, 0.3, 0.1), black(), None, 16), box((1.0 * s, 3.05, z - 0.1 * q), (0.55, 0.11, 0.1), dk, 0.05, rot(0, 0, -16 * s)))]
    p += [tube([(-0.7, 1.45, z), (0, 1.62, z), (0.7, 1.45, z)], 0.07, dk, 8) for z in (-2.0, 2.0)]
    p += [ell((x, y, z), 0.13, chrome(), None, 10) for x in (-2.6, 2.6) for y in (1.3, 3.3) for z in (-1.95, 1.95)]
    G('stomp', p, far=0.35, ao=1.2)
    # The gate it hangs from, over a road 13 metres either way
    p = [box((0, 13.6, 0), (14.6, 0.55, 0.9), ylw, 0.12)] + [box((x, 12.9, 0), (0.12, 0.25, 0.95), dk, 0.02) for x in range(-13, 14, 2)]
    for s in (-1, 1):
        for z in (-0.9, 0.9):
            p.append(tube([(14 * s, -2, z * 1.6), (14 * s, 13.4, z * 0.6)], 0.24, st, 10, 1))
        p += [tube([(14 * s, 1.5 + 2.4 * k, z * (1.45 - 0.17 * k)), (14 * s, 3.6 + 2.4 * k, -z * (1.3 - 0.17 * k))], 0.09, st, 6, 1) for k in range(5) for z in (-0.9, 0.9)]
        p += [box((14 * s, 0, 0), (0.9, 0.35, 2.1), dk, 0.1), ell((14 * s, 14.45, 0), 0.32, lamp_glow('beacon', 0xFF5A2A, 7), None, 12)]
    G('stomp.frame', p, far=0.35, ao=1.5)
    # Steam vent and burner sit flush with the road
    p = [lathe([(2.2, -0.2), (2.2, 0.05), (1.95, 0.10), (1.8, 0.10), (1.75, 0.03), (1.75, -0.2)], st, 'y', 36)] + [box((0, 0.02, -1.5 + 0.43 * k), (1.7 * math.sqrt(max(0.05, 1 - ((-1.5 + 0.43 * k) / 1.75) ** 2)), 0.05, 0.09), dk, 0.02) for k in range(8)] + [ell((2.0 * math.cos(a), 0.1, 2.0 * math.sin(a)), 0.09, chrome(), None, 8) for a in [TAU * k / 10 for k in range(10)]] + [ell((0, -0.12, 0), (1.7, 0.02, 1.7), lamp_glow('vent glow', 0x6FD8FF, 2), None, 24)]
    G('vent', p, ao=0.5)
    p = [lathe([(1.5, -0.2), (1.5, 0.04), (1.2, 0.12), (0.95, 0.12), (0.8, 0.02), (0.8, -0.2)], dk, 'y', 30), ell((0, -0.1, 0), (0.85, 0.05, 0.85), hot, None, 20)] + [box((1.1 * math.cos(a), 0.11, 1.1 * math.sin(a)), (0.16, 0.04, 0.1), ylw, 0.02, rot(0, -math.degrees(a), 0)) for a in [TAU * k / 8 for k in range(8)]]
    G('flame', p, ao=0.5)
    # Bouncy pad
    rd = M('spring red', 0xFF3D5A, 0.3)
    p = [lathe([(1.9, -0.2), (1.9, 0.15), (1.75, 0.22), (1.6, 0.15), (1.6, -0.2)], st, 'y', 36), lathe([(0.001, 0.52), (0.7, 0.5), (1.3, 0.38), (1.62, 0.12)], rd, 'y', 36), torus((0, 0.44, 0), 0.75, 0.07, wd, None, 32, 6), torus((0, 0.29, 0), 1.35, 0.06, wd, None, 36, 6)] + [plate([(-0.32, -0.25), (0, 0.15), (0.32, -0.25), (0.32, 0.05), (0, 0.45), (-0.32, 0.05)], 0.05, wd, rot(-90, 0, 0), (0, 0.55, 0), 0.01)]
    G('spring', p, ao=0.4)
    # Windsock, blowing towards -Z
    p = [torus((0, 0, 0), 0.62, 0.05, st, rot(90, 0, 0), 24, 6)]
    for k in range(5):
        a, b = 0.62 - 0.09 * k, 0.62 - 0.09 * (k + 1)
        o = lathe([(a, -0.75 * k), (b, -0.75 * (k + 1))], M('sock red', 0xFF4A2E, 0.8) if k % 2 == 0 else M('sock white', 0xFFFFFF, 0.8), 'z', 20)
        p.append(sway(o, lambda q: 0.02 - 0.05 * q.z))
    G('windsock', p, ao=0)


# ---- coast -------------------------------------------------------------------

def coast():
    bark, lf = M('palm bark', 0x9A7650, 0.9), M('palm leaf', 0xFFFFFF, 0.6)
    for v in range(3):
        lean, h = (1.0, 2.2, 1.6)[v], (8.2, 7.0, 9.4)[v]
        pts = [(lean * (t * t), h * t, 0.25 * math.sin(3 * t) * (v - 1)) for t in [k / 7 for k in range(8)]]
        tr = tube(pts, [0.42, 0.29, 0.26, 0.24, 0.22, 0.20, 0.19, 0.2], bark, 10, 3)
        deform(tr, lambda p: p + (V((p.x - lean * (p.y / h) ** 2, 0, p.z)) * (0.16 * (1 - ((p.y * 2.1) % 1)))) if p.y > 0.05 else p)
        tint(tr, lambda p, n, c: ((0.55 + 0.5 * ((p.y * 2.1) % 1),) * 3))
        sway(tr, lambda p: 0.05 * max(0, p.y / h) ** 2)
        top = V(pts[-1])
        parts = [tr] + [ell(top + V((0.24 * math.cos(k * 1.6), -0.25, 0.24 * math.sin(k * 1.6))), 0.2, M('coconut', 0x5E3A1E, 0.6), None, 10) for k in range(4)]
        for k in range(12):
            parts += frond(top, k / 12 * TAU + rr(-0.12, 0.12), rr(2.9, 3.7), rr(0.25, 0.75), lf, (0x2C8A38, 0x9BCB45))
        G(f'palm{v}', parts, far=0.3, ao=1.4)
    tm, wood = M('foliage', 0xFFFFFF, 0.85), M('trunk', 0x7A5636, 0.9)
    parts = [tube([(0, -0.4, 0), (0.1, 1.2, 0), (0, 2.8, 0.1)], [0.42, 0.28, 0.2], wood, 9, 3), tube([(0.05, 1.7, 0), (0.8, 2.7, 0.3)], [0.14, 0.08], wood, 7)]
    parts += [blob(c, r, tm, i, 0x2A7A34, 0x9AD04C, 14, 2.2, 5.6) for i, (c, r) in enumerate((((0, 4.3, 0), 1.75), ((1.35, 3.4, 0.5), 1.25), ((-1.25, 3.6, -0.5), 1.35), ((0.2, 3.3, -1.35), 1.15), ((-0.3, 3.2, 1.3), 1.15)))]
    G('tree', parts, far=0.3)
    parts = [blob(c, r, tm, 11 + i, 0x2E7E3A, 0x86C650, 12, 0, 1.4) for i, (c, r) in enumerate((((0, 0.5, 0), 0.75), ((0.7, 0.4, 0.2), 0.55), ((-0.6, 0.42, -0.25), 0.6)))]
    for k in range(16):
        a, e = rr(0, TAU), rr(0.25, 1.2)
        d = V((math.cos(a) * math.cos(e), math.sin(e), math.sin(a) * math.cos(e)))
        c = land(parts[:3], (0, 0.4, 0), d)
        parts += [ell(c + V((0.07 * math.cos(j * 1.256), 0, 0.07 * math.sin(j * 1.256))), (0.075, 0.03, 0.075), M('hibiscus', 0xFF4F7B, 0.6), None, 6) for j in range(5)] + [ell(c + V((0, 0.03, 0)), 0.035, M('pollen', 0xFFC21A, 0.6), None, 6)]
    G('bush', parts, far=0.3)
    for k, col in enumerate((0xE94F37, 0x2B9EB3, 0xFCAB10)):
        cn = M(f'canvas{k}', col, 0.8)
        wh = M('canvas white', 0xFFFAF0, 0.8)
        vs, fs, n = [(0, 2.62, 0)], [], 24
        for i in range(1, 5):
            for j in range(n):
                a, t = TAU * j / n, i / 4
                r = 1.55 * t * (1 + 0.035 * math.cos(8 * a) * t)
                vs.append((r * math.cos(a), 2.62 - 0.62 * t ** 1.6 - (0.10 if i == 4 else 0) * (0.6 + 0.4 * math.cos(8 * a)), r * math.sin(a)))
        fs = [(0, 1 + (j + 1) % n, 1 + j) for j in range(n)] + [(1 + i * n + j, 1 + i * n + (j + 1) % n, 1 + (i + 1) * n + (j + 1) % n, 1 + (i + 1) * n + j) for i in range(3) for j in range(n)]
        o = mk(vs, fs, cn)
        o.data.materials.append(wh)
        for pl in o.data.polygons:
            c = Ci @ pl.center
            pl.material_index = int((math.atan2(c.z, c.x) / TAU + 1) * 8) % 2
        mod(o, 'SOLIDIFY', thickness=0.03); bake(o); fix(o); angle_shade(o, 40)
        q = rot(0, 25, 0)
        parts = [o, tube([(0, -0.6, 0), (0, 2.68, 0)], 0.035, white(), 8), box((1.7, 0.13, 0.2), (0.42, 0.05, 0.95), wh, 0.03, q), box(V((1.7, 0.35, 0.2)) + q @ V((0, 0.0, 0.82)), (0.42, 0.05, 0.42), cn, 0.03, q @ rot(58, 0, 0)), box((-1.5, 0.04, 0.5), (0.45, 0.02, 0.9), cn, 0.01, rot(0, -14, 0)), ell((-1.4, 0.24, -0.9), 0.24, wh, None, 14), torus((-1.4, 0.24, -0.9), 0.236, 0.02, cn, rot(30, 0, 40), 20, 6)]
        parts += both(lambda s: tube([V((1.7, 0.1, 0.2)) + q @ V((0.38 * s, 0, -0.8)), V((1.7, -0.3, 0.2)) + q @ V((0.38 * s, 0, -0.8))], 0.03, white(), 6))
        G(f'umbrella{k}', parts, far=0.3)
    # Sailboat
    hull = loft([(-3.6, 0.75, 0.06, 0.35, 0), (-2.4, 0.6, 0.75, 0.55, 0.2), (0, 0.5, 1.25, 0.65, 0.3), (2.4, 0.55, 1.1, 0.6, 0.4), (3.1, 0.6, 0.9, 0.5, 0.4)], M('hull', 0xFAFAF5, 0.3), 24, 5)
    cut(hull, box((0, 1.25, 0.7), (0.85, 0.5, 1.8), M('deck', 0xB57B46, 0.6), 0.1), 30, 0.02)
    tint(hull, lambda p, n, c: lin(0xD8432F) if p.y < 0.28 else c)
    def sail(a, b, c, m):
        a, b, c = V(a), V(b), V(c)
        vs, fs, n = [], [], 8
        for i in range(n + 1):
            for j in range(n + 1):
                u, v = i / n, j / n * (1 - i / n)
                vs.append(a + (c - a) * u + (b - a) * v + V((0.9 * math.sin(math.pi * u) * math.sin(math.pi * min(1, v + 0.1)), 0, 0)))
        fs = [(i * (n + 1) + j, i * (n + 1) + j + 1, (i + 1) * (n + 1) + j + 1, (i + 1) * (n + 1) + j) for i in range(n) for j in range(n)]
        o = fix(mk(vs, fs, m)); mod(o, 'SOLIDIFY', thickness=0.03); bake(o)
        return angle_shade(fix(o), 50)
    G('boat', [hull, tube([(0, 0.8, 0), (0, 10, 0)], [0.1, 0.06], wood, 8), tube([(0, 1.75, 0), (0, 1.75, 3.3)], 0.06, wood, 8), sail((0, 1.9, 0.12), (0, 1.9, 3.2), (0, 9.7, 0.1), M('sail', 0xFFFFFF, 0.8)), sail((0, 1.4, -3.2), (0, 1.5, -0.2), (0, 8.8, -0.12), M('sail2', 0xFF9F45, 0.8)), plate([(0, 0), (0.9, -0.2), (0, -0.45)], 0.03, M('hibiscus', 0xFF4F7B, 0.6), rot(0, -90, 0), (0, 10, 0), 0)], far=0.3)
    # Lighthouse
    lw, lr = M('stucco', 0xF7F3EA, 0.8), M('light red', 0xD93A2B, 0.6)
    t = lathe([(2.6, -4), (2.6, 0), (2.35, 0.6)] + [(2.3 - 0.7 * y / 12.4, 0.6 + y) for y in (0.9, 0.95, 3.2, 3.25, 5.5, 5.55, 7.8, 7.85, 10.1, 10.15)] + [(1.6, 13), (1.6, 13.3), (2.3, 13.6), (2.3, 13.9), (0.001, 13.9)], lw, 'y', 40)
    tint(t, lambda p, n, c: lin(0xD93A2B) if any(a < p.y < b for a, b in ((1.52, 3.82), (6.12, 8.42), (10.72, 12.99))) else c)
    parts = [t, lathe([(1.05, 13.9), (1.05, 15.8)], glass_(), 'y', 24), ell((0, 14.9, 0), 0.62, lamp_glow('beacon', 0xFFE9A8, 8), None, 18), tube([(0, 13.8, 0), (0, 14.5, 0)], 0.22, dark(), 12), lathe([(0.001, 15.78), (1.45, 15.8), (1.3, 16.1), (0.5, 17.1), (0.1, 17.4), (0.06, 18.6), (0.001, 18.6)], lr, 'y', 32), torus((0, 14.7, 0), 2.2, 0.05, lr, None, 40, 6)]
    parts += [tube([(2.2 * math.cos(a), 13.9, 2.2 * math.sin(a)), (2.2 * math.cos(a), 14.7, 2.2 * math.sin(a))], 0.035, lr, 5, cap=False) for a in [TAU * k / 16 for k in range(16)]]
    parts += [box((0, 0.95, -2.45), (0.55, 1.0, 0.25), wood, 0.1, None, 3)] + [box((0, 3.6 + 3.2 * k, -2.18 + 0.24 * k), (0.28, 0.42, 0.2), glass_(), 0.12, None, 3) for k in range(3)]
    parts += [round_wall(lambda y: 2.62, -2.2, 0.0, M('plinth', 0xC9BBA0, 0.9), 0.5, 18, 0.07), torus((0, 13.35, 0), 1.75, 0.1, lw, None, 32, 6)] + [tube([(1.62 * math.cos(a), 12.75, 1.62 * math.sin(a)), (2.15 * math.cos(a), 13.55, 2.15 * math.sin(a))], 0.09, lw, 6, 1) for a in [TAU * k / 12 for k in range(12)]] + [tube([(1.08 * math.cos(a), 13.9, 1.08 * math.sin(a)), (1.08 * math.cos(a), 15.8, 1.08 * math.sin(a))], 0.045, lr, 5, 1, cap=False) for a in [TAU * k / 8 for k in range(8)]] + [torus((0, 14.3, 0), 2.2, 0.03, lr, None, 32, 5), torus((0, 14.85, 0), 1.08, 0.04, lr, None, 24, 5), cone(1.5, 15.74, 1.5, lr, (0, 0, 0), 4, 16, lambda t: 1.5 - 1.05 * t, 0.05)]
    parts += [box((0, 4.08 + 3.2 * k, -2.24 + 0.24 * k), (0.4, 0.07, 0.24), lw, 0.03) for k in range(3)] + [box((0, 3.12 + 3.2 * k, -2.28 + 0.24 * k), (0.42, 0.07, 0.24), lw, 0.03) for k in range(3)] + [box((0, -0.12 - 0.3 * i, -2.85 - 0.3 * i), (0.8, 0.15, 0.35), M('plinth', 0xC9BBA0, 0.9), 0.04) for i in range(3)] + [lathe([(0.001, 0.04), (0.55, 0.04), (0.65, 0.0)], lw, 'z', 18, (0, 1.95, -2.55), rot(0, 180, 0))]
    G('lighthouse', parts, far=0.3, ao=2.5)
    # Beach houses
    for k, (w, r, tr_) in enumerate(((0xFF9F80, 0xD9573C, 0xFFF6E6), (0x7FD3D8, 0x3A6FB5, 0xFFFFFF), (0xFFD66B, 0x4FA36B, 0xFFFFFF))):
        wm, rf, tm_ = M(f'wall{k}', w, 0.8), M(f'roof{k}', r, 0.7), M('house trim', 0xFFF8EC, 0.6)
        parts = [box((0, 1.4, 0), (3, 3.0, 2.6), wm, 0.05), box((0, -1.7, 0), (3.5, 0.5, 3.6), M('plinth', 0xC9BBA0, 0.9), 0.08)]
        parts += [plate([(-3.7, 0), (0, 2.2), (3.7, 0), (3.5, -0.18), (0, 1.9), (-3.5, -0.18)], 6.2, rf, None, (0, 4.35, 0), 0.03), plate([(-3, 0), (0, 1.8), (3, 0)], 5.2, wm, None, (0, 4.35, 0), 0)]
        gl = lamp_glow('warm window', 0xFFD79A, 1.2)
        for x in (-1.7, 1.7):
            for y in (0.5, 3.0):
                parts += [box((x, y, -2.62), (0.62, 0.68, 0.06), tm_, 0.03), box((x, y, -2.67), (0.48, 0.54, 0.05), glass_(), 0.01), box((x, y, -2.71), (0.03, 0.54, 0.04), tm_, 0)]
                parts += both(lambda s: box((x + 0.86 * s, y, -2.64), (0.2, 0.68, 0.05), rf, 0.03))
        parts += [box((0, 0.0, -2.62), (0.62, 1.2, 0.08), rf, 0.05), ell((0.35, 0, -2.74), 0.06, M('gold', 0xF7C948, 0.2, 1.0), None, 8), box((0, 1.65, -3.5), (3.3, 0.07, 1.0), rf, 0.03, rot(-10, 0, 0))]
        parts += [tube([(x, -1.2, -4.3), (x, 1.5, -4.3)], 0.08, tm_, 8) for x in (-3, -1, 1, 3)] + [box((0, -1.25, -3.6), (3.4, 0.08, 1.0), wood, 0.02), box((1.9, 6.0, 0.8), (0.35, 0.9, 0.35), M('plinth', 0xC9BBA0, 0.9), 0.05)]
        parts += behind(parts, -2.6, 2.6, 0.2)
        s = 1.8 / 3
        parts += [siding(walls(3, 5.75, 2.6, -1.35), wm, 0.38, 0.05), siding([(V((0, 4.35, z)), V((-z / 2.6, 0, 0)) * -1, V((0, 1, 0)), V((0, 0, z / 2.6)), 3, 1.78) for z in (-2.6, 2.6)], wm, 0.36, 0.05, None, lambda y: 3 - y / s)]
        parts += [box((3 * sx, 1.4, 2.6 * sz), (0.12, 2.8, 0.12), tm_, 0.03) for sx in (-1, 1) for sz in (-1, 1)]
        parts += pitched(3, 1.8, 2.6, 0.72, 4.8, rf, (0, 0, 0), 9, 0.42, 0.75, trim=tm_)
        parts += [masonry(walls(3.5, 1.0, 3.6, -2.2), M('plinth', 0xC9BBA0, 0.9), 0.5, 0.95, 0.06), masonry(walls(0.35, 1.5, 0.35, 5.2, (1.9, 0, 0.8)), M('plinth', 0xC9BBA0, 0.9), 0.24, 0.42, 0.04), box((1.9, 6.95, 0.8), (0.45, 0.09, 0.45), M('plinth', 0xC9BBA0, 0.9), 0.03)] + [tube([(1.9 + x, 6.95, 0.8), (1.9 + x, 7.3, 0.8)], [0.13, 0.11], M('chimney pot', 0xC4683E, 0.8), 9, 1) for x in (-0.17, 0.17)]
        parts += [tiles((0, 1.6, -4.58), (1, 0, 0), (0, 0.176, 1), (0, 1, -0.176), 3.35, 1.95, rf, 5, 0.42)]
        parts += [tube([(-3, -0.45, -4.3), (-0.95, -0.45, -4.3)], 0.045, tm_, 6, 1), tube([(0.95, -0.45, -4.3), (3, -0.45, -4.3)], 0.045, tm_, 6, 1)] + [tube([(x, -1.2, -4.3), (x, -0.45, -4.3)], 0.03, tm_, 5, 1, cap=False) for x in [q * 0.29 + a for a in (-2.71, 1.24) for q in range(6)]]
        parts += [box((x, y + 0.74, -2.7), (0.74, 0.06, 0.12), tm_, 0.02) for x in (-1.7, 1.7) for y in (0.5, 3.0)] + [q for x in (-1.7, 1.7) for q in flowers((x, 2.24, -2.8), 0.6, int(x + k))]
        # Slats across the shutters
        parts += [box((x + 0.86 * q, y - 0.54 + 0.18 * i, -2.7), (0.16, 0.05, 0.03), rf, 0.015, rot(25, 0, 0), 1) for x in (-1.7, 1.7) for y in (0.5, 3.0) for q in (-1, 1) for i in range(7)]
        G(f'house{k}', parts, far=0.35, ao=1.8)
    # Ferris wheel: frame and rotor
    cw = M('wheel white', 0xF4F6FA, 0.4)
    fr = both(lambda z: [tube([(-6.5, -2, 1.7 * z), (0, 12.5, 1.2 * z)], [0.36, 0.26], cw, 10), tube([(6.5, -2, 1.7 * z), (0, 12.5, 1.2 * z)], [0.36, 0.26], cw, 10), tube([(-3.4, 5, 1.5 * z), (3.4, 5, 1.5 * z)], 0.16, cw, 8)]) + [tube([(0, 12.5, -1.7), (0, 12.5, 1.7)], 0.5, lr, 16), box((0, -1.4, 0), (8, 0.6, 3.5), M('plinth', 0xC9BBA0, 0.9), 0.1)]
    G('ferris', fr, far=0.4, ao=2)
    N, parts = 14, []
    for z in (-1, 1):
        parts += [torus((0, 0, z), 10, 0.14, cw, rot(90, 0, 0), 64, 6), torus((0, 0, z), 7.2, 0.09, cw, rot(90, 0, 0), 48, 5)]
        for k in range(N):
            a = TAU * k / N
            d = V((math.cos(a), math.sin(a), 0))
            parts += [tube([d * 0.6 + V((0, 0, z)), d * 10 + V((0, 0, z))], 0.06, cw, 5, cap=False), ell(d * 10.15 + V((0, 0, z * 1.1)), 0.17, lamp_glow(f'bulb{k % 3}', (0xFF5A7A, 0xFFD23F, 0x4DE0FF)[k % 3], 5), None, 8)]
    for k in range(N):
        a = TAU * k / N
        c = V((math.cos(a) * 10, math.sin(a) * 10, 0))
        g = M(f'cabin{k % 4}', (0xE94F37, 0x2B9EB3, 0xFCAB10, 0x59B96B)[k % 4], 0.4)
        parts += [tube([c + V((0, 0, -1)), c + V((0, 0, 1))], 0.08, cw, 6), ell(c, (0.95, 0.95, 0.75), g, None, 14)]
        parts += both(lambda s: box(c + V((0, 0.12, 0.62 * s)), (0.45, 0.3, 0.14), glass_(), 0.08))
    G('ferris.rotor', parts, far=0.4, ao=0)
    # Fountain island in the road, and the rolling hazard
    st = M('stone', 0xD9CFBC, 0.8)
    parts = [lathe([(2.5, -0.5), (2.5, 0.55), (2.35, 0.75), (2.1, 0.75), (2.0, 0.6), (0.001, 0.6)], st, 'y', 40), lathe([(0.45, 0.5), (0.3, 1.5), (0.35, 1.9), (1.05, 2.2), (1.1, 2.35), (0.9, 2.35), (0.25, 2.2), (0.18, 2.9), (0.5, 3.05), (0.42, 3.15), (0.001, 3.1)], st, 'y', 28)]
    parts += [ell((1.55 * math.cos(a), 0.72, 1.55 * math.sin(a)), (0.45, 0.35, 0.45), M('foliage', 0xFFFFFF, 0.85), None, 10) for a in [TAU * k / 9 for k in range(9)]]
    for o in parts[2:]:
        tint(o, lambda p, n, c: lin(0x4FA544))
    leaves = parts[2:]
    parts += [ell(land(leaves, (1.55 * math.cos(a), 0.72, 1.55 * math.sin(a)), (rr(-0.6, 0.6), 1, rr(-0.6, 0.6))), 0.12, M(f'bloom{k % 3}', (0xFF4F7B, 0xFFD23F, 0xFFFFFF)[k % 3], 0.6), None, 8) for k, a in enumerate([TAU * (k // 3) / 9 for k in range(27)])]
    parts += [tube([(0.45 * math.cos(a), 3.1, 0.45 * math.sin(a)), (0.75 * math.cos(a), 3.2, 0.75 * math.sin(a)), (0.95 * math.cos(a), 2.35, 0.95 * math.sin(a))], 0.05, M('water jet', 0xBFEFFF, 0.1), 6, 4) for a in [TAU * k / 8 for k in range(8)]]
    G('block', parts, ao=1.2)
    crab()
    harbour()
    seaside()


def crab():
    sh, lt = M('crab shell', 0xF2502E, 0.35), M('crab belly', 0xFFC58A, 0.5)
    b = deform(ell((0, 0.95, 0), (1.15, 0.62, 0.85), sh, None, 32), lambda p: V((p.x, p.y + 0.16 * abs(p.x) ** 1.5 * (p.y > 0.95), p.z)))
    tint(b, lambda p, n, c: mixc(mixc(lin(0xFFFFFF), (1.15, 0.7, 0.5), fbm(p, 2.6)), lt.diffuse_color[:3], smooth(0.85, 0.55, p.y)))
    parts = [b] + [ell((x, 1.5 - 0.12 * abs(x), z), 0.09, M('crab spot', 0xFF9A5C, 0.4), None, 8) for x, z in ((-0.5, 0.1), (0.45, 0.2), (0, -0.15), (-0.2, 0.42), (0.75, -0.05))]
    parts += [tube([(-0.32, 1.02, -0.80), (0, 0.90, -0.86), (0.32, 1.02, -0.80)], 0.028, black(), 6)]
    def side(s):
        o = [tube([(0.3 * s, 1.35, -0.5), (0.36 * s, 1.85, -0.62)], 0.07, sh, 8), ell((0.36 * s, 2.0, -0.64), 0.25, M('eye white', 0xFFFFFF, 0.15), None, 18), ell((0.36 * s, 2.0, -0.82), (0.13, 0.15, 0.09), black(), None, 14), ell((0.32 * s, 2.07, -0.90), 0.04, white(), None, 8)]
        o += [tube([(0.85 * s, 1.0, -0.4), (1.5 * s, 1.05, -0.75), (1.62 * s, 1.35, -1.0)], [0.17, 0.15, 0.13], sh, 10)]
        o += [deform(ell((1.62 * s, 1.75, -1.1), (0.42, 0.55, 0.28), sh, rot(0, 0, -12 * s), 20), lambda p: p)]
        o += [cut(o.pop(), plate([(-0.1, 0.9), (0.14, 0.9), (0.02, -0.05)], 1.0, lt, rot(0, 0, -12 * s), (1.62 * s, 1.75, -1.1), 0), 30, 0.02)]
        for k in range(3):
            z = -0.15 + 0.38 * k
            o += [tube([(0.8 * s, 0.8, z), (1.45 * s, 0.95, z * 1.3), (1.75 * s, 0.05, z * 1.6)], [0.12, 0.1, 0.045], sh, 8)]
        return o
    G('mover', parts + both(side), ao=1.2)


def awning(c, w, d, a, b, n=8, drop=0.55):
    """Striped cloth sloping towards -Z, with a scalloped edge."""
    out = []
    for k in range(n):
        x0 = c[0] - w / 2 + w * k / n
        q = w / n
        o = box((x0 + q / 2, c[1] - drop / 2, c[2] - d / 2), (q / 2, 0.03, math.hypot(d, drop) / 2), (a, b)[k % 2], 0.01, rot(-math.degrees(math.atan2(drop, d)), 0, 0))
        out += [o, lathe([(0.001, -0.03), (q / 2, -0.03), (q / 2, 0.03), (0.001, 0.03)], (a, b)[k % 2], 'z', 14, (x0 + q / 2, c[1] - drop, c[2] - d))]
    return out


def flowers(c, w, seed=0):
    fol = M('foliage', 0xFFFFFF, 0.85)
    out = [box(c, (w, 0.12, 0.14), M('terracotta', 0xC9683F, 0.8), 0.03)]
    for k in range(int(w * 9)):
        x = c[0] - w + 2 * w * (k + 0.5) / int(w * 9)
        o = ell((x, c[1] + 0.16 + rr(0, 0.06), c[2] + rr(-0.05, 0.05)), rr(0.09, 0.13), fol, None, 7)
        tint(o, lambda p, n, cc: lin(0x4FA544))
        out += [o, ell((x + rr(-0.05, 0.05), c[1] + 0.29, c[2] - 0.08), 0.065, M(f'bloom{(k + seed) % 3}', (0xFF4F7B, 0xFFD23F, 0xFFFFFF)[(k + seed) % 3], 0.6), None, 6)]
    return out


def harbour():
    wood, tr_ = M('trunk', 0x7A5636, 0.9), M('house trim', 0xFFF8EC, 0.6)
    gl = glass_()
    # Tall harbour houses with shops below
    for k, (w, r, a, h) in enumerate(((0xF7C6A3, 0xC9553B, 0xE94F37, 3), (0x9FD9CF, 0xB9573F, 0x2B9EB3, 4), (0xF6DE8D, 0xA94F3A, 0x46A66B, 3))):
        wm, rf, st = M(f'plaster{k}', w, 0.85), M(f'tiles{k}', r, 0.75), M('plinth', 0xC9BBA0, 0.9)
        H = 2.9 * h
        body = box((0, H / 2 - 0.4, 0), (3.6, H / 2 + 0.6, 2.8), wm, 0.06)
        tint(body, lambda p, n, c: tuple(v * (0.82 + 0.18 * smooth(-0.5, 2.5, p.y)) * (0.93 + 0.12 * fbm(p, 0.8)) for v in c[:3]))
        parts = [body, box((0, -1.6, 0), (3.75, 1.5, 2.95), st, 0.06)]
        # Hipped roof of overlapping tiles
        parts += [box((0, H + 0.12, 0), (3.95, 0.14, 3.15), tr_, 0.06), box((0, H - 0.06, 0), (3.78, 0.1, 2.98), tr_, 0.04)]
        parts += hipped(3.6, 2.8, H + 0.22, 2.15, 0.62, rf, (0, 0, 0), 9, 0.4, (1.1, 0.0), lift=0.09) + [caps((-1.15, H + 2.42, 0), (1.15, H + 2.42, 0), 0.15, rf)]
        parts += [box((-1.9, H + 1.7, 0.7), (0.38, 1.1, 0.38), st, 0.04), box((-1.9, H + 2.85, 0.7), (0.48, 0.09, 0.48), rf, 0.03)]
        # Shop front
        cl, wh = M(f'awning{k}', a, 0.8), M('canvas white', 0xFFFAF0, 0.8)
        parts += awning((0, 2.75, -2.8), 6.4, 1.6, cl, wh)
        parts += [box((0, 3.05, -2.86), (3.1, 0.26, 0.09), cl, 0.03)] + [box((x, 3.05, -2.97), (0.16, 0.10, 0.02), tr_, 0.01) for x in (-1.8, -1.35, -0.9, -0.45, 0, 0.45, 0.9, 1.35, 1.8)]
        for x in (-1.75, 1.75):
            parts += [box((x, 1.15, -2.82), (1.25, 1.0, 0.07), tr_, 0.03), box((x, 1.15, -2.88), (1.12, 0.87, 0.05), lamp_glow('warm window', 0xFFD79A, 1.2) if k != 1 else gl, 0.01), box((x, 1.15, -2.94), (0.03, 0.87, 0.03), tr_, 0), box((x, 0.02, -3.12), (1.25, 0.09, 0.34), wood, 0.02)]
            parts += [ell((x - 0.95 + 0.38 * j, 0.24, -3.14 + 0.1 * (j % 2)), 0.17, M(f'fruit{(j + k) % 4}', (0xFF9F1C, 0xE8372C, 0x8AC926, 0xFFD93D)[(j + k) % 4], 0.45), None, 9) for j in range(6)]
        parts += [box((0, 0.95, -2.82), (0.42, 1.25, 0.08), cl, 0.03), ell((0.28, 0.95, -2.94), 0.05, M('gold', 0xF7C948, 0.2, 1.0), None, 8)]
        # Upper floors: shutters, balcony, flowers, washing
        for f in range(1, h):
            y = 2.9 * f + 1.35
            for x in (-2.2, 0, 2.2):
                parts += [box((x, y, -2.83), (0.52, 0.78, 0.07), tr_, 0.03), box((x, y, -2.88), (0.42, 0.67, 0.05), gl, 0.01), box((x, y, -2.93), (0.025, 0.67, 0.03), tr_, 0), box((x, y + 0.1, -2.93), (0.42, 0.025, 0.03), tr_, 0)]
                parts += both(lambda s: box((x + 0.74 * s, y, -2.88), (0.2, 0.76, 0.05), cl, 0.02))
                if (f + k) % 2 and x:
                    parts += flowers((x, y - 0.92, -3.02), 0.5, k)
            for s, z in ((-1, -1.1), (-1, 1.1), (1, -1.1), (1, 1.1)):
                parts += [box((3.63 * s, y, z), (0.07, 0.78, 0.52), tr_, 0.03), box((3.68 * s, y, z), (0.05, 0.67, 0.42), gl, 0.01), box((3.73 * s, y, z), (0.03, 0.67, 0.025), tr_, 0)]
                parts += both(lambda q: box((3.68 * s, y, z + 0.74 * q), (0.05, 0.76, 0.2), cl, 0.02))
            for x in (-1.8, 1.8):
                parts += [box((x, y, 2.83), (0.52, 0.78, 0.07), tr_, 0.03), box((x, y, 2.88), (0.42, 0.67, 0.05), gl, 0.01)] + both(lambda s: box((x + 0.74 * s, y, 2.88), (0.2, 0.76, 0.05), cl, 0.02))
        # A band of stone at each floor, and corners to match
        parts += [quoins(3.6, 2.8, 0, H - 0.1, tr_, 0.44, 0.62, 0.36), bricks_on(walls(3.6, H, 2.8), M(f'brick{k}', (0xD9876A, 0xC98A6E, 0xD69A5E)[k], 0.9), 7 + k), masonry(walls(3.75, 3.0, 2.95, -3.1), st, 0.5, 0.95, 0.05), masonry(walls(0.38, 1.8, 0.38, H + 1.0, (-1.9, 0, 0.7)), st, 0.25, 0.4, 0.04)] + [tube([(-1.9 + x, H + 2.9, 0.7), (-1.9 + x, H + 3.3, 0.7)], [0.14, 0.11], M('chimney pot', 0xC4683E, 0.8), 9, 1) for x in (-0.19, 0.19)]
        parts += [box((x, 2.9 * f + 1.35 + e, -2.9), (0.62, 0.06, 0.13), tr_, 0.02) for f in range(1, h) for x in (-2.2, 0, 2.2) for e in (0.86, -0.84)]
        parts += [box((x + 0.74 * q, 2.9 * f + 0.76 + 0.2 * i, -2.93), (0.15, 0.055, 0.03), cl, 0.015, rot(25, 0, 0), 1) for f in range(1, h) for x in (-2.2, 0, 2.2) for q in (-1, 1) for i in range(7)]
        parts += [box((0, 2.9 * f - 0.08, 0), (3.68, 0.09, 2.88), tr_, 0.03) for f in range(1, h)]
        y = 2.9 * (h - 1) + 0.42
        parts += [box((0, y, -3.35), (1.25, 0.08, 0.55), st, 0.03)] + [tube([(x, y, -3.85), (x, y + 0.85, -3.85)], 0.025, dark(), 5) for x in [-1.2 + 0.24 * j for j in range(11)]] + [tube([(-1.22, y + 0.87, -2.85), (-1.22, y + 0.87, -3.86), (1.22, y + 0.87, -3.86), (1.22, y + 0.87, -2.85)], 0.04, dark(), 6, 1)]
        G(f'shop{k}', parts, far=0.3, ao=1.8)
    iron = M('iron', 0x1F4C5C, 0.45, 0.4)
    # Lamp post with a hanging banner
    parts = [lathe([(0.34, -0.6), (0.34, 0.12), (0.2, 0.3), (0.11, 0.55), (0.075, 1.2), (0.065, 4.2), (0.1, 4.3), (0.001, 4.35)], iron, 'y', 16), tube([(0, 4.2, 0), (0, 4.75, -0.2), (0, 4.75, -0.75), (0, 4.5, -0.9)], 0.045, iron, 8, 5)]
    parts += [lathe([(0.05, 4.52), (0.3, 4.36), (0.34, 4.28), (0.001, 4.3)], iron, 'y', 18, (0, 0, -0.9)), ell((0, 4.16, -0.9), (0.2, 0.22, 0.2), lamp_glow('lamp', 0xFFE2A8, 4), None, 14), box((0, 3.3, 0.45), (0.02, 0.62, 0.32), M('banner', 0x1E9BC4, 0.8), 0.005), box((0, 3.3, 0.45), (0.025, 0.12, 0.2), tr_, 0.005), tube([(0, 3.95, 0), (0, 3.95, 0.8)], 0.025, iron, 6)]
    G('lamp', parts, far=0.35, ao=0.6)
    # Market stalls
    for k, (a, goods) in enumerate(((0xE94F37, (0xFF9F1C, 0xE8372C, 0x8AC926)), (0x2B9EB3, (0xFFD93D, 0xB5179E, 0xFF7B54)))):
        cl, wh = M(f'awning{k}', a, 0.8), M('canvas white', 0xFFFAF0, 0.8)
        parts = [tube([(x, -0.5, z), (x, 2.5 - 0.25 * (z < 0), z)], 0.06, wood, 7) for x in (-1.6, 1.6) for z in (-0.8, 0.8)] + awning((0, 2.65, 1.0), 3.8, 2.3, cl, wh, 9, 0.45)
        parts += [box((0, 0.78, -0.35), (1.65, 0.06, 0.62), wood, 0.02), box((0, 0.35, -0.85), (1.6, 0.4, 0.05), cl, 0.02)]
        for j in range(3):
            c = V((-1.05 + 1.05 * j, 0.95, -0.45))
            parts += [box(c, (0.44, 0.13, 0.4), wood, 0.02, rot(14, 0, 0))]
            parts += [ell(c + V((rr(-0.32, 0.32), 0.15 + rr(0, 0.12), rr(-0.28, 0.28))), rr(0.1, 0.14), M(f'goods{k}{j}', goods[j], 0.45), None, 8) for _ in range(12)]
        G(f'stall{k}', parts, far=0.3, ao=0.9)
    cr = M('crate', 0xB98A55, 0.85)
    def crate(c, s, yaw):
        q = rot(0, yaw, 0)
        o = [box(c, (s * 0.94, s * 0.94, s * 0.94), cr, 0.01, q)]
        for sx in (-1, 1):
            for y in (-1, 1):
                o += [box(V(c) + q @ V((0, y * s * 0.86, sx * s * 0.95)), (s, s * 0.14, s * 0.07), wood, 0.01, q), box(V(c) + q @ V((sx * s * 0.95, y * s * 0.86, 0)), (s * 0.07, s * 0.14, s), wood, 0.01, q)]
                o += [box(V(c) + q @ V((sx * s * 0.9, 0, y * s * 0.9)), (s * 0.1, s, s * 0.1), wood, 0.01, q)]
        fs = [(V(c) + q @ n * s * 0.94 - q @ u * s * 0.8, q @ r, q @ u, q @ n, s * 0.82, s * 1.6) for n, r, u in [(V((0, 0, z)), V((1, 0, 0)), V((0, 1, 0))) for z in (-1, 1)] + [(V((x, 0, 0)), V((0, 0, 1)), V((0, 1, 0))) for x in (-1, 1)] + [(V((0, 1, 0)), V((1, 0, 0)), V((0, 0, 1)))]]
        o += [battens(fs, cr, s * 0.4, s * 0.05, shades(0.8, 1.15))]
        for n, r, u in [(V((0, 0, z)), V((1, 0, 0)), V((0, 1, 0))) for z in (-1, 1)] + [(V((x, 0, 0)), V((0, 0, 1)), V((0, 1, 0))) for x in (-1, 1)]:
            f = Matrix((r, u, r.cross(u))).transposed()
            o += [box(V(c) + q @ n * s * 0.985, (s * 1.02, s * 0.1, s * 0.035), wood, 0.01, q @ f @ rot(0, 0, 42), 1)]
        return o
    def barrel(c, h=1.0):
        c, st_ = V(c), []
        for i in range(14):
            a = TAU * i / 14
            e, r = V((math.cos(a), 0, math.sin(a))), V((-math.sin(a), 0, math.cos(a)))
            for j in range(4):
                y0, y1 = h * j / 4, h * (j + 1) / 4
                ra, rb = [0.33 + 0.105 * math.sin(math.pi * y / h) for y in (y0, y1)]
                u = V((0, y1 - y0, 0)) + e * (rb - ra)
                st_.append((c + e * (ra + rb) / 2 * 0.985 + V((0, (y0 + y1) / 2, 0)), r, u.normalized(), e, (ra + rb) / 2 * math.sin(math.pi / 14) - 0.004, u.length / 2, 0.022, (0.82 + 0.3 * ((i * 7) % 5) / 5,) * 3))
        return [chips(st_, cr, 0.008), lathe([(0.001, 0), (0.33, 0), (0.43, 0.5 * h), (0.33, h), (0.28, h), (0.28, h - 0.05), (0.001, h - 0.05)], cr, 'y', 20, c)] + [torus(V(c) + V((0, y * h, 0)), r, 0.03, dark(), None, 20, 6) for y, r in ((0.2, 0.385), (0.8, 0.385))]
    G('crates', crate((-0.7, 0.55, 0), 0.55, 8) + crate((0.62, 0.45, 0.2), 0.45, -14) + crate((-0.5, 1.52, 0.1), 0.42, 30) + barrel((0.4, 0, -0.95)) + barrel((1.35, 0, -0.5), 0.9), far=0.3, ao=0.9)
    # Drying nets with floats, and lobster pots
    parts = [tube([(x, -0.4, 0), (x, 2.0, 0)], 0.06, wood, 7) for x in (-1.7, 0, 1.7)] + [tube([(-1.8, 1.95, 0), (1.8, 1.95, 0)], 0.05, wood, 7)]
    net = M('net', 0x3E8E86, 0.9)
    parts += [tube([(-1.7 + 3.4 * k / 16, 1.93, 0.03), (-1.7 + 3.4 * k / 16 + 0.1, 0.9, -0.25), (-1.7 + 3.4 * k / 16, 0.15, -0.5)], 0.014, net, 3, 3, cap=False) for k in range(17)]
    parts += [tube([(-1.7, y, z), (0, y - 0.12, z - 0.06), (1.7, y, z)], 0.014, net, 3, 4, cap=False) for y, z in ((1.7, 0), (1.42, -0.08), (1.14, -0.17), (0.86, -0.26), (0.58, -0.36), (0.3, -0.45))]
    parts += [ell((-1.6 + 0.53 * k, 0.2, -0.52), 0.12, M(f'float{k % 2}', (0xFF8A3D, 0xFFE9C4)[k % 2], 0.4), None, 9) for k in range(7)] + barrel((2.1, 0, 0.3), 0.85)
    G('nets', parts, far=0.4, ao=0.7)
    # One length of jetty, running out along -Z. The deck is at y = 0
    dk = M('deck plank', 0xB98F62, 0.85)
    parts = []
    for k in range(20):
        o = box((rr(-0.04, 0.04), -0.05, 3.9 - 0.39 * (k + 0.5)), (1.6 + rr(-0.05, 0.05), 0.05, 0.18), dk, 0.012)
        g = rr(0.78, 1.1)
        parts.append(tint(o, lambda p, n, c: (g, g * 0.98, g * 0.95)))
    parts += [box((x, -0.22, 0), (0.09, 0.12, 3.9), wood, 0.01) for x in (-1.3, 1.3)]
    parts += [tube([(x, -7, z), (x, 0.75, z)], [0.19, 0.16], wood, 10) for x in (-1.72, 1.72) for z in (-3.4, 0.5)] + [torus((x, 0.45, z), 0.19, 0.045, M('rope', 0xE2C48D, 0.95), None, 14, 6) for x in (-1.72, 1.72) for z in (-3.4, 0.5)]
    G('jetty', parts, far=0.35, ao=0.9)
    # Boats
    def hullof(m, L, W, H, y=0.0):
        h = loft([(-L, y + H * 1.15, 0.08, H * 0.35, 0), (-L * 0.72, y + H * 0.72, W * 0.55, H * 0.7, 0.15), (-L * 0.2, y + H * 0.5, W * 0.97, H * 0.78, 0.3), (L * 0.5, y + H * 0.52, W, H * 0.76, 0.35), (L * 0.95, y + H * 0.66, W * 0.8, H * 0.6, 0.45)], m, 28, 6)
        cut(h, box((0, y + H * 1.55, L * 0.05), (W * 0.84, H * 0.75, L * 0.82), M('deck', 0xB57B46, 0.6), 0.12), 30, 0.02)
        return h
    h = hullof(M('row hull', 0x2B9EB3, 0.4), 2.3, 0.85, 0.75, -0.1)
    tint(h, lambda p, n, c: lin(0xFFFFFF) if p.y > 0.5 else c)
    G('rowboat', [h] + [box((0, 0.42, z), (0.78, 0.04, 0.16), wood, 0.02) for z in (-0.9, 0.2, 1.1)] + both(lambda s: tube([(0.3 * s, 0.55, 0.9), (1.35 * s, 0.62, -0.4)], [0.03, 0.03], tr_, 6)) + both(lambda s: box((1.42 * s, 0.62, -0.5), (0.1, 0.02, 0.32), tr_, 0.02, rot(0, 40 * s, 0))), far=0.35, ao=0.8)
    h = hullof(M('trawl hull', 0xD94A36, 0.4), 4.6, 1.6, 1.7, -0.5)
    tint(h, lambda p, n, c: lin(0x24333D) if p.y < 0.15 else (lin(0xFFFFFF) if p.y > 1.0 else c))
    cb = M('cabin', 0xFBF6EA, 0.5)
    parts = [h, box((0, 1.7, -0.6), (0.95, 1.05, 1.1), cb, 0.12), box((0, 2.85, -0.65), (1.15, 0.09, 1.35), M('trawl hull', 0xD94A36, 0.4), 0.05), box((0, 2.05, -1.72), (0.72, 0.34, 0.04), gl, 0.05)] + both(lambda s: box((0.97 * s, 2.05, -0.75), (0.03, 0.32, 0.6), gl, 0.05))
    parts += [tube([(0, 2.8, 0.2), (0, 6.0, 0.4)], [0.09, 0.05], tr_, 8), tube([(0, 3.2, 0.3), (0, 4.9, 3.6)], 0.05, tr_, 7), tube([(0, 5.9, 0.4), (0, 4.9, 3.6)], 0.014, dark(), 4), tube([(0, 5.9, 0.4), (0, 1.5, -4.4)], 0.014, dark(), 4), tube([(0.6, 2.9, -0.2), (0.6, 3.6, -0.2)], 0.13, dark(), 12)]
    parts += both(lambda s: [torus((1.52 * s, 0.75, z), 0.24, 0.1, rubber(), rot(0, 0, 90), 16, 8) for z in (-1.4, 0.4, 2.2)]) + crate((0.2, 0.95, 2.5), 0.34, 12) + [ell((-0.55, 0.85, 2.0), 0.24, M('float0', 0xFF8A3D, 0.4), None, 12)]
    G('trawler', parts, far=0.3, ao=1.2)


def cliff_stone(o, mossy=2.0):
    """Colours here are weights for the game's ground textures: red sand, green grass, blue rock."""
    def f(p, n, c):
        g = smooth(0.5, 0.75, n.y + 0.35 * (fbm(p, 0.9) - 0.5)) * smooth(mossy, mossy + 1.5, p.y)
        return (0.0, g, 1 - g)
    return tint(o, f)


def rough(o, amp, k):
    """Push a skin about along its normals, with ledges."""
    for v in o.data.vertices:
        p = Ci @ v.co
        d = amp * (noise.fractal(p * k, 1, 2, 4) + 0.5 * math.sin(p.y * 2.3 + 2 * noise.noise(p * 0.3)))
        v.co += v.normal * d
    return angle_shade(o, 38)


def seaside():
    wood, tr_, rm = M('trunk', 0x7A5636, 0.9), M('house trim', 0xFFF8EC, 0.6), M('rock', 0xFFFFFF, 0.92)
    fol = M('foliage', 0xFFFFFF, 0.85)
    # Coral, kelp and what the tide leaves behind
    for k, (lo, hi) in enumerate(((0xE2476B, 0xFFA7A0), (0xF08A2E, 0xFFD98A), (0x8E4FD0, 0xE0B0FF))):
        R.seed(80 + k)
        cm = M('coral', 0xFFFFFF, 0.7)
        if k == 1:
            parts = [deform(ell((x, 0.25, z), (r, r * 0.75, r), cm, None, 22), lambda p: p + V((0, 0.05 * math.sin(p.x * 16) * math.sin(p.z * 16), 0))) for x, z, r in ((0, 0, 0.6), (0.75, 0.3, 0.4), (-0.55, 0.45, 0.35))]
        else:
            parts = []
            def grow(p, d, L, r, n):
                q = p + d * L
                parts.append(tube([p, p + d * L * 0.5 + V((rr(-0.04, 0.04), 0, rr(-0.04, 0.04))), q], [r, r * 0.9, r * 0.8], cm, 7, 2))
                if n:
                    for _ in range(3):
                        grow(q, (d + V((rr(-0.8, 0.8), rr(0, 0.5), rr(-0.8, 0.8)))).normalized(), L * 0.76, r * 0.74, n - 1)
            for _ in range(3):
                grow(V((rr(-0.2, 0.2), -0.1, rr(-0.2, 0.2))), V((rr(-0.5, 0.5), 1, rr(-0.5, 0.5))).normalized(), 0.42, 0.1, 2)
        for o in parts:
            tint(o, lambda p, n, c: mixc(lin(lo), lin(hi), smooth(0.05, 1.1, p.y)))
        G(f'coral{k}', parts, far=0.3, ao=0.5)
    lf, parts = M('kelp leaf', 0xFFFFFF, 0.5), []
    for k in range(9):
        a = k * 2.4
        parts.append(leafblade((0.18 * math.cos(a), -0.1, 0.18 * math.sin(a)), V((math.cos(a), 0, math.sin(a))), rr(0.7, 1.3), 0.16, 0.3, lf, 1.6, col=(0x2C6B45, 0x8FBF4A), swayk=0.25))
    G('kelp', [o for q in parts for o in (q if isinstance(q, list) else [q])], far=0.5, ao=0.4)
    st = M('starfish', 0xFF7F4D, 0.7)
    parts = [tube([(0, 0.06, 0), (0.24 * math.cos(a), 0.05, 0.24 * math.sin(a)), (0.5 * math.cos(a + 0.1), 0.02, 0.5 * math.sin(a + 0.1))], [0.14, 0.1, 0.035], st, 8, 3, flat=0.55) for a in [TAU * k / 5 for k in range(5)]]
    parts += [ell((r * math.cos(a), 0.11 - r * 0.1, r * math.sin(a)), 0.025, M('house trim', 0xFFF8EC, 0.6), None, 6) for a in [TAU * k / 5 for k in range(5)] for r in (0.12, 0.24, 0.36)]
    G('starfish', parts, ao=0.2)
    sc = M('shell', 0xFFE1D0, 0.4)
    vs, n = [], 26
    for i in range(9):
        for j in range(n + 1):
            u, a = i / 8, math.pi * (0.08 + 0.84 * j / n)
            r = 0.42 * u
            vs.append((r * math.cos(a), 0.13 * math.sin(math.pi * min(1, u * 0.95 + 0.05)) + 0.02 + 0.016 * u * math.cos(a * 26), r * math.sin(a) - 0.2))
    o = mk(vs, [(i * (n + 1) + j, i * (n + 1) + j + 1, (i + 1) * (n + 1) + j + 1, (i + 1) * (n + 1) + j) for i in range(8) for j in range(n)], sc)
    mod(o, 'SOLIDIFY', thickness=0.02); bake(o); fix(o)
    tint(o, lambda p, n, c: mixc((1, 1, 1), lin(0xFF8E7A), 0.5 + 0.5 * math.sin(math.hypot(p.x, p.z + 0.2) * 40)))
    G('shell', [o], ao=0.1)
    # The wreck: a broken hull with ribs showing
    old, pale = M('old wood', 0x6B4C34, 0.95), M('old wood pale', 0x8D6B4B, 0.95)
    parts = []
    for k in range(13):
        z = -8 + k * 1.25
        w = 3.3 * (1 - max(0, (-z - 2) / 7.5) ** 2) * (1 - 0.25 * max(0, z / 8))
        h = 4.4 + 0.10 * z * z * 0.25
        for s in (-1, 1):
            q = 1 if (k + (s > 0)) % 4 else 0.55
            parts.append(tube([(0, -1, z), (s * w * 0.8, -0.3, z), (s * w, 1.8, z), (s * w * 0.94, h * q, z)], [0.2, 0.2, 0.17, 0.12], old, 7, 3))
    for j in range(8):
        for s in (-1, 1):
            y = 0.2 + j * 0.52
            z1 = 6.5 if (j * 3 + (s > 0)) % 5 else 1.5
            pts = []
            for i in range(9):
                z = -8 + (z1 + 8) * i / 8
                w = 3.3 * (1 - max(0, (-z - 2) / 7.5) ** 2) * (1 - 0.25 * max(0, z / 8))
                pts.append((s * (w * min(1, 0.82 + 0.1 * y) + 0.14), y + 0.02 * z * z, z))
            parts.append(tube(pts, 0.27, (old, pale)[j % 2], 6, 2, flat=0.3))
    parts += [tube([(0, 0, -0.5), (0.5, 10.5, 1.2)], [0.32, 0.18], pale, 10), tube([(-3.4, 7.6, 0.4), (3.8, 8.4, 1.0)], 0.13, old, 8), tube([(0, -0.8, -7.2), (0, 1.5, -8.4), (0, 4.4, -12.5)], [0.26, 0.24, 0.1], pale, 8), tube([(0, -0.9, -8.6), (0, -0.9, 7.4)], 0.3, old, 8)]
    sm = M('torn sail', 0xEFE3C8, 0.9)
    vs = [(-3.0 + 6.4 * i / 8, 7.7 + 0.09 * i - (4.6 - 2.2 * abs(math.sin(i * 2.1))) * j / 6, 0.7 + 0.8 * math.sin(math.pi * j / 6)) for j in range(7) for i in range(9)]
    o = mk(vs, [(j * 9 + i, j * 9 + i + 1, (j + 1) * 9 + i + 1, (j + 1) * 9 + i) for j in range(6) for i in range(8) if (i * 5 + j * 3) % 11 > 1], sm)
    mod(o, 'SOLIDIFY', thickness=0.03); bake(o)
    parts += [fix(o)]
    G('wreck', parts, far=0.3, ao=3)
    # Dolphin, nose towards -Z
    db = M('dolphin', 0xFFFFFF, 0.25)
    b = loft([(-1.55, 0.02, 0.06, 0.05, 0), (-1.25, 0.0, 0.10, 0.08, 0), (-1.05, 0.05, 0.22, 0.24, 0), (-0.5, 0.06, 0.34, 0.38, 0), (0.2, 0.05, 0.32, 0.36, 0), (0.9, 0.05, 0.17, 0.2, 0), (1.4, 0.08, 0.06, 0.08, 0)], db, 24, 5)
    parts = [b, plate([(0, 0), (0.42, 0), (0.62, 0.42), (0.5, 0.44)], 0.07, db, rot(0, -90, 0), (0, 0.38, -0.25), 0.02)]
    parts += both(lambda s: plate([(0, 0), (0.3, 0), (0.34, 0.62), (0.22, 0.6)], 0.06, db, rot(0, -90, -120 * s), (0.25 * s, -0.1, -0.6), 0.02))
    parts += both(lambda s: plate([(0, 0), (0.55 * s, 0.32), (0.5 * s, 0.48), (0, 0.2)], 0.05, db, rot(90, 0, 0), (0, 0.09, 1.3), 0.02))
    for o in parts:
        tint(o, lambda p, n, c: mixc(lin(0x4E7FA8), lin(0xEAF3F7), smooth(0.05, -0.18, p.y + 0.1 * p.z)))
    parts += both(lambda s: ell((0.24 * s, 0.08, -1.0), 0.035, black(), None, 8))
    G('dolphin', parts, ao=0.4)
    # Channel buoy, its waterline at y = 0
    rd = M('light red', 0xD93A2B, 0.6)
    G('buoy', [lathe([(0.001, -0.5), (0.5, -0.45), (0.75, 0), (0.72, 0.25), (0.35, 0.5), (0.16, 1.7), (0.001, 1.72)], rd, 'y', 22), lathe([(0.56, 0.36), (0.46, 0.46), (0.29, 0.86), (0.25, 0.84), (0.42, 0.4)], white(), 'y', 22, closed=True), ell((0, 1.86, 0), 0.17, lamp_glow('buoy lamp', 0xFFD23F, 6), None, 12)], far=0.4, ao=0.5)
    # A fork in the road
    y, bl = M('sign yellow', 0xFFC93A, 0.5), M('sign blue', 0x1E9BC4, 0.5)
    parts = [tube([(0, -1, 0), (0, 4.3, 0)], 0.13, wood, 10), plate([(0.1, -0.32), (1.75, -0.32), (2.2, 0), (1.75, 0.32), (0.1, 0.32)], 0.1, y, rot(0, 0, -8), (0, 3.7, 0.12), 0.03), plate([(-0.1, -0.32), (-1.75, -0.32), (-2.2, 0), (-1.75, 0.32), (-0.1, 0.32)], 0.1, bl, rot(0, 0, 8), (0, 2.85, 0.12), 0.03)]
    parts += [tube([(0.5 + 0.28 * j, 3.6 - 0.05 * j + 0.1 * math.sin(j * 2.1), 0.2) for j in range(5)], 0.045, tr_, 6, 4)] + [box((-0.55 - 0.3 * j, 2.92 + 0.045 * j, 0.2), (0.1, 0.17, 0.02), tr_, 0.01, rot(0, 0, 8)) for j in range(4)]
    parts += [torus((0, 0.35 + 0.42 * j, 0), 0.52, 0.22, rubber() if j % 2 else tr_, None, 22, 10) for j in range(3)]
    G('signpost', parts, far=0.4, ao=0.8)
    # Thatched beach bar
    th = M('thatch', 0xFFFFFF, 0.95)
    parts = [tube([(x, -0.6, z), (x, 2.7, z)], 0.1, wood, 8) for x in (-1.9, 1.9) for z in (-1.3, 1.3)]
    for j in range(4):
        r0, y0 = 3.2 - 0.72 * j, 2.5 + 0.55 * j
        o = lathe([(r0, y0), (r0 - 0.95, y0 + 0.72), (r0 - 1.0, y0 + 0.62), (r0 - 0.15, y0 - 0.08)], th, 'y', 44, closed=True)
        deform(o, lambda p: p + V((0, 0.09 * math.sin(math.atan2(p.z, p.x) * 22) * (p.y < y0 + 0.15), 0)))
        parts.append(tint(o, lambda p, n, c: mixc(lin(0xB98B45), lin(0xEBCB84), fbm(V((math.atan2(p.z, p.x) * 9, p.y * 0.6, 0)), 1.6))))
    parts += [box((0, 0.5, -1.35), (1.95, 0.5, 0.12), wood, 0.03), box((0, 1.06, -1.45), (2.2, 0.06, 0.34), M('crate', 0xB98A55, 0.85), 0.03), box((0, 1.5, 1.3), (1.9, 1.3, 0.05), M('crate', 0xB98A55, 0.85), 0.02)]
    parts += [box((0, y, 1.12), (1.7, 0.04, 0.16), wood, 0.01) for y in (1.3, 1.9)] + [lathe([(0.001, 0), (0.07, 0), (0.07, 0.24), (0.028, 0.32), (0.028, 0.42), (0.001, 0.42)], M(f'bottle{j % 4}', (0x3BB273, 0xE94F37, 0xFFC93A, 0x4DA8DA)[j % 4], 0.12), 'y', 10, (-1.5 + 0.25 * j, 1.34 if j % 2 else 1.94, 1.1)) for j in range(13)]
    parts += [q for x in (-1.3, 0, 1.3) for q in (lathe([(0.24, 0.72), (0.24, 0.8), (0.001, 0.8)], M('awning0', 0xE94F37, 0.8), 'y', 14, (x, 0, -2.2)), tube([(x, -0.2, -2.2), (x, 0.74, -2.2)], 0.05, wood, 7))]
    parts += [ell((-1.9 + 3.8 * j / 10, 2.42 - 0.25 * math.sin(math.pi * j / 10), -1.55), 0.09, lamp_glow(f'bulb{j % 3}', (0xFF5A7A, 0xFFD23F, 0x4DE0FF)[j % 3], 5), None, 7) for j in range(11)]
    parts += [tube([(-1.9 + 3.8 * j / 10, 2.47 - 0.25 * math.sin(math.pi * j / 10), -1.55) for j in range(11)], 0.02, dark(), 5, 2)] + both(lambda s: tube([(1.9 * s, 2.47, -1.55), (1.9 * s, 2.5, -1.3)], 0.03, dark(), 5))
    parts += [lathe([(0.12, 1.12), (0.2, 1.32), (0.17, 1.32), (0.001, 1.16)], M('coconut', 0x5E3A1E, 0.6), 'y', 12, (x, 0, -1.5)) for x in (-0.7, 0.9)]
    G('tikibar', parts, far=0.3, ao=1.4)
    # Surfboards in a rack
    parts = [tube([(-1.7, 0.7, 0), (1.7, 0.7, 0)], 0.06, wood, 7), tube([(-1.7, 1.5, 0.12), (1.7, 1.5, 0.12)], 0.06, wood, 7)] + [tube([(x, -0.5, 0.3), (x, 1.7, 0.1)], 0.07, wood, 7) for x in (-1.7, 1.7)]
    for j, (a, b) in enumerate(((0xFF6B4A, 0xFFFFFF), (0x29B6CE, 0xFFE066), (0xFFD23F, 0xE94F37), (0xFFFFFF, 0x7B5CD6), (0x57C785, 0xFFFFFF))):
        o = deform(ell((0, 0, 0), (0.27, 1.25, 0.05), M(f'board{j}', 0xFFFFFF, 0.2), None, 24), lambda p: V((p.x * (1 - 0.18 * p.y), p.y, p.z + 0.06 * p.y * p.y)))
        tint(o, lambda p, n, c: lin(b) if abs(p.x) < 0.05 or abs(p.y + 0.3 - 0.5 * abs(p.x)) < 0.13 else lin(a))
        deform(o, lambda p: rot(9, 0, 0) @ p + V((-1.3 + 0.65 * j, 1.18, -0.02)))
        parts.append(o)
    G('boards', parts, far=0.35, ao=0.7)
    # Lifeguard tower
    rd, wh = M('light red', 0xD93A2B, 0.6), M('canvas white', 0xFFFAF0, 0.8)
    parts = [tube([(1.5 * x, -0.8, 1.3 * z), (1.1 * x, 2.2, 0.95 * z)], 0.09, wh, 8) for x in (-1, 1) for z in (-1, 1)] + [box((0, 2.25, 0), (1.6, 0.08, 1.5), wood, 0.02), box((0, 3.2, 0.25), (1.1, 0.9, 0.85), wh, 0.04), box((0, 3.35, -0.62), (0.8, 0.45, 0.04), glass_(), 0.03)]
    parts += [plate([(-1.55, 0), (0, 0.75), (1.55, 0), (1.5, -0.12), (0, 0.6), (-1.5, -0.12)], 2.7, rd, None, (0, 4.1, 0.05), 0.03), box((0, 2.75, -0.66), (0.95, 0.1, 0.04), rd, 0.01)]
    parts += [tube([(x, 2.3, -1.4), (x, 3.0, -1.4)], 0.035, wh, 6) for x in (-1.5, -0.75, 0, 0.75, 1.5)] + [tube([(-1.5, 3.0, -1.4), (1.5, 3.0, -1.4)], 0.045, wh, 6), box((1.15, 0.85, -1.9), (0.42, 0.04, 1.75), wood, 0.01, rot(-48, 0, 0)), torus((-1.13, 3.2, -0.2), 0.3, 0.09, rd, rot(0, 0, 90), 20, 8), tube([(0.9, 4.2, 0.6), (0.9, 6.0, 0.6)], 0.035, wh, 6), plate([(0, 0), (1.0, 0.12), (1.0, 0.62), (0, 0.55)], 0.03, M('sign yellow', 0xFFC93A, 0.5), None, (0.92, 5.35, 0.6), 0)]
    G('tower', parts, far=0.35, ao=1)
    # Sandcastle
    sd = M('sand', 0xE2BE82, 0.95)
    parts = [deform(ell((0, -0.1, 0), (1.7, 0.4, 1.5), sd, None, 20), lambda p: p + V((0, 0.08 * fbm(p, 2), 0)))]
    for x, z, r, h in ((-0.85, -0.6, 0.27, 0.8), (0.85, -0.6, 0.27, 0.8), (-0.85, 0.65, 0.27, 0.8), (0.85, 0.65, 0.27, 0.8), (0, 0.05, 0.42, 1.25)):
        parts += [lathe([(r * 1.12, 0.1), (r, h), (r * 1.12, h), (r * 1.12, h + 0.12), (0.001, h + 0.12)], sd, 'y', 18, (x, 0, z))] + [box((x + r * math.cos(a), h + 0.17, z + r * math.sin(a)), (0.05, 0.06, 0.05), sd, 0.01) for a in [TAU * j / 7 for j in range(7)]]
    parts += [box((0, 0.35, -0.62), (0.8, 0.28, 0.1), sd, 0.03), box((-0.85, 0.35, 0), (0.1, 0.28, 0.6), sd, 0.03), box((0.85, 0.35, 0), (0.1, 0.28, 0.6), sd, 0.03), ell((0, 0.28, -0.73), (0.17, 0.26, 0.05), wood, None, 12), tube([(0, 1.3, 0.05), (0, 1.95, 0.05)], 0.02, wood, 5), plate([(0, 0), (0.36, 0.12), (0, 0.25)], 0.02, M('light red', 0xD93A2B, 0.6), None, (0.02, 1.68, 0.05), 0)]
    parts += [lathe([(0.001, 0), (0.2, 0), (0.27, 0.42), (0.24, 0.42), (0.18, 0.05), (0.001, 0.05)], M('trawl hull', 0xD94A36, 0.4), 'y', 16, (1.9, 0.0, -0.8)), tube([(1.66, 0.4, -0.8), (1.9, 0.68, -0.8), (2.14, 0.4, -0.8)], 0.018, white(), 5, 5)]
    G('castle', parts, far=0.35, ao=0.7)
    # Gull, wings out
    gw, gg = M('gull white', 0xFFFFFF, 0.6), M('gull grey', 0x9FB2C2, 0.7)
    parts = [loft([(-0.5, 0.07, 0.03, 0.03, 0), (-0.36, 0.07, 0.10, 0.10, 0), (-0.1, 0, 0.13, 0.13, 0), (0.25, 0, 0.09, 0.09, 0), (0.5, 0.03, 0.09, 0.02, 0)], gw, 14, 4), tube([(0, 0.06, -0.47), (0, 0.04, -0.62)], [0.035, 0.012], M('beak', 0xFFB020, 0.5), 6)]
    def wing(s):
        pts = [(0, 0.04), (0.45, 0.22), (0.95, 0.16), (1.4, -0.02)]
        vs = []
        for i, (x, y) in enumerate(pts):
            c = 0.2 - 0.045 * i
            z = -0.06 + 0.02 * i * i
            vs += [(s * x, y, z - c), (s * x, y + 0.025, z), (s * x, y, z + c * 1.1)]
        o = mk(vs, [(i * 3 + j, i * 3 + j + 1, i * 3 + j + 4, i * 3 + j + 3) for i in range(3) for j in range(2)], gg)
        tint(o, lambda p, n, c: lin(0x2A2E36) if abs(p.x) > 1.2 else c)
        mod(o, 'SOLIDIFY', thickness=0.02); bake(o)
        return fix(o)
    G('gull', parts + both(wing) + both(lambda s: ell((0.08 * s, 0.11, -0.4), 0.017, black(), None, 6)), ao=0)


def glass_(): return M('glass', 0x16222E, 0.05, 0.2)


# ---- canyon ------------------------------------------------------------------

BANDS = [0xA8492C, 0xD98B5A, 0x8C3B2A, 0xE8B98C, 0xBF5F36, 0xF2D0A6]


def strata(o, k=0.5, j=0.25):
    b = [lin(c) for c in BANDS]
    def f(p, n, c):
        w = p.y * k + 40 + j * noise.noise(p * 0.5)
        i = int(w)
        return mixc(b[i % 6], b[(i + 1) % 6], smooth(0.72, 1, w - i))
    return tint(o, f)


def canyon():
    cg, rm, wood = M('cactus', 0xFFFFFF, 0.7), M('rock', 0xFFFFFF, 0.92), M('old wood', 0x8A5A36, 0.9)
    for v in range(3):
        g, h = lin((0x4F8A4B, 0x639E52, 0x47803F)[v]), 3.4 + v
        def flute(o, c0):
            deform(o, lambda p: p)
            return tint(o, lambda p, n, c: tuple(a * (1.12 - 0.04 * p.y + (0.22 if math.cos(12 * math.atan2(n.z, n.x)) > 0 else -0.22)) for a in g))
        parts = [flute(tube([(0, -0.5, 0), (0, h * 0.5, 0), (0, h, 0)], [0.34, 0.42, 0.33], cg, 24, 4), 0)]
        for d, y, l, z in ((1, 0.40, 1.5, 0.1), (-1, 0.55, 1.0, -0.1)) + (((0.1, 0.62, 0.8, 1),) if v == 2 else ()):
            y *= h
            parts.append(flute(tube([(0.2 * d, y, 0.2 * z), (0.85 * d, y + 0.1, 0.85 * z if v == 2 and z == 1 else 0), (1.02 * d, y + 0.5, 0.95 * z if v == 2 and z == 1 else 0), (1.05 * d, y + l, 0.98 * z if v == 2 and z == 1 else 0)], [0.2, 0.25, 0.26, 0.22], cg, 20, 4), 0))
        parts += [ell((0.14 * math.cos(k * 1.256), h + 0.34, 0.14 * math.sin(k * 1.256)), (0.13, 0.07, 0.13), M('cactus bloom', 0xF25C8A, 0.6), None, 8) for k in range(5)]
        G(f'cactus{v}', parts, far=0.3)
    for v in range(2):
        h = 13 + 4 * v
        prof = [(1.9, -1.5)] + [((1.7 - 0.055 * i + 0.5 * noise.noise(V((i * 0.9, v * 9, 0))) + (0.75 if i in (11, 12) else 0)), i * h / 14) for i in range(14)] + [(0.7, h), (0.001, h + 0.25)]
        o = lathe(prof, rm, 'y', 24)
        mod(o, 'SUBSURF', levels=1); bake(o)
        deform(o, lambda p: p + V((noise.noise(p * 0.45), 0, noise.noise(p * 0.45 + V((9, 9, 9))))) * 0.6)
        G(f'hoodoo{v}', [strata(o, 0.75)], far=0.25, ao=2)
    # Arch spanning the road: 2 wide at unit half-width 14
    pts = [(-math.cos(math.pi * k / 10) * 15.5, math.sin(math.pi * k / 10) ** 0.7 * 15 - 3, 1.2 * math.sin(k * 1.3)) for k in range(11)]
    o = tube(pts, [5.2, 4.2, 3.4, 2.9, 2.5, 2.3, 2.6, 3.0, 3.6, 4.4, 5.6], rm, 22, 5, cap=False)
    mod(o, 'SUBSURF', levels=1); bake(o)
    def carve(p):
        d = V((p.x, p.y - 2, p.z * 2)).normalized()
        w = p.y * 0.55
        return p + d * (1.5 * noise.noise(p * 0.22) + 0.6 * noise.noise(p * 0.7) + 0.35 * abs((w % 1) - 0.5))
    G('arch', [strata(angle_shade(deform(o, carve), 40), 0.55)], far=0.3, ao=4)
    # Mine: headframe, tower, cart
    st = M('iron', 0x6A4A3C, 0.6, 0.6)
    parts = []
    for s in (-1, 1):
        for z in (-1, 1):
            parts.append(tube([(2.4 * s, -1, 2.4 * z), (0.9 * s, 11, 0.9 * z)], 0.2, wood, 6))
        for k in range(4):
            y, r = 0.6 + 2.6 * k, 2.2 - 0.33 * k
            parts += [tube([(-r, y, r * s), (r, y, r * s)], 0.11, wood, 5), tube([(r * s, y, -r), (r * s, y, r)], 0.11, wood, 5), tube([(-r, y, r * s), (r - 0.3, y + 2.6, (r - 0.3) * s)], 0.08, wood, 5)]
    parts += [box((0, 11.1, 0), (1.5, 0.12, 1.5), wood, 0.04), torus((0, 12.6, 0), 1.25, 0.1, st, rot(0, 0, 90), 32, 8), tube([(-0.5, 12.6, 0), (0.5, 12.6, 0)], 0.12, st, 8), box((0, 0.2, 4.2), (2.0, 2.2, 2.2), wood, 0.08), plate([(-2.6, 0), (0, 1.4), (2.6, 0), (2.4, -0.15), (0, 1.15), (-2.4, -0.15)], 5.0, M('tin', 0x9C5A3C, 0.5, 0.6), None, (0, 2.4, 4.2), 0.02)]
    parts += [tube([V((0, 12.6, 0)), rot(k * 45, 0, 0) @ V((0, 1.25, 0)) + V((0, 12.6, 0))], 0.045, st, 5) for k in range(8)] + both(lambda s: tube([(0.7 * s, 11, -0.4), (0.4 * s, 12.6, 0)], 0.1, wood, 6))
    parts += [battens(walls(2.0, 4.4, 2.2, -2.0, (0, 0, 4.2)), wood, 0.42, 0.06)] + pitched(2.0, 1.08, 2.2, 0.62, 2.76, M('tin', 0x9C5A3C, 0.5, 0.6), (0, 0, 4.2), 5, 0.5, 0.5, round_=0.0, trim=wood) + door((0.0, -0.1, 1.98), 0.55, 1.0, M('shed door', 0x5E3E28, 0.9), wood)
    G('mine', parts, far=0.35, ao=2)
    # Windmill: tower and rotor
    parts = [tube([(1.5 * a, -1, 1.5 * b), (0.35 * a, 10, 0.35 * b)], 0.1, wood, 5) for a in (-1, 1) for b in (-1, 1)]
    for k in range(4):
        y, r = 1 + 2.2 * k, 1.28 - 0.23 * k
        parts += [tube([(r * a, y, r * b), (r * c, y, r * d)], 0.055, wood, 5) for a, b, c, d in ((-1, -1, 1, -1), (1, -1, 1, 1), (1, 1, -1, 1), (-1, 1, -1, -1))]
        parts += [tube([(-r, y, -r), (r - 0.23, y + 2.2, -r + 0.23)], 0.04, wood, 4), tube([(r, y, r), (-r + 0.23, y + 2.2, r - 0.23)], 0.04, wood, 4)]
    tn = M('tin', 0x9C5A3C, 0.5, 0.6)
    parts += [box((0, 10.3, 0.2), (0.25, 0.25, 0.7), st, 0.08), plate([(0.8, -0.1), (2.6, -0.7), (2.8, 0.0), (2.6, 0.7), (0.8, 0.1)], 0.04, tn, rot(0, -90, 0), (0, 10.3, 0), 0.01), lathe([(1.5, -1.0), (1.5, 1.1), (1.4, 1.1), (1.35, 0.8), (0.001, 0.8)], wood, 'y', 24, (3.2, 0, 0))]
    G('windmill', parts, far=0.35)
    parts = [box(rot(0, 0, 20 * k) @ V((1.35, 0, 0)), (0.75, 0.16, 0.02), tn, 0.01, rot(0, 0, 20 * k) @ rot(28, 0, 0), 1, (1, 1)) for k in range(18)] + [torus((0, 0, 0), 1.95, 0.04, st, rot(90, 0, 0), 36, 6), torus((0, 0, 0), 0.75, 0.04, st, rot(90, 0, 0), 28, 6), ell((0, 0, 0), 0.2, st, None, 12)] + [tube([rot(0, 0, 60 * k) @ V((x, 0, 0)) for x in (-1.95, 1.95)], 0.035, st, 6, 1) for k in range(3)]
    G('windmill.rotor', parts, far=0.4, ao=0)
    # Steam train, runs on a trestle
    bk, rd, br = M('loco', 0x23262F, 0.35, 0.4), M('loco red', 0xC8321F, 0.4), M('brass', 0xE8B64A, 0.25, 1.0)
    p = [lathe([(0.001, -3.6), (0.95, -3.6), (1.0, -3.4), (1.0, 1.0), (0.001, 1.0)], bk, 'z', 32, (0, 2.1, 0)), torus((0, 2.1, -3.55), 0.95, 0.07, br, rot(90, 0, 0), 32, 6), ell((0, 2.1, -3.62), (0.5, 0.5, 0.1), rd, None, 16)]
    p += [torus((0, 2.1, z), 1.0, 0.05, br, rot(90, 0, 0), 32, 6) for z in (-2.2, -0.8, 0.6)] + [lathe([(0.34, 0), (0.28, 0.6), (0.3, 1.1), (0.62, 1.7), (0.55, 1.9), (0.3, 1.8), (0.001, 1.5)], bk, 'y', 20, (0, 3.0, -2.8)), lathe([(0.42, 0), (0.42, 0.35), (0.3, 0.6), (0.001, 0.7)], br, 'y', 18, (0, 3.0, -1.2))]
    p += [box((0, 2.7, 2.0), (1.25, 1.5, 1.0), rd, 0.08), box((0, 4.35, 1.9), (1.5, 0.12, 1.4), bk, 0.08), box((0, 1.0, -0.6), (0.9, 0.2, 3.6), bk, 0.05), lathe([(0.001, 0.3), (0.2, 0.25), (0.24, 0)], lamp_glow('beacon', 0xFFE9A8, 8), 'z', 14, (0, 3.4, -3.5), rot(0, 180, 0))]
    p += both(lambda s: [box((1.27 * s, 3.2, 2.0), (0.03, 0.5, 0.55), lamp_glow('warm window', 0xFFD79A, 1.2), 0.02)] + [lathe([(0.001, 0.09), (0.12, 0.09), (0.5, 0.05), (r, 0.09), (r, -0.09), (0.001, -0.09)], rd, 'x', 20, (0.95 * s, r, z)) for z, r in ((-2.9, 0.45), (-1.9, 0.45), (-0.5, 0.75), (1.1, 0.75), (2.5, 0.75))] + [tube([(1.08 * s, 0.75, -0.5), (1.08 * s, 0.75, 2.5)], 0.07, br, 6)])
    p += [plate([(-1.2, 0.05), (-0.5, 1.0), (0.5, 1.0), (1.2, 0.05)], 0.9, rd, rot(-22, 0, 0), (0, 0.2, -3.9), 0.05)]
    p += [ell((1.0 * math.cos(a), 2.1 + 1.0 * math.sin(a), z), 0.035, br, None, 5) for z in (-3.1, -0.1) for a in [TAU * k / 18 for k in range(18)]] + [box((0, 4.52, 1.9), (1.35, 0.08, 1.25), bk, 0.06), tube([(0, 3.05, -2.0), (0, 3.3, -2.0), (0, 3.38, -2.0)], [0.16, 0.16, 0.05], br, 12, 1), tube([(0, 3.36, -2.0), (0, 3.55, -2.0)], 0.03, br, 6, 1), torus((0, 2.1, -3.7), 0.62, 0.03, br, rot(90, 0, 0), 24, 5)]
    p += both(lambda s: [tube([(0.75 * s, 2.85, -3.4), (0.75 * s, 2.85, 0.9)], 0.04, br, 6, 1), box((1.05 * s, 1.35, -0.6), (0.22, 0.05, 3.2), rd, 0.02), box((1.28 * s, 3.2, 2.0), (0.05, 0.62, 0.07), br, 0.01), box((1.28 * s, 2.55, 2.0), (0.04, 0.06, 0.72), br, 0.01), box((1.28 * s, 3.82, 2.0), (0.04, 0.06, 0.72), br, 0.01), box((1.28 * s, 1.95, 2.0), (0.02, 0.4, 0.75), M('loco red dark', 0x96210F, 0.45), 0.02), box((0.62 * s, 3.3, 0.97), (0.36, 0.42, 0.04), glass_(), 0.03)] + [ell((1.04 * s, r, z), 0.11, br, None, 8) for z, r in ((-2.9, 0.45), (-1.9, 0.45), (-0.5, 0.75), (1.1, 0.75), (2.5, 0.75))] + [box((0.99 * s, r, z), (0.06, r * 0.86, 0.045), M('loco red dark', 0x96210F, 0.45), 0.01, rot(a, 0, 0), 1) for z, r in ((-0.5, 0.75), (1.1, 0.75), (2.5, 0.75)) for a in (0, 60, 120)] + [tube([(0.45 * s * q, 0.12, -4.35 + 0.1 * q), (0.2 * s * q, 0.95, -4.1)], 0.045, rd, 5, 1) for q in (0.5, 1.2, 1.9)])
    G('train', p, far=0.35, ao=1)
    p = [box((0, 1.0, 0), (1.15, 0.2, 2.6), bk, 0.05), box((0, 1.9, 0), (1.25, 0.8, 2.6), wood, 0.05), deform(rock((0, 2.6, 0), (1.0, 0.55, 2.3), M('ore', 0xD8A23A, 0.35, 0.6), 4, 18), lambda q: V((max(-1.12, min(1.12, q.x)), max(1.8, q.y), max(-2.45, min(2.45, q.z)))))] + both(lambda s: [lathe([(0.001, 0.09), (0.45, 0.09), (0.45, -0.09), (0.001, -0.09)], rd, 'x', 18, (0.95 * s, 0.45, z)) for z in (-1.7, 1.7)] + [box((1.27 * s, 1.9, z), (0.04, 0.85, 0.1), st, 0.02) for z in (-2, 0, 2)])
    p += [siding(walls(1.25, 1.6, 2.6, 1.1), wood, 0.32, 0.05, shades(0.75, 1.15))] + both(lambda s: [box((1.29 * s, 2.72, 0), (0.07, 0.06, 2.66), st, 0.02), box((0, 2.72, 2.64 * s), (1.32, 0.06, 0.07), st, 0.02)] + [ell((1.33 * s, 1.3 + 0.6 * j, z), 0.05, st, None, 6) for z in (-2, 0, 2) for j in range(3)] + [ell((1.06 * s, 0.45, z), 0.1, st, None, 8) for z in (-1.7, 1.7)])
    G('wagon', p, far=0.35, ao=1)
    # Trestle section, 8 m long along Z, deck top at y = 0
    p = [box((0, -0.28, 0), (1.7, 0.14, 4), wood, 0.03), box((0.8, -0.05, 0), (0.06, 0.07, 4), steel(), 0.01), box((-0.8, -0.05, 0), (0.06, 0.07, 4), steel(), 0.01)] + [box((0, -0.12, -3.6 + 0.8 * k), (1.5, 0.07, 0.14), wood, 0.02) for k in range(10)]
    p += both(lambda s: [tube([(1.3 * s, -0.4, 0), (3.6 * s, -26, 0)], 0.2, wood, 6)] + [tube([((1.3 + 0.09 * y) * -s, -0.4 - y, 0), ((1.3 + 0.09 * (y + 6)) * s, -6.4 - y, 0)], 0.1, wood, 5) for y in (0, 6, 12, 18)]) + [tube([(-1.4 - 0.09 * y, -y, 0), (1.4 + 0.09 * y, -y, 0)], 0.12, wood, 5) for y in (6, 12, 18)] + [tube([(1.6 * s, -4, 0), (1.3 * s, -0.4, 4 * t)], 0.1, wood, 5) for s in (-1, 1) for t in (-1, 1)]
    G('trestle', p, far=0.4, ao=1.5)
    p = [strata(rock((0, 1.0, 0), (2.2, 2.9, 2.2), rm, 5.3, 28), 1.9)] + [strata(rock((1.3, 0.4, 1.4), (1.1, 1.0, 1.0), rm, 8.3, 18), 1.9), tube([(-0.6, 3.0, 0.3), (-0.7, 4.0, 0.2)], [0.2, 0.17], cg, 12)]
    tint(p[-1], lambda q, n, c: lin(0x5E9A50))
    p += both(lambda s: [box((1.0 * s, 0.9, -2.85), (0.09, 1.7, 0.09), M('trunk', 0x7A5636, 0.9), 0.02), box((1.0 * s, 0.1, -2.55), (0.09, 0.09, 0.7), M('trunk', 0x7A5636, 0.9), 0.02)])
    for y in (1.25, 2.05):
        p += [box((0, y, -2.98), (1.45, 0.3, 0.05), M('sign0', 0xF5B324, 0.5), 0.03)] + [plate([(-0.17, -0.27), (0.05, -0.27), (0.19, 0), (0.05, 0.27), (-0.17, 0.27), (-0.03, 0)], 0.04, M('sign1', 0x22242C, 0.5), None, (-0.96 + 0.48 * j, y, -3.04), 0) for j in range(5)]
    G('block', p, ao=1.5)
    # Tumbleweed boulder: rolling thorn ball
    o = rock((0, 0, 0), 0.95, rm, 6.1, 24, 0.3, 9)
    G('mover', [shade_rock(o, 0x7E3A22, 0xD07A48, 0xD07A48, 0)], ao=0.8)
    # Dead tree
    p = [tube([(0, -0.5, 0), (0.2, 1.5, 0.1), (-0.1, 3.0, 0), (0.3, 4.4, 0.2)], [0.34, 0.24, 0.17, 0.04], M('dead wood', 0x7D6650, 0.95), 9, 4)]
    p += [tube([V(a), V(b), V(c)], [0.12, 0.07, 0.015], M('dead wood', 0x7D6650, 0.95), 6, 4) for a, b, c in (((0.1, 1.9, 0.1), (1.0, 2.6, 0.4), (1.5, 3.6, 0.3)), ((0, 2.5, 0), (-0.9, 3.0, -0.3), (-1.2, 4.1, -0.2)), ((0, 3.0, 0), (0.3, 3.7, -0.8), (0.2, 4.4, -1.1)), ((1.0, 2.6, 0.4), (1.6, 2.7, 0.7), (2.1, 3.1, 0.8)))]
    G('deadtree', p, far=0.4)


# ---- neon --------------------------------------------------------------------

def neon():
    c1, c2, c3 = lamp_glow('cyan', 0x2FD8FF, 5), lamp_glow('magenta', 0xFF3FC4, 5), lamp_glow('amber', 0xFFB53A, 4)
    dk, md = M('tower', 0x1A1C34, 0.35, 0.5), M('tower light', 0x2C3056, 0.4, 0.5)
    # Towers are 1 unit = 1 m, 60 m tall, scaled in y by the game
    def lit(w, d, y0, y1, dens=0.5, bw=1.5, bh=2.2):
        """Rows of small lit windows on all four sides as one cheap mesh."""
        groups = {0: ([], []), 1: ([], []), 2: ([], [])}
        for f in range(4):
            q = rot(0, 90 * f, 0)
            ww, dd = (w, d) if f % 2 == 0 else (d, w)
            n = int(2 * ww / bw)
            for i in range(n):
                run = R.random()
                y = y0
                while y < y1:
                    if R.random() < dens * (0.5 + run):
                        x = (i - (n - 1) / 2) * bw
                        vs, fs = groups[(0, 0, 0, 1, 2)[R.randrange(5)]]
                        b = len(vs)
                        for dx, dy in ((-1, -1), (-1, 1), (1, 1), (1, -1)):
                            vs.append(q @ V((x + dx * bw * 0.34, y + dy * bh * 0.3, -dd - 0.05)))
                        fs.append((b, b + 1, b + 2, b + 3))
                    y += bh
        ms = (lamp_glow('win warm', 0xFFC982, 1.6), lamp_glow('win cyan', 0x74D8FF, 1.8), lamp_glow('win pink', 0xFF7AC8, 1.8))
        return [mk(v, f, m, False) for (v, f), m in zip(groups.values(), ms) if v]
    def edge(w, d, y, m, r=0.18):
        p = [(-w, y, -d), (w, y, -d), (w, y, d), (-w, y, d)]
        return [tube([p[i], p[(i + 1) % 4]], r, m, 5, 1, cap=False) for i in range(4)]
    p = [box((0, 24, 0), (9, 30, 9), dk, 0.3, None, 1), box((0, 57, 0), (6.5, 6, 6.5), dk, 0.3, None, 1), box((0, 65, 0), (4, 3, 4), md, 0.3, None, 1)] + lit(9, 9, 2, 52) + lit(6.5, 6.5, 53, 62, 0.4) + edge(9.05, 9.05, 54, c1) + edge(6.55, 6.55, 63, c1) + [tube([(0, 68, 0), (0, 80, 0)], [0.3, 0.05], md, 6), ell((0, 80, 0), 0.5, lamp_glow('beacon red', 0xFF2A1C, 9), None, 8)]
    p += [box((x, 30, -9.1), (0.25, 24, 0.15), c1, 0.05, None, 1) for x in (-9, 9)]
    fin = lambda w, d, y0, y1, n: [chips([(q @ V((-a + 2 * a * i / n, (y0 + y1) / 2, -b)), q @ V((1, 0, 0)), V((0, 1, 0)), q @ V((0, 0, -1)), 0.16, (y1 - y0) / 2, 0.22, (1, 1, 1)) for f in range(4) for q, a, b in [(rot(0, 90 * f, 0), *((w, d) if f % 2 == 0 else (d, w)))] for i in range(n + 1)], md)]
    ledge = lambda w, d, ys: [box((0, y, 0), (w + 0.35, 0.22, d + 0.35), md, 0.1, None, 1) for y in ys]
    def plant(x, y, z, s=1.0):
        """Cooling units, tanks and pipes, the clutter on every flat roof."""
        c = V((x, y, z))
        return [box(c + V((0, 0.7, 0)) * s, (1.2 * s, 0.7 * s, 0.9 * s), md, 0.1), lathe([(0.55, 0), (0.6, 0.18), (0.5, 0.2), (0.001, 0.1)], dark(), 'y', 14, c + V((0, 1.4 * s, 0))), lathe([(0.7, 0), (0.7, 1.7), (0.4, 2.1), (0.001, 2.2)], md, 'y', 14, c + V((2.4, 0, 0.6)) * s), tube([c + V((1.0, 0.4, 0)) * s, c + V((1.7, 0.4, 0.3)) * s, c + V((2.4, 0.4, 0.6)) * s], 0.12 * s, dark(), 6, 2)]
    p += fin(9, 9, -4, 53.6, 6) + fin(6.5, 6.5, 54, 62.6, 4) + ledge(9, 9, (0.4, 17.5, 35.3, 53.6)) + ledge(6.5, 6.5, (62.7,)) + plant(-7.4, 54, 7.4, 0.6) + plant(5.6, 63, -5.4, 0.5) + [tube([(x, 68, z), (0, 73, 0)], 0.09, md, 4, 1, cap=False) for x in (-2, 2) for z in (-2, 2)]
    G('tower0', p, far=0.6, ao=0)
    o = lathe([(9, -6), (9, 42), (8.2, 44), (8.2, 60), (7, 63), (3, 66), (0.001, 67)], dk, 'y', 28)
    p = [o] + [torus((0, y, 0), 9.05 if y < 43 else 8.25, 0.2, c2 if i % 2 else c1, None, 36, 5) for i, y in enumerate(range(6, 62, 9))]
    vs, fs = [], []
    for i in range(26):
        for j in range(26):
            if R.random() < 0.5:
                y = 2 + j * 2.2
                if any(abs(y - q) < 0.9 for q in range(6, 62, 9)) or 41 < y < 46:
                    continue
                r = 9.06 if y < 42 else 8.26
                a, d, b = TAU * i / 28, 0.075, len(vs)
                vs += [(r * math.cos(a + s * d), y + t, r * math.sin(a + s * d)) for s, t in ((-1, -0.7), (-1, 0.7), (1, 0.7), (1, -0.7))]
                fs.append((b, b + 1, b + 2, b + 3))
    p += [mk(vs, fs, lamp_glow('win cyan', 0x74D8FF, 1.8), False)]
    p += [chips([(V((r * math.cos(a), y, r * math.sin(a))), V((-math.sin(a), 0, math.cos(a))), V((0, 1, 0)), V((math.cos(a), 0, math.sin(a))), 0.13, h, 0.22, (1, 1, 1)) for a in [TAU * (i + 0.5) / 28 for i in range(28)] for r, y, h in ((9.0, 19, 23), (8.2, 52, 7.9))], md)] + [torus((0, y, 0), r, 0.3, md, None, 32, 5) for y, r in ((0.6, 9.1), (28.2, 9.1), (42.4, 8.95), (60, 8.2))]
    G('tower1', p, far=0.5, ao=0)
    p = [box((-4, 20, 0), (5, 27, 8), dk, 0.3, None, 1), box((5, 28, 0), (4, 35, 7), dk, 0.3, None, 1), box((0.5, 40, 0), (1.5, 2, 4), md, 0.2, None, 1)]
    a, b = lit(5, 8, 2, 46), lit(4, 7, 2, 62)
    p += [move(o, (-4, 0, 0)) for o in a] + [move(o, (5, 0, 0)) for o in b] + [move(o, (-4, 0, 0)) for o in edge(5.05, 8.05, 47, c2)] + [move(o, (5, 0, 0)) for o in edge(4.05, 7.05, 63, c2)] + [box((9.1, 34, 0), (0.12, 26, 0.5), c2, 0.04, None, 1), box((-9.1, 24, 0), (0.12, 20, 0.5), c1, 0.04, None, 1)]
    p += [move(o, (-4, 0, 0)) for o in fin(5, 8, -4, 46.6, 4) + ledge(5, 8, (0.4, 24.2, 46.7))] + [move(o, (5, 0, 0)) for o in fin(4, 7, -4, 62.6, 3) + ledge(4, 7, (30.8, 62.7))] + plant(-6, 47, 3, 0.9) + plant(4, 63, -3, 0.8) + [tube([(7, 63, 4), (7, 71, 4)], [0.12, 0.03], md, 6, 1)]
    G('tower2', p, far=0.6, ao=0)
    # Hologram billboards: a kart, a drink, a star
    fr = lambda: [box((0, 0, 0), (5.2, 3.1, 0.12), M('screen', 0x0A0C1E, 0.2), 0.08), box((0, 3.2, 0), (5.4, 0.1, 0.25), md, 0.04), box((0, -3.2, 0), (5.4, 0.1, 0.25), md, 0.04)] + both(lambda s: tube([(3 * s, -3.2, 0), (3 * s, -9, 0.6)], 0.16, md, 8))
    art = [[plate([(-3.4, -1.2), (-3.2, 0.1), (-1.4, 0.4), (-0.6, 1.3), (1.0, 1.3), (1.6, 0.3), (3.2, 0.0), (3.6, -1.2)], 0.06, c2, None, (0, 0, -0.2), 0)] + both(lambda s: lathe([(0.45, 0.05), (0.85, 0.05), (0.85, -0.05), (0.45, -0.05)], c1, 'z', 24, (2.0 * s, -1.2, -0.28), None, closed=True)),
           [plate([(-1.2, 1.6), (1.2, 1.6), (0.8, -1.9), (-0.8, -1.9)], 0.06, c1, None, (0, 0, -0.2), 0), plate([(-1.0, 0.8), (1.0, 0.8), (0.72, -1.7), (-0.72, -1.7)], 0.06, c3, None, (0, 0, -0.26), 0), tube([(0.2, 0.4, -0.3), (1.1, 2.6, -0.3)], 0.12, c2, 6)] + [ell((3.2 * s, y, -0.2), 0.3, c2, None, 12) for s in (-1, 1) for y in (-1.5, 0, 1.5)],
           [plate([((2.2 if k % 2 == 0 else 1.0) * math.cos(TAU * k / 10 + math.pi / 2), (2.2 if k % 2 == 0 else 1.0) * math.sin(TAU * k / 10 + math.pi / 2)) for k in range(10)], 0.06, c3, None, (0, 0, -0.2), 0)] + [box((x, y, -0.2), (0.7, 0.1, 0.04), c1, 0.02) for x in (-3.7, 3.7) for y in (-1.6, -0.8, 0, 0.8, 1.6)]]
    for k in range(3):
        back = [box((x, 0, 0.24), (0.14, 3.0, 0.14), md, 0.03) for x in (-4.4, -1.5, 1.5, 4.4)] + [box((0, y, 0.42), (5.0, 0.1, 0.08), md, 0.03) for y in (-2.2, 0, 2.2)] + [box((0, y, 0.51), (4.6, 0.04, 0.02), (c1, c2, c3)[k], 0, None, 1) for y in (-2.2, 2.2)] + [box((0, -1.1, 0.4), (0.9, 0.6, 0.3), dark(), 0.06)]
        G(f'billboard{k}', fr() + back + art[k], ao=0)
    # Flying traffic
    for k, (c, g) in enumerate(((0x3FA7FF, c1), (0xFF6A3D, c3))):
        cm = M(f'flyer{k}', c, 0.25, 0.3)
        b = loft([(-2.6, 0, 0.3, 0.1, 0.2), (-2.0, 0.05, 0.9, 0.3, 0.3), (-0.3, 0.15, 1.1, 0.42, 0.3), (1.6, 0.15, 1.05, 0.4, 0.3), (2.4, 0.12, 0.7, 0.22, 0.4)], cm, 22, 3)
        p = [b, ell((0, 0.5, 0), (0.75, 0.42, 1.2), glass_(), None, 18)] + both(lambda s: [ell((1.15 * s, -0.1, 1.4), (0.3, 0.3, 0.8), dark(), None, 14), ell((1.15 * s, -0.1, 2.15), (0.22, 0.22, 0.15), g, None, 10), ell((0.6 * s, 0.05, -2.3), (0.16, 0.08, 0.12), lamp_glow('beacon', 0xFFE9A8, 8), None, 8), box((0.45 * s, 0.28, 2.38), (0.2, 0.06, 0.04), lamp_glow('beacon red', 0xFF2A1C, 9), 0.02)]) + [box((0, -0.35, 0), (0.6, 0.03, 1.6), g, 0.02)]
        G(f'flyer{k}', p, far=0.35)
    # Airship
    env = loft([(-13, 0, 0.3, 0.3, 0), (-11, 0, 2.4, 2.4, 0), (-6, 0, 4.2, 4.2, 0), (2, 0, 4.4, 4.4, 0), (9, 0, 2.6, 2.6, 0), (13, 0, 0.5, 0.5, 0)], M('airship', 0x4B3F9E, 0.4, 0.2), 28, 5)
    p = [env] + [torus((0, 0, z), r, 0.12, g, rot(90, 0, 0), 40, 5) for z, r, g in ((-6, 4.25, c1), (0, 4.5, c2), (5, 3.95, c1))] + [plate([(0, 0), (4.5, 2.6), (5.2, 2.6), (4.8, 0)], 0.3, M('airship fin', 0xE0489C, 0.4), rot(0, 0, 90 * k + 45) @ rot(0, -90, 0), rot(0, 0, 90 * k + 45) @ V((0, 1.4, 8)), 0.08) for k in range(4)]
    p += [box((0, -4.9, -1), (1.1, 0.7, 3), dk, 0.4, None, 3), box((0, -4.8, -1), (1.13, 0.25, 2.4), lamp_glow('win warm', 0xFFC982, 1.6), 0.05)]
    G('airship', p, far=0.4, ao=0)
    p = [lathe([(2.4, -0.5), (2.4, 0.25), (2.1, 0.5), (0.8, 0.7), (0.55, 1.2), (0.5, 3.4), (0.9, 3.7), (0.9, 3.9), (0.001, 4.0)], md, 'y', 6), torus((0, 0.42, 0), 2.2, 0.07, c2, None, 36, 6)] + [torus((0, 1.4 + 0.55 * k, 0), 0.62, 0.06, c1, None, 28, 6) for k in range(4)] + [ell((0, 4.75, 0), 0.62, c2, None, 18)]
    p += [box(rot(0, 60 * k + 30, 0) @ V((0, 0.35, -2.05)), (0.5, 0.1, 0.04), c3, 0.02, rot(0, 60 * k + 30, 0) @ rot(-28, 0, 0), 1) for k in range(6)]
    G('block', p, ao=1)
    # Patrol drone
    p = [ell((0, 0.1, 0), (0.75, 0.5, 0.75), md, None, 24), torus((0, 0.05, 0), 0.8, 0.13, dark(), None, 32, 8), ell((0, 0.12, -0.52), (0.26, 0.26, 0.2), lamp_glow('eye red', 0xFF2F3E, 8), None, 14), torus((0, 0.12, -0.6), 0.3, 0.05, chrome(), rot(90, 0, 0), 20, 6)]
    p += [x for k in range(4) for x in (tube([rot(0, 45 + 90 * k, 0) @ V((0.6, 0.1, 0)), rot(0, 45 + 90 * k, 0) @ V((1.25, 0.25, 0))], 0.06, dark(), 6), torus(rot(0, 45 + 90 * k, 0) @ V((1.35, 0.3, 0)), 0.36, 0.05, c2, None, 24, 6), lathe([(0.34, 0.0), (0.34, 0.015), (0.001, 0.02)], M('rotor', 0x2A2F4A, 0.4), 'y', 14, rot(0, 45 + 90 * k, 0) @ V((1.35, 0.3, 0))))]
    p += [torus((0, -0.4, 0), 0.4, 0.04, lamp_glow('eye red', 0xFF2F3E, 8), None, 24, 6), torus((0, -0.62, 0), 0.62, 0.04, lamp_glow('eye red', 0xFF2F3E, 8), None, 28, 6)]
    G('mover', p, ao=0)
    p = [tube([(0, -2, 0), (0, 0.4, 0), (0, 1.6, 0)], [0.004, 0.8, 0.004], M('shard', 0xFFFFFF, 0.3, 0, 2), 6, 1, cap=False)]
    a, b = (0.15, 0.7, 1), (1, 0.3, 0.9)
    tint(p[0], lambda q, n, c: mixc(a, b, smooth(-2, 1.6, q.y)))
    G('shard', p, ao=0)


# ---- frost -------------------------------------------------------------------

def frost():
    sn, bark = M('snow', 0xF7FAFF, 0.75), M('pine bark', 0x5B4030, 0.95)
    nm = M('needles', 0xFFFFFF, 0.9)
    def tier(y, r, h, seed, n=11):
        """One skirt of drooping branches with snow on its shoulders."""
        vs, fs, seg = [], [], n * 4
        rows = 4
        for i in range(rows + 1):
            t = i / rows
            for j in range(seg):
                a = TAU * j / seg + seed
                spike = 0.5 + 0.5 * math.cos(n * a)
                rad = 0.06 + r * t * (0.80 + 0.26 * spike * t)
                vs.append((rad * math.cos(a), y + h * (1 - t) ** 1.15 - 0.20 * h * t * t * spike, rad * math.sin(a)))
        b = len(vs)
        vs.append((0, y + h * 0.28, 0))
        fs = [(i * seg + j, i * seg + (j + 1) % seg, (i + 1) * seg + (j + 1) % seg, (i + 1) * seg + j) for i in range(rows) for j in range(seg)]
        fs += [(rows * seg + j, rows * seg + (j + 1) % seg, b) for j in range(seg)]
        o = angle_shade(fix(mk(vs, fs, nm)), 50)
        g0, g1, w = lin(0x17403A), lin(0x2F6B55), lin(0xF4F8FF)
        tint(o, lambda p, q, c: mixc(mixc(g0, g1, smooth(0, r, math.hypot(p.x, p.z))), w, smooth(0.30, 0.62, q.y + 0.35 * noise.noise(p * 1.9 + V((seed, 0, 0))))))
        return sway(o, lambda p: 0.012 * max(0, p.y - 1))
    for v in range(3):
        n, h = (5, 6, 4)[v], (7.0, 9.5, 5.0)[v]
        p = [tube([(0, -0.6, 0), (0, h * 0.8, 0)], [0.32, 0.08], bark, 8)]
        p += [tier(0.9 + (h - 1.8) * (k / n) ** 0.93, (2.5 - 0.1 * v) * (1 - k / (n + 0.6)) ** 0.9, h / n * 1.45, k * 1.3 + v, 9) for k in range(n)]
        G(f'pine{v}', p, far=0.3, ao=1.4)
    ic = M('ice', 0x9FE0FF, 0.08)
    for k in range(2):
        p = []
        for i in range(7):
            a, l = i * 0.9 + k, rr(0.9, 2.6) * (1.3 if i == 0 else 1)
            d = V((math.cos(a) * 0.45 * (i > 0), 1, math.sin(a) * 0.45 * (i > 0))).normalized()
            o = tube([V((0, -0.3, 0)) + V((d.x, 0, d.z)) * 0.5, d * l * 0.7 + V((d.x, 0, d.z)) * 0.4, d * l + V((d.x, 0, d.z)) * 0.4], [0.24, 0.27, 0.01], ic, 6, 1, cap=False)
            lo, hi = lin(0x4AA6E8), (1, 1, 1)
            p.append(angle_shade(tint(o, lambda q, n, c: mixc(lo, hi, smooth(0, 2.2, q.y))), 20))
        G(f'crystal{k}', p, far=0.5)
    # Log cabin with glowing windows
    lg, gl = M('log', 0x8A5B38, 0.85), lamp_glow('cabin window', 0xFFC26B, 3)
    p = []
    for k in range(9):
        y = -0.8 + 0.42 * k
        p += both(lambda s: [tube([(-3.4, y, 2.5 * s), (3.4, y, 2.5 * s)], 0.225, lg, 8, 1), tube([(3.0 * s, y + 0.2, -2.9), (3.0 * s, y + 0.2, 2.9)], 0.225, lg, 8, 1)])
    p += [plate([(-3.0, 0), (0, 2.3), (3.0, 0)], 4.9, lg, None, (0, 2.95, 0), 0), plate([(-4.1, -0.45), (0, 2.75), (4.1, -0.45), (4.0, -0.75), (0, 2.35), (-4.0, -0.75)], 6.6, M('shingle', 0x4A3428, 0.9), None, (0, 2.95, 0), 0.02)]
    sr = plate([(-4.3, -0.40), (-3.6, 0.45), (0, 3.15), (3.6, 0.45), (4.3, -0.40), (4.15, -0.58), (0, 2.65), (-4.15, -0.58)], 6.9, sn, None, (0, 3.0, 0), 0.12, 3)
    p += [sr, box((0, 0.35, -2.75), (0.6, 1.2, 0.1), M('door', 0xB3402E, 0.6), 0.06), torus((0, 1.05, -2.92), 0.28, 0.08, M('wreath', 0x2F6B40, 0.9), rot(90, 0, 0), 20, 6), ell((0, 0.78, -2.95), 0.08, M('berry', 0xE8322E, 0.4), None, 8)]
    for x in (-1.8, 1.8):
        p += [box((x, 0.95, -2.72), (0.62, 0.58, 0.08), M('house trim', 0xFFF8EC, 0.6), 0.04), box((x, 0.95, -2.79), (0.5, 0.46, 0.05), gl, 0.01), box((x, 0.95, -2.85), (0.03, 0.46, 0.03), M('house trim', 0xFFF8EC, 0.6), 0), box((x, 0.95, -2.85), (0.5, 0.03, 0.03), M('house trim', 0xFFF8EC, 0.6), 0), box((x, 0.40, -2.9), (0.68, 0.08, 0.18), sn, 0.06)]
    p += [box((1.9, 5.2, 0.8), (0.42, 1.3, 0.42), M('chimney', 0x6D6A72, 0.9), 0.06), box((1.9, 6.55, 0.8), (0.5, 0.12, 0.5), sn, 0.09)]
    p += [ell((-3.9 + 0.56 * k, 5.40 - 0.775 * abs(-3.9 + 0.56 * k), -3.34), 0.085, lamp_glow(f'xm{k % 4}', (0xFF4B3A, 0xFFD23F, 0x4DE07A, 0x4DB8FF)[k % 4], 5), None, 8) for k in range(15)]
    p += behind(p, -2.68, 2.72, 0, 2.2)
    R.seed(70)
    drip = [tube([(s * 4.18, 2.55, z), (s * 4.2, 2.35 - 0.5 * l, z), (s * 4.2, 2.3 - l, z)], [0.1, 0.055, 0.008], M('icicle', 0xCDEBFF, 0.08), 6, 1, cap=False) for s in (-1, 1) for z, l in [(-3.2 + 0.27 * i, rr(0.15, 0.75)) for i in range(25)]]
    p += drip + [ell((s * (4.05 - 0.55 * j), 2.72 + 0.45 * j, -3.2 + 0.8 * i + 0.3 * (j % 2)), (0.55, 0.16, 0.5), sn, rot(0, 0, -38 * s), 10) for s in (-1, 1) for j in range(1) for i in range(9)] + [masonry(walls(0.42, 2.6, 0.42, 3.9, (1.9, 0, 0.8)), M('chimney', 0x6D6A72, 0.9), 0.24, 0.42, 0.06)]
    p += [lathe([(0.001, 0.02), (0.14, 0.02), (0.225, 0)], M('log end', 0xD9A86A, 0.85), 'x', 10, (3.4 * s, -0.8 + 0.42 * k, 2.5 * t), rot(0, 0 if s > 0 else 180, 0)) for k in range(9) for s in (-1, 1) for t in (-1, 1)] + [lathe([(0.001, 0.02), (0.14, 0.02), (0.225, 0)], M('log end', 0xD9A86A, 0.85), 'z', 10, (3.0 * s, -0.6 + 0.42 * k, 2.9 * t), rot(0, 0 if t > 0 else 180, 0)) for k in range(9) for s in (-1, 1) for t in (-1, 1)]
    p += [tube([(3.9, -0.8 + 0.23 * j, -1.6 + 0.24 * i + 0.12 * (j % 2)), (4.9, -0.8 + 0.23 * j, -1.6 + 0.24 * i + 0.12 * (j % 2))], 0.12, lg, 7, 1) for j in range(4) for i in range(11 - j)]
    G('cabin', p, far=0.35, ao=1.6)
    cl, hat = M('coal', 0x17181D, 0.8), M('hat', 0x23252E, 0.7)
    p = [ell((0, 0.6, 0), (0.85, 0.75, 0.82), sn, None, 22), ell((0, 1.6, 0), (0.6, 0.55, 0.58), sn, None, 20), ell((0, 2.32, 0), 0.42, sn, None, 18), tube([(0, 2.32, -0.38), (0, 2.28, -0.85)], [0.07, 0.01], M('carrot', 0xF57F20, 0.6), 8), lathe([(0.55, 0), (0.55, 0.05), (0.33, 0.06), (0.31, 0.5), (0.001, 0.52)], hat, 'y', 22, (0, 2.62, 0.02), rot(4, 0, 6)), torus((0, 2.72, 0.02), 0.325, 0.045, M('scarf', 0xE8432F, 0.85), rot(4, 0, 6), 22, 6), torus((0, 1.98, 0), 0.4, 0.1, M('scarf', 0xE8432F, 0.85), None, 24, 8)]
    p += both(lambda s: [ell((0.15 * s, 2.42, -0.38), 0.05, cl, None, 8), tube([(0.5 * s, 1.75, 0), (1.0 * s, 2.1, -0.1), (1.35 * s, 2.5, -0.1)], [0.045, 0.035, 0.015], bark, 5), tube([(1.05 * s, 2.15, -0.1), (1.35 * s, 2.15, -0.15)], [0.025, 0.01], bark, 4)]) + [ell((0, 1.35 + 0.25 * k, -0.56), 0.05, cl, None, 8) for k in range(3)] + [ell((-0.16 + 0.08 * k, 2.17 - 0.03 * (2 - abs(k - 2)), -0.385), 0.025, cl, None, 6) for k in range(5)]
    G('snowman', p, far=0.35)
    im = M('lamp iron', 0x23293A, 0.5, 0.6)
    p = [lathe([(0.24, -0.5), (0.24, 0.2), (0.12, 0.4), (0.07, 0.6), (0.06, 3.8), (0.001, 3.8)], im, 'y', 12), ell((0, 4.15, 0), (0.2, 0.27, 0.2), lamp_glow('lantern', 0xFFC26B, 7), None, 12), lathe([(0.34, 4.4), (0.30, 4.5), (0.05, 4.75), (0.001, 4.85)], im, 'y', 8), ell((0, 4.6, 0), (0.33, 0.13, 0.33), sn, None, 12)] + [tube([(0.2 * math.cos(a), 3.85, 0.2 * math.sin(a)), (0.24 * math.cos(a), 4.45, 0.24 * math.sin(a))], 0.02, im, 4, cap=False) for a in [TAU * k / 4 for k in range(4)]]
    G('lamppost', p, far=0.4)
    for k, c in enumerate((0xE8432F, 0x2B78D0)):
        gm = M(f'gondola{k}', c, 0.35)
        o = loft([(-1.5, 0, 0.9, 0.9, 0.6), (-1.2, 0, 1.1, 1.15, 0.6), (1.2, 0, 1.1, 1.15, 0.6), (1.5, 0, 0.9, 0.9, 0.6)], gm, 24, 4)
        p = [o, box((0, 0.3, 0), (1.13, 0.42, 1.0), glass_(), 0.08), box((0, 0.3, 0), (0.8, 0.42, 1.53), glass_(), 0.08), box((0, 1.18, 0), (0.95, 0.12, 1.3), sn, 0.1, None, 3), tube([(0, 1.1, 0), (0, 2.2, 0), (0.35, 3.0, 0), (0, 3.4, 0)], 0.09, im, 8)]
        G(f'gondola{k}', p, far=0.4)
    p = [tube([(0, -14, 0), (0, 12, 0)], [0.6, 0.35], M('pylon', 0x5C6F8C, 0.5, 0.5), 10), box((0, 12, 0), (3.2, 0.25, 0.3), M('pylon', 0x5C6F8C, 0.5, 0.5), 0.05)] + both(lambda s: lathe([(0.001, 0.1), (0.55, 0.1), (0.45, 0), (0.55, -0.1), (0.001, -0.1)], im, 'x', 18, (3.0 * s, 12.2, 0)))
    G('pylon', p, far=0.4)
    p = [angle_shade(tint(tube([V((1.3 * math.cos(a) * (i > 0), -0.4, 1.3 * math.sin(a) * (i > 0))), V((1.5 * math.cos(a) * (i > 0), h * 0.7, 1.5 * math.sin(a) * (i > 0))), V((1.7 * math.cos(a) * (i > 0), h, 1.7 * math.sin(a) * (i > 0)))], [0.8, 0.72, 0.02], ic, 6, 1, cap=False), lambda q, n, c: mixc(lin(0x4AA6E8), (1, 1, 1), smooth(0, 4, q.y))), 20) for i, (a, h) in enumerate(((0, 4.6), (0.3, 3.0), (1.35, 2.4), (2.4, 3.3), (3.5, 2.2), (4.5, 2.8), (5.4, 2.4)))]
    p += [rock((0, 0.0, 0), (2.4, 0.8, 2.4), sn, 5, 20, 0.2)]
    G('block', p, ao=1.5)
    o = rock((0, 0, 0), 0.96, sn, 2.2, 26, 0.12, 9, 0, 80)
    G('mover', [o] + [tube([V((math.cos(a), math.sin(a) * 0.7, math.sin(a * 2) * 0.7)).normalized() * 0.85, V((math.cos(a), math.sin(a) * 0.7, math.sin(a * 2) * 0.7)).normalized() * 1.18], [0.05, 0.02], bark, 5) for a in (0.4, 2.1, 3.9, 5.2)], ao=0.6)
    p = [tube([(1.6 * math.cos(a), 1.55 * math.sin(a), 0) for a in [math.pi * k / 12 for k in range(13)]], 0.0, sn, 6, 1)] if False else []
    # Ice cave ring to sweep into a tunnel, unit half-width 14
    pts = [(-math.cos(math.pi * k / 10) * 15.2, math.sin(math.pi * k / 10) ** 0.75 * 13 - 3, 0) for k in range(11)]
    o = tube(pts, [4.5, 3.6, 3.0, 2.6, 2.4, 2.4, 2.4, 2.6, 3.0, 3.6, 4.5], M('ice rock', 0xFFFFFF, 0.25), 20, 5, cap=False)
    mod(o, 'SUBSURF', levels=1); bake(o)
    deform(o, lambda q: q + V((q.x, q.y - 2, q.z * 2)).normalized() * (1.6 * noise.noise(q * 0.24) + 0.5 * noise.noise(q * 0.8)))
    a, b, w = lin(0x2F7FBE), lin(0x9FDCF7), lin(0xF7FAFF)
    tint(o, lambda q, n, c: mixc(mixc(a, b, fbm(q, 0.35)), w, smooth(0.25, 0.6, n.y)))
    icl = []
    for k in range(16):
        x = rr(-10, 10)
        y = (max(0, 1 - (x / 15.2) ** 2)) ** 0.5 * 13 - 3 - 2.2
        l = rr(0.7, 2.2)
        icl.append(tube([(x, y + 0.6, rr(-1.6, 1.6)), (x, y - l * 0.4, 0), (x, y - l, 0)], [0.26, 0.15, 0.01], ic, 7, 2))
    G('arch', [angle_shade(o, 50)] + icl, far=0.35, ao=4)


# ---- jungle ------------------------------------------------------------------

def jungle():
    bark, lf, st, ms = M('jungle bark', 0x6A4E38, 0.95), M('leaf', 0xFFFFFF, 0.65), M('temple stone', 0xFFFFFF, 0.9), M('foliage', 0xFFFFFF, 0.85)
    def mossy(o, lo=0x7E7A66, hi=0xB5AD90, k=0.75):
        a, b, g = lin(lo), lin(hi), lin(0x5F8F3A)
        return tint(o, lambda p, n, c: mixc(mixc(a, b, fbm(p, 0.7)), g, k * smooth(0.35, 0.8, n.y + 0.5 * noise.noise(p * 0.8))))
    for v in range(2):
        h = (11, 14)[v]
        p = [tube([(0, -1, 0), (0.3, h * 0.35, 0.1), (-0.2, h * 0.7, 0.2), (0.1, h, 0)], [0.95, 0.62, 0.5, 0.35], bark, 12, 4)]
        for k in range(6):
            a = TAU * k / 6 + v
            p.append(tube([(1.9 * math.cos(a), -0.8, 1.9 * math.sin(a)), (0.95 * math.cos(a), 0.5, 0.95 * math.sin(a)), (0.4 * math.cos(a), 2.8, 0.4 * math.sin(a))], [0.15, 0.3, 0.12], bark, 7, 3))
        for k in range(7):
            a, r = TAU * k / 6 + v, 0 if k == 6 else 2.9
            c = (r * math.cos(a), h + (1.3 if k == 6 else rr(-0.9, 0.4)), r * math.sin(a))
            if k < 6:
                p.append(tube([(0, h * 0.78, 0), (c[0] * 0.6, h * 0.92, c[2] * 0.6), (c[0], c[1] - 0.4, c[2])], [0.24, 0.16, 0.08], bark, 6, 3))
            p.append(blob(c, (2.3, 1.35, 2.3), ms, k + v * 9, 0x1F5B2C, 0x86C243, 14, h - 2.2, h + 2.8))
        for k in range(7):
            a, r = rr(0, TAU), rr(1.6, 4.2)
            x, z, l = r * math.cos(a), r * math.sin(a), rr(2.5, 6)
            q = tube([(x, h - 0.4, z), (x + 0.2, h - l * 0.5, z), (x, h - l, z + 0.1)], [0.05, 0.045, 0.03], M('vine', 0x4F7D31, 0.8), 5, 3)
            p.append(sway(q, lambda t: 0.10 * smooth(h, h - 6, t.y) + 0.10))
        G(f'jungletree{v}', p, far=0.3, ao=2)
    for v in range(2):
        p = []
        for k in range(9 + 3 * v):
            a = TAU * k / (9 + 3 * v) + rr(-0.2, 0.2)
            p.append(leafblade((0, 0.05, 0), (math.cos(a), 0, math.sin(a)), rr(1.1, 1.7) * (1 + 0.35 * v), 0.17 + 0.17 * v, 0.95 - 0.2 * v, lf, rr(0.8, 1.3), 6, 0.35, ((0x1E6B30, 0x8FCB49), (0x17594A, 0x5FC07C))[v]))
        G(f'fern{v}', p, far=0.5, ao=0.5)
    # Banana plant
    p = [tube([(0, -0.3, 0), (0.1, 1.6, 0), (0, 2.8, 0)], [0.2, 0.15, 0.1], M('banana stem', 0x8DA54A, 0.7), 9, 3)] + [leafblade((0, 2.6, 0), (math.cos(k * 0.9), 0, math.sin(k * 0.9)), rr(2.0, 2.8), 0.38, 0.95, lf, rr(0.7, 1.2), 8, 0.4, (0x2C8238, 0xA6D94F)) for k in range(8)]
    G('banana', p, far=0.4)
    # Glowing lotus
    p = []
    for ring, (n, l, t) in enumerate(((8, 0.62, 18), (7, 0.55, 42), (5, 0.42, 66))):
        for k in range(n):
            q = rot(0, 360 * k / n + ring * 20, 0) @ rot(0, 0, t)
            p.append(ell(V((0, 0.55, 0)) + q @ V((l * 0.55, 0, 0)), (l * 0.55, 0.035, l * 0.26), M(f'lotus{ring}', (0xFF5FB8, 0xFF8FD0, 0xFFC4E8)[ring], 0.4, 0, (0.7, 1.0, 1.5)[ring]), q, 10))
    p += [ell((0, 0.66, 0), 0.14, lamp_glow('lotus heart', 0xFFE27A, 6), None, 10), tube([(0, -0.2, 0), (0, 0.55, 0)], 0.05, M('vine', 0x4F7D31, 0.8), 6)] + [ell((0.8 * math.cos(a), 0.06, 0.8 * math.sin(a)), (0.5, 0.03, 0.42), M('lily', 0x2E8B4A, 0.45), rot(0, -math.degrees(a), 0), 14) for a in (0.3, 2.4, 4.4)]
    G('lotus', p, far=0.4, ao=0)
    def carved(c, h, m=st, b=0.06): return mossy(box(c, h, m, b, None, 2))
    # Stepped pyramid with a glowing doorway
    p = []
    for k in range(6):
        s = 15 - 2.2 * k
        p.append(carved((0, 1.2 + 2.6 * k - 2, 0), (s, 1.45, s), st, 0.18))
        for f in range(4):
            q = rot(0, 90 * f, 0)
            p += [mossy(box(q @ V((-s + 1.4 + (2 * s - 2.8) * i / 6, 1.6 + 2.6 * k - 2, -s - 0.05)), (0.5, 0.55, 0.18), st, 0.08, q, 1)) for i in range(7) if not (f == 0 and i == 3)]
    p += [carved((0, 0.2 + 1.02 * k - 1.2, -16.6 + 0.88 * k), (2.6, 0.55, 0.6)) for k in range(15)] + both(lambda s: carved((3.0 * s, 6, -9.8), (0.45, 0.5, 0.5)))
    p += [cut(carved((0, 16.4, 0), (3.6, 2.6, 3.6), st, 0.15), box((0, 15.8, -3.2), (1.1, 1.7, 1.6), M('door glow', 0x49FFC0, 0.4, 0, 2.5), 0), 30), carved((0, 19.4, 0), (4.2, 0.5, 4.2), st, 0.12), carved((0, 20.4, 0), (2.6, 0.7, 2.6), st, 0.12)]
    stones = lambda fs, h, w, d=0.07: over(masonry(fs, st, h, w, d, shades(0.72, 1.12)), mossy)
    p += [stones(walls(15 - 2.2 * k - 0.12, 2.2, 15 - 2.2 * k - 0.12, -1.55 + 2.6 * k), 0.75, 1.7, 0.16) for k in range(6)] + [stones(walls(3.6, 4.6, 3.6, 14.1, (0, 0, 0), 'blr'), 0.8, 1.4)]
    p += both(lambda s: ell((1.9 * s, 17.4, -3.62), (0.35, 0.35, 0.12), lamp_glow('jade', 0x49FFC0, 5), None, 14))
    G('pyramid', p, far=0.35, ao=3)
    p = [carved((0, -0.2, 0), (0.95, 0.6, 0.95)), mossy(lathe([(0.7, 0.3), (0.62, 0.5), (0.62, 4.6), (0.72, 4.8)], st, 'y', 18)), carved((0, 5.0, 0), (1.0, 0.28, 1.0))] + [mossy(torus((0, y, 0), 0.63, 0.07, st, None, 20, 6)) for y in (1.4, 2.7, 4.0)]
    G('pillar0', p, far=0.4, ao=1)
    p = [carved((0, -0.2, 0), (0.95, 0.6, 0.95)), mossy(cut(lathe([(0.7, 0.3), (0.62, 0.5), (0.62, 3.6), (0.001, 3.6)], st, 'y', 18), box((0.5, 3.4, 0), (1.2, 0.9, 1.4), st, 0, rot(0, 0, 32)), 30)), mossy(lathe([(0.001, 1.2), (0.62, 1.2), (0.62, -1.2), (0.001, -1.2)], st, 'x', 18, (2.2, 0.35, 0.8), rot(0, 30, 8)))]
    G('pillar1', p, far=0.4, ao=1)
    # Guardian head: a stern stone toad
    p = [mossy(fuse([box((0, 1.6, 0), (2.0, 2.1, 1.7), st, 0.5, None, 4), ell((0, 0.9, -1.4), (1.7, 0.75, 0.9), st), box((0, 2.9, -1.35), (1.75, 0.35, 0.5), st, 0.2)] + both(lambda s: [ell((1.05 * s, 3.2, -0.7), (0.75, 0.8, 0.75), st), ell((2.1 * s, 1.8, 0.2), (0.35, 0.9, 0.6), st)]), st, 0.09, 4, 4000))]
    p += both(lambda s: [ell((1.05 * s, 3.25, -1.62), (0.44, 0.40, 0.26), lamp_glow('jade', 0x49FFC0, 5), None, 16)]) + [tube([(-1.35, 0.95, -1.85), (-0.7, 0.75, -2.2), (0, 0.7, -2.32), (0.7, 0.75, -2.2), (1.35, 0.95, -1.85)], 0.09, M('crack', 0x35352A, 0.95), 6, 3), carved((0, -0.4, 0), (2.6, 0.6, 2.3))]
    G('guardian', p, far=0.35, ao=1.8)
    p = [tube([(0, -0.6, 0), (0, 2.6, 0)], [0.16, 0.11], bark, 8), lathe([(0.001, 2.5), (0.2, 2.55), (0.36, 2.95), (0.3, 2.95), (0.001, 2.8)], M('iron', 0x4A4038, 0.6, 0.6), 'y', 14)] + flame((0, 2.86, 0), 0.27, 0.95, (0xFF5A14, 0xFFA02A, 0xFFE07A))
    for o in p[2:]:
        sway(o, lambda q: 0.12 * max(0, q.y - 2.9))
    G('torch', p, far=0.5, ao=0)
    # Temple gate over the road, unit half-width 14
    p = []
    for s in (-1, 1):
        for k in range(6):
            p.append(carved((14.6 * s + rr(-0.12, 0.12), -1.4 + 2.1 * k, rr(-0.1, 0.1)), (1.7 - 0.05 * k, 1.03, 1.8 - 0.05 * k), st, 0.14))
        p += [ell((14.6 * s, 6.5, -1.72), (0.6, 0.6, 0.2), lamp_glow('jade', 0x49FFC0, 5), None, 16), mossy(torus((14.6 * s, 6.5, -1.72), 0.75, 0.14, st, rot(90, 0, 0), 24, 6))]
    p += [carved((-12.4 + 4.13 * k, 11.7 + 0.35 * math.sin(math.pi * k / 6), 0), (2.02, 0.95, 1.9), st, 0.14) for k in range(7)] + [carved((-10 + 5 * k, 13.3 + (0.6 if k == 2 else 0), 0), (1.5, 0.9 + (0.6 if k == 2 else 0), 1.4), st, 0.14) for k in range(5)]
    p += both(lambda s: ell((0.6 * s, 14.2, -1.42), (0.32, 0.32, 0.14), lamp_glow('jade', 0x49FFC0, 5), None, 12))
    for k in range(16):
        x, l = rr(-11, 11), rr(1, 3.6)
        p.append(sway(tube([(x, 11.0, -1.9 * R.choice((-1, 1))), (x + 0.1, 11 - l * 0.5, -1.95), (x, 11 - l, -1.95)], [0.09, 0.08, 0.04], M('vine', 0x4F7D31, 0.8), 5, 3), lambda t: 0.10 * (11 - t.y) / 3))
    G('arch', p, far=0.4, ao=2)
    p = [carved((0, -0.1, 0), (2.3, 0.65, 2.3), st, 0.15), carved((0, 1.2, 0), (1.25, 0.8, 1.25), st, 0.12), mossy(fuse([box((0, 2.9, 0), (1.05, 1.1, 0.95), st, 0.3, None, 3), box((0, 3.5, -0.75), (1.05, 0.22, 0.35), st, 0.1), ell((0, 2.7, -1.0), (0.25, 0.42, 0.25), st), ell((0, 2.15, -0.85), (0.6, 0.2, 0.3), st)], st, 0.06, 4, 2600))] + both(lambda s: ell((0.48 * s, 3.13, -0.94), (0.23, 0.13, 0.08), lamp_glow('jade', 0x49FFC0, 5), None, 12))
    G('block', p, ao=1.5)
    o = mossy(rock((0, 0, 0), 0.97, st, 4.4, 28, 0.08, 9, 0, 80), 0x8A8570, 0xB9B196, 0.0)
    G('mover', [o] + [mossy(torus((0, 0, 0), 0.93, 0.10, st, q, 32, 6), 0x5E5A4A, 0x7A7562, 0) for q in (rot(0, 0, 0), rot(90, 0, 0), rot(0, 0, 90))] + [ell(d, (0.24, 0.24, 0.24), lamp_glow('jade', 0x49FFC0, 5), None, 10) for d in ((0.88, 0.0, 0.0), (-0.88, 0, 0), (0, 0, 0.88), (0, 0, -0.88))], ao=0.5)


# ---- items -------------------------------------------------------------------

def bolt(m, s=1.0, th=0.22):
    return plate([(x * s, y * s) for x, y in ((0.10, 0.62), (-0.36, -0.06), (-0.04, -0.06), (-0.14, -0.62), (0.36, 0.12), (0.05, 0.12), (0.30, 0.62))], th * s, m, None, (0, 0, 0), 0.03 * s, 2)


def items():
    cy, gd = lamp_glow('box cyan', 0x3FD8FF, 4), lamp_glow('box gold', 0xFFC23A, 5)
    def frame(m, h=0.62):
        p = []
        for a in (-1, 1):
            for b in (-1, 1):
                p += [tube([(-h, a * h, b * h), (h, a * h, b * h)], 0.055, m, 8, 1), tube([(a * h, -h, b * h), (a * h, h, b * h)], 0.055, m, 8, 1), tube([(a * h, b * h, -h), (a * h, b * h, h)], 0.055, m, 8, 1)]
        return p + [ell((a * h, b * h, c * h), 0.10, chrome(), None, 10) for a in (-1, 1) for b in (-1, 1) for c in (-1, 1)]
    q = rot(35, 45, 0)
    G('box.frame', [move(o, (0, 0, 0), q) for o in frame(cy)], ao=0)
    G('box.core', [bolt(gd, 0.62)], ao=0)
    G('box.shell', [box((0, 0, 0), (0.60, 0.60, 0.60), M('shell', 0xFFFFFF, 0.05), 0.1, q, 3)], ao=0)
    rd = lamp_glow('box red', 0xFF4A3A, 4)
    G('decoy', [move(o, (0, 0, 0), q) for o in frame(rd)] + [bolt(lamp_glow('decoy core', 0xFF8A3A, 5), 0.62)] + both(lambda s: tube([(0.3 * s, 0.42, -0.1), (0.42 * s, 0.68, -0.05), (0.36 * s, 0.86, 0)], [0.09, 0.06, 0.005], rd, 8)), ao=0)
    og = M('cell', 0xFF7A1A, 0.25)
    G('turbo', [lathe([(0.001, -0.62), (0.32, -0.62), (0.38, -0.55), (0.38, 0.45), (0.32, 0.52), (0.001, 0.52)], og, 'y', 32), lathe([(0.40, -0.56), (0.42, -0.5), (0.42, -0.38), (0.39, -0.34)], chrome(), 'y', 32), lathe([(0.39, 0.28), (0.42, 0.32), (0.42, 0.44), (0.40, 0.5)], chrome(), 'y', 32), lathe([(0.001, 0.68), (0.13, 0.68), (0.15, 0.64), (0.15, 0.5)], chrome(), 'y', 20), move(bolt(lamp_glow('bolt', 0xFFF1A0, 4), 0.46), (0, -0.03, -0.38))])
    G('disc', [lathe([(0.001, 0.12), (0.22, 0.11), (0.42, 0.06), (0.44, 0), (0.42, -0.06), (0.22, -0.11), (0.001, -0.12)], M('disc', 0xDCE6F2, 0.2, 0.7), 'y', 32), torus((0, 0, 0), 0.50, 0.085, cy, None, 36, 8, 0.7), ell((0, 0.10, 0), (0.15, 0.06, 0.15), cy, None, 14)] + [plate([(0.5, -0.09), (0.86, 0.02), (0.55, 0.13)], 0.05, chrome(), rot(0, 60 * k, 0) @ rot(90, 0, 0), (0, 0, 0), 0.012) for k in range(6)], ao=0.2)
    pk = M('seeker', 0xF0308F, 0.22)
    p = [loft([(-0.80, 0, 0.02, 0.02, 0), (-0.62, 0, 0.15, 0.15, 0), (-0.25, 0, 0.225, 0.225, 0), (0.3, 0, 0.2, 0.2, 0), (0.52, 0, 0.13, 0.13, 0)], pk, 22, 5), ell((0, 0, 0.55), (0.12, 0.12, 0.1), gd, None, 12), torus((0, 0, 0.42), 0.17, 0.035, chrome(), rot(90, 0, 0), 22, 6)] + [plate([(0.05, 0.16), (0.5, 0.22), (0.62, 0.48), (0.42, 0.46)], 0.045, white(), rot(0, 0, 120 * k) @ rot(0, -90, 0), (0, 0, 0), 0.012) for k in range(3)]
    p += both(lambda s: [ell((0.10 * s, 0.11, -0.55), (0.075, 0.085, 0.06), white(), rot(-35, -s * 20, 0), 14), ell((0.105 * s, 0.125, -0.602), (0.042, 0.05, 0.03), black(), rot(-35, -s * 20, 0), 10)])
    G('seeker', p, ao=0.4)
    # Crown Comet: a one-eyed raptor drone with swept, layered flight feathers.
    ink = M('comet enamel', 0x25174B, 0.22, 0.32)
    iris = M('comet violet', 0x8E42EF, 0.22, 0.36)
    brass = M('champion gold', 0xFFAB16, 0.24, 0.48)
    mint = lamp_glow('ion core', 0x2CFFF2, 2.6)
    p = [ell((0, 0, 0), (0.55, 0.5, 0.63), iris, None, 28),
         ell((0, 0, -0.36), (0.53, 0.405, 0.35), ink, None, 26),
         torus((0, 0, -0.65), 0.226, 0.045, brass, rot(90, 0, 0), 28, 8),
         ell((0, 0, -0.68), (0.19, 0.19, 0.105), mint, None, 22),
         ell((0, 0, -0.76), (0.052, 0.139, 0.036), ink, None, 14),
         torus((0, 0, 0.42), 0.36, 0.09, brass, rot(90, 0, 0), 28, 8),
         ell((0, 0, 0.56), (0.29, 0.29, 0.22), mint, None, 20),
         plate([(-0.34, 0.3), (-0.46, 0.74), (-0.18, 0.57), (0, 0.9), (0.18, 0.57), (0.46, 0.74), (0.34, 0.3)], 0.12, brass, None, (0, 0, -0.12), 0.032),
         ell((0, 0.55, -0.25), (0.09, 0.115, 0.07), mint, None, 14)]
    body, wings = list(p), {}
    for side in (-1, 1):
        wing = []
        for j, mat in enumerate([brass, iris, ink]):
            poly = [(side*x, y) for x, y in [(0.35, 0.24), (0.82, 0.35), (1.46-j*0.16, 0.77-j*0.09), (1.12-j*0.13, 0.18), (0.42, -0.04)]]
            wing.append(plate(poly, 0.08, mat, rot(-14, -side*26, 0), (0, -0.19*j, -0.16+j*0.09), 0.026))
        wings[side] = wing
        body.append(tube([(side*0.07, 0.18, -0.66), (side*0.34, 0.31, -0.57), (side*0.51, 0.37, -0.42)], [0.052, 0.074, 0.012], brass, 10))
    # Whole for its icon. In the game its wings beat, so each is a model of its own with its origin at the shoulder
    G('comet', [copy(o) for o in body + wings[-1] + wings[1]], ao=0.35)
    G('comet.body', body, ao=0.35)
    G('comet.left', wings[-1], ao=0.35, pivot=(-0.40, 0.05, -0.05))
    G('comet.right', wings[1], ao=0.35, pivot=(0.40, 0.05, -0.05))

    # Bass Blast: a flared loudhailer with a sprung handle and a glowing diaphragm.
    red = M('amp lacquer', 0xFF432C, 0.21, 0.18)
    p = [lathe([(0.01,0.49),(0.24,0.49),(0.24,0.15),(0.34,-0.12),(0.55,-0.43),(0.63,-0.5),(0.63,-0.6),(0.55,-0.6),(0.48,-0.49),(0.24,-0.14),(0.01,-0.14)], red, 'z', 36),
         torus((0,0,-0.56), 0.60, 0.066, brass, rot(90,0,0), 36, 8),
         lathe([(0.01,-0.15),(0.24,-0.15),(0.52,-0.55),(0.54,-0.6),(0.48,-0.6),(0.23,-0.28),(0.01,-0.28)], ink, 'z', 36),
         torus((0,0,-0.42), 0.33, 0.043, mint, rot(90,0,0), 28, 8),
         ell((0,0,-0.29),(0.20,0.20,0.22), brass, None, 20),
         ell((0,0,0.53),(0.31,0.31,0.36), ink, None, 22),
         box((0,-0.43,0.27),(0.115,0.36,0.12), brass, 0.065, rot(-15,0,0), 3),
         box((0,-0.43,0.12),(0.08,0.09,0.11), red, 0.035)]
    for z in [0.14, 0.27, 0.4]:
        p.append(torus((0,0,z), 0.26, 0.04, brass, rot(90,0,0), 24, 8))
    G('bass', p, ao=0.32)

    gm = M('goo', 0x67E03A, 0.06)
    o = fuse([ell((0, 0.04, 0), (1.05, 0.16, 1.05), gm)] + [ell((0.95 * math.cos(a), 0.03, 0.95 * math.sin(a)), (0.32, 0.12, 0.32), gm) for a in [TAU * k / 7 + 0.2 * (k % 2) for k in range(7)]] + [ell((x, 0.12, z), r, gm) for x, z, r in ((0.3, 0.2, 0.28), (-0.4, 0.1, 0.22), (0.05, -0.45, 0.25), (-0.1, 0.5, 0.17))], gm, 0.04, 6, 2600)
    G('goo', [o] + [ell(c, r, M('goo bubble', 0xC9FF9C, 0.05), None, 12) for c, r in (((0.32, 0.36, 0.18), 0.1), ((-0.42, 0.30, 0.1), 0.08), ((0.06, 0.34, -0.46), 0.085))], ao=0.4)
    G('goojar', [lathe([(0.001, -0.5), (0.40, -0.5), (0.46, -0.42), (0.46, 0.2), (0.32, 0.36), (0.32, 0.46), (0.001, 0.46)], gm, 'y', 28), lathe([(0.001, 0.62), (0.34, 0.62), (0.37, 0.58), (0.37, 0.44), (0.001, 0.44)], M('cork', 0xB98755, 0.9), 'y', 22)] + both(lambda s: [ell((0.15 * s, 0.0, -0.42), (0.10, 0.13, 0.07), white(), None, 14), ell((0.14 * s, 0.0, -0.475), (0.055, 0.075, 0.035), black(), None, 10)]) + [ell((0.2, 0.62, -0.1), (0.14, 0.2, 0.14), gm, None, 12), tube([(-0.12, -0.2, -0.455), (0, -0.25, -0.465), (0.12, -0.2, -0.455)], 0.022, black(), 6)])
    G('shieldgen', [ell((0, 0, 0), 0.40, lamp_glow('shield core', 0x5CC8FF, 2.5), None, 24)] + [torus((0, 0, 0), 0.56, 0.05, chrome(), r_, 40, 8) for r_ in (rot(0, 0, 0), rot(90, 0, 0), rot(0, 0, 90))] + [ell(d, 0.10, M('shield node', 0xF7C948, 0.2, 0.8), None, 12) for d in ((0.56, 0, 0), (-0.56, 0, 0), (0, 0.56, 0), (0, -0.56, 0), (0, 0, 0.56), (0, 0, -0.56))])
    # A coin: milled edge, raised rim and a wheel in the middle
    cg, cd = M('coin gold', 0xFFC21A, 0.2, 0, 2.2), M('coin deep', 0xE88A0C, 0.35, 0, 1.4)
    coin = [lathe([(0.001, -0.05), (0.40, -0.05), (0.42, -0.085), (0.50, -0.085), (0.53, -0.06), (0.53, 0.06), (0.50, 0.085), (0.42, 0.085), (0.40, 0.05), (0.001, 0.05)], cg, 'z', 40)]
    for s in (-1, 1):
        coin += [torus((0, 0, 0.055 * s), 0.235, 0.045, cd, rot(90, 0, 0), 28, 6, 0.8), ell((0, 0, 0.055 * s), (0.075, 0.075, 0.035), cd, None, 14)]
        coin += [tube([(0.06 * math.cos(a), 0.06 * math.sin(a), 0.055 * s), (0.22 * math.cos(a), 0.22 * math.sin(a), 0.055 * s)], 0.026, cd, 6, 1) for a in [TAU * k / 5 + TAU / 4 for k in range(5)]]
    G('coin', coin, ao=0.3)
    vi = lamp_glow('emp', 0xA56BFF, 5)
    G('pulse', [lathe([(0.001, -0.6), (0.42, -0.6), (0.45, -0.5), (0.30, -0.4), (0.14, -0.3), (0.14, 0.3)], M('emp body', 0x3B2B7A, 0.3, 0.4), 'y', 28)] + [torus((0, -0.2 + 0.2 * k, 0), 0.36 - 0.07 * k, 0.05, vi, None, 28, 8) for k in range(3)] + [ell((0, 0.48, 0), 0.22, vi, None, 18), torus((0, 0.48, 0), 0.34, 0.025, chrome(), rot(20, 0, 15), 30, 6)])
    star = [((0.70 if k % 2 == 0 else 0.33) * math.cos(TAU * k / 10 + math.pi / 2), (0.70 if k % 2 == 0 else 0.33) * math.sin(TAU * k / 10 + math.pi / 2)) for k in range(10)]
    od = plate([(x * 0.9, y * 0.9) for x, y in star], 0.30, M('overdrive', 0xFFFFFF, 0.15, 0, 1.4), None, (0, 0, 0), 0.10, 4)
    import colorsys
    tint(od, lambda p, n, c: tuple(v ** 2.2 for v in colorsys.hsv_to_rgb((math.atan2(p.y, p.x) / TAU) % 1, 0.75, 1)))
    G('overdrive', [od, lathe([(0.001, 0.05), (0.2, 0.04), (0.23, 0.0)], chrome(), 'z', 24, (0, 0, -0.16), rot(0, 180, 0)), move(bolt(gd, 0.26), (0, 0, -0.22))])
    hk = M('hook steel', 0xC8D2DE, 0.2, 1.0)
    p = [tube([(0, 0.1, 0.0), (0, -0.25, 0)], 0.09, hk, 12), torus((0, 0.30, 0), 0.14, 0.045, hk, rot(90, 0, 0), 24, 8)] + [tube([(0, -0.2, 0), rot(0, 120 * k, 0) @ V((0.22, -0.52, 0)), rot(0, 120 * k, 0) @ V((0.48, -0.36, 0)), rot(0, 120 * k, 0) @ V((0.56, -0.05, 0))], [0.08, 0.075, 0.06, 0.008], hk, 10, 5) for k in range(3)] + [torus((0, -0.05, 0), 0.10, 0.035, trim_red(), None, 20, 6)]
    p += [torus((0.05 * (k % 2), 0.47 + 0.15 * k, 0), 0.085, 0.028, M('chain', 0xF2B632, 0.3, 0.8), rot(90, 90 * (k % 2), 0), 16, 6) for k in range(2)]
    G('hook', p, ao=0.4)
    gh = M('phantom', 0xE9E4FF, 0.35, 0, 0.45)
    o = fuse([ell((0, 0.12, 0), (0.46, 0.48, 0.40), gh), lathe([(0.001, 0.1), (0.45, 0.1), (0.50, -0.45), (0.001, -0.45)], gh, 'y', 28)] + [ell((0.38 * math.cos(a), -0.52, 0.34 * math.sin(a)), (0.17, 0.2, 0.17), gh) for a in [TAU * k / 6 for k in range(6)]] + both(lambda s: ell((0.52 * s, -0.02, -0.1), (0.17, 0.10, 0.11), gh)), gh, 0.03, 7, 3000)
    G('phantom', [o] + both(lambda s: ell((0.155 * s, 0.2, -0.36), (0.085, 0.13, 0.05), black(), rot(0, 0, s * 8), 14)) + [ell((0, -0.03, -0.41), (0.09, 0.075, 0.04), black(), None, 12)] + both(lambda s: ell((0.29 * s, 0.05, -0.335), (0.06, 0.035, 0.02), M('blush', 0xF59A8A, 0.7), rot(0, -s * 35, 0), 10)))
    fy = lamp_glow('firefly', 0xFFD84A, 6)
    G('firefly', [ell((0, 0, 0.12), (0.17, 0.17, 0.24), fy, None, 16), ell((0, 0.02, -0.16), (0.15, 0.15, 0.17), M('fly body', 0x3A2A5E, 0.3), None, 16)] + both(lambda s: [ell((0.24 * s, 0.17, 0.02), (0.21, 0.02, 0.11), M('fly wing', 0xCFF3FF, 0.1), rot(0, s * 20, s * 28), 14), ell((0.075 * s, 0.07, -0.29), (0.055, 0.065, 0.045), white(), None, 10), ell((0.075 * s, 0.07, -0.33), (0.03, 0.036, 0.02), black(), None, 8), tube([(0.05 * s, 0.14, -0.22), (0.10 * s, 0.28, -0.30)], [0.014, 0.01], M('fly body', 0x3A2A5E, 0.3), 5)]), ao=0.2)
    # Twister: stacked, leaning swirls
    vs, fs, seg, rows = [], [], 26, 34
    for i in range(rows + 1):
        t = i / rows
        r = 0.16 + 0.95 * t ** 1.5
        ox, oz = 0.16 * math.sin(t * 5), 0.16 * math.cos(t * 4)
        for j in range(seg):
            a = TAU * j / seg
            rr_ = r * (1 + 0.16 * math.sin(3 * a + t * 22) + 0.07 * math.sin(t * 60))
            vs.append((ox + rr_ * math.cos(a), t * 2.8, oz + rr_ * math.sin(a)))
    fs = [(i * seg + j, i * seg + (j + 1) % seg, (i + 1) * seg + (j + 1) % seg, (i + 1) * seg + j) for i in range(rows) for j in range(seg)] + [tuple(range(seg)), tuple(rows * seg + j for j in range(seg))]
    o = angle_shade(fix(mk(vs, fs, M('twister', 0xFFFFFF, 0.7))), 60)
    a, b = lin(0x6FA8C9), lin(0xF2FAFF)
    tint(o, lambda p, n, c: mixc(a, b, 0.5 + 0.5 * math.sin(3 * math.atan2(p.z, p.x) + p.y * 7.8)))
    G('twister', [o], ao=0.5)


def cups():
    """Eight trophies: the same golden goblet, each with its own colour and emblem on top."""
    gold = M('trophy gold', 0xFFC42E, 0.2, 1.0)
    ink = M('trophy ink', 0x1B2038, 0.35)

    def goblet(col):
        c = M(f'trophy {col:x}', col, 0.28)
        return [
            lathe([(0.001, 0), (0.52, 0), (0.55, 0.05), (0.52, 0.2), (0.44, 0.24), (0.001, 0.24)], ink, 'y', 40),
            lathe([(0.001, 0.24), (0.36, 0.24), (0.3, 0.32), (0.11, 0.42), (0.1, 0.56), (0.2, 0.66), (0.44, 0.8), (0.6, 1.08), (0.66, 1.36), (0.7, 1.4), (0.62, 1.42), (0.5, 1.1), (0.001, 0.95)], gold, 'y', 48),
            tube([(0, 0.9, 0), (0, 1.75, 0)], [0.09, 0.07], gold, 12),
            lathe([(0.545, 0.94), (0.625, 1.0), (0.69, 1.22), (0.655, 1.3)], c, 'y', 48),
            *[tube([(s * 0.6, 1.3, 0), (s * 0.98, 1.34, 0), (s * 1.02, 1.02, 0), (s * 0.74, 0.8, 0), (s * 0.4, 0.8, 0)], [0.075, 0.08, 0.08, 0.075, 0.06], gold, 12, 5) for s in (-1, 1)],
        ]

    def kernel():
        # A cob of corn in its husk
        m, h = M('corn', 0xFFD02E, 0.28), M('husk', 0x6CC24A, 0.6)
        out = [ell((0, 2.1, 0), (0.3, 0.66, 0.3), M('cob', 0xE8A81E, 0.5), seg=20)]
        for j in range(11):
            y = 1.58 + j * 0.108
            r = 0.33 * math.sqrt(max(0.05, 1 - ((y - 2.1) / 0.7) ** 2))
            for i in range(12):
                a = 2 * math.pi * (i + 0.5 * (j % 2)) / 12
                out.append(ell((r * math.cos(a), y, r * math.sin(a)), (0.092, 0.066, 0.092), m, seg=10))
        for a in (-0.35, 0.35 + math.pi, math.pi / 2, -math.pi / 2):
            c, s = math.cos(a), math.sin(a)
            o = ell((0, 0, 0), (0.27, 0.55, 0.045), h, seg=16)
            deform(o, lambda p: V((p.x * (1 - 0.5 * max(0, p.y)), p.y, p.z + 0.5 * p.x * p.x - 0.45 * max(0, p.y + 0.1) ** 2)))
            out.append(move(o, (0.36 * c, 1.72, 0.36 * s), rot(0, math.degrees(math.atan2(-c, -s)), 0)) or o)
        return out

    def gears():
        m, n = M('gear blue', 0x5AC8FF, 0.25, 0.4), M('gear dark', 0x2C6EA8, 0.3, 0.4)
        def gear(c, r, z, mat):
            pts = []
            for i in range(9):
                for d, k in ((-0.17, 0.8), (-0.11, 1.0), (0.11, 1.0), (0.17, 0.8)):
                    a = 2 * math.pi * (i + d * 1.6) / 9
                    pts.append((r * k * math.cos(a), r * k * math.sin(a)))
            return [plate(pts, 0.2, mat, c=(*c, z), bev=0.03), torus((*c, z - 0.1), r * 0.42, r * 0.1, gold, rot(90, 0, 0)), ell((*c, z - 0.08), (r * 0.25, r * 0.25, 0.1), ink)]
        return gear((-0.2, 1.88), 0.56, 0, m) + gear((0.5, 2.28), 0.36, 0.04, n)

    def screen():
        g = M('prompt', 0x6BF08A, 0.4, 0, 2.2)
        return [box((0, 1.98, 0), (0.72, 0.52, 0.14), white(), 0.12), box((0, 1.98, -0.12), (0.6, 0.41, 0.05), ink, 0.07),
                tube([(0.38, 2.2, -0.2), (0.12, 1.98, -0.2), (0.38, 1.76, -0.2)], 0.065, g, 10, 1), box((-0.16, 1.77, -0.2), (0.2, 0.06, 0.04), g, 0.03)]

    def daemon():
        r, y, w = M('imp', 0xF2453A, 0.35), M('imp horn', 0xFFE3B0, 0.3), M('imp eye', 0xFFFFFF, 0.2)
        h = [ell((0, 1.95, 0), (0.55, 0.52, 0.46), r, seg=32)]
        for s in (-1, 1):
            h += [tube([(s * 0.3, 2.3, 0), (s * 0.5, 2.5, 0), (s * 0.48, 2.78, 0)], [0.15, 0.11, 0.015], y, 14, 5),
                  ell((s * 0.2, 2.0, -0.4), (0.13, 0.17, 0.08), w), ell((s * 0.18, 1.99, -0.475), (0.06, 0.09, 0.03), ink),
                  tube([(s * 0.38, 2.24, -0.4), (s * 0.12, 2.17, -0.48)], 0.045, ink, 8, 1)]
        h.append(tube([(-0.2, 1.72, -0.44), (0, 1.64, -0.47), (0.2, 1.72, -0.44)], 0.035, ink, 8, 5))
        return h

    def patch():
        m, p = M('plaster', 0xFFB98A, 0.6), M('pad', 0xFFF1E0, 0.7)
        out = []
        for a, z in ((45, 0.05), (-45, -0.06)):
            b = box((0, 0, 0), (0.78, 0.25, 0.07), m, 0.07)
            q = box((0, 0, -0.07), (0.25, 0.2, 0.03), p, 0.03)
            d = [ell((s * x, y, -0.075), (0.025, 0.025, 0.012), M('holes', 0xC8784E, 0.7), seg=10) for s in (-1, 1) for x in (0.42, 0.58) for y in (-0.09, 0.09)]
            for o in (b, q, *d):
                move(o, (0, 2.0, z), rot(0, 0, a))
                out.append(o)
        return out

    def socket():
        w = M('socket white', 0xF6F8FF, 0.25)
        t = M('socket teal', 0x22C7B8, 0.3)
        return [plate([(0.62 * math.cos(math.pi * i / 24), 0.62 * math.sin(math.pi * i / 24)) for i in range(48)], 0.26, t, c=(0, 2.0, 0), bev=0.06),
                plate([(0.48 * math.cos(math.pi * i / 24), 0.48 * math.sin(math.pi * i / 24)) for i in range(48)], 0.12, w, c=(0, 2.0, -0.14), bev=0.04),
                *[box((s * 0.17, 2.08, -0.2), (0.055, 0.14, 0.03), ink, 0.02) for s in (-1, 1)], ell((0, 1.76, -0.2), (0.1, 0.1, 0.03), ink)]

    def cluster():
        m, n = M('node', 0x9A6BFF, 0.22), M('link', 0xE8E0FF, 0.3)
        P = [(0, 2.0, 0)] + [(0.52 * math.cos(math.pi * i / 3 + 0.52), 2.0 + 0.52 * math.sin(math.pi * i / 3 + 0.52), 0.05) for i in range(6)]
        return [ell(P[0], (0.25, 0.25, 0.25), M('hub', 0xFFD23A, 0.22), seg=24)] + [ell(p, (0.17, 0.17, 0.17), m, seg=20) for p in P[1:]] + [tube([P[0], p], 0.05, n, 8, 1) for p in P[1:]] + [tube([P[1 + i], P[1 + (i + 1) % 6]], 0.045, n, 8, 1) for i in range(6)]

    def crown():
        m = M('crown', 0xFFD54A, 0.16, 1.0)
        v = []
        for i in range(60):
            a = 2 * math.pi * i / 60
            up = abs((i % 12) / 6 - 1)
            v.append((a, 1.75 + 0.62 * up))
        vs = [(0.56 * math.cos(a), 1.5, 0.56 * math.sin(a)) for a, _ in v] + [((0.6 + 0.1 * (h - 1.75)) * math.cos(a), h, (0.6 + 0.1 * (h - 1.75)) * math.sin(a)) for a, h in v]
        o = mk(vs, [(i, (i + 1) % 60, 60 + (i + 1) % 60, 60 + i) for i in range(60)], m)
        mod(o, 'SOLIDIFY', thickness=0.09)
        bake(o)
        pts = [ell((0.68 * math.cos(2 * math.pi * i / 5), 2.42, 0.68 * math.sin(2 * math.pi * i / 5)), (0.1, 0.1, 0.1), M('pearl', 0xFFFFFF, 0.15)) for i in range(5)]
        gems = [ell((0.62 * math.cos(a), 1.68, 0.62 * math.sin(a)), (0.1, 0.12, 0.1), M(f'gem{i % 2}', (0xFF3B6B, 0x38C6FF)[i % 2], 0.08)) for i, a in enumerate(2 * math.pi * k / 10 + 0.31 for k in range(10))]
        return [o, torus((0, 1.53, 0), 0.57, 0.075, m), lathe([(0.001, 2.1), (0.3, 2.04), (0.5, 1.8), (0.52, 1.55)], M('velvet', 0xC22A4E, 0.8), 'y', 32), *pts, *gems]

    for name, col, top in (('kernel', 0x4FB84A, kernel), ('compiler', 0x2F7FE0, gears), ('terminal', 0x2E3A5C, screen), ('daemon', 0x8E1F3C, daemon), ('patch', 0xF07A3A, patch), ('socket', 0x159C92, socket), ('cluster', 0x6A3FD0, cluster), ('root', 0xD02848, crown)):
        G(f'cup.{name}', goblet(col) + top(), ao=0.6)
    # The winners' steps, 2.5 wide and 2.9 deep, with their number on the front
    # Strokes meet at round joints; the front is seen from -Z, so left is +X
    arc = lambda cx, cy, r, a0, a1, n=14: [(cx + r * math.cos(math.radians(a0 + (a1 - a0) * j / n)), cy + r * math.sin(math.radians(a0 + (a1 - a0) * j / n))) for j in range(n + 1)]
    digits = [[[(0.17, 0.20), (0.0, 0.34)], [(0.0, 0.34), (0.0, -0.34)]],
              [arc(0, 0.14, 0.20, 10, 220) + [(0.20, -0.34)], [(0.20, -0.34), (-0.21, -0.34)]],
              [arc(0, 0.175, 0.165, 35, 270), arc(0, -0.165, 0.175, 90, 325)]]
    for i, (high, col, rough) in enumerate(((1.5, 0xFFC42E, 0.22), (1.0, 0xD5DCE8, 0.25), (0.65, 0xD98548, 0.28))):
        m = M(f'step {i}', col, rough, 0.75)
        # The number fits between the two mouldings
        k = min(1.0, (high - 0.36) / 0.84)
        put = lambda x, y: (x * k * 1.1, (high - 0.06) / 2 + y * k, -1.39)
        G(f'step{i}', [box((0, high / 2 - 0.05, 0), (1.18, high / 2 - 0.05, 1.38), ink, 0.05), box((0, high - 0.09, 0), (1.27, 0.09, 1.47), m, 0.05), box((0, 0.06, 0), (1.27, 0.06, 1.47), m, 0.04),
                       *[tube([put(*q) for q in l], 0.075 * k, m, 14, 1) for l in digits[i]], *[ell(put(*q), (0.075 * k,) * 3, m, seg=16) for l in digits[i] for q in (l[0], l[-1])]], ao=0.7)


def trim_red(): return M('hook red', 0xE0352B, 0.35)


ICONS = {'comet': ('comet',), 'bass': ('bass',), 'turbo': ('turbo',), 'triple': ('turbo',) * 3, 'disc': ('disc',), 'seeker': ('seeker',), 'goo': ('goojar',), 'shield': ('shieldgen',), 'pulse': ('pulse',), 'overdrive': ('overdrive',),
         'blades': ('disc',) * 3, 'hook': ('hook',), 'decoy': ('decoy',), 'phantom': ('phantom',), 'swarm': ('firefly',) * 3, 'twister': ('twister',), 'coin': ('coin',) * 3, 'onecoin': ('coin',)}
VIEW = dict(comet=(12, 16, -9), bass=(14, 52, -12), turbo=(8, 0, -12), disc=(-52, 20, 12), seeker=(12, 125, 18), hook=(8, 20, -14), firefly=(10, 150, 8), twister=(0, 0, 0), coin=(6, 32, 0))


def icons(out, table=ICONS):
    """One 160 px icon each, with a dark outline so it reads over anything."""
    import numpy as np
    D = bpy.data.objects
    base = {k: D[k] for k in set(sum(table.values(), ()))}
    # Coins glow in game, which would wash their drawing out here
    for m in bpy.data.materials:
        if m.name.startswith('coin'):
            next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED').inputs['Emission Strength'].default_value = 0.35
    for o in D:
        o.hide_render = True
    studio((160, 160), (0, 0.12, -6), (0, 0, 0), 100, 48, True, 1.3)
    for name, parts in table.items():
        made = []
        for i, k in enumerate(parts):
            o = base[k].copy()
            bpy.context.scene.collection.objects.link(o)
            o.hide_render = False
            dim = max(o.dimensions)
            s = (1.62 if len(parts) == 1 else 1.0) / dim
            v = VIEW.get(k, (0, 0, 0))
            q = rot(*v)
            c = sum((V(b) for b in o.bound_box), V()) / 8
            m = (C @ q @ Ci) * s
            at = (0, 0, 0) if len(parts) == 1 else [(-0.40, -0.30, 0), (0.40, -0.30, 0.0), (0, 0.38, -0.2)][i]
            o.matrix_world = Matrix.Translation(C @ V(at) - m @ c) @ m.to_4x4()
            made.append(o)
        f = f'{out}/{name}.png'
        shoot(f)
        im = bpy.data.images.load(f)
        n = 160
        a = np.empty(n * n * 4, np.float32); im.pixels.foreach_get(a); a = a.reshape(n, n, 4)
        al, big = a[..., 3], np.zeros((n, n), np.float32)
        for dy in range(-5, 6):
            for dx in range(-5, 6):
                w = min(1, max(0, 5.4 - math.hypot(dx, dy)))
                if w:
                    big = np.maximum(big, w * np.roll(np.roll(al, dy, 0), dx, 1))
        rgb = a[..., :3] * al[..., None] + np.array([0.055, 0.065, 0.12]) * (1 - al[..., None])
        a[..., :3], a[..., 3] = rgb, np.maximum(big, al)
        im.pixels.foreach_set(a.ravel()); im.filepath_raw = f; im.file_format = 'PNG'; im.save()
        for o in made:
            bpy.data.objects.remove(o)


def sheet(path, cols=None):
    """Contact sheet of everything in the scene, each scaled to fit a cell."""
    obs = sorted((o for o in bpy.data.objects if o.type == 'MESH' and o.get('uk')), key=lambda o: o.name)
    cols = cols or math.ceil(math.sqrt(len(obs) * 1.6))
    rows = math.ceil(len(obs) / cols)
    for i, o in enumerate(obs):
        s = 1.7 / max(max(o.dimensions), 1e-3)
        c = sum((V(b) for b in o.bound_box), V()) / 8
        q = rot(-14, 28, 0)
        m = (C @ q @ Ci) * s
        o.matrix_world = Matrix.Translation(C @ V(((i % cols - (cols - 1) / 2) * 2, ((rows - 1) / 2 - i // cols) * 2, 0)) - m @ c) @ m.to_4x4()
    studio((cols * 260, rows * 260), (0, 0, -40), (0, 0, 0), 60, 20, False, 1.1)
    cam = bpy.context.scene.camera.data
    cam.type, cam.ortho_scale = 'ORTHO', max(cols, rows) * 2
    shoot(path)
    print('SHEET', ' '.join(o.name for o in obs))


if __name__ == '__main__':
    a = sys.argv[sys.argv.index('--') + 1:]
    reset()
    globals()[a[0]]()
    save(a[0])
    if a[0] == 'items':
        os.makedirs(f'{HERE}/../assets/icons', exist_ok=True)
        icons(f'{HERE}/../assets/icons')
        bpy.ops.wm.open_mainfile(filepath=f'{HERE}/blend/items.blend')
    if a[0] == 'cups':
        os.makedirs(f'{HERE}/../assets/cups', exist_ok=True)
        icons(f'{HERE}/../assets/cups', {o.name[4:]: (o.name,) for o in bpy.data.objects if o.name.startswith('cup.') and not o.name.endswith('.far')})
        bpy.ops.wm.open_mainfile(filepath=f'{HERE}/blend/cups.blend')
    if len(a) > 1:
        sheet(a[1])
