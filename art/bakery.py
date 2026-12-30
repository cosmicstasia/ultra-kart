"""Midnight Bakery: karts the size of a biscuit, loose on the worktops after closing time. Past the mixer, through a loaf and
the bread oven, up a ruler to the top shelf, across the room to the pastry table, and home by way of the mousehole.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from place import *

TOP, TABLE = 34.0, 27.0            # how high the worktops and the pastry table are
P = Place('bakery', [
    #  x     z     y    half  left   right
    (-62,   122, TOP,  9.6,  11.,  11., 'worktop'),
    (0,     122, TOP,  9.6,  11.,  11.),
    (58,    118, TOP,  9.6,  11.,  11.),
    (112,   110, TOP,  9.4,  10.8, 10.8),
    (148,    78, TOP,  9.4,  10.6, 10.6, 'loaf'),
    (154,    26, TOP,  9.4,  10.6, 10.6),
    (152,   -26, TOP,  9.4,  10.6, 10.6),
    (132,   -78, TOP,  9.4,  10.6, 10.6, 'oven'),
    (84,   -106, TOP,  9.4,  10.6, 10.6),
    (24,   -110, TOP,  9.4,  10.6, 10.6),
    (-32,  -108, TOP,  9.4,  10.6, 10.6, 'ruler'),
    (-88,  -106, 38.0, 9.2,  10.4, 10.4),
    (-134,  -80, 45.0, 9.2,  10.4, 10.4),
    (-152,  -32, 52.0, 9.2,  10.4, 10.4, 'shelf'),
    (-150,   16, 56.0, 9.2,  10.4, 10.4),
    (-124,   52, 57.0, 9.2,  10.4, 10.4),
    (-80,    60, 57.0, 9.2,  10.2, 10.2),
    (-52,    61, 57.0, 9.2,  10.2, 10.2),
    (0,      62, 44.0, 9.2,  10.4, 10.4),
    (48,     60, TABLE, 9.8, 11.4, 11.4, 'pastry'),
    (90,     42, TABLE, 9.6, 11.2, 11.2),
    (104,     4, TABLE, 9.6, 11.2, 11.2),
    (84,    -34, TABLE, 9.6, 11.2, 11.2),
    (40,    -48, TABLE, 9.4, 11.0, 11.0),
    (16,    -47, 26.4, 9.3,  10.8, 10.8),
    (-8,    -46, 20.0, 9.2,  10.6, 10.6, 'floor'),
    (-62,   -38,  4.0, 9.4,  10.8, 10.8),
    (-112,  -30,  0.4, 9.4,  10.8, 10.8),
    (-160,  -26,  0.2, 9.2,  10.4, 10.4, 'mouse'),
    (-204,  -12,  1.0, 9.0,  10.0, 10.0),
    (-226,   26,  7.6, 9.0,  10.0, 10.0),
    (-226,   74, 21.0, 9.0,  10.0, 10.0),
    (-204,  112, 33.4, 9.0,  10.0, 10.0),
    (-150,  122, TOP,  9.4,  10.8, 10.8),
], ['candy'], seed=21, steep=4.0)
L, S, c, R, on = P.L, P.S, P.c, P.R, P.on
CREAM, WHITE, TEAL, DEEP, BRASS, COPPER, IRON, STEEL, RED, WOOD, OAK = 0xF6E8CC, 0xFFFAF0, 0x3F8C92, 0x2A6470, 0xE0AC4C, 0xD0744A, 0x2E3038, 0x9CA8B6, 0xD8362E, 0xA8703E, 0xD0A066
CRUST, CRUMB = 0xB8702E, 0xF6DFAE
X0, X1, Z0, Z1, HIGH = -186.0, 200.0, -152.0, 164.0, 122.0
ex, ez = np.array([1.0, 0, 0]), np.array([0, 0, 1.0])
V = lambda x, y, z: np.array([x, y, z], float)

launch, land1 = S['shelf'][0] + 158, S['pastry'][0] - 4
P.flight(launch, land1, ((0.25, 3, 1.0), (0.52, -4, 1.6), (0.78, 3, 0.8)))
P.deck((0, L.len))
P.L.flags[P.run(on('floor', 62, 0))] &= ~DECK
loaf = (S['loaf'][0] + 26, S['loaf'][0] + 96)
oven = (S['oven'][0] + 44, S['ruler'][0] + 2)
wall_ = (S['mouse'][0] + 26, L.len - 100)
for sp, day in ((loaf, 0.65), (oven, 0.35), (wall_, 0.35)):
    P.indoor(sp, day, 12)
P.flat(on('worktop', -60, 10))
_y = L.pos[:, 1]                                                                     # never lower than the table it runs on
P.lift(P.along(P.all, (land1, S['floor'][0] - 26), 6) * (0.5 * (TABLE + 0.02 - _y + np.sqrt((TABLE + 0.02 - _y) ** 2 + 0.05))))
P.camber(on('pastry', 24, -20), 1.4, 2.2, 24)

g = P.land((X0 - 70, -3, Z0 - 6), (X1 + 6, 8, Z1 + 6), lambda x, z: -0.7 + 0 * (x + z))
P.skin(lambda p, n, s: (0 * s, 1 + 0 * s, 0 * s, 0 * s), 0.5)
P.lay((1, on('ruler', 24, 0), 3), (1, on('shelf', 0, 0), 2), (2, (oven[0] - 6, oven[1] + 4), 6), (3, on('pastry', 0, -14), 6), (1, on('floor', -14, 0), 4), (1, (wall_[0], wall_[1]), 6), (0, on('floor', 70, 0), 6), soft=3)
P.walls()
P.keep(3, 0.5)
for sp, w in ((loaf, 17), (oven, 19), (wall_, 14)):
    P.sky((sp[0] - 6, sp[1] + 6), w)
P.sky((launch - 4, land1 + 14), 17), P.sky((0, launch), 11.4, 4), P.sky((land1, L.len), 11.8, 4)


# ---- the room itself -------------------------------------------------------------------------------
def side(a, b, y0, y1, out, holes=(), col=TEAL, way=None):
    """A stretch of wall from a to b, less the oblongs in holes: (from, to, low, high)."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    d = norm(b - a)
    n = np.linalg.norm(b - a)
    us, vs = sorted({0, n, *[u for h in holes for u in h[:2]]}), sorted({y0, y1, *[v for h in holes for v in h[2:]]})
    for u0, u1 in zip(us, us[1:]):
        for v0, v1 in zip(vs, vs[1:]):
            if any(h[0] <= u0 and u1 <= h[1] and h[2] <= v0 and v1 <= h[3] for h in holes):
                continue
            q = [a + d * u0 + UP * v0, a + d * u1 + UP * v0, a + d * u1 + UP * v1, a + d * u0 + UP * v1]
            q = q if np.cross(q[1] - q[0], q[3] - q[0]) @ out > 0 else [q[1], q[0], q[3], q[2]]
            if way:
                P.wall(q, d, way=way[0], wide=way[1], high=way[2], col=col, cell=1.5)
            else:
                P.m.face(q, col, 0.75)


