"""Wraithmoor: up the avenue and in at the mouth of the manor, over its grand staircase, along the library and through the
ghosts' ball, out of the window over the lake, under a buried giant's hand, round the stone circle and through the ruined abbey.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from place import *

np.seterr(over='ignore')
P = Place('wraithmoor', [
    #  x     z     y    half  left   right
    (-62, 0,  8.0, 9.4,  10.8, 10.8, 'avenue'),
    (0,       0,  8.0, 9.4,  10.8, 10.8),
    (70,      0,  8.0, 9.4,  10.8, 10.8),
    (124,     0,  8.0, 9.2,  10.4, 10.4, 'hall'),
    (152,     0, 10.6, 9.2,  10.4, 10.4),
    (184,     0, 17.0, 9.2,  10.4, 10.4),
    (222,    -8, 18.0, 9.2,  10.4, 10.4),
    (242,   -40, 18.4, 9.2,  10.4, 10.4, 'library'),
    (240,   -84, 20.4, 9.2,  10.4, 10.4),
    (240,  -118, 21.0, 9.2,  10.4, 10.4, 'ball'),
    (240,  -160, 21.0, 9.2,  10.4, 10.4),
    (240,  -196, 21.0, 9.2,  10.4, 10.4),
    (240,  -250, 14.0, 9.2,  10.4, 10.4),
    (236, -296,  4.0, 9.8,  11.2, 11.2, 'shore'),
    (206, -334,  3.4, 9.4,  10.8, 10.8),
    (150, -347,  4.0, 9.4,  10.8, 10.8, 'hand'),
    (90, -345,  5.0, 9.4,  10.8, 10.8),
    (32, -334,  4.0, 9.2,  10.6, 10.6, 'bog'),
    (-14, -350,  3.6, 9.2,  10.6, 10.6),
    (-56, -354,  5.0, 9.2,  10.6, 10.6),
    (-100, -330,  8.0, 9.6,  11.0, 11.0, 'stones'),
    (-150, -312, 10.0, 13.0, 14.4, 14.4),
    (-192, -280, 11.0, 13.0, 14.4, 14.4),
    (-206, -230, 12.6, 9.4,  10.8, 10.8),
    (-177, -186, 14.6, 9.4,  10.8, 10.8),
    (-121, -172, 16.0, 9.4,  10.8, 10.8, 'abbey'),
    (-61, -172, 16.0, 9.4,  10.8, 10.8),
    (-12, -166, 15.6, 9.4,  10.8, 10.8),
    (16, -134, 13.6, 9.4,  10.8, 10.8, 'lane'),
    (-10, -98, 11.6, 9.2,  10.6, 10.6),
    (-62, -92, 11.0, 9.2,  10.6, 10.6),
    (-112, -102, 10.6, 9.2,  10.6, 10.6),
    (-158, -86,  9.0, 9.2,  10.6, 10.6),
    (-170, -40,  8.2, 9.4,  10.8, 10.8, 'home'),
    (-142, -3,  8.0, 9.4,  10.8, 10.8),
    (-105, 0,  8.0, 9.4,  10.8, 10.8),
], ['haunted'], seed=66)
L, S, c, R, on = P.L, P.S, P.c, P.R, P.on
V = lambda x, y, z: np.array([x, y, z], float)
ex, ez = V(1, 0, 0), V(0, 0, 1)
STONE, SLATE, TRIM, AMBER, WOODC, DARKW, GOLD, CARPET, PLUM, SPOOK = 0x5E6A7E, 0x2E3A54, 0x93A2AC, 0xFFB648, 0x7A4A34, 0x402A2A, 0xD8A848, 0xA82438, 0x5A3A66, 0xA8FFE0
P.flat(on('avenue', -50, 0))
launch, land1 = S['shore'][0] - 106, S['shore'][0] - 4
P.flight(launch, land1, ((0.25, 4, 1.0), (0.52, -4, 1.6), (0.78, 2, 0.8)))
door = S['hall'][0] - 12                                                         # the front of the house, at x = 112
P.deck((door + 22, launch))
P.indoor((door, launch - 16), 0.7, 10)
plank = on('bog', 6, -30)
nave = on('abbey', 2, -2)

# ---- the lie of the land -------------------------------------------------------------------------------


def height0(x, z):
    n = fbm(x, 0, z, 0.013, 4, 5) - 0.45
    y = 7 + 12 * n + 10 * smooth(-240, -170, z) * smooth(60, -60, x) * smooth(-60, -120, z)
    lake = np.hypot((x - 262) / 1.35, z + 262) + 14 * (fbm(x, 0, z, 0.03, 3, 8) - 0.5)
    y = mix(-3.5, y, smooth(60, 92, lake))
    y = mix(y, 7.7, smooth(24, 10, np.maximum(np.maximum(104 - x, x - 288), np.maximum(-186 - z, z - 44))))      # the terrace of the house
    pool = fbm(x, 0, z, 0.034, 3, 31)
    y = np.where((x < 60) & (z < -288), mix(y, -1.6, smooth(0.5, 0.6, pool) * smooth(60, 20, x) * smooth(-160, -110, x)), y)
    return y


ground = P.settle(height0, 40, 5, low=0.5, skip=[(door + 16, land1 - 4)])


def height(x, z):
    y = ground(x, z)
    return mix(y, 7.7, smooth(10, 2, np.maximum(np.maximum(112 - x, x - 280), np.maximum(-180 - z, z - 36))))


P.land((-320, -8, -480), (345, 70, 90), height)
P.roads(slope=0.7, side=1.8, open_=0.6, cliffs=0.5, skip=((door + 4, launch + 2),) if 'skip' in P.roads.__code__.co_varnames else ())
def weigh(p, n, shade):
    x, y, z = p.T
    soil, grass, rock, _ = P.wild(p, n, shade, (0.5, 1.6), (0.78, 0.62))
    heath = grass * smooth(0.5, 0.6, fbm(x, 0, z, 0.022, 4, 21))
    return soil, grass - heath, rock, heath


P.skin(weigh, 0.05)


def far(x, z):
    away = np.maximum(np.maximum(-320 - x, x - 345), np.maximum(-480 - z, z - 90))
    return height0(x, z) + smooth(10, 340, away) * 120 * fbm(x, 0, z, 0.0055, 4, 40) ** 1.5


P.hills(far, (-1000, -1150, 1050, 760), 15, weigh)

# ---- the road ----------------------------------------------------------------------------------------------
P.lay((1, (door, launch + 1), 1), (1, plank, 2), (2, (S['shore'][0] - 6, plank[0]), 12), (2, (plank[1], S['stones'][0]), 12), (2, on('lane', 10, -10), 14), soft=3)
P.walls()
iron = ([(0.3, 0.42, 0.08, 0x2A3240), (1.3, 1.42, 0.08, 0x2A3240)], (1, 1.75, 0.07, 0x2A3240))
P.fence((S['home'][0] + 40, L.len), 0, *iron), P.fence((0, door - 4), 0, *iron)
P.fence((door + 18, launch - 1), 0, [(0.0, 0.3, 0.4, DARKW), (1.1, 1.36, 0.34, WOODC, 0, 0.4)], (2, 1.1, 0.17, WOODC))
old = ([(0.5, 0.66, 0.1, 0x6E5A4A), (1.0, 1.16, 0.1, 0x6E5A4A)], (4, 1.5, 0.15, 0x524238))
P.fence((land1, S['hand'][0] - 4), 0, *old), P.fence((S['hand'][0] + 72, S['stones'][0]), 0, *old), P.fence(on('lane', 6, 40), 0, *old)
dry = ([(-0.6, 1.0, 0.5, STONE), (1.0, 1.2, 0.62, TRIM)],)
P.fence(on('stones', 74, -6), 0, *dry), P.fence((S['abbey'][1] - 22, S['lane'][0] + 10), 0, *dry)
P.curb((0x46586A, 0xB8C8C8), skip=((door - 4, land1 + 8), plank, nave))
c1, c2 = door + 6, launch - 6
P.line((c1, c2), 0, 7.4, CARPET, 0.92), P.line((c1, c2), 3.9, 0.35, GOLD, 0.9), P.line((c1, c2), -3.9, 0.35, GOLD, 0.9), P.line((c1, c2), 3.2, 0.12, GOLD, 0.7), P.line((c1, c2), -3.2, 0.12, GOLD, 0.7)
for s_ in np.arange(door + 34, door + 74, 1.5):                                                                 # the edges of the stairs
    P.line((s_, s_ + 0.22), 0, 18.4, 0x24141A, 0.55)
P.slab((launch - 16, launch), 1.6, STONE, SLATE, 1.0)
P.keep(3, 0.5)
P.sky((launch, land1), 17, 6)
c.taken.append((np.array([196, -70.0]), np.array([1.0, 0]), np.array([0, 1.0]), 94, 116))


def lancet(p, u, n, w, h, col, code=GLOW, frame=TRIM, lead=True, rough=0.9, deep=0.35):
    """A pointed window. p: middle of its sill, u along the wall, n out of it."""
    pts = [(-w, 0), (w, 0), (w, h - w * 1.5)] + [(w * (1 - k / 5) ** 0.75, h - w * 1.5 + w * 1.5 * math.sin(k / 5 * math.pi / 2)) for k in range(1, 6)]
    pts += [(-x, y) for x, y in pts[-2:1:-1]]
    f = [p + u * x + UP * y + n * 0.12 for x, y in pts]
    if np.cross(f[1] - f[0], f[2] - f[0]) @ n < 0:
        f = f[::-1]
    P.m.face(f, col, rough, code)
    ring = [p + u * x * 1.05 + UP * y + n * 0.15 for x, y in pts]
    for a, b in zip(ring, ring[1:] + ring[:1]):
        P.beam(a, b, deep, frame, up=n)
    if lead:
        P.beam(p + n * 0.2, p + UP * h * 0.96 + n * 0.2, 0.12, 0x20242E, up=n)
        for k in (0.3, 0.58):
            P.beam(p - u * w + UP * h * k + n * 0.2, p + u * w + UP * h * k + n * 0.2, 0.1, 0x20242E, up=n)


def arch(a, b, rise, r, col, sides=8, n=7, rough=0.8):
    """A pointed arch from a over to b."""
    d = b - a
    left = [a + d * 0.5 * (1 - math.cos(k / n * math.pi / 2)) ** 0.8 + UP * rise * math.sin(k / n * math.pi / 2) for k in range(n + 1)]
    right = [b - (p - a - UP * (p[1] - a[1])) + UP * (p[1] - a[1]) for p in left[::-1]]
    P.tube(left + right[1:], r, col, sides, rough)


def quad(f, n, col, rough=0.8, code=0):
    P.m.face(f if np.cross(f[1] - f[0], f[2] - f[0]) @ n > 0 else f[::-1], col, rough, code)


def gable(x0, x1, z0, z1, y, h, along, col=SLATE, over=2.5, wall=STONE):
    """A steep roof. along: 0 with its ridge along x, 1 along z."""
    x0, x1, z0, z1 = x0 - over, x1 + over, z0 - over, z1 + over
    if along == 0:
        zm = (z0 + z1) / 2
        r0, r1 = V(x0, y + h, zm), V(x1, y + h, zm)
        A = [(V(x0, y - 1, z0), V(x1, y - 1, z0), r1, r0, V(0, 1, -1)), (V(x0, y - 1, z1), V(x1, y - 1, z1), r1, r0, V(0, 1, 1))]
        ends = [([V(x0 + over, y, z0 + over), V(x0 + over, y, z1 - over), V(x0 + over, y + h - 1.6, zm)], -ex), ([V(x1 - over, y, z0 + over), V(x1 - over, y, z1 - over), V(x1 - over, y + h - 1.6, zm)], ex)]
    else:
        xm = (x0 + x1) / 2
        r0, r1 = V(xm, y + h, z0), V(xm, y + h, z1)
        A = [(V(x0, y - 1, z0), V(x0, y - 1, z1), r1, r0, V(-1, 1, 0)), (V(x1, y - 1, z0), V(x1, y - 1, z1), r1, r0, V(1, 1, 0))]
        ends = [([V(x0 + over, y, z0 + over), V(x1 - over, y, z0 + over), V(xm, y + h - 1.6, z0 + over)], -ez), ([V(x0 + over, y, z1 - over), V(x1 - over, y, z1 - over), V(xm, y + h - 1.6, z1 - over)], ez)]
    for a, b, d, e, n in A:
        k = max(4, int(h / 2.2))
        for j in range(k):                                                                      # slates in courses
            f = [mix(a, e, j / k), mix(b, d, j / k), mix(b, d, (j + 1) / k), mix(a, e, (j + 1) / k)]
            f[0], f[1] = f[0] + UP * 0.35, f[1] + UP * 0.35
            quad(f, n, tint(col, 0x5A7088, 0.25 * R.random()), 0.6)
            P.beam(mix(a, e, j / k) + UP * 0.15, mix(b, d, j / k) + UP * 0.15, 0.3, tint(col, 0, 0.3))
        for p, q in ((a, e), (b, d)):
            P.beam(p, q, (0.6, 0.9), TRIM)
        quad([a, b, d, e], -n, DARKW, 0.9)
    for f, n in ends:
        quad(f, n, wall)
    P.beam(r0 - UP * 0.1, r1 - UP * 0.1, 0.7, TRIM)
    for r_ in (r0, r1):
        P.lathe(r_, [(0.7, 0), (0.3, 1.4), (0.8, 2.2), (0.1, 4.6)], 0x20242E, 8, 0.4)


def box_room(x0, x1, z0, z1, y0, y1, cin, wains, way, high, skip=(), low=None):
    """Four walls with an inside and an outside, less what the road goes through, and a ceiling."""
    low = y0 if low is None else low
    for nm, a, b, n in (('w', V(x0, 0, z0), V(x0, 0, z1), -ex), ('e', V(x1, 0, z0), V(x1, 0, z1), ex), ('n', V(x0, 0, z0), V(x1, 0, z0), -ez), ('s', V(x0, 0, z1), V(x1, 0, z1), ez)):
        if nm in skip:
            continue
        u = norm(b - a)
        for d, yy, col in ((n, 1, None), (-n, 0, cin)):
            for lo, hi, cc in (((low, y1, STONE),) if yy else ((y0, y0 + 4, wains), (y0 + 4, y1, cin))):
                o = d * 0.6
                q = [a + o + UP * lo, b + o + UP * lo, b + o + UP * hi, a + o + UP * hi]
                if np.cross(q[1] - q[0], q[3] - q[0]) @ d < 0:
                    q = [q[1], q[0], q[3], q[2]]
                P.wall(q, u, w=(1, 0, 0) if yy else (0, 0, 1), way=way, wide=1.2, high=high, col=None if yy else cc, cell=0.4)
        if y0 + 4 < y1:
            pass
    quad([V(x0, y1, z0), V(x1, y1, z0), V(x1, y1, z1), V(x0, y1, z1)], -UP, DARKW, 0.8)
    for x in np.arange(x0 + 4, x1, 8):
        P.beam(V(x, y1 - 0.5, z0), V(x, y1 - 0.5, z1), 0.6, WOODC)


def gateway(z, xs, y0, y1, xm, w, top, near_, far_, room=None):
    """A wall across z with a wide arch between two rooms. near_ faces +z and far_ faces -z, stone where it is out of doors."""
    n = 10
    pts = [(xm - w, y0), (xm - w, top - 9)] + [(xm - w * math.cos(k / n * math.pi), top - 9 + 9 * math.sin(k / n * math.pi)) for k in range(1, n)] + [(xm + w, top - 9), (xm + w, y0)]
    for sg, col in ((1, near_), (-1, far_)):
        zz = z + sg * 0.6
        for x0, x1 in ((xs[0], xm - w), (xm + w, xs[1])):
            cuts = [x0, x1] if room is None or sg > 0 else sorted({x0, x1, *[q for q in room if x0 < q < x1]})
            for a, b in zip(cuts, cuts[1:]):
                out = room is not None and sg < 0 and not (room[0] <= (a + b) / 2 <= room[1])
                f = [V(a, y0, zz), V(b, y0, zz), V(b, y1, zz), V(a, y1, zz)]
                if out:
                    P.stone(f if sg > 0 else f[::-1], ex, (1, 0, 0))
                else:
                    quad(f, ez * sg, col)
        for (xa, ya), (xb, yb) in zip(pts[1:-1], pts[2:-1]):
            quad([V(xa, ya, zz), V(xb, yb, zz), V(xb, y1, zz), V(xa, y1, zz)], ez * sg, col)
    P.tube([V(x, y, z) for x, y in pts], 1.1, TRIM, 10, 0.5)


pointed = lambda lat: 7.0 + 8.0 * np.clip(1 - np.abs(lat) / 12.4, 0, 1) ** 0.6
def surround(s, up=0.0, r=1.8, off=0.0):
    """Moulding round an opening that was cut with pointed()."""
    q, t, rt = P.spot(s)
    for sd in (0,):
        lat = np.concatenate([[-12.3], np.linspace(-12.3, 12.3, 31), [12.3]])
        P.tube([q + rt * a + UP * (pointed(a) + up if 0 < k < 32 else -1.0) + t * off for k, a in enumerate(lat)], r, TRIM, 10, 0.7)


# ---- the manor -------------------------------------------------------------------------------------------------
HW, HE, HN, HS, FL, TOP = 112.0, 276.0, -32.0, 32.0, 7.75, 44.0
way = (door - 10, launch)
box_room(HW, HE, HN, HS, FL, TOP, 0xA05A62, WOODC, way, pointed, skip=('n',))
quad([V(HW, FL, HN), V(HE, FL, HN), V(HE, FL, HS), V(HW, FL, HS)], UP, 0x54424A, 0.3)
for i in range(20):                                                                             # a marble floor
    for j in range(8):
        if (i + j) % 2 and not (HW + i * 4 > 176):
            x, z = HW + 1 + i * 4, HN + 1 + j * 7.8
            quad([V(x, FL + 0.04, z), V(x + 4, FL + 0.04, z), V(x + 4, FL + 0.04, z + 7.8), V(x, FL + 0.04, z + 7.8)], UP, 0xB8B4BC, 0.25)
gable(HW, HE, HN, HS, TOP, 30, 0)
LB = (214.0, 268.0, -102.0, -32.0)
box_room(*LB, FL, 40, 0x8A5A44, WOODC, way, pointed, skip=('s', 'n'))
gable(*LB, 40, 22, 1)
BR = (202.0, 278.0, -170.0, -102.0)
box_room(*BR, FL, 50, 0x5A86B8, 0xE0D8C8, way, lambda lat: pointed(lat) + 3, skip=('s',))
gateway(BR[2] + 68, (BR[0], BR[1]), FL, 50, 240, 17, 37, 0x5A86B8, 0x8A5A44), gateway(HN, (HW, HE), FL, TOP, 241, 23, 37, 0xA05A62, 0x8A5A44, (LB[0], LB[1]))
gable(*BR, 50, 26, 1)
LF = 16.9                                                                                                # the landing at the top of the stairs
for x0, x1, z0, z1, yy in ((186, HE - 0.6, HN + 0.6, HS - 0.6, LF), (LB[0] + 0.6, LB[1] - 0.6, LB[2] + 0.6, LB[3] - 0.6, 16.9), (BR[0] + 0.6, BR[1] - 0.6, BR[2] + 0.6, BR[3] - 0.6, 20.8)):
    P.m.box(V((x0 + x1) / 2, yy - 0.5, (z0 + z1) / 2), ((x1 - x0) / 2, 0.45, (z1 - z0) / 2), DARKW, rough=0.35)
quad([V(186, FL, HN), V(186, FL, HS), V(186, LF, HS), V(186, LF, HN)], -ex, WOODC, 0.5)
for z in np.arange(HN + 4, HS, 6):
    if abs(z) > 12:
        P.m.box(V(185.8, FL + 4.4, z), (0.2, 3.2, 2.2), DARKW, rough=0.5)
        P.tube([V(186.4, LF, z), V(186.4, LF + 1.4, z)], 0.14, WOODC, 6)
for sg in (-1, 1):
    P.beam(V(186.4, LF + 1.5, sg * 12), V(186.4, LF + 1.5, sg * 31), 0.26, WOODC, 0.4)
for x in np.arange(134, 187, 1.5):                                                                             # the stairs, solid to the floor and wider than the road
    i = np.argmin(np.hypot(L.pos[:, 0] - x, L.pos[:, 2]))
    y = L.pos[i][1] - 0.12
    w = 12.4 + 5.0 * max(0, 1 - (x - 134) / 22) ** 2
    if y > FL + 0.2:
        for sg in (-1, 1):
            P.m.box(V(x + 0.75, (FL + y) / 2, sg * (w + 10) / 2), (0.75, (y - FL) / 2, (w - 10) / 2), 0x8A5A40 if int(x / 1.5) % 2 else 0x7E5038, rough=0.45)
        quad([V(x, y - 0.12, -10), V(x + 1.5, y - 0.12, -10), V(x + 1.5, y - 0.12, 10), V(x, y - 0.12, 10)], UP, WOODC)
for sg in (-1, 1):                                                                                                  # newel posts with lamps held by gargoyles' ghosts
    for x, yy in ((133, FL), (187, LF)):
        z = sg * (17 if x < 150 else 13.4)
        P.lathe(V(x, yy, z), [(1.4, 0), (1.4, 0.6), (0.9, 1), (0.9, 3.4), (1.3, 3.8), (1.3, 4.2), (0.3, 4.4), (0.3, 6)], WOODC, 12, 0.4)
        P.lathe(V(x, yy + 6, z), [(0.2, 0), (0.8, 0.6), (0.9, 1.4), (0.1, 2.4)], SPOOK, 12, 0.9, GLOW)
for x in (124, 150, 174):                                                                                                # pillars and arches of the hall
    for sg in (-1, 1):
        P.lathe(V(x, FL, sg * 26), [(1.9, 0), (1.9, 1), (1.3, 1.4), (1.2, 18), (1.9, 19.4), (1.9, 20)], TRIM, 14, 0.5)
    arch(V(x, FL + 20, -26), V(x, FL + 20, 26), 13.5, 0.8, TRIM)
for i, (x, sg) in enumerate(((137, -1), (162, -1), (137, 1), (162, 1), (204, 1), (224, 1), (244, 1))):                                      # ancestors, whose eyes glow
    o = V(x, FL + (13 if x < 190 else 19), sg * (32 - 0.75))
    n = -ez * sg
    P.m.box(o, (4.4, 5.8, 0.25), GOLD, rough=0.35), P.m.box(o + n * 0.2, (3.7, 5.1, 0.2), (0x2E3A4A, 0x4A2E3A, 0x2E4A3E)[i % 3], rough=0.9)
    P.lathe(o + n * 0.4 - UP * 5, [(3.0, 0), (2.7, 3.4), (1.0, 5.2), (0.8, 5.6)], (0x7A2A3A, 0x2E3E7A, 0x3A5A3A)[i % 3], 12, 0.9)
    P.sculpt(o + n * 0.45 + UP * 1.8, (-2, -2.4, -0.6), (2, 2.6, 1.2), lambda a, b, d: d_egg(a, b, d, (1.4, 1.9, 0.7)), (0xC8D0C0, 0xB8C8B8, 0xD8C8B8)[i % 3], math.atan2(n[0], n[2]), 0.3)
    P.lathe(o + n * 0.7 + UP * 2.6, [(1.7, 0), (1.6, 0.8), (0.6, 1.4)], (0xE8E8E0, 0x3A2A2A, 0x8A3A2A)[i % 3], 12, 0.9)
    for q in (-0.5, 0.5):
        P.lathe(o + n * 1.05 + UP * 2.0 + ex * q, [(0.02, -0.22), (0.22, 0), (0.02, 0.22)], 0xFF5A3A, 8, 0.9, GLOW)


def chandelier(o, r, drop):
    with P.part(o, move=7, args=(0.1, 0.9, R.uniform(0, 3), 0)):
        P.tube([(0, 0, 0), (0, -drop, 0)], 0.16, 0x20242E, 6)
        for q, y in ((r, -drop), (r * 0.6, -drop + 2.6)):
            pts = [V(q * math.cos(a), y, q * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 25)]
            P.tube(pts, 0.3, GOLD, 6, 0.35, caps=False)
            for k in range(0, 24, 2 if q == r else 4):
                P.tube([pts[k], pts[k] + UP * 1.3], 0.2, 0xF0E8D8, 6), P.lathe(pts[k] + UP * 1.3, [(0.05, 0), (0.24, 0.4), (0.03, 1.1)], 0xFFD890, 6, 0.95, GLOW)
        for k in range(6):
            a = k * math.pi / 3
            P.tube([(0, -drop + 5, 0), (r * math.cos(a), -drop, r * math.sin(a))], 0.13, GOLD, 5, 0.35)


chandelier(V(150, TOP - 1, 0), 6.5, 12), chandelier(V(222, TOP - 1, 4), 6, 9), chandelier(V(240, 49, -141), 9, 11)
for p, col, lm, r in ((V(130, 22, 0), 0xFFC888, 9e6, 60), (V(168, 32, 0), 0xFFC888, 9e6, 60), (V(226, 30, 0), 0xFFB878, 9e6, 60), (V(241, 30, -66), 0xFFC078, 1.0e7, 60), (V(240, 36, -141), 0xE0F4FF, 1.6e7, 75)):
    P.lamp(p, col, lm, r)
# The library
BOOK = (0x8A2E2E, 0x2E5A4A, 0x2E3E7A, 0x9A7A3A, 0x5A2E5A, 0xB85A2E, 0x3A6A7A, 0xC8B890)
for sd, x0 in ((-1, LB[0] + 0.7), (1, LB[1] - 0.7)):                                                     # shelves up to the roof
    n = ex * -sd * 1.0
    for z0 in np.arange(-100, -36, 8.0):
        P.m.box(V(x0, 27, z0), (1.5, 11, 0.35), WOODC, rough=0.5)
        P.lathe(V(x0 - sd * 1.4, 37.6, z0), [(0.5, 0), (0.8, 0.5), (0.1, 1.6)], GOLD, 8, 0.4)
        for y in np.arange(17.4, 36, 3.0):
            P.m.box(V(x0, y, z0 + 4), (1.4, 0.16, 4), WOODC, rough=0.5)
            z = z0 + 0.5
            while z < z0 + 7.2:
                w, h = R.uniform(0.2, 0.42), R.uniform(1.5, 2.4)
                if R.random() < 0.9:
                    P.m.box(V(x0 - sd * R.uniform(0.2, 0.7), y + 0.16 + h / 2, z + w), (0.7, h / 2, w), R.choice(BOOK), rough=0.7)
                z += w * 2 + 0.04
for k in range(9):                                                                                                          # books that read themselves to one another
    z, x, y = -44 - k * 6.2, 241 + R.uniform(-10, 10), 27.5 + R.uniform(0, 5)
    with P.part(V(x, y, z), yaw=R.uniform(0, 6), move=5, args=(R.choice((-1, 1)) * R.uniform(0.5, 1.1), 0, 0, 0)):
        for sg in (-1, 1):
            a, b = V(0, 0, 0), V(sg * 1.5, 0.7, 0)
            u = norm(b - a)
            P.m.box((a + b) / 2 + V(2.4, 0, 0), (0.85, 0.12, 1.15), R.choice(BOOK), u, ez, rough=0.6), P.m.box((a + b) / 2 + V(2.4, 0.22, 0), (0.78, 0.12, 1.05), 0xFFF4D8, u, ez, rough=0.9)


def ghost(o, k=1.0, yaw=0.0, col=SPOOK, gown=False):
    """A sheet with somebody in it."""
    fx, sx = V(math.sin(yaw), 0, math.cos(yaw)), V(math.cos(yaw), 0, -math.sin(yaw))
    hem = 2.3 if gown else 1.6
    n = 16
    prof = [(hem, 0), (hem * 0.78, 1.4), (0.95, 3.0), (1.15, 4.2), (0.62, 4.9), (0.95, 5.6), (0.85, 6.4), (0.05, 6.9)]
    a = np.arange(n + 1) * 2 * math.pi / n
    P.lathe(o, [(0.9 * k, 2.8 * k), (1.12 * k, 4.2 * k), (0.62 * k, 4.9 * k), (0.9 * k, 5.35 * k), (0.98 * k, 5.9 * k), (0.8 * k, 6.5 * k), (0.45 * k, 6.85 * k), (0.02, 6.95 * k)], [tint(col, 0x2A5A98, q) for q in (0.42, 0.34, 0.26, 0.16, 0.08, 0, 0)], 16, 0.14, GLOW)
    for j, ((r0, y0), (r1, y1)) in enumerate(zip(prof[:3], prof[1:3])):
        for i in range(n):
            wv = lambda q, r_, jj: r_ * (1 + (0.12 * math.cos(q * 5) if jj < 3 else 0))
            pt = lambda q, r_, y_, jj: o + (sx * math.cos(q) * wv(q, r_, jj) + fx * math.sin(q) * wv(q, r_, jj) + UP * (y_ + (0.45 * math.cos(q * 5) if jj == 0 else 0))) * k
            f = [pt(a[i], r0, y0, j), pt(a[i], r1, y1, j + 1), pt(a[i + 1], r1, y1, j + 1), pt(a[i + 1], r0, y0, j)]
            P.m.face(f, [rgb(tint(col, 0x2A5A98, 0.75 * (1 - y / 6.9) + 0.2 * (0.5 - 0.5 * math.cos(q * 5)) * (j < 3))) for q, y in ((a[i], y0), (a[i], y1), (a[i + 1], y1), (a[i + 1], y0))], 0.2, GLOW)
    for sg in (-1, 1):
        P.lathe(o + (sx * 0.36 * sg + fx * 0.86 + UP * 5.75) * k, [(0.02, -0.24 * k), (0.2 * k, 0), (0.02, 0.24 * k)], 0x10202A, 8, 0.9)
        P.tube([o + (sx * sg * 0.9 + UP * 4.2) * k, o + (sx * sg * 1.7 + fx * 0.8 + UP * 3.9) * k, o + (sx * sg * 1.0 + fx * 1.9 + UP * 4.5) * k], [0.4 * k, 0.36 * k, 0.14 * k], col, 7, 0.2, GLOW)
    P.lathe(o + (fx * 0.95 + UP * 5.25) * k, [(0.02, -0.26 * k), (0.17 * k, 0), (0.02, 0.26 * k)], 0x10202A, 8, 0.9)


for r_, y, n_, rate, up in ((25, 21.4, 6, 0.32, 0.0), (15, 31.0, 5, -0.4, 0.0)):                                                        # the waltz: one ring round the floor, another in the air
    if r_ == 25:                                                                                                          # the floor ring keeps off the road, each pair turning where it stands
        for sd in (-1, 1):
            for dz in (-20, 2, 24):
                with P.part(V(240 + sd * 22, 21.2, -141 + dz), args=(0.9 * sd, 0, 0, 0)):
                    ghost(V(0, 0, 1.6), 1.25, math.pi, 0xFFB8D8, True), ghost(V(0, 0, -1.6), 1.25, 0, 0x9AD8FF)
        continue
    with P.part(V(240, y, -141), args=(rate, 0, 0, 0)):
        for k in range(n_):
            a = k * 2 * math.pi / n_
            ghost(V(math.cos(a) * r_, 0, math.sin(a) * r_), 1.2, math.atan2(-math.sin(a), math.cos(a)) * 1.0, (SPOOK, 0xFFB8D8, 0xC8B8FF)[k % 3], k % 2 == 0)
for x in (BR[0] + 3, BR[1] - 3):                                                                                                  # pillars, tall windows
    for z in np.arange(-166, -104, 15):
        P.lathe(V(x, 20.8, z), [(1.7, 0), (1.7, 1), (1.1, 1.4), (1.0, 19), (1.7, 20.4), (1.7, 21)], 0xD8D4C8, 14, 0.4), arch(V(x, 41.8, z), V(240, 41.8, z), 7.4, 0.4, GOLD, 6)
        if z < -110:
            sd = 1 if x < 240 else -1
            lancet(V(x - sd * 2.2, 24, z + 7.5), ez, ex * sd, 3.6, 17, 0x4AB0C0, rough=0.4)
o = V(208, 20.8, -161)                                                                                                                       # an organ that nobody is playing
P.m.box(o + UP * 3, (4, 3, 4), WOODC, rough=0.4)
for k in range(9):
    h = 7 + 5 * math.sin(k / 8 * math.pi)
    P.tube([o + V(-1.6, 6, -4 + k), o + V(-1.6, 6 + h, -4 + k)], 0.46, GOLD, 10, 0.3)
# Its front is a face
F = -ex
for sg in (-1, 1):
    e = V(HW - 0.7, 31, sg * 15)
    pts = [(-6.4, 0.6 * 1), (0.5, -2.4), (6.0, -0.4), (5.6, 3.8), (0, 5.2), (-6.6, 6.6 * 0 + 2.2)]                             # eyes, slanting in
    f = [e + ez * -sg * x * -1 + UP * (y + (0.32 * x if True else 0)) + F * 0.2 for x, y in pts]
    quad(f, F, AMBER, 0.95, GLOW)
    for a, b in zip(f, f[1:] + f[:1]):
        P.beam(a + F * 0.1, b + F * 0.1, (0.6, 0.5), 0x20242E, up=F)
    P.beam(e + ez * sg * 0.5 + UP * -2 + F * 0.4, e + ez * sg * 0.5 + UP * 5 + F * 0.4, 0.3, 0x20242E, up=F), P.beam(f[0] + UP * 1 + F * .2, f[3] - UP * 2 + F * .2, 0.25, 0x20242E, up=F)
    P.beam(e + ez * -sg * 8 + UP * 2.4 + F * 1.2, e + ez * sg * 8.6 + UP * 9.0 + F * 1.2, (1.0, 1.1), SLATE, 0.6)                                          # brows
    P.lathe(V(HW - 0.9, 21, sg * 25), [(0.02, 0), (0.02, 0)], TRIM, 3)
P.m.face([V(HW - 0.8, 29, 2.4), V(HW - 0.8, 29, -2.4), V(HW - 0.8, 25, 0)][::1], 0x20242E, 0.9), P.m.face([V(HW - 0.8, 29, 2.4), V(HW - 0.8, 29, -2.4), V(HW - 0.8, 25, 0)][::-1], 0x20242E, 0.9)
surround(door, 0, 1.4, -1.0)
for sg in (-1, 1):
    P.m.box(V(HW - 6, FL + 4.5, sg * 16.2), (6, 6.5, 0.6), DARKW, V(math.cos(0.5), 0, sg * math.sin(0.5) * 1.0), np.cross(V(math.cos(0.5), 0, sg * math.sin(0.5)), UP), rough=0.6)   # its doors, thrown open
for k in range(7):                                                                                                                                 # teeth
    z = -9 + k * 3
    y = FL + float(pointed(z)) - 0.4
    P.lathe(V(HW - 1.4, y - 2.8, z), [(0.03, 0), (0.55, 1.4), (0.85, 3.2)], 0xE8E4D0, 7, 0.5)
P.lamp(V(HW - 12, 24, 0), AMBER, 2.4e6, 40)
for x0, x1, z, sg, y, h in ((118, 206, HS, 1, 13, 12), (118, 206, HN, -1, 13, 12), (118, 272, HS, 1, 30, 10), (118, 206, HN, -1, 30, 10)):              # lit windows down its sides
    for k, x in enumerate(np.arange(x0 + 5, x1 - 3, 11)):
        lancet(V(x, y, z + sg * 0.8), ex, ez * sg, 2.4, h, AMBER if (k * 7 + y) % 5 else 0x3A4A6A)
for x, sg in ((HE, 1), (LB[1], 1), (LB[0], -1), (BR[1], 1), (BR[0], -1)):
    zs = {HE: (-20, 0, 20), LB[1]: (-88, -72, -56, -42), LB[0]: (-88, -72, -56, -42), BR[1]: (-160, -146, -132, -118), BR[0]: (-160, -146, -132, -118)}[x]
    for k, z in enumerate(zs):
        lancet(V(x + sg * 0.8, 24, z), ez, ex * sg, 2.6, 13, AMBER if k % 3 else 0x8AE8D0)
        P.m.box(V(x + sg * 1.6, 18, z + 7), (1.6, 11, 1.1), TRIM, rough=0.8), P.m.box(V(x + sg * 1.2, 32, z + 7), (1.0, 4, 1.0), TRIM, rough=0.8)
                                                                         # the great window it lets out of
P.lathe(V(240, 42, BR[2] - 0.8), [(0.02, 0)] * 2, TRIM, 3)
se = P.L.s[np.argmin(np.hypot(L.pos[:, 0] - 240, L.pos[:, 2] - BR[2]))]
surround(se, 3.0)
P.cog(V(240, 55, BR[2] - 0.8), -ez, 7, 40, 0.5, 0x4AB0C0, tooth=0.0), P.cog(V(240, 55, BR[2] - 1.1), -ez, 7.6, 12, 0.6, TRIM, 6.6, 12, tooth=0.05)


def turret(x, z, r, y, h, roof, lit=True, lean=0.0):
    o = V(x, y, z)
    P.lathe(o, [(r, 0), (r, h), (r * 1.3, h + 2), (r * 1.3, h + 3.4), (r * 1.1, h + 3.4)], [STONE, TRIM, TRIM, STONE], 10, 0.8)
    pts = [(r * 1.55, h + 3.0), (r * 0.95, h + 3 + roof * 0.25), (r * 0.5, h + 3 + roof * 0.6), (0.12, h + 3 + roof)]
    P.lathe(o, pts, SLATE, 10, 0.6), P.tube([o + UP * (h + 2 + roof), o + UP * (h + 7 + roof)], 0.2, 0x20242E, 5)
    for k in range(5):
        a = k * 2 * math.pi / 5 + math.pi / 10 * 3
        d = V(math.cos(a), 0, math.sin(a))
        for yy in np.arange(max(6, h - 10 - 14 * (h > 30)), h - 6, 14):
            lancet(o + d * r * 0.97 + UP * yy, np.cross(UP, d), d, r * 0.2, 6.5, AMBER if lit else 0x8AE8D0, deep=0.22, lead=False)


turret(HW + 2, HN - 7, 7.5, 6, 50, 24), turret(HW + 2, HS + 7, 7.5, 6, 42, 20), turret(HE + 4, HS + 4, 6.5, 6, 52, 22, False), turret(200, -39.5, 6, 6, 60, 26), turret(285, -101, 6, 5, 56, 24, False), turret(196, -175, 6.5, 3, 58, 26), turret(284, -175, 6.5, 3, 50, 22)
for x, z, h in ((150, 14, 26), (190, -14, 28), (230, 16, 27), (222, -70, 24)):
    P.m.box(V(x, TOP + h / 2, z), (2.2, h / 2, 1.6), 0x6A4A4A, rough=0.9), P.m.box(V(x, TOP + h, z), (2.7, 0.6, 2.1), TRIM), P.m.box(V(x, TOP + h + 1.4, z), (0.7, 1.2, 0.7), 0x9A5A46)

# ---- the avenue ----------------------------------------------------------------------------------------------------------
GATE = 78.0
for sg in (-1, 1):                                                                                                                 # gates, with something sitting on each post
    p = V(GATE, 7.6, sg * 14)
    P.m.box(p + UP * 5, (1.9, 5.4, 1.9), STONE, rough=0.9), P.m.box(p + UP * 10.6, (2.4, 0.5, 2.4), TRIM), P.m.box(p + UP * 0.6, (2.3, 0.9, 2.3), TRIM)
    garg = lambda x, y, z: smin(smin(d_egg(x, y - 1.8, z, (1.3, 1.7, 1.4)), d_ball(x, y - 3.9, z - 0.9, 1.0), 0.5), smin(d_path(np.abs(x), y, z, [(0.6, 2.8, -0.6), (2.6, 5.0, -1.6), (3.4, 2.6, -1.9)], [0.5, 0.35, 0.12]), d_path(np.abs(x), y, z, [(0.5, 4.6, 0.8), (0.9, 5.6, 0.5)], [0.35, 0.08]), 0.3), 0.4)
    P.sculpt(p + UP * 11, (-4, -0.5, -3), (4, 6.5, 3), garg, 0x7A8A98, math.atan2(-1, 0), 0.3)
    for q in (-0.38, 0.38):
        P.lathe(p + V(-1.85, 15.1, q), [(0.02, -0.2), (0.2, 0), (0.02, 0.2)], 0x8AFFC0, 6, 0.95, GLOW)
    a = 0.9
    d = V(-math.cos(a), 0, sg * math.sin(a)) * -1
    for k in range(11):
        o = p + V(0.6, 0, -sg * 1.6) + d * k * 1.0
        P.tube([o, o + UP * (7.4 + 2.2 * math.sin(k / 10 * math.pi))], 0.14, 0x20242E, 5, 0.5), P.lathe(o + UP * (7.4 + 2.2 * math.sin(k / 10 * math.pi)), [(0.3, 0), (0.02, 1.0)], GOLD, 5, 0.4)
    for y in (1.0, 5.6):
        P.beam(p + V(0.6, y, -sg * 1.6), p + V(0.6, y, -sg * 1.6) + d * 10, 0.2, 0x20242E)


def gnarl(p, h, seed, lean=(0, 0), col=0x4A4450, leaves=None):
    """An old bare tree with a mind of its own."""
    rr = random.Random(seed)

    def limb(a, d, ln, r, deep):
        pts, rad = [a], [r]
        for k in range(4):
            d = norm(d + V(rr.gauss(0, 0.32), rr.gauss(0.06, 0.2), rr.gauss(0, 0.32)))
            pts.append(pts[-1] + d * ln / 4), rad.append(r * (1 - 0.17 * (k + 1)))
        P.tube(pts, rad, col, 8 if deep == 0 else 5, 0.95)
        if deep < 2:
            for k in range(4 if deep == 0 else 3):
                j = 4 if k < 2 else 2 + k % 2
                a_ = rr.uniform(0, 6.28)
                limb(pts[j], norm(d * 0.7 + V(math.cos(a_), rr.uniform(0.05, 0.6), math.sin(a_))), ln * rr.uniform(0.55, 0.8), rad[j] * 0.72, deep + 1)
    limb(p - UP, norm(V(lean[0], 1, lean[1])), h * 0.5, h * 0.075, 0)
    for k in range(5):
        a_ = k * 1.257 + rr.uniform(-0.3, 0.3)
        d = V(math.cos(a_), 0, math.sin(a_))
        P.tube([p + UP * h * 0.12, p + d * h * 0.1 + UP * 0.4, p + d * h * 0.2 - UP * 0.8], [h * 0.05, h * 0.035, h * 0.012], col, 6, 0.95)


for k, x in enumerate(np.arange(-84, 72, 26)):                                                                       # old trees leaning over the avenue
    for sg in (-1, 1):
        z = sg * R.uniform(17, 20)
        if not (sg < 0 and -34 < x < 34):
            gnarl(V(x, P.y(x, z), z), R.uniform(19, 25), k * 2 + sg, (R.uniform(-0.1, 0.1), -sg * 0.32))
for x in np.arange(-97, 74, 26):
    for sg in (-1, 1):
        P.put('lamp', L.len - 70 + 0 * x, 0) if False else None
        q = V(x, 7.8, sg * 12.4)
        P.tube([q, q + UP * 6, q + UP * 7.2 - ez * sg * 1.6], [0.24, 0.18, 0.12], 0x20242E, 7, 0.5), P.lathe(q + UP * 5.9 - ez * sg * 1.7, [(0.1, -0.3), (0.55, 0), (0.7, 1.1), (0.15, 1.6)], 0x8AFFD0, 8, 0.95, GLOW)
for sd, s_ in ((-1, L.len - 30), (-1, L.len - 12), (-1, 8), (-1, 26)):                                                             # a crowd of ghosts
    for row in range(3):
        for k in range(4):
            q, t, r = P.edge(s_ + k * 3.6 + row * 1.5, -1, 3.0 + row * 3.0, 0.4 + row * 1.6)
            ghost(q, R.uniform(0.55, 0.75), math.atan2(r[0], r[2]), R.choice((SPOOK, 0xFFB8D8, 0xC8B8FF, 0xFFE8A8)))

# ---- the wraith in the lake -----------------------------------------------------------------------------------------------------
Wc = V(290, 0, -398)


def wraith(x, y, z):
    d = d_path(x, y, z, [(0, -4, -4), (0, 16, -2), (0, 34, 0), (0, 46, 1)], [17, 12.5, 10, 8.5])
    d = d + 1.5 * np.sin(np.arctan2(x, z) * 9 + y * 0.12) * smooth(44, 10, y)
    hood = smin(d_egg(x, y - 56, z - 2, (10.5, 12, 10)), d_path(x, y, z, [(0, 64, -2), (0, 72, -8), (0, 72, -15)], [5, 3, 0.8]), 3.0)
    d = smin(d, hood, 5.0)
    d = np.maximum(d, -d_egg(x, y - 55, z - 11.5, (7.0, 8.6, 7.5)))
    for sg in (-1, 1):
        arm = d_path(x * sg, y, z, [(7, 45, 1), (22, 40, 8), (31, 52 if sg > 0 else 38, 20)], [6.5, 6.0, 7.2])
        arm = np.maximum(arm, -d_path(x * sg, y, z, [(28, 49 if sg > 0 else 38, 16), (34, 55 if sg > 0 else 38, 25)], [2.5, 6.0]))
        d = smin(d, arm, 3.5)
        h = V(33, 55 if sg > 0 else 38, 23)
        d = np.minimum(d, d_egg(x * sg - h[0], y - h[1], z - h[2], (2.7, 3.2, 1.8)))
        for k in range(4):
            a = -0.6 + k * 0.4
            tip = h + V(math.sin(a) * 6, math.cos(a) * 6 * (1 if sg > 0 else 0.4) , 5 + (0 if sg > 0 else 3))
            d = np.minimum(d, d_path(x * sg, y, z, [tuple(h), tuple(h + (tip - h) * 0.55 + V(0, 1, 0)), tuple(tip)], [1.1, 0.85, 0.2]))
    return d + 1.2 * (fbm(x, y * 0.4, z, 0.16, 3, 4) - 0.5)


def wraith_col(p, n):
    y = p[:, 1]
    k = np.clip(y / 62, 0, 1)[:, None]
    out = rgb(0x123E68) * (1 - k) + rgb(0x7AF0D0) * k
    fold = (0.5 + 0.5 * np.sin(np.arctan2(p[:, 0], p[:, 2]) * 9 + y * 0.12))[:, None] * smooth(50, 30, y)[:, None]
    out = out * (0.5 + 0.5 * fold + 0.5 * smooth(30, 50, y)[:, None])
    in_ = (np.hypot(p[:, 0] / 7.4, (y - 55) / 9) < 1) & (p[:, 2] > 1)
    out[in_] = rgb(0x06141C)
    return out


f_ = norm(V(240, 0, -200) - Wc)
yw = math.atan2(f_[0], f_[2])
with P.part(Wc - UP * 3, yaw=yw, move=1, args=(0.35, 0, 0, 0)):
    P.sculpt((0, 0, 0), (-48, -6, -22), (48, 78, 36), wraith, wraith_col, 0, 1.0, 0.14, GLOW, 0.015)
    for sg in (-1, 1):
        P.sculpt((sg * 3.0, 57, 9.4), (-3, -3, -3), (3, 3, 3), lambda x, y, z, sg=sg: d_egg(x, y - 0.35 * x * sg, z, (2.1, 1.25, 1.0)), 0xFFF0A0, 0, 0.4, 1.0, GLOW)
P.lamp(Wc + f_ * 30 + UP * 40, 0x6AFFD8, 1.4e7, 110)
for k in range(7):                                                                                                          # reeds of drowned trees standing in the lake
    a, r_ = R.uniform(0, 6.28), R.uniform(30, 62)
    x, z = 268 + r_ * 1.2 * math.cos(a), -262 + r_ * math.sin(a)
    if np.hypot(L.pos[:, 0] - x, L.pos[:, 2] - z).min() > 24:
        gnarl(V(x, -1.5, z), R.uniform(11, 16), 90 + k, (R.uniform(-0.5, 0.5), 0), 0x3A3E48)
for s_, sd in ((launch - 2, -1), (launch - 2, 1)):
    q, t, r = P.edge(s_, sd, 0.6)
    P.lathe(q - UP * 2, [(1.2, 0), (1.2, 4), (0.5, 4.4), (0.5, 6)], TRIM, 10), P.lathe(q + UP * 4, [(0.2, 0), (0.9, 0.7), (0.8, 1.6), (0.05, 3.2)], SPOOK, 10, 0.95, GLOW)

# ---- the giant's hand ---------------------------------------------------------------------------------------------------------------
BONE = 0xFFF0CC
h0 = S['hand'][0] + 6


def bone(a, b, r):
    """One joint: thin in the middle, knuckled at the ends."""
    P.tube([mix(a, b, k) for k in (0, 0.12, 0.5, 0.88, 1)], [r * 0.9, r * 1.25, r * 0.72, r * 1.2, r * 0.8], BONE, 12, 0.75)


for k, (ds, hi, wide) in enumerate(((0, 17, 1.0), (15, 21, 1.1), (30, 22, 1.1), (45, 19, 1.0))):                                              # four fingers clutching across the road
    a, t, r = P.edge(h0 + ds, 1, 5.5, -3)
    b, _, _ = P.edge(h0 + ds + 5, -1, 4.0, -1)
    top = hi
    pts = [a, a + UP * top * 0.7 + r * 3.4, mix(a, b, 0.36) + UP * (top + 3), mix(a, b, 0.78) + UP * (top * 0.82 + 3), b + UP * 0.6]
    for p0, p1, rr_ in zip(pts, pts[1:], (2.6, 2.3, 2.0, 1.7)):
        bone(p0, p1, rr_ * wide)
    d = norm(pts[-1] - pts[-2])
    P.tube([pts[-1] - d * 1.0, pts[-1] + d * 2.6], [1.7, 0.15], 0x8A8468, 10, 0.5)
    P.post(a, 3.2), P.post(b, 2.4)
q, t, r = P.edge(h0 + 62, 1, 9, 0)
q[1] = P.y(q[0], q[2]) - 2
e = q + t * 9 + UP * 13 - r * 3
bone(q, e, 2.8), bone(e, e + t * 5 + UP * 11 - r * 6, 2.3), P.tube([e + t * 5 + UP * 11 - r * 6, e + t * 5.6 + UP * 14.5 - r * 7.6], [1.6, 0.2], 0x8A8468, 10, 0.5)
q, t, r = P.edge(h0 + 24, 1, 14, 0)
q[1] = P.y(q[0], q[2])
P.sculpt(q, (-26, -6, -12), (26, 10, 12), lambda x, y, z: d_egg(x, y + 1, z, (22, 6.5, 8)) + 1.6 * (fbm(x, y, z, 0.15, 3, 6) - 0.5) + 0.8 * np.sin(x * 0.55), BONE, math.atan2(-t[2], t[0]), 0.9, 0.85)
P.tube([q + r * 3 + UP * 1.2 - t * 13, q + r * 3.4 + UP * 1.6, q + r * 3 + UP * 1.2 + t * 13], 0.5, GOLD, 8, 0.3)
gem, _, _ = P.edge(h0 + 15, 1, 8.4, 11)
P.cog(gem - r * 3.0, UP, 3.6, 20, 1.6, GOLD, 2.3, tooth=0.0), P.lathe(gem + r * 1.6, [(0.05, -2), (1.7, -0.4), (1.7, 0.6), (0.05, 2.2)], 0xFF4A6A, 6, 0.5, GLOW)

# ---- the bog: planks on posts, and lights to lead you off them -----------------------------------------------------------------------------
P.fence(plank, 0, [(-0.7, 0.12, 0.35, 0x5A4638)])
for s_ in np.arange(plank[0], plank[1], 9):
    for sd in (-1, 1):
        q, t, r = P.edge(s_ + sd * 2, sd, 0.9)
        h = R.uniform(1.6, 3.2)
        P.tube([q - UP * 6, q + UP * h], 0.36, 0x524238, 7, 0.95)
        if R.random() < 0.4:
            P.tube([q + UP * h, q + UP * (h + 3) - r * sd * 1.0], [0.18, 0.12], 0x524238, 5), P.lathe(q + UP * (h + 1.8) - r * sd * 1.0, [(0.1, 0), (0.5, 0.3), (0.45, 1.0), (0.05, 1.3)], 0xFFC860, 7, 0.95, GLOW)
for k in range(46):
    s_ = R.uniform(S['hand'][0] + 70, S['stones'][0] + 10)
    sd = R.choice((-1, 1))
    q, t, r = P.edge(s_, sd, R.uniform(6, 46))
    q[1] = max(P.y(q[0], q[2]), 0) + R.uniform(1.5, 5)
    with P.part(q, move=1, args=(R.uniform(0.5, 1.1), 0, 0, 0)) if False else contextlib.nullcontext():
        P.lathe(q, [(0.05, -0.5), (0.5, 0), (0.05, 1.3)], (SPOOK, 0x8AFFA0, 0x8AD8FF)[k % 3], 8, 1.0, GLOW)

# ---- the stone circle -------------------------------------------------------------------------------------------------------------------------
s0 = S['stones'][0] + 76
q, t, r = P.spot(s0)
P.island(s0, 0, 3.6)
gy = q[1]
P.lathe(q - UP * 0.6, [(4.2, 0), (4.0, 1.4), (3.3, 1.6)], STONE, 14, 0.9)
P.m.box(q + UP * 2.4, (3.0, 0.55, 1.7), TRIM, t, r, 0.9), P.m.box(q + UP * 1.4, (1.6, 0.8, 1.0), STONE, t, r, 0.9)
P.lathe(q + UP * 2.9, [(1.3, 0), (1.6, 1.2), (0.9, 3.0), (0.4, 5.0), (0.05, 7.5)], [0x3AFFA0, 0x5AFFB8, 0x9AFFD8, 0xD8FFF0], 9, 0.75, GLOW), P.lamp(q + UP * 8, 0x5AFFB0, 5e6, 46)


def monolith(p, yaw, w, h, d, lean=0.0, rune=True):
    u, v = V(math.cos(yaw), 0, -math.sin(yaw)), V(math.sin(yaw), 0, math.cos(yaw))
    sd = R.randint(0, 99)
    P.sculpt(p, (-w - 1, -2, -d - 1), (w + 1, h + 1, d + 1), lambda x, y, z: d_box(x + lean * y, y - h / 2, z, (w * (1 - 0.12 * smooth(0, h, y)), h / 2, d), 0.7) + 0.9 * (fbm(x + sd, y, z, 0.3, 3, 7) - 0.5), lambda a, n: tint_moss(a, n), yaw, 0.62, 0.95)
    if rune:
        for k in range(3):
            o = p + UP * (h * (0.38 + 0.17 * k)) + v * (d + 0.28) - u * lean * h * (0.38 + 0.17 * k)
            for a, b in ([((-0.7, -0.8), (0, 0.9)), ((0, 0.9), (0.7, -0.8))], [((0, -1), (0, 1)), ((0, 0.3), (0.8, 0.9)), ((0, -0.3), (-0.8, 0.3))], [((-0.7, 0.7), (0.7, -0.7)), ((-0.7, -0.7), (0.7, 0.7))])[(k + sd) % 3]:
                P.beam(o + u * a[0] + UP * a[1], o + u * b[0] + UP * b[1], (0.16, 0.1), 0x5AFFB0, 0.9, GLOW, up=v)


def tint_moss(p, n):
    k = np.clip(n[:, 1] * 1.4 - 0.1, 0, 1)[:, None] * 0.8
    return rgb(0x74808E) * (1 - k) + rgb(0x5E8458) * k


CC = q
ring = []
for k in range(22):
    a = k * 2 * math.pi / 22
    p = CC + V(math.cos(a) * 37, 0, math.sin(a) * 37)
    if np.hypot(L.pos[:, 0] - p[0], L.pos[:, 2] - p[2]).min() < 17.5:
        ring.append(None)
        continue
    p[1] = P.y(p[0], p[2]) - 0.6
    yaw = math.atan2(CC[0] - p[0], CC[2] - p[2])
    h = R.uniform(12, 17)
    monolith(p, yaw, 2.6, h, 1.5, R.uniform(-0.05, 0.05))
    ring.append((p, h))
for s_ in (s0 - 34, s0 + 34):                                                                                                                         # and two great gates of three stones, that the road goes under
    q, t, r = P.spot(s_)
    i = P.i(s_)
    w = L.wr[i] + 3
    yaw = math.atan2(-t[0], -t[2])
    for sd in (-1, 1):
        p = q + r * sd * w
        p[1] = P.y(p[0], p[2]) - 0.8
        monolith(p, yaw, 2.4, q[1] + 15.5 - p[1], 2.0)
        P.post(p, 2.6)
    P.sculpt(q + UP * 17.2, (-w - 6, -3, -4), (w + 6, 3, 4), lambda x, y, z, w=w: d_box(x, y, z, (w + 3.6, 1.9, 2.3), 0.7) + 1.0 * (fbm(x, y, z, 0.25, 3, 12) - 0.5), tint_moss, yaw, 0.7, 0.95)

# ---- the abbey -------------------------------------------------------------------------------------------------------------------------------------
Az, Ay = -172.0, 15.7
xs = np.arange(-121, -55, 13.0)
OLD = 0x8A96A2
for x0, x1, z0, z1 in ((-127, -47, Az - 27, Az + 27),):
    for i in range(int((x1 - x0) / 5)):                                                                                                 # paving, half lost in the grass
        for j in range(11):
            x, z = x0 + i * 5, z0 + j * 5
            if abs(z + 2.5 - Az) > 11 and R.random() < 0.7:
                P.m.box(V(x + 2.5, P.y(x + 2.5, z + 2.5) + 0.05, z + 2.5), (2.35, 0.18, 2.35), tint(OLD, 0x5E8458, R.uniform(0, 0.5)), rough=0.95)
hts = {}
for sg in (-1, 1):
    for k, x in enumerate(xs):
        z = Az + sg * 14.6
        h = 17.0 if (k, sg) not in ((2, 1), (4, -1)) else R.uniform(6, 9)
        hts[k, sg] = h
        p = V(x, P.y(x, z) - 0.8, z)
        P.lathe(p, [(2.0, 0), (2.0, 1.6), (1.25, 2.2), (1.15, h - 2)] + ([(1.9, h - 0.6), (1.9, h + 0.6)] if h > 15 else [(1.0, h), (0.1, h + 0.8)]), OLD, 8, 0.9), P.post(p + UP, 1.9)
        for a in range(4):
            d = V(math.cos(a * math.pi / 2 + 0.78), 0, math.sin(a * math.pi / 2 + 0.78))
            P.tube([p + d * 1.35 + UP * 1.6, p + d * 1.3 + UP * (h - 1.6)], 0.32, tint(OLD, 0xFFFFFF, 0.12), 6, 0.9)
        zo = Az + sg * 27                                                                                                                                     # aisle wall, with a buttress
        ho = R.uniform(8, 19)
        P.m.box(V(x, P.y(x, zo) + ho / 2 - 1, zo), (1.0, ho / 2 + 1, 2.0), OLD, rough=0.9)
        if h > 15 and ho > 9:
            P.tube([V(x, Ay + ho * 0.7, zo), V(x, Ay + 15, Az + sg * 21), V(x, Ay + 17.4, z)], [0.9, 0.8, 0.9], OLD, 6, 0.9)
    for k in range(len(xs) - 1):
        if hts[k, sg] > 15 and hts[k + 1, sg] > 15:
            a, b = V(xs[k], Ay + 16, Az + sg * 14.6), V(xs[k + 1], Ay + 16, Az + sg * 14.6)
            arch(a, b, 7.5, 0.8, OLD, 7)
            P.m.box((a + b) / 2 + UP * 9.6, (6.5, 1.0, 0.9), OLD, rough=0.9)
            if R.random() < 0.7:
                P.m.box((a + b) / 2 + UP * 12.5 - ex * 3, (2.6, 2.4, 0.8), OLD, rough=0.9)
        zo = Az + sg * 27
        h = R.uniform(3, 7)
        P.m.box(V(xs[k] + 6.5, P.y(xs[k] + 6.5, zo) + h / 2 - 1, zo), (5.6, h / 2 + 1, 0.9), tint(OLD, 0x5E8458, 0.2), rough=0.95)
for k, x in enumerate(xs):                                                                                                                                             # ribs that still cross the nave
    if hts[k, -1] > 15 and hts[k, 1] > 15:
        arch(V(x, Ay + 16.4, Az - 14.6), V(x, Ay + 16.4, Az + 14.6), 12, 0.85, tint(OLD, 0xFFFFFF, 0.1), 8, 9)
way2 = on('abbey', -10, 20)
for x, hh, n in ((-129.0, 30, -1), (-47.0, 36, 1)):                                                                                              # its two ends still stand
    for d in (-1, 1):
        for z0, z1, y1 in ((-17, 17, hh), (-27, -17, hh * 0.45), (17, 27, hh * 0.62)):
            q = [V(x + d * 1.1, Ay - 4, Az + z0), V(x + d * 1.1, Ay - 4, Az + z1), V(x + d * 1.1, Ay + y1, Az + z1), V(x + d * 1.1, Ay + y1, Az + z0)]
            if np.cross(q[1] - q[0], q[3] - q[0])[0] * d < 0:
                q = [q[1], q[0], q[3], q[2]]
            P.wall(q, ez, way=way2, w=(1, 0, 0), wide=1.4, high=pointed, cell=0.35)
            P.m.box(V(x, Ay + y1, Az + (z0 + z1) / 2), (1.4, 0.5, (z1 - z0) / 2 + 0.4), tint(OLD, 0xFFFFFF, 0.15), rough=0.9)
        for sg in (-1, 1):
            quad([V(x + d * 1.1, Ay + hh, Az - 17), V(x + d * 1.1, Ay + hh, Az + 17), V(x + d * 1.1, Ay + hh + 17, Az)], ex * d, OLD, 0.9)
    for sg in (-1, 1):
        P.beam(V(x, Ay + hh, Az + sg * 17.6), V(x, Ay + hh + 17.6, Az), (1.7, 0.9), tint(OLD, 0xFFFFFF, 0.15))
        P.lathe(V(x, Ay + hh, Az + sg * 17), [(1.6, 0), (1.6, 4), (0.1, 11)], OLD, 8, 0.9)
        P.m.box(V(x, Ay + hh / 2 - 2, Az + sg * 17), (2.2, hh / 2 + 2, 1.6), OLD, rough=0.9)
    surround(P.L.s[np.argmin(np.hypot(L.pos[:, 0] - x, L.pos[:, 2] - Az))], 0, 1.5)
    o = V(x, Ay + hh * 0.5 + 12.5, Az)                                                                                                                                                 # a rose window, glass and all
    for d in (-1, 1):
        for k in range(12):
            a0, a1 = k * math.pi / 6, (k + 1) * math.pi / 6
            w = lambda r_, a, d=d: o + V(d * 1.25, math.sin(a) * r_, math.cos(a) * r_)
            quad([w(2.4, a0), w(6.6, a0), w(7.2, (a0 + a1) / 2), w(6.6, a1), w(2.4, a1)], ex * d, (0xFF5A7A, 0x4A9AFF, 0xFFC24A, 0x6AE8A8)[k % 4], 0.8, GLOW)
        P.cog(o + V(d * 1.2, 0, 0), ex * d, 2.4, 20, 0.2, 0xFFF0C0, tooth=0.0)
        P.cog(o + V(d * 1.3, 0, 0), ex * d, 7.8, 12, 0.5, TRIM, 6.9, 12, 0.04)
P.lamp(V(-75, Ay + 16, Az), 0xFFC8A0, 3e6, 50), P.lamp(V(-105, Ay + 16, Az), 0xA8C8FF, 3e6, 50)
tx, tz = -87.0, -222.0                                                                                                                     # the bell tower beside it, its bell still going
ty = P.y(tx, tz)
for sx in (-1, 1):
    for sz in (-1, 1):
        P.m.box(V(tx + sx * 6, ty + 24, tz + sz * 6), (1.6, 26, 1.6), OLD, rough=0.9), P.lathe(V(tx + sx * 6, ty + 50, tz + sz * 6), [(1.7, 0), (0.1, 8)], SLATE, 6)
P.m.box(V(tx, ty + 15, tz), (6, 17, 6), tint(OLD, 0, 0.1), rough=0.9), P.m.box(V(tx, ty + 47, tz), (7.4, 1.4, 7.4), TRIM, rough=0.9), P.lathe(V(tx, ty + 48, tz), [(9, 0), (4, 11), (0.1, 24)], SLATE, 4, 0.6, yaw=math.pi / 4)
for a in range(4):
    d = V(math.cos(a * math.pi / 2), 0, math.sin(a * math.pi / 2))
    lancet(V(tx, ty + 12, tz) + d * 6.1, np.cross(UP, d), d, 2.0, 12, 0x8AE8D0)
with P.part(V(tx, ty + 45, tz), move=7, args=(0.5, 1.5, 0, 0)):
    P.lathe((0, 0, 0), [(0.3, 0), (1.4, -1), (2.0, -4.5), (3.4, -7.4), (3.2, -7.4), (0.1, -5)], GOLD, 18, 0.35), P.lathe((0, -8, 0), [(0.05, -0.7), (0.7, 0), (0.05, 0.7)], 0x3A3E48, 8)
c.taken.append((np.array([tx, tz]), np.array([1.0, 0]), np.array([0, 1.0]), 11, 11)), c.taken.append((np.array([-88, Az]), np.array([1.0, 0]), np.array([0, 1.0]), 46, 31))

# ---- the lane home: hedges of thorn that nearly meet -------------------------------------------------------------------------------------------------
for k, s_ in enumerate(np.arange(S['lane'][0] + 46, S['home'][0] + 20, 15)):
    sd = 1 if k % 2 else -1
    q, t, r = P.edge(s_, sd, 3.4)
    q[1] = P.y(q[0], q[2])
    gnarl(q, R.uniform(19, 26), 300 + k, (-r[0] * sd * 0.75, -r[2] * sd * 0.75), 0x4E4452)
for k in range(9):
    s_ = S['lane'][0] + 60 + k * 17
    q, t, r = P.edge(s_, -1 if k % 2 else 1, R.uniform(3, 6))
    q[1] = P.y(q[0], q[2])
    with P.part(q + UP * 2.5, yaw=R.uniform(0, 6), move=1, args=(R.uniform(0.6, 1.0), 0, 0, 0)):
        ghost(V(0, 0, 0), 0.9, 0, (SPOOK, 0xC8B8FF, 0xFFB8D8)[k % 3])
P.scatter(['deadtree'], 110, (-310, -470, 335, 80), lambda x, y, z: y > 1.4, size=(0.8, 1.7), clear=4)
P.scatter(['grave0', 'grave1', 'grave2'], 90, (-90, -160, 90, -26), lambda x, y, z: y > 1.4, size=(1.0, 1.5), clear=1.5)
P.scatter(['grave0', 'grave1', 'grave2'], 50, (-150, -225, 10, -130), lambda x, y, z: y > 1.4, size=(1.0, 1.5), clear=1.5)
pines = 0
for _ in range(700):
    x, z = R.uniform(-310, 335), R.uniform(-470, 82)
    if pines < 110 and np.hypot(L.pos[:, 0] - x, L.pos[:, 2] - z).min() > 30 and P.y(x, z) > 2 and c.fits(V(x, 0, z), ex, (3, 3)) and fbm(np.array(x), 0, np.array(z), 0.02, 3, 77) > 0.47:
        P.pine(x, z, R.uniform(14, 26), 0x2E4E4A, 0x4E7E68)
        pines += 1

# ---- what there is to do -----------------------------------------------------------------------------------------------------------------------------------
P.boxes(L.len + 60, -5.4, -1.8, 1.8, 5.4)
P.boxes(S['library'][0] + 18, -4.8, 0, 4.8)
P.boxes(S['hand'][0] + 30, -4.8, 0, 4.8)
P.boxes(S['stones'][0] + 22, -5, 0, 5)
P.boxes(S['stones'][0] + 128, -4.8, 0, 4.8)
P.boxes(S['abbey'][0] + 60, -4.8, 0, 4.8)
P.boxes(S['lane'][0] + 92, -4.6, 0, 4.6)
P.pads((door + 30, 0), (S['library'][0] + 52, 0), (launch - 34, 0), (S['shore'][0] + 40, -4.6), (S['hand'][0] + 60, 4.6), (S['stones'][0] + 100, 5), (S['abbey'][0] + 24, 0), (S['lane'][0] + 130, 4.4), (S['home'][0] + 44, 0))
P.zone('bog', (plank[0] + 26, plank[0] + 58), (0.35, 1.0), 0.6)
P.kick(plank[0] + 74, -4.4), P.kick(L.len - 100, 4.6, 2.4), P.kick(S['lane'][0] + 118, -4.4)
c.mark('mover', S['shore'][0] + 74, 0.6, 0.8), c.mark('mover', S['ball'][0] + 26, 0.6, 0.9), c.mark('mover', S['abbey'][0] + 82, 0.55, 0.8), c.mark('mover', S['lane'][0] + 150, 0.55, 0.9)
P.save(0)
