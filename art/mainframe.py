"""Mainframe: down the hall of servers, in through the screen and round somebody's desktop, off the end of a download into
a land made of cubes, through the trash, and once round the core.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from place import *

np.seterr(over='ignore')
P = Place('mainframe', [
    #  x     z     y    half  left   right
    (-30,     0, 30.0, 9.8,  11.,  11., 'hall'),
    (50,      0, 30.0, 9.8,  11.,  11.),
    (120,     0, 30.0, 9.6,  10.8, 10.8),
    (176,     3, 30.0, 9.6,  10.8, 10.8, 'desk'),
    (226,    20, 30.4, 9.6,  10.8, 10.8),
    (262,    60, 31.0, 9.6,  10.8, 10.8),
    (268,   112, 32.0, 9.6,  10.8, 10.8),
    (244,   160, 33.4, 9.6,  10.8, 10.8),
    (200,   190, 35.0, 9.4,  10.6, 10.6),
    (150,   200, 38.0, 9.2,  10.4, 10.4, 'load'),
    (90,    202, 44.0, 9.2,  10.4, 10.4),
    (34,    202, 50.0, 9.2,  10.4, 10.4),
    (-30,   202, 40.0, 9.2,  10.4, 10.4),
    (-88,   200, 29.0, 9.8,  11.2, 11.2, 'cubes'),
    (-138,  188, 28.0, 9.4,  10.6, 10.6),
    (-172,  152, 28.0, 9.4,  10.6, 10.6),
    (-172,  104, 27.0, 9.4,  10.6, 10.6),
    (-190,   58, 25.0, 9.2,  10.4, 10.4, 'trash'),
    (-202,   10, 22.0, 9.2,  10.4, 10.4),
    (-202,  -40, 20.0, 9.2,  10.4, 10.4),
    (-194,  -88, 20.0, 9.4,  10.6, 10.6, 'core'),
    (-162,  -134, 22.0, 9.4,  10.6, 10.6),
    (-108,  -154, 24.6, 9.4,  10.6, 10.6),
    (-54,   -138, 27.0, 9.4,  10.6, 10.6),
    (-34,   -98, 28.6, 9.4,  10.6, 10.6),
    (-52,   -62, 29.4, 9.4,  10.6, 10.6),
    (-92,   -52, 30.0, 9.4,  10.6, 10.6),
    (-132,  -46, 30.0, 9.4,  10.6, 10.6),
    (-154,  -22, 30.0, 9.4,  10.6, 10.6),
    (-136,    0, 30.0, 9.6,  10.8, 10.8),
    (-96,     0, 30.0, 9.8,  11.,  11.),
], ['circuit'], seed=31, zoom=1.0)
L, S, c, R, on = P.L, P.S, P.c, P.R, P.on
V = lambda x, y, z: np.array([x, y, z], float)
ex, ez = V(1, 0, 0), V(0, 0, 1)
WHITE, PALE, GREY, SLATE, BLUE, SKY, RED, YEL, GREEN, PINK, PURP, ORG = 0xF6FAFF, 0xD2E2F0, 0x93A8BE, 0x34465E, 0x2A7AF0, 0x4CC8FF, 0xF04A4A, 0xFFC62E, 0x3ACC68, 0xFF6AB0, 0x8A5AF0, 0xFF8A34
HUES = (BLUE, RED, YEL, GREEN, PINK, PURP, ORG, SKY)
P.deck((0, L.len))
P.flat(on('hall', -40, 0))
launch, land1 = S['cubes'][0] - 116, S['cubes'][0] - 4
P.flight(launch, land1, ((0.22, 4, 1.2), (0.5, -4, 1.8), (0.78, 2, 1.0)))
hall = (L.len - 84, L.len + S['desk'][0] - 26)
P.indoor((0, hall[1] - L.len), 0.85, 14), P.indoor((hall[0], L.len), 0.85, 14)
bin_ = (S['trash'][0] - 4, S['core'][0] - 14)
P.indoor(bin_, 0.75, 14)

# ---- the road ----------------------------------------------------------------------------------------------------
P.lay((1, on('desk', -20, 0), 3), (2, on('load', 4, 0), 3), (3, on('cubes', -6, -4), 3), (1, on('core', -4, 4), 4), soft=1)
P.walls()
glass = lambda a, b: ([(-0.2, 0.5, 0.26, WHITE, 0, 0.3), (0.5, 0.66, 0.2, a, GLOW, 0.4), (1.05, 1.2, 0.12, b, 0, 0.3)], (5, 1.2, 0.14, GREY))
for sp, a, b in (((S['hall'][0], S['desk'][0] - 20), SKY, WHITE), ((L.len - 100, L.len), SKY, WHITE), ((S['desk'][0] - 20, S['load'][0]), YEL, BLUE), ((S['load'][0], launch - 1), GREEN, WHITE), (bin_, SKY, BLUE), ((S['core'][0] - 14, L.len - 100), PINK, PURP)):
    P.fence(sp, 0, *glass(a, b))
P.curb((BLUE, WHITE), skip=((launch - 24, S['trash'][0]), (S['load'][0], launch)))
for sp, cl in (((0, S['desk'][0] - 20), BLUE), ((S['desk'][0] - 18, S['load'][0]), YEL), ((S['load'][0], launch - 14), GREEN), ((bin_[0], S['core'][0] - 14), SKY), ((S['core'][0] - 12, L.len - 1), PURP)):
    P.sides(sp, 0.7, 0.26, cl, 0.95)
for k, s_ in enumerate(np.arange(S['core'][0] + 4, L.len - 96, 7.0)):                                                 # what the core is sending out
    for j in range(5):
        if R.random() < 0.55:
            P.blot(s_ + R.uniform(-2, 2), -7 + j * 3.5, [(-0.7, -0.7), (0.7, -0.7), (0.7, 0.7), (-0.7, 0.7)] if j % 2 else [(-1.6, -0.35), (1.6, -0.35), (1.6, 0.35), (-1.6, 0.35)], HUES[(k + j) % 8], 0.75)
for sp in ((0, launch), (land1, L.len)):
    P.slab(sp, 1.6, WHITE, GREY, 0.7, 0.35, 0.35)
P.sky((0, launch), 13, 4), P.sky((launch, land1), 17, 6), P.sky((land1, L.len), 13, 4)


def both(g_, col, rough=0.5, code=0): P.m.face(g_, col, rough, code), P.m.face(g_[::-1], col, rough, code)


def ball(p, r, cols, sides=18, code=0, rough=0.4):
    a = np.linspace(-math.pi / 2, math.pi / 2, len(cols) + 1)
    P.lathe(p, [(max(r * math.cos(v), 0.01), r * math.sin(v)) for v in a], list(cols), sides, rough, code)


near_ = lambda x, z: np.hypot(L.pos[:, 0] - x, L.pos[:, 2] - z).min()

# ---- the floor of it all: a sheet of squared paper --------------------------------------------------------------------
for i in range(-9, 9):
    for j in range(-9, 9):
        x0, z0 = i * 120, j * 120
        P.m.face([V(x0, 0, z0), V(x0, 0, z0 + 120), V(x0 + 120, 0, z0 + 120), V(x0 + 120, 0, z0)], (0xE8F2FA, 0xDCEAF6)[(i + j) % 2], 0.8)
for i in range(-36, 37):
    w = 0.7 if i % 4 == 0 else 0.22
    a = i * 30
    P.m.box(V(a, 0.02, 0), (w, 0.03, 1080), 0x8CCBF2, rough=0.8), P.m.box(V(0, 0.03, a), (1080, 0.03, w), 0x8CCBF2, rough=0.8)
for s_ in np.arange(8, L.len - 6, 42):                                                                                  # and what holds up the road
    if launch - 6 < s_ < S['trash'][0]:
        continue
    q, t, r = P.spot(s_)
    h = q[1] - 1.6
    P.m.box(V(q[0], h / 2, q[2]), (2.2, h / 2, 2.2), WHITE, r, t, 0.4), P.m.box(V(q[0], 1.0, q[2]), (4, 1.0, 4), PALE, r, t, 0.4)
    for y in np.arange(4, h - 2, 4.5):
        P.m.box(V(q[0], y, q[2]), (2.25, 0.3, 2.25), HUES[int(s_ / 42 + y / 4.5) % 8], r, t, 0.6)

# ---- the hall ------------------------------------------------------------------------------------------------------------
x0, x1 = -112.0, 146.0
Y = 30.0


def rack(x, sd, h, kind):
    """One cabinet of machines, its front to the road."""
    z = sd * 23.5
    o = V(x, Y - 3, z)
    f = V(0, 0, -sd)
    P.m.box(o + UP * h / 2, (4.7, h / 2, 6), WHITE, rough=0.35), P.m.box(o + UP * h / 2 + f * 6.05, (4.0, h / 2 - 1.0, 0.1), SLATE, rough=0.2)
    cl = HUES[kind % 8]
    P.m.box(o + UP * (h - 0.4) + f * 6.1, (4.75, 0.45, 0.15), cl, rough=0.5)
    n = int((h - 2.4) / 2.0)
    for i in range(n):
        y = 1.8 + i * 2.0
        P.m.box(o + UP * y + f * 6.2, (3.7, 0.78, 0.16), (0x51677F, 0x455A72)[i % 2], rough=0.4)
        if (i + kind) % 4 == 3:                                                                                          # drives
            for j in range(6):
                P.m.box(o + V(-3.0 + j * 1.2, y, 0) + f * 6.4, (0.48, 0.6, 0.08), PALE, rough=0.4)
        else:
            for j in range(9):
                if R.random() < 0.75:
                    P.m.box(o + V(-3.2 + j * 0.55, y + 0.22 * (-1) ** j, 0) + f * 6.4, (0.15, 0.13, 0.06), R.choice((GREEN, GREEN, SKY, YEL, SKY)), rough=0.9, code=GLOW)
            P.m.box(o + V(2.8, y, 0) + f * 6.4, (0.55, 0.42, 0.08), cl, rough=0.6)
    if kind % 5 == 2:                                                                                                       # a fan in the door
        P.cog(o + UP * (h * 0.52) + f * 6.5, f, 3.5, 28, 0.5, WHITE, 0.86, 0, 0.0)
        P.cog(o + UP * (h * 0.52) + f * 6.35, f, 3.3, 24, 0.2, 0x22324A, tooth=0.0)
        with P.part(o + UP * (h * 0.52) + f * 6.7, move=2, args=(-sd * 5.0, 0, 0, 0)):
            P.tube([(0, 0, -0.3), (0, 0, 0.3)], 0.8, cl, 12)
            for k in range(5):
                a = k * 1.2566
                both([V(math.cos(a + d) * rr, math.sin(a + d) * rr, zz) for rr, d, zz in ((0.6, 0, 0.2), (3.0, 0.1, 0.25), (3.0, 0.75, -0.25), (0.6, 0.7, -0.2))], cl, 0.4)


for k, x in enumerate(np.arange(x0, x1, 10.4)):
    for sd in (-1, 1):
        rack(x, sd, (24, 21, 27)[(k + (sd > 0)) % 3], k * 3 + (sd > 0))
P.m.box(V((x0 + x1) / 2, Y - 3.4, 0), ((x1 - x0) / 2 + 6, 0.6, 31), PALE, rough=0.5)
for x in np.arange(x0 - 2, x1 + 3, 20.8):                                                                                  # ribs and lights overhead
    P.m.box(V(x, Y + 29, 0), (1.0, 1.0, 31), WHITE, rough=0.4)
    for sd in (-1, 1):
        P.m.box(V(x, Y + 13, sd * 30.6), (1.0, 17, 1.0), WHITE, rough=0.4)
    P.m.box(V(x, Y + 27.8, 0), (0.5, 0.25, 9), 0xE8FAFF, rough=1.0, code=GLOW)
for k in range(12):                                                                                                        # bundles of cable along the ceiling, dipping between the ribs
    zc = (-1 if k < 6 else 1) * (10.5 + (k % 6) * 1.25)
    pts = [V(x, Y + 26.2 - 1.6 * abs(math.sin((x - x0) / 20.8 * math.pi)) - 0.3 * (k % 3), zc) for x in np.arange(x0 - 2, x1 + 3, 5.2)]
    P.tube(pts, 0.52, HUES[k % 8], 7, 0.5)
for x in np.arange(x0 + 14, x1, 30):
    P.lamp(V(x, Y + 20, 0), 0xE8F6FF, 3.2e6, 40)
for s_, sd in ((L.len - 32, -1), (L.len - 8, 1), (16, -1)):
    pass

# ---- the screen ------------------------------------------------------------------------------------------------------------------
SX = S['desk'][0] - 14
q, t, r = P.spot(SX)
O = q
sc = lambda u, y, d: O + r * u + UP * y - t * d                                                                                 # across, up, towards whoever is coming
W_, H0, H1 = 40.0, -9.0, 44.0
for d0, col, w, lo, hi in ((0.0, 0xF4F0E4, W_ + 5, H0 - 5, H1 + 5),):
    P.m.box(sc(-(W_ + 3), 18, -2), (3.2, (hi - lo) / 2, 6), col, r, t, 0.5), P.m.box(sc(W_ + 3, 18, -2), (3.2, (hi - lo) / 2, 6), col, r, t, 0.5)
    P.m.box(sc(0, H1 + 3, -2), (W_ + 6, 3.2, 6), col, r, t, 0.5), P.m.box(sc(0, H0 - 5.4, -2), (W_ + 6, 5.6, 6), col, r, t, 0.5)
for a, b in (((-W_, H0), (-W_, H1)), ((W_, H0), (W_, H1)), ((-W_, H1), (W_, H1)), ((-W_, H0), (W_, H0))):
    P.beam(sc(*a, 4.2), sc(*b, 4.2), 0.9, 0xBDB6A2)
ball(sc(W_ - 4, H0 - 5.4, 4.2), 1.2, (GREEN,) * 5, 12, GLOW, 0.8)
for j in range(4):
    P.m.box(sc(W_ - 12 - j * 4, H0 - 5.4, 4.3), (1.2, 0.8, 0.4), 0xBDB6A2, r, t, 0.5)
for side_ in (0, 1):                                                                                                                    # the glass of it: squares of blue that break up towards the hole
    cell = 3.0
    for i in range(int(-W_ / cell), int(W_ / cell) + 1):
        for j in range(int(H0 / cell), int(H1 / cell) + 1):
            u, y = i * cell, j * cell + 1
            if abs(u) > W_ - 1 or y > H1 - 1 or y < H0 + 1:
                continue
            e = max((abs(u) - 13.5) / 7, (y - 16.5) / 7)
            if y > -3 and e < 1 and (e < 0.12 or R.random() > e):
                continue
            k = 0.5 + 0.5 * math.sin(i * 0.5 + j * 0.8)
            g_ = [sc(u - 1.42, y - 1.42, 1.5), sc(u + 1.42, y - 1.42, 1.5), sc(u + 1.42, y + 1.42, 1.5), sc(u - 1.42, y + 1.42, 1.5)]
            nn = np.cross(g_[1] - g_[0], g_[2] - g_[0])
            want = -t if side_ == 0 else t
            P.m.face(g_ if nn @ want > 0 else g_[::-1], tint(0x1E6AE8, 0x5AD8FF, k), 0.34, GLOW)
for k in range(30):                                                                                                                           # squares that have come loose
    a = R.uniform(0.1, 3.04)
    p = sc(math.cos(a) * R.uniform(14, 22), 2 + math.sin(a) * R.uniform(14, 20), R.uniform(3, 20))
    if abs(p[0] - O[0]) and P.through(p[None], P.run((SX - 40, SX + 10)), 1.5, 13)[0]:
        continue
    with P.part(p, move=5, args=(R.uniform(-1, 1), 0, 0, 0)):
        P.m.box((0, 0, 0), (R.uniform(0.5, 1.2),) * 2 + (0.2,), R.choice((SKY, BLUE, 0x8AE8FF)), rough=0.4, code=GLOW)


# ---- the desktop ---------------------------------------------------------------------------------------------------------------------------
def window(p, f, w, h, col=BLUE, kind=0, gate=None):
    """A window, w and h half sizes, looking along f. gate: half width and height of a way through the middle of it."""
    f = norm(np.asarray(f, float))
    x = norm(np.cross(UP, f)) * 1.0
    y = np.cross(f, x)
    at = lambda u, v, d=0.0: p + x * u + y * v + f * d
    flat = lambda u, v, a, b, cl, d=0.75, code=0, rough=0.6: P.m.face([at(u - a, v - b, d), at(u + a, v - b, d), at(u + a, v + b, d), at(u - a, v + b, d)], cl, rough, code)
    tb = 2.4
    if gate is None:
        P.m.box(p, (w, h, 0.6), WHITE, x, f, 0.5)
    else:
        gw, gh = gate
        P.m.box(at(-(w + gw) / 2, 0), ((w - gw) / 2, h, 0.6), WHITE, x, f, 0.5), P.m.box(at((w + gw) / 2, 0), ((w - gw) / 2, h, 0.6), WHITE, x, f, 0.5)
        P.m.box(at(0, (h - tb + gh) / 2 + tb / 2), (gw, (h - gh) / 2, 0.6), WHITE, x, f, 0.5)
    P.m.box(at(0, h - tb), (w + 0.2, tb, 0.8), col, x, f, 0.4)
    for sg in (-1, 1):
        P.beam(at(sg * w, -h), at(sg * w, h), 0.45, tint(col, 0, 0.2)), P.beam(at(-w, sg * h), at(w, sg * h), 0.45, tint(col, 0, 0.2)) if gate is None or sg > 0 else None
    for j, cl in enumerate((RED, YEL, GREEN)):
        P.m.box(at(w - 2.2 - j * 3.2, h - tb, 0.9), (1.1, 1.1, 0.25), cl, x, f, 0.5)
    P.m.box(at(-w * 0.45, h - tb, 0.95), (w * 0.34, 0.5, 0.1), WHITE, x, f, 0.5)
    top, bot, lf = h - 2 * tb - 1.2, -h + 1.2, w - 1.4
    if gate is not None:
        return
    if kind == 0:                                                                                                                                         # a chart
        for j in range(6):
            hh = (top - bot) * (0.25 + 0.7 * abs(math.sin(j * 1.9 + w)))
            flat(-lf + (j + 0.6) * 2 * lf / 6.2, bot + hh / 2, lf / 8.5, hh / 2, HUES[j])
    elif kind == 1:                                                                                                                                       # a page of writing
        n = int((top - bot) / 2.0)
        for j in range(n):
            e = lf * (0.95 if j % 4 != 3 else 0.5)
            flat(-lf + e, top - 1 - j * 2.0, e, 0.45, GREY if j else col)
    elif kind == 2:                                                                                                                                           # a picture of hills
        flat(0, (top + bot) / 2, lf, (top - bot) / 2, 0x7AD0FF, 0.7)
        for cx, rr, cl in ((-lf * 0.45, 0.62, GREEN), (lf * 0.4, 0.78, 0x2AA858)):
            P.m.face([at(cx + math.cos(a) * lf * 0.55, bot + math.sin(a) * (top - bot) * rr * 0.7, 0.78 + 0.02 * (cl == GREEN)) for a in np.linspace(0, math.pi, 15)], cl, 0.7)
        P.m.face([at(lf * 0.1 + math.cos(a) * 2.6, top - 4 + math.sin(a) * 2.6, 0.76) for a in np.linspace(0, 2 * math.pi, 19)[:-1]], YEL, 0.7)
    elif kind == 3:                                                                                                                                              # a grin
        flat(0, (top + bot) / 2, lf, (top - bot) / 2, YEL, 0.7)
        m = (top + bot) / 2
        s2 = (top - bot) / 2
        for sg in (-1, 1):
            flat(sg * lf * 0.36, m + s2 * 0.3, lf * 0.09, s2 * 0.26, SLATE, 0.8)
        for j in range(7):
            flat((j - 3) * lf * 0.16, m - s2 * (0.52 - 0.045 * (j - 3) ** 2), lf * 0.085, s2 * 0.09, SLATE, 0.8)
    elif kind == 4:                                                                                                                                                  # pictures in rows
        for i in range(3):
            for j in range(4):
                flat(-lf + (j + 0.5) * lf / 2, top - (i + 0.5) * (top - bot) / 3, lf / 5.2, (top - bot) / 8, HUES[(i * 3 + j) % 8])
    else:                                                                                                                                                                # a warning, with two buttons
        P.m.face([at(-lf * 0.62 + a, (top + bot) / 2 + 1 + b, 0.8) for a, b in ((-3.6, -3), (3.6, -3), (0, 3.6))], YEL, 0.6)
        flat(-lf * 0.62, (top + bot) / 2 + 1.0, 0.45, 1.3, SLATE, 0.86), flat(-lf * 0.62, (top + bot) / 2 - 1.2, 0.45, 0.42, SLATE, 0.86)
        for j in range(3):
            flat(lf * 0.24, top - 2.4 - j * 2.2, lf * 0.62, 0.5, GREY)
        for sg in (0, 1):
            P.m.box(at(lf * (0.1 + 0.55 * sg), bot + 1.6, 0.9), (lf * 0.22, 1.3, 0.3), (BLUE, PALE)[sg], x, f, 0.5)


DK = V(200, 0, 100)
for k, (s_, sd, off, up, w, h, col, kind) in enumerate((
        (24, 1, 20, 13, 17, 12, BLUE, 2), (54, -1, 17, 15, 15, 12, PURP, 0), (78, -1, 34, 30, 18, 14, GREEN, 1), (84, 1, 17, 11, 12, 9, RED, 5),
        (110, -1, 18, 13, 16, 12, ORG, 3), (128, 1, 24, 20, 17, 13, SKY, 4), (146, -1, 36, 34, 19, 14, PINK, 2), (160, -1, 17, 12, 13, 10, BLUE, 5), (186, 1, 19, 12, 14, 11, PURP, 1),
        (198, -1, 20, 16, 17, 13, GREEN, 0), (232, 1, 18, 14, 15, 11, YEL, 3), (238, -1, 24, 20, 16, 12, RED, 4))):
    o, t, r = P.edge(S['desk'][0] + s_, sd, off, up)
    f = norm(-r * sd - t * 0.55 + UP * -0.06 * (up > 25))
    window(o, f, w, h, col, kind)
    if k % 3 == 0:
        window(o - f * 5 + np.cross(UP, f) * 7 + UP * 6, f, w * 0.8, h * 0.8, HUES[(k + 3) % 8], 1)
for s_, col in ((S['desk'][0] + 66, BLUE), (S['desk'][0] + 174, PINK)):                                                                                  # two that are open wide enough to drive through
    q, t, r = P.spot(s_)
    window(q + UP * 9.5, -t, 27, 19, col, 0, gate=(13.4, 6.0))
    window(q + UP * 9.5 + t * 1.6, t, 27, 19, col, 0, gate=(13.4, 6.0))


def folder(p, f, w=5.0, col=YEL):
    f = norm(np.asarray(f, float))
    x = norm(np.cross(UP, f))
    P.m.box(p, (w, w * 0.72, 0.5), tint(col, 0, 0.18), x, f, 0.6), P.m.box(p - x * w * 0.55 + UP * w * 0.8, (w * 0.42, w * 0.14, 0.5), tint(col, 0, 0.18), x, f, 0.6)
    P.m.box(p + UP * w * 0.12 + f * 0.7, (w * 0.86, w * 0.68, 0.15), WHITE, x, f, 0.7), P.m.box(p - UP * w * 0.06 + f * 1.3, (w, w * 0.64, 0.5), col, x, f, 0.6)
    P.m.box(p - UP * (w * 1.02) + f * 0.4, (w * 0.8, 0.45, 0.2), SLATE, x, f, 0.6)


def page(p, f, w=3.6, col=BLUE):
    f = norm(np.asarray(f, float))
    x = norm(np.cross(UP, f))
    P.m.box(p, (w, w * 1.28, 0.35), WHITE, x, f, 0.6), P.m.box(p + x * w * 0.72 + UP * w * 1.0 + f * 0.2, (w * 0.3, w * 0.3, 0.35), PALE, x, f, 0.6)
    for j in range(5):
        P.m.box(p + UP * w * (0.55 - j * 0.34) + f * 0.4 - x * w * 0.08, (w * (0.7 if j % 3 else 0.5), 0.22, 0.1), col if j == 0 else GREY, x, f, 0.6)
    P.m.box(p - UP * (w * 1.6) + f * 0.1, (w * 0.9, 0.4, 0.2), SLATE, x, f, 0.6)


for k, s_ in enumerate(np.arange(S['desk'][0] + 14, S['load'][0] - 6, 19)):
    for sd in (-1, 1):
        o, t, r = P.edge(s_, sd, 7.0 + 2 * (k % 2), 5.5)
        with P.part(o, yaw=math.atan2(-(r * sd + t * 0.7)[0], -(r * sd + t * 0.7)[2]), move=1, args=(1.1, 0, 0, 0)):
            (folder if (k + (sd > 0)) % 2 else page)(V(0, 0, 0), (0, 0, 1), col=HUES[(k * 2 + (sd > 0)) % 8] if (k + (sd > 0)) % 2 == 0 else (YEL, SKY, GREEN)[k % 3])


def pointer(sz):
    pts = [(0, 0), (0, -16), (3.8, -12.6), (6.4, -18.6), (9.4, -17.4), (6.8, -11.6), (11.6, -11.6)]
    for d, k, cl in ((0.0, 1.0, SLATE), (0.7, 0.86, WHITE)):
        cen = np.array([4.0, -9.6])
        g_ = [V(*(cen + (np.array(p) - cen) * k) * sz, d * sz) for p in pts]
        tri = [(0, 1, 2), (0, 2, 5), (0, 5, 6), (2, 3, 4), (2, 4, 5)]
        for a, b, e in tri:
            for zz, sg in ((d * sz, 1), (-0.7 * sz, -1)):
                h = [V(g_[i][0], g_[i][1], zz + (0.02 * (k < 1) if sg > 0 else -0.02 * (k < 1))) for i in (a, b, e)]
                P.m.face(h if np.cross(h[1] - h[0], h[2] - h[0])[2] * sg > 0 else h[::-1], cl, 0.4)
        if k == 1.0:
            for p, q_ in zip(g_, g_[1:] + g_[:1]):
                both([V(p[0], p[1], -0.7 * sz), V(q_[0], q_[1], -0.7 * sz), V(q_[0], q_[1], d * sz + 0.0), V(p[0], p[1], d * sz)], cl, 0.4)


o, t, r = P.edge(S['desk'][0] + 118, 1, 30, 30)
with P.part(o, yaw=math.atan2(-t[0], -t[2]), move=9, args=(5, 0.8, 0, 0)):
    pointer(1.35)
o, t, r = P.edge(S['desk'][0] + 216, -1, 22, 34)
with P.part(o, yaw=math.atan2(-t[0], -t[2]), move=8, args=(0.3, 0.9, 0, 0)):
    pointer(1.0)
for k in range(12):                                                                                                                                                   # letters on their way
    a = 40 + 7 * (k % 4)
    with P.part(DK * [1, 0, 1] + V(R.uniform(-20, 20), 62 + 6 * (k % 3), R.uniform(-20, 20)), move=3, args=(a, k * 0.52, 0.14, 0)):
        P.m.box((0, 0, 0), (0.35, 2.4, 3.8), WHITE, rough=0.6)
        for sg in (-1, 1):
            both([V(sg * 0.4, 2.4, -3.8), V(sg * 0.4, 2.4, 3.8), V(sg * 0.42, -0.3, 0)], (RED, BLUE, PINK)[k % 3], 0.6)

# ---- the download ----------------------------------------------------------------------------------------------------------------------------------
bar = (S['load'][0] + 10, launch - 8)
n = 26
for k in range(n):
    s_ = mix(bar[0], bar[1], (k + 0.5) / n)
    for sd in (-1, 1):
        o, t, r = P.edge(s_, sd, 4.4, 1.6)
        full = k / n
        cl = tint(0x1FA850, 0x8CF05A, full)
        P.m.box(o, ((bar[1] - bar[0]) / n * 0.4, 3.4 + 3.0 * full, 2.3), cl, t, r, 0.3)
for sd in (-1, 1):
    a, b = [], []
    for u in np.linspace(0, 1, 16):
        o, t, r = P.edge(mix(bar[0] - 5, bar[1] + 3, u), sd, 4.4, 1.6)
        a.append(o - UP * (4.4 + 3 * u)), b.append(o + UP * (4.4 + 3 * u))
    for q_ in (a, b):
        P.tube([p - P.spot(bar[0])[2] * 2.9 for p in q_], 0.45, WHITE, 8, 0.3), P.tube([p + P.spot(bar[0])[2] * 2.9 for p in q_], 0.45, WHITE, 8, 0.3)
    for i in (0, -1):
        P.beam(a[i], b[i], 0.9, WHITE)
q, t, r = P.spot(launch - 8)
for sd in (-1, 1):                                                                                                                                                                         # arrows that point down into the land of cubes
    for j in range(3):
        o = q + r * sd * 21 + UP * (18 - j * 6.5) + t * j * 3
        with P.part(o, yaw=math.atan2(-t[0], -t[2]), move=9, args=(1.0, 2.0, 0, 0)):
            both([V(-4.4, 2, 0), V(0, -2.4, 0), V(4.4, 2, 0), V(4.4, 5, 0), V(0, 0.6, 0), V(-4.4, 5, 0)][:3] + [V(0, -2.4, 0)][:0], GREEN, 0.5, GLOW)
q, t, r = P.spot(bar[0] - 4)
for j in range(8):                                                                                                                                                                                 # a thing that goes round while you wait
    a = j * math.pi / 4
    ball(q + UP * 24 + (r * math.cos(a) + UP * math.sin(a)) * 6.5, 1.55 - j * 0.12, (tint(BLUE, WHITE, j / 9),) * 6, 12, 0, 0.4)

# ---- the land of cubes ---------------------------------------------------------------------------------------------------------------------------------
CB = 4.0
ci = P.run((S['cubes'][0] - 14, S['trash'][0] - 6))
CX, CZ = np.arange(-262, -40, CB), np.arange(54, 262, CB)
hts = {}
for x in CX:
    for z in CZ:
        d = np.hypot(L.pos[ci, 0] - x, L.pos[ci, 2] - z)
        i = int(d.argmin())
        n1 = fbm(np.array([x]), 0.0, np.array([z]), 0.021, 3, 5)[0] - 0.45
        edge = min(1, ((x + 262) / 34), (-44 - x) / 26, (z - 54) / 26, (258 - z) / 34)
        base = L.pos[ci[i], 1]
        w = d[i] - 13.0
        hill = 27 + 60 * n1 + 14 * min(1, max(0, w - 6) / 26)
        if edge < 0.2 + 0.5 * R.random() * (edge < 0.5) and w > 5:
            continue
        lv = math.floor((base - 2.2) / CB) * CB if w < 4 else CB * round(min(hill, base + 2 + w * 1.1) / CB)
        lv = min(lv, base - 2.0) if w < 4 else lv
        lv = max(lv, 12.0)
        hts[(round(x), round(z))] = lv
sea_ = 18.0
for (x, z), h in hts.items():
    wet = h < sea_
    y = sea_ - 0.8 if wet else h
    chk = (int(x / CB) + int(z / CB)) % 2
    col = ((0x3AA8F0, 0x4AB8FF) if wet else (0xFFC8D8, 0xFFB8CC) if h <= sea_ + 2 else (0x2ED0B4, 0x48DEC4) if h < 44 else (0xFFF0B0, 0xFFE694))[chk]
    o = V(x, 0, z)
    a = CB / 2
    P.m.face([o + V(-a, y, -a), o + V(-a, y, a), o + V(a, y, a), o + V(a, y, -a)], col, 0.8 if not wet else 0.15)
    for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        k = (round(x + dx * CB), round(z + dz * CB))
        lo_ = max(hts[k], sea_ - 0.8 if hts[k] < sea_ else hts[k]) if k in hts else 6.0 + 4 * ((x * 7 + z * 3) % 3)
        yy = y
        first = True
        while yy > lo_ + 0.01:
            y2 = max(lo_, yy - (1.0 if first and not wet and h > sea_ + 2 else CB))
            n_ = V(dx, 0, dz)
            s1 = np.cross(UP, n_)
            g_ = [o + n_ * a - s1 * a + UP * y2, o + n_ * a + s1 * a + UP * y2, o + n_ * a + s1 * a + UP * yy, o + n_ * a - s1 * a + UP * yy]
            dirt = (0x8E62E8, 0x7C50D8)[int(yy / CB + chk) % 2] if yy > 12 else (0x5A48B8, 0x4C3CA4)[int(yy / CB + chk) % 2]
            P.m.face(g_ if np.cross(g_[1] - g_[0], g_[2] - g_[0]) @ n_ > 0 else g_[::-1], (tint(col, 0, 0.12) if first and h > sea_ + 2 else dirt) if not wet else 0x2A8AD8, 0.85)
            yy, first = y2, False
cube = lambda p, a, cl, b=None: P.m.box(p, (a, a if b is None else b, a), cl, rough=0.85)
sites = [k for k, h in hts.items() if h > sea_ + 2 and near_(*k) > 17]
R.shuffle(sites)
for k, (x, z) in enumerate(sites[:64]):
    o = V(x, hts[(x, z)], z)
    if k % 8 < 5:                                                                                                                                                                                                 # trees of cubes
        h = R.choice((5, 7, 9))
        g1, g2 = ((0xFF6A5A, 0xFF8A70), (0xFF70B0, 0xFF92C6), (0xFFB03A, 0xFFC85A))[k % 3]
        P.m.box(o + UP * h / 2, (0.9, h / 2, 0.9), WHITE, rough=0.85)
        for (a, b, e) in ((0, 0, 0), (2, 0.0, 0), (-2, 0, 0), (0, 0, 2), (0, 0, -2), (0, 2, 0), (2, 0, 2), (-2, 0, -2)):
            cube(o + V(a, h + 1 + b, e), 1.45 if b == 0 else 1.7, (g1, g2)[int(a + e) // 2 % 2])
        cube(o + UP * (h + 4.2), 1.0, g2)
    elif k % 8 < 7:
        for j in range(5):
            p = o + V(R.uniform(-1.6, 1.6), 0, R.uniform(-1.6, 1.6))
            P.m.box(p + UP * 0.6, (0.14, 0.6, 0.14), GREEN), cube(p + UP * 1.4, 0.42, R.choice((RED, YEL, PINK, WHITE)))
    else:
        for j, (a, b, e, w) in enumerate(((0, 0, 0, 1.6), (2.4, 0, 0.6, 1.0), (-0.4, 2.2, 0, 0.9))):
            cube(o + V(a, w + b, e), w, (GREY, 0xA8B8CC, PALE)[j])
SPRITES = {                                                                                                                                                                                                                  # letters stand for colours
    'heart': ('.rr.rr.', 'rrrrrrr', 'rwrrrrr', 'rrrrrrr', '.rrrrr.', '..rrr..', '...r...'),
    'key': ('.yyy....', 'yy.yyyyy', 'yy.yyyyy', '.yyy.y.y'),
    'potion': ('..www..', '...w...', '..www..', '.wpppw.', 'wpppppw', 'wpwpppw', '.wwwww.'),
    'slime': ('...bbb...', '..bbbbb..', '.bbbbbbb.', '.bkbbbkb.', 'bbkbbbkbb', 'bbbbkbbbb', 'bbbkbkbbb', 'bbbbbbbbb'),
    'cat': ('o.....o', 'oo...oo', 'ooooooo', 'okoooko', 'ooowooo', 'owwwwwo', '.ooooo.'),
    'gem': ('..ccc..', '.cwccc.', 'ccccccc', '.ccccc.', '..ccc..', '...c...'),
    'sword': ('......ww', '.....www', '....www.', 'k..www..', 'kkwww...', '.kkw....', 'ykkk....', 'yy.kk...'),
    'cloud': ('...wwww....', '.wwwwwwww..', 'wwwwwwwwwww', 'wwwwwwwwwww', '.wwwww.www.'),
}
INKS = dict(r=RED, y=YEL, w=WHITE, p=PURP, b=0x3AC8F0, k=SLATE, o=ORG, c=0x4AE8C8, g=GREEN)


def sprite(name, a):
    rows = SPRITES[name]
    for j, row in enumerate(rows):
        for i, ch in enumerate(row):
            if ch != '.':
                P.m.box(V((i - len(row) / 2 + 0.5) * 2 * a, (len(rows) / 2 - j - 0.5) * 2 * a, 0), (a, a, a), tint(INKS[ch], 0, 0.06 * ((i + j) % 2)), rough=0.7)


for k, (s_, sd, off, up, nm, a) in enumerate(((22, 1, 16, 16, 'heart', 1.2), (22, -1, 18, 15, 'slime', 1.1), (52, 1, 14, 15, 'key', 1.3), (66, -1, 20, 17, 'cat', 1.3), (92, 1, 18, 16, 'potion', 1.2), (108, -1, 18, 15, 'gem', 1.3), (130, 1, 18, 16, 'sword', 1.2), (150, -1, 16, 14, 'heart', 1.1), (156, 1, 20, 16, 'slime', 1.3))):
    o, t, r = P.edge(S['cubes'][0] + s_, sd, off, up)
    with P.part(o, yaw=math.atan2(-t[0], -t[2]), move=5 if nm in ('heart', 'key', 'gem', 'potion') else 9, args=(1.1, 0, 0, 0) if nm in ('heart', 'key', 'gem', 'potion') else (1.5, 1.8, 0, 0)):
        sprite(nm, a)
for k in range(11):
    x, z = R.uniform(-290, -20), R.uniform(40, 290)
    with P.part(V(x, R.uniform(58, 84), z), yaw=R.choice((0, 1.571)), move=9, args=(1.5, 0.4, 0, 0)):
        sprite('cloud', R.uniform(1.6, 2.6))

# ---- the trash ------------------------------------------------------------------------------------------------------------------------------------------------
L_ = bin_[1] - bin_[0]
rad = lambda s_: 18.4 - 3.4 * (s_ - bin_[0]) / L_


def hoop(s_, rr, w, col, code=0, rough=0.4, a0=-0.62, a1=math.pi + 0.62):
    q, t, r = P.spot(s_)
    P.tube([q + UP * 4 + (r * math.cos(a) + UP * math.sin(a)) * rr for a in np.linspace(a0, a1, 26)], w, col, 8, rough, code)


for k, s_ in enumerate(np.linspace(bin_[0], bin_[1], 13)):
    hoop(s_, rad(s_), 1.3 if k in (0, 12) else 0.5, BLUE if k in (0, 12) else WHITE)
hoop(bin_[0] - 0.5, rad(bin_[0]) + 2.0, 0.5, SKY, GLOW, 0.5)
ss = np.linspace(bin_[0], bin_[1], 16)
for tw in (-1, 1):                                                                                                                                                                                                                # wire wound both ways
    for j in range(20):
        pts = []
        for i, s_ in enumerate(ss):
            a = -0.62 + (j / 20 * 6.0 + tw * i * 0.17) % 6.0
            q, t, r = P.spot(s_)
            pts.append((a, q + UP * 4 + (r * math.cos(a) + UP * math.sin(a)) * rad(s_)))
        run = []
        for a, p in pts:
            if a > math.pi + 0.62 or (run and abs(a - run[-1][0]) > 1):
                if len(run) > 1:
                    P.tube([v for _, v in run], 0.24, (SKY, PALE)[tw > 0], 5, 0.4, caps=False)
                run = []
            if a <= math.pi + 0.62:
                run.append((a, p))
        if len(run) > 1:
            P.tube([v for _, v in run], 0.24, (SKY, PALE)[tw > 0], 5, 0.4, caps=False)


def crumple(p, rr, col=WHITE):
    sd_ = R.uniform(0, 99)
    P.sculpt(p, (-rr * 1.3,) * 3, (rr * 1.3,) * 3, lambda x, y, z: d_ball(x, y, z, rr) + rr * 0.5 * (np.abs(fbm(x + sd_, y, z, 1.1 / rr, 2, 3) - 0.5) * 2 - 0.2) + rr * 0.12 * np.sign(np.sin(x * 3 / rr + sd_) * np.sin(y * 3.7 / rr) * np.sin(z * 3.3 / rr)), lambda q, n: rgb(col) * (0.72 + 0.28 * np.clip(n[:, 1:2] + 0.4, 0, 1)), 0, rr / 5, 0.9, adaptivity=0.06)


for k, s_ in enumerate(np.arange(bin_[0] - 10, bin_[1] + 12, 9)):
    for sd in (-1, 1):
        rr = R.uniform(1.6, 2.6)
        o, t, r = P.edge(s_ + R.uniform(-2, 2), sd, rr * 0.45 + 1.0, rr * 0.3)
        crumple(o, rr, (WHITE, WHITE, 0xFFF0B8, 0xD8ECFF)[k % 4])
q, t, r = P.spot(bin_[0] - 1)                                                                                                                                                                                                        # three arrows that chase each other over the way in
o = q + UP * 33 - t * 2
P.beam(q + UP * 22, o - UP * 8, 0.8, WHITE)
with P.part(o, yaw=math.atan2(-t[0], -t[2]), move=2, args=(-0.7, 0, 0, 0)):
    for j in range(3):
        a0 = j * 2.094
        arc = [V(math.cos(a), math.sin(a), 0) * 7.5 for a in np.linspace(a0, a0 + 1.35, 9)]
        for zz in (0,):
            for p, q_ in zip(arc, arc[1:]):
                d = norm(p + q_)
                m = (p + q_) / 2
                P.m.box(m, (1.5, np.linalg.norm(q_ - p) * 0.56, 0.9), GREEN, d, ez, 0.45)
        e = arc[-1]
        d, u = norm(e), V(-norm(e)[1], norm(e)[0], 0)
        both([e + d * 3.4 - ez * 0.92, e - d * 3.4 - ez * 0.92, e + u * 4.4 - ez * 0.92], GREEN, 0.45), both([e + d * 3.4 + ez * 0.92, e - d * 3.4 + ez * 0.92, e + u * 4.4 + ez * 0.92], GREEN, 0.45)
        both([e + d * 3.4 - ez * 0.92, e + u * 4.4 - ez * 0.92, e + u * 4.4 + ez * 0.92, e + d * 3.4 + ez * 0.92], GREEN, 0.45), both([e - d * 3.4 - ez * 0.92, e + u * 4.4 - ez * 0.92, e + u * 4.4 + ez * 0.92, e - d * 3.4 + ez * 0.92], GREEN, 0.45)

# ---- the core ----------------------------------------------------------------------------------------------------------------------------------------------------
best = max((near_(x, z), x, z) for x in np.arange(-150, -60, 3.0) for z in np.arange(-130, -70, 3.0))
CO = V(best[1], 52, best[2])
RC = min(25, best[0] - 24)
print('  core', CO, 'room', round(best[0], 1), RC)
P.lathe(V(CO[0], 0, CO[2]), [(20, 0), (20, 3), (14, 4), (9, 14), (9, 17), (13, 22), (13, 24), (6, 24.4), (6, 32)], [WHITE, BLUE, WHITE, PALE, SKY, WHITE, PALE, SLATE], 32, 0.35)
u_ = (1 + 5 ** 0.5) / 2
ico = [norm(V(*v)) for v in ((-1, u_, 0), (1, u_, 0), (-1, -u_, 0), (1, -u_, 0), (0, -1, u_), (0, 1, u_), (0, -1, -u_), (0, 1, -u_), (u_, 0, -1), (u_, 0, 1), (-u_, 0, -1), (-u_, 0, 1))]
fc = ((0, 11, 5), (0, 5, 1), (0, 1, 7), (0, 7, 10), (0, 10, 11), (1, 5, 9), (5, 11, 4), (11, 10, 2), (10, 7, 6), (7, 1, 8), (3, 9, 4), (3, 4, 2), (3, 2, 6), (3, 6, 8), (3, 8, 9), (4, 9, 5), (2, 4, 11), (6, 2, 10), (8, 6, 7), (9, 8, 1))
with P.part(CO, args=(0.25, 0, 0, 0)):
    j = 0
    for a, b, e in fc:                                                                                                                                                                                                                       # plates of every colour with light between them
        A, B, E = ico[a], ico[b], ico[e]
        ab, be, ea = norm(A + B), norm(B + E), norm(E + A)
        for tri in ((A, ab, ea), (ab, B, be), (ea, be, E), (ab, be, ea)):
            m = norm(sum(tri))
            g_ = [(m + (p - m) * 0.84) * RC for p in tri]
            P.m.face(g_ if np.cross(g_[1] - g_[0], g_[2] - g_[0]) @ m > 0 else g_[::-1], HUES[(j * 3) % 8], 0.25)
            j += 1
    ball((0, 0, 0), RC * 0.93, (0xFFFFFF, 0xD8F6FF) * 6, 24, GLOW, 0.7)
for k, (rr, w, col, tl, ro, rate) in enumerate(((RC + 4.5, 0.9, WHITE, 0.5, 0.2, 0.8), (RC + 7.0, 0.7, SKY, -0.6, 0.5, -1.0), (RC + 9.2, 0.6, PINK, 0.2, -0.8, 1.3))):
    with P.part(CO, tilt=tl, roll=ro, move=5, args=(rate, 0, 0, 0)):
        nn = 48
        for i in range(nn):
            if i % 12 > 9:
                continue
            a, b = i * 2 * math.pi / nn, (i + 1.02) * 2 * math.pi / nn
            m = V(math.cos((a + b) / 2), 0, math.sin((a + b) / 2))
            P.m.box(m * rr, (w, 1.3, rr * math.pi / nn), col, m, np.cross(m, UP), 0.35)
        for i in range(4):
            a = (i * 12 + 10.8) * 2 * math.pi / nn
            ball(V(math.cos(a), 0, math.sin(a)) * rr, 1.4, (YEL, WHITE, YEL), 10, GLOW, 0.8)
P.lamp(CO + UP * 4, 0xD8F4FF, 9e6, 70)
for k in range(40):                                                                                                                                                                                                                                # what it is thinking about
    with P.part(CO + UP * R.uniform(-22, 34), move=3, args=(R.uniform(RC + 12, RC + 22), R.uniform(0, 6.28), R.uniform(0.3, 0.7), 0)):
        P.m.box((0, 0, 0), (R.uniform(0.4, 1.1),) * 3, HUES[k % 8], rough=0.4)
for k, s_ in enumerate(np.arange(S['core'][0] + 10, L.len - 108, 24)):                                                                                                                                                                                       # frames over the road, square ones, turned a little more each time
    q, t, r = P.spot(s_)
    a = 0.18 * math.sin(k * 0.9)
    cs = [q + UP * 7 + (r * (u * math.cos(a) - v * math.sin(a)) + UP * (u * math.sin(a) + v * math.cos(a))) for u, v in ((-15.6, -13), (15.6, -13), (15.6, 11), (-15.6, 11))]
    for p, q_ in zip(cs, cs[1:] + cs[:1]):
        P.beam(p, q_, 0.8, HUES[k % 8], 0.35), P.beam(p + t, q_ + t, 0.35, WHITE, 0.4, GLOW)

# ---- far off -----------------------------------------------------------------------------------------------------------------------------------------------------------
for k in range(120):                                                                                                                                                                                                                                                             # stacks of data, as far as you can see
    a, d = R.uniform(0, 6.28), R.uniform(330, 900)
    x, z = math.cos(a) * d + 20, math.sin(a) * d + 30
    w, h = R.uniform(12, 30), R.uniform(20, 130) * (0.6 + d / 900)
    cl = HUES[k % 8]
    P.m.box(V(x, h / 2, z), (w, h / 2, w), tint(cl, WHITE, 0.45), rough=0.7), P.m.box(V(x, h + 0.6, z), (w * 1.02, 0.8, w * 1.02), tint(cl, WHITE, 0.2), rough=0.6)
    for j in range(int(h / 16)):
        P.m.box(V(x, 8 + j * 16, z), (w * 1.01, 0.6, w * 1.01), tint(cl, WHITE, 0.75), rough=0.7)
for k in range(46):                                                                                                                                                                                                                                                                   # and nearer ones, loose cubes
    x, z = R.uniform(-330, 330), R.uniform(-250, 330)
    if near_(x, z) < 30 or (x < -30 and z > 40) or math.hypot(x - CO[0], z - CO[2]) < 50 or abs(z) < 40:
        continue
    w = R.uniform(3, 9)
    for j in range(R.choice((1, 2, 3))):
        P.m.box(V(x, w * (2 * j + 1), z), (w * 0.94, w * 0.94, w * 0.94), tint(HUES[(k + j) % 8], WHITE, 0.25), rough=0.5)

# ---- what there is to do ---------------------------------------------------------------------------------------------------------------------------------------------------------
P.boxes(L.len + 66, -5.4, -1.8, 1.8, 5.4)
P.boxes(S['desk'][0] + 46, -4.8, 0, 4.8)
P.boxes(S['desk'][0] + 206, -4.8, 0, 4.8)
P.boxes(S['load'][0] + 56, -4.6, 0, 4.6)
P.boxes(S['cubes'][0] + 82, -4.8, 0, 4.8)
P.boxes(bin_[0] + 70, -4.6, 0, 4.6)
P.boxes(S['core'][0] + 150, -4.8, 0, 4.8)
P.pads((106, -4.6), (S['desk'][0] + 96, 4.8), (S['desk'][0] + 226, -4.6), (S['load'][0] + 24, 0), (launch - 28, 0), (S['cubes'][0] + 122, 4.6), (bin_[0] + 36, 0), (S['core'][0] + 90, 4.8), (S['core'][0] + 236, 4.8))
P.machine('stomp', 88, -5.0, 3.4, 0.0, 3.0), P.machine('stomp', 134, 5.0, 3.4, 0.5, 3.0)
P.machine('bolt', bin_[0] + 52, 4.4, 4.4, 0.0), P.machine('bolt', bin_[0] + 92, -4.4, 4.4, 0.5)
P.machine('spring', S['cubes'][0] + 40, -5.0, 1.0), P.machine('spring', S['cubes'][0] + 40, 5.0, 1.0)
c.mark('mover', S['core'][0] + 176, 0.6, 1.1)
P.zone('belt', (S['load'][0] + 40, launch - 50), (-1, 1), 7.0)
P.kick(L.len - 66, 4.8, 2.4), P.kick(S['desk'][0] + 130, 5.0)
c.mark('block', S['desk'][0] + 178, -3.4), c.mark('block', S['core'][0] + 64, 0.0)
P.save()
