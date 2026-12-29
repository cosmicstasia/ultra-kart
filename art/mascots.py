"""Mascots of free software projects. See CREDITS.md for who drew them and their licences.

Sculpted with the same tools as the original racers, following each project's own artwork.
"""
from characters import *


def ellipse(clay, c, r, m, lift=0.003, tilt=0.0, n=26, rows=5):
    """A flat oval on the face, seen from the front."""
    ct, st = math.cos(tilt), math.sin(tilt)
    g = []
    for i in range(rows + 1):
        k = max(i / rows, 0.001)
        for j in range(n + 1):
            x, y = r[0] * k * math.cos(TAU * j / n), r[1] * k * math.sin(TAU * j / n)
            g.append((c[0] + x * ct - y * st, c[1] + x * st + y * ct))
    p = front(clay, g, lift)
    o = mk([tuple(map(float, q)) for q in p], [(i * (n + 1) + j, i * (n + 1) + j + 1, (i + 1) * (n + 1) + j + 1, (i + 1) * (n + 1) + j) for i in range(rows) for j in range(n)], m)
    fix_open(o)
    return o


def spot(clay, x, y, r, m, lift=-0.001):
    """A small bead on the face: a nostril or a glint."""
    p = front(clay, [(x, y)], lift)[0]
    return ell(tuple(map(float, p)), r, m, None, 12)


def belly(b, o, m, w, y0, y1):
    """An oval front of another colour."""
    c, h = (y0 + y1) / 2, (y1 - y0) / 2
    return dye(o, on(lambda x, y, z: np.maximum((np.hypot(x / w, (y - c) / h) - 1) * w, z - 0.12)), m, b)


def feet(m, r=(0.088, 0.044, 0.135), toes=3):
    def one(s):
        c = Clay().add(ball((0.145 * s, 0.375, -0.53), r)).add(limb([(0.14 * s, 0.47, -0.40), (0.14 * s, 0.39, -0.46)], [0.072, 0.06]), 0.04)
        for k in range(toes):
            x = (k - (toes - 1) / 2) * r[0] * 0.72
            c.add(ball((0.145 * s + x, 0.366, -0.53 - r[2] * 0.86), (r[0] * 0.38, r[1] * 0.8, r[2] * 0.30)), 0.012)
        return c.mesh(m, 0.010, 420)
    return both(one)


# ---- the mascots -----------------------------------------------------------

def tux():
    n, f, wh, gold = 'tux', skin('tux', 0x16171D, 0.34), skin('tux white', 0xF6F7FA, 0.42), skin('tux beak', 0xFFB312, 0.30)
    h = Clay()
    h.add(ball((0, 0.415, 0.02), (0.285, 0.275, 0.275)))
    h.add(ball((0, 0.235, 0.025), (0.300, 0.210, 0.280)), 0.12)
    h.add(limb([(0, 0.12, 0.03), (0, -0.03, 0.02)], [0.235, 0.165]), 0.10)
    h.both(lambda s: ball((0.155 * s, 0.265, -0.115), (0.125, 0.095, 0.130)), 0.08)
    e = Eyes(0.094, 0.420, -0.158, 0.112, 9, (0.74, 1.0, 0.86), lid=0.96, mood=-0.05, thick=0.015).set(h)
    o = h.mesh(f, 0.0076, 9500)
    face = lambda x, y, z: np.maximum(np.minimum.reduce([(np.hypot((x - 0.098) / 0.118, (y - 0.425) / 0.168) - 1) * 0.12, (np.hypot(x / 0.235, (y - 0.255) / 0.112) - 1) * 0.11]), z + 0.05)
    dye(o, flip(face), wh, h)
    up = Clay().add(ball((0, 0.300, -0.315), (0.138, 0.050, 0.125), rot(5, 0, 0))).add(ball((0, 0.335, -0.300), (0.075, 0.050, 0.095)), 0.05).add(limb([(0, 0.310, -0.38), (0, 0.292, -0.455), (0, 0.268, -0.475)], [0.058, 0.036, 0.014]), 0.04)
    up.cut(ball((0, 0.225, -0.34), (0.24, 0.055, 0.22)), 0.012)
    up.cuts(lambda s: ball((0.030 * s, 0.358, -0.388), (0.009, 0.007, 0.016), rot(-30, 0, 0)), 0.006)
    ub = up.mesh(gold, 0.006, 2000)
    shade(ub, lambda x, y, z: blend((1.06, 1.05, 1.0), (0.92, 0.66, 0.42), step(0.315, 0.272, y)))
    lo = Clay().add(ball((0, 0.253, -0.300), (0.122, 0.026, 0.112))).add(ball((0, 0.250, -0.392), (0.050, 0.018, 0.045)), 0.03)
    lo.cut(ball((0, 0.300, -0.33), (0.105, 0.044, 0.110)), 0.008)
    rig('jaw', [lo.mesh(skin('tux beak low', 0xE48E08, 0.35), 0.006, 900), ell((0, 0.262, -0.300), (0.064, 0.014, 0.080), M('tongue', 0xE8606F, 0.35), rot(4, 0, 0), 16)], (0, 0.262, -0.17))
    brows(h, [(0.035, 0.585), (0.095, 0.612), (0.165, 0.590)], [0.008, 0.013, 0.004], skin('tux brow', 0x3A3E4C, 0.4), 0.005)
    head(n, [o, ub] + e.balls(0x2B4C7A, 0.60, 0.58, 1.2, cross=0.16), e.shut(wh))
    b = trunk(1.12, 1.05, 0.12)
    j = b.mesh(f, 0.010, 3200)
    belly(b, j, wh, 0.168, 0.44, 0.965)
    group(f'{n}.torso', [j] + scarf(b, y=0.945, R=0.150) + feet(gold, (0.105, 0.036, 0.150)), (0, 0.5, 0.2))
    # Flippers with a fold for a thumb
    bare(n, f, 2, 1.06, fat=0.98)
    t = Clay().add(limb([(0, 0, 0), (0, 0.01, 0.12), (0, 0.07, 0.22)], [0.10, 0.07, 0.008], 0.55, (0, 1, -0.4)), 0.02)
    group(f'{n}.tail', [t.mesh(f, 0.009, 500)], (0, 0, 0), (0, 0.56, 0.36))


