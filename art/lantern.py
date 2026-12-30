"""Lantern Night: a canal town at festival time. Up the hill under the paper umbrellas, through a paper koi as long as a
street, past the great bells, and off over the lake; then skim the canal itself, under the bridges and out at the moon gate.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from place import *

T0 = 6.0
P = Place('lantern', [
    #  x     z     y    half  left   right
    (-74,   106,  T0,   9.4,  10.6, 10.6, 'festival'),
    (0,     106,  T0,   9.4,  10.6, 10.6),
    (72,    102,  T0,   9.4,  10.6, 10.6),
    (136,    84,  6.6,  9.4,  10.6, 10.6, 'umbrellas'),
    (182,    42,  9.0,  9.2,  10.4, 10.4),
    (196,   -12, 13.0,  9.2,  10.4, 10.4),
    (184,   -66, 18.0,  9.2,  10.2, 10.2, 'koi'),
    (150,  -110, 23.0,  9.2,  10.2, 10.2),
    (100,  -140, 27.6,  9.2,  10.2, 10.2),
    (46,   -154, 31.0,  9.4,  10.8, 10.8, 'bells'),
    (0,    -156, 32.0,  9.4,  10.8, 10.8),
    (-44,  -154, 32.0,  9.4,  10.8, 10.8),
    (-108, -150, 21.0,  9.4,  10.8, 10.8),
    (-172, -142,  7.0,  9.8,  11.4, 11.4, 'quay'),
    (-224, -122,  6.0,  9.6,  11.2, 11.2),
    (-246,  -78,  5.6,  9.4,  11.0, 11.0),
    (-220,  -38,  3.4,  9.4,  11.0, 11.0),
    (-168,  -26,  0.7,  9.8,  11.4, 11.4, 'canal'),
    (-104,  -32,  0.5,  9.8,  11.4, 11.4),
    (-40,   -22,  0.5,  9.8,  11.4, 11.4),
    (26,    -32,  0.6,  9.8,  11.4, 11.4),
    (76,    -20,  3.2,  9.4,  10.8, 10.8, 'moon'),
    (106,    14,  T0,   9.4,  10.6, 10.6),
    (82,     44,  T0,   9.2,  10.4, 10.4, 'market'),
    (30,     46,  T0,   9.2,  10.4, 10.4),
    (-40,    42,  T0,   9.2,  10.4, 10.4),
    (-108,   48,  T0,   9.2,  10.4, 10.4),
    (-158,   47,  T0,   9.2,  10.6, 10.6),
    (-189,   55,  T0,   9.2,  10.6, 10.6),
    (-202,   77,  T0,   9.2,  10.6, 10.6),
    (-189,   99,  T0,   9.2,  10.6, 10.6),
    (-158,  107,  T0,   9.4,  10.6, 10.6),
], ['coast', 'sakura'], seed=33)
L, S, c, R, on = P.L, P.S, P.c, P.R, P.on
RED, INK, GOLD, PAPER, WOOD, TILE, DARKW, PLASTER, STONE_ = 0xD8362E, 0x2A2630, 0xE8B848, 0xFFE2B0, 0x7A4A32, 0x4A5270, 0x4A3230, 0xE8DCCB, 0x8E8A9A
LANT = (0xFF5A38, 0xFFB040, 0xFFE6C0, 0xFF7A9A, 0xFF5A38)
ex, ez = np.array([1.0, 0, 0]), np.array([0, 0, 1.0])
V = lambda x, y, z: np.array([x, y, z], float)

P.flat(on('festival', -60, 0))
canal = on('canal', -14, -12)
P.deck(canal)
P.unseen.append(canal)
c.mark('hover', canal[0] + 4, 0, canal[1] - 6)
koi = on('koi', 6, -6)
P.indoor(koi, 0.75, 10)
launch, land1 = S['quay'][0] - 122, S['quay'][0] - 4
P.flight(launch, land1, ((0.25, 4, 1.0), (0.52, -4, 1.6), (0.78, 3, 0.8)))
P.deck((launch - 30, launch))
LAKE = (-104, -170)


def water(x, z):
    """How far out of the canal or the lake a spot is."""
    k = P.run((canal[0] - 10, canal[1] + 6))[::3]
    d = np.full(np.shape(x), 1e9)
    for i in k:
        d = np.minimum(d, np.hypot(x - L.pos[i, 0], z - L.pos[i, 2]))
    lake = (np.hypot((x - LAKE[0]) / 62, (z - LAKE[1]) / 76) - 1) * 62 + 9 * (fbm(x, 0, z, 0.03, 2, 4) - 0.5)
    arm = np.maximum(np.abs(x + 126 + 0.1 * z) - 12, np.maximum(z + 20, -110 - z))                # joins the two
    return np.minimum(np.minimum(d - 15.5, lake), arm)


def height0(x, z):
    n = fbm(x, 0, z, 0.017, 4, 5)
    hill = smooth(-24, -120, z) * smooth(-74, -20, x) * 28 + smooth(120, 180, x) * smooth(110, -40, z) * 10
    y = 5.7 + hill * (0.8 + 0.4 * n) + smooth(230, 330, x) * 12 * n + 10 * smooth(-200, -280, z) * n + 1.6 * (n - 0.45) * smooth(140, 175, np.abs(z - 40))
    return mix(-2.6, y, smooth(0, 1.2, water(x, z)))


ground = P.settle(height0, 26, 4, low=0.25)
g = P.land((-285, -6, -290), (270, 62, 165), lambda x, z: np.where(water(x, z) < 1.2, np.minimum(ground(x, z), height0(x, z)), ground(x, z)))
P.roads(slope=lambda s: 1.2 if S['umbrellas'][0] < s < launch else 0.7, side=1.7, open_=0.5, cliffs=0.3)


def weigh(p, n, shade):
    x, y, z = p.T
    soil, grow, rock, _ = P.wild(p, n, shade, (0.8, 2.0), (0.8, 0.6), bare=0.15)
    town = smooth(3.0, 4.5, y) * smooth(9.4, 8.2, y) * (z > -60) * (x < 128) * smooth(-262, -240, x) * smooth(-62, -56, z)
    bed = smooth(0.4, -0.4, y)
    grow = grow * (1 - bed)
    return (soil + bed * 0.6) * (1 - town), grow * (1 - town), rock * (1 - town), town


P.skin(weigh, 0.05)


def far(x, z):
    away = np.maximum(np.maximum(-285 - x, x - 270), np.maximum(-290 - z, z - 165))
    return height0(x, z) + smooth(10, 330, away) * 200 * np.maximum(fbm(x, 0, z, 0.0062, 4, 40) - 0.3, 0)


P.hills(far, (-1050, -1050, 1050, 950), 13, weigh)

# ---- the road ------------------------------------------------------------------------------------
P.lay((1, (launch - 30, launch + 1), 2), (1, koi, 3), (2, on('umbrellas', 10, 0), 14), (2, on('quay', 20, 0), 14), soft=0)
P.walls()
rail = ([(0.0, 0.16, 0.3, INK), (0.5, 0.64, 0.12, RED), (1.0, 1.18, 0.18, RED)], (4, 1.45, 0.17, RED, INK))
low = ([(-0.4, 0.62, 0.5, STONE_), (0.62, 0.8, 0.62, 0xB4AEBC)],)
P.fence((L.len - 90, L.len + S['umbrellas'][0]), 0, *low), P.fence((S['umbrellas'][0], koi[0] - 2), 0, *rail), P.fence((koi[1] + 2, launch - 1), 0, *rail)
P.fence((land1, canal[0] + 2), 0, *rail), P.fence((canal[1] - 2, S['market'][0]), 0, *low), P.fence((S['market'][0], L.len - 90), 0, *low)
P.curb((RED, PAPER), skip=(koi, (launch - 26, land1 + 6), canal))
for sp in (on('festival'), on('market', 6, 0)):
    P.sides(sp, 0.6, 0.3, 0xFFD890, 0.5)
for s_ in np.arange(L.len + 30, L.len + S['umbrellas'][0] - 10, 26):                               # blossoms chalked on the paving
    for k in range(5):
        a = k * 2 * math.pi / 5
        P.disc(s_ + 1.3 * math.cos(a), 1.3 * math.sin(a), 1.0, 0xFF9AB8, 0.5, 12)
    P.disc(s_, 0, 0.6, 0xFFE8B0, 0.8, 10, 0.03)
P.keep(3, 0.5)
P.sky((0, launch), 11.6, 4), P.sky((launch, land1), 17, 6), P.sky((land1, L.len), 11.8, 4), P.sky(canal, 17.5, 4), P.sky(koi, 17, 4)


# ---- paper lanterns ---------------------------------------------------------------------------------
def lantern(p, r=0.5, col=LANT[0], tall=1.25, lit=0, sides=10):
    """Hung from p."""
    b = p - UP * r * (tall * 2 + 0.3)
    P.lathe(b, [(r * 0.45, 0), (r * 0.9, r * 0.4), (r, r * tall), (r * 0.9, r * (tall * 2 - 0.4)), (r * 0.45, r * tall * 2)], [tint(col, 0, 0.12), col, tint(col, 0xFFFFFF, 0.12), col], sides, 0.62, GLOW)
    for y in (0, tall * 2):
        P.lathe(b + UP * r * y, [(r * 0.5, -r * 0.1), (r * 0.5, r * 0.14), (0.01, r * 0.14)], INK, 8, 0.7)
    if lit:
        P.lamp(b, col, lit, 24)


def swag(a, b, sag, n, r=0.42, cols=LANT):
    pts = [mix(a, b, t) - UP * sag * 4 * t * (1 - t) for t in np.linspace(0, 1, n + 2)]
    P.tube(pts, 0.04, INK, 4)
    for k, p in enumerate(pts[1:-1]):
        lantern(p, r * R.uniform(0.85, 1.2), cols[(k * 3 + int(abs(a[0]))) % len(cols)], sides=8)


def roof(p, x, f, w, d, rise, col=TILE, lift=0.9, hip=0.55, under=0x5A3A34):
    """Tiles that sweep up at the corners. p: middle of the eaves; w, d: half sizes along x and f."""
    n, m = 9, 5
    for sd, (ax, out, aw, od) in enumerate(((x, f, w, d), (x, -f, w, d), (f, x, d, w), (f, -x, d, w))):
        ridge = w * (1 - hip) if sd < 2 else 0.0
        U, T_ = np.meshgrid(np.linspace(-1, 1, n), np.linspace(0, 1, m), indexing='ij')
        half = aw * (1 - T_) + (ridge if sd < 2 else 0.02) * T_
        back = od * (1 - T_) + (0 if sd < 2 else w * (1 - hip)) * T_
        y = rise * T_ ** 1.5 + lift * np.abs(U) ** 3 * (1 - T_) ** 2
        q = p + ax * (U * half)[..., None] + out * back[..., None] + UP * y[..., None]
        for s_ in (0, 1):
            k = np.arange(n * m).reshape(n, m)
            a, b, e, g_ = k[:-1, :-1].ravel(), k[1:, :-1].ravel(), k[1:, 1:].ravel(), k[:-1, 1:].ravel()
            tri = np.concatenate([np.stack([a, b, e], 1), np.stack([a, e, g_], 1)])
            v = q.reshape(-1, 3) - UP * 0.22 * s_
            nn = np.cross(v[tri[4][1]] - v[tri[4][0]], v[tri[4][2]] - v[tri[4][0]])
            if (nn[1] > 0) == bool(s_):
                tri = tri[:, ::-1]
            c_ = np.ones((n * m, 4))
            c_[:, :3] = rgb(under if s_ else col) * (1 if s_ else 0.86 + 0.28 * T_.ravel()[:, None])
            P.m.add(v, norm(out * 0.6 + UP) * (-1 if s_ else 1), c_, (0.5, 0), tri)
        for i in range(0, n):                                                            # rolls of tile
            if i % 2 == 0:
                P.tube([q[i, j] + UP * 0.05 for j in range(m)], 0.13, tint(col, 0xFFFFFF, 0.12), 4, 0.5, caps=False)
        P.tube([q[i, 0] - UP * 0.02 for i in range(n)], 0.17, tint(col, 0xFFFFFF, 0.2), 5, 0.5, caps=False)
    r0, r1 = p - x * w * (1 - hip) + UP * rise, p + x * w * (1 - hip) + UP * rise
    P.beam(r0 - x * 0.5 + UP * 0.2, r1 + x * 0.5 + UP * 0.2, (0.34, 0.4), tint(col, 0, 0.25))
    for e, s_ in ((r0, -1), (r1, 1)):
        P.tube([e + x * s_ * 0.3 + UP * 0.3, e + x * s_ * 0.9 + UP * 0.8, e + x * s_ * 0.7 + UP * 1.6], [0.3, 0.24, 0.08], GOLD, 6, 0.4)


def house(o, x, f, w, d, floors=2, k=0, h=3.9, shop=True):
    """A merchant's house, its front edge centred on o."""
    wall = (PLASTER, 0xC8A888, 0x8E6A58, 0xD8C8B8)[k % 4]
    tile = (TILE, 0x3E5E6E, 0x5A4A66)[k % 3]
    m = o - f * d
    P.m.box(m - UP * 1.2, (w + 0.2, 1.3, d + 0.2), STONE_, x, f)
    for fl in range(floors):
        s_ = 1 - 0.1 * fl
        y = fl * h
        ww, dd = w * s_, d * s_
        P.m.box(m + UP * (y + h / 2), (ww, h / 2, dd), wall if fl else 0x8A5A40, x, f, 0.9, foot=0.7)
        for out, along, a, b, face_ in ((f, x, dd, ww, True), (x, f, ww, dd, False), (-x, f, ww, dd, False)):
            nn = max(2, round(b / 1.7))
            for j in range(nn + 1):
                P.beam(m + out * (a + 0.04) + along * b * (2 * j / nn - 1) + UP * y, m + out * (a + 0.04) + along * b * (2 * j / nn - 1) + UP * (y + h), 0.13, DARKW)
            P.beam(m + out * (a + 0.05) - along * b + UP * (y + h - 0.2), m + out * (a + 0.05) + along * b + UP * (y + h - 0.2), 0.16, DARKW)
            for j in range(nn):
                if R.random() < (0.85 if face_ else 0.4):
                    q = m + out * (a + 0.03) + along * b * ((2 * j + 1) / nn - 1) + UP * (y + h * (0.5 if fl or not face_ else 0.42))
                    hh = h * (0.24 if fl or not face_ else 0.36)
                    P.m.box(q, (b / nn - 0.3, hh, 0.05), (0xFFCE84, 0xFFB860, 0xFFDCA0)[R.randrange(3)], along, out, 0.6, GLOW)
                    if face_:
                        for u in (-0.33, 0, 0.33):
                            P.beam(q + along * u * 2 * (b / nn - 0.3) - UP * hh + out * 0.08, q + along * u * 2 * (b / nn - 0.3) + UP * hh + out * 0.08, 0.05, DARKW)
                        P.beam(q - along * (b / nn - 0.3) + out * 0.08, q + along * (b / nn - 0.3) + out * 0.08, 0.05, DARKW)
        top = m + UP * (y + h)
        if fl < floors - 1:
            for sg, out, along, a, b in ((1, f, x, dd, ww), (1, x, f, ww, dd), (1, -x, f, ww, dd)):               # a skirt of tiles
                q = [top + out * (a + 1.5) - along * (b + 1.5) - UP * 0.5, top + out * (a + 1.5) + along * (b + 1.5) - UP * 0.5, top + out * (a - 0.2) + along * b + UP * 0.35, top + out * (a - 0.2) - along * b + UP * 0.35]
                q = q if np.cross(q[1] - q[0], q[2] - q[0])[1] > 0 else q[::-1]
                P.m.face(q, tile, 0.5), P.m.face([v - UP * 0.14 for v in q][::-1], 0x5A3A34)
        else:
            roof(top - UP * 0.1, x, f, ww + 1.5, dd + 1.5, 2.6 + 0.12 * w, tile)
    if shop:
        cl = (RED, 0x2E5AA8, 0x3E8A5A, 0x8A4AA0)[R.randrange(4)]
        for j in range(4):                                                                                              # split curtains, and lanterns by the door
            P.m.box(o + x * (j - 1.5) * w * 0.36 + UP * h * 0.76 + f * 0.28, (w * 0.165, h * 0.13, 0.04), cl, x, f)
        for sg in (-1, 1):
            lantern(o + x * sg * w * 0.86 + UP * h * 0.92 + f * 0.7, 0.55, LANT[k % 5])


