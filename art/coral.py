"""Coral Coast, modelled as one place.  blender -b --factory-startup -P art/coral.py

A harbour town on a hill. The lap runs along the quay, up through the streets to the piazza, out
over the harbour on a viaduct, round the lighthouse rock, off its edge and through a sea arch into
a cave with a wreck in it, and home along a beach the tide comes for.
"""
import math, os, random, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from course import *

R = random.Random(4)
W = 1.2     # usual room between the edge of the road and the wall
#        x     z     y     half  left        right       section
CTL = [
    (-58,    1,  3.0,  7.4,  8.4,  8.4, 'quay'),
    (-10,    0,  3.0,  7.8,  8.8,  8.8),
    (46,     0,  3.0,  7.6,  8.6,  8.6),
    (86,    -7,  3.4,  7.2,  8.2,  8.4, 'gate'),
    (110,  -34,  5.0,  6.8,  7.8,  7.8),
    (110,  -68,  8.0,  6.2,  7.2,  7.2, 'street'),
    (90,   -98, 10.8,  6.2,  7.2,  7.2),
    (54,  -104, 12.6,  6.0,  7.0,  7.0),
    (24,   -91, 13.8,  6.0,  7.0,  7.0),
    (-6,   -97, 14.6,  8.8,  9.8,  9.8),
    (-42, -104, 15.0,  15.6, 17.4,  17.4, 'piazza'),
    (-76,  -90, 15.0,  9.4, 10.4, 10.4),
    (-86,  -58, 15.2,  6.6,  7.4,  7.4, 'viaduct'),
    (-76,  -24, 15.8,  6.4,  7.2,  7.2),
    (-52,   16, 16.6,  6.4,  7.2,  7.2),
    (-20,   48, 17.6,  6.4,  7.2,  7.2),
    (22,    64, 18.8,  6.6,  7.4,  7.4),
    (62,    64, 20.8,  7.0,  7.8,  7.8, 'rock'),
    (100,   74, 23.6,  7.2,  8.0,  8.0),
    (116,  104, 26.6,  7.2,  8.0,  8.0),
    (100,  134, 29.2,  7.6,  8.4,  8.4),
    (68,   145, 30.6,  8.2,  9.0,  9.0),
    (40,   147, 31.0,  8.2,  9.0,  9.0, 'flight'),
    (-20,  146, 20.0,  8.2,  9.0,  9.0),
    (-84,  140,  5.6,  9.5,  11.,  11.),
    (-112, 134,  4.6,  10.,  12.,  12., 'cave'),
    (-144, 120,  3.6,  9.0,  11.5, 11.5),
    (-160,  92,  3.2,  7.4,  8.6,  8.6),
    (-161,  50,  3.2,  7.4,  8.6,  8.6, 'mouth'),
    (-172,  12,  3.2,  10.,  13.5, 10.8, 'beach'),
    (-180, -26,  3.2,  11.,  15.,  11.5),
    (-166, -62,  3.4,  10.,  14.,  10.8),
    (-132, -74,  3.8,  8.0,  9.4,  9.0, 'hook'),
    (-104, -50,  3.6,  7.4,  8.4,  8.4),
    (-88,  -16,  3.2,  7.2,  8.2,  8.2),
]
L = Line(CTL)
S = L.sec
n = L.n
for k, (a, b) in S.items():
    print(f'  {k:8} {a:6.0f} {b:6.0f}')
ramp_end = S['flight'][0] + 4
land_at = S['cave'][0] - 20
for i in L.within(ramp_end, land_at):
    L.flags[i] |= GAP
for i in L.within(S['viaduct'][0] + 14, S['rock'][0] + 6):
    L.flags[i] |= DECK
L.flatten(*S['piazza'])
L.flatten(S['flight'][0] - 20, S['cave'][0] + 26)
L.flatten(S['beach'][0], S['beach'][1] - 14)
L.flatten(S['quay'][0] - 10, S['quay'][1] - 20)
CAVE = (S['cave'][0] - 6, S['mouth'][0] + 14)
for i in L.within(*CAVE):
    L.flags[i] |= INDOOR
    L.day[i] = mix(1, 0.2, smooth(0, 22, min(L.s[i] - CAVE[0], CAVE[1] - L.s[i])))