def ferris():
    n, f = 'ferris', skin('ferris', 0xF8560E, 0.46)
    lowc, dk = skin('ferris under', 0xFF9A55, 0.45), M('ferris line', 0x5E1604, 0.6)
    h = Clay()
    h.add(ball((0, 0.325, 0.02), (0.430, 0.215, 0.315)))
    h.add(ball((0, 0.245, -0.055), (0.360, 0.150, 0.260)), 0.12)
    h.add(limb([(0, 0.16, 0.03), (0, -0.05, 0.02)], [0.16, 0.10]), 0.12)
    h.both(lambda s: ball((0.285 * s, 0.275, -0.09), (0.115, 0.090, 0.150)), 0.08)
    # Two rows of spikes that grow out of the shell
    for z, r, m, k in ((0.03, 1.0, 13, 1.0), (0.175, 0.86, 9, 0.8)):
        for i in range(m):
            a = math.radians(6 + 168 * i / (m - 1))
            o_ = V((math.cos(a) * 0.405 * r, 0.325 + math.sin(a) * 0.195 * r, z))
            d = V((math.cos(a) * 0.80, math.sin(a), 0.16 if z > 0.1 else -0.04)).normalized()
            l = k * (1.0 + 0.18 * (i % 2))
            h.add(limb([o_ - d * 0.02, o_ + d * 0.055 * l, o_ + d * 0.118 * l], [0.058 * k, 0.036 * k, 0.003]), 0.022)
    # Soft hollows under each brow give the eyes somewhere to sit
    e = Eyes(0.135, 0.312, -0.182, 0.118, 10, (0.72, 0.92, 0.80), lid=1.0, thick=0.014, soft=0.05).set(h)
    o = h.mesh(f, 0.0078, 12500)
    shade(o, lambda x, y, z: blend((1.0, 1.0, 1.0), (1.02, 1.5, 1.4), 0.55 * step(0.40, 0.60, y)))
    dye(o, throat(0.155, 0.0, 0.085, 1.6), lowc, h)
    black_ = lambda e_, a: (0.003, 0.003, 0.005)
    bk, gl = M('EYE iris', 0xFFFFFF, 0.05), M('EYE glint', 0xFFFFFF, 0.1, 0, 1.5)
    balls = [e.dome(s, e.R, bk, 1.5, rings=10, seg=32, tone=lambda e_, a: mixc((0.003, 0.003, 0.005), (0.050, 0.018, 0.010), smooth(0.0, -0.9, math.sin(a) * e_))) for s in (-1, 1)]
    for s, k in ((-1, 'iris_l'), (1, 'iris_r')):
        rig(k, [e.dome(s, e.R * 1.012, gl, 0.225, (0.16, 0.34), (1, 1.2), 3, 20), e.dome(s, e.R * 1.012, gl, 0.095, (-0.22, -0.30), (1, 1), 2, 14)], e.frame(s)[0])
    brows(h, [(0.070, 0.462), (0.130, 0.484), (0.205, 0.458)], [0.008, 0.0145, 0.005], dk, 0.004)
    mouths(h, 0.074, 0.188, 0.022, 0x5E1604, 0.0085, 0.072, teeth=0)
    blush = [ellipse(h, (0.262 * s, 0.232), (0.042, 0.026), skin('ferris blush', 0xFFB08A, 0.55)) for s in (-1, 1)]
    head(n, [o] + balls + blush, e.shut(f))
    b = trunk(1.08, 1.05, 0.10)
    # Walking legs folded over the cockpit sides
    for i in range(3):
        z = 0.03 + 0.125 * i
        b.both(lambda s: limb([(0.15 * s, 0.76, z), (0.34 * s, 0.855 - 0.03 * i, z - 0.02)], [0.060, 0.048]), 0.025)
        b.both(lambda s: limb([(0.35 * s, 0.86 - 0.03 * i, z - 0.02), (0.475 * s, 0.70 - 0.02 * i, z - 0.01), (0.505 * s, 0.54, z + 0.02)], [0.054, 0.034, 0.004]), 0.012)
    j = b.mesh(f, 0.0095, 6000)
    belly(b, j, lowc, 0.150, 0.46, 0.935)
    for y in (0.83, 0.75, 0.67):
        w = 0.135 * math.sqrt(1 - ((y - 0.70) / 0.24) ** 2)
        RIG.setdefault('_', [[], (0, 0, 0)])[0].append(line(b, [(-w, y + 0.008), (0, y - 0.004), (w, y + 0.008)], [0.002, 0.0055, 0.002], skin('ferris fold', 0xD9692C, 0.5), 0.0))
    folds = RIG.pop('_')[0]
    group(f'{n}.torso', [j] + folds + scarf(b, y=0.952, R=0.112), (0, 0.5, 0.2))
    a = Clay().add(limb([(0, 0, 0), (0, 0.006, -0.1), (0, 0, -0.18)], [0.074, 0.054, 0.052]), 0.02).add(ball((0, 0, -0.21), 0.062), 0.02)
    group(f'{n}.arm', [a.mesh(f, 0.008, 700)], (0, 0, 0))
    # Great claws, with a hinge and a saw edge
    c = Clay().add(limb([(0, 0, 0), (0, 0, -0.09), (0, 0, -0.14)], [0.052, 0.044, 0.046]), 0.01)
    c.add(ball((0, 0.012, -0.225), (0.074, 0.092, 0.100)), 0.02)
    c.add(limb([(0, 0.055, -0.25), (0, 0.118, -0.335), (0, 0.098, -0.430), (0, 0.040, -0.480)], [0.074, 0.066, 0.044, 0.005], 0.85, (1, 0, 0)), 0.03)
    for k in range(4):
        c.add(ball((0, 0.052 + 0.007 * k * (2.2 - k), -0.335 - 0.032 * k), (0.022 - 0.002 * k, 0.017, 0.015)), 0.008)
    th = Clay().add(limb([(0, -0.035, -0.235), (0, -0.090, -0.310), (0, -0.074, -0.385), (0, -0.018, -0.438)], [0.050, 0.047, 0.034, 0.004], 0.85, (1, 0, 0)), 0.02)
    cm = c.mesh(f, 0.0065, 2300)
    dye(cm, on(lambda x, y, z: z + 0.445), dk, c)
    tm = th.mesh(f, 0.0065, 700)
    dye(tm, on(lambda x, y, z: z + 0.402), dk, th)
    hands(n, [], [cm, tm, cuff(piping(), -0.128, 0.046, 0.012, 1.9)])


def gopher():
    n, f, tan = 'gopher', fur('gopher', 0x5ACBE6, 0.7), skin('gopher tan', 0xF4CD98, 0.6)
    h = Clay()
    h.add(ball((0, 0.415, 0.02), (0.300, 0.275, 0.272)))
    h.add(ball((0, 0.215, 0.025), (0.315, 0.205, 0.285)), 0.14)
    h.add(limb([(0, 0.12, 0.03), (0, -0.03, 0.02)], [0.245, 0.170]), 0.10)
    e = Eyes(0.150, 0.455, -0.170, 0.142, 13, (0.86, 0.88, 0.86), lid=1.0, thick=0.015, soft=0.03).set(h)
    o = h.mesh(f, 0.0078, 9000)
    shade(o, lambda x, y, z: blend((1.12, 1.06, 1.03), (0.86, 0.92, 0.98), step(0.55, 0.12, y)))
    mz = Clay().both(lambda s: ball((0.048 * s, 0.285, -0.300), (0.082, 0.062, 0.066)), 0.035).add(ball((0, 0.262, -0.285), (0.070, 0.050, 0.060)), 0.03)
    mo = mz.mesh(tan, 0.006, 1300)
    nose = Clay().add(ball((0, 0.338, -0.352), (0.050, 0.033, 0.034)), 0.01).mesh(black(), 0.006, 500)
    tooth = both(lambda s: box((0.0185 * s, 0.206, -0.322), (0.0172, 0.036, 0.0115), M('tooth', 0xFFFBF2, 0.2), 0.009, rot(-6, 0, 0), 3))
    lip = M('gopher lip', 0x7A5230, 0.7)
    rig('calm', [line(mz, [(-0.092, 0.276), (-0.045, 0.246), (0, 0.266), (0.045, 0.246), (0.092, 0.276)], [0.003, 0.0065, 0.0065, 0.0065, 0.003], lip, 0.001, 0.8, 5)])
    maw, red = M('maw', 0x4A0E1A, 0.55), M('tongue', 0xE8606F, 0.35)
    rig('happy', [ellipse(h, (0, 0.205), (0.078, 0.064), maw, 0.004), ellipse(h, (0, 0.172), (0.046, 0.024), red, 0.008),
                  line(h, [(0.078 * math.cos(a), 0.205 + 0.064 * math.sin(a)) for a in [TAU * i / 18 for i in range(19)]], 0.006, lip, 0.004, 0.8, 2)])
    rig('ow', [ellipse(h, (0, 0.198), (0.046, 0.056), maw, 0.004), line(h, [(0.046 * math.cos(a), 0.198 + 0.056 * math.sin(a)) for a in [TAU * i / 18 for i in range(19)]], 0.006, lip, 0.004, 0.8, 2)])
    whisk = [spot(mz, 0.074 * s, 0.296 - 0.018 * k, 0.0048, lip) for s in (-1, 1) for k in range(2)] + [spot(mz, 0.094 * s, 0.290, 0.0048, lip) for s in (-1, 1)]
    head(n, [o, mo, nose, spot(Clay().add(ball((0, 0.338, -0.352), (0.050, 0.033, 0.034))), 0.014, 0.356, (0.013, 0.006, 0.005), M('EYE glint', 0xFFFFFF, 0.1, 0, 1.5))] + tooth + whisk + e.balls(0x2A2A33, 0.40, 0.72, 1.15, cross=0.06, glint=1.3), e.shut(f))
    def ear(s):
        c = Clay().add(ball((0.232 * s, 0.665, 0.03), (0.084, 0.090, 0.050), rot(0, -s * 18, -s * 25))).add(ball((0.19 * s, 0.61, 0.04), (0.06, 0.06, 0.05)), 0.03)
        c.cut(ball((0.232 * s, 0.670, -0.022), (0.054, 0.058, 0.034), rot(0, -s * 18, -s * 25)), 0.012)
        a = c.mesh(f, 0.007, 900)
        return [dye(a, on(lambda x, y, z: np.sqrt(((x - 0.232 * s) / 0.056) ** 2 + ((y - 0.670) / 0.060) ** 2 + ((z + 0.022) / 0.040) ** 2) - 1.0), fur('gopher inner', 0x2B87A6, 0.8), c)]
    pair(n, ear, (0.2, 0.60, 0.04))
    b = trunk(1.12, 1.06, 0.13)
    j = b.mesh(f, 0.010, 3200)
    belly(b, j, fur('gopher belly', 0xC4F1F8, 0.7), 0.135, 0.46, 0.93)
    group(f'{n}.torso', [j] + scarf(b, y=0.945, R=0.155) + feet(tan), (0, 0.5, 0.2))
    bare(n, f, 4, 0.98, palm=tan)
    group(f'{n}.tail', [Clay().add(ball((0, 0.025, 0.07), (0.062, 0.062, 0.080))).warp(lambda p: 0.004 * np.sin(p[:, 0] * 90) * np.sin(p[:, 1] * 90)).mesh(f, 0.009, 400)], (0, 0, 0), (0, 0.56, 0.38))


