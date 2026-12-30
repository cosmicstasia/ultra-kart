"""Frostfall Peak: out of a village in the snow, up through the pines and the avalanche galleries, round
the top of the mountain and off it, down a bobsleigh run, across a frozen lake and home by the viaduct.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from place import *

np.seterr(over='ignore')
Z = 0.80
P = Place('frostfall', [
    #  x     z     y    half  left   right
    (-160,   0,  14.0, 9.4,  11.,  11., 'village'),
    (-80,    0,  14.0, 9.4,  11.,  11.),
    (0,      0,  14.0, 9.4,  11.,  11.),
    (70,     2,  14.6, 9.2,  10.8, 10.8, 'woods'),
    (130,   22,  17.4, 9.2,  10.8, 10.8),
    (164,   68,  22.0, 9.2,  10.8, 10.8),
    (156,   122, 27.0, 9.0,  10.4, 10.4),
    (122,   162, 32.0, 8.8,  9.8,  9.8, 'gallery'),
    (68,    180, 37.0, 8.8,  9.8,  9.8),
    (10,    184, 42.0, 8.8,  9.8,  9.8),
    (-46,   172, 47.0, 8.8,  9.8,  9.8),
    (-86,   136, 52.0, 9.0,  10.2, 10.2, 'crown'),
    (-88,   88,  56.0, 9.0,  10.2, 10.2),
    (-46,   60,  59.0, 9.0,  10.2, 10.2),
    (8,     56,  61.0, 9.0,  10.2, 10.2, 'summit'),
    (62,    56,  58.0, 9.0,  10.2, 10.2),
    (130,   54,  45.0, 9.0,  10.2, 10.2),
    (196,   56,  34.5, 9.2,  10.8, 10.8, 'bob'),
    (246,   72,  31.0, 8.6,  11.,  11.),
    (270,   114, 28.0, 8.6,  11.,  11.),
    (252,   158, 25.0, 8.6,  11.,  11.),
    (258,   204, 21.6, 8.6,  11.,  11.),
    (232,   246, 17.6, 8.6,  11.,  11.),
    (184,   262, 13.0, 9.0,  11.,  11.),
    (126,   266, 9.0,  9.8,  12.,  12., 'lake'),
    (60,    274, 8.0,  9.8,  12.,  12.),
    (-10,   272, 8.0,  9.8,  12.,  12.),
    (-80,   260, 8.4,  9.4,  11.,  11.),
    (-142,  246, 11.0, 8.8,  9.8,  9.8, 'viaduct'),
    (-192,  210, 15.0, 8.8,  9.8,  9.8),
    (-218,  154, 17.6, 8.8,  9.8,  9.8),
    (-222,  92,  17.6, 8.8,  9.8,  9.8),
    (-218,  38,  15.4, 9.0,  10.4, 10.4),
    (-200,  8,   14.2, 9.4,  11.,  11.),
], ['frost'], seed=3, zoom=Z)
L, S, c, R, on = P.L, P.S, P.c, P.R, P.on
SNOW_, WHITE, WOOD, DARK, RED, GOLD, BLUE = 0xEAF2FC, 0xFFFFFF, 0x9A6238, 0x5A3820, 0xD8303C, 0xFFC23A, 0x2B78D0
W = (0, 1, 0)

shed = on('gallery', 6, -10)
P.indoor(shed, 0.75, 10)
launch, land1 = S['summit'][0] + 30, S['bob'][0] - 14
P.flight(launch, land1, ((0.25, 3, 1.2), (0.52, -4, 1.4), (0.78, 2, 0.5)))
run_ = (S['bob'][0] + 14, S['lake'][0] - 12)
P.camber(run_, 3.4, 2.4, 20)
via = (S['viaduct'][0] + 6, S['viaduct'][1] - 66)
P.deck(via)
P.waves(on('woods', 30, -20), 0.6, 36)
MC = np.array([8 * Z, 120 * Z])


def lake(x, z):
    return np.hypot((x - 24 * Z) / 118, (z - 280 * Z) / 40) + 0.22 * (fbm(x, 0, z, 0.03, 2, 3) - 0.5)


def height0(x, z):
    n = fbm(x, 0, z, 0.016, 4, 5)
    ang = np.arctan2(z - MC[1], x - MC[0])
    d = np.hypot(x - MC[0], (z - MC[1]) * 1.08) / (1 + 0.16 * np.sin(ang * 5 + 1) + 0.10 * np.sin(ang * 9))
    y = 10 + 9 * (n - 0.45)
    y = y + 74 * np.exp(-(d / 58) ** 1.7) + 34 * np.maximum(0, 1 - d / 30)
    y = mix(y, 12.8, smooth(56, 34, np.abs(z)) * smooth(-210, -160, x) * smooth(96, 40, x))
    v = np.abs(x + 176 + 0.25 * (z - 110) + 14 * np.sin(z * 0.03))                 # the ravine under the viaduct
    y = mix(y, 1.6, smooth(34, 14, v) * smooth(34, 70, z) * smooth(270, 220, z))
    y = mix(np.maximum(y, 9.5), y, smooth(0.95, 1.25, lake(x, z)) * 0 + (lake(x, z) > 1.35))
    return mix(7.92, y, smooth(1.0, 1.3, lake(x, z)))


ground = P.settle(height0, 34, 3, low=0.2, skip=[on('lake', 14, -14)])


def flat_(x, z):
    y = ground(x, z)
    return mix(7.92, y, smooth(0.98, 1.18, lake(x, z)))


g = P.land((-262, -4, -110), (284, 112, 292), flat_)
for x, z, a, b, t, s_ in ((262, -30, 26, 50, 56, 1), (150, -92, 60, 20, 44, 2), (-120, -96, 70, 18, 38, 3), (-250, 250, 24, 40, 50, 4), (268, 250, 26, 40, 52, 5)):
    P.crag((x, z), (a, b), t, rough=1.2, seed=60 + s_, flare=0.3)
for dx, dz, a, b, t, s_ in ((0, 0, 13, 9, 107, 4), (-15, 5, 11, 8, 91, 5), (13, -5, 9, 8, 86, 6), (3, 13, 12, 7, 79, 7)):     # the peak and its shoulders
    P.crag((MC[0] + dx, MC[1] + dz), (a, b), t, rough=3.0, seed=s_, flare=0.42, foot=50, yaw=0.4 * s_, power=1.5)
P.roads(slope=lambda s: None if S['lake'][0] + 14 < s < S['lake'][1] - 14 else 1.8 if S['gallery'][0] < s < launch + 8 else 0.8, side=1.6, open_=0.5, cliffs=0.7)


def weigh(p, n, shade):
    x, y, z = p.T
    v = fbm(x, y, z, 0.05, 3, 4)
    rock = smooth(0.74, 0.52, n[:, 1] + (v - 0.5) * 0.25)
    cap = smooth(74, 96, y + 26 * (fbm(x, y * 0.3, z, 0.11, 3, 8) - 0.5)) * smooth(0.05, 0.3, n[:, 1] + 0.25 * (v - 0.3))
    rock = rock * (1 - 0.95 * cap)
    ice = (lake(x, z) < 1.12) * (y < 8.3) * (n[:, 1] > 0.9)
    drift = smooth(0.4, 0.7, v)
    return (1 - drift) * (1 - rock) * (1 - ice), drift * (1 - rock) * (1 - ice), rock * (1 - ice), ice * 1.0


P.skin(weigh, 0.16)


def far(x, z):
    away = np.maximum(np.maximum(-262 - x, x - 284), np.maximum(-110 - z, z - 292))
    r_ = 1 - np.abs(2 * fbm(x, 0, z, 0.0052, 4, 40) - 1)
    return height0(x, z) + smooth(0, 330, away) * 210 * np.maximum(r_ - 0.45, 0) * (1 + 0.5 * smooth(200, 700, away))


P.hills(far, (-1100, -980, 1100, 1160), 14, weigh)

# ---- the road ------------------------------------------------------------------------------------------
P.lay((3, on('woods', 40, 0), 14), (1, (S['summit'][0] - 6, launch), 2), (2, (run_[0] - 14, S['lake'][0] + 20), 5), (2, on('lake', 0, -20), 4), (1, via, 2), soft=2)
P.walls()
board = ([(0.5, 0.72, 0.13, WOOD), (1.02, 1.24, 0.13, WOOD), (1.24, 1.4, 0.24, SNOW_)], (4, 1.4, 0.18, DARK))
for sp in ((via[1], L.len + S['gallery'][0]), on('crown', -4, 0)):
    P.fence(sp, 0, *board)
P.fence((S['summit'][0], launch - 1), 0, [(0.5, 0.66, 0.1, RED), (1.05, 1.2, 0.1, RED)], (3, 1.35, 0.12, 0xE8ECF4))
P.fence((land1, run_[0]), 0, *board)
P.fence((S['lake'][0] + 4, via[0]), 0, [(0.1, 0.62, 0.42, SNOW_)], (3, 1.1, 0.12, RED, WHITE))
P.fence(via, 0, [(-0.4, 0.8, 0.5, 0x98A4B8), (0.8, 1.0, 0.62, SNOW_)], (7, 1.3, 0.45, 0x7C889E, SNOW_))
P.curb((RED, WHITE), skip=(shed, on('lake', 0, 0), via, (S['bob'][0], S['lake'][0])))
P.sides((via[1], L.len + S['woods'][0] + 30), 0.6, 0.22, WHITE, 0.8)

# ---- the village -------------------------------------------------------------------------------------------
P.keep(3, 0.8)
GLASS = 0xFFD07A


def chalet(p, f, w, d, h, plain=False):
    """Stone below, timber above, and a deep roof under a load of snow."""
    x = np.cross(UP, f)
    wood = R.choice((0x9A6238, 0x86502C, 0xB07A48, 0x74442A))
    wall = R.choice((0xF4EAD8, 0xE8DCC8, 0xD8C8B4))
    P.m.box(p + UP * h * 0.2, (w, h * 0.2 + 1.2, d), wall, x, f, 0.9)
    P.m.box(p + UP * h * 0.68, (w + 0.15, h * 0.29, d + 0.15), wood, x, f, 0.85)
    for y in np.arange(h * 0.44, h * 0.95, 0.75):
        P.m.box(p + UP * y, (w + 0.22, 0.06, d + 0.22), tint(wood, 0, 0.35), x, f)
    rise = w * 0.72
    top = p + UP * (h * 0.96)
    P.m.face([top + x * -w + f * (d + 0.1), top + x * w + f * (d + 0.1), top + UP * rise + f * (d + 0.1)], wood, 0.85)
    P.m.face([top + x * w - f * (d + 0.1), top - x * w - f * (d + 0.1), top + UP * rise - f * (d + 0.1)], wood, 0.85)
    for sg in (-1, 1):                                                              # the roof, and its snow
        a, b = top + UP * (rise + 0.1), top + x * sg * (w + 1.5) - UP * (1.5 * rise / w - 0.1)
        n = norm(np.cross(b - a, f)) * (1 if np.cross(b - a, f)[1] > 0 else -1)
        for lift, thick, col, o_ in ((0.0, 0.16, tint(wood, 0, 0.45), 1.6), (0.32, 0.36, WHITE, 1.35)):
            m = (a + b) / 2 + n * lift
            P.m.box(m, (np.linalg.norm(b - a) / 2 * (1 if lift == 0 else 0.97), thick, d + o_), col, norm(b - a), np.cross(norm(b - a), n) if np.cross(norm(b - a), n) @ f > 0 else -np.cross(norm(b - a), n), 0.85) if False else P.beam(m - f * (d + o_), m + f * (d + o_), (np.linalg.norm(b - a) / 2 * (1 if lift == 0 else 0.97), thick), col, 0.85, up=n)
    if not plain:
        o = p + f * (d + 0.9) + UP * h * 0.47                                         # a balcony
        P.m.box(o, (w * 0.92, 0.1, 0.9), tint(wood, 0, 0.3), x, f)
        for u in np.linspace(-0.9, 0.9, 9):
            P.m.box(o + x * u * w + f * 0.85 + UP * 0.45, (0.1, 0.42, 0.06), wood, x, f)
        P.m.box(o + f * 0.85 + UP * 0.95, (w * 0.94, 0.09, 0.12), wood, x, f)
        for u in np.linspace(-0.75, 0.75, 6):
            P.m.box(o + f * 1.02 + x * u * w + UP * 0.18, (w * 0.1, 0.22, 0.18), R.choice((RED, 0xFF7AA0, GOLD)), x, f, 0.9)
    for y, n_ in ((h * 0.22, 3), (h * 0.66, 3)):
        for u in (-0.6, 0, 0.6):
            for sg in (1, -1):
                if u == 0 and y < h * 0.4 and sg == 1:
                    P.m.box(p + f * (d + 0.18) + UP * 1.0, (0.75, 1.5, 0.08), R.choice((RED, 0x2E7A4E, BLUE)), x, f)
                    continue
                o = p + x * u * w + f * sg * (d + 0.2) + UP * y
                P.m.box(o, (0.62, 0.72, 0.08), GLASS, x, f, 0.9, GLOW)
                for v in (-1, 1):
                    P.m.box(o + x * v * 0.95, (0.28, 0.78, 0.07), R.choice((RED, 0x2E7A4E)), x, f)
    P.m.box(p + f * (d + 0.16) + UP * (h + rise * 0.25), (0.55, 0.55, 0.08), GLASS, x, f, 0.9, GLOW)
    o = p + x * w * 0.5 - f * d * 0.4 + UP * (h + rise * 0.35)
    P.m.box(o + UP * 1.4, (0.55, 1.9, 0.55), 0x8A8F9E, x, f), P.m.box(o + UP * 3.4, (0.75, 0.2, 0.75), WHITE, x, f)


def street(span, sd, off, every=2.0, size=(4.2, 6.2)):
    s_ = span[0]
    while s_ < span[1]:
        w, d, h = R.uniform(*size), R.uniform(4.2, 5.6), R.uniform(6.4, 9)
        o, t, r = P.edge(s_ + w, sd, off + d + 1.6)
        f = norm(-r * sd * [1, 0, 1])
        if c.fits(o, np.cross(UP, f), (w + 1.5, d + 1.6)):
            o[1] = P.y(o[0], o[2])
            if abs(o[1] - P.y(*(o + f * d)[[0, 2]])) < 3.2 and o[1] < 21:
                chalet(o, f, w, d, h)
        s_ += w * 2 + 3 + every


for sd in (-1, 1):
    street((L.len + 12, L.len + S['woods'][0] - 16), sd, 3.4)
    street((L.len - 96, L.len - 4), sd, 3.4, 5)
    street((L.len + 20, L.len + S['woods'][0] - 30), sd, 24, 9, (4.4, 6.6))
q, t, r = P.spot(S['village'][0] + 92)                                                  # the church
for sd, dist in ((-1, 34),):
    o = q + r * sd * dist
    f = -r * sd
    if True:
        c.taken.append((o[[0, 2]], np.array([t[0], t[2]]), np.array([-t[2], t[0]]), 10, 16))
        o[1] = P.y(o[0], o[2])
        x = np.cross(UP, f)
        P.m.box(o - f * 4 + UP * 5, (6, 6, 11), 0xF4EEE2, x, f, 0.9)
        for sg in (-1, 1):
            a, b = o + UP * 17.4 - f * 4, o + x * sg * 7.2 + UP * 9.8 - f * 4
            n = norm(np.array(np.cross(b - a, f)))
            n = n if n[1] > 0 else -n
            P.beam((a + b) / 2 - f * 11.8, (a + b) / 2 + f * 11.8, (np.linalg.norm(b - a) / 2, 0.45), WHITE, 0.85, up=n)
            for v in (-10, -5, 0, 4):
                P.m.box(o + x * sg * 6.05 + f * v - f * 1 + UP * 6.4, (0.1, 2.2, 0.8), GLASS, x, f, 0.9, GLOW)
        P.m.face([o + x * -6 + UP * 11 + f * 7.02, o + x * 6 + UP * 11 + f * 7.02, o + UP * 17.2 + f * 7.02], 0xF4EEE2)
        b = o + f * 8.5
        P.m.box(b + UP * 11, (3.2, 12, 3.2), 0xF4EEE2, x, f, 0.9)
        for y in (9, 16.5, 23):
            P.m.box(b + UP * y, (3.45, 0.3, 3.45), 0xB8A890, x, f)
        for k in range(4):
            v = (f, x, -f, -x)[k]
            P.tube([b + v * 3.1 + UP * 19.6, b + v * 3.4 + UP * 19.6], 1.9, 0xFFF4D8, 22, 0.7, GLOW)
            P.beam(b + v * 3.5 + UP * 19.6, b + v * 3.5 + UP * 21.1, 0.12, DARK), P.beam(b + v * 3.5 + UP * 19.6, b + v * 3.5 + UP * 19.6 + np.cross(UP, v) * 1.0, 0.12, DARK)
        P.lathe(b + UP * 23.2, [(4.9, -0.3), (3.6, 1.6), (1.9, 6), (0.12, 15)], [0x3E8A6A, WHITE, WHITE], 4, 0.6, yaw=math.pi / 4 + math.atan2(f[0], f[2]))
        P.tube([b + UP * 38, b + UP * 41], 0.13, GOLD, 6, 0.3), P.beam(b + UP * 40 - x * 0.8, b + UP * 40 + x * 0.8, 0.13, GOLD, 0.3)
        P.m.box(b + f * 3.25 + UP * 2, (1.4, 2.4, 0.1), 0x7A3A20, x, f)


def fir(p, h, lights=True):
    """The tree in the square."""
    P.tube([p - UP, p + UP * h * 0.2], 0.6, DARK, 8)
    for k in range(6):
        u = k / 6
        r_ = h * 0.30 * (1 - u * 0.86)
        P.lathe(p + UP * h * (0.12 + 0.8 * u), [(r_, 0), (r_ * 0.96, h * 0.012), (r_ * 0.35, h * 0.12), (0.03, h * 0.2)], [0x2E6E4A, SNOW_, 0x3A8058], 14, 0.9)
        for j in range(12 - k):
            a = j / (12 - k) * 6.283 + k
            o = p + UP * h * (0.115 + 0.8 * u) + np.array([math.cos(a), 0, math.sin(a)]) * r_
            P.lathe(o, [(0.02, -0.34), (0.34, 0), (0.02, 0.34)], (RED, GOLD, 0x4AB0FF, 0xFF7AC0)[(j + k) % 4], 6, 1.6, GLOW)
    P.lathe(p + UP * h * 1.07, [(0.03, -1), (0.9, 0), (0.03, 1.3)], GOLD, 5, 2.4, GLOW)


o, t, r = P.edge(S['village'][0] + 60, 1, 13)
c.taken.append((o[[0, 2]], np.array([1., 0]), np.array([0, 1.]), 8, 8))
o[1] = P.y(o[0], o[2])
fir(o, 23)
for s_ in np.arange(S['village'][0] + 8, S['woods'][0] - 8, 21):
    a, b = P.edge(s_, -1, 1.6, 8.2)[0], P.edge(s_, 1, 1.6, 8.2)[0]
    for v in (a, b):
        P.tube([v - UP * 8.6, v + UP * 0.4], 0.14, DARK, 6)
    P.string(a, b, 1.5, 13, (RED, GOLD, 0x5AC8FF, 0xFFFFFF)[int(s_) % 4], 0.17)
for s_ in np.arange(S['village'][0] + 16, S['woods'][0], 30):
    P.lamp(P.spot(s_)[0] + UP * 6, 0xFFC880, 500_000, 22)
for s_ in (30, 104, 170, L.len - 40):
    for sd in (-1, 1):
        o, t, r = P.edge(s_ + sd * 9, sd, 1.9)
        if c.fits(o, t, (1.4, 1.4)):
            c.prop('snowman', (o[0], P.y(o[0], o[2]) - 0.1, o[2]), turned(-r * sd), 1.1)

# ---- the avalanche galleries ----------------------------------------------------------------------------------
CON = 0xB4BCCC
P.shell(shed, [(1, 1.3, -0.4), (1, 1.6, 9.4), (0, 0, 9.0), (-1, 2.4, 8.2)], col=[0xA4AEC0, CON, CON], rough=0.85)
ss = np.arange(shed[0], shed[1], 4.0)
for a, b in zip(ss, ss[1:]):                                                                # the roof, and the snow on it
    e = lambda s_, sd, off, y: P.edge(s_, sd, off)[0] * [1, 0, 1] + UP * (P.spot(s_)[0][1] + y)
    lo, hi = (e(a, -1, 3.2, 8.6), e(b, -1, 3.2, 8.6)), (e(a, 1, 5.0, 11.2), e(b, 1, 5.0, 11.2))
    P.m.face([lo[1], lo[0], hi[0], hi[1]], WHITE, 0.9)
    P.m.face([lo[1], lo[0], hi[0], hi[1]][::-1], CON, 0.9)
    P.beam(lo[0] - UP * 0.4, lo[1] - UP * 0.4, (0.5, 0.75), CON), P.beam(lo[0] + UP * 0.45, lo[1] + UP * 0.45, (0.8, 0.35), WHITE, 0.9)
    for k in range(3):                                                                       # icicles
        p = mix(lo[0], lo[1], R.random()) - UP * 1.1
        P.lathe(p - UP * R.uniform(0.7, 2.2), [(0.01, 0), (0.17, 1.4)], 0xC8ECFF, 5, 0.1)
for k, s_ in enumerate(np.arange(shed[0] + 1, shed[1], 7.5)):
    q, t, r = P.spot(s_)
    o = P.edge(s_, -1, 2.0)[0]
    P.beam(o - UP * 3, o + UP * 8.2, (0.6, 0.8), CON, up=t)
    P.beam(o + UP * 4.6, o + r * 3.4 + UP * 8.4, 0.35, CON)
    P.m.box(q + UP * 8.5, (11.4, 0.42, 0.4), 0x98A2B6, r, t)
    if k % 2:
        P.m.box(P.edge(s_, 1, 0.9)[0] + UP * 5.6, (0.16, 0.24, 1.0), 0xFFD890, r, t, 1.7, GLOW)
        P.lamp(q + r * 6 + UP * 5.6, 0xFFC880, 700_000, 20)
for s_, sg in ((shed[0], -1), (shed[1], 1)):                                                      # its portals
    q, t, r = P.spot(s_)
    wl_, wr_ = L.wl[P.i(s_)], L.wr[P.i(s_)]
    P.m.box(q + UP * 10.4 + t * sg * 0.6, (15, 1.6, 0.9), CON, r, t), P.m.box(q + UP * 12.3 + t * sg * 0.6, (15.4, 0.5, 1.4), WHITE, r, t)
    P.m.box(q + r * (wr_ + 3.0) + UP * 4 + t * sg * 0.6, (1.9, 7, 0.9), CON, r, t), P.m.box(q - r * (wl_ + 2.4) + UP * 3 + t * sg * 0.6, (1.3, 6, 0.9), CON, r, t)
    for j in range(-4, 5):
        P.m.box(q + UP * 10.2 + t * sg * 1.55 + r * j * 2.6, (0.9, 0.7, 0.06), (GOLD, 0x1E2230)[j % 2], r, t, 0.6)

# ---- the top ---------------------------------------------------------------------------------------------------------
q, t, r = P.spot(S['summit'][0] - 14)                                                            # the cable car's upper station: the road goes through it
bw, bh, bl = 13.0, 11.5, 13.0
x, z = r, -t
for sg in (-1, 1):
    P.m.box(q + r * sg * (bw + 0.6) + UP * 3.4, (0.8, 5.6, bl), 0x8A93A6, r, t)
    P.m.box(q + r * sg * (bw + 0.6) + UP * 9.0, (0.25, 1.6, bl - 0.6), 0x7AC8F0, r, t, 0.12)
    for v in np.linspace(-1, 1, 6):
        P.beam(q + r * sg * (bw + 0.6) + t * v * bl - UP * 1, q + r * sg * (bw + 0.6) + t * v * bl + UP * bh, 0.4, RED)
        P.beam(q + r * sg * (bw + 0.6) + t * v * bl + UP * bh, q + t * v * bl + UP * (bh + 6), (0.35, 0.5), RED, up=t)
    a, b = q + UP * (bh + 6.6), q + r * sg * (bw + 3) + UP * (bh - 0.6)
    n = norm(r * sg * 6.6 + UP * 15)
    P.beam((a + b) / 2 - t * (bl + 2), (a + b) / 2 + t * (bl + 2), (np.linalg.norm(b - a) / 2, 0.3), 0x3A4152, 0.6, up=n)
    P.beam((a + b) / 2 - t * (bl + 1.6) + n * 0.6, (a + b) / 2 + t * (bl + 1.6) + n * 0.6, (np.linalg.norm(b - a) / 2 * 0.98, 0.42), WHITE, 0.9, up=n)
for v in (-5.5, 5.5):                                                                             # the bull wheels
    o = q + t * v + UP * (bh + 0.4)
    ring = [o + (r * math.cos(a) + t * math.sin(a)) * 4.2 for a in np.linspace(0, 2 * math.pi, 29)]
    P.tube(ring, 0.42, GOLD, 8, 0.4)
    for a in np.arange(6) * math.pi / 3:
        P.beam(o, o + (r * math.cos(a) + t * math.sin(a)) * 4.2, 0.22, GOLD)
    P.tube([o - UP * 0.8, o + UP * 4], 0.7, 0x4A5266, 12)
P.lamp(q + UP * 9, 0xFFD8A0, 2_200_000, 30)
P.m.box(q + UP * (bh + 0.6) - t * (bl + 0.4), (7, 1.3, 0.25), BLUE, r, -t, 0.5)
for sg in (-1, 1):                                                                               # a snowflake and a peak on the sign
    o = q + UP * (bh + 0.6) - t * (bl + 0.75) + r * sg * 4.4
    for a in np.arange(3) * math.pi / 3:
        P.beam(o + (r * math.cos(a) + UP * math.sin(a)) * 0.95, o - (r * math.cos(a) + UP * math.sin(a)) * 0.95, 0.12, WHITE, 1.4, GLOW)
P.beam(q + UP * (bh + 0.1) - t * (bl + 0.75) - r * 1.8, q + UP * (bh + 1.4) - t * (bl + 0.75), 0.13, WHITE, 1.4, GLOW), P.beam(q + UP * (bh + 0.1) - t * (bl + 0.75) + r * 1.8, q + UP * (bh + 1.4) - t * (bl + 0.75), 0.13, WHITE, 1.4, GLOW)
v0 = P.edge(L.len + 40, -1, 34)[0]                                                                 # the line down to the village
v0[1] = P.y(v0[0], v0[2]) + 9
for sg in (-1, 1):
    a = q - r * 17 + t * sg * 4.2 + UP * (bh + 0.4)
    b = v0 + t * sg * 4.2
    P.tube([mix(a, b, u) - UP * 13 * 4 * u * (1 - u) for u in np.linspace(0, 1, 20)], 0.09, 0x2A2F3A, 5)
    for u in (0.14, 0.36, 0.58, 0.8):
        u = u + (0.1 if sg > 0 else 0)
        o = mix(a, b, u) - UP * (13 * 4 * u * (1 - u) + 4.4)
        c.prop(('gondola0', 'gondola1')[sg > 0], o, turned(norm((b - a) * [1, 0, 1])), 1.25, move=1, args=(0.7, 0, 0, 0))
f = norm((q - v0) * [1, 0, 1])
if c.fits(v0, f, (7, 7)):
    chalet(np.array([v0[0], v0[1] - 9.2, v0[2]]), f, 6.5, 6, 10, True)
o = np.array([MC[0] + 26, 0, MC[1] - 16])                                                         # an observatory under the last crag
o, t, r = P.edge(S['crown'][0] + 62, 1, 13)
o[1] = P.y(o[0], o[2]) - 2
P.lathe(o, [(7.6, 0), (7.6, 9), (8.1, 9.2), (8.1, 10)], [0xE8ECF4, RED, WHITE], 26, 0.7)
P.lathe(o + UP * 10, [(7.6 * math.cos(a), 7.6 * math.sin(a)) for a in np.linspace(0, math.pi / 2 - 0.05, 9)], [0xC8D0DE, 0xE8EEF6], 26, 0.35)
f = norm(-r * 1.0 + t * 0.5)
P.tube([o + UP * 13 + f * 2, o + UP * 18.5 + f * 9], 1.5, 0x3A4458, 16, 0.4), P.tube([o + UP * 18 + f * 8.6, o + UP * 19 + f * 9.8], 1.8, GOLD, 16, 0.3)
for a in np.arange(9) * 2 * math.pi / 9:
    d = np.array([math.cos(a), 0, math.sin(a)])
    P.m.box(o + d * 7.62 + UP * 6.4, (0.7, 1.0, 0.08), GLASS, np.array([-d[2], 0, d[0]]), d, 0.9, GLOW)
for s_ in np.arange(S['crown'][0] + 6, launch, 15):                                                  # flags round the top
    for sd in (-1, 1):
        o, t, r = P.edge(s_, sd, 1.1)
        if abs(s_ - (S['summit'][0] - 14)) < 20 or not c.fits(o, t, (0.6, 0.6)):
            continue
        P.tube([o - UP, o + UP * 6.4], 0.11, 0xE8ECF4, 6)
        col = (RED, BLUE, GOLD)[int(s_) % 3]
        f_ = [o + UP * 6.3, o + UP * 4.5, o + UP * 4.8 + t * 2.8 + r * 0.4, o + UP * 6.1 + t * 2.8 - r * 0.2]
        P.m.face(f_, col), P.m.face(f_[::-1], col)

# ---- the bob run --------------------------------------------------------------------------------------------------------
ICE_, ICE2 = 0xBCE4FA, 0xE4F6FF
idx = P.run(run_)
for sd in (-1, 1):
    wl = (L.wr if sd > 0 else L.wl)
    curve = np.array([-sd * L.curv[i] if hasattr(L, 'curv') else 0 for i in idx])
    rows = []
    for a, i in enumerate(idx):
        u = min(1, a * L.ds / 14, (len(idx) - 1 - a) * L.ds / 14)
        q = P.spot(L.s[i], sd * wl[i])[0]
        # The outside of each bend curls right over
        j0, j1 = idx[max(a - 6, 0)], idx[min(a + 6, len(idx) - 1)]
        turn_ = np.cross(L.tan[j0], L.tan[j1])[1] * sd
        over = np.clip(turn_ * 3.0, 0, 1) * u
        rr = L.right[i] * sd
        h = 1.6 + 3.6 * over
        prof = [(0, -0.6), (0, 0.1), (0.35, 0.4 * h), (0.3 - 0.5 * over, 0.8 * h), (0.0 - 1.9 * over, h), (0.5 - 1.6 * over, h + 0.35), (1.0, 0.8 * h), (1.1, -0.8)]
        rows.append([q + rr * dx + UP * dy for dx, dy in prof])
    for a in range(len(rows) - 1):
        for k in range(len(prof) - 1):
            f_ = [rows[a][k], rows[a + 1][k], rows[a + 1][k + 1], rows[a][k + 1]]
            col = (ICE2, ICE_, ICE2, ICE_, WHITE, WHITE, WHITE)[k] if (a // 5) % 6 else (RED, RED, RED, RED, WHITE, WHITE, WHITE)[k]
            P.m.face(f_, col, 0.12 if k < 4 else 0.85), P.m.face(f_[::-1], col, 0.12 if k < 4 else 0.85)
for k, s_ in enumerate((run_[0] + 4, run_[0] + 92, run_[0] + 176, run_[1] - 6)):                         # timing gantries
    q, t, r = P.spot(s_)
    a, b = P.edge(s_, -1, 1.9)[0], P.edge(s_, 1, 1.9)[0]
    for v in (a, b):
        P.beam(v - UP * 3, v + UP * 10, 0.42, WOOD, up=t)
    P.beam(a + UP * 9.6, b + UP * 9.6, (0.4, 1.2), (RED, BLUE)[k % 2], up=t), P.beam(a + UP * 11, b + UP * 11, (0.7, 0.25), WHITE, up=t)
    for j in range(-6, 7):
        P.m.box(q + UP * 9.6 - t * 0.62 + r * j * 1.5, (0.42, 0.5, 0.05), (GOLD, WHITE)[j % 2], r, -t, 1.3, GLOW)
for s_ in np.arange(run_[0] + 20, run_[1] - 10, 46):                                                          # stands with a crowd
    sd = -1 if P.L.curv[P.i(s_)] > 0 else 1 if hasattr(L, 'curv') else 1
    o, t, r = P.edge(s_, sd, 6.2)
    if not c.fits(o, t, (8, 4)):
        continue
    f = -r * sd
    y = o[1] + 1.2
    for k in range(4):
        b = o - f * k * 1.5
        P.m.box(np.array([b[0], y + k * 1.1 - 1.6, b[2]]), (7.5, 1.7, 0.75), DARK if k % 2 else WOOD, t, f)
        for u in np.arange(-6.8, 7, 1.25):
            if R.random() < 0.85:
                p = np.array([b[0], y + k * 1.1 + 0.1, b[2]]) + t * (u + R.uniform(-0.2, 0.2))
                P.lathe(p, [(0.42, 0), (0.46, 0.6), (0.2, 1.05)], R.choice((RED, BLUE, GOLD, 0x3AA060, 0xFF7AC0, 0xFF8A3A)), 7, 0.9)
                P.lathe(p + UP * 1.0, [(0.05, 0), (0.29, 0.25), (0.28, 0.45), (0.05, 0.66)], [0xF0C8A0, 0xF0C8A0, R.choice((RED, WHITE, BLUE))], 7, 0.9)

# ---- the lake -------------------------------------------------------------------------------------------------------------------
for k in range(46):                                                                                        # cracks in the ice
    a, d_ = R.uniform(0, 6.28), R.uniform(0.1, 0.92)
    p = np.array([24 * Z + math.cos(a) * d_ * 112, 8.02, 280 * Z + math.sin(a) * d_ * 37])
    dr = R.uniform(0, 6.28)
    for j in range(R.randrange(3, 7)):
        dr += R.uniform(-0.7, 0.7)
        e = p + np.array([math.cos(dr), 0, math.sin(dr)]) * R.uniform(2, 5)
        if np.abs(lake(np.array([e[0]]), np.array([e[2]]))[0]) < 0.95:
            P.m.box((p + e) / 2, (np.linalg.norm(e - p) / 2, 0.012, 0.06), 0xF4FCFF, norm(e - p), np.cross(norm(e - p), UP), 0.5)
        p = e
for k in range(9):                                                                                          # fishing huts
    a, d_ = R.uniform(0, 6.28), R.uniform(0.3, 0.85)
    o = np.array([24 * Z + math.cos(a) * d_ * 108, 7.95, 280 * Z + math.sin(a) * d_ * 36])
    i, lat, al = L.nearest(o[[0]], o[[2]], P.all)
    if abs(lat[0]) < 17 or not c.fits(o, (1, 0, 0), (2.8, 2.8)):
        continue
    ya = R.uniform(0, 6.28)
    x, f = np.array([math.cos(ya), 0, -math.sin(ya)]), np.array([math.sin(ya), 0, math.cos(ya)])
    col = R.choice((RED, BLUE, 0x3AA060, GOLD))
    P.m.box(o + UP * 1.5, (1.4, 1.5, 1.7), col, x, f)
    for sg in (-1, 1):
        P.beam(o + x * sg * 0.85 + UP * 3.6 - f * 2, o + x * sg * 0.85 + UP * 3.6 + f * 2, (1.05, 0.2), WHITE, up=norm(UP + x * sg * 0.7))
    P.m.box(o + f * 1.75 + UP * 1.1, (0.5, 1.0, 0.05), DARK, x, f), P.m.box(o + x * 1.42 + UP * 1.7, (0.05, 0.4, 0.5), GLASS, x, f, 1.2, GLOW)
    P.tube([o + UP * 3 - f, o + UP * 4.6 - f], 0.14, 0x3A3F4A, 6)
for s_ in np.arange(S['lake'][0] + 30, S['lake'][1] - 10, 26):
    P.lamp(P.edge(s_, 1, 6)[0] + UP * 4, 0xFFC880, 300_000, 16)

# ---- the viaduct --------------------------------------------------------------------------------------------------------------------
P.arches(via, 16, 1.7, 6.2, 2.0, W, low=-2, trim=SNOW_)
ti = np.arange(via[0] - 20, via[1] + 40, 3.0)                                                               # the little railway below it
for s_ in np.arange(via[0] + 16, via[1], 32):
    for sd in (-1, 1):
        o, t, r = P.edge(s_, sd, 0.3)
        P.tube([o, o + UP * 4.6], 0.12, DARK, 6), P.lathe(o + UP * 4.5, [(0.3, 0), (0.45, 0.7), (0.05, 1.0)], 0xFFD890, 6, 1.4, GLOW)
        P.lathe(o + UP * 5.4, [(0.6, 0), (0.05, 0.5)], WHITE, 6)

# ---- woods ----------------------------------------------------------------------------------------------------------------------------
n_ = 0
for _ in range(5200):
    x_, z_ = R.uniform(-256, 278), R.uniform(-104, 286)
    y = P.y(x_, z_)
    if y < 9.2 or y > 66 or lake(np.array([x_]), np.array([z_]))[0] < 1.3:
        continue
    if max(abs(P.y(x_ + 2, z_) - y), abs(P.y(x_, z_ + 2) - y)) > 2.6 or fbm(np.array([x_]), 0, np.array([z_]), 0.025, 2, 8)[0] < 0.42:
        continue
    i, lat, al = L.nearest(np.array([x_]), np.array([z_]), P.all[(L.flags & GAP) == 0])
    if abs(al[0]) < 3 and abs(lat[0]) - (L.wr if lat[0] > 0 else L.wl)[i[0]] < 2.4:
        continue
    if not c.fits((x_, y, z_), (1, 0, 0), (1.5, 1.5)):
        continue
    d = np.hypot(L.pos[P.all, 0] - x_, L.pos[P.all, 2] - z_).min()
    if d < 26 and n_ % 3 == 0:
        c.prop(R.choice(('pine0', 'pine1', 'pine2')), (x_, y - 0.2, z_), R.uniform(0, 6), R.uniform(0.9, 1.5))
    else:
        P.pine(x_, z_, R.uniform(8, 15), 0x3A6E5E, 0xE8F2FC, None, d > 34)
    n_ += 1
    if n_ > 760:
        break
P.scatter(['crystal0', 'crystal1'], 40, (-250, -100, 270, 280), lambda x, y, z: y > 9, (0.9, 2.2))
P.scatter(['snowman'], 7, (-100, 30, 220, 250), lambda x, y, z: 9 < y < 30, (1.0, 1.4))

# ---- what there is to do -----------------------------------------------------------------------------------------------------------------
P.boxes(S['village'][0] + 116, -5.6, -1.9, 1.9, 5.6)
P.boxes(S['woods'][0] + 86, -5, 0, 5)
P.boxes(S['gallery'][0] + 70, -4.8, 0, 4.8)
P.boxes(S['crown'][0] + 64, -4.8, 0, 4.8)
P.boxes(run_[0] + 122, -4.6, 0, 4.6)
P.boxes(S['lake'][0] + 82, -5.6, -1.9, 1.9, 5.6)
P.boxes(S['viaduct'][0] + 104, -4.6, 0, 4.6)
P.pads((S['village'][0] + 80, 0), (S['woods'][0] + 40, 0), (shed[0] + 16, 4.4), (shed[0] + 116, -4.4), (S['crown'][0] + 30, 0), (run_[0] + 20, 0), (run_[0] + 160, 0), (S['lake'][0] + 130, -5), (via[0] + 60, 4.4), (via[1] + 14, 0))
P.kick(S['village'][0] + 148, 4.8), P.kick(S['lake'][0] + 60, -5)
c.mark('ice', S['lake'][0] + 20, 0, S['lake'][1] - 40)
for s_, a, v in ((S['woods'][0] + 54, 6, 0.9), (S['gallery'][0] + 104, 5, 1.0), (S['lake'][0] + 112, 7, 1.0)):
    c.mark('mover', s_, a, v)
P.save()