sec = np.empty(n, object)
for k, (a, b) in S.items():
    sec[L.within(a, b)] = k


def along(i, a, b, ease=14.0):
    """1 between a and b, easing in and out over that many metres outside them."""
    s = L.s[i]
    return smooth(a - ease, a, s) * smooth(b + ease, b, s)


BEACH = (S['beach'][0] + 6, S['beach'][1] - 26)
PIER = -1.0         # where the boardwalk's edge runs, across the road


def split(i): return along(i, *BEACH, 20)


def prof(i, lat):
    """Height of the surface over the plain road."""
    i, lat = np.asarray(i), np.asarray(lat, float)
    y = np.zeros(np.broadcast(i, lat).shape)
    # The cave floor is a dry streambed that curls up at the sides
    c = along(i, S['cave'][0] + 18, S['mouth'][0] - 44, 14)
    y = y + c * 3.4 * smooth(0.42, 1.08, np.abs(lat) / L.wl[i]) ** 1.5
    # The sand shelves away to the sea
    y = y - split(i) * (1.75 * smooth(PIER - 0.2, PIER - 1.6, lat) + 0.9 * smooth(-7, -15, lat))
    # A camber on the streets
    street = along(i, *S['street'], 5)
    y = y - street * 0.16 * (lat / L.hw[i]) ** 2
    return y


ALL = np.arange(n)
drive = ALL[(L.flags & GAP) == 0]
deck = ALL[(L.flags & DECK) > 0]


def run(a, b): return L.within(a, b)


# ---- the land ------------------------------------------------------------------

SHORE = [(-96, 10.5), (104, 10.5), (118, -4), (138, -20), (150, -70), (168, -130), (215, -230), (240, -420),
         (-420, -420), (-330, -230), (-236, -130), (-205, -88), (-196, -50), (-197, -20), (-190, 20), (-196, 48), (-216, 90),
         (-205, 136), (-160, 168), (-112, 160), (-100, 120), (-108, 70), (-112, 36), (-104, 14)]
ROCK = (77, 104)


def shore(x, z): return poly_dist(x, z, SHORE)


def height(x, z):
    """The lie of the land without its rocks and roads."""
    d = shore(x, z)
    harbour = smooth(-14, 2, z) * smooth(-112, -92, x) * smooth(128, 108, x) * (z < 40)
    wide = mix(30, 2.5, harbour)
    low = mix(-8.0, mix(2.5, 2.9, harbour), smooth(-wide, mix(9, 0.5, harbour), d))
    v = fbm(x, 0, z, 0.02, 4, 3)
    town = smooth(-104, -84, x)
    hill = 12.2 * smooth(-10, -94, z) * town + (1 - town) * 9 * smooth(-84, -130, z)
    inland = smooth(-2, 120, d)
    back = 58 * inland * smooth(-122, -300, z) * (0.35 + 1.1 * v) + 10 * smooth(-118, -150, z) * v
    east = 9 * smooth(124, 150, x) * smooth(4, 26, d) * v
    return low + (hill + back + east) * smooth(-2, 16, d) + (v - 0.5) * 1.6 * smooth(4, 14, d)


def strata(x, y, z):
    """Ledges, cracks and boulders in the cliffs."""
    w = fbm(x, y, z, 0.035, 3, 21)
    q = y * 0.17 + w * 3.4
    ledge = np.abs((q % 1.0) - 0.5) * 2
    lumps = fbm(x, y * 0.6, z, 0.085, 4, 9) - 0.5
    crack = np.abs(noise(x * 0.16, y * 0.03, z * 0.16, 31) - 0.5) * 2
    soft_ = fbm(x, y, z, 0.022, 2, 63)
    big = fbm(x, y * 0.35, z, 0.04, 3, 71) - 0.5
    return mix(0.25, 1.15, smooth(0.35, 0.65, soft_)) * (smooth(0.1, 0.9, ledge) - 0.5) + 2.6 * lumps + 6.5 * big - 1.3 * smooth(0.13, 0.0, crack)