def konqi():
    n, f = 'konqi', skin('konqi', 0x55B52A, 0.44)
    pale, hn, ln = skin('konqi pale', 0xD9F0A0, 0.5), skin('konqi horn', 0xFFB02A, 0.36), 0x234D10
    h = Clay()
    h.add(ball((0, 0.435, 0.06), (0.285, 0.255, 0.262)))
    h.add(limb([(0, 0.310, -0.08), (0, 0.292, -0.265), (0, 0.300, -0.360)], [0.205, 0.168, 0.115]), 0.10)
    h.both(lambda s: ball((0.088 * s, 0.345, -0.385), (0.072, 0.060, 0.070)), 0.05)
    h.add(ball((0, 0.190, -0.235), (0.150, 0.075, 0.170)), 0.07)
    h.both(lambda s: ball((0.195 * s, 0.265, -0.04), (0.115, 0.105, 0.145)), 0.07)
    h.add(limb([(0, 0.17, 0.05), (0, -0.06, 0.02)], [0.13, 0.092]), 0.09)
    h.cuts(lambda s: ball((0.074 * s, 0.372, -0.452), (0.017, 0.012, 0.018), rot(0, 0, -25 * s)), 0.010)
    # Small ridges down the back of the head
    for y, z, k in ((0.665, 0.13, 0.9), (0.60, 0.245, 1.0), (0.49, 0.315, 0.9), (0.36, 0.330, 0.75)):
        d = V((0, y - 0.40, z - 0.05)).normalized()
        h.add(limb([V((0, y, z)) - d * 0.03, V((0, y, z)) + d * 0.030 * k, V((0, y, z)) + d * 0.075 * k + V((0, -0.01, 0.01))], [0.045 * k, 0.030 * k, 0.004], 0.6, (1, 0, 0)), 0.02)
    e = Eyes(0.122, 0.500, -0.130, 0.122, 13, (0.76, 1.0, 0.76), lid=0.94, mood=0.05, slant=0.05).set(h)
    o = h.mesh(f, 0.0077, 11500)
    dye(o, throat(0.195, -0.04, 0.045), pale, h)
    shade(o, lambda x, y, z: blend((1.08, 1.06, 1.0), (0.66, 0.84, 0.72), step(0.02, 0.30, z)))
    mouths(h, 0.165, 0.232, 0.055, ln, 0.0105, 0.085, teeth=0.22)
    brows(h, [(0.050, 0.632), (0.125, 0.672), (0.205, 0.640)], [0.009, 0.016, 0.005], skin('konqi dark', 0x2B6B12, 0.5), 0.004)
    head(n, [o, fang(h, 0.108, 0.258, 0.034, 0.012), fang(h, -0.108, 0.258, 0.034, 0.012)] + e.balls(0x33506B, 0.62, 0.56, 1.25, cross=0.14), e.shut(f))
    def horn(s):
        # Jagged like a bolt of lightning, with one side branch
        pts_ = [(0.0, -0.02), (0.035, 0.13), (0.100, 0.118), (0.118, 0.215), (0.200, 0.205), (0.270, 0.375), (0.158, 0.288), (0.135, 0.335), (0.070, 0.225), (0.030, 0.275), (-0.012, 0.17), (-0.058, 0.0)]
        c = Clay().add(slab([(x * s * 0.95, y * 0.95) for x, y in pts_], 0.062, 0.017, (0.165 * s, 0.655, 0.10), rot(-12, -s * 24, 0)))
        return [c.mesh(hn, 0.006, 1300)]
    pair(n, horn, (0.16, 0.66, 0.10))
    b = trunk(1.0, 1.06, 0.095)
    j = b.mesh(f, 0.010, 3400)
    belly(b, j, pale, 0.130, 0.44, 0.95)
    folds = [line(b, [(-w, y + 0.01), (0, y - 0.004), (w, y + 0.01)], [0.002, 0.0055, 0.002], skin('konqi fold', 0xB4D274, 0.5), 0.0) for y, w in ((0.80, 0.105), (0.73, 0.118), (0.66, 0.118))]
    red = suit(0.75)
    sc = Clay().add(ring((0, 0.950, 0.146), 0.108, 0.036, rot(9, 0, 0), 1.1), 0.02)
    sc.add(slab([(-0.150, 0.0), (0.150, 0.0), (0.012, -0.215), (-0.012, -0.215)], 0.024, 0.010, (0, 0.935, -0.016), rot(-5, 0, 0)), 0.03)
    sm = sc.mesh(red, 0.0075, 2000)
    tri = [plate([(-0.082, -0.030), (0.082, -0.030), (0.0, -0.142)], 0.014, piping(), rot(-5, 0, 0), (0, 0.932, -0.026), 0.003)]
    knot = Clay().add(ball((0, 0.945, 0.275), (0.034, 0.030, 0.028))).both(lambda s: limb([(0, 0.94, 0.28), (0.05 * s, 0.875, 0.315), (0.075 * s, 0.80, 0.32)], [0.014, 0.034, 0.012], 0.35, (0, 0, 1)), 0.008).mesh(red, 0.008, 900)
    group(f'{n}.torso', [j, sm, knot] + folds + tri + feet(f), (0, 0.5, 0.2))
    bare(n, f, 4, 1.02)
    t = Clay().add(limb([(0, 0, 0), (0, 0.0, 0.18), (0.04, 0.08, 0.38), (0.05, 0.26, 0.5), (0.03, 0.42, 0.52)], [0.13, 0.11, 0.08, 0.045, 0.008]), 0.02)
    tip = Clay().add(slab([(-0.055, 0.0), (0, -0.05), (0.055, 0.0), (0.085, 0.09), (0.03, 0.075), (0, 0.16), (-0.03, 0.075), (-0.085, 0.09)], 0.034, 0.012, (0.03, 0.43, 0.515), rot(-10, 0, 0)))
    sp = [tube([a, V(a) + V(d) * 0.045, V(a) + V(d) * 0.095], [0.036, 0.024, 0.002], hn, 12, 3) for a, d in (((0, 0.095, 0.10), (0, 1, 0.3)), ((0.015, 0.10, 0.225), (0, 0.95, -0.1)), ((0.040, 0.155, 0.345), (0, 0.6, -0.75)), ((0.048, 0.27, 0.445), (0, 0.1, -1)))]
    group(f'{n}.tail', [t.mesh(f, 0.010, 1500), tip.mesh(hn, 0.007, 700)] + sp, (0, 0, 0), (0, 0.58, 0.38))