def stall(o, x, f, col, k=0):
    P.m.box(o + UP * 0.7 - f * 0.9, (2.3, 0.75, 0.8), WOOD, x, f)
    for a in (-1, 1):
        for b in (0, 1):
            P.beam(o + x * a * 2.3 - f * b * 2.4, o + x * a * 2.3 - f * b * 2.4 + UP * (3.3 - b * 0.0), 0.1, DARKW)
    n = 6
    for j in range(n):
        a0, a1 = -2.6 + 5.2 * j / n, -2.6 + 5.2 * (j + 1) / n
        q = [o + x * a0 + f * 0.8 + UP * 2.8, o + x * a1 + f * 0.8 + UP * 2.8, o + x * a1 - f * 1.1 + UP * 3.9, o + x * a0 - f * 1.1 + UP * 3.9]
        b = [o + x * a0 - f * 3 + UP * 2.8, o + x * a1 - f * 3 + UP * 2.8, o + x * a1 - f * 1.1 + UP * 3.9, o + x * a0 - f * 1.1 + UP * 3.9]
        for v in (q, b):
            v = v if np.cross(v[1] - v[0], v[2] - v[0])[1] > 0 else v[::-1]
            P.m.face(v, (col, PAPER)[j % 2], 0.9), P.m.face(v[::-1], tint((col, PAPER)[j % 2], 0, 0.3), 0.9)
    for j in range(5):                                                                                                                # what it sells
        p = o + x * (j - 2) * 0.85 + UP * 1.45 - f * 0.7
        if k % 3 == 0:
            P.lathe(p, [(0.02, 0), (0.34, 0.2), (0.34, 0.45), (0.02, 0.7)], (0xFF5A5A, 0xFFB040, 0x8AD060)[j % 3], 7, 0.4)
        elif k % 3 == 1:
            P.lathe(p, [(0.3, 0), (0.36, 0.4), (0.02, 0.5)], (0xE8D0B0, RED)[j % 2], 8, 0.7)
        else:
            P.cog(p + UP * 0.5, f, 0.42, 8, 0.12, (0xFF7AB0, 0x5AC8F0, 0xFFD040, 0x9A7AE0, 0x7AD070)[j])
    for a in (-1.7, 0, 1.7):
        lantern(o + x * a + f * 0.7 + UP * 2.8, 0.36, LANT[(k + int(a)) % 5], sides=7)
    P.lathe(o - f * 1.9, [(0.42, 0), (0.46, 0.7), (0.22, 1.5)], R.choice((0x2E5AA8, RED, 0x3E8A5A)), 8, 0.9), P.lathe(o - f * 1.9 + UP * 1.45, [(0.05, 0), (0.34, 0.3), (0.34, 0.5), (0.05, 0.8)], 0xF0C8A0, 8)