def tiles_(a, b, y0, y1, out, size=6.0, cols=(0xF4F0E4, 0xE4EEEA), way=None):
    """Glazed tiles in courses."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    n = np.linalg.norm(b - a)
    d = (b - a) / n
    for j in range(round((y1 - y0) / size)):
        for k in range(-1, int(n / size / 2) + 1):
            u0, u1 = max(0, (2 * k + j % 2) * size), min(n, (2 * k + 2 + j % 2) * size)
            if u1 - u0 < 0.5:
                continue
            q = [a + d * (u0 + 0.16) + UP * (y0 + j * size + 0.16), a + d * (u1 - 0.16) + UP * (y0 + j * size + 0.16), a + d * (u1 - 0.16) + UP * (y0 + (j + 1) * size - 0.16), a + d * (u0 + 0.16) + UP * (y0 + (j + 1) * size - 0.16)]
            q = [v + out * 0.25 for v in q]
            q = q if np.cross(q[1] - q[0], q[3] - q[0]) @ out > 0 else [q[1], q[0], q[3], q[2]]
            if way is None or not P.through(np.array([mix(q[0], q[2], t) for t in np.linspace(0, 1, 5)]), P.run(way), 5.0, 17).any():
                P.m.face(q, tint(cols[0], cols[1], R.random()), 0.18)


arch = lambda w, h: (lambda lat: h - w * 0.75 + 0.75 * np.sqrt(np.clip(w ** 2 - lat ** 2, 0, 1e9)))
win_e = (Z0 * -1 + -34, Z0 * -1 + 74, 58, 112)                                                                      # the big window, on the east wall
win_n = (60, 150, 74, 114)
side((X1, 0, Z0), (X1, 0, Z1), -1, HIGH, -ex, [win_e])
side((X0, 0, Z0), (X1, 0, Z0), -1, HIGH, ez, [win_n])
side((X0, 0, Z1), (X1, 0, Z1), -1, HIGH, -ez, [(210, 330, 66, 112)])
hole0, hole1 = (wall_[0] - 14, wall_[0] + 16), (wall_[1] - 14, wall_[1] + 20)
side((X0, 0, Z0), (X0, 0, 40), -1, HIGH, ex, way=(hole0, 3.0, arch(13.4, 16.0)))
side((X0, 0, 40), (X0, 0, Z1), -1, HIGH, ex, way=(hole1, 3.0, arch(13.8, 16.0)))
for a, b, n in ((V(X1, 0, Z0), V(X1, 0, Z1), -ex), (V(X0, 0, Z0), V(X1, 0, Z0), ez), (V(X0, 0, Z1), V(X1, 0, Z1), -ez)):
    tiles_(a, b, TOP, TOP + 18, n)
    P.beam(a + UP * (TOP + 18.6) + n * 0.5, b + UP * (TOP + 18.6) + n * 0.5, 0.9, CREAM)
tiles_(V(X0, 0, 78), V(X0, 0, Z1), TOP, TOP + 18, ex, way=hole1)
P.beam(V(X0 + 0.5, TOP + 18.6, 78), V(X0 + 0.5, TOP + 18.6, Z1), 0.9, CREAM)
for a, b, n in ((V(X1, 0, Z0), V(X1, 0, Z1), -ex), (V(X0, 0, Z0), V(X1, 0, Z0), ez), (V(X0, 0, Z1), V(X1, 0, Z1), -ez), (V(X0, 0, Z0), V(X0, 0, Z1), ex)):   # where the walls meet the roof
    for y, k, col in ((HIGH - 1, 4.0, CREAM), (HIGH - 4, 2.4, CREAM), (HIGH - 6.4, 1.0, BRASS)):
        P.beam(a + UP * y + n * k / 2, b + UP * y + n * k / 2, (k / 2, 1.4), col, up=UP)
for z0, z1 in ((Z0, -47.0), (-5.0, 76.0)):                                                                              # skirting, either side of the mousehole
    P.m.box(V(X0 + 1.0, 5, (z0 + z1) / 2), (1.2, 6, (z1 - z0) / 2), CREAM), P.m.box(V(X0 + 1.6, 11, (z0 + z1) / 2), (1.2, 0.7, (z1 - z0) / 2), WHITE)
for x in np.arange(X0 + 26, X1, 52):                                                                                      # rafters, with the night between them
    P.m.box(V(x, HIGH + 2, (Z0 + Z1) / 2), (2.6, 4, (Z1 - Z0) / 2 + 2), 0x7A4E30)
for z in np.arange(Z0 + 26, Z1, 40):
    P.m.box(V((X0 + X1) / 2, HIGH + 5, z), ((X1 - X0) / 2, 1.0, 1.0), CREAM)


def window(o, x, n, w, h, bars=(4, 3)):
    """A frame for a hole w by h (half sizes), with curtains."""
    for sg in (-1, 1):
        P.m.box(o + x * sg * (w + 1.2) + n * 0.6, (2.2, h + 3.4, 1.6), WHITE, x, n), P.m.box(o + UP * sg * (h + 1.2) + n * 0.6, (w + 3.4, 2.2, 1.6), WHITE, x, n)
    P.m.box(o - UP * (h + 3.6) + n * 3, (w + 6, 1.0, 4.6), CREAM, x, n)
    for k in range(1, bars[0]):
        P.m.box(o + x * w * (2 * k / bars[0] - 1), (0.8, h, 0.7), WHITE, x, n)
    for k in range(1, bars[1]):
        P.m.box(o + UP * h * (2 * k / bars[1] - 1), (w, 0.8, 0.7), WHITE, x, n)
    P.tube([o - x * (w + 10) + UP * (h + 6) + n * 5, o + x * (w + 10) + UP * (h + 6) + n * 5], 0.9, BRASS, 10, 0.3)
    for sg in (-1, 1):                                                                                                         # gathered to each side
        m = 22
        U, T_ = np.meshgrid(np.arange(m + 1), np.linspace(0, 1, 9), indexing='ij')
        wide = 4 + 13 * (1 - np.sin(np.clip(T_ * 1.55, 0, 1) * math.pi / 2)) + 5 * np.clip(T_ - 0.68, 0, 1)
        p = o + UP * (h + 5.6) + x * (sg * (w + 9))
        q = p - x * (sg * (U / m)[..., None] * wide[..., None]) + n * (4.6 + 1.0 * np.where(U % 2, 1, -1))[..., None] - UP * (T_ * (2 * h + 12))[..., None]
        for a in range(m):
            for b in range(8):
                f = [q[a, b], q[a + 1, b], q[a + 1, b + 1], q[a, b + 1]]
                f = f if np.cross(f[1] - f[0], f[2] - f[0]) @ n > 0 else f[::-1]
                col = RED if (b % 2) else CREAM
                P.m.face(f, col, 0.95, shade=[0.82 if a % 2 else 1.0] * 4)
        P.m.box(o + x * sg * (w + 6.6) - UP * h * 0.5 + n * 4.8, (3.4, 0.9, 1.6), BRASS, x, n, 0.4)


window(V(X1, 85, Z0 + sum(win_e[:2]) / 2), -ez, -ex, 54, 27, (5, 2))
window(V(X0 + 105, 94, Z0), ex, ez, 45, 20, (4, 2)), window(V(X0 + 270, 89, Z1), -ex, -ez, 60, 23, (5, 2))
for k in range(34):                                                                                                                      # the town outside, asleep but for a few
    a = R.uniform(-0.75, 0.62)
    d = R.uniform(420, 640)
    x, z = X1 + math.cos(a) * d - 180, 20 + math.sin(a) * d
    w, h = R.uniform(18, 34), R.uniform(50, 96)
    P.m.box(V(x, h / 2 - 10, z), (w, h / 2 + 10, w), (0x2A3258, 0x343A66, 0x3E3A62)[k % 3])
    P.lathe(V(x, h, z), [(w * 1.5, 0), (0.1, w * 1.1)], (0x4A2E4A, 0x3A3458)[k % 2], 4, 0.9, yaw=math.pi / 4)
    for i in range(3):
        for j in range(4):
            if R.random() < 0.45:
                P.m.box(V(x - w - 0.4, h * 0.45 + j * 11 - 6, z + (i - 1) * w * 0.55), (0.3, 3.4, 2.8), 0xFFCB70, rough=0.8, code=GLOW)

P.lathe(V(900, 262, 60), [(0.1, -46), (23, -40), (40, -23), (46, 0), (40, 23), (23, 40), (0.1, 46)], 0xFFF2CC, 24, 1.0, GLOW)
# The floor: big worn tiles
n_ = 21.0
for i in range(int((X1 - X0) / n_) + 1):
    for j in range(int((Z1 - Z0) / n_) + 1):
        x, z = X0 + i * n_, Z0 + j * n_
        x1, z1 = min(x + n_ - 0.5, X1), min(z + n_ - 0.5, Z1)
        P.m.face([V(x, -0.12, z1), V(x1, -0.12, z1), V(x1, -0.12, z), V(x, -0.12, z)], tint((0xF0E4CC, 0x2F7A80)[(i + j) % 2], 0x8A7A70, R.uniform(0, 0.14)), 0.22)


# ---- worktops and tables --------------------------------------------------------------------------------
def counter(x0, x1, z0, z1, y, fronts, lip=2.6):
    """Cupboards under a thick wooden top. fronts: which faces show, as (outwards, from, to)."""
    mid = V((x0 + x1) / 2, 0, (z0 + z1) / 2)
    P.block(mid + UP * (y - 1.7), ((x1 - x0) / 2, 1.6, (z1 - z0) / 2), ex, ez, (0, 1, 0))
    P.m.box(mid + UP * (y / 2 - 0.8), ((x1 - x0) / 2 - lip, y / 2 - 2.4, (z1 - z0) / 2 - lip), DEEP)
    for n, a, b in fronts:
        d = norm(b - a)
        ln = np.linalg.norm(b - a)
        k = max(1, round(ln / 27))
        for i in range(k):
            o = a + d * (i + 0.5) * ln / k - n * lip
            w = ln / k / 2 - 0.9
            if i % 3 == 1:                                                                                                            # drawers
                for v in range(3):
                    h = (y - 9) / 6 - 0.5
                    p = o + UP * (5 + (2 * v + 1) * (y - 9) / 6)
                    P.m.box(p + n * 0.5, (w, h, 0.8), TEAL, d, n), P.m.box(p + n * 1.1, (w - 1.6, h - 1.2, 0.5), tint(TEAL, 0xFFFFFF, 0.1), d, n)
                    P.tube([p + n * 1.4 - d * 3, p + n * 3 - d * 2.6, p + n * 3 + d * 2.6, p + n * 1.4 + d * 3], 0.45, BRASS, 8, 0.3)
            else:
                p = o + UP * (y / 2 + 0.6)
                h = y / 2 - 4.8
                for sg in (-1, 1):
                    e = p + d * sg * w / 2
                    P.m.box(e + n * 0.5, (w / 2 - 0.3, h, 0.8), TEAL, d, n), P.m.box(e + n * 1.2, (w / 2 - 2.6, h - 2.6, 0.4), tint(TEAL, 0xFFFFFF, 0.1), d, n)
                    P.lathe(e - d * sg * (w / 2 - 1.7) + n * 2.2 + UP * h * 0.5, [(0.05, -1.0), (0.95, -0.4), (0.95, 0.4), (0.05, 1.0)], BRASS, 10, 0.3)


YT = TOP - 0.12
counter(X0, X1, 92, Z1, YT, [(-ez, V(X0, 0, 92), V(128, 0, 92))])
counter(128, X1, -66, 92, YT, [(-ex, V(128, 0, -66), V(128, 0, 92))])
counter(-118, X1, Z0, -66, YT, [(ez, V(-118, 0, -66), V(128, 0, -66)), (-ex, V(-118, 0, Z0), V(-118, 0, -66))])
# The pastry table, on turned legs
tx, tz = (22, 122), (-66, 80)
P.block(V(72, TABLE - 1.7, 7), (50, 1.6, 73), ex, ez, (0, 1, 0)), P.m.box(V(72, TABLE - 6, 7), (46, 2.8, 69), CREAM)
for x in (30, 114):
    for z in (-58, 72):
        P.lathe(V(x, 0, z), [(2.6, -0.2), (3.0, 1), (1.9, 4), (3.4, 10), (2.2, 16), (3.6, 18), (3.6, TABLE - 3)], CREAM, 16)

# ---- barriers, each to suit the place -----------------------------------------------------------------------
twine = ([(0.36, 0.56, 0.16, RED), (0.86, 1.06, 0.16, CREAM)], (3, 1.4, 0.2, OAK))


def sugar(span, step=1.75):
    for s_ in np.arange(span[0], span[1], step):
        for sd in (-1, 1):
            o, t, r = P.edge(s_, sd, 0.62)
            h = R.uniform(0.62, 0.72)
            P.m.box(o + UP * (h - 0.1), (h, h, h), (WHITE, 0xF4ECDC, 0xC89058)[0 if R.random() < 0.55 else R.randrange(1, 3)], t + r * R.uniform(-0.2, 0.2), r - t * R.uniform(-0.2, 0.2), 0.85)
            if R.random() < 0.12:
                P.m.box(o + UP * (h * 3 - 0.1), (h * 0.9, h * 0.9, h * 0.9), WHITE, t + r * 0.4, r - t * 0.4, 0.85)


sugar((L.len - 80, L.len + loaf[0] - 6)), sugar((loaf[1] + 6, oven[0] - 8)), sugar((oven[1] + 6, S['ruler'][0] + 24))
P.fence(on('ruler', 26, 0), 0, *twine), P.fence(on('shelf', 0, 0), 0, [(0.5, 0.66, 0.16, BRASS, 0, 0.3), (1.1, 1.3, 0.2, BRASS, 0, 0.3)], (4, 1.4, 0.18, BRASS))
P.fence(on('floor', -8, 0), 0, *twine)
P.fence((S['mouse'][0], wall_[1]), 0, [(0.0, 0.9, 0.5, 0x9A6A40)], (5, 1.3, 0.4, 0x7A5030))
for s_ in np.arange(land1 + 1, S['floor'][0] - 14, 3.1):                                                                       # iced biscuits on edge
    for k, sd in enumerate((-1, 1)):
        o, t, r = P.edge(s_, sd, 0.5)
        P.cog(o + UP * 0.9, r, 1.35, 9, 0.5, (0xFF9CC8, 0x8ADCF0, 0xFFE08A, WHITE)[(int(s_ / 3.1) + k) % 4], tooth=0.14, side=0xD89A50, rough=0.6)
P.curb((RED, WHITE), skip=((loaf[0] - 4, loaf[1] + 4), (oven[0] - 6, oven[1] + 6), (launch - 24, land1 + 6), (wall_[0], wall_[1])))
P.sides(on('worktop', 0, 0), 0.6, 0.3, RED, 0.8), P.line(on('worktop', 60, 0), 0, 0.3, RED, 0.55, 4, 5), P.sides((L.len - 60, L.len), 0.6, 0.3, RED, 0.8)
P.sides(on('pastry', 6, -16), 0.7, 0.35, 0xE88AA8, 0.6, 2, 2)


# ---- things a baker leaves out ----------------------------------------------------------------------------------
def jar(p, r, h, fill, label=None, lid=COPPER):
    P.lathe(p, [(r * 0.96, 0), (r, 0.6), (r, h * 0.86)], [tint(fill, 0xFFFFFF, 0.25), fill], 20, 0.15)
    P.lathe(p, [(r, h * 0.86), (r, h * 0.95), (r * 0.8, h)], 0xD8ECEC, 20, 0.12)
    P.lathe(p + UP * h, [(r * 0.86, 0), (r * 0.86, h * 0.1), (r * 0.2, h * 0.14), (r * 0.2, h * 0.2), (0.02, h * 0.22)], lid, 20, 0.35)
    if label:
        for a in np.linspace(0, 2 * math.pi, 3, endpoint=False):
            n = V(math.cos(a), 0, math.sin(a))
            P.m.box(p + n * r * 0.99 + UP * h * 0.45, (r * 0.42, h * 0.16, r * 0.1), label, np.cross(UP, n), n)


def sack(p, w, h, col=0xE8D6B0, mark=RED, yaw=0.0):
    f = lambda x, y, z: smax(d_egg(x, y - h * 0.42, z, (w * (1.05), h * 0.62, w * 0.8)) * 1.0, d_box(x, y - h * 0.5, z, (w, h * 0.5, w * 0.76), 1.6), 1.2)
    P.sculpt(p, (-w - 2, -1, -w - 2), (w + 2, h + 2, w + 2), f, lambda q, n: rgb(col) * (0.82 + 0.25 * fbm(q[:, 0], q[:, 1], q[:, 2], 0.3, 3, 4))[:, None], yaw, 0.8, 0.95)
    P.lathe(p + UP * (h * 0.96), [(w * 0.3, -1), (w * 0.24, 0.8), (w * 0.5, 2.6), (w * 0.3, 3.0)], [RED, col, col], 12, 0.95)
    n = V(math.sin(yaw), 0, math.cos(yaw))
    for sg in (-1, 1):
        P.cog(p + n * sg * w * 0.79 + UP * h * 0.45, n * sg, w * 0.44, 12, 0.4, mark, tooth=0.1), P.cog(p + n * sg * w * 0.82 + UP * h * 0.45, n * sg, w * 0.3, 12, 0.4, col, tooth=0.0)


def egg(p, k=1.0, col=0xF0C8A0):
    P.lathe(p, [(0.05, 0), (1.3 * k, 0.4 * k), (1.9 * k, 1.6 * k), (1.85 * k, 2.4 * k), (1.3 * k, 3.9 * k), (0.6 * k, 4.7 * k), (0.03, 4.95 * k)], col, 16, 0.6)


def bottle(p, r, h):
    P.lathe(p, [(r * 0.94, 0), (r, 1), (r, h * 0.55), (r * 0.5, h * 0.78), (r * 0.46, h * 0.92)], [WHITE, WHITE, WHITE, 0xE0F0F0], 20, 0.12)
    P.lathe(p + UP * h * 0.92, [(r * 0.56, -0.2), (r * 0.56, h * 0.05), (0.02, h * 0.06)], 0x4AA8E0, 20, 0.35)


def book(p, x, w, h, d, col, page=0xFFF4DC):
    """A closed book lying flat: half sizes w along x and d across, h thick."""
    z = np.cross(x, UP)
    P.m.box(p + UP * h / 2, (w - 0.7, h / 2 - 0.35, d - 0.7), page, x, z, 0.95)
    for y in (0.25, h - 0.25):
        P.m.box(p + UP * y, (w, 0.28, d), col, x, z, 0.6)
    P.m.box(p + UP * h / 2 - z * d, (w, h / 2, 0.45), col, x, z, 0.6)
    for u in (-0.7, 0.7):
        P.m.box(p + UP * h / 2 - z * (d + 0.4), (0.4, h / 2 + 0.05, 0.15), BRASS, x, z, 0.4)


def kettle(p, r, col, yaw=0.0):
    P.lathe(p, [(r * 0.8, 0), (r, r * 0.2), (r * 0.95, r * 0.8), (r * 0.5, r * 1.3), (r * 0.44, r * 1.35)], col, 24, 0.3)
    P.lathe(p + UP * r * 1.32, [(r * 0.5, 0), (r * 0.1, r * 0.16), (r * 0.14, r * 0.36), (0.02, r * 0.42)], [col, IRON, IRON], 16, 0.3)
    d = V(math.cos(yaw), 0, math.sin(yaw))
    P.tube([p + d * r * 0.8 + UP * r * 0.5, p + d * r * 1.3 + UP * r * 0.8, p + d * r * 1.55 + UP * r * 1.25], [r * 0.24, r * 0.17, r * 0.12], col, 12, 0.3)
    P.tube([p + d * r * 0.6 + UP * r * 1.1, p + d * r * 0.7 + UP * r * 1.9, p - d * r * 0.7 + UP * r * 1.9, p - d * r * 0.6 + UP * r * 1.1], r * 0.09, IRON, 10, 0.4)
    for k in range(4):
        q = p + d * r * (1.65 + 0.2 * k) + UP * r * (1.45 + 0.5 * k)
        P.lathe(q, [(0.02, -r * 0.16), (r * (0.14 + 0.06 * k), 0), (0.02, r * 0.2)], 0xDCE4EC, 8, 1.0)


def pan(p, n, r, col=COPPER, grip=IRON):
    """A pan on a hook, its belly towards n."""
    x = np.cross(UP, n)
    for k in range(24):
        a, b = 2 * math.pi * k / 24, 2 * math.pi * (k + 1) / 24
        w = lambda a_, q, y: p + (x * math.sin(a_) + UP * math.cos(a_)) * q + n * y
        P.m.face([w(b, r * 0.86, r * 0.2), w(a, r * 0.86, r * 0.2), p + n * r * 0.2], col, 0.25), P.m.face([w(a, r * 0.86, r * 0.2), w(b, r * 0.86, r * 0.2), w(b, r, 0), w(a, r, 0)], tint(col, 0, 0.2), 0.25)
        P.m.face([w(b, r * 0.86, r * 0.2), w(a, r * 0.86, r * 0.2), p + n * r * 0.2][::-1], 0x8A8E96, 0.3), P.m.face([w(a, r * 0.86, r * 0.2), w(b, r * 0.86, r * 0.2), w(b, r, 0), w(a, r, 0)][::-1], 0x8A8E96, 0.3)
    P.m.box(p + UP * r * 1.7, (r * 0.09, r * 0.75, r * 0.06), grip, x, n, 0.4)


def lampshade(p, r=9.0, col=TEAL, top=HIGH):
    P.tube([p + UP * r * 0.8, V(p[0], top, p[2])], 0.28, IRON, 6)
    P.lathe(p, [(r, 0), (r * 0.92, r * 0.18), (r * 0.36, r * 0.62), (r * 0.2, r * 0.9), (0.05, r * 0.95)], [col, col, col, BRASS], 26, 0.35)
    P.lathe(p, [(r * 0.35, r * 0.6), (r * 0.9, r * 0.17), (r * 0.98, 0)], 0xFFE8B8, 26, 0.6, GLOW)
    P.lathe(p + UP * r * 0.12, [(0.05, -r * 0.24), (r * 0.24, -r * 0.1), (r * 0.24, r * 0.12), (r * 0.12, r * 0.4)], 0xFFE9B0, 14, 1.4, GLOW)
    P.lamp(p - UP * 3, 0xFFC880, 9_000_000, 75)


# -- the long worktop: the mixer stands over the road
q, t, r = P.spot(L.len + 34)
body, bowl = q + r * 25, q - r * 22.5
body[1] = bowl[1] = YT
MINT = 0xE8455A


def mixer(x, y, z):
    foot = d_box(x + 1, y - 1.8, z, (9, 1.8, 11), 1.6)
    stem = d_rod(x, y * 1.0, z * 0.8, (1.5, 2, 0), (2.5, 24, 0), 7.5, 6.2)
    hd = d_box(x + 24, y - 29 - 0.6 * np.cos(x * 0.06), z, (33, 5.6 - 0.0 * x, 7.4), 5.4)
    nose = d_egg(x + 48.0, y - 27.0, z, (7.5, 8.2, 7.0))
    return smin(smin(smin(foot, stem, 3), hd, 4), nose, 3)


yw = math.atan2(-r[2], r[0])
P.sculpt(body, (-66, -1, -14), (12, 38, 14), mixer, lambda p, n: np.where(((np.abs(p[:, 1] - 26.4) < 0.75) & (p[:, 0] < 6))[:, None], rgb(STEEL), rgb(MINT)), yw, 0.75, 0.22)
P.lathe(body - r * 47.5 + UP * 20.6, [(2.6, 0), (2.6, -2.4), (1.0, -2.6), (1.0, -4)], STEEL, 14, 0.25)
for k in range(5):
    a = math.pi * k / 5
    d = V(math.cos(a), 0, math.sin(a))
    P.tube([body - r * 47.5 + UP * 17 + d * 0.8] + [body - r * 47.5 + UP * (17 - v * 11) + d * 5.4 * math.sin(v * math.pi) ** 0.7 for v in np.linspace(0.1, 0.9, 9)] + [body - r * 47.5 + UP * 6 - d * 0.1], 0.24, STEEL, 6, 0.25)
bowl = body - r * 47.5
P.lathe(bowl, [(7, 0), (7, 0.8), (6, 1.4), (11, 5), (13.2, 11), (13.8, 14), (13.3, 14), (12.6, 11)], STEEL, 32, 0.18)
P.lathe(bowl + UP * 11, [(12.7, 0), (8, 0.7), (4, 0.1), (0.05, 1.2)], 0xFFF2CC, 24, 0.7)
P.tube([body + UP * 14 - t * 8.4, body + UP * 14 - t * 10.4], 1.7, BRASS, 14, 0.3)
c.taken.append((bowl[[0, 2]], t[[0, 2]], r[[0, 2]], 15, 15)), c.taken.append((body[[0, 2]], t[[0, 2]], r[[0, 2]], 13, 12))


def drop(x, z, r_, f):
    """Stand something on whatever top is there, if there is room."""
    if not c.fits((x, 0, z), (1, 0, 0), (r_, r_)):
        return False
    y = TABLE - 0.12 if tx[0] < x < tx[1] and tz[0] < z < tz[1] else YT
    f(V(x, y, z))
    return True


def eggs(p):
    for i in range(3):
        for j in range(2):
            q = p + ex * (i - 1) * 4.6 + ez * (j - 0.5) * 4.6
            P.lathe(q, [(2.5, 0), (2.5, 1.9), (2.1, 1.9), (1.0, 0.7)], 0x9AA0A8, 12, 0.95)
            if (i, j) != (2, 1):
                egg(q + UP * 0.6, 1.0, (0xF0C8A0, 0xE0A878, 0xFFF2E0)[(i + j) % 3])


def pins(p):
    x = norm(V(1, 0, R.uniform(-0.6, 0.6)))
    P.tube([p + UP * 2.4 - x * 11, p + UP * 2.4 + x * 11], 2.4, OAK, 18, 0.6)
    for sg in (-1, 1):
        P.tube([p + UP * 2.4 + x * sg * 11, p + UP * 2.4 + x * sg * 12.4, p + UP * 2.4 + x * sg * 16], [0.8, 1.2, 0.9], RED, 12, 0.4)


def butter(p):
    P.lathe(p, [(8, 0), (10, 0.9), (9.6, 1.1), (7, 0.7)], WHITE, 28, 0.15)
    P.m.box(p + UP * 3, (6.4, 2.4, 3.2), 0xFFE07A, rough=0.4), P.m.box(p + UP * 1.4 + ex * 7.6, (0.7, 0.9, 3.0), 0xFFE07A, rough=0.4)


def whiskpot(p):
    P.lathe(p, [(5.4, 0), (6, 1), (6, 12), (5.2, 12), (5, 3)], CREAM, 22, 0.3), P.lathe(p + UP * 5, [(6.06, 0), (6.06, 1.6)], TEAL, 22, 0.3)
    for k, a in enumerate((0.2, 1.4, 2.7, 3.9, 5.2)):
        d = V(math.cos(a), 0, math.sin(a))
        e = p + UP * (20 + 3 * (k % 3)) + d * 6
        P.tube([p + UP * 2 + d * 1.6, e], 0.65, (OAK, WOOD)[k % 2], 8)
        if k % 2:
            P.lathe(e, [(0.05, -0.6), (2.2, 0.8), (2.4, 2.6), (0.05, 5.6)], OAK, 12)
        else:
            P.m.box(e + UP * 2.4, (2.2, 3.4, 0.4), (RED, 0x4AA8E0)[k % 4 // 2], np.cross(UP, d), d, 0.5)


def cupcakes(p):
    for k in range(3):
        a = k * 2.1
        c.prop(('cupcake0', 'cupcake1')[k % 2], p + V(math.cos(a), 0, math.sin(a)) * 4.4, a, 1.25)


def milk(p): bottle(p, 5.2, 24)
def bag(p): sack(p, 8.5, 21, yaw=R.uniform(0, 3), mark=R.choice((RED, TEAL, 0x4A6AC0)))
def books(p):
    a = R.uniform(-0.3, 0.3)
    y = 0
    for k in range(R.randrange(2, 5)):
        h = R.uniform(2.6, 4.2)
        book(p + UP * y, norm(V(math.cos(a), 0, math.sin(a))), 10 - k * 0.8, h, 7 - k * 0.5, R.choice((RED, 0x3A6AB0, 0x4A8A5A, 0xE0A030, 0x8A4A9A)))
        y, a = y + h, a + R.uniform(-0.5, 0.5)
def sweets(p): jar(p, 5.4, R.uniform(15, 20), R.choice((0xFF7AB0, 0xFFD23F, 0x7BD06A, 0x6AB8F0, 0xE84A4A, 0xF0E0C0)), CREAM)
def tin(p):
    for k in range(R.randrange(1, 4)):
        P.lathe(p + UP * k * 7, [(5, 0), (5, 6.8), (4.6, 6.8), (4.6, 6.4), (0.05, 6.4)], [R.choice((RED, TEAL, BRASS, 0x4A6AC0)), STEEL, STEEL, STEEL], 22, 0.3)
        P.lathe(p + UP * k * 7, [(5.08, 2.0), (5.08, 4.8)], CREAM, 22, 0.7)
def cake(p):
    P.lathe(p, [(5, 0), (4.4, 0.6), (1.2, 1.6), (1.2, 7), (10, 8), (10.4, 8.8), (0.05, 8.8)], WHITE, 28, 0.15)
    P.lathe(p + UP * 8.8, [(8.4, 0), (8.4, 6.6), (7.6, 7.4), (0.05, 7.4)], [0x8A4A2E, 0xFF9CC4, 0xFF9CC4], 28, 0.5)
    for a in np.linspace(0, 6.28, 10, endpoint=False):
        P.lathe(p + UP * 16 + V(math.cos(a), 0, math.sin(a)) * 6.6, [(1.1, 0), (0.9, 0.9), (0.02, 1.9)], WHITE, 8, 0.6), P.lathe(p + UP * 17.5 + V(math.cos(a), 0, math.sin(a)) * 6.6, [(0.02, -0.5), (0.6, 0.1), (0.02, 0.8)], RED, 8, 0.2)
        P.lathe(p + V(math.cos(a), 0, math.sin(a)) * 8.4 + UP * 13.4, [(0.02, -2.8 - a % 1.5), (0.7, -1.6), (0.9, 1.2), (0.02, 1.6)], 0xFF9CC4, 8, 0.5)


def flour(p):
    P.lathe(p, [(8, 0), (6, 1.6), (3, 3.6), (0.05, 5)], 0xFFF8EC, 18, 1.0)
    P.tube([p + UP * 3 + ex * 2, p + UP * 6 + ex * 9, p + UP * 8.4 + ex * 15], [1.0, 0.7, 0.9], OAK, 10)


def buns(p):
    P.m.box(p + UP * 0.5, (11, 0.4, 7.5), 0x5A5E68, rough=0.35)
    for sg in (-1, 1):
        P.m.box(p + UP * 1.0 + ex * sg * 11, (0.4, 0.8, 7.9), 0x6A6E78, rough=0.35), P.m.box(p + UP * 1.0 + ez * sg * 7.5, (11, 0.8, 0.4), 0x6A6E78, rough=0.35)
    for i in range(4):
        for j in range(3):
            q = p + UP * 0.8 + ex * (i - 1.5) * 5.1 + ez * (j - 1) * 4.6
            P.lathe(q, [(2.0, 0), (2.4, 0.9), (1.9, 2.2), (0.9, 2.9), (0.02, 3.0)], [0xE0A050, 0xC87C34, 0xB06828, 0xB06828], 12, 0.45)


# back rows against the walls and front rows along the drop, big things first
big = (milk, bag, whiskpot, sweets, bag, tin, cake, books, sweets, milk, whiskpot, tin)
k = 0
for x in np.arange(X0 + 12, X1 - 8, 15.5):
    if abs(x - (bowl[0])) > 20:
        k += drop(x, Z1 - 11, 7.2, big[k % len(big)])
for z in np.arange(Z1 - 28, Z0 + 26, -15.5):
    k += drop(X1 - 10, z, 7.2, big[(k * 5 + 1) % len(big)])
for x in np.arange(X1 - 24, 88, -15.5):
    k += drop(x, Z0 + 10, 7.2, big[k % len(big)])
small = (eggs, butter, pins, cupcakes, flour, buns, eggs, cupcakes)
for (x0, x1, z0, z1), m in (((-170, 122, 97, 108), 60), ((-176, 190, 136, 146), 40), ((132, 142, -60, 90), 40), ((166, 184, -60, 100), 40), ((-110, 190, -148, -72), 90), ((26, 118, -60, 76), 120)):
    for _ in range(m):
        i = R.randrange(len(small))
        drop(R.uniform(x0, x1), R.uniform(z0, z1), (7.4, 9.6, 16, 7.6, 16, 12.5)[i % 6], small[i % 6])
for _ in range(500):                                                                                                                        # crumbs and sprinkles
    s_, sd = R.uniform(0, S['ruler'][0]), R.choice((-1, 1))
    if any(a - 6 < s_ < b + 6 for a, b in (loaf, oven)):
        continue
    o, t_, r_ = P.edge(s_, sd, R.uniform(1.8, 7))
    if X0 < o[0] < X1 and Z0 < o[2] < Z1:
        a = R.uniform(0, 3.14)
        o[1] = YT + 0.25
        d = V(math.cos(a), 0, math.sin(a)) * 0.55
        P.tube([o - d, o + d], 0.22, R.choice((0xFF4F7B, 0xFFD23F, 0x3FC8F0, 0x7BE06A, 0xB07CFF, 0xFFFFFF)), 6, 0.4)

# -- the loaf, cut into slices thick enough to drive through
def bread(k, y):
    out = [(-1, 1.4 + k, -0.15), (-1, 1.4 + k, 4.0)]
    for a in np.linspace(math.pi, 0, 17):
        x = math.copysign(max(abs(math.cos(a)), 1e-4) ** 0.5, math.cos(a))
        v = math.sin(a)
        out.append((x, (1.4 + k) * abs(x) + 2.4 * math.exp(-((v - 0.42) / 0.22) ** 2), 7.2 + (8.6 + y) * v ** 0.8))
    return out + [(1, 1.4 + k, 4.0), (1, 1.4 + k, -0.15)]
s_ = loaf[0]
k = 0
while s_ < loaf[1]:
    e = min(s_ + (7.4, 9, 6, 10.5)[k % 4], loaf[1])
    P.hollow((s_, e), bread(0, 0), bread(3.0, 3.0), CRUMB, [tint(CRUST, 0xE0A050, math.sin(i / 19 * math.pi) ** 2) for i in range(20)], CRUMB, rough=0.95)
    s_, k = e + 1.9, k + 1
for s_ in np.arange(loaf[0] + 8, loaf[1], 18):
    P.lamp(P.spot(s_)[0] + UP * 11, 0xFFD090, 900_000, 24)
for sd, s_ in ((-1, loaf[0] - 12), (1, loaf[0] - 9), (1, loaf[1] + 12)):                                                                      # a slice or two fallen over
    o, t, r = P.edge(s_, sd, 16)
    if c.fits(o, t, (9, 10)):
        o[1] = YT
        pts = [(-7, 0), (-7, 9), (-9, 11), (-8, 14.5), (-4, 16.4), (4, 16.4), (8, 14.5), (9, 11), (7, 9), (7, 0)]
        u_, v_ = r * sd, norm(UP * 0.25 + t * 1.0)
        nn = norm(np.cross(u_, v_))
        nn = nn if nn[1] > 0 else -nn
        for h, col, sg in ((2.0, CRUMB, 1),):
            f = [o + u_ * a + v_ * (b - 8) + nn * h + UP * 2 for a, b in pts]
            P.m.face(f if np.cross(f[1] - f[0], f[2] - f[1]) @ nn > 0 else f[::-1], col, 0.95)
        for (a0, b0), (a1, b1) in zip(pts, pts[1:] + pts[:1]):
            f = [o + u_ * a0 + v_ * (b0 - 8) + UP * 2, o + u_ * a1 + v_ * (b1 - 8) + UP * 2, o + u_ * a1 + v_ * (b1 - 8) + nn * 2 + UP * 2, o + u_ * a0 + v_ * (b0 - 8) + nn * 2 + UP * 2]
            m_ = o + UP * 3
            f = f if np.cross(f[1] - f[0], f[2] - f[0]) @ (f[0] - m_) > 0 else f[::-1]
            P.m.face(f, CRUST, 0.9)

# -- the bread oven, bricked into the corner
ov = lambda k, y: [(-1, 2.2 + k, -0.3), (-1, 2.2 + k, 5.5)] + [(math.copysign(max(abs(math.cos(a)), 1e-4), math.cos(a)), (2.2 + k) * abs(math.cos(a)), 5.5 + (9.5 + y) * math.sin(a)) for a in np.linspace(math.pi, 0, 13)] + [(1, 2.2 + k, 5.5), (1, 2.2 + k, -0.3)]
P.shell(oven, ov(0, 0), w=(0, 0, 1), col=0)
for s_, sg in ((oven[0], -1), (oven[1], 1)):
    q, t, r = P.spot(s_)
    a_, b_ = q - r * 27 - UP * 0.3 + t * sg * 0.2, q + r * 27 - UP * 0.3 + t * sg * 0.2
    f = [a_, b_, b_ + UP * 30, a_ + UP * 30] if sg < 0 else [b_, a_, a_ + UP * 30, b_ + UP * 30]
    P.wall(f, r, (0, 0, 1), (s_ - 10, s_ + 10), 2.2, lambda lat: 5.5 + 9.5 * np.sqrt(np.clip(1 - (lat / 12.8) ** 2, 0, 1)))
    ring = [q + t * sg * 0.9 + r * 13.2 * math.cos(a) + UP * (5.5 + 9.9 * math.sin(a)) for a in np.linspace(0, math.pi, 17)]
    for u, v in zip(ring, ring[1:]):
        P.beam(u, v, (1.5, 0.8), (0xE0BC90, 0xC89A70)[ring.index(u) % 2] if False else 0xE0BC90, up=t)
    P.m.box(q + UP * 20 + t * sg * 1.4, (17, 1.1, 1.4), 0x7A4E30, r, t)
    for k in range(-2, 3):                                                                                                                                # what is kept on the mantel
        o = q + UP * 21.1 + t * sg * 1.8 + r * k * 6.4
        P.lathe(o, [(1.5, 0), (1.7, 0.4), (1.6, 3.2), (1.1, 3.8), (1.2, 4.4)], (RED, CREAM, TEAL, BRASS, COPPER)[k + 2], 12, 0.3)
    P.lamp(q + UP * 9 + t * sg * -8, 0xFF7A2A, 4_000_000, 36)
idx = P.run(oven)
for sd in (-1, 1):                                                                                                                                            # its flanks and roof
    p_ = [P.edge(L.s[i], sd, 16.4)[0] * [1, 0, 1] for i in idx[::4]] + [P.edge(oven[1], sd, 16.4)[0] * [1, 0, 1]]
    for a, b in zip(p_, p_[1:]):
        f = [a + UP * (TOP - 0.3), b + UP * (TOP - 0.3), b + UP * (TOP + 29.7), a + UP * (TOP + 29.7)]
        m_ = np.cross(f[1] - f[0], f[2] - f[0]) @ (P.edge(L.s[idx[len(idx) // 2]], sd, 20)[0] - P.spot(L.s[idx[len(idx) // 2]])[0])
        P.stone(f if m_ > 0 else f[::-1], norm(b - a), (0, 0, 1))
rf = [[P.edge(L.s[i], sd, 17.4)[0] * [1, 0, 1] + UP * (TOP + 30) for sd in (-1, 1)] for i in list(idx[::4]) + [idx[-1]]]
for a, b in zip(rf, rf[1:]):
    m0, m1 = (a[0] + a[1]) / 2 + UP * 9, (b[0] + b[1]) / 2 + UP * 9
    for f in ([a[0], b[0], m1, m0], [m0, m1, b[1], a[1]]):
        P.m.face(f if np.cross(f[1] - f[0], f[2] - f[0])[1] > 0 else f[::-1], 0xC8AC88, 0.9)
q, t, r = P.spot(sum(oven) / 2)
P.block(q + UP * 62, (9, 32, 9), t, r, (0, 0, 1)), P.m.box(q + UP * 44, (11, 1.6, 11), 0xE0BC90, t, r)
for s_ in np.arange(oven[0] + 7, oven[1] - 5, 9.5):                                                                                                                      # loaves on the ledges, over the embers
    for sd in (-1, 1):
        o, t, r = P.edge(s_, sd, 0.9)
        P.lathe(o - UP * 0.2, [(1.5, 0), (1.1, 0.8), (0.03, 1.2)], (0xFF6A1C, 0xFFA030)[int(s_) % 2], 7, 1.1, GLOW)
        P.tube([o + t * 4 - r * sd * 0.2 - UP * 0.2, o + t * 4 - r * sd * 0.2 + UP * 0.5, o + t * 7 - r * sd * 0.2 + UP * 0.5], [0.5, 1.0, 0.7], 0x4A2E20, 8)
c.taken.append((q[[0, 2]], t[[0, 2]], r[[0, 2]], (oven[1] - oven[0]) / 2 + 2, 28))

# -- the hob, with everything on the go
hob = V(-66, YT, -108)
P.m.box(hob + UP * 0.05, (49, 0.12, 41), IRON, rough=0.3)
for x, z in ((-104, -135), (-72, -137), (-40, -137), (-44, -80), (-76, -78)):
    o = V(x, YT + 0.2, z)
    if not c.fits(o, ex, (9, 9)):
        continue
    P.lathe(o, [(8.6, 0), (8.6, 0.8), (7.6, 1.1), (3, 0.6), (0.05, 0.6)], 0x1E2026, 24, 0.4)
    for a in np.linspace(0, 6.28, 16, endpoint=False):
        P.lathe(o + V(math.cos(a), 0, math.sin(a)) * 5.4 + UP * 0.8, [(0.05, 0), (0.62, 0.7), (0.02, 2.1)], 0x4AB0FF, 6, 1.4, GLOW)
    for a in np.arange(4) * math.pi / 2:
        P.beam(o + V(math.cos(a), 0, math.sin(a)) * 3 + UP * 2.8, o + V(math.cos(a), 0, math.sin(a)) * 9 + UP * 2.8, 0.4, 0x16181C)
    P.lamp(o + UP * 3, 0x5AB0FF, 900_000, 22)
    if x == -72:
        kettle(o + UP * 3.2, 8.5, RED, 0.6)
    else:
        rr = 7.6
        P.lathe(o + UP * 3.2, [(rr * 0.95, 0), (rr, 0.6), (rr, 8), (rr * 0.95, 8), (rr * 0.92, 6.4), (0.05, 6.6)], [COPPER, COPPER, 0xE8946A, COPPER, (0xE8483A, 0xFFB43A, 0x7A4AA0)[int(-x) % 3]], 26, 0.25)
        for sg in (-1, 1):
            P.tube([o + ex * sg * rr + UP * 9.4 - ez * 1.6, o + ex * sg * (rr + 2) + UP * 9.6 - ez * 1.6, o + ex * sg * (rr + 2) + UP * 9.6 + ez * 1.6, o + ex * sg * rr + UP * 9.4 + ez * 1.6], 0.4, BRASS, 8, 0.3)
        for k_ in range(3):
            P.lathe(o + UP * (13 + k_ * 3.4) + ex * math.sin(k_ * 2) * 1.6, [(0.02, -1.4), (1.4 + 0.5 * k_, 0), (0.02, 1.6)], 0xDCE4EC, 8, 1.0)

# -- a ruler for a ramp, on a stack of cookery books, and the shelf that it leads to
ruler = (S['ruler'][0] + 24, S['shelf'][0] + 2)
YEL = 0xF2B838
P.slab(ruler, 1.1, YEL, 0xD89A28, 0.7)
for k, s_ in enumerate(np.arange(ruler[0] + 1, ruler[1], 2.4)):
    ln = 2.8 if k % 5 == 0 else 1.5
    for sd in (-1, 1):
        w = np.interp(s_ % L.len, L.s, L.hw)
        P.ribbon(np.array([s_, s_ + 0.34]), sd * w, sd * (w - ln), 0x3A2418, 0.85)
for s_ in (ruler[0] + 56, ruler[0] + 78, ruler[0] + 101, ruler[1] - 3):
    q, t, r = P.spot(s_)
    base = YT if q[0] > -112 and q[2] < -66 else 0.0
    if base == 0 and np.hypot(L.pos[P.run(on('floor', 40, 60))][:, 0] - q[0], L.pos[P.run(on('floor', 40, 60))][:, 2] - q[2]).min() < 28:
        continue
    y, k = base, 0
    while y < q[1] - 5.4:
        h = min(R.uniform(3.4, 5.2), q[1] - 4.4 - y)
        a = turned(r) + R.uniform(-0.16, 0.16)
        book(V(q[0], y, q[2]), norm(V(math.cos(a), 0, math.sin(a))), R.uniform(12.5, 14.5), h, R.uniform(8.6, 10), (RED, 0x3A6AB0, 0x4A8A5A, 0xE0A030, 0x8A4A9A, TEAL)[(k + int(s_)) % 6])
        y, k = y + h, k + 1
shelf = (S['shelf'][0] + 2, launch + 0.5)
P.slab(shelf, 1.8, 0xB47A44, 0x8A5A30, 1.2)
for s_ in np.arange(shelf[0] + 8, shelf[1] - 4, 22):                                                                                                                            # iron brackets, or chains where there is no wall
    q, t, r = P.spot(s_)
    if q[0] < -132:
        w_ = V(X0, q[1], q[2])
        P.beam(V(X0 + 0.6, q[1] - 2.4, q[2]), V(q[0] + 9, q[1] - 2.4, q[2]), 0.7, IRON), P.beam(V(X0 + 0.6, q[1] - 24, q[2]), V(X0 + 0.6, q[1] - 2, q[2]), 0.7, IRON)
        P.tube([V(X0 + 1, q[1] - 22, q[2]), V(X0 + 9, q[1] - 17, q[2]), V(q[0] - 2, q[1] - 8, q[2]), V(q[0] + 6, q[1] - 2.6, q[2])], 0.6, IRON, 8)
    else:
        for sd in (-1, 1):
            o = P.edge(s_, sd, 1.0)[0]
            P.tube([o - UP * 1.4, V(o[0], HIGH, o[2])], 0.3, BRASS, 6, 0.3)
            P.lathe(o - UP * 2.4, [(0.05, -0.8), (0.9, 0), (0.05, 0.8)], BRASS, 10, 0.3)
P.m.box(V(X0 + 6, 51.0, -4), (6, 0.8, 58), 0xB47A44)                                                                                                                                 # another behind it for the stores
k = 0
for z in np.arange(-54, 46, 11.5):
    p = V(X0 + 6, 51.8, z)
    if min(np.hypot(L.pos[P.run(shelf)][:, 0] - p[0], L.pos[P.run(shelf)][:, 2] - p[2])) > 16.2:
        jar(p, 4.8, R.uniform(13, 18), (0xFF7AB0, 0xFFD23F, 0x7BD06A, 0x6AB8F0, 0xE84A4A, 0xF0E0C0, 0xB07CFF)[k % 7], CREAM)
        k += 1
for x in np.arange(-64, 60, 21):                                                                                                                                                                 # pans in a row over the hob
    if -118 < x < -14:
        pan(V(x, 72, Z0 + 4), ez, 7.5 + 1.5 * math.sin(x), (COPPER, IRON, STEEL)[int(x) % 3])
P.beam(V(-116, 87, Z0 + 3), V(-8, 87, Z0 + 3), 0.6, BRASS)
for x, z, y in ((-10, 86, 84), (70, 12, 84), (30, 124, 84), (150, 6, 84), (-100, 124, 84), (-70, -70, 84), (96, -60, 84), (150, 100, 84), (-90, 0, 90)):
    lampshade(V(x, y, z), 10.0, (TEAL, RED)[int(x) % 2])

# -- the pastry table
P.lathe(V(70, TABLE - 0.1, 4), [(17, 0), (16, 1.0), (2.6, 2.4), (2.6, 4.0), (18, 5), (18.6, 6), (0.05, 6)], WHITE, 36, 0.15)
c.prop('cake', V(68, TABLE + 5.9, 4), 0.6, 1.15)
c.taken.append((np.array([70.0, 4.0]), np.array([1.0, 0]), np.array([0, 1.0]), 17, 17))
for _ in range(60):
    x, z = R.uniform(28, 116), R.uniform(-60, 74)
    if c.fits((x, 0, z), (1, 0, 0), (4.4, 4.4)):
        c.prop(R.choice(('ginger', 'cookies', 'cupcake0', 'cupcake1', 'gumdrops')), V(x, TABLE - 0.1, z), R.uniform(0, 6), 0.95)
for s_, d_, kd in ((land1 + 24, -4, 0), (land1 + 52, 5, 1), (land1 + 84, -5, 2), (land1 + 112, 4, 0), (land1 + 134, -4.5, 1)):                                                                  # shapes cut out of the dough
    pts = [(3.0 * (1 if j % 2 or kd == 1 else 0.48 if kd == 0 else 0.8) * math.cos(j * math.pi / (5 if kd == 0 else 8)), 3.0 * (1 if j % 2 or kd == 1 else 0.48 if kd == 0 else 0.8) * math.sin(j * math.pi / (5 if kd == 0 else 8))) for j in range(10 if kd == 0 else 16)]
    P.blot(s_, d_, pts, 0xC07A3C, 0.85)
# a chopping board leans from the table to the floor
board = (S['floor'][0] - 14, S['floor'][0] + 62)
P.slab(board, 1.5, OAK, WOOD, 0.8)
P.tube([P.edge(board[1] - 14, 1, 6)[0] * [1, 0, 1] + UP * 2.2, P.edge(board[1] + 14, 1, 12)[0] * [1, 0, 1] + UP * 2.2], 2.2, OAK, 16)
q, t, r = P.spot(board[0] + 34)
sack(q * [1, 0, 1], 9.5, q[1] - 6.4, yaw=0.4, mark=TEAL)

# ---- the cat -------------------------------------------------------------------------------------------------------------------------------
CAT = V(-58, 0, 16)
ch = np.array([10.0, 0, -21.0])


def cat(x, y, z):
    body_ = d_egg(x, y - 9.0, z, (25, 12.4, 19))
    haunch = d_egg(x + 13, y - 9, z - 7, (13, 11.5, 12))
    shoulder = d_egg(x - 13, y - 8.5, z + 7, (11, 10.5, 10))
    d = smin(smin(body_, haunch, 4), shoulder, 4)
    hx_, hy_, hz_ = x - 17, y - 8.4, z + 17
    hd = d_egg(hx_, hy_, hz_, (9.6, 8.2, 8.8))
    cheek = np.minimum(d_egg(hx_ - 2.8, hy_ + 2.2, hz_ + 6.6, (3.6, 2.8, 3.0)), d_egg(hx_ + 2.8, hy_ + 2.2, hz_ + 6.6, (3.6, 2.8, 3.0)))
    hd = smin(hd, cheek, 1.4)
    for sg in (-1, 1):
        ear = d_rod(hx_, hy_, hz_ * 1.5, (sg * 5.6, 5.4, 0), (sg * 7.4, 12.2, 0), 3.4, 0.5)
        hd = smin(hd, ear, 1.0)
    d = smin(d, hd, 2.2)
    paw = np.minimum(d_rod(x, y, z, (8, 2.4, -20), (4, 2.2, -29), 3.0, 3.0), d_rod(x, y, z, (24, 2.4, -20), (27, 2.2, -29), 3.0, 3.0))
    d = smin(d, paw, 1.6)
    tail = d_path(x, y, z, [(-24, 5, 8), (-33, 3.4, -4), (-30, 2.8, -19), (-17, 2.6, -28), (-5, 2.6, -29)], [4.6, 3.8, 3.4, 3.1, 2.6], 1.0)
    return np.maximum(smin(d, tail, 2.4), -y)


def fur(p, n):
    x, y, z = p.T
    v = np.sin(x * 0.62 + 1.4 * np.sin(z * 0.22) + 0.8 * fbm(x, y, z, 0.2, 2, 3)) + 0.25
    out = mix(rgb(0xF0953A), rgb(0xC4621E), (smooth(0.35, 0.75, v) * smooth(3, 8, y))[:, None])
    hd = np.hypot(np.hypot(x - 17, y - 8.4), z + 17) < 11.5
    stripes = smooth(0.3, 0.7, np.sin((x - 17) * 1.5) * (y > 13)) * hd
    out = np.where(hd[:, None], mix(rgb(0xF0953A), rgb(0xC4621E), stripes[:, None]), out)
    white = ((y < 7.6) & (z < -21.5) & (np.abs(x - 17) < 6.4)) | ((z < -26) & (y < 6)) | (np.hypot(x + 5, z + 29) < 7) & (y < 7)
    out[white] = rgb(0xFFF4E4)
    out[(np.hypot(x - 17, (y - 7.6) * 1.2) < 1.15) & (z < -24)] = rgb(0xE87A80)
    return out


cy_ = -0.35
P.sculpt(CAT, (-42, 0, -36), (40, 26, 24), cat, fur, cy_, 0.7, 0.95)
ca, sa = math.cos(cy_), math.sin(cy_)
cw = lambda x, y, z: CAT + V(x * ca + z * sa, y, z * ca - x * sa)
for sg in (-1, 1):                                                                                                                                                     # one eye open
    if sg > 0:
        P.sculpt(cw(17 + sg * 3.9, 10.4, -24.6), (-3, -3, -3), (3, 3, 3), lambda x, y, z: d_egg(x, y, z, (1.9, 1.35, 1.0)), lambda p, n: np.where((np.abs(p[:, 0]) < 0.36)[:, None], rgb(0x101008), rgb(0xC8F040)), cy_, 0.25, 1.0, GLOW)
    else:
        P.tube([cw(17 + sg * 3.9 + a, 10.0 - 0.6 * math.cos(a), -25.3 + 0.12 * a * a) for a in np.linspace(-1.9, 1.9, 7)], 0.26, 0x5A2A14, 6)
    for k in range(3):
        P.tube([cw(17 + sg * 4.5, 6.4 + 0.3 * k, -25.4), cw(17 + sg * 10, 6.6 + 1.3 * k, -27), cw(17 + sg * 14, 6 + 2.0 * k, -26.6)], [0.13, 0.1, 0.03], WHITE, 5)
P.lathe(CAT + V(0, 0.0, 2), [(37, -0.05), (37, 0.5), (34, 0.7), (0.05, 0.7)], [RED, CREAM, RED], 40, 0.95)
c.taken.append((CAT[[0, 2]], np.array([1.0, 0]), np.array([0, 1.0]), 36, 32))
for x, z, rr, col in ((-6, 44, 6.4, 0x4AA8E0), (8, 4, 7.0, RED)):                                                                                                                              # its bowls, and its ball of wool
    P.lathe(V(x, -0.1, z), [(rr * 1.1, 0), (rr, 3.6), (rr * 0.86, 3.6), (rr * 0.8, 2.4), (0.05, 2.5)], [col, WHITE, WHITE, WHITE], 26, 0.25)
P.sculpt(V(-118, 5.4, 62), (-7, -7, -7), (7, 7, 7), lambda x, y, z: d_ball(x, y, z, 5.6) + 0.25 * np.sin(x * 3 + y * 2.4) * np.sin(z * 2 - y), 0xE85A9A, 0, 0.45, 0.95)
P.tube([V(-118 + 6 * math.sin(k * 0.7) + k * 2.4, 0.3, 66 + 5 * math.cos(k * 0.9)) for k in range(12)], 0.32, 0xE85A9A, 6)
for x, z in ((-150, 74), (-166, 60)):
    sack(V(x, 0, z), 11, 26, yaw=x)
P.m.box(V(-30, 0.2, -6), (0.1, 0.1, 0.1), RED)

# ---- inside the wall ---------------------------------------------------------------------------------------------------------------------------
inner = (wall_[0] + 1, wall_[1] - 1)
LATH, STUD = 0x9A7048, 0x7E5636
P.shell(inner, [(-1, 2.6, -0.4), (-1, 2.6, 15.0), (1, 2.6, 15.0), (1, 2.6, -0.4)], col=[0x6E4E3A, 0x4E382E, 0x6E4E3A])
P.slab((wall_[0] + 20, wall_[1] - 2), 1.2, STUD)
for k, s_ in enumerate(np.arange(inner[0] + 4, inner[1], 8.6)):                                                                                                                      # studs, laths and plaster squeezed between them
    ps = [P.edge(s_, sd, 2.0)[0] for sd in (-1, 1)]
    for p_, sd in zip(ps, (-1, 1)):
        P.beam(p_ - UP, p_ + UP * 15, (0.9, 0.7), STUD, up=P.spot(s_)[1])
    P.beam(ps[0] + UP * 14.2, ps[1] + UP * 14.2, (0.9, 0.7), STUD)
for y in np.arange(1.6, 14, 1.7):
    for sd in (-1, 1):
        for s_ in np.arange(inner[0], inner[1] - 9, 8.6):
            if R.random() < 0.84:
                P.beam(P.edge(s_, sd, 2.4)[0] + UP * (y + R.uniform(-0.1, 0.1)), P.edge(s_ + 8.6, sd, 2.4)[0] + UP * (y + R.uniform(-0.1, 0.1)), (0.14, 0.62), tint(LATH, 0xC89868, R.random()))
for sd, y, col, rr in ((-1, 12.4, COPPER, 0.62), (-1, 10.8, COPPER, 0.44), (1, 12.8, STEEL, 0.5)):
    P.tube([P.edge(s_, sd, 1.0)[0] + UP * y for s_ in np.arange(inner[0], inner[1], 4)], rr, col, 10, 0.3)
bulbs = (0xFF5A5A, 0xFFC83A, 0x5AE07A, 0x5AB8FF, 0xFF7AD0)
for k, s_ in enumerate(np.arange(inner[0] + 4, inner[1] - 9, 8.6)):                                                                                                                                       # somebody's fairy lights
    for sd in (-1, 1):
        P.string(P.edge(s_, sd, 1.0)[0] + UP * 9.6, P.edge(s_ + 8.6, sd, 1.0)[0] + UP * 9.6, 1.5, 5, bulbs, 0.34)
    if k % 2:
        P.lamp(P.spot(s_)[0] + UP * 9, bulbs[k // 2 % 5], 1_500_000, 26)
CHEESE = 0xFFC83A


def cheese(p, yaw, k=1.0):
    d, e = V(math.cos(yaw), 0, math.sin(yaw)), V(-math.sin(yaw), 0, math.cos(yaw))
    a, b, t_ = p + d * -3 * k + e * 3 * k, p + d * -3 * k - e * 3 * k, p + d * 6 * k
    h = UP * 4.2 * k
    P.m.face([a + h, t_ + h, b + h] if np.cross(t_ - a, b - a)[1] > 0 else [b + h, t_ + h, a + h], CHEESE, 0.6)
    for u, v in ((a, t_), (t_, b), (b, a)):
        f = [u, v, v + h, u + h]
        m_ = (a + b + t_) / 3
        P.m.face(f if np.cross(f[1] - f[0], f[2] - f[0]) @ (u + v - 2 * m_) > 0 else f[::-1], 0xF4B428, 0.6)
    for u in (0.2, 0.55):
        q_ = mix(b, t_, u) + UP * 2 * k
        nn = norm(np.cross(t_ - b, UP))
        nn = nn if nn @ (b - a) > 0 else -nn
        P.lathe(q_, [(0.05, -0.8 * k), (0.8 * k, 0), (0.05, 0.8 * k)], 0xC88410, 10)


def mouse(p, yaw, col=0x9A8E96, k=1.0, vest=RED):
    f = lambda x, y, z: np.minimum(smin(smin(d_egg(x, y - 2.0, z, (1.5, 2.0, 1.4)), d_egg(x, y - 4.7, z - 0.3, (1.35, 1.2, 1.45)), 0.5), d_rod(x, y, z, (0, 4.5, 1.2), (0, 4.3, 2.2), 0.7, 0.25), 0.4), np.minimum(d_drum(np.abs(x) - 1.35, z + 0.2, y - 6.0, 1.0, 0.18, 0.1), d_rod(np.abs(x), y, z, (1.2, 2.8, 0.4), (1.7, 1.9, 1.5), 0.42, 0.36)))
    def hue(q, n):
        out = np.tile(rgb(col), (len(q), 1))
        out[(q[:, 1] < 3.4) & (q[:, 1] > 0.9) & (np.abs(q[:, 0]) < 1.6)] = rgb(vest)
        out[(q[:, 1] > 5.4) & (np.hypot(np.abs(q[:, 0]) - 1.35, q[:, 1] - 6.0) < 0.68) & (n[:, 2] > 0.5)] = rgb(0xF0A8B0)
        out[(q[:, 2] > 2.1)] = rgb(0xF08090)
        out[(np.hypot(np.abs(q[:, 0]) - 0.62, q[:, 1] - 5.0) < 0.27) & (q[:, 2] > 1.0)] = rgb(0x181418)
        return out
    P.sculpt(p, (-3, -0.2, -2.6), (3, 7.6, 3), f, hue, yaw, 0.17, 0.9, scale=k)


for s_, sd in ((wall_[0] - 9, -1), (L.len - 72, -1), (L.len - 66, 1), (S['pastry'][0] + 46, 1), (S['oven'][0] + 14, 1), (L.len + 78, -1), (S['mouse'][0] - 30, 1), (S['mouse'][0] - 25, 1)):                                                                 # mice come out to watch
    o, t, r = P.edge(s_, sd, 3.2)
    base = 0 if o[1] < 9 else TABLE - 0.1 if abs(o[1] - TABLE) < 3 else YT
    o[1] = base
    mouse(o, turned(-(-r * sd)), R.choice((0x9A8E96, 0xC8A888, 0xF0E8E0)), 1.0, R.choice((RED, TEAL, BRASS)))
    cheese(o + t * 6, R.uniform(0, 6), 0.8)
for s_, sg in ((wall_[0] - 0.6, -1), (wall_[1] + 0.6, 1)):                                                                                                                                                                    # the two holes, each with a painted frame
    q, t, r = P.spot(s_)
    q = V(X0 + 1.2, q[1], q[2])
    r_ = ez * (1 if r[2] > 0 else -1)
    ring = [q + r_ * 14.4 * math.cos(a) + UP * (5.6 + 10.6 * math.sin(a)) for a in np.linspace(0, math.pi, 19)]
    P.tube([ring[0] - UP * 5.6] + ring + [ring[-1] - UP * 5.6], 1.2, CREAM, 10, 0.6)
    P.lamp(q + ex * 6 + UP * 12, 0xFFC880, 2_000_000, 30)

# ---- what there is to do -------------------------------------------------------------------------------------------------------------------------------
P.boxes(S['worktop'][0] + 96, -5.6, -1.9, 1.9, 5.6)
P.boxes(loaf[1] + 18, -5, 0, 5)
P.boxes(S['ruler'][0] + 40, -4.8, 0, 4.8)
P.boxes(S['shelf'][0] + 60, -4.8, 0, 4.8)
P.boxes(land1 + 66, -5.4, 0, 5.4)
P.boxes(S['mouse'][0] - 10, -5, 0, 5)
P.boxes(L.len - 84, -5, 0, 5)
P.pads((L.len + 60, 4.8), (loaf[0] + 30, 0), (oven[0] + 20, -4), (S['ruler'][0] + 70, 0), (S['shelf'][0] + 30, 4.4), (launch - 50, 0), (land1 + 30, 4.8), (S['floor'][0] + 30, 0), (wall_[0] + 44, 0), (wall_[0] + 104, 0), (L.len - 112, 0))
P.kick(L.len - 100, 4.6, 2.4), P.kick(land1 + 98, -4.8), P.kick(S['floor'][0] + 70, 4.8), P.kick(L.len + 118, -4.6)
P.zone('belt', (oven[0] + 34, oven[0] + 84), (0.0, 1.0), 9.0), P.zone('belt', (oven[0] + 34, oven[0] + 84), (-1.0, 0.0), -6.0)
P.machine('cross', land1 + 122, 0, 7.0, 0.0), P.machine('cross', land1 + 138, 0, 7.0, 0.45)
P.machine('flame', S['ruler'][0] + 16, 5, 3.6, 0.0, 2.6), P.machine('flame', S['ruler'][0] + 22, -5, 3.6, 0.5, 2.6)
P.machine('stomp', loaf[1] + 52, 0, 5.0, 0.3) if False else None
c.mark('mover', L.len + 112, 0.6, 0.7), c.mark('mover', S['floor'][0] + 86, 0.6, 0.8)
P.save()