def zero():
    n, f, pale = 'zero', skin('zero', 0x6C8E3A, 0.5), skin('zero pale', 0xC3CF86, 0.5)
    dk = skin('zero dark', 0x46602A, 0.5)
    h = Clay()
    h.add(ball((0, 0.385, 0.055), (0.250, 0.210, 0.235)))
    h.add(limb([(0, 0.325, -0.07), (0, 0.300, -0.215), (0, 0.292, -0.300)], [0.175, 0.135, 0.094]), 0.09)
    h.both(lambda s: ball((0.155 * s, 0.260, 0.02), (0.100, 0.095, 0.125)), 0.07)
    h.add(ball((0, 0.205, -0.145), (0.120, 0.062, 0.165)), 0.06)
    # A dewlap under the chin
    h.add(limb([(0, 0.17, -0.15), (0, 0.075, -0.115), (0, 0.045, -0.02)], [0.040, 0.044, 0.045], 0.5, (1, 0, 0)), 0.05)
    h.add(limb([(0, 0.16, 0.05), (0, -0.05, 0.02)], [0.125, 0.092]), 0.09)
    h.cuts(lambda s: ball((0.044 * s, 0.342, -0.386), (0.012, 0.009, 0.014)), 0.008)
    e = Eyes(0.142, 0.415, -0.080, 0.094, 26, (0.82, 0.84, 0.72), lid=0.62, mood=0.20, slant=0.10, thick=0.016).set(h)
    o = h.mesh(f, 0.0072, 10500)
    dye(o, throat(0.220, -0.05, 0.030), pale, h)
    # Stripes over the crown
    dye(o, flip(lambda x, y, z: np.maximum.reduce([np.abs(((z - 0.10 * x) * 11.0) % 1 - 0.5) / 11 - 0.017 * step(0.38, 0.56, y), 0.46 - y, -0.03 - z])), dk, h)
    mouths(h, 0.120, 0.246, 0.040, 0x26330F, 0.0085, 0.070, teeth=0.2)
    fangs = [fang(h, x, 0.262, 0.028, 0.009) for x in (-0.095, 0.095)]
    crest = []
    for k in range(6):
        a = math.radians(66 - 27 * k)
        c0 = V((0, 0.385 + 0.200 * math.sin(a), 0.055 + 0.228 * math.cos(a)))
        d = V((0, math.sin(a), math.cos(a)))
        l = 0.105 - 0.008 * abs(k - 1.5)
        crest.append(tube([c0 - d * 0.02, c0 + d * l * 0.5 + V((0, 0, 0.012)), c0 + d * l + V((0, 0.0, 0.045))], [0.030, 0.021, 0.002], skin('zero spine', 0xE8D35A, 0.45), 10, 3, flat=1.0))
    cheeks = [spot(h, 0.195 * s, 0.255, 0.026, dk, 0.0) for s in (-1, 1)]
    brows(h, [(0.080, 0.500), (0.145, 0.525), (0.210, 0.510)], [0.009, 0.014, 0.004], dk, 0.003)
    parts = [o] + crest + fangs + cheeks + e.balls(0xE9C32E, 0.66, 0.62, 1.05, slit=0.36)
    lids = e.shut(f)
    gold, mt = M('zero gold', 0xF0B429, 0.28, 0.6), M('zero metal', 0xDCE3EA, 0.25, 0.6)
    ring_ = [lathe(curvy([(0.262, -0.030), (0.318, -0.026), (0.330, 0.0), (0.318, 0.026), (0.285, 0.030), (0.262, 0.012)], 3), mt, 'y', 48, (0, 0.020, 0.0), deg=60),
             torus((0, 0.020, 0), 0.330, 0.010, gold, None, 48, 8)] + [box(rot(0, a, 0) @ V((0, 0.020, -0.328)) , (0.030, 0.020, 0.014), gold, 0.008, rot(0, a, 0)) for a in (0, 90, 180, 270)]
    head(n, parts + ring_, lids)
    group(f'{n}.glass', [ell((0, 0.33, 0.0), (0.405, 0.385, 0.415), glass(), None, 48)])
    # A pressure suit with a pack on the back that carries the Zig mark
    b = trunk(1.04, 1.02, 0.10)
    j = b.mesh(suit(0.55), 0.010, 3600)
    dye(j, flip(lambda x, y, z: np.maximum(np.abs(y - 0.665 + 0.2 * (z - 0.1)) - 0.020, z - 0.4)), dark(), b)
    dye(j, flip(lambda x, y, z: np.maximum(0.105 - x, 0.835 - y)), M('CLOTH zero white', 0xF4F1E6, 0.7), b)
    pk, amber = M('zero pack', 0xE9ECEE, 0.4), M('zero mark', 0xF7A41D, 0.4)
    pc = Clay().add(block((0, 0.785, 0.405), (0.165, 0.180, 0.075), 0.05)).add(block((0, 0.965, 0.395), (0.115, 0.040, 0.055), 0.03), 0.02)
    pc.cut(block((0, 0.785, 0.487), (0.130, 0.115, 0.012), 0.008), 0.006)
    pack = [pc.mesh(pk, 0.009, 1900)]
    dye(pack[0], on(lambda x, y, z: np.maximum.reduce([np.abs(x) - 0.126, np.abs(y - 0.785) - 0.111, 0.468 - z])), dark(), pc)
    z = 0.482
    pack += [plate([(-0.098, 0.075), (0.045, 0.075), (0.022, 0.045), (-0.078, 0.045)], 0.012, amber, None, (0, 0.785, z), 0.002), plate([(0.098, -0.075), (-0.045, -0.075), (-0.022, -0.045), (0.078, -0.045)], 0.012, amber, None, (0, 0.785, z), 0.002),
             plate([(0.108, 0.092), (0.052, 0.075), (-0.108, -0.092), (-0.052, -0.075)], 0.012, amber, None, (0, 0.785, z + 0.002), 0.002)]
    pack += both(lambda s: [lathe(curvy([(0.02, 0.055), (0.052, 0.035), (0.055, -0.03), (0.040, -0.05), (0.052, -0.085), (0.040, -0.085)], 3), M('gunmetal', 0x59636B, 0.3, 0.8), 'y', 24, (0.095 * s, 0.585, 0.415), deg=50),
                             cord(b, [(0.10 * s, 0.93, 0.28), (0.125 * s, 0.94, 0.15), (0.125 * s, 0.85, 0.02), (0.135 * s, 0.74, 0.0), (0.18 * s, 0.68, 0.12)], 0.020, dark(), 0.002, 8, flat=0.4)])
    fr = float(front(b, [(0, 0.79)], 0)[0][2])
    unit = [box((0, 0.785, fr - 0.004), (0.050, 0.036, 0.016), pk, 0.012, None, 4), ell((-0.022, 0.795, fr - 0.021), (0.011, 0.011, 0.005), M('zero lamp', 0x54F07A, 0.3, 0, 4), None, 12), box((0.016, 0.795, fr - 0.021), (0.016, 0.009, 0.003), M('EYE screen', 0x070C14, 0.05), 0.002), box((0, 0.768, fr - 0.021), (0.034, 0.005, 0.003), amber, 0.002)]
    neckr = [torus((0, 0.945 + 0.022 * k, 0.146), 0.108, 0.015, dark(), None, 30, 8) for k in range(3)]
    group(f'{n}.torso', [j] + pack + unit + neckr + boots(M('CLOTH zero white', 0xF4F1E6, 0.7)), (0, 0.5, 0.2))
    gloves(n, 0xF4F1E6, band=gold, sleeve_=suit(0.55))
    t = Clay().add(limb([(0, 0, 0), (0.02, -0.02, 0.2), (0.07, 0.07, 0.42), (0.10, 0.28, 0.52), (0.07, 0.48, 0.47), (0.0, 0.58, 0.38)], [0.115, 0.105, 0.082, 0.058, 0.034, 0.006]), 0.02)
    tm = t.mesh(f, 0.010, 2200)
    dye(tm, on(lambda x, y, z: np.maximum(np.abs(((y + z) * 6.2) % 1 - 0.5) / 6.2 - 0.022, 0.22 - z - y)), dk, t)
    sp = [tube([c_, V(c_) + V(d) * 0.05, V(c_) + V(d) * 0.1], [0.03, 0.02, 0.002], skin('zero spine', 0xE8D35A, 0.45), 10, 2) for c_, d in (((0.02, 0.07, 0.2), (0, 1, 0.3)), ((0.05, 0.12, 0.34), (0, 0.8, -0.3)), ((0.09, 0.22, 0.43), (0, 0.4, -0.9)), ((0.09, 0.36, 0.46), (0, 0.1, -1)))]
    group(f'{n}.tail', [tm] + sp, (0, 0, 0), (0, 0.56, 0.4))


def glass():
    m = M('glass', 0xCFF3FA, 0.03)
    b = next(x for x in m.node_tree.nodes if x.type == 'BSDF_PRINCIPLED')
    b.inputs['Alpha'].default_value = 0.04
    return m


def duke():
    n = 'duke'
    bk, wh = skin('duke', 0x14151A, 0.24), skin('duke white', 0xF5F6FA, 0.34)
    # A tall, slightly bent drop, black above and white below, with the famous nose
    h = Clay()
    h.add(ball((0, 0.215, 0.02), (0.312, 0.225, 0.300)))
    h.add(limb([(0, 0.26, 0.02), (0, 0.44, 0.03), (0.010, 0.62, 0.06), (0.030, 0.77, 0.115), (0.055, 0.865, 0.180)], [0.275, 0.215, 0.132, 0.068, 0.022]), 0.12)
    h.add(limb([(0, 0.10, 0.03), (0, -0.05, 0.02)], [0.20, 0.13]), 0.10)
    o = h.mesh(bk, 0.0085, 6500)
    edge = lambda x, y, z: y - (0.182 + 0.42 * x * x + 0.018 * np.sin(x * 9) * (z < 0))
    dye(o, on(edge), wh, h)
    z = float(front(h, [(0, 0.305)], 0)[0][2])
    red = M('EYE nose', 0xE01C28, 0.08)
    nose = [ell((0, 0.305, z - 0.042), (0.122, 0.115, 0.112), red, None, 40), ell((0.043, 0.360, z - 0.132), (0.027, 0.017, 0.010), M('EYE glint', 0xFFFFFF, 0.1, 0, 1.5), rot(-28, -20, 0), 16)]
    head(n, [o] + nose)
    b = trunk(1.06, 1.04, 0.125)
    j = b.mesh(wh, 0.010, 3000)
    group(f'{n}.torso', [j] + scarf(b, y=0.945, R=0.128) + feet(bk, (0.090, 0.050, 0.130), 0), (0, 0.5, 0.2))
    gloves_ = M('CLOTH duke glove', 0xFFFFFF, 0.55)
    bare(n, wh, 3, 1.10, palm=gloves_, fat=0.88)


