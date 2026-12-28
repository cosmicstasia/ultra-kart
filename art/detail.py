"""Fine detail for the scenery: roof tiles, thatch, boards, bricks, stonework, leaves and people.

Each maker lays hundreds of small pieces as one light mesh. A piece has no back, since it lies on a wall.
Walls are given as faces: (origin at the middle of the foot, right, up, out, half width, height)."""
from lib import *

D = random.Random(21)


def dr(a, b): return D.uniform(a, b)


def raw(vs, fs, cs, m, deg=50):
    """A mesh from vertices, faces and one colour a vertex."""
    o = mk(vs, fs, m)
    o.data.attributes['Col'].data.foreach_set('color', [x for c in cs for x in (*c[:3], c[3] if len(c) > 3 else 1)])
    return angle_shade(o, deg)


def shades(lo=0.84, hi=1.1):
    """A slightly different shade of the material for every piece."""
    def f():
        k = dr(lo, hi)
        return k, k * dr(0.985, 1.015), k * dr(0.97, 1.03)
    return f


def over(o, f):
    """Recolour o with f, but keep how light or dark each piece already was."""
    old = [tuple(d.color) for d in o.data.attributes['Col'].data]
    f(o)
    for d, c in zip(o.data.attributes['Col'].data, old):
        d.color = (*(a * b for a, b in zip(d.color[:3], c[:3])), d.color[3])
    return o


def between(a, b):
    a, b = lin(a), lin(b)
    return lambda: mixc(a, b, D.random())


def walls(w, h, d, y=0.0, c=(0, 0, 0), which='fblr'):
    """The faces of a box with half width w, half depth d and full height h, its foot at y."""
    c, X, Y, Z = V(c) + V((0, y, 0)), V((1, 0, 0)), V((0, 1, 0)), V((0, 0, 1))
    f = {'f': (c - Z * d, X, Y, -Z, w, h), 'b': (c + Z * d, -X, Y, Z, w, h), 'l': (c - X * w, -Z, Y, -X, d, h), 'r': (c + X * w, Z, Y, X, d, h)}
    return [f[k] for k in which]


def chips(items, m, inset=0.02):
    """Raised blocks. Each item: (middle, right, up, out, half width, half height, depth, colour)."""
    vs, fs, cs = [], [], []
    for c, r, u, n, w, h, d, col in items:
        b, i = len(vs), min(inset, w * 0.4, h * 0.4)
        # Which way round the corners run depends on the hand of the frame
        ring = [(-1, -1), (1, -1), (1, 1), (-1, 1)]
        if r.cross(u).dot(n) < 0:
            ring.reverse()
        vs += [c + r * x * w + u * y * h for x, y in ring] + [c + r * x * (w - i) + u * y * (h - i) + n * d for x, y in ring]
        fs += [(b + 4, b + 5, b + 6, b + 7)] + [(b + k, b + (k + 1) % 4, b + 4 + (k + 1) % 4, b + 4 + k) for k in range(4)]
        cs += [col] * 8
    return raw(vs, fs, cs, m)


def siding(faces, m, step=0.34, depth=0.05, shade=None, clip=None, seam=0.0):
    """Lapped boards. clip(y) gives the half width left at that height, for gables."""
    shade, vs, fs, cs = shade or shades(0.9, 1.05), [], [], []
    for o, r, u, n, w, h in faces:
        k = max(1, round(h / step))
        for i in range(k):
            y0, y1 = h * i / k, h * (i + 1) / k
            a, b = (clip(y0), clip(y1)) if clip else (w, w)
            if a < 0.05:
                continue
            cuts = [-1.0, 1.0] if not seam or a < seam else sorted([-1.0, 1.0] + [dr(-0.7, 0.7) for _ in range(max(1, int(a / seam)))])
            for x0, x1 in zip(cuts, cuts[1:]):
                q, c, g = len(vs), shade(), 0.012 / a
                x0, x1 = x0 + g * (x0 > -1), x1 - g * (x1 < 1)
                vs += [o + r * x0 * a + u * y0, o + r * x1 * a + u * y0, o + r * x1 * b + u * y1, o + r * x0 * b + u * y1]
                vs += [o + r * x0 * a + u * y0 + n * depth, o + r * x1 * a + u * y0 + n * depth, o + r * x1 * b + u * y1 + n * 0.008, o + r * x0 * b + u * y1 + n * 0.008]
                f = [(q + 4, q + 5, q + 6, q + 7), (q, q + 1, q + 5, q + 4), (q + 1, q + 2, q + 6, q + 5), (q + 3, q, q + 4, q + 7)]
                fs += f if r.cross(u).dot(n) > 0 else [t[::-1] for t in f]
                cs += [c] * 8
    return raw(vs, fs, cs, m, 30)


