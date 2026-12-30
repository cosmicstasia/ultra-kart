"""Haunted Carnival: up the midway and round the carousel in the big top, over the old wooden
coaster, through the ghost ride and home past the graves.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from place import *

P = Place('carnival', [
    #  x     z     y    half  left   right
    (-150,   0,   4.0, 9.2,  10.6, 10.6, 'midway'),
    (-80,    0,   4.0, 9.2,  10.6, 10.6),
    (-10,    0,   4.0, 9.2,  10.6, 10.6),
    (44,     0,   4.0, 10.,  12.,  12.),
    (92,     0,   4.0, 19.,  22.,  22., 'bigtop'),
    (122,    0,   4.0, 19.,  22.,  22.),
    (166,    4,   4.0, 10.,  12.,  12., 'lift'),
    (216,   30,   5.0, 8.8,  9.8,  9.8),
    (236,   80,  11.0, 8.6,  9.4,  9.4),
    (232,  134,  21.0, 8.6,  9.4,  9.4),
    (208,  182,  31.0, 8.6,  9.4,  9.4),
    (164,  212,  35.0, 8.6,  9.4,  9.4, 'drop'),
    (118,  214,  26.0, 8.6,  9.4,  9.4),
    (72,   198,  12.0, 8.6,  9.4,  9.4),
    (28,   182,  15.0, 8.6,  9.4,  9.4),
    (-12,  188,  21.0, 8.6,  9.4,  9.4),
    (-54,  208,  12.0, 8.6,  9.4,  9.4),
    (-96,  222,  13.0, 8.6,  9.4,  9.4),
    (-144, 214,  19.0, 8.6,  9.4,  9.4),
    (-180, 180,  17.0, 8.6,  9.4,  9.4, 'swoop'),
    (-184, 134,  10.0, 8.6,  9.4,  9.4),
    (-150, 102,   6.4, 8.8,  9.8,  9.8),
    (-104,  98,   5.0, 8.8,  9.8,  9.8, 'ghosts'),
    (-54,   94,   5.0, 8.8,  9.8,  9.8),
    (-32,   66,   5.0, 8.8,  9.8,  9.8),
    (-66,   42,   5.0, 8.8,  9.8,  9.8),
    (-126,  47,   5.4, 8.8,  9.8,  9.8),
    (-190,  58,   5.6, 9.0,  10.4, 10.4, 'graves'),
    (-240,  70,   5.8, 9.0,  10.4, 10.4),
    (-272,  40,   5.2, 9.0,  10.4, 10.4),
    (-252,   4,   4.2, 9.2,  10.6, 10.6),
    (-204,   0,   4.0, 9.2,  10.6, 10.6),
], ['haunted', 'coast', 'machines'], seed=31)
L, S, c, R, on = P.L, P.S, P.c, P.R, P.on
RED, CREAM, PURPLE, ORANGE, GREEN, BLACK, GOLD, WHITE, TEAL = 0xC8323C, 0xF6E8CC, 0x6A3A9A, 0xF28A2A, 0x8AE05A, 0x1C1826, 0xE8B040, 0xE8E4F0, 0x2E9A9A
BULB = [0xFFB040, 0x8CFF6A, 0xC08CFF, 0xFF6A8A]

coaster = (S['lift'][0] + 44, S['ghosts'][0] - 34)
P.deck(coaster)
ride = on('ghosts', 4, -34)
P.indoor(ride, 0.4, 8)
P.flat(on('midway', -20, 0)), P.flat(on('bigtop', -30, 10))


def height(x, z):
    n = fbm(x, 0, z, 0.018, 3, 5) - 0.45
    return 3.2 + 7 * n * smooth(16, 60, np.abs(z)) + 13 * smooth(-215, -300, x + 0.4 * z) + 9 * smooth(240, 300, z)


low = P.settle(height, 26, 6, low=0.2, skip=[coaster])
g = P.land((-330, -6, -130), (300, 40, 290), low)
P.roads(slope=0.9, side=1.5, open_=0.5)


def weigh(p, n, shade):
    x, y, z = p.T
    soil, grow, rock, _ = P.wild(p, n, shade, (-60, -59), (0.8, 0.6), bare=0.2)
    trod = np.maximum(smooth(20, 6, np.abs(z)) * smooth(-230, -180, x), smooth(70, 55, np.hypot(x - 107, z))) * smooth(0.36, 0.5, fbm(x, 0, z, 0.08, 2, 6) + 0.12)
    grow = grow * (1 - trod)
    return soil + trod * (1 - soil), grow, rock, 0 * rock


P.skin(weigh, 0.06)


def far(x, z):
    away = np.maximum(np.maximum(-330 - x, x - 300), np.maximum(-130 - z, z - 290))
    return height(x, z) + smooth(0, 260, away) * 120 * np.maximum(fbm(x, 0, z, 0.0085, 4, 40) - 0.35, 0)


P.hills(far, (-880, -720, 860, 880), 13, weigh)

# ---- the road ----------------------------------------------------------------------------------
P.lay((2, (S['midway'][0], S['lift'][0] + 40), 12), (1, coaster, 3), (1, ride, 2), (3, on('graves', 6, -30), 16), soft=3)
P.walls()
iron = ([(0.4, 0.5, 0.06, BLACK, 0, 0.4), (1.2, 1.32, 0.07, BLACK, 0, 0.4)], (1, 1.6, 0.055, BLACK))
P.fence((S['midway'][0] - 20 + L.len, L.len + 194), 0, [(0.45, 0.6, 0.1, PURPLE), (0.95, 1.12, 0.13, ORANGE)], (4, 1.2, 0.15, BLACK))
P.fence(on('graves', -30, 0), 0, *iron)
P.fence((S['bigtop'][1] + 14, coaster[0]), 0, [(0.45, 0.6, 0.1, PURPLE), (0.95, 1.12, 0.13, ORANGE)], (4, 1.2, 0.15, BLACK))
P.fence((194, S['bigtop'][1] + 14), 0, [(-0.4, 1.0, 0.5, RED), (1.0, 1.25, 0.65, GOLD)])
P.curb((ORANGE, PURPLE), skip=((190, S['bigtop'][1] + 16), coaster, ride))

# ---- the big top ----------------------------------------------------------------------------------
TC = P.spot(sum(on('bigtop')) / 2)[0]
way = (S['bigtop'][0] - 60, S['bigtop'][1] + 60)
P.bigtop(TC - UP * 1, 52, 13, 40, [RED, CREAM], 28, way, 13.5, flag=GOLD)
P.island(sum(on('bigtop')) / 2, 0, 7.6)
c.prop('carousel', TC - UP * 0.1, 0.4, 1.2, move=5, args=(0.5, 0, 0, 0))
P.lamp(TC + UP * 15, 0xFFC878, 9_000_000, 62)
for a in np.linspace(0, 2 * math.pi, 8, endpoint=False):            # king poles and bulbs
    d = np.array([math.cos(a), 0, math.sin(a)])
    P.string(TC + UP * 31, TC + d * 50 + UP * 12, 5, 26, BULB, 0.26)
    p = TC + d * 30
    if abs(p[2]) > 23:
        P.tube([p - UP * 2, p + UP * 23.5], 0.4, GOLD, 8), c.taken.append((p[[0, 2]], np.array([1., 0]), np.array([0, 1.]), 1, 1))
for sd in (-1, 1):                                                   # benches full of the audience
    for k in range(4):
        rr = 29.5 + k * 3.2
        a0, a1 = (0.27 * math.pi, 0.73 * math.pi)
        aa = np.linspace(a0, a1, 15) * sd
        for a, b in zip(aa, aa[1:]):
            m = (a + b) / 2
            d = np.array([math.cos(m), 0, math.sin(m)])
            P.m.box(TC + d * rr + UP * (0.5 + k * 0.75), (1.5, 1.2 + k * 0.75, rr * abs(b - a) / 2 + 0.05), (RED, PURPLE)[k % 2], d, np.array([-d[2], 0, d[0]]), 0.9)
            if R.random() < 0.7:
                c.prop(R.choice(('ghost', 'ghost', 'pumpkin0', 'pumpkin1')), TC + d * rr + UP * (2.4 + 1.5 * k), turned(-d), 0.85, move=1, args=(R.uniform(1, 2), 0, 0, 0))
for s_ in (S['bigtop'][0] - 30, S['bigtop'][1] + 32):                # the ways in
    q, t, r = P.spot(s_)
    P.arcs((s_ - 1, s_), 9, 11.5, 1.1, [RED, CREAM], 1.6, 22, 0.6, power=0.6)
    for sd in (-1, 1):
        P.lathe(q + r * sd * 15.5, [(1.7, -2), (1.7, 9), (2.3, 9.4), (0.1, 14)], [CREAM, GOLD, RED], 10, 0.7)

# ---- the coaster --------------------------------------------------------------------------------------
TIMBER, TRACK = 0xE4DCEA, 0xC8323C
P.slab(coaster, 0.7, 0x8A6A84, 0x3E2E46)
for s_ in np.arange(coaster[0] + 4, coaster[1] - 2, 6.5):              # a forest of white timber
    q, t, r = P.spot(s_)
    a, b = P.edge(s_, -1, 1.0, -0.9)[0], P.edge(s_, 1, 1.0, -0.9)[0]
    ga, gb = P.y(a[0], a[2]) - 1, P.y(b[0], b[2]) - 1
    if min(a[1] - ga, b[1] - gb) < 1:
        continue
    lean = (q[1] - (ga + gb) / 2) * 0.10
    fa, fb = a * [1, 0, 1] - r * lean + UP * ga, b * [1, 0, 1] + r * lean + UP * gb
    P.beam(a, fa, 0.24, TIMBER), P.beam(b, fb, 0.24, TIMBER), P.beam(q - UP * 1.2, (fa + fb) / 2, 0.2, TIMBER)
    tall = q[1] - (ga + gb) / 2
    n = max(1, int(tall / 6.5))
    for k in range(n):
        u0, u1 = k / n, (k + 1) / n
        p0, p1, q0, q1 = mix(a, fa, u0), mix(b, fb, u1), mix(b, fb, u0), mix(a, fa, u1)
        P.beam(p0, p1, 0.13, TIMBER), P.beam(q0, q1, 0.13, TIMBER), P.beam(q1, p1, 0.16, TIMBER)
    if s_ + 6.5 < coaster[1] - 2:                                      # and braces from one to the next
        for sd, top, foot in ((-1, a, fa), (1, b, fb)):
            e = P.edge(s_ + 6.5, sd, 1.0, -0.9)[0]
            eg = P.y(e[0], e[2]) - 1
            for k in range(n):
                P.beam(mix(top, foot, k / n), np.array([mix(e[0], foot[0] + t[0] * 6.5, (k + 1) / n), mix(e[1], eg, (k + 1) / n), mix(e[2], foot[2] + t[2] * 6.5, (k + 1) / n)]), 0.12, TIMBER)
s2 = np.arange(coaster[0], coaster[1], 2.5)
for sd in (-1, 1):                                                      # the rails, carried up either side as a guard
    for off, up, rad, col in ((0.75, 1.45, 0.26, TRACK), (0.75, 0.55, 0.18, TRACK)):
        P.tube([P.edge(x, sd, off, up)[0] for x in s2], rad, col, 7, 0.35)
    for x in s2[::2]:
        a = P.edge(x, sd, 0.75, 1.45)[0]
        P.beam(P.edge(x, sd, 0.5, -0.6)[0], a, 0.12, TIMBER)
    for x in s2[::3]:
        a = P.edge(x, sd, 0.75, 1.9)[0]
        P.lathe(a, [(0.03, -0.24), (0.24, 0), (0.03, 0.24)], BULB[int(x) % 4], 7, 0.75, GLOW)
P.sides(coaster, 0.35, 0.24, GOLD, 0.9)
lift = (S['lift'][0] + 70, S['drop'][0] - 6)
for s_ in np.arange(*lift, 1.6):                                         # the chain that hauls the cars up
    P.line((s_, s_ + 0.8), 0, 0.7, 0x2A2632, 0.85)
P.arcs((S['drop'][0] - 4, S['drop'][0] - 3), 9, 12.5, 0.9, [ORANGE, PURPLE], 1.2, 24, 0.5, power=0.7)
q, t, r = P.spot(S['drop'][0] - 4)
P.m.box(q + UP * 14.5, (7.5, 1.9, 0.3), PURPLE, r, t)
for k in range(8):
    P.m.box(q + UP * 14.5 - t * 0.4 + r * (k - 3.5) * 1.7, (0.55, 1.0, 0.1), 0xFFC860, r, t, 0.6, GLOW)
for s_ in (S['drop'][0] + 92, S['drop'][0] + 214):
    P.arcs((s_, s_ + 1), 9, 11, 0.5, [GREEN, BLACK], 1.0, 20, 0.5, power=0.8)

# ---- the ghost ride ---------------------------------------------------------------------------------------
q0, t0, r0 = P.spot(ride[0])
for s_, sg in ((ride[0], -1), (ride[1], 1)):
    q, t, r = P.spot(s_)
    W, H = 19, 19
    wayr = (s_ - 8, s_ + 8)
    P.wall([q - r * W * -sg * -1 + t * sg - UP * 3 if False else q - r * W * sg * -1 * -1 + t * sg - UP * 3, q + r * W * sg * 1 * -1 * -1 + t * sg - UP * 3, q + r * W * sg + t * sg + UP * H, q - r * W * sg + t * sg + UP * H][::1 if sg > 0 else 1], r, col=0x4A2E62, way=wayr, wide=0.4, high=lambda lat: 5.5 + 5.5 * np.sqrt(np.clip(1 - (lat / 10.4) ** 2, 0, 1)), cell=0.8)
    P.wall([q + r * W * sg + t * (sg - 0.6 * sg) - UP * 3, q - r * W * sg + t * (sg - 0.6 * sg) - UP * 3, q - r * W * sg + t * (sg - 0.6 * sg) + UP * H, q + r * W * sg + t * (sg - 0.6 * sg) + UP * H], r, col=0x3A2450, way=wayr, wide=0.4, high=lambda lat: 5.5 + 5.5 * np.sqrt(np.clip(1 - (lat / 10.4) ** 2, 0, 1)), cell=0.8)
    f = t * sg
    for x in np.arange(-W + 1.4, W, 2.8):                               # boards, gone crooked
        P.m.box(q + r * x + f * 1.15 + UP * (H + 0.6 + 1.2 * math.sin(x * 1.7)), (1.3, 1.7, 0.16), (0x5A3A76, 0x4A2E62)[int(x) % 2], r, t)
    P.arcs((s_ + sg * 1.4, s_ + sg * 1.4 + 0.5), 9, 11.2, 0.6, [GREEN, BLACK], 0.4, 24, 0.5, power=0.5)
    for sd in (-1, 1):
        for y, k in ((8, 1.0), (14.5, 0.8)):
            e = q + r * sd * 14.6 + f * 1.1 + UP * y
            P.m.box(e, (1.7 * k, 2.2 * k, 0.12), 0xB8FF6A if y < 10 else 0xFFB040, r, t, 0.6, GLOW)
            P.m.box(e + f * 0.1, (0.14, 2.3 * k, 0.12), BLACK, r, t), P.m.box(e + f * 0.1, (1.8 * k, 0.14, 0.12), BLACK, r, t)
        P.lathe(q + r * sd * W + f * -1.5 - UP * 3, [(3.4, 0), (3.2, H + 6), (4.2, H + 7), (2.4, H + 13), (0.1, H + 23)], [0x4A2E62, 0x5A3A76, PURPLE, PURPLE], 8, 0.8)
        P.m.box(q + r * sd * (W - 3.0) + f * 1.9 + UP * (H + 5), (0.8, 1.3, 0.2), 0xFFB040, r, t, 0.6, GLOW)
    for sd in (-1, 1):                                                   # great eyes over the door
        P.lathe(q + r * sd * 4.2 + f * 1.3 + UP * 13.7, [(0.05, -1.5), (1.4, -0.6), (1.5, 0.4), (0.05, 1.3)], 0xF8FFD0, 14, 0.5, GLOW)
        P.lathe(q + r * sd * 3.7 + f * 2.5 + UP * 13.5, [(0.02, -0.55), (0.5, 0), (0.02, 0.5)], BLACK, 10)
idx = P.run((ride[0], ride[1]))
N = 24
ring = np.linspace(-0.22 * math.pi, 1.22 * math.pi, N + 1)
SPIN = [0x2A1844, 0x8CFF5A, 0x2A1844, 0xB050FF, 0x2A1844, 0xFF8A2A]
R2 = 11.6
for a, b in zip(idx, idx[1:]):                                            # a barrel painted in spirals
    pa = [L.pos[a] + L.right[a] * R2 * math.cos(v) + UP * (4.4 + 8.0 * math.sin(v)) for v in ring]
    pb = [L.pos[b] + L.right[b] * R2 * math.cos(v) + UP * (4.4 + 8.0 * math.sin(v)) for v in ring]
    for k in range(N):
        col = SPIN[int((k + (a - idx[0]) * 0.62) // 2) % 6]
        lit = col != 0x2A1844
        f = [pa[k], pb[k], pb[k + 1], pa[k + 1]]
        n = np.cross(f[1] - f[0], f[2] - f[0])
        f = f if n @ (L.pos[a] + UP * 4 - f[0]) > 0 else f[::-1]
        P.m.face(f, tint(col, 0, 0.45) if lit else col, 0.32 if lit else 0.8, GLOW if lit else 0)
P.shell(ride, [(-1, 3.4, -3), (-1, 3.4, 14.5), (0, 0, 19), (1, 3.4, 14.5), (1, 3.4, -3)], col=[0x6A4488, 0x2E6E70, 0x2E6E70, 0x6A4488], out=True)
for s_ in np.arange(ride[0] + 3, ride[1] - 1, 7):
    for sd in (-1, 1):
        a = P.edge(s_, sd, 3.7)[0]
        P.beam(a - UP * 3, a + UP * 14.4, 0.4, ORANGE), P.beam(a + UP * 14.7, P.spot(s_, 0, 19.3)[0], 0.35, ORANGE)
        if int(s_ / 7) % 2:
            e = P.edge(s_ + 3.5, sd, 3.5)
            P.m.box(e[0] + UP * 8.5, (0.12, 2.0, 1.4), 0xFFB040, e[2], e[1], 0.6, GLOW)
for k, s_ in enumerate(np.arange(ride[0] + 14, ride[1] - 8, 15)):
    sd = (-1, 1)[k % 2]
    q, t, r = P.edge(s_, sd, 0.6)
    c.prop('ghost', q + UP * 3.4, turned(-t - r * sd * 0.7), 2.1, move=1, args=(1.4, 0, 0, 0))
    c.prop('ghost', P.spot(s_ + 7, 0, 9.0)[0], 0, 1.5, move=3, args=(2.6, k, 1.6, 0))
    P.lamp(P.spot(s_, 0, 7)[0], (0x9CFF6A, 0xB070FF, 0xFFA050)[k % 3], 1_700_000, 26)

# ---- the midway ---------------------------------------------------------------------------------------------
P.keep(3, 0.8)
c.taken.append((TC[[0, 2]], np.array([1., 0]), np.array([0, 1.]), 54, 54))
for s_ in np.arange(ride[0], ride[1], 6):
    q, t, r = P.spot(s_)
    c.taken.append((q[[0, 2]], r[[0, 2]], t[[0, 2]], 16, 4))
for s_ in np.arange(coaster[0], coaster[1], 8):
    q, t, r = P.spot(s_)
    c.taken.append((q[[0, 2]], r[[0, 2]], t[[0, 2]], 14, 5))


def booth(p, x, z, w, cols):
    """A stall with a striped awning and prizes."""
    m = P.m
    m.box(p + UP * 0.7, (w, 0.75, 0.5), cols[0], x, z), m.box(p + UP * 1.5 + z * 0.1, (w + 0.15, 0.09, 0.7), CREAM, x, z)
    m.box(p - z * 3.4 + UP * 2.4, (w, 2.5, 0.12), tint(cols[0], 0, 0.4), x, z)
    for sd in (-1, 1):
        m.box(p + x * sd * w - z * 1.7 + UP * 2.4, (0.12, 2.5, 1.8), tint(cols[0], 0, 0.25), x, z), m.box(p + x * sd * w + z * 0.4 + UP * 2.4, (0.14, 2.5, 0.14), GOLD, x, z)
    n = max(4, round(w * 1.4))
    for k in range(n):
        a, b = -w - 0.3 + (2 * w + 0.6) * k / n, -w - 0.3 + (2 * w + 0.6) * (k + 1) / n
        q = lambda u, d, y: p + x * u + z * d + UP * y
        f = [q(a, 1.6, 4.1), q(b, 1.6, 4.1), q(b, -3.6, 6.2), q(a, -3.6, 6.2)]
        m.face(f, cols[k % 2]), m.face(f[::-1], tint(cols[k % 2], 0, 0.3))
        f = [q(a, 1.6, 3.4), q(b, 1.6, 3.4), q(b, 1.6, 4.1), q(a, 1.6, 4.1)]
        m.face(f, cols[(k + 1) % 2]), m.face(f[::-1], cols[(k + 1) % 2])
        P.lathe(q((a + b) / 2, 1.7, 4.2), [(0.02, -0.17), (0.17, 0), (0.02, 0.17)], BULB[k % 4], 6, 0.8, GLOW)
    for k in range(int(w * 2)):
        e = p - z * 3.0 + x * (-w + 0.6 + k * (2 * w - 1.2) / max(1, int(w * 2) - 1)) + UP * R.choice((2.2, 3.2, 4.0))
        P.lathe(e, [(0.05, -0.4), (0.42, -0.1), (0.36, 0.25), (0.05, 0.45)], R.choice((ORANGE, GREEN, 0xFF6A9A, 0x6AC8FF, GOLD)), 8, 0.6)
    P.lamp(p + UP * 3.4 - z * 0.6, 0xFFC070, 500_000, 13)


TENTS = [(RED, CREAM), (PURPLE, ORANGE), (TEAL, CREAM), (ORANGE, CREAM), (PURPLE, 0xB8E07A)]
for sd in (-1, 1):
    s_ = -88
    k = 0
    while s_ < 176:
        q, t, r = P.edge(s_ + 6, sd, 3.4)
        q[1] = P.y(q[0], q[2]) - 0.1
        if k % 3 == 2:
            rr = R.uniform(7, 9)
            q, t, r = P.edge(s_ + rr, sd, 2.5 + rr)
            q[1] = P.y(q[0], q[2])
            if c.fits(q, t, (rr, rr), 0.3):
                P.bigtop(q, rr, 5, 13.5, R.choice(TENTS), 14, flag=R.choice((RED, GOLD, GREEN)))
                P.m.box(q - r * sd * (rr + 0.02) + UP * 1.6, (1.6, 2.2, 0.12), BLACK, t, r)
            s_ += 2 * rr + 1.5
        else:
            w = R.uniform(3.4, 5)
            if c.fits(q + r * sd * 1.5, t, (w, 3), 0.2):
                booth(q, t * sd, -r * sd, w, R.choice(TENTS))
            s_ += 2 * w + 2
        k += 1
for s_ in list(np.arange(-66, 176, 22)) + list(np.arange(S['bigtop'][1] + 50, coaster[0], 22)):
    if abs(s_) < 9:
        continue
    a, b = P.edge(s_, -1, 1.2)[0], P.edge(s_, 1, 1.2)[0]
    for e in (a, b):
        P.tube([e - UP, e + UP * 8.4], 0.16, BLACK, 7), P.lathe(e + UP * 8.4, [(0.1, 0), (0.5, 0.4), (0.1, 0.9)], ORANGE, 8, 0.7, GLOW)
    P.string(a + UP * 8.2, b + UP * 8.2, 1.7, 20, BULB, 0.2)
    P.lamp(P.spot(s_, 0, 7)[0], 0xFFB468, 1_600_000, 32)
# The big wheel, and more tents behind
F = np.array([-30.0, 0, -58.0])
F[1] = P.y(F[0], F[2]) - 0.2
c.taken.append((F[[0, 2]], np.array([1., 0]), np.array([0, 1.]), 26, 12))
c.prop('ferris', F, math.pi, 2.4), c.prop('ferris.rotor', F + UP * 12.5 * 2.4, math.pi, 2.4, move=2, args=(0.18, 0, 0, 0))
P.lamp(F + UP * 20 + np.array([0, 0, 14]), 0xFF9AD0, 4_000_000, 60)
for x, z, rr in ((-120, -52, 17), (40, -72, 20), (-196, -56, 15), (-10, 58, 15), (40, 84, 19), (150, 92, 22), (104, 130, 17), (170, -70, 18), (-60, 146, 17), (-120, 160, 14), (20, 130, 14)):
    y = P.y(x, z)
    if c.fits((x, y, z), (1, 0, 0), (rr, rr), 1):
        cs = R.choice(TENTS)
        P.bigtop((x, y - 0.5, z), rr, rr * 0.42 + 2, rr * 1.35, cs, 20, flag=R.choice((RED, GOLD, GREEN)))
        P.lamp((x, y + 4, z + rr + 5), 0xFFB060, 1_500_000, 30)

# ---- the graves and the house on the hill ---------------------------------------------------------------------------
hx, hz = -306.0, 108.0
c.taken.append((np.array([hx, hz]), np.array([1., 0]), np.array([0, 1.]), 22, 22))
c.prop('mansion', (hx, P.y(hx, hz) - 0.6, hz), turned(np.array([1.0, 0, -0.5])), 2.3)
P.lamp((hx + 24, P.y(hx + 24, hz - 8) + 12, hz - 10), 0xB0FF80, 4_000_000, 50)
P.row(['grave0', 'grave1', 'grave2', 'grave0', 'deadtree'], on('graves', 0, -10), 0, 1.4, (1.5, 5), (0.9, 1.4), 'in', 5)
P.scatter(['grave0', 'grave1', 'grave2'], 90, (-325, 20, -200, 130), None, (0.9, 1.5), 0.8, 1.5)
P.verge(['pumpkin0', 'pumpkin1', 'pumpkin0', 'rock0'], 13, off=(0.6, 4), size=(0.7, 1.4))
P.row(['lamp'], on('graves', 0, 0), 0, 0.7, 22, 1.1, 'in', 4)
for s_ in np.arange(S['graves'][0] + 6, S['graves'][1], 26):
    P.lamp(P.spot(s_, 0, 6)[0], 0xA8FF90, 1_100_000, 26)
box = (-325, -125, 295, 285)
P.scatter(['deadtree'], 80, box, None, (0.9, 1.7), 2.2, 3)
P.scatter(['pumpkin0', 'pumpkin1'], 120, box, None, (0.8, 2.6), 1.2, 1.5)
P.scatter(['deadtree', 'mansion', 'deadtree', 'tent'], 90, (-600, -420, 580, 600), lambda x, y, z: x < -335 or x > 305 or z < -135 or z > 295, (1.6, 2.8), 5)
for _ in range(16):
    a = R.uniform(0, 6.283)
    q = P.spot(R.uniform(0, L.len))[0]
    c.prop('bat', q + UP * R.uniform(12, 20), 0, 1.6, move=3, args=(R.uniform(8, 18), a, R.uniform(0.5, 1.0), 0))
for _ in range(26):
    q, t, r = P.edge(R.uniform(S['graves'][0], S['graves'][1] + 60), R.choice((-1, 1)), R.uniform(5, 22))
    c.prop('ghost', (q[0], P.y(q[0], q[2]) + 1.6, q[2]), 0, 1.4, move=3, args=(R.uniform(1.5, 4), R.uniform(0, 6), R.uniform(0.4, 0.9), 0))

# ---- what there is to do ------------------------------------------------------------------------------------------------
P.boxes(110, -5.6, -1.9, 1.9, 5.6)
P.boxes(S['lift'][0] + 34, -5, 0, 5)
P.boxes(S['drop'][0] - 40, -4.4, 0, 4.4)
P.boxes(S['drop'][0] + 170, -4.4, 0, 4.4)
P.boxes(S['swoop'][0] + 60, -4.4, 0, 4.4)
P.boxes(ride[0] + 58, -4.4, 0, 4.4)
P.boxes(S['graves'][0] + 60, -5, -1.7, 1.7, 5)
P.pads((60, 0), (S['bigtop'][1] + 26, 0), (S['lift'][0] + 90, 0), (S['drop'][0] + 14, 0), (S['drop'][0] + 130, -4), (S['drop'][0] + 260, 4), (ride[0] + 16, 0), (S['graves'][0] + 110, -4.6))
P.kick(140, 4.8), P.kick(S['graves'][0] + 84, 4.6)
P.machine('spring', S['bigtop'][0] + 2, 11, 1, 0, 2.5), P.machine('spring', S['bigtop'][0] + 2, -11, 1, 0, 2.5)
for s_, a, v in ((84, 6, 1.0), (S['graves'][0] + 20, 6, 1.1), (S['drop'][0] + 216, 5, 0.9)):
    c.mark('mover', s_, a, v)
P.save()
