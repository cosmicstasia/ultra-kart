"""Tanglewood Temple: from a drowned plaza into the mouth of a stone giant, up behind the falls,
through a hollow tree and out along its limb, over a broken rope bridge, and down the middle of a
pyramid to the river.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from place import *

Z = 1.12
P = Place('tangle', [
    #  x     z     y    half  left   right
    (-74,    0,   4.0, 9.0,  10.5, 10.5, 'plaza'),
    (-10,    0,   4.0, 9.0,  10.5, 10.5),
    (52,     6,   4.4, 8.8,  10.,  10.),
    (104,   34,   5.6, 8.4,  9.4,  9.4, 'giant'),
    (124,   84,   7.6, 8.2,  9.2,  9.2),
    (108,  132,   9.6, 8.2,  9.2,  9.2),
    (134,  176,  12.0, 8.2,  9.2,  9.2),
    (128,  222,  14.6, 8.4,  9.6,  9.6, 'climb'),
    (150,  266,  17.4, 8.4,  9.6,  9.6),
    (140,  314,  20.0, 8.2,  9.2,  9.2, 'tree'),
    (104,  342,  22.0, 7.8,  8.6,  8.6),
    (58,   346,  23.6, 7.6,  8.4,  8.4, 'ropes'),
    (12,   334,  24.0, 7.6,  8.4,  8.4),
    (-34,  322,  24.0, 7.6,  8.4,  8.4),
    (-82,  324,  24.0, 8.2,  9.2,  9.2, 'gate'),
    (-122, 300,  23.6, 8.2,  9.2,  9.2),
    (-132, 254,  21.0, 8.2,  9.2,  9.2, 'pyramid'),
    (-126, 208,  15.6, 8.2,  9.2,  9.2),
    (-134, 162,  10.4, 8.4,  9.4,  9.4),
    (-122, 116,   6.0, 9.0,  11.,  11., 'river'),
    (-146,  74,   1.8, 9.0,  12.,  12.),
    (-184,  40,  -0.3, 9.0,  12.,  12.),
    (-176,   2,   2.4, 9.0,  11.5, 11.5),
    (-128,  -8,   3.6, 9.0,  11.,  11.),
], ['jungle'], seed=21, zoom=Z)
L, S, c, R, on = P.L, P.S, P.c, P.R, P.on
STONE, DARK, GOLD, WOOD, LEAF, MOSS_ = 0x9A977C, 0x6E6E58, 0xE8B848, 0x7E5C3E, 0x4C8E38, 0x6F9440

cave = on('giant', 14, -4)
P.tunnel(cave, 12.5, 0.4, 2.0, 16)
hollow = on('tree', 4, -14)
P.indoor(on('tree', 8, -22), 0.5, 10)
rope = on('ropes', 6, -8)
P.deck((S['tree'][1] - 22, rope[1]))
lip = S['ropes'][0] + 70
P.jump(lip, 15)
inner = on('pyramid', 6, -16)
P.indoor(inner, 0.45, 12)
P.camber(on('climb', 10, -10), 1.2, 2)
RIVER = [(x * Z, z * Z) for x, z in ((40, 520), (-4, 420), (-14, 330), (-20, 260), (-22, 190), (-46, 122), (-130, 70), (-190, 44), (-260, 60), (-460, 20))]


def river(x, z):
    best = np.full(np.shape(x), 1e9)
    for (ax, az), (bx, bz) in zip(RIVER, RIVER[1:]):
        t = np.clip(((x - ax) * (bx - ax) + (z - az) * (bz - az)) / ((bx - ax) ** 2 + (bz - az) ** 2), 0, 1)
        best = np.minimum(best, np.hypot(x - ax - (bx - ax) * t, z - az - (bz - az) * t))
    return best + 12 * (fbm(x, 0, z, 0.03, 2, 3) - 0.5)


def height0(x, z):
    n = fbm(x, 0, z, 0.018, 4, 5)
    up = 19 * smooth(130, 330, z) + 12 * (n - 0.45) + 14 * smooth(300, 420, z) * n
    y = 3.4 + up
    # Pools round the plaza
    y = mix(y, -2.2, smooth(0.54, 0.6, fbm(x, 0, z, 0.022, 2, 31)) * smooth(60, 20, z) * smooth(20, 40, np.abs(z)))
    w = 16 + 0.10 * np.maximum(z, 0)
    return mix(-3.4, y, smooth(w * 0.75, w * 0.75 + 14, river(x, z)))


ground = P.settle(height0, 40, 4, low=0.2, skip=[on('tree', 40, 0)])
g = P.land((-262, -8, -110), (262, 66, 475), ground)
P.crag((118 * Z, 108 * Z), (66, 72), lambda x, z: 40 + 9 * (fbm(x, 0, z, 0.03, 2, 8) - 0.5), rough=0.7, seed=3)
for x, z, a, b, t, s_ in ((214, 180, 34, 60, 52, 31), (30, 200, 30, 36, 34, 32), (-230, 200, 30, 60, 56, 33), (200, 20, 34, 40, 34, 34), (0, 440, 60, 26, 60, 35), (-150, 420, 70, 26, 58, 36), (224, 400, 30, 60, 62, 37), (-215, -80, 40, 20, 30, 38), (60, -92, 60, 16, 26, 39)):
    P.crag((x, z), (a, b), t, rough=0.8, seed=s_)

# ---- the pyramid is part of the land, faced with stone --------------------------------------------
pc, pt, pr = P.spot(sum(inner) / 2)
pyaw = math.atan2(-pt[0], -pt[2])
BASE, STEP, WIDE = 1.0, 5.8, 6.0
P.roads(slope=0.9, side=1.6, open_=0.5, cliffs=0.5, skip=[inner])
# The way through it
idx = P.run((inner[0] - 9, inner[1] + 9))
g.road(L, idx, P.prof, over=0.4, side=5.5, slope=1, open_=3.0)


def weigh(p, n, shade):
    soil, grow, rock, _ = P.wild(p, n, shade, (0.4, 1.8), (0.82, 0.62), bare=0.25)
    return soil, grow, rock, 0 * rock


P.skin(weigh, 0.06)


def far(x, z):
    away = np.maximum(np.maximum(-262 - x, x - 262), np.maximum(-110 - z, z - 475))
    return height0(x, z) + smooth(0, 260, away) * 150 * np.maximum(fbm(x, 0, z, 0.0075, 4, 40) - 0.25, 0)


P.hills(far, (-840, -720, 840, 1080), 12, weigh)

# ---- the road ---------------------------------------------------------------------------------------
P.lay((2, on('giant', 10, 10), 12), (2, on('climb', 0, 0), 10), (1, (S['tree'][1] - 22, rope[1]), 3), (2, on('gate', 6, -4), 10), (0, inner, 6), (2, on('river', 4, -20), 14), soft=2)
P.walls()
ruin = ([(-0.4, 0.75, 0.7, STONE)], (5, 1.3, 0.55, DARK))
for sp in ((S['river'][1] - 40, L.len + cave[0] - 2), on('gate', -4, 2), (S['pyramid'][1] - 16, S['river'][0] + 30)):
    P.fence(sp, 0, *ruin)
vine = ([(0.5, 0.64, 0.12, WOOD), (1.0, 1.14, 0.12, WOOD)], (3, 1.3, 0.14, 0x64462E))
P.fence((cave[1], hollow[0]), 0, *vine), P.fence((S['river'][0] + 30, S['river'][1] - 40), 0, *vine)
P.fence(cave, 0, [(-0.4, 0.5, 0.5, DARK)])
P.curb((0xE8D8A0, 0x7C8A50), skip=(cave, inner, (S['tree'][0], rope[1]), on('river', 30, -40)))

# ---- the stone giant -----------------------------------------------------------------------------------
q, t, r = P.spot(cave[0] - 2)
yaw = turned(-t)


def giant(x, y, z):
    ax = np.abs(x)
    d = smin(d_egg(x, y - 17, z - 4, (27, 26, 17)), d_box(x, y - 3, z - 3, (24, 9, 14), 5), 4)
    d = smin(d, d_box(x, y - 27.5, z + 12, (19, 2.6, 4.5), 2), 3)                          # brow
    d = smin(d, d_egg(x, y - 20, z + 14.5, (4.2, 7.4, 6)), 2)                              # nose
    d = smin(d, d_egg(ax - 5, y - 15.6, z + 14, (3.4, 2.6, 4)), 1.5)
    d = smin(d, d_egg(ax - 18, y - 16, z + 8.5, (6.5, 6, 6)), 3)                           # cheeks
    d = np.minimum(d, d_box(ax - 28, y - 18, z - 2, (3.2, 9, 5), 1.5))                     # ears
    d = np.minimum(d, np.hypot(np.hypot(ax - 28.5, y - 8.5) - 3.2, z - 1) - 1.1)
    for k in range(-3, 4):                                                                 # headdress
        X, Y = turn(x, y - 30, k * 0.30)
        d = np.minimum(d, d_box(X, Y - 11.5, z - 3, (2.9, 9.5, 3), 1.2))
    d = np.minimum(d, d_box(x, y - 32, z + 3, (23, 2.4, 9), 1))
    mouth = np.maximum(np.hypot(x, np.maximum(y - 4.5, 0) * 1.3) - 12.6, -y - 5)
    lips = np.maximum(np.maximum(np.hypot(x, np.maximum(y - 4.5, 0) * 1.3) - 15.6, z + 6), -z - 16.5)
    d = smin(d, np.maximum(lips, -y - 4), 1.2)
    d = smax(d, -mouth, 0.7)
    d = smax(d, -d_egg(ax - 10.2, y - 22.2, z + 15.5, (4.6, 2.9, 4.6)), 0.6)                 # eyes
    for k in range(-3, 4):                                                                 # teeth
        d = np.minimum(d, d_box(x - k * 3.1, y - (13.6 - 0.16 * k * k * 1.6), z + 9, (1.35, 1.8, 1.6), 0.4))
    return np.maximum(d, -y - 5) - 0.35 * (fbm(x, y, z, 0.3, 2, 6) - 0.5)


def carved(p, n):
    v = fbm(p[:, 0], p[:, 1], p[:, 2], 0.16, 4, 6)[:, None]
    base = rgb(0xAEAA8C) * (0.72 + 0.5 * v)
    green = np.clip(smooth(0.35, 0.8, n[:, 1:2]) * smooth(0.36, 0.52, v) + 0.5 * smooth(0.55, 0.66, v) + 0.4 * smooth(6, 0, p[:, 1:2]), 0, 1)
    return base * (1 - green) + rgb(0x5E8A3A) * (0.7 + 0.6 * v) * green


P.sculpt(q, (-36, -5, -20), (36, 54, 23), giant, carved, yaw, 0.55, 0.9, adaptivity=0.03)
for sd in (-1, 1):
    e = q - t * -13.2 * -1 + r * sd * 10.2 + UP * 22.0
    P.lathe(e - UP * 1.6, [(0.1, 0), (1.6, 0.6), (2.1, 1.6), (1.6, 2.6), (0.1, 3.2)], 0xFFB040, 14, 0.5, GLOW)
P.lamp(q - t * 20 + UP * 16, 0xFFA850, 2_500_000, 36)

# The cave behind it: a glowing pool, crystals and mushrooms along the walls
for s_ in np.arange(cave[0] + 14, cave[1] - 6, 6.5):
    sd = R.choice((-1, 1))
    q, t, r = P.edge(s_, sd, R.uniform(0.9, 2.0))
    for _ in range(R.randint(2, 5)):
        h, k = R.uniform(0.5, 2.0), R.uniform(0.35, 1.0)
        p = q + t * R.uniform(-1.8, 1.8) + r * sd * R.uniform(-0.3, 0.6) - UP * 0.2
        col = R.choice((0x58F0D0, 0x6AC8FF, 0xB8F060))
        P.tube([p, p + UP * h], [0.12 * k + 0.05, 0.09 * k + 0.04], 0xE8E4C8, 6)
        P.lathe(p + UP * h, [(0.05, 0.52 * k), (0.5 * k, 0.4 * k), (0.8 * k, 0), (0.1, -0.05)][::-1], col, 10, 0.3, GLOW)
for s_ in np.arange(cave[0] + 20, cave[1], 34):
    P.lamp(P.spot(s_, 0, 7)[0], 0x7AF0D8, 1_400_000, 30)

# ---- the hollow tree --------------------------------------------------------------------------------------
tc, tt, tr = P.spot(S['tree'][0] + 34)
tyaw = turned(tt)
base = tc[1] - 1


def trunk(x, y, z):
    a, r_ = np.arctan2(z, x), np.hypot(x, z)
    flare = 25 + 17 * np.exp(-np.maximum(y + 4, 0) / 7.0) * (0.55 + 0.45 * np.cos(a * 7 + 0.6)) + 1.6 * np.cos(a * 11 + y * 0.05) * 1.0 - 0.10 * np.maximum(y, 0)
    d = (r_ - flare) * 0.75
    room = np.maximum(np.hypot(r_, np.maximum(y - 7, 0) * 1.3) - 19.5, -y - 9)
    i, lat, _ = NEAR
    way = np.maximum(np.hypot(lat, np.maximum(y + base - ROADY - 3.5, 0) * 1.25) - 11.6, ROADY - 0.5 - (y + base))
    d = smax(d, -np.minimum(room, way), 1.0)
    return np.maximum(d, -y - 9)


vx = 0.8
gx, gz = np.arange(-46, 46.01, vx), np.arange(-46, 46.01, vx)
GX, GZ = np.meshgrid(gx, gz, indexing='ij')
wi, wl, wa = L.nearest(GX + tc[0], GZ + tc[2], P.run((S['tree'][0] - 30, S['tree'][1] + 30)))
NEAR = (wi[:, None, :], wl[:, None, :], wa[:, None, :])
ROADY = (L.pos[wi, 1])[:, None, :]


def bark(p, n):
    a = np.arctan2(p[:, 2], p[:, 0])
    v = fbm(a * 9, p[:, 1] * 0.10, 0 * a, 1.0, 4, 7)[:, None]
    base_ = mix(rgb(0x5E4430), rgb(0x9A7650), smooth(0.3, 0.7, v))
    green = (smooth(0.5, 0.9, n[:, 1:2]) + smooth(0.62, 0.72, fbm(p[:, 0], p[:, 1], p[:, 2], 0.09, 3, 12)[:, None])) * 0.8
    return base_ * (1 - np.clip(green, 0, 1)) + rgb(0x6C9A3E) * np.clip(green, 0, 1)


P.sculpt((tc[0], base, tc[2]), (-46, -9, -46), (46, 56, 46), trunk, bark, 0, vx, 0.95, adaptivity=0.03)
for k in range(9):            # limbs
    a = k * 0.7 + 0.2
    d = np.array([math.cos(a), 0, math.sin(a)])
    o = np.array([tc[0], base, tc[2]])
    pts = [o + d * 14 + UP * 44, o + d * 26 + UP * (54 + k % 3 * 3), o + d * 38 + UP * (60 + k % 3 * 4), o + d * 50 + UP * (62 + k % 3 * 5)]
    P.tube(pts, [7, 5, 3.4, 1.6], 0x7A5A3E, 9, 0.95)


def crown(x, y, z):
    d = np.full(np.broadcast(x, y, z).shape, 1e9)
    for k in range(13):
        a = k * 2.4
        q_ = 0 if k == 0 else 20 + 27 * ((k * 0.618) % 1)
        d = smin(d, d_egg(x - math.cos(a) * q_, y - 10 - 9 * ((k * 0.37) % 1), z - math.sin(a) * q_, (22, 11.5, 22)), 3)
    return d + 5.0 * (fbm(x, y, z, 0.14, 3, 9) - 0.5)


def leafy(p, n):
    v = fbm(p[:, 0], p[:, 1], p[:, 2], 0.2, 3, 15)[:, None]
    return mix(rgb(0x2F6E2C), rgb(0x86C04A), np.clip(0.55 * smooth(-0.4, 0.9, n[:, 1:2]) + 0.7 * (v - 0.25), 0, 1))


P.sculpt((tc[0], base + 58, tc[2]), (-74, -8, -74), (74, 36, 74), crown, leafy, 0, 1.6, 0.95, adaptivity=0.02)
for k in range(26):          # vines
    a, q_ = R.uniform(0, 6.28), R.uniform(26, 60)
    p = np.array([tc[0] + math.cos(a) * q_, base + 62, tc[2] + math.sin(a) * q_])
    P.tube([p + UP * -u * R.uniform(18, 40) + np.array([math.sin(u * 3), 0, math.cos(u * 2)]) * 0.8 for u in np.linspace(0, 1, 6)], 0.16, 0x5E8A3A, 5, 0.9)
for k in range(16):          # lanterns of fungus inside
    a = k * 0.39 + 0.1
    p = np.array([tc[0] + math.cos(a) * 18.8, base + 6 + (k * 7 % 11), tc[2] + math.sin(a) * 18.8])
    i, lat, _ = L.nearest(np.array([p[0]]), np.array([p[2]]), P.run((S['tree'][0] - 30, S['tree'][1] + 30)))
    if abs(lat[0]) > 11:
        P.lathe(p, [(0.1, -0.3), (1.6, 0), (1.3, 0.6), (0.1, 0.9)], R.choice((0xFFD070, 0xFFB850)), 12, 0.35, GLOW)
P.lamp((tc[0], base + 12, tc[2]), 0xFFC070, 3_500_000, 44)
c.taken.append((tc[[0, 2]], np.array([1.0, 0]), np.array([0, 1.0]), 36, 36))
# The limb that the road follows out over the gorge
limb = (S['tree'][1] - 40, S['ropes'][0] + 10)
P.shell(limb, [(-1, 0.6, 0.4), (-1, 0.7, -1.0), (-0.86, 0, -3.6), (-0.5, 0, -5.8), (0, 0, -6.6), (0.5, 0, -5.8), (0.86, 0, -3.6), (1, 0.7, -1.0), (1, 0.6, 0.4)], col=[0x8A6848, 0x7A5A3E, 0x6E5036, 0x644830], both=True, rough=0.95, caps=0xA88860)

# ---- the rope bridge -------------------------------------------------------------------------------------------
br = (S['ropes'][0] + 8, rope[1])
P.slab(br, 0.35, WOOD, 0x5E4630)
for sp in ((br[0], lip), (lip + 15, br[1])):
    for sd in (-1, 1):
        n_ = max(1, round((sp[1] - sp[0]) / 20))
        ends = np.linspace(sp[0], sp[1], n_ + 1)
        for e in ends:
            p = P.edge(e, sd, 0.3)[0]
            P.tube([p - UP * 2, p + UP * 3.4], [0.42, 0.34], 0x6A4A30, 8), P.tube([p + UP * 2.7, p + UP * 3.2], 0.5, 0xC8A868, 8)
        for e0, e1 in zip(ends, ends[1:]):
            u = np.linspace(0, 1, 10)
            top = [P.edge(mix(e0, e1, v), sd, 0.3, 3.0 - 1.9 * 4 * v * (1 - v))[0] for v in u]
            P.tube(top, 0.13, 0xC8A868, 6, caps=False)
            P.tube([P.edge(mix(e0, e1, v), sd, 0.3, 0.5)[0] for v in u], 0.09, 0xC8A868, 5, caps=False)
            for v, a in zip(u[1:-1], top[1:-1]):
                P.beam(a, P.edge(mix(e0, e1, v), sd, 0.3, -0.2)[0], 0.05, 0xB89858)
for e in (lip, lip + 15):       # frayed planks
    for lat in np.arange(-7.5, 7.6, 1.5):
        q, t, r = P.spot(e, lat, -0.25)
        sg = 1 if e == lip else -1
        P.beam(q - t * sg * 0.5, q + t * sg * R.uniform(0.4, 2.2) - UP * R.uniform(0, 0.5), (0.6, 0.12), WOOD)

# ---- inside the pyramid -------------------------------------------------------------------------------------------
P.shell((inner[0] - 1, inner[1] + 1), [(-1, 0.05, 0.02), (-1, 5.0, 0.02), (-1, 5.0, 8.0), (-1, 3.6, 8.0), (-1, 3.6, 9.6), (-1, 1.8, 9.6), (-1, 1.8, 11.2), (-0.9, 0, 11.2), (-0.9, 0, 12.8), (0.9, 0, 12.8), (0.9, 0, 11.2), (1, 1.8, 11.2),
                                        (1, 1.8, 9.6), (1, 3.6, 9.6), (1, 3.6, 8.0), (1, 5.0, 8.0), (1, 5.0, 0.02), (1, 0.05, 0.02)], w=(1, 0, 0), col=0)
P.shell((inner[0] - 1, inner[1] + 1), [(-1, 7.4, -8), (-1, 7.0, 15.2), (1, 7.0, 15.2), (1, 7.4, -8)], w=(1, 0, 0), col=0, out=True)
for s_ in (inner[0] - 1, inner[1] + 1):
    q, t, r = P.spot(s_)
    for sd in (-1, 1):
        P.block(q + r * sd * 16.4 + UP * 4, (2.3, 10.5, 2.4), r, t, (1, 0, 0))
    P.block(q + UP * 15.0, (20, 2.3, 2.8), r, t, (1, 0, 0))
    P.m.box(q + UP * 14.6 + t * (-2.9 if s_ < sum(inner) / 2 else 2.9), (2.0, 1.3, 0.2), GOLD, r, t, 0.3)
for k, s_ in enumerate(np.arange(inner[0] + 9, inner[1] - 4, 11)):
    for sd in (-1, 1):
        q, t, r = P.edge(s_, sd, 2.6)
        q[1] = P.spot(s_)[0][1]
        if (k + (sd > 0)) % 2:
            c.prop('guardian', q, turned(-r * sd), 0.8)
        else:
            for _ in range(5):
                a, h = R.uniform(0, 6.28), R.uniform(0.9, 1.9)
                p = q + np.array([math.cos(a), 0, math.sin(a)]) * R.uniform(0, 1.3)
                P.lathe(p, [(h * 1.1, -0.1), (h * 0.85, h * 0.35), (h * 0.4, h * 0.7), (0.02, h * 0.85)], GOLD, 11, 0.25)
            p = q + UP * 1.2
            P.lathe(p, [(0.3, 0), (0.75, 0.5), (0.9, 1.2), (0.4, 1.8), (0.6, 2.1)], 0xF2C860, 12, 0.2)
        w = P.edge(s_ + 5.5, sd, 4.7, 4.2)[0]
        P.tube([w, w - r * sd * 0.9 + UP * 0.4], 0.14, DARK, 6)
        P.lathe(w - r * sd * 0.9 + UP * 0.4, [(0.1, 0), (0.45, 0.5), (0.35, 1.1), (0.05, 1.9)], 0xFFA040, 9, 0.75, GLOW)
    if k % 2 == 0:
        P.lamp(P.spot(s_, 0, 7)[0], 0xFFB060, 1_500_000, 28)
# The pyramid itself, with a stair up to the temple on top
ends = [P.spot(inner[0] - 1)[0], P.spot(inner[1] + 1)[0]]
HALF = 60
P.tiers(pc, pyaw, BASE, HALF, STEP, WIDE, 9, (1, 0, 0), way=(inner[0] - 1, inner[1] + 1), wide=6.0, high=14.0, trim=0xB8B090)
o = np.array([pc[0], BASE + 9 * STEP, pc[2]])
ax_, az_ = np.array([math.cos(pyaw), 0, -math.sin(pyaw)]), np.array([math.sin(pyaw), 0, math.cos(pyaw)])
P.block(o + UP * 4, (11, 4.4, 9), ax_, az_, (1, 0, 0)), P.block(o + UP * 9.4, (12.4, 1.2, 10.4), ax_, az_, (1, 0, 0)), P.block(o + UP * 13, (9, 2.8, 5), ax_, az_, (1, 0, 0))
for sd in (-1, 1):
    P.m.box(o + UP * 3 + az_ * sd * 9.05, (2.2, 3.2, 0.1), 0x1E1C18, ax_, az_)
    P.m.box(o + UP * 13 + az_ * sd * 5.1, (6, 1.6, 0.2), GOLD, ax_, az_, 0.35)
    for k in range(40):
        y = BASE + 9 * STEP - 0.6 - k * 1.3
        i = (BASE + 9 * STEP - y) / STEP
        d = HALF - (8 - i) * WIDE + 0.5
        o_ = np.array([pc[0], y, pc[2]]) + az_ * sd * (d - 3.4)
        i_, lat, _ = L.nearest(o_[:1] + az_[0] * sd * np.linspace(-4, 4, 5), o_[2:] + az_[2] * sd * np.linspace(-4, 4, 5), P.run(inner))
        low = max(y - 7, L.pos[i_, 1].max() + 13.6)
        if y > low + 1.5:
            h = (y - low) / 2
            P.m.box(o_ - UP * h, (4.6, h, 3.4), 0xC8C09C, ax_, az_, 0.95)
            for u in (-5.4, 5.4):
                P.m.box(o_ - UP * (h - 0.6) + ax_ * u, (0.9, h, 3.5), 0xA8A080, ax_, az_, 0.95)

# ---- ruins and jungle ------------------------------------------------------------------------------------------------
P.keep(3, 0.8)
c.taken.append((pc[[0, 2]], ax_[[0, 2]], az_[[0, 2]], 64, 64))
q, t, r = P.spot(cave[0] - 2)
c.taken.append((q[[0, 2]], r[[0, 2]], t[[0, 2]], 38, 20))
for k, s_ in enumerate(np.arange(S['river'][1] - 40, L.len + S['giant'][0] - 6, 13)):
    for sd in (-1, 1):
        q, t, r = P.edge(s_, sd, 2.4)
        nm = 'torch' if k % 3 == 1 else R.choice(('pillar0', 'pillar0', 'pillar1'))
        if c.fits(q, t, (1.2, 1.2)):
            c.prop(nm, q - UP * 0.4, turned(-r * sd), 1.25 if nm != 'torch' else 1.1)
P.row(['guardian'], on('plaza', 0, 0), 0, 6, (26, 40), 1.2, 'in', 5)
for s_ in (S['plaza'][0] + 116, S['gate'][0] + 46):          # broken arches
    q, t, r = P.spot(s_)
    for sd in (-1, 1):
        P.block(q + r * sd * 13.4 + UP * 5, (1.9, 6.5, 1.9), r, t, (1, 0, 0)), P.block(q + r * sd * 13.4 + UP * 11.7, (2.5, 0.6, 2.5), r, t, (1, 0, 0))
    P.block(q + UP * 13.4, (15.4, 1.3, 1.8), r, t, (1, 0, 0)), P.block(q + UP * 15.6, (7, 1.0, 1.5), r, t, (1, 0, 0))
    P.m.box(q + UP * 13.6 - t * 1.85, (1.2, 0.9, 0.15), GOLD, r, t, 0.3)
box = (-250, -100, 250, 465)
P.row(['jungletree0', 'jungletree1'], on('climb', 0, 0), 0, 1.5, (4, 9), (1.0, 1.4), 'in', 6)
P.row(['jungletree0', 'jungletree1'], on('river', 0, 0), 0, 2.5, (10, 22), (1.0, 1.3), 'in', 6, least=0.6)
P.scatter(['jungletree0', 'jungletree1'], 330, box, lambda x, y, z: y > 1.2, (0.9, 1.7), 3.2, 3)
P.scatter(['banana'], 90, box, lambda x, y, z: y > 0.9, (0.9, 1.5), 1.6)
P.verge(['fern0', 'fern1', 'banana', 'rock0', 'fern0'], 3.4, size=(0.8, 1.5), least=0.5)
P.scatter(['fern0', 'fern1'], 170, box, lambda x, y, z: y > 0.8, (0.8, 1.8), 1.2, 1.5)
P.scatter(['lotus'], 90, (-250, -100, 250, 130), lambda x, y, z: y < -1, (0.9, 1.7), 0.9)
P.scatter(['rock0', 'rock1', 'rock2'], 130, box, None, (0.7, 2.8), 1.5, 1.5)
P.scatter(['pillar1', 'pillar0', 'guardian'], 46, box, lambda x, y, z: y > 1.5, (0.9, 1.5), 1.6)
P.scatter(['jungletree0', 'jungletree1'], 380, (-560, -430, 560, 800), lambda x, y, z: (x < -262 or x > 262 or z < -110 or z > 475) and y > 1.5, (1.5, 2.8), 5)

# ---- what there is to do --------------------------------------------------------------------------------------------------
P.boxes(S['plaza'][0] + 84, -5.6, -1.9, 1.9, 5.6)
P.boxes(S['giant'][0] + 90, -4.8, 0, 4.8)
P.boxes(S['climb'][0] + 64, -5, -1.7, 1.7, 5)
P.boxes(S['gate'][0] + 26, -4.8, 0, 4.8)
P.boxes(S['river'][0] + 30, -5.4, -1.8, 1.8, 5.4)
P.boxes(S['river'][1] - 30, -5, 0, 5)
P.pads((S['plaza'][0] + 50, 0), (S['giant'][0] + 60, -4.4), (S['climb'][0] + 30, 4.4), (lip - 30, 0), (S['pyramid'][0] + 30, 0), (S['river'][0] + 110, 0), (S['river'][0] + 190, -4.6))
P.kick(S['plaza'][0] + 140, -4.6), P.kick(S['climb'][0] + 96, -4.4), P.kick(S['river'][0] + 70, 4.6)
for s_, a, v in ((S['plaza'][0] + 100, 6, 1.0), (S['pyramid'][0] + 60, 6, 1.2), (S['pyramid'][0] + 100, 6, 1.3), (S['river'][0] + 220, 6, 1.0)):
    c.mark('mover', s_, a, v)
P.save(0)
