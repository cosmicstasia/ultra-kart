"""Sugar Rush Valley: out of a gingerbread village, over the syrup on a wafer bridge, round and up
through the inside of a birthday cake, off its icing and through a doughnut, then jellies,
marshmallows and a wood of lollipops.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from place import *

CX, CZ = 0, -250
P = Place('sugar', [
    #  x     z     y    half  left   right
    (62,    22,  4.0,  8.6,  9.6,  9.6, 'town'),
    (10,    20,  4.0,  8.6,  9.6,  9.6),
    (-44,   18,  4.2,  8.6,  9.6,  9.6),
    (-96,   -2,  5.0,  8.6,  10.,  10., 'wafer'),
    (-126,  -46, 6.0,  8.2,  9.0,  9.0),
    (-118,  -98, 7.6,  8.2,  9.0,  9.0),
    (-90,  -144, 9.2,  8.6,  10.,  10., 'bake'),
    (-64,  -190, 10.4, 8.4,  9.4,  9.4, 'cake'),
    (-48,  -240, 12.6, 8.2,  9.0,  9.0),
    (-35,  -282, 15.6, 8.2,  9.0,  9.0),
    (0,    -298, 18.8, 8.2,  9.0,  9.0),
    (35,   -284, 22.0, 8.2,  9.0,  9.0),
    (48,   -250, 25.2, 8.2,  9.0,  9.0),
    (35,   -216, 28.4, 8.2,  9.0,  9.0),
    (2,    -198, 31.0, 8.2,  9.0,  9.0),
    (-40,  -188, 32.0, 8.6,  10.,  10., 'icing'),
    (-73,  -214, 32.0, 8.6,  10.,  10.),
    (-79,  -256, 32.0, 8.6,  10.,  10.),
    (-60,  -302, 32.2, 8.6,  10.,  10.),
    (-18,  -327, 32.3, 9.0,  10.5, 10.5),
    (34,   -326, 32.8, 9.0,  10.,  10., 'off'),
    (110,  -318, 26.0, 9.0,  10.,  10.),
    (184,  -304, 9.0,  10.,  12.,  12., 'jelly'),
    (240,  -278, 7.6,  11.,  13.,  13.),
    (270,  -226, 6.0,  10.,  12.,  12.),
    (256,  -172, 3.4,  12.,  13.5, 13.5, 'mallow'),
    (214,  -132, 2.8,  15.,  16.,  16.),
    (172,  -100, 2.8,  12.,  13.,  13.),
    (150,  -58,  4.0,  8.6,  10.,  10., 'lolly'),
    (178,  -14,  5.4,  8.6,  10.,  10.),
    (172,   30,  5.0,  8.6,  10.,  10.),
    (122,   32,  4.2,  8.6,  9.8,  9.8),
], ['candy'], seed=11)
L, S, c, R, on = P.L, P.S, P.c, P.R, P.on
PINK, HOT, WHITE, CHOC, RED, MINT, YEL, SPONGE = 0xFF9CC6, 0xFF5FA0, 0xFFF9F4, 0x5E3424, 0xE8283A, 0x7FE0C8, 0xFFD85A, 0xF2C988
STRIPE = [RED, WHITE]
SWEETS = [0xFF4697, 0x53D9DB, 0xFFC641, 0x8AE05A, 0xB98CFF, 0xFFFFFF]

launch = S['off'][0] + 14
land_at = S['jelly'][0] - 12
P.flight(launch, land_at, ((0.18, -3, 0.4), (0.44, 0, 1.5), (0.62, 3, 0.8), (0.82, -3, -0.6)))
inside = on('cake', 10, -12)
P.tunnel(inside, 11.8, 0.55, 0.0, 16)
P.waves(on('jelly', 34, -16), 1.6, 38)
bridge = on('wafer', 24, -20)
P.deck(bridge)
lake = on('mallow', 6, -6)
P.deck(lake)
P.flat(lake)
P.flat(on('town', -20, 10))


def height(x, z):
    v = fbm(x, 0, z, 0.012, 4, 5)
    y = 3.8 + 17 * (v - 0.4) + 2 * (fbm(x, 0, z, 0.05, 2, 8) - 0.5)
    # Syrup: a river out of a lake
    lake = np.hypot((x - 214) / 1.35, z + 138) - 62
    riv = 1e9
    pts = [(-420, -40), (-200, -90), (-122, -72), (-60, -84), (20, -116), (90, -120), (170, -130)]
    for (ax, az), (bx, bz) in zip(pts, pts[1:]):
        t = np.clip(((x - ax) * (bx - ax) + (z - az) * (bz - az)) / ((bx - ax) ** 2 + (bz - az) ** 2), 0, 1)
        riv = np.minimum(riv, np.hypot(x - ax - (bx - ax) * t, z - az - (bz - az) * t) - 15)
    wet = np.minimum(lake, riv) + 6 * (fbm(x, 0, z, 0.04, 2, 3) - 0.5)
    y = np.maximum(y, 2.0)
    return mix(-3, y, smooth(-4, 16, wet))


ground = P.settle(height, 46, 6, skip=[on('cake', 0, 0), on('icing', 0, 0), on('off', 0, 0)], low=0.2)
g = P.land((-215, -8, -375), (330, 74, 100), ground)

R1, R2, T1, T2 = 95.0, 61.0, 31.9, 47.0


def drip(ang, seed):
    a = np.abs(np.sin(ang * 9 + 1.7 * np.sin(ang * 4 + seed) + seed))
    return 2.5 + 6.5 * a ** 2.2


def cake(x, y, z):
    r = np.hypot(x, z)
    out = 1e9
    for rad, top, low in ((R1, T1, -8), (R2, T2, 20), (28.0, 57.0, 40)):
        out = np.minimum(out, smax(r - rad + 0.9, np.maximum(y - top, low - y), 0.4))
    return out


P.add((CX, 0, CZ), 100, cake, 0.6)
P.roads(slope=lambda s: None if S['cake'][1] - 14 < s < launch + 30 else 0.55, side=2.0, over=0.14, open_=0.9)


def weigh(p, n, shade):
    x, y, z = p[:, 0] - CX, p[:, 1], p[:, 2] - CZ
    r, ang = np.hypot(x, z), np.arctan2(z, x)
    v = fbm(p[:, 0], 0, p[:, 2], 0.05, 3, 4)
    grow = smooth(0.7, 2.0, y + (v - 0.5) * 2)
    a = np.stack([1 - grow, grow, 0 * y, 0 * y], 1)
    choc = smooth(0.72, 0.5, n[:, 1])
    a = a * (1 - choc)[:, None] + np.array([0, 0, 1, 0]) * choc[:, None]
    on_ = (r < R1 + 0.6) & (y > 0.5)
    band = (y - 1.0) % 7.6
    b = np.zeros((len(p), 4))
    b[:, 0] = 1
    b[(band < 1.7) | (n[:, 1] > 0.6)] = (0, 0, 0, 1)
    b[(band > 3.4) & (band < 4.4) & (n[:, 1] < 0.6)] = (0, 0, 1, 0)
    a[on_] = b[on_]
    return a.T


P.skin(weigh, 0.012)


def far(x, z):
    away = np.maximum(np.maximum(-215 - x, x - 330), np.maximum(-375 - z, z - 100))
    return height(x, z) + smooth(10, 240, away) * (70 * fbm(x, 0, z, 0.009, 3, 40) ** 1.3)


P.hills(far, (-820, -980, 940, 700), 13, weigh)

# ---- the road ---------------------------------------------------------------------------
P.lay((2, on('town', -30, 6), 8), (1, on('wafer', 20, -16), 5), (1, lake, 4), (2, on('icing', -8, 40), 8), trim=(2, 0.7), soft=3)
P.walls()
for sp in (on('town'), on('lolly'), on('bake', 0, 0), on('icing', 0, 14)):
    P.sides(sp, 0.45, 0.2, WHITE)
for sp in (on('lolly', 4, -4), on('cake', 4, -4), on('bake', 0, 0), on('jelly', 0, 0)):
    P.line(sp, 0, 0.24, PINK, 0.9, 3, 4)
# Hundreds and thousands spilt about
for _ in range(260):
    s_, d_ = R.uniform(0, L.len), R.uniform(-8, 8)
    if L.flags[P.i(s_)] & GAP:
        continue
    a = R.uniform(0, 3.14)
    u, v = (0.5 * math.cos(a), 0.5 * math.sin(a)), (-0.12 * math.sin(a), 0.12 * math.cos(a))
    P.blot(s_, d_, [(u[0] + v[0], u[1] + v[1]), (u[0] - v[0], u[1] - v[1]), (-u[0] - v[0], -u[1] - v[1]), (-u[0] + v[0], -u[1] + v[1])], R.choice(SWEETS), 0.95)


def canes(span, side=0, every=4, high=1.35):
    """Sugar rope held up on short candy canes."""
    P.fence(span, side, [(0.5, 0.66, 0.13, HOT, 0, 0.4), (0.95, 1.11, 0.13, WHITE, 0, 0.4)])
    for sd in ((-1, 1) if side == 0 else (side,)):
        w, y = P.rim(sd, 0.07)
        for idx in P.solid_runs(span):
            for i in idx[every // 2::every]:
                p = L.pos[i] + L.right[i] * sd * w[i]
                p[1] = y[i] - 0.4
                P.striped([p + UP * k * 0.42 for k in range(6)], 0.17, STRIPE, 0.3, sides=8)


canes((S['town'][0], S['wafer'][0] + 22))
canes(on('bake')), canes(on('icing', 14, 20)), canes(on('jelly', -12, 6)), canes(on('lolly'))
P.curb((HOT, WHITE), skip=(inside, bridge, lake))


def wafer(span):
    P.slab(span, 1.0, 0xE6B46E, 0xC98F4C, 0.7)
    P.fence(span, 0, [(-0.05, 0.75, 0.55, 0xEFC27C)])
    for idx in P.solid_runs(span):
        for sd in (-1, 1):
            w, y = P.rim(sd, 0.3)
            for i in idx[::3]:
                P.m.box(L.pos[i] * [1, 0, 1] + L.right[i] * sd * w[i] + UP * (y[i] + 0.9), (0.42, 0.24, 0.9), 0xD9A058, L.right[i], L.tan[i])


wafer(bridge), wafer(lake)
# Legs of rock and marshmallow
for span, r_ in ((bridge, 2.1), (lake, 2.9)):
    for idx in P.solid_runs(span):
        for i in idx[5::9]:
            for sd in (-1, 1):
                p = L.pos[i] + L.right[i] * sd * (P.rim(sd)[0][i] - 2.6)
                P.lathe((p[0], -3.5, p[2]), [(r_, 0), (r_ * 1.08, 1.5), (r_, L.pos[i][1] + 2.3)], WHITE if span is lake else PINK, 14, 0.8)

# ---- the cake ------------------------------------------------------------------------------
at = np.array([CX, 0.0, CZ])


way = P.all[(L.flags & GAP) == 0]


def clear(x, y, z, room=1.0):
    """How far inside the way through the cake each spot is, less than nothing being in the clear."""
    i, lat, _ = L.nearest(x, z, way)
    side = np.abs(lat) - L.wr[i] - room
    return np.maximum(side, np.abs(y - L.pos[i, 1] - 4.5) - 6.5)


for rad, top, low in ((R1, T1 - 1, 0), (R2, T2 - 1, T1 - 0.5), (28.0, 56.0, T2 - 0.5)):
    # Sponge, jam and cream, each layer bulging a little
    steps, y = [], low
    while y < top:
        for high, out, col in ((1.5, 0.55, 0xFF7FB8), (2.6, 0, SPONGE), (0.8, 0.35, 0x7A4030), (2.7, 0, 0xEDBE78)):
            steps += [((rad + out * 0.3, y), (rad + out, y + high * 0.25), col), ((rad + out, y + high * 0.25), (rad + out, y + high * 0.75), col), ((rad + out, y + high * 0.75), (rad + out * 0.3, y + high), col)]
            y += high
    n_ = int(rad * 1.7)
    ang = np.arange(n_ + 1) * 2 * math.pi / n_
    ca, sa = np.cos(ang), np.sin(ang)
    for (r0, y0), (r1, y1), col in steps:
        y0, y1 = min(y0, top), min(y1, top)
        if y1 - y0 < 0.01:
            continue
        mx, mz = CX + rad * np.cos(ang[:-1] + math.pi / n_), CZ + rad * np.sin(ang[:-1] + math.pi / n_)
        k = np.nonzero(clear(mx, np.full(n_, (y0 + y1) / 2), mz) > 0)[0]
        nrm = norm(np.stack([ca * (y1 - y0), np.full(n_ + 1, r0 - r1), sa * (y1 - y0)], 1))
        p = np.concatenate([np.stack([CX + r0 * ca, 0 * ca + y0, CZ + r0 * sa], 1), np.stack([CX + r1 * ca, 0 * ca + y1, CZ + r1 * sa], 1)])
        cc = np.ones((len(p), 4))
        cc[:, :3] = rgb(col)
        m_ = n_ + 1
        P.m.add(p, np.concatenate([nrm, nrm]), cc, (0.85, 0), np.concatenate([np.stack([k, k + m_, k + 1], 1), np.stack([k + 1, k + m_, k + m_ + 1], 1)]))
for rad, top, seed in ((R1, T1, 1), (R2, T2, 3), (28.0, 57.0, 5)):
    def icing(x, y, z):
        r, a = np.hypot(x, z), np.arctan2(z, x)
        d = smax(np.abs(r - rad + 0.6) - 2.0, np.maximum(y - 0.35, -y - drip(a, seed)) * 0.8, 1.6)
        return np.maximum(d, -clear(x + CX, y + top, z + CZ, 0.4))
    P.sculpt((CX, top, CZ), (-rad - 3, -11, -rad - 3), (rad + 3, 2, rad + 3), icing, 0xFF86BC, 0, 0.62, 0.3, 0, 0.05)


def candle(p, h, col, r=0.7):
    P.striped([np.asarray(p) + UP * k * h / 8 for k in range(9)], r, [col, WHITE], 0.4, sides=12)
    P.tube([np.asarray(p) + UP * h, np.asarray(p) + UP * (h + 0.7)], 0.1, 0x3A2A22, 5)
    P.lathe(np.asarray(p) + UP * (h + 0.4), [(0.05, 0), (0.55, 0.55), (0.42, 1.2), (0.05, 2.3)], 0xFFC04A, 10, 0.7, GLOW)


for k in range(14):
    a = 2 * math.pi * k / 14
    candle(at + np.array([math.cos(a) * 50, T2 - 0.4, math.sin(a) * 50]), 8, SWEETS[k % 5], 0.8)
for k in range(6):
    a = 2 * math.pi * k / 6 + 0.3
    P.lathe(at + np.array([math.cos(a) * 20, 56.4, math.sin(a) * 20]), [(0.3, 0), (2.4, 0.8), (3.1, 2.4), (2.5, 4.2), (0.9, 5.0), (0.2, 4.8)], 0xE01E3C, 18, 0.18)
candle(at + UP * 56, 17, HOT, 1.7)
# Swirls of cream round the edge of each tier
for rad, y, n_, skip_ in ((R1 - 3.5, T1, 44, True), (R2 - 3, T2, 32, False)):
    for k in range(n_):
        a = 2 * math.pi * k / n_
        p = at + np.array([math.cos(a) * rad, y - 0.3, math.sin(a) * rad])
        i, lat, al = L.nearest(np.array([p[0]]), np.array([p[2]]), P.all)
        near = [j for j in P.run((S['icing'][0] - 40, launch + 40)) if np.hypot(L.pos[j, 0] - p[0], L.pos[j, 2] - p[2]) < L.wr[j] + 2.2]
        if skip_ and near:
            continue
        P.lathe(p, [(1.9, 0), (2.1, 0.7), (1.35, 1.3), (1.5, 1.7), (0.8, 2.3), (0.85, 2.6), (0.1, 3.6)], WHITE, 14, 0.7)
# Sprinkles all over the icing
for _ in range(420):
    a, tier = R.uniform(0, 6.28), R.random()
    rad, y = (R.uniform(R2 + 3, R1 - 6), T1) if tier < 0.6 else (R.uniform(30, R2 - 5), T2)
    p = at + np.array([math.cos(a) * rad, y + 0.12, math.sin(a) * rad])
    if any(np.hypot(L.pos[j, 0] - p[0], L.pos[j, 2] - p[2]) < L.wr[j] + 1 for j in range(P.i(S['icing'][0] - 50), P.i(launch + 60), 3)) and tier < 0.6:
        continue
    b = R.uniform(0, 6.28)
    d = np.array([math.cos(b), 0, math.sin(b)]) * 0.9
    P.tube([p - d, p + d], 0.26, R.choice(SWEETS), 7, 0.35)
P.shell((inside[0] - 1, inside[1] + 1), [(-1, 0.3, -0.4), (-1, 0.3, 1.3), (-1, 0.1, 1.31), (-1, 0.1, 3.2), (-1, 0.25, 3.3), (-1, 0.05, 4.0), (-0.93, 0, 6.2), (-0.8, 0, 7.4), (-0.77, 0, 7.6), (-0.42, 0, 9.0),
                                                 (0.42, 0, 9.0), (0.77, 0, 7.6), (0.8, 0, 7.4), (0.93, 0, 6.2), (1, 0.05, 4.0), (1, 0.25, 3.3), (1, 0.1, 3.2), (1, 0.1, 1.31), (1, 0.3, 1.3), (1, 0.3, -0.4)],
        col=[0xFF7FB8, 0xFF7FB8, SPONGE, 0x7A4030, 0x7A4030, SPONGE, 0xFF7FB8, 0xFF7FB8, SPONGE, 0xEDBE78, SPONGE, 0xFF7FB8, 0xFF7FB8, SPONGE, 0x7A4030, 0x7A4030, SPONGE, 0xFF7FB8, 0xFF7FB8])
# Fairy lights along the tunnel, and candied walls
for s_ in np.arange(inside[0] + 8, inside[1] - 6, 13):
    for sd in (-1, 1):
        q, t, r = P.spot(s_, sd * 8.6, 4.9)
        P.lathe(q, [(0.1, -0.45), (0.4, -0.18), (0.4, 0.18), (0.1, 0.45)], SWEETS[int(s_ / 13) % 5], 12, 0.5, GLOW)
for s_ in np.arange(inside[0] + 14, inside[1], 34):
    P.lamp(P.spot(s_, 0, 6.6)[0], 0xFFC9A0, 1_300_000, 30)
P.arcs((inside[0] - 1.5, inside[0]), 9, 11.0, 1.0, STRIPE, 0.9, 22, 0.3)
P.arcs((inside[1] + 1, inside[1] + 2), 9, 11.0, 1.0, STRIPE, 0.9, 22, 0.3)

# ---- the doughnut ------------------------------------------------------------------------------
q, t, r = P.spot((launch + land_at) / 2 - 4)
q = q * [1, 0, 1] + UP * 29


def ring(x, y, z):
    return np.hypot(np.hypot(x, y) - 21, z * 1.0) - 7.5


def ring_iced(x, y, z):
    a = np.arctan2(y, x)
    lip = 1.0 + 0.9 * np.sin(a * 11 + 1.4 * np.sin(a * 5))
    return np.minimum(ring(x, y, z), smax(ring(x, y, z) - 0.55, z - lip, 0.5))


def glaze(p, n):
    out = np.tile(rgb(0xD9954E), (len(p), 1))
    a = np.arctan2(p[:, 1], p[:, 0])
    lip = 1.0 + 0.9 * np.sin(a * 11 + 1.4 * np.sin(a * 5))
    out[p[:, 2] < lip - 0.15] = rgb(0xFF6FB0)
    return out


yaw = math.atan2(-t[0], -t[2])
# Its icing faces whoever is coming
P.sculpt(q, (-31, -31, -10), (31, 31, 10), lambda x, y, z: ring_iced(x, y, -z), lambda p, n: glaze(p * [1, 1, -1], n), yaw, 0.7, 0.35)
rt, bk = -np.cross(UP, t) * -1, -t
for _ in range(150):
    a, b = R.uniform(0, 6.28), R.uniform(-1.35, 1.35)
    out = r * math.cos(a) + UP * math.sin(a)
    nrm = out * math.sin(b) - t * math.cos(b)
    p = q + out * 21 + nrm * 8.1
    tang = norm(np.cross(nrm, [R.uniform(-1, 1), R.uniform(-1, 1), R.uniform(-1, 1)]))
    P.tube([p - tang * 0.95, p + tang * 0.95], 0.27, R.choice(SWEETS), 7, 0.35)
# It hangs between two giant canes
for sd in (-1, 1):
    b = q + r * sd * 37
    b[1] = P.y(b[0], b[2]) - 2
    pts = [b + UP * (k * 3.4) for k in range(int((66 - b[1]) / 3.4))]
    top = pts[-1]
    pts += [top - r * sd * 11 * (1 - math.cos(a)) + UP * 11 * math.sin(a) for a in np.linspace(0.3, math.pi, 10)]
    P.striped(pts, 2.0, STRIPE, 0.3, sides=14)
    c.taken.append((b[[0, 2]], r[[0, 2]], t[[0, 2]], 4, 4))
    P.tube([pts[-1], q + r * sd * 14 + UP * 20], 0.35, WHITE, 8)

# ---- the village ------------------------------------------------------------------------------------
P.keep(3, 0.6)
c.taken.append((np.array([CX, CZ]), np.array([1.0, 0]), np.array([0, 1.0]), 97, 97))
P.row(['ginger'], (S['town'][0] - 40, S['town'][1] - 4), 0, 1.0, (1.5, 4), (1.15, 1.4), 'in', 4)
P.row(['ginger'], on('bake', 0, -30), 0, 2.0, (3, 7), (1.1, 1.3), 'in', 5)
P.row(['ginger', 'mug', 'cupcake0'], on('lolly', 120, 0), 0, 2.0, (2, 6), (1.1, 1.4), 'in', 5)
for k, s_ in enumerate(np.arange(S['town'][0] - 30, S['wafer'][0], 24)):
    a, b = P.edge(s_, -1, 0.7)[0], P.edge(s_, 1, 0.7)[0]
    for e, f in ((a, b), (b, a)):
        d = norm((f - e) * [1, 0, 1])
        P.striped([e + UP * (j * 0.8 - 0.8) for j in range(9)] + [e + UP * 5.6 + d * 1.1 * (1 - math.cos(u)) + UP * 1.1 * math.sin(u) for u in np.linspace(0.4, 3.0, 5)], 0.24, STRIPE, 0.3, sides=9)
    P.string(a + UP * 6, b + UP * 6, 1.3, 14, [HOT, YEL, MINT, WHITE])
# A wood of lollipops, some of them the size of trees
for _ in range(90):
    s_ = R.uniform(S['lolly'][0] - 6, S['lolly'][0] + 118)
    sd = R.choice((-1, 1))
    q, t, r = P.edge(s_, sd, R.uniform(1.5, 24))
    y, k = P.y(q[0], q[2]), R.uniform(1.4, 3.2)
    if y > 0.6 and c.fits((q[0], y, q[2]), (1, 0, 0), (0.7 * k, 0.7 * k)):
        c.prop(R.choice(('lolly0', 'lolly1', 'lolly2')), (q[0], y - 0.1, q[2]), turned(-t) + R.uniform(-0.5, 0.5), k)
P.arcs(on('lolly', 18, -70), 15, 9.5, 0.55, STRIPE, 0.8, 18, 0.3)

# ---- jellies and marshmallows ------------------------------------------------------------------------
for k, (s_, d_) in enumerate(((40, -4.5), (62, 4.5), (84, -4), (106, 3.5))):
    P.machine('spring', S['jelly'][0] + s_, d_, 1, 0, 2.6)
mid = (lake[0] + lake[1]) / 2
for s_, d_, r_ in ((lake[0] + 32, 0, 2.6), (mid - 4, -5.5, 2.4), (mid + 14, 5.5, 2.4), (lake[1] - 26, 0, 2.6)):
    P.island(s_, d_, r_)
    q = P.spot(s_, d_)[0]
    P.lathe(q, [(r_ * 0.9, -0.2), (r_, 0.3), (r_, 2.6), (r_ * 0.86, 3.1), (0.02, 3.2)], [WHITE, WHITE, 0xFFE3F0, WHITE], 20, 0.85)
    c.prop('gumdrops', q + UP * 3.1, R.uniform(0, 6), 0.8)
for _ in range(60):
    x, z = 214 + R.uniform(-80, 80), -138 + R.uniform(-58, 58)
    r_ = R.uniform(1.6, 4)
    if P.y(x, z) < -1.5 and c.fits((x, 0, z), (1, 0, 0), (r_, r_), 1.0):
        P.lathe((x, -0.9, z), [(r_ * 0.94, 0), (r_, 0.4), (r_, r_ * 1.2), (r_ * 0.85, r_ * 1.45), (0.02, r_ * 1.5)], R.choice((WHITE, 0xFFD3E6, WHITE)), 16, 0.85)

# ---- everything sweet -------------------------------------------------------------------------------
for x, z, nm, k in ((-170, 40, 'cone', 3.4), (-190, -150, 'cupcake0', 3.6), (60, -60, 'cake', 1.7), (120, -200, 'cone', 3.0), (290, -330, 'cupcake1', 3.6), (300, -60, 'cone', 3.6),
                    (20, -140, 'cupcake1', 2.8), (100, 82, 'cupcake0', 2.6), (-60, 84, 'cone', 2.6), (240, 60, 'cake', 1.6), (-150, -300, 'cone', 3.6), (150, -350, 'cone', 2.8)):
    y = P.y(x, z)
    h = min(P.size[nm][4], P.size[nm][5]) * k
    if y > 0.8 and c.fits((x, y, z), (1, 0, 0), (h, h)):
        c.prop(nm, (x, y - 0.6, z), R.uniform(0, 6), k)
box = (-205, -365, 320, 92)
P.verge(['lolly0', 'lolly1', 'lolly2', 'gumdrops', 'cookies', 'gumdrops'], 6, off=(0.8, 5), size=(0.9, 1.7), least=0.8)
P.scatter(['flosstree'], 190, box, lambda x, y, z: y > 1.2, (0.9, 1.8), 2.2)
P.scatter(['lolly0', 'lolly1', 'lolly2'], 120, box, lambda x, y, z: y > 1.2, (1.0, 2.6), 0.9)
P.scatter(['gumdrops', 'cookies'], 120, box, lambda x, y, z: y > 1.0, (0.8, 2.4), 1.2)
P.scatter(['cupcake0', 'cupcake1', 'cone', 'mug'], 50, box, lambda x, y, z: y > 1.2, (0.9, 1.7), 2.6)
P.scatter(['flosstree', 'flosstree', 'cone', 'cupcake0', 'lolly1'], 260, (-620, -760, 760, 480), lambda x, y, z: (x < -215 or x > 330 or z < -375 or z > 100) and y > 2, (1.8, 4.2), 4)

# ---- what there is to do -----------------------------------------------------------------------------
P.boxes(S['town'][0] + 74, -5.4, -1.8, 1.8, 5.4)
P.boxes(S['bake'][0] + 16, -4.5, 0, 4.5)
P.boxes(S['icing'][0] + 70, -5, -1.7, 1.7, 5)
P.boxes(S['jelly'][0] + 24, -7, -2.4, 2.4, 7)
P.boxes(lake[1] - 6, -6, 0, 6)
P.boxes(S['lolly'][0] + 96, -5, 0, 5)
P.pads((S['town'][0] + 48, -4.5), (S['wafer'][0] + 60, 0), (S['cake'][0] + 30, 4), (S['cake'][0] + 140, 4), (S['icing'][0] + 30, -4), (S['off'][0] - 26, 0),
       (S['mallow'][0] + 60, 8), (S['lolly'][0] + 40, -4.5), (S['lolly'][0] + 128, 4.5))
P.kick(S['wafer'][0] + 16, 3.8), P.kick(S['lolly'][0] + 70, -4.4)
for s_, d_, ph in ((S['town'][0] + 108, 4.4, 0), (S['town'][0] + 108, -4.4, 0.5)):
    P.machine('stomp', s_, d_, 4, ph, 3)
for s_, a, v in ((S['cake'][0] + 90, 5.5, 0.9), (S['mallow'][0] + 58, 7, 1.0), (S['mallow'][0] + 20, 7, 0.8)):
    c.mark('mover', s_, a, v)
P.save(0)
