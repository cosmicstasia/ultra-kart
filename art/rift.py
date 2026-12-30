"""Obsidian Rift: a titan's arms, being made again. Over the fire along the blade of a sword, through a helmet, down into
a geode, round the bowl of a shield, and one long leap down the rift to the forge that made them all.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from place import *

np.seterr(over='ignore')
Z = 0.9
P = Place('rift', [
    #  x     z     y    half  left   right
    (-20,   156, 38.0,  9.8,  11.2, 11.2, 'gate'),
    (50,    156, 38.0,  9.8,  11.2, 11.2),
    (120,   154, 38.0,  9.4,  10.6, 10.6),
    (170,   146, 38.2,  9.2,  10.4, 10.4),
    (200,   120, 39.0,  9.2,  10.4, 10.4),
    (206,    78, 40.0,  9.2,  10.4, 10.4, 'sword'),
    (206,    30, 41.6,  9.2,  10.4, 10.4),
    (206,   -20, 43.2,  9.2,  10.4, 10.4),
    (206,   -72, 45.0,  9.2,  10.4, 10.4),
    (204,  -104, 46.0,  9.2,  10.4, 10.4, 'helm'),
    (184,  -144, 46.0,  9.2,  10.4, 10.4),
    (142,  -162, 46.0,  9.2,  10.4, 10.4),
    (92,   -164, 46.0,  9.2,  10.4, 10.4),
    (44,   -164, 45.0,  9.2,  10.4, 10.4, 'geode'),
    (-4,   -152, 42.0,  9.2,  10.4, 10.4),
    (-50,  -156, 41.0,  9.2,  10.4, 10.4),
    (-96,  -160, 43.0,  9.2,  10.4, 10.4),
    (-140, -150, 45.0,  9.6,  10.8, 10.8, 'shield'),
    (-178, -122, 45.0,  9.6,  10.8, 10.8),
    (-192,  -82, 45.0,  9.6,  10.8, 10.8),
    (-178,  -42, 45.0,  9.6,  10.8, 10.8),
    (-140,  -16, 45.0,  9.2,  10.4, 10.4),
    (-92,   -10, 46.0,  9.2,  10.4, 10.4),
    (-60,    -8, 46.0,  9.2,  10.4, 10.4),
    (0,      -6, 34.0,  9.2,  10.4, 10.4),
    (48,     -6, 25.0,  9.8,  11.2, 11.2, 'forge'),
    (90,     -8, 24.0,  9.8,  11.2, 11.2),
    (128,    -4, 25.0,  9.2,  10.4, 10.4),
    (162,    18, 28.0,  9.2,  10.4, 10.4),
    (164,    56, 32.0,  9.2,  10.4, 10.4),
    (134,    84, 36.0,  9.2,  10.4, 10.4, 'shards'),
    (92,     80, 38.0,  9.2,  10.4, 10.4),
    (46,     96, 38.0,  9.2,  10.4, 10.4),
    (0,     100, 37.0,  9.2,  10.4, 10.4),
    (-44,    82, 36.0,  9.2,  10.4, 10.4),
    (-90,    78, 36.0,  9.4,  10.6, 10.6, 'cauldron'),
    (-128,   92, 36.4,  9.4,  10.6, 10.6),
    (-142,  122, 37.0,  9.4,  10.6, 10.6),
    (-124,  150, 37.6,  9.6,  11.,  11.),
    (-80,   156, 38.0,  9.8,  11.2, 11.2),
], ['volcano'], seed=17, zoom=Z)
L, S, c, R, on = P.L, P.S, P.c, P.R, P.on
V = lambda x, y, z: np.array([x, y, z], float)
ex, ez = V(1, 0, 0), V(0, 0, 1)
GLASS, SHEEN, STEEL, BRIGHT, IRON, GOLD, EMBER, HOT, VIOLET, PINK, ROCK_, RED, LEATHER = 0x14121E, 0x6A78B8, 0x8A94B0, 0xC4CCE0, 0x3A3448, 0xE8A83A, 0xFF5A1C, 0xFFB43A, 0xA050FF, 0xFF6AD8, 0x5A4C70, 0xC8303A, 0x6E3A3E
P.flat(on('gate', -40, 10))
blade = (S['sword'][0] - 34, S['helm'][0] - 6)
P.deck(blade)
launch, land1 = S['forge'][0] - 104, S['forge'][0] - 4
P.flight(launch, land1, ((0.24, 4, 1.2), (0.5, -4, 1.8), (0.76, 2, 1.0)))
bowl = (S['shield'][0] + 2, S['shield'][0] + 176)
k_ = P.run(bowl)
L.bank[k_] *= 1 + 1.2 * np.minimum(1, np.minimum((L.s[k_] - bowl[0]) / 20, (bowl[1] - L.s[k_]) / 20))
P.deck(bowl)
cave = (S['geode'][0] + 4, S['shield'][0] - 26)
P.tunnel(cave, lambda i, lat: 15 - 0.05 * np.asarray(lat) ** 2 * 0.6, 0.42, 2.6, 14)
P.camber((cave[0] + 14, cave[1] - 14), 2.4, 2.0, 24)
jump_ = S['shards'][0] + 118
P.jump(jump_, 15)
hall = (S['forge'][0] + 8, S['forge'][0] + 72)
P.indoor(hall, 0.7, 14)

# ---- the land -----------------------------------------------------------------------------------------------


def within(x, z):
    """How far inside the rift, in metres."""
    n = 26 * (fbm(x, 0, z, 0.016, 3, 4) - 0.5)
    zn = np.interp(x, [-600, -110, -40, 60, 200, 330, 900], [-60, -60, -108, -112, -84, -96, -170]) * Z
    zs = np.interp(x, [-600, -110, -40, 60, 200, 330, 900], [30, 30, 58, 60, 76, 90, 160]) * Z
    return np.minimum(np.minimum(z - zn, zs - z), x + 82 * Z) + n


def height0(x, z):
    d = within(x, z)
    v = fbm(x, 0, z, 0.02, 4, 7) - 0.45
    top = np.where(z < -20, 43.0, 35.5) + 13 * v
    # Down in steps, as cooled rock breaks
    return np.interp(d, [-3, 0, 3, 11, 13, 22, 24, 34, 36], [0, -2, -14, -16, -26, -28, -37, -39, -53]) + top


ground = P.settle(height0, 20, 3, low=0.25, skip=[(jump_ - 2, jump_ + 17)])


def height(x, z):
    y = ground(x, z)
    q, t, r = P.spot(jump_ + 7.5)                                                                               # a crack that the road jumps
    u, v = (x - q[0]) * t[0] + (z - q[2]) * t[2], (x - q[0]) * r[0] + (z - q[2]) * r[2]
    y = np.where((np.abs(u + 2 * np.sin(v * 0.2)) < 5.4 + 0.02 * np.abs(v)) & (v < 24) & (v > -24) | (np.abs(u) < 7 + 0.1 * v) & (v >= 0) & (v < 90), np.minimum(y, -4), y)
    for a, b in ((bowl[0] - 2, bowl[1] + 2),):                                                                    # room for the shield
        o = SH
        y = np.where(np.hypot(x - o[0], z - o[2]) < 66, np.minimum(y, o[1] - 10), y)
    a, b = P.spot(launch)[0], P.spot(land1)[0]
    e = b - a
    u = ((np.asarray(x) - a[0]) * e[0] + (np.asarray(z) - a[2]) * e[2]) / (e[0] ** 2 + e[2] ** 2)
    return np.where((u > 0.02) & (u < 0.94) & (np.abs(z - a[2]) < 40), np.minimum(y, -4), y)


_p = L.pos[P.run((bowl[0] + 36, bowl[1] - 52))][:, [0, 2]]                                                          # the circle its road runs on
_m = np.linalg.lstsq(np.c_[2 * _p, np.ones(len(_p))], (_p ** 2).sum(1), rcond=None)[0]
SH = V(_m[0], 45.0, _m[1])                                                                                          # the middle of the shield
RR = math.sqrt(_m[2] + _m[0] ** 2 + _m[1] ** 2)
g = P.land((-270, -8, -250), (290, 104, 230), height)
for s_ in np.arange(cave[0] + 12, cave[1] - 4, 20):
    q, t, r = P.spot(s_)
    P.crag((q[0], q[2]), (29, 25), q[1] + 24 + 5 * math.sin(s_), rough=1.2, seed=int(s_) % 90, flare=0.28, foot=30)
P.roads(slope=1.6, side=1.6, open_=0.4, cliffs=0.8)


def weigh(p, n, shade):
    x, y, z = p.T
    ash, _, rock, _ = P.wild(p, n, shade, (99, 100), (0.8, 0.6))
    v = fbm(x, y, z, 0.03, 3, 9)
    crack = smooth(5, 0.5, y + 8 * (v - 0.5))
    vein = smooth(0.03, 0.012, np.abs(fbm(x, y, z, 0.022, 3, 21) - 0.5)) * smooth(0.9, 0.99, n[:, 1]) * smooth(3, 9, P.lane(p, 12, 1) * 0 + 9)
    pale = smooth(0.5, 0.62, v) * (1 - rock)
    lava = np.clip(crack + 0.0 * vein, 0, 1)
    return ash * (1 - pale) * (1 - lava), pale * (1 - lava), rock * (1 - lava), lava


P.skin(weigh, 0.07)


def far(x, z):
    away = np.maximum(np.maximum(-270 - x, x - 290), np.maximum(-250 - z, z - 230))
    r_ = 1 - np.abs(2 * fbm(x, 0, z, 0.006, 4, 40) - 1)
    return height0(x, z) + smooth(0, 300, away) * smooth(20, -40, within(x, z)) * 190 * np.maximum(r_ - 0.45, 0)


P.hills(far, (-1000, -950, 1050, 950), 14, weigh)

# ---- the road ------------------------------------------------------------------------------------------------
P.lay((1, blade, 2), (1, bowl, 2), (2, (cave[0] + 6, cave[1] - 6), 8), (1, (hall[0] - 6, hall[1] + 4), 3), (1, (launch - 26, launch), 3), soft=3)
P.walls()
wall_ = [(-0.4, 0.75, 0.5, 0x4E4266), (0.75, 1.0, 0.62, 0x7A6A98)]
spikes = (6, 1.7, 0.42, GLASS, EMBER)
P.fence((cave[1] + 4, bowl[0]), 0, wall_, spikes), P.fence((bowl[1], launch - 1), 0, wall_, spikes), P.fence((land1, hall[0] - 4), 0, wall_, spikes)
P.fence((hall[1] + 2, jump_ - 1), 0, wall_, spikes), P.fence((jump_ + 16, L.len + blade[0] - 1), 0, wall_, spikes), P.fence((blade[1] + 1, cave[0] - 2), 0, wall_, spikes)
P.fence(blade, 0, [(0.0, 0.5, 0.25, STEEL, 0, 0.3), (0.5, 0.75, 0.35, GOLD, 0, 0.3)], (8, 1.0, 0.3, GOLD))
P.curb((RED, 0xF0E4F4), skip=(blade, bowl, (cave[0] - 6, cave[1] + 4), (launch - 24, land1 + 8), (hall[0] - 4, hall[1])))
for sp in (on('gate', -90, 0), (S['gate'][1], blade[0] - 3), (blade[1] + 6, cave[0] - 10), (hall[1] + 10, jump_ - 16), (jump_ + 26, L.len - 92)):
    P.sides(sp, 0.7, 0.24, HOT, 0.75)
P.keep(3, 0.5)
P.sky((launch - 4, land1 + 14)), P.sky(blade, 19, 4), P.sky(bowl, 22, 4), P.sky(hall, 40, 5)


def ball(p, r, cols, sides=18, code=0, rough=0.4):
    a = np.linspace(-math.pi / 2, math.pi / 2, len(cols) + 1)
    P.lathe(p, [(max(r * math.cos(v), 0.01), r * math.sin(v)) for v in a], list(cols), sides, rough, code)


def shard(base, tip, r, col=GLASS, edge=SHEEN, sides=6, glow=0.0, twist=0.0):
    """A blade of black glass, flat-faced, that catches the light along some of them."""
    base, tip = np.asarray(base, float), np.asarray(tip, float)
    d = tip - base
    f = norm(d)
    u = norm(np.cross(f, V(0.3, 0.1, 1)))
    v = np.cross(f, u)
    a = np.arange(sides) * 2 * math.pi / sides + twist
    k = [1 + 0.35 * math.sin(j * 2.4 + twist * 3 + base[0]) for j in range(sides)]
    rings = [[base + d * h + (u * math.cos(b) + v * math.sin(b)) * r * w * m for b, m in zip(a, k)] for h, w in ((0, 0.8), (0.3, 1.0), (0.72, 0.72))]
    for j in range(sides):
        j2 = (j + 1) % sides
        cl = tint(col, edge, (0.05, 0.5, 0.15, 0.8, 0.25, 0.6)[j % 6])
        for A, B in zip(rings, rings[1:]):
            P.m.face([A[j], A[j2], B[j2], B[j]], cl, 0.12 if not glow else glow, GLOW if glow else 0)
        P.m.face([rings[2][j], rings[2][j2], tip], tint(cl, edge, 0.35), 0.12 if not glow else glow, GLOW if glow else 0)


def cluster(p, up, size, n, col, edge, glow=0.0, spread=0.5):
    """Crystals, growing out of one spot."""
    up = norm(np.asarray(up, float))
    for k in range(n):
        d = norm(up + V(R.gauss(0, 1), R.gauss(0, 1), R.gauss(0, 1)) * spread * (0.2 if k == 0 else 1) * 0.6)
        h = size * (1 if k == 0 else R.uniform(0.35, 0.8))
        shard(p - d * h * 0.15 + V(R.gauss(0, 1), 0, R.gauss(0, 1)) * size * 0.1 * (k > 0), p + d * h, h * R.uniform(0.12, 0.17), col, edge, 6, glow, R.uniform(0, 6))


# ---- the gate and the start: the titan's spears --------------------------------------------------------------------
def spear(p, h, lean, col=RED, k=0):
    t_ = p + UP * h + lean
    P.tube([p - UP * 2, t_], 0.55, 0x5A3A34, 8, 0.6)
    for u in (0.12, 0.5, 0.86):
        q = mix(p, t_, u)
        P.lathe(q, [(0.6, -0.7), (0.9, 0), (0.6, 0.7)], GOLD, 10, 0.3)
    f = norm(t_ - p)
    side = norm(np.cross(f, ez))
    for z_, cl in ((0.55, STEEL), (-0.55, STEEL)):
        a, b, d, e = t_ - f * 1, t_ + f * 2.5 + side * 2.1, t_ + f * 10, t_ + f * 2.5 - side * 2.1
        m = t_ + f * 3 + ez * z_
        for g_ in ((a, b, m), (b, d, m), (d, e, m), (e, a, m)):
            n = np.cross(g_[1] - g_[0], g_[2] - g_[0])
            P.m.face(g_ if n @ (ez * z_) > 0 else g_[::-1], BRIGHT if n[0] * z_ > 0 else STEEL, 0.2)
    o = mix(p, t_, 0.82)                                                                                       # a banner
    return o


for k, s_ in enumerate(np.arange(L.len - 84, L.len + 112, 28)):
    for sd in (-1, 1):
        o, t, r = P.edge(s_, sd, 2.8)
        q = V(o[0], P.y(o[0], o[2]), o[2])
        P.lathe(q, [(2.6, -3), (2.2, 1.2), (1.5, 1.4), (1.3, 3.0), (0.8, 3.2)], [ROCK_, GOLD, IRON, IRON], 8, 0.5)
        a = spear(q + UP * 1, 21, V(0, 0, 0))
        n = 8
        x = -r * sd
        for i in range(n):                                                                                      # cloth hanging from an arm towards the road
            f = lambda u, w: a - UP * (u * 10.5 + (abs(w - 0.5) * -2.4 + 1.2 if u >= 1 else 0)) + x * (0.7 + w * 4.0) + t * 0.45 * math.sin(u * 5 + k + w * 2) * u
            for j in range(4):
                g_ = [f(i / n, j / 4), f((i + 1) / n, j / 4), f((i + 1) / n, (j + 1) / 4), f(i / n, (j + 1) / 4)]
                cl = GOLD if i in (0, n - 1) else (RED, 0x5A2A8E)[k % 2]
                P.m.face(g_, cl, 0.9), P.m.face(g_[::-1], cl, 0.9)
        P.beam(a + UP * 0.1, a + x * 5.0 + UP * 0.1, 0.16, GOLD, 0.3)
        for sg in (-1, 1):
            m = a - UP * 4.6 + x * 2.7 + t * sg * 0.55
            P.m.face([m + UP * 1.6, m - x * 1.1, m - UP * 1.6, m + x * 1.1][::sg if sg > 0 else -1], HOT, 0.4, GLOW)
q, t, r = P.spot(26)
wide = 11.2
for sd in (-1, 1):                                                                                                # two great shards that meet over the line
    b = q + r * sd * (wide + 7) - UP * 4
    shard(b, q - r * sd * 3.5 + UP * 27, 5.4, twist=sd)
    for j in range(7):
        p = b + r * sd * R.uniform(-2, 7) + t * R.uniform(-7, 7)
        shard(p - UP * 3, p + UP * R.uniform(5, 15) + r * sd * R.uniform(0, 5), R.uniform(1.2, 2.2), twist=j)
for sd in (-1, 1):
    for k in range(3):
        cluster(P.edge(26 + (k - 1) * 9, sd, 3.0)[0] - UP * 1, UP + r * sd * 0.4, R.uniform(3, 5), 5, 0x6A20C8, PINK, 0.3)
P.lamp(q + UP * 14, 0xC090FF, 4e6, 46)
for s_, sd in ((L.len - 46, 1), (L.len - 26, 1), (L.len - 6, 1), (L.len - 38, -1), (L.len - 14, -1), (52, 1), (66, -1)):
    o, t, r = P.edge(s_, sd, 6.4)
    P.m.box(o + r * sd * 2 - UP * 1.4, (8.4, 1.2, 4.6), ROCK_, t, r, 0.7)
    P.crowd(o, t, -r * sd, 7.8, 4, (0x5E3A44, 0x3E2830), (RED, HOT, 0x8A5AE8, 0x4AB0E0, PINK))

# ---- the sword -----------------------------------------------------------------------------------------------------
P.slab((blade[0], S['sword'][0] - 2), 3.0, LEATHER, 0x4A2428, 0.6)
for s_ in np.arange(blade[0] + 2, S['sword'][0] - 6, 3.4):                                                       # cord round the grip
    q, t, r = P.spot(s_)
    P.tube([q + r * u * 11.4 - UP * v for u, v in ((-1, 0.2), (-1.06, 1.8), (-0.85, 3.6), (0, 4.4), (0.85, 3.6), (1.06, 1.8), (1, 0.2))], 0.55, GOLD if int(s_ / 3.4) % 3 == 0 else 0x8A4A44, 6, 0.6)
q, t, r = P.spot(blade[0] - 6)                                                                                     # the pommel, a red stone in a gold ring
o = q - UP * 5.5 - t * 3
P.lathe(o, [(3, -7), (11, -5), (14, 0), (14, 3.6), (12.6, 4.4)], [GOLD, 0xB8802A, GOLD, HOT], 24, 0.3)
span = (S['sword'][0] + 2, blade[1])                                                                             # the blade: a flat diamond with a groove down the middle
n = 40
rows = []
for k in range(n + 1):
    s_ = mix(span[0], span[1], k / n)
    q, t, r = P.spot(s_)
    w = 17.5 - 1.0 * k / n
    rows.append([q + r * a * w + UP * b for a, b in ((-0.72, -0.1), (-0.76, 0.05), (-1, -1.3), (-0.72, -2.6), (-0.2, -4.2), (0.2, -4.2), (0.72, -2.6), (1, -1.3), (0.76, 0.05), (0.72, -0.1))])
cols = [STEEL, BRIGHT, BRIGHT, STEEL, EMBER, STEEL, BRIGHT, BRIGHT, STEEL]
for A, B in zip(rows, rows[1:]):
    for j in range(9):
        P.m.face([A[j], A[j + 1], B[j + 1], B[j]][::-1], cols[j], 0.5 if j == 4 else 0.18, GLOW if j == 4 else 0)
tip0 = rows[-1]
q, t, r = P.spot(span[1])
end = q + t * 12 - UP * 3
for j in range(9):
    P.m.face([tip0[j], tip0[j + 1], end][::-1], cols[j], 0.2)
q, t, r = P.spot(S['sword'][0] - 1)                                                                                  # the guard: two horns sweeping up either side
P.tube([q - r * 12 - UP * 3.2, q + r * 12 - UP * 3.2], 2.4, GOLD, 12, 0.3)
for sd in (-1, 1):
    pts = [q + r * sd * a + UP * b + t * d for a, b, d in ((11.4, -3.0, 0), (18, -2.4, 0), (24, 0.5, 1), (30, 6, 3), (32.5, 13, 6), (31, 18, 9))]
    P.tube(pts, [2.6, 3.4, 3.0, 2.5, 1.9, 0.5], GOLD, 14, 0.28)
    for a, w in ((1, 3.7), (3, 2.9)):
        P.tube([mix(pts[a], pts[a + 1], 0.0), mix(pts[a], pts[a + 1], 0.18)], w, 0xFFD070, 14, 0.25)
    ball(q + r * sd * 16 + UP * 1.8, 2.7, (0x8A0A2A, RED, 0xFF4A5A, 0xFF9AA0), 14, 0, 0.1)
    P.lamp(q + r * sd * 15 + UP * 6, HOT, 1.6e6, 30)
for k, s_ in enumerate(np.arange(S['sword'][0] + 16, blade[1] - 14, 17)):                                            # letters cut in it, still hot
    for lat in (-6.8, 6.8):
        for j in range(3):
            a = R.choice([[(-2, -.8), (2, -.8), (2, -.35), (-2, -.35)], [(-2, .35), (2, .35), (2, .8), (-2, .8)], [(-2, -.8), (-1.5, -.8), (2, .8), (1.5, .8)], [(-.2, -.8), (.3, -.8), (.3, .8), (-.2, .8)], [(1.5, -.8), (2, -.8), (2, .8), (1.5, .8)]])
            P.blot(s_, lat, a, HOT, 0.9)
P.line((S['sword'][0] + 6, blade[1] - 6), -1.4, 0.28, EMBER, 0.85), P.line((S['sword'][0] + 6, blade[1] - 6), 1.4, 0.28, EMBER, 0.85)
for u in (0.36, 0.72):                                                                                               # chains that hold it, from posts on the walls of the rift
    q, t, r = P.spot(mix(span[0], span[1], u))
    for sd in (-1, 1):
        a = q + r * sd * 17 - UP * 1.4
        b = V(q[0] + r[0] * sd * 74, 0, q[2] + (-60 if u > 0.5 else 62) * Z * 0.6)
        b[1] = max(P.y(b[0], b[2]), 4)
        if b[1] < 20:
            b[1] = 4
            P.tube([b - UP * 10, V(b[0], q[1] + 26, b[2])], [6, 3.2], GLASS, 7, 0.15)
            b = V(b[0], q[1] + 24, b[2])
        else:
            P.tube([b - UP * 3, b + UP * 16], [3, 2], GLASS, 7, 0.15)
            b = b + UP * 15
        m = 17
        pts = [mix(a, b, i / m) - UP * 7 * math.sin(i / m * math.pi) for i in range(m + 1)]
        for i in range(m):
            d = norm(pts[i + 1] - pts[i])
            e = norm(np.cross(d, UP)) if i % 2 else norm(np.cross(np.cross(d, UP), d))
            ln = np.linalg.norm(pts[i + 1] - pts[i]) * 0.66
            mid = (pts[i] + pts[i + 1]) / 2
            P.tube([mid + d * ln * math.cos(v) + e * 1.5 * math.sin(v) for v in np.linspace(0, 2 * math.pi, 11)], 0.5, IRON, 5, 0.35, caps=False)

# ---- the helmet ----------------------------------------------------------------------------------------------------------
HS = S['helm'][0] + 104
q, t, r = P.spot(HS)
fx = -t                                                                                                               # its face looks back down the road
yaw_ = math.atan2(fx[0], fx[2])


def helm(x, y, z):
    ax = np.abs(x)
    d = smin(d_egg(x, y - 22, z, (25, 27, 28)), d_drum(x, y - 6, z, 24.4, 16, 4), 4)
    d = np.maximum(d, 9 - y - 40)
    d = np.minimum(d, np.maximum(d_egg(x, y - 22, z, (26.6, 28.6, 29.6)), np.abs(y - 25.5) - 1.3))                         # brow band
    ridge = np.maximum(d_egg(x, y - 22, z, (27, 30.5, 31)), ax - 2.4 - 0.4 * np.sin(y))
    d = np.minimum(d, ridge)
    d = smin(d, d_path(x, y, z, [(0, 27, 28), (0, 18, 32), (0, 15.6, 29.5)], [2.6, 3.0, 1.2]), 1.4)                                          # nose guard
    d = np.maximum(d, -d_egg(x, y - 20, z, (21.6, 24.5, 24.6)))
    gate = np.maximum(ax - 13.2 + 0.5 * np.maximum(y - 7, 0), np.maximum(y - 14.2 + 0.006 * ax * ax * 3, -y - 40))
    d = np.maximum(d, -gate)
    a = 0.32
    u, v = (ax - 11) * math.cos(a) + (y - 19.6) * math.sin(a) * -1, (ax - 11) * math.sin(a) * 1 + (y - 19.6) * math.cos(a)
    eye = np.where(z > 0, np.maximum(np.abs(u) - 7.2, np.abs(v) - 2.4 * np.clip(1 - np.abs(u) / 12, 0, 1)), 9)
    return np.maximum(d, -eye)


def helm_col(p, n):
    x, y, z = p.T
    ax = np.abs(x)
    k = np.clip(0.5 + 0.5 * n[:, 1], 0, 1)[:, None]
    out = rgb(0x3E3A5C) * (1 - k) + rgb(0x9A9CC4) * k
    out[(np.abs(y - 25.5) < 1.7) & (np.hypot(x, z) > 24)] = rgb(GOLD)
    out[(ax < 2.9) & (y > 20) & (np.sqrt((x / 26) ** 2 + ((y - 22) / 28) ** 2 + (z / 29) ** 2) > 1.0)] = rgb(GOLD)
    rim = (np.abs(ax - 13.4 + 0.5 * np.maximum(y - 7, 0)) < 1.6) & (y < 15.5) | (ax < 11) & (np.abs(y - 15.2 + 0.018 * ax * ax) < 1.1)
    out[rim & (np.hypot(x, z) > 22)] = rgb(0xC88A34)
    inner = np.hypot(x, z) < 22.6
    out[inner & (y < 40)] = rgb(0x4A3048)
    return out


H = q - UP * 1.0
P.sculpt(H, (-32, -12, -34), (32, 56, 37), helm, helm_col, yaw_, 0.6, 0.3, adaptivity=0.02)
to = lambda x, y, z: H + np.cross(UP, fx) * x + UP * y + fx * z
for sg in (-1, 1):
    P.m.face([to(sg * a, b, 19.5) for a, b in ((3, 16), (19, 20), (19, 27), (3, 22))][::sg], EMBER, 0.55, GLOW)
    P.tube([to(sg * a, b, d) for a, b, d in ((23, 30, 2), (33, 33, 4), (42, 41, 8), (45, 53, 13), (41, 63, 19))], [5.2, 4.6, 3.8, 2.6, 0.4], 0xE8DCC8, 14, 0.5)
    for u in (0.1, 0.36):
        a, b = to(sg * (24 + u * 26), 30.4 + u * 9, 2.4 + u * 6), to(sg * (27 + u * 26), 31.2 + u * 10, 2.9 + u * 7)
        P.tube([a, b], 5.4 - u * 2.4, GOLD, 14, 0.3)
    for j in range(9):
        a = 0.45 + j * 0.3
        ball(to(sg * 25.9 * math.sin(a), 25.5, 27.6 * math.cos(a)), 0.9, (GOLD,) * 4, 8, 0, 0.3)
for j in range(9):                                                                                                        # a crest of black glass
    a = 0.25 + j * 0.27
    b = to(0, 22 + 29 * math.sin(a + 0.2), 30 * math.cos(a + 0.2))
    shard(b, b + (to(0, math.sin(a) * 10, math.cos(a) * 10) - H) * (1.0 + 0.5 * math.sin(j / 8 * math.pi)) + fx * -5, 2.8, 0x5A1030, 0xFF5A6A, 4, twist=j)
P.lamp(to(0, 13, 0), HOT, 5e6, 40), P.lamp(to(0, 26, 48), 0xD0B0FF, 7e6, 70)
for sg in (-1, 1):
    for j, z_ in enumerate((-9, 4)):
        P.tube([to(sg * 14.4, 3, z_), to(sg * 14.4, 8, z_)], 0.4, GOLD, 6), P.lathe(to(sg * 14.4, 8, z_), [(0.3, 0), (1.6, 1.4), (0.2, 1.6)], IRON, 8), P.lathe(to(sg * 14.4, 9.2, z_), [(1.2, 0), (0.9, 1.4), (0.05, 3.2)], [EMBER, HOT], 7, 0.6, GLOW)

def wall_at(p, d, far_=30.0):
    """The first solid ground from p along d."""
    for w in np.arange(4, far_, 0.4):
        e = p + d * w
        i = [int(round((e[a] - g.lo[a]) / g.vox)) for a in range(3)]
        if all(0 <= i[a] < g.dim[a] for a in range(3)) and g.d[tuple(i)] < 0:
            return e
    return None


# ---- the geode ------------------------------------------------------------------------------------------------------------
for s_, sg in ((cave[0] - 1, 1), (cave[1] + 1, -1)):                                                                          # a ring of crystal round each mouth
    q, t, r = P.spot(s_)
    for a in np.linspace(0.05, math.pi - 0.05, 19):
        d = r * math.cos(a) + UP * math.sin(a)
        p = q + r * math.cos(a) * 14.6 + UP * math.sin(a) * 15.6 + t * sg * R.uniform(1, 4)
        up = norm(d) * 0.8 - t * sg * 0.8
        cluster(p, up, R.uniform(4, 8), 3, 0x5A18B0, (VIOLET, PINK)[int(a * 9) % 2], 0.16)
for k, s_ in enumerate(np.arange(cave[0] + 9, cave[1] - 4, 7.0)):
    q, t, r = P.spot(s_)
    for a in (0.32, 0.7, 1.15, math.pi - 1.15, math.pi - 0.7, math.pi - 0.32):
        a = a + R.uniform(-0.14, 0.14)
        d = r * math.cos(a) + UP * math.sin(a)
        e_ = wall_at(q + UP * 2.4, d)
        if e_ is None:
            continue
        glow = R.random() < 0.42
        col, e = ((0x4A14A0, VIOLET), (0x9A1A8A, PINK), (0x1E3AB8, 0x6AD8FF))[(k // 4 + (R.random() < 0.2)) % 3]
        cluster(e_ + d * 0.7, -norm(d) + t * R.uniform(-0.6, 0.6), R.uniform(4.4, 7.0), 5, col, e, 0.2 if glow else 0.0)
    if k % 2 == 0:
        P.lamp(q + UP * 9, ((0xB070FF), (0xFF70D0), (0x70B8FF))[(k // 4) % 3], 3.4e6, 32)

# ---- the shield -----------------------------------------------------------------------------------------------------------------
iB = P.run(bowl)
rads = np.hypot(L.pos[iB, 0] - SH[0], L.pos[iB, 2] - SH[2])
print('  shield', SH.round(1), 'road from', rads.min().round(1), 'to', rads.max().round(1), 'heights', L.pos[iB, 1].min().round(1), L.pos[iB, 1].max().round(1))
P.slab(bowl, 1.4, STEEL, IRON, 0.8, 0.3)
RI = RR - 13
prof = [(0.02, 13), (4, 12.4), (9, 9.6), (13, 4.4), (15, -1.2), (17, -3.6), (RI - 6, -3.2), (RI - 3, -2.4), (RI + 2, -2.6), (RI + 26, 1.0), (RI + 31, 4.5), (RI + 34, 5.8), (RI + 37, 4.8), (RI + 37, 1.5), (RI + 20, -7), (10, -13), (0.02, -13.6)]
gold = [HOT, GOLD, GOLD, 0xB8802A, IRON, 0x4A2A7A, GOLD, 0x6A5A9A, STEEL, RED, GOLD, GOLD, 0xB8802A, IRON, IRON, IRON]
def clear_(a):
    """Whether the rim may stand at this bearing, or the road goes out there."""
    d = V(math.cos(a), 0, math.sin(a))
    near_ = L.pos[P.run((bowl[0] - 90, bowl[1] + 90))]
    return min(np.hypot(*(near_ - SH - d * w)[:, [0, 2]].T).min() for w in (RI + 27, RI + 31, RI + 36)) > 12.4


_cave = L.pos[P.run((cave[0], bowl[0] - 6))]


def in_cave(p):
    """Whether it would show inside the geode."""
    d = np.hypot(_cave[:, 0] - p[0], _cave[:, 2] - p[2])
    return d.min() < 16 and -4 < p[1] - _cave[d.argmin(), 1] < 16


NS = 96
for k, ((r1, y1), (r2, y2)) in enumerate(zip(prof, prof[1:])):
    for j in range(NS):
        a, b = j * 2 * math.pi / NS, (j + 1) * 2 * math.pi / NS
        cut_ = not clear_((a + b) / 2)
        f1, f2 = (min(v, -1.6 - 0.02 * k) if cut_ and rr > RI + 3 and k < 13 else v for rr, v in ((r1, y1), (r2, y2)))
        g_ = [SH + V(math.cos(t_) * rr, v, math.sin(t_) * rr) for t_, rr, v in ((a, r1, f1), (b, r1, f1), (b, r2, f2), (a, r2, f2))]
        if in_cave(sum(g_) / 4):
            continue
        out = V(math.cos(a), 0, math.sin(a)) * (y1 - y2) * (1 if k < 12 else -1) + UP * (r2 - r1) if k < 12 else V(math.cos(a), 0, math.sin(a)) * abs(y1 - y2) - UP * abs(r2 - r1)
        P.m.face(g_ if np.cross(g_[1] - g_[0], g_[2] - g_[0]) @ out > 0 else g_[::-1], gold[k % len(gold)] if not (cut_ and 8 < k < 13) else STEEL, 0.35)
for j in range(NS):                                                                                                   # where it is cut away the rim ends in gold
    a = j * 2 * math.pi / NS
    if clear_(a + math.pi / NS) != clear_(a - math.pi / NS):
        d = V(math.cos(a), 0, math.sin(a))
        P.tube([SH + d * (RI + 25) - UP * 1, SH + d * (RI + 28) + UP * 2.6, SH + d * (RI + 34) + UP * 6.2, SH + d * (RI + 37.5) + UP * 4, SH + d * (RI + 37) - UP * 1], 1.5, HOT, 10, 0.3)
for k in range(16):
    a = k * math.pi / 8
    d, e = V(math.cos(a), 0, math.sin(a)), V(-math.sin(a), 0, math.cos(a))
    g_ = [SH + d * 17 - UP * 3.2, SH + d * (RI - 14) + e * 4.2 - UP * 2.9, SH + d * (RI - 7) - UP * 2.9, SH + d * (RI - 14) - e * 4.2 - UP * 2.9]          # a star
    P.m.face(g_[::-1] if np.cross(g_[1] - g_[0], g_[2] - g_[0])[1] < 0 else g_, (GOLD, HOT)[k % 2], 0.3)
for k in range(40):
    a = k * math.pi / 20
    if clear_(a - 0.04) and clear_(a + 0.04):
        ball(SH + V(math.cos(a) * (RI + 34), 5.8, math.sin(a) * (RI + 34)), 1.0, (GOLD, GOLD, HOT, HOT), 9, 0, 0.3)
with P.part(SH + UP * 13, args=(0.5, 0, 0, 0)):                                                                                       # a jewel that turns over the boss
    for sg in (-1, 1):
        for j in range(8):
            a, b = j * math.pi / 4, (j + 1) * math.pi / 4
            g_ = [V(0, 9 + sg * 7, 0), V(math.cos(a) * 4.6, 9, math.sin(a) * 4.6), V(math.cos(b) * 4.6, 9, math.sin(b) * 4.6)]
            P.m.face(g_[::-sg], tint(0xC01040, 0xFF7A90, (j % 3) / 2), 0.5, GLOW)
P.lamp(SH + UP * 24, 0xFF90A0, 6e6, 70)
for k in range(12):
    a = 2.1 + k * 0.36
    p = SH + V(math.cos(a) * (RI + 47), 0, math.sin(a) * (RI + 47))
    p[1] = P.y(p[0], p[2])
    if c.fits(p, (1, 0, 0), (4, 4)):
        shard(p - UP * 4, p + UP * R.uniform(24, 40) + V(math.cos(a), 0, math.sin(a)) * R.uniform(4, 12), R.uniform(4, 6), twist=k)

# ---- the forge ---------------------------------------------------------------------------------------------------------------------
q, t, r = P.spot((hall[0] + hall[1]) / 2)
FO = V(q[0], P.spot(hall[0] + 20)[0][1] - 0.3, q[2])
F = lambda u, y, v: FO + t * u + UP * y + r * v                                                                                           # along the road, up, to the right
base = 34.0
for sd in (-1, 1):                                                                                                                                    # floors either side of the road
    w0 = 12.4
    P.block(F(0, -9, sd * (w0 + 15)), (base, 9, 15), t, r, (0, 0, 1))
    P.beam(F(-base, 0.2, sd * w0), F(base, 0.2, sd * w0), 0.5, GOLD, 0.4)
P.m.box(F(0, -14, 0), (base, 11, 28), ROCK_, t, r, 0.8)
PIL = [(u, sd) for u in (-30, 0, 30) for sd in (-1, 1)]
for u, sd in PIL:                                                                                                                                         # pillars of glass with fire in the seams
    p = F(u, 0, sd * 28.4)
    P.m.box(p + UP * 1.5, (3.8, 1.5, 3.8), IRON, t, r, 0.5)
    P.lathe(p, [(3.2, 3), (2.5, 14), (2.5, 22), (3.8, 26)], [GLASS, 0x352A50, IRON], 6, 0.2)
    for j in range(6):
        a = j * math.pi / 3 + math.pi / 6
        d = V(math.cos(a), 0, math.sin(a))
        P.beam(p + d * 2.6 + UP * 4, p + d * 2.2 + UP * 21, 0.14, EMBER, 0.6, GLOW)
for u in (-30, 0, 30):                                                                                                                                         # ribs over, and a roof open along the ridge
    for sd in (-1, 1):
        P.tube([F(u, 25, sd * 28.4), F(u, 33, sd * 24), F(u, 39, sd * 14), F(u, 41, sd * 6)], [1.7, 1.7, 1.5, 1.3], IRON, 8, 0.4)
    P.beam(F(u, 41, -7), F(u, 41, 7), 1.0, IRON, 0.4)
for sd in (-1, 1):
    for (y0, v0), (y1, v1) in zip(((25, 33), (34, 26), (40.5, 15)), ((34, 26), (40.5, 15), (42.6, 6))):
        n = 9
        for i in range(n):
            u0, u1 = -35 + 70 * i / n, -35 + 70 * (i + 1) / n
            g_ = [F(u0, y0, sd * v0), F(u1, y0, sd * v0), F(u1, y1, sd * v1), F(u0, y1, sd * v1)]
            nrm = np.cross(g_[1] - g_[0], g_[2] - g_[0])
            g_ = g_ if nrm[1] > 0 else g_[::-1]
            P.m.face(g_, (0x54407A, 0x463468)[i % 2], 0.35), P.m.face([p - UP * 0.4 for p in g_[::-1]], 0x3A2838, 0.8)
    P.beam(F(-35.4, 25, sd * 33), F(35.4, 25, sd * 33), 0.7, GOLD, 0.35), P.beam(F(-35.4, 42.8, sd * 6), F(35.4, 42.8, sd * 6), 0.7, GOLD, 0.35)
    for u in (-35, 35):                                                                                                                                              # horns on the gables
        P.tube([F(u, 40, sd * 9), F(u * 1.06, 46, sd * 12), F(u * 1.1, 53, sd * 10), F(u * 1.12, 58, sd * 6)], [1.8, 1.6, 1.0, 0.1], GOLD, 10, 0.3)
for v, h in ((-24, 74), (-33, 60)):                                                                                                                                      # stacks
    P.lathe(F(26, 0, v * 1.35), [(6, -14), (4.6, 30), (3.8, h - 6), (5, h - 4), (5, h), (3.4, h), (3.2, h - 4), (0.02, h - 4)], [GLASS, 0x3A2E54, GOLD, GOLD, IRON, EMBER, EMBER], 10, 0.4)
    P.lamp(F(26, h + 4, v * 1.35), EMBER, 3e6, 40)
# The anvil and the sword that lies on it, to the left
AN = F(4, 0, -26)
P.sculpt(AN, (-13, -1, -8), (15, 14, 8), lambda x, y, z: smin(smin(d_box(x, y - 1.6, z, (8, 1.8, 5.4), 0.6), d_box(x, y - 5, z, (4.2, 4, 3.2), 0.6), 2.0), smin(d_box(x + 1.5, y - 10.2, z, (8.5, 2.2, 4.4), 0.5), d_rod(x, y, z, (6, 10.8, 0), (13.4, 11.4, 0), 2.6, 0.7), 1.6), 1.6), lambda p, n: rgb(0x4A4664) + (rgb(0xAAB0D0) - rgb(0x4A4664)) * np.clip(n[:, 1:2], 0, 1), math.atan2(-t[2], t[0]), 0.4, 0.3)
bl = [AN + UP * 12.75 + t * u for u in (-16, 0, 12, 20)]
for (a, wa), (b, wb) in zip(zip(bl, (2.6, 2.6, 2.4)), zip(bl[1:], (2.6, 2.4, 0.1))):
    for sg in (1, -1):
        g_ = [a - r * wa + UP * 0.35 * sg, b - r * wb + UP * 0.35 * sg, b + r * wb + UP * 0.35 * sg, a + r * wa + UP * 0.35 * sg]
        P.m.face(g_ if np.cross(g_[1] - g_[0], g_[2] - g_[0])[1] * sg > 0 else g_[::-1], tint(EMBER, HOT, 0.3), 0.8, GLOW)
P.tube([bl[0], bl[0] - t * 7], 0.8, IRON, 8)
P.lamp(AN + UP * 17 + r * 3, HOT, 5e6, 40)
PV = F(-24, 15, -26)                                                                                                                                                              # the hammer: its pivot, then the head far out along the road
for sg in (-1, 1):
    P.beam(PV + r * sg * 2.8 - UP * 15 - t * 3, PV + r * sg * 2.8 + UP * 1.5, 0.9, IRON, 0.5), P.beam(PV + r * sg * 2.8 - UP * 15 + t * 3, PV + r * sg * 2.8 + UP * 1.5, 0.9, IRON, 0.5)
yr = math.atan2(-t[2], t[0])
with P.part(PV + UP * 6, yaw=yr, move=7, args=(0.2, 2.6, 0, 0)):
    P.tube([(-8, -1.4, 0), (28, 0, 0)], 1.1, 0x7A4A34, 10, 0.6), P.tube([(-1, -0.8, -3.6), (-1, -0.8, 3.6)], 1.3, GOLD, 12, 0.3)
    P.m.box((28, 0, 0), (3.6, 5.6, 4.2), 0x5A5678, rough=0.35), P.m.box((28, -5.8, 0), (4.0, 1.0, 4.6), GOLD, rough=0.3), P.m.box((28, 5.8, 0), (4.0, 1.0, 4.6), GOLD, rough=0.3)
    P.m.box((-9, -1.4, 0), (2, 2.4, 2), IRON, rough=0.5)
with P.part(F(-31, 10, -38), yaw=yr, move=2, args=(-1.0, 0, 0, 0)):                                                                                                                              # the wheel the fire turns
    P.cog((0, 0, 0), (0, 0, 1), 12.5, 16, 5.0, IRON, 0.72, 6, 0.16)
# The crucible, tipping, to the right
CR = F(6, 23, 25)
for u in (-7.6, 7.6):
    P.beam(CR + t * u - UP * 23, CR + t * u + UP * 3, 1.0, IRON, 0.5)
P.beam(CR - t * 8 + UP * 0, CR + t * 8, 0.8, GOLD, 0.4)
ax_ = norm(UP * 0.62 - r * 0.78)                                                                                                                                                                  # which way its mouth points
u_ = t
v_ = np.cross(ax_, u_)
rg = [(1.5, -5.4), (4.6, -4.4), (6.2, 0), (6.4, 5), (7.2, 5.4), (7.2, 6.4), (5.6, 6.4), (5.4, 4.8), (0.02, 4.8)]
cl_ = [IRON, 0x4E4666, 0x5E5678, GOLD, GOLD, GOLD, HOT, HOT]
for k, ((r1, y1), (r2, y2)) in enumerate(zip(rg, rg[1:])):
    for j in range(20):
        a, b = j * math.pi / 10, (j + 1) * math.pi / 10
        w = lambda a, rr, y: CR + ax_ * y + (u_ * math.cos(a) + v_ * math.sin(a)) * rr
        g_ = [w(a, r1, y1), w(b, r1, y1), w(b, r2, y2), w(a, r2, y2)]
        out = (u_ * math.cos((a + b) / 2) + v_ * math.sin((a + b) / 2)) * (y2 - y1) + ax_ * (r1 - r2)
        P.m.face(g_ if np.cross(g_[1] - g_[0], g_[2] - g_[0]) @ out > 0 else g_[::-1], cl_[k], 0.35, 0) if k < 6 else P.m.face(g_ if np.cross(g_[1] - g_[0], g_[2] - g_[0]) @ out > 0 else g_[::-1], cl_[k], 0.8, GLOW)
lip = CR + ax_ * 6 - UP * 4.6 - r * 2.4
pour = [lip + r * 1.5 + UP * 1.0, lip - r * 0.6, lip - r * 1.6 - UP * 3, lip - r * 2.0 - UP * 9, V(*(lip - r * 2.0)[[0]], FO[1] + 1, (lip - r * 2.0)[2])]
P.tube(pour, [1.3, 1.4, 1.2, 1.0, 1.4], tint(EMBER, HOT, 0.55), 10, 0.75, GLOW)
P.lathe(pour[-1], [(4.2, -1), (4.2, 1.6), (3.6, 1.6), (3.4, 0.9), (0.02, 0.9)], [IRON, GOLD, IRON, HOT], 18, 0.6)
P.lathe(pour[-1], [(3.4, 1.0), (0.02, 1.0)], HOT, 18, 0.7, GLOW)
P.lamp(pour[2] - r * 2, EMBER, 7e6, 46)
for k, (u, h) in enumerate(((-26, 9), (-20, 12), (-14, 10), (26, 11))):                                                                                                                                          # what is finished stands along the wall
    p = F(u, 0, 25.5)
    P.tube([p, p + UP * h + r * 1.6], 0.4, 0x6E4634, 6)
    if k % 2:
        P.cog(p + UP * (h - 1) + r * 1.2 - r * 0.6, -r, 3.0, 24, 0.7, (RED, 0x5A2A8E)[k // 2], tooth=0.0), P.cog(p + UP * (h - 1) + r * 0.2, -r, 1.1, 14, 0.8, GOLD, tooth=0.0)
    else:
        P.m.box(p + UP * h + r * 1.6, (1.6, 1.2, 1.2), STEEL, t, r, 0.3)

# ---- falls of fire --------------------------------------------------------------------------------------------------------------------------------------


def fall(x, z0, sg, w, seed=0):
    """Lava down the wall of the rift, over every ledge of it. sg: which way along z it goes."""
    zz = np.arange(z0, z0 + sg * 130, sg * 1.0)
    m = 8
    ys = np.array([[P.y(x + (j / m * 2 - 1) * w, z) for z in zz] for j in range(m + 1)])
    mid = ys[m // 2]
    i0 = int(np.argmax(mid < mid[0] - 3))
    low = np.nonzero(mid < 0.5)[0]
    if i0 < 2 or not len(low):
        return print('  no fall at', x, z0)
    i1 = int(low[0])
    if abs(L.nearest(np.array([float(x)]), np.array([zz[i0]]), P.all)[1][0]) < 17 or i1 - i0 > 90:
        return print('  no room for a fall at', x, z0)
    rows, y = [], None
    for i in range(i0 - 9, i1 + 2):
        k = max(0, min(i, len(zz) - 1))
        g_ = np.maximum.reduce([ys[:, max(k - q, 0)] if sg else 0 for q in (-1, 0, 1)])
        u = (i - i0 + 9) / 9
        e = [(j / m * 2 - 1) * w * min(1, 0.35 + 0.65 * u) for j in range(m + 1)]
        rows.append([V(x + a_ + 0.8 * math.sin(i * 0.3 + seed), max(h, -1) + 0.45 + 0.5 * (1 - (j / m * 2 - 1) ** 2) + 0.25 * math.sin(j * 2.3 + seed) - (0.9 if j in (0, m) else 0), zz[k]) for j, (a_, h) in enumerate(zip(e, g_))])
    for i, (A, B) in enumerate(zip(rows, rows[1:])):
        for j in range(m):
            g_ = [A[j], A[j + 1], B[j + 1], B[j]]
            k = 0.5 + 0.5 * math.sin(j * 2.2 + seed + 0.5 * math.sin(i * 0.4))
            nn = np.cross(g_[1] - g_[0], g_[2] - g_[0])
            P.m.face(g_ if nn @ V(0, 1, sg * 0.5) > 0 else g_[::-1], tint(0xD8300E, HOT, k), 0.34, GLOW)
    P.lamp(V(x, rows[0][m // 2][1] * 0.6, zz[i1] + sg * 6), EMBER, 6e6, 60)


for k, (x, z0, sg) in enumerate(((-34, -120, 1), (70, -128, 1), (128, -118, 1), (-70, 62, -1), (22, 74, -1), (246, -130, 1), (236, 110, -1), (262, 110, -1), (-20, -118, 1))):
    fall(x, z0 * 1.0, sg, R.uniform(4, 7), k)

# ---- the shards ----------------------------------------------------------------------------------------------------------------------------------------------
sp = (hall[1] + 34, S['cauldron'][0] - 6)
for k, s_ in enumerate(np.arange(sp[0], sp[1], 9.5)):
    if jump_ - 16 < s_ < jump_ + 30:
        continue
    for sd in (-1, 1):
        if (k + (sd > 0)) % 3 == 0:
            continue
        o, t, r = P.edge(s_ + R.uniform(-2, 2), sd, R.uniform(4.5, 7.5))
        p = V(o[0], P.y(o[0], o[2]), o[2])
        if p[1] < o[1] - 14:
            continue
        big = (k + (sd > 0)) % 3 == 1
        h = R.uniform(26, 38) if big else R.uniform(9, 17)
        lean = -r * sd * h * R.uniform(0.28, 0.5) if big else r * sd * h * 0.2
        shard(p - UP * 4 + r * sd * (2 if big else 0), p + UP * h + lean + t * R.uniform(-5, 5), h * 0.13, twist=k)
        for j in range(3):
            e = p + V(R.uniform(-5, 5), 0, R.uniform(-5, 5)) + r * sd * 3
            shard(e - UP * 3, e + UP * R.uniform(3, 9) + r * sd * R.uniform(0, 4), R.uniform(0.8, 1.7), twist=j)
        if k % 2:
            cluster(p - r * sd * 1.5, UP - r * sd * 0.5, R.uniform(2, 3.6), 4, *((0x6A20C8, PINK), (0x1E3AB8, 0x6AD8FF))[k // 2 % 2], 0.26)
for s_ in (jump_ - 34, S['cauldron'][0] - 14, S['geode'][0] - 44):                                                                                                            # pairs that lean together
    q, t, r = P.spot(s_)
    for sd in (-1, 1):
        b = q + r * sd * 18 - UP * 5
        shard(b, q - r * sd * 2.6 + UP * (24 + 2 * sd) + t * sd * 2, 4.4, twist=s_ + sd)

# ---- the cauldron ----------------------------------------------------------------------------------------------------------------------------------------------------
i = P.run((S['cauldron'][0] + 30, S['cauldron'][0] + 118))
best = max(((np.hypot(L.pos[:, 0] - x, L.pos[:, 2] - z).min(), x, z) for x in np.arange(-125, -60, 1.5) for z in np.arange(85, 130, 1.5)))
C = V(best[1], 0, best[2])
gap = np.hypot(L.pos[:, 0] - C[0], L.pos[:, 2] - C[2]).min() - 11
print('  cauldron', C.round(1), 'room', gap.round(1))
k = min(1.0, (gap - 2.0) / 16.5)
C[1] = P.y(C[0], C[2]) + 5.2 * k
P.lathe(C, [(a * k, b * k) for a, b in ((4, -3), (10, 0), (14, 5), (15.4, 11), (14.2, 16), (13.2, 17.6), (15.2, 18.2), (15.6, 19.6), (13.6, 19.8), (12.6, 18.4), (0.02, 18.4))], [GLASS, 0x352A50, IRON, IRON, 0x4E4666, GOLD, GOLD, GOLD, IRON, EMBER], 36, 0.3)
P.lathe(C + UP * 18.5 * k, [(12.6 * k, 0), (8 * k, 0.1), (0.02, 0.2)], [EMBER, HOT], 28, 0.42, GLOW)
for j in range(12):
    a = j * math.pi / 6
    ball(C + V(math.cos(a) * 15.0, 11, math.sin(a) * 15.0) * k, 1.0, (GOLD,) * 4, 9, 0, 0.3)
for j in range(4):
    a = j * math.pi / 2 + 0.6
    P.tube([C + V(math.cos(a) * w, h, math.sin(a) * w) * k for w, h in ((13, 3), (17.4, 1), (17.0, -5))], [2.0 * k, 1.7 * k, 1.2 * k], GOLD, 10, 0.3)
    P.tube([C + V(math.cos(a) * (15 + b), h, math.sin(a) * (15 + b)) * k for b, h in ((0.0, 15), (2.4, 14), (2.4, 10), (0.2, 9))], 0.7 * k, GOLD, 8, 0.3)
for j in range(7):
    a = R.uniform(0, 6.28)
    p = C + V(math.cos(a) * R.uniform(1, 9) * k, 18.6 * k, math.sin(a) * R.uniform(1, 9) * k)
    P.lathe(p, [(R.uniform(1, 2.2), 0), (R.uniform(0.6, 1.2), 1.0), (0.02, 1.5)], HOT, 10, 0.6, GLOW)
P.lamp(C + UP * 27, EMBER, 9e6, 60)

# ---- round about ------------------------------------------------------------------------------------------------------------------------------------------------------------
for k, (x, z, h, w) in enumerate(((-210, 40, 60, 11), (-226, 150, 74, 13), (60, 210, 66, 12), (214, 190, 84, 14), (262, -170, 90, 15), (70, -216, 70, 12), (-90, -226, 80, 13), (262, 60, 70, 12), (-250, -200, 78, 13))):
    y = P.y(x, z)
    for j in range(7):
        a = j * 0.9 + k
        d = V(math.cos(a), 0, math.sin(a)) * (0 if j == 0 else w * 1.2)
        shard(V(x, y - 6, z) + d, V(x, y, z) + d * 2.6 + UP * h * (1 if j == 0 else R.uniform(0.3, 0.7)), w * (1 if j == 0 else R.uniform(0.4, 0.7)), twist=j)
P.scatter(('obsidian0', 'obsidian1'), 130, (-262, -240, 282, 222), lambda x, y, z: y > 24, (0.7, 1.8), pad=1.0)
P.scatter(('basalt0', 'basalt1'), 70, (-262, -240, 282, 222), lambda x, y, z: y > 6, (0.7, 1.6), pad=2.0)
for k, s_ in enumerate(list(np.arange(118, blade[0] - 8, 24)) + list(np.arange(blade[1] + 14, HS - 40, 24)) + list(np.arange(hall[1] + 20, jump_ - 16, 30)) + list(np.arange(jump_ + 34, L.len - 90, 30))):
    for sd in (-1, 1):
        o, t, r = P.edge(s_, sd, 1.6)
        P.lathe(o, [(0.9, -2), (0.5, 0.4), (0.4, 3.4), (1.5, 4.4), (0.2, 4.6)], [IRON, IRON, GOLD, IRON], 8, 0.4), P.lathe(o + UP * 4.2, [(1.1, 0), (0.9, 1.1), (0.05, 2.8)], [EMBER, HOT], 7, 0.55, GLOW)
    P.lamp(P.spot(s_)[0] + UP * 7, 0xFFA060, 2.4e6, 30)

# ---- what there is to do ----------------------------------------------------------------------------------------------------------------------------------------------------------
P.boxes(L.len + 66, -5.4, -1.8, 1.8, 5.4)
P.boxes(S['sword'][0] + 40, -4.8, 0, 4.8)
P.boxes(blade[1] + 26, -4.8, 0, 4.8)
P.boxes(cave[0] + 62, -4.8, 0, 4.8)
P.boxes(S['shield'][0] + 84, -4.8, 0, 4.8)
P.boxes(hall[1] + 58, -4.8, 0, 4.8)
P.boxes(S['cauldron'][0] - 30, -4.8, 0, 4.8)
P.pads((104, -4.4), (S['sword'][0] + 92, 0), (HS + 8, 0), (S['shield'][0] + 40, 5.0), (S['shield'][0] + 130, 5.0), (launch - 28, 0), (hall[1] + 22, 4.4), (jump_ - 24, 0), (S['cauldron'][0] + 60, -4.8))
P.machine('stomp', hall[0] + 14, -5.0, 3.4, 0.0, 3.0), P.machine('stomp', hall[0] + 36, 5.0, 3.4, 0.5, 3.0), P.machine('stomp', hall[0] + 56, -5.0, 3.4, 0.25, 3.0)
P.machine('flame', S['sword'][0] + 66, 4.6, 3.2, 0.0), P.machine('flame', S['sword'][0] + 118, -4.6, 3.2, 0.5)
P.kick(L.len - 62, 4.8, 2.4), P.kick(cave[0] + 36, -5.4), P.kick(cave[0] + 100, 5.4)
P.save(0)