# ---- the two streets ----------------------------------------------------------------------------------------
def street(a, b, sides_=(-1, 1), stalls=True, off=0.9):
    s_, k = a, R.randrange(5)
    while s_ < b:
        for sd in sides_:
            w = R.uniform(5.4, 7.4)
            d = R.uniform(4.6, 5.8)
            o, t, r = P.edge(s_ + w, sd, off + (3.6 if stalls and (k + sd) % 2 else 0))
            y = P.y(o[0] + r[0] * sd * d, o[2] + r[2] * sd * d)
            if y > 3 and c.fits(o + r * sd * (d + 0.4), t, (w + 0.7, d + 0.7)):
                o[1] = max(y, o[1] - 0.6) - 0.1
                house(o, np.cross(UP, -r * sd), -r * sd, w, d, 2 if R.random() < 0.72 else 3 if R.random() < 0.5 else 1, k + (sd > 0) * 3)
                if stalls and (k + sd) % 2:
                    q = P.edge(s_ + w, sd, 1.2)[0]
                    stall(q, np.cross(UP, -r * sd), -r * sd, (RED, 0x2E5AA8, 0x3E8A5A, 0xE88A2A)[k % 4], k)
        s_, k = s_ + 15.6, k + 1


street(L.len - 84, L.len + S['umbrellas'][0] - 4), street(S['market'][0] + 4, S['market'][1] - 70)
for sp in ((L.len - 84, L.len + S['umbrellas'][0]), (S['market'][0] + 2, S['market'][1] - 84)):
    for j, s_ in enumerate(np.arange(sp[0], sp[1], 13)):
        a, b = P.edge(s_, -1, 0.3, 8.6)[0], P.edge(s_, 1, 0.3, 8.6)[0]
        for q in (a, b):
            P.tube([q - UP * 9.5, q + UP * 0.4], 0.14, DARKW, 6)
        swag(a, b, 1.5, 9, 0.52)
        if j % 2 == 0:
            P.lamp((a + b) / 2 - UP * 2.6, 0xFFA050, 3_000_000, 30)
