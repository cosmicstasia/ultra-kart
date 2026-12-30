"""Cinder Caldera: from the hot springs up the basalt steps and in at the jaws of a stone dragon, round the
ledge inside the crater, back over the fire along the dragon's spine and off the rim to the pools again.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from place import *

np.seterr(over='ignore')
Z = 0.92
P = Place('cinder', [
    #  x     z     y    half  left   right
    (-84,   236, 12.0,  9.6,  11.,  11., 'springs'),
    (0,     236, 12.0,  9.6,  11.,  11.),
    (70,    234, 12.0,  9.4,  10.6, 10.6, 'columns'),
    (134,   212, 14.0,  9.2,  10.4, 10.4),
    (188,   166, 18.0,  9.2,  10.4, 10.4),
    (222,   108, 22.6,  9.2,  10.4, 10.4),
    (240,    44, 27.0,  9.2,  10.4, 10.4),
    (232,    -4, 29.4,  9.2,  10.4, 10.4, 'jaws'),
    (198,   -28, 30.0,  9.0,  10.2, 10.2),
    (150,   -30, 28.4,  9.0,  10.0, 10.0),
    (112,   -34, 25.6,  9.0,  10.0, 10.0),
    (82,    -58, 22.0,  9.4,  10.6, 10.6, 'ledge'),
    (42,    -86, 18.4,  9.6,  10.8, 10.8),
    (-10,   -94, 14.8,  9.6,  10.8, 10.8),
    (-60,   -78, 11.6,  9.6,  10.8, 10.8),
    (-92,   -36,  9.6,  9.6,  10.8, 10.8),
    (-92,    10, 10.0,  9.4,  10.4, 10.4),
    (-62,    40, 12.6,  9.0,  9.8,  9.8, 'spine'),
    (-10,    40, 18.0,  9.0,  9.8,  9.8),
    (42,     30, 24.0,  9.0,  9.8,  9.8),
    (90,     28, 30.0,  9.0,  9.8,  9.8),
    (124,    50, 36.0,  9.2,  10.4, 10.4, 'rim'),
    (128,    94, 42.0,  9.2,  10.4, 10.4),
    (94,    130, 47.0,  9.2,  10.2, 10.2),
    (44,    144, 50.0,  9.2,  10.2, 10.2),
    (-8,    148, 51.0,  9.2,  10.2, 10.2),
    (-50,   150, 51.0,  9.2,  10.2, 10.2),
    (-130,  154, 34.0,  9.2,  10.2, 10.2),
    (-216,  160, 18.0,  9.8,  11.4, 11.4, 'pools'),
    (-266,  174, 15.6,  9.8,  11.4, 11.4),
    (-290,  208, 14.0,  9.8,  11.4, 11.4),
    (-272,  242, 13.0,  9.8,  11.4, 11.4),
    (-222,  250, 12.4,  9.8,  11.,  11.),
    (-150,  238, 12.0,  9.6,  11.,  11.),
], ['volcano'], seed=16, zoom=Z)
L, S, c, R, on = P.L, P.S, P.c, P.R, P.on
STONE_, DARK, EMBER, HOT, CREAM, RED, GOLD, AQUA, WOOD = 0x6A626E, 0x38323C, 0xFF6A1C, 0xFFB43A, 0xF2E2BC, 0xD23A2A, 0xF4B83A, 0x36D0CC, 0x7A4A30
W = (1, 0, 0)
P.flat(on('springs', -40, 10))
throat = (S['jaws'][0] + 50, S['ledge'][0] - 8)
P.tunnel(throat, 13.0, 0.36, 1.6, 14)
launch, land1 = S['rim'][0] + 214, S['pools'][0] - 2
P.flight(launch, land1, ((0.22, -3, 1.4), (0.5, 4, 1.8), (0.78, -3, 1.0)))
spine = (S['spine'][0] + 4, S['rim'][0] - 14)
P.deck(spine)
P.camber(on('ledge', 10, -14), 2.6, 2.0, 24)
jump_ = S['ledge'][0] + 96
P.jump(jump_, 15)


def height0(x, z):
    r = np.hypot(x, z) + 7 * (fbm(x, 0, z, 0.02, 3, 5) - 0.5)
    k = Z
    n = fbm(x, 0, z, 0.013, 4, 7) - 0.45
    y = np.interp(r, [0, 74 * k, 82 * k, 104 * k, 118 * k, 140 * k, 160 * k, 215 * k, 262 * k, 330 * k, 460 * k], [-4, -4, 8, 11, 45, 56, 50, 26, 13, 10, 8])
    gul = np.abs(np.sin(np.arctan2(z, x) * 9 + 1.5 * n))
    y = y + smooth(120 * k, 160 * k, r) * smooth(330 * k, 200 * k, r) * 5 * (gul - 0.5) + 9 * n * smooth(150 * k, 220 * k, r)
    return y


ground = P.settle(height0, 24, 3, low=0.25, skip=[(jump_ - 2, jump_ + 17)])


def height(x, z):
    y = ground(x, z)
    q, t, r = P.spot(jump_ + 7.5)
    u, v = (x - q[0]) * t[0] + (z - q[2]) * t[2], (x - q[0]) * r[0] + (z - q[2]) * r[2]
    y = np.where((np.abs(u) < 7.4 + 0.12 * np.abs(v)) & (v < 13) & (v > -60) | (np.abs(u) < 5) & (np.abs(v) < 13), np.minimum(y, -3.5), y)      # the lake has got in here
    k = P.run((spine[0] - 4, spine[1] + 4))
    d = np.sqrt((np.asarray(x)[..., None] - L.pos[k[::3], 0]) ** 2 + (np.asarray(z)[..., None] - L.pos[k[::3], 2]) ** 2)
    j = d.argmin(-1)
    y = np.where(d.min(-1) < 15, np.minimum(y, L.pos[k[::3], 1][j] - 1.6), y)
    a, b = P.spot(launch)[0], P.spot(land1)[0]                                                                  # a wide gully under the long drop
    e = b - a
    u = ((np.asarray(x) - a[0]) * e[0] + (np.asarray(z) - a[2]) * e[2]) / (e[0] ** 2 + e[2] ** 2)
    v = np.abs((np.asarray(x) - a[0]) * e[2] - (np.asarray(z) - a[2]) * e[0]) / math.hypot(e[0], e[2])
    lid = a[1] + e[1] * np.clip(u, 0, 1) - 13 * np.sin(np.clip(u * 1.06, 0, 1) * math.pi) - 2.0 + 1.1 * np.maximum(v - 26, 0)
    return np.where((u > 0.012) & (u < 0.96), np.minimum(y, lid), y)


g = P.land((-325, -8, -270), (300, 92, 300), height)
for s_ in np.arange(throat[0] + 10, throat[1] - 6, 22):
    q, t, r = P.spot(s_)
    P.crag((q[0], q[2]), (30, 26), q[1] + 26, rough=1.0, seed=int(s_) % 90, flare=0.3)
for a in np.arange(0, 6.28, 0.42):                                                                          # broken teeth round the rim
    if min(abs((a - b + math.pi) % (2 * math.pi) - math.pi) for b in (-0.2, 0.75, 1.15, 1.55, 1.95)) < 0.3:
        continue
    d = 141 * Z
    P.crag((math.cos(a) * d, math.sin(a) * d), (R.uniform(13, 20), R.uniform(9, 13)), R.uniform(60, 78), rough=1.6, seed=int(a * 100) % 90, flare=0.32, yaw=-a + math.pi / 2, foot=30)
P.roads(slope=lambda s: 0.55 if s > S['pools'][0] or s < S['columns'][0] + 40 else 1.3, side=1.8, open_=0.5, cliffs=0.7)


def weigh(p, n, shade):
    x, y, z = p.T
    ash, _, rock, _ = P.wild(p, n, shade, (99, 100), (0.78, 0.6))
    r = np.hypot(x, z)
    v = fbm(x, y, z, 0.03, 3, 9)
    pale = smooth(232 * Z, 262 * Z, r + 40 * (v - 0.5)) * smooth(60, 110, z + 40 * (v - 0.5)) * smooth(20, 14, y) * (1 - rock)
    crack = smooth(6, 1.5, y) * (r < 110 * Z) + smooth(0.6, 0.72, v) * smooth(170, 120, r) * 0.9 * (y > 40)
    a, b = P.spot(launch)[0], P.spot(land1)[0]                                                                  # a river of it under the glide
    e = b - a
    u = ((x - a[0]) * e[0] + (z - a[2]) * e[2]) / (e[0] ** 2 + e[2] ** 2)
    v_ = ((x - a[0]) * e[2] - (z - a[2]) * e[0]) / math.hypot(e[0], e[2]) - 9 * np.sin(u * 9) - 7 * (v - 0.5)
    crack = np.clip(crack + smooth(6.5, 5, np.abs(v_)) * smooth(0.03, 0.08, u) * smooth(0.86, 0.8, u), 0, 1)
    return ash * (1 - pale) * (1 - crack), pale * (1 - crack), rock * (1 - crack), crack


P.skin(weigh, 0.07)


def far(x, z):
    away = np.maximum(np.maximum(-325 - x, x - 300), np.maximum(-270 - z, z - 300))
    r_ = 1 - np.abs(2 * fbm(x, 0, z, 0.0048, 4, 40) - 1)
    return height0(x, z) + smooth(0, 330, away) * 210 * np.maximum(r_ - 0.42, 0)


P.hills(far, (-1100, -1050, 1100, 1100), 14, weigh)

# ---- the road ------------------------------------------------------------------------------------
P.lay((3, (S['pools'][0] + 10, L.len - 60), 16), (2, on('ledge', 10, -30), 14), (1, (spine[0] - 2, spine[1] + 2), 3), (1, (launch - 30, launch), 3), soft=3)
P.walls()
wall_ = [(-0.4, 0.8, 0.5, STONE_), (0.8, 1.05, 0.62, 0x857C88)]
bam = ([(0.42, 0.58, 0.1, 0xC89A5A), (0.9, 1.08, 0.1, 0xC89A5A)], (4, 1.35, 0.13, WOOD))
P.fence((S['pools'][0] + 4, L.len + S['columns'][0]), 0, *bam)
P.fence((S['columns'][0], throat[0] - 20), 0, wall_, (7, 1.5, 0.5, DARK, EMBER))
P.fence((S['ledge'][0], jump_ - 1), 0, wall_), P.fence((jump_ + 16, spine[0]), 0, wall_, (9, 1.5, 0.5, DARK, EMBER))
P.fence((spine[1], launch - 1), 0, wall_, (7, 1.5, 0.5, DARK, EMBER))
P.curb((RED, CREAM), skip=((throat[0] - 26, throat[1]), on('ledge', 0, 0), (spine[0] - 4, spine[1] + 4), (launch - 24, S['pools'][0] + 8)))
P.sides(on('springs', 0, 0), 0.6, 0.2, CREAM, 0.8), P.sides(on('columns', 0, 0), 0.6, 0.2, HOT, 0.7), P.sides((spine[1], launch - 14), 0.6, 0.2, HOT, 0.7)
P.keep(3, 0.5)
P.sky((launch - 4, land1 + 14))

# ---- the hot springs ------------------------------------------------------------------------------------


def pool(x, z, r_, y=None, kind=0):
    """Water in a basin of its own making, with a coloured rim."""
    y = P.y(x, z) if y is None else y
    n = 26
    a = np.linspace(0, 2 * math.pi, n + 1)
    w = 1 + 0.16 * np.sin(a * 3 + x) + 0.08 * np.sin(a * 5 + z)
    w[-1] = w[0]
    rows = [(1.12, -2.6, 0xD8C08A), (1.1, 0.25, 0xE8CC8C), (1.05, 0.5, 0xF2E2BC), (0.99, 0.46, 0xF0B84A), (0.95, 0.25, (0xE8902E, 0xF0C848)[kind % 2])]
    pts = [np.stack([x + np.cos(a) * w * r_ * k, 0 * a + y + h, z + np.sin(a) * w * r_ * k], 1) for k, h, _ in rows]
    for (p0, p1), (_, _, col) in zip(zip(pts, pts[1:]), rows[1:]):
        p_ = np.concatenate([p0, p1])
        i = np.arange(n)
        N = norm(np.concatenate([np.stack([np.cos(a), 0 * a + 0.9, np.sin(a)], 1)] * 2))
        C = np.ones((len(p_), 4))
        C[:, :3] = rgb(col)
        P.m.add(p_, N, C, (0.8, 0), np.concatenate([np.stack([i, i + n + 1, i + 1], 1), np.stack([i + 1, i + n + 1, i + n + 2], 1)]))
    lv = y + 0.32
    cols = [(0.97, 0xBFF0C8), (0.86, 0x7CE8D0), (0.68, AQUA), (0.42, 0x1AA8C8), (0.0, 0x1478B0)] if kind != 2 else [(0.97, 0xF8E08A), (0.86, 0xF0B848), (0.68, 0x8AD890), (0.42, 0x36C8C0), (0.0, 0x1A90B8)]
    for (k0, c0), (k1, c1) in zip(cols, cols[1:]):
        p_ = np.concatenate([np.stack([x + np.cos(a) * w * r_ * k, 0 * a + lv, z + np.sin(a) * w * r_ * k], 1) for k in (k0, max(k1, 0.01))])
        C = np.ones((len(p_), 4))
        C[:n + 1, :3], C[n + 1:, :3] = rgb(c0), rgb(c1)
        i = np.arange(n)
        P.m.add(p_, np.tile(UP, (len(p_), 1)), C, (0.12, 0), np.concatenate([np.stack([i, i + n + 1, i + 1], 1), np.stack([i + 1, i + n + 1, i + n + 2], 1)]))


def terraces(s_, sd, off, steps, wide):
    """White steps with water standing on every one, climbing away from the road."""
    o, t, r = P.edge(s_, sd, off)
    f = r * sd
    if not c.fits(o + f * steps * 2.4, t, (wide, steps * 2.6)):
        return
    o[1] = P.y(o[0], o[2])
    for k in range(steps):
        w = wide * (1 - 0.5 * k / steps)
        n = max(3, int(w / 3.2))
        for j in range(n):
            u = (j + 0.5) / n * 2 - 1
            q = o + f * (k * 4.0 + 2.0 + 1.6 * math.cos(u * 2)) + t * u * w
            rr = w / n * R.uniform(1.15, 1.45)
            h = 1.35 * k + R.uniform(-0.1, 0.3)
            P.lathe(q, [(rr * 0.8, h - 3.0), (rr * 1.02, h + 0.1), (rr, h + 0.35), (rr * 0.9, h + 0.32), (rr * 0.88, h + 0.18)], [0xE8D8B0, CREAM, 0xFFF6DC, 0xF0B84A], 14, 0.7, yaw=j)
            P.lathe(q, [(rr * 0.9, h + 0.2), (rr * 0.5, h + 0.2), (0.02, h + 0.2)], [0x9CF0DC, AQUA], 14, 0.1)
            if k and R.random() < 0.6:
                e = q - f * rr * 1.0
                P.tube([e + UP * (h + 0.2), e - f * 0.3 + UP * (h - 0.2), e - f * 0.4 + UP * (h - 1.3)], [0.2, 0.26, 0.4], 0xC8FFF4, 5, 0.2)
    c.taken.append(((o + f * steps * 2.2)[[0, 2]], t[[0, 2]], f[[0, 2]], wide, steps * 2.4))


for s_, sd, st, w in ((L.len - 40, -1, 7, 15), (L.len + 44, -1, 8, 18), (L.len + 10, 1, 5, 13), (L.len + 92, 1, 6, 14), (S['pools'][0] + 60, 1, 5, 11), (S['pools'][0] + 118, 1, 6, 12), (S['pools'][0] + 176, -1, 6, 14)):
    terraces(s_, sd, 2.0, st, w)


def bath(p, x, f, w=6.0):
    """An open bath house: posts, a deep roof and lanterns."""
    P.m.box(p + UP * 0.4, (w, 0.5, 4.4), WOOD, x, f)
    for a in np.linspace(-1, 1, 4):
        for b in (-1, 1):
            P.beam(p + x * a * (w - 0.4) + f * b * 3.9, p + x * a * (w - 0.4) + f * b * 3.9 + UP * 5, 0.18, 0x9A5A34)
    P.m.box(p + UP * 2.4 - f * 3.8, (w - 0.4, 1.7, 0.1), CREAM, x, f)
    for lv, k in ((5.0, 1.0), (7.6, 0.55)):
        for sg in (-1, 1):
            q = [p + x * -w * 1.14 * k + f * sg * 5.6 * k + UP * lv, p + x * w * 1.14 * k + f * sg * 5.6 * k + UP * lv, p + x * w * 0.8 * k + UP * (lv + 2.6), p + x * -w * 0.8 * k + UP * (lv + 2.6)]
            q = q if np.cross(q[1] - q[0], q[2] - q[0])[1] > 0 else q[::-1]
            P.m.face(q, 0xC8402E, 0.6), P.m.face(q[::-1], 0x7A2A20, 0.8)
            e = [p + x * sg * w * 1.14 * k + f * 5.6 * k + UP * lv, p + x * sg * w * 1.14 * k - f * 5.6 * k + UP * lv, p + x * sg * w * 0.8 * k + UP * (lv + 2.6)]
            P.m.face(e, 0xB03828), P.m.face(e[::-1], 0x7A2A20)
        P.beam(p - x * w * 0.84 * k + UP * (lv + 2.65), p + x * w * 0.84 * k + UP * (lv + 2.65), 0.22, GOLD, 0.4)
    for a in (-0.6, 0, 0.6):
        P.lathe(p + x * a * w + f * 4.4 + UP * 3.7, [(0.05, -0.5), (0.4, -0.2), (0.4, 0.3), (0.05, 0.6)], HOT, 8, 1.0, GLOW)


for s_, sd, off in ((L.len + 24, 1, 14), (L.len - 72, 1, 7), (S['pools'][0] + 84, 1, 8), (S['pools'][0] + 150, -1, 7), (S['pools'][0] + 210, 1, 7), (L.len + 68, 1, 7)):
    o, t, r = P.edge(s_, sd, off)
    f = -r * sd
    if c.fits(o, t, (7, 5.6)):
        o[1] = P.y(o[0], o[2])
        bath(o, np.cross(UP, f), f)
        c.taken.append((o[[0, 2]], t[[0, 2]], r[[0, 2]], 7, 5.6))
n_ = 0
for r_ in (15, 12, 11, 10, 9, 8, 8, 7, 7, 6, 6, 5.5, 5, 5, 4.5, 4.5, 4, 4, 4, 3.5, 3.5, 3.5, 3, 3, 3, 3, 2.5, 2.5, 2.5, 2.5):                      # as many as will go
    for _ in range(60):
        x, z = R.uniform(-316, 90), R.uniform(150, 292)
        if not c.fits((x, 0, z), (1, 0, 0), (r_ * 1.24, r_ * 1.24)):
            continue
        ys = [P.y(x + math.cos(a) * r_, z + math.sin(a) * r_) for a in np.arange(8) * math.pi / 4]
        if max(ys) - min(ys) > 1.0 + 0.1 * r_ or max(ys) > 21:
            continue
        pool(x, z, r_, min(max(ys), P.y(x, z) + 0.8) - 0.1, n_ % 3)
        c.taken.append((np.array([x, z]), np.array([1, 0]), np.array([0, 1]), r_ * 1.15, r_ * 1.15))
        n_ += 1
        break
print('  pools', n_)
for s_ in (L.len - 14, L.len + 118, L.len + 66):
    for sd in (-1, 1):
        o, t, r = P.edge(s_, sd, 4)
        if c.fits(o - r * -sd * 2, t, (6.5, 3.5)):
            o[1] = P.y(o[0], o[2])
            P.crowd(o, t, -r * sd, 6, 4, (WOOD, 0x9A5A34), (RED, HOT, AQUA, CREAM, 0x8A5AC8))
for s_ in np.arange(L.len - 80, L.len + S['columns'][0] + 6, 20):                                            # banners and lanterns
    for sd in (-1, 1):
        o, t, r = P.edge(s_, sd, 0.7)
        P.tube([o - UP, o + UP * 7.4], 0.15, WOOD, 6)
        P.m.box(o + UP * 5.2 + t * 0.9, (0.75, 1.9, 0.04), (RED, HOT, AQUA)[int(s_ / 20) % 3], t, r, 0.9)
        P.lathe(o + UP * 7.7, [(0.05, -0.5), (0.45, -0.1), (0.4, 0.4), (0.05, 0.6)], HOT, 8, 1.0, GLOW)

# ---- basalt columns, shoulder to shoulder ---------------------------------------------------------------------


def columns(s0, s1, sd, rows, rise, off=0.9, r_=1.35):
    for s_ in np.arange(s0, s1, r_ * 1.72):
        for k in range(rows):
            o, t, r = P.edge(s_ + (k % 2) * r_ * 0.86, sd, off + r_ + k * r_ * 1.5)
            if L.flags[P.i(s_)] & (GAP | INDOOR) or not c.fits(o, t, (r_ * 0.5, r_ * 0.5)):
                continue
            y = P.y(o[0], o[2])
            h = max(o[1] - y, 0) + rise * (0.25 + k * 0.5) + R.uniform(0, 1.6) + 1.2 * math.sin(s_ * 0.12)
            col = tint(STONE_, R.choice((0x4A4450, 0x8A8290, 0x6A5A60)), 0.6)
            P.lathe((o[0], y - 1.5, o[2]), [(r_ * 0.97, 0), (r_ * 0.97, h + 1.4), (r_ * 0.9, h + 1.5), (0.01, h + 1.56)], [tint(col, 0, 0.2), tint(col, 0xFFFFFF, 0.15), tint(col, 0xFFFFFF, 0.22)], 6, 0.75, yaw=0.3)


columns(S['columns'][0] + 6, S['jaws'][0] + 4, -1, 4, 5.0), columns(S['columns'][0] + 6, S['jaws'][0] - 6, 1, 3, 2.0)
columns(S['rim'][0] + 20, launch - 26, 1, 3, 2.4), columns(S['rim'][0] + 10, launch - 60, -1, 2, 1.6)

# ---- the dragon ------------------------------------------------------------------------------------------------------
hs = throat[0] - 8
hq, ht, hr = P.spot(hs)
yaw = math.atan2(-ht[0], -ht[2])                                                                                  # its face is towards you; z runs out of its mouth


def head(x, y, z):
    ax = np.abs(x)
    skull = d_egg(x, y - 21, z + 9, (19, 12.5, 18))
    snout = d_box(x, y - 18.2 - 0.05 * z, z - 11, (10.5, 3.4, 17), 3.5)
    d = smin(skull, snout, 5)
    d = smin(d, d_egg(ax - 5.4, y - 23.4, z - 25, (3.2, 2.6, 3.6)), 1.6)                                              # nostrils
    d = np.maximum(d, -d_egg(ax - 5.6, y - 23.9, z - 27.9, (1.5, 1.2, 1.8)))
    d = smin(d, d_rod(ax, y, z, (6, 27.5, 10), (15, 30.5, -4), 2.6, 3.4), 2.2)                                         # brows
    d = np.maximum(d, -d_egg(ax - 12.4, y - 25.4, z - 5.4, (3.9, 2.7, 3.6)))
    jaw = np.maximum(d_box(x, y + 2.2, z - 1.5, (14.5, 1.9, 16.5), 1.6), -9.6 + 0 * x)
    cheek = d_box(ax - 15.0, y - 7, z + 7.5, (3.0, 10.5, 8.5), 2.4)
    d = smin(d, smin(jaw, cheek, 3.5), 2.5)
    for a, b, r0, r1 in (((11, 31, -8), (20, 43, -20), 3.4, 2.2), ((20, 43, -20), (22, 55, -25), 2.2, 0.4), ((17, 24, -10), (28, 30, -19), 2.6, 1.6), ((28, 30, -19), (33, 38, -22), 1.6, 0.3), ((17, 12, -8), (27, 11, -15), 2.2, 0.4)):
        d = smin(d, d_rod(ax, y, z, a, b, r0, r1), 1.0)
    hole = np.maximum(ax - 11.3 + 0.35 * np.maximum(y - 9, 0), np.maximum(y - 14.0 - 0.07 * z, -y - 0.5))
    d = smax(d, -hole, 0.8)
    for zz in np.arange(-1, 26, 4.4):                                                                                   # teeth above and below
        for a in (10.2 - 0.03 * zz,):
            d = np.minimum(d, d_rod(ax, y, z, (a, 16.4, zz), (a + 0.2, 10.4 - 0.7 * math.cos(zz), zz + 0.4), 1.5, 0.15))
        if zz < 18:                                                                                                        # the front ones would stand in the road
            d = np.minimum(d, d_rod(ax, y, z, (12.5, 0, zz), (12.2, 4.2, zz + 0.3), 1.35, 0.15))
    for a in (0.0, 3.4, 6.8):
        d = np.minimum(d, d_rod(ax, y, z, (a, 16.5, 26.4 - a * 0.25), (a, 11.6, 27.0 - a * 0.25), 1.4, 0.15))
    k = np.abs(((z * 0.9 + 40) % 7) - 3.5)
    ridge = np.maximum(ax - 0.9 - 0.25 * k, np.maximum(y - 36.5 + 0.5 * k * 2 - np.maximum(z, 0) * 0.42, 25 - y))
    return np.minimum(d, np.maximum(ridge, np.abs(z + 3) - 18))


def head_col(p, n):
    x, y, z = p.T
    ax = np.abs(x)
    out = np.tile(rgb(0x5E5662), (len(p), 1))
    v = fbm(x, y, z, 0.25, 3, 4)[:, None]
    out = out * (0.75 + 0.5 * v) * np.clip(0.9 + 0.35 * n[:, 1:2], 0.5, 1.3)
    tooth = (((ax > 8.2) & (ax < 13.6) & (y > 0.2) & (y < 16) & (z > -3) & (z < 27) & (d_box(ax - 15.0, y - 7, z + 7.5, (3.0, 10.5, 8.5), 2.4) > 0.8)) | ((ax < 8.6) & (z > 23.6) & (y < 15.6) & (y > 5)))
    out[tooth] = rgb(0xF2E6CC)
    horn = (np.hypot(ax - 21, y - 48) < 14) & (y > 35) | (ax > 22.4)
    out[horn] = rgb(0xC8B090) * (0.7 + 0.3 * smooth(30, 55, y[horn])[:, None])
    inn = (ax < 11.6) & (y > 9) & (y < 17) & (n[:, 1] < -0.3)
    out[inn] = rgb(0x9A3A2A)
    out[(ax < 1.6) & (y > 27.5) & (n[:, 1] < 0.6)] = rgb(0xC8502A)
    return out


P.sculpt(hq, (-36, -6, -30), (36, 58, 32), head, head_col, yaw, 0.55, 0.85, adaptivity=0.02)
hx, hf = np.cross(UP, -ht), -ht
at = lambda a, y, b: hq + hx * a + UP * y + hf * b
for sg in (-1, 1):
    P.sculpt(at(sg * 12.2, 25.3, 5.0), (-4, -3, -4), (4, 3, 4), lambda x, y, z: d_egg(x, y, z, (3.3, 2.3, 3.0)), lambda p, n: np.where((np.abs(p[:, 0] - sg * 0.6) < 0.55)[:, None], rgb(0x2A0A08), rgb(0xFFB020)), yaw, 0.4, 1.1, GLOW)
    P.lamp(at(sg * 14, 26, 11), 0xFF9A30, 900_000, 20)
    for k in range(4):                                                                                                    # smoke from its nose
        P.lathe(at(sg * (5.6 + k * 0.7), 25 + k * 2.3, 29 + k * 1.3), [(0.02, -1.2 - 0.4 * k), (0.9 + 0.35 * k, -0.6 - 0.2 * k), (1.1 + 0.45 * k, 0.1), (0.7 + 0.3 * k, 0.8 + 0.3 * k), (0.02, 1.2 + 0.4 * k)], tint(0x8A7A80, 0xC8B8B8, k / 4), 8, 1.0)
P.lamp(at(0, 9, 2), 0xFF7A2A, 2_600_000, 30)
c.taken.append((hq[[0, 2]], hx[[0, 2]], hf[[0, 2]], 21, 28))
for k, s_ in enumerate(np.arange(throat[0] + 10, throat[1], 11)):                                                             # down its throat
    for sd in (-1, 1):
        o, t, r = P.edge(s_, sd, 0.4)
        P.tube([o - UP, o + UP * 4 + r * sd * 0.2, o + UP * 9.4 - r * sd * 2.0, o + UP * 12.4 - r * sd * 6.4], [0.9, 0.85, 0.7, 0.3], 0xD8C4A0, 8, 0.8)
        if k % 2:
            P.lathe(o + r * sd * 0.2 + t * 5, [(0.4, -0.2), (1.1, 0.2), (0.05, 0.9)], EMBER, 7, 1.0, GLOW)
    P.lamp(P.spot(s_ + 5)[0] + UP * 5, 0xFF7030, 800_000, 20)

# Its back carries the road across the lake
P.slab(spine, 2.2, 0x5E5662, 0x443E4A, 1.0)
for k, s_ in enumerate(np.arange(spine[0] + 5, spine[1] - 2, 7.6)):
    q, t, r = P.spot(s_)
    big_ = 1 + 0.5 * math.sin((s_ - spine[0]) / (spine[1] - spine[0]) * math.pi)
    for sd in (-1, 1):
        o = P.edge(s_, sd, 1.3)[0]
        pl = [o - t * 2.7 - UP * 1.4, o + t * 2.7 - UP * 1.4, o + t * 2.2 + UP * 2.4 * big_ + r * sd * 0.5, o - t * 1.0 + UP * 5.6 * big_ + r * sd * 1.4, o - t * 2.6 + UP * 2.0 * big_ + r * sd * 0.4]      # plates
        nn = r * sd * 0.35
        for e, sh in ((1, 0), (-1, 1)):
            f_ = [v + nn * e for v in pl]
            f_ = f_ if np.cross(f_[1] - f_[0], f_[2] - f_[0]) @ (r * sd * e) > 0 else f_[::-1]
            P.m.face(f_, (0x8A5A4A, 0x6E4A48)[k % 2], 0.8, shade=[0.7, 0.7, 1, 1.25, 1])
        for u, v in zip(pl, pl[1:] + pl[:1]):
            P.beam(u, v, 0.4, 0xC87A4A if v[1] > o[1] + 2 else 0x5E5662, 0.8)
        rib = [P.spot(s_, sd * a, b)[0] for a, b in ((8, -1.6), (12.6, -5), (13.6, -11), (10.6, -17), (6, -20.5))]                                        # ribs hang below
        P.tube(rib, [1.0, 0.95, 0.8, 0.55, 0.15], 0xD8C4A0, 8, 0.8)
    P.lathe(q - UP * 3.2, [(0.3, -2.6), (3.4, -1.2), (3.8, 0.6), (1.4, 1.6)], 0xC8B494, 10, 0.85)
for s_, up in ((spine[0] - 1, 0), (spine[1] + 1, 0)):
    q, t, r = P.spot(s_)
P.trestle((spine[0] + 30, spine[1] - 24), 0x5E5662, 30, 1.6, brace=60)

# ---- fire ----------------------------------------------------------------------------------------------------------------


def fall(a, top, wide, r0=112 * Z, r1=83 * Z):
    """Lava pouring down the inside of the crater. a: which way from the middle."""
    d = np.array([math.cos(a), 0, math.sin(a)])
    x = np.array([-d[2], 0, d[0]])
    prof = np.array([(r0 + 16, top + 1.0), (r0 + 5, top + 0.4), (r0, top - 4), (r0 - 2.6, top * 0.6), (r0 - 3.5, top * 0.28), (r0 - 4.6, 0.2)])
    U, V = np.meshgrid(np.linspace(-1, 1, 25), np.linspace(0, 5, 34), indexing='ij')
    ra, ya = [np.interp(V, np.arange(6), prof[:, k]) for k in (0, 1)]
    ed = 1 + 0.16 * np.sin(V * 2.6 + a) + 0.1 * V / 5
    ra = ra + 1.6 * (fbm(U * 5 + a, V * 0.4, 0 * U, 1.0, 3, 5) - 0.5) - 1.6 * U ** 4
    pts = d * ra[..., None] + x * (U * wide * ed)[..., None] + UP * ya[..., None]
    v = fbm(U * wide * 0.34 + a * 9, V * 1.5, 0 * U, 1.0, 4, 6)
    h = np.clip((v - 0.36) * 3.2, 0, 1) * (1 - 0.75 * U ** 6)
    col = np.ones((*U.shape, 4))
    col[..., :3] = np.where(h[..., None] < 0.5, mix(rgb(0x9A1E08), rgb(0xFF5A10), h[..., None] * 2), mix(rgb(0xFF5A10), rgb(0xFFC850), h[..., None] * 2 - 1))
    nv = U.shape[1]
    i = (np.arange(U.shape[0] - 1)[:, None] * nv + np.arange(nv - 1)).ravel()
    T = np.concatenate([np.stack([i, i + 1, i + nv], 1), np.stack([i + 1, i + nv + 1, i + nv], 1)])
    q = pts.reshape(-1, 3)
    if np.cross(q[T[0][1]] - q[T[0][0]], q[T[0][2]] - q[T[0][0]]) @ (UP * 0.6 - d) < 0:
        T = T[:, ::-1]
    P.m.add(q, np.tile(norm(UP * 0.4 - d), (len(q), 1)), col.reshape(-1, 4), (0.62, GLOW), T)
    P.lamp(d * (r0 - 14) + UP * 14, 0xFF7A20, 5_000_000, 60)


for a, w in ((-2.55, 7), (3.0, 5), (2.3, 6), (-1.05, 4)):
    e = np.array([math.cos(a), 0, math.sin(a)])
    ys = [P.y(*(e * r_)[[0, 2]]) for r_ in np.arange(100 * Z, 130 * Z, 2)]
    fall(a, max(ys[:12]) * 0.96 + 0.5, w)
n_ = 0
for _ in range(500):                                                                                                       # islands of crust in the lake
    a, d = R.uniform(0, 6.28), 74 * Z * math.sqrt(R.random())
    x, z = math.cos(a) * d, math.sin(a) * d
    r_ = R.uniform(1.6, 5)
    if c.fits((x, 0, z), (1, 0, 0), (r_, r_)) and P.y(x, z) < -1:
        P.lathe((x, 0, z), [(r_ * 1.05, -0.6), (r_, 0.3), (r_ * 0.86, 0.55), (0.02, 0.75)], [0x5A3A34, 0x3E363C, 0x46404A], 7, 0.95, yaw=a)
        c.taken.append((np.array([x, z]), np.array([1, 0]), np.array([0, 1]), r_ + 0.4, r_ + 0.4))
        n_ += 1
    if n_ > 60:
        break
P.lamp(np.array([0, 20.0, 0]), 0xFF6A20, 14_000_000, 90), P.lamp(np.array([-60.0, 18.0, 20]), 0xFF6A20, 6_000_000, 60)
for s_ in np.arange(jump_ + 30, spine[0] - 6, 20):                                                                          # standing fires round the ledge
    for sd in (1,):
        o, t, r = P.edge(s_, sd, 2.4)
        o[1] = P.y(o[0], o[2])
        P.lathe(o, [(0.7, -0.5), (0.5, 2.6), (1.4, 3.4), (1.5, 3.9), (1.1, 3.9)], [DARK, STONE_, STONE_, EMBER], 8, 0.8)
        for k in range(3):
            P.lathe(o + UP * 3.8 + np.array([math.cos(k * 2.1), 0, math.sin(k * 2.1)]) * 0.4, [(0.1, 0), (0.55, 0.6), (0.02, 1.9 + 0.4 * k)], (EMBER, HOT, 0xFFE08A)[k], 6, 1.4, GLOW)

# ---- the rest of the mountain ------------------------------------------------------------------------------------------------
P.scatter(['basalt0', 'basalt1'], 46, (-318, -262, 294, 292), lambda x, y, z: np.hypot(x, z) > 190 and y > 7, (0.8, 1.9), None, 2, 3)
P.scatter(['obsidian0', 'obsidian1'], 60, (-318, -262, 294, 292), lambda x, y, z: np.hypot(x, z) > 160 and y > 7, (0.7, 1.7), None, 2, 3)
P.scatter(['rock0', 'rock1', 'rock2'] if 'rock0' in P.size else ['obsidian0'], 80, (-318, -262, 294, 292), lambda x, y, z: np.hypot(x, z) > 160 and y > 7, (0.5, 2), None, 1.6, 3)
n_ = 0
for _ in range(4200):                                                                                                               # the only trees that like it here
    x, z = R.uniform(-318, 290), R.uniform(90, 292)
    y = P.y(x, z)
    if not (9 < y < 33) or not c.fits((x, y, z), (1, 0, 0), (1.6, 1.6)) or abs(P.y(x + 2, z) - y) > 1.6:
        continue
    P.pine(x, z, R.uniform(7, 13), 0x4A6A4E, 0x8A9A5A, None, np.hypot(L.pos[::6, 0] - x, L.pos[::6, 2] - z).min() > 34)
    c.taken.append((np.array([x, z]), np.array([1, 0]), np.array([0, 1]), 1.6, 1.6))
    n_ += 1
    if n_ > 230:
        break
P.verge(['rock0', 'obsidian0', 'rock1'] if 'rock0' in P.size else ['obsidian0'], 9, size=(0.35, 0.8), least=6)

# ---- what there is to do -------------------------------------------------------------------------------------------------------------
P.boxes(S['springs'][0] + 92, -5.6, -1.9, 1.9, 5.6)
P.boxes(S['columns'][0] + 96, -4.8, 0, 4.8)
P.boxes(S['jaws'][0] + 16, -4.8, 0, 4.8)
P.boxes(jump_ + 64, -5, 0, 5)
P.boxes(spine[0] + 84, -4.6, 0, 4.6)
P.boxes(S['rim'][0] + 104, -4.8, 0, 4.8)
P.boxes(S['pools'][0] + 98, -5.4, 0, 5.4)
P.pads((S['springs'][0] + 56, 4.8), (S['columns'][0] + 50, 0), (S['columns'][0] + 150, 4.6), (throat[0] + 20, 0), (S['ledge'][0] + 40, 4.8), (jump_ + 110, -4.8), (spine[0] + 40, 0), (S['rim'][0] + 60, -4.6), (S['pools'][0] + 30, 0), (S['pools'][0] + 190, 4.8))
P.kick(S['columns'][0] + 122, 4.6), P.kick(S['pools'][0] + 64, 4.8), P.kick(S['rim'][0] + 134, -4.6)
for k, (s_, d_) in enumerate(((S['ledge'][0] + 66, 5), (jump_ + 40, -5), (jump_ + 88, 5), (spine[0] + 60, 0), (S['rim'][0] + 84, 4.6))):
    P.machine('flame', s_, d_, 3.4, 0.3 * k, 2.6)
P.machine('vent', S['pools'][0] + 124, -4.6, 3.6, 0.0, 2.8), P.machine('vent', S['pools'][0] + 146, 4.6, 3.6, 0.5, 2.8)
c.mark('mover', S['columns'][0] + 74, 0.6, 0.7), c.mark('mover', S['pools'][0] + 222, 0.6, 0.8)
P.save()