def crag(g, c, r, top, flare=0.14, foot=0.0, power=2.0, turn=0.0):
    """A sheer-sided mass of rock. top(x, z) or a number is where it levels off."""
    X, Y, Z = g.cube()
    a, b = math.cos(turn), math.sin(turn)
    dx, dz = g.X - c[0], g.Z - c[1]
    u, v = dx * a + dz * b, dz * a - dx * b
    ang = np.arctan2(dz, dx)
    wob = 1 + 0.16 * (fbm(np.cos(ang) * 2 + c[0], 0, np.sin(ang) * 2, 0.9, 3, 8) - 0.5) * 2
    e = (np.abs(u / r[0]) ** power + np.abs(v / r[1]) ** power) ** (1 / power) / wob
    side = (e - 1) * min(r)
    t = top(g.X, g.Z) if callable(top) else top
    d = side[:, None, :] + (Y - foot - 12) * flare
    return smax(d, (Y - (np.broadcast_to(t, g.X.shape))[:, None, :]) * 0.9, 3.0)


g = Solid((-262, -9, -196), (176, 52, 204))
X, Y, Z = g.cube()
print('solid', g.dim)
g.d = ((Y - height(g.X, g.Z)[:, None, :]) * 0.85).astype(np.float32)
# The headland over the cave, its shoulder, the lighthouse rock and the sea arch
rocks = crag(g, (-154, 104), (56, 62), lambda x, z: 30 + 9 * fbm(x, 0, z, 0.03, 3, 4), 0.16, power=2.6, turn=0.2)
rocks = smin(rocks, crag(g, (-190, 70), (22, 40), 19, 0.2), 6)
rocks = smin(rocks, crag(g, (-118, 78), (20, 30), 17, 0.22), 6)
lone = crag(g, ROCK, (30, 30), 37.5, 0.10)
shelf = crag(g, ROCK, (47, 48), 17, 0.30)
rocks = np.minimum(rocks, smin(lone, shelf, 5))
A = (-18, 146)
arch = crag(g, A, (11, 47), 47, 0.05, power=3.4, turn=-0.12)
ring = np.sqrt(((g.Z - A[1]) / 27)[:, None, :] ** 2 + (np.maximum(Y - 6, 0) / 30) ** 2)
arch = np.maximum(arch, (1 - ring) * 24)
rocks = np.minimum(rocks, arch)
for c, r, t in (((-50, 190), (9, 8), 22), ((-66, 178), (6, 7), 12), ((20, 186), (8, 10), 15), ((140, 150), (9, 8), 17), ((150, 128), (6, 6), 9),
                ((-236, 36), (9, 11), 24), ((-246, 10), (6, 6), 11), ((-240, -34), (7, 9), 14), ((128, 60), (6, 7), 8), ((46, 176), (5, 5), 7)):
    rocks = np.minimum(rocks, crag(g, c, r, t, 0.12))
near = np.nonzero(np.abs(rocks) < 8)
# Gently towards the top, so that no crumbs come loose
rocks[near] += strata(g.x[near[0]], g.y[near[1]], g.z[near[2]]).astype(np.float32)
# Nothing hangs in the way of the fliers
rocks = np.where((np.abs(g.X - A[0]) < 22)[:, None, :], np.maximum(rocks, (0.9 - ring) * 24), rocks)
g.d = smin(g.d, rocks.astype(np.float32), 2.5).astype(np.float32)
del rocks, lone, shelf, arch, ring

ROOF = (S['cave'][0] + 34, S['mouth'][0] - 8)


def vault(i, lat):
    s = L.s[i]
    hall = smooth(S['cave'][0] + 4, S['cave'][0] + 40, s) * smooth(S['mouth'][0] + 4, S['mouth'][0] - 14, s)
    return 14 + 7 * hall