def suzanne():
    n, f, face = 'suzanne', fur('suzanne', 0x7C4726, 0.8), skin('suzanne face', 0xF0B983, 0.55)
    h = Clay()
    h.add(ball((0, 0.425, 0.045), (0.275, 0.245, 0.262)))
    h.add(ball((0, 0.415, -0.150), (0.215, 0.110, 0.095)), 0.06)
    h.add(ball((0, 0.242, -0.150), (0.168, 0.118, 0.158)), 0.07)
    h.add(ball((0, 0.170, -0.155), (0.115, 0.070, 0.115)), 0.06)
    h.add(limb([(0, 0.16, 0.05), (0, -0.06, 0.02)], [0.125, 0.088]), 0.08)
    # The heavy brow that everyone knows from the default monkey
    h.both(lambda s: limb([(0.012 * s, 0.500, -0.225), (0.105 * s, 0.545, -0.215), (0.205 * s, 0.500, -0.140)], [0.030, 0.034, 0.024]), 0.035)
    h.add(limb([(0, 0.385, -0.235), (0, 0.318, -0.292)], [0.026, 0.036]), 0.035)
    h.cuts(lambda s: ball((0.019 * s, 0.306, -0.326), (0.0095, 0.0075, 0.014)), 0.007)
    bald = Clay(); bald.ops = list(h.ops); bald.lo, bald.hi = h.lo, h.hi
    for x, l, k in ((-0.045, 0.09, 0.9), (0.0, 0.13, 1.0), (0.045, 0.10, 0.9)):
        h.add(limb([(x * 0.6, 0.64, 0.03), (x, 0.69, -0.01), (x * 1.5 + 0.02, 0.675 + l * 0.55, -0.035), (x * 1.6 + 0.055, 0.665 + l * 0.7, -0.075)], [0.050 * k, 0.040 * k, 0.026 * k, 0.003], 0.75), 0.022)
    e = Eyes(0.108, 0.418, -0.148, 0.108, 11, (0.76, 0.86, 0.76), lid=0.90, mood=0.02, slant=0.06).set(h)
    o = h.mesh(f, 0.0075, 11500)
    mask = lambda x, y, z: np.maximum(np.minimum.reduce([(np.hypot((x - 0.105) / 0.128, (y - 0.428) / 0.112) - 1) * 0.115, (np.hypot(x / 0.075, (y - 0.33) / 0.12) - 1) * 0.075]), z + 0.055)
    muzzle = lambda x, y, z: (np.sqrt((x / 0.205) ** 2 + ((y - 0.215) / 0.135) ** 2 + ((z + 0.215) / 0.190) ** 2) - 1) * 0.14
    whole = lambda x, y, z: np.minimum(mask(x, y, z), muzzle(x, y, z))
    dye(o, flip(whole), face, h)
    mouths(h, 0.112, 0.196, 0.036, 0x4E2015, 0.0085, 0.082, teeth=0.26)
    brows(h, [(0.045, 0.548), (0.108, 0.576), (0.190, 0.545)], [0.010, 0.016, 0.005], fur('suzanne brow', 0x3E210F, 0.85), 0.002)
    head(n, [o] + e.balls(0x2E7BD6, 0.64) + goggles(bald, 0xFF8A1F, 0.640, 0.050, 26, 0.27, 0.098, 0.066, 0x24408F, 0x2A2C33), e.shut(face))
    def ear(s):
        c = Clay().add(ball((0.345 * s, 0.415, 0.055), (0.098, 0.112, 0.042), rot(0, s * 22, 0))).add(ball((0.262 * s, 0.40, 0.06), (0.05, 0.06, 0.05)), 0.03)
        c.cut(ball((0.350 * s, 0.415, 0.005), (0.066, 0.080, 0.036), rot(0, s * 22, 0)), 0.014)
        a = c.mesh(f, 0.0075, 1000)
        return [dye(a, on(lambda x, y, z: np.sqrt(((x - 0.350 * s) / 0.074) ** 2 + ((y - 0.415) / 0.088) ** 2 + ((z - 0.005) / 0.045) ** 2) - 1.0), face, c)]
    pair(n, ear, (0.27, 0.40, 0.06))
    t = Clay().add(limb([(0, 0, 0), (0, 0.0, 0.2), (0.1, 0.12, 0.36), (0.16, 0.36, 0.38), (0.06, 0.52, 0.36), (-0.04, 0.44, 0.36), (0.02, 0.36, 0.36)], [0.048, 0.046, 0.044, 0.041, 0.038, 0.034, 0.024]), 0.01)
    group(f'{n}.tail', [t.mesh(f, 0.009, 1500)], (0, 0, 0), (0, 0.58, 0.4))
    # Dungarees over a striped jersey
    b = trunk(1.0)
    j = b.mesh(M('CLOTH jersey', 0xF7F4EA, 0.85), 0.010, 4200)
    dye(j, on(lambda x, y, z: np.abs(((y + 0.06 * z) * 15.0) % 1 - 0.5) / 15 - 0.013), piping(0.85), b)
    dye(j, flip(lambda x, y, z: np.minimum(y - 0.690, np.maximum.reduce([x - 0.098 - 0.25 * (0.80 - y), y - 0.825, z - 0.14]))), suit(0.8), b)
    straps = both(lambda s: cord(b, [(0.075 * s, 0.815, 0.0), (0.092 * s, 0.88, 0.03), (0.105 * s, 0.93, 0.14), (0.085 * s, 0.87, 0.29), (0.045 * s, 0.72, 0.34)], 0.021, suit(0.8), 0.003, 8, flat=0.4))
    btn = [ell(tuple(map(float, front(b, [(0.078 * s, 0.808)], 0.008)[0])), (0.013, 0.013, 0.006), M('brass', 0xE8B64C, 0.25, 1.0), None, 14) for s in (-1, 1)]
    pocket = [line(b, [(-0.05, 0.775), (-0.05, 0.715), (0, 0.702), (0.05, 0.715), (0.05, 0.775), (-0.05, 0.775)], 0.0035, piping(0.85), 0.0, 0.8, 4)]
    group(f'{n}.torso', [j] + straps + btn + pocket + scarf(b, y=0.952, r=0.028) + boots(M('CLOTH boot2', 0x5A3A22, 0.6)), (0, 0.5, 0.2))
    bare(n, f, 4, 1.02, palm=face, sleeve_=(M('CLOTH jersey', 0xF7F4EA, 0.85), 1.0))
    for o_ in (bpy.data.objects[f'{n}.arm'],):
        dye(o_, on(lambda x, y, z: np.abs((z * 15.0) % 1 - 0.5) / 15 - 0.013), piping(0.85))


