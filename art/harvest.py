"""Harvest Hollow: from the harvest fair between the legs of a giant scarecrow into the corn maze, through
the cider mill and over its stream, up the vineyard, off the grain silos and home through a giant pumpkin.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from place import *

np.seterr(over='ignore')
Z = 0.9
P = Place('harvest', [
    #  x     z     y    half  left   right
    (-112,   0,  9.0,  9.4,  10.8, 10.8, 'fair'),
    (-40,    0,  9.0,  9.4,  10.8, 10.8),
    (40,     0,  9.0,  9.4,  10.8, 10.8),
    (100,    0,  9.0,  9.0,  9.8,  9.8, 'maze'),
    (142,   -2,  9.0,  9.0,  9.8,  9.8),
    (166,  -20,  9.0,  9.2,  10.0, 10.0),
    (170,  -56,  9.0,  9.2,  10.0, 10.0),
    (190,  -76,  9.0,  9.2,  10.0, 10.0),
    (232,  -78,  9.0,  12.6, 13.4, 13.4),
    (274,  -82,  9.0,  12.6, 13.4, 13.4),
    (296, -104,  9.0,  9.4,  10.2, 10.2),
    (296, -144,  9.0,  9.2,  10.0, 10.0),
    (272, -166,  9.0,  9.2,  10.0, 10.0),
    (238, -172,  9.0,  9.2,  10.0, 10.0),
    (222, -194,  9.0,  9.2,  10.0, 10.0),
    (222, -232,  9.4,  9.0,  9.8,  9.8),
    (202, -258,  9.8,  8.8,  9.8,  9.8, 'mill'),
    (170, -262,  9.8,  8.8,  9.6,  9.6),
    (128, -262,  9.8,  8.8,  9.6,  9.6),
    (84,  -262, 10.4,  8.8,  9.8,  9.8, 'vines'),
    (30,  -268, 14.6,  8.8,  9.8,  9.8),
    (-22, -262, 18.8,  8.8,  10.,  10.),
    (-42, -234, 21.6,  8.8,  10.,  10.),
    (-22, -208, 24.0,  8.8,  10.,  10.),
    (30,  -206, 27.6,  8.8,  10.,  10.),
    (74,  -196, 30.6,  8.8,  10.,  10.),
    (84,  -172, 32.4,  8.8,  10.,  10.),
    (66,  -150, 34.0,  8.8,  10.,  10.),
    (30,  -146, 35.0,  9.0,  10.,  10., 'silos'),
    (-16, -146, 35.0,  9.0,  10.,  10.),
    (-80, -146, 24.0,  9.0,  10.,  10.),
    (-160,-146, 11.6,  9.4,  11.,  11., 'patch'),
    (-220,-150, 10.6,  9.0,  10.4, 10.4),
    (-272,-148, 9.6,   9.0,  10.4, 10.4),
    (-314,-124, 9.0,   9.4,  11.,  11., 'home'),
    (-332, -78, 9.0,   9.4,  11.,  11.),
    (-314, -30, 9.0,   9.4,  11.,  11.),
    (-262,  -2, 9.0,   9.4,  10.8, 10.8),
    (-190,   0,  9.0,  9.4,  10.8, 10.8),
], ['coast', 'meadow'], seed=19, zoom=Z)
L, S, c, R, on = P.L, P.S, P.c, P.R, P.on
CREAM, WOOD, DARK, RED, GOLD, STRAW = 0xFFF2D8, 0xA8703C, 0x5E3A22, 0xB8362A, 0xF2B632, 0xE8BE58
FALL = (0xE2702A, 0xD8482C, 0xF0A030, 0xC8362E, 0xE88A2C, 0xF2C040)
W = (0, 0, 1)
P.flat(on('fair', -40, 0)); P.flat(on('mill', 14, 0))
P.waves(on('home', 30, -90), 0.7, 30)
launch, land1 = S['silos'][0] + 42, S['patch'][0] + 2
P.flight(launch, land1, ((0.22, 3, 1.4), (0.5, -4, 1.6), (0.78, 3, 0.8)))
press = (S['mill'][0] + 8, S['mill'][0] + 54)
weir = S['mill'][0] + 76
P.jump(weir, 17)
P.indoor(press, 0.5, 8)
gourd = (S['patch'][0] + 44, S['patch'][0] + 86)
P.indoor(gourd, 0.45, 8)
span = (S['home'][0] + 26, S['home'][0] + 62)
P.deck(span)

RIVER = [(x * Z, z * Z) for x, z in ((160, -480), (118, -370), (119, -300), (119, -262), (118, -220), (124, -160), (112, -104), (40, -84), (-60, -96), (-150, -74), (-240, -84), (-330, -92), (-420, -70), (-560, -110))]


def river(x, z):
    best = np.full(np.shape(x), 1e9)
    for (ax, az), (bx, bz) in zip(RIVER, RIVER[1:]):
        t = np.clip(((x - ax) * (bx - ax) + (z - az) * (bz - az)) / ((bx - ax) ** 2 + (bz - az) ** 2), 0, 1)
        best = np.minimum(best, np.hypot(x - ax - (bx - ax) * t, z - az - (bz - az) * t))
    return best + 5 * (fbm(x, 0, z, 0.04, 2, 3) - 0.5)


def height0(x, z):
    n = fbm(x, 0, z, 0.012, 4, 5) - 0.45
    y = 9 + 12 * n
    hill = np.hypot((x - 20 * Z) / 1.25, z + 200 * Z)
    y = y + 25 * smooth(112, 26, hill)
    y = y + 26 * smooth(-290 * Z, -420 * Z, z) * (0.6 + n) + 16 * smooth(40, 130, z) * (0.7 + n)
    y = mix(y, 9.0, smooth(120, 150, x) * smooth(300, 280, x) * smooth(40, 14, z) * smooth(-226, -205, z))    # the maze is on the level
    r = river(x, z)
    deep = np.abs(z + 262 * Z) < 40
    return mix(-2.4, y, smooth(6, np.where(deep, 13, 32), r))


ground = P.settle(height0, 46, 4, low=0.25, skip=[(weir - 9, weir + 26)])


def height(x, z):
    r = river(x, z)
    near_ = smooth(26, 14, np.abs(z + 262 * Z))
    y = ground(x, z)
    b = L.pos[P.run((span[0] - 3, span[1] + 3))]
    d = np.sqrt(((np.asarray(x)[..., None] - b[::4, 0]) ** 2 + (np.asarray(z)[..., None] - b[::4, 2]) ** 2).min(-1)) if np.ndim(x) else 99
    y = np.where(d < 15, np.minimum(y, 7.6), y)
    return mix(y, np.where(r < 8.2, -2.4, 9.7), near_ * smooth(26, 16, np.abs(x - 119 * Z)))


g = P.land((-345, -6, -330), (330, 66, 105), height)
P.roads(slope=lambda s: 1.5 if S['vines'][0] + 20 < s < launch + 10 else 0.6, side=2.0, open_=0.7, cliffs=0.5)


def weigh(p, n, shade):
    x, y, z = p.T
    soil, grass, rock, _ = P.wild(p, n, shade, (0.4, 1.4), (0.76, 0.6))
    leaves = grass * smooth(0.52, 0.66, fbm(x, 0, z, 0.03, 3, 21))
    return soil, grass - leaves, rock, leaves


P.skin(weigh, 0.05)


def far(x, z):
    away = np.maximum(np.maximum(-345 - x, x - 330), np.maximum(-330 - z, z - 105))
    return height0(x, z) + smooth(10, 320, away) * 130 * fbm(x, 0, z, 0.0055, 4, 40) ** 1.5


P.hills(far, (-1050, -1050, 1050, 830), 14, weigh)

print('  so far', P.m.k)
# ---- the road ------------------------------------------------------------------------------------
P.lay((1, (press[0] - 6, S['vines'][0] - 2), 3), (1, (S['silos'][0] + 4, launch), 2), (2, on('fair', 0, -10), 8), (3, on('vines', 24, -20), 12), (1, gourd, 6), (2, span, 3), soft=3)
P.walls()
split = ([(0.4, 0.58, 0.12, WOOD), (0.86, 1.04, 0.12, WOOD)], (4, 1.35, 0.16, DARK))
white = ([(0.35, 0.55, 0.09, CREAM), (0.85, 1.07, 0.09, CREAM)], (3, 1.25, 0.11, CREAM))
P.fence((S['vines'][0] + 4, S['silos'][0]), 0, *split)
P.fence((S['silos'][0], launch - 1), 0, [(0.5, 0.7, 0.12, RED), (1.05, 1.25, 0.12, RED)], (3, 1.4, 0.15, CREAM))
P.fence((S['patch'][0] + 4, gourd[0] - 6), 0, *split), P.fence((gourd[1] + 6, span[0]), 0, *split)
P.fence((span[1], L.len + S['maze'][0] - 14), 0, *white)
P.fence((press[1] + 2, weir - 1), 0, *split), P.fence((weir + 18, S['vines'][0] + 4), 0, *split)
P.fence(span, 0, [(-0.4, 0.85, 0.5, 0xB8A890), (0.85, 1.05, 0.62, 0xE0D2B8)])
P.curb((0xC8642E, CREAM), skip=((press[0], S['vines'][0]), (S['silos'][0], S['patch'][0] + 6), gourd, span, on('maze', 0, 0)))
P.sides(on('fair', -40, -10), 0.6, 0.2, CREAM, 0.7)
for sp_ in ((S['maze'][0] + 6, S['mill'][0] - 4), (S['vines'][0] + 6, S['silos'][0]), (land1 + 10, gourd[0] - 6), (gourd[1] + 6, span[0] - 4), (span[1] + 4, L.len - 60)):
    for lat, w_, a_ in ((-3.6, 0.9, 0.2), (-1.7, 0.8, 0.16), (1.9, 0.9, 0.2), (3.8, 0.8, 0.16)):                     # ruts
        P.line(sp_, lat, w_, 0x4A2E1A, a_)
for _ in range(700):                                                                                       # fallen leaves along the edges
    s_ = R.uniform(0, L.len)
    if P.L.flags[P.i(s_)] & (GAP | INDOOR):
        continue
    lat = R.choice((-1, 1)) * (9 - abs(R.gauss(0, 1.6)))
    a = R.uniform(0, 6)
    z_ = R.uniform(0.2, 0.4)
    P.blot(s_, lat, [(z_ * math.cos(a + k) * j, z_ * math.sin(a + k) * j) for k, j in ((0, 1.3), (1.57, 0.7), (3.14, 1.3), (4.71, 0.7))], R.choice(FALL), 0.95)
P.keep(3, 0.5)

print('  so far', P.m.k)
# ---- pumpkins ---------------------------------------------------------------------------------------


def pumpkin(p, r, col=0xF0801E, squash=0.78, ribs=10, stem=True, sides=3):
    """Ribbed, with a curly stalk."""
    p = np.asarray(p, float)
    n = ribs * sides
    a = np.arange(n + 1) * 2 * math.pi / n + p[0]
    rib = 0.88 + 0.12 * np.abs(np.sin((a - p[0]) * ribs / 2)) ** 0.7
    v = np.linspace(-1.25, 1.42, 9)
    pts = np.stack([np.stack([np.cos(a) * rib * r * math.cos(u), 0 * a + r * squash * (math.sin(u) + 0.93 - (0.16 if u > 1.3 else 0)), np.sin(a) * rib * r * math.cos(u)], 1) for u in v])
    N = norm(np.cross(np.gradient(pts, axis=0), np.gradient(pts, axis=1)))
    N = np.where((N * (pts - UP * r * squash * 0.9)).sum(2, keepdims=True) < 0, -N, N)
    C = np.ones((*pts.shape[:2], 4))
    k = ((rib - 0.88) / 0.12)[None, :, None]
    C[..., :3] = rgb(tint(col, 0x8A2A08, 0.55)) * (1 - k) + rgb(col) * k
    C[..., :3] *= np.linspace(0.62, 1.06, len(v))[:, None, None]
    i = np.arange((len(v) - 1) * (n + 1)).reshape(-1, n + 1)[:, :-1].ravel()
    T = np.concatenate([np.stack([i, i + n + 1, i + 1], 1), np.stack([i + 1, i + n + 1, i + n + 2], 1)])
    P.m.add((pts + p).reshape(-1, 3), N.reshape(-1, 3), C.reshape(-1, 4), (0.55, 0), T)
    if stem:
        h = p + UP * r * squash * 1.76
        P.tube([h, h + UP * r * 0.2, h + np.array([0.12, 0.42, 0.06]) * r, h + np.array([0.32, 0.5, 0.1]) * r], [r * 0.15, r * 0.1, r * 0.09, r * 0.1], 0x6E8A3A, 6, 0.9)


ORANGE = (0xF0801E, 0xF29028, 0xE86A18, 0xF6A23A)

print('  so far', P.m.k)
# ---- the corn maze ---------------------------------------------------------------------------------------
corn_tris = 0


def corn(p, h, a, rich=True):
    """One stalk of ripe corn."""
    d = np.array([math.cos(a), 0, math.sin(a)])
    e = np.array([-d[2], 0, d[0]])
    top = p + UP * h + d * 0.12
    for v in (d, -d, e, -e)[:4 if rich else 2]:
        P.m.face([p - v * 0.06 - UP * 0.3, p + v * 0.06 - UP * 0.3, top], 0xC8A848, 0.9, n=np.cross(v, UP))
    leaves = 5 if rich else 3
    for k in range(leaves):
        s_ = d if k % 2 else -d
        s_ = norm(s_ + e * math.sin(k * 2.3 + a * 3) * 0.7)
        w_ = np.cross(UP, s_) * 0.17
        o = p + UP * h * (0.16 + 0.68 * k / leaves)
        m_ = o + s_ * 0.55 + UP * 0.42
        t_ = o + s_ * 1.2 - UP * 0.12
        col = tint((0xD8B850, 0xB8A83C, 0xE6C45C)[k % 3], 0x8A9A30, 0.45 * (1 - k / leaves))
        for f_ in ([o - w_, o + w_, m_ + w_, m_ - w_], [m_ - w_, m_ + w_, t_]) if rich else ([o - w_, o + w_, t_ + UP * 0.3],):
            P.m.face(f_, col, 0.9, n=norm(UP + s_ * 0.4), shade=[0.72, 0.72, 1, 1][:len(f_)]), P.m.face(f_[::-1], col, 0.9, n=norm(UP * 0.3 - s_), shade=[1, 1, 0.72, 0.72][-len(f_):])
    P.lathe(top, [(0.15, 0), (0.02, 0.75)], 0xE8CE86, 3, 0.9)
    if rich:
        P.lathe(p + UP * h * 0.5 + d * 0.16, [(0.12, 0.05), (0.1, 0.45), (0.02, 0.62)], 0xFFCB30, 4, 0.6)


maze = (S['maze'][0] + 14, S['mill'][0] - 8)
for sd in (-1, 1):
    for off, every in ((0.45, 0.85), (1.3, 1.0), (2.4, 1.9)):
        s_ = maze[0]
        while s_ < maze[1]:
            o, t, r = P.edge(s_, sd, off + R.uniform(-0.2, 0.25))
            o[1] = P.y(o[0], o[2])
            i, lat, al = L.nearest(o[[0]], o[[2]], P.all)
            if abs(lat[0]) > (L.wr if lat[0] > 0 else L.wl)[i[0]] + 0.25:
                corn(o, R.uniform(3.7, 4.7), R.uniform(0, 6.28), off < 1)
            s_ += every * R.uniform(0.8, 1.2) * (1 + abs(L.curv[P.i(s_)]) * 6 * (1 if L.curv[P.i(s_)] * sd < 0 else -0.3))
n_ = 0
for x in np.arange(112 * Z, 324 * Z, 5.0):                                                                 # the rest of the field, as a crop too thick to see into
    for z in np.arange(-240 * Z, 26 * Z, 5.0):
        if river(np.array([x]), np.array([z]))[0] < 26:
            continue
        n_ += P.patch(x, z, (2.49, 2.49), 0, 3.0, (0, 0, 0, 1), 0, step=5.2, sides=True, clear=2.6)
        if c.taken and n_ and False:
            c.taken.pop()
print('  corn', n_)
isl = S['maze'][0] + 0
i0 = P.i(P.L.within(S['maze'][0], S['mill'][0]).size and S['maze'][0])
mids = P.run((S['maze'][0], S['mill'][0]))
wide = mids[L.pos[mids, 0] > 236 * Z]
wide = wide[(np.abs(L.pos[wide, 2] + 79 * Z) < 7) & (L.pos[wide, 0] < 268 * Z)]
sp = (L.s[wide[0]], L.s[wide[-1]])
P.split(sp, 0, 2.3)                                                                                     # a stand of corn down the middle
for s_ in np.arange(sp[0] + 0.5, sp[1], 0.9):
    for lat in (-1.6, 0, 1.6):
        q = P.spot(s_, lat + R.uniform(-0.2, 0.2))[0]
        corn(q, R.uniform(3.4, 4.4), R.uniform(0, 6.28), abs(lat) > 1)
for i in P.run(sp)[::2]:
    P.m.box(L.pos[i] + UP * 0.1, (2.3, 0.25, 1.6), 0x7A5230, L.right[i], L.tan[i])

# A scarecrow as tall as a church stands over the way in
q, t, r = P.spot(S['maze'][0] - 2)
f = -t
JEAN, SHIRT, PATCH = 0x3E68A8, 0xC83C30, 0xF2C040
for sg in (-1, 1):
    foot = q + r * sg * 13.6
    foot[1] = P.y(foot[0], foot[2])
    hip = q + r * sg * 3.6 + UP * 17.5
    knee = q + r * sg * 10.4 + UP * 9.5
    P.tube([foot - UP * 1, foot + UP * 1.6], [2.5, 2.2], DARK, 12)
    P.lathe(foot + f * 1.0, [(3.0, -0.4), (3.0, 0.7), (2.2, 1.7), (0.3, 2.3)], 0x6A3E22, 14)
    P.tube([foot + UP * 1.4, foot + UP * 3.2], [2.5, 1.9], STRAW, 12, 0.95)
    P.tube([foot + UP * 2.8, knee, hip], [2.1, 2.2, 2.9], JEAN, 14, 0.9)
    P.m.box(knee + f * 2.0 - UP * 0.4, (1.25, 1.25, 0.25), PATCH, r, f)
    c.taken.append((foot[[0, 2]], r[[0, 2]], t[[0, 2]], 3.4, 3.6))
o = q + UP * 17
P.lathe(o, [(4.4, -1.4), (6.0, 0.6), (5.9, 2.2)], [0x34588E, JEAN], 20, 0.9)
P.lathe(o, [(5.9, 2.2), (6.2, 5), (5.6, 9.5), (3.2, 12.4), (1.6, 13)], SHIRT, 20, 0.9)
for sg in (-1, 1):
    P.beam(o + r * sg * 2.9 + f * 5.7 + UP * 1.6, o + r * sg * 2.6 + f * 4.4 + UP * 10.8, (0.55, 0.3), JEAN, up=f)
    P.tube([o + r * sg * 2.8 + f * 6.0 + UP * 5.8, o + r * sg * 2.8 + f * 6.6 + UP * 5.8], 0.8, GOLD, 12, 0.3)
    s0, el, ha = o + r * sg * 4.4 + UP * 10.4, o + r * sg * 13 + UP * 11.6, o + r * sg * 20 + UP * (14.6 if sg > 0 else 9)
    P.tube([s0, el, ha], [2.5, 2.2, 2.0], SHIRT, 14, 0.9)
    P.m.box(el + f * 2.1, (1.2, 1.2, 0.25), PATCH if sg > 0 else 0x4A9A68, r, f)
    d = norm(ha - el)
    for k in range(11):
        a = k * 2.4
        e = norm(d + (UP * math.sin(a) + f * math.cos(a)) * (0.25 + 0.3 * (k % 3) / 2))
        P.tube([ha - d * 0.6, ha + e * (3.4 + (k % 3) * 0.6)], [0.42, 0.16], STRAW, 5, 0.95)
P.m.box(o + f * 5.95 + UP * 3.4, (2.9, 2.2, 0.35), JEAN, r, f)
P.tube([o + UP * 12.4 + f * 0.4, o + UP * 13.6 + f * 0.4], 3.0, STRAW, 14, 0.95)
head = o + UP * 18.2 + f * 0.6


def sack(x, y, z):
    d = d_egg(x, y, z, (5.2, 5.6, 4.9))
    d = smin(d, d_cone(x, y + 6.6, z, 3.6, 2.4, 2.6), 1.2)
    nose = d_egg(x, y - 0.1, z - 4.9, (0.9, 1.0, 1.1))
    return smin(d, nose, 0.4)


def sack_col(p, n):
    out = np.tile(rgb(0xE8C890), (len(p), 1))
    x, y, z = p.T
    out[(z > 4.6) & (np.hypot(x, y - 0.1) < 0.95)] = rgb(0xE8622A)
    for sg in (-1, 1):
        out[(z > 1) & (np.hypot(x - sg * 2.0, y - 1.5) < 0.95)] = rgb(0x2E2220)
        out[(z > 1) & (np.hypot(x - sg * 1.8, y - 1.8) < 0.28)] = rgb(0xFFFFFF)
        out[(z > 1) & (np.hypot(x - sg * 3.2, y + 0.6) < 0.7)] = rgb(0xE89070)
    smile = np.abs(np.hypot(x, y - 1.9) - 4.1)
    out[(z > 1) & (smile < 0.2) & (y < -0.7)] = rgb(0x4A2A20)
    out[(z > 1) & (smile < 0.62) & (y < -0.9) & (np.abs((x * 1.05) % 1.1 - 0.55) < 0.13)] = rgb(0x4A2A20)
    return out


P.sculpt(head, (-7, -9, -7), (7, 7, 7), sack, sack_col, math.atan2(f[0], f[2]), 0.25, 0.95, adaptivity=0.02)
P.lathe(head + UP * 3.4, [(9.6, -0.5), (9.9, 0), (5.2, 0.8), (4.6, 1.6)], [0x7A4A26, 0x9A6234, RED], 22, 0.9)
P.lathe(head + UP * 5, [(4.6, 0), (4.2, 3.4), (2.6, 6.4), (0.9, 9), (0.1, 10)], [0x9A6234], 22, 0.9)
P.tube([head + UP * 14.4, head + UP * 16.6 + r * 1.4], [0.9, 0.2], 0x9A6234, 8)
for k in range(9):
    a = k * 0.7 + 0.4
    e = r * math.cos(a) + f * math.sin(a) * 0.9
    P.tube([head + e * 4.4 + UP * 3.0, head + e * 6.0 + UP * 0.8, head + e * 6.2 - UP * 1.0], [0.4, 0.35, 0.1], STRAW, 5, 0.95)

print('  so far', P.m.k)
# ---- the cider mill --------------------------------------------------------------------------------------------
q, t, r = P.spot(sum(press) / 2)
ln = (press[1] - press[0]) / 2
wd = 11.2
STONE_, PLANK = 0xC8B496, 0x8A5A34


def gable(q, t, r, wd, ln, h, peak, roof, wall, trim, eave=1.6, boards=True):
    """A barn over the road: walls of `wall`, open at both ends, with trusses inside."""
    for sg in (-1, 1):
        P.block(q + r * sg * (wd + 0.7) + UP * 1.2, (0.7, 3.4, ln), r, t, W)
        P.m.box(q + r * sg * (wd + 0.6) + UP * (h + 4.6) / 2, (0.35, (h - 4.6) / 2, ln), wall, r, t)
        for v in np.arange(-ln + 3, ln - 1, 6):
            P.m.box(q + r * sg * (wd + 0.22) + t * v + UP * (h * 0.72), (0.06, 1.2, 0.9), 0xFFD48A, r, t, 0.8, GLOW)
            P.m.box(q + r * sg * (wd + 1.0) + t * v + UP * (h * 0.72), (0.06, 1.2, 0.9), 0xFFD48A, r, t, 0.8, GLOW)
        for v in np.linspace(-1, 1, 1 + int(ln // 3)):
            P.beam(q + r * sg * (wd + 0.1) + t * v * ln + UP * 1, q + r * sg * (wd + 0.1) + t * v * ln + UP * h, 0.28, trim)
            P.beam(q + r * sg * wd + t * v * ln + UP * h, q + t * v * ln + UP * peak, 0.26, trim)
            P.beam(q + r * sg * wd + t * v * ln + UP * (h - 3), q + r * sg * (wd - 4) + t * v * ln + UP * h, 0.2, trim)
            if sg > 0:
                P.beam(q - r * wd + t * v * ln + UP * h, q + r * wd + t * v * ln + UP * h, 0.28, trim)
        a, b = q + UP * (peak + 0.4), q + r * sg * (wd + eave) + UP * (h - 0.7)
        n = norm(np.cross(b - a, t))
        n = n if n[1] > 0 else -n
        for u in range(6):                                                                              # shingles in courses
            m0, m1 = mix(a, b, u / 6), mix(a, b, (u + 1) / 6 + 0.02)
            P.beam((m0 + m1) / 2 - t * (ln + 1.3) + n * (0.1 + 0.02 * (u % 2)), (m0 + m1) / 2 + t * (ln + 1.3) + n * (0.1 + 0.02 * (u % 2)), (np.linalg.norm(m1 - m0) / 2, 0.22), tint(roof, 0, 0.1 * (u % 2)), 0.85, up=n)
    for e in (-1, 1):
        o = q + t * e * (ln + 0.1)
        x = np.cross(UP, t * e)
        for k in range(-9, 10):                                                                             # upright boards in the gable
            u0 = k / 9.5 * wd
            top_ = mix(peak, h, abs(u0) / wd) - 0.2
            P.m.box(o + x * u0 + UP * (h + top_) / 2, (wd / 19.5, max((top_ - h) / 2, 0.1), 0.2), tint(wall, 0, 0.06 * (k % 2)), x, t * e)
        for sg in (-1, 1):
            P.beam(o + x * sg * (wd + eave) + UP * (h - 0.6) + t * e * 1.3, o + UP * (peak + 0.4) + t * e * 1.3, 0.34, CREAM)
        P.beam(o - x * wd + UP * h + t * e * 0.3, o + x * wd + UP * h + t * e * 0.3, (0.35, 0.4), CREAM)


gable(q, t, r, wd, ln, 13.5, 21.5, 0x6A4A3A, RED, PLANK)
c.taken.append((q[[0, 2]], r[[0, 2]], t[[0, 2]], wd + 2.4, ln + 2))
P.lamp(q + UP * 8, 0xFFC070, 2_400_000, 30)
for e in (-1, 1):                                                                                     # an apple over each door
    o = q + t * e * (ln + 0.55) + UP * 16.6
    P.lathe(o - UP * 1.6, [(0.4, 0), (1.5, 0.5), (1.95, 1.7), (1.5, 2.8), (0.2, 2.5)], 0xE03A2A, 16, 0.4)
    P.tube([o + UP * 0.9, o + UP * 2.1 + r * 0.3], 0.14, DARK, 6), P.lathe(o + UP * 1.7 + r * 0.8, [(0.05, -0.25), (0.6, 0), (0.05, 0.25)], 0x5AA03A, 8)
for v, sd in ((-15, -1), (-9, -1), (13, -1), (-13, 1), (12, 1), (17, 1)):                                  # vats of apples along the walls, past the wall line
    o = q + t * v + r * sd * (wd - 0.75) + UP * 0
    P.lathe(o, [(0.75, 0), (0.95, 0.9), (0.8, 2.0), (0.7, 2.0)], [0x9A6234, 0x9A6234, DARK], 12)
    for k in range(7):
        P.lathe(o + UP * 1.8 + np.array([math.cos(k * 0.9), 0, math.sin(k * 0.9)]) * 0.42 * (k > 0), [(0.02, 0), (0.24, 0.2), (0.02, 0.44)], (0xE03A2A, 0xC82A24, 0xE8B030)[k % 3], 6, 0.4)
sq = P.spot(sum(press) / 2 + 4)[0]
for lat in (-4.4, 4.4):                                                                                    # the frames the presses run in
    for sg in (-1, 1):
        P.tube([sq + r * (lat + sg * 0.0) + t * sg * 2.6 + UP * 9.2, sq + r * lat + t * sg * 2.6 + UP * 16], 0.2, 0x6A7078, 8, 0.4)
P.machine('stomp', sum(press) / 2 + 4, -4.4, 3.6, 0.0, 2.6), P.machine('stomp', sum(press) / 2 + 4, 4.4, 3.6, 1.8, 2.6)
# Its wheel, in the stream
wx = np.array([119 * Z, 2.6, -262 * Z])
wheel = P.spot(weir + 8.5)[0] + r * 0
for sd in (-1, 1):
    o = np.array([wheel[0], 4.6, wheel[2]]) + r * sd * 15.5
    c.taken.append((o[[0, 2]], r[[0, 2]], t[[0, 2]], 3, 9))
    if 'wheel' not in P.size:
        for e in (-1, 1):
            ring = [o + r * e * 1.6 + (t * math.cos(a) + UP * math.sin(a)) * 7.2 for a in np.linspace(0, 2 * math.pi, 33)]
            P.tube(ring, 0.3, PLANK, 6)
            ring = [o + r * e * 1.6 + (t * math.cos(a) + UP * math.sin(a)) * 5.7 for a in np.linspace(0, 2 * math.pi, 33)]
            P.tube(ring, 0.2, PLANK, 6)
            for a in np.arange(8) * math.pi / 4:
                P.beam(o + r * e * 1.6, o + r * e * 1.6 + (t * math.cos(a) + UP * math.sin(a)) * 7.2, 0.2, PLANK)
        for a in np.arange(20) * math.pi / 10:
            d = t * math.cos(a) + UP * math.sin(a)
            P.beam(o - r * 1.7 + d * 6.5, o + r * 1.7 + d * 6.5, (0.75, 0.08), 0xA8703C, up=np.cross(d, r))
        P.beam(o - r * 2.6, o + r * 2.6, 0.5, DARK)
        for e in (-1, 1):
            P.beam(o + r * e * 2.6 - UP * 7, o + r * e * 2.6 + UP * 0.8, 0.5, DARK, up=t)

print('  so far', P.m.k)
# ---- the vineyard ---------------------------------------------------------------------------------------------------
LEAF = (0xC8402C, 0xE07A2A, 0xB83034, 0xD8A030, 0x9AA03A)
vs = 0
for sd in (-1, 1):
    for off in (4.0, 8.4, 12.8, 17.2):
        s_ = S['vines'][0] + 26
        last = None
        while s_ < S['silos'][0] - 8:
            o, t, r = P.edge(s_, sd, off)
            o[1] = P.y(o[0], o[2])
            i, lat, al = L.nearest(o[[0]], o[[2]], P.run((S['vines'][0], S['silos'][1])))
            gap_ = abs(lat[0]) - (L.wr if lat[0] > 0 else L.wl)[i[0]]
            ok = gap_ > off - 1.2 and abs(L.s[i[0]] - s_) < 40 and max(abs(P.y(o[0] + 1.5, o[2]) - o[1]), abs(P.y(o[0], o[2] + 1.5) - o[1])) < 1.7 and river(o[[0]], o[[2]])[0] > 24 and c.fits(o, t, (0.7, 1.0))
            if ok:
                P.beam(o - UP * 0.4, o + UP * 2.1, 0.1, DARK)
                if last is not None and np.linalg.norm(last - o) < 4.6 and abs(last[1] - o[1]) < 2.4:
                    for h in (1.2, 1.9):
                        P.beam(last + UP * h, o + UP * h, 0.03, 0xB0A890)
                    for u in (0.12, 0.37, 0.62, 0.87):
                        p = mix(last, o, u) + UP * R.uniform(1.25, 1.55)
                        col = R.choice(LEAF)
                        P.lathe(p, [(0.05, -0.75), (0.72, -0.25), (0.78, 0.25), (0.05, 0.8)], [tint(col, 0, 0.35), col, tint(col, 0xFFFFFF, 0.1)], 5, 0.9, yaw=R.uniform(0, 6))
                        if R.random() < 0.6 and off < 9:
                            g_ = p - r * sd * 0.72 - UP * 0.3
                            P.lathe(g_, [(0.03, -0.6), (0.24, 0), (0.05, 0.3)], 0x6A3A9A, 5, 0.4)
                        vs += 1
                last = o
            else:
                last = None
            s_ += 3.6
print('  vines', vs)

print('  so far', P.m.k)
# ---- the silos ------------------------------------------------------------------------------------------------------
STEEL = (0xEFE6D2, 0xD2C6AE)
dock = P.spot(launch - 1)[0]


def silo(o, r_, h, col=None, dome=RED):
    y0 = P.y(o[0], o[2]) - 3
    h0 = o[1] - y0
    k = max(6, round((h + h0) / 2.0))
    prof = []
    for j in range(k):
        prof += [(r_, y0 - o[1] + j * (h + h0) / k), (r_ + 0.14, y0 - o[1] + (j + 0.5) * (h + h0) / k)]
    P.lathe(o, prof + [(r_, h)], col or STEEL, 24, 0.4)
    P.lathe(o + UP * h, [(r_ + 0.5, -0.2), (r_ + 0.4, 0.4)] + [(r_ * math.cos(a), 0.4 + r_ * 0.62 * math.sin(a)) for a in np.linspace(0.1, 1.45, 6)], [CREAM, dome], 24, 0.5)
    P.tube([o + UP * (h + r_ * 0.6), o + UP * (h + r_ * 0.62 + 2)], 0.7, CREAM, 10)


for s_, sd, r_, h, off in ((S['silos'][0] + 2, -1, 6.2, 19, 0.6), (S['silos'][0] + 16, -1, 6.2, 23, 0.6), (S['silos'][0] + 30, -1, 5.2, 16, 0.6), (S['silos'][0] + 4, 1, 5.4, 17, 0.6), (S['silos'][0] + 17, 1, 6.4, 23, 0.6), (S['silos'][0] + 31, 1, 6.0, 20, 0.6)):
    o, t, r = P.edge(s_, sd, r_ + off)
    c.taken.append((o[[0, 2]], r[[0, 2]], t[[0, 2]], r_, r_))
    silo(o, r_, h, None, RED if sd < 0 else 0x3E7A8C)
    if h == 23:
        f = -r * sd                                                                                       # an ear of wheat painted on
        for k in range(6):
            for e in (-1, 1):
                a0 = e * (0.11 + 0.02 * (k % 2))
                P.lathe(o + (f * math.cos(a0) + t * math.sin(a0)) * (r_ + 0.05) + UP * (8 + k * 1.5), [(0.02, -0.1), (0.55, 0.8), (0.02, 1.9)], GOLD, 6, 0.7)
        P.beam(o + f * (r_ + 0.15) + UP * 4, o + f * (r_ + 0.15) + UP * 17, 0.13, GOLD)
q, t, r = P.spot(S['silos'][0] + 16.5)                                                                     # the head house, bridging the two tallest
P.m.box(q + UP * 25, (17, 3.0, 4.4), RED, r, t)
for e in (-1, 1):
    P.beam(q + UP * 28.6 + t * e * 2.4 - r * 18, q + UP * 28.6 + t * e * 2.4 + r * 18, (2.9, 0.25), 0x6A4A3A, up=norm(UP * 2 + t * e))
    for j in range(-4, 5):
        P.m.box(q + UP * 25.3 + t * e * 4.42 + r * j * 3.4, (0.9, 1.2, 0.06), 0xFFD48A, r, t * e, 0.8, GLOW)
        P.m.box(q + UP * 25.3 + t * e * 4.45 + r * j * 3.4, (0.08, 1.2, 0.08), CREAM, r, t * e)
    for h in (22.2, 27.8):
        P.beam(q + UP * h + t * e * 4.45 - r * 17, q + UP * h + t * e * 4.45 + r * 17, 0.2, CREAM)
for sd in (-1, 1):                                                                                         # spouts, and the grain coming out of them
    a = q + r * sd * 9.4 + t * 8
    P.tube([q + r * sd * 6 + UP * 22, q + r * sd * 9.4 + t * 5 + UP * 13, a + UP * 9.5], 0.8, 0x8A9298, 10, 0.4)
    P.tube([a + UP * 9.6, a + UP * 0.6], [0.5, 0.62], 0xF8C848, 8, 0.9)
    P.lathe(a, [(2.6, -0.1), (1.5, 0.7), (0.5, 1.7), (0.1, 2)], [0xE8B438, 0xF4C848], 14, 0.95)
P.slab((S['silos'][0] + 26, launch), 1.0, PLANK)
P.trestle((S['silos'][0] + 28, launch), PLANK, 5, 0.3)

print('  so far', P.m.k)
# ---- the pumpkin patch --------------------------------------------------------------------------------------------------
q, t, r = P.spot(sum(gourd) / 2)
BIG = np.array([q[0], q[1], q[2]])
A, H_ = 25.0, 17.5


def ribs_(a): return 0.9 + 0.1 * np.abs(np.sin(a * 6)) ** 0.6


def big(x, y, z):
    a = np.arctan2(z, x)
    k = ribs_(a)
    s_ = np.sqrt((x / (A * k)) ** 2 + (z / (A * k)) ** 2 + ((y - 12.5) / H_) ** 2)
    top_ = 1 - 0.18 * np.exp(-(x * x + z * z) / 40)
    out = (s_ - top_) * 17
    inn = (np.sqrt((x / (A * k - 2)) ** 2 + (z / (A * k - 2)) ** 2 + ((y - 12.5) / (H_ - 2)) ** 2) - 1) * 17
    d = np.maximum(out, -inn)
    door = np.maximum(np.hypot(x, np.maximum(y - 4.0, 0) * 1.25) - 11.2, -9 - y)
    d = np.maximum(d, -door)
    for sg in (-1, 1):                                                                                   # the face looks at whoever is gliding in
        eye = np.maximum(np.abs(x - sg * 7.2) * 1.2 + (y - 18.8) - 2.8, -(y - 16.6))
        d = np.maximum(d, -np.maximum(eye, 6 - z))
        w = np.maximum(np.hypot(z - sg * 9, y - 15) - 2.6, 0)                                                  # round windows in the sides
        d = np.maximum(d, -np.maximum(np.hypot(z - sg * 9, y - 14.5) - 2.6, 8 - np.abs(x)))
    nose = np.maximum(np.abs(x) * 1.4 + (y - 15.2) - 1.6, -(y - 14.6))
    return np.maximum(d, -np.maximum(nose, 6 - z))


def big_col(p, n):
    x, y, z = p.T
    k = (ribs_(np.arctan2(z, x)) - 0.9) / 0.1
    out = rgb(0xB84A10) * (1 - k[:, None]) + rgb(0xF4861E) * k[:, None]
    out = out * mix(0.7, 1.05, smooth(-4, 20, y))[:, None]
    inner = (np.sqrt((x / (A * ribs_(np.arctan2(z, x)) - 0.9)) ** 2 + (z / (A * ribs_(np.arctan2(z, x)) - 0.9)) ** 2 + ((y - 12.5) / (H_ - 0.9)) ** 2) < 1)
    out[inner] = rgb(0xFFC860)
    return out


P.sculpt(BIG, (-27, -8, -27), (27, 32, 27), big, big_col, math.atan2(-t[0], -t[2]), 0.6, 0.6, adaptivity=0.12)
h = BIG + UP * 26.6
P.tube([h - UP * 1.5, h + UP * 3, h + UP * 6.5 + r * 2, h + UP * 8 + r * 6], [3.0, 2.1, 1.8, 2.0], 0x6E8A3A, 9, 0.9)
P.lamp(BIG + UP * 12, 0xFFB040, 5_000_000, 44), P.lamp(BIG + UP * 6 + t * 12, 0xFFB040, 1_200_000, 26)
c.taken.append((BIG[[0, 2]], r[[0, 2]], t[[0, 2]], 24, 24))
for k in range(26):                                                                                       # seeds hanging inside
    a, u = R.uniform(0, 6.28), R.uniform(4, 14)
    o = BIG + (r * math.cos(a) + t * math.sin(a)) * u + UP * (25 - u * u * 0.03)
    n1 = R.uniform(2, 6)
    P.tube([o, o - UP * n1], 0.06, 0xF8B040, 4), P.lathe(o - UP * (n1 + 1.0), [(0.02, 0), (0.4, 0.4), (0.02, 1.2)], 0xFFF0C8, 6, 0.6)


def vine(pts, r_, n=16, leaf=1.0):
    pts = np.asarray(pts, float)
    u = np.linspace(0, 1, n)
    k = np.linspace(0, 1, len(pts))
    q_ = np.stack([np.interp(u, k, pts[:, j]) for j in range(3)], 1)
    for _ in range(2):
        q_[1:-1] = (q_[:-2] + q_[1:-1] * 2 + q_[2:]) / 4
    P.tube(q_, r_, 0x6A8A34, 7, 0.9)
    for j in range(1, n - 1):
        d = norm(np.array([R.uniform(-1, 1), R.uniform(0.2, 1), R.uniform(-1, 1)]))
        o = q_[j] + d * r_
        e = norm(np.cross(d, UP) + 1e-3)
        z_ = leaf * R.uniform(0.7, 1.4)
        f_ = [o, o + d * z_ * 0.9 + e * z_ * 0.8, o + d * z_ * 1.9, o + d * z_ * 0.9 - e * z_ * 0.8]
        col = R.choice((0x7EA03A, 0xA8AE3C, 0x5E8E38))
        P.m.face(f_, col, 0.9), P.m.face(f_[::-1], col, 0.9)


for s_ in (S['patch'][0] + 22, S['patch'][0] + 34, gourd[1] + 16, gourd[1] + 30):                               # vines that arch over the road
    a, ta, ra = P.edge(s_, -1, 3.5)
    b, _, _ = P.edge(s_ + 5, 1, 3.5)
    m_ = (a + b) / 2
    vine([a - UP * 2, a + UP * 6, m_ + UP * 12.5 - ra * 4, m_ + UP * 12 + ra * 4, b + UP * 6, b - UP * 2], 0.55, 22, 1.7)
    pumpkin(m_ + UP * 8.6 + ra * 2, 1.25, R.choice(ORANGE))
    P.tube([m_ + UP * 10.9 + ra * 2, m_ + UP * 12.4 + ra * 2], 0.16, 0x6A8A34, 5)
n_ = 0
box_ = (-318 * Z, -200 * Z, -128 * Z, -100 * Z)
for _ in range(2600):
    x, z = R.uniform(box_[0], box_[2]), R.uniform(-218 * Z, -30 * Z)
    y = P.y(x, z)
    r_ = R.choice((0.6, 0.8, 1.0, 1.0, 1.4, 2.0, 3.0))
    if y < 2 or not c.fits((x, y, z), (1, 0, 0), (r_, r_)):
        continue
    i, lat, al = L.nearest(np.array([x]), np.array([z]), P.all[(L.flags & GAP) == 0])
    if abs(al[0]) < 3 and abs(lat[0]) - (L.wr if lat[0] > 0 else L.wl)[i[0]] < r_ + 0.4:
        continue
    pumpkin((x, y - 0.15 * r_, z), r_, R.choice(ORANGE), R.uniform(0.66, 0.86), 8, True, 2)
    c.taken.append((np.array([x, z]), np.array([1, 0]), np.array([0, 1]), r_, r_))
    n_ += 1
    if n_ > 230:
        break
print('  pumpkins', n_)
P.arches(span, 24, 1.7, 5.0, 1.8, W, low=-2, trim=0xE0D2B8)

print('  so far', P.m.k)
# ---- the fair ---------------------------------------------------------------------------------------------------------------


def stall(p, x, f, w, cols, goods):
    """A striped awning over a table of produce."""
    for a in (-1, 1):
        for b in (-1, 1):
            P.beam(p + x * a * w + f * b * 1.5, p + x * a * w + f * b * 1.5 + UP * (3.0 if b > 0 else 3.9), 0.1, CREAM)
    n = max(4, round(w * 2))
    for k in range(n):
        u0, u1 = (k / n * 2 - 1) * (w + 0.3), ((k + 1) / n * 2 - 1) * (w + 0.3)
        q_ = [p + x * u0 + f * 2.3 + UP * 2.9, p + x * u1 + f * 2.3 + UP * 2.9, p + x * u1 - f * 1.8 + UP * 4.0, p + x * u0 - f * 1.8 + UP * 4.0]
        if np.cross(q_[1] - q_[0], q_[2] - q_[0])[1] < 0:
            q_ = q_[::-1]
        P.m.face(q_, cols[k % 2]), P.m.face(q_[::-1], cols[k % 2], shade=[0.7] * 4)
        v = [p + x * u0 + f * 2.3 + UP * 2.92, p + x * (u0 + u1) / 2 + f * 2.32 + UP * 2.3, p + x * u1 + f * 2.3 + UP * 2.92]
        P.m.face(v, cols[k % 2]), P.m.face(v[::-1], cols[k % 2])
    P.m.box(p + UP * 0.6, (w - 0.2, 0.75, 0.9), WOOD, x, f)
    for u in np.arange(-w + 0.7, w - 0.3, 1.25):
        P.m.box(p + x * u + f * 0.3 + UP * 1.5, (0.55, 0.18, 0.65), PLANK, x, f)
        if goods == 0:
            pumpkin(p + x * u + f * 0.3 + UP * 1.55, 0.5, R.choice(ORANGE), 0.8, 7, True, 2)
        else:
            for k in range(5):
                P.lathe(p + x * (u + (k % 3 - 1) * 0.32) + f * (0.1 + (k // 3) * 0.4) + UP * 1.62, [(0.02, 0), (0.2, 0.18), (0.02, 0.38)], (0xE03A2A, 0xF2C040, 0x9AC04A, 0x8A3A8A)[goods - 1 + k % 2 if goods < 3 else 3], 6, 0.5)


def marquee(p, x, f, a, b, h, cols):
    """A long tent with a pointed roof and its sides rolled up."""
    n = 14
    for k in range(n):
        u0, u1 = (k / n * 2 - 1) * a, ((k + 1) / n * 2 - 1) * a
        for sg in (-1, 1):
            q_ = [p + x * u0 + f * sg * b + UP * h, p + x * u1 + f * sg * b + UP * h, p + x * u1 * 0.86 + UP * h * 1.9, p + x * u0 * 0.86 + UP * h * 1.9]
            q_ = q_ if np.cross(q_[1] - q_[0], q_[2] - q_[0])[1] > 0 else q_[::-1]
            P.m.face(q_, cols[k % 2]), P.m.face(q_[::-1], cols[k % 2], shade=[0.75] * 4)
            v = [p + x * u0 + f * sg * (b + .02) + UP * h, p + x * (u0 + u1) / 2 + f * sg * (b + .02) + UP * (h - 0.9), p + x * u1 + f * sg * (b + .02) + UP * h]
            P.m.face(v, cols[(k + 1) % 2]), P.m.face(v[::-1], cols[(k + 1) % 2])
    for sg in (-1, 1):
        t_ = [p + x * sg * a + f * b + UP * h, p + x * sg * a - f * b + UP * h, p + x * sg * a * 0.86 + UP * h * 1.9]
        P.m.face(t_, cols[0]), P.m.face(t_[::-1], cols[0])
        P.tube([p + x * sg * a * 0.86, p + x * sg * a * 0.86 + UP * (h * 1.9 + 3)], 0.14, CREAM, 6)
        o = p + x * sg * a * 0.86 + UP * (h * 1.9 + 2.9)
        fl = [o, o - UP * 1.3, o - UP * 0.6 + x * 2.4]
        P.m.face(fl, GOLD), P.m.face(fl[::-1], GOLD)
        for u in np.linspace(-1, 1, 5):
            P.beam(p + x * u * a + f * sg * b - UP * 0.5, p + x * u * a + f * sg * b + UP * h, 0.1, CREAM)


fair = (S['home'][1] - 74, L.len + S['maze'][0] - 34)
awn = ((0xD8402E, CREAM), (0xE8902A, CREAM), (0x4A9A68, CREAM), (0x3E7ABA, CREAM), (0x8A4A9A, CREAM))
for sd in (-1, 1):
    s_, k = fair[0], 0
    while s_ < fair[1]:
        w = R.uniform(2.6, 3.6)
        o, t, r = P.edge(s_ + w, sd, 3.6)
        if c.fits(o, t, (w + 0.4, 2.4)):
            o[1] = P.y(o[0], o[2])
            f = -r * sd
            stall(o, np.cross(UP, f), f, w, awn[(k * 2 + (sd > 0)) % 5], k % 4 % 3)
        s_ += w * 2 + 1.6 + (7 if k % 4 == 3 else 0)
        k += 1
    for s_ in np.arange(fair[0] + 20, fair[1], 52):
        o, t, r = P.edge(s_, sd, 17)
        f = -r * sd
        if c.fits(o, t, (13, 7)):
            o[1] = P.y(o[0], o[2])
            marquee(o, np.cross(UP, f), f, 11.5, 6, 5.4, awn[R.randrange(5)])
            for k in range(3):
                e = o + t * (k - 1) * 6.5
                P.m.box(e + UP * 0.5, (2.3, 0.6, 2.3), WOOD, t, f), pumpkin(e + UP * 1.0, R.uniform(1.6, 2.1), R.choice(ORANGE))
for s_ in np.arange(fair[0] + 4, fair[1] + 14, 17):                                                           # lights back and forth across the way
    a, t, r = P.edge(s_, -1, 0.9)
    b = P.edge(s_ + 8.5, 1, 0.9)[0]
    e = P.edge(s_ + 17, -1, 0.9)[0]
    for v in (a, b):
        P.tube([v - UP * 0.5, v + UP * 8.2], 0.16, CREAM, 6)
    for u, v in ((a, b), (b, e)):
        P.string(u + UP * 8, v + UP * 8, 1.2, 12, [0xFFC050, 0xFF7A30, 0xFFE8A0], 0.17, glow=7)
for s_ in (L.len - 58, L.len - 34, L.len + 62, L.len + 36):                                                   # hay stands with a crowd on them
    for sd in (-1, 1):
        o, t, r = P.edge(s_, sd, 11)
        if c.fits(o, t, (8, 4)):
            o[1] = P.y(o[0], o[2])
            P.crowd(o, t, -r * sd, 7.5, 5, (STRAW, 0xD8A848), FALL + (0x3E7ABA, 0x4A9A68))
# The prize-winner, on its scales
for s_, sd in ((L.len + 24, -1), (L.len - 90, 1)):
    o, t, r = P.edge(s_, sd, 12)
    if c.fits(o, t, (8, 7)):
        o[1] = P.y(o[0], o[2])
        P.m.box(o + UP * 0.9, (7, 0.9, 6), WOOD, t, r), P.m.box(o + UP * 1.9, (6.4, 0.15, 5.4), RED, t, r)
        pumpkin(o + UP * 1.8, 6.4, 0xF4861E, 0.76, 12, True, 5)
        d = o - r * sd * 6.3 + UP * 2.4                                                                     # a rosette
        P.tube([d + UP * 2.2, d + UP * 2.2 - r * sd * 0.3], 1.8, 0x3E7ABA, 16), P.tube([d + UP * 2.2, d + UP * 2.2 - r * sd * 0.45], 1.1, GOLD, 16)
        for e in (-0.6, 0.6):
            P.m.box(d + t * e - UP * 0.4 - r * sd * 0.1, (0.45, 1.5, 0.08), 0x3E7ABA, t, r)

print('  so far', P.m.k)
# ---- farms, fields and woods ---------------------------------------------------------------------------------------------
P.keep(3, 0.5)
P.row(['hay', 'scarecrow', 'hay', 'well'], (S['home'][0] + 66, S['home'][1] - 70), 0, 2.4, (10, 22), 1.15, 'in', 5)
for x, z, a, nm, k in ((-150, 62, 2.9, 'barn', 1.5), (-40, 74, 3.3, 'cottage', 1.4), (40, 66, 3.0, 'barn', 1.4), (190, 40, 2.7, 'barn', 1.5), (-90, -60, 0.2, 'cottage', 1.4), (30, -44, 0.1, 'barn', 1.3), (-240, 50, 3.6, 'cottage', 1.4), (170, -305, 0.2, 'cottage', 1.4), (-120, -215, -0.2, 'barn', 1.5)):
    x, z = x * Z, z * Z
    y = P.y(x, z)
    w = P.size[nm]
    if y > 2 and c.fits((x, y, z), (math.cos(a), 0, -math.sin(a)), (w[4] * k, w[5] * k)):
        c.prop(nm, (x, y - 0.4, z), a, k)
fields = 0
for x, z, a in ((-60, 90, 0.1), (110, 80, -0.1), (-220, 88, 0.2), (240, 60, 0.1), (-60, -60, 0.1), (-150, -205, 0.1), (-60, -225, 0.3), (-250, -230, 0), (300, 30, 0), (190, -305, 0.1), (260, -260, 0), (-180, -40, 0)):
    for dx, dz, w in ((0, 0, 0), (52, 6, 1), (-52, -4, 2)):
        X, Z_ = x * Z + dx, z * Z + dz
        fields += P.patch(X, Z_, (22, 15), a, *((2.6, (0, 0, 0, 1), 0.5, 1.4), (0.05, (1, 0, 0, 0), 0.45, 2.4), (0.6, (0, 0, 0, 1), 0.2, 1.8))[w], sides=True)
print('  fields', fields)


def tree(x, z, y, h):
    P.leafy(x, z, h, R.choice(FALL), 0x6A4630, y, np.hypot(L.pos[::6, 0] - x, L.pos[::6, 2] - z).min() > 42)


n_ = 0
for _ in range(9000):
    x, z = R.uniform(-338, 324), R.uniform(-324, 99)
    y = P.y(x, z)
    if y < 1.6 or fbm(np.array([x]), 0, np.array([z]), 0.022, 2, 8)[0] < 0.46:
        continue
    if max(abs(P.y(x + 2, z) - y), abs(P.y(x, z + 2) - y)) > 2.2 or not c.fits((x, y, z), (1, 0, 0), (2.0, 2.0)):
        continue
    i, lat, al = L.nearest(np.array([x]), np.array([z]), P.all[(L.flags & GAP) == 0])
    if abs(al[0]) < 3 and abs(lat[0]) - (L.wr if lat[0] > 0 else L.wl)[i[0]] < 3.4:
        continue
    fl = P.run((launch - 4, land1 + 20))
    if np.hypot(L.pos[fl, 0] - x, L.pos[fl, 2] - z).min() < 13 and y > 6:
        continue
    tree(x, z, y - 0.2, R.uniform(8, 14))
    c.taken.append((np.array([x, z]), np.array([1, 0]), np.array([0, 1]), 1.8, 1.8))
    n_ += 1
    if n_ > 520:
        break
for _ in range(420):                                                                                     # and on into the hills
    a, d = R.uniform(0, 6.28), R.uniform(330, 620)
    x, z = math.cos(a) * d, -110 + math.sin(a) * d * 0.8
    if -345 < x < 330 and -330 < z < 105:
        continue
    tree(x, z, float(far(np.array([x]), np.array([z]))[0]) - 0.4, R.uniform(14, 24))
print('  trees', n_)
P.scatter(['cow', 'sheep', 'sheep'], 26, (-330, -90, 110, 95), lambda x, y, z: y > 4, (0.95, 1.15), 1.6, 4)
P.verge(['bush', 'rock0', 'hay', 'rock1'], 9, on('vines', 0, 0), size=(0.6, 0.9), least=1)
P.verge(['bush', 'sunflower', 'rock0', 'sunflower'], 5, on('home', 40, 0), size=(0.8, 1.2), least=1)
P.scatter(['rock0', 'rock1', 'rock2'], 60, (-330, -320, 130, -40), lambda x, y, z: -1.2 < y < 1.4, (0.6, 1.8), 1.4, 1.5)

print('  so far', P.m.k)
# ---- what there is to do -------------------------------------------------------------------------------------------------------
P.boxes(S['fair'][0] + 108, -5.4, -1.8, 1.8, 5.4)
P.boxes(S['maze'][0] + 62, -5, 0, 5)
P.boxes(S['mill'][0] - 30, -4.6, 0, 4.6)
P.boxes(S['vines'][0] + 74, -4.6, 0, 4.6)
P.boxes(S['vines'][0] + 232, -4.6, 0, 4.6)
P.boxes(gourd[1] - 8, -4.6, 0, 4.6)
P.boxes(S['home'][0] + 112, -5.2, 0, 5.2)
P.pads((S['fair'][0] + 60, 4.6), (S['maze'][0] + 22, 0), (sp[0] + 8, 7.4), (press[0] - 4, 0), (S['vines'][0] + 40, -4.4), (S['vines'][0] + 190, 4.4), (S['silos'][0] + 10, 0), (S['patch'][0] + 34, 0), (span[0] + 14, 4.6))
P.kick(S['fair'][0] + 150, -4.8), P.kick(S['vines'][0] + 112, 4.4), P.kick(S['home'][0] + 140, 4.8)
for s_, d_ in ((S['maze'][0] - 60, 4.4), (S['maze'][0] - 44, -4.4)):
    P.island(s_, d_, 1.7)
    q, t, r = P.spot(s_, d_)
    P.tube([q - r * 1.6 + UP * 1.5, q + r * 1.6 + UP * 1.5], 1.65, STRAW, 16, 0.95)
    for e in (-1, 1):
        for k in (0.5, 1.0, 1.4):
            ring = [q + r * e * 1.63 + UP * 1.5 + (t * math.cos(a) + UP * math.sin(a)) * k for a in np.linspace(0, 6.283, 15)]
            P.tube(ring, 0.05, 0xB08030, 4, caps=False)
c.mark('mover', S['home'][0] + 96, 0.6, 0.6), c.mark('mover', S['home'][0] + 130, 0.6, 0.8)
P.zone('bog', (S['home'][0] + 78, S['home'][0] + 100), (0.35, 1.0), 0.62)
P.save(0)
