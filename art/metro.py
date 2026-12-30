"""Midnight Metro: a wet street of signs, down the subway steps and through the station, out along the
bore, up the coil of a parking garage, over the rooftops, down the coils of a neon dragon and home
beneath the elevated line.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from place import *

np.seterr(over='ignore')
Z = 0.84
G0 = 22.0
coil = [(-106 + 30 * math.cos(a), 84 + 30 * math.sin(a), 22.6 + 13.6 * k / 8, 8.6, 9.6, 9.6) for k, a in enumerate(math.pi + np.arange(9) * math.pi / 4)]
coil[0] = coil[0] + ('garage',)
P = Place('metro', [
    #  x     z     y    half  left   right
    (-150,   0,  22.0, 9.6,  11.,  11., 'street'),
    (-80,    0,  22.0, 9.6,  11.,  11.),
    (0,      0,  22.0, 9.6,  11.,  11.),
    (62,     4,  22.0, 9.4,  10.8, 10.8),
    (114,   26,  21.0, 9.0,  10.2, 10.2),
    (142,   72,  16.5, 8.8,  9.8,  9.8, 'steps'),
    (144,  126,  10.0, 8.8,  9.8,  9.8),
    (124,  178,   5.4, 9.2,  10.4, 10.4, 'station'),
    (80,   210,   4.0, 9.4,  10.6, 10.6),
    (20,   216,   4.0, 9.4,  10.6, 10.6),
    (-40,  212,   4.0, 9.2,  10.4, 10.4),
    (-92,  196,   5.0, 8.8,  9.8,  9.8, 'bore'),
    (-128, 162,   9.4, 8.8,  9.8,  9.8),
    (-138, 118,  17.2, 8.6,  9.6,  9.6),
    *coil,
    (-136,  40,  37.4, 8.8,  9.8,  9.8, 'roofs'),
    (-134,  -4,  38.0, 9.0,  10.,  10.),
    (-120, -52,  38.0, 9.0,  10.,  10.),
    (-80,  -84,  38.4, 9.0,  10.,  10.),
    (-24,  -90,  38.8, 9.0,  10.,  10.),
    (30,   -90,  39.0, 9.0,  10.,  10., 'dragon'),
    (90,   -91,  34.0, 9.0,  10.,  10.),
    (146,  -95,  25.4, 9.4,  10.8, 10.8),
    (188,  -112, 22.8, 9.4,  10.8, 10.8, 'line'),
    (202,  -148, 22.0, 9.4,  10.8, 10.8),
    (178,  -182, 22.0, 9.4,  10.8, 10.8),
    (126,  -190, 22.0, 9.6,  11.,  11.),
    (50,   -190, 22.0, 9.6,  11.,  11.),
    (-30,  -190, 22.0, 9.6,  11.,  11.),
    (-106, -188, 22.0, 9.6,  11.,  11.),
    (-166, -178, 22.0, 9.4,  10.8, 10.8, 'home'),
    (-206, -146, 22.0, 9.4,  10.8, 10.8),
    (-222, -96,  22.0, 9.4,  10.8, 10.8),
    (-216, -42,  22.0, 9.4,  10.8, 10.8),
    (-190, -8,   22.0, 9.6,  11.,  11.),
], ['neon', 'metro'], seed=7, zoom=Z)
L, S, c, R, on = P.L, P.S, P.c, P.R, P.on
CYAN, PINK, GOLD, LIME, VIOLET, ORANGE = 0x30D8FF, 0xFF3A9A, 0xFFC23A, 0x7AFF6A, 0x9A5AFF, 0xFF7A30
NEON = (CYAN, PINK, GOLD, LIME, VIOLET, ORANGE)
STEEL, INK, TILE, CON = 0x46506E, 0x161A30, 0xE4ECF2, 0x8088A4

deep_ = [s_ for s_ in np.arange(S['steps'][0], S['garage'][0], 2.0) if P.spot(s_)[0][1] < G0 - 12.6]
under = (deep_[0], deep_[-1])
P.tunnel(under, 12.4, 0.5, 0.0, 14)
platform = (S['station'][0] + 22, S['bore'][0] - 12)
bore = (S['bore'][0] - 8, under[1])
up = (S['garage'][0] - 1, S['garage'][1] - 4)
P.deck(up)
P.deck((up[1], S['dragon'][0] + 12))
hop = S['roofs'][0] + 172
P.jump(hop, 13)
launch, land1 = S['dragon'][0] + 12, S['line'][0] - 46
P.flight(launch, land1, ((0.24, 0, 1.0), (0.5, 0, 0.8), (0.76, 0, 0.6)))

g = P.land((-262, -2, -232), (252, 30, 262), lambda x, z: G0 - 0.12 + 0 * (x + z))
for a in np.arange(platform[0] + 8, platform[1] - 4, 16):                       # the station is wider than its road
    q, t, r = P.spot(a)
    P.add(q - r * 6.5, 26, lambda x, y, z: d_box(x, y - 4.6, z, (18.6, 7.6, 11), 0.6), 0.3, 0.0, 15, math.atan2(-t[0], -t[2]), cut=True)
P.roads(slope=0.6, side=1.3, open_=0.10)


def weigh(p, n, shade):
    flat = smooth(0.7, 0.9, n[:, 1])
    walk = P.lane(p, 5.2, 0.3)
    return flat * (1 - walk), 0 * flat, 1 - flat, flat * walk


P.skin(weigh, 0.1)
P.hills(lambda x, z: G0 - 0.12 + 0 * (x + z), (-900, -860, 900, 900), 60, weigh)

# ---- the road ------------------------------------------------------------------------------------------
P.lay((2, platform, 2), (1, (S['garage'][0] - 6, S['garage'][1]), 2), (2, (S['roofs'][0] + 4, launch), 2), soft=1)
P.walls()
glow = lambda col, y=0.85: (y, y + 0.16, 0.14, col, GLOW, 1.7)
for sp, a, b in (((S['line'][0] - 44, L.len + under[0] - 2), CYAN, PINK),):
    P.fence(sp, 0, [(-0.3, 0.35, 0.4, STEEL), glow(a)], (6, 1.05, 0.16, STEEL))
P.fence((under[0], under[1]), 0, [(-0.3, 0.8, 0.35, INK), glow(GOLD, 0.8)])
P.fence((under[1], up[1]), 0, [(-0.3, 1.0, 0.35, 0xC8CCD8), (0.45, 0.72, 0.38, ORANGE)])
P.fence((up[1], launch - 1), 0, [(-0.4, 0.85, 0.5, 0x5A6080), glow(VIOLET, 0.85)])
P.curb((PINK, CYAN), skip=((under[0] - 60, launch),))
for s0, s1 in ((S['line'][0] - 40, L.len + S['steps'][0] - 30),):
    P.line((s0, s1), -0.35, 0.18, 0xFFD23F, 0.85), P.line((s0, s1), 0.35, 0.18, 0xFFD23F, 0.85)
    for u in (-4.9, 4.9):
        P.line((s0, s1), u, 0.2, 0xDCE4F8, 0.7, 4, 6)
    P.sides((s0, s1), 0.55, 0.2, 0xDCE4F8, 0.7)
P.sides(up, 0.6, 0.3, GOLD, 0.9), P.line(up, 0, 0.25, 0xFFFFFF, 0.8, 3, 4)
for k in range(len(P.all) // 60):                                                 # puddles of light under the signs
    s_ = k * 60 * L.ds
    if L.flags[P.i(s_)] & (GAP | DECK | INDOOR):
        continue
    P.disc(s_ + R.uniform(-9, 9), R.uniform(-5, 5), R.uniform(1.6, 3.2), R.choice(NEON), 0.13)


def quad(o, x, y, w, h, col, k=0.8, code=GLOW):
    P.m.face([o - x * w - y * h, o + x * w - y * h, o + x * w + y * h, o - x * w + y * h], col, k, code)


def tower(p, x, f, w, d, h, base=0.0, lit=0.45, body=None, crown=True, glass=None, every=3.6):
    """A city block of flats or offices. p: middle of its foot."""
    body = body or R.choice((0x2C3254, 0x3A3558, 0x26384E, 0x40364C, 0x343C62))
    P.m.box(p + UP * (h / 2), (w, h / 2, d), body, x, f, 0.7)
    warm = glass or R.choice((0xFFD890, 0xFFE8C0, 0xA8E0FF, 0xFFC070))
    for (o, a, b, out) in ((f * d, x, w, f), (-f * d, -x, w, -f), (x * w, -f, d, x), (-x * w, f, d, -x)):
        n = max(2, int(b / 1.7))
        for lv in range(int((h - base - 2.5) / every)):
            y = base + 2.6 + lv * every
            j = 0
            while j < n:
                m = R.choice((1, 1, 2, 3))
                m = min(m, n - j)
                if R.random() < lit:
                    quad(p + o + out * 0.06 + a * ((j + m / 2) / n * 2 - 1) * b * 0.93 + UP * y, np.cross(UP, out), UP, b * 0.93 * m / n - 0.28, every * 0.27, warm, R.uniform(0.35, 0.95))
                j += m
    P.m.box(p + UP * h, (w + 0.35, 0.4, d + 0.35), tint(body, 0xFFFFFF, 0.2), x, f, 0.7)
    if crown:
        k = R.randrange(5)
        top = p + UP * (h + 0.4)
        if k == 0:                                                                   # a water tank
            o = top + x * w * 0.3
            for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
                P.beam(o + x * u * 1.3 + f * v * 1.3, o + x * u * 1.3 + f * v * 1.3 + UP * 3, 0.14, STEEL)
            P.lathe(o + UP * 3, [(2, 0), (2.1, 3.2), (2.3, 3.2), (0.05, 5)], [0x7A5A48, 0x3A3048, 0x3A3048], 12, 0.8)
        elif k == 1:
            P.tube([top, top + UP * 11], [0.3, 0.08], STEEL, 6), P.lathe(top + UP * 11, [(0.02, -0.3), (0.4, 0), (0.02, 0.4)], PINK, 6, 2.5, GLOW)
        elif k == 2:
            P.m.box(top + UP * 1.6, (w * 0.5, 1.6, d * 0.45), tint(body, 0, 0.2), x, f), P.m.box(top + UP * 3.3, (w * 0.5 + 0.2, 0.12, d * 0.45 + 0.2), R.choice(NEON), x, f, 1.6, GLOW)
        else:
            for _ in range(3):
                P.m.box(top + x * R.uniform(-0.6, 0.6) * w + f * R.uniform(-0.6, 0.6) * d + UP * 0.7, (R.uniform(0.7, 1.4), 0.8, R.uniform(0.7, 1.2)), 0x6A7288, x, f)
        if R.random() < 0.4:
            col = R.choice(NEON)
            for a, b, o in ((x * w, f * d, 0), (f * d, x * w, 0)):
                for sg in (-1, 1):
                    P.beam(p + UP * (h + 0.55) + a * sg * 1.03 - b * 1.03, p + UP * (h + 0.55) + a * sg * 1.03 + b * 1.03, 0.13, col, 1.8, GLOW)


# ---- signs ---------------------------------------------------------------------------------------------------
ring_ = lambda r, n=18, a0=0.0, a1=2 * math.pi, cx=0.0, cy=0.0, ky=1.0: [(cx + r * math.cos(a), cy + ky * r * math.sin(a)) for a in np.linspace(a0, a1, n)]
ART = {
    'cup': [([(-1.2, 0.8), (-0.8, -1.2), (0.8, -1.2), (1.2, 0.8), (-1.2, 0.8)], 0), (ring_(0.55, 10, -1.4, 1.5, 1.05, -0.1), 0), ([(-0.5, 1.2), (-0.2, 1.6), (-0.5, 2.0)], 1), ([(0.3, 1.2), (0.6, 1.6), (0.3, 2.0)], 1)],
    'fish': [([(-1.7, 0.8), (-0.9, 0), (0.2, 0.9), (1.3, 0.5), (1.9, 0), (1.3, -0.5), (0.2, -0.9), (-0.9, 0), (-1.7, -0.8), (-1.7, 0.8)], 0), (ring_(0.16, 8, cx=1.1, cy=0.15), 1), ([(0.3, 0.4), (0.1, 0), (0.3, -0.4)], 1)],
    'bowl': [([(-1.7, 0.2), (1.7, 0.2)], 0), (ring_(1.6, 14, math.pi, 2 * math.pi, 0, 0.2, 0.9), 0), ([(-0.9, 0.5), (-0.5, 0.9), (0, 0.5), (0.5, 0.9), (0.9, 0.5)], 1), ([(0.3, 0.6), (1.6, 2.1)], 2), ([(0.7, 0.6), (2.0, 1.8)], 2)],
    'star': [([(math.sin(k * math.pi / 5) * (1.8 if k % 2 == 0 else 0.75), math.cos(k * math.pi / 5) * (1.8 if k % 2 == 0 else 0.75)) for k in range(11)], 0), (ring_(0.35, 10), 1)],
    'note': [([(-0.6, -1.1), (-0.6, 1.5), (1.2, 1.9), (1.2, -0.7)], 0), (ring_(0.5, 12, cx=-1.05, cy=-1.1), 1), (ring_(0.5, 12, cx=0.75, cy=-0.7), 1)],
    'bolt': [([(0.4, 2.0), (-1.0, -0.2), (0.0, -0.2), (-0.4, -2.0), (1.0, 0.4), (0.0, 0.4), (0.4, 2.0)], 0)],
    'wheel': [(ring_(1.8, 24), 0), (ring_(0.7, 14), 1)] + [([(0.7 * math.cos(a), 0.7 * math.sin(a)), (1.8 * math.cos(a), 1.8 * math.sin(a))], 2) for a in np.arange(5) * 1.2566],
    'moon': [(ring_(1.7, 20, 0.9, 5.4) + ring_(1.25, 14, 5.0, 1.3, 0.55, 0), 0), ([(1.4, 1.2), (1.4, 1.8)], 1), ([(1.1, 1.5), (1.7, 1.5)], 1)],
    'crab': [(ring_(1.1, 16, ky=0.65), 0), ([(-1.0, 0.3), (-1.7, 0.9), (-1.5, 1.6), (-1.1, 1.1)], 1), ([(1.0, 0.3), (1.7, 0.9), (1.5, 1.6), (1.1, 1.1)], 1), ([(-0.9, -0.4), (-1.6, -1.0)], 1), ([(0.9, -0.4), (1.6, -1.0)], 1), ([(-0.4, -0.65), (-0.7, -1.4)], 1), ([(0.4, -0.65), (0.7, -1.4)], 1)],
}


def neon(o, x, out, k, name, cols, back=True):
    if back:
        P.m.box(o - out * 0.22, (2.5 * k, 2.5 * k, 0.16), INK, x, out, 0.5)
    for pts, c_ in ART[name]:
        P.tube([o + x * a * k + UP * b * k for a, b in pts], 0.11 * k ** 0.7, cols[c_ % len(cols)], 5, 2.2, GLOW)


def column_sign(o, out, h, col, x):
    """A tall sign that stands out over the pavement."""
    P.m.box(o, (0.3, h, 1.3), INK, x, out, 0.5)
    for sg in (-1, 1):
        n = max(3, int(h / 1.3))
        for k in range(n):
            y = (k + 0.5) / n * 2 - 1
            w_ = R.uniform(0.35, 0.9)
            q_ = o + x * sg * 0.33 + UP * y * (h - 0.3)
            quad(q_, out * sg * -1.0, UP, w_, h / n * 0.30, col, 1.5)
            quad(q_ + UP * h / n * 0.5, out * sg * -1.0, UP, 0.25, h / n * 0.16, tint(col, 0xFFFFFF, 0.6), 1.5)
        for v in (-1, 1):
            P.beam(o + x * sg * 0.3 + out * 1.3 * v - UP * h, o + x * sg * 0.3 + out * 1.3 * v + UP * h, 0.07, col, 2.2, GLOW)


NAMES = list(ART)


def shopfront(s0, s1, sd, off, deep=(7, 10), high=(16, 34), every=0.6):
    s_ = s0
    k = R.randrange(9)
    while s_ < s1:
        w = R.uniform(5.5, 9)
        d, h = R.uniform(*deep), R.uniform(*high)
        o, t, r = P.edge(s_ + w, sd, off + d)
        f = norm(-r * sd * [1, 0, 1])
        x = np.cross(UP, f)
        if c.fits(o, x, (w + 0.1, d)):
            o = np.array([o[0], G0 - 0.3, o[2]])
            tower(o, x, f, w, d, h, 5.6)
            fr = o + f * d
            col, col2 = R.sample(NEON, 2)
            back = R.choice((0xE8A050, 0x4A9AC8, 0xC85A90, 0x50A880))
            quad(fr + f * 0.08 + UP * 2.4, x, UP, w - 0.8, 1.7, back, 0.42)                                       # the window, and what is in it
            for u in np.arange(-w + 1.5, w - 1.2, 1.1):
                h_ = R.uniform(0.3, 1.0)
                quad(fr + f * 0.12 + x * u + UP * (0.75 + h_), x, UP, R.uniform(0.2, 0.42), h_, R.choice((INK, tint(back, 0, 0.6), tint(back, 0xFFFFFF, 0.6))), 0.35)
            for u in np.arange(-w + 1.8, w - 1, 2.2):
                P.m.box(fr + f * 0.1 + x * u + UP * 2.4, (0.08, 1.8, 0.1), INK, x, f)
            a = [fr + f * v + x * u * (w - 0.3) + UP * y for u, v, y in ((-1, 0.1, 5.2), (1, 0.1, 5.2), (1, 2.6, 4.4), (-1, 2.6, 4.4))]
            P.m.face(a, col, 0.7), P.m.face(a[::-1], col, 0.5)
            P.beam(a[2], a[3], 0.12, col2, 2.0, GLOW)
            if k % 2:
                neon(fr + f * 0.45 + UP * 8.6 + x * R.uniform(-0.3, 0.3) * w, x, f, R.uniform(1.0, 1.35), NAMES[k % 9], (col, col2, 0xFFFFFF))
            else:
                P.m.box(fr + f * 0.2 + UP * 6.6, (w - 0.8, 0.8, 0.16), INK, x, f)
                n_ = int(w / 0.8)
                for j in range(n_):
                    if R.random() < 0.8:
                        quad(fr + f * 0.4 + UP * 6.6 + x * ((j + 0.5) / n_ * 2 - 1) * (w - 1.2), x, UP, 0.3, R.uniform(0.2, 0.5), col, 1.5)
            if k % 3 != 1:
                column_sign(fr + f * 1.7 + x * R.choice((-1, 1)) * (w - 0.6) + UP * R.uniform(10, 13), f, R.uniform(3, 5.5), col2, x)
            k += 1
        s_ += w * 2 + every


P.keep(3, 0.8)
STREET = (S['line'][0] - 34, L.len + S['steps'][0] - 20)
for sd in (-1, 1):
    shopfront(L.len + 4, L.len + S['steps'][0] - 26, sd, 5.0)
    shopfront(S['home'][0] + 6, L.len - 30, sd, 5.0)
    shopfront(S['line'][0] + 6, S['home'][0], sd, 8.5, (7, 10), (14, 30))

# The square at the end of the street: a tower with a great wheel of light
q, t, r = P.spot(S['steps'][0] - 14)
o = q - r * 40 + t * 14
o[1] = G0 - 0.3
if c.fits(o, r, (17, 17)):
    tower(o, r, -t, 16, 16, 62, 4, 0.5, 0x2A2E58, False, 0xA8E0FF)
    for k, h in enumerate((62, 70, 77)):
        P.m.box(o + UP * (h + 3), (13 - k * 3.4, 3.8, 13 - k * 3.4), 0x343A6A, r, -t, 0.5)
        for a in range(4):
            u, v = ((1, 1), (-1, 1), (-1, -1), (1, -1))[a], ((-1, 1), (-1, -1), (1, -1), (1, 1))[a]
            w_ = 13.2 - k * 3.4
            P.beam(o + UP * (h + 6.8) + r * u[0] * w_ + t * u[1] * w_, o + UP * (h + 6.8) + r * v[0] * w_ + t * v[1] * w_, 0.22, NEON[k], 2.2, GLOW)
    P.tube([o + UP * 84, o + UP * 108], [1.2, 0.1], 0x8A94C0, 8)
    for f_ in (norm(P.spot(20)[0] * [1, 0, 1] - o * [1, 0, 1]),):
        f_ = -t if abs(f_ @ t) > abs(f_ @ r) else np.sign(f_ @ r) * r
        neon(o + f_ * 16.8 + UP * 44, np.cross(UP, f_), f_, 5.2, 'wheel', (PINK, CYAN, GOLD))

# ---- down the steps ------------------------------------------------------------------------------------------------
q, t, r = P.spot(under[0])
vault = [(-1, 0.9, -0.4), (-1, 0.9, 3.6), (-0.98, 0, 6.6), (-0.76, 0, 9.0), (-0.4, 0, 10.3), (0, 0, 10.7), (0.4, 0, 10.3), (0.76, 0, 9.0), (0.98, 0, 6.6), (1, 0.9, 3.6), (1, 0.9, -0.4)]
P.shell((under[0] - 0.5, platform[0] + 4), vault, col=[INK, TILE, TILE, 0xC8D4E0, 0xC8D4E0], rough=0.3)
P.shell((platform[1] - 2, bore[0] + 12), vault, col=[INK, TILE, TILE, 0xC8D4E0, 0xC8D4E0], rough=0.3)
for sd in (-1, 1):
    for a, b in ((under[0], platform[0] + 3), (platform[1] - 1, bore[0] + 10)):
        for y, col in ((1.9, CYAN), (5.4, PINK)):
            pts = [P.edge(s_, sd, 0.75 if y < 4 else 0.0, y)[0] for s_ in np.arange(a, b, 4)]
            if len(pts) > 1:
                P.tube(pts, 0.13, col, 5, 1.9, GLOW)
for sd in (-1, 1):                                                                       # walls of the cuttings, tiled
    for ss in (np.arange(S['steps'][0] - 40, under[0] + 3, 3), np.arange(under[1] - 1, up[0] + 6, 3)):
        for a, b in zip(ss, ss[1:]):
            p0, p1 = P.edge(a, sd, 0.12)[0], P.edge(b, sd, 0.12)[0]
            if p0[1] > G0 - 0.3:
                continue
            u0, u1 = np.array([p0[0], G0 + 1.0, p0[2]]), np.array([p1[0], G0 + 1.0, p1[2]])
            t_ = norm(p1 - p0)
            out = P.spot(a)[2] * sd
            f_ = [p0 - UP, p1 - UP, u1, u0]
            P.m.face(f_, TILE, 0.3), P.m.face(f_[::-1], TILE, 0.3)
            P.beam((u0 + u1) / 2 - (u1 - u0) * 0.52 + out * 0.9, (u0 + u1) / 2 + (u1 - u0) * 0.52 + out * 0.9, (1.1, 0.2), STEEL)
            P.beam(p0 - out * 0.1 + UP * 0.3, p1 - out * 0.1 + UP * 0.3, (0.42, 0.95), INK)
            P.beam(mix(p0, u0, 0.6) - out * 0.12, mix(p1, u1, 0.6) - out * 0.12, 0.16, PINK if sd < 0 else CYAN, 1.7, GLOW)
o = q * [1, 0, 1] + UP * (G0 + 1.6)                                                                           # over the mouth
P.m.box(o + UP * 1.2, (13, 2.6, 1.2), 0x2A46C8, r, -t, 0.4), P.m.box(o - UP * 1.5, (13, 0.2, 1.3), 0xFFFFFF, r, -t, 1.8, GLOW)
for u in (-1, 1):
    neon(o + r * u * 9 - t * 1.4 + UP * 1.2, r, -t, 0.85, 'wheel', (PINK, 0xFFFFFF, CYAN), False)
for j in range(-4, 5):
    quad(o + r * j * 1.25 - t * 1.25 + UP * 1.2, r, UP, 0.42, 0.35 + 0.55 * noise(j * 1.7, 2.0, 0.3, 5), 0xFFFFFF, 1.6)
for u in (-1, 1):
    a = P.edge(S['steps'][0] - 30, u, 3.4)[0]
    a[1] = G0
    P.tube([a, a + UP * 7], 0.22, STEEL, 8), P.lathe(a + UP * 7, [(0.05, 0), (1.0, 0.5), (1.3, 1.3), (1.0, 2.1), (0.05, 2.6)], (CYAN, PINK)[u > 0], 12, 1.4, GLOW)
for s_ in np.arange(under[0] + 8, platform[0], 16):
    P.lamp(P.spot(s_)[0] + UP * 9, 0xDCECFF, 1_400_000, 26), P.m.box(P.spot(s_)[0] + UP * 11.5, (1.6, 0.12, 0.4), 0xFFFFFF, P.spot(s_)[2], P.spot(s_)[1], 1.8, GLOW)

# ---- the station -------------------------------------------------------------------------------------------------------
wide = [(-1, 13.6, -1.6), (-1, 13.8, 7.0), (-1, 11, 10.4), (-1, 4, 12.0), (0, 0, 12.2), (0.8, 0, 11.6), (1, 1.0, 9.0), (1, 1.7, 5.0), (1, 1.6, -0.4)]
P.shell(platform, wide, col=[TILE, 0xD0DAE6, 0xD0DAE6, 0xD0DAE6, 0xD0DAE6, 0xC8D4E0, TILE, TILE], rough=0.28)
for s_, sg in ((platform[0], 1), (platform[1], -1)):                                          # its end walls
    q, t, r = P.spot(s_)
    w0 = P.edge(s_, -1, 1.5)[0]
    w1 = P.edge(s_, -1, 14)[0]
    f_ = [w0 - UP * 2, w1 - UP * 2, w1 + UP * 12.2, w0 + UP * 12.2]
    P.m.face(f_, TILE, 0.3), P.m.face(f_[::-1], TILE, 0.3)
    w2 = P.edge(s_, -1, 12.4)[0]
    w3 = P.edge(s_, -1, 5.6)[0]
    f_ = [v + t * sg * 0.1 for v in (w3 - UP, w2 - UP, w2 + UP * 6.4, w3 + UP * 6.4)]
    P.m.face(f_, 0x06070E, 1), P.m.face(f_[::-1], 0x06070E, 1)
ss = np.arange(platform[0] + 2, platform[1] - 1, 4.0)
for a, b in zip(ss, ss[1:]):
    e = lambda s_, off, y: P.edge(s_, -1, off, y)[0]
    for o0, o1, y0, y1, col in ((1.2, 4.6, 0.95, 0.95, 0xB8C4D4), (4.6, 4.6, 0.95, 0.1, 0x5A647C), (4.6, 13.6, 0.1, 0.1, 0x3A4058), (1.2, 1.2, -0.3, 0.95, 0x8A94AC)):
        f_ = [e(a, o0, y0), e(b, o0, y0), e(b, o1, y1), e(a, o1, y1)]
        P.m.face(f_, col, 0.6), P.m.face(f_[::-1], col, 0.6)
    P.beam(e(a, 4.3, 1.0), e(b, 4.3, 1.0), (0.22, 0.05), GOLD, 1.2, GLOW)
    for off in (6.6, 10.0):
        P.beam(e(a, off, 0.35), e(b, off, 0.35), 0.12, 0xA8B0C0, 0.3)
    for sd, col in ((1, GOLD),):
        P.beam(P.edge(a, 1, 1.5, 6.6)[0], P.edge(b, 1, 1.5, 6.6)[0], 0.4, 0x2A46C8), P.beam(P.edge(a, 1, 1.35, 6.6)[0], P.edge(b, 1, 1.35, 6.6)[0], 0.12, col, 1.6, GLOW)
    P.beam(e(a, 13.5, 6.2), e(b, 13.5, 6.2), 0.5, 0x2A46C8)
for k, s_ in enumerate(np.arange(platform[0] + 8, platform[1] - 6, 11)):
    q, t, r = P.spot(s_)
    o = P.edge(s_, -1, 2.6)[0]
    P.lathe(o, [(0.75, 0.9), (0.75, 1.6), (0.5, 1.8), (0.5, 10.4), (1.2, 11.9)], [0x2A46C8, 0x2A46C8, TILE, TILE, 0x2A46C8], 14, 0.3)
    P.m.box(q + UP * 11.3, (0.35, 0.12, 3.4), 0xFFFFFF, r, t, 1.7, GLOW)
    if k % 2 == 0:
        P.lamp(q + UP * 9.4 - r * 3, 0xE4F0FF, 2_200_000, 30)
        b_ = P.edge(s_, 1, 1.45, 4.0)[0]
        P.tube([b_ + r * 0.1, b_ - r * 0.25], 2.0, 0x1FA89A, 4, 0.5), P.tube([b_ - r * 0.2, b_ - r * 0.3], 1.7, 0xFFC83A, 4, 0.5), P.tube([b_ - r * 0.25, b_ - r * 0.35], 1.4, 0x14566A, 4, 0.5)
        for j in range(-3, 4):
            quad(b_ - r * 0.48 + t * j * 0.5, -t, UP, 0.16, 0.2, 0xFFFFFF, 1.4)
    elif k % 4 == 1:
        P.m.box(q + UP * 9.2, (4.6, 1.0, 0.25), INK, r, -t, 0.5)
        for rw in range(3):
            for j in range(9):
                if R.random() < 0.8:
                    quad(q + UP * (9.75 - rw * 0.55) - t * 0.28 + r * (j - 4) * 0.95, r, UP, 0.36, 0.15, (GOLD, GOLD, LIME)[(j == 8) * 2], 1.6)
        for u in (-4, 4):
            P.beam(q + r * u + UP * 10, q + r * u + UP * 12, 0.08, STEEL)
    c.prop('vending', P.edge(s_ + 5, 1, 0.9)[0] + UP * 0.1, turned(-r), 1.0) if k % 3 == 2 else None


def car(o, t, r, lit=True, body=0xE4E8F0, band=0xFF3A7A):
    """One carriage. o: middle, at the rails."""
    P.m.box(o + UP * 2.1, (1.5, 1.5, 7.2), body, r, t, 0.25), P.m.box(o + UP * 3.75, (1.25, 0.2, 7.0), tint(body, 0, 0.25), r, t, 0.4)
    P.m.box(o + UP * 1.25, (1.54, 0.3, 7.24), band, r, t, 0.3), P.m.box(o + UP * 0.45, (1.1, 0.3, 6.4), 0x20243A, r, t)
    for sg in (-1, 1):
        for j in range(5):
            quad(o + r * sg * 1.52 + UP * 2.5 + t * (j - 2) * 2.7, t * -sg, UP, 1.0, 0.6, 0xFFF0C8, 1.1)
        quad(o + t * sg * 7.24 + UP * 2.5, np.cross(UP, t * sg), UP, 1.1, 0.7, 0xFFF0C8, 1.1)


for k in range(5):
    s_ = (platform[0] + platform[1]) / 2 + (k - 2) * 15.2
    if platform[0] + 9 < s_ < platform[1] - 9:
        o, t, r = P.edge(s_, -1, 8.3, 0.5)
        car(o, t, r, True, 0xD8304C, 0xF4F0E0)

# ---- the bore ------------------------------------------------------------------------------------------------------------
tube_ = [(f, o_, u) for f, o_, u in ((-0.92, 0, -0.4), (-1, 1.1, 2.4), (-1, 1.1, 4.4), (-0.98, 0, 7.0), (-0.72, 0, 9.3), (-0.36, 0, 10.4), (0, 0, 10.7), (0.36, 0, 10.4), (0.72, 0, 9.3), (0.98, 0, 7.0), (1, 1.1, 4.4), (1, 1.1, 2.4), (0.92, 0, -0.4))]
P.shell((bore[0] + 10, bore[1] + 0.5), tube_, col=0x2A3050, rough=0.35, ribs=(3, 0.3, 0x3E4670))
for k, s_ in enumerate(np.arange(bore[0] + 14, bore[1] - 1, 6.0)):
    pts = []
    q, t, r = P.spot(s_)
    for f, o_, u in tube_[1:-1]:
        i = P.i(s_)
        lat = f * (L.wr if f > 0 else L.wl)[i] + math.copysign(o_ - 0.35, f)
        pts.append(q + r * lat + UP * (u - (0.3 if u > 9 else 0)))
    P.tube(pts, 0.2, NEON[(k // 2) % 6], 5, 2.4, GLOW)
    if k % 3 == 0:
        P.lamp(q + UP * 7, NEON[(k // 2) % 6], 1_300_000, 24)
q, t, r = P.spot(under[1])
o = q * [1, 0, 1] + UP * (G0 + 0.4)
P.m.box(o - UP * 0.2, (13, 1.6, 1.0), STEEL, r, t), P.m.box(o - UP * 1.4 + t * 1.0, (12.6, 0.16, 0.16), GOLD, r, t, 2, GLOW)

# ---- the parking garage ------------------------------------------------------------------------------------------------------
gc = np.array([-106 * Z, G0 - 0.3, 84 * Z])
c.taken.append((gc[[0, 2]], np.array([1., 0]), np.array([0, 1.]), 37, 37))
P.slab((up[0] - 2, up[1] + 6), 1.0, 0xB8BECE, 0x7A8298, over=0.4)
idx = P.run(up)
for a in range(0, len(idx) - 2, 2):                                                                  # striped edge of each floor
    pass
for s_ in np.arange(up[0] + 6, up[1], 13.0):
    q, t, r = P.spot(s_)
    for sd in (-1, 1):
        e, _, _ = P.edge(s_, sd, 0.95)
        low = P.y(e[0], e[2]) - 1
        if e[1] - low > 2.5:
            i, lat, al = L.nearest(np.array([e[0]]), np.array([e[2]]), P.run((S['bore'][0], s_ - 60)))
            if abs(al[0]) < 4 and abs(lat[0]) < 10.8 and s_ - 60 > S['bore'][0]:
                continue
            P.tube([np.array([e[0], low, e[2]]), e - UP * 0.5], 0.62, 0x9AA2B8, 10)
            for y in np.arange(low + 1.5, e[1] - 1, 6):
                P.tube([np.array([e[0], y, e[2]]), np.array([e[0], y + 1.1, e[2]])], 0.66, GOLD, 10)
    if s_ > up[0] + 20:
        P.beam(q - UP * 1.1 - r * 6, q - UP * 1.1 + r * 6, (0.1, 0.12), 0xDCF0FF, 1.6, GLOW)            # lights under the floor above
        P.lamp(q - UP * 2.2, 0xDCF0FF, 900_000, 20)
P.lathe(gc, [(6.5, 0), (6.5, 34), (7.2, 34.2), (7.2, 35.4), (0.1, 35.4)], [0x343C66, 0x6A74A8, 0x6A74A8, 0x343C66], 20, 0.5)     # the core
for k in range(14):
    P.lathe(gc + UP * (3 + k * 2.3), [(6.6, 0), (6.75, 0.12), (6.6, 0.24)], NEON[k % 3], 20, 1.9, GLOW)
top = gc + UP * 35.4
P.tube([top, top + UP * 5], 0.8, STEEL, 10)
f_ = norm(P.spot(S['roofs'][0] + 60)[0] * [1, 0, 1] - gc * [1, 0, 1])
for f_ in (np.array([0, 0, -1.0]), np.array([0, 0, 1.0])):
    x = np.cross(UP, f_)
    o = top + UP * 12
    P.m.box(o, (6.4, 7.4, 0.5), 0x1E3AC8, x, f_, 0.4)
    P.tube([o + f_ * 0.7 + x * a + UP * b for a, b in ((-2.4, -5), (-2.4, 5), (0.6, 5), (2.6, 4.2), (3.1, 2.4), (2.6, 0.6), (0.6, -0.2), (-2.4, -0.2))], 0.55, 0xFFFFFF, 7, 2.0, GLOW)
    P.tube([o + f_ * 0.6 + x * a + UP * b for a, b in ((-6, -7), (6, -7), (6, 7), (-6, 7), (-6, -7))], 0.2, CYAN, 6, 2.2, GLOW)


def parked(p, f, col):
    x = np.cross(UP, f)
    P.m.box(p + UP * 0.75, (1.0, 0.42, 2.2), col, x, f, 0.25), P.m.box(p + UP * 1.4 - f * 0.15, (0.85, 0.36, 1.15), tint(col, 0x101828, 0.75), x, f, 0.15)
    for u in (-1, 1):
        for v in (-1.35, 1.35):
            P.tube([p + x * u * 0.8 + f * v + UP * 0.38, p + x * u * 1.05 + f * v + UP * 0.38], 0.38, 0x14161E, 9)
        P.m.box(p + x * u * 0.65 + f * 2.2 + UP * 0.8, (0.2, 0.1, 0.05), 0xFFF4D0, x, f, 1.8, GLOW), P.m.box(p + x * u * 0.65 - f * 2.2 + UP * 0.8, (0.2, 0.1, 0.05), 0xFF3030, x, f, 1.8, GLOW)


CARS = (0xE84A5A, 0x3A7AE8, 0xF4C040, 0xE8ECF4, 0x4AC088, 0x8A5AD8, 0x2A3040)
for s_ in np.arange(8, L.len, 13):                                                                       # along the kerbs
    for sd in (-1, 1):
        if L.flags[P.i(s_)] & (GAP | DECK | INDOOR) or R.random() < 0.55:
            continue
        o, t, r = P.edge(s_ + R.uniform(-3, 3), sd, 2.2)
        if abs(o[1] - G0) < 0.5 and c.fits(o, t, (2.6, 1.1)):
            o[1] = G0 - 0.12
            parked(o, t * -sd * -1, R.choice(CARS))

# ---- the rooftops ------------------------------------------------------------------------------------------------------------------
spans = []
s_ = S['roofs'][0] + 62
while s_ < launch - 1:
    e = min(s_ + R.uniform(27, 36), launch - 0.5)
    if s_ < hop < e or abs(hop - e) < 10:
        e = hop - 0.2
    elif abs(s_ - hop) < 1:
        s_ = hop + 13.4
        e = min(s_ + 30, launch - 0.5)
    if launch - e < 12:
        e = launch - 0.5
    spans.append((s_, e))
    s_ = e if abs(e - (hop - 0.2)) > 0.01 else hop
for k, (a, b) in enumerate(spans):
    q, t, r = P.spot((a + b) / 2)
    p0, p1 = P.spot(a + 0.3)[0], P.spot(b - 0.3)[0]
    f = norm((p1 - p0) * [1, 0, 1])
    x = np.cross(UP, f)
    ln = np.linalg.norm((p1 - p0) * [1, 0, 1]) / 2 + 0.2
    m = (p0 + p1) / 2
    lat = [np.dot(P.edge(s2, sd2, 1.0)[0] - m, x) for s2 in np.linspace(a, b, 7) for sd2 in (-1, 1)]
    lo, hi = min(lat) - R.uniform(1, 5), max(lat) + R.uniform(1, 5)
    m = m + x * (lo + hi) / 2
    h = min(P.edge(s2, sd2)[0][1] for s2 in np.linspace(a, b, 13) for sd2 in (-1, 1)) - 0.3 - G0
    tower(np.array([m[0], G0, m[2]]), x, f, (hi - lo) / 2, ln, h, 4, 0.5, None, False)
    P.slab((a, b), 1.6, 0x6A7294, None, over=1.0)
    for sd in (-1, 1):                                                                                        # things on the roof beside the road
        o, t2, r2 = P.edge((a + b) / 2 + R.uniform(-6, 6), sd, 2.2)
        room = (hi - (o - m + x * (lo + hi) / 2) @ x) if sd * (r2 @ x) > 0 else ((o - m + x * (lo + hi) / 2) @ x - lo)
        if room > 1.5:
            P.lathe(np.array([o[0], G0 + h, o[2]]), [(0.9, 0), (0.9, 1.4), (1.1, 1.4), (0.3, 2.3)], [0x8A94AC, 0x8A94AC, 0x5A647C], 10, 0.5)
span = (S['roofs'][0] - 4, spans[0][0] + 1)                                                                    # the footbridge over the street
P.slab(span, 1.3, STEEL, 0x2A3050, over=0.7)
P.truss((span[0] + 6, span[1] - 2), 7.0, 0x5A6AB0, 6, 0.22)
for sd in (-1, 1):
    P.tube([P.edge(s2, sd, 0.9, -0.5)[0] for s2 in np.arange(span[0], span[1], 4)], 0.18, PINK if sd < 0 else CYAN, 6, 2.2, GLOW)
q, t, r = P.spot(launch - 20)
P.arcs((S['roofs'][0] + 130, S['roofs'][0] + 131), 9, 11, 0.5, [PINK, CYAN], 0.6, 24, 1.8, GLOW)

# ---- the dragon -------------------------------------------------------------------------------------------------------------------------
n = 150
pts, frames = [], []
turns, R0 = 3.25, 15.5
for k in range(n + 1):
    u = k / n
    s_ = mix(launch + 6, land1 - 4, 1 - u)
    q, t, r = P.spot(s_)
    a = -0.9 + 2 * math.pi * turns * u
    rr = R0 * (1 + 0.10 * math.sin(u * 9))
    pts.append(q + UP * 7.4 + (r * math.cos(a) + UP * math.sin(a) * 0.92) * rr)
    frames.append((q + UP * 7.4, t))
# Never lower than the street, nor in anyone's way
pts = [np.array([p[0], max(p[1], G0 + 3.4), p[2]]) for p in pts]
rad = [2.1 * min(1, 0.12 + (k / n) * 3.2) * (1 - 0.25 * smooth(0.9, 1, k / n)) for k in range(n + 1)]
for k in range(n):
    col = tint(0x20E0B0, 0x2A80FF, 0.5 + 0.5 * math.sin(k * 0.12))
    P.tube([pts[k], pts[k + 1]], [rad[k], rad[k + 1]], (col, tint(col, 0x061830, 0.45))[k % 2], 10, 0.75, GLOW, caps=False)
    if k % 2 == 0 and k > 4:                                                                                     # its mane, and a belly of gold
        d = norm(pts[k + 1] - pts[k])
        o = norm(pts[k] - frames[k][0])
        o = norm(o - d * (o @ d))
        a, b, e = pts[k] + o * rad[k] * 0.9, pts[k + 1] + o * rad[k + 1] * 0.9, pts[k] + o * (rad[k] + 1.7) - d * 0.9
        P.m.face([a, b, e], PINK, 1.5, GLOW), P.m.face([b, a, e], PINK, 1.5, GLOW)
        P.tube([pts[k] - o * rad[k] * 0.8, pts[k + 1] - o * rad[k + 1] * 0.8], [rad[k] * 0.5, rad[k + 1] * 0.5], GOLD, 7, 0.9, GLOW)
hd = norm(pts[-1] - pts[-4])
ho = pts[-1] + hd * 2.5


def dragon(x, y, z):
    ax = np.abs(x)
    d = d_egg(x, y, z, (2.8, 2.5, 3.4))
    d = smin(d, d_box(x, y - 0.2, z + 4.2, (1.5, 0.9, 2.6), 0.6), 1)
    d = smin(d, d_egg(ax - 0.9, y - 1.0, z + 6.4, (0.8, 0.8, 0.9)), 0.5)
    d = np.minimum(d, d_rod(x, y, z, (0, -2.0, -0.5), (0, -2.9, -5.2), 1.3, 0.9))
    d = smin(d, d_egg(ax - 1.6, y - 1.7, z + 1.6, (1.1, 0.9, 1.2)), 0.4)
    d = np.minimum(d, d_rod(ax, y, z, (1.4, 2.0, 1.0), (3.4, 5.4, 5.4), 0.6, 0.12))
    return np.minimum(d, d_rod(ax, y, z, (2.2, 0, 2), (5.0, 1.6, 4.6), 0.9, 0.1))


def scales(p, n_):
    out = np.tile(rgb(0x20C8B0), (len(p), 1))
    out[(p[:, 1] > 2.2) & (p[:, 2] > 0.4)] = rgb(GOLD)
    out[(np.abs(p[:, 0]) > 2.7)] = rgb(PINK)
    out[(np.abs(np.abs(p[:, 0]) - 1.9) < 0.7) & (np.abs(p[:, 1] - 2.0) < 0.55) & (p[:, 2] < -1.9)] = rgb(0xFFF8C0)
    out[(p[:, 1] < -0.7) & (p[:, 2] < -2)] = rgb(0xFF5060)
    return out


yaw = turned(hd * [1, 0, 1])
P.sculpt(ho, (-6, -5, -8), (6, 7, 7), dragon, scales, yaw, 0.3, 0.9, GLOW, adaptivity=0.02)
hx = np.array([math.cos(yaw), 0, -math.sin(yaw)])
hz = np.array([math.sin(yaw), 0, math.cos(yaw)])
for sg in (-1, 1):
    b = ho + hx * sg * 1.3 - hz * 6.4
    P.tube([b, b + hx * sg * 2.4 - hz * 0.6 + UP * 0.8, b + hx * sg * 4.4 + hz * 1.4 - UP * 0.2, b + hx * sg * 6.2 + hz * 4.4 + UP * 1.2], [0.24, 0.2, 0.15, 0.05], GOLD, 6, 1.8, GLOW)
for k in range(14, n, 22):
    P.lamp(pts[k], 0x40E0D0, 1_600_000, 30)
for k in range(8, n, 17):                                                                                             # wires to hold it up
    p = pts[k]
    o = frames[k][0]
    d = norm((p - o) * [1, 0, 1])
    if abs((p - o) @ UP) < 9:
        e = p + d * 7
        e[1] = G0
        if c.fits(e, d, (0.8, 0.8)):
            P.tube([e, np.array([e[0], p[1], e[2]]), p], 0.2, STEEL, 6)
for s_ in np.arange(launch + 24, land1 - 6, 27):                                                                       # roofs it flies over
    for sd in (-1, 1):
        o, t, r = P.spot(s_, sd * R.uniform(27, 32))
        x = np.cross(UP, t)
        if c.fits(o, x, (9, 11)):
            tower(np.array([o[0], G0 - 0.3, o[2]]), x, t, 8.5, 10.5, max(6, o[1] - G0 - 2 + R.uniform(-5, 6)), 4)

# ---- the elevated line ---------------------------------------------------------------------------------------------------------------------
el = (S['line'][0] + 62, S['home'][0] + 12)
H = 13.5
ss = np.arange(el[0], el[1], 12.0)
for k, s_ in enumerate(ss):
    q, t, r = P.spot(s_)
    for sd in (-1, 1):
        o = P.edge(s_, sd, 2.6)[0]
        P.beam(o - UP * 0.6, o + UP * H, (0.42, 0.55), 0x3E6E62, up=t), P.m.box(o + UP * 0.5, (0.9, 0.9, 0.9), CON, r, t)
        for y in np.arange(1.6, H - 1, 2.4):
            P.m.box(o + UP * y, (0.5, 0.09, 0.62), 0x6A9A8C, r, t)
        P.beam(o + UP * (H - 3.6), o - r * sd * 4.4 + UP * H, 0.24, 0x3E6E62)
    P.m.box(q + UP * (H + 0.55), (14.4, 0.75, 0.5), 0x3E6E62, r, t)
    P.lamp(q + UP * (H - 1.5), 0xFFD8A0, 1_100_000, 24) if k % 2 == 0 else None
    P.m.box(q + UP * (H - 0.3), (0.9, 0.12, 0.3), 0xFFE8B8, r, t, 1.9, GLOW)
    if k % 5 == 2:
        neon(q + UP * (H - 2.6) - t * 0.6, r, -t, 0.95, NAMES[(k * 2) % 9], (PINK, CYAN, GOLD), True)
for a, b in zip(ss, ss[1:]):
    for u in (-7.2, -2.6, 2.6, 7.2):
        for v in (0, 0.5):
            pass
        P.beam(P.spot(a, u)[0] + UP * (H + 1.6), P.spot(b, u)[0] + UP * (H + 1.6), (0.3, 0.55), 0x345E54)
    for s2 in np.arange(a, b, 1.5):
        q, t, r = P.spot(s2)
        P.m.box(q + UP * (H + 2.2), (8.6, 0.13, 0.32), 0x6A5040, r, t)
    for u in (-5.8, -4.0, 4.0, 5.8):
        P.beam(P.spot(a, u)[0] + UP * (H + 2.45), P.spot(b, u)[0] + UP * (H + 2.45), 0.1, 0xB0B8C8, 0.3)
    for u, col in ((-9, PINK), (9, CYAN)):
        P.beam(P.spot(a, u)[0] + UP * (H + 3.4), P.spot(b, u)[0] + UP * (H + 3.4), 0.12, col, 2, GLOW)
for u, k0, band in ((-4.9, 3, 0xFFC23A), (4.9, 12, 0x3AC8FF)):
    for k in range(5):
        s2 = el[0] + k0 * 12 + k * 15.2
        if s2 < el[1] - 8:
            q, t, r = P.spot(s2, u)
            car(q + UP * (H + 2.3), t, r, band=band)

# ---- the rest of the city --------------------------------------------------------------------------------------------------------------------------
for s_ in np.arange(10, L.len, 27):
    for sd in (-1, 1):
        o, t, r = P.edge(s_, sd, 1.4)
        if not L.flags[P.i(s_)] & (GAP | DECK | INDOOR) and abs(o[1] - G0) < 0.6 and not el[0] - 5 < s_ < el[1] + 5 and c.fits(o, t, (0.5, 0.5)):
            c.prop('lamp', o, turned(-r * sd), 1.0)
            P.lamp(o - r * sd * 2 + UP * 6.4, 0xB8C8FF, 700_000, 22) if sd > 0 else None
P.row(['holotree', 'vending', 'holotree'], (S['home'][0], L.len - 20), 0, 2.2, 17, 1.0, 'in', 5)
P.scatter(['holotree'], 40, (-230, -210, 220, 230), lambda x, y, z: y > G0 - 1, (0.8, 1.2))
stood = 0
for _ in range(2600):                                                                                                                                    # blocks inside the loop and round it
    x_, z_ = R.uniform(-300, 285), R.uniform(-290, 300)
    i, lat, al = L.nearest(np.array([x_]), np.array([z_]), P.all)
    d = np.hypot(L.pos[i[0], 0] - x_, L.pos[i[0], 2] - z_)
    under_ = bool(L.flags[i[0]] & INDOOR)
    w, dd = R.uniform(7, 10), R.uniform(7, 10)
    if d < 26 and not under_:
        continue
    # keep clear of every open stretch, whatever runs beneath
    k = P.all[(L.flags & INDOOR) == 0]
    if np.hypot(L.pos[k, 0] - x_, L.pos[k, 2] - z_).min() < 25:
        continue
    if not c.fits((x_, 0, z_), (1, 0, 0), (w + 1.5, dd + 1.5)):
        continue
    h = R.uniform(12, 30) + 30 * smooth(40, 160, d) * R.random()
    fl = P.aloft(x_, z_) if hasattr(P, 'aloft') else None
    tower(np.array([x_, G0 - 0.3, z_]), np.array([1., 0, 0]), np.array([0, 0, 1.]), w, dd, h, 0, 0.4)
    stood += 1
    if stood > 90:
        break
for _ in range(900):
    a, q_ = R.uniform(0, 6.283), R.uniform(330, 640)
    p = np.array([math.cos(a) * q_, G0 - R.uniform(0, 40), math.sin(a) * q_])
    if c.fits(p, (1, 0, 0), (13, 13)):
        c.prop(R.choice(('tower0', 'tower1', 'tower2')), p, R.choice((0, 1.571, 3.142, 4.712)), R.uniform(0.9, 1.5))
for k in range(12):
    c.prop(('flyer0', 'flyer1')[k % 2], (R.uniform(-60, 60), R.uniform(58, 78), R.uniform(-60, 40)), 0, 1.4, move=3, args=(R.uniform(90, 170), R.uniform(0, 6), R.choice((-1, 1)) * R.uniform(0.1, 0.18), 0))
c.prop('airship', (0, 104, 0), 0, 2.0, move=3, args=(120, 0, 0.05, 0))

# ---- what there is to do -----------------------------------------------------------------------------------------------------------------------------------
P.boxes(S['street'][0] + 130, -5.6, -1.9, 1.9, 5.6)
P.boxes(platform[0] + 40, -5, -1.7, 1.7, 5)
P.boxes(S['bore'][0] + 60, -4.6, 0, 4.6)
P.boxes(S['garage'][0] + 100, -4.6, 0, 4.6)
P.boxes(S['roofs'][0] + 110, -4.8, 0, 4.8)
P.boxes(S['line'][0] + 104, -5.4, -1.8, 1.8, 5.4)
P.boxes(S['home'][0] + 70, -5, 0, 5)
P.pads((S['street'][0] + 80, 0), (S['steps'][0] + 10, 0), (platform[0] + 74, -4.4), (S['bore'][0] + 20, 4), (S['garage'][0] + 50, 0), (S['roofs'][0] + 40, 0), (hop - 26, 0), (S['line'][0] + 160, 4.8), (S['line'][0] + 240, -4.8), (S['home'][0] + 110, 4.6))
P.kick(S['street'][0] + 160, -4.8), P.kick(S['line'][0] + 200, 4.8)
P.machine('cross', S['street'][0] + 186, 0, 6, 0.0, 3), P.machine('cross', S['line'][0] + 270, 0, 6, 0.4, 3)
for s_, a, v in ((platform[0] + 60, 5, 1.0), (S['line'][0] + 130, 6, 1.2), (S['line'][0] + 146, 6, 0.9)):
    c.mark('mover', s_, a, v)
P.save()
