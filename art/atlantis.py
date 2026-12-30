"""Sunken City: down the avenue of a drowned city, through the ribs of a galleon, a forest of kelp,
up round the knees of a sea king, off a ridge of smoking vents into the temple, and under the arms
of the thing that lives there now.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from place import *

np.seterr(over="ignore")
Z = 0.80
P = Place('atlantis', [
    #  x     z     y    half  left   right
    (-160,   0,   6.0, 9.6,  11.,  11., 'avenue'),
    (-86,    0,   6.0, 9.6,  11.,  11.),
    (-10,    2,   6.0, 9.6,  11.,  11.),
    (56,    12,   7.0, 9.2,  10.4, 10.4),
    (108,   44,   9.0, 8.8,  9.8,  9.8, 'wreck'),
    (134,   96,  11.0, 8.8,  9.8,  9.8),
    (134,  152,  11.0, 9.0,  10.,  10.),
    (106,  202,   8.6, 9.4,  11.,  11., 'kelp'),
    (54,   212,   7.0, 9.4,  11.,  11.),
    (16,   178,   6.4, 9.4,  11.,  11.),
    (-28,  156,   6.4, 9.4,  11.,  11.),
    (-74,  182,   8.0, 9.4,  11.,  11.),
    (-124, 206,  11.0, 9.2,  10.6, 10.6),
    (-186, 198,  15.0, 9.0,  10.,  10., 'king'),
    (-240, 160,  20.0, 9.0,  10.,  10.),
    (-262, 100,  26.0, 9.0,  10.,  10.),
    (-250,  40,  31.0, 9.0,  10.,  10.),
    (-262, -24,  35.0, 9.0,  10.,  10., 'vents'),
    (-256, -90,  37.0, 9.0,  10.,  10.),
    (-212, -134, 38.0, 9.0,  10.,  10.),
    (-150, -150, 37.6, 9.0,  10.,  10.),
    (-90,  -156, 32.0, 9.0,  10.,  10.),
    (-10,  -160, 17.0, 9.4,  10.4, 10.4, 'temple'),
    (60,   -162, 13.0, 9.4,  10.4, 10.4),
    (130,  -158, 11.0, 9.4,  10.6, 10.6),
    (184,  -142, 10.0, 9.4,  11.,  11., 'lair'),
    (208,  -108,  9.4, 9.4,  11.,  11.),
    (184,  -74,   9.0, 9.4,  11.,  11.),
    (130,  -64,   8.0, 9.4,  11.,  11., 'market'),
    (60,   -72,   7.0, 9.4,  11.,  11.),
    (-20,  -84,   6.4, 9.4,  11.,  11.),
    (-100, -86,   6.0, 9.4,  11.,  11.),
    (-164, -78,   6.0, 9.4,  11.,  11.),
    (-204, -46,   6.0, 9.4,  11.,  11.),
    (-198, -10,   6.0, 9.4,  11.,  11.),
], ['sunken'], seed=12, zoom=Z)
L, S, c, R, on = P.L, P.S, P.c, P.R, P.on
STONE, PALE, TEAL, CORAL, GOLD, WOOD, WEED = 0xD8D4BC, 0xF2ECD4, 0x2FA8A8, 0xF08868, 0xF2C04E, 0x7A5438, 0x4E8E5A
W = (0, 1, 0)

wreck = on('wreck', -6, 0)
P.indoor(wreck, 0.7, 10)
launch, land1 = S['vents'][0] + 176, S['temple'][0] - 10
P.flight(launch, land1, ((0.3, -3, 1.2), (0.62, 3, 0.8)))
temple = (S['temple'][0] + 26, S['lair'][0] - 26)
P.indoor(temple, 0.65, 10)
P.camber(on('kelp', 10, -10), 1.1, 2)
P.waves(on('kelp', 40, -30), 0.5, 30)


def height0(x, z):
    n = fbm(x, 0, z, 0.02, 4, 5)
    dunes = 0.9 * np.sin((x * 0.5 + z * 0.87) * 0.12 + 5 * fbm(x, 0, z, 0.02, 2, 9))
    y = 4.4 + dunes + 6 * (n - 0.5)
    rim = np.maximum(np.maximum(np.abs(x + 20) - 235, np.abs(z - 20) - 190), 0)
    return y + 34 * smooth(0, 90, rim) * smooth(0.3, 0.7, n + 0.1)


g = P.land((-300, -12, -215), (260, 66, 255), P.settle(height0, 34, 5, low=0.15, skip=[(S['king'][0] + 30, launch)]))
ridge = P.run((S['king'][0] + 70, launch - 4))
for k in range(6, len(ridge) - 10, 22):                                      # the ridge it climbs
    q = L.pos[ridge[k]]
    P.crag((q[0] - 4, q[2]), (19 + 5 * R.random(), 17 + 5 * R.random()), q[1] + R.uniform(-1, 1.5), rough=0.9, seed=30 + k, flare=0.3)
for x, z, a, b, t, s_ in ((-296, 40, 26, 60, 58, 1), (-270, -150, 34, 26, 56, 2), (250, 60, 26, 60, 40, 3), (60, 252, 70, 22, 34, 4), (-60, 256, 40, 20, 26, 5), (252, -190, 30, 30, 48, 6), (-60, -222, 90, 22, 40, 7), (110, -222, 60, 20, 30, 8), (-190, 246, 50, 18, 46, 9)):
    P.crag((x, z), (a, b), t, rough=1.0, seed=60 + s_, flare=0.22)
P.crag((-200 * Z, 102 * Z), (21, 25), 15, rough=0.7, seed=70, flare=0.3)       # the king's plinth
P.roads(slope=lambda s: 1.6 if S['king'][0] + 40 < s < launch + 8 else 0.7, side=1.6, open_=0.7, cliffs=0.6)


def weigh(p, n, shade):
    soil, grow, rock, _ = P.wild(p, n, shade, (7.5, 10.5), (0.84, 0.66), bare=0.5)
    pave = P.lane(p, 5.0, 4.0) * smooth(S['wreck'][0] * 0 + 60 * Z, 40 * Z, p[:, 0]) * (np.abs(p[:, 2] + 20) < 62) * (n[:, 1] > 0.8)
    return soil * (1 - pave), grow * (1 - pave), rock * (1 - pave), pave * 1.0


P.skin(weigh, 0.10)


def far(x, z):
    away = np.maximum(np.maximum(-300 - x, x - 260), np.maximum(-215 - z, z - 255))
    return height0(x, z) + smooth(0, 200, away) * 60 * np.maximum(fbm(x, 0, z, 0.012, 4, 40) - 0.3, 0)


P.hills(far, (-760, -680, 720, 720), 12, weigh)

# ---- the road ----------------------------------------------------------------------------------------
P.lay((1, on('avenue', 40, -60), 6), (3, on('kelp', 6, -10), 10), (3, (S['king'][0] + 4, S['king'][0] + 60), 10), (1, temple, 3), (3, on('lair', -6, 10), 12), soft=2)
P.walls()
low = ([(-0.4, 0.55, 0.55, STONE), (0.55, 0.8, 0.7, PALE)], (6, 1.25, 0.5, STONE))
for sp in ((S['market'][0] + 10, L.len + wreck[0] - 2), (S['temple'][0] - 8, temple[0]), (temple[1], S['lair'][0] + 14)):
    P.fence(sp, 0, *low)
rope = ([(0.62, 0.78, 0.14, 0xC8A868), (1.05, 1.2, 0.14, 0xC8A868)], (4, 1.4, 0.17, WOOD))
P.fence((wreck[1], S['king'][0] + 60), 0, *rope)
P.fence((S['king'][0] + 60, launch - 1), 0, [(-0.4, 0.5, 0.6, 0x7E9490)], (5, 1.1, 0.4, CORAL))
P.fence((S['lair'][0] + 14, S['market'][0] + 10), 0, [(-0.4, 0.5, 0.6, 0x7E9490)], (5, 1.1, 0.4, CORAL))
P.curb((CORAL, PALE), skip=(wreck, temple, on('kelp', 0, 0)))
for sp in (on('avenue', 0, 0), on('market', 0, 0)):
    P.sides(sp, 0.7, 0.35, GOLD, 0.75)

# ---- the city ------------------------------------------------------------------------------------------
P.keep(3, 0.8)


def pillar(p, h, r=0.7, broke=False):
    cols = [PALE, STONE, STONE, PALE, GOLD, PALE]
    if broke:
        P.lathe(p, [(r * 1.4, -0.6), (r * 1.4, 0.5), (r, 0.8), (r * 0.94, h * R.uniform(0.3, 0.6)), (r * 0.5, h * 0.62)], [PALE, STONE, STONE, 0xA8B8A0], 12, 0.8)
    else:
        P.lathe(p, [(r * 1.4, -0.6), (r * 1.4, 0.5), (r, 0.8), (r * 0.86, h - 1.0), (r * 1.3, h - 0.5), (r * 1.4, h)], cols, 12, 0.8)


def dome(p, r, col, rise=1.0):
    n = 9
    prof = [(r * 1.08, 0), (r * 1.08, r * 0.14)] + [(r * math.cos(a), r * 0.14 + r * rise * math.sin(a)) for a in np.linspace(0, math.pi / 2 - 0.08, n)] + [(r * 0.1, r * (0.2 + rise)), (r * 0.05, r * (0.5 + rise)), (0.01, r * (0.62 + rise))]
    P.lathe(p, prof, [PALE, GOLD] + [col, tint(col, 0xFFFFFF, 0.12)] * 4 + [GOLD, GOLD, GOLD, GOLD], 24, 0.45)


def villa(p, f, w, d, h, kind, ruin=False):
    """A house of the old city. p: middle of the ground, f: the way it faces."""
    x = np.cross(UP, f)
    p = p + UP * 0.0
    for lv in range(1 if h < 11 else 2):
        s_ = 1 - 0.24 * lv
        y0, y1 = lv * h * 0.6, h * (0.6 if h >= 11 and lv == 0 else 1.0)
        P.block(p + UP * ((y0 + y1) / 2 - 0.5), (w * s_, (y1 - y0) / 2 + 0.5, d * s_), x, f, w=W)
        P.block(p + UP * y1, (w * s_ + 0.5, 0.35, d * s_ + 0.5), x, f, w=W)
        P.m.box(p + UP * (y1 - 0.75), (w * s_ + 0.14, 0.26, d * s_ + 0.14), (TEAL, CORAL, GOLD)[kind % 3], x, f)
        k = max(2, int(w * s_ / 1.9))
        for j in range(k):
            u = (j - (k - 1) / 2) * 2 * w * s_ / k
            for sg in (-1, 1):
                o = p + x * u + f * sg * (d * s_ + 0.05) + UP * (y0 + (y1 - y0) * 0.52)
                lit = R.random() < 0.6
                P.m.box(o, (0.62, (y1 - y0) * 0.22, 0.09), 0x8CF4E0 if lit else 0x1C4450, x, f, 0.75 if lit else 0.6, GLOW if lit else 0)
                P.m.box(o + UP * (y1 - y0) * 0.25, (0.9, 0.18, 0.28), PALE, x, f)
    top = p + UP * h
    if not ruin and kind % 4 == 0:
        dome(top + UP * 0.3, min(w, d) * 0.62, TEAL)
    elif not ruin and kind % 4 == 1:                                         # a pitched roof
        a = [top + x * w * u + f * (d + 0.8) * v for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        rg = [top + UP * w * 0.5 + f * (d + 0.8) * v for v in (-1, 1)]
        for q_ in ([a[0], a[3], rg[1], rg[0]], [a[1], a[2], rg[1], rg[0]], [a[0], a[1], rg[0]], [a[3], a[2], rg[1]]):
            P.m.face(q_, CORAL if len(q_) == 4 else PALE, 0.8), P.m.face(q_[::-1], CORAL if len(q_) == 4 else PALE, 0.8)
    elif kind % 4 == 2:
        for u in (-1, 1):
            for v in (-1, 1):
                pillar(top + x * u * w * 0.55 + f * v * d * 0.55, 4.5, 0.4, ruin and u > 0)
        if not ruin:
            P.block(top + UP * 4.8, (w * 0.75, 0.35, d * 0.75), x, f, w=W), dome(top + UP * 5.1, min(w, d) * 0.5, GOLD, 0.8)
    if kind % 3 != 1:                                                         # a porch
        for u in (-1, -0.33, 0.33, 1):
            pillar(p + f * (d + 1.8) + x * u * w * 0.86, h * (0.6 if h >= 11 else 1) - 0.6, 0.42)
        P.block(p + f * (d + 1.2) + UP * (h * (0.6 if h >= 11 else 1) - 0.3), (w, 0.35, 1.3), x, f, w=W)


def terrace(span, side, off, w, d, h, every):
    s_ = span[0]
    k = 0
    while s_ < span[1]:
        w_, d_, h_ = R.uniform(*w), R.uniform(*d), R.uniform(*h)
        o, t, r = P.edge(s_ + w_, side, off + d_ + 3 + R.uniform(0, 2.5))
        f = norm(-r * side * np.array([1, 0, 1]))
        if c.fits(o, np.cross(UP, f), (w_ + 0.6, d_ + 2.4)):
            o[1] = min(P.y(*(o + np.cross(UP, f) * a + f * b)[[0, 2]]) for a in (-w_, w_) for b in (-d_, d_)) - 0.1
            villa(o, f, w_, d_, h_, k + R.randrange(2), R.random() < 0.25)
            k += 1
        s_ += w_ * 2 + every


for sd in (-1, 1):
    terrace((S['avenue'][0] + 6, S['wreck'][0] - 40), sd, 2.6, (4, 6.5), (3.6, 5), (7, 14), 3)
    terrace(on('market', 26, -30), sd, 2.6, (4, 6.5), (3.6, 5), (7, 13), 3)
for sd in (-1, 1):
    terrace((S['avenue'][0] - 4, S['wreck'][0] - 50), sd, 17, (5, 8), (4, 6), (13, 22), 5)
    terrace(on('market', 30, -10), sd, 17, (5, 7), (4, 6), (12, 20), 6)

# The palace at the head of the avenue
q = np.array([176 * Z, 0, -8 * Z])
q[1] = P.y(q[0], q[2]) - 1
f = norm(np.array([-1, 0, 0.12]))
x = np.cross(UP, f)
c.fits(q, x, (26, 22))
for k in range(4):
    P.block(q + UP * (0.7 + k * 1.1), (25 - k * 1.4, 0.6, 21 - k * 1.4), x, f, w=W)
b = q + UP * 4.8
P.block(b + UP * 7, (17, 7, 14), x, f, w=W), P.block(b + UP * 14.3, (18.4, 0.6, 15.4), x, f, w=W)
for sg in (-1, 1):
    for u in np.linspace(-1, 1, 8):
        pillar(b + f * sg * 16 + x * u * 17, 14, 0.9)
    for v in np.linspace(-0.7, 0.7, 5):
        pillar(b + x * sg * 19 + f * v * 16, 14, 0.9)
P.block(b + UP * 14.6, (20.5, 0.9, 17.5), x, f, w=W), P.m.box(b + UP * 14.5, (20.7, 0.3, 17.7), GOLD, x, f)
P.lathe(b + UP * 15, [(11.5, 0), (11.5, 5.5), (12.2, 5.6), (12.2, 6.4)], [PALE, GOLD, PALE], 32, 0.6)
for a in np.linspace(0, 2 * math.pi, 12, endpoint=False):
    d = np.array([math.cos(a), 0, math.sin(a)])
    P.m.box(b + UP * 18 + d * 11.55, (1.3, 1.9, 0.1), 0x8CF4E0, np.array([-d[2], 0, d[0]]), d, 0.9, GLOW)
dome(b + UP * 21, 11.2, TEAL)
for u in (-1, 1):
    for v in (-1, 1):
        o = b + x * u * 16.5 + f * v * 13.5 + UP * 15
        P.lathe(o, [(3.2, 0), (3.0, 9), (3.6, 9.3), (3.6, 10)], [STONE, GOLD, PALE], 16, 0.7), dome(o + UP * 10, 3.1, CORAL)
P.m.box(b + f * 14.05 + UP * 5, (3, 5, 0.2), 0x8CF4E0, x, f, 0.7, GLOW)

# ---- the galleon ---------------------------------------------------------------------------------------------
prof = [(-1, 0.4, -1.4), (-1, 2.6, 2.4), (-1, 4.4, 6.5), (-1, 4.4, 10.5), (-1, 3.0, 14.5)]
prof2 = [(-f_, o, u) for f_, o, u in prof]
idx = P.run(wreck)
n_ = len(idx)
at = lambda i, k, sd: L.pos[i] + L.right[i] * sd * ((L.wr if sd > 0 else L.wl)[i] + prof[k][1]) + UP * prof[k][2]
step = 3
for sd in (-1, 1):
    for a in range(0, n_ - step, step):
        i, j = idx[a], idx[a + step]
        u = a / n_
        for k in range(4):
            for m in range(4):                                             # strakes, some long gone
                hole = noise(a * 0.13 + 7, k * 1.7 + m * 0.5, sd * 5.0, 4)
                if hole > (0.60 if 0.12 < u < 0.86 else 0.45) and not (k == 0):
                    continue
                e = 0.045
                p0, p1 = mix(at(i, k, sd), at(i, k + 1, sd), m / 4 + e), mix(at(i, k, sd), at(i, k + 1, sd), (m + 1) / 4 - e)
                p2, p3 = mix(at(j, k, sd), at(j, k + 1, sd), (m + 1) / 4 - e), mix(at(j, k, sd), at(j, k + 1, sd), m / 4 + e)
                col = tint(WOOD, (0x5E8E6E, 0xA87A50, 0x4E3626)[(a + m + k) % 3], 0.35)
                P.m.face([p0, p1, p2, p3], col, 0.85), P.m.face([p3, p2, p1, p0], col, 0.85)
    for a in range(0, n_, 6):                                               # ribs
        P.tube([at(idx[a], k, sd) for k in range(5)], [0.55, 0.5, 0.42, 0.36, 0.3], 0x5A3C28, 6, 0.8)
    for k in (2, 4):
        P.tube([at(idx[a], k, sd) + UP * 0.1 for a in range(0, n_, 4)], 0.34, GOLD if k == 2 else 0x8A5E3C, 6, 0.6)
    for a in range(9, n_ - 6, 12):                                          # gun ports, with the guns still in them
        i = idx[a]
        o = mix(at(i, 1, sd), at(i, 2, sd), 0.6)
        r_ = L.right[i] * sd
        P.tube([o + r_ * -1.6, o + r_ * 0.6, o + r_ * 1.9], [0.34, 0.42, 0.5], 0x3A4648, 10, 0.4)
        P.m.box(o + UP * 1.35 + r_ * 0.3, (0.8, 0.1, 0.7), CORAL, L.tan[i], r_)
for a in range(3, n_, 12):                                                  # what is left of the deck above
    i = idx[a]
    P.beam(at(i, 4, -1), at(i, 4, 1), 0.38, 0x5A3C28)
    if R.random() < 0.6 and a + 10 < n_:
        j = idx[a + 10]
        l0, l1 = sorted((R.uniform(-1, 1), R.uniform(-1, 1)))
        for m in np.arange(l0, l1, 0.14):
            m0, m1 = (m + 1) / 2, (m + 1.115) / 2
            f_ = [mix(at(i, 4, -1), at(i, 4, 1), m0), mix(at(i, 4, -1), at(i, 4, 1), m1), mix(at(j, 4, -1), at(j, 4, 1), m1), mix(at(j, 4, -1), at(j, 4, 1), m0)]
            col = tint(WOOD, 0xA87A50, R.random() * 0.5)
            P.m.face([v + UP * 0.4 for v in f_], col, 0.85), P.m.face([v + UP * 0.4 for v in f_[::-1]], col, 0.85)
for fr, h, lean in ((0.22, 30, -0.10), (0.52, 36, 0.06), (0.82, 24, 0.2)):     # masts
    i = idx[int(n_ * fr)]
    o, t, r = L.pos[i] + L.right[i] * 0, L.tan[i], L.right[i]
    o = o + UP * 14.4
    up = norm(UP + r * lean + t * lean * 0.6)
    P.tube([o, o + up * h * 0.5, o + up * h], [0.7, 0.55, 0.25], WOOD, 10, 0.8)
    P.beam(o - r * 11 , o + r * 11, 0.45, 0x5A3C28)
    for y, w_ in ((0.42, 10), (0.78, 7)):
        m = o + up * h * y
        a, b_ = m - r * w_ + UP * 1.2, m + r * w_ - UP * 1.4
        P.beam(a, b_, 0.26, WOOD)
        for u0 in np.arange(0, 0.95, 0.2):                                   # a torn sail
            dr = R.uniform(2.5, 8.0)
            p0, p1 = mix(a, b_, u0), mix(a, b_, u0 + 0.19)
            b0, b1 = p0 - UP * dr + t * 1.4, p1 - UP * dr * R.uniform(0.6, 1) + t * 1.4
            P.m.face([p0, p1, b1, b0], 0xDCE8D0, 0.9), P.m.face([p0, b0, b1, p1], 0xDCE8D0, 0.9)
    P.tube([o + up * h * 0.7, at(i, 4, 1)], 0.06, 0xC8A868, 5), P.tube([o + up * h * 0.7, at(i, 4, -1)], 0.06, 0xC8A868, 5)
i = idx[0]                                                                   # the stern stands over the way in
o, t, r = L.pos[i], L.tan[i], L.right[i]
for lv, (y, w_) in enumerate(((15, 15.4), (19.6, 14.2), (24, 12.4))):
    P.m.box(o + UP * (y + 2) + t * 4.5, (w_, 2.2, 5.5), tint(WOOD, 0xA87A50, 0.2), r, -t, 0.85)
    P.m.box(o + UP * (y + 4.2) + t * 4.2, (w_ + 0.5, 0.35, 6.1), GOLD, r, -t, 0.4), P.m.box(o + UP * y + t * 4.2, (w_ + 0.3, 0.25, 5.9), CORAL, r, -t, 0.6)
    for u in np.linspace(-0.8, 0.8, 7 - lv):
        P.m.box(o + UP * (y + 2.1) + r * u * w_ - t * 1.05, (0.85, 1.25, 0.1), 0xFFE08A, r, -t, 0.75, GLOW)
        P.m.box(o + UP * (y + 2.1) + r * u * w_ - t * 1.1, (0.08, 1.25, 0.12), GOLD, r, -t)
for u in (-1, 1):
    P.lathe(o + r * u * 11 + UP * 28.4 + t * 1, [(0.2, 0), (0.9, 0.6), (1.0, 2.2), (0.3, 3.0), (0.02, 3.8)], [GOLD, 0xFFE08A, GOLD, GOLD], 8, 0.5)
    P.lamp(o + r * u * 9 + UP * 12, 0xFFD890, 900_000, 24)
for s_ in np.arange(wreck[0] + 24, wreck[1], 30):
    P.lamp(P.spot(s_)[0] + UP * 11, 0x9CF0E0, 1_600_000, 28)

# ---- kelp ---------------------------------------------------------------------------------------------------------


def kelp(x_, z_, h):
    y = P.y(x_, z_) - 0.4
    ph = R.uniform(0, 6)
    pt = lambda u: np.array([x_ + 2.0 * math.sin(u * 3.2 + ph) * u, y + h * u, z_ + 2.0 * math.cos(u * 2.7 + ph) * u])
    P.tube([pt(u) for u in np.linspace(0, 1, 7)], [0.34, 0.3, 0.27, 0.24, 0.2, 0.15, 0.05], 0x5E7A34, 5, 0.7)
    for k in range(int(h / 1.5)):
        u = (k + 1) * 1.5 / h
        if u > 1:
            break
        o = pt(u)
        a = ph + k * 2.1
        d = np.array([math.cos(a), 0.25, math.sin(a)])
        s_ = np.array([-d[2], 0, d[0]]) * 0.55
        l_ = 3.4 * (1.15 - u * 0.5)
        m, e = o + d * l_ * 0.55 + UP * 0.5, o + d * l_ - UP * 0.5
        col = tint(0x4E8A34, 0xB8C84A, u * 0.8)
        for q_ in ([o, m - s_, e], [o, e, m + s_]):
            P.m.face(q_, col, 0.7), P.m.face(q_[::-1], col, 0.7)


for _ in range(260):
    s_ = R.uniform(S['kelp'][0] - 20, S['king'][0] + 20)
    sd = R.choice((-1, 1))
    o, t, r = P.edge(s_, sd, R.uniform(2, 34) ** 1.0)
    if c.fits(o, t, (1.2, 1.2)):
        kelp(o[0], o[2], R.uniform(15, 27))


def clam(p, yaw, s_, gape=0.7):
    """A giant clam with its pearl."""
    ca, sa = math.cos(yaw), math.sin(yaw)
    fx, fz = np.array([ca, 0, -sa]), np.array([sa, 0, ca])
    for up_ in (0, 1):
        n1, n2 = 14, 4
        tilt = gape if up_ else 0.12
        g_ = {}
        for j in range(n1 + 1):
            a = math.pi * j / n1
            for k in range(n2 + 1):
                e = k / n2
                rr = e * (1 + (0.10 if j % 2 else 0) * e)
                X, Zz, Y = math.cos(a) * rr * 1.2, -math.sin(a) * rr, (1 - e * e) * 0.36
                y_, z2 = Y * math.cos(tilt) + (-Zz) * math.sin(tilt), Zz * math.cos(tilt) + Y * math.sin(tilt)
                if not up_:
                    y_ = -Y * 1.0 + (-Zz) * 0.12
                    z2 = Zz
                g_[j, k] = p + (fx * X + fz * (z2 + 0.5) + UP * (y_ + 0.3)) * s_
        for j in range(n1):
            for k in range(n2):
                f_ = [g_[j, k], g_[j + 1, k], g_[j + 1, k + 1], g_[j, k + 1]]
                P.m.face(f_, 0xB08ACC if k < 3 else 0xE8C8E8, 0.6), P.m.face(f_[::-1], 0xF4A8B8 if k < 3 else 0xFFF0E8, 0.3)
    P.lathe(p + UP * 0.25 * s_ - fz * 0.12 * s_, [(0.02, 0), (0.16 * s_, 0.06 * s_), (0.22 * s_, 0.22 * s_), (0.16 * s_, 0.38 * s_), (0.02, 0.44 * s_)], 0xFFF8F0, 14, 0.5, GLOW)


for sec, a, b, m in (('kelp', 20, 0, 34), ('lair', -20, 60, 40)):
    for s_ in np.arange(S[sec][0] + a, S[sec][1] + b, m):
        sd = R.choice((-1, 1))
        o, t, r = P.edge(s_, sd, 5.5)
        if c.fits(o, t, (4, 4)):
            o[1] = P.y(o[0], o[2])
            clam(o, turned(norm(-r * sd - t * 0.6)), 3.6)

# ---- the sea king ---------------------------------------------------------------------------------------------------
kp = np.array([-200 * Z, 15.0, 102 * Z])
kd = norm(P.spot(S['king'][0] + 120)[0] * [1, 0, 1] - kp * [1, 0, 1])
kd = norm(np.array([-0.55, 0, 0.83]))


def king(x, y, z):
    ax = np.abs(x)
    d = d_box(x, y - 5, z - 2, (10, 5, 9), 1)                                                  # throne
    d = np.minimum(d, d_box(x, y - 17, z - 9, (10, 18, 2), 1))
    d = np.minimum(d, d_box(ax - 9, y - 13, z - 1, (2, 4, 8), 0.8))
    b = d_egg(x, y - 20, z - 3, (7.4, 9.5, 5.2))                                                # body
    b = smin(b, d_egg(ax - 6.6, y - 25.5, z - 3, (3.6, 3.4, 3.4)), 2)
    b = smin(b, d_rod(ax, y, z, (3.6, 12.5, 0), (4.4, 12.5, -10), 3.2, 2.9), 2)                 # legs
    b = smin(b, d_rod(ax, y, z, (4.4, 12.5, -10), (4.6, 1.5, -10.5), 2.7, 2.2), 1.2)
    b = np.minimum(b, d_egg(ax - 4.7, y - 1.2, z + 12.5, (2.2, 1.8, 3.4)))
    b = smin(b, d_rod(ax, y, z, (8.6, 25, 3), (10.6, 18, 0), 2.2, 1.9), 1)                      # arms
    b = smin(b, d_rod(ax, y, z, (10.6, 18, 0), (10, 18.5, -8), 1.8, 1.7), 1)
    b = smin(b, d_egg(ax - 10, y - 18.8, z + 9, (1.9, 1.7, 2)), 0.6)
    b = smin(b, d_rod(x, y, z, (0, 28, 3), (0, 32, 2.6), 2.3, 2.2), 1.2)
    h = d_egg(x, y - 35.5, z - 2, (4.2, 5, 4.4))                                                # head
    h = smin(h, d_egg(x, y - 35.0, z + 2.6, (0.9, 1.7, 1.2)), 0.5)
    h = smin(h, d_box(x, y - 37.4, z + 1.9, (3, 0.5, 0.7), 0.4), 0.6)
    h = smax(h, -d_egg(ax - 1.7, y - 36.2, z + 2.9, (1.0, 0.75, 0.9)), 0.3)
    w = 1.0 * np.sin(x * 2.2 + y * 0.5)
    h = smin(h, d_egg(x, y - 28.5, z + 1.6 - 0.12 * w, (3.6, 6.4, 2.5)), 1.2)         # beard
    h = smin(h, d_egg(x, y - 34.5, z - 4.6, (5.2, 6.4, 3.4)) + 0.16 * w, 1)
    b = np.minimum(b, h)
    b = np.minimum(b, np.maximum(np.abs(np.hypot(x, z - 2) - 4.7) - 0.45, np.abs(y - 40 - 1.6 * np.abs(np.cos(np.arctan2(x, z - 2) * 3.5))) - 1.7))
    return np.minimum(d, b) - 0.25 * (fbm(x, y, z, 0.35, 2, 6) - 0.5)


def hue(p, n):
    y = p[:, 1]
    out = np.tile(rgb(0xB8C4AE), (len(p), 1))
    moss = smooth(0.35, 0.8, n[:, 1]) * smooth(0.4, 0.6, fbm(p[:, 0], p[:, 1], p[:, 2], 0.2, 3, 3))
    out = out * (1 - moss[:, None]) + np.array(rgb(0x5E9A78)) * moss[:, None]
    crown = (y > 38.6) & (np.hypot(p[:, 0], p[:, 2] - 2) > 3.9)
    out[crown] = rgb(GOLD)
    eye = (np.abs(np.abs(p[:, 0]) - 1.7) < 0.9) & (np.abs(y - 36.2) < 0.7) & (p[:, 2] < -1.6)
    out[eye] = rgb(0x9CFFF0)
    return out * (0.72 + 0.28 * smooth(-0.6, 0.4, n[:, 1]))[:, None]


P.sculpt(kp, (-15, -3, -18), (15, 46, 13), king, hue, turned(kd), 0.42, 0.75, adaptivity=0.03, scale=1.15)
kx = np.cross(UP, -kd)
kx = norm(np.cross(kd, UP))
for sg in (1,):                                                              # his trident
    a = kp + kx * sg * 12 + kd * 10.8
    P.tube([a - UP * 2, a + UP * 46], 0.62, GOLD, 10, 0.35)
    P.tube([a + kx * -4.4 + UP * 57, a + kx * -4.4 + UP * 48, a + kx * -2.6 + UP * 45, a + kx * 2.6 + UP * 45, a + kx * 4.4 + UP * 48, a + kx * 4.4 + UP * 57], [0.15, 0.7, 0.75, 0.75, 0.7, 0.15], GOLD, 8, 0.35)
    P.tube([a + UP * 44, a + UP * 52, a + UP * 60], [0.75, 0.75, 0.12], GOLD, 8, 0.35)
P.lamp(kp + kd * 10 + UP * 46, 0x9CFFF0, 1_500_000, 30)

# ---- arches of living coral over the climb ---


def coral(s_, col, r0=1.5, high=13.0):
    q, t, r = P.spot(s_)
    w_ = P.edge(s_, 1, 3.2)[0] - q
    w_ = math.hypot(w_[0], w_[2])
    n = 16
    pts = [q + r * -math.cos(a) * w_ * (1 + 0.04 * math.sin(k * 2.3)) + UP * (high * math.sin(a) ** 0.8 - 1.5) + t * 1.2 * math.sin(k * 1.1) for k, a in enumerate(np.linspace(0, math.pi, n + 1))]
    P.tube(pts, [r0 * (1.25 - 0.6 * math.sin(math.pi * k / n)) for k in range(n + 1)], col, 9, 0.75)
    for k in range(1, n):
        for _ in range(3):
            d = norm(pts[k] - (q + UP * 2) + t * R.uniform(-9, 9) + np.array([R.uniform(-3, 3), R.uniform(0, 4), R.uniform(-3, 3)]))
            l_ = R.uniform(2, 4.6)
            m = pts[k] + d * l_ * 0.55
            e = m + norm(d + UP * 0.5) * l_ * 0.5
            P.tube([pts[k], m, e], [0.55, 0.42, 0.3], col, 6, 0.75)
            P.lathe(e, [(0.02, -0.35), (0.36, 0), (0.02, 0.4)], tint(col, 0xFFFFFF, 0.5), 6, 0.6)


for k, (s_, col) in enumerate(((S['king'][0] + 24, CORAL), (S['king'][0] + 60, 0xB070D8), (S['king'][0] + 152, 0xF4B84A), (S['king'][0] + 186, CORAL), (S['vents'][0] + 52, 0x48C8B0), (S['vents'][0] + 90, 0xF078A8), (S['vents'][0] + 128, 0xB070D8))):
    coral(s_, col, 1.4, 13 + k % 3)

# ---- vents ---------------------------------------------------------------------------------------------------------------


def vent(x_, z_, h, r_, glow=True):
    y = P.y(x_, z_) - 1.5
    P.lathe((x_, y, z_), [(r_ * 1.9, 0), (r_ * 1.35, h * 0.3), (r_ * 1.05, h * 0.62), (r_ * 0.8, h), (r_ * 0.5, h), (r_ * 0.45, h - 1.5), (0.02, h - 1.6)], [0x3E4A5A, 0x4E5668, 0x6A5A5E, 0xC8764A, 0xFF9A4A, 0xFFC060], 9, 0.8)
    top = np.array([x_, y + h, z_])
    P.lamp(top + UP * 1.5, 0xFF9A50, 700_000, 18)
    for k in range(16):                                                       # bubbles, always rising
        o = top + UP * (k * 2.1 + R.uniform(0, 1)) + np.array([R.uniform(-1, 1), 0, R.uniform(-1, 1)]) * (0.5 + k * 0.10)
        b_ = R.uniform(0.25, 0.75)
        P.lathe(o, [(0.02, -b_), (b_ * 0.75, -b_ * 0.65), (b_, 0), (b_ * 0.75, b_ * 0.65), (0.02, b_)], 0xBFF6FF, 8, 0.35, GLOW)


for s_ in np.arange(S['vents'][0] + 6, launch, 21):
    for sd in (-1, 1):
        o, t, r = P.edge(s_ + R.uniform(-5, 5), sd, R.uniform(4, 8))
        if c.fits(o, t, (2.6, 2.6)) and P.y(o[0], o[2]) > o[1] - 9:
            vent(o[0], o[2], R.uniform(6, 13), R.uniform(1.3, 2.1))
for _ in range(16):
    o, t, r = P.spot(R.uniform(launch + 10, land1 - 10), R.choice((-1, 1)) * R.uniform(18, 46))
    if c.fits(o, t, (3, 3)):
        vent(o[0], o[2], R.uniform(12, 22), R.uniform(1.8, 2.8))

# ---- the temple --------------------------------------------------------------------------------------------------------------
H = 15.0
st = np.arange(temple[0], temple[1] + 0.1, (temple[1] - temple[0]) / round((temple[1] - temple[0]) / 8.0))
for k, s_ in enumerate(st):
    for sd in (-1, 1):
        for lane_ in (2.2, 8.2):
            o, t, r = P.edge(s_, sd, lane_)
            o[1] = P.spot(s_)[0][1] - 0.4
            P.block(o - UP * 1.6, (4.2, 1.6, 2.6), t, r, w=W)
            pillar(o, H, 1.15, lane_ > 5 and noise(k * 1.3, sd * 3.0, 0.5, 2) > 0.62)
for a, b_ in zip(st, st[1:]):
    p0, t, r = P.spot((a + b_) / 2)
    ln = (b_ - a) / 2 + 0.5
    wd = P.edge((a + b_) / 2, 1, 2.2)[0] - p0
    wd = math.hypot(wd[0], wd[2])
    k = int(round((a - temple[0]) / 8))
    for sd in (-1, 1):
        P.block(p0 + r * sd * wd + UP * (H + 0.6), (ln, 1.0, 1.5), t, r, w=W)
        P.m.box(p0 + r * sd * (wd - 1.52) + UP * (H + 0.6), (ln, 0.32, 0.06), (TEAL, GOLD)[k % 2], t, r)
        if noise(k * 0.9, sd * 2.0, 3.0, 8) < 0.62:
            P.block(p0 + r * sd * (wd + 3.2) + UP * (H + 1.8), (ln, 0.45, 5.0), t, r, w=W)
    if k % 3 == 0:
        P.block(p0 + UP * (H + 1.9), (ln, 0.5, wd), t, r, w=W)
    else:
        P.beam(p0 + r * wd + UP * (H + 1.8), p0 - r * wd + UP * (H + 1.8), 0.7, STONE)
        if k % 3 == 1:
            P.lamp(p0 + UP * 13, 0xBFFFF0, 1_500_000, 26)
    if k % 2:                                                                # braziers of cold fire
        for sd in (-1, 1):
            o = p0 + r * sd * (wd + 0.2)
            P.lathe(o, [(0.5, -1), (0.35, 2.2), (1.1, 3.0), (1.2, 3.4), (0.1, 3.2)], GOLD, 10, 0.4)
            P.lathe(o + UP * 3.2, [(0.8, 0), (0.7, 0.8), (0.3, 1.8), (0.02, 2.8)], 0x6CFFE0, 8, 1.6, GLOW)
for s_, sg in ((temple[0], -1), (temple[1], 1)):                              # gables
    q, t, r = P.spot(s_)
    f = t * sg
    x = np.cross(UP, f)
    o = q + f * 1.4 + UP * (H + 1.2)
    P.block(o - f * 0.6, (22, 1.2, 1.6), x, f, w=W), P.m.box(o + f * 1.05, (22, 0.4, 0.1), GOLD, x, f)
    P.stone([o - x * 22 + UP * 1.2, o + x * 22 + UP * 1.2, o + UP * 11], x, W), P.stone([o + x * 22 + UP * 1.2 - f, o - x * 22 + UP * 1.2 - f, o + UP * 11 - f], x, W)
    P.tube([o - x * 23 + UP * 1.0, o + UP * 11.6], 0.8, PALE, 8), P.tube([o + x * 23 + UP * 1.0, o + UP * 11.6], 0.8, PALE, 8)
    e = o + UP * 4.6 + f * 0.1                                                # a carved shell
    for a in np.linspace(0.12, math.pi - 0.12, 9):
        P.tube([e - UP * 1.4, e - UP * 1.4 + x * math.cos(a) * 4.6 + UP * math.sin(a) * 4.6], [0.25, 0.62], GOLD if int(a * 10) % 2 else CORAL, 8, 0.4)
    P.lathe(o + UP * 11.8, [(0.9, 0), (0.6, 1), (1.4, 2.2), (0.02, 4)], GOLD, 8, 0.4)
    for u in (-0.92, -0.72, 0.72, 0.92):
        pillar(q + f * 1.2 + x * u * 21 - UP * 0.4, H, 1.25)

# ---- what lives there now ------------------------------------------------------------------------------------------------------
oc = np.array([176 * Z, 0, -108 * Z])
oc[1] = P.y(oc[0], oc[2]) - 0.5
SKIN, PINK_, SPOT = 0xE0486A, 0xFFB8C0, 0xFF8A5E
od = norm(P.spot(S['lair'][0] - 40)[0] * [1, 0, 1] - oc * [1, 0, 1])
c.fits(oc, (1, 0, 0), (12, 12))


def octopus(x, y, z):
    ax = np.abs(x)
    d = d_egg(x, y - 17, z - 4.0, (9.5, 11.5, 10.5))
    d = smin(d, d_egg(x, y - 7, z + 1.5, (9.5, 7, 8)), 4)
    d = smin(d, d_egg(ax - 5.2, y - 10.2, z + 6.2, (3.4, 3.8, 3.2)), 1.2)
    d = smax(d, -d_egg(ax - 5.4, y - 10.2, z + 9.0, (2.5, 2.7, 2.0)), 0.5)
    return d - 0.5 * (fbm(x, y, z, 0.22, 2, 6) - 0.5)


def flesh(p, n):
    out = np.tile(rgb(SKIN), (len(p), 1))
    s_ = smooth(0.60, 0.66, noise(p[:, 0] * 0.33, p[:, 1] * 0.33, p[:, 2] * 0.33, 5))
    out = out * (1 - s_[:, None]) + np.array(rgb(SPOT)) * s_[:, None]
    lo = smooth(8, 1, p[:, 1])
    out = out * (1 - lo[:, None]) + np.array(rgb(PINK_)) * lo[:, None]
    return out


yaw = turned(od)
P.sculpt(oc, (-14, -2, -14), (14, 31, 18), octopus, flesh, yaw, 0.42, 0.35, adaptivity=0.02)
ex, ez = norm(np.cross(od, UP)), od
for sg in (-1, 1):
    o = oc + ex * sg * 5.4 + ez * 6.6 + UP * 10.2
    P.sculpt(o, (-3.2, -3.2, -3.2), (3.2, 3.2, 3.2), lambda x, y, z: d_ball(x, y, z, 2.35), lambda p, n: np.where((np.abs(p[:, 1]) < 0.55)[:, None] & (p[:, 2] < -0.9)[:, None] & (np.abs(p[:, 0]) < 1.6)[:, None], np.array([rgb(0x1A1024)]), np.array([rgb(0xFFD23E)])), yaw, 0.25, 0.15, adaptivity=0.01)


def arm(pts, r0, hang):
    """One arm, thick to thin, with suckers along its underside."""
    n = 26
    ctl = [np.array(p, float) for p in pts]
    ctl = [2 * ctl[0] - ctl[1]] + ctl + [2 * ctl[-1] - ctl[-2]]
    out = []
    for k in range(n + 1):
        u = k / n * (len(pts) - 1)
        i_ = min(int(u), len(pts) - 2)
        f_ = u - i_
        a, b_, c_, d_ = ctl[i_:i_ + 4]
        out.append(0.5 * (2 * b_ + (c_ - a) * f_ + (2 * a - 5 * b_ + 4 * c_ - d_) * f_ ** 2 + (3 * b_ - a - 3 * c_ + d_) * f_ ** 3))
    rad = [r0 * (1 - 0.86 * (k / n) ** 1.1) for k in range(n + 1)]
    P.tube(out, rad, SKIN, 12, 0.35)
    for k in range(3, n):
        t_ = norm(out[k + 1] - out[k - 1])
        dn = norm(hang - out[k])
        dn = norm(dn - t_ * (dn @ t_))
        sd_ = np.cross(t_, dn)
        for u in (-0.42, 0.42):
            o = out[k] + (dn * math.cos(u) + sd_ * math.sin(u)) * rad[k] * 0.96
            m = dn * math.cos(u) + sd_ * math.sin(u)
            P.tube([o - m * 0.1, o + m * rad[k] * 0.14], [rad[k] * 0.36, rad[k] * 0.27], PINK_, 8, 0.4)


sp = (S['lair'][0] - 14, S['market'][0] + 8)
for k, u in enumerate(np.linspace(0.03, 0.97, 5)):
    q, t, r = P.spot(mix(*sp, u))
    out = norm((q - oc) * [1, 0, 1])
    e_ = 10.8
    s0 = oc + out * 5 + UP * 4
    h = (12.5, 15, 13.5, 15, 12.5)[k]
    end = q + out * (e_ + 6)
    end[1] = P.y(end[0], end[2]) + 0.6
    sw = t * (3 if k % 2 else -3)
    tip = end + out * 5 + sw * 2
    tip[1] = P.y(tip[0], tip[2]) + 0.5
    arm([s0, q - out * (e_ + 4.0) + UP * h * 0.62, q - out * 3 + UP * h, q + out * (e_ - 0.6) + UP * h * 0.82, end, tip, tip + sw * 1.4 - out * 2.5 + UP * 1.6, tip + sw * 0.3 - out * 2.6 + UP * 2.2], 2.5, q + UP * 2)
P.lamp(oc + od * 12 + UP * 12, 0xFFB0A0, 2_000_000, 30)

# ---- the reef ----------------------------------------------------------------------------------------------------------------------
P.verge(['coral0', 'coral1', 'coral2', 'anemone', 'table'], 4.2, None, (0.8, 7), (0.9, 2.2))
P.scatter(['coral0', 'coral1', 'coral2', 'table', 'anemone'], 420, (-290, -205, 250, 245), None, (1.0, 3.2), clear=1.5)
P.scatter(['rock0', 'rock1', 'rock2'] if 'rock0' in P.size else ['column1'], 60, (-290, -205, 250, 245), None, (0.8, 2.4))
P.scatter(['column1', 'column0'], 34, (-150, -110, 110, 60), None, (0.8, 1.3))
P.scatter(['kelp'], 150, (-290, -205, 250, 245), None, (1.0, 2.0), 1.0)
P.scatter(['chest'], 7, (-120, 20, 200, 190), None, (1.3, 1.8))
for k in range(34):
    s_ = R.uniform(0, L.len)
    c_ = P.spot(s_, R.uniform(-32, 32), R.uniform(7, 17))[0]
    nm = ('fish0', 'fish1')[k % 2]
    rr, ph, rt = R.uniform(6, 14), R.uniform(0, 6), R.uniform(0.3, 0.6) * R.choice((-1, 1))
    for j in range(6):
        c.prop(nm, c_ + np.array([R.uniform(-2, 2), R.uniform(-1.6, 1.6), R.uniform(-2, 2)]), 0, R.uniform(0.9, 1.6), move=3, args=(rr + R.uniform(-1, 1), ph + j * 0.16, rt, 0))
for k in range(30):
    c.prop('jelly', P.spot(R.uniform(0, L.len), R.choice((-1, 1)) * R.uniform(13, 34), R.uniform(8, 20))[0], 0, R.uniform(0.9, 2.2), move=1, args=(R.uniform(0.4, 0.8), 0, 0, 0))
for k in range(3):
    c.prop('whale', (-20 + 40 * k, 50 + 9 * k, -10), 0, 2.4, move=3, args=(80 + 24 * k, k * 2.1, 0.06, 0))

# ---- what there is to do --------------------------------------------------------------------------------------------------------------
P.boxes(S['avenue'][0] + 120, -5.6, -1.9, 1.9, 5.6)
P.boxes(wreck[0] + 60, -4.8, 0, 4.8)
P.boxes(S['kelp'][0] + 96, -5, 0, 5)
P.boxes(S['king'][0] + 76, -4.8, 0, 4.8)
P.boxes(S['vents'][0] + 70, -4.8, 0, 4.8)
P.boxes(temple[0] + 34, -5, -1.7, 1.7, 5)
P.boxes(S['market'][0] + 84, -5, 0, 5)
P.pads((S['avenue'][0] + 78, 0), (wreck[0] + 26, 0), (S['kelp'][0] + 60, -4.6), (S['king'][0] + 50, 4.6), (S['king'][0] + 130, 0), (temple[0] + 12, 0), (S['market'][0] + 40, 4.6), (S['market'][0] + 170, -4.6))
P.kick(S['avenue'][0] + 156, 4.8), P.kick(S['market'][0] + 120, -4.8)
P.machine('vent', S['kelp'][0] + 134, -4.4, 4, 0, 2.6), P.machine('vent', S['kelp'][0] + 150, 4.4, 4, 0.5, 2.6)
P.machine('vent', S['vents'][0] + 22, 4, 4, 0, 2.6), P.machine('vent', S['vents'][0] + 38, -4, 4, 0.5, 2.6)
P.zone('belt', (S['market'][0] + 190, S['market'][0] + 240), (-1, 1), 6)
for s_, a, v in ((S['avenue'][0] + 172, 6, 0.9), (temple[0] + 70, 5, 0.9), (S['market'][0] + 104, 6, 1.0)):
    c.mark('mover', s_, a, v)
P.save()
