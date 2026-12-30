"""Moonlit Marina: along a lamplit front, over a drawbridge left open, through the docks and into the
stern of a liner, out along its deck and off the bow, round the lighthouse and home by the fun pier.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from place import *

P = Place('marina', [
    #  x     z     y    half  left   right
    (-96,     0,  4.0, 9.2,  10.4, 10.4, 'front'),
    (-20,     0,  4.0, 9.2,  10.4, 10.4),
    (56,     -2,  4.0, 9.0,  10.2, 10.2),
    (118,   -12,  4.4, 8.6,  9.6,  9.6),
    (164,   -52,  5.4, 8.4,  9.2,  9.2, 'bridge'),
    (176,  -108,  6.4, 8.4,  9.2,  9.2),
    (180,  -158,  5.4, 8.6,  9.8,  9.8, 'docks'),
    (212,  -198,  4.6, 9.4,  10.8, 10.8),
    (190,  -240,  4.6, 9.2,  10.4, 10.4),
    (196,  -286,  4.6, 9.2,  10.4, 10.4),
    (152,  -308,  5.0, 8.8,  10.,  10.),
    (92,   -300,  6.4, 8.4,  9.2,  9.2, 'ship'),
    (24,   -300,  8.6, 8.4,  9.2,  9.2),
    (-44,  -300, 13.6, 8.6,  9.6,  9.6),
    (-100, -300, 15.6, 8.6,  9.6,  9.6),
    (-138, -300, 15.8, 8.6,  9.6,  9.6, 'soar'),
    (-200, -292, 12.0, 8.6,  9.6,  9.6),
    (-258, -274,  5.2, 9.6,  11.,  11., 'light'),
    (-300, -240,  5.4, 9.0,  10.5, 10.5),
    (-316, -192,  5.6, 9.0,  10.5, 10.5),
    (-298, -146,  4.8, 9.0,  10.,  10., 'pier'),
    (-256, -118,  4.6, 9.0,  10.,  10.),
    (-262,  -72,  4.6, 9.0,  10.,  10.),
    (-290,  -34,  4.4, 9.0,  10.,  10., 'plaza'),
    (-252,    6,  4.0, 9.0,  10.4, 10.4),
    (-196,    6,  4.0, 9.2,  10.4, 10.4),
], ['coast'], seed=15)
L, S, c, R, on = P.L, P.S, P.c, P.R, P.on
WHITE, NAVY, RED, GOLD, IVORY, STEEL, WOOD = 0xF6F0E6, 0x1C2C54, 0xD0382E, 0xE8B848, 0xFFEBD2, 0x8A94A4, 0x8E6440
BULB = [0xFFB040, 0xFF6A5A, 0x6AC8FF, 0xFFE08A]

lip = S['bridge'][0] + 58
P.jump(lip, 15)
ds = on('bridge', 14, -12)
P.deck(ds)
launch = S['soar'][0] + 12
land_at = S['light'][0] - 10
P.flight(launch, land_at, ((0.3, -2, 0.6), (0.7, 2, 0.4)))
ship = (S['ship'][0] - 6, launch)
P.deck((S['ship'][0] - 26, launch))
hold = (S['ship'][0] + 4, S['ship'][0] + 146)
P.indoor(hold, 0.55, 8)
pier = on('pier', 4, -6)
P.deck(pier)
P.waves(on('pier', 16, -50), 1.5, 26)
P.flat(on('front', -20, 0)), P.flat(on('light', 0, 20))


def height(x, z):
    n = fbm(x, 0, z, 0.02, 3, 5) - 0.5
    # The town climbs away from the water in steps
    q = np.maximum(z - 24 + 8 * n, 0) / 25
    town = 3.8 + (np.floor(q) + smooth(0.78, 1.0, q % 1)) * 4.6 * smooth(0, 26, z - 14) + 16 * smooth(150, 330, z) * fbm(x, 0, z, 0.01, 3, 6)
    shore = -11 - z                                       # how far out to sea
    y = mix(town, -6, smooth(0, 1.5, shore))
    # The docks, a square-cut quay
    d = np.maximum(np.abs(x - 226) - 82, np.abs(z + 226) - 92)
    y = np.maximum(y, mix(4.2, -6, smooth(-1, 0.5, d)))
    # The lighthouse rock, and a mole of boulders
    r = np.hypot((x + 292) * 0.9, z + 218) - 52 + 20 * n
    y = np.maximum(y, mix(5.0 + 2 * n, -6, smooth(-6, 10, r)))
    # The far side of the bay
    r = np.hypot(x - 20, (z + 640) * 1.3)
    return np.maximum(y, -6 + 60 * smooth(330, 60, r) * fbm(x, 0, z, 0.012, 3, 9))


g = P.land((-385, -8, -345), (330, 62, 178), P.settle(height, 26, 4, low=0.2))
P.roads(slope=2.2, side=1.2, open_=0.5)


def weigh(p, n, shade):
    soil, grow, rock, _ = P.wild(p, n, shade, (4.6, 6.0), (0.8, 0.6))
    x, y, z = p.T
    pave = np.maximum(smooth(-160, -120, z) * smooth(16, 40, y + 40) * smooth(40, 30, z), 0) * (z > -20)
    dock = (np.abs(x - 226) < 86) & (np.abs(z + 226) < 96)
    pave = np.where(dock | ((z > -13) & (z < 26)), 1.0, 0.0)
    wall = rock * (z > 10) * (z < 150)
    pave = np.maximum(pave, wall)
    return soil * (1 - pave), grow * (1 - pave), rock * (1 - pave), pave


P.skin(weigh, 0.08)


def far(x, z):
    away = np.maximum(np.maximum(-385 - x, x - 330), np.maximum(-345 - z, z - 178))
    return height(x, z) + smooth(0, 240, away) * smooth(-20, 60, z) * 60 * fbm(x, 0, z, 0.009, 3, 40)


P.hills(far, (-1000, -1000, 1000, 760), 13, weigh, under=-5.5)

# ---- the road ----------------------------------------------------------------------------------
P.lay((2, on('front', -20, -40), 10), (1, ds, 3), (1, (S['ship'][0] - 26, S['ship'][0]), 2), (1, (hold[0], hold[1]), 2), (1, (hold[1], launch + 3), 2), (1, on('pier'), 3), (2, on('plaza', 0, 40), 8), soft=2)
P.walls()
P.sides(on('docks', 0, -30), 0.6, 0.22, 0xF2C230), P.line(on('docks', 0, -30), 0, 0.2, WHITE, 0.8, 4, 5)
P.sides(on('light'), 0.5, 0.2, WHITE), P.line(on('light', 6, 0), 0, 0.2, WHITE, 0.8, 4, 5)
stone = ([(-0.4, 0.7, 0.55, 0xB8AEA8), (0.7, 0.86, 0.68, 0xD8CEC4)], None)
P.fence((S['plaza'][0], L.len + ds[0]), 0, *stone)
P.fence(on('docks', -12, -20), 0, [(0.45, 0.85, 0.1, 0xF2C230, 0, 0.4)], (4, 0.8, 0.1, 0x33363C))
P.fence(on('light', -10, 0), 0, *stone)
iron = ([(0.42, 0.5, 0.07, IVORY, 0, 0.4), (0.76, 0.84, 0.07, IVORY, 0, 0.4), (1.1, 1.22, 0.12, IVORY, 0, 0.4)], (3, 1.2, 0.09, IVORY))
P.fence(ds, 0, *iron), P.fence(pier, 0, *iron), P.fence((hold[1] + 4, launch), 0, *iron), P.fence((S['ship'][0] - 26, S['ship'][0] + 2), 0, *iron)
P.curb((0x2E6FC8, WHITE), skip=(ds, (ship[0] - 20, launch), pier))

# ---- the drawbridge ------------------------------------------------------------------------------
P.slab(ds, 1.2, 0x3E5A7C, 0x2C4058)
for s_, sg in ((ds[0] + 8, 1), (ds[1] - 8, -1)):
    q, t, r = P.spot(s_)
    w = 13.6
    for sd in (-1, 1):
        b = q + r * sd * w
        P.block((b[0], 6, b[2]), (3.2, 13.5, 3.2), r, t, (0, 0, 1))
        P.m.box((b[0], 20.0, b[2]), (3.8, 0.7, 3.8), IVORY, r, t)
        P.lathe((b[0], 20.6, b[2]), [(5.0, 0), (3.2, 3.2), (0.3, 9.5), (0.05, 12)], 0x2E5A78, 4, 0.6, yaw=math.pi / 4 - turned(t))
        P.m.box((b[0], 15.5, b[2]), (3.25, 1.2, 0.8), 0xFFD078, r, t, 0.2, GLOW), P.m.box((b[0], 15.5, b[2]), (0.8, 1.2, 3.25), 0xFFD078, r, t, 0.2, GLOW)
        # Chains to the lip of each leaf
        e = P.spot(lip - 2 if sg > 0 else lip + 17, sd * 9.6, 1.0)[0]
        a = q + r * sd * 11.5 + UP * 12.5 + t * sg * 3
        P.tube([a + (e - a) * u - UP * 2.0 * u * (1 - u) for u in np.linspace(0, 1, 8)], 0.2, STEEL, 6, 0.4)
    P.beam(q - r * w + UP * 14, q + r * w + UP * 14, (1.1, 1.5), 0x3E5A7C)
    P.string(q - r * 11 + UP * 12.8 - t * 1.3 * sg, q + r * 11 + UP * 12.8 - t * 1.3 * sg, 1.0, 14, BULB)
    P.lamp(q + UP * 10, 0xFFC890, 1_600_000, 30)

# ---- the liner -------------------------------------------------------------------------------------
q0, t, r = P.spot((ship[0] + launch) / 2)
yaw = turned(t)
half = (launch - ship[0]) / 2 + 3
O = np.array([q0[0], 0, q0[2]])
at_ = np.array([np.dot(L.pos[i] - O, t) for i in P.run((ship[0] - 20, launch + 6))])
ro = np.array([L.pos[i, 1] for i in P.run((ship[0] - 20, launch + 6))])
DECK_Y = 15.3
hz = half - 146 + 2          # where the way comes out on deck, metres ahead of the middle (-z)
hz = np.dot(P.spot(hold[1])[0] - O, t)


def hull(x, y, z):
    f = -z                    # forward
    u = np.clip((f + half) / (2 * half), 0, 1)
    b = 16.5 * np.minimum(smooth(-0.06, 0.16, u) ** 0.5, 1) * np.sqrt(np.clip(1 - np.clip((u - 0.66) / 0.40, 0, 1) ** 2.3, 0.0004, 1))
    flare = 1 + 0.02 * np.clip(y - 2, -8, 14) * smooth(0.6, 1, u)
    d = np.maximum((np.abs(x) - b * flare) * 0.9, np.maximum(y - DECK_Y - 1.0 * smooth(0.7, 1, u), -y - 6))
    d = np.maximum(d, np.maximum(f - half - 0.25 * (y - 4), -f - half))
    # Cabins over the way in
    for top, w, a0, a1 in ((25.6, 14.2, -half + 4, hz), (29.4, 12.0, -half + 14, hz - 9), (32.8, 9.5, -half + 30, hz - 20)):
        d = np.minimum(d, d_box(x, y - (top + 13) / 2, f - (a0 + a1) / 2, (w, (top - 13) / 2, (a1 - a0) / 2), 1.0))
    road = np.interp(f, at_, ro)
    inside = np.maximum(np.maximum(np.abs(x) - 10.9, road - 0.35 - y), np.where(f < hz + 1, y - road - 8.6, -20))
    return np.maximum(d, -inside)


def coat(p, n):
    x, y, z = p.T
    out = np.tile(rgb(WHITE), (len(p), 1))
    side = y < DECK_Y + 0.6
    out[side & (y < 12.8)] = rgb(NAVY)
    out[y < 1.4] = rgb(0x9A2A26)
    inner = (np.abs(x) < 11.2) & (-z < hz - 0.6) & (y > np.interp(-z, at_, ro) - 0.6) & (y < np.interp(-z, at_, ro) + 8.9)
    out[inner] = rgb(0x7A3A2C)
    deck = (n[:, 1] > 0.8) & ~inner
    out[deck] = rgb(0xC09468)
    return out


P.sculpt(O, (-19, -7, -half - 6), (19, 34, half + 2), hull, coat, yaw, 0.6, 0.45, adaptivity=0.01)
fwd = lambda f, x, y: O + t * f + r * x + UP * y
# Rows of lit windows
for y, w, a0, a1, st, h in ((18.2, 14.25, -half + 9, hz - 4, 3.6, 0.8), (22.4, 14.25, -half + 9, hz - 4, 3.6, 0.8), (27.2, 12.05, -half + 18, hz - 13, 3.6, 0.7), (31.0, 9.55, -half + 34, hz - 24, 3.6, 0.6)):
    for f in np.arange(a0, a1, st):
        for sd in (-1, 1):
            P.m.box(fwd(f, sd * w, y), (0.08, h, 1.05), 0xFFD688, r, t, 0.2, GLOW)
for f in np.arange(-half + 14, half - 62, 4.4):
    for sd in (-1, 1):
        for y in (4.4, 8.0):
            if R.random() < 0.85:
                P.m.box(fwd(f, sd * 16.55, y), (0.1, 0.5, 0.5), 0xFFCB70, r, t, 0.2, GLOW)
for f, k in ((-half + 44, 1), (-half + 72, 0.96), (-half + 98, 0.92)):
    if f > hz - 26:
        continue
    b = fwd(f, 0, 32)
    P.tube([b, b - t * 3 * k + UP * 12 * k], [4.4 * k, 4.0 * k], RED, 20, 0.4)
    P.tube([b - t * 2.2 * k + UP * 8.6 * k, b - t * 2.95 * k + UP * 11.4 * k], 4.35 * k, 0x22222A, 20, 0.5)
    P.tube([b - t * 1.6 * k + UP * 6.4 * k, b - t * 2.1 * k + UP * 8.2 * k], 4.42 * k, WHITE, 20, 0.5)
m0, m1 = fwd(hz + 14, 0, 0), fwd(half - 12, 0, 0)
P.tube([fwd(hz - 14, 0, 32), fwd(hz - 14, 0, 48)], [0.5, 0.25], IVORY, 9)
P.string(fwd(hz - 14, 0, 47), fwd(half - 2, 0, 18), 6, 44, BULB, 0.17), P.string(fwd(hz - 14, 0, 47), fwd(-half + 2, 0, 24), 9, 44, BULB, 0.17)
for sd in (-1, 1):                    # lifeboats
    for f in np.arange(-half + 22, hz - 12, 15):
        a = fwd(f, sd * 15.6, 17.6)
        P.lathe(a, [(0.1, -1.4), (1.2, -0.7), (1.55, 0.1), (1.3, 0.5), (0.1, 1.1)], [0xF08A2A, 0xF08A2A, WHITE, WHITE], 12, 0.5)
        P.beam(a + UP * 1.2, a + UP * 3.6 - r * sd * 1.6, 0.13, WHITE)
# The ballroom inside
P.shell((hold[0] + 1, hold[1] - 0.5), [(-1, 0.9, -0.2), (-1, 0.9, 1.6), (-1, 0.75, 1.75), (-1, 0.8, 6.6), (-1, 0.3, 7.6), (-0.8, 0, 7.9), (0.8, 0, 7.9), (1, 0.3, 7.6), (1, 0.8, 6.6), (1, 0.75, 1.75), (1, 0.9, 1.6), (1, 0.9, -0.2)],
        col=[0x6A3426, GOLD, 0xB8402E, GOLD, 0xFFF0D8, 0xF6E4C8, 0xFFF0D8, GOLD, 0xB8402E, GOLD, 0x6A3426], ribs=(12, 0.3, GOLD))
P.line((hold[0] + 1, hold[1]), 0, 5.4, 0xB02A34, 0.85), P.line((hold[0] + 1, hold[1]), -2.5, 0.25, GOLD, 0.9), P.line((hold[0] + 1, hold[1]), 2.5, 0.25, GOLD, 0.9)
for k, s_ in enumerate(np.arange(hold[0] + 10, hold[1] - 6, 18)):
    a = P.spot(s_, 0, 7.8)[0]
    P.tube([a, a - UP * 0.7], 0.08, GOLD, 6)
    for rad, y, n_ in ((1.5, -0.8, 14), (0.9, -1.15, 9), (0.35, -1.5, 5)):
        for j in range(n_):
            e = 2 * math.pi * j / n_
            P.m.box(a + UP * y + rad * np.array([math.cos(e), 0, math.sin(e)]), (0.13, 0.2, 0.13), 0xFFE2A8, rough=0.4, code=GLOW)
    if k % 2 == 0:
        P.lamp(a - UP * 1.2, 0xFFCE90, 1_300_000, 26)
    for sd in (-1, 1):
        m = P.spot(s_ + 9, sd * 9.95, 4.1)[0]
        P.m.box(m, (0.08, 1.1, 1.5), 0x9ABCE8, r, t, 0.08, GLOW)
        P.beam(m - t * 1.6 + UP * 1.2, m + t * 1.6 + UP * 1.2, 0.12, GOLD), P.beam(m - t * 1.6 - UP * 1.2, m + t * 1.6 - UP * 1.2, 0.12, GOLD)
# A gangway from the quay
P.slab((S['ship'][0] - 26, S['ship'][0]), 0.6, STEEL)
P.arcs((hold[0] - 2, hold[0]), 9, 8.4, 0.35, GOLD, 0.9, 20, 0.3, power=0.4)
P.arcs((launch - 5, launch - 3), 9, 9.5, 0.12, IVORY, 0.3, 16)

# ---- the pier -------------------------------------------------------------------------------------------
P.slab(pier, 0.8, WOOD)
P.trestle(pier, 0x5E4632, 5, 0.26, low=-6, brace=5)
fq, ft, fr = P.spot(S['pier'][0] + 78)
F = fq - fr * -1 * 0 + fr * (-46 if True else 46)
F = P.spot(S['pier'][0] + 78, -44)[0]
F[1] = 4.4
for a in np.linspace(-26, 26, 7):          # the wheel's own pier
    for b in np.linspace(-20, 20, 5):
        p = F + ft * a + fr * b
        P.beam(p * [1, 0, 1] - UP * 6, p - UP * 0.7, 0.35, 0x5E4632)
P.m.box(F - UP * 0.45, (22, 0.4, 28), 0xA87C54, fr, ft)
P.m.box(F - UP * 0.45 + fr * 28, (7, 0.38, 9), 0xA87C54, fr, ft)
c.taken.append((F[[0, 2]], fr[[0, 2]], ft[[0, 2]], 22, 28))
k = 2.7
fy = turned(fr)
c.prop('ferris', F, fy, k), c.prop('ferris.rotor', F + UP * 12.5 * k, fy, k, move=2, args=(0.16, 0, 0, 0))
P.lamp(F + UP * 14 + fr * 12, 0xFFB0D0, 3_000_000, 50)
for i, (a, b) in enumerate(((-22, 14), (22, 14), (-22, -12), (22, -12))):
    c.prop(('stall0', 'stall1')[i % 2], F + ft * a + fr * b, fy, 1.3)
for s_ in np.arange(pier[0] + 6, pier[1], 17):
    a, b = P.edge(s_, -1, 0.5)[0], P.edge(s_, 1, 0.5)[0]
    for e in (a, b):
        P.tube([e - UP, e + UP * 7], 0.13, IVORY, 7)
    P.string(a + UP * 6.8, b + UP * 6.8, 1.4, 16, BULB, 0.15)
P.arcs((pier[0] + 2, pier[0] + 3), 9, 10.5, 0.6, [RED, WHITE], 0.8, 22)

# ---- the lighthouse ----------------------------------------------------------------------------------------
P.keep(3, 0.6)
at = np.array([-268.0, 0, -212.0])
at[1] = P.y(at[0], at[2]) - 0.5
P.lathe(at, [(9.5, -2), (9.0, 2.0), (7.6, 2.3), (7.2, 8), (6.6, 14.5), (6.1, 21), (5.6, 27.5), (5.2, 34)], [0x9A9088, 0x9A9088, WHITE, RED, WHITE, RED, WHITE], 28, 0.6)
P.lathe(at + UP * 34, [(5.2, 0), (7.4, 0.8), (7.4, 1.3), (4.0, 1.35)], IVORY, 28)
P.lathe(at + UP * 35.3, [(3.7, 0), (3.7, 4.6)], 0xFFF0B0, 16, 0.75, GLOW)
P.lathe(at + UP * 39.9, [(4.8, 0), (3.6, 1.8), (0.4, 4.4), (0.1, 6.4)], RED, 28, 0.4)
for a in np.linspace(0, 2 * math.pi, 20, endpoint=False):
    e = np.array([math.cos(a), 0, math.sin(a)])
    P.beam(at + UP * 35 + e * 7.1, at + UP * 36.4 + e * 7.1, 0.07, IVORY)
P.lathe(at + UP * 36.4, [(7.05, 0), (7.2, 0.12), (7.05, 0.2)], IVORY, 28)
P.lamp(at + UP * 37, 0xFFF0C0, 6_000_000, 80)
c.taken.append((at[[0, 2]], np.array([1.0, 0]), np.array([0, 1.0]), 10, 10))
P.scatter(['rock0', 'rock1', 'rock2'], 70, (-372, -300, -225, -130), lambda x, y, z: -4 < y < 4.4, (0.9, 2.6), 1.6, 1.5, 9)

# ---- the docks -----------------------------------------------------------------------------------------------
CRATES = [0xC8432E, 0x2E6FA8, 0x3E8E5A, 0xE0A030, 0x7A4A8E, 0xD8D0C4]


def container(p, along, side, col):
    P.m.box(p + UP * 1.35, (1.3, 1.35, 3.2), col, side, along, 0.6)
    for u in np.linspace(-2.9, 2.9, 11):
        for sd in (-1, 1):
            P.m.box(p + UP * 1.35 + along * u + side * sd * 1.33, (0.06, 1.2, 0.14), col, side, along, 0.6)
    for sd in (-1, 1):
        P.m.box(p + UP * 1.35 + along * sd * 3.22, (0.05, 1.2, 0.05), 0x2A2C30, side, along)


for _ in range(420):
    x, z = R.uniform(150, 302), R.uniform(-312, -140)
    a = R.choice((0, math.pi / 2))
    d, e = np.array([math.sin(a), 0, math.cos(a)]), np.array([math.cos(a), 0, -math.sin(a)])
    if P.y(x, z) > 3.8 and c.fits((x, 0, z), e, (1.5, 3.4), 0.2):
        for j in range(R.choice((1, 2, 2, 3, 4))):
            container(np.array([x, P.y(x, z) + j * 2.72, z]) + d * R.uniform(-0.15, 0.15), d, e, R.choice(CRATES))
for s_, sd in ((S['docks'][0] + 50, 1), (S['docks'][0] + 104, 1)):       # cranes with their arms over the road
    q, tt, rr = P.edge(s_, sd, 4)
    for a in (-5, 5):
        for b in (0, 7):
            P.beam(q + tt * a + rr * sd * b, q + tt * a * 0.6 + rr * sd * b + UP * 22, 0.45, 0xF2A020)
        P.beam(q + tt * a * 0.8 + UP * 11, q + tt * a * 0.8 + rr * sd * 7 + UP * 11, 0.3, 0xF2A020)
    P.m.box(q + UP * 23 + rr * sd * 3, (6, 1.6, 4), 0xD88A18, rr, tt)
    e = q + UP * 24.5 - rr * sd * 30
    for dz in (-1.2, 1.2):
        P.beam(q + UP * 24 + rr * sd * 12 + tt * dz, e + tt * dz, 0.3, 0xF2A020)
    P.beam(q + UP * 33 + rr * sd * 3, e + rr * sd * 8, 0.16, 0x3A3C44), P.beam(q + UP * 24 + rr * sd * 3, q + UP * 33 + rr * sd * 3, 0.4, 0xF2A020)
    h = q - rr * sd * 13 + UP * 14
    P.beam(h + UP * 2.8, h + UP * 10, 0.06, 0x3A3C44), container(h, tt, rr, RED)
    P.m.box(e, (0.4, 0.4, 0.4), 0xFF4030, rough=0.6, code=GLOW)
for s_ in np.arange(S['docks'][0] + 6, S['ship'][0] - 30, 34):
    q, tt, rr = P.edge(s_, -1, 0.9)
    P.tube([q - UP, q + UP * 9, q + UP * 9.8 + rr * 2.4], 0.14, 0x4A4E58, 7)
    P.m.box(q + UP * 9.7 + rr * 2.6, (0.7, 0.1, 0.3), 0xFFE2B0, rr, tt, 0.6, GLOW), P.lamp(q + UP * 9.2 + rr * 2.6, 0xFFDCA8, 1_500_000, 28)

# ---- the town ----------------------------------------------------------------------------------------------------
shops, houses = ['shop0', 'shop1', 'shop2', 'house0', 'house1', 'house2'], ['house0', 'house1', 'house2']
span = (S['plaza'][0] + 20, L.len + S['front'][0] + 206)
P.row(shops, span, 1, 3.4, (0.6, 2.4), (1.1, 1.3), 'in', 4)
P.row(['stall0', 'crates', 'stall1', 'nets', 'crates'], span, 1, 0.5, (6, 14), 1.0, 'in', 2)
for row, z in enumerate((40, 65, 90, 115, 141)):
    x = -330 + R.uniform(0, 8)
    while x < 300:
        nm = R.choice(houses + ['tree', 'palm0'])
        k = R.uniform(1.0, 1.35)
        w, d = P.size[nm][4] * k, P.size[nm][5] * k
        y = P.y(x + w, z)
        if y > 3 and c.fits((x + w, y, z), (1, 0, 0), (w, d), 0.2):
            c.prop(nm, (x + w, y - 0.4, z), 0 + R.uniform(-0.05, 0.05), k)
        x += 2 * w + R.uniform(0.5, 7)
for s_ in np.arange(span[0], span[1], 25):
    for sd in (-1, 1):
        q, tt, rr = P.edge(s_, sd, 1.0)
        if c.fits(q, tt, (0.4, 0.4)):
            c.prop('lamp', q, turned(-rr * sd), 1.1)
    if int(s_ / 25) % 2:
        P.lamp(P.spot(s_, 0, 6.4)[0], 0xFFB468, 2_000_000, 34)
    a, b = P.edge(s_ + 12, -1, 1.0)[0], P.edge(s_ + 12, 1, 1.0)[0]
    for e in (a, b):
        P.tube([e - UP, e + UP * 7.4], 0.12, 0x2E3440, 7)
    P.string(a + UP * 7.2, b + UP * 7.2, 1.5, 16, BULB, 0.15)
# Boats: moored along the front and riding in the bay
boats = ['trawler', 'rowboat', 'boat', 'boat']
for k in range(150):
    x, z = R.uniform(-240, 160), R.uniform(-262, -18)
    nm = R.choice(boats if z > -70 else boats + ['buoy', 'buoy'])
    s1 = R.uniform(1.0, 1.5)
    if P.y(x, z) < -3 and c.fits((x, 0, z), (1, 0, 0), (P.size[nm][5] * s1 * 0.7, P.size[nm][5] * s1), 1.5):
        c.prop(nm, (x, 0, z), R.uniform(0, 6.28) if z < -60 else R.uniform(-0.3, 0.3), s1, move=1, args=(R.uniform(0.7, 1.1), 0, 0, 0))
P.scatter(['palm0', 'palm1', 'palm2'], 70, (-370, -14, 320, 170), lambda x, y, z: y > 3.5, (0.9, 1.4), 1.2, 1.5)
P.scatter(['tree', 'bush'], 130, (-370, 20, 320, 172), lambda x, y, z: y > 6, (0.9, 1.6), 1.8, 2)
P.scatter(['tree', 'house0', 'house1', 'house2'], 170, (-640, 178, 640, 480), lambda x, y, z: y > 4, (1.3, 2.2), 6)
P.scatter(['tree'], 90, (-300, -760, 340, -440), lambda x, y, z: y > 2, (1.6, 2.8), 4)

# ---- what there is to do -------------------------------------------------------------------------------------------
P.boxes(S['front'][0] + 100, -5.6, -1.9, 1.9, 5.6)
P.boxes(S['docks'][0] + 36, -5, 0, 5)
P.boxes(hold[0] + 60, -5, -1.7, 1.7, 5)
P.boxes(S['light'][0] + 52, -5, 0, 5)
P.boxes(S['pier'][0] + 100, -5, 0, 5)
P.boxes(S['plaza'][0] + 60, -5.6, -1.9, 1.9, 5.6)
P.pads((S['front'][0] + 56, 0), (S['front'][0] + 170, -5), (lip - 34, 0), (S['docks'][0] + 90, 5), (hold[0] + 24, 0), (hold[1] + 14, 0), (S['light'][0] + 96, -4.6), (S['pier'][0] + 116, 0), (S['plaza'][0] + 30, -5))
P.kick(S['docks'][0] + 64, -4.6), P.kick(S['light'][0] + 24, 4.6), P.kick(S['front'][0] + 200, 4.8)
P.machine('spring', S['docks'][0] + 124, -4, 1, 0, 2.5)
for s_, a, v in ((S['front'][0] + 144, 6, 0.9), (S['docks'][0] + 20, 5.5, 1.0), (S['plaza'][0] + 150, 6, 1.0), (S['front'][0] + 80, 6, 1.1)):
    c.mark('mover', s_, a, v)
P.save(0)
