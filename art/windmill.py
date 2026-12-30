"""Windmill Meadows: over a covered bridge, round and round a hill, through the great mill on top
and off over the road below, then sunflowers, a ford, a pasture full of cows and somebody's barn.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from place import *

P = Place('windmill', [
    #  x     z     y    half  left   right
    (-70,   20,  4.0,  8.5,  9.5,  9.5, 'farm'),
    (-10,   20,  4.0,  8.5,  9.5,  9.5),
    (50,    14,  4.2,  8.5,  10.,  10.),
    (104,   -4,  4.8,  8.0,  9.0,  9.0, 'bridge'),
    (160,  -22,  5.2,  7.6,  8.4,  8.4),
    (206,  -28,  6.0,  8.4,  11.,  11., 'hill'),
    (268,  -28,  9.5,  8.6,  11.,  11.),
    (326,  -56,  13.5, 8.6,  11.,  11.),
    (352, -112,  18.0, 8.6,  11.,  11.),
    (334, -172,  22.5, 8.6,  11.,  11.),
    (280, -204,  26.5, 8.6,  11.,  11.),
    (224, -190,  30.0, 8.4,  10.,  10.),
    (200, -146,  33.0, 8.4,  10.,  10.),
    (222, -108,  35.0, 8.2,  9.2,  9.2),
    (262, -104,  35.5, 7.8,  8.6,  8.6, 'mill'),
    (306, -112,  35.5, 7.8,  8.6,  8.6, 'leap'),
    (372, -124,  29.0, 8.6,  10.,  10.),
    (424, -152,  23.0, 9.0,  12.,  12., 'gold'),
    (436, -206,  17.0, 9.0,  12.,  12.),
    (396, -254,  12.5, 9.0,  12.,  12.),
    (330, -270,  8.5,  9.0,  12.,  12.),
    (262, -272,  5.0,  9.0,  12.,  12.),
    (196, -276,  1.0,  9.5,  12.,  12., 'ford'),
    (150, -278, -0.35,  9.5,  12.,  12.),
    (108, -276,  1.2,  10.,  13.,  13., 'pasture'),
    (48,  -262,  5.0,  15.,  18.,  18.),
    (-14, -236,  7.0,  15.,  18.,  18.),
    (-66, -204,  7.6,  8.4,  9.4,  9.4, 'barn'),
    (-104, -174, 7.4,  8.0,  9.0,  9.0),
    (-140, -130, 6.6,  8.6,  12.,  12., 'home'),
    (-146, -72,  5.4,  8.6,  12.,  12.),
    (-150, -18,  4.4,  8.6,  11.,  11.),
    (-122,  16,  4.0,  8.6,  9.6,  9.6),
], ['coast', 'meadow'], seed=7, zoom=0.9)
L, S, c, R, on = P.L, P.S, P.c, P.R, P.on

MILL = P.L.frame(sum(S['mill']) / 2)[0]
P.flat(on('farm', -20, -10)); P.flat(on('mill', -14, 20)); P.flat(on('bridge', -4, 4)); P.flat(on('barn', -8, 8))
P.waves(on('gold', 30, -10), 1.5, 34)
P.waves(on('home', 24, -40), 0.9, 26)
over = on('leap', 16, -4)
P.deck(over)
P.deck(on('bridge', 10, -8))
P.indoor(on('bridge', 8, -6), 0.55, 10)
P.indoor(on('barn', 6, -6), 0.4, 10)

RIVER = [(x * 0.9, z * 0.9) for x, z in [(168, 200), (150, 90), (130, 10), (138, -60), (128, -130), (160, -200), (148, -280), (170, -360), (150, -520)]]


def river(x, z):
    best = np.full(np.shape(x), 1e9)
    for (ax, az), (bx, bz) in zip(RIVER, RIVER[1:]):
        t = np.clip(((x - ax) * (bx - ax) + (z - az) * (bz - az)) / ((bx - ax) ** 2 + (bz - az) ** 2), 0, 1)
        best = np.minimum(best, np.hypot(x - ax - (bx - ax) * t, z - az - (bz - az) * t))
    return best + 5 * (fbm(x, 0, z, 0.04, 2, 3) - 0.5)


def height(x, z):
    r = river(x, z)
    v = fbm(x, 0, z, 0.011, 4, 5)
    y = 3.4 + 15 * (v - 0.42) + 3 * (fbm(x, 0, z, 0.04, 3, 8) - 0.5)
    hill = np.hypot(x - 248, (z + 106) * 1.05)
    y = y + 27 * smooth(140, 20, hill) + 9 * smooth(270, 60, np.hypot(x - 351, z + 189))
    y = np.maximum(y, 1.6)
    return mix(-2.6, y, smooth(7, 34, r)) + 0 * z


height0 = height
height = P.settle(height0, 62, 4, low=0.3)
g = P.land((-225, -9, -345), (470, 64, 122), height)
P.roads(slope=0.5, side=3.0, over=0.14, open_=1.2, bare=[on('bridge', 10, -8)])


def weigh(p, n, shade):
    soil, grass, rock, pave = P.wild(p, n, shade, (0.3, 1.2), (0.74, 0.58))
    return soil, grass, rock, pave


P.skin(weigh, 0.04)


def far(x, z):
    ridge = fbm(x, 0, z, 0.006, 4, 40)
    away = np.maximum(np.maximum(-225 - x, x - 470), np.maximum(-345 - z, z - 122))
    return height0(x, z) + smooth(20, 300, away) * 105 * ridge ** 1.6


P.hills(far, (-900, -1000, 1160, 780), 14, lambda p, n, s: weigh(p, n, s))

# ---- the road ------------------------------------------------------------------------
P.lay((1, on('bridge', 0, 0), 5), (1, on('leap', 14, -2), 3), (1, on('barn', 0, 0), 5), (2, on('gold', 40, 0), 20), (2, on('ford', -10, 14), 16), (3, on('pasture', 24, -30), 14),
      (2, on('mill', -12, 14), 6), soft=2)
P.walls()
WOOD, WHITE, RED = 0xA9743F, 0xFFF8EA, 0xC23B2C
white = ([(0.35, 0.55, 0.09, WHITE), (0.85, 1.07, 0.09, WHITE)], (3, 1.25, 0.11, WHITE))
brown = ([(0.35, 0.52, 0.1, WOOD), (0.8, 0.98, 0.1, WOOD)], (3, 1.2, 0.13, 0x8E5E34))
for sp in (on('farm', 0, 0), on('hill', 0, 0), on('home', 0, 0)):
    P.fence(sp, 0, *white)
for sp in (on('gold', 0, 0), on('pasture', 6, -6)):
    P.fence(sp, 0, *brown)
P.fence(on('ford', 0, -18), 0, [(0.55, 0.68, 0.08, 0xE8D9B0)], (4, 1.1, 0.13, 0x8E5E34))
P.fence((S['pasture'][0] - 18, S['pasture'][0] + 6), 0, [(0.55, 0.68, 0.08, 0xE8D9B0)], (4, 1.1, 0.13, 0x8E5E34))
P.fence(over, 0, [(0.3, 0.5, 0.12, WHITE), (0.75, 0.95, 0.12, WHITE)], (3, 1.15, 0.13, WHITE))
P.sides(on('farm'), 0.5, 0.18, 0xFFF8EA)
P.sides(on('hill'), 0.5, 0.18, 0xFFF8EA)
P.sides(on('home'), 0.5, 0.18, 0xFFF8EA)
for a in ('farm', 'hill', 'home'):
    P.line(on(a, 4, -4), 0, 0.2, 0xF9D35E, 0.85, 4, 5)
P.curb((0x3FA052, 0xFFF8EA), skip=(on('bridge'), on('ford', -30, 30), on('mill'), on('leap'), on('barn')))

# ---- the covered bridge -----------------------------------------------------------------
def shed(span, wall, trim, roof, high=6.4, peak=10.2, lean=0.9, boards=True):
    """A timber building the road runs through."""
    for idx in P.solid_runs(span):
        l, r = P.rim(-1), P.rim(1)
        k = idx[::4]
        if k[-1] != idx[-1]:
            k = np.append(k, idx[-1])
        at = lambda i, sd, off, up: L.pos[i] + L.right[i] * sd * ((l, r)[sd > 0][0][i] + off) * 1.0 + UP * up
        for a, b in zip(k, k[1:]):
            for sd in (-1, 1):
                for y in (0.9, 3.2, high):
                    P.beam(at(a, sd, 0.35, y), at(b, sd, 0.35, y), 0.17, trim)
                P.beam(at(a, sd, 0.35, 0.2), at(b, sd, 0.35, high), 0.13, trim)
                P.beam(at(b, sd, 0.35, 0.2), at(a, sd, 0.35, high), 0.13, trim)
                # Boards below, open above
                f = [at(a, sd, 0.62, -0.6), at(b, sd, 0.62, -0.6), at(b, sd, 0.62, 2.6 if boards else high), at(a, sd, 0.62, 2.6 if boards else high)]
                P.m.face(f if sd > 0 else f[::-1], wall); P.m.face(f[::-1] if sd > 0 else f, wall, shade=[0.75] * 4)
                e = [at(a, sd, lean, high - 0.3), at(b, sd, lean, high - 0.3), L.pos[b] + UP * peak, L.pos[a] + UP * peak]
                P.m.face(e if sd > 0 else e[::-1], roof, 0.7); P.m.face(e[::-1] if sd > 0 else e, 0x7A5230, shade=[0.8] * 4)
        for i in k:
            for sd in (-1, 1):
                P.beam(at(i, sd, 0.35, -0.8), at(i, sd, 0.35, high), 0.24, trim)
                P.beam(at(i, sd, 0.2, high), L.pos[i] + UP * (peak - 0.3), 0.18, trim)
            P.beam(at(i, -1, 0.3, high), at(i, 1, 0.3, high), 0.2, trim)
        for i, s in ((idx[0], -1), (idx[-1], 1)):
            f = [at(i, -1, lean, high - 0.3), at(i, 1, lean, high - 0.3), L.pos[i] + UP * peak]
            f = [v + L.tan[i] * s * 0.3 for v in f]
            n_ = np.cross(f[1] - f[0], f[2] - f[0])
            P.m.face(f if n_ @ L.tan[i] * s > 0 else f[::-1], wall); P.m.face(f[::-1] if n_ @ L.tan[i] * s > 0 else f, wall)
            for a, b in ((f[0], f[2]), (f[1], f[2])):
                P.beam(a, b, 0.2, trim)


shed(on('bridge', 8, -6), RED, WHITE, 0x7E8A92)
P.slab(on('bridge', 8, -6), 1.4, 0x8E6238)
for u in (0.3, 0.7):
    q, t, r = P.spot(S['bridge'][0] * (1 - u) + S['bridge'][1] * u)
    P.block((q[0], q[1] - 6.2, q[2]), (9.0, 5.0, 1.5), r, t, (0, 0, 0))
shed(on('barn', 6, -6), RED, WHITE, 0x55606A, 7.4, 13.0, 1.6, False)

# ---- the great mill ------------------------------------------------------------------------
Pm, Tm, Rm = P.spot(sum(S['mill']) / 2)
yaw = math.atan2(-Tm[0], -Tm[2])


def tower(x, y, z):
    body = d_cone(x, y, z, 17.5, 10.5, 40)
    skirt = d_cone(x, y - 13.2, z, 19.0, 19.0, 1.1)
    hole = smax(np.abs(x) - 9.4, y - 5.5, 0.1)
    arch = np.maximum(np.hypot(x, np.maximum(y - 5.5, 0) * 1.5) - 9.4, -y - 3)
    d = np.minimum(body, skirt)
    d = np.minimum(d, d_box(np.abs(x) - 10.2, y - 4, np.abs(z) - 16.0, (1.0, 7, 2.6), 0.3))
    for a in range(4):
        X, Z = turn(x, z, a * math.pi / 2 + math.pi / 4)
        for h in (19, 27, 35):
            d = np.maximum(d, -d_box(X, y - h, np.abs(Z) - (17.4 - h * 0.175), (1.3, 1.9, 0.7), 0.2))
    return np.maximum(d, -np.where(y < 5.5, np.maximum(np.abs(x) - 9.4, -y - 3), arch))


def plaster(p, n):
    out = np.tile(rgb(0xFFF3DC), (len(p), 1))
    r = np.hypot(p[:, 0], p[:, 2])
    y = p[:, 1]
    out[(y > 13.0) & (y < 14.6) & (r > 15)] = rgb(0x9A6438)
    out[y < 1.6] = rgb(0xB8A68C)
    inner = (np.abs(p[:, 0]) < 9.6) & (y < 12.4) & (np.abs(p[:, 2]) < 16.5)
    out[inner] = rgb(0xD8B98A)
    win = (y > 16) & (r < 17.9 - y * 0.175 - 0.35)
    out[win] = rgb(0x3E6E86)
    return out


P.sculpt(Pm, (-21, -4, -21), (21, 41, 21), tower, plaster, yaw, 0.5)
P.lathe(Pm, [(12.6, 39.6), (12.2, 40.6), (9.5, 46), (5.5, 50.5), (0.6, 53), (0.2, 56)], 0xC8452F, 28)
for k in range(24):
    a = 2 * math.pi * k / 24
    e = np.array([math.cos(a), 0, math.sin(a)])
    P.beam(Pm + e * 18.6 + UP * 14.2, Pm + e * 18.6 + UP * 15.7, 0.12, WHITE)
    b = 2 * math.pi * (k + 1) / 24
    P.beam(Pm + e * 18.6 + UP * 15.7, Pm + np.array([math.cos(b), 0, math.sin(b)]) * 18.6 + UP * 15.7, 0.1, WHITE)
# Its sails face whoever climbs the hill
hub = Pm - Tm * 14.5 + UP * 43
P.beam(Pm - Tm * 9 + UP * 43, hub, 0.9, 0x6E4A2C)
c.prop('mill.rotor', hub, turned(-Tm), 3.0, move=2, args=(0.55, 0, 0, 0))
for u in (-9, 0, 9):
    P.lamp(Pm + Tm * u + UP * 8.5, 0xFFD9A0, 900_000, 22)
c.taken.append((Pm[[0, 2]], Rm[[0, 2]], Tm[[0, 2]], 21, 21))

# The way out is a wooden bridge over the road below
P.slab(over, 1.1, 0x9A6A3E)
P.trestle(over, 0x9A6A3E, 9, 0.3)

# ---- farms and fields ---------------------------------------------------------------------------
P.keep(3, 0.6)
P.row(['cottage', 'cottage', 'barn'], on('farm', -34, 0), -1, 2.0, (3, 9), (1.1, 1.25), 'in', 4)
P.row(['barn', 'hay', 'cottage'], on('farm', -10, -16), 1, 3.0, (6, 12), 1.15, 'in', 4)
P.row(['cottage'], on('home', 50, 0), 1, 3.0, (8, 16), 1.15, 'in', 5)
q, t, r = P.edge(S['barn'][0] + 30, 1, 22)
c.prop('mill', (q[0], P.y(q[0], q[2]) - 0.3, q[2]), 1.0, 1.5)
c.prop('mill.rotor', np.array([q[0], P.y(q[0], q[2]) + 16.2, q[2]]) + np.array([-math.sin(1.0), 0, -math.cos(1.0)]) * 4.7, 1.0, 1.5, move=2, args=(0.7, 0, 0, 0))
for x, z, a, k in ((60, 82, 2.8, 1.7), (-40, -110, 0.4, 1.6), (60, -150, -0.6, 1.8), (440, -40, 1.8, 1.7), (-210, -140, -1.4, 1.5), (250, -345, 0.2, 1.7), (20, -340, 0.5, 1.6)):
    y = P.y(x, z)
    if not c.fits((x, y, z), (1, 0, 0), (6 * k, 6 * k)):
        continue
    c.prop('mill', (x, y - 0.4, z), a, k)
    c.prop('mill.rotor', np.array([x, y - 0.4 + 11 * k, z]) + np.array([-math.sin(a), 0, -math.cos(a)]) * 3.1 * k, a, k, move=2, args=(R.uniform(0.4, 0.8), 0, 0, 0))
# A patchwork of crops, squared off and hedged
fields = 0
for row in range(-9, 6):
    for col in range(-7, 13):
        a = 0.32
        u, v = col * 58 + (row % 2) * 22, row * 44
        x, z = 60 + u * math.cos(a) - v * math.sin(a), u * math.sin(a) + v * math.cos(a)
        if not (-205 < x < 445 and -322 < z < 98) or R.random() < 0.16:
            continue
        k = R.random()
        for shrink in (1.0, 0.72, 0.5):
            half = (25 * shrink, 18 * shrink)
            if P.patch(x, z, half, a, *((0.85, (0, 0, 0, 1)) if k < 0.5 else (0.05, (1, 0, 0, 0), 0.4, 2.4) if k < 0.74 else (0.5, (0, 1, 0, 0), 0.3, 1.8))):
                fields += 1
                for sd in (-1, 1):
                    for q in range(-3, 4):
                        e = q / 3 * half[0]
                        X, Z = x + e * math.cos(a) - sd * (half[1] + 1.6) * math.sin(a), z + e * math.sin(a) + sd * (half[1] + 1.6) * math.cos(a)
                        if c.fits((X, 0, Z), (1, 0, 0), (0.8, 0.8)) and R.random() < 0.8 and P.y(X, Z) > 1:
                            c.prop('bush' if R.random() < 0.85 else 'appletree', (X, P.y(X, Z) - 0.1, Z), R.uniform(0, 6), R.uniform(1.1, 1.6))
                break
print('  fields', fields)
# Sunflowers shoulder to shoulder down the hill
for off in (1.0, 2.6, 4.2, 5.8, 7.4):
    P.row(['sunflower'], on('gold', 26, -14), 0, off, (0.5, 1.6), (1.0, 1.5), 'in', 6, mark=False)
P.row(['sunflower'], on('hill', 20, -30), 1, 1.0, (3, 9), (0.9, 1.3), 'in', 6, mark=False)
# Hay, scarecrows and the rest
P.row(['hay', 'scarecrow', 'well', 'hay'], on('hill', 0, 0), 0, 2.0, (18, 34), 1.1, 'in', 5)
P.row(['hay', 'scarecrow', 'hay'], on('home', 0, 0), 0, 2.0, (18, 34), 1.1, 'in', 5)
P.scatter(['hay'], 40, (-216, -336, 460, 114), lambda x, y, z: y > 3, half=2.2, clear=5)
P.scatter(['cow', 'sheep', 'sheep'], 70, (-145, -310, 118, -108), lambda x, y, z: y > 2.6, (0.95, 1.15), 1.6, 3)
P.scatter(['sheep', 'cow'], 26, (162, -225, 380, -18), lambda x, y, z: y > 4, (0.95, 1.15), 1.6, 3)
P.scatter(['appletree', 'tree', 'tree'], 250, (-216, -336, 460, 114), lambda x, y, z: y > 1.6, (0.9, 1.6), 2.6, 3)
P.scatter(['tree', 'appletree'], 240, (-560, -720, 820, 420), lambda x, y, z: (x < -225 or x > 470 or z < -345 or z > 122) and y > 3, (1.4, 2.4), 3.5)
P.scatter(['bush'], 120, (-216, -336, 460, 114), lambda x, y, z: y > 1.4, (0.7, 1.4), 1.0, 1.5)
P.verge(['tree', 'appletree'], 19, on('hill'), (3, 9), (1.1, 1.5), least=1)
P.verge(['tree', 'appletree'], 13, on('home'), (3, 10), (1.1, 1.6), least=1)
P.verge(['tree', 'appletree'], 16, on('pasture'), (3, 10), (1.2, 1.6), least=1)
P.verge(['bush', 'sunflower', 'rock0', 'sunflower'], 3.2, size=(0.7, 1.25), least=0.5)
P.scatter(['rock0', 'rock1', 'rock2'], 50, (80, -336, 200, 114), lambda x, y, z: -1.4 < y < 1.2, (0.6, 1.8), 1.4, 1.5)
P.scatter(['reeds'] if 'reeds' in P.size else ['bush'], 40, (80, -336, 200, 114), lambda x, y, z: 0.2 < y < 1.2, (0.6, 1.0), 0.8, 1.5)

# ---- what there is to do --------------------------------------------------------------------------
P.boxes(S['farm'][0] + 92, -5.4, -1.8, 1.8, 5.4)
P.boxes(S['hill'][0] + 118, -5.6, -2, 2, 5.6)
P.boxes(S['leap'][0] + 74, -4.5, 0, 4.5)
P.boxes(S['ford'][0] - 24, -5.8, -2, 2, 5.8)
P.boxes(S['pasture'][0] + 104, -9, -3, 3, 9)
P.boxes(S['home'][0] + 70, -5, 0, 5)
P.pads((S['farm'][0] + 60, 4), (S['bridge'][0] + 30, 0), (S['hill'][0] + 60, -5), (S['hill'][0] + 190, -5), (S['mill'][0] + 6, 0), (S['gold'][0] + 70, 5),
       (S['ford'][0] + 34, 0), (S['pasture'][0] + 70, 10), (S['home'][0] + 40, 4.5))
P.kick(S['leap'][0] + 40, -3.4, 2.4), P.kick(S['gold'][0] + 120, 4.6), P.kick(S['pasture'][0] + 44, -8, 3), P.kick(S['home'][0] + 100, -4.6)
for s_, a, v in ((S['pasture'][0] + 60, 11, 0.42), (S['pasture'][0] + 88, 11, 0.5), (S['pasture'][0] + 122, 10, 0.55)):
    c.mark('mover', s_, a, v)
for s_, d_ in ((74, -5), (112, 6), (138, 0)):
    P.island(S['pasture'][0] + s_, d_, 2.1)
    q, t, r = P.spot(S['pasture'][0] + s_, d_)
    P.lathe(q, [(2.2, -0.3), (2.35, 0.6), (2.2, 1.7), (1.5, 2.9), (0.55, 3.8), (0.1, 4.1)], [0xE8B94A, 0xF0C75C, 0xE8B94A, 0xF0C75C, 0xD9A83C], 14, 0.9)
    P.beam(q + UP * 3.6, q + UP * 4.9, 0.09, 0x7A5230)
P.save(0)