# Roads, lowest first, so a high one never cuts through what it crosses
quay = np.concatenate([run(S['hook'][0] - 10, S['quay'][1] + 2 + L.len)])
quay = run(S['hook'][0] - 10, L.len + S['gate'][0] + 4) if S['gate'][0] < S['hook'][0] else quay
g.road(L, quay, prof, slope=3.0)
g.road(L, run(S['mouth'][0] + 6, S['hook'][0] + 2), prof, slope=0.7, side=3)
g.road(L, run(S['gate'][0] - 4, S['viaduct'][0] + 20), prof, slope=2.2)
g.road(L, run(S['rock'][0] - 6, ramp_end - 1), prof, slope=3.2, side=1.0, open_=0.12)
g.road(L, run(land_at + 1, CAVE[1] + 4), prof, over=0.4, slope=1.3, head=vault, rough=2.6)
# The road's foundations are cliffs like the rest
i, lat, _ = L.nearest(g.X, g.Z, run(S['rock'][0] - 4, ramp_end - 1))
out = np.abs(lat) - L.wr[i]
band = (np.hypot(g.X - ROCK[0], g.Z - ROCK[1]) < 74)[:, None, :] & (Y < (L.pos[i, 1] - 1.6)[:, None, :]) & (out > 1.0)[:, None, :] & (np.abs(g.d) < 7)
k = np.nonzero(band)
g.d[k] += (strata(g.x[k[0]], g.y[k[1]], g.z[k[2]]) * 2.3 * smooth(1.0, 5.0, out[k[0], k[2]]) + 0.6).astype(np.float32)
# What holds up one road must not lie on another beside it
for q in (quay, run(S['mouth'][0] + 6, S['hook'][0] + 2), run(S['gate'][0] - 4, S['viaduct'][0] + 20), run(S['rock'][0] - 6, ramp_end - 1)):
    g.road(L, q, prof, fill=False, open_=0.1, lid=9)
# Icicles of stone hang from the roof
for _ in range(70):
    j = R.choice(list(run(S['cave'][0] + 6, S['mouth'][0] - 50)))
    lt = R.uniform(-1.15, 1.15) * L.wl[j]
    q = L.pos[j] + L.right[j] * lt
    long_, wide_ = R.uniform(3, 7), R.uniform(0.9, 1.7)
    ix, iz = int(q[0] - g.lo[0]), int(q[2] - g.lo[2])
    col = g.d[ix, :, iz]
    air = np.nonzero((col > 0) & (g.y > q[1] + 3))[0]
    if not len(air):
        continue
    roof = air[0] + np.argmax(col[air[0]:] < 0)
    yr = g.y[roof]
    if yr - long_ < q[1] + (8.5 if abs(lt) < 8 else 4) or yr > q[1] + 30:
        continue
    x0, x1, z0, z1 = ix - 4, ix + 5, iz - 4, iz + 5
    rr_ = np.hypot(g.X[x0:x1, z0:z1] - q[0], g.Z[x0:x1, z0:z1] - q[2])[:, None, :]
    h_ = np.clip((g.y[None, :, None] - (yr - long_)) / (long_ + 2), 0, 1.2)
    cone_ = np.where((g.y[None, :, None] > yr - long_ - 1) & (g.y[None, :, None] < yr + 2), rr_ - wide_ * h_ ** 0.8, 50)
    g.d[x0:x1, :, z0:z1] = smin(g.d[x0:x1, :, z0:z1], cone_, 1.2)
# Light falls through a hole in the roof onto the wreck
WRECK = S['mouth'][0] - 21
hole = L.frame(WRECK)[0]
q = np.hypot((g.X - hole[0] + 3) / 1.25, g.Z - hole[2])[:, None, :] - (7.5 + (Y - 14) * 0.10)
q = q + 2.6 * (fbm(g.X[:, None, :], Y, g.Z[:, None, :], 0.12, 2, 6) - 0.5)
g.d = np.maximum(g.d, np.minimum(-q, (Y - 10) * 0.8)).astype(np.float32)
# Dredged deep enough for boats
deep = smooth(-1, -5, shore(g.X, g.Z)) * smooth(-106, -96, g.X) * smooth(-10, 14, g.Z)
g.d = np.maximum(g.d, np.where((deep > 0.5)[:, None, :] & (np.hypot(g.X - ROCK[0], g.Z - ROCK[1]) > 62)[:, None, :], -Y - 6.0, -50)).astype(np.float32)

light = g.light()
p, t, nn = g.skin(0.012)
print('land', len(t), 'tris')
mid = p[t].mean(1)
keep = (mid[:, 1] > -8.6) & (mid[:, 0] > g.lo[0] + 1) & (mid[:, 0] < g.x[-1] - 1) & (mid[:, 2] > g.lo[2] + 1) & (mid[:, 2] < g.z[-1] - 1) & (mid[:, 1] < 51)
t = t[keep]
t = whole(t, len(p), 1500)
used, t = np.unique(t, return_inverse=True)
p, nn, t = p[used], nn[used], t.reshape(-1, 3)
shade = np.clip(g.sample(light, p + nn * 1.6), 0, 1)

