"""Gearspire: across the face of a watch as wide as a town, round the sun of a great orrery, along a music box, past the
pendulum of a cuckoo clock, and home through the coils of a mainspring. All of it above the clouds, and all of it going.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from place import *

P = Place('gearspire', [
    #  x     z     y    half  left   right
    (-70,     0, 30.0, 9.6,  10.8, 10.8, 'dial'),
    (0,       0, 30.0, 9.6,  10.8, 10.8),
    (74,      0, 30.0, 9.6,  10.8, 10.8, 'bridge'),
    (124,     4, 30.4, 9.4,  10.6, 10.6),
    (166,    10, 31.0, 9.4,  10.6, 10.6),
    (208,     2, 32.0, 9.2,  10.4, 10.4, 'orrery'),
    (266,   -28, 35.0, 9.2,  10.4, 10.4),
    (292,   -88, 38.5, 9.2,  10.4, 10.4),
    (266,  -148, 42.0, 9.2,  10.4, 10.4),
    (208,  -178, 45.0, 9.2,  10.4, 10.4),
    (150,  -186, 47.0, 9.4,  10.8, 10.8, 'box'),
    (90,   -186, 47.0, 9.4,  10.8, 10.8),
    (30,   -186, 47.0, 9.4,  10.8, 10.8),
    (-24,  -186, 47.0, 9.4,  10.8, 10.8),
    (-90,  -184, 36.0, 9.4,  10.8, 10.8),
    (-156, -180, 23.0, 9.8,  11.2, 11.2, 'cuckoo'),
    (-206, -176, 22.4, 9.4,  10.6, 10.6),
    (-250, -152, 22.4, 9.2,  10.4, 10.4),
    (-262, -108, 23.4, 9.2,  10.4, 10.4, 'spring'),
    (-232,  -72, 25.6, 9.2,  10.4, 10.4),
    (-216,  -34, 27.6, 9.2,  10.4, 10.4),
    (-242,    6, 29.4, 9.2,  10.4, 10.4, 'home'),
    (-228,   46, 30.6, 9.2,  10.4, 10.4),
    (-186,   48, 31.0, 9.4,  10.6, 10.6),
    (-146,   14, 30.6, 9.4,  10.8, 10.8),
    (-108,    2, 30.0, 9.6,  10.8, 10.8),
], ['foundry'], seed=52)
L, S, c, R, on = P.L, P.S, P.c, P.R, P.on
BRASS, COPPER, STEEL, IRON, CREAM, WHITE, RED, INK, WOOD, WALNUT, TEAL, ROSE = 0xD8A848, 0xC8704A, 0x9AA6B4, 0x3A3E48, 0xF6EBD0, 0xFFFAF0, 0xC23A3A, 0x26262E, 0x9A5E38, 0x6E3E28, 0x2E7E86, 0xE87A9A
PALE, DARKB = 0xF0CC7C, 0x9A7434
ex, ez = np.array([1.0, 0, 0]), np.array([0, 0, 1.0])
V = lambda x, y, z: np.array([x, y, z], float)

P.flat(on('dial', -60, 0))
P.deck((0, L.len))
gap = S['bridge'][0] + 44
P.jump(gap, 14)
launch, land1 = S['cuckoo'][0] - 126, S['cuckoo'][0] - 4
P.flight(launch, land1, ((0.25, -4, 1.0), (0.52, 4, 1.6), (0.78, -2, 0.8)))
ring = on('orrery', 4, -6)
box = (S['box'][0] + 6, launch - 4)
hut = (S['cuckoo'][0] + 26, S['cuckoo'][0] + 52)
P.indoor(hut, 0.6, 8)
coil = on('spring', 4, -6)

# ---- the road ------------------------------------------------------------------------------------
P.lay((1, on('dial', -24, 6), 1), (2, (box[0], launch + 1), 1), (3, coil, 2), soft=0)
P.walls()
rail = ([(0.5, 0.66, 0.14, COPPER, 0, 0.3), (1.02, 1.24, 0.2, BRASS, 0, 0.3)], (4, 1.45, 0.17, BRASS, IRON))
P.fence((S['bridge'][0] + 8, gap - 1), 0, *rail), P.fence((gap + 15, box[0] - 2), 0, *rail), P.fence((land1, hut[0] - 1), 0, *rail), P.fence((hut[1] + 1, L.len - 26), 0, *rail)
P.curb((RED, CREAM), skip=(ring, (box[0], land1 + 8), hut, coil))
P.sides((S['bridge'][0] + 8, box[0]), 0.7, 0.3, CREAM, 0.7), P.sides((land1, L.len - 30), 0.7, 0.3, CREAM, 0.7)
P.slab((S['bridge'][0] + 2, gap), 2.0, DARKB, IRON, 0.8, 0.4), P.slab((gap + 14, S['orrery'][0]), 2.0, DARKB, IRON, 0.8, 0.4)
P.slab((S['orrery'][0], box[0]), 2.6, BRASS, DARKB, 1.2, 0.35), P.slab((land1, L.len - 24), 2.0, DARKB, IRON, 0.8, 0.4)
P.sky((0, L.len), 12, 4)


def plate(p, r, h, col, side=None, sides=72, code=0, rough=0.4):
    P.lathe(p, [(r, -h), (r, 0), (0.02, 0)], [side or col, col], sides, rough, code)


def column(p, r, foot=-14.0, col=BRASS):
    """A turned pillar that goes down into the cloud."""
    h = p[1] - foot
    P.lathe(V(p[0], foot, p[2]), [(r * 1.5, 0), (r * 1.3, h * 0.2), (r * 0.8, h * 0.24), (r * 0.7, h * 0.7), (r, h * 0.76), (r * 1.05, h * 0.84), (r * 0.8, h * 0.88), (r * 1.6, h * 0.97), (r * 1.6, h)], [tint(col, 0, 0.3), col, tint(col, 0, 0.12), col, tint(col, 0xFFFFFF, 0.2), col, tint(col, 0, 0.1), col], 18, 0.35)


def ball(p, r, cols, m=None, sides=26, code=0, rough=0.35):
    a = np.linspace(-math.pi / 2, math.pi / 2, len(cols) + 1)
    P.lathe(p, [(max(r * math.cos(v), 0.01), r * math.sin(v)) for v in a], list(cols), sides, rough, code)


# ---- the watch --------------------------------------------------------------------------------------
C, RW = V(2, 29.7, 0), 88.0
P.lathe(C, [(RW * 0.3, -26), (RW * 0.8, -20), (RW * 1.02, -9), (RW * 1.06, -3), (RW * 1.06, -0.1), (RW * 0.96, -0.1)], [DARKB, BRASS, BRASS, PALE, BRASS], 96, 0.3)
_rim = [(1.06, -0.1), (1.06, 1.6), (1.02, 2.8), (0.97, 2.2), (0.96, -0.1)]              # its raised edge, open where the road crosses it
_on = [min(np.hypot(L.pos[:, 0] - C[0] - math.cos(a) * RW, L.pos[:, 2] - C[2] - math.sin(a) * RW)) > 12.6 for a in (np.arange(288) + 0.5) * math.pi / 144]
for i in range(288):
    w = lambda k, q: C + V(math.cos(k * math.pi / 144) * RW * q[0], q[1], math.sin(k * math.pi / 144) * RW * q[0])
    if _on[i]:
        for (q0, q1), col in zip(zip(_rim, _rim[1:]), (PALE, PALE, PALE, BRASS)):
            f = [w(i, q0), w(i + 1, q0), w(i + 1, q1), w(i, q1)]
            P.m.face(f if np.cross(f[1] - f[0], f[2] - f[0]) @ ((f[0] + f[2]) / 2 - w(i + 0.5, (1.01, 0.8))) > 0 else f[::-1], col, 0.3)
        for j, k in ((i - 1, i), (i + 1, i + 1)):
            if not _on[j % 288]:
                f, d = [w(k, q) for q in _rim], w(k, (1, 0)) - w(i + 0.5, (1, 0))
                P.m.face(f if np.cross(f[1] - f[0], f[2] - f[0]) @ d > 0 else f[::-1], BRASS, 0.3)
n = 96
for i in range(n):                                                                  # enamel, with a sunk ring for the seconds
    a, b = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n
    w = lambda q, t, y=0.0: C + V(math.cos(t) * q, y, math.sin(t) * q)
    for q0, q1, col in ((0.02, 0.5, 0xFFF6E0), (0.5, 0.52, BRASS), (0.52, 0.86, CREAM), (0.86, 0.9, 0x3A4A6A), (0.9, 0.965, 0xFFF6E0)):
        f = [w(RW * q0, b), w(RW * q1, b), w(RW * q1, a), w(RW * q0, a)]
        P.m.face(f if np.cross(f[1] - f[0], f[2] - f[0])[1] > 0 else f[::-1], col, 0.25 if col != BRASS else 0.3)
for i in range(60):
    a = 2 * math.pi * i / 60
    d, e = V(math.cos(a), 0, math.sin(a)), V(-math.sin(a), 0, math.cos(a))
    if i % 5:
        P.m.box(C + d * RW * 0.93 + UP * 0.06, (0.5, 0.06, 1.7), INK, e, d)
    else:
        P.m.box(C + d * RW * 0.93 + UP * 0.12, (1.1, 0.12, 2.4), BRASS, e, d, 0.3)


def numeral(o, d, e, txt, k):
    """Roman figures standing on their ring, read from the middle. d outwards, e to the right as read."""
    w = {'I': 1.3, 'V': 3.4, 'X': 3.4}
    x = -sum(w[t] for t in txt) / 2
    for t in txt:
        m = x + w[t] / 2
        x += w[t]
        bars = {'I': ((0, -1, 0, 1),), 'V': ((-1, 1, 0, -1), (0, -1, 1, 1)), 'X': ((-1, -1, 1, 1), (-1, 1, 1, -1))}[t]
        for x0, y0, x1, y1 in bars:
            p0, p1 = o + e * (m + x0 * 1.2) * k + d * y0 * 3.6 * k, o + e * (m + x1 * 1.2) * k + d * y1 * 3.6 * k
            P.beam(p0, p1, (0.42 * k, 0.4), INK, 0.3)
        for sg in (-1, 1):
            P.beam(o + e * (m - w[t] * 0.44) * k + d * sg * 3.7 * k, o + e * (m + w[t] * 0.44) * k + d * sg * 3.7 * k, (0.22 * k, 0.4), INK, 0.3)


for i, txt in enumerate(('XII', 'I', 'II', 'III', 'IIII', 'V', 'VI', 'VII', 'VIII', 'IX', 'X', 'XI')):
    a = -math.pi / 2 + i * math.pi / 6
    if i in (3, 9):
        continue                                                                        # where the road comes and goes
    d = V(math.cos(a), 0, math.sin(a))
    numeral(C + d * RW * 0.69 + UP * 0.2, d, V(-math.sin(a), 0, math.cos(a)), txt, 1.5)
for sd in (-1, 1):                                                                       # two small dials, one with its works showing
    o = C + V(-4, 0, sd * 31)
    P.lathe(o, [(15, 0), (15, 0.7), (13.6, 0.9), (13.4, 0.25)], BRASS, 48, 0.3)
    if sd < 0:
        P.lathe(o, [(13.4, 0.2), (0.02, 0.2)], 0x2E4A7A, 48, 0.3)
        for i in range(12):
            d = V(math.cos(i * math.pi / 6), 0, math.sin(i * math.pi / 6))
            P.m.box(o + d * 11.4 + UP * 0.3, (0.3, 0.1, 1.3), PALE, V(-d[2], 0, d[0]), d, 0.3)
        with P.part(o + UP * 0.9, args=(-0.9, 0, 0, 0)):
            P.m.box((0, 0, 3.6), (0.36, 0.22, 7.6), PALE, rough=0.3), P.lathe((0, -0.4, 0), [(1.4, 0), (1.4, 1), (0.02, 1.4)], BRASS, 16, 0.3)
        P.lathe(o + V(5, 0.3, -5), [(3.2, 0), (0.02, 0.05)], 0xFFF0C0, 20, 0.7, GLOW)                 # the moon in it
    else:
        P.lathe(o, [(13.4, -3), (0.02, -3)], IRON, 48, 0.5), P.lathe(o, [(13.4, 0.3), (13.4, -3)], DARKB, 48, 0.4)
        for (x, z, r, k, y) in ((-4, -3, 7.4, 1, -1.8), (6.6, 3.0, 5.0, -1.48, -1.2), (-2, 8.2, 4.2, -1.76, -0.6), (4.6, -7.6, 4.6, 1.2, -0.4)):
            with P.part(o + V(x, y, z), args=(0.7 * k, 0, 0, 0)):
                P.cog((0, 0, 0), UP, r, int(r * 4), 0.6, (BRASS, PALE, COPPER, STEEL)[int(abs(k) * 10) % 4], r * 0.7, 5, 0.09)
                P.tube([(0, -1, 0), (0, 1.0, 0)], r * 0.12, RED, 10, 0.2)
for sx in (-1, 1):                                                                     # its hands, on a four-legged arch over the road
    for sz in (-1, 1):
        P.tube([C + V(sx * 7, 0, sz * 13.4), C + V(sx * 6, 7, sz * 12.6), C + V(sx * 3.4, 11.4, sz * 7), C + V(0, 13, 0)], [1.1, 0.9, 0.8, 0.9], BRASS, 12, 0.3)
        P.lathe(C + V(sx * 7, 0, sz * 13.4), [(2.0, 0), (2.0, 0.8), (1.2, 1.6)], PALE, 16, 0.3)
P.lathe(C + UP * 11.6, [(0.3, 0), (3.6, 0.8), (3.6, 2.4), (1.2, 2.8), (1.2, 8)], [PALE, BRASS, BRASS, BRASS], 28, 0.3)
for rate, ln, w, y, col in ((-0.03, 40, 2.6, 15.2, 0x2E4A8A), (-0.12, 66, 2.0, 17.0, 0x2E4A8A), (-0.7, 74, 0.5, 18.6, RED)):
    with P.part(C + UP * y, yaw=ln * 0.045, args=(rate, 0, 0, 0)):
        P.lathe((0, -0.5, 0), [(2.6, 0), (2.6, 1), (0.02, 1.3)], PALE, 24, 0.3)
        if w > 1:
            prof = [(0, w * 0.5), (0.5, w * 0.45), (0.62, w * 1.5), (0.7, w * 0.5), (1.0, 0.05)]
            for (u0, a0), (u1, a1) in zip(prof, prof[1:]):
                for sg in (1, -1):
                    f_ = [V(-a0, 0.35 * sg, u0 * ln), V(a0, 0.35 * sg, u0 * ln), V(a1, 0.35 * sg, u1 * ln), V(-a1, 0.35 * sg, u1 * ln)]
                    P.m.face(f_ if (np.cross(f_[1] - f_[0], f_[2] - f_[0])[1] > 0) == (sg > 0) else f_[::-1], col, 0.25)
                    e_ = [V(a0 * sg, -0.35, u0 * ln), V(a1 * sg, -0.35, u1 * ln), V(a1 * sg, 0.35, u1 * ln), V(a0 * sg, 0.35, u0 * ln)]
                    P.m.face(e_ if np.cross(e_[1] - e_[0], e_[2] - e_[0])[0] * sg > 0 else e_[::-1], tint(col, 0, 0.3), 0.3)
        else:
            P.beam((0, 0, -16), (0, 0, ln), (w, 0.3), col, 0.3), P.cog((0, 0, -16), UP, 2.6, 20, 0.3, col, 1.6, tooth=0)
o = C + V(0, 0, -RW * 1.06)                                                                 # its crown and bow, out to one side
P.tube([o + UP * -2, o + UP * -2 - ez * 9], 6.4, BRASS, 28, 0.3)
for i in range(28):
    a = 2 * math.pi * i / 28
    P.tube([o - UP * 2 - ez * 9 + V(math.cos(a) * 8.6, math.sin(a) * 8.6, 0), o - UP * 2 - ez * 19 + V(math.cos(a) * 8.6, math.sin(a) * 8.6, 0)], 1.05, PALE, 6, 0.3)
P.tube([o - UP * 2 - ez * 8.8, o - UP * 2 - ez * 19.4], 8.6, BRASS, 28, 0.3)
P.tube([o - UP * 2 - ez * 24 + V(math.cos(a) * 19, 0, math.sin(a) * -19 - 8) for a in np.linspace(-0.6, math.pi + 0.6, 22)], 1.9, PALE, 12, 0.3)
column(C - UP * 24, 16, -20, DARKB)
P.fence(on('dial', -28, 8), 0, [(0.0, 0.42, 0.7, PALE, 0, 0.3)], (6, 0.9, 0.3, BRASS))
for s_, sd in ((L.len - 34, -1), (L.len - 34, 1), (L.len + 86, -1), (L.len + 86, 1), (L.len + 30, 1)):
    o, t, r = P.edge(s_, sd, 4)
    if c.fits(o + r * sd * 2, t, (8, 3.4)):
        P.crowd(o + UP * 0.2, t, -r * sd, 7, 4, (WALNUT, WOOD), (RED, TEAL, BRASS, ROSE, CREAM))

# ---- the orrery ----------------------------------------------------------------------------------------
O = V(208, 0, -88)
column(O + UP * 44, 7, -20)
P.lathe(O, [(13, 40), (15, 42), (15, 44), (5, 47), (3.4, 53)], [DARKB, BRASS, PALE, BRASS], 32, 0.3)
SUN = O + UP * 66
ball(SUN, 14, [0xFFB838, 0xFFC850, 0xFFD868, 0xFFE488, 0xFFD868, 0xFFC850, 0xFFB838], code=GLOW, rough=0.85, sides=36)
for i in range(16):                                                                         # its rays
    a = i * math.pi / 8
    d, e = V(math.cos(a), 0, math.sin(a)), V(-math.sin(a), 0, math.cos(a))
    ln = 9 if i % 2 else 13
    pts = [SUN + d * 14.4 + e * 2.3, SUN + d * (14.4 + ln * 0.5) + e * 1.6 * (1 if i % 2 else -0.4), SUN + d * (14.4 + ln), SUN + d * (14.4 + ln * 0.5) - e * 0.8, SUN + d * 14.4 - e * 2.3]
    for sg in (0.4, -0.4):
        f = [p + UP * sg for p in pts]
        P.m.face(f if (np.cross(f[1] - f[0], f[2] - f[0])[1] > 0) == (sg > 0) else f[::-1], PALE, 0.3)
P.lamp(SUN, 0xFFC868, 26_000_000, 130)
for k, (rad, y, r, cols, rate, ringed, moon) in enumerate((
        (30, 52, 3.4, (0x9A8A78, 0xC0B09A, 0xA89880, 0xC8B8A0, 0x9A8A78), 0.42, False, False),
        (45, 56, 5.6, (0xE0A060, 0xF0C080, 0xE8A858, 0xF4D098, 0xE0A060), -0.28, False, False),
        (62, 60, 6.6, (0xE8F4F8, 0x3A8AD8, 0x4AB070, 0x3A8AD8, 0x4AB070, 0xE8F4F8), 0.2, False, True),
        (88, 68, 9.0, (0xC86A4A, 0xF0C8A0, 0xD8885A, 0xF4DCB8, 0xC86A4A, 0xF0C8A0, 0xD8885A), -0.13, False, True),
        (120, 74, 10.5, (0xE8C880, 0xD8B068, 0xF0D898, 0xE0BC78, 0xD8B068, 0xE8C880), 0.09, True, False))):
    with P.part(O + UP * y, args=(rate, 0, 0, 0)):
        d = V(math.cos(k * 1.7), 0, math.sin(k * 1.7))
        e = np.cross(UP, d)
        hub = 4.4 + 0.4 * k
        P.lathe((0, 0, 0), [(3.0, -1.2), (hub, -0.9), (hub, 0.9), (3.0, 1.2)], (BRASS, PALE)[k % 2], 24, 0.3)
        P.tube([d * 3, d * rad], [0.85, 0.5], BRASS, 10, 0.3), P.tube([-d * 3, -d * rad * 0.34], [0.85, 0.6], BRASS, 10, 0.3), ball(-d * rad * 0.34, 2.2, (DARKB, BRASS, PALE, BRASS), sides=14)
        up = 3.0 + r
        P.tube([d * rad - UP * 1.2, d * rad + UP * up], 0.5, BRASS, 8, 0.3)
        q = d * rad + UP * up
        ball(q, r, cols, sides=30)
        if ringed:
            for r0, r1, col in ((1.35, 1.62, PALE), (1.68, 2.05, 0xD89A60)):
                for sg in (1, -1):
                    P.lathe(q + UP * 0.1 * sg, [(r * r0, 0), (r * r1, 0.0)] if sg < 0 else [(r * r1, 0), (r * r0, 0.0)], col, 40, 0.35)
        if moon:
            P.tube([q - UP * r * 0.2, q + e * r * 1.7 + UP * r * 0.4], 0.16, BRASS, 6), ball(q + e * r * 1.8 + UP * r * 0.44, r * 0.26, (0xD8DCE4, 0xF0F2F6, 0xD8DCE4), sides=14)
s_ = ring[0]
for s_ in np.arange(ring[0], ring[1], 3.3):                                                     # the ring is a gear: teeth on its outer edge, spokes to the middle
    o, t, r = P.edge(s_, 1, 2.4, -1.4)
    P.m.box(o, (0.95, 1.1, 1.5), BRASS, t, r, 0.35)
for s_ in np.arange(ring[0] + 14, ring[1] - 6, 27):
    a, t, r = P.edge(s_, -1, 1.0, -1.8)
    P.tube([a, mix(a, O + UP * (a[1] - 9), 0.6) - UP * 4, O + UP * 40], [1.0, 0.8, 1.2], DARKB, 10, 0.35)
    column(P.edge(s_ + 13, 1, 0.2, -2.4)[0], 2.2, -14)
for i in range(12):                                                                                  # signs of the months, on a rail inside the ring
    s_ = mix(ring[0] + 10, ring[1] - 10, i / 11)
    o, t, r = P.edge(s_, -1, 1.2)
    P.tube([o - UP * 1.5, o + UP * 5], 0.2, BRASS, 8, 0.3), P.cog(o + UP * 6.6, -r, 1.7, 8 if i % 2 else 12, 0.3, (PALE, 0x3A5AA0, COPPER)[i % 3], 0.9 if i % 2 else 0, 0, 0.2)

# ---- the music box --------------------------------------------------------------------------------------
bx0, bx1 = -34.0, 146.0
by, bz = P.spot(sum(box) / 2)[0][1], -186.0
mid = V((bx0 + bx1) / 2, by, bz)
HB, FRONT, BACK = (bx1 - bx0) / 2, 26.0, 44.0                                # half its length; how far it reaches to each side
zc = bz + (FRONT - BACK) / 2
hd = (FRONT + BACK) / 2
P.m.box(V(mid[0], by - 0.6, zc), (HB, 0.45, hd), 0x8E2E4A, rough=0.95)              # lined with velvet
P.m.box(V(mid[0], by - 9, zc), (HB + 1.6, 7.9, hd + 1.6), WALNUT, rough=0.45)
P.m.box(V(mid[0], by - 17.6, zc), (HB + 3.4, 1.2, hd + 3.4), BRASS, rough=0.3), P.m.box(V(mid[0], by - 0.9, zc), (HB + 2.4, 0.6, hd + 2.4), BRASS, rough=0.3)
for x in (bx0 + 4, bx1 - 4):
    for z in (bz + FRONT - 4, bz - BACK + 4):
        column(V(x, by - 18, z), 4.0, -16)
for z, sg in ((bz + FRONT, 1), (bz - BACK, -1)):                                          # panels, inlaid
    for i in range(6):
        x = bx0 + (i + 0.5) * 2 * HB / 6
        P.m.box(V(x, by - 9, z + sg * 1.7), (HB / 6 - 2, 5.6, 0.3), WOOD, rough=0.35), P.m.box(V(x, by - 9, z + sg * 1.8), (HB / 6 - 3, 4.6, 0.3), WALNUT, rough=0.35)
        P.cog(V(x, by - 9, z + sg * 2.2), ez * sg, 3.6, 12, 0.3, PALE, 2.4, 6, 0.16), P.lathe(V(x, by - 9, z + sg * 2.3), [(0.02, -1.0), (1, 0), (0.02, 1.0)], RED, 10, 0.2)
P.m.box(V(mid[0], by + 1.0, bz + FRONT + 0.4), (HB, 1.4, 1.0), WALNUT, rough=0.4), P.m.box(V(mid[0], by + 2.6, bz + FRONT + 0.4), (HB + 0.4, 0.3, 1.4), BRASS, rough=0.3)
for x, sg in ((bx0, -1), (bx1, 1)):                                                          # its ends, with a gilded arch where the road goes through
    for z0, z1 in ((bz + 13, bz + FRONT), (bz - BACK, bz - 13)):
        P.m.box(V(x, by + 5, (z0 + z1) / 2), (1.2, 6, (z1 - z0) / 2), WALNUT, rough=0.4), P.m.box(V(x, by + 11.2, (z0 + z1) / 2), (1.6, 0.4, (z1 - z0) / 2 + 0.4), BRASS, rough=0.3)
    P.tube([V(x, by - 1, bz - 13)] + [V(x, by + 5 + 11 * math.sin(a), bz - 13 * math.cos(a)) for a in np.linspace(0, math.pi, 21)] + [V(x, by - 1, bz + 13)], 1.1, BRASS, 12, 0.3)
    P.lathe(V(x, by + 16.4, bz), [(0.05, -1), (2.0, 0.4), (1.2, 1.4), (2.2, 3.4), (0.05, 6)], PALE, 14, 0.3)
lid = lambda u, v, w=0.0: V(bx0 + u * 2 * HB, by + 1 + v * 58, bz - BACK - 1 - v * 21) + norm(V(0, 21, 58)) * w     # the lid stands open behind, painted with a night sky
nu, nv = 90, 30
for i in range(nu):
    for j in range(nv):
        f = [lid(i / nu, j / nv), lid((i + 1) / nu, j / nv), lid((i + 1) / nu, (j + 1) / nv), lid(i / nu, (j + 1) / nv)]
        v = fbm(np.array(i * 0.053), np.array(j * 0.075), np.array(0.0), 1.0, 3, 5)
        P.m.face(f, tint(tint(0x1E2A6A, 0xE88A8A, max(0, 0.75 - j / nv * 1.1)), 0x5A6AC8, float(np.clip((v - 0.45) * 2, 0, 0.6))), 0.5)
P.m.face([lid(1, 0, -2), lid(0, 0, -2), lid(0, 1, -2), lid(1, 1, -2)], WALNUT, 0.4)
for a, b in ((lid(0, 0), lid(0, 1)), (lid(0, 1), lid(1, 1)), (lid(1, 1), lid(1, 0)), (lid(1, 0), lid(0, 0))):
    P.beam(a, b, (1.8, 1.8), WALNUT, 0.4), P.beam(a + V(0, 0.4, 1.4), b + V(0, 0.4, 1.4), 0.6, BRASS, 0.3)
for _ in range(90):
    u, v = R.uniform(0.03, 0.97), R.uniform(0.3, 0.96)
    P.cog(lid(u, v, 0.4), norm(V(0, 21, 58)), R.uniform(0.3, 1.0), 5, 0.1, 0xFFF0B8, tooth=0.8)
m0 = lid(0.76, 0.68, 0.5)
P.cog(m0, norm(V(0, 21, 58)), 7.0, 40, 0.3, 0xFFF0C8, tooth=0.0), P.cog(m0 + V(2.8, 1.2, 0.2), norm(V(0, 21, 58)), 5.9, 40, 0.3, 0x2A3A80, tooth=0.0)
for i in range(3):                                                                                       # hills along the foot of it
    pts = [lid(u, 0.02, 0.3 + i * 0.3) for u in (0, 1)] + [lid(u, 0.13 + 0.1 * (2 - i) + 0.05 * math.sin(u * 17 + i * 2) + 0.03 * math.sin(u * 41 + i), 0.3 + i * 0.3) for u in np.linspace(1, 0, 40)]
    base = [lid(u, 0.02, 0.3 + i * 0.3) for u in np.linspace(1, 0, 40)]
    for k in range(39):
        f = [base[k], pts[2 + k], pts[3 + k], base[k + 1]]
        P.m.face(f if np.cross(f[1] - f[0], f[2] - f[0])[2] > 0 else f[::-1], (0x6A4A8A, 0x4A3A78, 0x2E2A5E)[i], 0.7)
cz, cy_, CR = bz - 29.0, by + 7.4, 9.6                                                                     # the cylinder, all pins
P.tube([V(bx0 + 14, cy_, cz), V(bx1 - 14, cy_, cz)], 1.4, STEEL, 12, 0.25)
with P.part(V((bx0 + bx1) / 2, cy_, cz), move=6, args=(-0.35, 0, 0, 0)):
    H = HB - 22
    P.tube([V(-H, 0, 0), V(H, 0, 0)], CR, BRASS, 48, 0.28)
    for x in (-H, H):
        P.tube([V(x - 0.8, 0, 0), V(x + 0.8, 0, 0)], CR + 0.7, PALE, 48, 0.3)
    for x in np.arange(-H + 3, H - 2, 2.6):
        for a in np.arange(0, 6.28, 0.38):
            if R.random() < 0.42:
                d = V(0, math.cos(a), math.sin(a))
                P.m.box(V(x, 0, 0) + d * (CR + 0.6), (0.3, 0.7, 0.3), PALE, ex, np.cross(ex, d), 0.25)
for x in (bx0 + 13, bx1 - 13):
    P.m.box(V(x, by + 4, cz), (1.4, 5, 3.6), BRASS, rough=0.3), P.tube([V(x - 1.6, cy_, cz), V(x + 1.6, cy_, cz)], 3.6, BRASS, 24, 0.3)
with P.part(V(bx1 - 8.5, cy_, cz), move=6, args=(-0.35, 0, 0, 0)):
    P.cog((0, 0, 0), ex, 11.5, 40, 1.6, PALE, 7.6, 6, 0.08)
with P.part(V(bx1 - 8.5, cy_ + 15.2, cz + 5.5), move=6, args=(0.9, 0, 0, 0)):
    P.cog((0, 0, 0), ex, 4.8, 16, 1.6, COPPER, 3.0, 5, 0.12)
P.beam(V(bx1 - 8.5, by, cz + 13), V(bx1 - 8.5, cy_ + 15.2, cz + 5.5), 0.6, BRASS)
nt = 46                                                                                                       # and the comb it plays
for i in range(nt):
    x = mix(bx0 + 24, bx1 - 24, (i + 0.5) / nt)
    w = (bx1 - bx0 - 48) / nt / 2 - 0.12
    P.m.box(V(x, by + 1.9, bz - 16.0 - 1.6), (w, 0.22, 2.2 + 1.2 * i / nt), tint(STEEL, 0xFFFFFF, 0.3 if i % 2 else 0.1), rough=0.2)
P.m.box(V(mid[0], by + 0.6, bz - 13.6), (HB - 23, 1.3, 1.5), 0x5A6472, rough=0.3)
P.fence((box[0] + 2, launch - 1), 1, [(0.0, 0.5, 0.5, BRASS, 0, 0.3)]), P.fence((box[0] + 2, launch - 1), -1, [(0.0, 0.5, 0.5, BRASS, 0, 0.3), (1.0, 1.2, 0.2, BRASS, 0, 0.3)], (5, 1.35, 0.18, BRASS))
D = V(22, by - 0.1, bz + 19.5)                                                                                    # the dancer, on her looking-glass
P.lathe(D, [(6.2, 0), (6.2, 1.2), (5.4, 1.6)], BRASS, 36, 0.3), P.lathe(D, [(5.4, 1.5), (0.02, 1.5)], 0xD8ECF8, 36, 0.06)
with P.part(D + UP * 1.6, args=(0.9, 0, 0, 0)):
    SKIN, PINK_ = 0xF6D8C0, 0xFF9AC0
    P.tube([(0, 0, 0), (0, 0.8, 0), (0, 6.2, 0)], [0.14, 0.42, 0.6], SKIN, 10, 0.4), P.lathe((0, 0, 0), [(0.1, 0), (0.42, 0.7), (0.5, 1.8)], PINK_, 10, 0.4)
    P.tube([(0, 6.0, 0), (1.9, 4.6, 0.3), (0.3, 3.4, 0.2)], [0.58, 0.46, 0.24], SKIN, 10, 0.4)
    for k, (r0, y) in enumerate(((4.6, 6.5), (4.0, 6.9), (3.2, 7.3))):                                              # tutu
        for i in range(24):
            a, b = i * math.pi / 12, (i + 1) * math.pi / 12
            wv = lambda j: 0.28 * (1 if j % 2 else -1)
            f = [V(math.cos(a) * 0.7, y, math.sin(a) * 0.7), V(math.cos(b) * 0.7, y, math.sin(b) * 0.7), V(math.cos(b) * r0, y + wv(i + 1), math.sin(b) * r0), V(math.cos(a) * r0, y + wv(i), math.sin(a) * r0)]
            for v in (f, f[::-1]):
                P.m.face(v, tint(PINK_, 0xFFFFFF, 0.2 + 0.25 * k), 0.7)
    P.lathe((0, 6.6, 0), [(0.9, 0), (0.7, 1.0), (0.95, 2.4), (0.6, 3.0), (0.32, 3.3), (0.3, 3.9)], [PINK_, PINK_, PINK_, SKIN, SKIN], 14, 0.4)
    ball(V(0, 11.2, 0), 0.95, (SKIN, SKIN, SKIN, 0x6A3A24, 0x6A3A24), sides=16), ball(V(0, 12.3, -0.2), 0.45, (0x6A3A24, 0x7A4A30, 0x6A3A24), sides=10)
    for sg in (-1, 1):
        P.tube([(sg * 0.8, 9.3, 0), (sg * 2.1, 10.6, 0.7), (sg * 1.7, 12.6, 0.6), (sg * 0.4, 13.7, 0.3)], [0.27, 0.24, 0.2, 0.13], SKIN, 8, 0.4)
    P.lathe((0, 12.0, 0), [(0.75, -0.1), (0.8, 0.2), (0.9, 0.7)], PALE, 9, 0.3)
P.lamp(D + V(0, 14, -6), 0xFFD0E0, 3_000_000, 34), P.lamp(V(bx0 + 30, by + 14, bz), 0xFFE0B0, 3_000_000, 44), P.lamp(V(bx1 - 40, by + 14, bz), 0xFFE0B0, 3_000_000, 44)

# ---- the cuckoo clock ------------------------------------------------------------------------------------------
q, t, r = P.spot(hut[0])
f = -t                                                                                       # it looks back at whoever is flying in
x_ = np.cross(UP, f)
hm = P.spot(sum(hut) / 2)[0]
W_, D_ = 27.0, (hut[1] - hut[0]) / 2
at = lambda a, y, b=0.0: hm + x_ * a + UP * y + f * b
way = (hut[0] - 12, hut[1] + 12)
arch = lambda lat: 6.4 + 8.6 * np.sqrt(np.clip(1 - (lat / 13.0) ** 2, 0, 1))
for sg in (-1, 1):
    a, b = at(-W_, -7, sg * D_), at(W_, -7, sg * D_)
    v = [a, b, b + UP * 39, a + UP * 39]
    P.wall(v if sg > 0 else [b, a, a + UP * 39, b + UP * 39], x_, way=way, wide=2.6, high=arch, col=0x8E5A34, cell=1.2)
    e = [at(sg * W_, -7, D_), at(sg * W_, -7, -D_), at(sg * W_, 32, -D_), at(sg * W_, 32, D_)]
    P.m.face(e if np.cross(e[1] - e[0], e[2] - e[0]) @ (x_ * sg) > 0 else e[::-1], 0x7E4E2C, 0.8)
    g_ = [at(-W_, 32, sg * D_), at(W_, 32, sg * D_), at(0, 58, sg * D_)]
    P.m.face(g_ if np.cross(g_[1] - g_[0], g_[2] - g_[0]) @ (f * sg) > 0 else g_[::-1], 0x8E5A34, 0.8)
    for y in np.arange(-5, 31, 3.0):                                                                   # logs
        P.beam(at(sg * (W_ + 0.2), y, D_), at(sg * (W_ + 0.2), y, -D_), 0.7, 0x74452A)
    ov = [at(0, 60.5, D_ + 6), at(0, 60.5, -D_ - 6), at(sg * 35, 26.5, -D_ - 6), at(sg * 35, 26.5, D_ + 6)]
    P.m.face(ov if np.cross(ov[1] - ov[0], ov[2] - ov[0])[1] > 0 else ov[::-1], 0x3E6E4A, 0.7), P.m.face([v - UP * 1.2 for v in (ov if np.cross(ov[1] - ov[0], ov[2] - ov[0])[1] < 0 else ov[::-1])], WALNUT, 0.8)
    for i in range(9):                                                                                    # shingles
        a, b = mix(ov[0], ov[3], (i + 0.5) / 9), mix(ov[1], ov[2], (i + 0.5) / 9)
        P.beam(a + UP * 0.2, b + UP * 0.2, (0.5, 0.35), (0x4E8258, 0x356040)[i % 2])
    for b0 in (D_ + 6, -D_ - 6):
        P.beam(at(0, 60.4, b0), at(sg * 35.4, 26, b0), (1.0, 1.4), CREAM, 0.7)
        for i in range(8):                                                                                   # a carved edge
            p = mix(at(0, 60, b0), at(sg * 35, 26, b0), (i + 0.6) / 8)
            P.lathe(p - UP * 1.6, [(0.05, -1.4), (1.1, -0.2), (0.9, 0.7), (0.05, 1.0)], RED if i % 2 else CREAM, 10, 0.6)
P.shell((hut[0] + 0.2, hut[1] - 0.2), [(-1, 2.6, -0.4), (-1, 2.6, 6.4)] + [(math.copysign(max(abs(math.cos(a)), 1e-4), math.cos(a)), 2.6 * abs(math.cos(a)), 6.4 + 8.6 * math.sin(a)) for a in np.linspace(math.pi, 0, 11)] + [(1, 2.6, 6.4), (1, 2.6, -0.4)], col=0xB07A48, ribs=(6, 0.5, WALNUT))
rg = [at(13.4 * math.cos(a), 6.4 + 9.2 * math.sin(a), D_ + 0.6) for a in np.linspace(0, math.pi, 21)]
P.tube([rg[0] - UP * 7.4] + rg + [rg[-1] - UP * 7.4], 1.1, WALNUT, 10, 0.6)
F = at(0, 25.5, D_ + 0.5)                                                                                         # its face
P.cog(F, f, 9.4, 36, 1.4, WALNUT, tooth=0.05), P.cog(F + f * 0.6, f, 8.0, 40, 0.8, CREAM, tooth=0.0), P.cog(F + f * 1.0, f, 4.4, 40, 0.5, 0xB87840, tooth=0.0)
for i in range(12):
    a = i * math.pi / 6
    d = x_ * math.sin(a) + UP * math.cos(a)
    P.m.box(F + d * 6.4 + f * 1.1, (0.34 if i % 3 else 0.6, 1.1, 0.14), INK, np.cross(d, f), f)
for rate, ln, w in ((-0.05, 4.6, 0.5), (-0.6, 6.8, 0.34)):
    with P.part(F + f * (1.7 + (0.5 if ln > 5 else 0)), yaw=math.atan2(f[0], f[2]), move=2, args=(rate, 0, 0, 0)):
        P.beam((0, -1.4, 0), (0, ln, 0), (w, 0.14), INK), P.cog((0, ln * 0.72, 0), (0, 0, 1), 1.0, 16, 0.28, INK, 0.5, tooth=0)
        P.cog((0, 0, 0), (0, 0, 1), 0.8, 12, 0.4, BRASS, tooth=0)
for sg in (-1, 1):                                                                                                 # two little doors, and who lives there
    e = at(sg * 6.2, 41.5, D_ + 0.9)
    P.m.box(e + f * 1.3, (0.3, 4, 2.4), RED, x_, f), P.m.box(at(sg * 4.4, 41.5, D_ + 0.2), (0.7, 4.8, 0.7), CREAM, x_, f)
P.m.box(at(0, 41.5, D_ + 0.1), (4.2, 4.2, 0.3), INK, x_, f), P.m.box(at(0, 46.8, D_ + 0.4), (5.6, 0.8, 1.0), CREAM, x_, f), P.m.box(at(0, 37, D_ + 2), (6.4, 0.6, 2.6), WALNUT, x_, f)
P.tube([at(0, 41 + math.sin(k * 0.9) * 0.9, D_ + 0.5 + k * 0.22) for k in range(28)], 0.24, STEEL, 6, 0.25)
bird = lambda x, y, z: smin(smin(d_egg(x, y - 2.6, z, (2.2, 2.3, 3.2)), d_ball(x, y - 5.2, z - 1.9, 1.75), 0.8), d_path(x, y, z, [(0, 3.2, -2.6), (0, 4.4, -5.6)], [1.1, 0.5]), 0.9)
P.sculpt(at(0, 38.6, D_ + 7.6), (-4, -0.5, -7), (4, 8, 5), bird, lambda p, n: np.where((p[:, 1] < 2.8)[:, None], rgb(0xFFE8B0), rgb(0x3A8AD0)), math.atan2(f[0], f[2]), 0.3, 0.5)
P.lathe(at(0, 43.5, D_ + 11.0), [(0.05, -0.7), (0.7, 0), (0.05, 0.7)], 0xFFA030, 8, 0.4), P.tube([at(0, 44.0, D_ + 10.8), at(0, 43.6, D_ + 13.4)], [0.62, 0.1], 0xFFA030, 8, 0.4)
for sg in (-1, 1):
    ball(at(sg * 1.35, 44.5, D_ + 10.3), 0.42, (INK, INK, INK), sides=8)
with P.part(at(0, -5, D_ + 3.4), yaw=math.atan2(f[0], f[2]), move=7, args=(0.42, 1.7, 0, 0)):                     # the pendulum, swinging below
    P.tube([(0, 0, 0), (0, -31, 0)], 0.6, BRASS, 8, 0.3)
    P.cog((0, -34, 0), (0, 0, 1), 7.6, 40, 1.6, PALE, tooth=0.0, side=BRASS), P.cog((0, -34, 0.9), (0, 0, 1), 5.4, 12, 0.5, BRASS, tooth=0.14), P.cog((0, -34, 1.2), (0, 0, 1), 2.6, 24, 0.5, RED, tooth=0.0)
P.m.box(at(0, -6, D_ + 1.5), (30, 1.4, 3.4), WALNUT, x_, f), P.m.box(at(0, -7.5, 0), (30, 1.2, D_ + 5), WALNUT, x_, f)
for sg, ln in ((-1, 26), (1, 15)):                                                                                       # pine cones on chains
    e = at(sg * 16, -7, D_ + 2.6)
    P.tube([e, e - UP * ln], 0.24, BRASS, 5, 0.3)
    P.lathe(e - UP * ln, [(0.3, 0)] + [v for k in range(6) for v in (((1.4 + 1.9 * math.sin((k + 1) / 7 * math.pi)), -1.8 * k - 1.0), ((0.9 + 1.7 * math.sin((k + 1.4) / 7 * math.pi)), -1.8 * k - 1.9))] + [(0.02, -12.6)], [0x8A5630, 0x6A3E22], 14, 0.7)
for a, b in ((-24, -D_ + 1), (24, -D_ + 1), (-24, D_ - 1), (24, D_ - 1)):
    column(at(a, -8.5, b), 2.6, -16, 0xA8784A)
P.lamp(at(0, 9), 0xFFC880, 2_600_000, 30)
c.taken.append((hm[[0, 2]], x_[[0, 2]], f[[0, 2]], 36, D_ + 8))

# ---- the mainspring ---------------------------------------------------------------------------------------------------
turns = (coil[1] - coil[0]) / 9.0
pts = []
for k in range(int(turns * 20) + 1):
    s_ = coil[0] + k / 20 * 9.0
    if s_ > coil[1]:
        break
    q, t, r = P.spot(s_)
    a = k / 20 * 2 * math.pi
    pts.append(q + r * 15.4 * math.sin(a) + UP * (4.6 - 13.2 * math.cos(a)))
P.tube(pts, 1.05, COPPER, 10, 0.25)
for s_ in np.arange(coil[0] + 4, coil[1], 27):
    q, t, r = P.spot(s_)
    column(q - UP * 9.6, 2.4, -16)
K_ = V(-258, 0, 62) * 0 + V(-206, 0, 4)                                                                                     # the key that winds it all, inside the last bend
P.lathe(K_, [(15, 8), (15, 24), (13.6, 26), (4, 27), (4, 34)], [BRASS, PALE, BRASS, DARKB], 40, 0.3), column(K_ + UP * 8, 9, -18, DARKB)
with P.part(K_ + UP * 34, args=(0.55, 0, 0, 0)):
    P.lathe((0, 0, 0), [(3, 0), (3, 8), (0.02, 8.6)], STEEL, 18, 0.25)
    for sg in (-1, 1):
        P.tube([V(sg * (8.6 + 6.6 * math.cos(a)), 11 + 7.2 * math.sin(a), 0) for a in np.linspace(0, 2 * math.pi, 25)], 1.7, STEEL, 12, 0.25, caps=False)
c.taken.append((K_[[0, 2]], np.array([1.0, 0]), np.array([0, 1.0]), 15, 15))

# ---- between the two halves of the bridge -------------------------------------------------------------------------------
q, t, r = P.spot(gap + 7)
with P.part(q - UP * 14.5, yaw=math.atan2(r[0], r[2]), move=2, args=(0.4, 0, 0, 0)):
    P.cog((0, 0, 0), (0, 0, 1), 11, 28, 14, BRASS, 7, 6, 0.09, DARKB)
for s_ in (S['bridge'][0] + 20, gap - 6, gap + 20, gap + 44, S['home'][0] + 20, S['home'][0] + 56, S['home'][0] + 96, L.len - 40, S['cuckoo'][0] + 74, S['cuckoo'][0] + 104):
    q, t, r = P.spot(s_)
    column(q - UP * 2, 3.0, -14)
    for sd in (-1, 1):
        P.tube([q - UP * 8, q + r * sd * 8 - UP * 3.4, q + r * sd * 10 - UP * 2], 0.7, BRASS, 8, 0.35)
for sp in ((S['bridge'][0] + 10, S['orrery'][0]), (S['cuckoo'][0] + 60, S['spring'][0]), (S['home'][0], L.len - 40)):       # lamps, and little gears that turn on the rail
    for j, s_ in enumerate(np.arange(sp[0], sp[1], 13)):
        if gap - 6 < s_ < gap + 20:
            continue
        for sd in (-1, 1):
            o, t, r = P.edge(s_, sd, 0.9)
            if (j + (sd > 0)) % 2:
                P.tube([o - UP * 2, o + UP * 5.6, o + UP * 6.6 - r * sd * 1.6], [0.26, 0.18, 0.14], IRON, 8, 0.4)
                P.lathe(o + UP * 6.2 - r * sd * 1.8, [(0.2, -1.0), (0.62, -0.5), (0.62, 0.3), (0.2, 0.6)], 0xFFDC9A, 10, 0.9, GLOW)
            elif j % 2 == 0:
                with P.part(o + UP * 1.6 + r * sd * 0.5, yaw=math.atan2(r[0], r[2]), move=2, args=(1.1 * sd, 0, 0, 0)):
                    P.cog((0, 0, 0), (0, 0, 1), 1.9, 12, 0.4, (BRASS, COPPER, PALE)[j % 3], 1.1, 4, 0.18)

# ---- everything else that goes round -----------------------------------------------------------------------------------------
for x, y, z, rad, tilt, rate, col in ((-90, -34, -90, 74, 0.0, 0.05, 0x3E8A8A), (110, -28, -70, 58, 0.0, -0.064, 0xB0844A), (90, -46, 150, 92, 0.0, 0.04, 0xB05A48), (-170, -40, 150, 70, 0.0, -0.053, 0xB88A4A), (330, -52, 60, 80, 0, 0.05, 0x5A6AA8), (-340, -44, -40, 76, 0, 0.05, 0xB0844A), (40, -50, -330, 100, 0, -0.04, DARKB)):   # half sunk in the cloud, on edge
    a = (x * 0.013 + z * 0.021) % 3.14
    with P.part(V(x, y + 20, z), yaw=a, move=2, args=(rate, 0, 0, 0)):
        P.cog((0, 0, 0), (0, 0, 1), rad, int(rad * 0.8), 5, col, rad * 0.74, 8, 0.07, tint(col, 0, 0.25))
TOW = ((-60, 130), (60, 120), (180, 90), (330, -190), (120, -300), (-110, -290), (-330, -210), (-340, 90), (-250, 150), (-20, -96), (-130, -96), (350, 20), (240, 170), (-120, 60))
for k, (x, z) in enumerate(TOW):                                                                                                        # spires of the town
    if np.hypot(L.pos[:, 0] - x, L.pos[:, 2] - z).min() < 30:
        continue
    h, r = R.uniform(46, 96), R.uniform(8, 13)
    col = (0xF2E8D4, 0xE08A6A, 0x8AC0CC, 0xE8A0A8, 0xA8B4E0)[k % 5]
    roofc = (TEAL, RED, 0x3A5AA0, COPPER)[k % 4]
    p = V(x, -16, z)
    P.lathe(p, [(r * 1.2, 0), (r * 1.15, h * 0.3), (r, h * 0.33), (r * 0.94, h * 0.72), (r * 1.2, h * 0.76), (r * 1.2, h * 0.8), (r * 0.86, h * 0.82), (r * 0.84, h), (r * 1.15, h * 1.02), (r * 0.5, h * 1.02 + r * 1.4), (r * 0.12, h * 1.02 + r * 2.8), (0.02, h * 1.02 + r * 4.2)], [tint(col, 0, 0.2), BRASS, col, BRASS, PALE, BRASS, col, BRASS, roofc, roofc, BRASS], 20, 0.55)
    for a in np.arange(0, 6.28, math.pi / 4):
        d = V(math.cos(a), 0, math.sin(a))
        for yy in (0.44, 0.56, 0.66):
            if R.random() < 0.7:
                P.m.box(p + d * r * 0.98 + UP * h * yy, (0.9, 1.9, 0.2), 0xFFDC98, np.cross(UP, d), d, 0.6, GLOW)
        if a % (math.pi / 2) < 0.1:
            P.cog(p + d * r * 0.92 + UP * h * 0.91, d, r * 0.42, 20, 0.6, CREAM, tooth=0.0), P.beam(p + d * (r * 0.92 + 0.5) + UP * h * 0.91, p + d * (r * 0.92 + 0.5) + UP * (h * 0.91 + r * 0.3), 0.25, INK), P.beam(p + d * (r * 0.92 + 0.5) + UP * h * 0.91, p + d * (r * 0.92 + 0.5) + UP * h * 0.91 + np.cross(UP, d) * r * 0.24, 0.25, INK)
    with P.part(p + UP * h * 0.5 + V(0, 0, 0), args=(0.3 * (1 if k % 2 else -1), 0, 0, 0)):
        P.cog((0, 0, 0), UP, r * 1.9, 30, 1.6, BRASS, r * 1.35, 0, 0.1, DARKB)
        for j in range(4):
            a = j * math.pi / 2
            P.beam((math.cos(a) * r * 0.8, 0, math.sin(a) * r * 0.8), (math.cos(a) * r * 1.4, 0, math.sin(a) * r * 1.4), 0.6, BRASS)

# ---- what there is to do ----------------------------------------------------------------------------------------------------------
P.boxes(L.len + 40, -5.6, -1.9, 1.9, 5.6)
P.boxes(gap + 40, -4.8, 0, 4.8)
P.boxes(S['orrery'][0] + 124, -4.8, 0, 4.8)
P.boxes(box[0] + 70, -5, 0, 5)
P.boxes(S['cuckoo'][0] + 72, -4.8, 0, 4.8)
P.boxes(S['spring'][0] + 60, -4.6, 0, 4.6)
P.boxes(S['home'][0] + 90, -4.8, 0, 4.8)
P.pads((gap - 40, 0), (gap + 66, 4.6), (S['orrery'][0] + 60, -4.6), (S['orrery'][0] + 184, 4.6), (box[0] + 30, -4.8), (launch - 44, 0), (S['cuckoo'][0] + 100, -4.6), (S['spring'][0] + 30, 0), (S['spring'][0] + 100, 0), (S['home'][0] + 60, 4.4))
P.zone('belt', (box[0] + 84, box[0] + 122), (0.0, 1.0), 9.0), P.zone('belt', (box[0] + 84, box[0] + 122), (-1.0, 0.0), -6.0)
P.machine('stomp', S['cuckoo'][0] + 88, -5, 4.4, 0.0, 3.0), P.machine('stomp', S['orrery'][0] + 30, 5, 4.4, 0.5, 3.0)
P.kick(S['home'][0] + 124, -4.6, 2.4), P.kick(S['orrery'][0] + 96, 4.6)
c.mark('mover', gap + 52, 0.6, 0.7), c.mark('mover', S['home'][0] + 112, 0.5, 0.8)
P.save()
