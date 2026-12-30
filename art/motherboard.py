"""Motherboard: a circuit board on the repair bench, at the size of a chip. Between the fins of the cooler under its fan,
through copper coils and a USB plug, round the platter of an open hard drive, up a rainbow of ribbon cable and off the top
of the graphics card.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from place import *

np.seterr(over='ignore')
Y = 10.0
P = Place('motherboard', [
    #  x     z     y    half  left   right
    (-56,   100, Y, 9.6,  10.8, 10.8, 'grid'),
    (10,    100, Y, 9.6,  10.8, 10.8, 'fins'),
    (80,    100, Y, 9.4,  10.6, 10.6),
    (146,   100, Y, 9.4,  10.6, 10.6),
    (200,    92, Y, 9.2,  10.6, 10.6, 'coils'),
    (230,    56, Y, 9.2,  10.6, 10.6),
    (234,     4, Y, 9.2,  10.6, 10.6),
    (232,   -50, Y, 9.2,  10.6, 10.6),
    (212,   -96, Y, 9.2,  10.6, 10.6, 'plug'),
    (166,  -116, Y, 9.2,  10.4, 10.4),
    (116,  -114, Y, 9.2,  10.4, 10.4),
    (76,   -132, Y, 9.2,  10.6, 10.6, 'disk'),
    (46,   -170, Y, 11.0, 12.4, 12.4),
    (36,   -214, Y, 11.0, 12.4, 12.4),
    (0,    -244, Y, 11.0, 12.4, 12.4),
    (-37,  -214, Y, 11.0, 12.4, 12.4),
    (-48,  -168, Y, 10.0, 11.4, 11.4),
    (-78,  -132, 11.5, 9.2,  10.4, 10.4, 'ribbon'),
    (-124, -124, 18.0, 9.2,  10.4, 10.4),
    (-168, -146, 26.0, 9.2,  10.4, 10.4),
    (-210, -146, 32.0, 9.2,  10.4, 10.4),
    (-232, -108, 34.0, 9.2,  10.4, 10.4, 'card'),
    (-232,  -56, 34.0, 9.2,  10.4, 10.4),
    (-232,  -10, 24.0, 9.2,  10.4, 10.4),
    (-230,   44, 11.0, 9.8,  11.2, 11.2, 'ram'),
    (-206,   88, Y, 9.4,  10.8, 10.8),
    (-160,  100, Y, 9.4,  10.8, 10.8),
    (-110,  100, Y, 9.4,  10.8, 10.8),
], ['circuit'], seed=8)
L, S, c, R, on = P.L, P.S, P.c, P.R, P.on
V = lambda x, y, z: np.array([x, y, z], float)
ex, ez = V(1, 0, 0), V(0, 0, 1)
GOLD, TIN, BLACK, WHITE, COPPER, ALU, RED, BLUE, TEAL, PCB = 0xE8B848, 0xC8D0D8, 0x23262E, 0xF0F4F0, 0xD8783C, 0xB8C2CC, 0xE03A34, 0x2E6AD8, 0x2AB8A8, 0x16704A
P.flat((0, S['ribbon'][0] + 4)), P.flat((S['ram'][0] + 6, L.len))
RAIN = (0x8A5A36, 0xE03A34, 0xFF8A2A, 0xFFD23A, 0x3AB85A, 0x2E7AE0, 0x9A4AD0, 0x9AA2AA, 0xF4F4F0)
launch, land1 = S['ram'][0] - 100, S['ram'][0] - 4
P.flight(launch, land1, ((0.25, -4, 0.9), (0.52, 4, 1.4), (0.78, 0, 0.8)))
band = (S['ribbon'][0] + 14, S['card'][0] - 6)
P.deck((band[0], launch))
plug = (S['plug'][0] + 26, S['plug'][0] + 82)
P.indoor(plug, 0.55, 8)
DC = V(0, Y, -204)
rd = np.hypot(L.pos[:, 0] - DC[0], L.pos[:, 2] - DC[2])
inside = np.where(rd < 60)[0]
disc = (L.s[inside[0]], L.s[inside[-1]])
P.unseen.append(disc)

# ---- the bench and the board -----------------------------------------------------------------------------
BX, BZ = (-292.0, 292.0), (-306.0, 172.0)
edge = lambda x, z: np.maximum(np.maximum(BX[0] - x, x - BX[1]), np.maximum(BZ[0] - z, z - BZ[1]))
height0 = lambda x, z: np.where(edge(np.asarray(x, float), np.asarray(z, float)) < 0, Y - 0.35, -14.0) + 0 * x
P.sheet(-14.0, (0, 0, 1, 0), 1500)
nx, nz = 73, 60                                                                                      # the board: one flat sheet, its tracks printed on by the look
gx, gz = np.linspace(*BX, nx), np.linspace(*BZ, nz)
p = np.stack([np.repeat(gx, nz), np.full(nx * nz, Y - 0.35), np.tile(gz, nx)], 1)
i = (np.arange(nx - 1)[:, None] * nz + np.arange(nz - 1)[None]).ravel()
T = np.concatenate([np.stack([i, i + 1, i + nz], 1), np.stack([i + 1, i + nz + 1, i + nz], 1)])
w = np.zeros((len(p), 4)); w[:, 0] = 1.0
c.mesh(0, (p, np.tile(UP, (len(p), 1)), w, np.zeros((len(p), 2)), T), 90)
for x0, x1, z0, z1 in ((BX[0], BX[1], BZ[0], BZ[0]), (BX[0], BX[1], BZ[1], BZ[1]), (BX[0], BX[0], BZ[0], BZ[1]), (BX[1], BX[1], BZ[0], BZ[1])):
    n = V(0, 0, -1 if z0 == BZ[0] else 1) if z0 == z1 else V(-1 if x0 == BX[0] else 1, 0, 0)
    for lo, hi, col in ((-3.4, -0.35, 0xC8B070), (-4.6, -3.4, PCB)):
        f = [V(x0, Y + lo, z0), V(x1, Y + lo, z1), V(x1, Y + hi, z1), V(x0, Y + hi, z0)]
        P.m.face(f if np.cross(f[1] - f[0], f[2] - f[0]) @ n > 0 else f[::-1], col, 0.6)
P.y = lambda x, z: Y - 0.35 if BX[0] < x < BX[1] and BZ[0] < z < BZ[1] else -14.0
for x in (BX[0] + 14, BX[1] - 14, 0):                                                                                    # the pillars it stands on, a gold ring and a screw in each corner
    for z in (BZ[0] + 14, BZ[1] - 14):
        P.lathe(V(x, -14, z), [(6, 0), (6, 19.4)], BRASS_ if False else 0xD8B050, 6, 0.35)
        P.lathe(V(x, Y - 0.34, z), [(12, 0), (12, 0.12), (0.02, 0.12)], GOLD, 30, 0.3)
        P.lathe(V(x, Y - 0.2, z), [(8, 0), (8, 1.4), (6.4, 3.0), (0.02, 3.6)], TIN, 24, 0.3)
        for a in (0.4, 0.4 + math.pi / 2):
            P.m.box(V(x, Y + 3.3, z), (4.6, 0.3, 0.8), 0x4A525C, (math.cos(a), 0, math.sin(a)), (-math.sin(a), 0, math.cos(a)), 0.5)

# ---- the road ----------------------------------------------------------------------------------------------
P.lay((1, plug, 1), (2, on('fins', 0, 20), 6), (1, (S['card'][0] - 6, launch + 1), 2), soft=2)
P.walls()
rail = ([(0.0, 0.34, 0.4, 0x2A3A44, 0, 0.4), (0.34, 0.5, 0.3, 0x7CFFC0, GLOW, 0.9)],)
P.fence((land1, L.len), 0, *rail), P.fence((0, S['fins'][0] + 34), 0, *rail), P.fence((S['coils'][0] - 24, plug[0] - 1), 0, *rail), P.fence((plug[1] + 1, disc[0]), 0, *rail)
P.fence((disc[0], disc[1]), 0, [(0.7, 0.86, 0.12, 0xFF5A4A, GLOW, 0.9)], (5, 1.1, 0.14, ALU)), P.fence((disc[1], band[0]), 0, *rail)
P.fence(band, 0, [(-0.25, 0.42, 0.42, 0x9AA2AA, 0, 0.5)]), P.fence((S['card'][0] - 6, launch - 1), 0, [(0.0, 0.7, 0.4, BLACK, 0, 0.4), (0.7, 0.9, 0.34, 0xFF4AB8, GLOW, 0.9)])
P.curb((0x7CFFC0, 0x1E5A48), skip=(disc, (S['ribbon'][0], land1 + 8), plug))
for sp in ((land1 + 16, L.len - 34), (S['fins'][0] + 30, plug[0] - 6), (plug[1] + 6, disc[0] - 2)):
    P.line(sp, 0, 0.35, 0x7CFFC0, 0.6, 5, 6)
P.sides((4, S['fins'][0] + 30), 0.8, 0.3, 0xF4F4F0, 0.7), P.sides((land1 + 10, L.len - 8), 0.8, 0.3, 0xF4F4F0, 0.7)
for k, col in enumerate(RAIN):                                                                                    # one wire to a stripe
    f = (k + 0.5) / len(RAIN) * 2 - 1
    P.line((band[0] - 1, band[1] + 2), lambda s, f=f: f * 9.5, 2.06, col, 0.96)
for k in range(1, len(RAIN)):
    P.line((band[0] - 1, band[1] + 2), k / len(RAIN) * 19 - 9.5, 0.16, 0x2A2A30, 0.4)
P.slab(band, 0.7, 0x9AA2AA, 0xB8BEC6, 0.6, 0.6)
P.keep(3, 0.8)
P.sky((band[0], launch), 12, 4), P.sky((launch, land1), 15, 6), P.sky((plug[0] - 2, plug[1] + 2), 17, 5)


def taken(x, z, hx, hz): c.taken.append((np.array([x, z]), np.array([1.0, 0]), np.array([0, 1.0]), hx, hz))


def fits(x, z, hx, hz):
    return BX[0] + 6 < x - hx and x + hx < BX[1] - 6 and BZ[0] + 6 < z - hz and z + hz < BZ[1] - 6 and c.fits(V(x, Y, z), ex, (hx, hz))


# ---- the cooler ------------------------------------------------------------------------------------------------
FX0, FX1, FY = 26.0, 144.0, 46.0
P.m.box(V((FX0 + FX1) / 2, Y - 0.1, 100), ((FX1 - FX0) / 2 + 4, 0.3, 54), 0x2A3A44, rough=0.4)
for sg in (-1, 1):
    P.m.box(V((FX0 + FX1) / 2, Y + 1.6, 100 + sg * 33), ((FX1 - FX0) / 2, 1.6, 20), COPPER, rough=0.3)
    for k in range(9):                                                                                                 # tall thin plates, side on to the road
        z = 100 + sg * (14.5 + k * 4.6)
        P.m.box(V((FX0 + FX1) / 2, Y + 3 + (FY - Y - 6) / 2, z), ((FX1 - FX0) / 2, (FY - Y - 6) / 2, 0.55), tint(ALU, 0xFFFFFF, 0.2 * (k % 2)), rough=0.28)
        if k == 0:
            for x in np.arange(FX0 + 6, FX1, 9.5):                                                                         # ribs that catch the light as they go by
                P.m.box(V(x, Y + 3 + (FY - Y - 6) / 2, z - sg * 0.7), (0.5, (FY - Y - 6) / 2, 0.5), 0xE4ECF4, rough=0.25)
    P.m.box(V((FX0 + FX1) / 2, Y + 3.2, 100 + sg * 13.6), ((FX1 - FX0) / 2, 0.3, 0.3), 0x3AE0FF, rough=0.9, code=GLOW)
for x in (44, 62, 108, 126):                                                                                                   # heat pipes over the top
    pts = [V(x, Y + 4, 100 - 30), V(x, Y + 23, 100 - 30)] + [V(x, Y + 25 + 7.5 * math.sin(a), 100 - 30 * math.cos(a)) for a in np.linspace(0.15, math.pi - 0.15, 15)] + [V(x, Y + 23, 130), V(x, Y + 4, 130)]
    P.tube(pts, 1.8, COPPER, 14, 0.22)
fc = V((FX0 + FX1) / 2, FY + 4, 100)
RF = 50.0
P.tube([fc + V(math.cos(a) * RF, 0, math.sin(a) * RF) for a in np.linspace(0, 2 * math.pi, 49)], 2.6, BLACK, 10, 0.4, caps=False)
P.tube([fc + V(math.cos(a) * (RF - 3.4), -1, math.sin(a) * (RF - 3.4)) for a in np.linspace(0, 2 * math.pi, 49)], 0.6, 0x3AE0FF, 6, 0.9, GLOW, caps=False)
for a in np.arange(0, 6.28, math.pi / 2):
    d = V(math.cos(a + 0.785), 0, math.sin(a + 0.785))
    P.beam(fc + d * 7 + UP * 4, fc + d * RF + UP * 2, (1.4, 1.0), BLACK, 0.4), P.tube([fc + d * (RF + 1), fc + d * (RF + 3) - UP * (FY - Y + 2)], 1.8, BLACK, 10, 0.4)
P.lathe(fc + UP * 3.4, [(8.4, 0), (8.4, 2.2), (0.02, 2.6)], BLACK, 30, 0.4), P.cog(fc + UP * 6.1, UP, 6.4, 30, 0.2, 0x3AE0FF, tooth=0.0)
with P.part(fc, args=(1.5, 0, 0, 0)):                                                                                          # its fan
    P.lathe((0, -2.4, 0), [(0.02, -0.6), (8, 0), (8.6, 4.6), (0.02, 5.4)], 0x3A4250, 30, 0.35)
    for k in range(9):
        a0 = k * 2 * math.pi / 9
        n = 7
        for j in range(n):
            g = []
            for u, v in ((j, 0), (j + 1, 0), (j + 1, 1), (j, 1)):
                rr = 8 + (RF - 12.5) * u / n
                a = a0 + v * 0.46 + 0.28 * u / n
                g.append(V(math.cos(a) * rr, 2.0 - 4.4 * v, math.sin(a) * rr))
            for f in (g, g[::-1]):
                P.m.face(f, tint(0x3AC8E8, 0x2A5AD8, j / n), 0.3)
taken((FX0 + FX1) / 2, 100, 62, 56)
P.lamp(V(60, Y + 26, 100), 0xAEEBFF, 5e6, 50), P.lamp(V(112, Y + 26, 100), 0xAEEBFF, 5e6, 50)

# ---- copper coils ----------------------------------------------------------------------------------------------------
for k, s_ in enumerate(np.arange(S['coils'][0] + 26, S['plug'][0] - 6, 38)):
    q, t, r = P.spot(s_)
    ctr = q + UP * 6.0
    M, m_ = 19.0, 4.2
    P.tube([ctr + (r * math.cos(a) + UP * math.sin(a)) * M for a in np.linspace(0, 2 * math.pi, 41)], m_, (0x3A4A44, 0xE0C030)[k % 2], 14, 0.6, caps=False)
    n = 26
    for i in range(n):                                                                                                      # wire wound round it, turn by turn
        a = -0.45 + i / (n - 1) * (math.pi + 0.9)
        d = r * math.cos(a) + UP * math.sin(a)
        P.tube([ctr + d * M + (d * math.cos(b) + t * math.sin(b)) * (m_ + 0.7) for b in np.linspace(0, 2 * math.pi, 15)], 0.78, COPPER, 7, 0.22, caps=False)
    for sg in (-1, 1):
        P.tube([ctr + r * sg * (M + m_) - UP * 6 + t * 2, ctr + r * sg * (M + m_ + 3.4) - UP * 6.2 + t * 2], 0.9, COPPER, 8, 0.25), P.lathe(ctr + r * sg * (M + m_ + 3) - UP * 6.4 + t * 2, [(3.2, 0), (2.2, 0.9), (0.4, 1.9)], TIN, 16, 0.2)
    c.taken.append((q[[0, 2]], r[[0, 2]], t[[0, 2]], 27, 6))

# ---- the plug --------------------------------------------------------------------------------------------------------------
sec = [(-1, 1.6, -0.5), (-1, 1.6, 3.5), (-1, 1.6, 9.5), (-1, -1.4, 13.0), (1, -1.4, 13.0), (1, 1.6, 9.5), (1, 1.6, 3.5), (1, 1.6, -0.5)]
out = [(-1, 3.4, -0.5), (-1, 3.4, 3.5), (-1, 3.4, 10.4), (-1, -0.6, 14.9), (1, -0.6, 14.9), (1, 3.4, 10.4), (1, 3.4, 3.5), (1, 3.4, -0.5)]
P.hollow(plug, sec, out, [0x8A96A4, 0x8A96A4, 0x9AA6B4, 0x7A8694], [ALU, ALU, 0xD0D8E0, 0xD0D8E0], 0xE4ECF4, rough=0.25)
for s_ in np.arange(plug[0] + 4, plug[1], 7):                                                                                     # the contacts, and the tongue that carries them
    q, t, r = P.spot(s_)
    P.m.box(q + UP * 12.2, (7.4, 0.5, 3.6), 0x2A6AE8, r, t, 0.5)
    for k in (-3, -1, 1, 3):
        P.m.box(q + UP * 11.6 + r * k * 1.8, (0.8, 0.25, 3.0), GOLD, r, t, 0.25)
    for sd in (-1, 1):
        P.m.box(P.edge(s_, sd, 1.3)[0] + UP * 5, (0.25, 0.4, 2.6), 0x7CFFC0, r, t, 0.9, GLOW)
q, t, r = P.spot((plug[0] + plug[1]) / 2)
P.lamp(q + UP * 9, 0xD8F0FF, 5e6, 44)
for sd in (-1, 1):                                                                                                                         # the two square holes in its case
    P.m.box(q + r * sd * 5 + UP * 15.0, (2.4, 0.25, 4), BLACK, r, t, 0.6)
P.m.box(q + UP * 15.0 + t * 14, (0.4, 0.2, 5), 0x5A6470, r, t), P.lathe(q + UP * 15 + t * 9, [(1.2, 0), (1.2, 0.2), (0.02, 0.2)], 0x5A6470, 14)

# ---- the hard drive ----------------------------------------------------------------------------------------------------------------
RP = 58.0
with P.part(DC, args=(0.2, 0, 0, 0)):
    n = 72
    for i in range(n):                                                                                                                         # a mirror, with a sheen that goes round
        a, b = i * 2 * math.pi / n, (i + 1) * 2 * math.pi / n
        sh = 0.5 + 0.5 * math.cos(a * 4)
        for r0, r1, k in ((12, 26, 0.1), (26, 27, 0.6), (27, 56.6, 0.0), (56.6, RP, 0.7)):
            f = [V(math.cos(a) * r0, 0, math.sin(a) * r0), V(math.cos(b) * r0, 0, math.sin(b) * r0), V(math.cos(b) * r1, 0, math.sin(b) * r1), V(math.cos(a) * r1, 0, math.sin(a) * r1)]
            P.m.face(f if np.cross(f[1] - f[0], f[2] - f[0])[1] > 0 else f[::-1], tint(tint(0x5A6A8A, 0xD8E4F8, sh ** 3), 0xFFFFFF, k * 0.4), 0.12)
    P.lathe((0, 0, 0), [(RP, -0.9), (RP, 0)], ALU, 72, 0.2)
    P.lathe((0, 0, 0), [(12.6, 0), (12.6, 1.4), (11.4, 2.4), (0.02, 2.4)], TIN, 40, 0.25)
    for k in range(6):
        a = k * math.pi / 3
        P.lathe((math.cos(a) * 8, 2.4, math.sin(a) * 8), [(1.5, 0), (1.5, 0.7), (0.8, 0.7), (0.7, 0.2), (0.02, 0.2)], 0x6A7480, 12, 0.3)
    P.lathe((0, 2.4, 0), [(2.6, 0), (2.6, 0.5), (0.02, 0.5)], 0x8A96A4, 24, 0.3)
P.lathe(DC - UP * 0.35, [(RP + 9, 0), (RP + 9, 0.05), (RP + 0.4, 0.05)], 0x4A525C, 60, 0.5)
HX0, HX1, HZ0, HZ1 = -92.0, 66.0, -290.0, -141.0                                                                                          # its case, with the lid off
wallh = 6.0
q0, q1 = P.spot(disc[0] - 1)[0], P.spot(disc[1] + 1)[0]
for x0, x1, z0, z1 in ((HX0, HX1, HZ0, HZ0), (HX0, HX0, HZ0, HZ1), (HX1, HX1, HZ0, -208.0)):
    P.m.box(V((x0 + x1) / 2, Y + wallh / 2 - 0.4, (z0 + z1) / 2), ((x1 - x0) / 2 + 2.4, wallh / 2, (z1 - z0) / 2 + 2.4), ALU, rough=0.35)
    P.m.box(V((x0 + x1) / 2, Y + wallh, (z0 + z1) / 2), ((x1 - x0) / 2 + 1.6, 0.3, (z1 - z0) / 2 + 1.6), 0x3A424C, rough=0.6)
for x in (HX0, HX1):
    for z in (HZ0, HZ1 if x < 0 else -208.0):
        P.lathe(V(x, Y - 0.4, z), [(5, 0), (5, 6.6), (0.02, 6.6)], ALU, 20, 0.35), P.lathe(V(x, Y + 6.2, z), [(2.4, 0), (2.4, 0.6), (0.02, 0.9)], 0x5A6470, 12, 0.3)
pv = V(-72, Y, -262)                                                                                                                          # the arm, flicking over the disk
P.lathe(pv - UP * 0.4, [(13, 0), (13, 3), (8, 3.4), (8, 9)], [0x3A424C, 0x4A525C, ALU], 30, 0.4)
taken(pv[0], pv[2], 14, 14)
aim = math.atan2(-(DC[2] - pv[2]), DC[0] - pv[0])
with P.part(pv + UP * 11, yaw=aim, move=8, args=(0.20, 1.1, 0, 0)):                                                                              # it reaches out along +x
    P.lathe((0, -2, 0), [(8, 0), (8, 3.6), (4, 4.2), (4, 5.4), (0.02, 5.4)], TIN, 28, 0.25)
    for sg in (-1, 1):
        f = [V(4, 0, sg * 7), V(60, 0, sg * 1.7), V(60, 0, sg * 0.5), V(8, 0, sg * 3.6)]
        for y, d in ((1.0, 1), (-0.6, -1)):
            g = [v + UP * y for v in f]
            P.m.face(g if (np.cross(g[1] - g[0], g[2] - g[0])[1] > 0) == (d > 0) else g[::-1], TIN, 0.25)
        for a, b in zip(f, f[1:] + f[:1]):
            g = [a - UP * 0.6, b - UP * 0.6, b + UP * 1.0, a + UP * 1.0]
            for h in (g, g[::-1]):
                P.m.face(h, ALU, 0.3)
    P.m.box((61, -0.9, 0), (4.4, 0.5, 3.0), GOLD, rough=0.3), P.m.box((62, -2.0, 0), (2.4, 0.8, 2.0), BLACK, rough=0.3), P.lathe((62, -3.6, 0), [(0.05, -0.7), (0.7, 0), (0.05, 0.8)], 0xFF4A3A, 10, 1.0, GLOW)
    P.m.box((-12, 0, 0), (6, 1.2, 9), COPPER, rough=0.3), P.tube([V(0, 1.2, 2), V(30, 1.5, 1.4), V(56, 1.2, 0.8)], 0.35, 0xE8842A, 6)
P.lathe(V(-80, Y - 0.4, -274), [(13, 0), (13, 4)], 0x3A424C, 4, 0.5)
taken(-13, -215, 82, 78)
P.lamp(DC + UP * 22, 0xE8F4FF, 9e6, 80)

# ---- ribbon cable and graphics card ----------------------------------------------------------------------------------------------------
for s_, k in ((band[0], 0), (band[1], 1)):
    q, t, r = P.spot(s_)
    for sd in (-1, 1):
        o = q + r * sd * 12.2
        P.m.box(o + UP * 0.6, (1.5, 2.2, 5), 0x2A2A30, r, t, 0.5), P.m.box(o + UP * 3.2, (1.7, 0.4, 5.2), RED if sd < 0 else 0x3A3A42, r, t, 0.5)
    P.m.box(q - UP * 4.2, (13.4, 1.6, 5.4), 0x2A2A30, r, t, 0.5)
for s_ in np.arange(band[0] + 34, band[1] - 10, 38):                                                                                          # held up by tweezers? no: cable clips
    q, t, r = P.spot(s_)
    P.tube([V(q[0], Y - 0.4, q[2]), q - UP * 1.6], 1.5, 0x2A3A44, 10, 0.4), P.m.box(q - UP * 1.2, (12.6, 0.5, 1.8), 0x2A3A44, r, t, 0.4), P.lathe(V(q[0], Y - 0.35, q[2]), [(4.5, 0), (4.5, 1), (1.6, 2)], 0x2A3A44, 14, 0.4)
q0, t0, _ = P.spot(S['card'][0] - 6)
q1, _, _ = P.spot(launch)
zz = (q0[2], q1[2])
GX = -232.0
top = 34.0
zm, zl = (zz[0] + zz[1]) / 2, abs(zz[1] - zz[0]) / 2
P.m.box(V(GX, (top - 1.4 + Y + 3) / 2, zm), (9.5, (top - 1.4 - Y - 3) / 2, zl + 4), 0x2A2E3A, rough=0.4)
P.m.box(V(GX, top - 0.8, zm + 4 * np.sign(q1[2] - q0[2])), (12.2, 0.55, zl + 1), 0x1E222C, rough=0.4)
P.m.box(V(GX, Y + 1.2, zm - 4), (3.0, 1.8, zl * 0.8), 0x1E222C, rough=0.5), P.m.box(V(GX, Y + 3.0, zm - 4), (1.0, 0.8, zl * 0.74), GOLD, rough=0.25)
for sg in (-1, 1):
    P.m.box(V(GX + sg * 9.7, Y + 4.4, zm), (0.5, 0.5, zl + 4), 0xFF4AB8, rough=0.9, code=GLOW)
    nf = 3
    for k in range(nf):                                                                                                                            # its fans, on both faces
        z = zm + (k - 1) * (zl * 2 / nf + 0.6)
        rr = min(9.4, zl * 2 / nf * 0.48)
        o = V(GX + sg * 9.6, (top + Y) / 2 + 1, z)
        P.tube([o + V(0, math.sin(a) * rr, math.cos(a) * rr) for a in np.linspace(0, 2 * math.pi, 29)], 0.6, 0xFF4AB8 if k == 1 else 0x8A6AFF, 8, 0.8, GLOW, caps=False)
        with P.part(o + ex * sg * 0.8, move=6, args=(2.4 * (1 if k % 2 else -1), 0, 0, 0)):
            P.tube([(-0.6, 0, 0), (0.8, 0, 0)], rr * 0.26, TIN, 18, 0.3)
            for j in range(9):
                a, b = j * 0.698, j * 0.698 + 0.42
                g = [V(-0.4, math.sin(a) * rr * 0.24, math.cos(a) * rr * 0.24), V(-0.4, math.sin(a + 0.2) * rr * 0.93, math.cos(a + 0.2) * rr * 0.93), V(0.6, math.sin(b + 0.2) * rr * 0.93, math.cos(b + 0.2) * rr * 0.93), V(0.6, math.sin(b) * rr * 0.24, math.cos(b) * rr * 0.24)]
                P.m.face(g, 0x4A5264, 0.35), P.m.face(g[::-1], 0x4A5264, 0.35)
taken(GX, zm, 16, zl + 8)
for s_ in np.arange(S['card'][0], launch - 6, 14):
    for sd in (-1, 1):
        q, t, r = P.edge(s_, sd, -1.2)
        P.disc(s_, sd * 7.6, 0.7, 0xFF4AB8, 0.9, 14)

# ---- memory: a street of it --------------------------------------------------------------------------------------------------------------------


def stick(x, z, ln, h, col, glow, along=0):
    """A memory module standing in its slot. along: 0 for along x."""
    if not fits(x, z, *((ln / 2 + 1.5, 1.8) if along == 0 else (1.8, ln / 2 + 1.5))):
        return
    u, n = (ex, ez) if along == 0 else (ez, ex)
    o = V(x, Y, z)
    P.m.box(o + UP * 0.9, (ln / 2 + 1.6, 1.4, 1.7), 0x2A2E3A, u, n, 0.5)
    for sg in (-1, 1):
        P.m.box(o + u * sg * (ln / 2 + 1) + UP * 3.4, (0.9, 2.6, 1.3), WHITE, u, n, 0.5)
    P.m.box(o + UP * 2.8, (ln / 2 - 0.4, 0.7, 0.7), GOLD, u, n, 0.25), P.m.box(o + UP * (3.2 + h / 2), (ln / 2, h / 2, 0.55), PCB, u, n, 0.5)
    P.m.box(o + UP * (3.6 + h * 0.52), (ln / 2 - 0.8, h * 0.42, 1.3), col, u, n, 0.3)
    k = int(ln / 6)
    for i in range(k):
        for sg in (-1, 1):
            P.m.box(o + u * ((i + 0.5) / k - 0.5) * (ln - 4) + UP * (3.6 + h * 0.5) + n * sg * 1.32, (ln / k / 2 - 0.9, h * 0.3, 0.12), tint(col, 0, 0.35), u, n, 0.4)
    P.m.box(o + UP * (4.2 + h), (ln / 2 - 0.6, 0.55, 1.2), glow, u, n, 0.9, GLOW)
    taken(x, z, *((ln / 2 + 1.5, 1.8) if along == 0 else (1.8, ln / 2 + 1.5)))


for k, (dz, h) in enumerate(((15, 14), (22, 17), (29, 20), (36, 23))):
    for sg in (-1, 1):
        stick(-124, 100 + sg * dz, 62, h, (0x2E3442, 0xC83A5A, 0x2E3442, 0x3A6AD8)[k], (0xFF4AB8, 0x4AE8FF, 0xFFC84A, 0x8A6AFF)[(k + (sg > 0)) % 4])
for k in range(4):
    stick(-190 + k * 8, 10, 50, 14 + k, (0x2E3442, 0x3AB87A)[k % 2], (0x4AE8FF, 0xFF4AB8)[k % 2], 1)


# ---- all the small things ---------------------------------------------------------------------------------------------------------------------------
def can(x, z, r_, h, col=0x2A3A8A, stripe=0xD8DCE4):
    if not fits(x, z, r_, r_):
        return False
    o = V(x, Y - 0.35, z)
    P.lathe(o, [(r_ * 1.04, 0), (r_ * 1.04, h * 0.06), (r_ * 0.94, h * 0.09), (r_, h * 0.13), (r_, h * 0.96), (r_ * 0.93, h), (r_ * 0.86, h), (r_ * 0.84, h * 0.985), (0.02, h * 0.985)], [BLACK, BLACK, col, col, col, col, TIN, TIN], 26, 0.35)
    a = R.uniform(0, 6.28)
    for k in range(3):
        b = a + (k - 1) * 0.16
        d = V(math.cos(b), 0, math.sin(b))
        P.m.box(o + d * r_ * 0.985 + UP * h * 0.54, (r_ * 0.1, h * 0.41, r_ * 0.04), stripe, np.cross(UP, d), d, 0.5)
    for e in (0, math.pi / 3, 2 * math.pi / 3):
        P.m.box(o + UP * h * 0.985, (r_ * 0.72, 0.06, 0.12), 0x5A6470, V(math.cos(e), 0, math.sin(e)), V(-math.sin(e), 0, math.cos(e)))
    taken(x, z, r_, r_)
    return True


def chip(x, z, w, d, h=2.6, col=BLACK, legs=True, mark=None):
    if not fits(x, z, w + 1.6, d + 1.6):
        return False
    o = V(x, Y, z)
    P.m.box(o + UP * (h / 2 + 0.5), (w, h / 2, d), col, rough=0.5), P.lathe(o + V(-w * 0.78, h + 0.5, d * 0.7), [(0.8, 0), (0.8, 0.05), (0.02, 0.05)], 0x8A929C, 12)
    if legs:
        for sg in (-1, 1):
            for k in range(int(w * 2 / 2.2)):
                u = -w + 1.3 + k * 2.2
                P.m.box(o + V(u, h * 0.45, sg * (d + 0.7)), (0.5, 0.18, 0.7), TIN, rough=0.25), P.m.box(o + V(u, h * 0.1, sg * (d + 1.3)), (0.5, h * 0.35, 0.18), TIN, rough=0.25), P.m.box(o + V(u, -0.2, sg * (d + 1.9)), (0.6, 0.16, 0.8), TIN, rough=0.25)
    for k in range(3):                                                                                                                                             # what is printed on it
        ln = w * R.uniform(0.3, 0.6)
        P.m.box(o + V(-w * 0.55 + ln, h + 0.54, d * (0.3 - 0.35 * k)), (ln, 0.03, d * 0.07 + 0.12), 0xB8C0C8 if mark is None else mark)
    taken(x, z, w + 1.6, d + 1.6)
    return True


def resistor(x, z, yaw):
    if not fits(x, z, 8, 8):
        return False
    d = V(math.cos(yaw), 0, math.sin(yaw))
    o = V(x, Y + 3.0, z)
    P.tube([o - d * 10 - UP * 3.2, o - d * 9 - UP * 0.4, o - d * 7.6, o + d * 7.6, o + d * 9 - UP * 0.4, o + d * 10 - UP * 3.2], 0.42, TIN, 7, 0.25)
    P.tube([o - d * 6, o - d * 5.6, o - d * 3.6, o - d * 3, o + d * 3, o + d * 3.6, o + d * 5.6, o + d * 6], [1.2, 2.3, 2.4, 1.8, 1.8, 2.4, 2.3, 1.2], 0xE0C090, 14, 0.5)
    for k, u in enumerate((-4.6, -2, -0.4, 1.2, 4.6)):
        P.tube([o + d * (u - 0.45), o + d * (u + 0.45)], 2.46 if abs(u) > 4 else 1.88, R.choice(RAIN[:7]) if k < 4 else GOLD, 14, 0.5)
    taken(x, z, 8, 8)
    return True


def led(x, z, h, col, lamp=False):
    if not fits(x, z, 2.4, 2.4):
        return False
    o = V(x, Y - 0.35, z)
    for sg in (-0.8, 0.8):
        P.tube([o + ex * sg, o + ex * sg + UP * h * 0.5], 0.2, TIN, 6, 0.25)
    P.lathe(o + UP * h * 0.42, [(2.5, 0), (2.5, 0.7), (2.1, 0.8), (2.1, h * 0.34), (1.7, h * 0.46), (0.9, h * 0.53), (0.02, h * 0.55)], [tint(col, 0, 0.2), tint(col, 0, 0.2), tint(col, 0, 0.1), tint(col, 0xFFFFFF, 0.2), tint(col, 0xFFFFFF, 0.45), tint(col, 0xFFFFFF, 0.6)], 18, 0.26, GLOW)
    if lamp:
        P.lamp(o + UP * h, col, 2.6e6, 34)
    taken(x, z, 2.4, 2.4)
    return True


BX_ = V(150, Y - 0.35, -28)                                                                                                                                                      # the battery, in its holder
P.lathe(BX_, [(30, 0), (30, 3), (27, 3.4)], BLACK, 44, 0.5), P.lathe(BX_ + UP * 2, [(26, 0), (26, 5), (25, 6), (0.02, 6)], TIN, 48, 0.18)
for a in (0, math.pi / 2):
    P.m.box(BX_ + UP * 8.05, (9, 0.12, 1.7), 0x6A7480, V(math.cos(a), 0, math.sin(a)), V(-math.sin(a), 0, math.cos(a)))
for a in (0.6, 2.7, 4.8):
    d = V(math.cos(a), 0, math.sin(a))
    P.m.box(BX_ + d * 26 + UP * 6, (3, 3.4, 2.6), GOLD, np.cross(UP, d), d, 0.3)
taken(BX_[0], BX_[2], 31, 31)
CP = V(30, Y - 0.35, -20)                                                                                                                                                                        # a processor waiting for its cooler, pins up
P.m.box(CP + UP * 0.8, (44, 0.9, 40), 0xD8D0B8, rough=0.6), P.m.box(CP + UP * 2.4, (36, 1.0, 34), 0x1E7A50, rough=0.5), P.m.box(CP + UP * 5.0, (26, 2.0, 25), ALU, rough=0.22), P.m.box(CP + UP * 7.2, (24, 0.5, 23), 0xD0D8E0, rough=0.2)
for k, (z, ln) in enumerate(((-10, 15), (-4, 10), (2, 12), (10, 7))):
    P.m.box(CP + V(-20 + ln, 7.74, z), (ln, 0.05, 1.1), 0x6A7480)
P.tube([CP + V(-47, 2, -36), CP + V(-47, 3, 30), CP + V(-40, 6, 42), CP + V(-20, 6, 43)], 0.9, TIN, 10, 0.25)
taken(CP[0], CP[2], 49, 45)
for k, (x, z) in enumerate(((112, -152), (92, -160), (134, -156), (152, -160), (174, -158), (84, -86), (106, -80), (128, -80))):                                                       # big cans by the plug
    can(x, z, (8, 9.5, 7)[k % 3], (24, 32, 19)[k % 3], (0x2A3A8A, 0x2E2E36, 0x7A2A8A)[k % 3])
for s_ in np.arange(S['coils'][0] - 20, plug[0] - 10, 19):
    q, t, r = P.edge(s_, 1, 12)
    can(q[0], q[2], R.uniform(5, 8), R.uniform(16, 30), R.choice((0x2A3A8A, 0x2E2E36, 0x1E8A7A)))
for s_ in list(np.arange(land1 + 10, L.len + 40, 17)) + list(np.arange(S['coils'][0] - 30, S['disk'][0] + 30, 15)):
    for sd in (-1, 1):
        q, t, r = P.edge(s_, sd, 3.6)
        led(q[0], q[2], R.uniform(7, 10), (0xFF4A4A, 0x4AFF7A, 0x4AB8FF, 0xFFD23A, 0xFF6AE0)[int(s_ + sd) % 5], int(s_) % 3 == 0)
for s_ in (L.len - 42, L.len - 22, 10, 28):                                                                                                                                                                         # crowds on chips
    for sd in (-1, 1):
        q, t, r = P.edge(s_, sd, 4.5)
        if c.fits(q + r * sd * 2, t, (8, 4)):
            P.crowd(q, t, -r * sd, 7.5, 4, (BLACK, 0x3A424C), (0x4AB8FF, 0xFF6AE0, 0xFFD23A, 0x4AFF7A, 0xFF7A4A))
n = 0
for _ in range(2600):
    x, z = R.uniform(BX[0] + 10, BX[1] - 10), R.uniform(BZ[0] + 10, BZ[1] - 10)
    k = R.random()
    if n > 210:
        break
    if k < 0.16:
        n += can(x, z, R.uniform(3, 7), R.uniform(8, 24), R.choice((0x2A3A8A, 0x2E2E36, 0x1E8A7A, 0x8A2A3A, 0xE8A030)))
    elif k < 0.40:
        n += chip(x, z, R.uniform(5, 13), R.uniform(4, 11), R.uniform(2, 3.4))
    elif k < 0.6:
        n += resistor(x, z, R.choice((0, math.pi / 2, 0.785)))
    elif k < 0.7:
        n += led(x, z, R.uniform(6, 10), R.choice((0xFF4A4A, 0x4AFF7A, 0x4AB8FF, 0xFFD23A)))
    elif k < 0.8 and fits(x, z, 5, 5):                                                                                                                                                                                             # a ceramic disc, or a crystal in its can
        col = R.choice((0xE88A2A, 0x3A8AD8, 0xE8C84A))
        P.tube([V(x, Y + 6, z - 0.9), V(x, Y + 6, z - 0.7), V(x, Y + 6, z + 0.7), V(x, Y + 6, z + 0.9)], [4, 4.6, 4.6, 4], col, 20, 0.4), P.tube([V(x - 2, Y - 0.4, z), V(x - 2, Y + 3, z)], 0.3, TIN, 6), P.tube([V(x + 2, Y - 0.4, z), V(x + 2, Y + 3, z)], 0.3, TIN, 6)
        taken(x, z, 5, 2); n += 1
    elif fits(x, z, 3, 2):
        P.m.box(V(x, Y + 0.6, z), (2.6, 1.0, 1.4), R.choice((0xC8A878, 0x2E2E36, 0xB87A5A)), rough=0.5)
        for sg in (-1, 1):
            P.m.box(V(x + sg * 2.3, Y + 0.62, z), (0.6, 1.06, 1.46), TIN, rough=0.2)
        taken(x, z, 3, 2); n += 1
free = lambda x, z: np.hypot(L.pos[:, 0] - x, L.pos[:, 2] - z).min() > 13
for _ in range(110):                                                                                                                                                                                                                              # tracks of gold, turning by eighths, each ending in a ring
    x, z = R.uniform(BX[0] + 8, BX[1] - 8), R.uniform(BZ[0] + 8, BZ[1] - 8)
    a = R.randint(0, 7) * math.pi / 4
    m_ = R.randint(2, 5)
    pts = [(x, z)]
    for _ in range(3):
        ln = R.uniform(14, 44)
        x, z = x + math.cos(a) * ln, z + math.sin(a) * ln
        pts.append((x, z))
        a += R.choice((-1, 1)) * math.pi / 4
    for k in range(m_):
        off = [(px + k * 2.0, pz + k * 2.0) for px, pz in pts]
        if any(edge(px, pz) > -5 for px, pz in off):
            continue
        for (ax, az), (bx, bz) in zip(off, off[1:]):
            A, B = V(ax, Y - 0.31, az), V(bx, Y - 0.31, bz)
            u = norm(B - A)
            P.m.box((A + B) / 2, (np.linalg.norm(B - A) / 2 + 0.3, 0.05, 0.42), 0xD8B050, u, np.cross(u, UP), 0.3)
        for px, pz in (off[0], off[-1]):
            P.lathe(V(px, Y - 0.3, pz), [(1.3, 0), (1.3, 0.12), (0.55, 0.12), (0.5, 0.02), (0.02, 0.02)], [GOLD, GOLD, 0x0E2A20, 0x0E2A20], 12, 0.3)

# ---- on the bench ------------------------------------------------------------------------------------------------------------------------------------------------------------
for k in range(-16, 17):                                                                                                                                                             # a cutting mat, ruled in squares
    for a, b in ((V(k * 50, -13.95, -760), V(k * 50, -13.95, 760)), (V(-800, -13.95, k * 47), V(800, -13.95, k * 47))):
        u = norm(b - a)
        P.m.box((a + b) / 2, (np.linalg.norm(b - a) / 2, 0.04, 0.5 if k % 4 else 1.2), 0x8ADCC8, u, np.cross(u, UP), 0.8)
a, d = V(-420, 12, 330), norm(V(1, 0, -0.16))                                                                                                                                          # a screwdriver
P.tube([a, a + d * 6, a + d * 40, a + d * 120, a + d * 150, a + d * 160, a + d * 172], [16, 24, 27, 25, 18, 15, 17], 0xE84A2A, 12, 0.35), P.tube([a + d * 172, a + d * 420], 7, TIN, 16, 0.2)
P.tube([a + d * 420, a + d * 440, a + d * 452], [7, 6, 1.4], TIN, 4, 0.2)
for k in range(3):
    P.tube([a + d * (52 + k * 24), a + d * (60 + k * 24)], 27.6, 0x2A2E3A, 12, 0.5)
b = V(410, -14, -150)                                                                                                                                                                             # a soldering iron, hot, in its stand
P.lathe(b, [(56, 0), (56, 10), (50, 13), (0.1, 13)], 0x3A4250, 36, 0.5)
u = norm(V(-0.62, 0.62, 0.35))
P.tube([b + u * 40 + UP * 8, b + u * 48 + UP * 8, b + u * 170 + UP * 8, b + u * 190 + UP * 8], [12, 15, 15, 11], 0x2AA8E0, 18, 0.4)
for k in range(16):
    e = [b + u * (14 + k * 3) + UP * 8 + (norm(np.cross(u, UP)) * math.cos(q) + np.cross(u, norm(np.cross(u, UP))) * math.sin(q)) * (13 + k * 0.25) for q in np.linspace(0, 2 * math.pi, 19)]
    P.tube(e, 0.8, TIN, 6, 0.25, caps=False)
P.tube([b + u * 190 + UP * 8, b + u * 230 + UP * 8, b + u * 250 + UP * 8], [5, 4.4, 0.8], 0xFF9A4A, 14, 0.9, GLOW)
s = V(330, -14, 300)                                                                                                                                                                                              # a reel of solder
P.lathe(s, [(60, 0), (60, 5), (36, 6), (36, 44), (60, 45), (60, 50), (14, 50), (14, 0)], [0x2E6AD8, 0x2E6AD8, TIN, 0x2E6AD8, 0x2E6AD8, 0x2E6AD8, 0x1E4A98], 40, 0.4)
for k in range(9):
    P.tube([s + UP * (9 + k * 4) + V(math.cos(q), 0, math.sin(q)) * 38 for q in np.linspace(0, 2 * math.pi, 33)], 2.2, TIN, 6, 0.2, caps=False)
for x, z, a in ((-350, -120, 0.4), (-370, -200, 2.0), (-345, 40, 1.2), (60, 260, 0.2), (-60, 240, 2.6), (360, 60, 1.0), (-200, -380, 0.7), (180, -390, 2.2)):                                                                        # loose screws, big as boats
    d = V(math.cos(a), 0, math.sin(a))
    o = V(x, -4, z)
    P.tube([o, o + d * 3, o + d * 7, o + d * 9], [2, 9, 10, 7], TIN, 20, 0.25)
    P.tube([o + d * (9 + k * 1.0) for k in range(34)] + [o + d * 48], [5.6 if k % 2 else 4.4 for k in range(34)] + [0.4], TIN, 14, 0.25)
hd = V(-120, 330, -520)                                                                                                                                                                                                                                          # the magnifying lamp over it all
P.tube([hd + V(math.cos(q) * 150, math.sin(q) * 60, math.sin(q) * 130) for q in np.linspace(0, 2 * math.pi, 61)], 16, WHITE, 12, 0.4, caps=False)
P.tube([hd + V(math.cos(q) * 131, math.sin(q) * 52 - 6, math.sin(q) * 113) for q in np.linspace(0, 2 * math.pi, 61)], 7, 0xFFF6E0, 8, 1.0, GLOW, caps=False)
P.tube([hd + V(-150, 0, 0), hd + V(-260, 60, -40), hd + V(-420, -200, -120), V(-560, -14, -640)], 9, WHITE, 12, 0.4), P.lathe(V(-560, -14, -640), [(80, 0), (80, 18), (10, 24)], WHITE, 30, 0.4)

# ---- what there is to do -------------------------------------------------------------------------------------------------------------------------------------------------------------------
P.boxes(S['grid'][0] + 48, -5.4, -1.8, 1.8, 5.4)
P.boxes(S['fins'][0] + 104, -4.8, 0, 4.8)
P.boxes(S['coils'][0] + 86, -4.8, 0, 4.8)
P.boxes(plug[0] + 26, -4.6, 0, 4.6)
P.boxes(S['disk'][0] + 118, -5.6, 0, 5.6)
P.boxes(S['ribbon'][0] + 92, -4.8, 0, 4.8)
P.boxes(S['ram'][0] + 80, -4.8, 0, 4.8)
P.pads((S['fins'][0] + 44, 0), (S['coils'][0] + 46, -4.6), (S['plug'][0] + 8, 4.6), (plug[1] - 8, 0), (S['disk'][0] + 84, 5.4), (S['ribbon'][0] + 40, 0), (S['ribbon'][0] + 130, 0), (launch - 34, 0), (S['ram'][0] + 36, 4.6))
P.zone('wind', (disc[0] + 10, disc[1] - 10), (-1, 1), 8.0)
P.machine('stomp', S['coils'][0] + 64, -4.4, 3.8, 0.0, 3.0), P.machine('stomp', S['coils'][0] + 102, 4.4, 3.8, 0.5, 3.0), P.machine('stomp', S['fins'][0] + 78, 4.4, 3.8, 0.0, 3.0), P.machine('stomp', S['fins'][0] + 82, -4.4, 3.8, 0.5, 3.0)
P.kick(L.len - 100, 4.6, 2.4), P.kick(S['coils'][0] + 128, -4.4), P.kick(plug[1] + 16, 4.4)
c.mark('mover', S['ram'][0] + 60, 0.55, 0.9), c.mark('mover', S['ribbon'][0] + 70, 0.6, 0.9), c.mark('mover', S['ribbon'][0] + 110, 0.6, 1.0)
P.save()
