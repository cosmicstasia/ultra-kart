"""Clockwork Foundry: between brick works into the casting hall, up a belt to the clock tower, out
through its open face over the molten river, round a giant cog, and home through a copper pipe.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from place import *

P = Place('clockwork', [
    #  x     z     y    half  left   right
    (-120,   0,   4.0, 9.2,  10.6, 10.6, 'yard'),
    (-60,    0,   4.0, 9.2,  10.6, 10.6),
    (0,     -2,   4.0, 9.2,  10.6, 10.6),
    (52,     8,   4.0, 9.4,  10.8, 10.8, 'cast'),
    (104,  -10,   4.0, 9.4,  10.8, 10.8),
    (158,    4,   4.0, 9.4,  10.8, 10.8),
    (206,   14,   4.4, 9.0,  10.2, 10.2, 'belts'),
    (244,   54,   8.0, 9.0,  10.0, 10.0),
    (244,  108,  14.6, 9.0,  10.0, 10.0),
    (232,  160,  21.0, 9.0,  10.0, 10.0),
    (190,  196,  25.6, 8.8,  9.8,  9.8, 'tower'),
    (134,  204,  27.6, 8.8,  9.8,  9.8),
    (74,   204,  28.0, 8.8,  9.8,  9.8, 'soar'),
    (10,   204,  24.0, 9.0,  10.,  10.),
    (-66,  202,   9.0, 9.4,  11.,  11., 'cog'),
    (-124, 200,   7.0, 9.2,  10.2, 10.2),
    (-168, 184,   7.0, 9.2,  10.2, 10.2),
    (-186, 144,   7.0, 9.2,  10.2, 10.2),
    (-168, 104,   7.0, 9.2,  10.2, 10.2),
    (-124,  92,   7.0, 9.0,  10.0, 10.0),
    (-72,  106,   8.0, 8.6,  9.4,  9.4, 'pipe'),
    (-20,  118,   8.8, 8.6,  9.4,  9.4),
    (32,   112,   8.4, 8.6,  9.4,  9.4),
    (56,    82,   7.4, 8.8,  9.8,  9.8, 'home'),
    (28,    54,   6.0, 9.0,  10.2, 10.2),
    (-30,   48,   5.0, 9.0,  10.4, 10.4),
    (-86,   56,   4.4, 9.0,  10.4, 10.4),
    (-142,  48,   4.0, 9.0,  10.4, 10.4),
    (-170,  20,   4.0, 9.2,  10.4, 10.4),
    (-156,   3,   4.0, 9.2,  10.6, 10.6),
], ['foundry'], seed=41)
L, S, c, R, on = P.L, P.S, P.c, P.R, P.on
BRASS, COPPER, IRON, STEEL, CREAM, HAZ, BLACK, RED = 0xD8A040, 0xC4683C, 0x34383F, 0x7E8894, 0xF2E2C0, 0xF2B824, 0x26262B, 0xB8402E
MELT = 0xFF7A1E

belts = on('belts', 16, -10)
P.deck(belts)
launch = S['soar'][0] + 6
land_at = S['cog'][0] - 10
P.deck((belts[1], launch))
P.flight(launch, land_at, ((0.25, -2, 0.8), (0.5, 3, 1.2), (0.75, -2, 0.3)))
cog = on('cog', 30, -16)
P.deck(cog)
L.bank *= 1 - P.along(P.all, cog, 16)                         # it is level right across
hall = on('cast', 0, 0)
P.indoor(hall, 0.5, 14)
clock = (S['tower'][0] + 34, launch - 2)
P.indoor(clock, 0.6, 8)
pipe = on('pipe', 4, -6)
P.indoor(pipe, 0.55, 8)
P.deck((cog[1], pipe[1] + 4))
P.camber((pipe[0] + 6, pipe[1] - 6), 3.2, 2.6)
P.flat(on('yard', -20, 0))
RIVER = [(330, 250), (180, 262), (90, 232), (20, 190), (-34, 158), (-10, 80 + 60), (90, 146), (170, 120), (330, 96)]


def melt(x, z):
    best = np.full(np.shape(x), 1e9)
    for (ax, az), (bx, bz) in zip(RIVER, RIVER[1:]):
        t = np.clip(((x - ax) * (bx - ax) + (z - az) * (bz - az)) / ((bx - ax) ** 2 + (bz - az) ** 2), 0, 1)
        best = np.minimum(best, np.hypot(x - ax - (bx - ax) * t, z - az - (bz - az) * t))
    return best


def height(x, z):
    # Wharves stepping down to the channel
    d = melt(x, z)
    y = mix(-3.0, 3.6, smooth(12, 12.7, d)) - 1.4 * smooth(19, 18.6, d) * smooth(12, 12.7, d)
    pit = np.hypot(x + 128, z - 146)
    return np.minimum(y, mix(-3.0, 9, smooth(69, 69.7, pit))) + 0.0 * x


g = P.land((-290, -7, -110), (330, 24, 320), P.settle(height, 14, 5, low=0.2, skip=[cog]))
P.roads(slope=2.5, side=1.4, open_=0.5)


def weigh(p, n, shade):
    x, y, z = p.T
    side = smooth(0.8, 0.6, n[:, 1])
    v = fbm(x, 0, z, 0.03, 3, 6)
    brick = np.maximum(smooth(0.52, 0.56, v) * (1 - side), side)
    return 1 - brick, 0 * x, 0 * x, brick


P.skin(weigh, 0.06)
P.hills(lambda x, z: height(x, z), (-900, -720, 940, 930), 14, weigh)

# ---- the road --------------------------------------------------------------------------------
P.lay((2, on('yard', 0, 0), 8), (0, hall, 4), (1, (belts[0], belts[1]), 2), (2, (belts[1], launch + 2), 3), (1, cog, 2), (1, (cog[1], pipe[1]), 2), (0, on('home', 10, 0), 8), soft=2)
P.walls()
rail = ([(0.44, 0.58, 0.12, BRASS, 0, 0.35), (0.92, 1.08, 0.16, COPPER, 0, 0.35)], (3, 1.15, 0.13, IRON))
P.fence((S['home'][0], L.len + hall[0] - 2), 0, [(-0.4, 0.55, 0.5, 0x8A5444), (0.55, 0.72, 0.62, CREAM), (1.05, 1.2, 0.12, BRASS, 0, 0.35)], (4, 1.15, 0.13, IRON))
P.fence(hall, 0, [(0.2, 0.9, 0.12, HAZ, 0, 0.5)], (4, 1.0, 0.16, IRON))
P.fence((hall[1] + 2, clock[0] - 2), 0, *rail), P.fence((land_at, pipe[0] - 1), 0, *rail)
for sp in (hall, belts):
    P.sides(sp, 0.7, 0.55, HAZ, 0.9, 2.2, 2.2)
P.sides(on('yard'), 0.6, 0.2, CREAM, 0.7), P.line(on('yard', 60, 0), 0, 0.22, CREAM, 0.75, 4, 5)
P.sides(on('home', 0, -10), 0.6, 0.2, CREAM, 0.7)
P.curb((HAZ, BLACK), skip=(hall, (belts[0], launch), (land_at, pipe[1])))

# ---- the casting hall ---------------------------------------------------------------------------
HI = 21.0
q0, t0, r0 = P.spot(sum(hall) / 2)
P.shell(hall, [(-1, 13.5, -0.6), (-1, 13.5, HI), (0, 0, HI + 6), (1, 13.5, HI), (1, 13.5, -0.6)], w=(0, 0, 1), col=0)
P.shell(hall, [(-1, 14.6, -3), (-1, 14.6, HI + 0.6), (0, 0, HI + 7), (1, 14.6, HI + 0.6), (1, 14.6, -3)], col=[0x9A5E48, 0x4A4650, 0x4A4650, 0x9A5E48], out=True)
for s_ in np.arange(hall[0] + 4, hall[1] - 1, 11.0):        # trusses, piers and tall windows
    q, t, r = P.spot(s_)
    i = P.i(s_)
    for sd in (-1, 1):
        e = P.edge(s_, sd, 13.2)[0]
        e[1] = q[1]
        P.beam(e - UP, e + UP * HI, (0.5, 0.7), IRON, 0.5)
        P.beam(e + UP * HI, q + UP * (HI + 5.6), 0.34, IRON, 0.5)
        P.beam(e + UP * (HI - 5), e - r * sd * 6 + UP * (HI + 0.6), 0.24, IRON, 0.5)
        o = P.edge(s_ + 5.5, sd, 13.35)[0]
        o[1] = q[1] + 12
        P.m.box(o, (3.4, 5.6, 0.12), 0xFFC880, t, r, 0.45, GLOW)
        for u in (-3.4, -1.1, 1.1, 3.4):
            P.m.box(o + t * u - r * sd * 0.2, (0.12, 5.7, 0.1), IRON, t, r)
        for u in np.linspace(-5.6, 5.6, 7):
            P.m.box(o + UP * u - r * sd * 0.2, (3.5, 0.1, 0.1), IRON, t, r)
    a, b = P.edge(s_, -1, 13.2)[0], P.edge(s_, 1, 13.2)[0]
    a[1] = b[1] = q[1] + HI
    P.beam(a, b, 0.3, IRON, 0.5)
for s_, sg in ((hall[0], -1), (hall[1], 1)):                # its gables
    q, t, r = P.spot(s_)
    for u0, u1 in ((-1, 0), (0, 1)):
        W = 26
        H0 = lambda u: HI + 7 - 6.4 * abs(u)
        P.wall([q + r * W * u0 - UP * 3 + t * sg, q + r * W * u1 - UP * 3 + t * sg, q + r * W * u1 + UP * H0(u1) + t * sg, q + r * W * u0 + UP * H0(u0) + t * sg] if sg < 0 else
               [q + r * W * u1 - UP * 3 + t * sg, q + r * W * u0 - UP * 3 + t * sg, q + r * W * u0 + UP * H0(u0) + t * sg, q + r * W * u1 + UP * H0(u1) + t * sg], r, (0, 0, 1), (s_ - 8, s_ + 8), 2.0, lambda lat: 6 + 6 * np.sqrt(np.clip(1 - (lat / 13.2) ** 2, 0, 1)))
    ring = [q + t * sg * 1.2 + r * 13.0 * math.cos(a) + UP * (6 + 6.2 * math.sin(a)) for a in np.linspace(0, math.pi, 17)]
    P.tube([ring[0] - UP * 7] + ring + [ring[-1] - UP * 7], 0.75, CREAM, 8, 0.8)
    P.cog(q + t * sg * 1.7 + UP * 19.6, t * sg, 4.6, 14, 1.0, BRASS, 2.9, 5)
    P.m.box(q + t * sg * 1.5 + UP * 14.4, (8.5, 0.9, 0.3), IRON, r, t)
    for k in range(9):
        P.m.box(q + t * sg * 1.9 + UP * 14.4 + r * (k - 4) * 1.9, (0.35, 0.35, 0.12), 0xFFC060, r, t, 0.8, GLOW)


def trough(span, sd, off, wide):
    """An open gutter of melt beside the road."""
    s_ = np.arange(span[0], span[1], 3.0)
    p = [[P.edge(x, sd, off + d)[0] * [1, 0, 1] + UP * (P.spot(x)[0][1] + y) for d, y in ((-wide - 0.5, -0.4), (-wide - 0.5, 0.7), (-wide, 0.7), (-wide, 0.35), (wide, 0.35), (wide, 0.7), (wide + 0.5, 0.7), (wide + 0.5, -0.4))] for x in s_]
    for k, (a, b) in enumerate(zip(p, p[1:])):
        for j in range(7):
            f = [a[j], b[j], b[j + 1], a[j + 1]]
            P.m.face(f if sd < 0 else f[::-1], MELT if j == 3 else IRON, 0.75 if j == 3 else 0.6, GLOW if j == 3 else 0)


for sd in (-1, 1):
    trough((hall[0] + 10, hall[1] - 8), sd, 4.2, 1.5)
    for s_ in np.arange(hall[0] + 22, hall[1] - 14, 33):     # ladles that pour into it
        q, t, r = P.edge(s_ + (0 if sd > 0 else 16), sd, 5.4)
        o = q * [1, 0, 1] + UP * (P.spot(s_)[0][1] + 7.5)
        P.lathe(o, [(0.2, -2.6), (1.7, -2.5), (2.1, -1.2), (2.5, 1.6), (2.7, 1.9), (2.4, 2.0), (2.3, 1.5)], [IRON, IRON, 0x4A4E56, BRASS, BRASS, IRON], 18, 0.5)
        P.lathe(o + UP * 1.5, [(2.3, 0), (0.01, 0.02)], MELT, 18, 0.9, GLOW)
        for u in (-2.7, 2.7):
            P.beam(o + t * u + UP * 1.0, o + t * u * 0.4 + UP * 7, 0.16, IRON)
        P.tube([o + UP * 7, o + UP * 13.4], 0.12, IRON, 6), P.m.box(o + UP * 13.4, (1.4, 0.5, 1.0), HAZ, t, r)
        P.tube([o + UP * 1.6 - r * sd * 2.3, o + UP * 0.8 - r * sd * 3.0 * 0.9, o - UP * 3 - r * sd * 1.6, o - UP * 7.2 - r * sd * 1.4], [0.5, 0.42, 0.34, 0.4], MELT, 8, 0.9, GLOW)
        P.lamp(o - UP * 2 - r * sd * 2.2, 0xFF7A2A, 3_600_000, 30)
    # The rail they hang from
    s2 = np.arange(hall[0] + 3, hall[1] - 2, 5.0)
    P.tube([P.edge(x, sd, 5.4)[0] * [1, 0, 1] + UP * (P.spot(x)[0][1] + 21.2) for x in s2], 0.3, HAZ, 6)
    for k, s_ in enumerate(np.arange(hall[0] + 9, hall[1] - 8, 11)):
        q, t, r = P.edge(s_ + 2, sd, 9.7)
        q[1] = P.spot(s_)[0][1]
        c.prop(('boiler', 'pipes', 'boiler', 'gear1')[(k + (sd > 0)) % 4], q + UP * (2 if (k + (sd > 0)) % 4 == 3 else 0), turned(-r * sd), 0.95)

# ---- the belts --------------------------------------------------------------------------------------
P.slab((S['belts'][0] + 4, clock[0]), 1.0, IRON, 0x3E3A38)
P.trestle((belts[0] + 4, clock[0] - 6), IRON, 9, 0.34, low=-3, brace=7)
for sd in (-1, 1):                                          # rollers down each side
    for s_ in np.arange(belts[0], belts[1], 3.0):
        q, t, r = P.edge(s_, sd, -0.3, -0.5)
        P.tube([q, q + r * sd * 0.9], 0.42, BRASS, 10, 0.35)
P.arcs((belts[0] + 6, belts[1]), 32, 10.0, 0.32, IRON, 0.7, 18, power=0.7)
P.arcs((belts[0] + 7.2, belts[1]), 32, 10.0, 0.16, BRASS, 0.5, 18, power=0.7)

# ---- the clock tower ------------------------------------------------------------------------------------
q, t, r = P.spot(clock[1] + 1)
T0 = q - t * ((clock[1] - clock[0]) / 2)
HW, HD = 23.0, (clock[1] - clock[0]) / 2
base, top = 0.0, q[1] + 44
way = (clock[0] - 12, clock[1] + 10)
arch = lambda lat: 6.0 + 9.0 * np.sqrt(np.clip(1 - (lat / 12.4) ** 2, 0, 1))
face_y = q[1] + 9.0
RF = 15.5


def disc_hole(q_, out, along, cut):
    """The wall that a clock face sits in, with the road let through."""
    P.wall([q_ - along * HW * [1, 0, 1] * 1 + UP * (base - q_[1]), q_ + along * HW + UP * (base - q_[1]), q_ + along * HW + UP * (top - q_[1]), q_ - along * HW + UP * (top - q_[1])], along, (0, 0, 1), *cut)


# West face: the road flies out through the clock itself
hole = lambda lat: 9.0 + np.sqrt(np.clip(12.6 ** 2 - lat ** 2, 0, 1e9))
disc_hole(T0 + t * HD, t, np.cross(UP, t), (way, 2.6, hole))
disc_hole(T0 - t * HD, -t, -np.cross(UP, t), (way, 2.4, arch))
for sd in (-1, 1):
    e = T0 + r * sd * HW
    d_ = t * HD
    f = [e - d_ + UP * (base - e[1]), e + d_ + UP * (base - e[1]), e + d_ + UP * (top - e[1]), e - d_ + UP * (top - e[1])]
    P.stone(f if np.cross(f[1] - f[0], f[2] - f[0]) @ r * sd > 0 else f[::-1], t, (0, 0, 1))
# Inside: a lofty shaft of brick with the works turning in it
P.shell(clock, [(-1, 12.2, -0.4), (-1, 12.2, 26), (1, 12.2, 26), (1, 12.2, -0.4)], w=(0, 0, 1), col=0)
fl = T0 * [1, 0, 1]
P.m.box(fl + UP * (T0[1] - 1.2), (HW - 0.6, 0.5, HD - 0.4), 0x5A4A40, r, t)
for sd in (-1, 1):
    for u, y, k in ((-14, 7, 2.6), (6, 12, 3.2), (-6, 19, 2.0), (18, 6, 2.0), (20, 18, 2.4)):
        if abs(u) < HD - 5:
            c.prop('gear0', T0 + t * u + r * sd * 21 + UP * y, turned(-r * sd), k, move=2, args=(0.7 / k * (1 if y % 2 else -1), 0, 0, 0))
P.lamp(T0 + UP * 10 - t * 10, 0xFFC070, 3_000_000, 40), P.lamp(T0 + UP * 10 + t * 14, 0xFFC070, 3_000_000, 40)
for u in (-HD, HD):                                          # quoins and cornices
    for sd in (-1, 1):
        e = fl + t * u + r * sd * HW
        P.block(e + UP * (top / 2), (1.6, top / 2 + 1, 1.6), r, t, (0, 0, 1))
for y, k in ((T0[1] - 6, 1.0), (T0[1] + 30, 1.4), (top, 2.4)):
    for sd in (-1, 1):
        P.m.box(fl + UP * y + r * sd * HW, (k, 0.7, HD + k), CREAM, r, t, 0.8), P.m.box(fl + UP * y + t * sd * HD, (HW + k, 0.7, k), CREAM, r, t, 0.8)
P.block(fl + UP * (top + 5), (HW - 4, 5, HD - 4), r, t, (0, 0, 1))
P.lathe(fl + UP * (top + 10), [(HW * 1.36 - 3, 0), (HW * 0.7, 9), (HW * 0.22, 21), (0.6, 30), (0.1, 38)], 0x3E7A70, 4, 0.5, yaw=math.pi / 4 - turned(t))
for sd in (-1, 1):
    for u in (-1, 1):
        o = fl + UP * top + r * sd * (HW - 2) + t * u * (HD - 2)
        P.lathe(o, [(2.6, 0), (2.4, 5), (2.9, 5.4), (0.2, 13)], [0x9A5E48, CREAM, 0x3E7A70], 8, 0.7)


def dial(o, out, rad, open_, hands=True):
    """A clock face. open_: how much of the middle is missing."""
    al = np.cross(UP, out)
    at_ = lambda a, q_, y=0.0: o + (al * math.sin(a) + UP * math.cos(a)) * q_ + out * y
    n = 60
    for k in range(n):
        a, b = 2 * math.pi * k / n, 2 * math.pi * (k + 1) / n
        P.m.face([at_(b, open_, 0.5), at_(a, open_, 0.5), at_(a, rad, 0.5), at_(b, rad, 0.5)][::-1], 0xFFF0C8, 0.32, GLOW)
        for r0_, r1_, y0, y1 in ((rad - 0.2, rad + 1.0, 0.4, 1.2), (open_ - 0.8, open_ + 0.1, -1.0, 1.1)):
            P.m.face([at_(a, r1_, y1), at_(b, r1_, y1), at_(b, r0_, y1), at_(a, r0_, y1)], BRASS, 0.35)
            P.m.face([at_(a, r1_, y0), at_(b, r1_, y0), at_(b, r1_, y1), at_(a, r1_, y1)], BRASS, 0.35)
            P.m.face([at_(b, r0_, y0 - 1), at_(a, r0_, y0 - 1), at_(a, r0_, y1), at_(b, r0_, y1)], BRASS, 0.35)
    for k in range(12):
        a = 2 * math.pi * k / 12
        d = at_(a, 1.0) - o
        w_ = rad - open_ if open_ else rad * 0.24
        P.m.box(at_(a, rad - w_ / 2, 0.7), (0.75 if k % 3 == 0 else 0.4, w_ * 0.36, 0.15), BLACK, np.cross(d, out), out)
    if hands:
        for a, ln, w_ in ((-1.0, rad * 0.55, 0.7), (1.05, rad * 0.86, 0.5)):
            d = norm(at_(a, 1.0) - o)
            P.m.box(o + d * ln * 0.42 + out * 1.3, (w_, ln * 0.58, 0.16), BLACK, np.cross(d, out), out)
            P.m.box(o + d * ln + out * 1.3, (w_ * 1.5, 0.9, 0.16), BLACK, np.cross(d, out), out)
        P.tube([o + out * 0.4, o + out * 1.9], 1.3, BRASS, 16, 0.3)


dial(P.spot(clock[1] + 1)[0] + UP * 9.0 + t * 0.2, t, RF, 12.8, False)
dial(fl + UP * (top - 10.5) + t * HD, t, 9.0, 0.0), dial(fl + UP * (T0[1] + 27) - t * HD, -t, 11.0, 0.0)
for sd in (-1, 1):
    dial(fl + UP * (T0[1] + 27) + r * sd * HW, r * sd, 13.0, 0.0)
P.slab((clock[1] - 2, launch + 1), 1.4, IRON)

# ---- the giant cog ------------------------------------------------------------------------------------------
C = np.array([-126.0, 0, 146.0])
cy = 7.0
P.cog(C + UP * (cy - 1.75), UP, 66, 36, 3.0, 0xA87C40, 33, 6, 0.09, 0x8A6434)
P.tube([C - UP * 6, C + UP * (cy + 3)], [9, 7], IRON, 24, 0.5)
P.tube([C + UP * (cy + 3), C + UP * (cy + 7)], [8.4, 8.4], BRASS, 24, 0.35)
for a in np.linspace(0, 2 * math.pi, 48, endpoint=False):    # rivets round the rim
    for q_ in (35, 62.5):
        P.lathe(C + np.array([math.cos(a) * q_, cy - 0.3, math.sin(a) * q_]), [(0.7, 0), (0.5, 0.35), (0.05, 0.5)], BRASS, 8, 0.35)
c.prop('crane', C + UP * (cy + 7), 0.6, 1.5)
for a, q_, k, y in ((0.4, 21, 2.6, 3), (2.4, 22, 3.0, 2), (4.4, 21, 2.4, 3)):
    p = C + np.array([math.cos(a) * q_, y, math.sin(a) * q_])
    c.prop('gear0', p, a, k, move=2, args=(0.5, 0, 0, 0))
# Smaller ones that mesh with it, up on edge
for a, k in ((3.6, 5.0), (2.7, 4.0), (4.5, 4.4)):
    p = C + np.array([math.cos(a) * 86, 0, math.sin(a) * 86])
    c.prop('gear0', p + UP * 9, turned(np.array([-math.sin(a), 0, math.cos(a)])), k, move=2, args=(1.6 / k, 0, 0, 0))
P.lamp(C + UP * 2 + np.array([22, 0, 0]), MELT, 4_000_000, 60)

# ---- the pipe ------------------------------------------------------------------------------------------------------
n_ = 22
ring = [math.pi * (1.5 - 2 * k / n_) for k in range(n_ + 1)]
R1 = 10.6
prof = [((-1 if k <= n_ // 2 else 1) * 0.0001, abs(R1 * math.cos(a)), 6.0 + R1 * math.sin(a)) for k, a in enumerate(ring)]
prof[0], prof[-1] = (-0.0001, 0, 6 - R1), (0.0001, 0, 6 - R1)
cols = [COPPER] * n_
for k in (6, 7, 14, 15):
    cols[k] = -1                         # slots that let the evening in
P.shell(pipe, prof, col=cols, both=False, rough=0.45, step=1)
P.shell(pipe, [(f, o * 1.05, 6 + (y - 6) * 1.05) for f, o, y in prof], col=[0xA85630 if v != -1 else -1 for v in cols], rough=0.4, out=True)
for k, s_ in enumerate(np.arange(pipe[0], pipe[1] + 1, 7.5)):
    q, t, r = P.spot(s_)
    big = k % 3 == 0
    P.tube([q + r * math.cos(a) * 11.0 + UP * (6 + 11.0 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 29)], 0.7 if big else 0.32, BRASS if big else 0x8E4A2C, 8, 0.35)
    if big and 8 < s_ - pipe[0] < pipe[1] - pipe[0] - 8:
        P.lamp(q + UP * 10, 0xFFB070, 1_400_000, 24)
for s_ in np.arange(pipe[0] + 10, pipe[1], 22):             # saddles
    q, t, r = P.spot(s_)
    for sd in (-1, 1):
        P.beam(q + r * sd * 9 - UP * 1, q * [1, 0, 1] + r * sd * 12 - UP * 3, 0.8, IRON)
P.slab((pipe[1], pipe[1] + 5), 1.0, IRON)

# ---- the works all about ------------------------------------------------------------------------------------------------
P.keep(3, 0.8)
for s_ in np.arange(belts[0], clock[0], 6):
    q, t, r = P.spot(s_)
    c.taken.append((q[[0, 2]], r[[0, 2]], t[[0, 2]], 13, 4))
for s_ in np.arange(hall[0], hall[1], 6):
    q, t, r = P.spot(s_)
    c.taken.append((q[[0, 2]], r[[0, 2]], t[[0, 2]], 26, 4))
c.taken.append((fl[[0, 2]], P.spot(clock[1])[2][[0, 2]], P.spot(clock[1])[1][[0, 2]], HW + 2, HD + 2))
c.taken.append((C[[0, 2]], np.array([1.0, 0]), np.array([0, 1.0]), 60, 60))
for s_ in np.arange(pipe[0], pipe[1], 6):
    q, t, r = P.spot(s_)
    c.taken.append((q[[0, 2]], r[[0, 2]], t[[0, 2]], 13, 4))


def build(p, x, z, w, d, h, roof):
    if P.y(p[0], p[2]) < 3 or not c.fits(p, x, (w, d), 1.2):
        return False
    for a in (-1, 1):
        for b in (-1, 1):
            e = p + np.asarray(x) * a * w + np.asarray(z) * b * d
            if P.y(e[0], e[2]) < 1.5:
                return False
    P.works(np.array([p[0], P.y(p[0], p[2]) - 0.1, p[2]]), x, z, w, d, h, max(2, round(w / 5)), roof, slate=R.choice((0x4A4650, 0x4A4650, 0x3E7A70, 0x56607A)))
    return True


for sp, sides in ((on('yard', -20, -4), (-1, 1)), (on('home', 40, 0), (-1, 1))):
    for sd in sides:
        s_ = sp[0]
        while s_ < sp[1]:
            w, d, h = R.uniform(9, 15), R.uniform(8, 13), R.uniform(11, 18)
            q, t, r = P.edge(s_ + w, sd, 5.5 + d)
            if build(q, t * -sd, r * -sd, w, d, h, R.choice(('saw', 'saw', 'gable'))):
                if R.random() < 0.6:
                    P.chimney(np.array([q[0], 3, q[2]]) + r * sd * (d + 3) + t * R.uniform(-5, 5), R.uniform(1.8, 2.6), R.uniform(34, 52))
                s_ += 2 * w + R.uniform(2, 7)
            else:
                s_ += 4
X, Z_ = np.array([1.0, 0, 0]), np.array([0, 0, 1.0])
for _ in range(240):
    p = np.array([R.uniform(-270, 310), 0, R.uniform(-95, 305)])
    w, d, h = R.uniform(9, 18), R.uniform(9, 15), R.uniform(12, 24)
    if build(p, X, Z_, w, d, h, R.choice(('saw', 'gable'))) and R.random() < 0.5:
        P.chimney(np.array([p[0] + w * 0.6, 3, p[2]]), R.uniform(2, 3), R.uniform(40, 62))
P.row(['lamp'], on('yard', 0, 0), 0, 0.8, 21, 1.1, 'in', 4), P.row(['lamp'], on('home', 20, 0), 0, 0.8, 24, 1.1, 'in', 4)
P.row(['pipes', 'boiler', 'pipes'], on('yard', 0, 0), 0, 1.2, (12, 22), 0.8, 'in', 4), P.row(['pipes', 'boiler'], on('home', 0, 0), 0, 1.0, (10, 20), 0.8, 'in', 4)
P.scatter(['pipes', 'boiler', 'lamp'], 90, (-270, -95, 310, 305), lambda x, y, z: y > 3, (0.8, 1.4), 1.6, 3)
P.scatter(['crane'], 9, (-270, -95, 310, 305), lambda x, y, z: y > 3, (1.2, 1.6), 3, 4)
P.scatter(['factory', 'clocktower', 'factory', 'factory'], 150, (-760, -600, 800, 800), lambda x, y, z: (x < -290 or x > 330 or z < -110 or z > 320) and y > 2, (1.6, 3.2), 6)
for _ in range(46):
    a, q_ = R.uniform(0, 6.283), R.uniform(330, 620)
    P.chimney((20 + math.cos(a) * q_, 2, 100 + math.sin(a) * q_), R.uniform(3, 5), R.uniform(60, 120))

# ---- what there is to do ---------------------------------------------------------------------------------------------------
P.boxes(S['yard'][0] + 118, -5.6, -1.9, 1.9, 5.6)
P.boxes(hall[0] + 84, -5, 0, 5)
P.boxes(S['belts'][0] + 96, -5.4, -1.8, 1.8, 5.4)
P.boxes(S['cog'][0] + 34, -5, 0, 5)
P.boxes(pipe[0] + 58, -4.6, 0, 4.6)
P.boxes(S['home'][0] + 104, -5.4, -1.8, 1.8, 5.4)
P.pads((S['yard'][0] + 74, 0), (hall[0] + 14, -5), (S['belts'][0] + 58, 4.8), (clock[0] + 14, 0), (S['cog'][0] + 60, 0), (pipe[0] + 14, 0), (pipe[1] - 14, 0), (S['home'][0] + 150, -4.8))
P.kick(S['yard'][0] + 152, 4.8), P.kick(S['home'][0] + 130, 4.8)
P.zone('belt', (belts[0] + 4, belts[0] + 74), (0, 1), 10), P.zone('belt', (belts[0] + 4, belts[0] + 74), (-1, 0), -7)
P.zone('belt', (belts[0] + 84, belts[1] - 4), (-1, 0), 10), P.zone('belt', (belts[0] + 84, belts[1] - 4), (0, 1), -7)
for k, (s_, d) in enumerate(((36, -4.6), (50, 4.6), (64, -4.6), (112, 4.6), (126, -4.6))):
    P.machine('stomp', hall[0] + s_, d, 3.6, (k % 2) * 0.5, 3.2)
for s_, a, v in ((S['home'][0] + 180, 6, 1.0), (S['home'][0] + 76, 6, 1.1)):
    c.mark('mover', s_, a, v)
P.save(0)
