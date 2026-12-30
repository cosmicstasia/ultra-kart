"""Orbit Station: off the docks and through the hubs of two turning wheels, over the solar sails, in by the gap in a
telescope's mirror and out across the dark to a comet, then home by the stretch of road that nobody has finished building.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from place import *

np.seterr(over='ignore')
P = Place('orbit', [
    #  x     z     y    half  left   right
    (-40,     0, 40.0, 10.0, 11.2, 11.2, 'dock'),
    (30,      0, 40.0, 10.0, 11.2, 11.2),
    (88,      0, 40.0, 9.4,  10.6, 10.6, 'wheel'),
    (150,     0, 40.0, 9.4,  10.6, 10.6),
    (214,     0, 40.0, 9.4,  10.6, 10.6),
    (262,    12, 41.0, 9.4,  10.6, 10.6),
    (294,    52, 43.0, 9.6,  10.8, 10.8, 'sails'),
    (284,   104, 45.0, 9.6,  10.8, 10.8),
    (256,   146, 47.0, 9.6,  10.8, 10.8),
    (270,   196, 49.0, 9.6,  10.8, 10.8),
    (262,   246, 52.0, 9.4,  10.6, 10.6),
    (222,   276, 55.0, 9.2,  10.4, 10.4, 'mirror'),
    (170,   280, 58.0, 9.2,  10.4, 10.4),
    (110,   280, 61.0, 9.2,  10.4, 10.4),
    (50,    280, 62.0, 9.2,  10.4, 10.4),
    (-10,   276, 50.0, 9.2,  10.4, 10.4),
    (-70,   270, 38.0, 9.8,  11.2, 11.2, 'comet'),
    (-122,  266, 36.0, 9.2,  10.4, 10.4),
    (-166,  242, 36.0, 9.2,  10.4, 10.4),
    (-180,  196, 37.0, 9.2,  10.4, 10.4),
    (-160,  152, 38.6, 9.2,  10.4, 10.4, 'yard'),
    (-166,  108, 40.0, 9.2,  10.4, 10.4),
    (-196,   72, 40.0, 9.2,  10.4, 10.4),
    (-196,   28, 40.0, 9.2,  10.4, 10.4),
    (-164,    2, 40.0, 9.6,  10.8, 10.8),
    (-110,    0, 40.0, 10.0, 11.2, 11.2),
], ['space'], seed=23)
L, S, c, R, on = P.L, P.S, P.c, P.R, P.on
V = lambda x, y, z: np.array([x, y, z], float)
ex, ez = V(1, 0, 0), V(0, 0, 1)
WHITE, GREY, DARK, ORANGE, GOLD, CYAN, PINK, BLUE, FOIL, ICE, RED = 0xF2F4F8, 0xA8B0C0, 0x2A3044, 0xFF7A22, 0xFFC23A, 0x4AE0FF, 0xFF5AB8, 0x2A4AC8, 0xE8A030, 0xBFE8FF, 0xE03A3A
P.deck((0, L.len))
P.flat(on('dock', -40, 0))
launch, land1 = S['comet'][0] - 122, S['comet'][0] - 4
P.flight(launch, land1, ((0.22, 4, 1.4), (0.5, -4, 2.2), (0.78, 3, 1.4)))
jump_ = S['yard'][0] + 62
P.jump(jump_, 16)
hub = (S['wheel'][0] + 6, S['wheel'][0] + 128)
ice = (S['comet'][0] + 8, S['yard'][0] - 10)

# ---- the road ------------------------------------------------------------------------------------------------
P.lay((2, hub, 4), (1, on('sails', 4, -4), 4), (2, (S['mirror'][0] + 20, launch), 4), (3, (ice[0] - 4, ice[1] + 4), 5), (2, (jump_ - 26, jump_ + 42), 2), soft=1)
P.walls()
tube = lambda a, b: ([(0.35, 0.5, 0.1, WHITE, 0, 0.3), (0.95, 1.15, 0.14, a, 0, 0.3)], (4, 1.3, 0.14, GREY, b))
P.fence((S['yard'][0] - 6, jump_ - 1), 0, *tube(ORANGE, GOLD)), P.fence((jump_ + 17, L.len + hub[0]), 0, *tube(ORANGE, GOLD)), P.fence(hub, 0, *tube(CYAN, CYAN))
P.fence((hub[1], S['mirror'][0]), 0, *tube(0x5A8AFF, CYAN)), P.fence((S['mirror'][0], launch - 1), 0, *tube(GOLD, PINK))
P.curb((ORANGE, WHITE), skip=(hub, (launch - 20, S['yard'][0]), (jump_ - 12, jump_ + 30)))
P.sides((S['yard'][0], jump_ - 14), 0.7, 0.3, GOLD, 0.9), P.sides((jump_ + 24, L.len + hub[0]), 0.7, 0.3, ORANGE, 0.9), P.sides(on('sails', 0, 0), 0.7, 0.3, CYAN, 0.9)
P.line(on('sails', 6, -6), 0, 0.5, CYAN, 0.7, 4, 6)
for s_ in np.arange(S['mirror'][0] + 6, launch - 30, 14):
    P.blot(s_, 0, [(-2, -3.4), (0.4, 0), (-2, 3.4), (-0.6, 3.4), (2.0, 0), (-0.6, -3.4)], GOLD, 0.8)
P.slab((S['yard'][0] - 4, jump_), 1.8, GREY, DARK, 0.8, 0.4), P.slab((jump_ + 16, L.len + hub[0] + 2), 1.8, WHITE, DARK, 0.8, 0.4), P.slab(hub, 1.4, GREY, DARK, 0.6, 0.4)
P.slab((hub[1] - 2, S['mirror'][0] + 4), 1.0, FOIL, 0x8A5A20, 0.6, 0.3), P.slab((S['mirror'][0] + 2, launch), 1.6, WHITE, DARK, 0.8, 0.4), P.slab((land1, ice[0] + 6), 1.8, WHITE, DARK, 0.8, 0.4)
for sp, w in (((0, hub[0]), 15), (hub, 19), ((hub[1], launch), 15), ((launch, land1), 17), ((land1, L.len), 14)):
    P.sky(sp, w, 5)
P.truss((S['yard'][0] + 14, jump_ - 14), 8.0, ORANGE, 6, 0.24)


def ball(p, r, cols, sides=18, code=0, rough=0.4):
    a = np.linspace(-math.pi / 2, math.pi / 2, len(cols) + 1)
    P.lathe(p, [(max(r * math.cos(v), 0.01), r * math.sin(v)) for v in a], list(cols), sides, rough, code)


def both(g_, col, rough=0.4, code=0, back=None):
    P.m.face(g_, col, rough, code), P.m.face(g_[::-1], col if back is None else back, rough, code if back is None else 0)


def ringed(o, ax, r, w, n, cols, rough=0.35, code=0, hw=None):
    """A hoop of square section: r out to its middle, w half its depth, hw half its length along the axis."""
    ax = norm(np.asarray(ax, float))
    u = norm(np.cross(ax, V(0.2, 1, 0.3)))
    v = np.cross(ax, u)
    hw = w if hw is None else hw
    for k in range(n):
        a, b = k * 2 * math.pi / n, (k + 1) * 2 * math.pi / n
        da, db = u * math.cos(a) + v * math.sin(a), u * math.cos(b) + v * math.sin(b)
        cl = cols[k % len(cols)]
        q = lambda d, rr, h: np.asarray(o, float) + d * rr + ax * h
        for (r0, h0), (r1, h1) in (((r - w, -hw), (r + w, -hw)), ((r + w, -hw), (r + w, hw)), ((r + w, hw), (r - w, hw)), ((r - w, hw), (r - w, -hw))):
            g_ = [q(da, r0, h0), q(da, r1, h1), q(db, r1, h1), q(db, r0, h0)]
            mid = sum(g_) / 4 - (np.asarray(o, float) + (da + db) / 2 * r)
            P.m.face(g_ if np.cross(g_[1] - g_[0], g_[2] - g_[0]) @ mid > 0 else g_[::-1], cl, rough, code)


def solar(o, u, v, n=4, m=2, size=7.0, frame=GOLD):
    """A wing of solar cells, from o out along u."""
    w = norm(np.cross(u, v))
    for i in range(n):
        for j in range(m):
            g_ = [o + u * (i * size + a * (size - 0.5) + 0.25) + v * ((j - m / 2) * size + b * (size - 0.5) + 0.25) for a, b in ((0, 0), (1, 0), (1, 1), (0, 1))]
            both(g_, (0x1E3AA8, 0x2A54D0)[(i + j) % 2], 0.12)
            for k in (1, 2):
                a, b = mix(g_[0], g_[1], k / 3), mix(g_[3], g_[2], k / 3)
                P.beam(a, b, 0.07, 0x9AB8FF, 0.3)
    for j in range(m + 1):
        a = o + v * (j - m / 2) * size
        P.beam(a, a + u * n * size, 0.16, frame, 0.3)
    P.beam(o - u * 2, o + u * n * size, 0.4, GREY, 0.4, up=w)


# ---- the planet it all goes round ---------------------------------------------------------------------------------
PL = V(-300, -90, -820)
bands = [0x2E5AA8, 0x3A78C8, 0x58A8DC, 0x8AD0E8, 0xE8F0DC, 0xF4D8A8, 0xE8A878, 0xF0C89A, 0xF8E8C8, 0x9AD8E0, 0x58B0D8, 0x7AC8E8, 0xD8ECE8, 0x5AA0D0, 0x3A74C0, 0x2E58A8]
nb = 48
prof = [(max(0.1, 330 * math.cos(a)), 330 * math.sin(a)) for a in np.linspace(-math.pi / 2, math.pi / 2, nb + 1)]
with P.part(PL, tilt=0.36, roll=-0.3, args=(0.015, 0, 0, 0)):
    P.lathe((0, 0, 0), prof, [tint(bands[int(k / nb * 16)], bands[min(15, int(k / nb * 16) + 1)], (k / nb * 16) % 1) if k % 5 else tint(bands[int(k / nb * 16)], 0xFFFFFF, 0.25) for k in range(nb)], 64, 0.95)
    for k in range(5):                                                                                                 # storms
        a, h = k * 1.9 + 1, (-0.35, 0.2, 0.45, -0.1, 0.05)[k]
        d = V(math.cos(a) * math.cos(h), math.sin(h), math.sin(a) * math.cos(h))
        x = norm(np.cross(UP, d))
        y = np.cross(d, x)
        for j, (w, cl) in enumerate(((38, 0xF8F0E0), (28, 0xE8906A), (16, 0xF8D0A0))):
            pts = [norm(d * 330 + x * math.cos(q) * w * 1.7 + y * math.sin(q) * w * 0.8) * (331 + j * 0.8) for q in np.linspace(0, 2 * math.pi, 21)[:-1]]
            P.m.face(pts if np.cross(pts[1] - pts[0], pts[2] - pts[0]) @ d > 0 else pts[::-1], cl, 0.95)
    for r0, r1, cl in ((420, 452, 0xC8B090), (456, 500, 0xF0DDB8), (503, 540, 0xD8B888), (556, 590, 0xF8ECD0), (593, 602, 0xB89A78), (612, 640, 0xD8C8B0)):
        n = 96
        for k in range(n):
            a, b = k * 2 * math.pi / n, (k + 1) * 2 * math.pi / n
            both([V(math.cos(a) * r0, 0, math.sin(a) * r0), V(math.cos(b) * r0, 0, math.sin(b) * r0), V(math.cos(b) * r1, 0, math.sin(b) * r1), V(math.cos(a) * r1, 0, math.sin(a) * r1)], cl, 0.9)
for p, r, cs in ((V(560, 190, 380), 46, (0xB86A4A, 0xD88A5A, 0xE8A878, 0xD0805A, 0xB0603E)), (V(-520, 120, 420), 30, (0x8A8AB8, 0xA8A8D0, 0xC0C0E0, 0x9A9AC8)), (V(420, -160, -520), 70, (0x3A8A7A, 0x5AB89A, 0x9AE0B8, 0x4AA088))):
    ball(p, r, [cs[k * len(cs) // 14] for k in range(14)], 30, 0, 0.95)

# ---- the docks ------------------------------------------------------------------------------------------------------------


def shuttle(o, f, col=ORANGE, sc=1.0):
    """A stubby ship, nose along f."""
    f = norm(np.asarray(f, float))
    x = np.cross(UP, f)
    q = lambda a, b, d: o + (x * a + UP * b + f * d) * sc
    P.tube([q(0, 4, -13), q(0, 4, -11), q(0, 4.2, 4), q(0, 3.8, 10), q(0, 3.0, 14.4), q(0, 2.7, 15.6)], [v * sc for v in (3.0, 4.2, 4.4, 3.5, 1.7, 0.3)], WHITE, 18, 0.3)
    P.tube([q(0, 4.2, -4), q(0, 4.2, -1)], 4.48 * sc, col, 18, 0.3), P.tube([q(0, 3.3, 12.5), q(0, 2.7, 15.7)], [2.55 * sc, 0.2], col, 16, 0.3)
    P.sculpt(q(0, 6.6, 7.4), (-3, -2, -3), (3, 2.4, 3.4), lambda a, b, d: d_egg(a, b, d, (2.5, 1.7, 3.0)), 0x1E3A6A, math.atan2(f[0], f[2]), 0.4, 0.05, scale=sc)
    for sg in (-1, 1):
        g_ = [q(sg * 3.6, 2.6, 2), q(sg * 11.5, 2.0, -8), q(sg * 11.5, 2.0, -11.5), q(sg * 3.6, 2.6, -11)]
        both(g_, WHITE, 0.4), P.beam(g_[1], g_[2], 0.6 * sc, col), P.beam(g_[0], g_[1], 0.35 * sc, col)
        P.tube([q(sg * 4.4, 3, -14.4), q(sg * 4.4, 3, -9)], [1.9 * sc, 1.3 * sc], DARK, 12), P.tube([q(sg * 4.4, 3, -14.6), q(sg * 4.4, 3, -14.3)], 1.4 * sc, CYAN, 12, 0.5, GLOW)
        P.beam(q(sg * 3, -0.2, -6), q(sg * 2.4, 2, -6), 0.35 * sc, DARK), P.beam(q(0, -0.2, 8), q(0, 1.6, 8), 0.35 * sc, DARK)
    g_ = [q(0, 7.8, -5), q(0, 14, -12), q(0, 14, -14.5), q(0, 7.4, -12)]
    both(g_, col, 0.4)


def pad(x, z, r, y=39.0, col=0x5A6478):
    P.lathe(V(x, y, z), [(2, -12), (r * 0.6, -7), (r + 1, -2.4), (r + 1, 0), (r - 1.4, 0), (r - 1.4, 0.05), (0.02, 0.05)], [DARK, GREY, ORANGE, WHITE, GOLD, col], 32, 0.4)
    P.lathe(V(x, y + 0.1, z), [(r * 0.55, 0), (r * 0.45, 0)], GOLD, 32, 0.5)
    for k in range(12):
        a = k * math.pi / 6
        ball(V(x + math.cos(a) * r, y + 0.4, z + math.sin(a) * r), 0.45, (GOLD, WHITE), 7, GLOW, 0.8)


for x, z, r, col, f in ((-66, 40, 18, ORANGE, (0.5, 0, -1)), (-10, 44, 20, BLUE, (-0.3, 0, -1)), (50, 40, 17, PINK, (-0.8, 0, -1)), (-40, -40, 18, BLUE, (0.6, 0, 1)), (24, -42, 19, ORANGE, (-0.2, 0, 1)), (-104, -38, 16, PINK, (0.4, 0, 1))):
    pad(x, z, r), shuttle(V(x, 39.2, z), f, col, 0.95 if r > 17 else 0.8)
    sg = 1 if z > 0 else -1
    P.beam(V(x, 38, z - sg * r), V(x, 38.6, sg * 11), (2.2, 0.5), GREY), P.beam(V(x, 36.6, z - sg * r), V(x, 37, sg * 11), 0.5, DARK)
for s_, sd in ((L.len - 44, 1), (L.len - 14, 1), (12, 1), (L.len - 28, -1), (30, -1)):
    o, t, r = P.edge(s_, sd, 3.2)
    P.m.box(o + r * sd * 3 - UP * 1.3, (8.2, 1, 5), WHITE, t, r, 0.4), P.m.box(o + r * sd * 3 - UP * 2.6, (7, 0.5, 4), ORANGE, t, r, 0.4)
    P.crowd(o - UP * 0.2, t, -r * sd, 7.4, 4, (WHITE, GREY), (ORANGE, GOLD, CYAN, PINK, 0x6ADC8A, WHITE))
    for a in (-1, 1):
        P.tube([o + t * a * 8 + r * sd * w + UP * h for w, h in ((-0.5, 0), (-1.2, 5), (1, 9.5), (5, 11), (8, 8), (8, 0))], 0.35, ORANGE, 8, 0.3)
    P.tube([o + r * sd * 1 + UP * 9.5 - t * 8, o + r * sd * 1 + UP * 9.5 + t * 8], 0.3, CYAN, 7, 0.5, GLOW), P.tube([o + r * sd * 5 + UP * 11 - t * 8, o + r * sd * 5 + UP * 11 + t * 8], 0.35, ORANGE, 7)
for s_ in list(np.arange(L.len - 96, L.len, 26)) + [16, 44, 72]:                                                          # lamp gantries, white with a glowing bar
    P.arcs((s_, s_), 5, 13.5, 0.55, [WHITE, WHITE, ORANGE], 0.8, 14, 0.3, 0, 0.55)
    q, t, r = P.spot(s_)
    P.tube([q + UP * 12.4 - r * 6, q + UP * 12.4 + r * 6], 0.28, CYAN, 7, 0.7, GLOW)


def astronaut(p, yaw, col, k):
    """Somebody out for a float."""
    with P.part(p, yaw=yaw, tilt=R.uniform(-0.5, 0.5), roll=R.uniform(-0.6, 0.6), move=1, args=(0.5 + 0.1 * k, 0, 0, 0)):
        P.sculpt((0, 0, 0), (-2.4, -3, -2), (2.4, 3.6, 2), lambda x, y, z: smin(smin(d_egg(x, y, z, (1.0, 1.3, 0.8)), d_path(np.abs(x), y, z, [(0.8, 0.6, 0), (1.6, 0.9 + 0.3, 0.3), (1.9, 2.2, 0.5)], [0.42, 0.4, 0.42]), 0.2), d_path(np.abs(x), y, z, [(0.45, -0.9, 0), (0.6, -1.8, 0.3), (0.7, -2.5, 0)], [0.5, 0.45, 0.5]), 0.2), lambda q, n: np.where(((np.abs(q[:, 1] - 1.7) < 0.14) & (np.abs(q[:, 0]) > 1.2))[:, None], rgb(col), rgb(WHITE)), 0, 0.16, 0.6)
        ball((0, 1.95, 0), 1.05, (WHITE,) * 8, 16), P.sculpt((0, 1.95, 0.42), (-1, -1, -1), (1, 1, 1), lambda x, y, z: d_egg(x, y, z, (0.86, 0.68, 0.74)), GOLD, 0, 0.16, 0.05)
        P.m.box((0, 0.4, -1.1), (0.8, 1.0, 0.4), col, rough=0.5)


for k, (x, y, z, w) in enumerate(((-20, 52, 24, 3), (10, 50, -20, 0.3), (-84, 54, 20, 2.6), (62, 55, 20, 3.6), (128, 60, 26, 3.4), (246, 60, 40, 4.6), (240, 62, 130, 1.6), (-150, 54, 96, 1.2), (-214, 50, 50, 1.4))):
    astronaut(V(x, y, z), w, (ORANGE, CYAN, PINK, GOLD)[k % 4], k)

# ---- the wheels ---------------------------------------------------------------------------------------------------------------
HY = 44.0


def wheel(x, r, w, rate, n, col, fins):
    """A place to live, turning so that there is an up. The road runs through the middle of it."""
    o = V(x, HY, 0)
    with P.part(o, move=6, args=(rate, 0, 0, 0)):
        seg = 40
        for k in range(seg):
            a, b = k * 2 * math.pi / seg, (k + 1) * 2 * math.pi / seg
            da, db = V(0, math.cos(a), math.sin(a)), V(0, math.cos(b), math.sin(b))
            cs = [(math.cos(q) * w * 1.15, math.sin(q) * w) for q in np.linspace(0, 2 * math.pi, 13)]
            for i, ((x0, y0), (x1, y1)) in enumerate(zip(cs, cs[1:])):
                g_ = [da * (r + y0) + ex * x0, db * (r + y0) + ex * x0, db * (r + y1) + ex * x1, da * (r + y1) + ex * x1]
                mid = sum(g_) / 4 - (da + db) / 2 * r
                cl = WHITE if k % 5 else col
                win = i in (1, 4, 0, 5) and k % 5 and y0 + y1 > 0 and False
                P.m.face(g_ if np.cross(g_[1] - g_[0], g_[2] - g_[0]) @ mid > 0 else g_[::-1], tint(cl, GREY, 0.25 if i in (7, 8, 9, 10) else 0), 0.35)
            if k % 5:                                                                                                   # windows in the sides, and in the roof that faces in
                d = norm(da + db)
                e = V(0, -d[2], d[1])
                for sg in (-1, 1):
                    P.m.box(d * r + ex * sg * w * 1.12, (0.25, 1.5, 2.4), 0xFFD890, ex, e, 0.8, GLOW)
                P.m.box(d * (r - w * 0.99), (w * 0.6, 0.2, 2.2), (0x7AE0FF, 0x9AF0B0)[k % 2], ex, e, 0.35, GLOW)
        ringed((0, 0, 0), ex, 17.5, 1.5, 36, [WHITE, WHITE, col], hw=3.4)
        for k in range(n):
            a = k * 2 * math.pi / n
            d, e = V(0, math.cos(a), math.sin(a)), V(0, -math.sin(a), math.cos(a))
            P.tube([d * 18.5, d * (r - w * 0.8)], 2.2, WHITE, 12, 0.35)
            for u in (0.25, 0.5, 0.75):
                P.tube([d * mix(18.5, r - w, u - 0.02), d * mix(18.5, r - w, u + 0.02)], 2.6, col, 12, 0.35)
            for sg in (-1, 1):
                P.tube([d * 20 + e * sg * 2.6, d * (r - w)], 0.3, GREY, 6)
            if fins:
                solar(d * (r + w + 1), d, ex, 3, 2, 6.0)


wheel(S['wheel'][0] + 98 - 40, 62, 8.5, 0.16, 6, ORANGE, False)
wheel(S['wheel'][0] + 98 + 6, 42, 6.0, -0.26, 4, BLUE, True)
for k, s_ in enumerate(np.arange(hub[0], hub[1] + 1, 9.5)):                                                                # the cage of the axle
    q, t, r = P.spot(s_)
    ringed(q + UP * 4, t, 15.2, 0.5, 36, [WHITE] if k % 3 else [GOLD, DARK], hw=0.6)
    if k % 2:
        ringed(q + UP * 4, t, 14.4, 0.2, 36, [CYAN], 0.55, GLOW, hw=0.3)
a, b = P.spot(hub[0])[0] + UP * 4, P.spot(hub[1])[0] + UP * 4
for k in range(12):
    d = V(0, math.cos(k * math.pi / 6 + 0.26), math.sin(k * math.pi / 6 + 0.26)) * 15.3
    P.tube([a + d, b + d], 0.42, GREY, 7, 0.4)
for x in np.arange(a[0] + 10, b[0], 26):
    P.lamp(V(x, 52, 0), 0xBFE8FF, 3e6, 34)

# ---- the sails -------------------------------------------------------------------------------------------------------------------
for k, s_ in enumerate(np.arange(S['sails'][0] + 8, S['sails'][1] - 8, 27)):
    for sd in (-1, 1):
        o, t, r = P.edge(s_, sd, 2.6)
        P.beam(o - r * sd * 3 - UP * 1.2, o + UP * 0.2, 0.6, GREY)
        solar(o + UP * 0.6, norm(r * sd + UP * (0.55 + 0.25 * math.sin(k * 1.3))), t, 6, 3, 7.6)
        ball(o, 1.3, (GOLD,) * 6, 12, 0, 0.3)
for s_ in np.arange(S['sails'][0] + 21, S['sails'][1] - 8, 27):
    for sd in (-1, 1):
        o, t, r = P.edge(s_, sd, 0.8)
        P.tube([o - UP, o + UP * 5], 0.22, WHITE, 7), P.lathe(o + UP * 5, [(0.1, 0), (0.7, 0.5), (0.7, 1.7), (0.1, 2.2)], CYAN, 10, 0.7, GLOW)

# ---- the telescope --------------------------------------------------------------------------------------------------------------------
MS = S['mirror'][0] + 62
q, t, r = P.spot(MS)
O = q + UP * 5.6
RH = 14.6
fr = -t                                                                                                                                # the mirror looks back at whoever is coming
up_ = np.cross(fr, r) if np.cross(fr, r)[1] > 0 else np.cross(r, fr)
at = lambda i, j: (math.sqrt(3) * (i + j / 2) * (RH + 0.35), 1.5 * j * (RH + 0.35))
for i in range(-2, 3):
    for j in range(-2, 3):
        if (i, j) == (0, 0) or abs(i + j) > 2:
            continue
        a, b = at(i, j)
        if abs(a) < 12 and b < 0 and False:
            continue
        bow = 0.0032 * (a * a + b * b)
        cen = O + r * a + up_ * b + fr * bow
        n_ = norm(fr - (r * a + up_ * b) * 0.0064)
        x_ = norm(r - n_ * (r @ n_))
        y_ = np.cross(n_, x_)
        hx = lambda rr, d: [cen + (x_ * math.cos(v) + y_ * math.sin(v)) * rr + n_ * d for v in np.arange(6) * math.pi / 3 + math.pi / 6]
        A, B, D = hx(RH, 0.0), hx(RH - 1.0, 0.5), hx(RH * 0.45, 0.35)
        for k in range(6):
            k2 = (k + 1) % 6
            for g_, cl in (([A[k], A[k2], B[k2], B[k]], 0xB87818), ([B[k], B[k2], D[k2], D[k]], (0xFFC848, 0xFFD468, 0xF0B030)[k % 3])):
                P.m.face(g_ if np.cross(g_[1] - g_[0], g_[2] - g_[0]) @ n_ > 0 else g_[::-1], cl, 0.08)
            g_ = [A[k], A[k2], A[k2] - n_ * 2.2, A[k] - n_ * 2.2]
            P.m.face(g_ if np.cross(g_[1] - g_[0], g_[2] - g_[0]) @ (A[k] - cen) > 0 else g_[::-1], DARK, 0.5)
        P.m.face(D if np.cross(D[1] - D[0], D[2] - D[0]) @ n_ > 0 else D[::-1], 0xFFDE88, 0.06)
        bk = [p - n_ * 2.2 for p in A]
        P.m.face(bk if np.cross(bk[1] - bk[0], bk[2] - bk[0]) @ n_ < 0 else bk[::-1], 0x4A5268, 0.6)
hexes = [O + (r * math.cos(v) + up_ * math.sin(v)) * (RH + 0.2) + fr * 0.6 for v in np.arange(7) * math.pi / 3 + math.pi / 6]
for a, b in zip(hexes, hexes[1:]):
    P.tube([a, b], 0.8, PINK, 8, 0.5, GLOW)
SM = O + fr * 74 + up_ * 26
for v in (math.pi / 2, math.pi * 7 / 6 + 0.12, -math.pi / 6 - 0.12):                                                                       # three legs hold the small mirror out in front
    P.tube([O + (r * math.cos(v) + up_ * math.sin(v)) * 60 + fr * 10, SM], [1.1, 0.7], DARK, 8, 0.4)
P.cog(SM, -fr, 6.5, 24, 1.6, FOIL, tooth=0.0, rough=0.1), P.cog(SM - fr * 1.0, -fr, 5.4, 24, 0.6, 0xFFDE88, tooth=0.0, rough=0.05)
for k in range(5):                                                                                                                              # the shade under it: five skins, a long kite
    cl = (0xE8B8D8, 0xD8A0D0, 0xB890D8, 0x9A88E0, 0x8090E8)[k]
    e = [O - UP * (30 + k * 4.5) + r * a * (1 + 0.03 * k) - t * b * (1 + 0.03 * k) for a, b in ((0, -96), (44, -30), (44, 34), (0, 96), (-44, 34), (-44, -30))]
    both(e, cl, 0.15)
    for a, b in zip(e, e[1:] + e[:1]):
        P.beam(a, b, 0.3, GREY)
for a, b in ((44, -30), (44, 34), (-44, 34), (-44, -30), (0, 96), (0, -96)):
    P.tube([O - UP * 29 + r * a - t * b, O - UP * 50 + r * a * 1.13 - t * b * 1.13], 0.6, FOIL, 7)
P.tube([O - UP * 7.6 + t * 3, O - UP * 52 + t * 3], 3.0, FOIL, 10, 0.3), P.m.box(O - UP * 57 + t * 3, (9, 6, 7), FOIL, t, r, 0.3)
barrel = (MS + 6, launch - 14)
for k, s_ in enumerate(np.arange(barrel[0], barrel[1], 8.0)):                                                                                     # hoops down the back, faster and faster
    q, t_, r_ = P.spot(s_)
    ringed(q + UP * 4.6, t_, 14.6, 0.6, 6 if k % 2 else 6, [WHITE], hw=0.8)
    if k % 2 == 0:
        ringed(q + UP * 4.6, t_, 13.8, 0.22, 6, [PINK if k % 4 else GOLD], 0.55, GLOW, hw=0.4)
P.lamp(O + fr * 24 + UP * 10, 0xFFE0A0, 9e6, 70)

# ---- the comet ----------------------------------------------------------------------------------------------------------------------------
idx = P.run((ice[0] - 8, ice[1] + 8))
pts = L.pos[idx][::6]
CO = (pts.min(0) + pts.max(0)) / 2 + V(-6, 2, 8)
top_ = 13.5
arch_ = [P.spot(s_)[0] for s_ in (ice[0] + 74,)][0]


def comet(x, y, z):
    X, Y, W = x + CO[0], y + CO[1], z + CO[2]
    d = d_egg(x, y + 6, z, (86, 38, 72))
    d = smin(d, d_egg(x + 30, y - 14, z - 26, (40, 30, 34)), 14)
    d = smin(d, d_egg(x - 34, y - 6, z - 30, (32, 24, 26)), 12)
    d = d - 9 * (fbm(X, Y, W, 0.035, 4, 11) - 0.45) - 2.2 * np.abs(np.sin(X * 0.13 + 1) * np.sin(Y * 0.17) * np.sin(W * 0.12))
    for a, b, e, w in ((-60, 22, -44, 13), (46, 20, -40, 11), (10, 34, 10, 12), (-70, 0, 20, 12), (20, 0, 66, 14)):                                                            # craters
        d = np.maximum(d, -d_ball(x - a, y - b, z - e, w))
    near = np.full(np.broadcast(x[:, :1], z[:, :1]).shape, 1e9)
    lvl = np.zeros_like(near)
    for p, u, b in zip(pts, L.right[idx][::6], L.bank[idx][::6]):
        e = np.hypot(X[:, :1] - p[0], W[:, :1] - p[2])
        lvl = np.where(e < near, p[1] + b * np.clip((X[:, :1] - p[0]) * u[0] + (W[:, :1] - p[2]) * u[2], -11, 11), lvl)
        near = np.minimum(near, e)
    roof = np.hypot(X[:, :1] - arch_[0], W[:, :1] - arch_[2]) < 24
    hole = np.maximum(near - 12.6 - 0.22 * np.maximum(Y - lvl, 0) * (~roof), lvl - 0.25 - Y)
    hole = np.where(roof, np.maximum(hole, np.hypot(near * 0.62, np.maximum(Y - lvl, 0)) - 13.6), hole)
    return np.maximum(d, -hole)


def comet_col(p, n):
    k = np.clip(0.35 + 0.5 * n[:, 1:2] + 0.5 * (fbm(p[:, 0], p[:, 1], p[:, 2], 0.05, 3, 3)[:, None] - 0.45), 0, 1)
    out = rgb(0x4A7AB8) * (1 - k) + rgb(0xE4F6FF) * k
    dust = (fbm(p[:, 0], p[:, 1], p[:, 2], 0.03, 3, 8) > 0.56)[:, None]
    return np.where(dust, out * rgb(0xB0A0C8), out)


P.sculpt(CO, (-108, -52, -92), (104, 58, 96), comet, comet_col, 0, 1.6, 0.35, adaptivity=0.02)


def crystal(p, d, h, w, col, glow=0.0):
    d = norm(np.asarray(d, float))
    u = norm(np.cross(d, V(0.3, 0.2, 1)))
    v = np.cross(d, u)
    a = [p + (u * math.cos(k) + v * math.sin(k)) * w for k in np.arange(6) * math.pi / 3]
    b = [e + d * h * 0.7 for e in a]
    for k in range(6):
        k2 = (k + 1) % 6
        cl = tint(col, WHITE, (0.1, 0.5, 0.25, 0.7, 0.2, 0.6)[k])
        P.m.face([a[k], a[k2], b[k2], b[k]], cl, glow or 0.08, GLOW if glow else 0), P.m.face([b[k], b[k2], p + d * h], tint(cl, WHITE, 0.3), glow or 0.08, GLOW if glow else 0)


for k, s_ in enumerate(np.arange(ice[0] + 6, ice[1] - 4, 8.5)):
    for sd in (-1, 1):
        q, t, r = P.spot(s_ + R.uniform(-2, 2))
        for j in range(3):
            o = q + r * sd * R.uniform(12.2, 14.5) + t * R.uniform(-3, 3) + UP * R.uniform(-1.4, 0.6)
            crystal(o, -r * sd * R.uniform(0.2, 0.6) + UP + t * R.uniform(-0.4, 0.4), R.uniform(2.5, 6), R.uniform(0.5, 1.0), (0x5AC8FF, 0x8AF0E0, 0xA0A0FF)[(k + j) % 3], 0.35 if (k + j) % 4 == 0 else 0)
    if k % 2 == 0:
        P.lamp(P.spot(s_)[0] + UP * 7, 0x9AE8FF, 2.6e6, 32)
away = norm(V(-0.72, 0.18, 0.55))                                                                                                                                                                             # its tail, blown away from the sun
for k in range(26):
    o = CO + away * 78 + V(R.gauss(0, 20), R.uniform(-22, 26), R.gauss(0, 22))
    ln = R.uniform(180, 420)
    sag = V(R.gauss(0, 14), R.gauss(0, 14), R.gauss(0, 14))
    P.tube([o + away * ln * u + sag * u * u for u in (0, 0.15, 0.4, 0.7, 1)], [R.uniform(0.6, 1.6) * w for w in (0.3, 1.0, 0.8, 0.4, 0.05)], (0x9AF0FF, 0x7AB8FF, 0xC8F8FF)[k % 3], 5, 0.22, GLOW, caps=False)
for k in range(60):
    o = CO + away * R.uniform(80, 330) + V(R.gauss(0, 34), R.gauss(0, 26), R.gauss(0, 34))
    crystal(o, V(R.gauss(0, 1), R.gauss(0, 1), R.gauss(0, 1)), R.uniform(1.5, 6), R.uniform(0.6, 2), 0x9AD8FF)

# ---- the yard ---------------------------------------------------------------------------------------------------------------------------------------


def arm(base, up, yaw, reach, load, rate, phase, col=WHITE):
    """A long jointed arm that swings what it is holding to and fro."""
    P.lathe(base, [(3.4, -3), (3.4, 0), (2.4, 0.6), (2.4, 2)], [DARK, ORANGE, GREY], 16, 0.4)
    with P.part(base + UP * 2, yaw=yaw, move=8, args=(0.45, rate, phase, 0)):
        a, b, d = V(0, 0, 0), V(0, up, -reach * 0.3), V(0, up * 0.55, reach)
        P.tube([a, b], 1.0, col, 12, 0.35), P.tube([b, d], 0.85, col, 12, 0.35)
        for p in (a, b, d):
            P.tube([p - ex * 1.6, p + ex * 1.6], 1.5, ORANGE, 14, 0.35)
        for u in (0.3, 0.7):
            P.tube([mix(b, d, u - 0.02), mix(b, d, u + 0.02)], 1.1, ORANGE, 12)
        P.tube([d, d - UP * 3], 0.5, DARK, 8)
        if load == 'panel':
            P.m.box(d - UP * 3.8, (7.5, 0.7, 5), WHITE, rough=0.4), P.m.box(d - UP * 4.7, (6.8, 0.3, 4.4), DARK, rough=0.5)
            for sg in (-1, 1):
                P.m.box(d + V(sg * 7.2, -2.7, 0), (0.25, 0.5, 5), ORANGE, rough=0.4)
        elif load == 'girder':
            for sg in (-1, 1):
                P.beam(d + V(-9, -4, sg), d + V(9, -4, sg), 0.35, ORANGE), P.beam(d + V(-9, -6, sg), d + V(9, -6, sg), 0.35, ORANGE)
                for j in range(6):
                    P.beam(d + V(-9 + j * 3, -4, sg), d + V(-6 + j * 3, -6, sg), 0.2, ORANGE)
        else:
            P.lathe(d - UP * 7, [(0.3, 0), (0.9, 1.6), (0.9, 4)], [CYAN, DARK], 10), ball(d - UP * 7.4, 0.8, (WHITE, CYAN, WHITE), 8, GLOW, 1.0)


for s_, sd, up, reach, load, rate in ((jump_ + 8, 1, 17, 19, 'panel', 0.5), (jump_ - 24, -1, 21, 17, 'girder', 0.4), (jump_ + 46, -1, 18, 18, 'torch', 0.8), (jump_ + 80, 1, 20, 20, 'girder', 0.45), (S['yard'][0] + 14, 1, 19, 18, 'panel', 0.42)):
    o, t, r = P.edge(s_, sd, 15)
    o = V(o[0], 36, o[2])
    P.m.box(o - UP * 5, (5, 2, 5), GREY, t, r, 0.4), P.m.box(o - UP * 8, (3.5, 2, 3.5), DARK, t, r, 0.4)
    P.beam(o - UP * 5, P.edge(s_, sd, 0.5, -1.4)[0], 0.8, GREY)
    f = -r * sd
    arm(o, up, math.atan2(f[0], f[2]), reach, load, rate, s_)
for sg, s_ in ((1, jump_ - 0.5), (-1, jump_ + 16.5)):                                                                                                                                             # bare ribs where it stops
    q, t, r = P.spot(s_)
    for u in (-9, -4.5, 0, 4.5, 9):
        P.beam(q + r * u - UP * 1.0, q + r * u - UP * 1.0 + t * sg * R.uniform(2, 4.4), 0.3, ORANGE)
    P.beam(q - r * 10.5 - UP * 0.9, q + r * 10.5 - UP * 0.9, 0.5, DARK)
for k in range(26):                                                                                                                                                                                     # what is waiting to be used
    s_ = R.uniform(S['yard'][0] + 6, L.len - 110)
    sd = R.choice((-1, 1))
    o, t, r = P.edge(s_, sd, R.uniform(9, 34), R.uniform(-14, 16))
    if min(np.hypot(L.pos[:, 0] - o[0], L.pos[:, 2] - o[2])) < 18:
        continue
    with P.part(o, yaw=R.uniform(0, 6), tilt=R.uniform(-0.5, 0.5), move=5, args=(R.uniform(-0.3, 0.3), 0, 0, 0)):
        if k % 3 == 0:
            P.m.box((0, 0, 0), (2.2, 2.2, 3.2), (ORANGE, BLUE, GOLD)[k // 3 % 3], rough=0.5)
            for z in (-3.0, 0, 3.0):
                P.m.box((0, 0, z), (2.35, 2.35, 0.2), WHITE, rough=0.4)
        elif k % 3 == 1:
            P.tube([(0, 0, -7), (0, 0, 7)], 1.3, WHITE, 12), P.tube([(0, 0, -1), (0, 0, 1)], 1.5, ORANGE, 12)
        else:
            P.m.box((0, 0, 0), (6, 0.5, 5), GREY, rough=0.4), P.m.box((0, -0.7, 0), (5, 0.3, 4), DARK, rough=0.5)

# ---- round about ----------------------------------------------------------------------------------------------------------------------------------------------
for k in range(170):
    x, z = R.uniform(-420, 520), R.uniform(-330, 560)
    dd = np.hypot(L.pos[:, 0] - x, L.pos[:, 2] - z).min()
    if dd < 34 or (-120 < x < 130 and abs(z) < 75):
        continue
    c.prop(R.choice(('asteroid0', 'asteroid1')), V(x, 44 + R.uniform(-60, 50), z), R.uniform(0, 6), R.uniform(0.6, 2.2) * (1 if dd < 70 else 2.2))
for k in range(9):                                                                                                                                                                                                   # small craft that come and go
    s_ = 160 + k * 170
    q = P.spot(s_)[0]
    with P.part(q + UP * (30 + 5 * (k % 3)), move=3, args=(26 + 6 * (k % 3), 0.35, k, 0)):
        P.tube([(0, 0, 3.4), (0, 0, 1.5), (0, 0, -2.6)], [0.3, 1.5, 1.2], (ORANGE, WHITE, CYAN)[k % 3], 10), P.m.box((0, 0, -1), (3.4, 0.2, 1.1), WHITE), P.lathe((0, 0, -2.9), [(0.02, -0.6), (0.9, 0), (0.02, 0.6)], PINK, 8, 0.7, GLOW)

# ---- what there is to do ---------------------------------------------------------------------------------------------------------------------------------------------
P.boxes(L.len + 64, -5.4, -1.8, 1.8, 5.4)
P.boxes(hub[0] + 62, -4.8, 0, 4.8)
P.boxes(S['sails'][0] + 40, -4.8, 0, 4.8)
P.boxes(S['sails'][0] + 150, -4.8, 0, 4.8)
P.boxes(MS + 26, -4.6, 0, 4.6)
P.boxes(ice[0] + 56, -4.8, 0, 4.8)
P.boxes(jump_ + 56, -4.8, 0, 4.8)
P.pads((92, 0), (hub[0] + 28, -4.6), (hub[0] + 98, 4.6), (S['sails'][0] + 78, 4.8), (S['mirror'][0] + 26, 0), (launch - 28, 0), (ice[0] + 100, -4.6), (jump_ - 26, 0), (S['yard'][1] - 96, 4.6))
c.mark('hover', S['sails'][0] + 6, 0, S['sails'][1] - 14)
c.mark('ice', ice[0] + 20, 0, ice[1] - 24)
P.machine('spring', jump_ + 80, -5.0, 1.0), P.machine('spring', jump_ + 80, 5.0, 1.0)
P.machine('vent', ice[0] + 82, 4.2, 4.0, 0.0), P.machine('vent', ice[0] + 40, -4.2, 4.0, 0.5)
c.mark('mover', hub[0] + 46, 0.6, 1.0), c.mark('mover', hub[0] + 80, 0.6, 1.1)
P.kick(L.len - 60, 4.8, 2.4), P.kick(L.len - 92, -4.8, 2.4)
P.save()
