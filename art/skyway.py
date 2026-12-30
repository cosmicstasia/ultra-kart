"""Neon Skyway: a boulevard above the clouds at the end of a very pink evening. Between the bars of an equalizer, through
the middle of a tower, under a whale made of light, off between the rooftops and into a claw machine.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from place import *

np.seterr(over='ignore')
P = Place('skyway', [
    #  x     z     y    half  left   right
    (-30,     0, 40.0, 9.8,  11.,  11., 'strip'),
    (50,      0, 40.0, 9.8,  11.,  11.),
    (108,    -3, 40.0, 9.4,  10.6, 10.6),
    (158,   -24, 41.0, 9.4,  10.6, 10.6),
    (187,   -68, 42.0, 9.4,  10.6, 10.6, 'bars'),
    (194,  -122, 43.0, 9.4,  10.6, 10.6),
    (194,  -172, 44.0, 9.4,  10.6, 10.6),
    (194,  -216, 45.0, 9.2,  10.4, 10.4, 'tower'),
    (182,  -262, 45.6, 9.2,  10.4, 10.4),
    (144,  -288, 46.4, 9.2,  10.4, 10.4),
    (96,   -292, 48.0, 9.2,  10.4, 10.4),
    (46,   -286, 50.0, 9.6,  10.8, 10.8, 'whale'),
    (2,    -258, 52.0, 9.6,  10.8, 10.8),
    (-32,  -220, 54.0, 9.6,  10.8, 10.8),
    (-78,  -202, 56.0, 9.6,  10.8, 10.8),
    (-122, -216, 58.0, 9.6,  10.8, 10.8),
    (-162, -244, 60.0, 9.4,  10.6, 10.6),
    (-206, -252, 61.6, 9.2,  10.4, 10.4),
    (-244, -230, 62.0, 9.2,  10.4, 10.4),
    (-258, -188, 62.0, 9.2,  10.4, 10.4, 'leap'),
    (-259, -148, 62.0, 9.2,  10.4, 10.4),
    (-260, -92,  50.0, 9.2,  10.4, 10.4),
    (-260, -34,  38.0, 9.8,  11.2, 11.2, 'claw'),
    (-260,  10,  37.0, 9.8,  11.2, 11.2),
    (-258,  52,  36.6, 9.4,  10.6, 10.6, 'rays'),
    (-234,  92,  36.6, 9.4,  10.6, 10.6),
    (-190, 104,  37.0, 9.4,  10.6, 10.6),
    (-150,  82,  38.0, 9.4,  10.6, 10.6),
    (-134,  40,  39.0, 9.4,  10.6, 10.6),
    (-106,   8,  40.0, 9.6,  10.8, 10.8),
    (-68,    0,  40.0, 9.8,  11.,  11.),
], ['neon'], seed=2, zoom=0.96)
L, S, c, R, on = P.L, P.S, P.c, P.R, P.on
V = lambda x, y, z: np.array([x, y, z], float)
ex, ez = V(1, 0, 0), V(0, 0, 1)
CYAN, PINK, GOLD, VIOLET, ORANGE, MINT = 0x35E0FF, 0xFF3FA4, 0xFFC83A, 0x9A5AFF, 0xFF7A3A, 0x5AFFC0
NEON = (PINK, CYAN, GOLD, VIOLET, MINT, ORANGE)
INK, NIGHT, STEEL, PALE = 0x1C1440, 0x2C2160, 0x5A4C98, 0xD8C8FF
P.deck((0, L.len))
P.flat(on('strip', -40, 0))
launch, land1 = S['claw'][0] - 112, S['claw'][0] - 4
P.flight(launch, land1, ((0.22, -4, 1.4), (0.5, 4, 1.8), (0.78, -2, 1.0)))
inside = (S['tower'][0] + 12, S['whale'][0] - 18)
P.indoor(inside, 0.7, 14)
box = (S['claw'][0] + 6, S['claw'][0] + 66)
P.indoor(box, 0.8, 10)

# ---- the road -------------------------------------------------------------------------------------------------
P.lay((1, on('bars', 2, -2), 4), (2, (inside[0] - 4, inside[1] + 4), 3), (1, on('whale', 10, -6), 4), (2, (box[0] - 4, box[1] + 4), 3), (1, on('rays', 0, 0), 6), soft=1)
P.walls()


def rail(sp, a, b):
    P.fence(sp, 0, [(-0.2, 0.45, 0.26, NIGHT, 0, 0.3), (0.45, 0.62, 0.2, a, GLOW, 0.7), (1.05, 1.17, 0.1, b, GLOW, 0.7)], (5, 1.15, 0.13, STEEL))


rail((0, S['bars'][0]), PINK, CYAN), rail(on('bars', 0, 0), GOLD, PINK), rail((inside[1], launch - 1), CYAN, VIOLET), rail((land1, box[0]), GOLD, ORANGE), rail((box[1], L.len), VIOLET, PINK), rail(inside, CYAN, GOLD), rail((S['tower'][0], inside[0]), CYAN, GOLD), rail(box, PINK, GOLD)
for sp, cl in (((0, S['bars'][0] - 2), CYAN), ((inside[1] + 4, launch - 16), PINK), ((land1 + 6, box[0]), GOLD), ((box[1] + 4, L.len), CYAN), (on('bars', 2, -2), GOLD), ((inside[0], inside[1]), MINT)):
    P.sides(sp, 0.7, 0.24, cl, 0.95), P.sides(sp, 1.4, 0.1, 0xFFFFFF, 0.7)
P.line((60, S['bars'][0]), 0, 0.3, PALE, 0.7, 4, 7), P.line((box[1] + 6, L.len - 90), 0, 0.3, PALE, 0.7, 4, 7), P.line((inside[1] + 8, launch - 40), 0, 0.3, PALE, 0.7, 4, 7)
for sp in ((0, launch), (land1, L.len)):
    P.slab(sp, 1.7, NIGHT, INK, 0.7, 0.35)
P.sky((0, launch), 13, 4), P.sky((launch, land1), 17, 6), P.sky((land1, L.len), 13, 4), P.sky(inside, 64, 6), P.sky(box, 36, 6)


def both(g_, col, rough=0.4, code=0): P.m.face(g_, col, rough, code), P.m.face(g_[::-1], col, rough, code)


def ball(p, r, cols, sides=18, code=0, rough=0.4):
    a = np.linspace(-math.pi / 2, math.pi / 2, len(cols) + 1)
    P.lathe(p, [(max(r * math.cos(v), 0.01), r * math.sin(v)) for v in a], list(cols), sides, rough, code)


def tag(p, x, y, w, h, col, k=0.6):
    """A flat lit panel, w and h half sizes, facing x cross y."""
    f = np.cross(x, y)
    P.m.face([p - x * w - y * h, p + x * w - y * h, p + x * w + y * h, p - x * w + y * h], col, k, GLOW)
    return f


for s_ in np.arange(20, L.len - 10, 46):                                                                          # it floats on engines
    if inside[0] - 20 < s_ < inside[1] + 10 or launch - 6 < s_ < land1 + 8 or box[0] - 10 < s_ < box[1] + 10:
        continue
    q, t, r = P.spot(s_)
    P.lathe(q - UP * 1.7, [(0.02, -7), (2.4, -6.2), (4.4, -3.4), (5, -1), (5, 0)], [CYAN, STEEL, NIGHT, STEEL], 14, 0.3)
    P.lathe(q - UP * 8, [(2.3, 0.6), (3.6, -3.5), (1.0, -12), (0.02, -20)], (CYAN, 0x7AA8FF, VIOLET), 12, 0.22, GLOW)

# ---- the evening -----------------------------------------------------------------------------------------------------
SUN = V(1700, 150, -330)
f = norm(-SUN * [1, 0, 1])
x = np.cross(UP, f)
n = 54
for k in range(n):                                                                                                   # a striped sun, half down
    h0, h1 = -1 + 2 * k / n, -1 + 2 * (k + 1) / n
    if h1 < -0.62:
        continue
    gap = 0.0 if h0 > 0.42 else 0.72 * (0.42 - h0) / 1.1
    band = (k % 4) / 4
    if band < gap:
        continue
    w0, w1 = math.sqrt(max(0, 1 - h0 * h0)), math.sqrt(max(0, 1 - h1 * h1))
    cl = tint(0xFF2F92, 0xFFD83A, np.clip((h0 + 0.7) / 1.5, 0, 1))
    g_ = [SUN + (x * -w0 + UP * h0) * 420, SUN + (x * w0 + UP * h0) * 420, SUN + (x * w1 + UP * h1) * 420, SUN + (x * -w1 + UP * h1) * 420]
    P.m.face(g_ if np.cross(g_[1] - g_[0], g_[2] - g_[0]) @ f > 0 else g_[::-1], cl, 0.55, GLOW)
for k in range(46):                                                                                                    # hills beyond, drawn in lines
    a = k * 2 * math.pi / 46
    for ring_, (d, hh, col) in enumerate(((1150, 210, 0x4A2A8E), (1330, 330, 0x3A2078))):
        a2 = a + ring_ * 0.07
        o = V(math.cos(a2) * d, -40, math.sin(a2) * d)
        if abs(math.atan2(SUN[2], SUN[0]) - math.atan2(o[2], o[0])) < 0.23:
            continue
        w, h = R.uniform(110, 170), R.uniform(0.35, 1.0) * hh
        e = V(-math.sin(a2), 0, math.cos(a2))
        i_ = -norm(V(math.cos(a2), 0, math.sin(a2)))
        top = o + UP * h + e * R.uniform(-30, 30)
        b = [o - e * w, o + i_ * w * 0.7, o + e * w]
        for p, q_ in zip(b, b[1:]):
            g_ = [p, q_, top]
            P.m.face(g_ if np.cross(g_[1] - g_[0], g_[2] - g_[0]) @ i_ > 0 else g_[::-1], col, 0.9)
            for u in (0.0, 0.5, 1.0):
                P.tube([mix(p, q_, u), top], [1.5, 0.6], (PINK, VIOLET)[ring_], 4, 0.4, GLOW, caps=False)
            for v in (0.25, 0.5, 0.75):
                P.tube([mix(p, top, v), mix(q_, top, v)], 1.0, (PINK, VIOLET)[ring_], 4, 0.4, GLOW, caps=False)


# ---- the strip ----------------------------------------------------------------------------------------------------------
def palm(p, h, yaw, a=PINK, b=CYAN):
    """A palm tree bent out of neon tube."""
    d = V(math.sin(yaw), 0, math.cos(yaw))
    pts = [p + d * (u * u * 2.4) + UP * h * u for u in np.linspace(0, 1, 7)]
    P.tube(pts, [0.5, 0.42, 0.36, 0.32, 0.3, 0.28, 0.3], NIGHT, 7, 0.4)
    for u in np.linspace(0.08, 0.95, 9):
        i = int(u * 6)
        q = mix(pts[i], pts[min(6, i + 1)], u * 6 - i)
        P.lathe(q, [(0.5, 0), (0.5, 0.2)], a, 8, 0.8, GLOW)
    top = pts[-1]
    for k in range(8):
        e = V(math.cos(k * 0.785 + yaw), 0, math.sin(k * 0.785 + yaw))
        ln = 4.6
        sp = [top + e * ln * u + UP * (1.5 * math.sin(u * 2.6) - 2.0 * u * u) for u in np.linspace(0, 1, 6)]
        P.tube(sp, 0.13, b, 5, 0.85, GLOW, caps=False)
        for i in range(1, 6):
            s1 = np.cross(UP, e)
            wd = 1.0 * math.sin(math.pi * min(0.9, i / 5.5)) + 0.15
            both([sp[i - 1], sp[i] + s1 * wd - UP * 0.35, sp[i]], tint(b, NIGHT, 0.45), 0.4), both([sp[i - 1], sp[i] - s1 * wd - UP * 0.35, sp[i]], tint(b, NIGHT, 0.6), 0.4)
    ball(top - UP * 0.3 + d * 0.3, 0.45, (GOLD,) * 4, 8, GLOW, 0.8)


for k, s_ in enumerate(np.arange(L.len - 92, L.len + S['bars'][0] - 20, 15.0)):
    for sd in (-1, 1):
        o, t, r = P.edge(s_, sd, 2.6)
        P.m.box(o - UP * 0.9, (3.0, 1.1, 2.2), NIGHT, t, r, 0.4), P.m.box(o + UP * 0.24, (3.05, 0.1, 2.25), (PINK, CYAN)[k % 2], t, r, 0.7, GLOW)
        palm(o, R.uniform(9, 11), math.atan2(-r[0] * sd, -r[2] * sd), *((PINK, CYAN) if k % 2 else (CYAN, PINK)))
SIGNS = []


def tower(x, z, w, d, h, y0=-30.0, col=NIGHT, glow=PINK, style=0):
    """A building of its own shape: floors of lit windows and an outline of tube."""
    o = V(x, y0, z)
    rows = max(3, int(h / 7))
    P.m.box(o + UP * h / 2, (w, h / 2, d), col, rough=0.35)
    for sx, sz, hw, ax in ((1, 0, d, ez), (-1, 0, d, ez), (0, 1, w, ex), (0, -1, w, ex)):
        n_ = V(sx, 0, sz)
        c0 = o + n_ * (w if sx else d) + n_ * 0.06
        nc = max(2, int(hw * 2 / 4.2))
        for i in range(rows):
            y = (i + 0.6) * h / rows
            if y0 + y < 2:
                continue
            j = 0
            while j < nc:
                run = R.choice((1, 1, 2, 3))
                if R.random() < 0.5:
                    e = min(nc, j + run)
                    u0, u1 = (j + 0.15) / nc * 2 - 1, (e - 0.15) / nc * 2 - 1
                    ax_ = ax if np.cross(ax, UP) @ n_ > 0 else -ax
                    tag(c0 + ax_ * (u0 + u1) / 2 * hw + UP * y, ax_, UP, (u1 - u0) / 2 * hw, h / rows * 0.22, R.choice((0xFFD8A0, 0xFFC080, 0xB8A0FF, 0x90D8FF, 0xFFA0D0)), 0.24)
                j += run
    top = o + UP * h
    cs = [top + V(a * w, 0, b * d) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    for a, b in zip(cs, cs[1:] + cs[:1]):
        P.tube([a, b], 0.35, glow, 6, 0.7, GLOW), P.tube([a, a - UP * min(h, 60)], 0.28, glow, 5, 0.6, GLOW)
    if style == 1:
        P.lathe(top, [(min(w, d) * 0.8, 0), (min(w, d) * 0.6, 7), (min(w, d) * 0.25, 13), (0.5, 15), (0.1, 30)], [STEEL, NIGHT, STEEL, glow], 4, 0.35, yaw=math.pi / 4)
    elif style == 2:
        P.lathe(top, [(min(w, d) * 0.9, 0), (min(w, d) * 0.9, 3), (min(w, d) * 0.7, 3.2)] + [(min(w, d) * 0.7 * math.cos(a), 3.2 + min(w, d) * 0.7 * math.sin(a)) for a in np.linspace(0.2, 1.5, 6)], [NIGHT, glow, STEEL, STEEL, VIOLET, STEEL, VIOLET, STEEL], 18, 0.3)
    elif style == 3:
        P.tube([top, top + UP * 22], [0.8, 0.2], STEEL, 6), P.lathe(top + UP * 12, [(0.5, -0.5), (5, 0), (0.5, 0.5)], glow, 20, 0.5, GLOW)


# A boombox as big as a house, on the left of the line
q, t, r = P.spot(34)
BX = q - r * 33 + UP * 9.5
bx = lambda u, y, f_=0.0: BX + t * u + UP * y + r * f_                                                                     # its front looks at the road
P.m.box(BX, (23, 11.5, 6), 0x3A2A78, t, r, 0.35), P.m.box(BX + UP * 10.4, (23.3, 1.4, 6.3), PINK, t, r, 0.4), P.m.box(BX - UP * 10.8, (23.3, 1.0, 6.3), STEEL, t, r, 0.4)
P.m.box(BX - UP * 13.4, (25, 1.6, 10), NIGHT, t, r, 0.5)
P.tube([bx(-19, 11.5), bx(-19, 18), bx(-15, 20), bx(15, 20), bx(19, 18), bx(19, 11.5)], 1.1, STEEL, 10, 0.3)
for sg in (-1, 1):
    for rr, cl, d in ((8.2, PINK if sg < 0 else CYAN, 6.3), (7.4, INK, 6.6)):
        P.cog(bx(sg * 13.6, -1.2, d), r, rr, 32, 0.8, cl, tooth=0.0)
    with P.part(bx(sg * 13.6, -1.2, 7.2), yaw=math.atan2(r[0], r[2]), move=9, args=(0.0, 1, 0, 0)):
        pass_ = True
        P.cog((0, 0, 0), (0, 0, 1), 5.6, 28, 0.8, STEEL, tooth=0.0), P.sculpt((0, 0, 0.2), (-3, -3, -0.4), (3, 3, 2.2), lambda x, y, z: d_egg(x, y, z, (2.6, 2.6, 1.6)), GOLD, 0, 0.4, 0.3)
P.m.box(bx(0, 3.4, 6.2), (4.6, 3.0, 0.3), INK, t, r, 0.3)
for sg in (-1, 1):                                                                                                                  # reels
    with P.part(bx(sg * 2.2, 3.4, 6.8), yaw=math.atan2(r[0], r[2]), move=2, args=(2.2, 0, 0, 0)):
        P.cog((0, 0, 0), (0, 0, 1), 1.6, 8, 0.4, PALE, 0.4, 0, 0.3)
for j in range(12):
    h = 1.0 + 3.6 * abs(math.sin(j * 1.7))
    for i in range(int(h / 0.7)):
        P.m.box(bx(-4.4 + j * 0.8, -6.6 + i * 0.75, 6.2), (0.3, 0.28, 0.2), (MINT, MINT, GOLD, ORANGE, PINK)[min(4, i)], t, r, 0.7, GLOW)
for j in range(5):
    P.m.box(bx(-4 + j * 2, 7.6, 6.2), (0.7, 0.5, 0.5), NEON[j], t, r, 0.4)
for k, (s_, sd) in enumerate(((L.len - 40, 1), (L.len - 14, 1), (12, 1), (L.len - 30, -1), (78, 1))):
    o, t, r = P.edge(s_, sd, 6.4)
    P.m.box(o + r * sd * 2.6 - UP * 1.6, (8.4, 1.2, 5), NIGHT, t, r, 0.4), P.m.box(o + r * sd * 2.6 - UP * 2.8, (8.5, 0.2, 5.1), PINK, t, r, 0.6, GLOW)
    P.crowd(o - UP * 0.4, t, -r * sd, 7.4, 4, (STEEL, NIGHT), (PINK, CYAN, GOLD, MINT, 0xFFFFFF, ORANGE))
q, t, r = P.spot(16)                                                                                                                      # an arch of tube over the start: a triangle inside a triangle
for k, (w, h, cl) in enumerate(((19, 27, PINK), (16.5, 23, CYAN), (14.2, 19.6, GOLD))):
    pts = [q - r * w - UP * 2, q + UP * h, q + r * w - UP * 2]
    P.tube(pts[:2], 0.5, cl, 8, 0.8, GLOW), P.tube(pts[1:], 0.5, cl, 8, 0.8, GLOW)

# ---- the equalizer ----------------------------------------------------------------------------------------------------------------
for k, s_ in enumerate(np.arange(S['bars'][0] + 4, S['bars'][1] - 8, 6.2)):
    for sd in (-1, 1):
        o, t, r = P.edge(s_, sd, 4.4)
        high = 13 + 9 * math.sin(k * 0.62 + (sd > 0) * 1.4) + 5 * math.sin(k * 1.7)
        nseg = max(4, int(high / 1.9) + 5)
        P.m.box(o - UP * 3.0, (2.5, 1.4, 2.5), NIGHT, t, r, 0.4), P.beam(o - r * sd * 4 - UP * 2.2, o - UP * 2.2, 0.6, STEEL)
        with P.part(o + UP * (-10), yaw=math.atan2(r[0], r[2]), move=9, args=(R.uniform(2.6, 4.4), R.uniform(2.2, 3.4), 0, 0)):
            for i in range(nseg):
                u = i / (nseg - 1)
                cl = tint(CYAN, PINK, min(1, u * 1.7)) if u < 0.6 else tint(PINK, GOLD, (u - 0.6) / 0.4)
                P.m.box((0, i * 1.9 + 1, 0), (1.9, 0.72, 1.9), cl, rough=0.24, code=GLOW)

# ---- the tower ------------------------------------------------------------------------------------------------------------------------
i0 = P.run(inside)
mid = V(154, 45, -248) * V(0.96, 1, 0.96)
W0, D0 = 62.0, 58.0                                                                                                                                  # half sizes
YB, YT = 8.0, 128.0
way = (inside[0] - 40, inside[1] + 40)
corners = [mid + V(a * W0, 0, b * D0) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
for a, b in zip(corners, corners[1:] + corners[:1]):
    al = norm(b - a)
    out = np.cross(al, UP)
    out = out if out @ ((a + b) / 2 - mid) > 0 else -out
    a_, b_ = a * [1, 0, 1], b * [1, 0, 1]
    ln = np.linalg.norm(b - a)
    nfl = 13
    for i in range(nfl):                                                                                                                                            # bands of wall and, between them, open floors with lit edges
        y0, y1 = mix(YB, YT, i / nfl), mix(YB, YT, (i + 0.42) / nfl)
        for off, sg, cl in ((0.0, 1, 0x33266E), (-1.4, -1, 0x4A3A92)):
            q_ = [a_ + out * off + UP * y0, b_ + out * off + UP * y0, b_ + out * off + UP * y1, a_ + out * off + UP * y1]
            if np.cross(q_[1] - q_[0], q_[3] - q_[0]) @ (out * sg) < 0:
                q_ = [q_[1], q_[0], q_[3], q_[2]]
            P.wall(q_, al, way=way, wide=2.0, high=15.0, col=cl, cell=1.6, rough=0.3)
        for off in (0.1, -1.5):
            n = int(ln / 5)
            for j in range(n):
                p, e = mix(a_, b_, j / n) + out * off + UP * (y1 + 0.1), mix(a_, b_, (j + 1) / n) + out * off + UP * (y1 + 0.1)
                if P.through(np.array([(p + e) / 2]), P.run(way), 3.0, 16.0)[0]:
                    continue
                P.tube([p, e], 0.2, NEON[(i // 2) % 3], 5, 0.6, GLOW, caps=False)
        ym = mix(YB, YT, (i + 0.71) / nfl)
        n = int(ln / 6.5)
        for j in range(n):                                                                                                                                            # window lights
            p = mix(a_, b_, (j + 0.5) / n) + UP * ym - out * 0.7
            if P.through(p[None], P.run(way), 5.0, 17.0)[0] or R.random() < 0.42:
                continue
            P.m.box(p, (2.4, (YT - YB) / nfl * 0.26, 0.2), R.choice((0xFFC070, 0xFF90C8, 0x70C8FF, 0xB088FF)), al, out, 0.2, GLOW)
    P.m.box(a_ + UP * (YB + YT) / 2, (2.6, (YT - YB) / 2 + 3, 2.6), 0x2A1E5E, rough=0.3)
    P.tube([a_ + out * 2 + norm(a_ - mid * [1, 0, 1]) * 2 + UP * YB, a_ + out * 2 + norm(a_ - mid * [1, 0, 1]) * 2 + UP * (YT + 4)], 0.6, PINK, 7, 0.7, GLOW)
for i in range(1, 9):                                                                                                                                                       # galleries round the hall
    y = 46 + i * 9.2
    d_ = 11 - i * 0.4
    for a, b in zip(corners, corners[1:] + corners[:1]):
        al = norm(b - a)
        inn = norm(mid - (a + b) / 2)
        m_ = (a + b) / 2 * [1, 0, 1] + UP * y + inn * d_ / 2
        hl = np.linalg.norm(b - a) / 2 - 2
        if i == 1 and P.through(np.array([m_ + al * u for u in np.linspace(-hl, hl, 30)]), P.run(way), 3, 16).any():
            continue
        P.m.box(m_, (hl, 0.5, d_ / 2), 0x3A2C7E, al, inn, 0.4), P.m.box(m_ + inn * d_ / 2 + UP * 0.2, (hl, 0.35, 0.2), NEON[i % 6], al, inn, 0.7, GLOW)
        P.m.box(m_ + inn * (d_ / 2 - 0.2) + UP * 1.4, (hl, 0.08, 0.1), PALE, al, inn, 0.3)
        for u in np.arange(-hl + 5, hl - 4, 7.5):                                                                                                                                      # shops and people
            P.m.box(m_ - inn * (d_ / 2 - 0.5) + al * u + UP * 3, (2.7, 2.1, 0.3), R.choice(NEON), al, inn, 0.34, GLOW)
            if R.random() < 0.7:
                p = m_ + inn * (d_ / 2 - 1.4) + al * (u + R.uniform(-2, 2)) + UP * 0.5
                P.lathe(p, [(0.5, 0), (0.55, 1.0), (0.3, 1.5)], R.choice(NEON), 7), ball(p + UP * 1.9, 0.5, (0xFFE0C8,) * 4, 8)
core = mid * [1, 0, 1] + V(-14, 0, 14)
P.lathe(core, [(9, 6), (9, 40), (12, 43), (12, 45), (4.4, 45.4), (4.4, 120)], [NIGHT, STEEL, PINK, 0x3A2C7E, 0x4A3A92], 20, 0.3)                                                               # lifts round a column
for k in range(4):
    a = k * math.pi / 2 + 0.4
    d = V(math.cos(a), 0, math.sin(a))
    P.tube([core + d * 5 + UP * 45, core + d * 5 + UP * 120], 0.3, NEON[k], 6, 0.7, GLOW)
    with P.part(core + d * 7.4 + UP * (76 + 5 * k), move=9, args=(24, 0.32 + 0.07 * k, 0, 0)):
        P.lathe((0, 0, 0), [(0.3, -3.4), (2.0, -2.6), (2.3, 0), (2.0, 2.6), (0.3, 3.4)], [STEEL, 0xBFF0FF, 0xE8FBFF, STEEL], 14, 0.3), P.lathe((0, -2.8, 0), [(2.1, 0), (2.1, 0.4)], GOLD, 14, 0.8, GLOW)
for s_ in np.arange(inside[0] + 8, inside[1], 24):
    P.lamp(P.spot(s_)[0] + UP * 16, 0xFFC8F0, 7e6, 50)
P.lamp(mid + UP * 44, 0xC0A8FF, 9e6, 80)
top = mid * [1, 0, 1] + UP * YT                                                                                                                                                                                    # a crown to tell it by
for k, (w, h) in enumerate(((58, 6), (44, 13), (30, 20), (17, 28))):
    cs = [top + V(a * w, h - 3, b * w * 0.94) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    for a, b in zip(cs, cs[1:] + cs[:1]):
        P.beam(a, b, (1.4, 3.2), 0x3A2C7E, 0.35), P.tube([a + UP * 3.4, b + UP * 3.4], 0.5, NEON[k], 6, 0.7, GLOW)
P.tube([top + UP * 24, top + UP * 78], [2.0, 0.3], STEEL, 8, 0.3)

# ---- the whale ----------------------------------------------------------------------------------------------------------------------------------
qw, tw, rw = P.spot(S['whale'][0] + 104)


def body(x, y, z):                                                                                                                                                                                                    # nose along -x, back up
    ax = np.abs(z)
    k = np.clip((x + 30) / 62, 0, 1)
    bend = 6.5 * np.clip((x - 4) / 30, 0, 2) ** 2
    r_ = 10.6 * np.sin(np.pi * np.clip(k * 0.94 + 0.06, 0, 1) ** 0.55) ** 0.7 + 0.6
    d = (np.sqrt(((y - bend) / 0.92) ** 2 + (z / 1.06) ** 2) - r_) * 0.72
    d = np.maximum(d, np.abs(x - 1) - 31.5)
    d = smin(d, d_egg(x + 16, y + 1, z, (16, 9.6, 10.6)), 3)
    d = smin(d, d_path(x, y, ax, [(-10, -5, 8.5), (-3, -8, 17), (6, -8, 25)], [3.0, 2.4, 0.8]), 1.6)
    tail = np.maximum(d_egg(x - 37 - 0.14 * ax, y - 11.6 - 0.12 * ax, ax - 8, (5.2, 1.3, 10)), -(x - 36.5 + 0.5 * ax - 9 + 9) * 0 - 9)
    return smin(smin(d, tail, 2.2), d_egg(x - 12, y - 12.4, z, (4, 3.2, 0.9)), 1.4)


def body_col(p, n):
    x, y, z = p.T
    k = np.clip((y + 9) / 24, 0, 1)[:, None]
    out = rgb(0x18B8F0) * (1 - k) + rgb(0x4A3AE8) * k
    line = np.abs(((x * 0.42) % 1) - 0.5) < 0.05                                                                                                                                                                                  # drawn in lines, as light is
    ring_ = np.abs(((y * 0.42) % 1) - 0.5) < 0.05
    out[line | ring_] = rgb(0xE8FFFF)
    belly = (y < -3.5 - 0.0 * x) & (x < 6) & (n[:, 1] < -0.1)
    out[belly & (np.abs(((z * 0.55) % 1) - 0.5) < 0.24)] = rgb(PINK)
    out[(np.hypot(x + 22, y + 1.4) < 1.5)] = rgb(0xFFF6C0)
    return out


wy = math.atan2(-rw[0], -rw[2])
with P.part(qw + UP * 31 + tw * -4, yaw=math.atan2(-tw[2] * -1, -tw[0]) if False else math.atan2(tw[2], -tw[0]), move=7, args=(0.13, 0.7, 0, 0)):
    P.sculpt((0, 0, 0), (-34, -14, -28), (50, 26, 28), body, body_col, 0, 0.55, 0.24, GLOW, adaptivity=0.015)
for k in range(46):                                                                                                                                                                                                           # bubbles of light
    p = qw + V(R.gauss(0, 34), 26 + R.gauss(0, 14), R.gauss(0, 34))
    if np.hypot(L.pos[:, 0] - p[0], L.pos[:, 2] - p[2]).min() < 13 and p[1] < 72:
        p = p + UP * 20
    with P.part(p, move=9, args=(R.uniform(1, 3), R.uniform(0.4, 0.9), 0, 0)):
        ball((0, 0, 0), R.uniform(0.3, 1.1), (CYAN, PALE, CYAN), 9, GLOW, 0.5)
for k in range(3):                                                                                                                                                                                                                 # what throws it: three lenses on masts
    a = k * 2.094 + 0.5
    p = qw + V(math.cos(a) * 40, 0, math.sin(a) * 40)
    if np.hypot(L.pos[:, 0] - p[0], L.pos[:, 2] - p[2]).min() < 17:
        continue
    P.tube([p - UP * 60, p + UP * 2], [2.4, 1.4], NIGHT, 8), P.lathe(p + UP * 2, [(1, 0), (3.4, 2.4), (3.4, 3.4), (2.8, 3.4), (0.02, 2.6)], [STEEL, STEEL, PINK, CYAN], 16, 0.3)
P.lamp(qw + UP * 15, 0x60E8FF, 9e6, 60)

# ---- the claw machine ----------------------------------------------------------------------------------------------------------------------------------------
q, t, r = P.spot((box[0] + box[1]) / 2)
B = q
b_ = lambda u, y, v: B + t * u + UP * y + r * v
HX, HZ, HT = 34.0, 31.0, 44.0
P.m.box(b_(0, -8.6, 0), (HX + 2, 7.6, HZ + 2), PINK, t, r, 0.35), P.m.box(b_(0, -1.2, 0), (HX + 2.6, 0.5, HZ + 2.6), GOLD, t, r, 0.3)
for sd in (-1, 1):                                                                                                                                                                                                           # a floor each side, for the prizes
    P.m.box(b_(0, -0.8, sd * (HZ + 12) / 2), (HX, 0.6, (HZ - 12) / 2), 0x5A3AA8, t, r, 0.5)
    for u in (-HX, HX):
        P.m.box(b_(u, HT / 2, sd * HZ), (1.4, HT / 2, 1.4), PINK, t, r, 0.35), P.tube([b_(u * 1.045, 0, sd * HZ * 1.05), b_(u * 1.045, HT, sd * HZ * 1.05)], 0.35, GOLD, 6, 0.8, GLOW)
    P.m.box(b_(0, 3.4, sd * HZ), (HX, 0.5, 0.6), GOLD, t, r, 0.3)
    for u in np.linspace(-HX + 4, HX - 4, 5):                                                                                                                                                                                          # light on the glass
        P.m.face([b_(u, 8, sd * HZ), b_(u + 1.0, 8, sd * HZ), b_(u + 8, 34, sd * HZ), b_(u + 7, 34, sd * HZ)][::sd], 0xF0E0FF, 0.1, GLOW)
P.m.box(b_(0, HT + 3.4, 0), (HX + 2, 3.6, HZ + 2), PINK, t, r, 0.35), P.m.box(b_(0, HT - 0.4, 0), (HX + 2.4, 0.5, HZ + 2.4), GOLD, t, r, 0.3)
for sg in (-1, 1):
    n_ = 13
    for j in range(n_):                                                                                                                                                                                                                      # bulbs round the sign
        for y in (1.2, 5.8):
            ball(b_(sg * (HX + 2.2), HT + y, -HZ + 2 * HZ * j / (n_ - 1)), 0.6, (GOLD, 0xFFF0C0, GOLD), 8, GLOW, 0.9)
    for j, cl in enumerate((CYAN, GOLD, MINT, CYAN, GOLD)):                                                                                                                                                                                          # stars on the sign
        cen = b_(sg * (HX + 2.3), HT + 3.5, -20 + j * 10)
        pts = [cen + (r * math.sin(a) + UP * math.cos(a)) * (2.0 if i % 2 == 0 else 0.85) for i, a in enumerate(np.arange(10) * math.pi / 5)]
        for i in range(10):
            both([cen, pts[i], pts[(i + 1) % 10]], cl, 0.7, GLOW)
rows = [(-0.82, 0.1), (-0.5, 0.0), (-0.2, 0.0), (0.1, 0), (0.4, 0.0), (0.72, 0.1)]


def plush(p, rr, col, yaw, kind):
    """A round stuffed thing with a face."""
    f = V(math.sin(yaw), 0, math.cos(yaw))
    s1 = np.cross(UP, f)
    P.lathe(p, [(max(0.01, rr * math.cos(a)), rr * 0.92 * math.sin(a)) for a in np.linspace(-1.57, 1.57, 9)], [col] * 8, 16, 0.95)
    for sg in (-1, 1):
        if kind == 0:
            P.tube([p + UP * rr * 0.6 + s1 * sg * rr * 0.5, p + UP * rr * 1.25 + s1 * sg * rr * 0.72], [rr * 0.32, 0.05], tint(col, 0, 0.15), 8, 0.95)
        elif kind == 1:
            P.tube([p + UP * rr * 0.75 + s1 * sg * rr * 0.3, p + UP * rr * 1.4 + s1 * sg * rr * 0.4, p + UP * rr * 1.8 + s1 * sg * rr * 0.5], [rr * 0.16, rr * 0.2, rr * 0.1], col, 8, 0.95)
        else:
            ball(p + UP * rr * 0.72 + s1 * sg * rr * 0.6, rr * 0.34, (tint(col, 0, 0.15),) * 5, 10, 0, 0.95)
        ball(p + f * rr * 0.9 + s1 * sg * rr * 0.36 + UP * rr * 0.18, rr * 0.13, (0x201838,) * 4, 8, 0, 0.1)
        ball(p + f * rr * 0.8 + s1 * sg * rr * 0.55 - UP * rr * 0.12, rr * 0.13, (0xFF8AB0,) * 4, 8, 0, 0.9)
    P.sculpt(p + f * rr * 0.78 - UP * rr * 0.16, (-rr * 0.5, -rr * 0.4, -rr * 0.3), (rr * 0.5, rr * 0.4, rr * 0.35), lambda x, y, z: d_egg(x, y, z, (rr * 0.34, rr * 0.24, rr * 0.24)), 0xFFF4E8, yaw, rr * 0.09, 0.95)


for sd in (-1, 1):
    for i in range(9):
        for j in range(3):
            u = -HX + 5 + i * 7.4 + R.uniform(-1, 1)
            v = sd * (16.4 + j * 5.2 + R.uniform(-0.6, 0.6))
            rr = R.uniform(2.5, 3.5) if j else R.uniform(2.2, 2.8)
            hh = j * 2.6
            f_ = -r * sd
            plush(b_(u, hh + rr * 0.8, v), rr, R.choice((PINK, CYAN, GOLD, 0xB48AFF, MINT, ORANGE, 0xFFF0F6)), math.atan2(f_[0], f_[2]) + R.uniform(-0.5, 0.5), (i + j) % 3)
P.beam(b_(-HX, HT - 4, -8), b_(HX, HT - 4, -8), 0.6, STEEL), P.beam(b_(-HX, HT - 4, 8), b_(HX, HT - 4, 8), 0.6, STEEL), P.m.box(b_(0, HT - 4.4, 0), (3, 1.4, 10), GOLD, t, r, 0.3)
with P.part(b_(0, HT - 5, 0), yaw=math.atan2(-r[2] * 0 + t[2] * -1, t[0]), move=7, args=(0.34, 0.9, 0, 0)):                                                                                                                                                              # and the claw itself
    P.tube([(0, 0, 0), (0, -13, 0)], 0.5, PALE, 8, 0.2), P.lathe((0, -16.4, 0), [(0.6, 3.6), (2.6, 2.6), (3.0, 0.6), (1.6, 0)], [STEEL, GOLD, STEEL], 16, 0.25)
    for k in range(3):
        a = k * 2.094 + 0.3
        d = V(math.cos(a), 0, math.sin(a))
        P.tube([d * 2.2 - UP * 15.4, d * 5.4 - UP * 17.4, d * 5.8 - UP * 21, d * 3.0 - UP * 24], [0.7, 0.7, 0.6, 0.3], PALE, 8, 0.2)
        P.tube([d * 5.2 - UP * 17.4, d * 5.6 - UP * 17.6], 1.0, PINK, 10, 0.4)
    plush(V(0, -20.8, 0), 3.4, 0xFFE060, 1.2, 1)
o = b_(-HX - 5, -4, 21)                                                                                                                                                                                                                                                              # its stick and its button, by the way in
P.m.box(o, (5, 3, 9), 0x5A3AA8, t, r, 0.35)
P.tube([o + UP * 3 - r * 4, o + UP * 9.5 - r * 4 - t * 1.2], 0.6, PALE, 8, 0.2), ball(o + UP * 11 - r * 4 - t * 1.4, 2.1, (0xE02A50, 0xFF4A6A, 0xFF7A90, 0xFF9AAA), 16, 0, 0.15)
P.lathe(o + UP * 3 + r * 4.4, [(2.8, 0), (2.8, 0.7), (2.1, 0.8), (2.1, 1.6), (0.02, 1.7)], [GOLD, GOLD, MINT, MINT], 20, 0.3)
for u in (-18, 14):
    P.lamp(b_(u, 26, 0), 0xFFD0F0, 8e6, 50)

# ---- the rays -----------------------------------------------------------------------------------------------------------------------------------------------------------
for k, s_ in enumerate(np.arange(box[1] + 16, L.len - 100, 11.5)):
    q, t, r = P.spot(s_)
    a0 = 0.16 * math.sin(k * 0.5)
    cl = (PINK, VIOLET, CYAN)[k % 3]
    pts = [q + r * (math.sin(a + a0) * 17.5) + UP * (6.6 + math.cos(a + a0) * 17.5) for a in (0, 2.094, 4.189)]
    for a, b in zip(pts, pts[1:] + pts[:1]):
        P.tube([a, b], 0.42, cl, 7, 0.75, GLOW)
        P.tube([a + t * 1.6, b + t * 1.6], 0.5, NIGHT, 6, 0.3)

# ---- the city, up to its neck in cloud -------------------------------------------------------------------------------------------------------------------------------------------
near_ = lambda x, z: np.hypot(L.pos[:, 0] - x, L.pos[:, 2] - z).min()
sites = []
for k in range(900):
    x, z = R.uniform(-520, 460), R.uniform(-540, 380)
    w = R.uniform(12, 20)
    if near_(x, z) < w + 30 or any(math.hypot(x - a, z - b) < w + e + 9 for a, b, e in sites) or (abs(x - mid[0]) < W0 + w + 14 and abs(z - mid[2]) < D0 + w + 14) or (abs(x - B[0]) < 66 and abs(z - B[2]) < 62):
        continue
    if x > 180 and -150 < z < 70 and x < 460 and abs(z + 0.2 * x - 10) < 90:                                                                                                                                                                                                   # leave the sun its place
        continue
    sites.append((x, z, w))
    if len(sites) > 84:
        break
for k, (x, z, w) in enumerate(sites):
    d = near_(x, z)
    far_ = min(1, (d - 40) / 160)
    top_ = R.uniform(34, 62) if d < 70 else R.uniform(46, 120)
    if k % 5 == 4 and d > 60:
        c.prop(R.choice(('tower0', 'tower1', 'tower2')), V(x, top_ - 96, z), R.choice((0, 1.571, 3.142)), R.uniform(1.0, 1.4))
    else:
        tower(x, z, w * R.uniform(0.7, 1.0), w * R.uniform(0.7, 1.0), top_ + 16, -16, tint(NIGHT, 0x4A2A80, R.random() * 0.7), NEON[k % 6], k % 4)
for k, (s_, sd, nm) in enumerate(((130, 1, 'billboard0'), (S['bars'][0] - 26, 1, 'billboard1'), (S['whale'][0] + 36, 1, 'billboard2'), (S['whale'][0] + 196, -1, 'billboard0'), (S['leap'][0] - 34, 1, 'billboard1'), (box[1] + 70, 1, 'billboard2'), (L.len - 128, -1, 'billboard0'))):
    o, t, r = P.edge(s_, sd, 13)
    f_ = norm(-r * sd - t * 0.9)
    c.prop(nm, o - UP * 3, turned(f_), 1.5), P.tube([o - UP * 40, o - UP * 2], 1.0, STEEL, 8)
for k in range(16):                                                                                                                                                                                                                                                                                     # traffic
    q = V(-30 + R.uniform(-90, 90), R.uniform(62, 100), -100 + R.uniform(-60, 60))
    c.prop(('flyer0', 'flyer1')[k % 2], tuple(q), 0, 1.6, move=3, args=(R.uniform(110, 260), R.uniform(0, 6), R.choice((-1, 1)) * R.uniform(0.09, 0.17), 0))
c.prop('airship', (-20, 104, -90), 0, 2.2, move=3, args=(150, 2, 0.05, 0))

# ---- what there is to do ------------------------------------------------------------------------------------------------------------------------------------------------------------------------
P.boxes(L.len + 66, -5.4, -1.8, 1.8, 5.4)
P.boxes(S['bars'][0] + 60, -4.8, 0, 4.8)
P.boxes(S['tower'][0] + 92, -4.8, 0, 4.8)
P.boxes(S['whale'][0] + 84, -4.8, 0, 4.8)
P.boxes(S['whale'][0] + 226, -4.8, 0, 4.8)
P.boxes(S['rays'][0] + 34, -4.8, 0, 4.8)
P.pads((104, -4.6), (S['bars'][0] + 14, 0), (S['bars'][0] + 112, 0), (S['tower'][0] + 62, -4.8), (S['whale'][0] + 140, 4.8), (S['whale'][0] + 252, -4.8), (launch - 28, 0), (box[0] + 34, 0), (S['rays'][0] + 84, -4.8), (L.len - 128, -4.6))
P.kick(L.len - 74, 4.8, 2.4), P.kick(S['bars'][0] + 90, -5.0), P.kick(S['bars'][0] + 90, 5.0)
c.mark('hover', S['whale'][0] + 14, 0, S['leap'][0] - 60)
c.mark('mover', S['bars'][0] + 34, 0.7, 1.0), c.mark('mover', S['bars'][0] + 134, 0.7, 1.2)
P.machine('spring', box[0] + 14, 5.2, 1.0), P.machine('spring', box[0] + 14, -5.2, 1.0)
P.save(0)
