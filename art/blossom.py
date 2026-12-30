"""Blossom Pass: an avenue of cherry trees, a high red bridge, bamboo, three switchbacks up terraced
fields, a hundred gates along the ridge, straight through a temple, and a glide past the pagoda.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from place import *

P = Place('blossom', [
    #  x     z     y    half  left   right
    (-74,   114,  6.0, 8.8,  10.,  10., 'avenue'),
    (0,     114,  6.0, 8.8,  10.,  10.),
    (62,    108,  6.0, 8.8,  10.,  10.),
    (112,    84,  6.4, 8.0,  8.8,  8.8, 'bridge'),
    (150,    44,  6.8, 8.0,  8.8,  8.8),
    (176,    -2,  7.4, 7.6,  8.6,  8.6, 'bamboo'),
    (160,   -48,  8.6, 7.4,  8.4,  8.4),
    (194,   -84, 10.2, 7.4,  8.4,  8.4),
    (234,  -120, 12.0, 7.4,  8.4,  8.4),
    (226,  -172, 14.0, 7.8,  9.0,  9.0),
    (178,  -204, 16.0, 8.4,  9.8,  9.8, 'terrace'),
    (112,  -200, 18.4, 8.4,  9.8,  9.8),
    (58,   -218, 20.8, 8.4,  10.,  10.),
    (42,   -262, 23.0, 8.4,  10.,  10.),
    (78,   -296, 25.0, 8.4,  10.,  10.),
    (138,  -292, 27.6, 8.4,  10.,  10.),
    (190,  -306, 30.0, 8.4,  10.,  10.),
    (204,  -350, 32.4, 8.4,  10.,  10.),
    (164,  -382, 34.6, 8.4,  10.,  10.),
    (104,  -380, 37.0, 8.4,  9.8,  9.8),
    (44,   -384, 39.4, 7.6,  8.6,  8.6, 'gates'),
    (-14,  -376, 41.4, 7.6,  8.6,  8.6),
    (-62,  -346, 43.0, 7.6,  8.6,  8.6),
    (-96,  -304, 44.0, 7.6,  8.6,  8.6),
    (-108, -256, 44.4, 9.0,  10.4, 10.4, 'temple'),
    (-112, -204, 44.4, 9.0,  10.4, 10.4),
    (-116, -160, 44.4, 9.0,  10.,  10., 'soar'),
    (-126,  -70, 32.0, 9.0,  10.,  10.),
    (-140,   22,  7.4, 10.,  13.,  13., 'sand'),
    (-148,   72,  6.6, 10.5, 13.,  13.),
    (-126,  106,  6.2, 9.4,  11.,  11.),
], ['coast', 'sakura'], seed=9)
L, S, c, R, on = P.L, P.S, P.c, P.R, P.on
RED, INK, GOLD, WHITE, WOOD, TILE = 0xD8362E, 0x2A2630, 0xE8B848, 0xFFF6EA, 0x7A4A32, 0x4C5668

launch = S['soar'][0] + 14
land_at = S['sand'][0] - 14
P.flight(launch, land_at, ((0.2, -4, 0.8), (0.45, 4, 1.6), (0.66, -2, 0.8), (0.84, 3, -0.6)))
br = on('bridge', 6, -10)
P.deck(br)
P.hump(on('bridge', 34, -36), 4.6, 26)
hall = on('temple', 8, -14)
P.flat(on('temple', -8, 0))
P.indoor(on('temple', 14, -18), 0.55, 12)

RIVER = [(330, -420), (290, -240), (300, -110), (240, 0), (150, 44), (112, 86), (40, 50), (-40, 10), (-90, -60), (-60, -130), (-150, -110), (-260, -60), (-420, 40)]
RIVER = [(420, -160), (330, -70), (250, 20), (150, 40), (100, 70), (30, 40), (-40, 0), (-96, -50), (-180, -50), (-300, 30), (-460, 60)]


def river(x, z):
    best = np.full(np.shape(x), 1e9)
    for (ax, az), (bx, bz) in zip(RIVER, RIVER[1:]):
        t = np.clip(((x - ax) * (bx - ax) + (z - az) * (bz - az)) / ((bx - ax) ** 2 + (bz - az) ** 2), 0, 1)
        best = np.minimum(best, np.hypot(x - ax - (bx - ax) * t, z - az - (bz - az) * t))
    return best + 14 * (fbm(x, 0, z, 0.025, 2, 3) - 0.5)


def height(x, z):
    r = river(x, z)
    y = 5.5 + 5 * (fbm(x, 0, z, 0.02, 3, 5) - 0.45)
    # The mountainside, in steps as wide as a field
    up = smooth(-90, -400, z + 26 * (fbm(x, 0, z, 0.012, 2, 14) - 0.5)) * 46 + 14 * (fbm(x, 0, z, 0.01, 3, 15) - 0.4) * smooth(-100, -220, z)
    up = up * smooth(-250, -130, x) * smooth(330, 240, x) + 40 * smooth(-60, -260, x - 0.25 * z - 60) * smooth(-40, -160, z)
    q = up / 3.2
    step = (np.floor(q) + smooth(0.8, 1.0, q % 1)) * 3.2
    y = y + mix(up, step, smooth(-150, -180, z) * smooth(-40, 10, x))
    return mix(-3, y, smooth(9, 26, r))


ground = P.settle(height, 36, 3, low=0.2)
g = P.land((-265, -8, -470), (335, 92, 195), ground)
P.crag((-112, -222), (44, 74), 43.4, rough=0.8, seed=4, power=3)
P.crag((-46, -66), (24, 22), 24, rough=0.8, seed=5)
P.crag((-226, -260), (44, 60), 74, rough=0.9, seed=6)
P.crag((-20, -440), (70, 28), 76, rough=0.9, seed=7)
P.crag((290, -300), (36, 70), 66, rough=0.9, seed=8)
P.crag((250, -430), (50, 32), 80, rough=0.9, seed=9)
P.roads(slope=lambda s: 2.4 if S['terrace'][0] < s < launch + 9 else 0.7, side=1.6, open_=0.7, cliffs=0.5)


def weigh(p, n, shade):
    soil, grow, rock, _ = P.wild(p, n, shade, (0.5, 1.8), (0.8, 0.6))
    wall = rock * (p[:, 2] < -150) * (p[:, 0] > -50) * (p[:, 0] < 240) * smooth(60, 52, p[:, 1])
    return soil, grow, rock - wall, wall


P.skin(weigh, 0.1)


def far(x, z):
    away = np.maximum(np.maximum(-265 - x, x - 335), np.maximum(-470 - z, z - 195))
    v = fbm(x, 0, z, 0.0055, 5, 40)
    return height(x, z) + smooth(0, 300, away) * 330 * np.maximum(v - 0.3, 0) ** 1.25 * mix(0.4, 1, smooth(260, -200, z))


P.hills(far, (-1000, -1180, 1060, 860), 12, weigh)

# ---- the road ------------------------------------------------------------------------------
P.lay((1, br, 2), (2, on('bamboo', 10, 0), 14), (1, on('temple', 4, 14), 3), (3, on('sand', -20, -30), 12), soft=2)
P.walls()
for sp in (on('avenue'), on('terrace'), on('gates')):
    P.sides(sp, 0.4, 0.3, 0xF2ECE2, 0.7)


def rail(span, side=0, off=0.0, high=1.15):
    """Red rails, black posts, gold caps."""
    P.fence(span, side, [(0.5, 0.62, 0.12, RED, 0, 0.35), (high - 0.16, high, 0.2, RED, 0, 0.35)], (3, high + 0.12, 0.13, INK, GOLD), off)


rail(br)
rail(on('gates', -6, 0)), rail((S['temple'][0], S['temple'][0] + 8)), rail((S['temple'][1] - 14, launch))
low = ([(-0.4, 0.55, 0.5, 0xA8A29C), (0.55, 0.68, 0.6, 0xC4BEB6)], None)
for sp in (on('avenue'), on('terrace'), (S['avenue'][1], br[0])):
    P.fence(sp, 0, *low)
P.fence((br[1], S['terrace'][0]), 0, [(0.35, 0.43, 0.08, 0xB9A24E), (0.85, 0.93, 0.08, 0xB9A24E)], (2, 1.05, 0.09, 0x9C8A3E))
P.fence((land_at, L.len), 0, *low)
P.curb((RED, WHITE), skip=(br, hall))

# The bridge stands on red legs
P.slab(br, 0.9, RED, 0x8E2A24)
for u in (0.2, 0.4, 0.6, 0.8):
    q, t, r = P.spot(mix(*br, u))
    for sd in (-1, 1):
        a = q + r * sd * 7.6
        P.tube([a * [1, 0, 1] - UP * 5, a - UP * 0.6], 0.55, RED, 10, 0.4)
    P.beam(q - r * 8.6 - UP * 1.5, q + r * 8.6 - UP * 1.5, 0.4, 0xB02A24)
    P.beam(q - r * 7.6 - UP * 3.6, q + r * 7.6 - UP * 3.6, 0.25, 0xB02A24)


def gate(s, high=8.6, r=0.42, col=RED, sign=False):
    q, t, rt = P.spot(s)
    w = L.wr[P.i(s)] + 0.75 + r
    for sd in (-1, 1):
        a, b = P.spot(s, sd * (w + 0.35))[0], P.spot(s, sd * w)[0]
        a, b = a * [1, 0, 1] + UP * (min(a[1], P.y(a[0], a[2]) + 0.6) - 0.8), b * [1, 0, 1] + UP * (q[1] + high)
        P.tube([a, b], [r * 1.08, r * 0.9], col, 11, 0.4)
        P.tube([a, a + (b - a) * (1.9 / high)], r * 1.25, INK, 11, 0.5)
    top = q + UP * high
    P.beam(top - rt * (w + 0.9) - UP * 1.9, top + rt * (w + 0.9) - UP * 1.9, (0.2, 0.32), col, 0.4)
    for up, over, h, cc in ((0.0, 1.6, 0.34, col), (0.62, 2.3, 0.26, INK)):
        k = np.linspace(-1, 1, 7)
        pts = [top + rt * x * (w + over) + UP * (up + 0.75 * abs(x) ** 2.4) for x in k]
        for a, b in zip(pts, pts[1:]):
            P.beam(a, b, (0.36, h), cc, 0.4)
    if sign:
        P.m.box(top - UP * 0.95, (0.75, 0.75, 0.16), INK, rt, t), P.m.box(top - UP * 0.95, (0.6, 0.6, 0.2), GOLD, rt, t, 0.3)


s_ = S['gates'][0] + 4
while s_ < S['gates'][1] - 4:
    gate(s_)
    s_ += 5.2
gate(S['avenue'][0] + 118, 12.5, 0.8, sign=True)
gate(S['terrace'][0] + 6, 10, 0.6, sign=True)

# ---- the temple ---------------------------------------------------------------------------------
Wd = 10.4
walls = [(-1, 5.5, -1.0), (-1, 5.5, 9.5)]
P.shell(hall, [(-1, 5.6, -1.2), (-1, 5.6, 8.6)], col=0x9A5238, both=True)
P.shell(hall, [(1, 5.6, -1.2), (1, 5.6, 8.6)], col=0x9A5238, both=True)
P.shell(hall, [(-1, 0.2, 0.05), (-1, 5.6, 0.06)], col=0x9C6844, both=True), P.shell(hall, [(1, 0.2, 0.05), (1, 5.6, 0.06)], col=0x9C6844, both=True)
big = (hall[0] - 5, hall[1] + 5)
P.shell(big, [(-1, 11.5, 8.3), (-1, 7.5, 8.9), (-1, 3.0, 11.2), (-0.75, 0, 14.6), (-0.35, 0, 19.0), (-0.1, 0, 22.5), (0.1, 0, 22.5), (0.35, 0, 19.0), (0.75, 0, 14.6), (1, 3.0, 11.2), (1, 7.5, 8.9), (1, 11.5, 8.3)],
        col=TILE, both=False)
P.shell(big, [(-1, 11.8, 8.7), (-1, 7.5, 9.5), (-1, 3.0, 11.9), (-0.75, 0, 15.3), (-0.35, 0, 19.7), (-0.1, 0, 23.4), (0.1, 0, 23.4), (0.35, 0, 19.7), (0.75, 0, 15.3), (1, 3.0, 11.9), (1, 7.5, 9.5), (1, 11.8, 8.7)],
        col=TILE, both=True)
prof = [(-1, 11.8), (-1, 7.5), (-1, 3.0), (-0.75, 0), (-0.35, 0), (-0.1, 0), (0.1, 0), (0.35, 0), (0.75, 0), (1, 3.0), (1, 7.5), (1, 11.8)]
tops = [8.7, 9.5, 11.9, 15.3, 19.7, 23.4, 23.4, 19.7, 15.3, 11.9, 9.5, 8.7]
for s_ in np.arange(big[0], big[1] + 0.1, 1.6):
    pts = []
    for (f, o), y in zip(prof, tops):
        q, t, r = P.spot(s_)
        pts.append(q + r * (f * L.wr[P.i(s_)] + math.copysign(o, f)) + UP * (y + 0.12))
    P.tube(pts, 0.2 if big[0] + 1 < s_ < big[1] - 1 else 0.5, 0x5A6578, 5, 0.6)
a, b = P.spot(big[0] - 0.4, 0, 23.8)[0], P.spot(big[1] + 0.4, 0, 23.8)[0]
P.beam(a, b, (0.8, 0.7), INK)
for e, d in ((a, a - b), (b, b - a)):
    d = norm(d)
    P.tube([e, e + d * 1.2 + UP * 0.6, e + d * 1.6 + UP * 2.2, e + d * 0.8 + UP * 3.4], [0.7, 0.6, 0.4, 0.1], GOLD, 9, 0.3)
for k, s_ in enumerate((big[0] + 1.4, big[1] - 1.4)):
    q, t, r = P.spot(s_)
    sg = -1 if k == 0 else 1
    for lo, hi in ((11.6, 15.0), (15.0, 19.4), (19.4, 22.8)):
        w = lambda y: np.interp(y, [8.7, 11.9, 15.3, 19.7, 23.4], [19, 13.0, 7.8, 3.6, 1.0]) - 0.5
        f = [q - r * w(lo) + UP * lo, q + r * w(lo) + UP * lo, q + r * w(hi) + UP * hi, q - r * w(hi) + UP * hi]
        P.m.face(f, WHITE), P.m.face(f[::-1], WHITE)
    P.beam(q - r * 15.5 + UP * 10.9, q + r * 15.5 + UP * 10.9, (0.5, 0.9), RED, 0.4)
    P.beam(q - r * 7.5 + UP * 15.2 + t * sg * 0.2, q + r * 7.5 + UP * 15.2 + t * sg * 0.2, (0.35, 0.45), RED, 0.4)
    P.beam(q + UP * 11.5 + t * sg * 0.2, q + UP * 22 + t * sg * 0.2, 0.4, RED, 0.4)
    q = q + t * sg * 0.9 + UP * 13.1
    P.m.box(q, (2.6, 1.4, 0.25), INK, r, t), P.m.box(q, (2.3, 1.1, 0.32), GOLD, r, t, 0.3)
for s_ in np.arange(hall[0] + 1, hall[1], 7.0):
    q, t, r = P.spot(s_)
    for sd in (-1, 1):
        a = q + r * sd * (Wd + 0.75)
        P.tube([a - UP, a + UP * 11], 0.62, RED, 14, 0.35)
        P.tube([a, a + UP * 0.9], 0.8, INK, 14, 0.4), P.tube([a + UP * 9.2, a + UP * 9.6], 0.75, GOLD, 14, 0.3)
        o = q + r * sd * (Wd + 5.4)
        P.beam(o - UP, o + UP * 9, 0.35, INK)
        # Paper screens between the posts
        if s_ < hall[1] - 7:
            m = P.spot(s_ + 3.5, sd * (Wd + 5.35), 4.2)[0]
            P.m.box(m, (0.06, 2.6, 2.7), 0xFFE2B0, r, t, 0.12, GLOW)
            for u in (-1.35, 0, 1.35):
                P.beam(m + t * u - UP * 2.7 - r * sd * 0.08, m + t * u + UP * 2.7 - r * sd * 0.08, 0.07, INK)
            for u in (-1.6, 0, 1.6):
                P.beam(m - t * 2.8 + UP * u - r * sd * 0.08, m + t * 2.8 + UP * u - r * sd * 0.08, 0.07, INK)
    P.beam(q - r * (Wd + 5.4) + UP * 9.9, q + r * (Wd + 5.4) + UP * 9.9, (0.4, 0.55), RED, 0.35)
    # Lanterns between the beams
    for x in (-5, 5):
        a = q + r * x + t * 3.5 + UP * 7.6
        P.lathe(a, [(0.45, -1.1), (0.95, -0.7), (1.1, 0), (0.95, 0.7), (0.45, 1.1)], 0xFF6A3A, 14, 0.3, GLOW)
        P.beam(a + UP * 1.1, a + UP * 3, 0.05, INK), P.lathe(a, [(0.5, 1.05), (0.5, 1.3), (0.1, 1.32)], INK, 12)
for u in (0.25, 0.75):
    P.lamp(P.spot(mix(*hall, u), 0, 7)[0], 0xFFB070, 1_600_000, 30)
# A bronze bell the size of a kart, and a cat that waves
q, t, r = P.spot(sum(hall) / 2, Wd + 3.0, 0.1)
cat = q


def neko(x, y, z):
    ax = np.abs(x)
    d = smin(d_egg(x, y - 1.8, z, (1.7, 1.9, 1.5)), d_egg(x, y - 4.2, z - 0.1, (1.65, 1.35, 1.3)), 0.35)
    d = smin(d, d_rod(ax, y, z, (1.0, 5.1, 0), (1.25, 5.95, 0), 0.5, 0.12), 0.2)
    d = smin(d, d_rod(x, y, z, (1.5, 2.8, -0.5), (2.0, 4.9, -0.7), 0.42, 0.52), 0.25)
    d = smin(d, d_rod(x, y, z, (-1.3, 2.6, -0.8), (-0.7, 1.9, -1.5), 0.42, 0.45), 0.25)
    d = smin(d, d_rod(ax, y, z, (0.9, 0.4, -0.8), (0.95, 0.35, -1.6), 0.5, 0.45), 0.25)
    return np.maximum(d, -y)


def neko_paint(p, n):
    x, y, z = p.T
    ax = np.abs(x)
    out = np.tile(rgb(0xFFF8EE), (len(p), 1))
    out[(np.abs(y - 3.12) < 0.24) & (np.hypot(x, z) < 1.75)] = rgb(RED)
    out[(np.hypot(x, y - 2.72) < 0.36) & (z < -1)] = rgb(GOLD)
    out[(np.hypot(ax - 0.62, y - 4.35) < 0.2) & (z < 0)] = rgb(0x1E1A1E)
    out[(np.hypot(x, (y - 4.0) * 1.4) < 0.14) & (z < 0)] = rgb(0xE86A7A)
    out[(np.hypot(x + 0.6, y - 1.5) < 0.62) & (z < -1)] = rgb(GOLD)
    out[(y > 5.25) & (z < -0.1)] = rgb(0xF08A8A)
    return out


for sd in (-1, 1):
    q, t, r = P.spot(sum(hall) / 2, sd * (Wd + 3.1), 0.06)
    P.sculpt(q, (-2.6, -0.2, -2.4), (2.8, 6.4, 2.0), neko, neko_paint, turned(-r * sd - t * 0.8), 0.14, 0.4, adaptivity=0.01)

# ---- the pagoda on its rock --------------------------------------------------------------------------
P.keep(3, 0.8)
at = np.array([-46.0, 0, -66.0])
at[1] = P.y(at[0], at[2]) - 0.4
P.lathe(at, [(15, -4), (14, 1.0), (13.2, 1.2), (0, 1.25)], 0xA8A29C, 4, 0.9, yaw=math.pi / 4)
y, w = 1.2, 8.6
for k in range(5):
    h = 6.2 - k * 0.35
    P.lathe(at + UP * y, [(w * 1.414 * 0.82, 0), (w * 1.414 * 0.82, h)], WHITE, 4, 0.8, yaw=math.pi / 4)
    for a in range(4):
        d, e = np.array([math.cos(a * math.pi / 2), 0, math.sin(a * math.pi / 2)]), np.array([-math.sin(a * math.pi / 2), 0, math.cos(a * math.pi / 2)])
        for u in (-0.8, -0.3, 0.3, 0.8):
            P.beam(at + UP * y + (d * 0.83 + e * u) * w, at + UP * (y + h) + (d * 0.83 + e * u) * w, 0.32, RED, 0.4)
        P.beam(at + UP * (y + h - 0.6) + (d * 0.84 - e * 0.84) * w, at + UP * (y + h - 0.6) + (d * 0.84 + e * 0.84) * w, 0.35, RED, 0.4)
        P.m.box(at + UP * (y + h * 0.45) + d * w * 0.83, (w * 0.22, h * 0.36, 0.16), 0xFFD890, e, d, 0.16, GLOW)
        for sd in (-1, 1):
            q = at + UP * (y + h + 1.2) + (d + e) * w * 1.32
        P.lathe(q - UP * 1.2, [(0.1, -0.5), (0.4, -0.3), (0.3, 0.3), (0.05, 0.4)], GOLD, 8, 0.3)
    q = w * 1.414
    P.lathe(at + UP * (y + h), [(q * 0.8, -0.2), (q * 1.42, 0.7), (q * 1.44, 1.1), (q * 1.1, 1.45), (q * 0.84, 2.4), (q * 0.66, 3.6)], [INK, RED, TILE, TILE, TILE], 4, 0.6, yaw=math.pi / 4)
    y, w = y + h + 2.6, w * 0.86
P.lathe(at + UP * (y + 0.6), [(5.5, 0), (3, 2.0), (0.6, 4.4), (0.5, 6), (1.1, 6.4), (0.4, 7), (1.0, 8), (0.4, 8.6), (0.8, 9.6), (0.3, 10), (0.05, 15)], [TILE, TILE] + [GOLD] * 8, 12, 0.35)
c.taken.append((at[[0, 2]], np.array([1.0, 0]), np.array([0, 1.0]), 14, 14))

# ---- the garden of raked sand ----------------------------------------------------------------------------
for s_, d_, r_ in ((S['sand'][0] + 30, 4.6, 2.3), (S['sand'][0] + 62, -4.8, 2.6)):
    P.island(s_, d_, r_ + 0.3)
    q = P.spot(s_, d_)[0]
    P.lathe(q, [(r_ + 0.4, -0.2), (r_ + 0.3, 0.25), (r_ - 0.2, 0.42), (0.02, 0.6)], 0x6E9A48, 18, 0.95)
    c.prop('rock1', q + UP * 0.2, R.uniform(0, 6), 2.6 / max(P.size['rock1'][4], P.size['rock1'][5]) * 0.8)
    for k in range(1, 6):
        P.ribbon(s_ + (r_ + k * 0.8) * np.cos(np.linspace(0, 6.3, 30)), d_ + (r_ + k * 0.8) * np.sin(np.linspace(0, 6.3, 30)), d_ + (r_ + k * 0.8 + 0.22) * np.sin(np.linspace(0, 6.3, 30)), 0xD88AA0, 0.5)

# ---- planting -----------------------------------------------------------------------------------------------
P.row(['cherry0', 'cherry1'], (S['avenue'][0] - 60, S['avenue'][1] + 4), 0, 1.6, (2.5, 5), (1.3, 1.6), 'in', 5)
P.row(['teahouse'], on('avenue', 0, -30), 0, 14, (10, 24), (1.2, 1.4), 'in', 6)
for sp, gap in ((on('avenue', -40, 0), 12), (on('terrace', 10, 0), 22), (on('sand', 0, 0), 16)):
    for s_ in np.arange(*sp, gap):
        for sd in (-1, 1):
            q, t, r = P.edge(s_, sd, 1.1)
            y = P.y(q[0], q[2])
            if abs(y - q[1]) < 1.4 and c.fits((q[0], y, q[2]), t, (0.5, 0.5)):
                c.prop('toro', (q[0], y - 0.1, q[2]), turned(-r * sd), 1.15)
for off in (0.6, 3.2, 6.0, 9.0, 12.5, 16.5):
    P.row(['bamboo'], on('bamboo', 4, -6), 0, off, (0.2, 1.8), (0.95, 1.5), 'in', 9, mark=False)
P.row(['cherry0', 'cherry1'], on('terrace', 0, 0), 0, 2.0, (9, 24), (1.0, 1.4), 'in', 5)
P.row(['cherry0', 'cherry1'], on('sand', -10, 10), 0, 2.0, (5, 12), (1.2, 1.6), 'in', 5)
box = (-255, -460, 325, 185)
P.scatter(['footbridge'], 3, (-200, -80, 260, 100), lambda x, y, z: y < -1.5, (1.6, 1.6), 6)
P.scatter(['koi'], 40, (-250, -120, 320, 120), lambda x, y, z: y < -1.8, (1.2, 2.2), 1.2) if 'koi' in P.size else 0
P.scatter(['cherry0', 'cherry1'], 330, box, lambda x, y, z: y > 2, (1.0, 1.9), 2.6, 2)
P.scatter(['bamboo'], 130, box, lambda x, y, z: y > 2 and x > 60, (0.9, 1.5), 1.4)
P.scatter(['tree', 'bush'], 160, box, lambda x, y, z: y > 1.5, (0.8, 1.6), 1.8)
P.scatter(['rock0', 'rock1', 'rock2'], 170, box, None, (0.6, 2.8), 1.8, 1.6)
P.verge(['bush', 'rock0', 'bush'], 6, size=(0.6, 1.1), least=0.6)
P.scatter(['cherry0', 'cherry1', 'tree'], 330, (-640, -820, 720, 520), lambda x, y, z: (x < -265 or x > 335 or z < -470 or z > 195) and y > 1.5, (1.7, 3.2), 5)
P.scatter(['pagoda', 'teahouse'], 7, (-420, -560, 480, 420), lambda x, y, z: (x < -265 or x > 335 or z < -470 or z > 195) and y > 2, (1.8, 2.6), 14)

# ---- what there is to do -------------------------------------------------------------------------------------
P.boxes(S['avenue'][0] + 86, -5.4, -1.8, 1.8, 5.4)
P.boxes(S['bamboo'][0] + 60, -4, 0, 4)
P.boxes(S['terrace'][0] + 60, -5, -1.7, 1.7, 5)
P.boxes(S['terrace'][0] + 268, -5, 0, 5)
P.boxes(S['temple'][0] + 18, -5.4, -1.8, 1.8, 5.4)
P.boxes(S['sand'][0] + 46, -6, 0, 6)
P.pads((S['avenue'][0] + 52, 4.6), (S['bridge'][0] + 14, 0), (S['bamboo'][0] + 110, -3.8), (S['terrace'][0] + 24, 4.6), (S['terrace'][0] + 214, -4.6), (S['terrace'][0] + 400, 4.6),
       (S['gates'][0] + 96, 0), (S['temple'][0] + 60, 0), (S['sand'][0] + 96, 4))
P.kick(S['avenue'][0] + 144, -4.4), P.kick(S['terrace'][0] + 100, 4.4), P.kick(S['terrace'][0] + 330, -4.4)
for s_, a, v in ((S['bamboo'][0] + 160, 4.4, 0.9), (S['terrace'][0] + 126, 5.4, 1.0), (S['terrace'][0] + 440, 5.4, 1.1), (S['gates'][0] + 50, 4.6, 0.9)):
    c.mark('mover', s_, a, v)
P.save(0)