for s_ in np.arange(canal[0] + 26, canal[1] - 10, 15.8):                                                            # and along the waterside
    for sd in (-1, 1):
        w, d = R.uniform(5.4, 7), 5
        o, t, r = P.edge(s_, sd, 10.4)
        q = o + r * sd * d
        if P.y(q[0], q[2]) > 4 and c.fits(q + r * sd, t, (w + 0.7, d + 0.7)):
            o[1] = P.y(q[0], q[2]) - 0.1
            house(o, np.cross(UP, -r * sd), -r * sd, w, d, 2 if R.random() < 0.6 else 3, int(s_ + sd) % 7)
n_ = 0
for _ in range(900):                                                                                                                            # houses to fill the town
    x, z = R.uniform(-236, 124), R.uniform(-50, 150)
    w, d = R.uniform(5, 7.4), R.uniform(4.6, 6)
    a = R.choice((0, math.pi / 2)) + R.uniform(-0.1, 0.1)
    e, f = V(math.cos(a), 0, math.sin(a)), V(-math.sin(a), 0, math.cos(a))
    ys = [P.y(x + e[0] * w * u + f[0] * d * v, z + e[2] * w * u + f[2] * d * v) for u in (-1, 1) for v in (-1, 1)]
    if min(ys) > 4.6 and max(ys) < 8 and c.fits((x, 0, z), e, (w + 0.8, d + 0.8)):
        house(V(x, min(ys), z) + f * d, e, f, w, d, R.choice((1, 2, 2)), _ % 7, shop=False)
        n_ += 1
    if n_ > 26:
        break
for sd, s_ in ((1, L.len - 30), (-1, L.len + 100)):
    pass

# ---- the canal -----------------------------------------------------------------------------------------------------------------------
idx = P.run((canal[0] - 8, canal[1] + 2))
for sd in (-1, 1):                                                                                                                                 # dressed stone banks
    pts = [L.pos[i] + L.right[i] * sd * 16.6 for i in idx[::3]]
    for a, b in zip(pts, pts[1:]):
        if P.y(*(a + (a - L.pos[idx[0]]) * 0)[[0, 2]]) < 1 and P.y(*(b)[[0, 2]]) < 1 and False:
            continue
        i = np.argmin(np.hypot(L.pos[:, 0] - a[0], L.pos[:, 2] - a[2]))
        o = a + L.right[i] * sd * 4
        if P.y(o[0], o[2]) < 3.4:
            continue
        q = [V(a[0], -2.6, a[2]), V(b[0], -2.6, b[2]), V(b[0], 5.6, b[2]), V(a[0], 5.6, a[2])]
        P.stone(q if np.cross(q[1] - q[0], q[2] - q[0]) @ (-L.right[i] * sd) > 0 else q[::-1], norm(b - a), (1, 0, 0))
        m_, e = (a + b) / 2, norm((b - a) * [1, 0, 1])
        P.m.box(V(m_[0], 5.7, m_[2]) + L.right[i] * sd * 0.9, (np.linalg.norm((b - a)[[0, 2]]) / 2 + 0.05, 0.22, 1.3), 0xB4AEBC, e, L.right[i])
        P.beam(V(a[0], 7.0, a[2]) + L.right[i] * sd * 0.6, V(b[0], 7.0, b[2]) + L.right[i] * sd * 0.6, 0.1, RED)
        P.beam(V(a[0], 5.8, a[2]) + L.right[i] * sd * 0.6, V(a[0], 7.2, a[2]) + L.right[i] * sd * 0.6, 0.13, RED)
for k, s_ in enumerate(np.arange(canal[0] + 3, canal[1] - 2, 3.4)):                                                                             # lanterns afloat, for a rail
    for sd in (-1, 1):
        o, t, r = P.edge(s_, sd, 0.3)
        o[1] = 0.0
        P.m.box(o + UP * 0.1, (0.62, 0.12, 0.62), WOOD, t, r), P.m.box(o + UP * 0.75, (0.46, 0.52, 0.46), LANT[(k + (sd > 0)) % 5], t, r, 0.6, GLOW)
        P.m.box(o + UP * 1.32, (0.54, 0.07, 0.54), INK, t, r)
    if k % 9 == 0:
        P.lamp(P.edge(s_, 1 if k % 2 else -1, -1, 3)[0], 0xFFA050, 1_600_000, 26)