def battens(faces, m, step=0.4, depth=0.06, shade=None, top=None):
    """Upright boards. top(x) gives the height at that distance from the middle."""
    shade, out = shade or shades(0.86, 1.08), []
    for o, r, u, n, w, h in faces:
        k = max(1, round(2 * w / step))
        for i in range(k):
            x = -w + 2 * w * (i + 0.5) / k
            t = min(top(x - w / k), top(x + w / k)) if top else h
            if t > 0.1:
                out.append((o + r * x + u * t / 2, r, u, n, w / k - 0.012, t / 2, depth * dr(0.6, 1.0), shade()))
    return chips(out, m, 0.025)


def bricks_on(faces, m, spots=5, w=0.3, h=0.13, depth=0.035, shade=None, spread=3):
    """Patches where bricks show through the plaster."""
    shade, out = shade or shades(0.8, 1.12), []
    for o, r, u, n, hw, hh in faces:
        used = set()
        for _ in range(spots):
            row, col = D.randrange(1, max(2, int(hh / h / 2) - 1)), D.randrange(-int(hw / w / 2), int(hw / w / 2) + 1)
            for _ in range(spread * 2 + 1):
                k = (row + D.randint(-1, 1), col + D.randint(-spread // 2, spread // 2))
                x, y = (k[1] + 0.5 * (k[0] % 2)) * w * 2, (k[0] + 0.5) * h * 2
                if k in used or abs(x) > hw - w or not h < y < hh - h:
                    continue
                used.add(k)
                out.append((o + r * x + u * y, r, u, n, w - 0.022, h - 0.022, depth, shade()))
    return chips(out, m, 0.015)


def masonry(faces, m, h=0.45, w=0.8, depth=0.07, shade=None, gap=0.02):
    """A wall laid in full courses of stone."""
    shade, out = shade or shades(0.82, 1.1), []
    for o, r, u, n, hw, hh in faces:
        rows = max(1, round(hh / h))
        t = hh / rows
        for j in range(rows):
            k = max(1, round(2 * hw / w))
            cuts = [-hw + 2 * hw * i / k + (0 if i in (0, k) else ((0.25 if j % 2 else -0.25) + dr(-0.1, 0.1)) * 2 * hw / k) for i in range(k + 1)]
            for a, b in zip(cuts, cuts[1:]):
                out.append((o + r * (a + b) / 2 + u * t * (j + 0.5), r, u, n, (b - a) / 2 - gap, t / 2 - gap, depth * dr(0.6, 1.0), shade()))
    return chips(out, m, 0.03)


def round_wall(rad, y0, y1, m, h=0.45, n=18, depth=0.07, c=(0, 0, 0), shade=None, keep=1.0):
    """Stone courses round a tower. rad(y) is its radius; keep is the share of stones that show."""
    shade, out, c = shade or shades(0.82, 1.1), [], V(c)
    rows = max(1, round((y1 - y0) / h))
    t = (y1 - y0) / rows
    for j in range(rows):
        y = y0 + t * (j + 0.5)
        a, b = rad(y - t / 2), rad(y + t / 2)
        for i in range(n):
            if D.random() > keep:
                continue
            g = TAU * (i + 0.5 * (j % 2) + dr(-0.06, 0.06)) / n
            e, r = V((math.cos(g), 0, math.sin(g))), V((-math.sin(g), 0, math.cos(g)))
            u = (V((0, t, 0)) + e * (b - a)).normalized()
            q = (a + b) / 2
            out.append((c + V((0, y, 0)) + e * q * math.cos(math.pi / n), r, u, u.cross(r) if u.cross(r).dot(e) > 0 else r.cross(u), q * math.sin(math.pi / n) - 0.02, t / 2 - 0.02, depth * dr(0.7, 1.0) + q * (1 - math.cos(math.pi / n)), shade()))
    return chips(out, m, 0.03)


def quoins(w, d, y0, y1, m, h=0.42, long=0.5, short=0.3, depth=0.06, c=(0, 0, 0), shade=None):
    """Alternating corner stones up a building."""
    shade, out = shade or shades(0.9, 1.06), []
    k = max(1, round((y1 - y0) / h))
    t = (y1 - y0) / k
    for o, r, u, n, hw, _ in walls(w, y1 - y0, d, y0, c):
        front = abs(n.z) > 0.5
        for i in range(k):
            a = (long if (i % 2 == 0) == front else short) / 2
            for s in (-1, 1):
                out.append((o + r * s * (hw - a + depth * 0.5) + u * t * (i + 0.5), r, u, n, a + depth * 0.5, t / 2 - 0.015, depth, shade()))
    return chips(out, m, 0.02)


def tiles(o, r, u, n, half, length, m, rows=8, w=0.42, lift=0.07, round_=0.45, shade=None, jag=0.0, lap=0.35):
    """Courses of tiles up a slope. o is the middle of the eave, half(t) the half width at a share t of the way up.
    round_ is how rounded the lower ends are, jag how ragged."""
    o, r, u, n = V(o), V(r).normalized(), V(u).normalized(), V(n).normalized()
    half = half if callable(half) else (lambda t, h=half: h)
    shade, vs, fs, cs = shade or shades(0.82, 1.1), [], [], []
    step, hand = length / rows, r.cross(u).dot(n) > 0
    for j in range(rows):
        t = j / rows
        hw = half(t)
        k = max(1, round(2 * hw / w))
        a = hw / k
        for i in range(k):
            x = -hw + a * (2 * i + 1) + (a * 0.0 if j % 2 else 0)
            if j % 2 and k > 1:
                x += a * (0.5 if i < k / 2 else -0.5) * 0.9
            y0 = step * j - dr(0, jag) - 0.04
            y1 = min(length, step * (j + 1 + lap))
            g = a - 0.012
            top, foot = 0.012 + 0.01 * (i % 2), lift * dr(0.85, 1.1)
            edge = [(-g, y0 + step * round_ * 0.55), (-g * 0.62, y0 + step * round_ * 0.14), (0, y0), (g * 0.62, y0 + step * round_ * 0.14), (g, y0 + step * round_ * 0.55)] if round_ else [(-g, y0), (0, y0), (g, y0)]
            at = lambda q, z: o + r * (x + q[0]) + u * q[1] + n * z
            b, c, e = len(vs), shade(), len(edge)
            vs += [at((-g, y1), top), at((g, y1), top)] + [at(q, foot) for q in edge] + [at(q, foot * 0.2) for q in edge]
            f = [tuple([b + 1, b] + [b + 2 + z for z in range(e)])] + [(b + 2 + z + 1, b + 2 + z, b + 2 + e + z, b + 2 + e + z + 1) for z in range(e - 1)]
            fs += [q if hand else q[::-1] for q in f]
            cs += [c] * (2 + e) + [tuple(v * 0.6 for v in c)] * e
    out = raw(vs, fs, cs, m, 40)
    # Outwards means along n
    up = sum((C @ n).dot(p.normal) * p.area for p in out.data.polygons)
    if up < 0:
        out.data.flip_normals()
    return out


def caps(a, b, rad, m, step=0.5, shade=None):
    """Half-round tiles along a ridge."""
    a, b, shade = V(a), V(b), shade or shades(0.85, 1.08)
    k = max(1, round((b - a).length / step))
    out = []
    for i in range(k):
        p, q = a.lerp(b, i / k), a.lerp(b, (i + 1.12) / k)
        s = shade()
        out.append(tint(tube([p, q], [rad * 1.12, rad * 0.92], m, 8, 1, cap=False), lambda *_: s))
    return join(out)


def pitched(w, h, d, over, y, m, c=(0, 0, 0), rows=8, tw=0.42, ends=0.8, cap=None, trim=None, **kw):
    """Tiles for both sides of a gable roof: half width, rise and half depth of the walls, overhang, height of the wall top.
    cap is the ridge material, trim that of the boards along the gable ends."""
    c, s, z = V(c), h / w, d + over * ends
    out = []
    for k in (-1, 1):
        foot, top = V(((w + over) * k, y - over * s, 0)), V((0, y + h, 0))
        u = top - foot
        out.append(tiles(c + foot, (0, 0, 1), u, V((s * k, 1, 0)), z, u.length, m, rows, tw, **kw))
        if trim:
            for e in (-1, 1):
                q = Matrix((u.normalized(), V((0, 0, 1)).cross(u.normalized()), V((0, 0, 1)))).transposed()
                out.append(box(c + (foot + top) / 2 + V((0, -0.12, (z + 0.02) * e)), (u.length / 2 + 0.02, 0.15, 0.06), trim, 0.03, q, 1))
    out.append(caps(c + V((0, y + h + 0.03, -z - 0.05)), c + V((0, y + h + 0.03, z + 0.05)), 0.17, cap or m))
    return out


def hipped(w, d, y, h, over, m, c=(0, 0, 0), rows=8, tw=0.42, peak=(0.0, 0.0), cap=None, **kw):
    """Tiles for a roof that slopes four ways to a ridge of half size `peak`."""
    c, out = V(c), []
    a, b = w + over, d + over
    for k in range(4):
        e, l, pe, pl_ = ((b, a, peak[1], peak[0]), (a, b, peak[0], peak[1]))[k % 2]
        q = rot(0, 90 * k, 0)
        foot, top = q @ V((0, y, -e)), q @ V((0, y + h, -pe))
        u = top - foot
        r = q @ V((1, 0, 0))
        n = r.cross(u) if r.cross(u).y > 0 else u.cross(r)
        out.append(tiles(c + foot, r, u, n, lambda t, l=l, p=pl_: l + (p - l) * t, u.length, m, rows, tw, **kw))
    for sx in (-1, 1):
        for sz in (-1, 1):
            out.append(caps(c + V((a * sx, y + 0.02, b * sz)), c + V((peak[0] * sx, y + h + 0.02, peak[1] * sz)), 0.13, cap or m))
    return out


def cone(r, y, h, m, c=(0, 0, 0), rows=7, n=20, rad=None, lift=0.08, round_=0.5, shade=None, jag=0.0):
    """Tiles round a pointed roof. rad(t) shapes it, from r at the eave to nothing at the tip."""
    rad = rad or (lambda t: r * (1 - t))
    shade, vs, fs, cs, c = shade or shades(0.82, 1.1), [], [], [], V(c)
    for j in range(rows):
        t0, t1 = j / rows, min(1, (j + 1.35) / rows)
        k = max(5, round(n * (0.25 + 0.75 * rad(t0) / r)))
        for i in range(k):
            g, w = TAU * (i + 0.5 * (j % 2)) / k, TAU / k / 2 * 0.94
            p = lambda a, t, z: c + V(((rad(t) + z) * math.cos(g + a), y + h * t + z * 0.4, (rad(t) + z) * math.sin(g + a)))
            s, low = shade(), max(0, t0 - dr(0, jag) / rows)
            f = [(-w, t0 + (t1 - t0) * round_ * 0.4), (-w * 0.6, t0 + (t1 - t0) * round_ * 0.1), (0, low), (w * 0.6, t0 + (t1 - t0) * round_ * 0.1), (w, t0 + (t1 - t0) * round_ * 0.4)]
            b = len(vs)
            vs += [p(-w, t1, 0.01), p(w, t1, 0.01)] + [p(a, t, lift) for a, t in f] + [p(a, t, 0.0) for a, t in f]
            fs += [(b, b + 1, b + 6, b + 5, b + 4, b + 3, b + 2)] + [(b + 2 + z, b + 3 + z, b + 8 + z, b + 7 + z) for z in range(4)]
            cs += [s] * 7 + [tuple(v * 0.6 for v in s)] * 5
    o = raw(vs, fs, cs, m, 40)
    if sum((Ci @ p.center - c - V((0, y, 0))).dot(Ci @ p.normal) * p.area for p in o.data.polygons) < 0:
        o.data.flip_normals()
    return o


STRAW = dict(tw=0.2, round_=0.0, jag=0.14, lift=0.09)


def leaves(o, m, lo, hi, n, size, y0, y1, up=-0.25, wide=0.42, seed=1):
    """Leaves all over the skin of o, tips hanging a little, lit from the top."""
    L = random.Random(seed)
    polys = [p for p in o.data.polygons if p.area > 0]
    pick = L.choices(polys, [p.area for p in polys], k=n)
    a, b = lin(lo), lin(hi)
    vs, fs, cs = [], [], []
    for p in pick:
        q = [o.data.vertices[i].co for i in p.vertices]
        w = [L.random() + 0.05 for _ in q]
        at, e = Ci @ (sum((v * k for v, k in zip(q, w)), V()) / sum(w)), (Ci @ p.normal).normalized()
        t = V((L.uniform(-1, 1), up + L.uniform(-0.6, 0.6), L.uniform(-1, 1)))
        t = t - e * t.dot(e)
        if t.length < 0.1:
            continue
        d = (t.normalized() + e * L.uniform(0.25, 0.75)).normalized()
        s = d.cross(e).normalized()
        l = size * L.uniform(0.7, 1.25)
        k, f = len(vs), (e - d * e.dot(d)).normalized() * l * 0.1
        at = at + e * 0.01 - d * l * 0.2
        mid = at + d * l * 0.45
        vs += [at, mid + s * l * wide - f, at + d * l, mid - s * l * wide - f, mid + f * 0.6]
        fs += [(k, k + 1, k + 4), (k + 1, k + 2, k + 4), (k + 2, k + 3, k + 4), (k + 3, k, k + 4)]
        z = smooth(y0, y1, at.y) * 0.55 + 0.35 * smooth(-0.5, 0.9, e.y) + L.uniform(-0.08, 0.22)
        c = mixc(a, b, max(0, min(1, z)))
        cs += [tuple(v * 0.72 for v in c), c, tuple(v * 1.12 for v in c), c, c]
    return raw(vs, fs, cs, m, 180)


HAIR = 0x3A2418, 0x1E1A1C, 0x8A5A2E, 0xD9A441, 0xB5432A, 0xC9C4BE
SHIRTS = 0xE94F37, 0x3FA7D6, 0xFAC05E, 0x59CD90, 0xEE6FB2, 0xF7F7F7, 0x8E63D2
SKINS = 0xF2C9A1, 0x9C6B45, 0x6B4630, 0xD9A071, 0x7CC96B, 0xB6A6E8


def fan(c, S, face=(-1, 0, 0)):
    """Somebody in the crowd, seated at c and looking along `face`: hair or a cap, a scarf, arms up or not."""
    c, f = V(c), V(face).normalized()
    r = V((0, 1, 0)).cross(f)
    at = lambda x, y, z: c + r * x + V((0, y, 0)) + f * z
    n = S.randrange(7)
    shirt, i = M(f'shirt{n}', SHIRTS[n], 0.8), S.randrange(6)
    skin, h, j = M(f'fan{i}', SKINS[i], 0.7), S.randrange(6), S.randrange(7)
    hair, other = M(f'hair{h}', HAIR[h], 0.8), M(f'shirt{j}', SHIRTS[j], 0.8)
    o = [lathe([(0.001, 0.0), (0.24, 0.02), (0.27, 0.2), (0.22, 0.42), (0.12, 0.53), (0.001, 0.56)], shirt, 'y', 9, c, None, deg=80),
         ell(at(0, 0.72, 0.03), (0.185, 0.2, 0.185), skin, None, 10)]
    hat = S.random()
    if hat < 0.35:
        o += [lathe([(0.2, 0.74), (0.2, 0.83), (0.12, 0.93), (0.001, 0.96)], other, 'y', 9, c, None, deg=80), ell(at(0, 0.79, 0.2), (0.15, 0.025, 0.14), other, None, 8)]
    elif hat < 0.5:
        o += [lathe([(0.001, 1.22), (0.02, 1.2), (0.17, 0.84), (0.15, 0.82)], other, 'y', 9, c, None, deg=80)]
    else:
        o += [ell(at(0, 0.79, -0.045), (0.205, 0.17, 0.2), hair, None, 9)]
        if hat > 0.75:
            o += [ell(at(0, 0.62, -0.13), (0.18, 0.2, 0.1), hair, None, 7)]
    if S.random() < 0.3:
        o += [torus(at(0, 0.53, 0.01), 0.13, 0.05, other, None, 9, 4)]
    for s in (-1, 1):
        up = S.random() < 0.5
        hand = at(0.36 * s, 1.0 + S.uniform(-0.1, 0.12), 0.1) if up else at(0.2 * s, 0.2, 0.3)
        o += [tube([at(0.2 * s, 0.42, 0), at(0.36 * s, 0.55 if up else 0.24, 0.08), hand], [0.075, 0.06, 0.05], shirt, 5, 1, cap=False), ell(hand, 0.065, skin, None, 5),
              ell(at(0.07 * s, 0.75, 0.195), (0.03, 0.04, 0.03), black(), None, 4)]
        if up and s == 1 and S.random() < 0.35:
            o += [tube([hand - V((0, 0.05, 0)), hand + V((0, 0.55, 0))], 0.014, white(), 4, 1, cap=False), plate([(0, 0), (0.42, 0.02), (0.36, 0.14), (0.42, 0.27), (0, 0.27)], 0.02, other, Matrix((r, V((0, 1, 0)), f)).transposed(), hand + V((0, 0.27, 0)), 0)]
    return o
