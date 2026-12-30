"""Prospector's Gulch: down the main street of a gold town, over the railway and up to the mine,
across the diggings on a trestle, and home down a log flume and through the sawmill.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from place import *

K = 0.92
P = Place('gulch', [
    #  x     z     y    half  left   right
    (-130,   0,   8.0, 9.4,  11.,  11., 'street'),
    (-60,    0,   8.0, 9.4,  11.,  11.),
    (10,     0,   8.0, 9.4,  11.,  11.),
    (70,    -2,   8.2, 9.0,  10.5, 10.5),
    (118,  -26,   9.0, 8.8,  10.,  10., 'tracks'),
    (136,  -74,  12.0, 8.6,  9.8,  9.8),
    (112,  -118, 18.0, 8.4,  9.6,  9.6),
    (62,   -132, 24.0, 8.4,  9.6,  9.6),
    (14,   -150, 30.0, 8.4,  9.6,  9.6),
    (-14,  -192, 34.0, 8.4,  9.4,  9.4, 'mine'),
    (-18,  -242, 33.0, 8.2,  9.2,  9.2),
    (22,   -282, 29.0, 8.2,  9.2,  9.2),
    (76,   -284, 27.0, 8.2,  9.2,  9.2, 'cavern'),
    (128,  -268, 27.0, 8.2,  9.2,  9.2),
    (178,  -284, 27.6, 8.2,  9.2,  9.2),
    (228,  -276, 28.6, 8.4,  9.6,  9.6, 'flume'),
    (264,  -238, 28.0, 8.4,  9.4,  9.4),
    (272,  -188, 20.0, 8.4,  9.4,  9.4),
    (276,  -136, 12.4, 8.8,  9.6,  9.6),
    (274,  -86,   6.6, 8.8,  9.6,  9.6),
    (272,  -36,   4.0, 8.8,  9.6,  9.6, 'river'),
    (284,   16,   3.6, 8.8,  10.,  10.),
    (262,   64,   4.4, 9.0,  10.4, 10.4),
    (208,   84,   5.4, 8.8,  10.,  10., 'mill'),
    (146,   82,   6.0, 8.8,  10.,  10.),
    (88,    96,   6.6, 8.8,  10.4, 10.4, 'woods'),
    (30,    84,   7.0, 8.8,  10.4, 10.4),
    (-28,  104,   7.6, 8.8,  10.4, 10.4),
    (-90,   88,   8.0, 8.8,  10.4, 10.4),
    (-150,  98,   8.4, 9.0,  10.6, 10.6),
    (-206,  78,   8.4, 9.0,  10.6, 10.6, 'back'),
    (-222,  32,   8.0, 9.2,  11.,  11.),
    (-190,   2,   8.0, 9.4,  11.,  11.),
], ['canyon', 'western'], seed=17, zoom=K)
L, S, c, R, on = P.L, P.S, P.c, P.R, P.on
WOOD, OLD, DARK, GOLD, IRON, RED, CREAM = 0xA87848, 0x8A6A4C, 0x5A3E28, 0xF2B838, 0x3A3C42, 0xB03A2A, 0xF2E4C4

mine = (S['mine'][0] - 4, S['flume'][0] - 14)
P.tunnel(mine, 12.0, 0.42, 1.3, 16)
room = (S['cavern'][0] + 14, S['cavern'][1] - 40)
P.deck(room)
flume = (S['flume'][0] + 26, S['river'][0] - 22)
P.deck(flume)
P.camber(flume, 1.9, 2.6)
splash = S['river'][0] - 10
P.jump(splash, 14)
saw = (S['mill'][0] + 4, S['mill'][0] + 58)
P.indoor(saw, 0.55, 8)
P.flat(on('street', -20, -20))
P.waves(on('woods', 90, -40), 1.8, 46)
CREEK = [(x * K, z * K) for x, z in ((420, -330), (330, -210), (244, -40 - 14), (226, 0), (330, 30), (300, 140), (180, 136), (60, 150), (-60, 146), (-160, 160), (-360, 220))]


def creek(x, z):
    best = np.full(np.shape(x), 1e9)
    for (ax, az), (bx, bz) in zip(CREEK, CREEK[1:]):
        t = np.clip(((x - ax) * (bx - ax) + (z - az) * (bz - az)) / ((bx - ax) ** 2 + (bz - az) ** 2), 0, 1)
        best = np.minimum(best, np.hypot(x - ax - (bx - ax) * t, z - az - (bz - az) * t))
    return best + 9 * (fbm(x, 0, z, 0.04, 2, 3) - 0.5)


def height(x, z):
    n = fbm(x, 0, z, 0.014, 4, 5) - 0.45
    y = 7.2 + 13 * n + 26 * smooth(-60, -180, z) * smooth(300, 180, x) + 12 * smooth(140, 230, z)
    return mix(-2.6, y, smooth(8, 28, creek(x, z)))


ground = P.settle(height, 34, 6, low=0.2, skip=[mine, flume])
RUN = P.run((flume[0] - 6, splash + 16))


def clear(x, z):
    """The ground, kept down out of the flume."""
    y = ground(x, z)
    i, lat, away = L.nearest(x, z, RUN)
    d = np.hypot(x - L.pos[i, 0], z - L.pos[i, 2])
    return np.where(d < 60, np.minimum(y, np.maximum(L.pos[i, 1] - 3.2, -2.6) + 1.3 * np.maximum(d - 13, 0)), y)


g = P.land((-265, -7, -345), (330, 92, 190), clear)
q = P.spot(sum(room) / 2)[0]
CX, CZ = q[0], q[2]
P.crag((CX - 34, CZ + 4), (124, 66), lambda x, z: 68 + 12 * (fbm(x, 0, z, 0.03, 2, 8) - 0.5), rough=0.8, seed=3)
P.crag((-34 * K, -236 * K), (46, 58), 57, rough=0.8, seed=5)
P.crag((20 * K, -330 * K), (90, 30), 82, rough=0.8, seed=6)
P.crag((CX - 66, CZ + 6), (40, 44), 66, rough=0.8, seed=8)
P.crag((CX + 60, CZ - 40), (54, 34), 78, rough=0.8, seed=7)
for x, z, a, b, t, s_ in ((-120, -150, 40, 30, 44, 31), (-210, -90, 28, 40, 38, 32), (40, -66, 18, 14, 22, 33), (330, -90, 24, 60, 46, 34), (210, 30, 26, 16, 24, 35), (-250, 140, 30, 34, 40, 36), (-140, -290, 60, 34, 66, 37), (330, 110, 26, 40, 40, 38), (190, -170, 34, 30, 26, 39)):
    P.crag((x * K, z * K), (a * K, b * K), t, rough=0.8, seed=s_)
P.roads(slope=0.8, side=1.7, open_=0.5, cliffs=0.6)
# The diggings: a hollow as big as a cathedral, with the road strung across it
ROOM = np.array([CX, 27.0, CZ])
P.add(ROOM, 74, lambda x, y, z: d_egg(x, y - 1, z, (62, 27, 40)) + 3 * np.sin(x * 0.16) * np.cos(z * 0.2), 3, 0.9, 15, 0, cut=True)


def weigh(p, n, shade):
    x, y, z = p.T
    soil, grow, rock, _ = P.wild(p, n, shade, (0.6, 2.4), (0.8, 0.6), bare=0.45)
    inside = (np.hypot((x - CX) / 54, (z - CZ) / 40) < 1) & (y < 55) & (shade < 0.75)
    grow = np.where(inside, 0, grow)
    return soil, grow, rock, 0 * rock


P.skin(weigh, 0.3)


def far(x, z):
    away = np.maximum(np.maximum(-265 - x, x - 330), np.maximum(-345 - z, z - 190))
    return height(x, z) + smooth(10, 330, away) * 210 * np.maximum(fbm(x, 0, z, 0.0048, 5, 40) - 0.34, 0)


P.hills(far, (-1000, -1080, 1060, 920), 13, weigh)

# ---- the road ------------------------------------------------------------------------------------
P.lay((2, on('street', 0, 0), 14), (1, (mine[0] + 30, room[1]), 5), (1, flume, 2), (1, saw, 3), (3, on('woods', 0, 0), 14), soft=3)
P.walls()
split = ([(0.42, 0.6, 0.12, OLD), (0.9, 1.08, 0.12, OLD)], (4, 1.35, 0.16, DARK))
for sp in ((S['back'][0], L.len + S['mine'][0] - 6), (S['river'][0] + 8, saw[0]), (saw[1], S['back'][0])):
    P.fence(sp, 0, *split)
P.fence((mine[0], room[0]), 0, [(-0.4, 0.5, 0.4, DARK)]), P.fence((mine[1], flume[0]), 0, *split)
P.fence(room, 0, [(0.5, 0.68, 0.12, WOOD), (1.05, 1.22, 0.12, WOOD)], (3, 1.3, 0.15, DARK))

# ---- main street -----------------------------------------------------------------------------------
WALLS = [0xC8583A, 0x4E8A8C, 0xD8A848, 0x7A9A5A, 0xA86A48, 0xE0D0B0, 0x6A7A9A]


def front(p, x, z, w, d, h, col, kind):
    """A false-fronted shop. x along the street, z out from its door."""
    m = P.m
    trim = CREAM if col != 0xE0D0B0 else RED
    m.box(p + UP * h / 2 - z * d, (w, h / 2 + 0.8, d), col, x, z, 0.9)
    for y in np.arange(0.6, h, 0.75):
        m.box(p + UP * y + z * 0.02, (w, 0.05, 0.04), tint(col, 0, 0.25), x, z)
    top = h + {0: 2.2, 1: 3.0, 2: 1.6}[kind]                          # the front stands taller than the house
    m.box(p + UP * (h + top) / 2 + z * 0.12, (w + 0.15, (top - h) / 2 + 0.4, 0.16), col, x, z, 0.9)
    m.box(p + UP * (top + 0.4) + z * 0.2, (w + 0.5, 0.28, 0.45), trim, x, z)
    if kind == 1:
        m.box(p + UP * (top + 1.1) + z * 0.12, (w * 0.5, 0.75, 0.18), col, x, z), m.box(p + UP * (top + 1.9) + z * 0.16, (w * 0.55, 0.18, 0.36), trim, x, z)
    for u in np.arange(-w + 0.5, w, 1.2):
        m.box(p + UP * (top - 0.1) + x * u + z * 0.4, (0.16, 0.3, 0.2), trim, x, z)
    m.box(p + UP * (h + (top - h) * 0.45) + z * 0.32, (w * 0.72, 0.75, 0.06), tint(trim, 0xFFFFFF, 0.2), x, z)
    for k in range(int(w * 1.3)):                                     # a word or two, from afar
        m.box(p + UP * (h + (top - h) * 0.45) + z * 0.4 + x * (k - (int(w * 1.3) - 1) / 2) * 0.95, (0.26, 0.4, 0.04), col, x, z)
    roof = [p - x * (w + 0.2) + UP * h - z * 0.1, p + x * (w + 0.2) + UP * h - z * 0.1, p + x * (w + 0.2) + UP * (h - 1.2) - z * (2 * d + 0.4), p - x * (w + 0.2) + UP * (h - 1.2) - z * (2 * d + 0.4)]
    m.face(roof, 0x6A5044), m.face([v + UP * 1.4 for v in roof], 0x6A5044)
    # The boardwalk and its roof
    m.box(p + z * 1.5 + UP * 0.1, (w, 0.32, 1.5), WOOD, x, z)
    a, b = p + UP * 4.0 + z * 0.1, p + UP * 3.3 + z * 3.2
    f = [a - x * w, b - x * w, b + x * w, a + x * w]
    m.face(f, 0x8E5A44), m.face([v - UP * 0.12 for v in f[::-1]], 0x6A4636)
    for u in np.linspace(-w + 0.2, w - 0.2, 4):
        m.box(p + x * u + z * 3.0 + UP * 1.7, (0.13, 1.7, 0.13), trim, x, z)
    m.box(p + z * 3.0 + UP * 3.15, (w, 0.12, 0.1), trim, x, z)
    # Doors and windows
    m.box(p + UP * 1.6 + z * 0.05, (0.9, 1.35, 0.06), 0x4A2E1E, x, z), m.box(p + UP * 1.5 + z * 0.12, (0.65, 0.8, 0.06), tint(trim, col, 0.4), x, z)
    for u in (-w * 0.6, w * 0.6):
        m.box(p + UP * 1.8 + x * u + z * 0.05, (w * 0.22 + 0.15, 0.95, 0.06), trim, x, z), m.box(p + UP * 1.8 + x * u + z * 0.1, (w * 0.22, 0.8, 0.06), 0xFFCE80, x, z, 0.4, GLOW)
        if h > 6:
            m.box(p + UP * (h - 1.6) + x * u + z * 0.05, (0.8, 1.0, 0.06), trim, x, z), m.box(p + UP * (h - 1.6) + x * u + z * 0.1, (0.62, 0.82, 0.06), 0xFFCE80, x, z, 0.35, GLOW)


P.keep(3, 0.5)
for sd in (-1, 1):
    s_ = -66
    while s_ < S['street'][1] - 26:
        w, d, h = R.uniform(4.6, 7.4), R.uniform(4, 6), R.choice((5, 5.6, 8, 8.6))
        q, t, r = P.edge(s_ + w, sd, 4.4)
        q[1] = P.y(q[0], q[2])
        if c.fits(q + r * sd * (d - 1.5), t, (w, d + 1.6), 0.05):
            front(q, t * sd, -r * sd, w, d, h, R.choice(WALLS), R.randint(0, 2))
        s_ += 2 * w + R.choice((0.4, 0.5, 2.5))
for s_ in (-30, 36, 96):
    a, b = P.edge(s_, -1, 1.6)[0], P.edge(s_, 1, 1.6)[0]
    if abs(s_) > 8:
        for e in (a, b):
            P.tube([e - UP, e + UP * 7.6], 0.16, DARK, 7)
        P.string(a + UP * 7.4, b + UP * 7.4, 1.3, 16, [0xFFD070, 0xFF9A50, 0xFFE8B0], 0.17)
q, t, r = P.edge(S['street'][1] - 14, -1, 7)
c.prop('watertower', (q[0], P.y(q[0], q[2]) - 0.2, q[2]), 0.4, 1.15)

# ---- the railway ------------------------------------------------------------------------------------
TC, TR = np.array([20.0 * K, 0, -66.0 * K]), 47.0
TC = np.array([-42.0, 0, -64.0])
ty = 9.0
n_ = 70
ring = [TC + np.array([math.cos(a) * TR, ty, math.sin(a) * TR]) for a in np.linspace(0, 2 * math.pi, n_ + 1)]
P.rails(ring)
for a, b in zip(ring[::3], ring[3::3]):                       # a bank beneath it
    d = b - a
    m = (a + b) / 2
    gy = min(P.y(m[0], m[2]), ty)
    r_ = np.cross(norm(d), UP)
    P.m.box(m * [1, 0, 1] + UP * ((gy - 3 + ty) / 2 - 0.05), (2.4, (ty - gy + 3) / 2, np.linalg.norm(d) / 2 + 0.3), 0x9A7E60, r_, norm(d), 0.95)
for a in np.linspace(0, 2 * math.pi, 40, endpoint=False):
    c.taken.append((TC[[0, 2]] + np.array([math.cos(a), math.sin(a)]) * TR, np.array([1.0, 0]), np.array([0, 1.0]), 4, 4))
c.prop('train', TC + UP * (ty + 0.3), 0, 1.25, move=3, args=(TR, 0, 0.17, 0))
for k in range(1, 6):
    c.prop('wagon', TC + UP * (ty + 0.3), 0, 1.25, move=3, args=(TR, -0.165 * k - 0.03, 0.17, 0))
CROSS = [S['tracks'][0] + 34, S['woods'][1] - 34, S['river'][0] + 92]
for s_ in CROSS:
    q, t, r = P.spot(s_)
    i = P.i(s_)
    a, b = q - r * (L.wl[i] + 26), q + r * (L.wr[i] + 26)
    P.rails([a + UP * -0.14, b + UP * -0.14])
    for sd in (-1, 1):
        e = P.edge(s_ - 6, sd, 1.4)[0]                         # signals
        P.tube([e, e + UP * 4.6], 0.14, CREAM, 8)
        for g_ in (-0.6, 0.6):
            P.beam(e + UP * 4.4 - r * 1.2 - UP * g_, e + UP * 4.4 + r * 1.2 + UP * g_, (0.2, 0.06), CREAM, up=t)
        P.lathe(e + UP * 3.4 - t * 0.2, [(0.05, -0.3), (0.32, 0), (0.05, 0.3)], 0xFF4030, 10, 0.6, GLOW)

# ---- the mine --------------------------------------------------------------------------------------------
q, t, r = P.spot(mine[0] + 1)
for sd in (-1, 1):                                              # its great doorframe
    for k in (0, 3.4):
        P.beam(q + r * sd * 12.2 - UP * 2 - t * k, q + r * sd * 10.6 + UP * 14 - t * k, 0.85, WOOD)
    P.beam(q + r * sd * 11.4 + UP * 8 - t * 3.4, q + r * sd * 7 + UP * 13.4 - t * 3.4, 0.5, OLD)
for k in (0, 3.4):
    P.beam(q - r * 13 + UP * 14 - t * k, q + r * 13 + UP * 14 - t * k, 0.95, WOOD)
P.m.box(q + UP * 16.6 - t * 4.0, (8.2, 1.7, 0.25), OLD, r, t), P.m.box(q + UP * 16.6 - t * 4.3, (7.8, 1.35, 0.1), DARK, r, t)
for k in range(7):
    P.m.box(q + UP * 16.6 - t * 4.45 + r * (k - 3) * 2.0, (0.55, 0.75, 0.08), GOLD, r, t, 0.5)
for sd in (-1, 1):
    P.lathe(q + r * sd * 9.4 + UP * 10.6 - t * 4.2, [(0.1, 0), (0.5, 0.3), (0.42, 1.2), (0.1, 1.5)], 0xFFC060, 10, 0.8, GLOW)
P.lamp(q + UP * 9 - t * 6, 0xFFB860, 2_000_000, 30)
for k, s_ in enumerate(np.arange(mine[0] + 8, room[0] - 4, 8.0)):     # pit props
    q, t, r = P.spot(s_)
    for sd in (-1, 1):
        P.beam(P.edge(s_, sd, 1.5, -1)[0], P.edge(s_, sd, 0.3)[0] + UP * 9.8, 0.42, WOOD)
        P.beam(P.edge(s_, sd, 0.6)[0] + UP * 6.6, q + r * sd * 5.6 + UP * 9.8, 0.28, OLD)
        if k % 2 == (sd > 0):
            e = P.edge(s_, sd, -0.1)[0] + UP * 5.4
            P.lathe(e, [(0.1, 0), (0.34, 0.2), (0.3, 0.8), (0.1, 1.0)], 0xFFB850, 8, 0.8, GLOW)
    P.beam(q - r * 11 + UP * 10.0, q + r * 11 + UP * 10.0, 0.5, WOOD)
    if k % 3 == 1:
        P.lamp(q + UP * 7, 0xFFA850, 1_900_000, 28)


def nugget(p, k, n=9):
    """A seam of gold breaking out of the rock."""
    for _ in range(n):
        d = norm(np.array([R.gauss(0, 1), R.gauss(0.5, 0.8), R.gauss(0, 1)]))
        e = p + d * R.uniform(0, k * 0.7)
        P.lathe(e, [(0.02, -0.5 * k), (0.42 * k, -0.15 * k), (0.36 * k, 0.2 * k), (0.02, 0.55 * k)], R.choice((GOLD, 0xFFD060, 0xD89020)), 5, 0.22, yaw=R.uniform(0, 3))


for s_ in np.arange(mine[0] + 14, room[0], 9):
    sd = R.choice((-1, 1))
    nugget(P.edge(s_, sd, 1.4, R.uniform(0.3, 1.0))[0], R.uniform(0.8, 1.5))

# The diggings
P.slab(room, 0.8, WOOD, DARK)
for s_ in np.arange(room[0] + 7, room[1] - 3, 9.5):
    q, t, r = P.spot(s_)
    gy = -3.0
    for sd in (-1, 1):
        a, b = q + r * sd * 8.6 - UP * 0.9, q * [1, 0, 1] + r * sd * 14.5 + UP * gy
        P.beam(a, b, 0.5, WOOD)
    for u in (0.3, 0.6, 0.88):
        w = mix(8.6, 14.5, u)
        y = mix(q[1] - 0.9, gy, u)
        P.beam(q * [1, 0, 1] + UP * y - r * w, q * [1, 0, 1] + UP * y + r * w, 0.32, OLD)
    for u0, u1, sg in ((0, 0.3, 1), (0.3, 0.6, -1), (0.6, 0.88, 1)):
        P.beam(q * [1, 0, 1] + UP * mix(q[1] - 0.9, gy, u0) - r * sg * mix(8.6, 14.5, u0), q * [1, 0, 1] + UP * mix(q[1] - 0.9, gy, u1) + r * sg * mix(8.6, 14.5, u1), 0.24, OLD)
for _ in range(70):
    a = R.uniform(0, 6.283)
    e = np.array([CX + math.cos(a) * 40 * R.uniform(0.75, 1.05), 0, CZ + math.sin(a) * 29 * R.uniform(0.75, 1.05)])
    ys = np.nonzero(np.diff(np.sign(g.d[int(np.clip((e[0] - g.lo[0]) / (g.x[1] - g.x[0]), 0, len(g.x) - 1)), :, int(np.clip((e[2] - g.lo[2]) / (g.z[1] - g.z[0]), 0, len(g.z) - 1))])) > 0)[0]
    if len(ys):
        nugget(np.array([e[0], g.y[ys[0]] + 0.4, e[2]]), R.uniform(1.6, 3.6), 10)
for _ in range(120):                                              # and all up the walls
    a, y = R.uniform(0, 6.283), R.uniform(17, 44)
    d = np.array([math.cos(a) * 1.3, 0, math.sin(a)])
    q = np.array([CX, y, CZ]) + d[None, :] * np.arange(12, 60, 0.7)[:, None]
    v = g.sample(g.d, q)
    k = np.nonzero(v < 0)[0]
    if not len(k):
        continue
    e = q[k[0]]
    i, lat, _ = L.nearest(np.array([e[0]]), np.array([e[2]]), P.run((mine[0], mine[1])))
    if abs(lat[0]) < 16 and y < 42:
        continue
    nugget(e, R.uniform(1.6, 3.8), 8)
P.lathe((CX + 20, -0.5, CZ + 20), [(9, -2), (7, 1.5), (3.4, 4.6), (0.1, 6.2)], GOLD, 14, 0.25), P.lathe((CX - 22, -0.5, CZ - 19), [(10, -2), (7, 1.8), (3, 5.0), (0.1, 6.0)], 0xE8A830, 13, 0.25)
wc = np.array([CX + 2, 0, CZ + 23])
for x, z, y in ((CX - 26, CZ + 20, 12), (CX + 28, CZ - 20, 14), (CX, CZ + 24, 30), (CX + 6, CZ - 26, 32), (CX - 24, CZ - 8, 38), (CX + 26, CZ + 6, 38)):
    P.lamp((x, y, z), 0xFFB050, 14_000_000, 60)
for k in range(9):                                                # a ladder of galleries round the walls
    a = -2.6 + k * 0.62
    e = np.array([CX + math.cos(a) * 45, 24 + (k % 3) * 4.5, CZ + math.sin(a) * 32])
    d = norm(np.array([-math.sin(a) * 45, 0, math.cos(a) * 32]))
    i, lat, _ = L.nearest(np.array([e[0]]), np.array([e[2]]), P.run((room[0] - 20, room[1] + 20)))
    if abs(lat[0]) < 17:
        continue
    out = np.array([-d[2], 0, d[0]])
    P.m.box(e, (2.2, 0.25, 7), WOOD, out, d)
    for u in (-6, 0, 6):
        P.beam(e + d * u - out * 1.8, e + d * u - out * 1.8 + UP * 1.6, 0.12, DARK), P.beam(e + d * u, e + d * u - UP * 6 + out * 4, 0.25, OLD), P.beam(e + d * u, e + d * u - UP * 6 - out * 4, 0.25, OLD)
    P.lathe(e + UP * 0.4 + d * 3, [(0.1, 0), (0.5, 0.2), (0.44, 1.2), (0.1, 1.5)], 0xFFB850, 8, 0.9, GLOW)
    c.prop('wagon', e + UP * 0.3 - d * 2, turned(d), 0.9)

# ---- the log flume ---------------------------------------------------------------------------------------
P.shell((flume[0], flume[1] - 0.5), [(-1, 1.5, 3.4), (-1, 1.5, 3.1), (-1, 0.1, 0.1)], col=[WOOD, OLD], both=True, rough=0.9)
P.shell((flume[0], flume[1] - 0.5), [(1, 0.1, 0.1), (1, 1.5, 3.1), (1, 1.5, 3.4)], col=[OLD, WOOD], both=True, rough=0.9)
P.slab((flume[0], splash), 0.9, WOOD, DARK)
P.trestle((flume[0] + 5, splash - 3), OLD, 7, 0.36, low=-3, brace=8)
for s_ in np.arange(flume[0], flume[1], 4.0):
    for sd in (-1, 1):
        a, b = P.edge(s_, sd, 0.5, -0.9)[0], P.edge(s_, sd, 2.1, 3.7)[0]
        P.beam(a, b, 0.22, DARK)
q_ = np.arange(flume[0], splash - 1, 1.5)
for u in np.linspace(-1, 1, 11)[:-1]:
    P.ribbon(q_, u * 8.3, (u + 0.2) * 8.3, 0x58C8D8, 0.55)
for k in range(150):                                             # foam that streaks away down it
    s0 = R.uniform(flume[0], splash - 12)
    d0, w = R.uniform(-6.8, 6.8), R.uniform(0.06, 0.2)
    qq = np.arange(s0, s0 + R.uniform(3, 9), 1.5)
    P.ribbon(qq, d0 - w, d0 + w, 0xF2FEFF, 0.75, 0.03)
q, t, r = P.spot(splash + 7)
for k in range(26):
    a = R.uniform(0, 6.283)
    P.lathe((q[0] + math.cos(a) * R.uniform(3, 12), 0.05, q[2] + math.sin(a) * R.uniform(2, 7)), [(R.uniform(0.6, 1.8), 0), (0.05, R.uniform(0.2, 0.7))], 0xF4FEFF, 8, 0.5)

# ---- the sawmill --------------------------------------------------------------------------------------------
q, t, r = P.spot(sum(saw) / 2)
for sd in (-1, 1):
    for s_ in np.arange(saw[0], saw[1] + 1, 9):
        a = P.edge(s_, sd, 6.4)[0]
        P.beam(a - UP * 2, a + UP * 10, 0.45, WOOD)
        P.beam(a + UP * 10, P.spot(s_, 0, 16.4)[0], 0.36, WOOD), P.beam(a + UP * 6.4, P.edge(s_, sd, 1.6)[0] + UP * 11.4, 0.26, OLD)
P.shell(saw, [(-1, 8.6, 9.0), (0, 0, 17.0), (1, 8.6, 9.0)], col=[0x8A5A3C, 0x8A5A3C], both=True, rough=0.95)
P.shell(saw, [(-1, 6.9, -0.6), (-1, 6.9, 3.2)], col=0x9A6C46, both=True), P.shell(saw, [(1, 6.9, -0.6), (1, 6.9, 3.2)], col=0x9A6C46, both=True)
for s_ in np.arange(saw[0], saw[1] + 1, 9):
    P.beam(P.edge(s_, -1, 6.4)[0] + UP * 10, P.edge(s_, 1, 6.4)[0] + UP * 10, 0.34, WOOD)
for s_, sd in ((saw[0] + 14, -1), (saw[0] + 40, 1)):               # saws at work
    q, t, r = P.edge(s_, sd, 3.4)
    P.m.box(q + UP * 0.8, (1.5, 0.8, 7), OLD, r, t)
    P.tube([q + UP * 2.2 - t * 7, q + UP * 2.2 + t * 1.5], 0.95, 0x8A6040, 12), P.tube([q + UP * 2.2 - t * 7.05, q + UP * 2.2 - t * 7], 0.9, 0xE0B880, 12)
    P.cog(q + UP * 2.2 + t * 2.2, r, 2.9, 26, 0.14, 0xC8D0D8, tooth=0.09, rough=0.25)
    P.cog(q + UP * 2.2 + t * 2.2, r, 0.8, 8, 0.4, RED)
wq = P.edge(saw[0] + 26, 1, 14)[0]                                    # the wheel that drives them
wq[1] = 5
P.cog(wq, r, 9, 14, 3.2, WOOD, 6.6, 8, 0.2, DARK)
s_ = saw[1] + 3
q, t, r = P.spot(saw[0] - 0.5)
P.m.box(q + UP * 13.4 - t * 0.6, (6.6, 1.3, 0.2), DARK, r, t)
for k in range(6):
    P.m.box(q + UP * 13.4 - t * 0.85 + r * (k - 2.5) * 2.0, (0.55, 0.7, 0.08), CREAM, r, t)


def logs(p, d, r_, n, k=0.7, ln=6):
    for row in range(n):
        for j in range(n - row):
            o = p + r_ * (j - (n - row - 1) / 2) * 2 * k + UP * (k + row * k * 1.72)
            P.tube([o - d * ln, o + d * ln], k * 0.97, R.choice((0x7E5A3E, 0x8E6848, 0x6E4E36)), 9, 0.95, caps=False)
            for sg in (-1, 1):
                P.tube([o + d * sg * ln, o + d * sg * (ln + 0.04)], k * 0.95, 0xE4BE88, 9, 0.9)


for s_, sd in ((saw[1] + 16, 1), (saw[1] + 32, -1), (saw[0] - 24, 1), (saw[1] + 50, 1), (S['woods'][0] + 60, -1), (saw[0] - 40, -1)):
    q, t, r = P.edge(s_, sd, 5.5)
    q[1] = P.y(q[0], q[2]) - 0.1
    if q[1] > 1 and c.fits(q, t, (7, 4.4), 0.2):
        logs(q, t, r, R.choice((4, 5)))

# ---- the country round about -----------------------------------------------------------------------------------
P.row(['gold'], (S['tracks'][0] + 60, S['mine'][0] - 20), 0, 1, (18, 34), 0.9, 'in', 4)
for s_, sd in ((S['tracks'][0] + 96, 1), (S['back'][0] + 30, 1), (S['woods'][0] + 130, 1)):
    q, t, r = P.edge(s_, sd, 10)
    if c.fits(q, t, (4, 6)):
        c.prop('mine', (q[0], P.y(q[0], q[2]) - 0.2, q[2]), turned(-r * sd), 1.1)
for x, z, a in ((-150, -50, 0.6), (150, 44, 2.0), (-100, 52, 0.3), (190, -90, -0.4)):
    x, z = x * K, z * K
    y = P.y(x, z)
    if y > 2 and c.fits((x, y, z), (1, 0, 0), (4, 4)):
        c.prop('windmill', (x, y - 0.1, z), a, 1.3)
        c.prop('windmill.rotor', np.array([x, y + 12.36 * 1.08, z]) - np.array([math.sin(a), 0, math.cos(a)]) * 0.75 * 1.3, a, 1.3, move=2, args=(1.2, 0, 0, 0))
n_ = 0
for _ in range(5000):
    x, z = R.uniform(-262, 326), R.uniform(-342, 186)
    y = P.y(x, z)
    dense = fbm(np.array([x]), 0, np.array([z]), 0.016, 3, 77)[0]
    if y < 2 or dense < 0.44 or abs(P.y(x + 2, z) - y) + abs(P.y(x, z + 2) - y) > 3.4 or not c.fits((x, y, z), (1, 0, 0), (1.6, 1.6), 0.6):
        continue
    i, lat, _ = L.nearest(np.array([x]), np.array([z]), P.all)
    if abs(lat[0]) < 15 and abs(L.pos[i[0], 1] - y) < 14:
        continue
    if R.random() < 0.16:                                             # an aspen gone gold
        P.leafy(x, z, R.uniform(8, 13), R.choice((0xF2B830, 0xF6D048, 0xE89828)))
    else:
        P.pine(x, z, R.uniform(9, 19), R.choice((0x2F5A3A, 0x3A6640, 0x46704A)), 0x7E9E54)
    n_ += 1
    if n_ > 620:
        break
P.verge(['rock0', 'rock1', 'rock2', 'deadtree'], 9, off=(0.8, 6), size=(0.7, 1.2), least=1)
box = (-260, -340, 325, 185)
P.scatter(['rock0', 'rock1', 'rock2'], 220, box, lambda x, y, z: y > -1.5, (0.6, 2.8), 1.6, 1.8)
P.scatter(['deadtree'], 40, box, lambda x, y, z: y > 2, (1.0, 1.7), 1.4)
for _ in range(700):
    x, z = R.uniform(-700, 760), R.uniform(-800, 640)
    if -268 < x < 334 and -348 < z < 194:
        continue
    y = float(far(np.array([x]), np.array([z]))[0])
    if y > 2 and fbm(np.array([x]), 0, np.array([z]), 0.01, 3, 78)[0] > 0.46 and c.fits((x, y, z), (1, 0, 0), (3, 3), 1):
        P.pine(x, z, R.uniform(16, 30), R.choice((0x2F5A3A, 0x3A6640)), 0x7E9E54, y - 0.6, plain=True)

# ---- what there is to do ------------------------------------------------------------------------------------------
P.boxes(S['street'][0] + 92, -5.6, -1.9, 1.9, 5.6)
P.boxes(S['tracks'][0] + 96, -4.6, 0, 4.6)
P.boxes(mine[0] + 62, -4.6, 0, 4.6)
P.boxes(flume[0] + 26, -4.4, 0, 4.4)
P.boxes(S['river'][0] + 54, -5.2, -1.7, 1.7, 5.2)
P.boxes(S['woods'][0] + 108, -5.2, -1.7, 1.7, 5.2)
P.boxes(S['back'][0] + 40, -5, 0, 5)
P.pads((S['street'][0] + 54, 0), (S['street'][0] + 150, 5), (S['tracks'][0] + 130, -4.4), (mine[0] + 24, 0), (room[0] + 16, 0), (flume[0] + 60, -3.6), (splash - 26, 0), (saw[0] + 28, 0), (S['woods'][0] + 60, 4.6), (S['back'][0] + 70, 0))
P.kick(S['street'][0] + 124, -4.8), P.kick(S['woods'][0] + 150, 4.8)
for k, s_ in enumerate(CROSS):
    P.machine('cross', s_, 0, (8, 8, 7)[k], 0.3 * k, 1.5)
for s_, a, v in ((S['street'][0] + 170, 6, 0.9), (S['woods'][0] + 40, 6, 1.1), (room[0] + 40, 5, 0.9)):
    c.mark('mover', s_, a, v)
P.save(0)