def bridge(s_, wide=2.6, high=5.6):
    """A red bridge, arched over the water."""
    q, t, r = P.spot(s_)
    n = 22
    pts = [q * [1, 0, 1] + r * (-22 + 44 * i / n) + UP * (5.8 + high * math.sin(math.pi * i / n)) for i in range(n + 1)]
    for a, b in zip(pts, pts[1:]):
        P.beam(a, b, (wide, 0.3), WOOD)
        for sg in (-1, 1):
            P.beam(a + t * sg * wide - UP * 0.4, b + t * sg * wide - UP * 0.4, (0.25, 0.5), RED), P.beam(a + t * sg * wide + UP * 1.4, b + t * sg * wide + UP * 1.4, 0.13, RED), P.beam(a + t * sg * wide + UP * 0.8, b + t * sg * wide + UP * 0.8, 0.08, RED)
    for i in range(0, n + 1, 2):
        for sg in (-1, 1):
            P.beam(pts[i] + t * sg * wide, pts[i] + t * sg * wide + UP * 1.7, 0.16, RED)
            if i % 4 == 0:
                P.lathe(pts[i] + t * sg * wide + UP * 1.7, [(0.2, 0), (0.26, 0.3), (0.02, 0.6)], GOLD, 8, 0.4)
            if i % 4 == 2 and 4 < i < n - 3:
                lantern(pts[i] + t * sg * wide - UP * 0.8, 0.55, LANT[i % 5])
    for i in range(3, n - 2, 2):
        if R.random() < 0.8:
            p = pts[i] + t * R.uniform(-1, 1) + UP * 0.3
            P.lathe(p, [(0.42, 0), (0.46, 0.7), (0.22, 1.5)], R.choice((0x2E5AA8, RED, 0x3E8A5A, 0xE88A2A, 0x8A5AC0)), 8, 0.9), P.lathe(p + UP * 1.45, [(0.05, 0), (0.34, 0.3), (0.34, 0.5), (0.05, 0.8)], 0xF0C8A0, 8)
    c.taken.append((q[[0, 2]], r[[0, 2]], t[[0, 2]], 24, 3))


for s_ in (canal[0] + 58, canal[0] + 122, canal[0] + 186):
    bridge(s_)
for k in range(260):                                                                                                                                            # candles in paper boats, and lily pads
    x, z = R.uniform(-200, 60), R.uniform(-240, 0)
    if P.y(x, z) < -1.2 and c.fits((x, 0, z), (1, 0, 0), (0.8, 0.8)):
        col = LANT[k % 5]
        P.m.box(V(x, 0.12, z), (0.6, 0.12, 0.6), WOOD), P.m.box(V(x, 0.7, z), (0.42, 0.48, 0.42), col, rough=0.6, code=GLOW)
for x, z, a in ((-60, -190, 0.4), (-130, -200, 1.4), (-104, -118, 2.2), (-150, -100, 0.2), (-126, -62, 1.5)):                              # pleasure boats
    p, d = V(x, 0, z), V(math.cos(a), 0, math.sin(a))
    e = np.cross(UP, d)
    if P.y(x, z) < -1 and c.fits(p, d, (8, 3)):
        for u0, u1, w0, w1, y0, y1 in ((-7.5, -4, 1.2, 2.2, 1.6, 1.0), (-4, 4, 2.2, 2.2, 1.0, 1.0), (4, 8.5, 2.2, 0.5, 1.0, 2.0)):
            for sg in (-1, 1):
                q = [p + d * u0 + e * sg * w0 * 0.7 - UP * 0.4, p + d * u1 + e * sg * w1 * 0.7 - UP * 0.4, p + d * u1 + e * sg * w1 + UP * y1, p + d * u0 + e * sg * w0 + UP * y0]
                q = q if np.cross(q[1] - q[0], q[2] - q[0]) @ (e * sg) > 0 else q[::-1]
                P.m.face(q, 0x6A3A2E), P.m.face(q[::-1], 0x8A5A40)
            q = [p + d * u0 + e * w0 + UP * 0.6, p + d * u1 + e * w1 + UP * 0.6, p + d * u1 - e * w1 + UP * 0.6, p + d * u0 - e * w0 + UP * 0.6]
            P.m.face(q if np.cross(q[1] - q[0], q[2] - q[0])[1] > 0 else q[::-1], WOOD)
        for u in (-3.4, 3.4):
            for sg in (-1, 1):
                P.beam(p + d * u + e * sg * 1.7 + UP * 0.6, p + d * u + e * sg * 1.7 + UP * 3.6, 0.1, RED)
        roof(p + UP * 3.5, d, e, 4.6, 2.7, 1.3, 0x8A3A34, 0.4)
        for u in np.linspace(-4, 4, 6):
            for sg in (-1, 1):
                lantern(p + d * u + e * sg * 2.5 + UP * 3.5, 0.36, LANT[int(u + 5) % 5], sides=7)

# ---- umbrellas over the bend ---------------------------------------------------------------------------------------------------------------


def umbrella(p, r, tilt, cols, stem, lit=0):
    """Paper on split bamboo. p: its top, tilt: which way it leans, stem: where its handle stands."""
    ax = norm(UP + tilt)
    u = norm(np.cross(ax, [1, 0, 0]))
    v = np.cross(ax, u)
    n = 28
    at = lambda a, q: p + (u * math.cos(a) + v * math.sin(a)) * q * r - ax * r * 0.34 * q ** 1.25
    for i in range(n):
        a, b = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n
        for k, (q0, q1) in enumerate(((0.03, 0.34), (0.34, 0.62), (0.62, 0.86), (0.86, 1.0))):
            f = [at(a, q0), at(b, q0), at(b, q1), at(a, q1)]
            f = f if np.cross(f[1] - f[0], f[2] - f[0]) @ ax > 0 else f[::-1]
            col = cols[k % len(cols)]
            P.m.face(f, col, 0.7, shade=[1.0 if i % 2 else 0.9] * 4), P.m.face([w - ax * 0.05 for w in f[::-1]], tint(col, 0xFFD8A0, 0.35), 0.38, GLOW)
        if i % 2 == 0:
            P.beam(at(a, 0.05) - ax * 0.14, at(a, 1.0) - ax * 0.14, 0.07, DARKW)
            P.beam(at(a, 0.5) - ax * 0.2, p - ax * r * 0.62, 0.045, DARKW)
    P.lathe(p, [(0.5, -0.3), (0.36, 0.3), (0.02, 0.9)], INK, 8)
    P.tube([p, p - ax * r * 0.8, stem], [0.2, 0.22, 0.26], 0xB08A4A, 8)
    if lit:
        P.lamp(p - ax * r * 0.7, 0xFFC080, lit, 26)


