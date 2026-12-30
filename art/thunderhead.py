"""Thunderhead: out of a weather station moored in the storm, along the back of an airship, up and around a tornado, over
the drums of the giant who beats the thunder, and off into the middle of the cloud itself.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from place import *

np.seterr(over='ignore')
TX, TZ, TR = 300.0, -46.0, 46.0                                                   # the twister: where it stands, and how far out the road goes round it
T0, T1 = 46.0, 82.0
turns = 12
ring = [(TX + TR * math.sin(a), TZ + TR * math.cos(a), T0 + (T1 - T0) * k / turns, 9.2, 10.4, 10.4) + (('twister',) if k == 0 else ()) for k, a in enumerate(np.linspace(0, 3 * math.pi, turns + 1))]
YB = TZ - TR
P = Place('thunderhead', [
    #  x     z     y    half  left   right
    (-60,     0, 44.0, 9.6,  10.8, 10.8, 'station'),
    (10,      0, 44.0, 9.6,  10.8, 10.8),
    (66,      0, 44.4, 9.4,  10.6, 10.6, 'ship'),
    (120,     0, 46.0, 9.2,  10.4, 10.4),
    (180,     0, 46.4, 9.2,  10.4, 10.4),
    (240,     0, 45.4, 9.2,  10.4, 10.4),
    *ring,
    (240,   YB, 82.0, 9.2,  10.4, 10.4, 'drums'),
    (180,   YB, 82.0, 9.2,  10.4, 10.4),
    (120,   YB, 82.0, 9.2,  10.4, 10.4),
    (60,    YB, 82.0, 9.2,  10.4, 10.4),
    (0,   YB - 2, 70.0, 9.2,  10.4, 10.4),
    (-62, YB - 6, 56.0, 9.8,  11.2, 11.2, 'cloud'),
    (-112, YB - 26, 55.0, 9.2, 10.4, 10.4),
    (-166, YB - 34, 53.0, 9.2, 10.4, 10.4),
    (-216, YB - 16, 51.0, 9.2, 10.4, 10.4),
    (-252, YB + 22, 49.0, 9.2, 10.4, 10.4, 'masts'),
    (-246, -26, 47.0, 9.2,  10.4, 10.4),
    (-210,   2, 45.4, 9.2,  10.4, 10.4),
    (-160,   0, 44.4, 9.4,  10.6, 10.6),
    (-110,   0, 44.0, 9.6,  10.8, 10.8),
], ['sky'], seed=99)
L, S, c, R, on = P.L, P.S, P.c, P.R, P.on
V = lambda x, y, z: np.array([x, y, z], float)
ex, ez = V(1, 0, 0), V(0, 0, 1)
YEL, WHITE, NAVY, STEEL, IRON, RED, BRASS, TAN, VOLT, SLATE, PLUM = 0xFFC82E, 0xF4F6FA, 0x243A6E, 0x9AA8BC, 0x343C4E, 0xD83A3A, 0xE0A840, 0xB87A48, 0xFFF08A, 0x5E6C90, 0x4A4676
P.flat(on('station', -40, 0))
P.deck((0, L.len))
launch, land1 = S['cloud'][0] - 116, S['cloud'][0] - 4
P.flight(launch, land1, ((0.24, 4, 0.8), (0.5, -4, 1.5), (0.76, 2, 0.8)))
inside = (S['cloud'][0] + 20, S['cloud'][0] + 142)
P.indoor(inside, 0.45, 16)
DR = [S['drums'][0] + k for k in (22, 66, 110)]                                       # the middles of three drums
skins = [(s - 15.5, s + 15.5) for s in DR]
P.unseen.extend(skins)

# ---- the road ----------------------------------------------------------------------------------------------
wood = (S['ship'][0] + 8, S['ship'][1] - 10)
P.lay((2, wood, 1), (1, on('twister', 4, -4), 6), (2, on('drums', 6, 0), 2), (1, inside, 6), soft=1)
P.walls()
rail = ([(0.5, 0.66, 0.12, YEL, 0, 0.4), (1.05, 1.21, 0.12, YEL, 0, 0.4)], (4, 1.45, 0.15, IRON, VOLT))
brass = ([(0.45, 0.6, 0.1, BRASS, 0, 0.3), (1.1, 1.3, 0.14, BRASS, 0, 0.3)], (3, 1.4, 0.13, 0x6E4630))
P.fence((S['masts'][0] - 20, L.len), 0, *rail), P.fence((0, wood[0]), 0, *rail), P.fence(wood, 0, *brass), P.fence((S['twister'][0], S['drums'][0]), 0, *rail)
P.fence((S['drums'][0], launch - 1), 0, [(0.6, 0.95, 0.24, RED, 0, 0.6), (0.95, 1.05, 0.26, BRASS, 0, 0.3)], (5, 1.2, 0.2, BRASS)), P.fence((land1, inside[0]), 0, *rail)
P.curb((YEL, IRON), skip=((S['drums'][0], land1 + 8), wood, inside))
P.sides((4, wood[0] - 2), 0.8, 0.3, YEL, 0.85), P.sides((S['masts'][0], L.len - 6), 0.8, 0.3, YEL, 0.85)
P.line(on('twister', 6, -6), 0, 0.4, VOLT, 0.8, 5, 5)
for sp in ((0, wood[0]), (S['twister'][0] - 10, S['drums'][0] + 6), (S['masts'][0] - 22, L.len)):
    P.slab(sp, 1.8, SLATE, IRON, 0.8, 0.45)
P.slab(wood, 0.8, 0x7A4A30, 0x5A3624, 0.5), P.slab((land1, inside[0] + 6), 1.8, SLATE, IRON, 0.8, 0.45), P.slab((S['drums'][0] + 6, launch), 1.4, 0x7A2A2E, 0x4A1E24, 0.8)
P.sky((0, launch), 12, 4), P.sky((launch, land1), 17, 6), P.sky((land1, L.len), 12, 4), P.sky(inside, 26, 6)


def ball(p, r, cols, sides=18, code=0, rough=0.4):
    a = np.linspace(-math.pi / 2, math.pi / 2, len(cols) + 1)
    P.lathe(p, [(max(r * math.cos(v), 0.01), r * math.sin(v)) for v in a], list(cols), sides, rough, code)


def pylon(q, foot=-14.0, w=2.2, col=SLATE):
    """A lattice leg down into the murk."""
    h = q[1] - foot
    n = max(2, int(h / 12))
    for sx in (-1, 1):
        for sz in (-1, 1):
            P.beam(V(q[0] + sx * w * 1.7, foot, q[2] + sz * w * 1.7), q + V(sx * w, 0, sz * w), 0.36, col, 0.5)
    for k in range(n):
        a, b = k / n, (k + 1) / n
        for sx, sz, tx, tz in ((-1, -1, 1, -1), (1, -1, 1, 1), (1, 1, -1, 1), (-1, 1, -1, -1)):
            wa, wb = mix(w * 1.7, w, a), mix(w * 1.7, w, b)
            P.beam(V(q[0] + sx * wa, foot + h * a, q[2] + sz * wa), V(q[0] + tx * wb, foot + h * b, q[2] + tz * wb), 0.18, tint(col, 0, 0.25), 0.5)


for s_ in list(np.arange(6, S['ship'][0], 34)) + list(np.arange(S['masts'][0] + 10, L.len - 10, 38)):
    pylon(P.spot(s_)[0] - UP * 1.8)


def bolt(a, b, r=0.5, n=9, wild=0.13, forks=2, col=VOLT):
    """A stroke of lightning."""
    ln = np.linalg.norm(b - a)
    pts = [mix(a, b, k / n) + (V(R.gauss(0, 1), R.gauss(0, 0.5), R.gauss(0, 1)) * ln * wild * 0.5 if 0 < k < n else 0) for k in range(n + 1)]
    P.tube(pts, [r * (1 - 0.6 * k / n) for k in range(n + 1)], col, 4, 1.0, GLOW, caps=False)
    for _ in range(forks):
        k = R.randint(2, n - 3)
        d = norm(b - a + V(R.gauss(0, 1), R.gauss(0, 1), R.gauss(0, 1)) * ln * 0.6)
        P.tube([pts[k], pts[k] + d * ln * 0.12 + V(R.gauss(0, 1), 0, R.gauss(0, 1)), pts[k] + d * ln * 0.25], [r * 0.5, r * 0.35, r * 0.08], col, 4, 1.0, GLOW, caps=False)


# ---- the weather station ------------------------------------------------------------------------------------------
def platform(x, z, r, y, col=SLATE):
    P.lathe(V(x, y, z), [(r * 0.3, -9), (r * 0.75, -4), (r, -1.6), (r, 0), (0.02, 0)], [IRON, IRON, YEL, col], 28, 0.6)
    pylon(V(x, y - 8, z), w=2.6)


def dome(x, z, r, y, slit=True):
    o = V(x, y, z)
    P.lathe(o, [(r, 0), (r, r * 0.55), (r * 1.06, r * 0.58), (r * 1.06, r * 0.7), (r, r * 0.72)] + [(r * math.cos(a), r * 0.72 + r * math.sin(a)) for a in np.linspace(0.15, 1.5, 9)] + [(0.02, r * 1.73)], [WHITE, RED, RED, RED] + [tint(WHITE, 0xB0C0D8, 0.3 * (k % 2)) for k in range(11)], 28, 0.4)
    for k in range(10):
        a = k * 0.628
        d = V(math.cos(a), 0, math.sin(a))
        P.m.box(o + d * r + UP * r * 0.28, (r * 0.12, r * 0.14, 0.2), 0xFFE0A0, np.cross(UP, d), d, 0.9, GLOW)


for x, z, r in ((-34, 36, 15), (22, 40, 17), (-28, -36, 13), (-92, 34, 13)):
    platform(x, z, r + 3, 44)
dome(-34, 38, 9, 44), dome(-92, 36, 7.5, 44)
P.lathe(V(22, 44, 42), [(9, 0), (8, 12), (10.5, 14), (10.5, 19), (9.4, 19.4), (3, 23), (0.4, 24), (0.4, 32)], [WHITE, RED, STEEL, 0xBFE8FF, STEEL, RED, STEEL, STEEL], 20, 0.4)
for k in range(14):
    a = k * 0.449
    d = V(math.cos(a), 0, math.sin(a))
    P.m.box(V(22, 60.5, 42) + d * 10.5, (1.6, 1.7, 0.2), 0xFFE8B0, np.cross(UP, d), d, 0.9, GLOW)
with P.part(V(22, 72, 42), args=(1.2, 0, 0, 0)):                                                                     # radar
    P.lathe((0, 0, 0), [(0.8, 0), (0.8, 2)], STEEL, 10)
    n = 12
    for i in range(n):
        for j in range(4):
            g = [V((u / n - 0.5) * 16, 2 + v * 1.8, 0.05 * ((u / n - 0.5) * 16) ** 2 - 3.2) for u, v in ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))]
            P.m.face(g, YEL if (i + j) % 2 else 0xE8A81E, 0.5), P.m.face(g[::-1], IRON, 0.5)


def turbine(p, h, r, yaw, rate, col=WHITE):
    P.lathe(p, [(1.8, 0), (1.1, h)], col, 14, 0.4)
    f = V(math.sin(yaw), 0, math.cos(yaw))
    hub = p + UP * h
    P.tube([hub - f * 3.4, hub - f * 1.4, hub + f * 2.4], [1.0, 1.7, 1.5], col, 12, 0.4)
    with P.part(hub + f * 3.0, yaw=yaw, move=2, args=(rate, 0, 0, 0)):
        P.lathe((0, 0, 0), [(0.02, -0.4), (1.5, 0), (0.02, 0.4)], RED, 14, 0.4), P.cog((0, 0, 0.2), (0, 0, 1), 1.6, 16, 1.4, RED, tooth=0.0)
        for k in range(3):
            a = k * 2.094
            d, e = V(math.cos(a), math.sin(a), 0), V(-math.sin(a), math.cos(a), 0)
            pr = [(1.0, 0.7), (r * 0.2, 1.7), (r * 0.94, 0.5), (r, 0.1)]
            for (u0, w0), (u1, w1) in zip(pr, pr[1:]):
                g = [d * u0 - e * w0 * 0.4, d * u1 - e * w1 * 0.4, d * u1 + e * w1, d * u0 + e * w0]
                cl = RED if u1 >= r * 0.94 and u0 > r * 0.5 else col
                P.m.face(g, cl, 0.4), P.m.face(g[::-1], cl, 0.4)


turbine(V(-28, 44, -37), 34, 22, 0.5, 1.6), turbine(V(-140, 20, 46), 52, 26, 0.3, 1.3), turbine(V(80, 10, 66), 60, 27, -0.4, 1.4), turbine(V(-150, 14, -46), 50, 24, 0.7, 1.7), turbine(V(-20, 0, 110), 80, 32, 0.1, 1.1)
pylon(V(-140, 20, 46)), pylon(V(80, 10, 66)), pylon(V(-150, 14, -46))
for k, (x, z) in enumerate(((-10, 26), (46, 28), (-70, 26), (-54, -26), (2, -28))):                                                       # cups that spin and arrows that swing
    P.tube([V(x, 40, z), V(x, 54, z)], 0.3, STEEL, 7)
    P.lathe(V(x, 38, z), [(0.5, -6), (3.4, 0), (3.4, 1.4), (0.02, 1.4)], [IRON, YEL, SLATE], 12)
    if k % 2:
        with P.part(V(x, 54, z), args=(4.5, 0, 0, 0)):
            for j in range(4):
                a = j * math.pi / 2
                d = V(math.cos(a), 0, math.sin(a))
                P.tube([(0, 0, 0), d * 2.6], 0.14, STEEL, 5), P.tube([d * 2.6 - np.cross(UP, d) * 0.1, d * 2.6 + np.cross(UP, d) * 1.1], [0.95, 0.2], RED, 10)
    else:
        with P.part(V(x, 54, z), yaw=R.uniform(0, 6), move=8, args=(0.7, 1.7, k, 0)):
            P.tube([(0, 0.4, -4), (0, 0.4, 3)], 0.2, BRASS, 6)
            for g in ([V(0, 0.4, 5.6), V(0, 1.8, 2.8), V(0, -1, 2.8)], [V(0, 0.4, -2.4), V(0, 2.2, -5), V(0, -1.4, -5)]):
                P.m.face(g, BRASS, 0.3), P.m.face(g[::-1], BRASS, 0.3)
for s_, sd in ((L.len - 36, 1), (L.len - 14, 1), (12, 1), (L.len - 30, -1), (10, -1)):
    o, t, r = P.edge(s_, sd, 3.6)
    P.m.box(o + r * sd * 1.4 - UP * 1.2, (8, 0.9, 4), SLATE, t, r, 0.6)
    P.crowd(o - UP * 0.3, t, -r * sd, 7.4, 3, (IRON, SLATE), (YEL, RED, 0x3A8AE0, WHITE, 0xFF8A3A))
for s_ in list(np.arange(14, S['ship'][0], 26)) + list(np.arange(S['masts'][0] + 20, L.len - 16, 26)):
    for sd in (-1, 1):
        o, t, r = P.edge(s_, sd, 0.9)
        P.tube([o - UP * 1.6, o + UP * 6.4, o + UP * 7.4 - r * sd * 1.6], [0.24, 0.18, 0.14], IRON, 7), P.lathe(o + UP * 6.9 - r * sd * 1.9, [(0.2, -0.8), (0.7, -0.3), (0.5, 0.4), (0.1, 0.6)], 0xFFE8A8, 9, 1.0, GLOW)

# ---- the airship -----------------------------------------------------------------------------------------------------------
A0, A1 = 72.0, 246.0                                                                                                       # nose and tail along x
CY = 46.2 - 27.2
AX = [(A0 - 12, 0.3), (A0 - 8, 7), (A0, 13), (A0 + 12, 19.5), (A0 + 28, 24), (A0 + 50, 26.4), (A0 + 90, 26.4), (A0 + 124, 24), (A0 + 152, 18.5), (A0 + 172, 11.5), (A0 + 186, 5), (A0 + 194, 0.4)]
n = 28
for (x0, r0), (x1, r1) in zip(AX, AX[1:]):                                                                                       # long gores, two colours
    sl = (r0 - r1) / max(abs(x1 - x0), 0.1)
    for i in range(n):
        a, b = i * 2 * math.pi / n, (i + 1) * 2 * math.pi / n
        f = [V(x0, CY + math.sin(a) * r0, math.cos(a) * r0), V(x1, CY + math.sin(a) * r1, math.cos(a) * r1), V(x1, CY + math.sin(b) * r1, math.cos(b) * r1), V(x0, CY + math.sin(b) * r0, math.cos(b) * r0)]
        m = sum(f) / 4 - V((x0 + x1) / 2, CY, 0)
        P.m.face(f if np.cross(f[1] - f[0], f[2] - f[0]) @ m > 0 else f[::-1], (0xE84A3A, 0xFFF2DC)[(i // 2) % 2] if abs(math.sin((a + b) / 2)) > -2 else RED, 0.45)
for x, r_ in AX[2:-1]:
    P.tube([V(x, CY + math.sin(a) * (r_ + 0.05), math.cos(a) * (r_ + 0.05)) for a in np.linspace(0, 2 * math.pi, 37)], 0.5, BRASS, 6, 0.3, caps=False)
for a in (0, math.pi / 2 + 0.6, math.pi, -math.pi / 2, math.pi / 2 - 0.6):                                                                                    # tail fins
    d = V(0, math.sin(a), math.cos(a))
    e = np.cross(ex, d)
    r_ = 10
    g = [V(A0 + 158, CY, 0) + d * 15, V(A0 + 176, CY, 0) + d * 34, V(A0 + 198, CY, 0) + d * 34, V(A0 + 190, CY, 0) + d * 3]
    if abs(math.sin(a)) > 0.7 and math.sin(a) > 0:
        g = [g[0], mix(g[0], g[1], 0.45), mix(g[3], g[2], 0.45), g[3]]
    for sg in (-1, 1):
        h = [p + e * sg * 0.7 for p in g]
        P.m.face(h if np.cross(h[1] - h[0], h[2] - h[0]) @ (e * sg) > 0 else h[::-1], RED, 0.5)
    for p, q in zip(g, g[1:] + g[:1]):
        P.beam(p, q, 0.8, BRASS, 0.3)
GD = V(150, CY - 32, 0)                                                                                                                                                 # the car slung beneath
P.m.box(GD + UP * 1, (30, 3.8, 6), 0x7A4A30, rough=0.5), P.m.box(GD + UP * 5.2, (31, 0.5, 6.6), BRASS, rough=0.3), P.m.box(GD - UP * 3, (26, 0.6, 5), BRASS, rough=0.3)
P.tube([GD - ex * 30 + UP, GD - ex * 38 + UP * 2], [5.5, 2], 0x7A4A30, 14)
for k in range(11):
    for sg in (-1, 1):
        P.m.box(GD + V(-25 + k * 5, 1.6, sg * 6.05), (1.6, 1.7, 0.15), 0xFFE0A0, rough=1.0, code=GLOW)
for sg in (-1, 1):
    for x in (108, 196):
        o = V(x, CY - 6, sg * 34)
        P.tube([V(x, CY - 6, sg * 22), o], 0.8, IRON, 8), P.tube([o - ex * 6, o - ex * 3, o + ex * 4, o + ex * 6], [1.4, 3, 2.6, 1.0], BRASS, 14, 0.3)
        with P.part(o - ex * 6.4, move=6, args=(7.0 * sg, 0, 0, 0)):
            for k in range(3):
                a = k * 2.094
                d, e = V(0, math.cos(a), math.sin(a)), V(0, -math.sin(a), math.cos(a))
                g = [d * 0.5 - e * 0.5, d * 7 - e * 0.9 + ex * 0.4, d * 7.6 + e * 0.6, d * 0.5 + e * 0.8 + ex * 0.3]
                P.m.face(g, 0x7A4A30, 0.5), P.m.face(g[::-1], 0x7A4A30, 0.5)
for s_ in np.arange(wood[0] + 3, wood[1], 7):                                                                                                                              # ribs that hold the walk up off the skin
    q, t, r = P.spot(s_)
    x = q[0]
    rr = float(np.interp(x, [a for a, _ in AX], [b for _, b in AX])) if AX[0][0] < x < AX[-1][0] else 0
    for sd in (-1, 1):
        p = q + r * sd * 9.4 - UP * 0.8
        yy = CY + math.sqrt(max(rr * rr - p[2] ** 2, 0)) - 0.6 if rr > 9.5 else CY + 2
        P.beam(p, V(p[0], min(yy, p[1] - 0.2), p[2] * (1 if rr > 9.5 else 0.4)), 0.5, 0x7A4A30)
for s_ in np.arange(wood[0] + 6, wood[1], 24):
    for sd in (-1, 1):
        o, t, r = P.edge(s_, sd, 0.5)
        P.tube([o, o + UP * 5], 0.16, BRASS, 6, 0.3), P.lathe(o + UP * 5, [(0.1, 0), (0.6, 0.4), (0.6, 1.4), (0.1, 2)], 0xFFE0A0, 8, 1.0, GLOW)
        a, b = o + UP * 5, P.edge(s_ + 24, sd, 0.5)[0] + UP * 5
        if s_ + 24 < wood[1]:
            for k in range(1, 6):                                                                                                                                                  # flags
                p = mix(a, b, k / 6) - UP * 2.0 * math.sin(k / 6 * math.pi)
                g = [p - t * 0.8, p + t * 0.8, p - UP * 1.7]
                P.m.face(g, (YEL, RED, 0x3A8AE0)[k % 3], 0.8), P.m.face(g[::-1], (YEL, RED, 0x3A8AE0)[k % 3], 0.8)
                P.beam(mix(a, b, (k - 1) / 6) - UP * 2.0 * math.sin((k - 1) / 6 * math.pi), p, 0.05, IRON)
            P.beam(mix(a, b, 5 / 6) - UP * 2.0 * math.sin(5 / 6 * math.pi), b, 0.05, IRON)

# ---- the twister -----------------------------------------------------------------------------------------------------------------
fun = lambda h: 5.5 + 15 * (h / 90) ** 1.3 + 34 * max(0, (h - 66) / 60) ** 1.6                                                                                          # how wide it is this far up
for layer, (rate, k0, col0, col1) in enumerate(((1.5, 1.0, 0x8AA0C8, 0xD8E4F8), (2.3, 0.82, 0x5A6E9A, 0xAFC0E0))):
    for band_ in range(7):
        h0, h1 = band_ * 19.0, (band_ + 1) * 19.0 + 3
        mid_ = (h0 + h1) / 2
        sway = V(3.5 * math.sin(band_ * 0.9), 0, 3.5 * math.cos(band_ * 0.7)) * (0.5 if band_ < 5 else 1)
        with P.part(V(TX, h0 - 8, TZ) + sway, args=(rate * (1.25 - 0.09 * band_), 0, 0, 0)):
            for arm in range(5):                                                                                                                                                       # ribbons of wind, wound round it
                n = 16
                g = []
                for k in range(n + 1):
                    u = k / n
                    a = arm * 1.2566 + u * 2.6 + layer
                    h = (h1 - h0) * u * 0.8
                    w = 4.4 * math.sin(math.pi * min(max(u, 0.03), 0.97)) ** 0.5
                    rr0, rr1 = fun(h0 + h) * k0, fun(h0 + h + w) * k0
                    g.append((V(math.cos(a) * rr0, h, math.sin(a) * rr0), V(math.cos(a) * rr1, h + w, math.sin(a) * rr1)))
                for k in range(n):
                    f = [g[k][0], g[k + 1][0], g[k + 1][1], g[k][1]]
                    cl = tint(col0, col1, (k / n + band_ / 7) / 2)
                    P.m.face(f, cl, 0.7), P.m.face(f[::-1], tint(cl, 0, 0.12), 0.7)
for k in range(16):                                                                                                                                                                              # what it has picked up
    h = R.uniform(8, 100)
    rr = fun(h) + R.uniform(1, 5)
    if abs(rr - TR) < 15:
        rr = TR - 16
    with P.part(V(TX, h, TZ), yaw=R.uniform(0, 6), args=(R.uniform(1.0, 1.7), 0, 0, 0)):
        o = V(rr, 0, 0)
        w = k % 4
        if w == 0:
            P.m.box(o, (1.6, 0.18, 1.1), TAN, norm(V(1, 0.6, 0.2)), norm(V(-0.2, 0, 1)))
        elif w == 1:
            P.lathe(o, [(0.02, -0.4), (0.9, 0), (0.7, 1.4), (1.2, 1.5), (0.02, 2.4)], RED, 8)
        elif w == 2:
            P.clump(o, 1.2, 1.0, 0x5E9A4A, 0x9AC85A, (8, 5), k), P.tube([o, o + V(0.4, -2.4, 0.3)], 0.22, 0x7A5638, 5)
        else:
            P.cog(o, norm(V(1, 0.5, 0.3)), 1.4, 14, 0.4, YEL, 0.6, 4, 0.0)
P.lathe(V(TX, 118, TZ), [(46, 0), (74, 6), (88, 16), (70, 28), (30, 34), (0.02, 36)], [0x4E5C84, 0x5E6E98, 0x7A8AB4, 0x8E9EC4, 0x9AAACC], 36, 0.95)
P.lathe(V(TX, 118, TZ), [(12, 4), (46, 0)], 0x3E4A70, 36, 0.95)
for s_ in np.arange(S['twister'][0] + 6, S['drums'][0] - 4, 16.5):                                                                                                                                       # the road hangs from arms off a ring of masts
    q, t, r = P.edge(s_, 1, 0.4, -1.6)
    P.beam(q, q + r * 5 - UP * 3, 0.7, IRON), P.beam(P.edge(s_, -1, 0.4, -1.6)[0], q + r * 5 - UP * 3, 0.5, IRON)
for k in range(8):
    a = k * math.pi / 4 + 0.39
    p = V(TX + math.cos(a) * (TR + 16.4), 0, TZ + math.sin(a) * (TR + 16.4))
    if p[0] < TX - 40 and abs(p[2]) < 24 or p[0] < TX - 40 and abs(p[2] - YB) < 22:
        continue
    P.tube([p - UP * 14, p + UP * 100], [2.0, 1.1], SLATE, 10, 0.5), P.lathe(p + UP * 100, [(1.8, 0), (1.8, 1), (0.4, 1.4), (0.1, 12)], [YEL, YEL, STEEL, STEEL], 10, 0.3)
    for y in np.arange(20, 100, 13):
        P.lathe(p + UP * y, [(1.9, -0.7), (2.1, 0), (1.9, 0.7)], YEL, 12, 0.4)
    ball(p + UP * 113, 1.2, (VOLT,) * 5, 10, GLOW, 1.0)
P.lamp(V(TX, 60, TZ), 0xBFD4FF, 9e6, 90), P.lamp(V(TX, 96, TZ), 0xBFD4FF, 9e6, 90)

# ---- the giant and his drums ----------------------------------------------------------------------------------------------------------
for k, s_ in enumerate(DR):
    q, t, r = P.spot(s_)
    P.lathe(q - UP * 17, [(11, 0), (15.6, 4), (17.4, 9), (15.8, 14), (14.6, 16.2)], [0x6E2A2A, RED, RED, 0xB83232], 36, 0.45)
    for y, rr in ((15.9, 15.6), (1.0, 12.4)):
        P.tube([q + UP * (y - 17) + V(math.cos(a) * rr, 0, math.sin(a) * rr) for a in np.linspace(0, 2 * math.pi, 41)], 0.75, BRASS, 8, 0.3, caps=False)
    for a in np.arange(0, 6.28, 0.349):
        d = V(math.cos(a), 0, math.sin(a))
        ball(q + d * 15.9 - UP * 2.4, 0.55, (BRASS,) * 4, 8), P.beam(q + d * 16.3 - UP * 2.8, q + V(math.cos(a + 0.17), 0, math.sin(a + 0.17)) * 13.2 - UP * 15.4, 0.12, 0xF4E8C8)
    y = 0.004
    P.lathe(q, [(15.4, -1.0), (15.4, 0.0), (13.2, y), (12.6, y), (7.2, y), (6.6, y), (0.02, y)], [BRASS, 0xF8EBCB, (NAVY, RED, 0x2E7E6A)[k], 0xF8EBCB, (NAVY, RED, 0x2E7E6A)[k], 0xF8EBCB], 48, 0.6)
    for j in range(3):                                                                                                                                                                                         # three commas chasing round
        a0 = j * 2.094
        for i in range(9):
            u = i / 9
            a, w = a0 + u * 1.7, 1.55 * (1 - u) + 0.1
            P.lathe(q + V(math.cos(a) * 3.7, y + 0.01, math.sin(a) * 3.7), [(w, 0), (0.02, 0.0)], (NAVY, RED, 0x2E7E6A)[k], 14, 0.6)
    pylon(q - UP * 17, w=5)
    P.machine('spring', s_, 0, 1.0)
G = V(166, 14, YB - 74)                                                                                                                                                                                                 # it is made of storm


def titan(x, y, z):
    ax = np.abs(x)
    d = d_egg(x, y - 24, z, (40, 32, 26))
    d = smin(d, d_egg(ax - 30, y - 54, z, (18, 16, 16)), 8)
    d = smin(d, d_egg(x, y - 84, z - 6, (20, 22, 19)), 7)
    lump = 5.5 * (fbm(x, y, z, 0.06, 3, 5) - 0.5) + 3.0 * np.abs(np.sin(x * 0.16 + 1) * np.sin(y * 0.17) * np.sin(z * 0.15))
    d = d - lump
    beard = d_egg(x, y - 64, z - 19, (14, 17, 8)) - 2.6 * np.abs(np.sin(x * 0.5)) * np.abs(np.sin(y * 0.24 + ax * 0.2))
    d = smin(d, beard, 2.2)
    hair = smin(d_egg(ax - 18, y - 92, z - 1, (9, 13, 11)), d_egg(x, y - 107, z - 1, (18, 9, 13)), 3) - 2.4 * np.abs(np.sin(x * 0.42 + y * 0.3))
    d = smin(d, hair, 2)
    d = smin(d, d_egg(x, y - 84, z - 26, (3.8, 5.2, 5.0)), 2)
    return smin(d, d_path(ax, y, z, [(3, 95, 22), (9, 98.5, 23), (16, 96, 19)], [2.0, 2.8, 1.2]), 0.8)


def titan_col(p, n):
    x, y, z = p.T
    ax = np.abs(x)
    k = np.clip(y / 110 + 0.35 * (n[:, 1]), 0, 1)[:, None]
    out = rgb(0x3E4676) * (1 - k) + rgb(0x8E9CCC) * k
    beard = np.minimum(np.hypot(x / 15, (y - 62) / 19), 9) < 1
    hair = (y > 99) | ((ax > 15.5) & (y > 78)) & (y < 200)
    skin = (y > 72) & (ax < 15.5) & (z > 14) & (y < 100)
    out[skin] = rgb(0x7A8AC8)
    out[(beard & (z > 17)) | (hair & (y > 78))] = rgb(0xF0F4FF)
    out[(y > 93.6) & (y < 101.5) & (z > 19.5) & (ax > 2) & (ax < 17)] = rgb(YEL)
    return out


P.sculpt(G, (-62, -12, -34), (62, 122, 40), titan, titan_col, 0, 1.45, 0.9, adaptivity=0.025)
for sg in (-1, 1):
    ball(G + V(sg * 8, 89, 23.4), 3.2, (0xFFF6C0,) * 7, 18, GLOW, 0.9), ball(G + V(sg * 7.4, 88.4, 26.0), 1.2, (0x202848,) * 5, 10)
P.lamp(G + V(0, 96, 50), VOLT, 8e6, 80)
sh = [G + V(sg * 42, 58, 8) for sg in (-1, 1)]
for sg, o in zip((-1, 1), sh):                                                                                                                                                                                                      # arms that beat, one after the other
    with P.part(o, yaw=-math.pi / 2, move=7, args=(0.17, 2.4, 0 if sg < 0 else math.pi, 0)):                                                                                                                      # reaches out along -x, which is towards the road
        P.sculpt((0, 0, 0), (-52, -14, -16), (12, 26, 16), lambda x, y, z, sg=sg: smin(d_path(x, y, z, [(0, 0, 0), (-18, -1, -sg * -3), (-34, 9, sg * 2)], [11, 9, 7]), d_egg(x + 38, y - 11, z - sg * 2, (7.5, 6.8, 7)), 2.5) - 2.4 * np.abs(np.sin(x * 0.3) * np.sin(y * 0.3 + 1) * np.sin(z * 0.3 + 0.5)), lambda p, n: rgb(0x4E5A8E) + (rgb(0x8E9CCC) - rgb(0x4E5A8E)) * np.clip(n[:, 1:2] * 0.6 + 0.4, 0, 1), 0, 1.4, 0.9, adaptivity=0.03)
        P.tube([(-36, 7, sg * 2), (-42, 21, sg * 2), (-56, 27, sg * 2)], [1.8, 1.8, 1.7], TAN, 10, 0.5), P.tube([(-54, 26.4, sg * 2), (-60, 28.4, sg * 2)], 4.4, RED, 14, 0.8)
        P.tube([(-29, 5, sg * 2), (-31.5, 6.6, sg * 2)], 8.6, BRASS, 18, 0.3)
for a, b in ((G + V(-44, 116, 6), G + V(-70, 70, 30)), (G + V(44, 116, 6), G + V(72, 66, 26)), (G + V(10, 128, -10), G + V(34, 168, -30))):
    bolt(a, b, 0.9)

# ---- the inside of the cloud ----------------------------------------------------------------------------------------------------------------
idx = P.run((inside[0] - 14, inside[1] + 14))
path = [tuple(L.pos[i] + UP * 3.4) for i in idx[::7]]
i0 = P.run(inside)
body = [L.pos[i] + UP * 5 for i in i0[::9]]
mn, mx = np.min(body, 0) - V(34, 32, 34), np.max(body, 0) + V(34, 38, 34)
org = (mn + mx) / 2


def cloud(x, y, z):
    d = None
    for k, b in enumerate(body):
        e = b - org
        r_ = 24 + 5 * math.sin(k * 1.7)
        q = np.sqrt((x - e[0]) ** 2 + ((y - e[1] - 3) * 0.92) ** 2 + (z - e[2]) ** 2) - r_
        d = q if d is None else smin(d, q, 9)
    d = d - 4.6 * np.abs(np.sin(x * 0.12) * np.sin(y * 0.14 + 0.6) * np.sin(z * 0.13 + 1.1)) - 4 * (fbm(x, y, z, 0.09, 3, 7) - 0.5)
    hole = d_path(x, y, z, [tuple(np.array(p) - org) for p in path], [13.8] * len(path)) + 2.4 * np.abs(np.sin(x * 0.27) * np.sin(y * 0.3) * np.sin(z * 0.29 + 0.4))
    return np.maximum(d, -hole)


def cloud_col(p, n):
    q = p + org
    dist = np.min([np.linalg.norm(q - np.array(b), axis=1) for b in path], 0)
    in_ = np.clip(1 - (dist - 14.5) / 4, 0, 1)[:, None]
    k = np.clip(0.45 + 0.55 * n[:, 1:2], 0, 1)
    return (rgb(0x4A5482) * (1 - k) + rgb(0xB4C0E0) * k) * (1 - in_) + rgb(0x5A4E9A) * in_


P.sculpt(org, tuple(mn - org), tuple(mx - org), cloud, cloud_col, 0, 1.5, 0.95, adaptivity=0.025)
for k, s_ in enumerate(np.arange(inside[0] + 8, inside[1], 15)):
    q, t, r = P.spot(s_)
    for sd in (-1, 1):
        a = q + r * sd * 12.4 + UP * R.uniform(5, 7)
        bolt(a, q + r * sd * R.uniform(3, 7) + UP * 15.6 + t * R.uniform(-8, 8), 0.28, 7, 0.22, 2, (VOLT, 0xBFE8FF, 0xE8C8FF)[k % 3])
    P.lamp(q + UP * 9, (0xFFF0A0, 0xA8C8FF, 0xD8A8FF)[k % 3], 3.2e6, 34)


def heap(at, w, h, seed, col0=0x46527E, col1=0xB8C4E2, anvil=True):
    """A thunderhead, flat on top."""
    def f(x, y, z):
        d = d_egg(x, y - h * 0.2, z, (w, h * 0.3, w * 0.8))
        d = smin(d, d_egg(x - w * 0.15, y - h * 0.5, z, (w * 0.66, h * 0.34, w * 0.6)), w * 0.2)
        d = smin(d, d_egg(x + w * 0.1, y - h * 0.8, z + w * 0.1, (w * 0.5, h * 0.24, w * 0.5)), w * 0.2)
        if anvil:
            d = smin(d, d_egg(x + w * 0.2, y - h, z, (w * 1.25, h * 0.075, w * 0.9)), w * 0.16)
        s_ = 9.0 / w
        return d - w * 0.13 * (np.abs(np.sin(x * s_ + seed) * np.sin(y * s_ * 1.1 + seed * 2) * np.sin(z * s_)) + 0.8 * (fbm(x + seed * 50, y, z, 2.6 / w, 3, 3) - 0.5))
    P.sculpt(at, (-w * 1.6, -h * 0.16, -w * 1.2), (w * 1.6, h * 1.2, w * 1.2), f, lambda p, n: rgb(col0) + (rgb(col1) - rgb(col0)) * np.clip(0.25 + 0.5 * n[:, 1:2] + 0.35 * p[:, 1:2] / h, 0, 1), R.uniform(0, 6), w / 19, 0.95, adaptivity=0.03)


for k, (x, z, w, h, y) in enumerate(((-60, 230, 74, 150, -10), (430, 150, 90, 190, -12), (470, -190, 80, 170, -12), (40, -330, 92, 200, -12), (-340, -250, 84, 180, -12), (-420, 40, 90, 190, -12), (190, 190, 52, 96, -8), (-300, 190, 60, 120, -10), (-10, -46, 24, 30, 0))):
    heap(V(x, y, z), w, h, k * 1.3 + 0.4, anvil=k < 8)
    if k < 6:
        bolt(V(x + R.uniform(-20, 20), h * 0.35, z + (40 if z < 0 else -40)), V(x + R.uniform(-40, 40), -4, z + (90 if z < 0 else -90)), 1.6, 12, 0.12, 4)

# ---- the masts that draw it down ------------------------------------------------------------------------------------------------------------------
M = []
for k, s_ in enumerate(np.arange(S['masts'][0] - 6, S['masts'][0] + 112, 29)):
    tops = []
    for sd in (-1, 1):
        q, t, r = P.edge(s_, sd, 5.0)
        p = V(q[0], q[1] - 30, q[2])
        pylon(V(p[0], q[1] + 9, p[2]), q[1] - 60, 1.6, STEEL)
        P.lathe(V(p[0], q[1] + 9, p[2]), [(2.4, 0), (2.4, 0.8), (0.9, 1.2)] + [v for j in range(6) for v in ((1.8 - j * 0.1, 1.8 + j * 1.3), (1.0, 2.4 + j * 1.3))] + [(0.7, 10)], [IRON, IRON] + [0xC86A3A, 0xE88A4A] * 7, 14, 0.35)
        P.lathe(V(p[0], q[1] + 19.6, p[2]), [(0.7, -0.6), (3.6, 0.4), (4.1, 1.4), (3.6, 2.4), (0.7, 3.2)], STEEL, 24, 0.15)
        ball(V(p[0], q[1] + 24.6, p[2]), 1.5, (VOLT,) * 5, 12, GLOW, 1.0)
        tops.append(V(p[0], q[1] + 21, p[2]))
    a, b = tops
    n = 12
    for j in range(2):
        P.tube([mix(a, b, u / n) + UP * (5 * math.sin(u / n * math.pi) + (R.uniform(-1.3, 1.3) if 0 < u < n else 0)) + V(R.uniform(-1, 1), 0, R.uniform(-1, 1)) * (0 < u < n) for u in range(n + 1)], 0.3 - j * 0.1, (VOLT, 0xBFE8FF)[j], 4, 1.0, GLOW, caps=False)
    P.lamp((a + b) / 2 + UP * 2, VOLT, 3.4e6, 44)

# ---- what there is to do ----------------------------------------------------------------------------------------------------------------------------
P.boxes(L.len + 60, -5.4, -1.8, 1.8, 5.4)
P.boxes(S['ship'][0] + 104, -4.8, 0, 4.8)
P.boxes(S['twister'][0] + 120, -4.8, 0, 4.8)
P.boxes(S['twister'][0] + 300, -4.8, 0, 4.8)
P.boxes(S['drums'][0] + 44, -4.6, 0, 4.6)
P.boxes(inside[0] + 40, -4.6, 0, 4.6)
P.boxes(S['masts'][0] + 64, -4.8, 0, 4.8)
P.pads((S['ship'][0] + 34, 0), (S['ship'][0] + 150, 4.4), (S['twister'][0] + 60, -4.6), (S['twister'][0] + 200, -4.6), (S['twister'][0] + 350, -4.6), (launch - 30, 0), (inside[0] + 84, 0), (S['masts'][0] + 100, 4.4))
P.zone('wind', (S['twister'][0] + 140, S['twister'][0] + 280), (-1, 1), 8.0)
P.machine('bolt', S['ship'][0] + 74, 4.2, 5.0, 0.0), P.machine('bolt', inside[1] - 12, -4.4, 5.0, 0.5), P.machine('bolt', S['ship'][0] + 128, -4.2, 5.0, 0.4)
P.kick(L.len - 100, 4.6, 2.4), P.kick(S['ship'][0] + 58, -4.4)
c.mark('mover', S['masts'][0] + 84, 0.55, 0.9), c.mark('mover', S['ship'][0] + 90, 0.6, 0.8)
P.save(0)
