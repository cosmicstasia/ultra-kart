"""Oasis Bazaar: through the city gate at dusk, down the covered market, up the steps and over the rooftops,
through the palace and off its terrace, past a genie on the lake and home by the caravan camp.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from place import *

np.seterr(over='ignore')
Z = 0.94
P = Place('bazaar', [
    #  x     z     y    half  left   right
    (-50,    0,  8.0,  9.4,  10.8, 10.8, 'avenue'),
    (20,     0,  8.0,  9.4,  10.8, 10.8),
    (76,     0,  8.0,  9.2,  10.2, 10.2, 'gate'),
    (112,   -1,  8.0,  12.5, 13.6, 13.6),
    (150,   -4,  8.0,  12.5, 13.6, 13.6),
    (186,  -16,  8.0,  8.8,  9.6,  9.6, 'souk'),
    (206,  -48,  8.0,  8.8,  9.6,  9.6),
    (196,  -84,  8.0,  8.8,  9.6,  9.6),
    (160, -100,  8.0,  8.8,  9.6,  9.6),
    (114, -102,  8.6,  8.8,  9.6,  9.6, 'steps'),
    (74,  -120, 12.0,  8.8,  9.8,  9.8),
    (60,  -158, 16.5,  8.8,  9.8,  9.8),
    (78,  -196, 21.0,  8.8,  9.8,  9.8),
    (120, -212, 25.0,  9.0,  9.8,  9.8, 'roofs'),
    (172, -214, 26.5,  9.0,  9.8,  9.8),
    (224, -208, 26.5,  9.0,  9.8,  9.8),
    (264, -184, 27.0,  9.0,  9.8,  9.8),
    (282, -146, 29.0,  9.0,  9.8,  9.8, 'palace'),
    (284,  -96, 30.0,  9.0,  9.8,  9.8),
    (284,  -46, 30.0,  9.0,  9.8,  9.8),
    (283,   -8, 30.0,  9.0,  9.8,  9.8),
    (278,   60, 17.0,  9.0,  9.8,  9.8),
    (268,  126,  4.4,  9.4, 10.6, 10.6, 'lake'),
    (240,  172,  4.0,  9.4, 10.6, 10.6),
    (190,  196,  4.0,  9.4, 10.6, 10.6),
    (130,  196,  4.4,  9.4, 10.6, 10.6),
    (66,   196,  6.0,  9.4, 10.8, 10.8, 'camp'),
    (6,    200,  9.0,  9.4, 11.,  11.),
    (-54,  184, 11.0,  9.4, 11.,  11.),
    (-104, 146, 10.0,  9.4, 11.,  11.),
    (-134,  92,  9.4,  9.4, 11.,  11.),
    (-138,  40,  8.6,  9.4, 11.,  11.),
    (-108,   6,  8.0,  9.4, 10.8, 10.8),
], ['desert'], seed=27, zoom=Z)
L, S, c, R, on = P.L, P.S, P.c, P.R, P.on
CLAY = (0xE0B07C, 0xD29A68, 0xEAC698, 0xC88858, 0xDCA878, 0xF0D4AC)
CREAM, WOOD, DARK, GOLD, TEAL, RED, BLUE, PLUM = 0xF8E6C4, 0x7A4A2A, 0x3E2620, 0xF4B73A, 0x1E9A96, 0xD0382E, 0x2A62B8, 0x7A3A8A
CLOTH = (RED, GOLD, TEAL, 0xE8702C, PLUM, BLUE, 0xE0508A)
AMBER = 0xFFB650
W = (1, 0, 0)
P.flat(on('gate', -20, 20))
souk = on('souk', -6, -8)
P.indoor(souk, 0.5, 12)
hall = (S['palace'][0] + 14, S['palace'][0] + 104)
P.indoor(hall, 0.42, 12)
launch, land1 = S['palace'][0] + 132, S['lake'][0] - 4
P.flight(launch, land1, ((0.25, -3, 1.4), (0.52, 4, 1.6), (0.78, -2, 0.8)))
roof0, roof1 = S['roofs'][0] - 6, S['palace'][0] - 12
P.deck((roof0, roof1))
j1, j2 = S['roofs'][0] + 38, S['roofs'][0] + 92
P.jump(j1, 14), P.jump(j2, 14)
P.waves(on('camp', 60, -90), 1.3, 40)
PAL = np.array([284 * Z, -84 * Z])
LK = np.array([200 * Z, 126 * Z])


def lake(x, z):
    return np.hypot((x - LK[0]) / 132, (z - LK[1]) / 88) + 0.16 * (fbm(x, 0, z, 0.02, 3, 3) - 0.5)


def height0(x, z):
    n = fbm(x, 0, z, 0.012, 4, 5) - 0.45
    dune = 1 - np.abs(2 * fbm(x * 0.8, 0, z * 1.5, 0.011, 3, 17) - 1)
    y = 7.6 + 6 * n + 14 * np.maximum(dune - 0.55, 0) * smooth(20, -90, x + 0 * z) + 14 * np.maximum(dune - 0.55, 0) * smooth(170, 260, z)
    town = smooth(76, 104, x) * smooth(330, 300, x) * smooth(34, 14, z) * smooth(-290, -250, z)
    town = np.maximum(town, smooth(20, 44, x) * smooth(130, 110, x) * smooth(-60, -84, z) * smooth(-290, -250, z))
    y = mix(y, 7.7 + 6 * smooth(-60, -190, z), town)
    k = np.maximum(np.abs(x - PAL[0]) / 40, np.abs(z - PAL[1] + 6) / 74) + 0.04 * (fbm(x, 0, z, 0.07, 2, 9) - 0.5)
    y = mix(y, 29.7, smooth(1.12, 1.0, k))
    return mix(-3.2, y, smooth(0.94, 1.2, lake(x, z)))


ground = P.settle(height0, 30, 3, low=0.25)
g = P.land((-215, -7, -300), (345, 62, 270), ground)
P.roads(slope=lambda s: 1.0 if S['lake'][0] - 10 < s < S['lake'][1] else 1.4 if S['palace'][0] - 20 < s < launch + 4 else 0.7, side=1.6, open_=0.5, cliffs=0.5)


def weigh(p, n, shade):
    x, y, z = p.T
    lk = lake(x, z)
    grow = smooth(1.42, 1.2, lk + 0.3 * (fbm(x, 0, z, 0.06, 3, 21) - 0.5)) * smooth(0.5, 1.4, y) * smooth(0.6, 0.8, n[:, 1])
    town = smooth(70, 84, x) * smooth(332, 322, x) * smooth(26, 18, z) * smooth(-292, -282, z) * smooth(0.7, 0.85, n[:, 1])
    rock = smooth(0.72, 0.56, n[:, 1])
    s_ = (1 - rock)
    town = town * (1 - grow)
    return s_ * (1 - grow) * (1 - town), s_ * grow, rock, s_ * town


P.skin(weigh, 0.05)


def far(x, z):
    away = np.maximum(np.maximum(-215 - x, x - 345), np.maximum(-300 - z, z - 270))
    ridge = 1 - np.abs(2 * fbm(x, 0, z * 1.4, 0.0042, 4, 40) - 1)
    return height0(x, z) + smooth(10, 330, away) * 90 * np.maximum(ridge - 0.35, 0) ** 1.3


P.hills(far, (-1050, -1080, 1160, 1050), 14, weigh)

# ---- the road ------------------------------------------------------------------------------------
P.lay((3, on('camp', 10, 0), 20), (3, on('avenue', -40, 0), 6), (1, hall, 3), (1, (hall[1], launch), 3), (2, on('lake', 6, -6), 8), soft=3)
P.walls()
low = ([(-0.3, 0.75, 0.45, 0xE0B07C), (0.75, 0.95, 0.58, CREAM)], (6, 1.35, 0.4, 0xD29A68, GOLD))
rope = ([(0.72, 0.84, 0.07, 0xE8D0A0), (0.36, 0.46, 0.05, 0xE8D0A0)], (4, 1.2, 0.14, WOOD))
for sp in (on('avenue', 0, 0), on('gate', 0, -10), (S['steps'][0] + 6, roof0), (S['palace'][0] - 12, hall[0] - 2), (hall[1] + 2, launch - 1)):
    P.fence(sp, 0, *low)
P.fence((roof0, roof1), 0, [(-0.4, 0.95, 0.5, 0xEAC698), (0.95, 1.12, 0.62, 0xC88858)])
P.fence((land1, S['lake'][1]), 0, *rope), P.fence(on('camp', 0, 0), 0, *rope)
P.curb((RED, CREAM), skip=(souk, (roof0, roof1), hall, (S['lake'][0] - 20, S['lake'][0] + 10)))
for s_ in np.arange(S['steps'][0] + 14, roof0, 3.2):                                                       # broad shallow steps
    P.ribbon((s_, s_ + 0.34), -8.6, 8.6, 0x8A5A3A, 0.4) if False else P.blot(s_, 0, [(0, -8.7), (0.4, -8.7), (0.4, 8.7), (0, 8.7)], 0x7A4A30, 0.42)
for a, b, col in ((-3.4, 3.4, 0xB02A3A), (-3.0, -2.7, GOLD), (2.7, 3.0, GOLD)):                                # the carpet down the hall
    P.line((hall[0] - 6, launch - 12), (a + b) / 2, b - a, col, 0.95)
for s_ in np.arange(hall[0], launch - 14, 6):
    P.blot(s_, 0, [(-1.6, 0), (0, -1.2), (1.6, 0), (0, 1.2)], GOLD, 0.9, 0.04)
P.keep(3, 0.4)

for i in P.run(souk)[::3]:                                                                                 # nor in the market
    c.taken.append((L.pos[i][[0, 2]], L.right[i][[0, 2]], L.tan[i][[0, 2]], 9.4, 2.6))

# ---- the makings of a city ---------------------------------------------------------------------------


def arch_window(o, x, f, w, h, col=AMBER, rough=0.75, code=GLOW, trim=CREAM):
    """A pointed window, lit from inside."""
    q = [(-w, 0), (w, 0), (w, h * 0.6), (w * 0.62, h * 0.84), (0, h), (-w * 0.62, h * 0.84), (-w, h * 0.6)]
    P.m.face([o + x * a + UP * b + f * 0.05 for a, b in q], col, rough, code)
    P.m.box(o + f * 0.06 - UP * 0.1, (w * 1.35, 0.12, 0.14), trim, x, f)


def onion(p, r_, h, col, gold=True, sides=18, drum=None):
    """A dome that swells and comes to a point."""
    if drum:
        P.lathe(p - UP * drum, [(r_ * 0.86, 0), (r_ * 0.86, drum), (r_ * 0.98, drum + 0.1)], CREAM, sides, 0.8)
    prof = [(0.86, 0), (1.04, 0.14), (1.06, 0.28), (0.95, 0.44), (0.72, 0.6), (0.42, 0.74), (0.18, 0.87), (0.05, 1.0)]
    cols = col if isinstance(col, (list, tuple)) else [col]
    P.lathe(p, [(a * r_, b * h) for a, b in prof], cols, sides, 0.35)
    if gold:
        P.lathe(p + UP * h * 0.97, [(0.05 * r_ + 0.05, 0), (0.09 * r_ + 0.08, 0.05 * h), (0.02, 0.09 * h), (0.07 * r_ + 0.05, 0.13 * h), (0.02, 0.25 * h)], GOLD, 8, 0.25)


def awning(o, x, f, w, out, cols, drop=1.0):
    n = max(3, round(w * 1.6))
    for k in range(n):
        u0, u1 = (k / n * 2 - 1) * w, ((k + 1) / n * 2 - 1) * w
        q = [o + x * u0, o + x * u1, o + x * u1 + f * out - UP * drop, o + x * u0 + f * out - UP * drop]
        q = q if np.cross(q[1] - q[0], q[2] - q[0])[1] > 0 else q[::-1]
        P.m.face(q, cols[k % 2]), P.m.face(q[::-1], cols[k % 2], shade=[0.7] * 4)


def lantern(p, r_, col, drop=0.0):
    if drop:
        P.tube([p, p + UP * drop], 0.025, DARK, 3, caps=False)
    P.lathe(p, [(0.02, -r_ * 1.5), (r_ * 0.6, -r_ * 0.9), (r_, 0), (r_ * 0.55, r_ * 0.8)], col, 6, 0.95, GLOW)
    P.lathe(p, [(r_ * 0.66, r_ * 0.75), (r_ * 0.1, r_ * 1.5)], GOLD, 6, 0.4)


homes = 0


def home(p, x, f, w, d, h, col=None, deep=5.0, rich=True):
    """A mud-brick house. p: the middle of its footprint, on the ground; f: which way its door faces."""
    global homes
    homes += 1
    col = col or R.choice(CLAY)
    P.m.box(p + UP * (h - deep) / 2, (w, (h + deep) / 2, d), col, x, f, 0.95, foot=0.62)
    P.m.box(p + UP * (h + 0.25), (w + 0.18, 0.4, d + 0.18), tint(col, CREAM, 0.4), x, f, 0.95)
    kind = R.randrange(6)
    if kind == 0:
        onion(p + UP * (h + 0.6), min(w, d) * 0.62, min(w, d) * 0.95, R.choice((TEAL, CREAM, BLUE, 0xE8A04A)), True, 12)
    elif kind == 1:                                                                                       # an upper room
        P.m.box(p + UP * (h + 1.6) - f * d * 0.3, (w * 0.55, 1.6, d * 0.5), tint(col, CREAM, 0.2), x, f, 0.95)
        P.m.box(p + UP * (h + 3.3) - f * d * 0.3, (w * 0.62, 0.2, d * 0.56), CREAM, x, f, 0.95)
    elif kind == 2:                                                                                       # washing, or a shade
        awning(p + UP * (h + 3.4) - f * d * 0.5, x, f, w * 0.7, d, (R.choice(CLOTH), CREAM), 0.8)
        for a in (-1, 1):
            for b in (-0.5, 0.5):
                P.beam(p + x * a * w * 0.68 + f * d * b + UP * h, p + x * a * w * 0.68 + f * d * b + UP * (h + (3.4 if b < 0 else 2.6)), 0.07, WOOD)
    if not rich:
        for a in (-0.45, 0.45):
            if R.random() < 0.7:
                arch_window(p + f * d + x * a * w + UP * (h * 0.55), x, f, 0.5, 1.5)
        return
    m = p + f * d
    P.m.box(m + UP * 1.4 + f * 0.03, (1.0, 1.5, 0.08), R.choice((TEAL, BLUE, WOOD, 0x8A3A2A)), x, f)
    P.m.box(m + UP * 3.05, (1.3, 0.2, 0.2), CREAM, x, f)
    for lv in np.arange(4.4, h - 1.4, 3.3):
        for a in (-0.55, 0, 0.55) if w > 3.6 else (-0.45, 0.45):
            if R.random() < 0.72:
                arch_window(m + x * a * w + UP * lv, x, f, 0.55, 1.7)
            elif R.random() < 0.5:                                                                        # a wooden bay
                P.m.box(m + x * a * w + UP * (lv + 0.8) + f * 0.4, (0.9, 1.1, 0.5), WOOD, x, f), P.m.box(m + x * a * w + UP * (lv + 0.8) + f * 0.92, (0.6, 0.7, 0.05), AMBER, x, f, 0.4, GLOW)
    for u in np.linspace(-0.8, 0.8, 5):                                                                    # beam ends
        P.beam(m + x * u * w + UP * (h - 0.7) - f * 0.3, m + x * u * w + UP * (h - 0.7) + f * 0.55, 0.13, WOOD)
    if R.random() < 0.45:
        awning(m + UP * 3.9, x, f, w * 0.8, 2.0, (R.choice(CLOTH), CREAM), 0.9)


def street(span, sd, off=0.9, h=(6.5, 11), gap=0.3, size=(3.4, 5.2), deep=6):
    s_ = span[0]
    while s_ < span[1]:
        w, d = R.uniform(*size), R.uniform(3.4, 4.6)
        o, t, r = P.edge(s_ + w, sd, off + d)
        bend = abs(L.curv[P.i(s_ + w)]) * w * w / 2
        o = o + r * sd * bend
        f = -r * sd * [1, 0, 1]
        if c.fits(o, t, (w, d)):
            o[1] = min(o[1], max(P.y(o[0], o[2]), o[1] - 4))
            home(o, np.cross(UP, f), f, w, d, R.uniform(*h), None, deep)
        s_ += 2 * w + gap


# ---- the gate and the wall ----------------------------------------------------------------------------------
gq, gt, gr = P.spot(S['gate'][0] + 6)


def gate(x, y, z):
    d = d_box(np.abs(x) - 11, y - 11, z, (11.5, 13, 3.0), 0.2)
    d = np.minimum(d, d_box(x, y - 13, z, (15.5, 13.5, 3.8), 0.2))
    out = np.maximum(np.hypot(x, np.maximum(y - 8.6, -6.5)) - 12.2, -9 - y)                                   # a horseshoe
    out = np.minimum(out, np.maximum(np.abs(x) - 11.0, np.abs(y - 1) - 9))
    d = np.maximum(d, -out)
    rim = np.maximum(np.maximum(np.hypot(x, np.maximum(y - 8.6, -6.5)) - 14.2, -out + 0), np.abs(z) - 4.3)
    d = np.minimum(d, np.maximum(rim, -y + 3))
    tooth = np.maximum(np.abs((x + 1.5) % 3.0 - 1.5) - 0.85, 0)
    d = np.minimum(d, np.maximum(d_box(x, y - 27.4, z, (15.5, 1.3, 3.8)), tooth))
    return d


def gate_col(p, n):
    x, y, z = p.T
    out = np.tile(rgb(0xE2B27E), (len(p), 1))
    a = np.arctan2(y - 8.6, x)
    ring = (np.hypot(x, y - 8.6) < 14.4) & (np.abs(z) > 3.85) & (y > 2.6)
    out[ring] = np.where((np.floor(a * 7) % 2 == 0)[ring][:, None], rgb(TEAL), rgb(CREAM))
    out[(y > 26.0)] = rgb(CREAM)
    return out


P.sculpt(gq, (-24, -8, -5), (24, 30, 5), gate, gate_col, math.atan2(-gt[0], -gt[2]), 0.42, 0.85, adaptivity=0.004)
c.taken.append((gq[[0, 2]], gr[[0, 2]], gt[[0, 2]], 24, 5))


for e in (-1, 1):
    f_ = gt * e
    for u in np.arange(-14, 14.5, 2.0):
        o = gq + gr * u + UP * 24.2 + f_ * 3.85
        P.m.box(o, (0.95, 1.1, 0.1), (BLUE, TEAL)[int(round(u / 2)) % 2], gr, f_, 0.3), P.m.box(o + f_ * 0.12, (0.42, 0.42, 0.06), GOLD, norm(gr + UP), f_, 0.3)


def tower(o, r_, h, dome):
    P.lathe(o, [(r_ * 1.08, -8), (r_, 1), (r_ * 0.94, h * 0.72), (r_ * 1.12, h * 0.76), (r_ * 1.12, h * 0.86)], [0xC88858, 0xE2B27E, CREAM, 0xE2B27E], 20, 0.9)
    for a in np.arange(10) * 0.6283:
        d = np.array([math.cos(a), 0, math.sin(a)])
        P.m.box(o + d * r_ * 1.06 + UP * (h * 0.86 + 0.6), (0.7, 0.8, 0.4), CREAM, np.array([-d[2], 0, d[0]]), d)
        if int(a * 10) % 2 == 0:
            arch_window(o + d * r_ * 0.97 + UP * h * 0.42, np.cross(UP, d), d, 0.6, 2.2)
    onion(o + UP * h * 0.9, r_ * 0.92, r_ * 1.7, dome, True, 18)


for sg in (-1, 1):
    tower(gq + gr * sg * 25.5, 5.2, 27, [TEAL, TEAL, BLUE, TEAL])
    c.taken.append(((gq + gr * sg * 25.5)[[0, 2]], gr[[0, 2]], gt[[0, 2]], 6, 6))
    k = 0
    p = gq + gr * sg * 30
    while k < 8:                                                                                            # the wall goes off both ways
        q = p + gr * sg * 24
        lo = min(P.y(p[0], p[2]), P.y(q[0], q[2]))
        if lo < 1 or not c.fits((p + q) / 2, gt, (2, 11.5)):
            break
        m_ = (p + q) / 2
        P.m.box(m_ + UP * (4.5 - 2), (12.2, 8.5, 1.7), 0xDCA878, gr, gt, 0.95, foot=0.7)
        P.m.box(m_ + UP * 11.1, (12.2, 0.3, 2.0), CREAM, gr, gt)
        for u in np.arange(-11, 12, 2.75):
            P.m.box(m_ + gr * u + UP * 12, (0.8, 0.8, 1.7), 0xDCA878, gr, gt)
        c.taken.append((m_[[0, 2]], gr[[0, 2]], gt[[0, 2]], 12, 2.2))
        if c.fits(q + gr * sg * 3.5, gt, (3, 3)):
            tower(q + gr * sg * 3.5, 3.6, 17, CREAM if k % 2 else [GOLD])
        p = q + gr * sg * 7
        k += 1

# ---- the square and its fountain ---------------------------------------------------------------------------------
fs = S['gate'][0] + 54
P.island(fs, 0, 3.6)
q, t, r = P.spot(fs, 0)
P.lathe(q, [(3.7, -0.2), (3.8, 1.0), (3.3, 1.15), (3.2, 0.7), (0.1, 0.7)], [TEAL, CREAM, CREAM, 0x3AB8C8], 24, 0.3)
P.lathe(q, [(0.7, 0.6), (0.5, 2.4), (2.0, 3.0), (1.9, 3.15), (0.1, 3.0)], [CREAM, CREAM, GOLD, 0x3AB8C8], 18, 0.3)
P.lathe(q + UP * 3, [(0.3, 0), (0.25, 1.3), (1.0, 1.6), (0.1, 1.7)], [CREAM, CREAM, 0x3AB8C8], 12, 0.3)
for k in range(12):
    a = k * math.pi / 6
    d = np.array([math.cos(a), 0, math.sin(a)])
    P.tube([q + d * 1.9 + UP * 3.1, q + d * 2.4 + UP * 2.9, q + d * 2.8 + UP * 0.8], [0.09, 0.12, 0.16], 0xBFF4F8, 5, 0.3, GLOW, caps=False)
    if k % 2:
        P.tube([q + UP * 4.6 + d * 0.1, q + UP * 5.5 + d * 0.5, q + UP * 4.9 + d * 1.2, q + UP * 3.2 + d * 1.5], [0.08, 0.08, 0.1, 0.13], 0xBFF4F8, 5, 0.3, GLOW, caps=False)

# ---- the covered market -------------------------------------------------------------------------------------------------
BAY = 7.2
GOODS = 6
nb = int((souk[1] - souk[0]) / BAY)


def spice(p, r_, col): P.lathe(p, [(r_, 0), (r_ * 0.55, r_ * 0.7), (0.03, r_ * 1.35)], col, 10, 0.95)


def shop(o, x, f, w, kind):
    """What is for sale: x along the lane, f towards it, o on its floor just past the wall of the road."""
    b = o - f * 1.5
    if kind == 0:                                                                                               # spices
        for lv, dz in ((0.7, 0), (1.15, -0.9)):
            P.m.box(b + f * dz + UP * lv / 2, (w * 0.86, lv / 2, 0.5), WOOD, x, f)
            for u in np.linspace(-0.72, 0.72, 5):
                P.lathe(b + f * dz + x * u * w + UP * lv, [(0.5, 0), (0.55, 0.35)], 0xC8A070, 8, 0.9)
                spice(b + f * dz + x * u * w + UP * (lv + 0.3), 0.5, R.choice((0xE8A020, 0xC83A1E, 0xF0C840, 0x8A4A22, 0x9A2E4A, 0x5E8A3A, 0xE86A20)))
    elif kind == 1:                                                                                             # carpets
        for k, u in enumerate((-0.62, 0, 0.62)):
            h_ = b - f * 1.6 + x * u * w
            a_, b_ = R.sample(CLOTH, 2)
            for m_, (s0, s1), col in ((0, (0.95, 1.8), a_), (0.05, (0.75, 1.55), CREAM), (0.1, (0.6, 1.4), b_)):
                P.m.box(h_ + UP * 3.0 + f * m_, (s0, s1, 0.05), col, x, f, 0.95)
            P.m.box(h_ + UP * 3.0 + f * 0.17, (0.3, 0.3, 0.04), GOLD, norm(x + UP), f, 0.95)
        for k in range(5):
            e = b + x * (k / 4 * 1.3 - 0.65) * w + UP * 0.4
            P.tube([e - f * 1.0, e + f * 0.7], 0.42, R.choice(CLOTH), 10, 0.95), P.tube([e + f * 0.7, e + f * 0.73], 0.24, CREAM, 10, 0.95)
    elif kind == 2:                                                                                             # lamps
        P.m.box(b + UP * 0.45, (w * 0.86, 0.45, 0.6), WOOD, x, f)
        for k in range(9):
            lantern(b + x * R.uniform(-0.8, 0.8) * w + f * R.uniform(-1.3, 0.6) + UP * R.uniform(2.5, 4.6), R.uniform(0.2, 0.36), R.choice((AMBER, 0xFF6A3A, 0x3AD0C0, 0xE85AA0, 0x6A8AFF)), 0.8)
        for u in (-0.6, -0.1, 0.45):
            P.lathe(b + x * u * w + UP * 0.9, [(0.3, 0), (0.12, 0.2), (0.38, 0.5), (0.3, 0.9), (0.1, 1.1), (0.14, 1.5)], GOLD, 10, 0.25)
    elif kind == 3:                                                                                             # pots
        for k in range(10):
            r_ = R.uniform(0.3, 0.6)
            P.lathe(b + x * (k / 9 * 1.6 - 0.8) * w + f * R.uniform(-1, 0.6), [(r_ * 0.6, 0), (r_, r_ * 1.0), (r_ * 0.85, r_ * 1.9), (r_ * 0.4, r_ * 2.3), (r_ * 0.55, r_ * 2.6)], R.choice(([TEAL, CREAM, TEAL], [0xC86A3A], [BLUE, CREAM, BLUE], [0xE0A060, RED, 0xE0A060])), 10, 0.5)
    elif kind == 4:                                                                                             # fruit
        for lv, dz in ((0.7, 0.2), (1.3, -0.7)):
            P.m.box(b + f * dz + UP * lv / 2, (w * 0.86, lv / 2, 0.5), 0x9A6234, x, f)
            for u in np.linspace(-0.7, 0.7, 4):
                col = R.choice((0xE8842A, 0xE03A2A, 0xF2D040, 0x7AB03A, 0x7A3A8A))
                for k in range(8):
                    P.lathe(b + f * (dz + R.uniform(-0.3, 0.35)) + x * (u * w + R.uniform(-0.45, 0.45)) + UP * (lv + (0.25 if k > 5 else 0)), [(0.02, 0), (0.21, 0.18), (0.02, 0.4)], col, 6, 0.5)
    else:                                                                                                       # bolts of cloth hung to dry
        for k in range(6):
            u = k / 5 * 1.5 - 0.75
            P.m.box(b + x * u * w - f * (0.4 + 0.9 * (k % 2)) + UP * 3.2, (0.42, 1.7, 0.06), CLOTH[k % 7], x, f, 0.95)
        P.beam(b - x * w * 0.9 + UP * 4.9 - f * 0.4, b + x * w * 0.9 + UP * 4.9 - f * 0.4, 0.07, WOOD)


vault = [(-1, 0.55, 6.0), (-1, 0.3, 7.8), (-0.72, 0, 9.9), (-0.38, 0, 11.3), (0, 0, 12.0), (0.38, 0, 11.3), (0.72, 0, 9.9), (1, 0.3, 7.8), (1, 0.55, 6.0)]
for k in range(nb):
    s0 = souk[0] + k * BAY
    mid = s0 + BAY / 2
    q, t, r = P.spot(mid)
    open_ = k % 5 == 3
    if not open_:
        P.shell((s0 - 0.8, s0 + BAY + 0.8), vault, W)
        P.shell((s0 - 0.8, s0 + BAY + 0.8), [(a, b + 0.3, u + 0.45) for a, b, u in vault], None, [0xD29A68, 0xDCA878, 0xE8BC8C, 0xF0CCA0, 0xF0CCA0, 0xE8BC8C, 0xDCA878, 0xD29A68], out=True)
        for e in (s0, s0 + BAY):
            pts = [P.spot(e, f_ * L.wr[P.i(e)] + math.copysign(o_, f_) * (f_ != 0), up - 0.12)[0] for f_, o_, up in vault]
            P.striped(pts, 0.42, [CREAM, 0xC05A3A], 0.8, 0, 6)
        lantern(q + UP * 8.2, 0.75, (AMBER, 0xFF8A4A, 0x4AD8C8, 0xF070A8)[k % 4], 3.6)
    else:                                                                                                     # open to the sky, but for some cloth
        for j in range(4):
            u0, u1 = mid - BAY / 2 + j * BAY / 4, mid - BAY / 2 + (j + 0.8) * BAY / 4
            col = CLOTH[(k + j) % 7]
            for lat0, lat1 in zip(np.linspace(-9.4, 9.4, 7), np.linspace(-9.4, 9.4, 7)[1:]):
                y = lambda v: 9.6 - 1.6 * (1 - (v / 9.4) ** 2)
                f_ = [P.spot(u0, lat0, y(lat0))[0], P.spot(u1, lat0, y(lat0))[0], P.spot(u1, lat1, y(lat1))[0], P.spot(u0, lat1, y(lat1))[0]]
                f_ = f_ if np.cross(f_[1] - f_[0], f_[2] - f_[0])[1] > 0 else f_[::-1]
                P.m.face(f_, col, 0.95), P.m.face(f_[::-1], col, 0.35, GLOW)
    for sd in (-1, 1):
        o, t, r = P.edge(mid, sd, 0.35)
        f = -r * sd * [1, 0, 1]
        x = np.cross(UP, f)
        w = BAY / 2 * (1 + abs(L.curv[P.i(mid)]) * 10 * (1 if L.curv[P.i(mid)] * sd < 0 else -1)) + 0.1
        o = o - f * 0
        for sg in (-1, 1):                                                                                        # piers, with a lit arch between
            e = o + x * sg * w - f * 0.5
            P.m.box(e + UP * 3, (0.55, 3.4, 0.7), 0xD8A878, x, f, 0.95, foot=0.7), P.m.box(e + UP * 4.6, (0.7, 0.18, 0.85), CREAM, x, f)
        ar = [(u * (w - 0.5), 4.7 + 1.5 * (1 - abs(u) ** 1.6)) for u in np.linspace(-1, 1, 9)]
        for (a0, b0), (a1, b1) in zip(ar, ar[1:]):
            P.m.face([o + x * a0 + UP * b0, o + x * a1 + UP * b1, o + x * a1 + UP * 6.9, o + x * a0 + UP * 6.9], 0xD8A878, 0.95)
            P.m.face([o + x * a0 + UP * b0 - f * 1, o + x * a1 + UP * b1 - f * 1, o + x * a1 + UP * b1, o + x * a0 + UP * b0], CREAM, 0.95)
        if open_:
            P.m.box(o + UP * 8.0 - f * 0.4, (w, 1.2, 0.5), 0xD8A878, x, f)
        back = o - f * 4.2
        P.m.box(back + UP * 3, (w, 3.6, 0.2), R.choice((0xB86A44, 0xC88050, 0x9A5A5A, 0x5A7A88)), x, f, 0.95, foot=0.6)
        P.m.box(o - f * 2.1 + UP * 6.6, (w, 0.2, 2.3), 0x8A5A3A, x, f), P.m.box(o - f * 2.1 - UP * 0.05, (w, 0.14, 2.3), 0xA87050, x, f)
        for u in (-0.4, 0.4):
            arch_window(back + x * u * w + UP * 3.4 + f * 0.2, x, f, 0.5, 1.5, 0xFFC878, 0.7)
        shop(o - f * 0.2, x, f, w - 0.6, (k * 2 + (sd > 0) * 3 + k // 3) % GOODS)
        if (k + (sd > 0)) % 2:
            awning(o + UP * 4.6 + f * 0.05, x, f, w - 0.7, 0.55, (CLOTH[(k + sd) % 7], CREAM), 0.6)
        c.taken.append((o[[0, 2]] - f[[0, 2]] * 2.2, x[[0, 2]], f[[0, 2]], w, 2.6))
    if k % 2 == 0:
        P.lamp(q + UP * 6.5, 0xFFB868, 900_000, 20)

# ---- up the steps -----------------------------------------------------------------------------------------------------------
street((souk[0] - 58, souk[0] - 1), 1, 0.8, (8, 13)), street((S['gate'][0] + 14, souk[0] - 1), -1, 0.8, (8, 13))
for sd in (-1, 1):
    street((souk[1] + 1, roof0 - 2), sd, 0.9, (6, 11), deep=14)
for s_ in np.arange(souk[1] + 8, roof0 - 4, 13):                                                                # lanterns and flags over the climb
    a, b = P.edge(s_, -1, 1.2)[0] + UP * 7, P.edge(s_ + 5, 1, 1.2)[0] + UP * 7
    P.tube([mix(a, b, u) - UP * 4 * u * (1 - u) for u in np.linspace(0, 1, 7)], 0.04, DARK, 4)
    for j, u in enumerate((0.2, 0.4, 0.6, 0.8)):
        lantern(mix(a, b, u) - UP * (4 * u * (1 - u) + 0.6), 0.4, (AMBER, 0xFF7A4A, 0x4AD8C8, 0xF070A8)[(j + int(s_)) % 4], 0.5)

# ---- over the rooftops ----------------------------------------------------------------------------------------------------------
P.slab((roof0, roof1), 1.0, 0xEAC698, over=0.7)
for idx in P.solid_runs((roof0, roof1)):                                                                        # the houses the road runs over
    k = list(idx[::5])
    if k[-1] != idx[-1]:
        k = k[:-1] + [idx[-1]]
    for a, b in zip(k, k[1:]):
        col = R.choice(CLAY)
        for sd in (-1, 1):
            wa, wb = (L.wr if sd > 0 else L.wl)[a] + 0.35, (L.wr if sd > 0 else L.wl)[b] + 0.35
            pa, pb = L.pos[a] + L.right[a] * sd * wa, L.pos[b] + L.right[b] * sd * wb
            lo = min(P.y(pa[0], pa[2]), P.y(pb[0], pb[2])) - 2
            f = norm(L.right[a] + L.right[b]) * sd
            q = [np.array([pa[0], lo, pa[2]]), np.array([pb[0], lo, pb[2]]), pb - UP * 0.4, pa - UP * 0.4]
            q = q if np.cross(q[1] - q[0], q[2] - q[0]) @ f > 0 else q[::-1]
            P.m.face(q, col, 0.95, shade=[0.6 if v[1] < lo + 1 else 1 for v in q])
            x = np.cross(UP, f)
            m_ = (pa + pb) / 2
            for lv in np.arange(m_[1] - 3.2, lo + 3, -3.4):
                for u in (-1.8, 1.8):
                    if R.random() < 0.65:
                        arch_window(np.array([m_[0], lv, m_[2]]) + x * u + f * 0.05, x, f, 0.55, 1.7)
        c.taken.append((((L.pos[a] + L.pos[b]) / 2)[[0, 2]], L.right[a][[0, 2]], L.tan[a][[0, 2]], 10.2, 4))
    for e, sg in ((idx[0], -1), (idx[-1], 1)):
        a, b = L.pos[e] - L.right[e] * (L.wl[e] + 0.35), L.pos[e] + L.right[e] * (L.wr[e] + 0.35)
        lo = P.y(L.pos[e][0], L.pos[e][2]) - 2
        q = [np.array([a[0], lo, a[2]]), np.array([b[0], lo, b[2]]), b - UP * 0.4, a - UP * 0.4]
        q = q if np.cross(q[1] - q[0], q[2] - q[0]) @ L.tan[e] * sg > 0 else q[::-1]
        P.m.face(q, 0xD29A68, 0.95, shade=[0.6 if v[1] < lo + 1 else 1 for v in q])
for sp_ in ((roof0 + 14, j1 - 12), (j1 + 18, j2 - 12), (j2 + 18, roof1 - 4)):                                       # roofs alongside, level with the road or a little over
    for sd in (-1, 1):
        s_ = sp_[0]
        while s_ < sp_[1]:
            w, d = R.uniform(3.6, 5.4), R.uniform(4, 6)
            o, t, r = P.edge(s_ + w, sd, 1.6 + d)
            f = -r * sd * [1, 0, 1]
            g_ = P.y(o[0], o[2])
            if c.fits(o, t, (w, d)):
                top = o[1] + R.uniform(-2.4, 2.6)
                home(np.array([o[0], g_, o[2]]), np.cross(UP, f), f, w, d, top - g_, None, 3, False)
            s_ += 2 * w + R.uniform(0.6, 3)
for s_ in np.arange(roof0 + 8, roof1, 18):                                                                        # washing lines across
    if L.flags[P.i(s_)] & GAP or min(abs(s_ - j1), abs(s_ - j2), abs(s_ - j1 - 14), abs(s_ - j2 - 14)) < 9:
        continue
    a, b = P.edge(s_, -1, 1.0)[0], P.edge(s_ + 3, 1, 1.0)[0]
    for v in (a, b):
        P.tube([v - UP * 1, v + UP * 8.4], 0.13, WOOD, 6)
    a, b = a + UP * 8.2, b + UP * 8.2
    x = norm(b - a)
    P.tube([mix(a, b, u) - UP * 3 * u * (1 - u) for u in np.linspace(0, 1, 9)], 0.04, DARK, 4)
    f = np.cross(x, UP)
    for j, u in enumerate(np.linspace(0.12, 0.88, 7)):
        h_ = R.uniform(0.7, 1.3)
        P.m.box(mix(a, b, u) - UP * (3 * u * (1 - u) + h_), (R.uniform(0.6, 1.0), h_, 0.04), CLOTH[(j + int(s_)) % 7], x, f, 0.95)

# ---- the palace ------------------------------------------------------------------------------------------------------------------
hp = [(-1, 1.3, -0.5), (-1, 1.3, 7.5), (-1, 1.1, 10), (-0.74, 0, 13.4), (-0.36, 0, 15.6), (0, 0, 16.6), (0.36, 0, 15.6), (0.74, 0, 13.4), (1, 1.1, 10), (1, 1.3, 7.5), (1, 1.3, -0.5)]
P.shell(hall, hp, None, [0xF2E2C2, 0xE8D4AE, 0x1C5A78, 0x1E6E88, 0x247E92, 0x247E92, 0x1E6E88, 0x1C5A78, 0xE8D4AE, 0xF2E2C2], rough=0.6)
P.portal(hall[0], hp, 17, 22, None, 0xEAD2A8, 2.4), P.portal(hall[1], hp, 17, 22, None, 0xEAD2A8, 2.4)
q0, q1 = P.spot(hall[0])[0], P.spot(hall[1])[0]
for s_ in np.arange(hall[0] + 5, hall[1] - 2, 10):
    q, t, r = P.spot(s_)
    pts = [P.spot(s_, f_ * L.wr[P.i(s_)] + (math.copysign(o_, f_) if f_ else 0), up - 0.15)[0] for f_, o_, up in hp[1:-1]]
    P.striped(pts, 0.4, [GOLD, CREAM], 0.4, 0, 6)
    for sd in (-1, 1):
        o = P.edge(s_, sd, 0.75)[0]
        P.lathe(o, [(0.8, -0.2), (0.8, 0.6), (0.5, 0.9), (0.46, 6.2), (0.85, 7.4), (0.85, 7.8)], [GOLD, GOLD, 0x1E9A96, GOLD, CREAM], 14, 0.3)
        o, t, r = P.edge(s_ + 5, sd, 1.22)
        f = -r * sd
        x = np.cross(UP, f)
        if s_ + 5 < hall[1] - 2:
            for w_, h_, col, up in ((2.7, 7.0, TEAL, 0.4), (2.2, 6.2, GOLD, 0.7), (1.9, 5.7, 0x16406A, 0.9)):                          # niches in nested tiles
                arch_window(o + UP * up + f * (0.02 + (2.7 - w_) * 0.06), x, f, w_, h_, col, 0.35, 0, GOLD)
            arch_window(o + UP * 2.4 + f * 0.12, x, f, 0.8, 3.0, 0xFFC870, 0.7)
    lantern(q + UP * 9.4, 1.15, AMBER, 6.4)
    for j in range(8):
        a = j * math.pi / 4
        lantern(q + UP * 9.9 + (r * math.cos(a) + t * math.sin(a)) * 2.3, 0.3, (0xFF7A4A, 0x4AD8C8)[j % 2], 0.4)
    P.tube([q + UP * 10.5 + (r * math.cos(a) + t * math.sin(a)) * 2.3 for a in np.linspace(0, 2 * math.pi, 17)], 0.09, GOLD, 5, 0.3)
    P.lamp(q + UP * 8, 0xFFC080, 1_500_000, 24)
m_ = (q0 + q1) / 2
t = norm(q1 - q0)
r = np.cross(t, UP)
ln = np.linalg.norm(q1 - q0) / 2
for sg in (-1, 1):                                                                                                 # outside walls, wings and domes
    P.m.box(m_ + r * sg * 16.5 + UP * 8, (3.0, 12, ln), 0xF0DCB8, r, t, 0.9)
    P.m.box(m_ + r * sg * 14.8 + UP * 20.4, (5.0, 0.6, ln + 0.6), CREAM, r, t)
    for v in np.arange(-ln + 5, ln - 3, 7):
        arch_window(m_ + r * sg * 19.5 + t * v + UP * 3, np.cross(UP, r * sg), r * sg, 1.5, 6.5, AMBER, 0.6)
        arch_window(m_ + r * sg * 19.5 + t * v + UP * 12.5, np.cross(UP, r * sg), r * sg, 0.9, 3.2, AMBER, 0.6)
P.m.box(m_ + UP * 20.4, (12, 0.8, ln), 0xE8D0A4, r, t)
for sg in (-1, 1):
    for v in np.arange(-ln + 1, ln, 3.4):
        P.m.box(m_ + r * sg * 19.4 + t * v + UP * 21.6, (0.35, 1.0, 1.0), CREAM, r, t)
SKY = [TEAL, 0x1E9A96, 0x2AB0A8, TEAL, 0x1E9A96, 0x2AB0A8, TEAL]
onion(m_ + UP * 26, 15.5, 25, SKY, True, 32, 6.5)
for a in np.arange(16) * math.pi / 8:
    d = r * math.cos(a) + t * math.sin(a)
    arch_window(m_ + d * 13.42 + UP * 21.4, np.cross(UP, d), d, 1.1, 3.4, AMBER, 0.7)
for v in (-0.72, 0.72):
    for sg in (-1, 1):
        onion(m_ + r * sg * 12 + t * v * ln + UP * 23.4, 6.2, 10.5, [GOLD, 0xF8CE6A, GOLD], True, 20, 3)
for e, o_ in ((-1, q0), (1, q1)):                                                                                       # minarets, one at each corner
    for sg in (-1, 1):
        o = o_ + r * sg * 21.5 + t * e * 1
        P.lathe(o, [(3.0, -14), (2.8, 6), (2.5, 24), (3.6, 25.2), (3.6, 26.6), (2.1, 26.6), (2.0, 35), (2.9, 36), (2.9, 36.8)], [0xF0DCB8, 0xF0DCB8, TEAL, CREAM, CREAM, 0xF0DCB8, TEAL, CREAM], 18, 0.85)
        onion(o + UP * 36.8, 2.6, 5.4, SKY, True, 16)
        for h_ in (9, 16, 30):
            for a in np.arange(4) * math.pi / 2:
                d = r * math.cos(a) + t * math.sin(a)
                arch_window(o + d * (2.72 - 0.02 * h_ if h_ < 20 else 2.05) + UP * h_, np.cross(UP, d), d, 0.45, 1.6)
        c.taken.append((o[[0, 2]], r[[0, 2]], t[[0, 2]], 3.4, 3.4))
c.taken.append((m_[[0, 2]], r[[0, 2]], t[[0, 2]], 20, ln + 2))
for e, o_ in ((-1, q0), (1, q1)):                                                                                       # tilework round both doors
    f = t * e
    x = np.cross(UP, f)
    for u in np.arange(-16, 16.5, 2.0):
        col = (BLUE, TEAL)[int(round(u / 2)) % 2]
        P.m.box(o_ + x * u + UP * 19.6 + f * 1.3, (0.94, 1.1, 0.1), col, x, f, 0.3), P.m.box(o_ + x * u + UP * 19.6 + f * 1.42, (0.42, 0.42, 0.06), GOLD, norm(x + UP), f, 0.3)
    for sg in (-1, 1):
        for h_ in np.arange(1.5, 18, 2.2):
            P.m.box(o_ + x * sg * 14.4 + UP * h_ + f * 1.3, (0.9, 1.0, 0.1), (TEAL, BLUE)[int(h_) % 2], x, f, 0.3), P.m.box(o_ + x * sg * 14.4 + UP * h_ + f * 1.42, (0.4, 0.4, 0.06), GOLD, norm(x + UP), f, 0.3)

# ---- the genie of the lamp ----------------------------------------------------------------------------------------------------------
ls = S['lake'][0] + 78
q, t, r = P.spot(ls)
sea = np.array([q[0], 0, q[2]])
out = -r if lake(*(q - r * 30)[[0, 2]][:, None])[0] > lake(*(q + r * 30)[[0, 2]][:, None])[0] else r                       # away from the middle of the lake
lamp_ = q + out * 25 + UP * 1.5
x, f = -out, np.cross(-out, UP)
BRASS = [0xD8942A, GOLD, 0xF8C858, GOLD]
P.lathe(lamp_ - UP * 6, [(9, 0), (7.4, 2.6), (6.4, 4.2)], 0xC88858, 24, 0.9)
P.lathe(lamp_, [(6.2, -2), (6.4, -1.2), (3.6, 0.2), (3.0, 1.6), (6.5, 3.4), (10.0, 6.0), (10.6, 8.2), (8.8, 10.8), (5.2, 12.4), (4.6, 13), (5.0, 13.6), (3.4, 15.4), (1.2, 16.8), (0.8, 17.6), (1.6, 18.6), (0.1, 20)], BRASS, 30, 0.22)
for a in np.arange(12) * math.pi / 6:                                                                                    # set with stones
    d = x * math.cos(a) + f * math.sin(a)
    P.lathe(lamp_ + d * 10.45 + UP * 7.4, [(0.05, -0.8), (0.7, 0), (0.05, 0.8)], (RED, 0x2AB0E8, 0x3AC070)[int(round(a / 0.5236)) % 3], 8, 0.15)
P.tube([lamp_ - x * 8.4 + UP * 9.6, lamp_ - x * 14 + UP * 12.6, lamp_ - x * 17.4 + UP * 9, lamp_ - x * 15 + UP * 5, lamp_ - x * 9 + UP * 5], [1.2, 1.0, 1.0, 1.0, 1.2], GOLD, 12, 0.22)
tip = lamp_ + x * 38 + UP * 15.6
P.tube([lamp_ + x * 7 + UP * 6.4, lamp_ + x * 14 + UP * 8.4, lamp_ + x * 20 + UP * 13, lamp_ + x * 28 + UP * 15.6, tip], [4.2, 3.0, 2.2, 1.8, 2.1], GOLD, 16, 0.22)
P.tube([tip - x * 0.4, tip + x * 0.5], 2.5, 0xF8C858, 16, 0.22)
c.taken.append((lamp_[[0, 2]], x[[0, 2]], f[[0, 2]], 18, 11))
look = norm(-P.spot(ls - 26)[1] * [1, 0, 1])                                                                                  # towards whoever is on the way
gen = tip + x * 4 + UP * 4
smoke = [np.array(v, float) for v in ((0, -4, 0), (3.5, -2.5, 0), (4.6, 1.5, 0.5), (1.6, 5.2, 0.8), (-1.8, 8.6, 0.2), (0, 12.5, 0))]


def genie(X, Y, Zz):
    d = d_path(X, Y, Zz, [v * [1, 1, 1] for v in smoke[:3]], 1.7, 1.2)
    d = smin(d, d_path(X, Y, Zz, smoke[2:5], 2.6, 1.0), 1.6)
    d = smin(d, d_path(X, Y, Zz, smoke[4:], 3.4, 1.0), 1.8)
    d = smin(d, d_egg(X, Y - 17, Zz, (6.0, 5.6, 3.9)), 2.2)                                                                   # chest
    d = smin(d, d_rod(X, Y, Zz, (-5.2, 20, 0), (5.2, 20, 0), 2.6), 1.6)
    d = smin(d, d_rod(X, Y, Zz, (0, 20, 0.2), (0, 24, 0.5), 1.7), 0.8)
    head = d_egg(X, Y - 27.0, Zz - 0.6, (3.7, 4.1, 3.6))
    head = smin(head, d_egg(X, Y - 25.0, Zz - 1.9, (2.6, 1.9, 2.5)), 0.8)
    for sg in (-1, 1):
        head = np.minimum(head, d_egg(X - sg * 3.9, Y - 27, Zz - 0.2, (0.6, 1.4, 0.9)))
        d = smin(d, d_rod(X, Y, Zz, (sg * 6.6, 20, 0), (sg * 8.0, 15.4, 1.6), 2.1, 1.8), 0.7)                                        # arms folded
        d = smin(d, d_rod(X, Y, Zz, (sg * 8.0, 15.4, 1.6), (-sg * 2.2, 16.2 + sg * 0.7, 5.4), 1.7, 1.3), 0.5)
        d = smin(d, d_ball(X + sg * 3.0, Y - 16.3 - sg * 0.7, Zz - 5.4, 1.5), 0.3)
    d = smin(d, head, 0.5)
    d = np.minimum(d, d_egg(X, Y - 26.8, Zz - 4.5, (0.75, 1.0, 1.0)))
    return d


def genie_col(p, n):
    a, y, b = p.T
    u = smooth(-4, 18, y)[:, None]
    out = rgb(0xFFD0FF) * (1 - u) + rgb(0x7F8CFF) * u
    out = out * (0.92 + 0.16 * n[:, 1:2])
    for sg in (-1, 1):
        e = (b > 2.6) & (np.hypot((a - sg * 1.55) / 0.95, (y - 27.9) / 1.15) < 1)
        out[e] = rgb(0xFFFFFF)
        out[(b > 2.6) & (np.hypot(a - sg * 1.45, y - 27.8) < 0.55)] = rgb(0x241848)
        out[(b > 2.6) & (np.hypot(a - sg * 1.3, y - 28.05) < 0.2)] = rgb(0xFFFFFF)
        k = (a - sg * 1.6) / 1.3
        out[(b > 1.8) & (np.abs(k) < 1) & (np.abs(y - 29.75 + 0.4 * k * k - 0.25 * sg * k) < 0.28)] = rgb(0x241848)                      # eyebrows
        wr = np.hypot(np.hypot(a + sg * 1.2, 0), 0)
    m = (b > 2.2) & (np.abs(a) < 2.0) & (y < 25.5 + 0.12 * a * a) & (y > 24.3 + 0.38 * a * a)
    out[m] = rgb(0xFFFFFF)
    sash = (np.abs(y - 13.2) < 0.9)
    out[sash] = rgb(GOLD)
    return out


yaw = math.atan2(look[0], look[2])
P.sculpt(gen, (-13, -8, -8), (13, 33, 9), genie, genie_col, yaw, 0.42, 0.45, adaptivity=0.02, scale=1.12)
gx, gf = np.cross(UP, look), look
at = lambda a, y, b: gen + (gx * a + UP * y + gf * b) * 1.12
P.lathe(at(0, 29.6, 0.4), [(4.3, 0), (4.9, 1.0), (4.6, 2.2), (3.0, 3.4), (1.2, 4.0)], [CREAM, 0xFFFFFF, CREAM, 0xFFFFFF], 18, 0.8)       # a turban
P.lathe(at(0, 31.2, 4.7), [(0.05, -1.1), (0.95, 0), (0.05, 1.1)], RED, 8, 0.15)
P.tube([at(0, 32, 4.6), at(0, 35, 4.2), at(0, 38, 2.4)], [0.35, 0.9, 0.15], 0xFF7AB8, 8, 0.8)
for sg in (-1, 1):
    P.tube([at(sg * 4.2 + math.cos(a) * 0.2, 24.8 + math.sin(a) * 0.95, 0.2 + math.cos(a) * 0.95) for a in np.linspace(0, 6.283, 15)], 0.2, GOLD, 6, 0.25)
    P.tube([at(sg * 0.3, 25.7, 5.2), at(sg * 1.8, 25.5, 4.9), at(sg * 2.9, 26.3, 4.2)], [0.35, 0.28, 0.08], 0x241848, 7)
    P.tube([at(sg * 3.6 - sg * 5.4 * 0.0, 15.7 + sg * 0.6, 4.2), at(sg * 4.5, 15.6 + sg * 0.5, 3.7)], 2.0, GOLD, 14, 0.25)
P.lathe(at(0, 22.8, 2.4), [(0.05, -0.8), (0.6, 0.2), (0.7, 0.8)], 0x241848, 7)
for k in range(9):                                                                                                             # puffs round the spout
    a = k * 2.4
    P.lathe(tip + x * (1.5 + k * 0.45) + (UP * math.sin(a) + f * math.cos(a)) * (1.0 + k * 0.16), [(0.02, -1.3), (1.2, -0.6), (1.35, 0.3), (0.02, 1.4)], (0xF2C8FF, 0xD8A8F8)[k % 2], 8, 0.25, GLOW)
P.lamp(tip + UP * 8 + look * 8, 0xC090FF, 3_000_000, 40), P.lamp(lamp_ + UP * 10 + x * 16, 0xFFC060, 1_400_000, 26)

# ---- the camp in the dunes -------------------------------------------------------------------------------------------------------------


def tent(p, x, f, w, d, h, cols):
    """A long low tent with a wide open front."""
    n = 10
    for k in range(n):
        u0, u1 = (k / n * 2 - 1) * w, ((k + 1) / n * 2 - 1) * w
        s0, s1 = [0.86 + 0.14 * math.cos(u / w * math.pi * 3) for u in (u0, u1)]
        rows = [(d, 0.62), (0, 1.0), (-d, 0.35), (-d * 1.25, 0.0)]
        for (za, ha), (zb, hb) in zip(rows, rows[1:]):
            q = [p + x * u0 + f * za + UP * h * ha * s0, p + x * u1 + f * za + UP * h * ha * s1, p + x * u1 + f * zb + UP * h * hb * s1, p + x * u0 + f * zb + UP * h * hb * s0]
            q = q if np.cross(q[1] - q[0], q[2] - q[0])[1] > 0 else q[::-1]
            P.m.face(q, cols[k % 2], 0.95), P.m.face(q[::-1], cols[k % 2], 0.95, shade=[0.75] * 4)
    for u in np.linspace(-1, 1, 4):
        P.beam(p + x * u * w + f * d - UP * 0.4, p + x * u * w + f * d + UP * h * 0.62, 0.1, WOOD), P.beam(p + x * u * w - UP * 0.4, p + x * u * w + UP * h, 0.12, WOOD)
        a = p + x * u * w + f * d
        P.tube([a + UP * h * 0.6, a + f * 2.6 + UP * 0.05], 0.03, CREAM, 3)
    P.m.box(p + UP * 0.12, (w * 0.8, 0.06, d * 0.8), RED, x, f, 0.95), P.m.box(p + UP * 0.16, (w * 0.7, 0.05, d * 0.6), GOLD, x, f, 0.95), P.m.box(p + UP * 0.2, (w * 0.64, 0.04, d * 0.5), 0x8A2A3A, x, f, 0.95)
    for k in range(7):
        P.lathe(p + x * R.uniform(-0.7, 0.7) * w - f * R.uniform(0.1, 0.7) * d + UP * 0.15, [(0.3, 0), (0.7, 0.25), (0.3, 0.55), (0.02, 0.58)], CLOTH[k], 8, 0.95)
    for u in (-0.5, 0.5):
        lantern(p + x * u * w + UP * h * 0.72, 0.36, AMBER, 0.9)


for s_, sd, off, k in ((52, 1, 9, 0), (84, -1, 9, 1), (120, 1, 9, 2), (150, 1, 10, 3), (186, 1, 9, 4), (214, -1, 10, 0), (262, 1, 9, 1), (296, -1, 9, 2), (24, -1, 10, 3), (60, -1, 12, 4), (108, -1, 26, 0), (136, -1, 11, 2), (176, -1, 24, 3), (100, 1, 27, 4), (166, 1, 28, 1), (238, 1, 26, 0), (246, -1, 12, 4), (326, 1, 9, 3), (330, -1, 10, 0)):
    o, t, r = P.edge(S['camp'][0] + s_, sd, off)
    f = norm(-r * sd * [1, 0, 1])
    if c.fits(o, np.cross(UP, f), (7.5, 5.5)):
        o[1] = P.y(o[0], o[2])
        tent(o, np.cross(UP, f), f, 7, 3.8, 4.6, ((RED, CREAM), (0x3A2A3A, 0xE8D0A0), (TEAL, CREAM), (PLUM, GOLD), (0xE8702C, CREAM))[k])
        e = o + f * 6.6 + t * 9.5
        if c.fits(e, t, (1.2, 1.2)):                                                                                                   # a fire
            e[1] = P.y(e[0], e[2])
            for a in np.arange(7) * 0.9:
                P.lathe(e + np.array([math.cos(a), 0, math.sin(a)]) * 0.9, [(0.3, -0.1), (0.25, 0.25), (0.02, 0.32)], 0x8A7A6A, 6)
            for k_ in range(5):
                a = k_ * 1.26
                d = np.array([math.cos(a), 0, math.sin(a)])
                P.tube([e + d * 0.7, e + UP * 0.7], 0.1, WOOD, 5)
                P.lathe(e + d * 0.24 + UP * 0.2, [(0.05, 0), (0.28, 0.4), (0.02, 1.3 + 0.3 * (k_ % 2))], (0xFF9A2A, 0xFFD050, 0xFF6A1A)[k_ % 3], 6, 1.6, GLOW)
            P.lamp(e + UP * 1.6, 0xFF9A40, 500_000, 18)

for k in range(11):                                                                                                            # a caravan on its way in
    o, t, r = P.edge(S['camp'][0] + 60 + k * 9, 1, 46 + 5 * math.sin(k * 0.7))
    o[1] = P.y(o[0], o[2])
    if o[1] > 3 and c.fits(o, t, (1.6, 2.6)):
        c.prop('camel', o - UP * 0.1, turned(-t), 1.25)
for s_ in np.arange(S['camp'][0] + 14, S['camp'][1] - 70, 24):                                                                       # pennants on poles
    for sd in (-1, 1):
        o, t, r = P.edge(s_ + 6 * (sd > 0), sd, 1.4)
        P.tube([o - UP, o + UP * 8], 0.12, WOOD, 6), lantern(o + UP * 3.4 - r * sd * 0.5, 0.42, AMBER)
        col = CLOTH[int(s_ / 24) % 7]
        f_ = [o + UP * 7.9, o + UP * 5.9, o + UP * 6.5 + t * 3.6]
        P.m.face(f_, col), P.m.face(f_[::-1], col)

# ---- filling in -----------------------------------------------------------------------------------------------------------------------------
P.keep(3, 0.4)
n_ = 0
for x0 in np.arange(30, 332, 10.5):                                                                                     # the rest of the town
    for z0 in np.arange(-282, 24, 10.5):
        x_, z_ = x0 + R.uniform(-1.5, 1.5), z0 + R.uniform(-1.5, 1.5)
        y = P.y(x_, z_)
        inside = x_ > gq[0] + 9 if z_ > -66 else x_ > 30
        if not inside or y < 6 or y > 25 or lake(np.array([x_]), np.array([z_]))[0] < 1.22 or abs(P.y(x_ + 3, z_) - y) > 3 or abs(P.y(x_, z_ + 3) - y) > 3:
            continue
        w, d = R.uniform(3.6, 4.8), R.uniform(3.6, 4.8)
        fl = P.run((launch - 6, land1))
        if np.hypot(L.pos[fl, 0] - x_, L.pos[fl, 2] - z_).min() < 17 or R.random() < 0.08 or not c.fits((x_, y, z_), (1, 0, 0), (w, d)):
            continue
        f = [np.array(v, float) for v in ((1, 0, 0), (-1, 0, 0), (0, 0, 1), (0, 0, -1))][R.randrange(4)]
        roof = 99
        i, lat, al = L.nearest(np.array([x_]), np.array([z_]), P.all)
        h_ = R.uniform(6, 12)
        home(np.array([x_, y, z_]), np.cross(UP, f), f, w, d, h_, None, 4, np.hypot(L.pos[i[0], 0] - x_, L.pos[i[0], 2] - z_) < 22)
        n_ += 1
print('  town', n_, homes)
for sd in (-1, 1):                                                                                                       # palms down the avenue
    for s_ in np.arange(L.len - 34, L.len + S['gate'][0] - 10, 15):
        o, t, r = P.edge(s_, sd, 3.4)
        if c.fits(o, t, (1.2, 1.2)):
            c.prop('palm1', (o[0], P.y(o[0], o[2]) - 0.1, o[2]), R.uniform(0, 6), R.uniform(1.0, 1.25))
        o, t, r = P.edge(s_ + 7.5, sd, 1.6)
        P.tube([o - UP * 0.5, o + UP * 3.4], 0.13, WOOD, 6), lantern(o + UP * 4.0, 0.5, AMBER)
    P.row(['stall0', 'stall1', 'jars', 'stall2'], (L.len - 30, L.len + S['gate'][0] - 16), sd, 6.5, (2, 8), 1.1, 'in', 4)
for s_ in np.arange(S['lake'][0] + 8, S['lake'][1], 17):
    for sd in (-1, 1):
        o = P.edge(s_, sd, 0.4)[0]
        P.tube([o - UP * 3, o + UP * 3.0], 0.14, WOOD, 6), lantern(o + UP * 3.6, 0.45, (AMBER, 0xFF7A4A)[int(s_) % 2])
for _ in range(60):                                                                                                       # lanterns set afloat
    a, d_ = R.uniform(0, 6.28), R.uniform(0.05, 0.85)
    o = np.array([LK[0] + math.cos(a) * d_ * 128, 0.35, LK[1] + math.sin(a) * d_ * 84])
    if lake(o[[0]], o[[2]])[0] < 0.92 and c.fits(o, (1, 0, 0), (0.8, 0.8)) and P.y(o[0], o[2]) < -1:
        P.lathe(o, [(0.7, -0.3), (0.8, 0.05), (0.3, 0.1)], CREAM, 8), lantern(o + UP * 0.6, 0.45, R.choice((AMBER, 0xFF8A5A, 0xF078B0)))
P.scatter(['palm0', 'palm1'], 90, (20, -10, 338, 262), lambda x, y, z: y > 0.7 and lake(np.array([x]), np.array([z]))[0] < 1.4 and not (z < 24 and x > 80), (0.8, 1.3), 1.6, 2.5)
P.scatter(['palm0', 'palm1'], 30, (-205, -160, 60, 262), lambda x, y, z: y > 2, (0.8, 1.2), 1.6, 4)
P.scatter(['camel'], 16, (-200, -60, 60, 262), lambda x, y, z: y > 4, (1.0, 1.15), 2.4, 4)
P.scatter(['jars', 'jars', 'stall1'], 26, (84, -40, 300, 20), lambda x, y, z: 6 < y < 10, (0.8, 1.1), 1.4, 0.8)
P.scatter(['obelisk', 'column0', 'column1'], 8, (-205, -290, 30, 262), lambda x, y, z: y > 4, (0.9, 1.4), 2, 8)
for k in range(9):                                                                                                         # carpets out for the evening
    a = P.spot(L.len * (0.02 + 0.1 * k))[0] if k < 5 else P.spot(launch + 10 + (k - 5) * 26, 14 * (1 if k % 2 else -1))[0]
    c.prop('carpet', a + UP * (17 + 3 * (k % 3)), R.uniform(0, 6), 1.6, move=3, args=(12 + 3 * (k % 3), k * 1.3, 0.35 + 0.05 * (k % 4), 0))

# ---- what there is to do -------------------------------------------------------------------------------------------------------------------------
P.boxes(S['avenue'][0] + 72, -5.4, -1.8, 1.8, 5.4)
P.boxes(S['gate'][0] + 84, -6, 0, 6)
P.boxes(S['souk'][0] + 96, -4.6, 0, 4.6)
P.boxes(S['steps'][0] + 96, -4.6, 0, 4.6)
P.boxes(j1 + 32, -4.6, 0, 4.6)
P.boxes(hall[0] + 46, -4.8, 0, 4.8)
P.boxes(S['lake'][0] + 46, -5, 0, 5)
P.boxes(S['camp'][0] + 134, -5.2, 0, 5.2)
P.pads((S['avenue'][0] + 44, 4.6), (S['gate'][0] + 40, -8), (S['gate'][0] + 68, 8), (S['souk'][0] + 40, 0), (S['steps'][0] + 50, -4.4), (j2 + 24, 0), (hall[0] + 10, 0), (hall[1] - 8, 0), (S['lake'][0] + 90, 4.6), (S['camp'][0] + 60, -4.6), (S['camp'][0] + 220, 4.6))
P.kick(S['camp'][0] + 96, 4.6), P.kick(S['camp'][0] + 176, -4.8), P.kick(S['steps'][0] + 120, 4.4)
for s_, a, v in ((S['souk'][0] + 118, 0.6, 0.8), (S['camp'][0] + 40, 0.6, 0.7), (S['camp'][0] + 204, 0.6, 0.6), (S['steps'][0] + 26, 0.55, 0.8)):
    c.mark('mover', s_, a, v)
P.machine('spring', j2 + 40, -4.6, 1, 0, 2.5), P.machine('spring', j2 + 40, 4.6, 1, 0, 2.5)
P.zone('bog', (S['camp'][0] + 236, S['camp'][0] + 262), (-1.0, -0.3), 0.62)
P.save(0)
