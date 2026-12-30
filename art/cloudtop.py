"""Cloudtop Citadel: across an aqueduct in the sky, through the great hall and up round the ramparts,
off the top onto the deck of a flying ship, and off its bow to the island where the rivers fall.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from place import *

K = 1.06
P = Place('cloudtop', [
    #  x     z     y    half  left   right
    (-160,   0,  40.0, 9.6,  11.,  11., 'garden'),
    (-90,    0,  40.0, 9.6,  11.,  11.),
    (-20,   -4,  40.0, 9.4,  10.6, 10.6),
    (26,   -16,  40.6, 9.0,  10.,  10., 'aqueduct'),
    (70,   -36,  42.0, 9.0,  10.,  10.),
    (112,  -46,  43.0, 9.2,  10.4, 10.4, 'hall'),
    (160,  -46,  44.0, 9.2,  10.4, 10.4),
    (206,  -38,  45.0, 9.2,  10.4, 10.4, 'ramparts'),
    (242,   -4,  49.0, 9.0,  10.,  10.),
    (250,   44,  55.0, 9.0,  10.,  10.),
    (226,   86,  61.0, 9.0,  10.,  10.),
    (180,  104,  67.0, 9.0,  10.,  10.),
    (134,   88,  73.0, 9.0,  10.,  10.),
    (110,   46,  78.0, 9.0,  10.,  10.),
    (108,    6,  80.0, 9.0,  10.,  10., 'soar'),
    (96,  -54,  76.0, 9.0,  10.,  10.),
    (66,  -106,  67.0, 9.0,  10.,  10.),
    (24,  -146,  59.0, 9.8,  10.4, 10.4, 'ship'),
    (-26, -174,  58.0, 9.6,  10.4, 10.4),
    (-74, -186,  58.0, 9.4,  10.4, 10.4, 'leap'),
    (-130, -182, 53.0, 9.4,  10.4, 10.4),
    (-196, -166, 40.0, 9.8,  11.4, 11.4, 'falls'),
    (-244, -134, 38.4, 9.4,  10.6, 10.6),
    (-262, -88,  38.0, 9.2,  10.4, 10.4),
    (-242, -46,  38.6, 9.2,  10.4, 10.4),
    (-252,  -8,  39.6, 9.4,  10.6, 10.6),
    (-216,   8,  40.0, 9.4,  11.,  11.),
], ['sky'], seed=28, zoom=K)
L, S, c, R, on = P.L, P.S, P.c, P.R, P.on
MARBLE, CREAM, GOLD, BLUE, DEEP, PINK = 0xF6F0E4, 0xE8DCC4, 0xF0BC48, 0x3E74D8, 0x24489A, 0xF4A8B8
W = (1, 0, 0)

aq = (S['aqueduct'][0] + 2, S['hall'][0] - 8)
P.deck(aq)
hall = (S['hall'][0] + 6, S['hall'][1] - 4)
P.indoor(hall, 0.55, 8)
climb = (S['ramparts'][0] + 40, S['soar'][0] + 12)
P.deck(climb)
launch, land1 = S['soar'][0] + 12, S['ship'][0] - 14
P.flight(launch, land1, ((0.22, -2, 1.0), (0.45, 4, 1.4), (0.65, -4, 0.8), (0.84, 0, 0.2)))
leap, land2 = S['leap'][0] + 16, S['falls'][0] - 12
P.flight(leap, land2, ((0.3, 3, 0.8), (0.65, -3, 0.6)))
P.deck((land1, leap))
P.flat(on('garden', -20, -10))
grotto = (S['falls'][0] + 76, S['falls'][0] + 138)
P.tunnel(grotto, 12.5, 0.5, 1.6, 12)

ISLES = [(-76, 2, 106, 58, 66), (180, 26, 104, 96, 96), (-236, -78, 66, 104, 74)]
BASE = P.settle(lambda x, z: 40.5 + 4 * (fbm(x, 0, z, 0.03, 3, 5) - 0.45) + 0 * x, 24, 5, low=0.1, skip=[climb, (launch, land1), (land1, leap), (leap, land2)])
g = P.land((-345, -30, -215), (325, 82, 165), lambda x, z: -29.5 + 0 * x)


def isle(x0, z0, a, b, deep, top=None, seed=9):
    """An island hanging in the air, broad above and ragged beneath."""
    def f(x, y, z):
        X, Z = x[:, 0] + x0, z[:, 0] + z0
        ang = np.arctan2(z[:, 0], x[:, 0])
        wob = 1 + 0.34 * (fbm(np.cos(ang) * 1.6 + x0, 0, np.sin(ang) * 1.6, 0.9, 3, seed) - 0.5)
        e = np.hypot(x[:, 0] / a, z[:, 0] / b) / wob
        t = (top or BASE)(X, Z)
        down = np.clip((t[:, None, :] - y) / deep, 0, 1.2)
        r = 1.0 - 0.10 * smooth(0, 0.12, down) - 0.86 * down ** 1.25 + 0.10 * (fbm(X, 0, Z, 0.05, 2, seed)[:, None, :] - 0.5)
        return smax((e[:, None, :] - r) * min(a, b) * 0.62, (y - t[:, None, :]) * 0.9, 1.6)
    P.add((x0, 0, z0), max(a, b) * 1.35 + 6, f, 2, 0.9, seed)


for k, (x, z, a, b, d) in enumerate(ISLES):
    isle(x * K, z * K, a * K, b * K, d, seed=9 + k)
SMALL = [(20, 74, 26, 22, 34, 30), (-10, -90, 30, 24, 38, 44), (-150, -80, 28, 24, 30, 26), (-120, 100, 34, 26, 36, 34), (270, -140, 34, 28, 40, 50), (160, -150, 26, 22, 34, 60), (-300, 60, 30, 26, 36, 46)]
for k, (x, z, a, b, d, y) in enumerate(SMALL):
    isle(x * K, z * K, a, b, d, (lambda y: lambda X, Z: y + 3 * (fbm(X, 0, Z, 0.05, 2, 5) - 0.5) + 0 * X)(y), 20 + k)
# The rocks over the grotto
q = P.spot(sum(grotto) / 2)[0]
P.crag((q[0], q[2]), (33, 27), 57, rough=1.6, seed=5, foot=34)
P.crag((q[0] - 9, q[2] - 7), (19, 15), 70, rough=1.8, seed=15, foot=34)
P.crag((q[0] + 13, q[2] + 10), (12, 10), 64, rough=1.6, seed=25, foot=34)
P.crag((-226 * K, -76 * K), (12, 26), 54, rough=0.9, seed=6, foot=34)
P.roads(slope=None, side=1.2, open_=0.5, skip=[climb])


def weigh(p, n, shade):
    x, y, z = p.T
    soil, grow, rock, dark = P.wild(p, n, shade, (-60, -59), (0.78, 0.55))
    rock = rock + dark
    pave = (np.hypot((x - 180 * K) / 78, (z - 26 * K) / 72) < 1) * (n[:, 1] > 0.7)
    pave = np.maximum(pave, P.lane(p, 1.4, 1.0) * (n[:, 1] > 0.7))
    return pave * 1.0, (soil + grow) * (1 - pave), rock * (1 - pave), 0 * rock


P.skin(weigh, 0.12)

# ---- the road ----------------------------------------------------------------------------------
P.lay((1, (hall[0], hall[1]), 2), (1, on('garden', 70, -30), 3), (1, (land1, leap), 2), (2, (grotto[0] + 10, S['falls'][1] - 50), 10), soft=2)
P.walls()
bal = ([(-0.4, 0.3, 0.34, MARBLE), (1.05, 1.28, 0.36, MARBLE)], (1, 1.1, 0.13, CREAM))
for sp in ((S['falls'][1] - 60, L.len + hall[0] - 2), (hall[1] + 2, launch)):
    P.fence(sp, 0, *bal)
P.fence((land2, S['falls'][1] - 60), 0, [(0.4, 0.55, 0.1, GOLD), (0.95, 1.12, 0.14, MARBLE)], (4, 1.2, 0.16, MARBLE))
for sp in (on('garden', 0, 0), aq, climb, (hall[1], climb[0])):
    P.sides(sp, 0.6, 0.3, GOLD, 0.9)
    P.sides(sp, 1.15, 0.12, BLUE, 0.7)
P.curb((BLUE, GOLD), skip=(aq, hall, (climb[0], land2), grotto))

# ---- the aqueduct and the ramparts ------------------------------------------------------------------
P.arches(aq, 17, 1.9, 7.0, 2.2, W, low=-6, trim=GOLD)
P.arches((climb[0], climb[1] - 1), 17, 1.9, 6.5, 2.4, W, low=36, trim=GOLD)


def tower(p, r, foot, top, roof=2.4, lit=True, flag=BLUE):
    """A round tower with a pointed roof."""
    n = 20
    a = np.linspace(0, 2 * math.pi, n + 1)
    ring = np.stack([np.cos(a), 0 * a, np.sin(a)], 1)
    for k in range(n):
        u = ring[k] * r, ring[k + 1] * r
        al = norm(u[1] - u[0])
        o = np.array([p[0], 0, p[2]])
        P.stone([o + u[1] + UP * foot, o + u[0] + UP * foot, o + u[0] + UP * top, o + u[1] + UP * top], al, W)
    o = np.array([p[0], top, p[2]])
    P.lathe(o, [(r, -0.8), (r * 1.18, 0.4), (r * 1.18, 1.6), (r * 1.3, 1.6), (r * 0.62, r * roof * 0.55), (r * 0.16, r * roof * 1.15), (0.03, r * roof * 1.5)], [CREAM, MARBLE, GOLD, BLUE, BLUE, DEEP], n, 0.5)
    P.lathe(o + UP * r * roof * 1.42, [(0.05, 0), (r * 0.09, r * 0.12), (0.05, r * 0.24)], GOLD, 10, 0.3)
    for y in np.arange(foot + 6, top - 3, 8.5):
        P.lathe((p[0], y - 3.4, p[2]), [(r * 1.0, 0), (r * 1.05, 0.2), (r * 1.05, 0.6), (r * 1.0, 0.8)], GOLD, n, 0.4)
        for k in range(4):
            d = ring[k * 5 + 2]
            if lit:
                P.m.box((p[0] + d[0] * r, y, p[2] + d[2] * r), (r * 0.13, 1.25, 0.14), 0xFFE2A0, np.array([-d[2], 0, d[0]]), d, 0.5, GLOW)
                P.m.box((p[0] + d[0] * r, y + 1.35, p[2] + d[2] * r), (r * 0.18, 0.2, 0.25), CREAM, np.array([-d[2], 0, d[0]]), d)
    t = o + UP * r * roof * 1.62
    P.beam(o + UP * r * roof * 1.4, t, 0.07, GOLD)
    f = [t, t + np.array([r * 0.6 + 1, -0.5, 0.4]), t - UP * 1.4]
    P.m.face(f, flag), P.m.face(f[::-1], flag)


GY = 40.0
for k, s_ in enumerate(np.arange(climb[0] + 20, climb[1] - 30, 46)):         # turrets the ramparts pass between
    q, t, r = P.edge(s_, -1, 5.4)
    tower(q, 4.6, GY - 6, q[1] + 11)
    if k % 2 == 0:
        q, t, r = P.edge(s_ + 20, 1, 4.4)
        tower(q, 3.4, GY - 6, q[1] + 8)
C = np.array([180 * K, GY, 28 * K])
# The keep they climb round
for (dx, dz, r_, h) in ((0, 0, 15, 74), (20, 14, 7.5, 52), (-20, 14, 7.5, 56), (20, -16, 7.5, 58), (-19, -17, 7.5, 50), (0, 26, 6, 40), (30, 0, 5.5, 38), (-31, -1, 5.5, 40)):
    tower(C + np.array([dx, 0, dz]), r_, GY - 6, GY + h, flag=R.choice((BLUE, GOLD, PINK)))
P.block(C + UP * 14, (25, 20, 20), w=W), P.block(C + UP * 34.5, (26, 0.9, 21), w=W)
for dx in np.arange(-24, 25, 4.0):
    for sg in (-1, 1):
        P.block(C + np.array([dx, 36.6, sg * 20]), (1.2, 1.4, 0.8), w=W)
for sg in (-1, 1):
    for dx in (-13, -4.4, 4.4, 13):
        for y in (12, 25):
            P.m.box(C + np.array([dx, y, sg * 20.1]), (1.7, 3.6, 0.12), 0xFFDF98, code=GLOW, rough=0.45), P.m.box(C + np.array([dx, y + 4.0, sg * 20.2]), (2.3, 0.4, 0.3), GOLD)
            P.m.box(C + np.array([dx, y, sg * 20.25]), (0.14, 3.6, 0.1), DEEP), P.m.box(C + np.array([dx, y, sg * 20.25]), (1.7, 0.14, 0.1), DEEP)

# ---- the great hall -------------------------------------------------------------------------------------
P.shell(hall, [(-1, 6.0, -0.4), (-1, 6.0, 13), (-0.55, 0, 18.5), (0, 0, 20.4), (0.55, 0, 18.5), (1, 6.0, 13), (1, 6.0, -0.4)], w=W, col=0)
P.shell(hall, [(-1, 8.0, -9), (-1, 8.0, 15), (0, 0, 27), (1, 8.0, 15), (1, 8.0, -9)], col=[MARBLE, BLUE, BLUE, MARBLE], out=True)
GLASS = [0x5AA8FF, 0xFFC850, 0xFF7A9A, 0x7AE0B0]
for k, s_ in enumerate(np.arange(hall[0] + 4, hall[1] - 1, 9.5)):
    q, t, r = P.spot(s_)
    for sd in (-1, 1):
        a = P.edge(s_, sd, 2.4)[0]
        a[1] = q[1]
        P.lathe(a, [(1.3, -1), (1.3, 0.7), (0.85, 1.1), (0.72, 8.6), (1.15, 9.6), (1.3, 10.2)], [GOLD, MARBLE, MARBLE, GOLD, MARBLE], 16, 0.5)
        P.beam(a + UP * 10, q + r * sd * 5.6 + UP * 18.0, 0.42, CREAM), P.beam(q + r * sd * 5.6 + UP * 18, q + UP * 20, 0.42, CREAM)
        o = P.edge(s_ + 4.75, sd, 5.86)[0]
        o[1] = q[1] + 7
        for j, (dy, h_) in enumerate(((-3.6, 1.6), (0, 1.8), (3.7, 1.7))):
            for u in (-1, 1):
                P.m.box(o + UP * dy + t * u * 1.05, (0.95, h_, 0.1), GLASS[(j + k + (u > 0)) % 4], t, r, 0.55, GLOW)
        P.m.box(o - r * sd * 0.12, (0.12, 5.6, 0.1), GOLD, t, r), P.m.box(o + UP * 5.9 - r * sd * 0.2, (2.6, 0.35, 0.3), GOLD, t, r)
        f = [a + UP * 8.4 - r * sd * 0.9 + t * u for u in (-0.9, 0.9)]
        b = [f[0], f[1], f[1] - UP * 4.4, f[0] - UP * 4.4]
        P.m.face(b, (BLUE, PINK)[k % 2]), P.m.face(b[::-1], (BLUE, PINK)[k % 2])
    if k % 2:
        P.lamp(q + UP * 11, 0xFFD8A0, 2_200_000, 30)
        P.lathe(q + UP * 13, [(0.1, 1.4), (2.0, 0.3), (2.1, 0), (0.1, -0.5)], GOLD, 16, 0.3)
        for a in np.linspace(0, 2 * math.pi, 10, endpoint=False):
            P.lathe(q + UP * 13.3 + 2.0 * np.array([math.cos(a), 0, math.sin(a)]), [(0.05, 0), (0.2, 0.3), (0.03, 0.8)], 0xFFE8B0, 6, 0.8, GLOW)
        P.tube([q + UP * 14.2, q + UP * 20], 0.07, GOLD, 5)
for k, s_ in enumerate(np.arange(hall[0] + 9, hall[1] - 6, 9.5)):               # buttresses and windows outside
    for sd in (-1, 1):
        o, t, r = P.edge(s_, sd, 8.6)
        o[1] = P.spot(s_)[0][1]
        P.block(o + r * sd * 0.6 + UP * 2.5, (0.9, 11.5, 1.9), t, r, w=W), P.block(o + UP * 15.4, (0.8, 1.6, 1.2), t, r, w=W)
        P.lathe(o + r * sd * 0.4 + UP * 17, [(1.0, 0), (0.7, 0.5), (0.03, 3.6)], [GOLD, BLUE], 8, 0.5)
        w_ = P.edge(s_ + 4.75, sd, 8.05)[0]
        w_[1] = o[1] + 7
        P.m.box(w_, (1.9, 4.6, 0.14), 0xFFD890, t, r, 0.4, GLOW), P.m.box(w_, (0.14, 4.6, 0.3), GOLD, t, r)
        P.m.box(w_ + UP * 4.9, (2.4, 0.3, 0.5), GOLD, t, r), P.m.box(w_ - UP * 4.8, (2.4, 0.3, 0.6), CREAM, t, r)
arch = lambda lat: 5.0 + 7.4 * np.sqrt(np.clip(1 - (lat / 12.0) ** 2, 0, 1))
for s_, sg in ((hall[0], -1), (hall[1], 1)):
    q, t, r = P.spot(s_)
    al = r * -sg
    al = np.cross(UP, t * sg)
    for lo, hi, w_ in ((-9, 17, 20), ):
        P.wall([q - al * w_ + UP * lo + t * sg * 0.6, q + al * w_ + UP * lo + t * sg * 0.6, q + al * w_ + UP * hi + t * sg * 0.6, q - al * w_ + UP * hi + t * sg * 0.6], al, W, (s_ - 8, s_ + 8), 1.4, arch, cell=0.9)
    P.stone([q - al * 20 + UP * 17 + t * sg * 0.6, q + al * 20 + UP * 17 + t * sg * 0.6, q + UP * 30 + t * sg * 0.6], al, W)
    ring = [q + t * sg * 0.9 + r * 12.2 * math.cos(a) + UP * (5 + 7.6 * math.sin(a)) for a in np.linspace(0, math.pi, 19)]
    P.tube([ring[0] - UP * 6] + ring + [ring[-1] - UP * 6], 0.7, GOLD, 8, 0.35)
    P.tube([q + al * 20.4 + UP * 16.8 + t * sg, q + UP * 30.2 + t * sg, q - al * 20.4 + UP * 16.8 + t * sg], 0.55, GOLD, 8, 0.35)
    P.lathe(q + UP * 20.6 + t * sg * 0.7, [(0.05, -3.2), (3.2, 0), (0.05, 3.2)], GOLD, 24, 0.4)   # a gold sunburst over the door
    for sd in (-1, 1):
        tower(q + r * sd * 18.5, 5.0, GY - 8, q[1] + 27)

# ---- the flying ship ----------------------------------------------------------------------------------------
sm, st, sr = P.spot((land1 + leap) / 2)
hl = (leap - land1) / 2 + 3
O = sm * 1.0
syaw = turned(st)
sidx = P.run((land1 - 16, leap + 8))
sf = np.array([np.dot(L.pos[i] - O, st) for i in sidx])
sx = np.array([np.dot(L.pos[i] - O, sr) for i in sidx])


def hull(x, y, z):
    f = -z
    u = np.clip((f + hl) / (2 * hl), 0, 1)
    b = 12.6 * np.minimum(smooth(-0.05, 0.12, u) ** 0.5, 1) * np.sqrt(np.clip(1 - np.clip((u - 0.80) / 0.215, 0, 1) ** 2.4 * 0.42, 0.01, 1))
    x = x - np.interp(f, sf, sx)
    keel = -13 + 10.6 * smooth(0.5, 1.0, u) + 8.6 * smooth(0.34, 0.0, u) ** 1.4
    w = b * np.sqrt(np.clip(1 - np.clip(-(y + 1) / (-keel), 0, 1) ** 2.6, 0.0006, 1))
    return np.maximum(np.maximum(np.maximum((np.abs(x) - w) * 0.75, y + 0.35), (keel - y) * 0.6), np.abs(z) - hl)


def planks(p, n):
    y = p[:, 1]
    out = np.tile(rgb(0xB87A48), (len(p), 1)) * (0.86 + 0.14 * (np.floor(y / 0.9) % 2))[:, None]
    out[(y > -2.6) & (y < -1.4)] = rgb(GOLD)
    out[(y > -4.6) & (y < -2.6)] = rgb(BLUE)
    return out


P.sculpt(O, (-26, -14, -hl - 3), (26, 1, hl + 3), hull, planks, syaw, 0.5, 0.7, adaptivity=0.015)
P.fence((land1, leap), 0, [(0.5, 0.64, 0.1, GOLD, 0, 0.35), (1.1, 1.3, 0.2, 0x9A6238)], (2, 1.2, 0.14, MARBLE))
B0, B1 = land1 + 26, leap - 10                                        # the great balloon over it
nb, ns = 26, 20
path = [P.spot(mix(B0, B1, k / nb), 0, 25)[0] for k in range(nb + 1)]
rad = [15.0 * math.sqrt(max(0.0, 1 - abs(2 * k / nb - 1) ** 2.6)) + 0.05 for k in range(nb + 1)]
for k in range(nb):
    t_ = P.spot(mix(B0, B1, (k + 0.5) / nb))[1]
    rr = norm(np.cross(t_, UP))
    for j in range(ns):
        a, b = 2 * math.pi * j / ns, 2 * math.pi * (j + 1) / ns
        e = lambda o, q_, v: o + (rr * math.cos(v) + UP * math.sin(v) * 0.92) * q_
        P.m.face([e(path[k], rad[k], b), e(path[k], rad[k], a), e(path[k + 1], rad[k + 1], a), e(path[k + 1], rad[k + 1], b)][::-1], GOLD if k in (6, 19) else (MARBLE, BLUE)[(j // 2) % 2], 0.6)
for s_ in np.arange(B0 + 6, B1 - 4, 11):
    for sd in (-1, 1):
        a = P.edge(s_, sd, 0.2, 1.2)[0]
        P.beam(a, P.spot(s_, 0, 25)[0] + P.spot(s_)[2] * sd * 12.4 - UP * 4, 0.09, 0x8A6A48)
for sd in (-1, 1):                                                      # engines and their airscrews
    for s_ in (land1 + 34, leap - 36):
        q, t, r = P.edge(s_, sd, 6.5, -2.2)
        P.tube([q - t * 3.4, q - t * 2.4, q + t * 2, q + t * 3.4], [0.5, 1.5, 1.4, 0.4], GOLD, 14, 0.35), P.beam(q, q - r * sd * 6, 0.35, 0x8A5A38)
        for a in range(4):
            d = r * math.cos(a * math.pi / 2 + 0.4) + UP * math.sin(a * math.pi / 2 + 0.4)
            P.beam(q - t * 3.5, q - t * 3.5 + d * 3.6, (0.42, 0.08), MARBLE, up=t)
q, t, r = P.spot(land1 + 8)
P.arcs((leap - 13, leap - 12), 9, 11, 0.6, [BLUE, GOLD], 0.6, 22, 0.4, power=0.7)
tail = P.spot(land1 + 2, 0, -5)[0]
for sd in (-1, 1):                                                       # fins at the stern
    f = [tail + r * sd * 10, tail + r * sd * 21 - t * 9 + UP * 3, tail + r * sd * 20 + t * 5 + UP * 1, tail + r * sd * 11 + t * 16]
    P.m.face(f, BLUE), P.m.face(f[::-1], BLUE)

# ---- water that falls off the edge of the world ---------------------------------------------------------------


def fall(p, out, w, drop):
    """A ribbon of water from p going over and down."""
    al = np.cross(UP, out)
    N_ = 16
    for j in range(5):
        u0, u1 = -w + 2 * w * j / 5, -w + 2 * w * (j + 1) / 5
        pts = lambda u, k: p + al * u * (1 + 0.2 * k / N_) + out * (1.2 + 5.5 * (1 - math.exp(-k * 0.35))) + UP * (0.25 - drop * (k / N_) ** 1.35)
        for k in range(N_):
            c_ = tint(0x9ADCF8, 0xFFFFFF, 0.25 + 0.6 * k / N_ if (j + k) % 3 else 0.9)
            f = [pts(u0, k), pts(u1, k), pts(u1, k + 1), pts(u0, k + 1)]
            P.m.face(f, c_, 0.2), P.m.face(f[::-1], c_, 0.2)


for x, z, dx, dz, w in ((-300, -110, -1, -0.1, 7), (-296, -40, -1, 0.2, 5), (-70, 58, 0, 1, 6), (-120, -52, 0, -1, 5), (180, 120, 0.1, 1, 7), (278, 20, 1, 0, 6), (-228, 22, 0, 1, 5)):
    o = norm(np.array([dx, 0, dz], float))
    p = np.array([x * K, 0, z * K])
    # walk in or out to the rim
    for _ in range(60):
        y = P.y(p[0], p[2])
        if y > 30:
            break
        p = p - o * 1.5
    for _ in range(80):
        if P.y(*(p + o * 1.5)[[0, 2]]) < 30:
            break
        p = p + o * 1.5
    p[1] = P.y(p[0], p[2])
    if p[1] > 30:
        fall(p, o, w, 62)
        P.m.box(p - o * 9 + UP * 0.05, (w, 0.18, 10.5), 0x8AD4F4, np.cross(UP, o), o, 0.08)

# ---- gardens ----------------------------------------------------------------------------------------------------
P.keep(3, 0.8)
c.taken.append((C[[0, 2]], np.array([1., 0]), np.array([0, 1.]), 38, 34))
P.row(['column'], on('garden', 70, 0), 0, 1.6, 10, 1.25, 'in', 5)
P.row(['column'], (S['falls'][1] - 60, L.len - 12), 0, 1.6, 13, 1.1, 'in', 5)
for sd in (-1, 1):                                                          # a lintel along the garden columns
    for a in np.arange(S['garden'][0] + 74, S['garden'][1] - 14, 24):
        q, t, r = P.edge(a + 6, sd, 8)
        if c.fits(q, t, (4, 4)):
            q[1] = P.y(q[0], q[2])
            P.lathe(q, [(4.4, -0.5), (4.4, 0.8), (3.9, 0.9), (3.9, 0.55), (0.1, 0.55)], [MARBLE, MARBLE, MARBLE, 0x7AD0F0], 24, 0.4)
            P.lathe(q, [(0.7, 0.4), (0.5, 2.2), (1.9, 2.8), (1.9, 3.1), (0.1, 3.0), (0.35, 3.1), (0.25, 4.6), (0.9, 5.0), (0.02, 5.1)], [MARBLE, MARBLE, GOLD, 0x7AD0F0], 18, 0.4)
for k in range(230):                                                         # topiary, blossom trees and beds
    x, z = R.uniform(-335, 315), R.uniform(-205, 155)
    y = P.y(x, z)
    if y < 25 or abs(P.y(x + 2, z) - y) + abs(P.y(x, z + 2) - y) > 2.6 or not c.fits((x, y, z), (1, 0, 0), (2, 2), 0.8):
        continue
    if k % 3 == 0:
        P.leafy(x, z, R.uniform(7, 11), R.choice((PINK, 0xF8C8D8, 0xFFE0A0)), 0x9A7250)
    elif k % 3 == 1:
        h = R.uniform(5, 10)
        P.lathe((x, y - 0.3, z), [(h * 0.16, 0), (h * 0.2, h * 0.2), (h * 0.13, h * 0.7), (0.03, h)], [0x4E8E44, 0x5AA04C, 0x6AB458], 9, 0.95)
    else:
        P.lathe((x, y - 0.4, z), [(1.9, 0), (2.0, 0.8), (1.2, 1.7), (0.05, 2.0)], R.choice((0x5AA04C, 0x6AB458, PINK)), 9, 0.95)
P.scatter(['rock0', 'rock1'], 50, (-340, -210, 320, 160), lambda x, y, z: y > 25, (0.8, 2.0), 1.2, 1.5)
for _ in range(90):                                                          # clouds, and islets far off
    a, q_ = R.uniform(0, 6.283), R.uniform(120, 520)
    x, z, y = math.cos(a) * q_, math.sin(a) * q_ - 30, R.uniform(4, 95)
    i, lat, away = L.nearest(np.array([x]), np.array([z]), P.all)
    if np.hypot(L.pos[i[0], 0] - x, L.pos[i[0], 2] - z) < 45:
        continue
    c.prop(R.choice(('cloud0', 'cloud1')), (x, y, z), R.uniform(0, 6), R.uniform(2.5, 7))
for _ in range(34):
    a, q_ = R.uniform(0, 6.283), R.uniform(380, 720)
    c.prop(R.choice(('isle0', 'isle1', 'isle2')), (math.cos(a) * q_, R.uniform(10, 90), math.sin(a) * q_ - 30), R.uniform(0, 6), R.uniform(1.6, 4.5))
for x, z, y, k in ((20, 74, 30, 1), (160, -150, 60, 1.0), (-10, -90, 44, 0.9), (270, -140, 50, 1.1), (-120, 100, 34, 1)):
    tower((x * K, 0, z * K), 5.0 * k, y - 3, y + 24 * k)
for k in range(12):
    q = P.spot(R.uniform(0, L.len))[0]
    c.prop('bird', q + UP * R.uniform(10, 22), 0, 1.4, move=3, args=(R.uniform(10, 26), R.uniform(0, 6), R.uniform(0.3, 0.6), 0))

# ---- what there is to do ---------------------------------------------------------------------------------------------
P.boxes(S['garden'][0] + 116, -5.6, -1.9, 1.9, 5.6)
P.boxes(S['aqueduct'][0] + 50, -4.8, 0, 4.8)
P.boxes(S['ramparts'][0] + 60, -4.8, 0, 4.8)
P.boxes(S['ramparts'][0] + 226, -4.8, 0, 4.8)
P.boxes((land1 + leap) / 2, -5, -1.7, 1.7, 5)
P.boxes(S['falls'][0] + 56, -5, 0, 5)
P.boxes(S['falls'][1] - 64, -5, -1.7, 1.7, 5)
P.pads((S['garden'][0] + 80, 0), (aq[0] + 16, 0), (hall[0] + 18, 0), (S['ramparts'][0] + 130, 4.6), (S['ramparts'][0] + 280, -4.6), (land1 + 36, 0), (grotto[0] + 20, 0), (S['falls'][1] - 24, 4.8))
P.kick(S['garden'][0] + 140, 4.8), P.kick(S['falls'][0] + 40, -4.8)
P.machine('spring', hall[0] + 60, 4.6, 1, 0, 2.5), P.machine('spring', hall[0] + 60, -4.6, 1, 0, 2.5)
for s_, a, v in ((S['garden'][0] + 150, 6, 1.0), (S['ramparts'][0] + 176, 5, 1.0), (S['aqueduct'][0] + 74, 5, 1.1)):
    c.mark('mover', s_, a, v)
P.save(sea=0)
