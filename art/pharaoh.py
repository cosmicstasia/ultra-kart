"""Pharaoh's Dunes: up an avenue of rams, in between the paws of the sphinx to the treasure under it,
over a gorge on a fallen obelisk, up the builders' ramp to the top of the great pyramid and off it,
across the river, down through the dunes and back over a bridge of boats.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from place import *

np.seterr(over='ignore')
Z = 1.06
P = Place('pharaoh', [
    #  x     z     y    half  left   right
    (-170,   0,   6.0, 9.8,  11.5, 11.5, 'avenue'),
    (-90,    0,   6.0, 9.8,  11.5, 11.5),
    (-10,    0,   6.0, 9.8,  11.5, 11.5),
    (52,     0,   6.4, 9.2,  10.4, 10.4, 'sphinx'),
    (108,    4,   7.6, 9.2,  10.4, 10.4, 'tomb'),
    (158,   26,   9.6, 9.2,  10.4, 10.4),
    (188,   70,  12.0, 9.2,  10.4, 10.4),
    (194,  120,  15.0, 8.8,  9.8,  9.8, 'gorge'),
    (194,  172,  16.0, 8.8,  9.8,  9.8),
    (186,  220,  15.4, 9.2,  10.4, 10.4, 'ramp'),
    (152,  250,  14.4, 9.2,  10.4, 10.4),
    (106,  256,  18.0, 9.0,  10.,  10.),
    (64,   256,  32.0, 9.0,  10.,  10.),
    (24,   256,  43.0, 9.0,  10.,  10., 'top'),
    (-26,  256,  42.0, 9.0,  10.,  10.),
    (-80,  254,  28.0, 9.4,  10.6, 10.6),
    (-126, 254,  16.0, 9.8,  11.6, 11.6, 'dunes'),
    (-180, 262,  13.5, 9.8,  11.6, 11.6),
    (-228, 238,  14.6, 9.8,  11.6, 11.6),
    (-236, 190,  12.0, 9.8,  11.6, 11.6),
    (-208, 150,   9.0, 9.8,  11.6, 11.6),
    (-218, 104,   5.4, 9.2,  10.4, 10.4, 'boats'),
    (-240,  66,   3.2, 9.0,  10.,  10.),
    (-240,  30,   5.0, 9.4,  10.8, 10.8),
    (-214,   4,   6.0, 9.8,  11.5, 11.5),
], ['desert', 'coast'], seed=26, zoom=Z)
L, S, c, R, on = P.L, P.S, P.c, P.R, P.on
SANDY, PALE, DARK, GOLD, LAPIS, RED, GREEN = 0xE4C48C, 0xF2DCAC, 0xB48C58, 0xF4BE3C, 0x1F62B4, 0xC8442E, 0x2E9A7A
W = (1, 0, 0)

door = S['sphinx'][0] + 34
tomb = (door - 2, S['gorge'][0] - 16)
P.indoor((door + 6, tomb[1]), 0.4, 12)
P.tunnel(tomb, 14.5, 0.4, 0.3, 14)
rm = (tomb[0] + tomb[1]) / 2 + 6
room = (rm - 25, rm + 25)
gorge = (S['gorge'][0] + 8, S['ramp'][0] - 10)
P.deck(gorge)
launch, land1 = S['top'][0] + 14, S['dunes'][0] - 14
P.flight(launch, land1, ((0.25, 3, 1.0), (0.5, -4, 1.4), (0.76, 2, 0.4)))
P.deck((S['top'][0] - 24, launch))
P.waves(on('dunes', 20, -30), 0.9, 34)
P.camber(on('dunes', 20, -20), 1.7, 2)
raft = (S['boats'][0] + 14, S['boats'][0] + 74)
P.deck(raft)
P.waves((raft[0] - 4, raft[1] + 4), 0.35, 15, 4)
RIVER = [(x * Z, z * Z) for x, z in ((-40, 520), (-46, 400), (-50, 300), (-54, 210), (-88, 130), (-150, 92), (-226, 72), (-330, 74), (-560, 40))]


def river(x, z):
    best = np.full(np.shape(x), 1e9)
    for (ax, az), (bx, bz) in zip(RIVER, RIVER[1:]):
        t = np.clip(((x - ax) * (bx - ax) + (z - az) * (bz - az)) / ((bx - ax) ** 2 + (bz - az) ** 2), 0, 1)
        best = np.minimum(best, np.hypot(x - ax - (bx - ax) * t, z - az - (bz - az) * t))
    return best + 9 * (fbm(x, 0, z, 0.03, 2, 3) - 0.5)


def dunes(x, z):
    u = (x * 0.62 + z * 0.78) * 0.021 + 1.9 * fbm(x, 0, z, 0.009, 3, 7)
    f = u % 1.0
    return np.where(f < 0.72, smooth(0, 0.72, f), smooth(1.0, 0.72, f))       # long backs and steep faces


def height0(x, z):
    d = river(x, z)
    big = smooth(24, 110, d)
    y = 4.0 + dunes(x, z) * (2 + 15 * big * smooth(-20, -160, x - 0.2 * z)) + big * 5 * fbm(x, 0, z, 0.012, 3, 9)
    y = y + 9 * smooth(110, 170, x) * smooth(60, 110, z)                       # the plateau the pyramids stand on
    y = mix(y, 5.4, smooth(60, 34, np.abs(z)) * smooth(-230, -180, x) * smooth(90, 40, x))
    return mix(-4.0, y, smooth(17, 31, d))


def clear(x, z):
    """The gorge under the obelisk."""
    y = ground0(x, z)
    q = P.spot(sum(gorge) / 2)[0]
    w = np.abs(z - q[2] - 0.22 * (x - q[0]) - 9 * (fbm(x, 0, 0 * z, 0.03, 2, 4) - 0.5))
    return mix(np.minimum(y, 1.6 + 2 * fbm(x, 0, z, 0.06, 2, 6)), y, np.maximum(smooth(10, 18, w), smooth(66, 100, np.abs(x - q[0]))))


ground0 = P.settle(height0, 34, 4, low=0.2, skip=[gorge, raft])
g = P.land((-330, -8, -120), (300, 66, 380), clear)
sq, st_, sr = P.spot(rm)
P.crag((sq[0] - 4, sq[2] - 6), (62, 58), lambda x, z: 27.5 + 4 * (fbm(x, 0, z, 0.04, 2, 8) - 0.5), rough=0.8, seed=3, flare=0.10)
for x, z, a, b, t, s_ in ((262, 10, 30, 56, 34, 1), (316, 320, 34, 60, 42, 2), (150, 402, 90, 24, 36, 3), (90, -96, 70, 22, 26, 4), (-300, 330, 40, 40, 40, 5), (-310, -80, 26, 40, 30, 6)):
    P.crag((x, z), (a, b), t, rough=1.0, seed=60 + s_, flare=0.14)
P.add((sq[0], sq[1], sq[2]), 44, lambda x, y, z: d_box(x, y - 7, z, (23, 11.5, 21), 1.5), 0.6, 0.0, 15, math.atan2(-st_[0], -st_[2]), cut=True)
P.roads(slope=lambda s: 7.0 if S['top'][0] - 34 < s < launch + 8 else 1.5 if S['ramp'][0] + 70 < s < launch + 8 else 0.7, side=1.6, open_=0.6, cliffs=0.4)


def weigh(p, n, shade):
    x, y, z = p.T
    soil, grow, rock, _ = P.wild(p, n, shade, (-50, -49), (0.80, 0.60))
    wet = smooth(34, 22, river(x, z)) * smooth(0.3, 1.2, y) * (n[:, 1] > 0.8)
    room_ = (np.hypot(x - sq[0], z - sq[2]) < 32) * (y < 22)
    pave = np.maximum(smooth(24, 18, np.abs(z)) * smooth(-190, -180, x) * smooth(60, 50, x) * (n[:, 1] > 0.8), room_)
    return (soil + grow) * (1 - pave) * (1 - wet), wet * (1 - pave), rock * (1 - pave), pave * 1.0


P.skin(weigh, 0.10)


def far(x, z):
    away = np.maximum(np.maximum(-330 - x, x - 300), np.maximum(-120 - z, z - 380))
    return height0(x, z) + smooth(0, 200, away) * 26 * dunes(x * 0.5, z * 0.5) * smooth(24, 90, river(x, z))


P.hills(far, (-900, -780, 860, 960), 12, weigh)

# ---- the road -----------------------------------------------------------------------------------------
P.lay((3, (land1, S['boats'][0] + 8), 14), (3, (raft[1] + 4, raft[1] + 40), 10), (1, room, 3), (1, (gorge[0] - 6, gorge[1] + 4), 1), (2, (S['ramp'][0] + 40, S['ramp'][0] + 90), 10), soft=2)
P.walls()
kerb_ = [(-0.4, 0.5, 0.6, SANDY), (0.5, 0.8, 0.8, PALE)]
P.fence((S['boats'][1] - 26, L.len + S['sphinx'][0] + 4), 0, kerb_, (6, 1.3, 0.6, DARK))
P.fence((tomb[1], gorge[0]), 0, kerb_, (6, 1.3, 0.6, DARK)), P.fence((gorge[1], S['ramp'][0] + 76), 0, kerb_, (6, 1.3, 0.6, DARK))
P.fence((S['ramp'][0] + 76, launch - 1), 0, [(-0.4, 0.62, 0.7, SANDY), (0.62, 0.86, 0.85, PALE)], (5, 1.5, 0.7, SANDY))
P.fence(gorge, 0, [(0.62, 0.8, 0.16, 0xC8A060), (1.1, 1.26, 0.16, 0xC8A060)], (4, 1.4, 0.18, 0x7A5432))
P.fence((land1, raft[0]), 0, [(0.62, 0.8, 0.13, 0xD8B070), (1.05, 1.2, 0.13, 0xD8B070)], (4, 1.4, 0.2, 0x8A6038))
P.fence(raft, 0, [(0.6, 0.78, 0.13, 0xD8B070), (1.05, 1.2, 0.13, 0xD8B070)], (3, 1.4, 0.18, 0x7A5432))
P.curb((LAPIS, GOLD), skip=((door - 40, tomb[1]), gorge, on('dunes', 0, 0), raft))
for sp in ((S['boats'][1] - 26, L.len + door - 40),):
    P.sides(sp, 0.8, 0.5, RED, 0.6), P.sides(sp, 1.5, 0.25, LAPIS, 0.6)


def taper(p, x, f, h0, h1, y0, y1, w=W, top=True):
    """A block that leans inward. h0, h1: half sizes along x and f at the foot and the head."""
    a = [p + x * h0[0] * u + f * h0[1] * v + UP * y0 for u, v in ((1, 1), (-1, 1), (-1, -1), (1, -1))]
    b = [p + x * h1[0] * u + f * h1[1] * v + UP * y1 for u, v in ((1, 1), (-1, 1), (-1, -1), (1, -1))]
    mid = p + UP * (y0 + y1) / 2
    for k in range(4):
        q = [a[k], a[(k + 1) % 4], b[(k + 1) % 4], b[k]]
        n = np.cross(q[1] - q[0], q[2] - q[0])
        q = q if n @ (sum(q) / 4 - mid) > 0 else q[::-1]
        P.stone(q, x if k % 2 == 0 else f, w)
    if top:
        n = np.cross(b[1] - b[0], b[2] - b[0])
        P.stone(b if n[1] > 0 else b[::-1], x, w)


def glyphs(o, x, up, w, h, n, cols=(LAPIS, RED, GREEN, 0x3A2A20), out=None):
    """Signs cut and painted in a panel. o: its middle."""
    out = norm(np.cross(x, up)) if out is None else out
    rows = max(1, int(h / 1.5))
    for i in range(rows):
        for j in range(n):
            p = o + x * ((j + 0.5) / n - 0.5) * 2 * w + up * ((i + 0.5) / rows - 0.5) * 2 * h + out * 0.05
            k, col, s_ = R.randrange(6), R.choice(cols), min(w / n, h / rows) * 0.62
            if k == 0:
                P.m.box(p, (s_, s_ * 0.16, 0.05), col, x, out), P.m.box(p + up * s_ * 0.5, (s_ * 0.7, s_ * 0.13, 0.05), col, x, out)
            elif k == 1:
                P.tube([p - out * 0.06, p + out * 0.07], s_ * 0.62, col, 10)
            elif k == 2:
                for u in (-0.6, 0, 0.6):
                    P.m.box(p + x * u * s_, (s_ * 0.14, s_ * 0.8, 0.05), col, x, out)
            elif k == 3:
                P.m.box(p, (s_ * 0.2, s_ * 0.9, 0.05), col, x, out), P.m.box(p + up * s_ * 0.2, (s_ * 0.6, s_ * 0.15, 0.05), col, x, out)
            elif k == 4:
                t_ = [p - x * s_ * 0.8 - up * s_ * 0.6, p + x * s_ * 0.8 - up * s_ * 0.6, p + up * s_ * 0.8]
                P.m.face([v + out * 0.05 for v in t_], col), P.m.face([v + out * 0.05 for v in t_[::-1]], col)
            else:
                P.m.box(p, (s_ * 0.8, s_ * 0.35, 0.05), col, x, out), P.m.box(p + x * s_ * 0.5 + up * s_ * 0.45, (s_ * 0.2, s_ * 0.3, 0.05), col, x, out)


# ---- the avenue and its gate ------------------------------------------------------------------------------
P.keep(3, 0.8)
gate = S['avenue'][0] + 118
for s_, H, wd in ((gate, 30, 17), (gate + 74, 22, 13)):
    q, t, r = P.spot(s_)
    for sd in (-1, 1):
        p = q + r * sd * (12.6 + wd)
        c.fits(p, r, (wd + 1, 8))
        taper(p, r, t, (wd, 6.5), (wd * 0.80, 4.2), -2, H)
        P.m.box(p + UP * H, (wd * 0.80 + 0.9, 0.9, 5.2), PALE, r, t), P.m.box(p + UP * (H - 1.4), (wd * 0.82 + 0.3, 0.4, 4.7), GOLD, r, t)
        P.m.box(p + UP * (H + 1.2), (wd * 0.80 + 1.6, 0.35, 5.8), LAPIS, r, t)
        for sg in (-1,):
            lean = norm(UP * H + t * 2.3)
            glyphs(p - t * (6.5 - 1.15) + UP * H * 0.5, r, lean, wd * 0.62, H * 0.30, 6, out=-t)
        for u in (-0.45, 0.45):                                                # flagpoles
            a = p + r * u * wd * 1.5 - t * 7.4
            P.tube([a - UP, a + UP * (H + 9)], [0.42, 0.26], 0x8A4A30, 8), P.lathe(a + UP * (H + 9), [(0.4, 0), (0.55, 0.5), (0.02, 1.5)], GOLD, 8, 0.3)
            for k in range(3):
                f = [a + UP * (H + 8.4 - k * 1.5), a + UP * (H + 7.0 - k * 1.5), a + UP * (H + 6.4 - k * 1.5) - r * sd * 6 - t * 1.0, a + UP * (H + 7.6 - k * 1.5) - r * sd * 6.4 - t * 0.6]
                P.m.face(f, (RED, PALE, LAPIS)[k]), P.m.face(f[::-1], (RED, PALE, LAPIS)[k])
    y = H * 0.60
    P.block(q + UP * y, (13.6, 1.9, 4.6), r, t, w=W), P.m.box(q + UP * (y + 2.3), (14.2, 0.5, 5.2), PALE, r, t), P.m.box(q + UP * (y - 1.4), (13.6, 0.3, 4.7), GOLD, r, t)
    o = q + UP * (y + 0.3) - t * 4.75                                             # a winged sun
    P.tube([o + t * 0.2, o - t * 0.35], 1.5, GOLD, 20, 0.3)
    for sd in (-1, 1):
        for k in range(6):
            P.beam(o + r * sd * 1.5 + UP * (0.9 - k * 0.32), o + r * sd * (9.5 - k * 1.1) + UP * (1.3 - k * 0.42), (0.17, 0.12), (LAPIS, GREEN, GOLD)[k % 3], up=t)


def ram(p, f):
    """A crouching ram on a plinth."""
    x = np.cross(UP, f)
    P.block(p + UP * 0.4, (2.3, 1.5, 4.4), x, f, w=W), P.m.box(p + UP * 1.75, (2.5, 0.18, 4.6), LAPIS, x, f)

    def shape(x, y, z):
        ax = np.abs(x)
        d = smin(d_egg(x, y - 1.7, z - 1.0, (1.5, 1.6, 3.1)), d_egg(ax - 1.0, y - 1.2, z - 2.8, (0.9, 1.3, 1.4)), 0.5)
        d = smin(d, d_rod(ax, y, z, (1.1, 0.5, -3.4), (1.1, 0.7, 0), 0.5, 0.6), 0.3)
        d = smin(d, d_rod(x, y, z, (0, 2.4, -1.2), (0, 3.7, -2.0), 1.1, 0.95), 0.5)
        d = smin(d, d_rod(x, y, z, (0, 3.9, -2.0), (0, 3.2, -3.7), 0.95, 0.5), 0.3)
        Y, Zz = y - 3.7, z + 1.9
        return np.minimum(d, np.hypot(np.hypot(Y, Zz) - 0.95, ax - 1.15) - 0.36)

    P.sculpt(p + UP * 1.9, (-3, -0.2, -5), (3, 5.6, 5), shape, lambda p_, n: np.where((np.abs(p_[:, 0]) > 0.82)[:, None] & (p_[:, 1] > 2.3)[:, None], np.array([rgb(GOLD)]), np.array([rgb(PALE)])) * (0.75 + 0.25 * np.clip(n[:, 1:2] + 0.6, 0, 1)), turned(f), 0.3, 0.8, adaptivity=0.05)


for s_ in np.arange(S['avenue'][0] + 14, S['sphinx'][0] - 20, 14.5):
    if min(abs(s_ - gate), abs(s_ - gate - 74)) < 12:
        continue
    for sd in (-1, 1):
        q, t, r = P.edge(s_, sd, 4.2)
        if c.fits(q, t, (3, 5)):
            q[1] = P.y(q[0], q[2])
            ram(q, norm(-r * sd))
for sd in (-1, 1):                                                                # and columns behind them
    for s_ in np.arange(S['avenue'][0] + 6, S['sphinx'][0] - 30, 11.5):
        q, t, r = P.edge(s_, sd, 13)
        if c.fits(q, t, (2, 2)):
            q[1] = P.y(q[0], q[2])
            if R.random() < 0.72:
                P.lathe(q, [(1.7, -1), (1.7, 0.5), (1.1, 0.7), (1.3, 2.4), (1.15, 7.4), (1.2, 8.2), (1.9, 9.6), (2.1, 10.2), (1.5, 10.3), (1.5, 11.2)], [PALE, SANDY, GREEN, SANDY, SANDY, RED, LAPIS, GOLD, SANDY], 14, 0.8)
            else:
                P.lathe(q, [(1.7, -1), (1.7, 0.5), (1.1, 0.7), (1.3, 2.4), (1.2, R.uniform(3, 6)), (0.6, 6.4)], [PALE, SANDY, GREEN, SANDY, DARK], 14, 0.8)

# ---- the sphinx -----------------------------------------------------------------------------------------------
q, t, r = P.spot(door)
yaw = turned(-t)
ti = P.run((door - 30, door + 90))
tf = np.array([np.dot(L.pos[i] - q, t) for i in ti])
tx = np.array([np.dot(L.pos[i] - q, np.array([math.cos(yaw), 0, -math.sin(yaw)])) for i in ti])


def sphinx(x, y, z):
    ax = np.abs(x)
    d = smin(d_egg(x, y - 13, z - 8, (18.5, 17, 13)), d_egg(x, y - 15, z - 34, (17, 14, 32)), 6)
    d = smin(d, d_egg(ax - 14, y - 10, z - 54, (8, 12, 14)), 4)
    paw = d_rod(ax, y, z, (17, 3.8, -28), (17.5, 5, 8), 4.6, 6.2)
    d = smin(d, paw, 3)
    for k in (-1, 0, 1):
        d = smin(d, d_egg(ax - 17 - k * 2.9, y - 3.0, z + 32, (1.75, 2.5, 3.4)), 0.5)
    d = smin(d, d_rod(x, y, z, (0, 22, 4), (0, 31, 2), 8, 6.6), 4)
    f = smin(d_egg(x, y - 35.5, z - 0.5, (6.6, 8.2, 6.8)), d_egg(x, y - 30.6, z + 2.4, (4.2, 3.4, 4.2)), 2)         # face
    f = smin(f, d_rod(x, y, z, (0, 37.4, -6.2), (0, 34.4, -7.5), 0.8, 1.35), 0.8)
    f = smin(f, d_egg(ax - 1.3, y - 31.7, z + 6.0, (1.9, 0.62, 1.1)), 0.4)
    f = smin(f, d_box(ax - 2.8, y - 39.0, z + 5.2, (1.9, 0.35, 0.8), 0.3), 0.5)
    f = smax(f, -d_egg(ax - 2.7, y - 37.2, z + 6.9, (1.55, 0.75, 1.0)), 0.25)
    f = np.minimum(f, d_egg(ax - 2.7, y - 37.2, z + 5.5, (1.45, 0.75, 0.75)))
    f = np.minimum(f, d_egg(ax - 6.9, y - 36, z - 0.6, (0.9, 2.1, 1.3)))
    d = np.minimum(d, f)
    n = d_egg(x, y - 38, z - 3.6, (9.6, 8.6, 8.2))                                                           # headcloth
    n = np.minimum(n, np.maximum(d_box(ax - 8.8 - 0.22 * (42 - y), y - 31, z - 2.6, (2.6, 11, 4.4), 1.4), ax - 15.5))
    n = smax(n, -d_box(x, y - 33, z + 7, (6.4, 9.4, 6), 1.5), 0.6)
    n = np.minimum(n, d_rod(ax, y, z, (9.4, 24, -3.6), (8.2, 14, -5.2), 2.6, 1.9))
    d = np.minimum(d, n)
    d = np.minimum(d, d_rod(x, y, z, (0, 28.6, -5.6), (0, 21.0, -7.4), 1.0, 1.7))                               # beard
    d = np.minimum(d, smin(d_rod(x, y, z, (0, 41.2, -3.4), (0, 45.0, -6.2), 1.0, 0.8), d_egg(x, y - 45.8, z + 6.9, (1.3, 1.1, 1.5)), 0.4))   # cobra
    X_ = x - np.interp(z, tf, tx)
    hole = np.maximum(np.hypot(X_, np.maximum(y - 4.0, 0) * 1.25) - 11.6 - 13 * smooth(8, 20, z), -y - 4)
    d = smax(d, -hole, 0.8)
    return np.maximum(d, -y - 4) - 0.35 * (fbm(x, y, z, 0.28, 2, 6) - 0.5)


def coat(p, n):
    x, y, z = p.T
    ax = np.abs(x)
    out = np.tile(rgb(0xE8C184), (len(p), 1)) * (0.93 + 0.12 * (fbm(x, y * 3, z, 0.12, 3, 5) - 0.5))[:, None]
    face = (ax < 6.8) & (y < 42.5) & (y > 27.5) & (z < 1.0)
    cloth = ((y > 22.6) & (ax > 6.2) & (z < 11) & (z > -8) & ~face) | (y > 41.5) | ((ax > 5.8) & (ax < 12.5) & (y > 11.5) & (z < -1.6) & (z > -9))
    cloth &= ~((ax < 1.6) & (z < -4) & (y > 40))
    st = (np.where(y > 41, np.hypot(ax, z * 0.6), y) / 1.15).astype(int) % 2 == 0
    out[cloth & st], out[cloth & ~st] = rgb(LAPIS), rgb(GOLD)
    out[(np.abs(y - 42.0) < 0.75) & (z < 0) & (ax < 9)] = rgb(GOLD)
    out[(ax < 2.0) & (z < -4.6) & (y > 43)] = rgb(GOLD)
    out[(ax < 2.0) & (z < -4.4) & (y < 29.0) & (y > 18.6)] = rgb(LAPIS)
    e = np.hypot((ax - 2.7) / 1.5, (y - 37.2) / 0.8)
    out[face & (z < -4.4) & (e < 1.25)] = rgb(0x2A1E1A)
    out[face & (z < -4.4) & (e < 0.85)] = rgb(0xFFF6E0)
    out[face & (z < -4.4) & (np.hypot(ax - 2.6, y - 37.2) < 0.55)] = rgb(0x1A1614)
    out[face & (z < -5) & (np.abs(y - 31.7) < 0.7) & (ax < 2.6)] = rgb(0xC87858)
    collar = (np.abs(np.hypot(x, (y - 25) * 0.9) - 13.0) < 2.4) & (y < 22) & (z < 6) & (n[:, 2] < -0.3)
    out[collar] = np.where(((np.hypot(x, (y - 25) * 0.9)[collar] / 1.2).astype(int) % 3)[:, None] == 0, np.array([rgb(GOLD)]), np.where(((np.hypot(x, (y - 25) * 0.9)[collar] / 1.2).astype(int) % 3)[:, None] == 1, np.array([rgb(LAPIS)]), np.array([rgb(RED)])))
    return out * (0.70 + 0.30 * smooth(-0.7, 0.3, n[:, 1]))[:, None]


P.sculpt(q, (-30, -4, -38), (30, 50, 72), sphinx, coat, yaw, 0.5, 0.85, adaptivity=0.02)
c.taken.append((q[[0, 2]] + t[[0, 2]] * 16, np.array([t[0], t[2]]), np.array([-t[2], t[0]]), 54, 24))
ring = [q - t * 4.9 + r * 11.9 * math.cos(a) + UP * (4 + 9.6 * math.sin(a)) for a in np.linspace(0, math.pi, 17)]
P.tube([ring[0] - UP * 5] + ring + [ring[-1] - UP * 5], 0.6, GOLD, 8, 0.35)

# ---- the tomb ----------------------------------------------------------------------------------------------------
hall = [(-1, 1.0, -0.4), (-1, 0.8, 6.0), (-0.86, 0, 6.2), (-0.84, 0, 8.6), (-0.68, 0, 8.8), (-0.66, 0, 11.0), (-0.45, 0, 11.2), (0.45, 0, 11.2), (0.66, 0, 11.0), (0.68, 0, 8.8), (0.84, 0, 8.6), (0.86, 0, 6.2), (1, 0.8, 6.0), (1, 1.0, -0.4)]
for a, b in ((door - 1, room[0] + 3), (room[1] - 3, tomb[1] + 1)):
    P.shell((a, b), hall, w=W)
    for s_ in np.arange(a + 5, b - 2, 9):
        for sd in (-1, 1):
            o, t, r = P.edge(s_, sd, 0.72)
            P.lathe(o + UP * 4.2 - r * sd * 0.35, [(0.05, -1.3), (0.3, -0.6), (0.55, 0.3), (0.1, 0.3)], GOLD, 8, 0.4)
            P.lathe(o + UP * 4.5 - r * sd * 0.35, [(0.42, 0), (0.36, 0.6), (0.02, 1.7)], 0xFFB040, 7, 1.8, GLOW)
            glyphs(o + t * 4.5 + UP * 3.4 - r * sd * 0.02, t * -sd, UP, 3.0, 1.9, 5, out=-r * sd)
        P.lamp(P.spot(s_)[0] + UP * 7, 0xFFB45A, 1_500_000, 24)
for sd in (-1, 1):                                                                 # friezes
    for y, w_, col in ((5.65, 0.22, LAPIS), (1.1, 0.16, RED)):
        for a, b in ((door + 1, room[0] + 2), (room[1] - 2, tomb[1] - 1)):
            P.tube([P.edge(s_, sd, 0.82, y)[0] for s_ in np.arange(a, b, 3)], w_, col, 6)
q, t, r = P.spot(rm)
x, z = r, -t
fl = q - UP * 0.5
for u in (-1, 1):                                                                  # great painted columns
    for v in (-16, -5.4, 5.4, 16):
        o = q + r * u * 13.6 - t * v - UP * 0.8
        P.lathe(o, [(2.1, 0), (2.1, 1), (1.45, 1.3), (1.7, 3.4), (1.5, 11.5), (1.55, 12.5), (2.7, 14.6), (2.9, 15.4), (2.0, 15.5), (2.0, 19)], [PALE, SANDY, GREEN, SANDY, RED, LAPIS, GOLD, SANDY, SANDY], 18, 0.7)
        for y in (4.6, 6.8, 9.0):
            P.lathe(o + UP * y, [(1.7, 0), (1.72, 0.1), (1.72, 0.8), (1.68, 0.9)], (LAPIS, RED, GREEN)[int(y) % 3], 18, 0.6)
    P.block(q + r * u * 13.6 + UP * 17.2, (19.5, 1.2, 1.8), t, r, w=W), P.m.box(q + r * u * 13.6 + UP * 16.6, (19.5, 0.3, 1.95), GOLD, t, r)
GEM = (0xFF3A5A, 0x2FE6A0, 0x3A9CFF, 0xB060FF)


def hoard(p, big):
    """A heap of coins, with things thrown on it."""
    P.sculpt(p, (-big * 1.2, -0.6, -big * 1.2), (big * 1.2, big * 0.9, big * 1.2), lambda x, y, z: d_egg(x, y, z, (big, big * 0.62, big)) - 0.35 * (noise(x * 3.1, y * 3.1, z * 3.1, 4) - 0.4), lambda p_, n: np.array([rgb(GOLD)]) * (0.75 + 0.5 * noise(p_[:, 0] * 4, p_[:, 1] * 4, p_[:, 2] * 4, 7))[:, None], 0, 0.28, 0.25, adaptivity=0.0)
    for k in range(5):
        a, d = R.uniform(0, 6.28), R.uniform(0.2, 0.85)
        o = p + np.array([math.cos(a) * d * big, big * 0.62 * math.sqrt(1 - d * d) + 0.1, math.sin(a) * d * big])
        P.lathe(o, [(0.02, -0.35), (0.5, 0.1), (0.34, 0.4), (0.02, 0.4)], GEM[k % 4], 6, 0.7, GLOW)


for u in (-1, 1):
    for v in (-14, -4, 6, 15):
        hoard(fl + r * u * R.uniform(17.8, 19) - t * v, R.uniform(2.6, 3.8))
    for v in (-9.5, 1, 11):                                                          # painted coffins
        o = fl + r * u * 21.4 - t * v
        P.sculpt(o, (-2, -0.4, -1.4), (2, 7.2, 1.6), lambda x, y, z: smin(d_egg(x, y - 3, z, (1.5, 3.4, 0.95)), d_egg(x, y - 5.9, z + 0.1, (0.95, 1.1, 0.85)), 0.5), lambda p_, n: np.where((p_[:, 1] > 5.2)[:, None] & (np.abs(p_[:, 0]) < 0.55)[:, None], np.array([rgb(0xF0C080)]), np.where((((p_[:, 1] * 1.9).astype(int)) % 2 == 0)[:, None], np.array([rgb(GOLD)]), np.array([rgb((LAPIS, GREEN, RED)[int(v) % 3])]))), turned(-r * u), 0.2, 0.4, adaptivity=0.03)
P.m.box(q + UP * 18.35, (4.6, 0.2, 4.6), 0xFFF0C0, r, t, 2.2, GLOW)                   # noon, through a shaft
P.lamp(q + UP * 14, 0xFFE0A0, 6_000_000, 46)
for u in (-1, 1):
    P.lamp(q + r * u * 18 + UP * 6, 0xFFC860, 1_800_000, 22)
q, t, r = P.spot(tomb[1])                                                              # the way out: a carved door
for sd in (-1, 1):
    taper(q + r * sd * 14.6 + t * 1.0, r, t, (3.6, 2.6), (3.0, 1.8), -2, 15)
    c.prop('cat', q + r * sd * 16.5 + t * 8 - UP * 0.4, turned(t), 0.62)
P.block(q + t * 1.0 + UP * 15.4, (18.6, 2.2, 2.6), r, t, w=W), P.m.box(q + t * 1.0 + UP * 17.8, (19.4, 0.5, 3.2), LAPIS, r, t)
glyphs(q + t * 3.65 + UP * 15.4, -r, UP, 15, 1.3, 18, out=t)

# ---- the obelisk that fell -----------------------------------------------------------------------------------------------
idx = P.run((gorge[0] - 6, gorge[1] + 4))
G = (0, 1, 0)
wide = L.wl[idx].max() + 1.2
for a, b in zip(idx[:-1:2], np.append(idx[2::2], idx[-1])):
    p0, p1, r0, r1 = L.pos[a] - UP * 0.12, L.pos[b] - UP * 0.12, L.right[a], L.right[b]
    f = lambda sd, dn, k: (p0 if k == 0 else p1) + (r0 if k == 0 else r1) * sd * wide - UP * dn
    P.stone([f(-1, 0, 0), f(-1, 0, 1), f(-1, 6.6, 1), f(-1, 6.6, 0)][::-1], L.tan[a], G), P.stone([f(1, 0, 0), f(1, 0, 1), f(1, 6.6, 1), f(1, 6.6, 0)], L.tan[a], G)
    for q_ in ([f(-1, 6.6, 0), f(-1, 6.6, 1), f(1, 6.6, 1), f(1, 6.6, 0)],):
        P.stone(q_, L.tan[a], G), P.stone(q_[::-1], L.tan[a], G)
for s_ in np.arange(gorge[0] + 2, gorge[1] - 2, 9):
    q, t, r = P.spot(s_ + 4)
    for sd in (-1, 1):
        glyphs(q + r * sd * (wide + 0.02) - UP * 3.4, t * sd, UP, 4.0, 2.6, 5, out=r * sd)
P.sides((gorge[0] - 4, gorge[1] + 2), 0.5, 0.6, GOLD, 0.95)
for s_ in np.arange(gorge[0], gorge[1] - 2, 9):
    P.ribbon(s_, -8.6, 8.6, GOLD, 0.8) if hasattr(P, 'ribbon_') else P.disc(s_ + 4, 0, 2.2, (LAPIS, RED, GREEN)[int(s_) % 3], 0.75), P.disc(s_ + 4, 0, 1.3, GOLD, 0.95)
q, t, r = P.spot(gorge[0] - 9)                                                            # its broken stump
for sd in (-1, 1):
    o = q + r * sd * 17
    c.fits(o, r, (6, 6))
    taper(o, r, t, (6, 6), (6, 6), -2, 2.4), taper(o, r, t, (4.4, 4.4), (4.2, 4.2), 2, 5 + 2 * sd, G)
q, t, r = P.spot(gorge[1] + 6)                                                            # and the one still standing
for d, k in ((-1, 1.0),):
    o = q - r * 22 + t * 26
    o[1] = P.y(o[0], o[2])
    c.fits(o, r, (8, 8))
    taper(o, r, t, (7.4, 7.4), (7.4, 7.4), -3, 2.6), taper(o, r, t, (5.0, 5.0), (3.3, 3.3), 2.6, 46, G)
    for f_, x_ in ((t, r), (-t, -r), (r, -t), (-r, t)):
        glyphs(o + f_ * 4.2 + UP * 23, x_, norm(UP * 43.4 - f_ * 1.7), 2.4, 18, 2, (GOLD, PALE), out=f_)
        a_ = [o + f_ * 3.3 + x_ * 3.3 + UP * 46, o + f_ * 3.3 - x_ * 3.3 + UP * 46, o + UP * 53]
        P.m.face(a_, GOLD, 0.2), P.m.face(a_[::-1], GOLD, 0.2)

# ---- the great pyramid ---------------------------------------------------------------------------------------------------------
top, t, r = P.spot(S['top'][0] - 8)
pc = np.array([top[0], 0, top[2]])
N, STEP, BACK = 12, 3.1, 3.0
base = top[1] - 0.6 - N * STEP
P.tiers(pc, turned(t), base, 14.5 + N * BACK, STEP, BACK, N, W, (S['ramp'][0] + 60, launch + 12), 1.0, 30, None)
c.taken.append((pc[[0, 2]], np.array([1., 0]), np.array([0, 1.]), 52, 52))
for u in (-1, 1):                                                                             # the capstone, held up on four columns
    for v in (-1, 1):
        o = np.array([pc[0], top[1] - 0.6, pc[2]]) + r * u * 12.4 + t * v * 9
        P.lathe(o, [(1.7, 0), (1.7, 0.9), (1.15, 1.2), (1.0, 9.6), (1.7, 11), (1.9, 11.6), (1.3, 11.7), (1.3, 12.6)], [PALE, LAPIS, SANDY, RED, GOLD, LAPIS, SANDY], 16, 0.6)
o = np.array([pc[0], top[1] + 12, pc[2]])
P.block(o + UP * 0.8, (15, 0.9, 11.6), r, t, w=W), P.m.box(o + UP * 0.8, (15.2, 0.3, 11.8), LAPIS, r, t)
b_ = [o + UP * 1.7 + r * u * 14 + t * v * 10.6 for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
for k in range(4):
    f_ = [b_[k], b_[(k + 1) % 4], o + UP * 15]
    n = np.cross(f_[1] - f_[0], f_[2] - f_[0])
    f_ = f_ if n @ (sum(f_) / 3 - o) > 0 else f_[::-1]
    P.m.face(f_, GOLD, 0.22)
P.lathe(o + UP * 14.4, [(0.02, 0), (1.0, 1.0), (0.02, 2.4)], 0xFFF0B0, 8, 2.0, GLOW)
P.lamp(o - UP * 2, 0xFFD070, 1_500_000, 26)
for x_, z_, k in ((86, 330, 0.62), (196, 306, 0.8), (-6, 336, 0.42)):                             # its queens
    y = P.y(x_ * Z, z_ * Z)
    if c.fits((x_ * Z, y, z_ * Z), (1, 0, 0), (36 * k, 36 * k)):
        n_ = int(13 * k)
        P.tiers(np.array([x_ * Z, 0, z_ * Z]), 0.0, y - 2, n_ * 2.9 + 1.4, 3.1, 2.9, n_, W, None, 1, 14, None)
        b_ = [np.array([x_ * Z + u * 1.8, y - 2 + n_ * 3.1, z_ * Z + v * 1.8]) for u, v in ((-1, -1), (-1, 1), (1, 1), (1, -1))]
        for a, b in zip(b_, b_[1:] + b_[:1]):
            P.m.face([a, b, np.array([x_ * Z, y + n_ * 3.1 + 1.6, z_ * Z])], GOLD, 0.25)
for s_ in np.arange(S['ramp'][0] + 84, S['top'][0] - 40, 15):                                       # sledges and stones on the builders' ramp
    for sd in (-1, 1):
        o, t, r = P.edge(s_, sd, 1.4, 0.0)
        P.lathe(o + UP * 0.8, [(0.25, 0), (0.25, 3), (0.6, 3.4), (0.7, 3.9), (0.1, 3.7)], GOLD, 8, 0.4)
        P.lathe(o + UP * 4.5, [(0.5, 0), (0.42, 0.7), (0.02, 2.0)], 0xFFB040, 7, 1.7, GLOW)

# ---- the river --------------------------------------------------------------------------------------------------------------------


def boat(p, yaw, k=1.0, sail=0xF6EAD0, mast=True):
    f, x = np.array([-math.sin(yaw), 0, -math.cos(yaw)]), np.array([math.cos(yaw), 0, -math.sin(yaw)])
    n = 12
    rows = []
    for j in range(n + 1):
        u = 2 * j / n - 1
        w_, up = 2.2 * k * max(0.03, 1 - abs(u) ** 2.4), 2.6 * k * abs(u) ** 3
        rows.append([p + f * u * 7.5 * k + x * a * w_ + UP * (b * k + up) for a, b in ((-1, 0.95), (-0.72, 0.1), (0, -0.4), (0.72, 0.1), (1, 0.95))])
    for a, b in zip(rows, rows[1:]):
        for j in range(4):
            col = (0xD8A860, 0x8A5A34, 0x8A5A34, 0xD8A860)[j]
            P.m.face([a[j], b[j], b[j + 1], a[j + 1]], col, 0.7), P.m.face([a[j + 1], b[j + 1], b[j], a[j]], tint(col, 0x3A2010, 0.3), 0.8)
        P.m.face([a[0] - UP * 0.4 * k, b[0] - UP * 0.4 * k, b[4] - UP * 0.4 * k, a[4] - UP * 0.4 * k][::-1], 0xB88850, 0.8), P.m.face([a[0] - UP * 0.4 * k, b[0] - UP * 0.4 * k, b[4] - UP * 0.4 * k, a[4] - UP * 0.4 * k], 0xB88850, 0.8)
    if mast:
        m = p + f * 1.5 * k
        P.tube([m, m + UP * 9 * k], [0.2 * k, 0.13 * k], 0x7A4E2C, 7)
        a, b, d = m + UP * 2.0 * k + f * 5.4 * k, m + UP * 15 * k - f * 2.4 * k, m + UP * 1.8 * k - f * 6.4 * k
        P.tube([a, b], 0.13 * k, 0x7A4E2C, 6)
        for j in range(6):
            u0, u1 = j / 6, (j + 1) / 6
            bulge = lambda u: x * math.sin(u * math.pi) * 1.2 * k
            q_ = [mix(a, b, u0), mix(a, b, u1), mix(d, b, u1) + bulge(u1), mix(d, b, u0) + bulge(u0)]
            col = sail if j % 3 else tint(sail, RED, 0.7)
            P.m.face(q_, col, 0.9), P.m.face(q_[::-1], col, 0.9)


for k, s_ in enumerate(np.arange(raft[0] + 3, raft[1] - 1, 7.4)):                                          # the bridge of boats
    q, t, r = P.spot(s_)
    p = q * [1, 0, 1] + UP * 0.15
    if max(P.y(p[0] + r[0] * u, p[2] + r[2] * u) for u in (-15, 0, 15)) < 1.2:                           # only where there is water
        boat(p, turned(r), 1.95, mast=False)
P.slab(raft, 0.5, 0x9A6E40, 0x7A5432)
for k, (x_, z_) in enumerate(((-52, 292), (-44, 236), (-70, 158), (-120, 106), (-160, 88), (-178, 96), (-284, 74), (-46, 340), (-318, 70))):
    p = np.array([x_ * Z, 0.1, z_ * Z])
    if c.fits(p, (1, 0, 0), (6, 6)):
        boat(p, R.uniform(0, 6.28), R.uniform(0.9, 1.4), R.choice((0xF6EAD0, 0xF0C070, 0xE87850)))


def house(p, yaw, w, d, h):
    x, f = np.array([math.cos(yaw), 0, -math.sin(yaw)]), np.array([math.sin(yaw), 0, math.cos(yaw)])
    col = R.choice((0xE8C898, 0xF0DAB0, 0xD8AC78, 0xF6E6C8))
    P.m.box(p + UP * h / 2, (w, h / 2 + 0.6, d), col, x, f, 0.9)
    for u, v, a, b in ((0, 1, w, 0.25), (0, -1, w, 0.25), (1, 0, 0.25, d), (-1, 0, 0.25, d)):
        P.m.box(p + UP * (h + 0.3) + x * u * (w - 0.25) + f * v * (d - 0.25), (a, 0.45, b), tint(col, 0xFFFFFF, 0.25), x, f, 0.9)
    P.m.box(p + f * (d + 0.03) + UP * 1.3, (0.8, 1.5, 0.08), R.choice((LAPIS, GREEN, 0x7A4A2A)), x, f)
    for u in (-0.62, 0.62):
        P.m.box(p + f * (d + 0.03) + x * u * w + UP * h * 0.62, (0.5, 0.6, 0.08), 0x4A2E20, x, f)
    if R.random() < 0.5:
        a = [p + UP * h * 0.75 + f * d + x * u * w * 0.9 for u in (-1, 1)]
        b = [p + UP * h * 0.55 + f * (d + 2.6) + x * u * w * 0.9 for u in (1, -1)]
        col = R.choice((RED, LAPIS, GOLD))
        P.m.face(a + b, col), P.m.face((a + b)[::-1], col)
        for v in b:
            P.beam(v - UP * h * 0.6, v, 0.1, 0x7A4E2C)


for _ in range(400):                                                                                       # villages along the bank
    x_, z_ = R.uniform(-300, 60), R.uniform(30, 330)
    d = float(river(np.array([x_]), np.array([z_]))[0])
    if not 33 < d < 58:
        continue
    w_, d_ = R.uniform(2.6, 4.4), R.uniform(2.4, 3.6)
    i, lat, al = L.nearest(np.array([x_]), np.array([z_]), P.all)
    if np.hypot(L.pos[i[0], 0] - x_, L.pos[i[0], 2] - z_) < 21 or not c.fits((x_, 0, z_), (1, 0, 0), (w_ + 1.6, d_ + 1.6)):
        continue
    y = min(P.y(x_ + a, z_ + b) for a in (-3, 3) for b in (-3, 3))
    house(np.array([x_, y, z_]), R.choice((0, 1.57, 3.14, 4.71)) + R.uniform(-0.2, 0.2), w_, d_, R.choice((3.2, 3.8, 6.2)))

# ---- a forgotten king, up to his chin in the dunes ----


def head(at, yaw_, k, down):
    P.sculpt(at - UP * down * k, (-16.5, 20, -10), (16.5, 49, 14), sphinx, coat, yaw_, 0.5, 0.85, adaptivity=0.03, scale=k)


o, t, r = P.edge(S['dunes'][0] + 92, -1, 17)
c.fits(o, t, (20, 20))
o[1] = P.y(o[0], o[2])
head(o, turned(norm(-t * 0.75 + r * 0.6)), 1.25, 27)
for s_, sd, h, lean in ((S['dunes'][0] + 24, 1, 9, 0.2), (S['dunes'][0] + 37, 1, 13, -0.1), (S['dunes'][0] + 50, 1, 6, 0.3), (S['dunes'][0] + 150, -1, 12, 0.15), (S['dunes'][0] + 163, -1, 8, -0.25), (S['dunes'][0] + 176, -1, 14, 0.05), (S['dunes'][0] + 150, 1, 7, 0.2), (S['dunes'][0] + 164, 1, 12, -0.1)):
    o, t, r = P.edge(s_, sd, 4.5)
    if c.fits(o, t, (2.5, 2.5)):
        o[1] = P.y(o[0], o[2]) - 1
        up = norm(UP + t * lean + r * lean * 0.5)
        P.striped([o + up * h * u for u in np.linspace(0, 1, 9)], 1.5, [SANDY, RED, SANDY, LAPIS, SANDY, GREEN, SANDY, GOLD], 0.7, 0, 14)
        P.tube([o + up * h, o + up * (h + 1.4)], [1.5, 2.6], GOLD if h > 9 else DARK, 14, 0.5)
P.put('arch', S['dunes'][0] + 196, 0, -0.4, 0, 0.92)

# ---- growing things and passers-by ---------------------------------------------------------------------------------------------------
wet_ = lambda x, y, z: 0.6 < y < 7 and 20 < float(river(np.array([x]), np.array([z]))[0]) < 46
P.scatter(['palm0', 'palm1'], 170, (-320, 0, 90, 375), wet_, (0.9, 1.6), 1.2)
P.scatter(['palm0', 'palm1'], 60, (-300, -100, 280, 360), None, (0.9, 1.4))
for k in range(700):                                                                                          # reeds
    x_, z_ = R.uniform(-325, 60), R.uniform(30, 375)
    y = P.y(x_, z_)
    if -1.2 < y < 0.7:
        i, lat, al = L.nearest(np.array([x_]), np.array([z_]), P.all)
        if np.hypot(L.pos[i[0], 0] - x_, L.pos[i[0], 2] - z_) < 14:
            continue
        for _ in range(4):
            a = np.array([x_ + R.uniform(-1, 1), y - 0.3, z_ + R.uniform(-1, 1)])
            h = R.uniform(2.2, 4)
            e = a + np.array([R.uniform(-0.6, 0.6), h, R.uniform(-0.6, 0.6)])
            P.beam(a, e, 0.07, 0x7A9A3E)
            P.lathe(e, [(0.05, -0.2), (0.55, 0.5), (0.02, 0.4)], 0xA8C050, 5, 0.9)
P.scatter(['jars'], 26, (-200, -40, 60, 60), None, (0.8, 1.2))
P.scatter(['rock0', 'rock1'], 60, (-320, -110, 290, 370), lambda x, y, z: y > 2, (0.7, 2.2))
P.scatter(['obelisk'], 9, (-160, -70, 60, 60), lambda x, y, z: y > 3, (1.2, 1.9), clear=16)
q0 = S['dunes'][0] + 30                                                                                        # a caravan along the crest
for k in range(9):
    o, t, r = P.edge(q0 + k * 11, 1, 9)
    c.prop('camel', (o[0], P.y(o[0], o[2]) - 0.05, o[2]), turned(-t), 1.25)
P.scatter(['camel'], 14, (-300, -90, 100, 340), lambda x, y, z: y > 3, (1.0, 1.3))
for k in range(5):
    c.prop('carpet', (-60 + 20 * k, 40 + 5 * k, 130), 0, 1.5, move=3, args=(70 + 22 * k, k * 1.3, 0.12, 0))

# ---- what there is to do -----------------------------------------------------------------------------------------------------------------
P.boxes(S['avenue'][0] + 96, -5.8, -2, 2, 5.8)
P.boxes(rm, -5, -1.7, 1.7, 5)
P.boxes(S['gorge'][0] + 44, -4.6, 0, 4.6)
P.boxes(S['ramp'][0] + 116, -4.8, 0, 4.8)
P.boxes(S['dunes'][0] + 60, -5.4, -1.8, 1.8, 5.4)
P.boxes(S['dunes'][0] + 176, -5.2, 0, 5.2)
P.pads((S['avenue'][0] + 140, 0), (room[1] + 12, 0), (gorge[0] + 14, 0), (S['ramp'][0] + 66, 0), (S['ramp'][0] + 96, 0), (S['ramp'][0] + 140, 0), (S['dunes'][0] + 96, 5), (S['dunes'][0] + 206, -5), (raft[0] + 10, 0))
P.kick(S['avenue'][0] + 168, 5), P.kick(S['dunes'][0] + 136, 5)
P.machine('stomp', door + 18, -4.4, 4, 0, 3.2), P.machine('stomp', door + 18, 4.4, 4, 0.5, 3.2)
P.zone('wind', (S['dunes'][0] + 80, S['dunes'][0] + 150), (-1, 1), 7)
P.zone('bog', (S['dunes'][0] + 20, S['dunes'][0] + 44), (0.25, 1), 0.6)
for s_, a, v in ((S['avenue'][0] + 196, 6, 0.9), (S['dunes'][0] + 44, 6, 0.8), (S['gorge'][0] + 66, 5, 0.9)):
    c.mark('mover', s_, a, v)
P.save()
