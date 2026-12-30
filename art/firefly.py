"""Firefly Swamp: a village on stilts, through the mire and over the lily pads, up a stair of glowing toadstools, and down
by glider to the deck of a paddle steamer that ran aground a hundred years ago and never stopped the party.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from place import *

Z = 1.08
B = 3.8                                        # the boardwalk
P = Place('firefly', [
    #  x     z     y    half  left   right
    (-62,    72,   B,   9.4,  10.6, 10.6, 'village'),
    (0,      72,   B,   9.4,  10.6, 10.6),
    (58,     66,   B,   9.4,  10.6, 10.6),
    (112,    42,   3.0, 9.2,  11.6, 11.6, 'mire'),
    (146,    -4,   2.2, 9.2,  12.0, 12.0),
    (142,   -60,   1.9, 9.2,  12.0, 12.0),
    (118,  -108,   2.0, 9.2,  11.4, 11.4),
    (72,   -140,   2.2, 9.4,  10.6, 10.6, 'lily'),
    (18,   -150,   2.2, 9.4,  10.6, 10.6),
    (-38,  -146,   2.2, 9.4,  10.6, 10.6),
    (-94,  -150,   2.4, 9.4,  10.6, 10.6),
    (-142, -124,   5.4, 9.2,  10.6, 10.6, 'stools'),
    (-148,  -78,  10.0, 9.2,  10.6, 10.6),
    (-108,  -48,  14.4, 9.2,  10.6, 10.6),
    (-54,   -58,  18.4, 9.2,  10.6, 10.6),
    (-4,    -68,  22.4, 9.2,  10.6, 10.6),
    (44,    -48,  26.0, 9.2,  10.6, 10.6),
    (52,     -8,  28.6, 9.2,  10.6, 10.6),
    (18,     12,  30.0, 9.2,  10.4, 10.4),
    (-14,    10,  30.0, 9.2,  10.4, 10.4),
    (-70,     8,  17.0, 9.2,  10.4, 10.4),
    (-124,    6,   8.4, 9.8,  11.4, 11.4, 'steamer'),
    (-172,    6,   8.4, 9.6,  11.0, 11.0),
    (-216,    8,   8.4, 9.4,  10.8, 10.8),
    (-258,   26,   4.0, 9.2,  10.8, 10.8, 'home'),
    (-272,   66,   2.6, 9.2,  11.2, 11.2),
    (-244,  102,   2.4, 9.2,  11.2, 11.2),
    (-194,  104,   2.6, 9.2,  11.2, 11.2),
    (-146,   82,   3.4, 9.2,  10.8, 10.8),
    (-104,   73,   B,   9.4,  10.6, 10.6),
], ['jungle', 'swamp', 'coast'], seed=9, zoom=Z)
L, S, c, R, on = P.L, P.S, P.c, P.R, P.on
WOOD, OLD, DARKW, WHITE, RED, GOLD, IRON, CREAM = 0x8A6E52, 0x6E5A48, 0x4A3C34, 0xF2EEE2, 0xC23A34, 0xE8B048, 0x2A2E34, 0xF4DDA8
CYAN, PINK, LIME, AMBER, VIOLET = 0x50F0E0, 0xFF6AC8, 0xB8F050, 0xFFB648, 0x9A7AFF
ex, ez = np.array([1.0, 0, 0]), np.array([0, 0, 1.0])
V = lambda x, y, z: np.array([x, y, z], float)

P.flat(on('village', -60, 0))
town = (L.len - 70, L.len + S['mire'][0] - 4)
P.deck(town)
lily = on('lily', 2, 8)
P.deck(lily)
g1, g2 = S['lily'][0] + 44, S['lily'][0] + 116
P.jump(g1, 12), P.jump(g2, 12)
launch, land1 = S['steamer'][0] - 124, S['steamer'][0] - 4
stools = (S['stools'][0] + 8, launch)
P.deck(stools)
P.flight(launch, land1, ((0.25, -4, 1.0), (0.5, 4, 1.6), (0.78, -2, 0.8)))
boat = (land1, S['home'][0] + 6)
P.deck(boat)
saloon = (S['steamer'][0] + 26, S['steamer'][0] + 84)
P.indoor(saloon, 0.75, 8)
P.waves(on('mire', 40, -30), 0.9, 23)
P.camber(on('home', 20, -40), 1.0, 2, 20)


def height0(x, z):
    n = fbm(x, 0, z, 0.021, 4, 5)
    m = fbm(x, 0, z, 0.008, 3, 11)
    y = -2.2 + 5.6 * smooth(0.47, 0.62, n) + 3.0 * smooth(0.5, 0.7, m)
    wet = smooth(70, 30, np.hypot((x - 0) * 0.42, z + 152 * Z)) + smooth(70, 34, np.hypot((x + 130) * 0.45, z - 8)) + smooth(50, 26, np.hypot((x + 10) * 0.35, z - 72 * Z))
    return mix(y, -2.6 + 1.2 * n, np.clip(wet, 0, 1))


ground = P.settle(height0, 34, 5, low=0.25)
g = P.land((-345, -6, -240), (235, 16, 190), ground)
P.roads(slope=0.5, side=1.8, open_=0.5)


def weigh(p, n, shade):
    x, y, z = p.T
    v = fbm(x, y, z, 0.06, 4, 2)
    moss = smooth(0.2, 1.3, y + 2.2 * (v - 0.5)) * (0.25 + 0.75 * smooth(0.4, 0.56, v))
    glow = smooth(0.66, 0.72, fbm(x, 0, z, 0.045, 3, 21)) * smooth(0.4, 1.4, y) * 0.8
    return (1 - moss) * (1 - glow), moss * (1 - glow), 0 * x, glow


P.skin(weigh, 0.05)
P.hills(lambda x, z: height0(x, z) + smooth(190, 480, np.maximum(np.abs(x + 55) - 290, np.abs(z + 25) - 215)) * 46 * np.maximum(fbm(x, 0, z, 0.009, 4, 30) - 0.3, 0), (-1000, -900, 900, 850), 11, weigh)

# ---- the road ------------------------------------------------------------------------------------
P.lay((1, town, 2), (2, lily, 1), (3, stools, 1), (1, boat, 1), soft=0)
P.walls()
rope = ([(0.55, 0.68, 0.1, 0xC8B088), (1.05, 1.18, 0.1, 0xC8B088)], (4, 1.5, 0.2, OLD))
P.fence(town, 0, [(0.5, 0.72, 0.14, WOOD), (1.0, 1.24, 0.16, WOOD)], (4, 1.4, 0.2, OLD)), P.fence((town[1], lily[0]), 0, *rope), P.fence((boat[1], L.len - 70), 0, *rope)
P.curb((CREAM, 0x4A9A8A), skip=(town, lily, stools, (launch - 20, boat[1])))
P.sides(town, 0.5, 0.25, CREAM, 0.6), P.line((L.len + 60, town[1]), 0, 0.25, CREAM, 0.4, 4, 5)
P.keep(3, 0.5)
P.sky((0, launch), 11.6, 4), P.sky((launch, land1), 16, 6), P.sky((land1, L.len), 12, 4)

# ---- lights that live here --------------------------------------------------------------------------


def jarlamp(o, h=6.0, col=LIME, lit=0, hang=None):
    """A jar of fireflies on a post, or hung on an arm towards `hang`."""
    P.tube([o - UP * 3, o + UP * h], [0.24, 0.17], OLD, 7)
    q = o + UP * h
    if hang is not None:
        P.tube([q - UP * 0.4, q + hang * 1.6 + UP * 0.4], 0.12, OLD, 6)
        q = q + hang * 1.6 - UP * 1.7
        P.tube([q + UP * 1.6, q + UP * 2.1], 0.05, IRON, 5)
    P.lathe(q, [(0.52, 0), (0.62, 0.15), (0.62, 1.05), (0.4, 1.35)], tint(col, 0xFFFFFF, 0.45), 12, 0.5, GLOW)
    P.lathe(q + UP * 1.35, [(0.46, 0), (0.46, 0.25), (0.02, 0.32)], GOLD, 12, 0.3)
    if lit:
        P.lamp(q + UP * 0.8, col, lit, 22)


def flies(at, r, n, col=(0xE8FF70, 0xC8FF50)):
    for _ in range(n):
        d = np.array([R.gauss(0, 1), R.gauss(0, 0.6), R.gauss(0, 1)]) * r * 0.5
        s_ = R.uniform(0.1, 0.2)
        P.lathe(at + d, [(0.01, -s_), (s_, 0), (0.01, s_)], R.choice(col), 5, 1.6, GLOW)


# ---- toadstools ---------------------------------------------------------------------------------------
CAPS = ((0xE8503E, 0xFFE8C0, CYAN), (0x7A4AD0, 0xE0C8FF, PINK), (0xE88A2A, 0xFFF0B0, LIME), (0x2A9AB0, 0xC8FFF0, AMBER), (0xD03A86, 0xFFD0E8, CYAN))


def stool(p, r, top, k=0, flat=0.22, lit=0, lean=0.0, sides=28, dots=9):
    """A toadstool of cap radius r whose crown stands at height `top`, from ground p."""
    cap, dot, gill = CAPS[k % len(CAPS)]
    p = np.asarray(p, float)
    h = top - p[1]
    b = p * [1, 0, 1] + UP * top
    hi = r * flat * 2.2
    prof = [(r * 0.99, -hi - r * 0.06), (r * 1.02, -hi), (r * 0.97, -hi * 0.72), (r * 0.8, -hi * 0.34), (r * 0.52, -hi * 0.1), (r * 0.25, -0.02 * hi), (0.02, 0)]
    P.lathe(b, prof, [tint(cap, 0, 0.35), tint(cap, 0, 0.12), cap, tint(cap, 0xFFFFFF, 0.05), tint(cap, 0xFFFFFF, 0.1), tint(cap, 0xFFFFFF, 0.12)], sides, 0.35)
    P.lathe(b, [(r * 0.16, -hi * 0.5 - r * 0.06), (r * 0.6, -hi * 0.72 - r * 0.05), (r * 0.99, -hi - r * 0.06)], [tint(gill, 0xFFFFFF, 0.15), gill], sides, 0.32, GLOW)
    n = max(14, int(r * 1.6))
    if r > 6:
        for a in np.arange(n) * 2 * math.pi / n:                       # gills
            d = V(math.cos(a), 0, math.sin(a))
            e = np.cross(UP, d)
            P.m.face([b + d * r * 0.18 - UP * (hi * 0.52 + r * 0.06), b + d * r * 0.96 - UP * (hi * 0.99 + r * 0.06), b + d * r * 0.93 - UP * (hi + r * 0.13), b + d * r * 0.2 - UP * (hi * 0.62 + r * 0.16)], tint(gill, 0, 0.45), 0.8)
            P.m.face([b + d * r * 0.18 - UP * (hi * 0.52 + r * 0.06), b + d * r * 0.96 - UP * (hi * 0.99 + r * 0.06), b + d * r * 0.93 - UP * (hi + r * 0.13), b + d * r * 0.2 - UP * (hi * 0.62 + r * 0.16)][::-1], tint(gill, 0, 0.45), 0.8)
    for i in range(dots):
        a = i * 2.4
        q = r * (0.5 + 0.4 * ((i * 0.37) % 1))
        y = np.interp(q / r, [0, 0.25, 0.52, 0.8, 0.97], [0, -0.02, -0.1, -0.34, -0.72]) * hi
        s_ = r * R.uniform(0.07, 0.13)
        P.lathe(b + V(math.cos(a) * q, y - s_ * 0.1, math.sin(a) * q), [(s_ * 1.1, -s_ * 0.3), (s_ * 0.8, s_ * 0.28), (0.02, s_ * 0.42)], dot, 9, 0.6)
    st = [(r * 0.24, -2.5), (r * 0.2, h * 0.12), (r * 0.14, h * 0.5), (r * 0.17, h - hi * 0.55)]
    P.lathe(p, st, [0xC8B8A8, 0xE8DCC8, 0xF0E8D8], max(10, sides // 2), 0.8)
    if h > r * 0.7:
        P.lathe(p + UP * h * 0.6, [(r * 0.3, -r * 0.12), (r * 0.33, -r * 0.16), (r * 0.16, r * 0.06)], [0xD8C8B4, 0xF0E8D8], max(10, sides // 2), 0.8)
    if lit:
        P.lamp(b - UP * (hi + r * 0.4), gill, lit, r * 2.2)


for k, (s_, r) in enumerate(((stools[0] + 14, 20), (stools[0] + 62, 24), (stools[0] + 112, 23), (stools[0] + 164, 24), (stools[0] + 216, 23), (stools[0] + 264, 24), (stools[0] + 314, 23), (stools[0] + 366, 22))):   # the stair itself
    q, t, r_ = P.spot(s_)
    tilt = abs(L.grade[P.i(s_)]) * r * 0.55 + abs(L.bank[P.i(s_)]) * 6
    stool((q[0], min(P.y(q[0], q[2]), 0.0), q[2]), r + 3, q[1] - 0.7 - tilt * 0.3, k, 0.12, 5_000_000 if k % 2 else 3_000_000, sides=40, dots=14)
    for i in range(7):
        a = i * 0.9
        P.disc(s_ + 21 * (i / 6 - 0.5) * 2, 6.6 * math.sin(i * 4.1 + k), R.uniform(1.1, 2.1), 0xFFF0D8, 0.8)
P.slab(stools, 1.5, 0xD8C4A8, 0xB8A48C, 0.7)
for idx in (0,):
    P.fence((stools[0], launch - 1), 0, [(0.0, 0.5, 0.7, 0xF0E4D0), (0.5, 0.72, 0.5, 0xFFF4E4)])
    for k, s_ in enumerate(np.arange(stools[0] + 3, launch - 12, 7.5)):                  # little ones for lamps along the edge
        for sd in (-1, 1):
            o = P.edge(s_, sd, 1.3, -0.2)[0]
            h = 1.6 + 1.2 * abs(math.sin(s_ + sd))
            cap, dot, gill = CAPS[(k + (sd > 0)) % 5]
            P.lathe(o, [(0.24, -0.6), (0.18, h)], 0xF0E8D8, 7)
            P.lathe(o + UP * h, [(0.95, -0.1), (0.8, 0.3), (0.3, 0.62), (0.02, 0.66)], cap, 12, 0.4)
            P.lathe(o + UP * h, [(0.15, 0.1), (0.93, -0.12)], gill, 12, 1.1, GLOW)


# ---- the village on stilts ----------------------------------------------------------------------------------
P.slab(town, 0.7, OLD, DARKW, 0.6)
P.trestle(town, OLD, 7, 0.3, low=-2.6, brace=30)
c_wall = ((0x7A6A58, 0x8E3E36), (0x4E7A7A, 0xB8823A), (0x9A8A6E, 0x3E5E6E), (0x6E5A74, 0x8A7A4A), (0x5E7A56, 0x9A4A36))


def hut(o, x, f, w, d, h, k=0, floors=1, lit=True):
    """A plank house on legs with a tin roof and a porch, facing f. o: middle of its front edge, at boardwalk height."""
    wall, tin = c_wall[k % 5]
    o = np.asarray(o, float)
    m = o - f * d
    for a in (-1, 0, 1):
        for b in (0.0, 1.0, 2.0):
            q = o + x * a * (w - 0.4) - f * (b * d - 0.3 if b else 0.3)
            P.tube([q * [1, 0, 1] - UP * 3, q], 0.3, OLD, 6)
    P.m.box(m - UP * 0.35, (w + 0.6, 0.35, d + 0.4), WOOD, x, f)
    y0 = o[1]
    front = 1.0 - 2.4 / (2 * d)
    mid = m - f * 1.2 + UP * 0
    for fl in range(floors):
        yy = UP * (fl * h)
        P.m.box(mid + yy + UP * h / 2, (w - 0.3 * fl, h / 2, d - 1.3), wall if fl % 2 == 0 else tint(wall, 0xFFFFFF, 0.12), x, f, 0.9, foot=0.6)
        for i in range(int(h / 0.62)):                                     # boards
            for sg, ax, a_, b_ in ((1, f, x, w), (1, x, f, d - 1.3), (-1, x, f, d - 1.3)):
                e = mid + yy + ax * sg * ((d - 1.3 if ax is f else w - 0.3 * fl) + 0.04) + UP * (0.3 + i * 0.62)
                if i % 2:
                    P.m.box(e, (b_ - 0.05, 0.05, 0.05), tint(wall, 0, 0.3), a_, ax * sg)
        fr = mid + yy + f * (d - 1.3)
        for u in ((-0.52, 0.52) if fl == 0 else (-0.55, 0, 0.55)):
            q = fr + x * u * w + UP * h * 0.55
            on_ = lit and R.random() < 0.8
            P.m.box(q + f * 0.06, (w * 0.17, h * 0.2, 0.06), 0xFFC868 if on_ else 0x3A4A54, x, f, 0.6, GLOW if on_ else 0)
            P.m.box(q + f * 0.14, (w * 0.17 + 0.18, 0.09, 0.08), CREAM, x, f), P.m.box(q + f * 0.14, (0.07, h * 0.2, 0.08), CREAM, x, f)
            for sg in (-1, 1):
                P.m.box(q + x * sg * (w * 0.17 + 0.1) + f * 0.12, (0.1, h * 0.2 + 0.1, 0.1), CREAM, x, f), P.m.box(q + UP * sg * (h * 0.2 + 0.05) + f * 0.12, (w * 0.17 + 0.2, 0.1, 0.1), CREAM, x, f)
        if fl == 0:
            P.m.box(fr + UP * h * 0.36 + f * 0.06, (w * 0.15, h * 0.36, 0.08), tint(tin, 0, 0.1), x, f), P.lathe(fr + UP * h * 0.36 + f * 0.2 + x * w * 0.1, [(0.02, -0.1), (0.1, 0), (0.02, 0.1)], GOLD, 6)
    H = floors * h
    top = mid + UP * H
    ov, rise = 0.9, w * 0.55
    for sg in (-1, 1):                                                         # ridge runs front to back
        a, b = top + x * sg * (w + ov) - UP * 0.4 + f * (d - 0.4), top + x * sg * (w + ov) - UP * 0.4 - f * (d - 0.6)
        q = [a, b, b * [1, 0, 1] * 0 + top - f * (d - 0.6) + UP * rise, top + f * (d - 0.4) + UP * rise]
        n = 7
        for i in range(n):
            u0, u1 = i / n, (i + 1) / n
            s4 = [mix(q[0], q[1], u0), mix(q[0], q[1], u1), mix(q[3], q[2], u1), mix(q[3], q[2], u0)]
            s4 = s4 if np.cross(s4[1] - s4[0], s4[2] - s4[0])[1] > 0 else s4[::-1]
            col = tint(tin, (0, 0xFFFFFF)[i % 2], 0.10)
            P.m.face(s4, col, 0.45), P.m.face([v - UP * 0.15 for v in s4][::-1], tint(tin, 0, 0.5))
    for sg in (1, -1):
        e = top + f * sg * (d - 1.3)
        tri = [e - x * w, e + x * w, e + UP * rise * 0.98]
        P.m.face(tri if np.cross(tri[1] - tri[0], tri[2] - tri[0]) @ (f * sg) > 0 else tri[::-1], wall, 0.9)
    q = [o + x * -(w + 0.4) + UP * (h * 0.72) + f * 0.5, o + x * (w + 0.4) + UP * (h * 0.72) + f * 0.5, fr * [1, 0, 1] + x * (w + 0.4) + UP * (y0 + h * 0.95), fr * [1, 0, 1] - x * (w + 0.4) + UP * (y0 + h * 0.95)]      # the porch
    q = q if np.cross(q[1] - q[0], q[2] - q[0])[1] > 0 else q[::-1]
    P.m.face(q, tin, 0.5), P.m.face([v - UP * 0.12 for v in q][::-1], tint(tin, 0, 0.4))
    for a in (-1, -0.33, 0.33, 1):
        P.beam(o + x * a * w * 0.97 + f * 0.1, o + x * a * w * 0.97 + UP * h * 0.76 + f * 0.1, 0.12, CREAM)
    if lit:
        l_ = o + UP * h * 0.6 + x * R.choice((-0.3, 0.3)) * w
        P.lathe(l_, [(0.05, -0.35), (0.3, -0.1), (0.3, 0.25), (0.05, 0.45)], AMBER, 8, 1.2, GLOW)
        if R.random() < 0.55:
            P.lamp(l_, 0xFFB050, 900_000, 18)


s_ = town[0] + 6
k = 0
while s_ < town[1] - 14:
    for sd in (-1, 1):
        w = R.uniform(5.0, 6.6)
        fl = 2 if (k * 3 + sd) % 4 == 0 else 1
        o, t, r = P.edge(s_ + w, sd, 1.6)
        d = R.uniform(4.2, 5.4)
        if abs((s_ + w - L.len + 20)) > 13 or sd < 0:
            if c.fits(o + r * sd * d, t, (w + 0.3, d + 0.4)):
                hut(o - UP * 0.1, np.cross(UP, -r * sd), -r * sd, w, d, R.uniform(4.0, 4.6), k + (sd > 0) * 2, fl)
    s_, k = s_ + 15.4, k + 1
for sd in (-1, 1):                                                       # a second row behind, out over the water
    for j, s_ in enumerate(np.arange(town[0] - 4, town[1] - 8, 21)):
        o, t, r = P.edge(s_ + 6, sd, 19 + 4 * math.sin(j * 2.1))
        w, d = R.uniform(5, 6.4), 5
        if c.fits(o + r * sd * d, t, (w, d)):
            hut(o + UP * (0.6 if j % 2 else -0.6), np.cross(UP, -r * sd), -r * sd, w, d, 4.4, j + 1, 2 if j % 3 == 1 else 1)
            P.m.box(o - r * sd * 6.4 - UP * 0.35, (1.3, 0.14, 6.6), WOOD, t, r)
for j, s_ in enumerate(np.arange(town[0] + 5, town[1] - 2, 17)):         # bulbs over the street, jars on posts
    a, b = P.edge(s_, -1, 0.8, 8.4)[0], P.edge(s_ + 6, 1, 0.8, 8.4)[0]
    for q in (a, b):
        P.tube([q - UP * 9, q + UP * 0.3], [0.2, 0.14], OLD, 7)
    P.string(a, b, 1.7, 13, (AMBER, 0xFF7A5A, LIME, CYAN, PINK), 0.24)
    P.string(b, P.edge(s_ + 17, -1, 0.8, 8.4)[0], 1.7, 13, (AMBER, 0xFFE0A0), 0.2)
    if j % 2:
        P.lamp((a + b) / 2 - UP * 1.5, 0xFFC070, 2_200_000, 28)
for sd, s_ in ((1, L.len - 24), (-1, L.len + 118), (1, L.len + 92)):
    o, t, r = P.edge(s_, sd, 3.4)
    if c.fits(o + r * sd * 2, t, (6.4, 3.4)):
        P.m.box(o + r * sd * 2.6 - UP * 0.5, (7, 0.4, 4), WOOD, t, r)
        for a in (-1, 1):
            P.tube([o + t * a * 6 + r * sd * 4 - UP * 7, o + t * a * 6 + r * sd * 4], 0.3, OLD, 6)
        P.crowd(o, t, -r * sd, 6, 4, (WOOD, OLD), (RED, AMBER, CYAN, CREAM, VIOLET))

# ---- the pads -----------------------------------------------------------------------------------------------------
PAD, PAD2 = 0x3E9A4A, 0x7ACB5A


def pad(x, z, r, y=0.25, yaw=0.0, thick=0.55, up=0.9):
    """A lily pad with a notch and a turned-up rim."""
    n = 44
    a = yaw + np.linspace(0.16, 2 * math.pi - 0.16, n)
    prof = [(0.02, 0.05), (0.5, 0.0), (0.9, 0.06), (0.985, 0.4), (1.0, 1.0)]
    ring = [np.stack([x + np.cos(a) * r * q, 0 * a + y + h * up, z + np.sin(a) * r * q], 1) for q, h in prof]
    for k, (p0, p1) in enumerate(zip(ring, ring[1:])):
        i = np.arange(n - 1)
        q = np.concatenate([p0, p1])
        N = np.tile(UP, (len(q), 1)) if k < 2 else norm(np.concatenate([np.stack([-np.cos(a), 0 * a + 0.5, -np.sin(a)], 1)] * 2))
        C = np.ones((len(q), 4))
        ve = 0.5 + 0.5 * np.sign(np.sin(a * 16))
        base = mix(rgb(PAD), rgb(PAD2), (0.25 + 0.35 * ve)[:, None])
        C[:, :3] = np.concatenate([base, base]) if k < 2 else rgb(0xD8E878) if k == 3 else rgb(0x9ADA60)
        P.m.add(q, N, C, (0.4, 0), np.concatenate([np.stack([i, i + 1, i + n], 1), np.stack([i + 1, i + n + 1, i + n], 1)]))
    lo = [ring[-1], ring[-1] * [1, 0, 1] + UP * (y - thick) - (ring[-1] - V(x, 0, z)) * [0.06, 0, 0.06]]
    q = np.concatenate(lo)
    i = np.arange(n - 1)
    C = np.ones((len(q), 4))
    C[:, :3] = rgb(0xA83A6A)
    P.m.add(q, np.concatenate([np.stack([np.cos(a), 0 * a, np.sin(a)], 1)] * 2), C, (0.5, 0), np.concatenate([np.stack([i, i + n, i + 1], 1), np.stack([i + 1, i + n, i + n + 1], 1)]))


def lotus(p, r, col=PINK, rows=3, lit=0):
    for k in range(rows):
        m = 9 - k
        for j in range(m):
            a = 2 * math.pi * (j + 0.5 * (k % 2)) / m
            d, e = V(math.cos(a), 0, math.sin(a)), V(-math.sin(a), 0, math.cos(a))
            up = 0.35 + 0.4 * k
            q = 1 - 0.2 * k
            pts = [p + d * r * 0.1, p + d * r * 0.55 * q + e * r * 0.24 * q + UP * r * up * 0.6, p + d * r * q + UP * r * up * 1.15, p + d * r * 0.55 * q - e * r * 0.24 * q + UP * r * up * 0.6]
            for f in (pts, pts[::-1]):
                P.m.face(f, tint(col, 0xFFFFFF, 0.15 + 0.22 * k), 0.6, shade=[0.7, 0.95, 1.15, 0.95])
    P.lathe(p + UP * r * 0.1, [(r * 0.2, 0), (r * 0.24, r * 0.5), (0.02, r * 0.56)], AMBER, 12, 0.9, GLOW)
    if lit:
        P.lamp(p + UP * r * 1.2, col, lit, 26)


for s_, r, w in ((lily[0] + 18, 20, 0.4), (g1 - 9, 20, 2.0), (g1 + 21, 20, 1.2), (g2 - 14, 22, 4.0), (g2 + 22, 21, 5.0), (g2 + 50, 21, 0.6)):
    q, t, r_ = P.spot(s_)
    pad(q[0], q[2], r, q[1] - 0.62, w)
    c.taken.append((q[[0, 2]], t[[0, 2]], r_[[0, 2]], r, r))
P.slab(lily, 0.8, 0x5AA84A, 0xA83A6A, 0.4)
P.sides(lily, 0.6, 0.4, 0xD8F088, 0.7)
for s_ in np.arange(lily[0] + 6, lily[1] - 2, 5.5):                                                                         # reedmace and rope for a rail
    if L.flags[P.i(s_)] & GAP or L.flags[P.i(s_ + 5.5)] & GAP:
        continue
    for sd in (-1, 1):
        a, b = P.edge(s_, sd, 0.4)[0], P.edge(s_ + 5.5, sd, 0.4)[0]
        P.tube([a - UP, a + UP * 2.6], 0.1, 0x8AB050, 6), P.lathe(a + UP * 2.2, [(0.05, 0), (0.24, 0.15), (0.24, 1.0), (0.04, 1.2)], 0x7A4A2A, 8)
        P.tube([a + UP * 1.4, (a + b) / 2 + UP * 0.9, b + UP * 1.4], 0.1, 0xC8B088, 5)
P.arcs((g1 - 3, g1 - 2), 9, 8.5, 0.34, (LIME, 0x4A9A4A), 0.8, 18, code=0), P.arcs((g2 - 3, g2 - 2), 9, 8.5, 0.34, (PINK, WHITE), 0.8, 18)
n_ = 0
for _ in range(900):
    x, z = R.uniform(-320, 220), R.uniform(-225, 175)
    r = R.choice((2.2, 3, 4, 5.5, 8, 11))
    if P.y(x, z) < -0.9 and all(P.y(x + r * a, z + r * b) < -0.5 for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))) and c.fits((x, 0, z), (1, 0, 0), (r, r)):
        pad(x, z, r, 0.12, R.uniform(0, 6), 0.3, 0.07 * r + 0.1)
        if R.random() < 0.36:
            lotus(V(x, 0.3, z), r * 0.5, R.choice((PINK, 0xFFB0E0, VIOLET, 0xFFF0F8)), 3, 1_200_000 if r > 5 else 0)
        elif r > 3 and R.random() < 0.3:
            c.prop('frog', (x, 0.2, z), R.uniform(0, 6), 1.2, move=1, args=(1.0, 0, 0, 0))
        n_ += 1
    if n_ > 120:
        break
print('  pads', n_)

# ---- the frog king ------------------------------------------------------------------------------------------------------
fs = lily[0] + 92
o, t, r = P.edge(fs, 1, 30)                                       # across the water, watching the jumps
o[1] = 0.0


def frog(x, y, z):
    ax = np.abs(x)
    d = smin(d_egg(x, y - 9, z + 3, (13.5, 9.5, 13)), d_egg(x, y - 15.5, z - 6, (12.5, 7.6, 9.5)), 4)
    d = smin(d, d_ball(ax - 7.4, y - 22.0, z - 5.4, 4.0), 1.6)
    d = smin(d, d_egg(ax - 13.5, y - 6, z + 5, (6, 6.4, 10)), 2.5)                                     # haunches
    d = smin(d, d_path(ax, y, z, [(10, 10, 5), (13, 5, 10), (11.5, 1.2, 14)], [3.0, 2.3, 1.7], 1.0), 1.8)
    for u, v in ((8.5, 18.5), (11.8, 19.4), (15, 18)):
        d = smin(d, d_rod(ax, y, z, (11.8, 1.0, 14), (u, 0.8, v), 1.1, 1.1), 0.8)
    for u, v in ((17, 14), (20.5, 12.6), (23, 9)):
        d = smin(d, d_rod(ax, y, z, (15, 1.2, 7), (u, 0.8, v), 1.4, 1.1), 0.8)
    mouth = np.maximum(np.abs(y - 13.6 - 0.024 * x * x) - 0.32, np.maximum(-(z - 1), ax - 10.6))
    return np.maximum(smax(d, -mouth, 0.4), -y)


def hide(p, n):
    x, y, z = p.T
    ax = np.abs(x)
    v = fbm(x, y, z, 0.16, 3, 8)
    out = mix(rgb(0x3E8E4A), rgb(0x78C04A), smooth(0.35, 0.65, v)[:, None])
    sp = smooth(0.6, 0.64, fbm(x, y, z, 0.3, 2, 31))
    out = mix(out, rgb(0x22603E), sp[:, None])
    bel = smooth(0.0, 0.35, n[:, 2]) * smooth(9.4, 7.0, ax) * smooth(13.4, 12.6, y - 0.024 * x * x) * (y > 1)
    return mix(out, rgb(0xF4E8A0), bel[:, None])


fy = turned(-(-r))
P.sculpt(o - UP * 0.2 + UP * 0.8, (-27, -0.5, -20), (27, 29, 24), frog, hide, fy, 0.62, 0.28)
ca, sa = math.cos(fy), math.sin(fy)
fw = lambda x, y, z: o + UP * 0.6 + V(x * ca + z * sa, y, z * ca - x * sa)
for sg in (-1, 1):
    P.sculpt(fw(sg * 7.6, 22.2, -4.9 + 0 + 11.2 - 3.4), (-4, -4, -4), (4, 4, 4), lambda x, y, z: d_egg(x, y, z, (3.1, 2.9, 2.2)), lambda p, n: np.where(((np.abs(p[:, 0]) < 1.9) & (np.abs(p[:, 1]) < 0.62))[:, None], rgb(0x14100C), rgb(0xFFC030)), fy, 0.3, 1.0, GLOW)
P.lathe(fw(0, 22.0, -6.0), [(5.2, 0), (5.0, 2.4), (4.6, 2.4), (4.6, 0.4)], GOLD, 18, 0.25)
for a in np.arange(9) * 2 * math.pi / 9:
    e = fw(0, 24.3, -6.0) + V(math.cos(a), 0, math.sin(a)) * 4.8
    P.lathe(e, [(0.9, 0), (0.05, 2.4)], GOLD, 5, 0.25), P.lathe(e + UP * 2.4, [(0.02, -0.4), (0.42, 0), (0.02, 0.4)], (RED, CYAN, PINK)[int(a * 3) % 3], 8, 0.8, GLOW)
pad(o[0], o[2], 31, 0.35, 1.0, 1.0, 1.5)
P.lamp(fw(0, 16, 20), 0xC8FF90, 5_000_000, 44)
c.taken.append((o[[0, 2]], t[[0, 2]], r[[0, 2]], 31, 31))

# ---- the steamer ---------------------------------------------------------------------------------------------------------------
q0, t, r = P.spot(sum(boat) / 2)
bx, by = -ex, P.spot(S['steamer'][0] + 20)[0][1]                    # she lies along the road; bow towards the glide
mid = P.spot(S['steamer'][0] + 50)[0]
az = ez                                                               # to port, seen from the wheel
M = lambda a, y, b: V(mid[0] + a, y, mid[2] + b)                        # a: towards the bow (+x), b: across
HL, HW = 66.0, 18.5


def beam_at(a):                                                          # half width of the hull
    return HW * math.sqrt(max(0.02, 1 - max(0, (a - 26) / 42) ** 2.4)) * (1 - 0.08 * max(0, (-a - 40) / 26))


AFT = HL - 9                                                             # her stern, short of where the road starts down
deckline = np.linspace(-AFT, HL, 34)
for a, b in zip(deckline, deckline[1:]):
    wa, wb = beam_at(a), beam_at(b)
    for sg in (-1, 1):
        for y0, y1, k0, k1, col in ((-2.6, 2.2, 0.8, 0.95, 0x7A2E2A), (2.2, by - 1.2, 0.95, 1.0, WHITE), (by - 1.2, by - 0.35, 1.03, 1.03, RED)):
            f = [M(a, y0, sg * wa * k0), M(b, y0, sg * wb * k0), M(b, y1, sg * wb * k1), M(a, y1, sg * wa * k1)]
            P.m.face(f if np.cross(f[1] - f[0], f[2] - f[0]) @ (ez * sg) > 0 else f[::-1], col, 0.7)
    f = [M(a, by - 0.36, -wa * 1.03), M(b, by - 0.36, -wb * 1.03), M(b, by - 0.36, wb * 1.03), M(a, by - 0.36, wa * 1.03)]
    P.m.face(f if np.cross(f[1] - f[0], f[2] - f[0])[1] > 0 else f[::-1], 0x9A7450, 0.85)
w = beam_at(HL)
for y0, y1, k, col in ((-2.6, 2.2, 0.95, 0x7A2E2A), (2.2, by - 1.2, 1.0, WHITE), (by - 1.2, by - 0.35, 1.03, RED)):      # her stem, raked
    for sg in (-1, 1):
        f = [M(HL, y0, sg * w * k), M(HL + 4, y0, 0), M(HL + 5, y1, 0), M(HL, y1, sg * w * k)]
        P.m.face(f if np.cross(f[1] - f[0], f[2] - f[0]) @ (ez * sg + ex) > 0 else f[::-1], col, 0.7)
P.m.face([M(HL, by - 0.36, w * 1.03), M(HL + 5, by - 0.36, 0), M(HL, by - 0.36, -w * 1.03)], 0x9A7450)
P.m.box(M(-AFT, by / 2 - 1.4, 0), (0.3, by / 2 + 1.0, beam_at(-AFT)), WHITE)
P.sides(boat, 0.5, 0.25, RED, 0.7)
hy = [by + 6.6, by + 12.6]                                                # the two decks over the saloon
a0, a1 = -36.0, 27.0
for lv, y in enumerate(hy):
    e0, e1 = a0 + lv * 6, a1 - lv * 8
    w = HW - 1.0 - lv * 2.6
    P.m.box(M((e0 + e1) / 2, y + 6.0 - 0.2 if lv == 0 else y, 0), ((e1 - e0) / 2 + 1.4, 0.3, w + 1.4), WHITE) if False else None
    P.m.box(M((e0 + e1) / 2, y + (4.4 if lv == 0 else 0), 0), ((e1 - e0) / 2 + 1.6, 0.35, w + 1.5), WHITE)
    P.m.box(M((e0 + e1) / 2, y + (4.4 if lv == 0 else 0) - 0.5, 0), ((e1 - e0) / 2 + 1.7, 0.16, w + 1.6), RED)
FL = by + 11.0                                                              # first ceiling, high enough for a glider
UPD = FL + 5.4
for sg in (-1, 1):
    w = HW - 1.0
    for a in np.arange(a0, a1 + 0.1, 4.2):                                      # posts with fretwork between
        P.beam(M(a, by - 0.4, sg * (w - 0.2)), M(a, FL, sg * (w - 0.2)), 0.22, WHITE)
        for s2 in (-1, 1):
            P.tube([M(a, FL - 2.4, sg * (w - 0.2)), M(a + s2 * 0.8, FL - 1.0, sg * (w - 0.2)), M(a + s2 * 2.1, FL - 0.5, sg * (w - 0.2))], 0.12, GOLD, 6, 0.4)
        P.beam(M(a, FL, sg * (w - 2.4)), M(a, UPD, sg * (w - 2.4)), 0.18, WHITE)
    for y, wd, e0, e1 in ((FL + 0.35, w + 0.9, a0 - 1, a1 + 1), (UPD + 0.35, w - 1.6, a0 + 4, a1 - 7), (by - 0.3, w - 0.2, a0, a1)):
        for h, th in ((1.25, 0.1), (0.7, 0.06)):
            P.beam(M(e0, y + h, sg * wd), M(e1, y + h, sg * wd), th, WHITE)
        for a in np.arange(e0, e1, 1.5):
            P.beam(M(a, y, sg * wd), M(a, y + 1.25, sg * wd), 0.06, WHITE)
    for a in np.arange(a0 + 4, a1 - 2, 5.2):                                       # cabins above
        P.m.box(M(a, FL + 2.7, sg * (w - 4.6)), (0.95, 1.5, 0.1), 0xFFC868, rough=0.75, code=GLOW), P.m.box(M(a, FL + 2.7, sg * (w - 4.55)), (1.15, 1.7, 0.06), GOLD)
    P.string(M(a0 - 6, UPD + 9, 0), M(-HL + 2, by + 3, sg * 12), 1.0, 16, (AMBER, RED, CYAN), 0.24), P.string(M(a1 - 6, UPD + 12, 0), M(HL - 6, by + 3, sg * 8), 1.4, 20, (AMBER, RED, CYAN), 0.24)
P.m.box(M((a0 + a1) / 2, FL + 2.8, 0), ((a1 - a0) / 2 - 1.6, 2.5, HW - 5.7), 0xF6E8D0)
P.m.box(M((a0 + a1) / 2 - 3, UPD + 2.6, 0), (13, 2.3, 7.5), 0xF6E8D0), P.m.box(M((a0 + a1) / 2 - 3, UPD + 5.1, 0), (14.4, 0.3, 8.8), RED)
P.m.box(M(13.5, UPD + 7.4, 0), (4.4, 2.3, 4.4), WHITE), P.m.box(M(13.5, UPD + 7.8, 0), (4.5, 1.1, 4.5), 0xFFD080, rough=0.7, code=GLOW)      # wheelhouse
P.lathe(M(13.5, UPD + 9.7, 0), [(6.6, 0), (3.6, 1.6), (1.6, 3.8), (0.1, 5.4)], RED, 4, 0.5, yaw=math.pi / 4)
for sg in (-1, 1):                                                                       # tall funnels with crowns
    f0 = M(-1.0, UPD, sg * 5.4)
    P.lathe(f0, [(1.5, 0), (1.35, 17), (1.6, 17.2), (2.5, 19.4), (2.3, 19.4), (1.3, 17)], [IRON, RED, GOLD, GOLD, IRON], 18, 0.5)
    for a in np.arange(9) * 2 * math.pi / 9:
        d = V(math.cos(a), 0, math.sin(a))
        P.lathe(f0 + d * 2.4 + UP * 19.2, [(0.4, 0), (0.04, 1.4)], GOLD, 5, 0.4)
    for k in range(5):
        P.lathe(f0 + V(-1.6 * k - 0.5, 21.5 + 2.6 * k, 0.4 * k), [(0.02, -1.6 - 0.3 * k), (1.5 + 0.5 * k, 0), (0.02, 1.7 + 0.3 * k)], tint(0x5E6A78, 0x9AA8B4, k / 5), 9, 1.0)
    wc = M(-22, by + 1.4, sg * (HW + 3.0))                                                  # paddle wheels in their boxes
    c.prop('ferris.rotor', wc, 0.0, (0.88, 0.88, 1.3), move=2, args=(0.5, 0, 0, 0))
    n = 22
    for i in range(n):
        u, v = math.pi * i / n, math.pi * (i + 1) / n
        w_ = lambda a, q, z: wc + V(math.cos(a) * q, math.sin(a) * q, sg * z)
        f = [w_(u, 11.0, -2.6), w_(v, 11.0, -2.6), w_(v, 11.0, 2.8), w_(u, 11.0, 2.8)]
        m_ = (f[0] + f[2]) / 2 - wc
        P.m.face(f if np.cross(f[1] - f[0], f[2] - f[0]) @ m_ > 0 else f[::-1], WHITE, 0.7), P.m.face(f[::-1] if np.cross(f[1] - f[0], f[2] - f[0]) @ m_ > 0 else f, 0x8A7A6A, 0.9)
        f = [w_(u, 11.0, 2.8), w_(v, 11.0, 2.8), w_(v, 8.6, 2.8), w_(u, 8.6, 2.8)]
        P.m.face(f if np.cross(f[1] - f[0], f[2] - f[0]) @ (ez * sg) > 0 else f[::-1], (RED, CREAM)[i % 2], 0.7)
    P.beam(wc - ez * sg * 3, wc + ez * sg * 3.2, 0.6, IRON)
for k, a in enumerate(np.arange(a0 + 7, a1 - 2, 11)):                                              # the party below: chandeliers, bunting
    p = M(a, FL - 1.2, 0)
    P.tube([p + UP * 1.2, p], 0.08, GOLD, 5)
    P.lathe(p, [(0.1, 0), (2.4, -0.5), (2.5, -0.25), (0.2, 0.25)], GOLD, 16, 0.3)
    for j in range(8):
        d = V(math.cos(j * math.pi / 4), 0, math.sin(j * math.pi / 4)) * 2.4
        P.lathe(p + d - UP * 0.25, [(0.12, 0), (0.26, 0.4), (0.02, 0.9)], 0xFFE090, 6, 1.4, GLOW)
    P.lamp(p - UP * 1.4, 0xFFC878, 3_000_000, 30)
for sg in (-1, 1):
    for a in np.arange(a0 + 3, a1 - 1, 4.2):
        x_ = M(a, by + 0.1, sg * 14.6)
        if R.random() < 0.7:                                                                             # passengers at the rail
            P.lathe(x_, [(0.55, 0), (0.6, 0.9), (0.28, 1.6)], R.choice((RED, CYAN, VIOLET, 0xF0F0F0, AMBER, 0x3A6A4A)), 8, 0.9)
            P.lathe(x_ + UP * 1.5, [(0.05, 0), (0.4, 0.35), (0.4, 0.6), (0.05, 0.95)], 0xF0C8A0, 8, 0.9), P.lathe(x_ + UP * 2.25, [(0.7, 0), (0.7, 0.1), (0.36, 0.12), (0.34, 0.6), (0.02, 0.62)], R.choice((IRON, CREAM, RED)), 10, 0.8)
P.fence((land1, S['steamer'][0] + 16), 0, [(0.5, 0.66, 0.14, WHITE), (1.1, 1.3, 0.16, GOLD)], (4, 1.4, 0.16, WHITE)), P.fence((saloon[1] + 6, boat[1]), 0, [(0.5, 0.66, 0.14, WHITE), (1.1, 1.3, 0.16, GOLD)], (4, 1.4, 0.16, WHITE))
P.fence((S['steamer'][0] + 16, saloon[1] + 6), 0, [(0.0, 0.7, 0.4, 0x7A3A2E), (0.7, 0.9, 0.5, GOLD)])
P.slab((S['steamer'][0] + 90, boat[1]), 0.9, WOOD, DARKW, 0.5), P.trestle((S['steamer'][0] + 122, boat[1] - 4), OLD, 6, 0.3, low=-2.4, brace=30)
c.taken.append((M(0, 0, 0)[[0, 2]], np.array([1.0, 0]), np.array([0, 1.0]), HL + 2, HW + 8))
P.lamp(M(HL - 14, by + 8, 0), 0xFFD090, 3_000_000, 36)

# ---- the swamp ---------------------------------------------------------------------------------------------------------------------------


def cypress(x, z, h, plain=False):
    """Swollen at the foot, flat at the top, and hung with moss."""
    y = min(P.y(x, z), 0) - 1.0
    p = V(x, y, z)
    r = h * 0.085
    col = tint(0x6A5E58, 0x4E5650, R.random())
    P.lathe(p, [(r * 1.9, 0), (r * 1.35, h * 0.05), (r * 0.86, h * 0.14), (r * 0.6, h * 0.35), (r * 0.44, h * 0.7), (r * 0.3, h * 0.96)], [tint(col, 0, 0.25), col, col, col, col], 7 if plain else 10, 0.95, yaw=x)
    lf = tint(0x2E6E50, 0x5A8A4A, R.random())
    a0_ = R.uniform(0, 6)
    for k in range(3 if plain else 5):
        a, hh = a0_ + k * 2.4, h * (0.66 + 0.09 * k)
        d = V(math.cos(a), 0, math.sin(a))
        q = p + UP * hh + d * h * (0.24 - 0.03 * k)
        w = h * (0.21 - 0.018 * k)
        if not plain:
            P.tube([p + UP * (hh - h * 0.12), q - UP * h * 0.02], [r * 0.3, r * 0.14], col, 5)
        P.clump(q, w, w * 0.42, lf, None, (7, 4) if plain else (10, 5), x + k)
        if not plain:
            P.clump(q + V(math.cos(a + 2), 0, math.sin(a + 2)) * w * 0.7 + UP * w * 0.12, w * 0.66, w * 0.36, lf, None, (8, 4), z + k)
        if not plain:
            for j in range(5):
                b = j * 1.3 + a
                e = q + V(math.cos(b), 0, math.sin(b)) * w * 0.78
                ln, s2 = h * R.uniform(0.1, 0.24), V(-math.sin(b), 0, math.cos(b)) * w * 0.09
                for f in ([e - s2, e + s2, e + s2 * 0.3 - UP * ln, e - s2 * 0.3 - UP * ln * 0.9],):
                    P.m.face(f, 0x8AA88A, 1.0, shade=[0.8, 0.8, 1.1, 1.1]), P.m.face(f[::-1], 0x8AA88A, 1.0, shade=[0.8, 0.8, 1.1, 1.1])


n_ = 0
for _ in range(2600):
    x, z = R.uniform(-338, 228), R.uniform(-234, 184)
    near = np.hypot(L.pos[::5, 0] - x, L.pos[::5, 2] - z).min()
    h = R.uniform(20, 40)
    if near < 17 or not c.fits((x, 0, z), (1, 0, 0), (h * 0.14, h * 0.14)):
        continue
    if abs(x + 60) < 100 and abs(z - 10) < 30:
        continue                                                             # keep the view of the boat
    cypress(x, z, h, near > 48)
    if near < 34 and R.random() < 0.3:
        flies(V(x, 5, z), 7, 9)
    n_ += 1
    if n_ > 150:
        break
print('  cypress', n_)
n_ = 0
for _ in range(2200):                                                             # toadstools wherever it is dry, and some that like it wet
    x, z = R.uniform(-338, 228), R.uniform(-234, 184)
    r = R.choice((1.0, 1.4, 1.8, 2.6, 2.6, 3.6, 5.0, 7.0))
    y = P.y(x, z)
    if y < -1.6 or not c.fits((x, 0, z), (1, 0, 0), (r * 0.8, r * 0.8)):
        continue
    near = np.hypot(L.pos[::5, 0] - x, L.pos[::5, 2] - z).min()
    if near < 13 + r or near > 62 and r < 3:
        continue
    stool((x, y, z), r, y + r * R.uniform(1.5, 2.6), R.randrange(5), 0.24, 1_600_000 if r > 4.5 and near < 40 else 0, sides=22 if r > 3 else 12, dots=8 if r > 2 else 4)
    n_ += 1
    if n_ > 150:
        break
print('  stools', n_)
P.scatter(['fern0', 'fern1'], 60, (-330, -230, 220, 180), lambda x, y, z: y > 0.5 and np.hypot(L.pos[::5, 0] - x, L.pos[::5, 2] - z).min() < 40, (0.8, 1.7), None, 1.8, 3)
P.scatter(['reeds'], 110, (-330, -230, 220, 180), lambda x, y, z: -1.3 < y < 0.1 and np.hypot(L.pos[::5, 0] - x, L.pos[::5, 2] - z).min() < 45, (0.8, 1.5), None, 1.8, 3)
for x, z, a in ((-60, 44, 0.4), (20, 104, 2.0), (-20, 38, 1.2), (70, 100, 0.2), (-100, 40, 2.6), (-210, -30, 1.0), (30, -112, 0.7)):
    if P.y(x * Z, z * Z) < -0.8:
        c.prop('rowboat', (x * Z, 0.1, z * Z), a, 1.5, move=1, args=(0.6, 0, 0, 0))
for sp in ((town[1] + 10, lily[0] - 6), (boat[1] + 8, L.len - 78)):                                    # jars down the lanes
    for j, s_ in enumerate(np.arange(sp[0], sp[1], 17)):
        sd = 1 if j % 2 else -1
        o, t, r = P.edge(s_, sd, 1.0)
        jarlamp(o, 5.2, (LIME, CYAN, AMBER)[j % 3], 1_500_000 if j % 2 == 0 else 700_000, -r * sd)
        flies(o + UP * 4 + r * sd * 6, 9, 12)
for s_ in np.arange(lily[0], stools[1], 26):
    flies(P.edge(s_, R.choice((-1, 1)), 7, 4)[0], 10, 12)
# A hollow with a still in it, and roots over the lane through the mire
for s_, h in ((S['mire'][0] + 52, 12.0), (S['mire'][0] + 112, 13.5), (S['home'][0] + 96, 12.5)):
    a, t, r = P.edge(s_, -1, 3)
    b = P.edge(s_ + 5, 1, 3.4)[0]
    m = (a + b) / 2
    for k, (dz, th) in enumerate(((0, 1.5), (3.4, 0.9), (-3.0, 1.0))):
        P.tube([a - UP * 2 + t * dz, a + UP * h * 0.55 + t * dz * 0.6 - r * 0.6, m + UP * (h + k * 0.7) + t * dz * 0.2, b + UP * h * 0.6 - t * dz * 0.6 + r * 0.5, b - UP * 2 - t * dz], [th * 1.6, th, th * 0.8, th, th * 1.6], tint(0x5E5048, 0x6E7A54, 0.3 * k), 9, 0.95)
    for j in range(8):
        e = mix(a, b, (j + 0.7) / 8.4) + UP * (h * (0.72 + 0.32 * math.sin((j + 0.7) / 8.4 * math.pi)) - 0.4)
        ln = R.uniform(1.0, 2.6)
        f = [e - r * 0.5, e + r * 0.5, e + r * 0.15 - UP * ln, e - r * 0.15 - UP * ln]
        P.m.face(f, 0x8AA88A, 1.0), P.m.face(f[::-1], 0x8AA88A, 1.0)
    P.lathe(m + UP * (h - 2.4), [(0.05, -0.8), (0.7, -0.3), (0.7, 0.4), (0.05, 0.8)], LIME, 10, 1.2, GLOW), P.lamp(m + UP * (h - 3), LIME, 1_600_000, 24)

# ---- what there is to do -------------------------------------------------------------------------------------------------------------------------
P.boxes(L.len + 92, -5.6, -1.9, 1.9, 5.6)
P.boxes(S['mire'][0] + 84, -5, 0, 5)
P.boxes(g1 + 42, -4.8, 0, 4.8)
P.boxes(stools[0] + 88, -4.6, 0, 4.6)
P.boxes(stools[0] + 240, -4.6, 0, 4.6)
P.boxes(S['steamer'][0] + 60, -5, 0, 5)
P.boxes(S['home'][0] + 112, -5, 0, 5)
P.pads((L.len + 62, 4.8), (S['mire'][0] + 30, -4.6), (S['mire'][0] + 150, 0), (g1 + 26, 0), (stools[0] + 40, 0), (stools[0] + 186, 0), (launch - 44, 0), (stools[0] + 290, 4.4), (S['steamer'][0] + 40, 0), (S['home'][0] + 40, 4.8), (S['home'][0] + 170, 0))
P.zone('bog', (S['mire'][0] + 60, S['mire'][0] + 78), (-1.0, -0.1), 0.6), P.zone('bog', (S['mire'][0] + 108, S['mire'][0] + 126), (0.1, 1.0), 0.6), P.zone('bog', (S['home'][0] + 72, S['home'][0] + 92), (-0.2, 1.0), 0.6)
P.machine('spring', stools[0] + 62, 4.6, 1.0), P.machine('spring', stools[0] + 112, -4.6, 1.0), P.machine('spring', stools[0] + 216, 4.6, 1.0), P.machine('spring', g2 + 24, -4.8, 1.0), P.machine('spring', S['home'][0] + 140, 4.8, 1.0)
P.kick(L.len + 128, 4.6), P.kick(S['home'][0] + 60, -4.8), P.kick(L.len - 96, 4.6, 2.4)
c.mark('mover', L.len + 118, 0.6, 0.7), c.mark('mover', S['steamer'][0] + 104, 0.6, 0.8)
P.save(0)
