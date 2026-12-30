"""Tranquility Base: past the habitats, through a garden under glass, down a lava tube full of crystals, from
crater to crater, up the rim to the mass driver, over the great dish and home under a waiting rocket.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from place import *

np.seterr(over='ignore')
Z = 0.96
P = Place('tranquility', [
    #  x     z     y    half  left   right
    (-62,    0, 10.0,  9.8,  11.,  11., 'base'),
    (0,      0, 10.0,  9.8,  11.,  11.),
    (56,     2, 10.0,  9.6,  10.6, 10.6),
    (100,    8, 10.0,  9.4,  10.4, 10.4, 'garden'),
    (140,    8, 10.2,  9.4,  10.4, 10.4),
    (176,   -8, 10.8,  9.4,  10.4, 10.4),
    (204,  -40, 10.0,  9.4,  10.4, 10.4),
    (222,  -78,  9.0,  9.0,  9.8,  9.8, 'tube'),
    (216, -122,  8.0,  9.0,  9.8,  9.8),
    (184, -152,  8.0,  9.0,  9.8,  9.8),
    (146, -176,  9.0,  9.0,  9.8,  9.8),
    (128, -212, 10.6,  9.0,  9.8,  9.8),
    (92,  -240, 12.6,  9.0,  10.6, 10.6, 'craters'),
    (44,  -248, 14.0,  9.0,  10.8, 10.8),
    (-10, -248, 15.4,  9.0,  10.8, 10.8),
    (-60, -240, 18.0,  9.0,  10.8, 10.8),
    (-112,-222, 23.0,  9.0,  10.6, 10.6, 'rim'),
    (-146,-186, 28.6,  9.2,  10.2, 10.2),
    (-140,-142, 33.6,  9.2,  10.,  10.),
    (-108,-106, 38.0,  9.2,  10.,  10., 'driver'),
    (-72,  -72, 41.0,  9.2,  10.,  10.),
    (-40,  -42, 41.0,  9.2,  10.,  10.),
    (20,    16, 28.0,  9.2,  10.,  10.),
    (72,    70, 11.6,  9.8,  11.,  11., 'yard'),
    (98,   108, 10.6,  9.8,  11.,  11.),
    (94,   154, 10.2,  9.8,  11.,  11.),
    (52,   184, 9.6,   9.6,  10.6, 10.6),
    (0,    190, 7.0,   9.4,  10.2, 10.2, 'pad'),
    (-56,  190, 6.0,   9.4,  10.2, 10.2),
    (-108, 186, 8.4,   9.6,  10.6, 10.6),
    (-156, 164, 10.6,  9.8,  11.,  11., 'plain'),
    (-184, 118, 11.0,  9.8,  11.,  11.),
    (-182,  66, 10.6,  9.8,  11.,  11.),
    (-156,  20, 10.0,  9.8,  11.,  11.),
    (-116,   1, 10.0,  9.8,  11.,  11.),
], ['space'], seed=22, zoom=Z)
L, S, c, R, on = P.L, P.S, P.c, P.R, P.on
WHITE, GREY, DARK, ORANGE, GOLD, CYAN, RED = 0xF0F2F6, 0xA8AEBA, 0x3A3F4C, 0xFF7A2A, 0xF0B840, 0x58D8FF, 0xD83A34
WARM = 0xFFD89A
W = (0, 1, 0)
P.flat(on('base', -40, 20))
tube = on('tube', 8, -10)
P.tunnel(tube, 13.0, 0.36, 2.2, 16)
glass = (S['garden'][0] + 2, S['garden'][0] + 104)
P.indoor(glass, 0.9, 10)
launch, land1 = S['driver'][0] + 88, S['yard'][0] - 2
P.flight(launch, land1, ((0.2, 3, 1.5), (0.45, -4, 2.2), (0.72, 3, 1.4)))
P.deck((S['driver'][0] + 8, launch))
j1, j2 = S['craters'][0] + 34, S['craters'][0] + 108
P.jump(j1, 24), P.jump(j2, 24)
trench = (S['pad'][0] + 18, S['pad'][0] + 86)
P.waves(on('plain', 30, -110), 1.5, 42)
P.camber(on('rim', 10, -10), 1.6, 2.0, 18)

DISH = np.array([-22 * Z, -96 * Z])
PITS = [(L.pos[P.i(j1 + 12), 0], L.pos[P.i(j1 + 12), 2], 25, 14, 3.0), (L.pos[P.i(j2 + 12), 0], L.pos[P.i(j2 + 12), 2], 25, 15, 3.0),
        (180, 60, 34, 10, 4), (-236, 90, 40, 12, 5), (40, 118, 24, 7, 3), (-60, 90, 34, 9, 4), (-210, -60, 44, 14, 5), (260, 130, 36, 10, 4), (-20, 246, 26, 8, 3), (170, -262, 30, 10, 4), (-250, 210, 30, 9, 4), (120, -60, 22, 7, 3)]
for _ in range(60):
    PITS.append((R.uniform(-290, 290), R.uniform(-320, 260), R.uniform(5, 13), 0, 0))
PITS = [(x, z, r, d or r * 0.3, h or r * 0.12) for x, z, r, d, h in PITS]


def height0(x, z):
    y = 10 + 7 * (fbm(x, 0, z, 0.012, 4, 5) - 0.45)
    d = np.hypot(x - DISH[0], z - DISH[1]) + 5 * (fbm(x, 0, z, 0.03, 3, 8) - 0.5)
    y = y + 20 * smooth(112, 66, d) * smooth(60, 10, z)
    y = mix(y, 40 - 44 * np.sqrt(np.maximum(1 - (d / 58) ** 2, 0)) if False else 6 + 24 * (np.minimum(d, 60) / 56) ** 2.2, smooth(64, 55, d))
    y = y + 15 * smooth(170, 60, np.hypot(x + 150 * Z, (z + 170 * Z)))
    for px, pz, r, dp, h in PITS:
        q = np.hypot(x - px, z - pz) / r
        y = y + np.where(q < 1, -dp * (1 - np.minimum(q, 1) ** 2.2) + h * np.minimum(q, 1) ** 6, h * np.exp(-((np.maximum(q, 1) - 1) * 3.2) ** 1.3))
    return np.maximum(y, -4)


ground = P.settle(height0, 34, 5, low=0.25, skip=[tube])


def height(x, z):
    y = ground(x, z)
    k = P.run((S['driver'][0] + 2, launch + 6))                                                          # the driver stands clear of the land
    d = np.sqrt((np.asarray(x)[..., None] - L.pos[k[::3], 0]) ** 2 + (np.asarray(z)[..., None] - L.pos[k[::3], 2]) ** 2)
    j = d.argmin(-1)
    for a in (j1 + 12, j2 + 12):                                                                              # craters to leap
        m_, t, r = P.spot(a)
        u, v = (x - m_[0]) * t[0] + (z - m_[2]) * t[2], (x - m_[0]) * r[0] + (z - m_[2]) * r[2]
        e = (u / 13.5) ** 2 + ((v + 4) / 40) ** 2
        y = y - 16 * np.clip(1 - e, 0, 1) ** 0.6
    return np.where(d.min(-1) < 14, np.minimum(y, L.pos[k[::3], 1][j] - 1.2), y)


g = P.land((-305, -9, -335), (300, 80, 275), height)
for s_ in np.arange(tube[0] + 14, tube[1] - 8, 26):                                                       # the hill the tube is under
    q, t, r = P.spot(s_)
    P.crag((q[0], q[2]), (36, 34), q[1] + 25 + 4 * math.sin(s_), rough=0.9, seed=int(s_) % 90, flare=0.32)
for x, z, a, b, t_, s_ in ((290, -30, 26, 60, 46, 1), (270, -260, 50, 36, 52, 2), (-60, -326, 90, 22, 42, 3), (-270, -180, 30, 60, 54, 4), (-280, 20, 22, 44, 34, 5), (270, 230, 40, 34, 40, 6), (90, 268, 60, 16, 28, 7)):
    P.crag((x, z), (a, b), t_, rough=1.0, seed=20 + s_, flare=0.4)
P.roads(slope=lambda s: 1.3 if S['rim'][0] - 20 < s < S['driver'][0] + 10 else 0.7, side=1.8, open_=0.5, cliffs=0.5)
gc = np.array([150 * Z, 0.0, -8 * Z])
GR = 51.0


def weigh(p, n, shade):
    x, y, z = p.T
    _, soil, rock, _ = P.wild(p, n, shade, (-99, -98), (0.7, 0.52))
    v = smooth(0.42, 0.62, fbm(x, y, z, 0.03, 3, 9))
    inn = (np.hypot(x - gc[0], z - gc[2]) < GR - 0.6)
    return soil * (1 - inn) * (1 - v), soil * (1 - inn) * v, rock * (1 - inn), inn * 1.0


P.skin(weigh, 0.06)


def far(x, z):
    away = np.maximum(np.maximum(-305 - x, x - 300), np.maximum(-335 - z, z - 275))
    r_ = 1 - np.abs(2 * fbm(x, 0, z, 0.005, 4, 40) - 1)
    return height0(x, z) + smooth(0, 330, away) * 150 * np.maximum(r_ - 0.4, 0) ** 1.2


P.hills(far, (-1100, -1130, 1100, 1070), 14, lambda p, n, s: weigh(p, n, s))

# ---- the road ------------------------------------------------------------------------------------
P.lay((3, (tube[0] + 6, S['rim'][0] + 10), 10), (1, glass, 3), (1, trench, 3), (2, on('rim', 10, 0), 6), (0, (S['driver'][0] + 8, launch), 2), (3, on('plain', 10, -90), 14), soft=3)
P.walls()
pipe = ([(0.45, 0.65, 0.12, WHITE), (0.95, 1.2, 0.14, ORANGE)], (5, 1.25, 0.16, GREY))
for sp in ((S['plain'][1] - 90, L.len + S['garden'][0] - 2), (glass[1] + 4, tube[0] - 2), (S['yard'][0] + 2, trench[0] - 4), (S['rim'][0], S['driver'][0] + 8), (trench[1] + 4, S['plain'][0] + 10)):
    P.fence(sp, 0, *pipe)
for sp in ((tube[1] + 2, j1 - 1), (j1 + 25, j2 - 1), (j2 + 25, S['rim'][0]), (S['plain'][0] + 10, S['plain'][1] - 90)):
    P.fence(sp, 0, [(0.6, 0.74, 0.08, ORANGE)], (6, 1.4, 0.12, WHITE, ORANGE))
P.curb((ORANGE, WHITE), skip=(tube, on('craters', 0, 0), (S['driver'][0], S['yard'][0] + 4), trench, (S['plain'][0] + 10, S['plain'][1] - 90)))
for sp in ((S['plain'][1] - 80, L.len + S['garden'][0]), on('yard', 4, 0), on('rim', 12, 0)):
    P.sides(sp, 0.55, 0.16, CYAN, 0.9)
P.line((L.len - 60, L.len + S['garden'][0]), 0, 0.2, CYAN, 0.8, 4, 5)
for lat in (-4.4, -2.9, 2.7, 4.3):                                                                          # wheel tracks across the plain
    P.line((S['plain'][0] + 12, S['plain'][1] - 90), lat, 0.7, 0x6A6874, 0.3, 0.5, 0.35)
P.keep(3, 0.5)
for i in P.run(glass)[::3]:
    c.taken.append((L.pos[i][[0, 2]], L.right[i][[0, 2]], L.tan[i][[0, 2]], 10.6, 2.6))

# ---- things people have put here ------------------------------------------------------------------------


def window(o, x, f, w, h, col=WARM):
    P.m.box(o, (w + 0.16, h + 0.16, 0.08), DARK, x, f, 0.4), P.m.box(o + f * 0.07, (w, h, 0.06), col, x, f, 0.75, GLOW)


def module(o, x, f, r_, ln, stripe=ORANGE):
    """A living module: a tin on its side, half sunk in the dust. x: along it."""
    n = 18
    prof = [(-ln, r_ * 0.62), (-ln + r_ * 0.35, r_ * 0.94), (-ln + r_ * 0.7, r_), (-ln * 0.4, r_), (-ln * 0.32, r_), (ln * 0.32, r_), (ln * 0.4, r_), (ln - r_ * 0.7, r_), (ln - r_ * 0.35, r_ * 0.94), (ln, r_ * 0.62)]
    cols = [GREY, WHITE, WHITE, stripe, WHITE, stripe, WHITE, WHITE, GREY]
    a = np.linspace(0, 2 * math.pi, n + 1)
    c0 = o + UP * r_ * 0.62
    for ((v0, r0), (v1, r1)), col in zip(zip(prof, prof[1:]), cols):
        d = UP * np.sin(a)[:, None] + f * np.cos(a)[:, None]
        p_ = np.concatenate([c0 + x * v0 + d * r0, c0 + x * v1 + d * r1])
        nn = norm(d + x * (r0 - r1) / max(v1 - v0, 0.1))
        C = np.ones((len(p_), 4))
        C[:, :3] = rgb(col)
        i = np.arange(n)
        t_ = np.concatenate([np.stack([i, i + 1, i + n + 1], 1), np.stack([i + 1, i + n + 2, i + n + 1], 1)])
        e = p_[t_[0]]
        if np.cross(e[1] - e[0], e[2] - e[0]) @ d[0] < 0:
            t_ = t_[:, ::-1]
        P.m.add(p_, np.concatenate([nn, nn]), C, (0.45, 0), t_)
    for sg in (-1, 1):
        q = [c0 + x * sg * ln + (UP * math.sin(b) + f * math.cos(b)) * r_ * 0.62 for b in a[:-1]]
        P.m.face(q if np.cross(q[1] - q[0], q[2] - q[0]) @ x * sg > 0 else q[::-1], GREY, 0.5)
    for u in np.linspace(-0.62, 0.62, max(2, int(ln / 2.4))):
        window(c0 + x * u * ln + f * r_ * 1.0 + UP * r_ * 0.1, x, f, 0.62, 0.5)
    P.m.box(c0 + UP * r_ * 1.04, (ln * 0.3, 0.18, r_ * 0.3), DARK, x, f), P.tube([c0 + x * ln * 0.6 + UP * r_ * 0.9, c0 + x * ln * 0.6 + UP * (r_ + 3)], 0.07, GREY, 5), P.lathe(c0 + x * ln * 0.6 + UP * (r_ + 3), [(0.02, -0.2), (0.22, 0), (0.02, 0.2)], RED, 6, 1.4, GLOW)


def igloo(o, r_, col=WHITE, band=ORANGE):
    """A round house with a ring of windows and a lit crown."""
    pr = [(r_ * math.cos(b), r_ * 0.86 * math.sin(b)) for b in np.linspace(0, math.pi / 2 - 0.12, 8)]
    P.lathe(o - UP * 1, [(r_ * 1.04, 0), (r_ * 1.04, 1.4), (r_, 1.6)], [GREY], 28, 0.5)
    P.lathe(o, pr, [col, col, band, col, col, col, GREY], 28, 0.42)
    P.lathe(o + UP * r_ * 0.85, [(r_ * 0.14, 0), (r_ * 0.12, 0.5), (0.02, 0.7)], CYAN, 12, 0.9, GLOW)
    for a in np.arange(10) * 0.6283:
        d = np.array([math.cos(a), 0, math.sin(a)])
        window(o + d * r_ * 0.965 + UP * r_ * 0.26, np.cross(UP, d), norm(d + UP * 0.25), r_ * 0.13, r_ * 0.075)


def link(a, b, r_=1.5):
    P.tube([a, b], r_, WHITE, 14, 0.45)
    n = max(2, int(np.linalg.norm(b - a) / 2.2))
    for k in range(n + 1):
        P.tube([mix(a, b, k / n) - norm(b - a) * 0.2, mix(a, b, k / n) + norm(b - a) * 0.2], r_ + 0.14, GREY, 14, 0.5)


def person(p, f, suit=WHITE, k=1.0):
    x = np.cross(UP, f)
    for sg in (-1, 1):
        P.lathe(p + x * sg * 0.24 * k, [(0.24 * k, 0), (0.2 * k, 0.75 * k)], suit, 7, 0.8)
        P.tube([p + x * sg * 0.42 * k + UP * 1.35 * k, p + x * sg * (0.8 + 0.1 * R.random()) * k + UP * R.uniform(1.2, 2.1) * k], 0.13 * k, suit, 6)
    P.lathe(p + UP * 0.7 * k, [(0.4 * k, 0), (0.46 * k, 0.5 * k), (0.3 * k, 0.85 * k)], [suit, R.choice((ORANGE, CYAN, RED, GOLD))], 9, 0.8)
    P.lathe(p + UP * 1.5 * k, [(0.1 * k, 0), (0.38 * k, 0.25 * k), (0.4 * k, 0.45 * k), (0.02, 0.8 * k)], suit, 9, 0.6)
    P.m.box(p + UP * 1.9 * k + f * 0.33 * k, (0.27 * k, 0.2 * k, 0.1 * k), GOLD, x, f, 0.1), P.m.box(p + UP * 1.15 * k - f * 0.45 * k, (0.34 * k, 0.45 * k, 0.16 * k), GREY, x, f)


base = (S['plain'][1] - 78, L.len + S['garden'][0] - 14)
for sd in (-1, 1):
    s_, k = base[0], 0
    last = None
    while s_ < base[1]:
        big_ = k % 3 == 1
        r_ = R.uniform(7.5, 9) if big_ else 3.7
        half = r_ if big_ else R.uniform(7, 9)
        o, t, r = P.edge(s_ + half, sd, (r_ if big_ else 3.7) + 5.5)
        f = -r * sd * [1, 0, 1]
        if c.fits(o, t, (half + 0.6, r_ + 0.6)):
            o[1] = P.y(o[0], o[2])
            if big_:
                igloo(o, r_, WHITE, (ORANGE, CYAN, RED)[k % 3])
            else:
                module(o, t, f, 3.7, half, (ORANGE, CYAN, GOLD)[k % 3])
            if last is not None and np.linalg.norm(o - last[0]) < 34:
                d = norm(o - last[0])
                link(last[0] + d * (last[1] - 0.8) + UP * 1.6, o - d * (half - 0.8) + UP * 1.6)
            last = (o, half)
            for j in range(3):                                                                                          # neighbours out to watch
                e = P.edge(s_ + R.uniform(0, 2 * half), sd, R.uniform(1.2, 3.4))[0]
                if c.fits(e, t, (0.6, 0.6)):
                    e[1] = P.y(e[0], e[2])
                    person(e, f, R.choice((WHITE, ORANGE, 0xE8E0D0)), 1.15)
        s_ += 2 * half + 4.5
        k += 1
for s_ in np.arange(base[0] + 6, base[1] + 6, 24):                                                                           # lights that arch over the road
    P.arcs((s_, s_ + 0.5), 5, 10.5, 0.28, [WHITE], 0.9, 18, power=0.72)
    a = P.spot(s_, 0, 9.6)[0]
    P.m.box(a, (3.2, 0.12, 0.3), CYAN, P.spot(s_)[2], P.spot(s_)[1], 1.2, GLOW)
for x, z in ((20, 40), (-30, 34), (-70, 40), (-24, -34), (60, -40)):                                                          # landing pads
    x, z = x * Z, z * Z
    y = P.y(x, z)
    if c.fits((x, y, z), (1, 0, 0), (9, 9)):
        P.lathe((x, y - 1.6, z), [(9.4, 0), (9.0, 2.2), (0.1, 2.2)], [GREY, 0x5A6070], 28, 0.6)
        P.lathe((x, y + 0.62, z), [(8.2, 0), (7.4, 0.02)], GOLD, 28, 0.7), P.lathe((x, y + 0.63, z), [(4.4, 0), (3.9, 0.02)], WHITE, 28, 0.7)
        for a in np.arange(8) * math.pi / 4:
            P.m.box((x + 8.7 * math.cos(a), y + 0.75, z + 8.7 * math.sin(a)), (0.2, 0.16, 0.2), RED if int(a * 4) % 2 else CYAN, rough=1.3, code=GLOW)
        if R.random() < 0.8:
            c.prop('lander', (x, y + 0.6, z), R.uniform(0, 6), 1.35)

# ---- the garden ------------------------------------------------------------------------------------------------
gy = P.y(gc[0], gc[2])
phi = (1 + 5 ** 0.5) / 2
V = [norm(np.array(v, float)) for v in ((-1, phi, 0), (1, phi, 0), (-1, -phi, 0), (1, -phi, 0), (0, -1, phi), (0, 1, phi), (0, -1, -phi), (0, 1, -phi), (phi, 0, -1), (phi, 0, 1), (-phi, 0, -1), (-phi, 0, 1))]
F = [(0, 11, 5), (0, 5, 1), (0, 1, 7), (0, 7, 10), (0, 10, 11), (1, 5, 9), (5, 11, 4), (11, 10, 2), (10, 7, 6), (7, 1, 8), (3, 9, 4), (3, 4, 2), (3, 2, 6), (3, 6, 8), (3, 8, 9), (4, 9, 5), (2, 4, 11), (6, 2, 10), (8, 6, 7), (9, 8, 1)]
for _ in range(2):
    mid_ = {}

    def half_(a, b):
        k = (min(a, b), max(a, b))
        if k not in mid_:
            V.append(norm(V[a] + V[b]))
            mid_[k] = len(V) - 1
        return mid_[k]
    F = [t for a, b, d in F for t in ((a, half_(a, b), half_(a, d)), (b, half_(b, d), half_(a, b)), (d, half_(a, d), half_(b, d)), (half_(a, b), half_(b, d), half_(a, d)))]
OC = gc + UP * (gy - 4)
high = 0.80


def onto(v): return OC + np.array([v[0] * GR, max(v[1], -0.02) * GR * high + 4 * (v[1] > -0.02), v[2] * GR])


mouth = [P.spot(glass[0] + 3)[0], P.spot(glass[1] - 1)[0]]
edges = {tuple(sorted(e)) for a, b, d in F for e in ((a, b), (b, d), (a, d))}
nb = 0
for a, b in edges:
    if V[a][1] < -0.05 and V[b][1] < -0.05:
        continue
    p_, q_ = onto(V[a]), onto(V[b])
    m_ = (p_ + q_) / 2
    if any(np.hypot(*(m_ - o)[[0, 2]]) < 13.5 and m_[1] < o[1] + 12.5 for o in mouth) or V[a][1] < -0.05 or V[b][1] < -0.05:
        continue
    P.beam(p_, q_, 0.34, WHITE, 0.4)
    nb += 1
for v in V:
    if v[1] > -0.05:
        p_ = onto(v)
        if not any(np.hypot(*(p_ - o)[[0, 2]]) < 13.5 and p_[1] < o[1] + 12.5 for o in mouth):
            P.lathe(p_ - UP * 0.6, [(0.05, 0), (0.75, 0.6), (0.05, 1.2)], CYAN, 8, 0.9, GLOW)
for k, (a, b, d) in enumerate(F):                                                                                  # a few panes catch the light
    m_ = norm(V[a] + V[b] + V[d])
    if m_[1] > 0.12 and k % 9 == 0:
        q = [onto(V[a]) * 0.999 + OC * 0.001, onto(V[b]), onto(V[d])]
        P.m.face(q, 0xBFE8FF, 0.08), P.m.face(q[::-1], 0xBFE8FF, 0.08)
print('  struts', nb)
for a in np.arange(72) * 2 * math.pi / 72:                                                                               # its footing
    d0, d1 = [np.array([math.cos(b), 0, math.sin(b)]) for b in (a, a + 2 * math.pi / 72)]
    p_ = gc + (d0 + d1) / 2 * GR
    if min(np.hypot(*(p_ - o)[[0, 2]]) for o in mouth) > 12.8:
        P.m.box(np.array([p_[0], gy + 0.4, p_[2]]), (GR * 0.046, 2.6, 0.9), GREY, d1 - d0, d0 + d1, 0.5)
ring_ = [(-1, 0.8, -0.6), (-1, 0.8, 6.0), (-0.9, 0.4, 8.8), (-0.55, 0, 11.0), (0, 0, 11.8), (0.55, 0, 11.0), (0.9, 0.4, 8.8), (1, 0.8, 6.0), (1, 0.8, -0.6)]
for s0 in (glass[0] - 5, glass[1] - 7):                                                                                   # the air locks
    P.shell((s0, s0 + 12), ring_, None, [WHITE, WHITE, GREY, WHITE, WHITE, GREY, WHITE, WHITE], rough=0.5, ribs=(3, 0.3, ORANGE))
    P.shell((s0, s0 + 12), [(a, b + 0.5, u + 0.6) for a, b, u in ring_], None, [WHITE, WHITE, GREY, WHITE, WHITE, GREY, WHITE, WHITE], rough=0.5, out=True)
    for e in (s0, s0 + 12):
        P.portal(e, ring_, 13.5, 14.2, None, 0xD8DCE4, 1.6)
        q, t, r = P.spot(e)
        for sg in (-1, 1):
            for j in range(-6, 7):
                P.m.box(q + UP * 13.1 + r * j * 1.9 + t * sg * 0.86, (0.9, 0.6, 0.06), (ORANGE, DARK)[j % 2], r + UP * 0.5, t * sg)
        pts = [P.spot(e, a * L.wr[P.i(e)] + (math.copysign(b, a) if a else 0), u)[0] for a, b, u in ring_[1:-1]]
        for u, v in zip(pts, pts[1:]):
            P.beam(u, v, 0.18, CYAN, 1.3, GLOW)
n_ = 0
for _ in range(900):                                                                                                         # a small wood
    a, d_ = R.uniform(0, 6.28), GR * math.sqrt(R.random()) * 0.92
    x, z = gc[0] + math.cos(a) * d_, gc[2] + math.sin(a) * d_
    if not c.fits((x, 0, z), (1, 0, 0), (1.9, 1.9)):
        continue
    h_ = min(R.uniform(7, 14), 0.8 * GR * high * math.sqrt(max(1 - (d_ / GR) ** 2, 0)) + 2)
    P.leafy(x, z, h_, R.choice((0x4AA84A, 0x6CC050, 0x3A9A5A, 0xF08AB8, 0x8ACC4A)), 0x8A6A4A)
    c.taken.append((np.array([x, z]), np.array([1, 0]), np.array([0, 1]), 1.9, 1.9))
    n_ += 1
    if n_ > 74:
        break
for _ in range(420):
    a, d_ = R.uniform(0, 6.28), GR * math.sqrt(R.random()) * 0.94
    x, z = gc[0] + math.cos(a) * d_, gc[2] + math.sin(a) * d_
    if c.fits((x, 0, z), (1, 0, 0), (0.4, 0.4)):
        y = P.y(x, z)
        k_ = R.uniform(0.5, 1.0)
        if R.random() < 0.6:
            P.lathe((x, y - 0.1, z), [(0.05, 0), (0.05, 0.5 * k_), (0.42 * k_, 0.8 * k_), (0.05, 0.95 * k_)], [0x4AA84A, 0x4AA84A, R.choice((0xFFD23F, 0xFF6F91, 0xFFFFFF, 0xB98CFF, ORANGE))], 6, 0.8)
        else:
            P.lathe((x, y - 0.3, z), [(0.5 * k_, 0), (1.0 * k_, 0.5 * k_), (0.05, 1.3 * k_)], (0x5AB04A, 0x3E9450)[n_ % 2], 7, 0.9)
P.lamp(gc + UP * (gy + 24), 0xFFF4D8, 9_000_000, 70)
for s_ in np.arange(glass[0] + 12, glass[1] - 10, 13):
    for sd in (-1, 1):
        o = P.edge(s_, sd, 0.4)[0]
        P.m.box(o + UP * 0.5, (0.9, 0.9, 3.2), WHITE, P.spot(s_)[2], P.spot(s_)[1], 0.5)
        P.lathe(o + UP * 1.3, [(0.8, 0), (1.0, 0.4), (0.05, 1.3)], R.choice((0xFF6F91, 0xFFD23F, 0x5AB04A)), 8, 0.9)

# ---- the lava tube -------------------------------------------------------------------------------------------------------
CRY = (0x58E0FF, 0x9A7CFF, 0x58E0FF, 0xFF8AE0)


def crystal(o, d, h, r_, col):
    d = norm(d)
    P.tube([o - d * 0.5, o + d * h * 0.72, o + d * h], [r_, r_ * 0.8, 0.03], col, 6, 0.55, GLOW)


for s_ in np.arange(tube[0] + 8, tube[1] - 3, 5.2):
    for sd in (-1, 1):
        o, t, r = P.edge(s_ + R.uniform(-1, 1), sd, R.uniform(0.5, 1.2))
        col = CRY[int(s_ / 24) % 4]
        if R.random() < 0.72:
            for k in range(R.randrange(3, 6)):
                crystal(o + t * R.uniform(-1.2, 1.2) - UP * 0.4, UP + r * sd * R.uniform(-0.55, 0.15) + t * R.uniform(-0.5, 0.5), R.uniform(1.4, 4.6), R.uniform(0.22, 0.5), col)
        if R.random() < 0.6:
            q = P.spot(s_, R.uniform(-6, 6), 12.6)[0]
            for k in range(3):
                crystal(q + t * R.uniform(-1, 1) + r * R.uniform(-1, 1), -UP + r * R.uniform(-0.4, 0.4), R.uniform(1.2, 3), R.uniform(0.2, 0.4), col)
for k, s_ in enumerate(np.arange(tube[0] + 12, tube[1], 17)):
    P.lamp(P.spot(s_)[0] + UP * 5, CRY[int(s_ / 24) % 4], 1_300_000, 22)
ts = P.L.within(*tube)
for sd, off in ((1, 0),):                                                                                                      # a drilling machine parked at the mouth
    q, t, r = P.spot(tube[0] - 3)
    o, t, r = P.edge(tube[0] - 12, 1, 8)
    if c.fits(o, t, (5, 9)):
        o[1] = P.y(o[0], o[2])
        for e in (-1, 1):
            P.m.box(o + r * e * 3.1 + UP * 1.0, (0.9, 1.0, 6), DARK, r, t), P.m.box(o + r * e * 3.1 + UP * 1.0, (1.0, 0.7, 5), GREY, r, t)
        P.tube([o + UP * 3.6 - t * 6, o + UP * 3.6 + t * 4], 2.9, GOLD, 18, 0.4), P.tube([o + UP * 3.6 + t * 3.8, o + UP * 3.6 + t * 4.6], 3.2, DARK, 18)
        for k in range(6):
            P.tube([o + UP * 3.6 + t * (4.6 + k * 1.1), o + UP * 3.6 + t * (5.8 + k * 1.1)], [3.0 - k * 0.5, 2.7 - k * 0.5], (GREY, 0x6A7080)[k % 2], 12, 0.3)
        window(o + UP * 5.4 - t * 6.1, r, -t, 1.4, 0.7)

# ---- up on the driver ---------------------------------------------------------------------------------------------------------
drv = (S['driver'][0] + 6, launch - 1)
P.slab((S['driver'][0] + 8, launch), 1.8, 0xD8DCE4, GREY, 0.9, 0.5)
P.trestle((S['driver'][0] + 14, launch), WHITE, 9, 0.42, brace=8)
P.fence((S['driver'][0] + 8, launch - 1), 0, [(-0.2, 0.9, 0.45, WHITE), (0.9, 1.1, 0.5, ORANGE)])
for k, s_ in enumerate(np.arange(drv[0], drv[1] + 1, 9.2)):                                                                      # hoops that hurl you
    pts = [P.spot(s_, 12.6 * math.cos(a), 5.6 + 9.6 * math.sin(a))[0] for a in np.linspace(-0.62, math.pi + 0.62, 25)]
    P.tube(pts, 0.85, WHITE, 8, 0.4)
    inn = [P.spot(s_, 11.6 * math.cos(a), 5.6 + 8.6 * math.sin(a))[0] for a in np.linspace(-0.55, math.pi + 0.55, 25)]
    P.tube(inn, 0.22, CYAN if k % 2 else ORANGE, 6, 1.5, GLOW)
    for a in (0.0, math.pi / 4, math.pi / 2, 3 * math.pi / 4, math.pi):
        o = P.spot(s_, 12.8 * math.cos(a), 5.6 + 9.8 * math.sin(a))[0]
        P.m.box(o, (1.3, 1.3, 1.1), GREY, P.spot(s_)[2], P.spot(s_)[1], 0.4), P.m.box(o, (0.7, 1.4, 1.2), ORANGE, P.spot(s_)[2], P.spot(s_)[1], 0.4)
for sd in (-1, 1):
    for s0 in np.arange(drv[0], drv[1] - 6, 9.2):
        P.beam(P.spot(s0, sd * 12.4, 7)[0], P.spot(s0 + 9.2, sd * 12.4, 7)[0], 0.3, GREY)
    P.line((S['driver'][0] + 10, launch - 12), sd * 7.6, 0.4, CYAN, 0.95), P.line((S['driver'][0] + 10, launch - 12), sd * 2.4, 0.25, CYAN, 0.8)
P.zone('belt', (S['driver'][0] + 14, launch - 22), (-1, 1), 9.0)

# ---- the great dish --------------------------------------------------------------------------------------------------------------
do = np.array([DISH[0], 0, DISH[1]])
RD = 47.0
fy = P.y(DISH[0], DISH[1]) + 2.6
rings = np.linspace(0, 1, 9)
prof = [(max(u, 0.02) * RD, fy + 20 * u ** 2) for u in rings]
P.lathe(do, prof[:], [0xE4E8EE, 0xD0D6E0], 48, 0.35)
P.lathe(do, [(r_, y - 0.5) for r_, y in prof[::-1]], [0x8A92A2], 48, 0.6)
P.lathe(do, [(RD, prof[-1][1] - 0.6), (RD + 0.7, prof[-1][1] - 0.3), (RD + 0.7, prof[-1][1] + 0.3), (RD, prof[-1][1] + 0.4)], ORANGE, 48, 0.5)
for a in np.arange(24) * math.pi / 12:
    d = np.array([math.cos(a), 0, math.sin(a)])
    pts = [do + d * r_ + UP * (y + 0.06) for r_, y in prof[1:]]
    for u, v in zip(pts, pts[1:]):
        P.beam(u, v, 0.13, 0xA8B0C0)
focus = do + UP * (fy + 38)
for a in np.arange(3) * 2 * math.pi / 3 + 0.5:
    d = np.array([math.cos(a), 0, math.sin(a)])
    m_ = do + d * (RD + 5)
    m_[1] = P.y(m_[0], m_[2]) - 1
    top = np.array([m_[0], fy + 46, m_[2]])
    for e in (-1, 1):
        x = np.cross(UP, d) * e * 1.6
        P.beam(m_ + x, top + x * 0.4, 0.35, WHITE)
    for h_ in np.linspace(0.1, 0.9, 7):
        P.beam(mix(m_, top, h_) - np.cross(UP, d) * 1.5, mix(m_, top, h_) + np.cross(UP, d) * 1.5, 0.2, ORANGE)
    P.tube([top, focus + UP * 2], 0.14, GREY, 5), P.tube([top - UP * 3, focus - UP * 1], 0.1, GREY, 5)
    P.lathe(top, [(0.02, -0.4), (0.5, 0), (0.02, 0.5)], RED, 8, 1.6, GLOW)
P.lathe(focus, [(0.3, -7), (0.8, -4), (2.6, -2), (3.4, 0), (3.2, 2.4), (0.4, 3.4)], [GOLD, GOLD, WHITE, ORANGE, WHITE], 20, 0.4)
P.lathe(focus - UP * 7.2, [(0.02, -0.6), (0.6, 0), (0.02, 0.6)], CYAN, 10, 1.8, GLOW)

# ---- the launch pad ------------------------------------------------------------------------------------------------------------------
rs = (trench[0] + trench[1]) / 2
q, t, r = P.spot(rs)
deck_ = q[1] + 14.0
CONC = 0xB8BCC8
walls_ = [(-1, 0.9, -0.6), (-1, 0.9, 12.4), (1, 0.9, 12.4), (1, 0.9, -0.6)]
for idx in P.solid_runs(trench):                                                                                                       # the trench: open in the middle, under the engines
    for a, b in zip(idx[::3], idx[3::3]):
        for sd in (-1, 1):
            u, v = L.pos[a] + L.right[a] * sd * (L.wr[a] + 0.9), L.pos[b] + L.right[b] * sd * (L.wr[b] + 0.9)
            f_ = [u - UP, v - UP, v + UP * 13, u + UP * 13]
            f_ = f_ if np.cross(f_[1] - f_[0], f_[2] - f_[0]) @ (L.right[a] * -sd) > 0 else f_[::-1]
            P.stone(f_, L.tan[a], W)
            if (a // 3) % 3 == 0:
                P.m.box(u + UP * 6.4 - L.right[a] * sd * 0.25, (0.3, 6.6, 0.5), (ORANGE if (a // 9) % 2 else DARK), L.right[a], L.tan[a])
for sd in (-1, 1):                                                                                                                        # the pad on top, either side and before and after
    P.m.box(q + r * sd * 24 + UP * 6.4, (12.9, 7.6, 34), CONC, r, t, 0.8, foot=0.7), P.m.box(q + r * sd * 24 + UP * 14.2, (13.2, 0.3, 34.4), 0x9AA0AE, r, t)
    for v in np.arange(-32, 33, 4):
        P.m.box(q + r * sd * 37.1 + t * v + UP * 12.8, (0.1, 0.8, 1.9), (GOLD, DARK)[int(v / 4) % 2], r, t + UP * 0.3)
    c.taken.append(((q + r * sd * 24)[[0, 2]], r[[0, 2]], t[[0, 2]], 14, 36))
for e, ln_ in ((-1, 9.5), (1, 9.5)):
    P.m.box(q + t * e * (34 - ln_) + UP * 13.6, (11.6, 0.9, ln_), CONC, r, t)
    for j in range(-5, 6):
        P.m.box(q + t * e * 34.1 + UP * 13.6 + r * j * 2.1, (1.04, 0.85, 0.1), (GOLD, DARK)[j % 2], r, t * e)
ro = q + UP * 17.5                                                                                                                         # the rocket
RW = 7.2
P.lathe(ro, [(RW * 0.98, 0), (RW, 1), (RW, 9), (RW, 10), (RW, 26), (RW, 28), (RW * 0.98, 34), (RW * 0.98, 36), (RW * 0.93, 42), (RW * 0.78, 48), (RW * 0.52, 54), (RW * 0.22, 59), (0.05, 62)],
        [DARK, WHITE, ORANGE, WHITE, DARK, WHITE, ORANGE, WHITE, WHITE, RED, RED, RED], 32, 0.3)
P.tube([ro + UP * 61, ro + UP * 67], 0.16, GREY, 6), P.lathe(ro + UP * 67, [(0.02, -0.4), (0.45, 0), (0.02, 0.4)], RED, 8, 1.8, GLOW)
for a in np.arange(4) * math.pi / 2 + math.pi / 4:
    d = r * math.cos(a) + t * math.sin(a)
    n = np.cross(UP, d)
    fin = [(RW - 0.4, 14), (RW + 6.6, 3), (RW + 7.4, -5.0), (RW + 4.6, -5.0), (RW - 0.4, 1.5)]
    for e in (-1, 1):
        f_ = [ro + d * u + UP * v + n * e * 0.55 for u, v in fin]
        P.m.face(f_ if np.cross(f_[1] - f_[0], f_[2] - f_[0]) @ n * e > 0 else f_[::-1], RED, 0.35)
    for (u0, v0), (u1, v1) in zip(fin, fin[1:]):
        P.beam(ro + d * u0 + UP * v0, ro + d * u1 + UP * v1, (0.56, 0.2), 0xA82A28, up=np.cross(n, d * (u1 - u0) + UP * (v1 - v0)))
    P.tube([ro + d * (RW + 6) - UP * 5, ro + d * (RW + 6) - UP * 2.6], 1.0, DARK, 10)
for a in list(np.arange(5) * 2 * math.pi / 5) + [None]:                                                                                       # its engines, right overhead
    d = 0 * r if a is None else (r * math.cos(a) + t * math.sin(a)) * 4.4
    P.lathe(ro + d, [(1.0, 0.4), (0.9, -0.6), (1.7, -3.4), (1.9, -4.0)], [DARK, GREY, ORANGE], 14, 0.3), P.lathe(ro + d - UP * 3.9, [(1.85, 0), (0.9, 2.6), (0.05, 2.7)], [0x8A3A1A, 0xFF9A40], 14, 0.8, GLOW)
for h_ in (14, 20, 31):
    for a in np.arange(6) * math.pi / 3 + 0.3:
        d = r * math.cos(a) + t * math.sin(a)
        P.tube([ro + d * (RW - 0.1) + UP * h_, ro + d * (RW + 0.22) + UP * h_], 1.15, GOLD, 14, 0.3), P.tube([ro + d * RW + UP * h_, ro + d * (RW + 0.3) + UP * h_], 0.85, WARM, 14, 0.8, GLOW)
to = q + r * 19.5 + UP * 14.4                                                                                                                       # the tower beside it
for a in (-1, 1):
    for b in (-1, 1):
        P.beam(to + r * a * 3 + t * b * 3, to + r * a * 3 + t * b * 3 + UP * 56, 0.4, ORANGE)
for h_ in np.arange(0, 56, 7):
    for a, b in (((-1, -1), (1, -1)), ((1, -1), (1, 1)), ((1, 1), (-1, 1)), ((-1, 1), (-1, -1))):
        u, v = to + r * a[0] * 3 + t * a[1] * 3 + UP * h_, to + r * b[0] * 3 + t * b[1] * 3 + UP * h_
        P.beam(u + UP * 7, v + UP * 7, 0.26, ORANGE), P.beam(u, v + UP * 7, 0.18, ORANGE), P.beam(v, u + UP * 7, 0.18, ORANGE)
for h_ in (12, 30, 46):
    P.beam(to + UP * h_ - r * 3, to + UP * h_ - r * 12.4, (0.8, 0.5), WHITE), P.beam(to + UP * (h_ + 1.4) - r * 3, to + UP * (h_ + 1.4) - r * 12.4, 0.12, ORANGE)
P.lathe(to + UP * 56, [(0.6, 0), (0.1, 9)], WHITE, 6), P.lathe(to + UP * 65, [(0.02, -0.5), (0.6, 0), (0.02, 0.5)], RED, 8, 1.8, GLOW)
for sg in (-1, 1):                                                                                                                                 # tanks
    for v in (-22, -8, 8, 22):
        if sg > 0 and abs(v) < 10:
            continue
        o = q + r * sg * 28 + t * v + UP * 18.6
        P.lathe(o, [(0.05, -4.4), (2.6, -3.6), (4.2, -1.4), (4.4, 0), (4.2, 1.4), (2.6, 3.6), (0.05, 4.4)], [WHITE, WHITE, CYAN, CYAN, WHITE, WHITE], 20, 0.35)
        for a in np.arange(4) * math.pi / 2:
            d = r * math.cos(a) + t * math.sin(a)
            P.beam(o + d * 3.6 - UP * 4.4, o + d * 3.9 - UP * 0.6, 0.24, GREY)
P.lamp(q + UP * 10, 0xFF9040, 4_000_000, 34)
for v in (-26, 26):
    P.lamp(q + UP * 9 + t * v, 0xBFE0FF, 900_000, 22)
c.taken.append((q[[0, 2]], r[[0, 2]], t[[0, 2]], 12, 34))

# ---- out on the plain -------------------------------------------------------------------------------------------------------------------
P.keep(3, 0.5)
for x0, z0, yaw in ((-96, 116, 0.5), (-250, 120, 0.3), (-120, 60, 0.2)):                                                                              # sun-catchers in rows
    for i_ in range(6):
        for j_ in range(4):
            x, z = x0 + i_ * 11, z0 + j_ * 9
            y = P.y(x, z)
            if c.fits((x, y, z), (1, 0, 0), (4.4, 2.6)) and abs(P.y(x + 4, z) - P.y(x - 4, z)) < 2.5:
                o = np.array([x, y, z])
                x_, f = np.array([1.0, 0, 0]), norm(np.array([0, 1, 0.9]))
                P.tube([o - UP, o + UP * 2.4], 0.16, GREY, 6)
                P.beam(o + UP * 2.6 - x_ * 4.4, o + UP * 2.6 + x_ * 4.4, (2.3, 0.1), WHITE, 0.4, up=f)
                for a in range(4):
                    for b in range(2):
                        P.m.box(o + UP * 2.6 + f * 0.14 + x_ * (a - 1.5) * 2.15 + np.cross(f, x_) * (b - 0.5) * 2.2, (1.0, 0.04, 1.02), 0x2A4AA8, x_, np.cross(x_, f), 0.12)
for k in range(26):                                                                                                                                     # great footprints, off towards the horizon
    x, z = -210 - k * 0.2 + 5 * (k % 2), 205 - k * 9
    if c.fits((x, 0, z), (1, 0, 0), (2, 3.4)) and False:
        pass
q = np.array([-150 * Z, 0, 92 * Z])
if c.fits(q, (1, 0, 0), (9, 9)):                                                                                                                          # where the first ones landed
    q[1] = P.y(q[0], q[2])
    c.prop('lander', q, 0.6, 2.4)
    f = np.array([9.0, 0, -5])
    P.tube([q + f - UP, q + f + UP * 9], 0.14, WHITE, 6)
    for k in range(5):
        P.m.box(q + f + UP * (8.2 - k * 0.62) + np.array([2.4, 0, 0]), (2.3, 0.3, 0.05), (CYAN, WHITE)[k % 2])
    for e in ((5, 5), (7, 1), (-6, 7)):
        o = q + np.array([e[0], 0, e[1]])
        o[1] = P.y(o[0], o[2])
        person(o, norm(np.array([-1.0, 0, 0.6])), WHITE, 1.3)
P.scatter(['dome', 'dish', 'lander'], 12, (-290, -300, 290, 260), lambda x, y, z: y > 5 and np.hypot(x - DISH[0], z - DISH[1]) > 62 and np.hypot(x - gc[0], z - gc[2]) > 60, (0.9, 1.4), 5, 7)
outside = lambda x, y, z: np.hypot(x - DISH[0], z - DISH[1]) > 58 and np.hypot(x - gc[0], z - gc[2]) > 55
P.scatter(['rock0', 'rock1', 'rock2'], 210, (-300, -330, 296, 270), outside, (0.4, 2.2), None, 1.6, 4)
P.scatter(['flag'], 10, (-290, -300, 290, 260), lambda x, y, z: outside(x, y, z), (1, 1.2), 1, 4)
P.verge(['rock0', 'rock1'], 11, size=(0.3, 0.8))
for k in range(8):
    a = k * 0.785
    c.prop('satellite', (math.cos(a) * 190, 70 + 12 * (k % 3), math.sin(a) * 170 - 30), a, 1.8, move=3, args=(16, k, 0.12, 0))

# ---- what there is to do -----------------------------------------------------------------------------------------------------------------------
P.boxes(S['base'][0] + 92, -5.8, -2, 2, 5.8)
P.boxes(glass[0] + 62, -5, 0, 5)
P.boxes(S['tube'][0] + 98, -4.8, 0, 4.8)
P.boxes(j1 + 48, -5, 0, 5)
P.boxes(S['rim'][0] + 62, -5, 0, 5)
P.boxes(S['yard'][0] + 66, -5, 0, 5)
P.boxes(S['plain'][0] + 84, -5.4, 0, 5.4)
P.pads((S['base'][0] + 60, 4.8), (glass[0] + 26, -4.6), (S['tube'][0] + 44, 0), (S['tube'][0] + 140, -4.4), (S['rim'][0] + 16, 0), (S['driver'][0] + 12, 0), (S['yard'][0] + 40, 0), (trench[1] + 8, 0), (S['plain'][0] + 130, 4.8))
P.kick(S['plain'][0] + 58, 4.8), P.kick(S['plain'][0] + 112, -4.8), P.kick(S['yard'][0] + 98, -4.8)
for k, v in enumerate((-20, 0, 20)):
    P.machine('flame', rs + v, (-5.2, 5.2, -5.2)[k], 3.4, 0.33 * k, 2.6)
c.mark('mover', S['plain'][0] + 36, 0.6, 0.7), c.mark('mover', S['plain'][0] + 156, 0.6, 0.8), c.mark('mover', j2 + 44, 0.55, 0.7)
P.save()
