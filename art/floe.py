"""Penguin Floe: out of the igloo town onto the broken sea ice, through a blue cavern in the glacier,
up a berg to the top of the ski jump, and off it over a ship the ice has caught.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from place import *

K = 0.86
P = Place('floe', [
    #  x     z     y    half  left   right
    (-140,   0,   3.0, 9.4,  11.,  11., 'town'),
    (-70,    0,   3.0, 9.4,  11.,  11.),
    (0,      4,   2.6, 9.4,  11.,  11.),
    (60,    10,   1.6, 10.,  12.5, 12.5, 'floes'),
    (120,  -14,   1.5, 10.,  12.5, 12.5),
    (180,   10,   1.5, 10.,  12.5, 12.5),
    (234,   16,   1.5, 9.6,  11.5, 11.5),
    (276,   60,   1.6, 9.0,  10.5, 10.5, 'dive'),
    (274,  112,   1.8, 9.0,  10.5, 10.5),
    (258,  164,   1.8, 10.,  13.,  13., 'under'),
    (206,  196,   1.4, 10.,  13.,  13.),
    (146,  184,   1.4, 10.,  13.,  13.),
    (92,   200,   1.6, 9.6,  12.,  12.),
    (62,   246,   2.4,  9.0,  10.5, 10.5),
    (84,   296,  5.0,  8.8,  10.,  10., 'climb'),
    (142,  310, 11.6,  8.8,  10.,  10.),
    (200,  294, 18.0,  8.8,  10.,  10.),
    (250,  316, 26.0,  8.8,  10.,  10.),
    (250,  366, 33.0,  8.8,  10.,  10.),
    (204,  392, 39.0,  9.0,  10.5, 10.5, 'summit'),
    (156,  392, 41.0,  9.0,  10.5, 10.5),
    (112,  392, 38.0,  9.0,  10.5, 10.5, 'ski'),
    (66,   392, 32.6,  9.0,  10.5, 10.5),
    (30,   392, 32.0,  9.0,  10.5, 10.5),
    (-60,  390, 18.0,  9.4,  11.,  11.),
    (-138, 386,  3.4,  10.,  12.5, 12.5, 'land'),
    (-194, 368,  2.4,  9.6,  11.5, 11.5),
    (-226, 320,  2.2,  9.4,  11.,  11.),
    (-206, 266,  3.6,  9.2,  10.5, 10.5, 'rookery'),
    (-168, 224,  6.4,  9.0,  10.5, 10.5),
    (-184, 168,  7.0,  9.0,  10.5, 10.5),
    (-226, 122,  5.0,  9.0,  10.5, 10.5),
    (-250,  66,  3.6,  9.2,  10.5, 10.5, 'home'),
    (-232,  16,  3.0,  9.4,  11.,  11.),
    (-190,   0,  3.0,  9.4,  11.,  11.),
], ['frost', 'polar'], seed=8, zoom=K)
L, S, c, R, on = P.L, P.S, P.c, P.R, P.on
RED, WHITE, WOOD, DARK, NAVY, ICE, YEL = 0xE03A30, 0xF8FAFF, 0x9A6A40, 0x5E3E28, 0x24407A, 0xA8E0FA, 0xF6B830

launch = S['ski'][1] - 78 if False else S['ski'][0] + 72
land_at = S['land'][0] - 14
P.flight(launch, land_at, ((0.2, 0, 1.0), (0.45, -4, 1.2), (0.7, 4, 0.4)))
ski = (S['summit'][0] + 30, launch)
P.deck(ski)
J = [S['floes'][0] + 34, S['floes'][0] + 116]
for j in J:
    P.jump(j, 13)
under = (S['dive'][0] + 40, S['climb'][0] - 30)
P.tunnel(under, 13.5, 0.62, 1.4, 22)
P.flat(on('town', -20, 0))
P.camber(on('climb', 10, -10), 1.6, 2)
P.waves(on('rookery', 20, -40), 1.7, 40)


def cells(x, z, size, seed):
    """How far each place is from the crack between two plates of ice."""
    gx, gz = x / size, z / size
    ix, iz = np.floor(gx), np.floor(gz)
    d1, d2 = np.full(np.shape(x), 9.0), np.full(np.shape(x), 9.0)
    h = lambda a, b, k: np.abs(np.sin(a * 127.1 + b * 311.7 + k * 74.7 + seed) * 43758.5453) % 1
    for a in (-1, 0, 1):
        for b in (-1, 0, 1):
            d = np.hypot(gx - ix - a - 0.15 - 0.7 * h(ix + a, iz + b, 1), gz - iz - b - 0.15 - 0.7 * h(ix + a, iz + b, 2))
            d2 = np.where(d < d1, d1, np.minimum(d2, d))
            d1 = np.minimum(d1, d)
    return (d2 - d1) * size * 0.5


ICY = [(lambda s: (s[0], s[2]))(P.spot(j + 6.5)) for j in J]


def shore(x, z):
    """Solid snow in the west and south, plates of ice elsewhere. More than 0 is land."""
    n = (fbm(x, 0, z, 0.012, 3, 4) - 0.5) * 90
    return np.maximum(-x - 10 + n * 0.8, z * 0 - 60) + 40 * smooth(-40, -100, x)


def height(x, z):
    n = fbm(x, 0, z, 0.02, 3, 5) - 0.45
    snow = 2.6 + 7 * np.maximum(n, -0.1) + 9 * smooth(150, 230, z) * smooth(-150, -60, x) * smooth(0, -60, x) * 0
    k = cells(x, z, 46, 3)
    open_ = 1.2 + 5.5 * smooth(0.42, 0.7, fbm(x, 0, z, 0.013, 2, 17)) + 40 * smooth(0.62, 0.72, fbm(x, 0, z, 0.009, 2, 27))
    ice = mix(-4.0, 1.0 + 0.5 * n + 0.4 * smooth(3, 0, k - open_), smooth(open_, open_ + 0.9, k))
    for (p, r) in ICY:
        a, b = (x - p[0]) * r[0] + (z - p[2]) * r[2], (x - p[0]) * r[2] - (z - p[2]) * r[0]
        w = np.abs(b + 2.0 * np.sin(a * 0.11)) - 5.6 - np.maximum(np.abs(a) - 20, 0) * 0.12
        ice = mix(-4.0, ice, np.maximum(smooth(-0.6, 0.4, w), smooth(60, 80, np.abs(a))))
    return mix(ice, snow, smooth(0, 7, shore(x, z)))


g = P.land((-270, -8, -120), (290, 66, 440), P.settle(height, 26, 4, low=0.0, skip=[on('ski'), on('summit')]))
# The glacier over the cavern
for k, s_ in enumerate(np.arange(under[0] + 26, under[1] - 14, 34)):
    q = P.spot(s_)[0]
    P.crag((q[0], q[2]), (44, 44), 25 + (k * 37 % 5), rough=0.7, seed=60 + k, foot=-8, blend=5)
# The berg that the climb winds up, and others about
P.crag((172 * K, 352 * K), (112 * K, 74 * K), lambda x, z: 34 + 14 * smooth(120, 230, x) * smooth(300, 380, z), rough=0.6, seed=3, foot=-12)
P.crag((218 * K, 430 * K), (60 * K, 30 * K), 62, rough=0.7, seed=5, foot=-12)
for x, z, a, b, t, s_ in ((300, 230, 26, 44, 34, 31), (20, 130, 34, 26, 26, 32), (130, 90, 24, 18, 18, 33), (10, -90, 40, 18, 24, 34), (190, -90, 46, 20, 36, 35), (-90, 300, 30, 34, 22, 36), (-250, 200, 18, 40, 30, 37), (-60, 170, 26, 30, 20, 38), (-190, 440, 46, 18, 34, 39), (-20, 470, 60, 20, 30, 40)):
    P.crag((x * K, z * K), (a * K, b * K), t, rough=0.7, seed=s_, foot=-10)
P.roads(slope=lambda s: 1.6 if S['floes'][0] - 10 < s < S['dive'][0] + 20 else 0.8, side=1.5, open_=0.5, cliffs=0.5)
# The cavern opens out on either side
for s_, sd, a, h in ((under[0] + 74, 1, 24, 15), (under[0] + 104, -1, 26, 17), (under[0] + 146, 1, 26, 16), (under[0] + 186, -1, 24, 15), (under[0] + 214, 1, 22, 13)):
    q, t, r = P.edge(s_, sd, 8)
    P.add(q, 44, lambda x, y, z, a=a, h=h: np.maximum(d_egg(x, y - 1, z, (a, h, a * 0.9)), -y - 5.5), 3, 0.8, 15, 0, cut=True)
# An arch of ice over the way up
p, t, r = P.spot(S['climb'][0] + 92)
P.add(p, 40, lambda x, y, z: np.hypot(np.hypot(x, np.maximum(y + 1, -2) * 1.1) - 17.5, z * 1.2) - 4.6, 3, 0.9, 14, math.atan2(-t[0], -t[2]))


def weigh(p, n, shade):
    x, y, z = p.T
    v = fbm(x, y, z, 0.05, 3, 6)
    steep = smooth(0.84, 0.62, n[:, 1] + (v - 0.5) * 0.2)
    deep = np.maximum(smooth(1.0, 0.2, y), P.lane(p, 4, 6) * 0)
    blue = np.maximum(steep, deep)
    return (1 - blue) * smooth(0.45, 0.6, v), (1 - blue) * (1 - smooth(0.45, 0.6, v)), blue, 0 * x


P.skin(weigh, 0.09)
P.hills(lambda x, z: mix(-4.0, 1.0, smooth(3, 4, cells(x, z, 60, 5) - 26 * smooth(0.4, 0.62, fbm(x, 0, z, 0.006, 2, 7)))) + 80 * smooth(330, 560, np.hypot(x, z - 150)) * np.maximum(fbm(x, 0, z, 0.008, 4, 40) - 0.52, 0), (-900, -760, 900, 1080), 12, weigh, under=-3.5)

# ---- the road -----------------------------------------------------------------------------------
P.lay((0, on('floes', 0, 0), 10), (1, on('under', -30, 10), 14), (2, (S['summit'][0] + 26, launch + 2), 4), (1, on('climb', 70, -40), 14), soft=3)
P.walls()
rope = ([(0.86, 1.0, 0.1, RED, 0, 0.5)], (4, 1.25, 0.13, WOOD))
P.fence((S['home'][0], L.len + S['floes'][0] + 6), 0, *rope), P.fence(on('land', 6, 0), 0, *rope), P.fence(on('rookery'), 0, *rope)
P.fence(on('climb'), 0, [(-0.5, 0.75, 0.7, 0xEAF4FF)]), P.fence((S['climb'][1], ski[0]), 0, *rope)
P.fence((ski[0], launch), 0, [(0.4, 1.35, 0.14, NAVY), (1.35, 1.5, 0.2, WHITE)], (4, 1.4, 0.16, WOOD))
P.fence(under, 0, [(-0.6, 0.4, 0.8, 0xBFE8FA)])
P.fence((S['floes'][0] + 6, S['dive'][0] + 30), 0, [(-0.6, 0.35, 0.8, 0xEAF4FF)])
P.curb((RED, WHITE), skip=(on('floes', 0, 0), (S['dive'][0], S['climb'][1]), ski))
for sd in (-1, 1):
    P.line((ski[0] + 4, launch - 2), sd * 7.6, 0.4, RED, 0.85)
for s_ in np.arange(ski[0] + 14, launch - 6, 12):
    P.line((s_, s_ + 0.7), 0, 14.6, 0x2B78D0, 0.7)

# ---- the ski jump ----------------------------------------------------------------------------------
P.slab(ski, 0.9, WOOD, DARK)
P.trestle((ski[0] + 14, launch), 0x8A5E3A, 7, 0.42, low=-2, brace=8)
for s_ in np.arange(ski[0] + 8, launch - 4, 17):
    for sd in (-1, 1):
        q, t, r = P.edge(s_, sd, 0.6)
        P.tube([q - UP * 2, q + UP * 8.5], [0.3, 0.2], WOOD, 8)
        f = [q + UP * 8.2, q + UP * 8.2 + t * -3.6 - UP * 0.7, q + UP * 5.9]
        P.m.face(f, RED if int(s_) % 2 else YEL, 0.8), P.m.face(f[::-1], RED if int(s_) % 2 else YEL, 0.8)
P.arcs((ski[0] + 2, ski[0] + 3), 9, 12.0, 1.0, [RED, WHITE], 1.2, 26, power=0.7)
P.arcs((launch - 13, launch - 12), 9, 12.5, 1.0, [NAVY, WHITE], 1.2, 26, power=0.7)
q, t, r = P.spot(ski[0] + 2)
P.m.box(q + UP * 14.6, (6.5, 1.5, 0.35), NAVY, r, t), P.m.box(q + UP * 14.6 - t * 0.37, (6.1, 1.15, 0.05), WHITE, r, t)
for k in range(5):
    e = q + UP * 14.6 - t * 0.45 + r * (k - 2) * 2.1
    P.m.box(e, (0.7, 0.55, 0.05), RED if k % 2 else 0x2B78D0, r, t)
# Judges' tower beside the lip
q, t, r = P.edge(launch - 30, 1, 9)
gy = max(P.y(q[0], q[2]), -2)
for a in (-3, 3):
    for b in (-3, 3):
        P.beam(np.array([q[0], gy - 2, q[2]]) + r * a * 1.4 + t * b * 1.4, q + r * a + t * b + UP * 6, 0.4, DARK)
P.m.box(q + UP * 6.4, (5, 0.4, 5), WOOD, r, t), P.m.box(q + UP * 8.6, (4.2, 1.9, 4.2), RED, r, t), P.m.box(q + UP * 9.0 - r * 4.25, (0.05, 0.8, 3.4), 0xFFE0A0, r, t, 0.4, GLOW)
P.lathe(q + UP * 10.5, [(7, 0), (0.2, 4)], WHITE, 4, yaw=math.pi / 4 - turned(t))

# ---- the ship in the ice ------------------------------------------------------------------------------
sp, st, sr = P.spot(mix(launch, land_at, 0.5))
O = np.array([sp[0], 0.0, sp[2]]) + sr * 4


def ship(x, y, z):
    x, y = turn(x, y, 0.16)
    f = -z / 27.0
    beam = 8.4 * np.sqrt(np.clip(1 - np.clip(f, 0, 1) ** 2.4, 0.001, 1)) * np.where(f < 0, 1 - 0.22 * f * f, 1)
    deck = 6.0 + 3.2 * f * f + np.where(f < -0.45, 3.2, 0) + np.where(f > 0.62, 1.6, 0)
    belly = beam * np.clip(0.42 + 0.075 * (y + 4), 0.2, 1.06)
    d = np.maximum((np.abs(x) - belly) * 0.8, np.maximum(y - deck, np.abs(z) - 27))
    d = np.maximum(d, -np.maximum(np.abs(x) - belly + 0.8, np.maximum(-(y - deck + 1.3), np.abs(z) - 26)))
    return np.maximum(d, -y - 5)


def timber(p, n):
    x, y = turn(p[:, 0], p[:, 1], 0.16)
    b = (np.floor(y / 0.8) % 2)[:, None] * 0.12 + 0.9
    out = np.where((np.abs(y - 4.4) < 0.5)[:, None], rgb(YEL), rgb(0x7A4E32) * b)
    snow = smooth(0.6, 0.85, n[:, 1:2])
    return out * (1 - snow) + rgb(0xF4F8FF) * snow


syaw = turned(st) + 0.5
P.sculpt(O, (-14, -5, -29), (14, 16, 29), ship, timber, syaw, 0.4, 0.85, adaptivity=0.02)
fd = np.array([-math.sin(syaw), 0, -math.cos(syaw)])
sd_ = np.cross(fd, UP)
tip = norm(UP + sd_ * -0.16)
for f, h in ((-15, 17), (1, 21), (15, 16)):
    b = O + fd * f + UP * 5
    P.tube([b, b + tip * h], [0.55, 0.25], DARK, 8)
    for y, w in ((h * 0.45, 8), (h * 0.72, 6), (h * 0.92, 4)):
        P.tube([b + tip * y - sd_ * w, b + tip * y + sd_ * w], 0.2, DARK, 6)
        if R.random() < 0.8:
            y1, w1 = y - h * 0.22, w * R.uniform(0.5, 0.95)
            q = [b + tip * y - sd_ * w * 0.9, b + tip * y + sd_ * w * 0.9, b + tip * y1 + sd_ * w1 + fd * 1.4, b + tip * (y1 + R.uniform(0, 2)) - sd_ * w1 + fd * 1.4]
            P.m.face(q, 0xE8DCC4, 0.95), P.m.face(q[::-1], 0xE8DCC4, 0.95)
P.tube([O + fd * 25 + UP * 9, O + fd * 38 + UP * 13], [0.5, 0.2], DARK, 8)
c.taken.append((O[[0, 2]], sd_[[0, 2]], fd[[0, 2]], 14, 34))

# ---- the blue cavern -------------------------------------------------------------------------------------
for s_ in np.arange(under[0] + 26, under[1] - 20, 9):
    for sd in (-1, 1):
        q, t, r = P.edge(s_ + R.uniform(-3, 3), sd, R.uniform(1.4, 4))
        fy = P.spot(s_)[0][1]
        for _ in range(R.randint(1, 4)):             # crystals growing up
            p = q + t * R.uniform(-2.5, 2.5) + r * sd * R.uniform(0, 2)
            h, k = R.uniform(1.2, 4.6), R.uniform(0.35, 0.9)
            d = norm(UP + t * R.uniform(-0.4, 0.4) - r * sd * R.uniform(-0.1, 0.35))
            P.tube([p - UP, p + d * h * 0.75, p + d * h], [k, k * 0.8, 0.03], R.choice((0x7AD8FF, 0xB8F0FF, 0x58B8F0)), 6, 0.15)
        if R.random() < 0.75:                         # and icicles down
            for _ in range(5):
                p = P.spot(s_ + R.uniform(-4, 4), sd * R.uniform(5, 12))[0]
                P.lathe(p + UP * R.uniform(8.4, 10.2), [(0.03, 0), (0.35, 2.4), (0.7, 5.5)], 0xD8F4FF, 7, 0.15)
for k, s_ in enumerate(np.arange(under[0] + 34, under[1] - 20, 30)):
    q = P.spot(s_, (-3, 3)[k % 2], 12.4)[0]
    P.lathe(q, [(0.01, 0), (3.4, 0.1), (3.0, 1.5)], 0xBFF0FF, 11, 0.8, GLOW)      # thin places where the day comes through
    P.lamp(q - UP * 3, 0x8AE0FF, 5_500_000, 40)
for s_, sd in ((under[0] + 74, 1), (under[0] + 104, -1), (under[0] + 146, 1), (under[0] + 186, -1)):
    q, t, r = P.edge(s_, sd, 9)
    P.lamp(q + UP * 6, 0x58C0FF, 6_000_000, 40)
    P.tube([q - UP * 6, q + UP * 6, q + UP * 17], [3.4, 1.5, 4.4], 0xA8E4FF, 9, 0.12)
    for _ in range(0):
        e = q + r * sd * R.uniform(-5, 6)
        c.prop(R.choice(('penguin0', 'penguin1', 'crystal0', 'crystal1')), np.array([e[0], P.y2(e[0], e[2]), e[2]]), turned(-r * sd) + R.uniform(-0.6, 0.6), R.uniform(1.0, 1.7))

for s_ in np.arange(under[0] + 20, under[1] - 16, 8):
    sd = R.choice((-1, 1))
    q, t, r = P.edge(s_, sd, 1.5)
    c.prop(R.choice(('penguin0', 'penguin1')), q + UP * 0.1, turned(-r * sd) + R.uniform(-0.5, 0.5), R.uniform(1.0, 1.4))
for s_, sd in ((under[0] + 76, 1), (under[0] + 106, -1), (under[0] + 148, 1), (under[0] + 188, -1)):
    for _ in range(3):
        q, t, r = P.edge(s_ + R.uniform(-13, 13), sd, R.uniform(10, 17))
        c.prop('floe', q * [1, 0, 1] - UP * 0.1, R.uniform(0, 6), R.uniform(0.35, 0.6), move=1, args=(R.uniform(0.6, 1.0), 0, 0, 0))

# ---- the town and the rookery ------------------------------------------------------------------------------
P.keep(3, 0.6)


def stand(s0, sd, n=5, wide=13, off=2.0):
    """A stand of ice blocks full of penguins."""
    q, t, r = P.edge(s0, sd, off)
    q[1] = P.y(*(q + r * sd * n)[[0, 2]]) - 0.3
    if not c.fits(q + r * sd * n, t, (wide, n * 1.1)):
        return
    for k in range(n):
        P.m.box(q + r * sd * (k * 2.0 + 1.0) + UP * (0.55 + k * 0.6), (1.0, 0.75 + k * 0.6, wide), 0xDDF0FC if k % 2 else 0xBFE2F6, r, t, 0.6)
        for u in np.arange(-wide + 1, wide - 0.5, 1.9):
            if R.random() < 0.72:
                c.prop(R.choice(('penguin0', 'penguin1')), q + r * sd * (k * 2.0 + 1.0) + t * (u + R.uniform(-0.3, 0.3)) + UP * (1.25 + k * 1.2), turned(-r * sd), R.uniform(0.85, 1.05), move=1, args=(R.uniform(0.8, 1.6), 0, 0, 0))
    for u in (-wide, wide):
        e = q + t * u + r * sd * n * 2
        P.tube([e, e + UP * 10], 0.16, WOOD, 7)
        f = [e + UP * 10, e + UP * 9 + t * 3.2, e + UP * 7.6]
        P.m.face(f, RED), P.m.face(f[::-1], RED)


stand(30, -1), stand(30, 1), stand(64, -1), stand(S['land'][0] + 30, 1, 6), stand(S['land'][0] + 30, -1, 5), stand(S['floes'][0] - 22, 1)
P.row(['igloo', 'cabin0', 'igloo', 'cabin1'] if 'cabin0' in P.size else ['igloo'], on('home', 40, 0), 0, 3, (3, 9), (1.1, 1.5), 'in', 5)
P.row(['igloo'], on('town', 80, -30), 0, 3, (4, 10), (1.1, 1.6), 'in', 5)
P.row(['igloo', 'crystal0', 'igloo'], on('rookery'), 0, 4, (8, 18), (0.9, 1.4), 'in', 5)
P.row(['sign'], on('town', 0, 0), 0, 0.8, 60, 1.0, 'in', 3)
for s_ in np.arange(S['home'][0] + 10, L.len + S['floes'][0], 26):
    a, b = P.edge(s_, -1, 0.8)[0], P.edge(s_, 1, 0.8)[0]
    if s_ % L.len < 8 or L.len - s_ % L.len < 8:
        continue
    for e in (a, b):
        P.tube([e - UP, e + UP * 7.4], 0.15, WOOD, 7)
    P.string(a + UP * 7.2, b + UP * 7.2, 1.3, 14, [0xFF6A4A, 0xFFD060, 0x6AD8FF, 0xFF8AC0], 0.17)
box = (-265, -115, 285, 435)
P.scatter(['penguin0', 'penguin1'], 210, box, lambda x, y, z: 0.8 < y < 12, (0.9, 1.4), 0.7, 1.5)
P.scatter(['crystal0', 'crystal1'], 60, box, lambda x, y, z: y > 0.8, (0.8, 2.2), 1.2, 2)
P.scatter(['pine0', 'pine1', 'pine2'], 150, (-265, -115, -20, 435), lambda x, y, z: y > 2.6, (0.8, 1.5), 1.6, 3)
P.scatter(['floe'], 60, box, lambda x, y, z: y < -2, (0.8, 1.7), 3, 4)
for nm, n_, far_, k_ in (('berg0', 26, 420, (1.2, 2.6)), ('berg1', 30, 700, (1.4, 4.0))):
    for _ in range(n_ * 6):
        x, z = R.uniform(-far_, far_), R.uniform(-far_, far_ + 300)
        k = R.uniform(*k_)
        inside = -262 < x < 282 and -112 < z < 432
        if (inside and P.y(x, z) > -2) or not c.fits((x, 0, z), (1, 0, 0), (P.size[nm][4] * k, P.size[nm][5] * k), 6):
            continue
        c.prop(nm, (x, -0.8, z), R.uniform(0, 6.28), k)
for x, z in ((40, 60), (100, -70), (250, -30), (-20, 250)):
    if P.y(x * K, z * K) < -2:
        c.prop('tail', (x * K, 0, z * K), R.uniform(0, 6), 1.4, move=1, args=(0.7, 0, 0, 0))

# ---- what there is to do --------------------------------------------------------------------------------------
P.boxes(S['town'][0] + 92, -5.6, -1.9, 1.9, 5.6)
P.boxes(J[0] + 48, -5, 0, 5)
P.boxes(under[0] + 92, -5.4, -1.8, 1.8, 5.4)
P.boxes(S['climb'][0] + 70, -4.8, 0, 4.8)
P.boxes(S['land'][0] + 62, -5, 0, 5)
P.boxes(S['rookery'][0] + 120, -5.4, -1.8, 1.8, 5.4)
P.pads((S['town'][0] + 56, 0), (J[0] - 30, 0), (J[1] - 26, 0), (under[0] + 20, 0), (under[0] + 150, 4.6), (S['climb'][0] + 120, -4.6), (ski[0] + 16, 0), (S['land'][0] + 24, 0), (S['rookery'][0] + 60, 4.6))
P.kick(S['town'][0] + 130, 5), P.kick(S['rookery'][0] + 160, -4.8), P.kick(S['home'][0] + 40, 4.8)
c.mark('ice', under[0] + 30, 0, under[1] - 40), c.mark('ice', S['climb'][0] + 90, 0, S['climb'][0] + 150)
for s_, a, v in ((S['town'][0] + 160, 6.4, 0.9), (J[0] + 34, 7, 1.0), (S['land'][0] + 100, 6.6, 1.1), (S['home'][0] + 14, 6.4, 1.0)):
    c.mark('mover', s_, a, v)
P.save(0)