PALS = ((RED, PAPER, RED, RED), (0x3A5AB0, 0xD8E4F8, 0x3A5AB0, PAPER), (0xE88A2A, PAPER, 0xE8B048, RED), (0x8A4AA8, 0xF0D8F0, 0x8A4AA8, 0xFF9AC0), (0x2E8A7A, PAPER, 0x2E8A7A, 0xE8B848))
for k, s_ in enumerate(np.arange(S['umbrellas'][0] + 16, koi[0] - 16, 10.5)):
    sd = 1 if k % 2 else -1
    o, t, r = P.edge(s_, sd, 1.4)
    top = P.spot(s_, sd * 5.2)[0] + UP * (13.0 + 1.6 * math.sin(k * 1.9))
    umbrella(top, R.uniform(8.0, 9.6), -r * sd * 0.12 + t * 0.06 * math.sin(k), PALS[k % 5], o - UP * 1.0, 2_600_000 if k % 2 else 0)

# ---- the paper koi ----------------------------------------------------------------------------------------------------------------------------------
ks = np.linspace(koi[0], koi[1], 46)
nr = 26
ang = np.linspace(-0.5, math.pi + 0.5, nr + 1)                                                                                                                       # open below, where the road is


def koi_ring(u):
    """Half width and height of the fish, u of the way from its mouth to its tail."""
    w = np.interp(u, [0, 0.06, 0.2, 0.45, 0.75, 1.0], [12.2, 13.4, 15.2, 15.0, 13.6, 11.6])
    h = np.interp(u, [0, 0.06, 0.2, 0.45, 0.75, 1.0], [13.2, 15.6, 18.0, 17.4, 14.6, 12.2])
    return w, h


rings = []
for k, s_ in enumerate(ks):
    q, t, r = P.spot(s_)
    w, h = koi_ring(k / 45)
    rings.append([q + r * w * math.cos(a) / math.cos(0.0) + UP * (h * math.sin(a) if a > 0 and a < math.pi else 5 * math.sin(a)) for a in ang])
for k in range(45):
    for j in range(nr):
        f = [rings[k][j], rings[k + 1][j], rings[k + 1][j + 1], rings[k][j + 1]]
        m_ = sum(f) / 4
        out = m_ - P.spot((ks[k] + ks[k + 1]) / 2)[0] - UP * 4
        f = f if np.cross(f[1] - f[0], f[2] - f[0]) @ out > 0 else f[::-1]
        a = (ang[j] + ang[j + 1]) / 2
        v = fbm(np.array(k * 0.16), np.array(j * 0.13), np.array(2.0), 1.0, 3, 12)
        head = k < 7
        base = 0xFFF0DC if (v < 0.5 or head and abs(a - math.pi / 2) > 0.5) else 0xFF6430
        col = tint(base, 0xFFC060, 0.12 * ((k + j) % 2))
        if not head and (k + 2 * j) % 4 == 0:
            col = tint(col, 0xE05020, 0.14)
        P.m.face(f, col, 0.5, GLOW), P.m.face(f[::-1], tint(col, 0xFF9A50, 0.3), 0.32, GLOW)
for k in range(0, 46, 3):                                                                                                                                                    # its bamboo ribs
    P.tube([v * 0.995 + (P.spot(ks[k])[0] + UP * 4) * 0.005 for v in rings[k]], 0.16, 0x8A5A34, 5, caps=False)
for j in range(2, nr, 4):
    P.tube([rings[k][j] * 0.995 + (P.spot(ks[k])[0] + UP * 4) * 0.005 for k in range(0, 46, 2)], 0.12, 0x8A5A34, 5, caps=False)
for a, b in zip(ks, ks[1:]):                                                                                                                                                                   # boards out to its sides
    for sd in (-1, 1):
        f = [P.edge(a, sd, 0.0, 0.0)[0], P.edge(b, sd, 0.0, 0.0)[0], P.edge(b, sd, 6, 0.5)[0], P.edge(a, sd, 6, 0.5)[0]]
        P.m.face(f if np.cross(f[1] - f[0], f[2] - f[0])[1] > 0 else f[::-1], 0x8E4634, 0.8)
P.tube(rings[0], 0.95, 0xFF7A48, 8, 0.6, GLOW), P.tube(rings[1], 0.4, GOLD, 6, 0.4), P.tube(rings[-1], 0.5, GOLD, 6, 0.4)
q, t, r = P.spot(ks[4])
for sd in (-1, 1):
    w, h = koi_ring(4 / 45)
    e = q + r * sd * w * 0.86 + UP * h * 0.62                                                                                                                                                # eyes, whiskers and fins
    out = norm(r * sd + UP * 0.4 - t * 0.5)
    P.lathe(e, [(0.02, -2.4), (1.7, -1.7), (2.4, 0), (1.7, 1.7), (0.02, 2.4)], 0xFFF6E0, 14, 0.7, GLOW)
    P.lathe(e + out * 1.35, [(0.02, -1.4), (1.0, -1.0), (1.4, 0), (1.0, 1.0), (0.02, 1.4)], INK, 12, 0.2)
    b = P.spot(ks[1])[0] + r * sd * 12.6 + UP * 7
    P.tube([b, b + r * sd * 3 - t * 3 - UP * 0.5, b + r * sd * 4.6 - t * 7 - UP * 3.4, b + r * sd * 4 - t * 10 - UP * 4.2], [0.5, 0.42, 0.3, 0.08], GOLD, 7, 0.4)
    for at_, ln, up in ((13, 13, -1.0), (30, 9, -0.5)):
        o, t2, r2 = P.spot(ks[at_])
        w, _ = koi_ring(at_ / 45)
        root = o + r2 * sd * w * 0.98 + UP * 3.4
        for i in range(7):
            a0, a1 = -0.2 + i * 0.17, -0.2 + (i + 1) * 0.17
            tip = lambda a: root + (r2 * sd * math.cos(a) + t2 * math.sin(a)) * ln * (1 - 0.1 * (i % 2)) + UP * (up * ln * 0.3)
            f = [root + t2 * i * 0.6, tip(a0), tip(a1), root + t2 * (i + 1) * 0.6]
            for v in (f, f[::-1]):
                P.m.face(v, (0xFF8A50, 0xFFE0C0)[i % 2], 0.45, GLOW)
            P.beam(f[0], f[1], 0.09, 0x8A5A34)