def wilber():
    n, f, pale = 'wilber', fur('wilber', 0x85786A, 0.85), fur('wilber pale', 0xE2D8C8, 0.85)
    ink = fur('wilber dark', 0x3B332D, 0.85)
    h = Clay()
    h.add(ball((0, 0.385, 0.04), (0.280, 0.245, 0.262)))
    h.add(limb([(0, 0.275, -0.10), (0, 0.262, -0.26), (0, 0.262, -0.365)], [0.150, 0.112, 0.078]), 0.09)
    h.both(lambda s: ball((0.155 * s, 0.250, -0.04), (0.130, 0.115, 0.145)), 0.06)
    h.add(ball((0, 0.168, -0.225), (0.092, 0.060, 0.120)), 0.05)
    h.add(limb([(0, 0.16, 0.05), (0, -0.06, 0.02)], [0.125, 0.090]), 0.08)
    for a, b_, r in (((0.20, 0.30, 0.03), (0.390, 0.265, 0.085), 0.080), ((0.20, 0.24, 0.02), (0.385, 0.150, 0.080), 0.085), ((0.15, 0.18, 0.0), (0.295, 0.045, 0.060), 0.080)):
        h.both(lambda s: limb([(a[0] * s, *a[1:]), ((a[0] * 0.45 + b_[0] * 0.55) * s, a[1] * 0.45 + b_[1] * 0.55 - 0.014, b_[2]), (b_[0] * s, *b_[1:])], [r, r * 0.66, 0.004], 0.62, (0.35 * s, 0, -1)), 0.035)
    for x, l in ((-0.07, 0.09), (-0.01, 0.15), (0.055, 0.11)):
        h.add(limb([(x * 0.7, 0.60, 0.05), (x, 0.655, -0.01), (x * 1.3 - 0.015, 0.655 + l * 0.6, -0.045), (x * 1.4 - 0.055, 0.640 + l * 0.8, -0.105)], [0.055, 0.045, 0.030, 0.003], 0.7), 0.025)
    e = Eyes(0.112, 0.425, -0.140, 0.128, 11, (0.78, 0.98, 0.80), lid=0.98, mood=-0.04, slant=0.02).set(h)
    o = h.mesh(f, 0.0076, 12000)
    dye(o, flip(lambda x, y, z: np.maximum(y - (0.258 + 0.05 * step(0.05, 0.17, x) - 0.03 * step(-0.2, -0.36, z) * 0 - 0.5 * np.clip(x - 0.20, 0, 1)), z - 0.02 - 0.5 * (0.24 - y))), pale, h)
    shade(o, lambda x, y, z: blend((1.12, 1.10, 1.06), (0.78, 0.76, 0.76), step(0.0, 0.28, z)))
    ns = Clay().add(ball((0, 0.330, -0.425), (0.082, 0.060, 0.056))).cuts(lambda s: ball((0.034 * s, 0.312, -0.478), (0.014, 0.010, 0.014)), 0.008)
    nose = [ns.mesh(M('EYE wilber nose', 0x0E0D10, 0.14), 0.006, 900), spot(ns, 0.026, 0.358, (0.022, 0.009, 0.007), M('EYE glint', 0xFFFFFF, 0.1, 0, 1.5))]
    mouths(h, 0.112, 0.200, 0.040, 0x2E2622, 0.0088, 0.075, teeth=0.24)
    phil = line(h, [(0, 0.285), (0, 0.245), (0, 0.206)], 0.0045, M('mouth 2E2622', 0x2E2622, 0.7))
    brows(h, [(0.045, 0.580), (0.118, 0.618), (0.205, 0.585)], [0.010, 0.0175, 0.005], ink, 0.004)
    # A paintbrush held in the teeth, loaded with the kart's own colour
    a, b_ = V((-0.02, 0.188, -0.330)), V((0.42, 0.172, -0.415))
    d = (b_ - a).normalized()
    wood, tip = M('brush wood', 0xE0A33C, 0.35), M('PAINT wet', 0xF2541B, 0.15)
    brush = [tube([a, a.lerp(b_, 0.35), a.lerp(b_, 0.8), b_], [0.009, 0.015, 0.018, 0.013], wood, 14), tube([b_ - d * 0.008, b_ + d * 0.03, b_ + d * 0.062], [0.0165, 0.021, 0.024], M('ferrule', 0xD9DEE6, 0.2, 1.0), 18), torus(b_ + d * 0.02, 0.0205, 0.003, chrome(), rot(0, 0, 90), 18, 6),
             tube([b_ + d * 0.055, b_ + d * 0.105, b_ + d * 0.155, b_ + d * 0.215 + V((0, 0.024, 0))], [0.025, 0.037, 0.028, 0.002], tip, 18, 5)]
    head(n, [o, phil] + nose + brush + e.balls(0x4A3A66, 0.60, 0.62, 1.25, cross=0.14), e.shut(f))
    def ear(s):
        c = Clay().add(limb([(0.170 * s, 0.55, 0.07), (0.240 * s, 0.70, 0.10), (0.300 * s, 0.86, 0.12)], [0.100, 0.085, 0.008], 0.55, (0.3 * s, 0, -1)), 0.01)
        c.cut(limb([(0.175 * s, 0.58, 0.005), (0.243 * s, 0.715, 0.05), (0.290 * s, 0.82, 0.088)], [0.064, 0.052, 0.004], 0.6, (0.3 * s, 0, -1)), 0.012)
        a_ = c.mesh(f, 0.007, 1500)
        dye(a_, on(lambda x, y, z: np.maximum(limb([(0.175 * s, 0.58, 0.005), (0.243 * s, 0.715, 0.05), (0.290 * s, 0.82, 0.088)], [0.071, 0.059, 0.010], 0.6, (0.3 * s, 0, -1))(np.stack([x, y, z], 1)), y - 0.86)), fur('wilber inner', 0xC9998A, 0.85), c)
        return [a_]
    pair(n, ear, (0.18, 0.57, 0.07))
    t = Clay().add(limb([(0, 0, 0), (0, 0.05, 0.16), (0.04, 0.18, 0.32), (0.05, 0.40, 0.38), (0.02, 0.60, 0.32)], [0.055, 0.092, 0.132, 0.118, 0.006]), 0.02)
    for k in range(5):
        q = TAU * k / 5 + 0.4
        t.add(limb([(0.045 + 0.06 * math.cos(q), 0.33, 0.36 + 0.06 * math.sin(q)), (0.045 + 0.105 * math.cos(q), 0.45, 0.365 + 0.105 * math.sin(q)), (0.035 + 0.08 * math.cos(q), 0.555, 0.35 + 0.08 * math.sin(q))], [0.055, 0.042, 0.003]), 0.03)
    tl = t.mesh(f, 0.011, 3000)
    dye(tl, on(lambda x, y, z: 0.40 + 0.025 * np.abs(((np.arctan2(z - 0.36, x - 0.045) * 1.9) % 2) - 1) - y), pale, t)
    group(f'{n}.tail', [tl], (0, 0, 0), (0, 0.6, 0.42))
    # A painter's apron that has seen some work
    b = trunk(1.02)
    j = b.mesh(suit(0.8), 0.010, 4200)
    ap = M('CLOTH apron', 0xF6EFDF, 0.9)
    dye(j, flip(lambda x, y, z: np.maximum.reduce([x - 0.105 - 0.9 * np.clip(0.78 - y, 0, 0.09), y - 0.850, z - 0.10])), ap, b)
    straps = both(lambda s: cord(b, [(0.088 * s, 0.845, 0.02), (0.098 * s, 0.92, 0.09), (0.06 * s, 0.955, 0.20)], 0.013, ap, 0.003, 8, flat=0.5))
    blot = []
    for x, y, r, col in ((0.055, 0.80, 0.022, 0xE8384F), (-0.060, 0.765, 0.026, 0x2FA8E0), (0.020, 0.735, 0.018, 0xF7C52B), (-0.022, 0.822, 0.013, 0x46B84A), (0.084, 0.745, 0.012, 0x2FA8E0)):
        blot += [ellipse(b, (x, y), (r, r * 0.9), M(f'CLOTH blot {col:06X}', col, 0.45), 0.003, 0.4, 18, 3), ellipse(b, (x + r * 1.35, y + r * 0.6), (r * 0.32, r * 0.32), M(f'CLOTH blot {col:06X}', col, 0.45), 0.003, 0, 12, 2)]
    group(f'{n}.torso', [j] + straps + blot + scarf(b, y=0.952, r=0.030) + boots(M('CLOTH boot3', 0x3E3A44, 0.6)), (0, 0.5, 0.2))
    bare(n, f, 4, 1.02, sleeve_=(suit(0.8), 0.95))


