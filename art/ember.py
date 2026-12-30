"""Ember Canyon: a desert highway into a slot in the rock, through the bones of something huge,
up a ledge onto the mesa, off its edge across the canyon, and home past a village under a cliff.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from place import *

P = Place('ember', [
    #  x     z     y    half  left   right
    (-52,    0,  14.0, 8.8,  10.5, 10.5, 'road'),
    (0,      0,  14.0, 8.8,  10.5, 10.5),
    (58,    -2,  14.0, 8.6,  10.,  10.),
    (106,  -18,  14.0, 7.6,  8.2,  8.2, 'slot'),
    (142,  -54,  14.5, 7.2,  7.7,  7.7),
    (138,  -102, 15.0, 7.2,  7.7,  7.7),
    (164,  -140, 15.5, 7.2,  7.7,  7.7),
    (152,  -186, 16.0, 7.6,  8.2,  8.2),
    (108,  -216, 16.0, 11.,  14.,  14., 'bones'),
    (56,   -222, 16.0, 11.,  14.,  14.),
    (4,    -208, 17.0, 10.,  13.,  13.),
    (-46,  -206, 20.5, 8.4,  9.6,  9.6, 'ledge'),
    (-88,  -232, 26.0, 8.2,  9.2,  9.2),
    (-98,  -280, 32.0, 8.2,  9.2,  9.2),
    (-66,  -322, 38.0, 8.2,  9.2,  9.2),
    (-14,  -338, 43.0, 8.4,  9.6,  9.6),
    (44,   -334, 46.0, 9.0,  11.,  11., 'mesa'),
    (108,  -330, 46.5, 9.0,  11.,  11.),
    (170,  -326, 46.5, 9.0,  10.5, 10.5, 'soar'),
    (260,  -320, 34.0, 9.0,  10.,  10.),
    (348,  -304, 7.0,  10.,  13.,  13., 'river'),
    (394,  -268, 4.0,  9.6,  13.,  13.),
    (404,  -212, 1.4,  9.6,  13.,  13.),
    (384,  -156, -0.4, 9.6,  13.,  13.),
    (352,  -106, 1.4,  9.0,  12.,  12.),
    (334,  -56,  4.0,  8.6,  10.,  10., 'homes'),
    (336,    0,  6.6,  8.6,  10.,  10.),
    (322,   50,  9.6,  8.0,  9.0,  9.0, 'planks'),
    (278,   86,  13.4, 8.0,  9.0,  9.0),
    (222,   94,  17.0, 8.0,  9.0,  9.0),
    (168,   90,  18.0, 8.2,  9.2,  9.2, 'window'),
    (108,   96,  17.4, 8.2,  9.2,  9.2),
    (52,   104,  16.4, 8.8,  11.,  11., 'dunes'),
    (-16,   96,  15.4, 8.8,  11.,  11.),
    (-68,   84,  14.6, 8.8,  11.,  11.),
    (-102,  52,  14.2, 8.8,  11.,  11.),
    (-98,   14,  14.0, 8.8,  10.5, 10.5),
], ['canyon', 'western'], seed=5, zoom=0.86)
K = 0.86
L, S, c, R, on = P.L, P.S, P.c, P.R, P.on
WOOD, BONE, WHITE = 0x8E5E3A, 0xEFE2C6, 0xF6EBD8

launch = S['soar'][0] + 18
land_at = S['river'][0] - 14
P.flight(launch, land_at, ((0.2, -4, 0.6), (0.42, 5, 1.8), (0.62, 0, 0.6), (0.82, -5, -0.8)))
hole = on('window', 6, -8)
P.tunnel(hole, 12.5, 0.4, 2.2, 16)
planks = on('planks', 10, -16)
P.deck(planks)
P.waves(on('dunes', 16, -70), 2.0, 44)
P.camber(on('slot', 10, -14), 1.7, 3)
P.flat(on('road', -10, -20))

GORGE = [(a[0] * K, a[1] * K, *a[2:]) for a in [(236, -620, 60), (300, -330, 116), (388, -214, 62), (366, -130, 50), (338, -50, 38), (330, 20, 36), (352, 100, 34), (420, 240, 44), (520, 420, 60)]]
RIVER = [(a[0] * K, a[1] * K, *a[2:]) for a in [(210, -620), (270, -420), (330, -262), (372, -222), (396, -160), (372, -120), (312, -60), (316, 10), (356, 100), (424, 240), (520, 430)]]


def along_(x, z, pts):
    best, w = np.full(np.shape(x), 1e9), np.zeros(np.shape(x))
    for a, b in zip(pts, pts[1:]):
        t = np.clip(((x - a[0]) * (b[0] - a[0]) + (z - a[1]) * (b[1] - a[1])) / ((b[0] - a[0]) ** 2 + (b[1] - a[1]) ** 2), 0, 1)
        k = a[2] + (b[2] - a[2]) * t if len(a) > 2 else 0
        d = np.hypot(x - a[0] - (b[0] - a[0]) * t, z - a[1] - (b[1] - a[1]) * t) - k
        best = np.minimum(best, d)
    return best


def height(x, z):
    y = 13 + 7 * (fbm(x, 0, z, 0.012, 4, 5) - 0.45) + 0.5 * (fbm(x, 0, z, 0.06, 2, 8) - 0.5)
    g_ = along_(x, z, GORGE) + 26 * (fbm(x, 0, z, 0.022, 3, 21) - 0.5)
    floor = mix(-2.6, 4 + 5 * fbm(x, 0, z, 0.03, 3, 6), smooth(-2, 16, along_(x, z, RIVER) - 13 + 8 * (fbm(x, 0, z, 0.05, 2, 9) - 0.5)))
    # Down to the river in two great steps
    return mix(floor, mix(mix(floor, y, 0.5), y, smooth(-2, 3, g_)), smooth(-13, -7, g_))


ground = P.settle(height, 34, 6, skip=[on('ledge'), on('mesa'), on('soar'), on('planks'), on('slot')], low=0.2)
g = P.land((-190, -7, -395), (440, 92, 190), ground)
P.crag((146 * K, -100 * K), (70 * 0.9, 92 * 0.9), 44, rough=0.6, seed=3)
P.crag((-22 * K, -272 * K), (54 * 0.9, 40 * 0.9), 64, rough=0.6, seed=6)
P.crag((-60 * K, -290 * K), (66 * 0.9, 62 * 0.9), 33, rough=0.6, seed=8)
P.crag((70 * K, -340 * K), (132 * 0.9, 42 * 0.9), lambda x, z: 46 + 0 * x, power=3.0, rough=0.6, seed=4)
P.crag((138 * K, 96 * K), (22 * 0.9, 74 * 0.9), 50, yaw=0.1, rough=0.8, seed=12)
for x, z, a, b, t, s_ in ((-150, -110, 34, 26, 62, 31), (20, -100, 30, 22, 52, 32), (-40, 165, 60, 24, 58, 33), (232, -60, 38, 60, 40, 34), (240, 20, 34, 26, 58, 35), (90, 180, 40, 18, 46, 36),
                          (460, -330, 34, 60, 70, 37), (470, -120, 26, 70, 62, 38), (420, 20, 40, 60, 56, 39), (-170, 90, 24, 50, 48, 40), (-160, -400, 40, 26, 66, 41), (60, -422, 60, 16, 72, 42), (280, 170, 60, 26, 62, 43)):
    P.crag((x * K, z * K), (a * 0.9, b * 0.9), t, rough=0.8, seed=s_)
P.roads(slope=lambda s: 3.0 if S['ledge'][0] < s < launch + 9 else 0.7, side=1.6, over=0.14, open_=lambda s: 0.06 if S['slot'][0] + 8 < s < S['slot'][1] - 8 else 0.45, cliffs=0.7)

# A great arch standing over the mesa road
p, t, r = P.spot(S['mesa'][0] + 66)
yaw = math.atan2(-t[0], -t[2])
P.add(p, 46, lambda x, y, z: np.hypot(np.hypot(x * 0.92, np.maximum(y + 2, -2) * 1.05) - 20, z * 1.1) - 6.2 + 1.5 * np.sin(x * 0.3), 3, 1.4, 14, yaw)
# An overhang with houses under it
HS = (S['homes'][0] + 18, S['homes'][0] + 88)
hq, ht, hr = P.edge(sum(HS) / 2, -1, 0)
P.crag((hq[0] - hr[0] * 34, hq[2] - hr[2] * 34), (30, 62), 48, rough=0.5, seed=51, yaw=0)
P.add(hq - hr * 13, 60, lambda x, y, z: d_egg(x, y - 5, z, (19, 15, 44)), 1.5, 0.8, 15, math.atan2(-ht[0], -ht[2]), cut=True)


def weigh(p, n, shade):
    soil, grow, rock, _ = P.wild(p, n, shade, (-60, -59), (0.84, 0.62), bare=0.7)
    return soil, grow, rock, 0 * rock


P.skin(weigh, 0.2)


def far(x, z):
    away = np.maximum(np.maximum(-190 - x, x - 440), np.maximum(-395 - z, z - 190))
    v = fbm(x, 0, z, 0.0065, 3, 40)
    mesa = smooth(0.53, 0.57, v) * 34 + smooth(0.6, 0.63, v) * 34 + smooth(0.67, 0.69, v) * 26
    return height(x, z) + smooth(10, 60, away) * mesa


P.hills(far, (-900, -1080, 1180, 880), 11, weigh)

# ---- the road ----------------------------------------------------------------------------
P.lay((2, on('slot', 8, -4), 12), (3, on('bones', 0, 0), 14), (2, (S['river'][0] - 20, S['homes'][0]), 10),
      (1, planks, 3), (3, on('dunes', 20, -140), 20), soft=3)
P.walls()
for sp in (on('road'), on('dunes', 100, 0), on('ledge', 4, 0), (S['mesa'][0], launch - 14), on('homes', 8, 4), on('window')):
    P.sides(sp, 0.5, 0.18, WHITE, 0.8)
    P.line(sp, -0.2, 0.16, 0xF2B632, 0.9), P.line(sp, 0.2, 0.16, 0xF2B632, 0.9)
steel = ([(0.45, 0.85, 0.09, 0xC9C2B8, 0, 0.35)], (4, 0.8, 0.09, 0x8A8078))
rough = ([(0.45, 0.6, 0.1, WOOD), (0.95, 1.1, 0.1, WOOD)], (3, 1.3, 0.14, 0x74492C))
for sp in ((S['dunes'][0] + 110, L.len + S['slot'][0] - 4), on('homes')):
    P.fence(sp, 0, *steel if sp[0] > L.len * 0.7 else rough)
for sp in (on('ledge'), (S['mesa'][0], launch), on('river', -14, 0), planks, (S['window'][0] - 14, hole[0]), (hole[1], S['dunes'][0] + 110)):
    P.fence(sp, 0, *rough)
P.curb((0xF0A020, 0x3A2C26), skip=(on('slot'), planks, hole, on('river')))
P.slab(planks, 0.9, 0x8E5E3A)
P.trestle(planks, 0x8E5E3A, 6, 0.3)

# ---- the bones ------------------------------------------------------------------------------
q, t, r = P.spot(S['bones'][0] + 44)
yaw = math.atan2(-t[0], -t[2])


def skull(x, y, z):
    ax = np.abs(x)
    d = smin(d_egg(x, y - 9, z - 5, (20, 15, 17)), d_egg(x, y - 7.5, z + 13, (17.5, 11.5, 21)), 5)
    d = smin(d, d_rod(ax, y, z, (12, 20, 2), (15, 17.5, -8), 2.6), 2)          # brows
    d = smin(d, d_rod(ax, y, z, (13, 20, 8), (24, 33, 20), 3.0, 0.6), 2)       # horns
    d = smin(d, d_rod(ax, y, z, (0, 20, -22), (0, 27, -26), 2.6, 0.5), 1.5)
    d = smax(d, -(np.maximum(np.hypot(x, np.maximum(y - 1, 0) * 1.32) - 14.3, -y - 9)), 0.8)      # the way through
    d = smax(d, -d_egg(ax - 16, y - 13, z + 3, (6, 4.4, 5.2)), 0.8)                             # eyes
    d = smax(d, -d_egg(ax - 5, y - 17, z + 27, (2.2, 3, 4)), 0.6)
    for k in range(7):
        a = k / 6
        X, Z = 15.0 - 9.5 * a ** 2.2, -8 - 23.5 * a ** 0.8
        d = np.minimum(d, d_rod(ax, y, z, (X, 7.8 + 3.2 * a, Z), (X * 0.98, 2.4 + 3.8 * a, Z - 0.8), 1.25, 0.25))
    return np.maximum(d, -y - 3)


def bone(p, n):
    v = fbm(p[:, 0], p[:, 1] * 2, p[:, 2], 0.25, 3, 6)[:, None]
    dirt = smooth(6, -1, p[:, 1])[:, None]
    return (rgb(0xF4E8CE) * (1 - v * 0.45) + rgb(0xC9A67C) * v * 0.45) * (1 - dirt * 0.45) + rgb(0xC07A4A) * dirt * 0.45


P.sculpt(q, (-29, -4, -38), (29, 36, 24), skull, bone, yaw + math.pi, 0.6, 0.75, adaptivity=0.05)
spine = []
for k, s_ in enumerate(np.arange(S['bones'][0] + 66, S['bones'][1] - 8, 7.2)):
    u = (s_ - S['bones'][0] - 66) / (S['bones'][1] - S['bones'][0] - 74)
    big = 0.72 + 0.4 * math.sin(math.pi * min(1, u * 0.9 + 0.18)) - 0.25 * u
    top = 19 * big
    i = P.i(s_)
    m, t, r = P.spot(s_, 0, top)
    spine.append(m)
    P.m.box(m, (0.9, 1.3, 1.7), BONE, r, t, 0.7)
    P.beam(m, m + UP * 3.0 * big + t * 0.8, 0.42, BONE)
    if u > 0.93:
        continue
    for sd in (-1, 1):
        broken = R.random() < 0.18
        pts, rad = [], []
        for a in np.linspace(0, 1, 11)[:7 if broken else 11]:
            ang = a * math.pi * 0.56
            lat = sd * (L.wr[i] + 1.6) * math.sin(min(ang * 1.12, math.pi / 2 + 0.2)) ** 0.8 * (1.0 if a < 0.95 else 0.97)
            pts.append(P.spot(s_, lat)[0] * [1, 0, 1] + UP * (L.pos[i, 1] - 1.2 + (top + 1.2) * max(0, 1 - a ** 1.9)) + t * 2.5 * a)
            rad.append(1.15 * (1 - 0.45 * a))
        P.tube(pts, rad, BONE, 9, 0.7)
P.tube(spine, 0.9, 0xDCCBA8, 8, 0.8)

# ---- the houses -------------------------------------------------------------------------------
P.keep(3, 0.8)
a = P.edge(HS[1] - 4, -1, 3.0)[0]
n_ = 13
P.houses(a, ht * -1, -hr, n_, tiers=4, size=4.8)
P.c.taken.append((hq[[0, 2]] - hr[[0, 2]] * 13, ht[[0, 2]], hr[[0, 2]], 42, 13))
for k in range(5):
    q = P.edge(HS[0] + 10 + k * 14, -1, 1.3)[0]
    P.lathe(q + UP * 0.1, [(0.3, 0), (0.75, 0.5), (0.8, 0.9), (0.4, 1.4), (0.5, 1.6)], R.choice((0xB4562E, 0x8E3E28, 0x2F8E8A)), 12)
for k in range(4):
    P.lamp(P.edge(HS[0] + 12 + k * 20, -1, 5, 5)[0], 0xFFB060, 800_000, 20)
# A trading post by the start
q, t, r = P.edge(S['road'][0] + 28, 1, 5)
q[1] = P.y(q[0], q[2])
P.houses(q, t, r, 5, tiers=2, size=6.4, col=(0xE8C49A, 0xDDA878), trim=0x2F9E98)
c.taken.append(((q + t * 16 + r * 6)[[0, 2]], t[[0, 2]], r[[0, 2]], 19, 9))
for s_, sd, nm, k in ((S['road'][0] - 24, 1, 'watertower', 1.25), (S['road'][0] + 78, -1, 'watertower', 1.1), (S['dunes'][0] + 120, -1, 'mine', 1.2)):
    q, t, r = P.edge(s_, sd, 9)
    if nm in P.size and c.fits(q, t, (4, 4)):
        c.prop(nm, (q[0], P.y(q[0], q[2]) - 0.2, q[2]), turned(-r * sd), k)
P.poles((S['dunes'][0] + 100, L.len + 100), 1, 36)
for x, z, a in ((-150, -40, 0.6), (30, 60, 2.0), (-60, -130, 0.3), (70, -60, -0.4)):
    y = P.y(x, z)
    if c.fits((x, y, z), (1, 0, 0), (4, 4)):
        c.prop('windmill', (x, y - 0.1, z), a, 1.3)
        c.prop('windmill.rotor', np.array([x, y + 12.36 * 1.08, z]) - np.array([math.sin(a), 0, math.cos(a)]) * 0.75 * 1.3, a, 1.3, move=2, args=(1.2, 0, 0, 0))

# ---- what grows and lies about -------------------------------------------------------------------
box = (-182, -386, 432, 182)
P.verge(['cactus0', 'cactus1', 'rock0', 'cactus2', 'rock1'], 9, off=(0.8, 6), size=(0.7, 1.25), least=1)
P.scatter(['hoodoo0', 'hoodoo1'], 34, box, lambda x, y, z: y > 3, (0.7, 1.4), 3, 3)
P.scatter(['cactus0', 'cactus1', 'cactus2'], 260, box, lambda x, y, z: y > 2, (0.8, 1.7), 1.2, 2)
P.scatter(['rock0', 'rock1', 'rock2'], 260, box, lambda x, y, z: y > -1.5, (0.6, 3.0), 1.6, 1.8)
P.scatter(['deadtree'], 60, box, lambda x, y, z: y > 2, (0.9, 1.6), 1.4)
P.scatter(['hoodoo0', 'hoodoo1', 'cactus0', 'rock2'], 220, (-620, -800, 900, 620), lambda x, y, z: x < -190 or x > 440 or z < -395 or z > 190, (1.4, 2.6), 4)

# ---- what there is to do -----------------------------------------------------------------------------
P.boxes(S['road'][0] + 80, -5.4, -1.8, 1.8, 5.4)
P.boxes(S['bones'][0] + 106, -8, -2.7, 2.7, 8)
P.boxes(S['ledge'][0] + 120, -4.4, 0, 4.4)
P.boxes(S['mesa'][0] + 100, -5.4, -1.8, 1.8, 5.4)
P.boxes(S['river'][0] + 70, -5.4, 0, 5.4)
P.boxes(S['window'][0] + 40, -4.6, 0, 4.6)
P.boxes(S['dunes'][0] + 126, -5.4, -1.8, 1.8, 5.4)
P.pads((S['road'][0] + 50, 0), (S['slot'][0] + 70, 4), (S['bones'][0] + 74, 0), (S['ledge'][0] + 70, -4.4), (S['mesa'][0] + 72, 0), (S['river'][0] + 150, 0),
       (S['homes'][0] + 70, 4.4), (S['planks'][0] + 60, -4), (S['dunes'][0] + 30, 0), (S['dunes'][0] + 150, 4.6))
P.kick(S['bones'][0] + 122, -5, 3), P.kick(S['river'][0] + 40, 4.6), P.kick(S['dunes'][0] + 170, -4.6)
for s_, a, v in ((S['road'][0] + 126, 5.5, 0.9), (S['ledge'][0] + 40, 5, 1.0), (S['homes'][0] + 40, 5.5, 1.1), (S['dunes'][0] + 84, 6, 0.9)):
    c.mark('mover', s_, a, v)
for s_, d in ((S['bones'][0] + 88, 6), (S['river'][0] + 110, -5)):
    P.island(s_, d, 2.0)
    q = P.spot(s_, d)[0]
    c.prop('hoodoo0', q - UP * 0.2, 1.0, 4.0 / (2 * min(P.size['hoodoo0'][4], P.size['hoodoo0'][5])))
P.save(0)