for i in range(22):                                                                                                                                                                                       # a sail down its back, and its tail
    k = 9 + i
    if k + 1 < 40:
        a, b = rings[k][nr // 2], rings[k + 1][nr // 2]
        t2 = norm(b - a)
        h0, h1 = 7.5 * math.sin((i + 0.6) / 23 * math.pi) ** 0.6, 7.5 * math.sin((i + 1.6) / 23 * math.pi) ** 0.6 if i < 21 else 0.4
        f = [a, b, b + UP * h1 + t2 * 2, a + UP * h0 + t2 * 2]
        for v in (f, f[::-1]):
            P.m.face(v, (0xFF7A40, 0xFFD0A0)[i % 2], 0.45, GLOW)
q, t, r = P.spot(ks[-1])
for sd in (-1, 1):
    root = q + r * sd * 11.8 + UP * 7
    for i in range(8):
        a0, a1 = -0.35 + i * 0.2, -0.35 + (i + 1) * 0.2
        tip = lambda a: root + (r * sd * math.cos(a) * 0.75 + UP * math.sin(a) * 1.2 + t * 0.5) * (17 - 4 * math.cos((a - 0.45) * 2.4))
        f = [root + UP * (i - 4) * 0.8, tip(a0), tip(a1), root + UP * (i - 3) * 0.8]
        for v in (f, f[::-1]):
            P.m.face(v, (0xFF7A40, 0xFFE4C8)[i % 2], 0.45, GLOW)
        P.beam(f[0], f[1], 0.1, 0x8A5A34)
for s_ in ks[4:-2:8]:
    P.lamp(P.spot(s_)[0] + UP * 9, 0xFFB070, 2_600_000, 30)

# ---- the court of the bells ---------------------------------------------------------------------------------------------------------------------------------
bells = [S['bells'][0] + 20, S['bells'][0] + 48]
for k, s_ in enumerate(bells):                                                                                                                                                                                        # each under its own great roof
    q, t, r = P.spot(s_)
    for a in (-1, 1):
        for b in (-1, 1):
            e = q + r * a * 12.6 + t * b * 6.4
            P.lathe(e - UP * 2, [(1.3, 0), (1.3, 2.4), (0.85, 2.8), (0.8, 16)], [STONE_, STONE_, RED, RED], 12, 0.6)
    for y, w in ((13.2, 0.55), (15.2, 0.75)):
        for b in (-1, 1):
            P.beam(q - r * 15 + t * b * 6.4 + UP * y, q + r * 15 + t * b * 6.4 + UP * y, w, RED)
        for a in (-1, 1):
            P.beam(q + r * a * 12.6 - t * 8.4 + UP * y, q + r * a * 12.6 + t * 8.4 + UP * y, w, RED)
    roof(q + UP * 16, r, t, 19, 12, 8, 0x3E6A6E, 2.4, 0.4, 0x8A3A30), roof(q + UP * 22.4, r, t, 11, 6.6, 6, 0x3E6A6E, 1.6, 0.4, 0x8A3A30)
    for a in np.linspace(-13, 13, 7):
        for b in (-1, 1):
            lantern(q + r * a + t * b * 10.8 + UP * 15.6, 0.85, LANT[int(a + 13) % 5])
    P.lamp(q + UP * 11, 0xFFB060, 5_000_000, 40)
    c.taken.append((q[[0, 2]], r[[0, 2]], t[[0, 2]], 20, 13))
for s_, d_, ph in ((bells[0], -5, 0.0), (bells[0], 5, 0.5), (bells[1], 5, 0.25), (bells[1], -5, 0.75)):
    P.machine('stomp', s_, d_, 4.4, ph, 3.2)
P.slab((launch - 30, launch + 1), 1.4, RED, DARKW, 0.7), P.trestle((launch - 28, launch - 2), RED, 6, 0.42, low=-3, brace=6)
p0 = V(-6, 0, -196)
p0[1] = P.y(p0[0], p0[2])
c.prop('pagoda', p0, 0.2, 2.1), c.taken.append((p0[[0, 2]], np.array([1.0, 0]), np.array([0, 1.0]), 14, 14))
for y in (8, 19, 30, 41):
    P.lamp(p0 + UP * y + V(0, 0, 14), 0xFFA050, 1_500_000, 26)
for x, z, k in ((222, 60, 1.6), (-262, 40, 1.8), (120, -190, 1.7), (-216, -186, 1.4)):
    if c.fits((x, 0, z), (1, 0, 0), (9, 9)):
        c.prop('pagoda', (x, P.y(x, z) - 0.2, z), x, k)

# ---- the moon gate -------------------------------------------------------------------------------------------------------------------------------------------------------
s_ = S['moon'][0] + 26
q, t, r = P.spot(s_)
C = q + UP * 9.4
RI, RO = 14.2, 17.4
n = 48
w_ = lambda a, q_, b: C + (r * math.cos(a) + UP * math.sin(a)) * q_ + t * b
for i in range(n):
    a, b = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n
    if C[1] + RO * math.sin((a + b) / 2) < q[1] - 5:
        continue
    for sg in (-1, 1):
        for q0, q1, y, col, code, rg in ((RI, RI + 0.7, 1.7, GOLD, 0, 0.35), (RI + 0.7, RO - 0.5, 1.5, 0xFFF0C8, GLOW, 0.8), (RO - 0.5, RO, 1.7, GOLD, 0, 0.35)):
            f = [w_(a, q0, sg * y), w_(b, q0, sg * y), w_(b, q1, sg * y), w_(a, q1, sg * y)]
            P.m.face(f if np.cross(f[1] - f[0], f[2] - f[0]) @ (t * sg) > 0 else f[::-1], col, rg, code)
    for q_, sg in ((RI, -1), (RO, 1)):
        f = [w_(a, q_, -1.7), w_(b, q_, -1.7), w_(b, q_, 1.7), w_(a, q_, 1.7)]
        P.m.face(f if np.cross(f[1] - f[0], f[2] - f[0]) @ ((f[0] - C) * sg) > 0 else f[::-1], GOLD, 0.4)
for sd in (-1, 1):                                                                                                                                                                                                                      # walls to either side, a rabbit upon each
    e = q + r * sd * 21
    P.block(e + UP * 2.5, (7, 5.5, 1.3), r, t, (1, 0, 0))
    roof(e + UP * 8.0, r, t, 8, 2.6, 1.8, TILE, 0.5)
    b = q + r * sd * 20.5 + UP * 9.9
    rab = lambda x, y, z: smin(smin(d_egg(x, y - 2.0, z + 0.4, (1.9, 2.1, 2.5)), d_egg(x, y - 4.7, z - 1.4, (1.35, 1.3, 1.5)), 0.7), np.minimum(d_rod(np.abs(x), y, z, (0.55, 5.6, 1.0), (0.95, 8.4, 0.0), 0.5, 0.36), d_egg(x, y - 1.4, z + 2.9, (0.9, 0.9, 0.9))), 0.4)
    P.sculpt(b, (-3, -0.2, -4.4), (3, 9.4, 3.4), rab, lambda p, n_: np.where(((np.hypot(np.abs(p[:, 0]) - 0.75, p[:, 1] - 5.0) < 0.27) & (p[:, 2] > 1.6))[:, None], rgb(0xD83A3A), rgb(0xFFF6E6)), math.atan2(-t[0], -t[2]) if True else 0, 0.28, 0.5, GLOW)
P.lamp(C, 0xFFE8B0, 6_000_000, 46)
c.taken.append((q[[0, 2]], r[[0, 2]], t[[0, 2]], 30, 4))

# ---- a float with a drum, by the start ------------------------------------------------------------------------------------------------------------------------------------------
for s_, sd in ((L.len + 34, -1),):
    o, t, r = P.edge(s_, sd, 9)
    x_ = t
    f = -r * sd
    c.taken.append((o[[0, 2]], t[[0, 2]], r[[0, 2]], 8, 7))
# ---- sky lanterns, trees and grass --------------------------------------------------------------------------------------------------------------------------------------------------------
for k in range(190):
    x, z = R.uniform(-270, 230), R.uniform(-270, 160)
    y = max(P.y(x, z), 0) + R.uniform(16, 62)
    i = np.argmin(np.hypot(L.pos[:, 0] - x, L.pos[:, 2] - z))
    if np.hypot(L.pos[i, 0] - x, L.pos[i, 2] - z) < 15 and y < L.pos[i, 1] + 22:
        continue
    c.prop('skylantern', (x, y, z), R.uniform(0, 6), R.uniform(1.3, 2.4), move=1, args=(R.uniform(0.2, 0.5), 0, 0, 0))
n_ = 0
for _ in range(2600):
    x, z = R.uniform(-280, 262), R.uniform(-284, 158)
    y = P.y(x, z)
    if y < 1.5 or not c.fits((x, 0, z), (1, 0, 0), (3.2, 3.2)) or abs(P.y(x + 2.5, z) - y) > 2.4:
        continue
    near = np.hypot(L.pos[::5, 0] - x, L.pos[::5, 2] - z).min()
    if near < 60 and R.random() < 0.6:
        c.prop(R.choice(('cherry0', 'cherry1')), (x, y - 0.1, z), R.uniform(0, 6), R.uniform(1.0, 1.5))
        if near < 30 and R.random() < 0.3:
            lantern(V(x + 1.5, y + 5, z), 0.6, R.choice(LANT))
    else:
        P.pine(x, z, R.uniform(9, 16), 0x2E5A56, 0x5A8A6A, None, near > 45)
    n_ += 1
    if n_ > 250:
        break
P.scatter(['toro'], 40, (-270, -270, 250, 150), lambda x, y, z: y > 3 and np.hypot(L.pos[::5, 0] - x, L.pos[::5, 2] - z).min() < 26, (0.9, 1.2), None, 1.4, 2)
for sp in ((S['umbrellas'][0] + 8, koi[0] - 6), (koi[1] + 6, launch - 34), (S['quay'][0] + 8, canal[0] - 6), (S['market'][1] - 70, L.len - 96)):                                                                                                             # stone lamps along the hill
    for j, s_ in enumerate(np.arange(sp[0], sp[1], 11)):
        o, t, r = P.edge(s_, 1 if j % 2 else -1, 1.4)
        c.prop('toro', (o[0], max(P.y(o[0], o[2]), o[1] - 1.4), o[2]), turned(-r), 1.15)
        if j % 3 == 0:
            P.lamp(o + UP * 3.4, 0xFFB060, 1_300_000, 20)
P.verge(['rock0', 'bush'], 12, (S['umbrellas'][0], canal[0]), size=(0.5, 1.0), least=3)

# ---- what there is to do ------------------------------------------------------------------------------------------------------------------------------------------------------------------------
P.boxes(L.len + 96, -5.6, -1.9, 1.9, 5.6)
P.boxes(S['umbrellas'][0] + 88, -4.8, 0, 4.8)
P.boxes(S['bells'][0] + 78, -4.8, 0, 4.8)
P.boxes(S['quay'][0] + 60, -5, 0, 5)
P.boxes(canal[0] + 142, -5.4, 0, 5.4)
P.boxes(S['market'][0] + 60, -4.8, 0, 4.8)
P.boxes(S['market'][0] + 196, -4.8, 0, 4.8)
P.pads((L.len + 64, 4.6), (S['umbrellas'][0] + 50, 0), (koi[0] + 30, 0), (koi[0] + 84, -4), (launch - 40, 0), (S['quay'][0] + 100, 4.6), (canal[0] + 60, -4.8), (canal[0] + 104, 4.8), (canal[0] + 170, 0), (S['market'][0] + 110, 4.4))
P.kick(S['market'][0] + 148, -4.4), P.kick(L.len - 104, 4.4, 2.4), P.kick(S['umbrellas'][0] + 126, 4.4), P.kick(S['quay'][0] + 38, -4.8)
c.mark('mover', L.len + 122, 0.6, 0.7), c.mark('mover', S['market'][0] + 90, 0.6, 0.8), c.mark('mover', S['market'][0] + 176, 0.5, 0.8)
P.save(0)