def gnu():
    n, f = 'gnu', fur('gnu', 0x74502F, 0.85)
    pale, dk, line_ = skin('gnu muzzle', 0xCDAA82, 0.6), fur('gnu hair', 0x2F1F15, 0.9), 0x2C1A13
    h = Clay()
    h.add(ball((0, 0.425, 0.05), (0.250, 0.225, 0.245)))
    h.add(limb([(0, 0.345, -0.08), (0, 0.255, -0.215), (0, 0.215, -0.290)], [0.190, 0.158, 0.120]), 0.09)
    h.both(lambda s: ball((0.076 * s, 0.232, -0.330), (0.078, 0.070, 0.072)), 0.045)
    h.add(ball((0, 0.148, -0.250), (0.108, 0.060, 0.110)), 0.05)
    h.both(lambda s: ball((0.140 * s, 0.300, 0.02), (0.115, 0.125, 0.160)), 0.07)
    h.add(limb([(0, 0.17, 0.06), (0, -0.06, 0.02)], [0.145, 0.098]), 0.08)
    h.cuts(lambda s: ball((0.074 * s, 0.248, -0.402), (0.025, 0.018, 0.020), rot(0, 0, 28 * s)), 0.012)
    e = Eyes(0.128, 0.442, -0.118, 0.096, 18, (0.82, 0.88, 0.76), lid=0.78, mood=-0.14, slant=-0.02).set(h)
    o = h.mesh(f, 0.0076, 11000)
    dye(o, flip(lambda x, y, z: (np.sqrt((x / 0.185) ** 2 + ((y - 0.195) / 0.110) ** 2 + ((z + 0.330) / 0.180) ** 2) - 1) * 0.11), pale, h)
    shade(o, lambda x, y, z: blend((1.08, 1.05, 1.02), (0.74, 0.70, 0.68), step(0.0, 0.26, z)))
    mouths(h, 0.092, 0.168, 0.026, line_, 0.0088, 0.055, teeth=0.32)
    brows(h, [(0.052, 0.565), (0.125, 0.570), (0.205, 0.525)], [0.014, 0.019, 0.006], dk, 0.004)
    ivory = M('gnu horn', 0xE9D6AC, 0.34)
    def grow(s):
        c = Clay().add(limb([(0.085 * s, 0.600, 0.05), (0.24 * s, 0.630, 0.055), (0.385 * s, 0.655, 0.035), (0.445 * s, 0.775, 0.0), (0.375 * s, 0.885, -0.03), (0.290 * s, 0.865, -0.055)], [0.082, 0.070, 0.058, 0.044, 0.027, 0.003], sub=8), 0.02)
        c.warp(lambda p: 0.0045 * np.sin(np.abs(p[:, 0]) * 135 + p[:, 1] * 60) * step(0.44, 0.24, np.abs(p[:, 0])) * step(0.80, 0.70, p[:, 1]))
        m_ = c.mesh(ivory, 0.0085, 1700)
        return shade(m_, lambda x, y, z: blend((0.62, 0.50, 0.38), (1, 1, 1), np.maximum(step(0.12, 0.30, np.abs(x)), 0.0)) * blend((1, 1, 1), (0.55, 0.46, 0.40), step(0.36, 0.29, np.abs(x)) * step(0.80, 0.86, y)))
    # Curls over the brow, a mane, and the beard
    hair = Clay()
    for k, x in enumerate((-0.10, -0.055, -0.005, 0.045, 0.095)):
        hair.add(limb([(x * 0.7, 0.640, 0.05), (x, 0.672, -0.06), (x * 1.15, 0.625, -0.175), (x * 1.3 + 0.012, 0.560 - 0.018 * (k % 2), -0.215)], [0.055, 0.052, 0.042, 0.004], 0.8, (0, 0.6, -1)), 0.014)
    for k in range(5):
        y, z = 0.62 - 0.105 * k, 0.215 + 0.05 * math.sin(k * 0.8)
        for x in (-0.075, 0, 0.075):
            hair.add(limb([(x, y, z), (x * 1.35, y - 0.035, z + 0.085), (x * 1.6, y - 0.12, z + 0.105)], [0.066, 0.050, 0.004], 0.85), 0.014)
    beard = Clay()
    for x, l in ((-0.075, 0.13), (-0.040, 0.185), (0.0, 0.215), (0.040, 0.185), (0.075, 0.13)):
        beard.add(limb([(x, 0.140, -0.265 + abs(x) * 0.5), (x * 1.25, 0.118 - l * 0.45, -0.290 + abs(x) * 0.4), (x * 0.85 + 0.01, 0.118 - l, -0.262)], [0.040, 0.041, 0.003], 0.85), 0.012)
    head(n, [o, grow(-1), grow(1), hair.mesh(dk, 0.009, 3200), beard.mesh(fur('gnu beard', 0xE0CBA8, 0.9), 0.0075, 1500)] + e.balls(0x8A5A22, 0.66, 0.55), e.shut(f))
    def ear(s):
        c = Clay().add(limb([(0.215 * s, 0.475, 0.08), (0.33 * s, 0.440, 0.09), (0.455 * s, 0.375, 0.09)], [0.052, 0.074, 0.006], 0.5, (0, 0.5, -1)), 0.01)
        c.cut(limb([(0.250 * s, 0.470, 0.030), (0.335 * s, 0.445, 0.045), (0.42 * s, 0.395, 0.060)], [0.026, 0.044, 0.004], 0.6, (0, 0.5, -1)), 0.012)
        a_ = c.mesh(f, 0.007, 1000)
        return [dye(a_, limb([(0.245 * s, 0.473, 0.022), (0.335 * s, 0.448, 0.038), (0.425 * s, 0.392, 0.055)], [0.030, 0.049, 0.005], 0.8, (0, 0.5, -1)), skin('gnu inner', 0xD9A088, 0.7), c)]
    pair(n, ear, (0.22, 0.475, 0.08))
    tl = Clay().add(limb([(0, 0, 0), (0, -0.02, 0.16), (0.05, 0.02, 0.32)], [0.036, 0.028, 0.026]), 0.01)
    tf = Clay()
    for a, b_ in ((0, 0.02), (0.035, 0), (-0.035, 0), (0, -0.03)):
        tf.add(limb([(0.05, 0.02, 0.30), (0.06 + a, 0.05 + b_, 0.41), (0.07 + a * 0.6, 0.13 + b_, 0.52)], [0.034, 0.048, 0.003]), 0.012)
    group(f'{n}.tail', [tl.mesh(f, 0.008, 500), tf.mesh(dk, 0.008, 800)], (0, 0, 0), (0, 0.6, 0.4))
    # A knitted poncho with a patterned border
    b = trunk(1.08, 1.04)
    b.add(ball((0, 0.83, 0.15), (0.255, 0.105, 0.185)), 0.05)
    j = b.mesh(suit(0.9), 0.010, 4200)
    cr = M('CLOTH poncho', 0xF3E3C2, 0.9)
    hem = lambda x, y, z: y - (0.775 - 0.45 * np.clip(0.19 - x, 0, 0.19) * (z < 0.15) - 0.25 * np.clip(0.19 - x, 0, 0.19) * (z >= 0.15))
    dye(j, flip(lambda x, y, z: np.abs(hem(x, y, z) - 0.050) - 0.0085), piping(0.9), b)
    dye(j, flip(lambda x, y, z: np.abs(hem(x, y, z) - 0.018 - 0.010 * np.abs(((np.arctan2(z - 0.15, x) * 7) % 2) - 1)) - 0.0065), cr, b)
    dye(j, flip(lambda x, y, z: np.maximum(hem(x, y, z), 0.70 - y - 9)), M('CLOTH gnu shirt', 0x3C3A44, 0.85), b)
    nk = fleece([(0.112 * math.cos(a), 0.942, 0.147 + 0.110 * math.sin(a)) for a in [TAU * i / 16 for i in range(17)]], 0.032, piping(0.9), 1100)
    group(f'{n}.torso', [j, nk] + boots(M('CLOTH boot', 0x4A2A1A, 0.6)), (0, 0.5, 0.2))
    bare(n, f, 3, 1.10, fat=1.0, sleeve_=(M('CLOTH gnu shirt', 0x3C3A44, 0.85), 1.0))