town_i, town_lat, _ = L.nearest(p[:, 0], p[:, 2], run(S['quay'][0], S['viaduct'][0] + 12))
off = np.abs(town_lat) - np.where(town_lat > 0, L.wr[town_i], L.wl[town_i])
v1 = fbm(p[:, 0], p[:, 1], p[:, 2], 0.05, 4, 2)
v2 = fbm(p[:, 0], 0, p[:, 2], 0.13, 3, 12)
steep_ = (np.hypot(p[:, 0] - ROCK[0], p[:, 2] - ROCK[1]) < 66) | (p[:, 0] < -88) & (p[:, 2] > 26) | (p[:, 2] > 60)
rock_ = smooth(mix(0.80, 0.93, steep_), mix(0.62, 0.80, steep_), nn[:, 1] + (v2 - 0.5) * 0.12)
grass = smooth(3.6, 4.9, p[:, 1] + (v1 - 0.5) * 3) * smooth(0.25, 0.5, shade + (v2 - 0.5) * 0.3)
pave = smooth(9, 5, off + (v2 - 0.5) * 6) * (np.abs(p[:, 1] - L.pos[town_i, 1]) < 5) * smooth(-112, -96, p[:, 0])
rock_ = np.maximum(rock_, smooth(0.35, 0.1, shade))
soft = (1 - rock_) * (1 - pave)
weight = np.stack([(1 - grass) * soft, grass * soft, rock_, pave * (1 - rock_)], 1) * mix(0.42, 1, shade)[:, None]

c = Course('coral', L)
c.mesh(LAND, (p, nn, weight, np.zeros((len(p), 2)), t))
# Hills that carry on to the horizon
STEP = 8.0
hx, hz = np.arange(-760, 900, STEP), np.arange(-980, 60, STEP)
HX, HZ = np.meshgrid(hx, hz, indexing='ij')


def far(x, z):
    ridge = 1 - np.abs(fbm(x, 0, z, 0.0045, 4, 40) * 2 - 1)
    inland = smooth(-190, -620, z)
    return height(x, z) + inland * smooth(20, 260, shore(x, z)) * 150 * ridge ** 2


HY = far(HX, HZ)
HN = norm(np.stack([far(HX - 3, HZ) - far(HX + 3, HZ), np.full(HX.shape, 6.0), far(HX, HZ - 3) - far(HX, HZ + 3)], -1))
inside = (HX > g.lo[0] + 3) & (HX < g.x[-1] - 3) & (HZ > g.lo[2] + 3) & (HZ < g.z[-1] - 3)
HY = np.where(inside, HY - 4, HY)
hv = fbm(HX, 0, HZ, 0.02, 4, 2)
hr = smooth(0.80, 0.62, HN[..., 1])
hg = smooth(3.6, 4.9, HY + (hv - 0.5) * 3)
HW = np.stack([(1 - hg) * (1 - hr), hg * (1 - hr), hr, 0 * hr], -1)
ii = np.arange(HX.size).reshape(HX.shape)
q = np.stack([ii[:-1, :-1], ii[:-1, 1:], ii[1:, 1:], ii[1:, :-1]], -1).reshape(-1, 4)
core = (inside[:-1, :-1] & inside[1:, 1:] & inside[:-1, 1:] & inside[1:, :-1]).reshape(-1)
wet = HY.reshape(-1)[q].max(1) < -6
q = q[~core & ~wet]
c.mesh(LAND, (np.stack([HX, HY, HZ], -1).reshape(-1, 3), HN.reshape(-1, 3), HW.reshape(-1, 4), np.zeros((HX.size, 2)), np.concatenate([q[:, [0, 1, 2]], q[:, [0, 2, 3]]])), 240)

# The bed of the open sea
BED = -8.05
c.mesh(LAND, (np.array([(-1500, BED, -1500), (-1500, BED, 1500), (1500, BED, 1500), (1500, BED, -1500)], float), np.tile(UP, (4, 1)), np.tile([1.0, 0, 0, 0], (4, 1)), np.zeros((4, 2)), np.array([(0, 1, 2), (0, 2, 3)])), 9999)

# ---- the road --------------------------------------------------------------------

exec(open(os.path.join(HERE, 'coral_build.py')).read())
