"""Abyss Trench: out of a lit station on the edge of the shelf, down among the rays into the dark, along a ledge that a sea
serpent has sewn itself to, through a broken submarine, round a giant clam under the eye of an anglerfish, and up the cliff
in a glass tube.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from place import *

np.seterr(over='ignore')
P = Place('abyss', [
    #  x     z     y    half  left   right
    (-66,     0, 60.0, 9.4,  10.8, 10.8, 'station'),
    (10,      0, 60.0, 9.4,  10.8, 10.8),
    (70,      0, 60.0, 9.4,  10.8, 10.8, 'edge'),
    (126,    -2, 60.0, 9.2,  10.6, 10.6),
    (180,   -10, 50.0, 9.2,  10.6, 10.6),
    (246,   -26, 35.0, 9.8,  11.2, 11.2, 'ledge'),
    (296,   -62, 32.0, 9.2,  10.6, 10.6),
    (308,  -118, 27.0, 9.2,  10.6, 10.6),
    (284,  -172, 21.0, 9.2,  10.6, 10.6),
    (232,  -196, 14.0, 9.2,  10.6, 10.6),
    (170,  -200,  8.4, 9.2,  10.6, 10.6, 'sub'),
    (110,  -200,  7.0, 9.2,  10.6, 10.6),
    (50,   -202,  7.0, 9.4,  10.8, 10.8),
    (4,    -214,  7.0, 13.4, 14.8, 14.8, 'garden'),
    (-40,  -238,  7.0, 13.4, 14.8, 14.8),
    (-92,  -250,  7.0, 9.4,  10.8, 10.8),
    (-150, -240, 10.0, 9.2,  10.4, 10.4, 'tube'),
    (-204, -210, 17.0, 9.2,  10.4, 10.4),
    (-226, -156, 26.0, 9.2,  10.4, 10.4),
    (-210, -104, 35.0, 9.2,  10.4, 10.4),
    (-232,  -56, 45.0, 9.2,  10.4, 10.4),
    (-222,  -12, 54.0, 9.2,  10.4, 10.4),
    (-184,    4, 59.0, 9.4,  10.8, 10.8, 'home'),
    (-130,    0, 60.0, 9.4,  10.8, 10.8),
], ['sunken'], seed=13)
L, S, c, R, on = P.L, P.S, P.c, P.R, P.on
V = lambda x, y, z: np.array([x, y, z], float)
ex, ez = V(1, 0, 0), V(0, 0, 1)
YEL, WHT, NAVY, STEEL, DARK, CYAN, MAG, LIME, RUST, ORNG = 0xF6BE2E, 0xF0F4F8, 0x22406A, 0x8A9AB0, 0x2A3446, 0x58F0FF, 0xFF6AD8, 0xA0FF8A, 0x9A4A34, 0xFF8A3A
P.flat(on('station', -40, 0))
launch, land1 = S['ledge'][0] - 112, S['ledge'][0] - 4
P.flight(launch, land1, ((0.24, 4, 0.8), (0.5, -4, 1.4), (0.76, 3, 0.8)))
P.deck((launch - 26, launch))
sub1, sub2 = (S['sub'][0] + 2, S['sub'][0] + 44), (S['sub'][0] + 60, S['sub'][0] + 104)
P.indoor(sub1, 0.5, 8), P.indoor(sub2, 0.5, 8)
tube = on('tube', 6, -4)
P.deck(tube)

AXIS = [(250, 10), (330, -110), (250, -200), (60, -215), (-60, -235), (-150, -225), (-172, -150), (-168, -60)]


def trench(x, z):
    best = np.full(np.shape(np.asarray(x) + 0.0), 1e9)
    for (ax, az), (bx, bz) in zip(AXIS, AXIS[1:]):
        t = np.clip(((x - ax) * (bx - ax) + (z - az) * (bz - az)) / ((bx - ax) ** 2 + (bz - az) ** 2), 0, 1)
        best = np.minimum(best, np.hypot(x - ax - (bx - ax) * t, z - az - (bz - az) * t))
    return best + 16 * (fbm(x, 0, z, 0.03, 4, 3) - 0.5)


def height0(x, z):
    n = fbm(x, 0, z, 0.014, 4, 5) - 0.45
    d = trench(x, z)
    up = smooth(40, 72, d) * 0.6 + smooth(62, 88, d) * 0.4                              # the wall stands in two steps
    y = 5.5 + 5 * n + (53 + 8 * n) * up
    y = y + 26 * smooth(-60, 40, z) * smooth(150, 230, np.asarray(x) + 0.0) * 0
    return mix(y, 59.6, smooth(20, 8, np.abs(z)) * smooth(-170, -120, x) * smooth(120, 100, x)) if np.ndim(x) or True else y


ground = P.settle(height0, 34, 4, low=0.4, skip=[(launch - 24, land1 - 3), tube])
X0 = P.spot(launch)[0][0]


def height(x, z):
    """The shelf breaks off sheer where the road does."""
    y = ground(x, z)
    lid = mix(44.0, 24.0, smooth(X0 + 4, X0 + 60, x))
    return mix(y, np.minimum(y, lid), smooth(X0 + 1, X0 + 5, x) * smooth(X0 + 112, X0 + 84, x) * smooth(48, 26, np.abs(z + 8)))


P.land((-330, -10, -345), (385, 82, 110), height)
P.roads(slope=lambda s: 1.5 if land1 < s < S['sub'][0] - 20 else 0.8, side=1.8, open_=0.6, cliffs=0.7)


def weigh(p, n, shade):
    x, y, z = p.T
    soil, grow, rock, _ = P.wild(p, n, shade, (-50, -49), (0.8, 0.62))
    m = grow * smooth(0.46, 0.58, fbm(x, 0, z, 0.03, 4, 21))
    return soil + grow - m, m, rock, 0 * m


P.skin(weigh, 0.05)


def far(x, z):
    away = np.maximum(np.maximum(-330 - x, x - 385), np.maximum(-345 - z, z - 110))
    return height0(x, z) + smooth(10, 340, away) * 60 * fbm(x, 0, z, 0.0055, 4, 40) ** 1.5


P.hills(far, (-800, -820, 860, 580), 15, weigh)

# ---- the road ----------------------------------------------------------------------------------------------
P.lay((1, (S['garden'][0] - 14, S['tube'][0] - 10), 14), (2, (land1, S['sub'][0] - 8), 6), soft=3)
P.walls()
cage = ([(0.45, 0.6, 0.12, YEL, 0, 0.4), (1.05, 1.2, 0.12, YEL, 0, 0.4)], (3, 1.4, 0.12, DARK, CYAN))
rope = ([(0.95, 1.12, 0.14, 0x4A5A74), (0.4, 0.54, 0.12, 0x4A5A74)], (4, 1.6, 0.2, 0x5A6A84, CYAN))
P.fence((S['home'][0] - 6, L.len), 0, *cage), P.fence((0, launch - 1), 0, *cage)
P.fence((land1, S['sub'][0]), 0, *rope), P.fence((S['garden'][0] - 12, S['tube'][0] + 4), 0, *rope)
P.curb((YEL, DARK), span=(S['home'][0] - 10, L.len)), P.curb((CYAN, 0x2A4A6A), skip=((S['home'][0] - 12, L.len), (0, land1 + 6), (sub1[0] - 2, sub2[1] + 2), tube))
P.slab((launch - 26, launch), 1.4, STEEL, DARK, 0.8, 0.4), P.slab(tube, 1.2, STEEL, DARK, 0.6, 0.4)
for sp in ((land1 + 4, S['sub'][0] - 4), (S['garden'][0] - 4, S['tube'][0])):                         # beads of light to follow
    for s_ in np.arange(*sp, 7):
        for sd in (-1, 1):
            P.disc(s_, sd * (L.hw[P.i(s_)] - 0.8), 0.3, CYAN, 0.9, 10)
P.sides((4, launch - 24), 0.8, 0.3, YEL, 0.8), P.sides((S['home'][0], L.len - 4), 0.8, 0.3, YEL, 0.8)
P.keep(3, 0.5)
P.sky((launch - 26, launch), 12, 4), P.sky((launch, land1), 17, 6), P.sky((sub1[0] - 4, sub2[1] + 4), 19, 5), P.sky(tube, 17, 5)


def ball(p, r, cols, sides=20, code=0, rough=0.35, squash=1.0):
    a = np.linspace(-math.pi / 2, math.pi / 2, len(cols) + 1)
    P.lathe(p, [(max(r * math.cos(v), 0.01), r * squash * math.sin(v)) for v in a], list(cols), sides, rough, code)


# ---- the station ---------------------------------------------------------------------------------------------


def habitat(x, z, r, h, band=YEL, legs=True, top=None):
    """A round house on legs, all portholes."""
    y = P.y(x, z)
    o = V(x, y + (4.5 if legs else 0), z)
    if not c.fits(o, ex, (r + 1, r + 1)):
        return None
    if legs:
        for k in range(6):
            a = k * math.pi / 3 + 0.3
            d = V(math.cos(a), 0, math.sin(a))
            P.tube([o + d * r * 0.7 + UP * 0.5, o + d * r * 1.12 - UP * 6], 0.42, DARK, 7, 0.5)
    P.lathe(o, [(r * 0.55, 0), (r * 0.98, 0.8), (r, 1.4), (r, h * 0.42), (r * 1.05, h * 0.45), (r * 1.05, h * 0.55), (r, h * 0.58), (r, h)] + [(r * math.cos(a), h + r * 0.62 * math.sin(a)) for a in np.linspace(0.2, 1.35, 7)] + [(0.02, h + r * 0.63)],
            [DARK, STEEL, WHT, band, band, band, WHT] + [tint(WHT, 0xA8C0D8, 0.15 * (k % 2)) for k in range(8)], 28, 0.4)
    for k in range(max(7, int(r * 1.5))):
        a = k * 2 * math.pi / max(7, int(r * 1.5))
        d = V(math.cos(a), 0, math.sin(a))
        for yy in ((h * 0.76,) if h < 9 else (h * 0.28, h * 0.8)):
            w = o + d * r + UP * yy
            P.cog(w, d, 1.05, 14, 0.5, STEEL, tooth=0.0), P.cog(w + d * 0.18, d, 0.78, 14, 0.4, 0xFFE0A0, tooth=0.0)
            pts = [w + d * 0.45 + (np.cross(UP, d) * math.cos(q) + UP * math.sin(q)) * 0.74 for q in np.linspace(0, 2 * math.pi, 12, endpoint=False)]
            P.m.face(pts if np.cross(pts[1] - pts[0], pts[2] - pts[0]) @ d > 0 else pts[::-1], 0xFFE4A8, 1.0, GLOW)
    P.tube([o + UP * (h + r * 0.6), o + UP * (h + r * 0.6 + 4)], 0.18, STEEL, 6), P.lathe(o + UP * (h + r * 0.6 + 4), [(0.05, -0.5), (0.5, 0), (0.05, 0.5)], 0xFF5A4A, 10, 1.0, GLOW)
    P.lamp(o + UP * (h + 3) , 0xFFE0B0, 1.6e6, 34)
    c.taken.append((np.array([x, z]), np.array([1.0, 0]), np.array([0, 1.0]), r + 1, r + 1))
    return o


HAB = [(-40, 34, 11, 9), (-8, 40, 9, 12), (30, 32, 9, 8), (-78, 38, 9, 8), (-30, -36, 9, 8), (14, -42, 12, 9), (-86, -36, 10, 11), (62, 40, 10, 11), (-120, 34, 10, 8), (-128, -36, 8, 10)]
tops = [habitat(*h, band=(YEL, ORNG, 0x3AA0D8)[k % 3]) for k, h in enumerate(HAB)]
for a, b in zip(tops, tops[1:4]):                                                                       # and passages between them
    pass
for i, j in ((0, 1), (1, 2), (0, 3), (2, 7), (3, 8), (4, 5), (4, 6), (6, 9)):
    if tops[i] is not None and tops[j] is not None:
        a, b = tops[i] + UP * 3, tops[j] + UP * 3
        P.tube([a, b], 1.9, 0xD0DAE6, 14, 0.4)
        n = int(np.linalg.norm(b - a) / 3.4)
        for k in range(1, n):
            P.tube([mix(a, b, (k - 0.1) / n), mix(a, b, (k + 0.1) / n)], 2.15, YEL, 14, 0.4)
G0 = 40.0                                                                                                         # a garden under a glass dome, that the road runs beneath
q, t, r = P.spot(106 - 66 * 0 + 0)
q, t, r = P.spot(S['station'][0] + 78)
RD = 27.0
for k in range(12):
    a = k * math.pi / 12
    d = V(math.cos(a), 0, math.sin(a))
    P.tube([q + d * RD * math.cos(b) + UP * RD * 0.82 * math.sin(b) for b in np.linspace(0, math.pi, 17)], 0.42, WHT, 7, 0.35)
for b in (0.0, 0.32, 0.68, 1.05):
    rr, y = RD * math.cos(b), RD * 0.82 * math.sin(b)
    for a0, a1 in ((0.52, math.pi - 0.52), (math.pi + 0.52, 2 * math.pi - 0.52)) if b < 0.5 else ((0, 2 * math.pi),):
        P.tube([q + V(math.cos(a) * rr, y, math.sin(a) * rr) for a in np.linspace(a0, a1, 25)], 0.42 if b else 0.9, WHT, 7, 0.35)
P.lamp(q + UP * 17, 0xFFF0C8, 7e6, 44)
P.lathe(q + UP * RD * 0.82, [(0.1, -2.2), (1.8, -1.0), (1.8, 0), (0.1, 0.8)], 0xFFF4D0, 14, 1.0, GLOW)
for k in range(26):                                                                                                # with plants from up above
    a = R.uniform(0, 6.28)
    x, z = q[0] + math.cos(a) * R.uniform(8, 23), q[2] + math.sin(a) * 1.0 * R.uniform(14, 23)
    if abs(z) < 14:
        continue
    y = P.y(x, z)
    if k % 3:
        P.clump(V(x, y + 1.2, z), R.uniform(1.6, 2.8), R.uniform(1.6, 2.6), R.choice((0x4EA84E, 0x6EC24A, 0x3E9A5E)), 0xB8E86A, (10, 5), k)
    else:
        P.tube([V(x, y, z), V(x + 0.4, y + 4, z), V(x + 1.0, y + 7.5, z)], [0.5, 0.36, 0.28], 0x9A6E46, 7)
        for j in range(8):
            e = j * 0.785
            d = V(math.cos(e), 0, math.sin(e))
            o = V(x + 1.0, y + 7.5, z)
            w = np.cross(UP, d) * 0.7
            m, tip = o + d * 2.4 + UP * 0.9, o + d * 4.6 - UP * 0.9
            for f in ([o, m - w, tip, m + w],):
                P.m.face(f, 0x5EBE4E, 0.7), P.m.face(f[::-1], 0x3E9A3E, 0.7)
c.taken.append((q[[0, 2]], np.array([1.0, 0]), np.array([0, 1.0]), 27, 27))
for s_ in (S['station'][0] + 8, S['station'][0] + 36):                                                              # people watching from tanks of air
    for sd in (-1, 1):
        o, t, r = P.edge(s_, sd, 3.4)
        if c.fits(o + r * sd * 1, t, (7, 2)):
            P.crowd(o, t, -r * sd, 7, 2, (STEEL, DARK), (YEL, ORNG, 0x3AA0D8, WHT, 0xE84A5A))
for s_ in np.arange(S['home'][0] + 6, L.len + 1, 24):
    for sd in (-1, 1):
        o, t, r = P.edge(s_, sd, 1.4)
        P.tube([o - UP, o + UP * 6.6, o + UP * 7.8 - r * sd * 1.8], [0.3, 0.24, 0.2], YEL, 8, 0.4), P.lathe(o + UP * 7.4 - r * sd * 2.2, [(0.1, -0.5), (0.7, -0.3), (0.5, 0.4), (0.1, 0.6)], 0xFFF0C0, 10, 1.0, GLOW)
        P.disc(s_, sd * 5.5, 4.2, 0xFFF0C0, 0.1, 24)
q, t, r = P.spot(launch - 3)                                                                                                    # the gantry at the edge of everything
for sd in (-1, 1):
    a = q + r * sd * 12.4
    P.beam(a - UP * 24, a + UP * 14, (0.9, 0.9), YEL, 0.4), P.beam(a - UP * 24 - t * 20, a - UP * 1, (0.6, 0.6), DARK)
    for k in range(6):
        P.beam(a + UP * (k * 2.4) - t * 0.95, a + UP * (k * 2.4 + 1.2) - t * 0.95, (0.95, 0.1), DARK, up=t)
P.beam(q - r * 13 + UP * 14, q + r * 13 + UP * 14, (0.9, 0.9), YEL, 0.4)
for k in range(5):
    P.lathe(q + r * (k - 2) * 4.6 + UP * 12.6 - t * 0.6, [(0.05, -0.9), (0.8, -0.2), (0.6, 0.6), (0.05, 0.8)], (CYAN, 0xFFF0C0)[k % 2], 12, 1.0, GLOW)
P.lamp(q + UP * 11 + t * 6, 0xBFF6FF, 6e6, 60)

# ---- things that swim ------------------------------------------------------------------------------------------------


def swim(mid, rad, rate, build, bank=0.0):
    """Something built facing -z at the origin, going round and round."""
    was = P.m
    with P.part(V(*mid), args=(rate, 0, 0, 0)):
        m0 = P.m
        P.m = type(m0)()
        build()
        p, n, col, u, tr = P.m.all()
        p, n = p * [-1 if rate < 0 else 1, 1, -1 if rate < 0 else 1], n * [-1 if rate < 0 else 1, 1, -1 if rate < 0 else 1]
        P.m = m0
        P.m.add(p + V(rad, 0, 0), n, col, u, tr.reshape(-1, 3))
    return was


def manta():
    f = lambda x, y, z: smin(d_egg(x, y - 0.012 * x * x + 0.05 * np.abs(x), z, (9.5, 1.0, 3.6)) , smin(d_egg(x, y, z, (2.4, 1.3, 4.6)), d_path(np.abs(x), y, z, [(1.4, 0, -3.8), (1.7, -0.3, -5.8)], [0.5, 0.25]), 0.5), 1.2)
    P.sculpt((0, 0, 0), (-11, -2, -7), (11, 4, 6), f, lambda p, n: np.where(n[:, 1:2] > 0, rgb(0x2A4A8A), rgb(0xD8E8F8)), 0, 0.34, 0.5)
    P.tube([(0, 0.1, 4), (0.3, 0.2, 9), (-0.2, 0.1, 13)], [0.32, 0.18, 0.05], 0x2A4A8A, 6)
    for x in (-5, -2.5, 2.5, 5):
        ball(V(x, 0.9 + 0.012 * x * x, 0), 0.3, (CYAN, CYAN, CYAN), 8, GLOW, 1.0)


mid = P.spot((launch + land1) / 2)[0]
for k, (rad, up, rate) in enumerate(((38, 2, 0.16), (52, 16, -0.12), (30, 24, 0.2))):
    swim((mid[0], mid[1] + up, mid[2] - 6), rad, rate, manta)


def angler():
    def f(x, y, z):
        d = smin(d_egg(x, y, z, (8.2, 9.2, 12.5)), d_egg(x, y - 1, z - 13, (3.6, 4.4, 9)), 4)
        mouth = d_egg(x, y + 1.6 + 0.10 * z, z + 11, (7.0, 3.6, 8.0))
        d = np.maximum(d, -mouth)
        jaw = np.maximum(d_egg(x, y + 5.2, z + 4.5, (7.6, 3.4, 10.4)), -d_egg(x, y + 2.2, z + 7, (6.4, 3.4, 10)))
        d = smin(d, jaw, 1.0)
        tail = d_egg(x, y - 1.5, z - 24, (0.7, 6.5, 4.2))
        fin = smin(d_egg(np.abs(x) - 9.5, y + 1, z - 4, (4.6, 0.6, 3.0)), d_egg(x, y - 9.5, z - 5, (0.6, 3.8, 5.4)), 0.6)
        d = smin(smin(d, tail, 1.6), fin, 1.4)
        return smin(d, d_path(x, y, z, [(0, 8, -6), (0, 14.5, -11), (0, 15.5, -17), (0, 12.6, -20.5)], [0.9, 0.55, 0.4, 0.3]), 0.8) + 0.5 * (fbm(x, y, z, 0.4, 3, 9) - 0.5)

    def col(p, n):
        x, y, z = p.T
        out = rgb(0x5A3E6A) * (1 - np.clip(-y / 14 + 0.3, 0, 1))[:, None] + rgb(0xC08AA0) * np.clip(-y / 14 + 0.3, 0, 1)[:, None]
        out[(np.hypot(x / 6.6, (y + 2) / 4.4) < 1) & (z < 2) & (z > -11)] = rgb(0xE84A6A)
        s = (np.sin(x * 1.5) * np.sin(z * 1.1) > 0.82) & (y > 1)
        out[s] = rgb(0x8A6AA8)
        return out
    P.sculpt((0, 0, 0), (-15, -10, -22), (15, 17, 30), f, col, 0, 0.6, 0.6)
    for sg in (-1, 1):
        ball(V(sg * 5.6, 4.2, -6.6), 1.7, (0xF8F4C0,) * 6, 14, GLOW, 0.4), ball(V(sg * 6.3, 4.3, -7.9), 0.75, (0x101018,) * 5, 10)
    for k in range(9):
        a = -1.1 + k * 0.275
        x, z = math.sin(a) * 6.6, -math.cos(a) * 9.4 - 1.6
        ln = 3.2 + 1.2 * (k % 2)
        P.lathe((x, -5.0, z - 0.6), [(0.5, 0), (0.3, ln * 0.6), (0.02, ln)], 0xFFF8E0, 7, 0.3)
        if k % 2 == 0:
            P.lathe((x * 0.9, 3.4, z + 1.6), [(0.02, -ln * 0.9), (0.28, -ln * 0.4), (0.5, 0)], 0xFFF8E0, 7, 0.3)
    ball(V(0, 11.6, -20.8), 1.7, (0xD8FFF0,) * 8, 18, GLOW, 1.0)


swim((-6, 46, -222), 40, 0.17, angler)

# ---- lights in the dark ---------------------------------------------------------------------------------------------------


def jelly(p, r, col, bob=True):
    with P.part(p, yaw=R.uniform(0, 6), move=1, args=(R.uniform(0.4, 0.8), 0, 0, 0)):
        prof = [(r * 0.55, -0.12 * r), (r * 0.95, -0.2 * r), (r, 0.05 * r), (r * 0.9, 0.42 * r), (r * 0.62, 0.72 * r), (r * 0.3, 0.86 * r), (0.02, 0.9 * r)]
        P.lathe((0, 0, 0), prof, [tint(col, 0xFFFFFF, 0.1), tint(col, 0x10204A, 0.1), tint(col, 0x10204A, 0.5), tint(col, 0x10204A, 0.4), tint(col, 0xFFFFFF, 0.25), tint(col, 0xFFFFFF, 0.5)], 22, 0.2, GLOW)
        P.lathe((0, 0, 0), [(r * 0.02, 0.1 * r), (r * 0.55, -0.12 * r)], tint(col, 0xFFFFFF, 0.3), 18, 0.4, GLOW)
        for k in range(8):
            a = k * math.pi / 4
            d = V(math.cos(a), 0, math.sin(a))
            ln = r * R.uniform(1.6, 2.8)
            P.tube([d * r * 0.8 - UP * r * 0.1, d * r * (0.9 + 0.2 * math.sin(k)) - UP * ln * 0.5, d * r * 0.6 - UP * ln], [r * 0.05, r * 0.04, r * 0.01], col, 5, 0.5, GLOW, caps=False)
        for k in range(3):
            a = k * 2.1
            d = V(math.cos(a), 0, math.sin(a)) * r * 0.2
            P.tube([d, d * 1.6 - UP * r * 0.7, d * 0.5 - UP * r * 1.5], [r * 0.14, r * 0.12, r * 0.03], tint(col, 0xFFFFFF, 0.5), 6, 0.3, GLOW, caps=False)


lit = 0
for k in range(44):
    s_ = R.choice((R.uniform(land1, S['sub'][0]), R.uniform(sub2[1], S['tube'][1]), R.uniform(launch, land1)))
    q, t, r = P.edge(s_, R.choice((-1, 1)), R.uniform(5, 32), R.uniform(6, 26))
    q[1] = max(q[1], P.y(q[0], q[2]) + 9)
    col = (MAG, CYAN, 0xA88AFF, LIME, 0xFFA86A)[k % 5]
    jelly(q, R.uniform(1.6, 4.6), col)
    if k % 3 == 0:
        P.lamp(q, col, 2.6e6, 40)


def crystal(p, n, size, col, lamp=False):
    for k in range(n):
        a = k * 2.4 + p[0]
        lean = 0.12 + 0.5 * (k / n)
        d = norm(V(math.cos(a) * lean, 1, math.sin(a) * lean))
        h = size * R.uniform(0.6, 1.1) * (1.4 - 0.7 * k / n)
        w = h * 0.13
        b = p + V(math.cos(a), 0, math.sin(a)) * size * 0.22 * (k / n + 0.2) - d * 0.8
        u = norm(np.cross(d, ex))
        v = np.cross(d, u)
        ring = [(u * math.cos(q) + v * math.sin(q)) * w for q in np.linspace(0, 2 * math.pi, 6, endpoint=False)]
        for i in range(6):
            e, g = ring[i], ring[(i + 1) % 6]
            for f in ([b + e, b + g, b + g + d * h, b + e + d * h], [b + e + d * h, b + g + d * h, b + d * h * 1.22]):
                nn = np.cross(f[1] - f[0], f[2] - f[0])
                lo, hi = rgb(tint(col, 0x101A5A, 0.62)), rgb(tint(col, 0xFFFFFF, 0.1 * (i % 3)))
                cc = [lo, lo, hi, hi] if len(f) == 4 else [hi] * 3
                P.m.face(f if nn @ (e + g) > 0 else f[::-1], cc if nn @ (e + g) > 0 else cc[::-1], 0.14 + 0.1 * (i % 2), GLOW)
    if lamp:
        P.lamp(p + UP * size, col, 2.4e6, 34)


for k, s_ in enumerate(np.arange(land1 + 6, S['tube'][0] + 40, 13)):
    if sub1[0] - 8 < s_ < sub2[1] + 8:
        continue
    sd = (-1, 1)[k % 2]
    q, t, r = P.edge(s_, sd, R.uniform(3, 10))
    if c.fits(q, t, (1.6, 1.6)):
        q[1] = P.y(q[0], q[2])
        crystal(q, R.randint(4, 8), R.uniform(3.5, 9), (CYAN, MAG, 0x8A7AFF, 0x5AFFC0)[k % 4], k % 3 == 0)
for _ in range(80):                                                                                                         # and on the walls of the trench
    x, z = R.uniform(-300, 370), R.uniform(-330, -30)
    y = P.y(x, z)
    if y < 50 and np.hypot(L.pos[:, 0] - x, L.pos[:, 2] - z).min() > 18:
        crystal(V(x, y, z), 5, R.uniform(4, 13), (CYAN, MAG, 0x8A7AFF, 0x5AFFC0)[_ % 4])

# ---- the serpent --------------------------------------------------------------------------------------------------------------
sa, sb = land1 + 26, S['sub'][0] - 42
pts = []
turns = 5
for k in range(turns * 14 + 1):
    v = k / 14
    q, t, r = P.spot(mix(sa, sb, k / (turns * 14)))
    pts.append(q + r * 25 * math.cos(math.pi * v) + UP * (-1 + 18.5 * abs(math.sin(math.pi * v)) ** 1.1))
P.striped(pts, [2.9 * min(1, 0.25 + k / 18) for k in range(len(pts))], (0x2E9A8A, 0x2E9A8A, 0x1E6A78), 0.35, sides=12) if False else P.tube(pts, [2.9 * min(1, 0.25 + k / 18) for k in range(len(pts))], 0x2E8A8A, 14, 0.3)
for k in range(4, len(pts) - 1):                                                                                                  # a fin along its back and lamps down its side
    d = norm(pts[k + 1] - pts[k - 1])
    up = norm(UP - d * d[1] + 1e-6)
    w = 2.9 * min(1, 0.25 + k / 18)
    e = norm(np.cross(d, up))
    b0, b1, tip = pts[k] + up * w * 0.9 - d * 1.1, pts[k] + up * w * 0.9 + d * 1.3, pts[k] + up * w * 1.95 - d * 1.2
    for f in ([b0, b1, tip], [b1, b0, tip]):
        P.m.face(f, ORNG if k % 2 else 0xFFB04A, 0.5)
    for sg in (-1, 1):
        ball(pts[k] + e * sg * w * 0.96 - up * w * 0.2, 0.42, (CYAN,) * 4, 8, GLOW, 0.9)
end, d = pts[-1], norm(pts[-1] - pts[-3])
q, t, r = P.spot(sb + 16)
look = norm(P.spot(sb - 20)[0] + UP * 6 - (end + UP * 12))
neck = [end, end + d * 5 + UP * 4, end + UP * 12 + d * 3, end + UP * 16 + look * 5]
P.tube(neck, [2.9, 3.0, 3.0, 2.8], 0x2E8A8A, 14, 0.3)


def head(x, y, z):
    d_ = smin(d_egg(x, y, z, (4.2, 3.5, 5.2)), d_egg(x, y - 0.4, z - 6, (3.0, 2.0, 5.4)), 2.0)
    d_ = np.maximum(d_, -d_egg(x, y + 1.7, z - 9, (3.6, 1.2, 8)))
    d_ = smin(d_, d_egg(x, y + 3.2, z - 4.4, (2.7, 1.0, 6.4)), 0.6)
    crest = d_path(np.abs(x), y, z, [(2.0, 2.6, -1), (4.0, 6.4, -4.4), (4.4, 8, -8)], [1.1, 0.7, 0.2])
    return smin(d_, crest, 0.7)


yw = math.atan2(look[0], look[2])
P.sculpt(neck[-1], (-6, -5, -10), (6, 9, 13), head, lambda p, n: np.where((np.abs(p[:, 1] + 1.9) < 1.1)[:, None] & (p[:, 2] > 1)[:, None], rgb(0xE8607A), np.where((p[:, 1] > 3.2)[:, None], rgb(ORNG), rgb(0x2E8A8A))), yw, 0.4, 0.35)
fx, sx = V(math.sin(yw), 0, math.cos(yw)), V(math.cos(yw), 0, -math.sin(yw))
for sg in (-1, 1):
    ball(neck[-1] + sx * sg * 2.9 + UP * 1.7 + fx * 3.4, 1.0, (0xFFF08A,) * 5, 12, GLOW, 0.8), ball(neck[-1] + sx * sg * 3.3 + UP * 1.7 + fx * 4.2, 0.45, (0x101018,) * 4, 8)
    for k in range(4):
        P.lathe(neck[-1] + sx * sg * (2.4 - k * 0.3) + fx * (6 + k * 1.5) - UP * 0.5, [(0.02, -1.6), (0.36, 0)], 0xFFF8E0, 6, 0.3)
P.lamp(neck[-1] + fx * 10 + UP * 2, 0x9AFFE0, 5e6, 46)
for k in range(1, 5):
    P.lamp(P.spot(mix(sa, sb, k / 5))[0] + UP * 11, (CYAN, MAG)[k % 2], 3.2e6, 40)

# ---- the submarine ----------------------------------------------------------------------------------------------------------------
arc = lambda o, y0, h, n=14, foot=-0.6: [(-1, o, foot), (-1, o, y0)] + [(math.copysign(1 if abs(math.cos(a)) > 0.02 else 0, math.cos(a)) * (1 if abs(math.cos(a)) > 0.45 else abs(math.cos(a)) / 0.45), o * (1 if abs(math.cos(a)) > 0.45 else 0) - (0 if abs(math.cos(a)) <= 0.45 else (1 - abs(math.cos(a))) * 9 * 1.0), y0 + h * math.sin(a)) for a in np.linspace(math.pi, 0, n)[1:-1]] + [(1, o, y0), (1, o, foot)]


def ring(rad, drop, n=20):
    """A round hull about the road, as shares and metres: rad its radius, drop how far its middle is above the road."""
    out = []
    for a in np.linspace(math.pi + 0.62, -0.62, n):
        x, y = math.cos(a) * rad, drop + math.sin(a) * rad
        f = np.clip(x / 10.6, -1, 1)
        out.append((f if abs(f) > 1e-3 else 1e-3, max(abs(x) - 10.6, 0), y))
    return out


for a, b in (sub1, sub2):
    P.hollow((a, b), ring(14.2, 5.0), ring(15.6, 5.0), 0x7A8AA0, [RUST, RUST, 0x8A4434, 0x3E4A5E, 0x3E4A5E, 0x46546A, 0x3E4A5E], 0x9AA6B8)
    for s_ in np.arange(a + 3, b, 6):                                                                                                     # frames, pipes, lamps
        q, t, r = P.spot(s_)
        P.tube([q + r * math.cos(e) * 13.8 + UP * (5 + math.sin(e) * 13.8) for e in np.linspace(math.pi + 0.45, -0.45, 19)], 0.42, 0x5A687E, 6, 0.5)
        if int(s_ / 6) % 2:
            P.lathe(q + UP * 18.0, [(0.1, -0.7), (0.9, -0.4), (0.9, 0.3)], 0xFF6A4A, 12, 1.0, GLOW)
    n = int((b - a) / 3)
    for e, w, col in ((2.55, 0.5, 0xC87A3A), (2.35, 0.32, 0xD8A848), (0.62, 0.55, 0x4A8AA0), (0.82, 0.3, 0xC84A3A), (1.2, 0.36, STEEL)):
        P.tube([P.spot(a + (b - a) * k / n)[0] + P.spot(a + (b - a) * k / n)[2] * math.cos(e) * 13.0 + UP * (5 + math.sin(e) * 13.0) for k in range(n + 1)], w, col, 7, 0.4)
    q, t, r = P.spot((a + b) / 2)
    P.lamp(q + UP * 13, 0xFF9A6A, 4.5e6, 36)
    for s_ in np.arange(a + 8, b - 4, 12):                                                                                                 # bunks, dials, a valve or two
        for sd in (-1, 1):
            o, t, r = P.edge(s_, sd, 0.7)
            f = -r * sd
            if int(s_) % 2:
                P.m.box(o + UP * 2.2 + r * sd * 0.3, (2.6, 2.2, 0.5), 0x4A5A74, t, f, 0.5)
                for k in range(3):
                    P.cog(o + UP * 3 + t * (k - 1) * 1.6 + f * 0.4, f, 0.6, 14, 0.2, 0xFFF0C8, tooth=0), P.beam(o + UP * 3 + t * (k - 1) * 1.6 + f * 0.6, o + UP * 3.45 + t * ((k - 1) * 1.6 + 0.2) + f * 0.6, 0.05, 0xC83A2A)
            else:
                P.cog(o + UP * 3.4 + f * 0.5, f, 1.5, 6, 0.3, 0xD83A2A, 1.1, 6, 0.05), P.tube([o + UP * 3.4 + r * sd, o + UP * 3.4 + f * 0.5], 0.3, STEEL, 8)
for s_, sg in ((sub1[0], -1), (sub1[1], 1), (sub2[0], -1), (sub2[1], 1)):                                                                    # torn plates where it broke
    q, t, r = P.spot(s_)
    if s_ in (sub1[1], sub2[0]):
        for k in range(17):
            e = -0.35 + k / 16 * (math.pi + 0.7)
            d, e2 = r * math.cos(e) + UP * math.sin(e), -r * math.sin(e) + UP * math.cos(e)
            b0 = q + UP * 5 + d * 14.9
            ln = R.uniform(2, 5.5)
            f = [b0 - e2 * 1.5, b0 + e2 * 1.5, b0 + e2 * 0.6 + t * sg * ln + d * R.uniform(-0.6, 2.4), b0 - e2 * 0.7 + t * sg * ln * 0.8 + d * R.uniform(-0.6, 1.6)]
            P.m.face(f, RUST, 0.8), P.m.face(f[::-1], 0x6A3A30, 0.8)
    else:
        P.tube([q + r * math.cos(e) * 14.9 + UP * (5 + math.sin(e) * 14.9) for e in np.linspace(math.pi + 0.5, -0.5, 25)], 1.1, YEL, 8, 0.5)
q, t, r = P.spot(sub1[0] + 26)                                                                                                                      # conning tower
o = q + UP * 19.6
P.m.box(o + UP * 3, (6.5, 4.2, 2.6), 0x3E4A5E, t, r, 0.5), P.m.box(o + UP * 7.4, (7, 0.4, 3.1), RUST, t, r, 0.5)
for k, h in ((1, 8), (-1.4, 6), (3, 5)):
    P.tube([o + t * k + UP * 6, o + t * k + UP * (7 + h)] + ([o + t * (k - 1.4) + UP * (7.4 + h)] if k == 1 else []), 0.34, STEEL, 8, 0.4)
for sg in (-1, 1):
    P.m.box(o + UP * 4 + r * sg * 5, (1.6, 0.3, 3.4), RUST, t, r, 0.6)
    pts2 = [o + r * sg * 2.75 + UP * (3.6 + 1.9 * math.sin(e)) + t * 1.9 * math.cos(e) for e in np.linspace(0, 2 * math.pi, 18, endpoint=False)]
    P.m.face(pts2 if np.cross(pts2[1] - pts2[0], pts2[2] - pts2[0]) @ (r * sg) > 0 else pts2[::-1], YEL, 0.6)
    P.m.box(P.spot(sub2[1] - 6)[0] + r * sg * 19 + UP * 6, (3.4, 0.5, 5), RUST, t, r, 0.6)
for sg in (-1, 1):                                                                                                                                       # screws, still turning over in the current
    q, t, r = P.spot(sub2[1] - 2)
    p = q + r * sg * 21 + UP * 6
    P.tube([p - t * 9, p + t * 1], 1.0, 0x3E4A5E, 10, 0.5)
    with P.part(p + t * 1.4, yaw=math.atan2(t[0], t[2]), move=2, args=(0.5 * sg, 0, 0, 0)):
        P.lathe((0, 0, 0), [(0.02, -1), (1.1, 0), (0.02, 1)], 0xD8A848, 10, 0.3)
        for k in range(4):
            a = k * math.pi / 2
            d, e = V(math.cos(a), math.sin(a), 0), V(-math.sin(a), math.cos(a), 0)
            f = [d * 0.7 - ez * 0.4, d * 3 + e * 1.4 - ez * 0.7, d * 4.6 + e * 0.6, d * 3.2 - e * 1.1 + ez * 0.7]
            P.m.face(f, 0xD8A848, 0.3), P.m.face(f[::-1], 0xD8A848, 0.3)

# ---- the clam in the middle of the garden -------------------------------------------------------------------------------------------
mid_s = (S['garden'][0] + S['garden'][1]) / 2 - 22
q, t, r = P.spot(mid_s)
P.island(mid_s, 0, 4.6)


def valve(s_, up, cin, cout):
    """Half a clam about its hinge, which lies along z; it reaches out along -x."""
    n1, n2 = 22, 7
    g = {}
    for j in range(n1 + 1):
        a = math.pi * j / n1
        for k in range(n2 + 1):
            e = k / n2
            rr = e * (1 + 0.09 * math.cos(j * math.pi) * e)
            g[j, k] = V(-math.sin(a) * rr, up * (1 - e * e) * 0.42 + 0.04 * math.cos(j * math.pi) * e * e * 1.0, math.cos(a) * rr * 1.15) * s_
    for j in range(n1):
        for k in range(n2):
            f = [g[j, k], g[j + 1, k], g[j + 1, k + 1], g[j, k + 1]]
            nn = np.cross(f[1] - f[0], f[2] - f[0])
            f = f if nn[1] * up > 0 else f[::-1]
            P.m.face(f, tint(cout, 0xFFFFFF, 0.25 * (k % 2)), 0.6), P.m.face(f[::-1], cin if k < n2 - 1 else MAG, 0.35 if k < n2 - 1 else 0.5, 0 if k < n2 - 1 else GLOW)


yaw = math.atan2(t[2], -t[0]) + 0.0
cy = q + UP * 0.4 + t * 2.6
base_yaw = math.atan2(-t[2], t[0])
with P.part(cy + UP * 1.2, yaw=base_yaw, move=7, args=(0.0, 0.1, 0, 0)):
    valve(5.4, -1, 0xF8B8D0, 0x7A6AB8), ball(V(-2.6, 0.6, 0), 1.7, (0xFFF6EC,) * 9, 20, GLOW, 0.75)
with P.part(cy + UP * 1.4, yaw=base_yaw, roll=-0.75, move=7, args=(0.28, 0.9, 0, 0)):
    valve(5.4, 1, 0xF8B8D0, 0x7A6AB8)
P.lamp(q + UP * 7, 0xFFC8E8, 6e6, 44)
for k, s_ in enumerate(np.arange(S['garden'][0] - 6, S['tube'][0] - 4, 15)):                                                    # tube worms, and small clams
    for sd in (-1, 1):
        o, t, r = P.edge(s_ + sd * 3, sd, R.uniform(3, 7))
        if not c.fits(o, t, (2.4, 2.4)):
            continue
        o[1] = P.y(o[0], o[2])
        if (k + sd) % 3 == 0:
            by = math.atan2(-r[2] * sd, r[0] * sd)
            with P.part(o + UP * 0.5, yaw=by, move=7, args=(0.0, 0.1, 0, 0)):
                valve(3.0, -1, 0xF8B8D0, 0x3A8AA8), ball(V(-1.4, 0.4, 0), 0.8, (0xFFF6EC,) * 6, 12, GLOW, 0.8)
            with P.part(o + UP * 0.6, yaw=by, roll=-0.7, move=7, args=(0.3, R.uniform(0.7, 1.3), R.uniform(0, 5), 0)):
                valve(3.0, 1, 0xF8B8D0, 0x3A8AA8)
            continue
        for j in range(11):
            a = j * 2.4
            b = o + V(math.cos(a), 0, math.sin(a)) * 0.42 * math.sqrt(j) * 1.5
            h = R.uniform(3, 8) * (1.2 - j * 0.05)
            lean = V(math.cos(a), 0, math.sin(a)) * h * 0.14
            P.tube([b - UP, b + UP * h * 0.5 + lean * 0.3, b + UP * h + lean], [0.4, 0.36, 0.44], 0xE8E4D8, 8, 0.6)
            P.lathe(b + UP * h + lean, [(0.4, 0), (0.62, 0.7), (0.34, 1.7), (0.02, 2.3)], 0xFF4A5A, 8, 0.5, GLOW)

# ---- the glass tube up the cliff ------------------------------------------------------------------------------------------------------------
hoop = lambda q, r, w: [q + r * math.cos(a) * w + UP * (3.2 + math.sin(a) * w) for a in np.linspace(math.pi + 0.30, -0.30, 21)]
sts = np.arange(tube[0], tube[1], 8.0)
W_ = 12.6
for k, s_ in enumerate(sts):
    q, t, r = P.spot(s_)
    P.tube(hoop(q, r, W_), 0.5 if k % 4 else 0.95, (WHT, YEL)[k % 4 == 0], 8, 0.35)
    if k % 2 == 0:
        P.tube(hoop(q + t * 0.9, r, W_ - 0.3), 0.18, CYAN, 6, 0.8, GLOW)
    if k % 4 == 0:
        P.lamp(q + UP * 13, 0xBFF6FF, 3.0e6, 40)
rows = [hoop(P.spot(s_)[0], P.spot(s_)[2], W_ - 0.1) for s_ in np.arange(tube[0], tube[1], 4.0)]
for j in (3, 7, 13, 17):
    P.tube([h[j] for h in rows], 0.3, WHT, 6, 0.35)
g_ = P.c.meshes if False else None
for s_ in np.arange(tube[0] + 22, tube[1] - 10, 26):                                                                              # brackets into the cliff
    q, t, r = P.spot(s_)
    best = min((P.y(*(q + r * sd * k)[[0, 2]]) * 0 + k, sd) for sd in (-1, 1) for k in range(12, 60, 4) if P.y(*(q + r * sd * k)[[0, 2]]) > q[1] - 6) if any(P.y(*(q + r * sd * k)[[0, 2]]) > q[1] - 6 for sd in (-1, 1) for k in range(12, 60, 4)) else None
    if best:
        k, sd = best
        for z_ in (-3, 3):
            P.beam(q + r * sd * 11 - UP * 1.6 + t * z_, q + r * sd * (k + 5) - UP * 5 + t * z_, 0.6, DARK, 0.5)
    else:
        P.beam(q - UP * 1, V(q[0], P.y(q[0], q[2]) - 1, q[2]), 1.1, DARK, 0.5)
for s_, sg in ((tube[0], -1), (tube[1], 1)):                                                                                              # its two collars
    q, t, r = P.spot(s_)
    P.tube([q + r * math.cos(a) * 13.4 + UP * (3.2 + math.sin(a) * 13.4) for a in np.linspace(math.pi + 0.36, -0.36, 25)], 1.5, YEL, 10, 0.4)
    for a in np.linspace(math.pi, 0, 9):
        ball(q + r * math.cos(a) * 13.4 + UP * (3.2 + math.sin(a) * 13.4) - t * 1.4 * (1 if sg < 0 else -1), 0.45, (0xFFF0C0,) * 4, 8, GLOW, 1.0)

# ---- shoals, weed, a whale going by -----------------------------------------------------------------------------------------------------------------
def shoal(col, n=9):
    def go():
        for k in range(n):
            o = V(R.uniform(-3, 3), R.uniform(-2, 2), R.uniform(-5, 5))
            P.lathe(o, [(0.02, -0.45), (0.36, 0), (0.02, 0.45)], col, 6, 0.4, GLOW)
            f = [o + V(0, 0, 0.3), o + V(0, 0.5, 1.2), o + V(0, -0.5, 1.2)]
            P.m.face(f, col, 0.4, GLOW), P.m.face(f[::-1], col, 0.4, GLOW)
    return go


for k, s_ in enumerate((S['station'][0] + 60, S['edge'][0] + 20, S['ledge'][0] + 60, S['ledge'][0] + 150, sub1[1] + 8, S['garden'][0] + 60, S['tube'][0] + 60, S['tube'][0] + 190, S['home'][0] + 40)):
    q, t, r = P.spot(s_)
    swim(q + UP * (17 + k % 3 * 2), R.uniform(12, 20), (0.5, -0.45)[k % 2], shoal((0xFFC24A, 0x6AE8FF, 0xFF8AB8)[k % 3]))
c.prop('whale', (60, 92, -110), 0.6, 2.4, move=3, args=(90, 0, 0.05, 0))
P.scatter(['coral0', 'coral1', 'coral2', 'table', 'anemone'], 260, (-300, -90, 180, 100), lambda x, y, z: y > 45, size=(0.9, 2.2), clear=2)
P.scatter(['anemone', 'coral1', 'table'], 150, (-300, -330, 370, -30), lambda x, y, z: y < 40, size=(0.9, 2.0), clear=2)
P.scatter(['kelp'], 150, (-300, -100, 180, 100), lambda x, y, z: y > 48, size=(1.0, 2.2), clear=4)

# ---- what there is to do -------------------------------------------------------------------------------------------------------------------------------
P.boxes(S['station'][0] + 60, -5.4, -1.8, 1.8, 5.4)
P.boxes(S['ledge'][0] + 76, -4.8, 0, 4.8)
P.boxes(sub1[0] + 20, -4.6, 0, 4.6)
P.boxes(S['garden'][0] + 18, -5, 0, 5)
P.boxes(S['tube'][0] + 70, -4.6, 0, 4.6)
P.boxes(S['tube'][0] + 210, -4.6, 0, 4.6)
P.pads((launch - 34, 0), (S['ledge'][0] + 44, -4.6), (S['ledge'][0] + 130, 4.6), (sub1[1] - 6, 0), (sub2[0] + 22, 0), (S['garden'][0] + 86, -5), (S['tube'][0] + 30, 0), (S['tube'][0] + 130, 0), (S['tube'][0] + 260, 0), (S['home'][0] + 30, 4.6))
P.zone('wind', (tube[0] + 6, tube[1] - 6), (-1.0, 1.0), 8.0)
P.machine('vent', S['garden'][0] + 96 - 96 + 118, 5, 4.0, 0.0, 3.0), P.machine('vent', S['sub'][0] - 22, -4.6, 4.0, 0.4, 3.0)
P.kick(L.len - 100, 4.6, 2.4), P.kick(sub1[1] + 9, -4.0), P.kick(S['ledge'][0] + 104, 4.4)
c.mark('mover', S['ledge'][0] + 160, 0.6, 0.8), c.mark('mover', S['tube'][0] - 20, 0.6, 0.8), c.mark('mover', L.len - 60, 0.55, 0.9)
P.save()