def godette():
    n, f = 'godette', skin('godette', 0xFFD2BC, 0.52)
    blue, tealm = M('HAIR godette', 0x3585C6, 0.36), M('CLOTH teal', 0x1FC7A5, 0.7)
    h = Clay()
    h.add(ball((0, 0.375, 0.02), (0.258, 0.250, 0.245)))
    h.add(ball((0, 0.262, -0.062), (0.205, 0.150, 0.178)), 0.10)
    h.add(ball((0, 0.165, -0.130), (0.072, 0.048, 0.070)), 0.09)
    h.both(lambda s: ball((0.115 * s, 0.235, -0.130), (0.078, 0.060, 0.080)), 0.06)
    h.add(limb([(0, 0.17, 0.045), (0, -0.07, 0.015)], [0.070, 0.062]), 0.05)
    h.add(limb([(0, 0.285, -0.222), (0, 0.262, -0.248)], [0.010, 0.016]), 0.025)
    h.both(lambda s: ball((0.262 * s, 0.300, 0.02), (0.024, 0.052, 0.038), rot(0, 0, -10 * s)), 0.02)
    e = Eyes(0.108, 0.330, -0.130, 0.106, 13, (0.80, 1.02, 0.80), lid=0.92, mood=0.0, slant=0.06, thick=0.013, soft=0.045).set(h)
    o = h.mesh(f, 0.0072, 8500)
    blush = [ellipse(h, (0.162 * s, 0.222), (0.036, 0.019), skin('godette blush', 0xFBA59B, 0.6), 0.0028) for s in (-1, 1)]
    mouths(h, 0.052, 0.180, 0.016, 0x9C3F3E, 0.0065, 0.056, teeth=0.26, ow=(0.026, 0.034))
    brows(h, [(0.055, 0.468), (0.110, 0.484), (0.178, 0.466)], [0.005, 0.0095, 0.003], M('HAIR brow', 0x1F5D92, 0.5), 0.003)
    # The hair is one sculpted mass with locks that part round the face
    cap = Clay().add(ball((0, 0.405, 0.045), (0.292, 0.275, 0.272)))
    cap.cut(ball((0, 0.265, -0.30), (0.232, 0.235, 0.285)), 0.02)
    cap.cut(block((0, 0.06, 0.0), (0.4, 0.14, 0.4), 0.02), 0.03)
    white_ = Clay()
    fringe = ((-0.225, 0.385, 0.050, 0), (-0.158, 0.425, 0.056, 0), (-0.088, 0.442, 0.056, 0), (-0.018, 0.440, 0.052, 0), (0.052, 0.452, 0.050, 1), (0.122, 0.440, 0.056, 0), (0.195, 0.410, 0.056, 0))
    for x, y, w, streak in fringe:
        z = -math.sqrt(max(0.0, 1 - (x / 0.30) ** 2)) * 0.252
        c = white_ if streak else cap
        c.add(limb([(x * 0.30 + 0.02, 0.672, 0.02), (x * 0.72 + 0.01, 0.640, z * 0.62), (x, y + 0.075, z * 0.99), (x * 1.03 + 0.016, y - 0.010, z * 1.03 - 0.006), (x * 1.0 + 0.030, y - 0.062, z * 1.0)], [w * 0.7, w, w, w * 0.62, 0.003], 0.5, (x * 2.2, 0.25, z)), 0.010)
    for s in (-1, 1):
        cap.add(limb([(0.235 * s, 0.47, -0.06), (0.278 * s, 0.34, -0.085), (0.278 * s, 0.20, -0.080), (0.245 * s, 0.085, -0.075)], [0.050, 0.050, 0.038, 0.003], 0.55, (s, 0, -0.4)), 0.012)
        cap.add(limb([(0.255 * s, 0.42, 0.05), (0.290 * s, 0.27, 0.06), (0.278 * s, 0.13, 0.07), (0.235 * s, 0.045, 0.075)], [0.06, 0.056, 0.042, 0.003], 0.6, (s, 0, 0)), 0.012)
    for x in (-0.18, -0.09, 0.0, 0.09, 0.18):
        cap.add(limb([(x, 0.34, 0.255 - x * x * 2), (x * 1.12, 0.18, 0.285 - x * x * 2), (x * 1.15, 0.045 + abs(x) * 0.1, 0.235 - x * x * 2)], [0.066, 0.056, 0.003], 0.65, (x, 0, 1)), 0.012)
    hm = cap.mesh(blue, 0.0072, 9000)
    wm = white_.mesh(M('HAIR streak', 0xF7F9FF, 0.38), 0.0065, 900)
    gl = lambda x, y, z: blend((0.80, 0.84, 0.92), (1.22, 1.18, 1.10), step(0.52, 0.60, y) * step(0.68, 0.61, y) + 0.35 * step(0.1, 0.4, y))
    shade(hm, gl)
    stud = both(lambda s: ell((0.270 * s, 0.252, 0.0), 0.012, M('gold', 0xF7C948, 0.2, 1.0), None, 10))
    head(n, [o, hm, wm] + blush + stud + e.balls(0x1FC3A0, 0.70, 0.50, 1.25, glint=1.2) + e.lashes(0.085, 0.36), e.shut(f))
    def bun(s):
        c0 = V((0.232 * s, 0.655, 0.09))
        c = Clay()
        for k in range(3):
            a0 = TAU * k / 3 + 0.4
            c.add(limb([c0 + V((0.066 * math.cos(a0 + t), 0.066 * math.sin(a0 + t), 0.034 * math.cos(1.5 * t + k * 2.1))) for t in (0, 0.8, 1.6, 2.4, 3.1)], [0.034, 0.052, 0.056, 0.050, 0.022]), 0.006)
        c.add(ball(c0, 0.062), 0.01)
        b_ = c.mesh(blue, 0.0072, 2000)
        d = V((0.55 * s, 0.75, 0.05)).normalized()
        return [b_, torus(c0 - d * 0.072, 0.062, 0.019, tealm, rot(0, 0, -34 * s), 26, 10, 1.1)]
    pair(n, bun, (0.2, 0.60, 0.09))
    # A cropped jacket over a white shirt, a ribbon, and a backpack with a flap
    w = M('CLOTH white', 0xF8F9FC, 0.8)
    b = trunk(0.90, 0.92, 0.068)
    j = b.mesh(suit(0.7), 0.009, 4200)
    dye(j, flip(lambda x, y, z: np.maximum.reduce([x - 0.034 - 0.30 * np.clip(y - 0.70, 0, 1), 0.66 - y, z - 0.02])), w, b)
    dye(j, on(lambda x, y, z: np.abs(y - 0.655) - 0.018), dark(), b)
    lap = both(lambda s: cord(b, [(0.030 * s, 0.665, -0.05), (0.052 * s, 0.76, 0.0), (0.090 * s, 0.88, 0.03), (0.088 * s, 0.935, 0.10)], [0.008, 0.013, 0.021, 0.018], tealm, 0.003, 8, flat=0.5))
    rib = M('CLOTH ribbon', 0x23232B, 0.7)
    fz = float(front(b, [(0, 0.875)], 0)[0][2])
    rb = Clay().both(lambda s: limb([(0, 0.878, fz - 0.014), (0.034 * s, 0.892, fz - 0.018), (0.068 * s, 0.890, fz - 0.008)], [0.010, 0.026, 0.032], 0.4), 0.006).add(ball((0, 0.878, fz - 0.018), (0.015, 0.016, 0.013)), 0.005).both(lambda s: limb([(0, 0.872, fz - 0.012), (0.020 * s, 0.82, fz - 0.014), (0.034 * s, 0.775, fz - 0.012)], [0.008, 0.018, 0.014], 0.35), 0.005).mesh(rib, 0.0058, 1300)
    col = [collar(w, 0.082, 0.036, 0.930, 0.014, 0.045, 0.014)]
    bp = Clay().add(block((0, 0.785, 0.385), (0.150, 0.155, 0.078), 0.058)).add(block((0, 0.745, 0.462), (0.105, 0.072, 0.028), 0.024), 0.012)
    bm_ = bp.mesh(M('CLOTH pack', 0x565A66, 0.8), 0.009, 1600)
    dye(bm_, on(lambda x, y, z: np.maximum(0.868 - y + 0.10 * np.cos(x * 9) * 0.3, 0.30 - z)), tealm, bp)
    strap = both(lambda s: cord(b, [(0.10 * s, 0.90, 0.27), (0.125 * s, 0.925, 0.15), (0.128 * s, 0.84, 0.03), (0.135 * s, 0.74, 0.02), (0.165 * s, 0.68, 0.14)], 0.018, M('CLOTH pack', 0x565A66, 0.8), 0.003, 8, flat=0.45))
    group(f'{n}.torso', [j, rb, bm_] + lap + col + strap + boots(w, None, 0.9), (0, 0.5, 0.2))
    gloves(n, 0x2A2B34, band=tealm, sleeve_=suit(0.7), fat=0.9, size=0.92)


CAST = dict(ferris=(ferris, 0x3C4454, 0xFF8A1F), tux=(tux, 0x23262F, 0xF7B500), gopher=(gopher, 0x1697C9, 0xF06A9B), konqi=(konqi, 0xC22A2A, 0xF4F6FA), zero=(zero, 0xF7A41D, 0x23262F),
            duke=(duke, 0xE0322B, 0x1697C9), suzanne=(suzanne, 0xFF8A1F, 0x1E3FA8), wilber=(wilber, 0x7A3FD0, 0xB9F04A), gnu=(gnu, 0x8A2B2B, 0xE0A526), godette=(godette, 0x3F86BE, 0x16B3A6))
