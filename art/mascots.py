"""Mascots of free software projects. See CREDITS.md for who drew them and their licences.

Built from the same parts as the original racers, following each project's own artwork.
"""
from characters import *


def rel(c, base):
    """A vertex tint that turns material colour `base` into `c`."""
    return tuple(a / max(b, 1e-3) for a, b in zip(lin(c), lin(base)))


def oval(h, c, r, m, lift=0.0025, n=26, rows=14):
    """A crisp-edged oval of another colour, laid on the front of h."""
    e = lambda u: r[1] * math.sqrt(max(0, 1 - u * u))
    vs, k = [], n + 1
    for i in range(rows + 1):
        for j in range(k):
            u = math.sin(math.pi * (j / n - 0.5))
            x, y = c[0] + r[0] * u, c[1] + e(u) * (1 - 2 * i / rows)
            vs.append((x, y, skin_z(h, x, y, lift)))
    return mk(vs, [(i * k + j, i * k + j + 1, (i + 1) * k + j + 1, (i + 1) * k + j) for i in range(rows) for j in range(n)], m)


def seated(name, base, tone, belly=None, wide=1.0, rough=0.6, extra=None, feet=None, scarf=True, tall=1.0):
    """An unclothed seated body. `belly` is (colour, half width) down the front."""
    f = M(f'{name} body', base, rough)
    b = fuse([ell((0, 0.58, 0.2), (0.225 * wide, 0.17, 0.2), f), ell((0, 0.74, 0.165), (0.225 * wide, 0.21, 0.175), f), ell((0, 0.88 * tall, 0.155), (0.185 * wide, 0.1, 0.13), f)]
             + both(lambda s: [ell((0.175 * s * wide, 0.86, 0.15), 0.09, f), tube([(0.1 * s, 0.55, 0.12), (0.17 * s, 0.6, -0.16), (0.14 * s, 0.45, -0.42)], [0.125, 0.105, 0.08], f)]), f, 0.013, 9, 7000)
    tint(b, lambda p, n, c: mixc((1, 1, 1), tone, 0.6 * fbm(p, 6)))
    t = trim()
    parts = [b]
    if belly:
        parts.append(oval(b, (0, 0.80), (belly[1] * wide, 0.15), M(f'{name} belly', belly[0], rough)))
    if scarf:
        parts += [torus((0, 0.945, 0.15), 0.135, 0.046, t, None, 30, 12, 1.0), ell((0.07, 0.925, 0.012), (0.045, 0.036, 0.03), t, None, 14),
                  tube([(0.075, 0.915, 0.0), (0.095, 0.83, -0.035), (0.10, 0.74, -0.045)], [0.03, 0.042, 0.036], t, 12, 4, flat=0.3)]
    fc = M(f'{name} feet', feet or base, 0.5)
    parts += both(lambda s: [tube([(0.14 * s, 0.46, -0.40), (0.14 * s, 0.39, -0.50)], [0.075, 0.07], f), ell((0.145 * s, 0.375, -0.56), (0.085, 0.04, 0.13), fc, None, 16)])
    return group(f'{name}.torso', parts + (extra or []), (0, 0.5, 0.2))


def limbs(name, base, hand=None, rough=0.6, fingers=3):
    """Bare arms with cuffs in the kart's trim colour."""
    f, g = M(f'{name} body', base, rough), M(f'{name} hand', hand or base, rough)
    group(f'{name}.arm', [tube([(0, 0, 0), (0, 0.006, -0.1), (0, 0, -0.21)], [0.080, 0.068, 0.056], f, 16)], (0, 0, 0))
    h = fuse([ell((0, 0, -0.225), (0.066, 0.056, 0.066), g, None, 16), ell((0, 0.054, -0.215), (0.027, 0.042, 0.031), g, None, 12)]
             + [ell((0, 0.026 - 0.03 * i, -0.278), (0.058, 0.02, 0.028), g, None, 12) for i in range(fingers)], g, 0.010, 3, 520)
    group(f'{name}.hand', [tube([(0, 0, 0), (0, 0, -0.09), (0, 0, -0.17)], [0.058, 0.055, 0.05], f, 16), torus((0, 0, -0.165), 0.056, 0.016, trim(), rot(90, 0, 0), 22, 8), h], (0, 0, 0))


# ---- the mascots -----------------------------------------------------------

def tux():
    n, f = 'tux', fur('tux', 0x1B1C22, 0.32)
    h = fuse([ell((0, 0.41, 0.02), (0.30, 0.30, 0.295), f, None, 32), ell((0, 0.27, 0.025), (0.305, 0.26, 0.29), f, None, 32), ell((0, 0.10, 0.04), (0.25, 0.14, 0.23), f, None, 28)], f, 0.013, 12, 11000)
    # A white mask round the eyes that runs down behind the beak
    wh = M('tux white', 0xF7F8FB, 0.4)
    mask = [oval(h, (s * 0.098, 0.425), (0.112, 0.148), wh, 0.003 + 0.0006 * (s > 0)) for s in (-1, 1)] + [oval(h, (0, 0.30), (0.165, 0.075), wh, 0.0045)]
    e, l = eyes(0.098, 0.43, -0.262, 0.082, 0x23232A, 14, 1.34, lid=M('tux lid', 0x2B2D36, 0.4), pupil=0.55, brow=M('tux brow', 0x0C0C10, 0.6), browtilt=-0.12)
    bk = M('tux beak', 0xFDB515, 0.28)
    up = fuse([ell((0, 0.292, -0.30), (0.165, 0.052, 0.15), bk, rot(6, 0, 0), 28), ell((0, 0.325, -0.285), (0.085, 0.05, 0.10), bk), ell((0, 0.287, -0.43), (0.062, 0.03, 0.055), bk)], bk, 0.011, 6, 1500)
    tint(up, lambda p, q, c: mixc((1, 1, 1), (0.86, 0.6, 0.3), smooth(0.285, 0.25, p.y)))
    nostril = both(lambda s: ell((0.026 * s, 0.348, -0.365), (0.008, 0.006, 0.013), M('tux nostril', 0x5A3A08, 0.7), rot(-30, 0, 0), 8))
    dk = M('tux beak low', 0xE08A10, 0.35)
    rig('jaw', [fuse([ell((0, 0.252, -0.285), (0.14, 0.03, 0.125), dk, None, 24), ell((0, 0.253, -0.385), (0.055, 0.02, 0.045), dk)], dk, 0.011, 5, 700),
                ell((0, 0.268, -0.29), (0.07, 0.02, 0.08), M('tongue', 0xF0697A, 0.4), None, 14)], (0, 0.262, -0.17))
    shine = ell((0.105, 0.655, -0.11), (0.05, 0.012, 0.075), M('tux shine', 0x6B7080, 0.2), rot(0, 20, -20), 14)
    head(n, [h, up, shine] + mask + nostril + e, l)
    seated(n, 0x1B1C22, (0.8, 0.85, 1.0), (0xF7F8FB, 0.165), 1.2, 0.4, feet=0xFDB515)
    limbs(n, 0x1B1C22, rough=0.4, fingers=2)
    group(f'{n}.tail', [tube([(0, 0, 0), (0, 0.0, 0.12), (0, 0.06, 0.2)], [0.09, 0.06, 0.006], M('tux body', 0x1B1C22, 0.4), 14, flat=0.5)], (0, 0, 0), (0, 0.56, 0.38))


def ferris():
    n, f = 'ferris', fur('ferris', 0xF7510A, 0.35)
    h = fuse([ell((0, 0.31, 0.03), (0.46, 0.245, 0.35), f, None, 32), ell((0, 0.22, -0.02), (0.42, 0.15, 0.33), f, None, 32), ell((0, 0.08, 0.04), (0.2, 0.1, 0.17), f)], f, tris=6400)
    lo = rel(0xB23006, 0xF7510A)
    def shell(p, q, c):
        k = mixc((1, 1, 1), (1.05, 1.35, 1.3), smooth(0.34, 0.54, p.y) * 0.5)
        k = mixc(k, (0.72, 0.6, 0.6), 0.55 * smooth(0.60, 0.68, fbm(p + V((2, 7, 1)), 7, 2)) * smooth(0.3, 0.4, p.y))
        return mixc(k, lo, smooth(0.155, 0.115, p.y - 0.16 * p.x * p.x))
    tint(h, shell)
    sp = []
    for z, r, m, k in ((0.03, 1.0, 13, 1.0), (0.2, 0.86, 9, 0.75)):
        for i in range(m):
            a = math.radians(4 + 172 * i / (m - 1))
            o = V((math.cos(a) * 0.44 * r, 0.30 + math.sin(a) * 0.235 * r, z))
            d = V((math.cos(a) * 0.75, math.sin(a), 0.12 if z > 0.1 else -0.05)).normalized()
            sp.append(tube([o - d * 0.02, o + d * 0.05 * k, o + d * 0.1 * k], [0.062 * k, 0.038 * k, 0.004], f, 12, 3))
    # Ferris has solid black eyes with one bright glint
    bk, w = black(), white()
    for s, k in ((-1, 'iris_l'), (1, 'iris_r')):
        o = (0.125 * s, 0.30, skin_z(h, 0.125 * s, 0.30) + 0.018)
        rig(k, [ell(o, (0.07, 0.095, 0.045), bk, rot(0, -8 * s, 0), 28), ell(V(o) + V((0.022, 0.042, -0.038)), (0.022, 0.03, 0.012), w, None, 14), ell(V(o) + V((-0.024, -0.036, -0.036)), (0.01, 0.013, 0.008), w, None, 10)], o)
    l = both(lambda s: [ell((0.125 * s, 0.30, skin_z(h, 0.125 * s, 0.30) + 0.02), (0.08, 0.105, 0.056), f, rot(0, -8 * s, 0), 22),
                        tube([(0.125 * s + 0.07 * k, 0.285 + 0.02 * k * k, skin_z(h, 0.125 * s, 0.30) - 0.036 + 0.02 * k * k) for k in (-1, -0.5, 0, 0.5, 1)], 0.007, M('ferris line', 0x6E1D05, 0.6), 6, 3)])
    rig('brows', both(lambda s: tube([(0.07 * s, 0.425, skin_z(h, 0.07 * s, 0.425, 0.002)), (0.125 * s, 0.442, skin_z(h, 0.125 * s, 0.442, 0.004)), (0.185 * s, 0.425, skin_z(h, 0.185 * s, 0.425, 0.002))], [0.008, 0.015, 0.006], M('ferris line', 0x6E1D05, 0.6), 10)))
    smile(h, 0.075, 0.195, 0.018, M('ferris line', 0x6E1D05, 0.6), 0.010, open_=0.8, teeth=False)
    cheeks = both(lambda s: ell((0.235 * s, 0.235, skin_z(h, 0.235 * s, 0.235) + 0.012), (0.04, 0.026, 0.02), M('ferris blush', 0xFF9A6A, 0.6), rot(0, -s * 28, 0), 14))
    head(n, [h] + sp + cheeks, l)
    # Walking legs folded over the cockpit sides
    legs = []
    for s in (-1, 1):
        for i in range(3):
            z = 0.02 + 0.13 * i
            legs += [tube([(0.16 * s, 0.74, z), (0.36 * s, 0.84 - 0.03 * i, z - 0.02), (0.47 * s, 0.68 - 0.02 * i, z - 0.01), (0.50 * s, 0.54, z + 0.02)], [0.055, 0.046, 0.03, 0.004], f, 12, 5),
                     ell((0.36 * s, 0.84 - 0.03 * i, z - 0.02), 0.05, f, None, 12)]
    seated(n, 0xF7510A, (0.85, 0.8, 0.8), (0xFFB27A, 0.15), 1.1, 0.4, legs)
    # Claws
    g = M('ferris body', 0xF7510A, 0.4)
    group(f'{n}.arm', [tube([(0, 0, 0), (0, 0.006, -0.1), (0, 0, -0.21)], [0.07, 0.052, 0.05], g, 16), ell((0, 0, -0.21), 0.06, g, None, 14)], (0, 0, 0))
    palm = fuse([ell((0, 0.0, -0.215), (0.078, 0.085, 0.10), g, None, 20), tube([(0, 0.05, -0.26), (0, 0.095, -0.33), (0, 0.075, -0.41), (0, 0.03, -0.45)], [0.066, 0.06, 0.04, 0.006], g, 14, 5)], g, 0.012, 4, 900)
    thumb = tube([(0, -0.045, -0.25), (0, -0.085, -0.31), (0, -0.07, -0.37), (0, -0.03, -0.41)], [0.046, 0.042, 0.03, 0.005], g, 14, 5)
    nubs = [ell((0, 0.045 - 0.004 * k, -0.33 - 0.03 * k), 0.013, M('ferris claw tooth', 0xFFD9B8, 0.4), None, 8) for k in range(3)]
    group(f'{n}.hand', [tube([(0, 0, 0), (0, 0, -0.1), (0, 0, -0.16)], [0.052, 0.046, 0.05], g, 14), torus((0, 0, -0.135), 0.05, 0.016, trim(), rot(90, 0, 0), 20, 8), palm, thumb] + nubs, (0, 0, 0))


def gopher():
    n, f = 'gopher', fur('gopher', 0x6AD7E5, 0.55)
    h = fuse([ell((0, 0.41, 0.02), (0.315, 0.30, 0.285), f, None, 28), ell((0, 0.22, 0.03), (0.32, 0.23, 0.29), f, None, 28)], f, tris=5600)
    tint(h, lambda p, q, c: mixc(mixc((1, 1, 1), (0.68, 0.86, 0.95), 0.6 * fbm(p, 6)), (1.25, 1.1, 1.05), 0.5 * smooth(0.5, 0.7, p.y)))
    e, l = eyes(0.155, 0.46, -0.228, 0.122, 0x111116, 15, 1.04, lid=f, pupil=0.3)
    # Small pupils are what make a gopher a gopher
    for k in ('iris_l', 'iris_r'):
        o = V(RIG[k][1])
        for x in RIG[k][0]:
            deform(x, lambda p: o + V(((p.x - o.x) * 0.5, (p.y - o.y) * 0.62, (p.z - o.z) * 1.03)))
    tan, nose = M('gopher tan', 0xF6D2A2, 0.6), black()
    muz = fuse(both(lambda s: ell((0.05 * s, 0.285, -0.285), (0.082, 0.062, 0.065), tan)) + [ell((0, 0.265, -0.28), (0.07, 0.05, 0.06), tan)], tan, 0.012, 6, 900)
    tooth = [box((0.0185 * s, 0.212, -0.318), (0.0175, 0.036, 0.011), white(), 0.008, None, 3) for s in (-1, 1)]
    lip = M('gopher lip', 0x7A5230, 0.7)
    rig('calm', [tube([(-0.075, 0.262, -0.333), (-0.03, 0.247, -0.348), (0, 0.262, -0.35), (0.03, 0.247, -0.348), (0.075, 0.262, -0.333)], 0.007, lip, 8, 4)])
    maw = M('maw', 0x5A1420, 0.6)
    rig('happy', [ell((0, 0.215, -0.292), (0.075, 0.062, 0.03), maw, rot(-8, 0, 0), 22), ell((0, 0.183, -0.305), (0.045, 0.026, 0.024), M('tongue', 0xF0697A, 0.4), None, 14)])
    rig('ow', [ell((0, 0.21, -0.292), (0.045, 0.058, 0.03), maw, rot(-8, 0, 0), 20)])
    whisk = both(lambda s: [ell((0.075 * s, 0.283 - 0.014 * k, -0.343 + 0.005 * k), 0.005, lip, None, 6) for k in range(2)])
    head(n, [h, muz, ell((0, 0.335, -0.342), (0.047, 0.032, 0.03), nose, None, 18), ell((0.012, 0.351, -0.366), (0.014, 0.007, 0.006), white(), None, 8)] + tooth + whisk + e, l)
    pair(n, lambda s: [ell((0.235 * s, 0.665, 0.03), (0.082, 0.088, 0.05), f, rot(0, -s * 18, -s * 25), 20), ell((0.232 * s, 0.665, -0.008), (0.052, 0.056, 0.03), M('gopher inner', 0x2F93A8, 0.8), rot(0, -s * 18, -s * 25), 16)], (0.2, 0.60, 0.04))
    seated(n, 0x6AD7E5, (0.7, 0.88, 0.95), (0xC8F3F8, 0.13), 1.15, 0.6, feet=0xF6D2A2)
    limbs(n, 0x6AD7E5, 0xF6D2A2)
    group(f'{n}.tail', [ell((0, 0.02, 0.07), (0.06, 0.06, 0.08), M('gopher body', 0x6AD7E5, 0.6), None, 14)], (0, 0, 0), (0, 0.56, 0.38))


def konqi():
    n, f = 'konqi', fur('konqi', 0x5DBB2B, 0.45)
    h = fuse([ell((0, 0.43, 0.07), (0.315, 0.285, 0.29), f, None, 28), ell((0, 0.275, -0.18), (0.255, 0.165, 0.27), f, None, 28), ell((0, 0.31, -0.33), (0.20, 0.13, 0.13), f), ell((0, 0.1, 0.06), (0.16, 0.13, 0.14), f)] + both(lambda s: ell((0.19 * s, 0.25, -0.05), (0.14, 0.13, 0.18), f)), f, tris=6200)
    lo = rel(0xB6E57A, 0x5DBB2B)
    tint(h, lambda p, q, c: mixc(mixc((1, 1, 1), (0.62, 0.85, 0.6), 0.7 * fbm(p, 5)), lo, smooth(0.20, 0.13, p.y - 0.06 * smooth(-0.1, -0.4, p.z))))
    e, l = eyes(0.178, 0.475, -0.185, 0.098, 0x33363D, 26, 1.42, lid=f, pupil=0.5, brow=M('konqi brow', 0x2E7012, 0.6), browtilt=0.1)
    smile(h, 0.185, 0.225, 0.045, M('konqi line', 0x2C5A14, 0.6), 0.012, open_=0.5)
    nos = both(lambda s: ell((0.055 * s, 0.365, skin_z(h, 0.055 * s, 0.365) + 0.004), (0.015, 0.02, 0.01), M('konqi line', 0x2C5A14, 0.6), rot(0, 0, -20 * s), 10))
    head(n, [h, fang(h, 0.115, 0.236, None, 0.036, 0.014)] + nos + e, l)
    hn = M('konqi horn', 0xFBAF2C, 0.4)
    def horn(s):
        # Jagged like a lightning bolt, with one side branch
        pts = [(0.0, 0.0), (0.035, 0.13), (0.10, 0.115), (0.115, 0.215), (0.20, 0.20), (0.265, 0.37), (0.155, 0.285), (0.135, 0.33), (0.07, 0.22), (0.035, 0.27), (-0.01, 0.17), (-0.055, 0.02)]
        return [plate([(x * s * 0.95, y * 0.95) for x, y in pts], 0.05, hn, rot(-12, -s * 24, 0), (0.16 * s, 0.665, 0.12), 0.014, 3)]
    pair(n, horn, (0.16, 0.68, 0.12))
    red = paint()
    scarf = [torus((0, 0.95, 0.15), 0.15, 0.045, red, None, 32, 10, 1.0), plate([(-0.17, 0.0), (0.17, 0.0), (0.0, -0.24)], 0.022, red, rot(-10, 0, 0), (0, 0.935, -0.035), 0.009),
             plate([(-0.10, -0.03), (0.10, -0.03), (0.0, -0.17)], 0.026, trim(), rot(-10, 0, 0), (0, 0.935, -0.037), 0.005)]
    seated(n, 0x5DBB2B, (0.65, 0.86, 0.62), (0xD7F2A6, 0.13), 1.0, 0.5, scarf, scarf=False)
    limbs(n, 0x5DBB2B)
    t = tube([(0, 0, 0), (0, 0.0, 0.18), (0.04, 0.08, 0.38), (0.05, 0.26, 0.5), (0.03, 0.42, 0.52)], [0.13, 0.11, 0.08, 0.045, 0.005], M('konqi body', 0x5DBB2B, 0.5), 18, 6)
    sp = [plate([(-0.05, 0.0), (0.05, 0.0), (0.02, 0.09)], 0.03, hn, rot(-a, -90, 0), c, 0.008) for a, c in ((10, (0, 0.09, 0.1)), (-15, (0.02, 0.105, 0.25)), (-50, (0.045, 0.2, 0.36)))]
    group(f'{n}.tail', [t] + sp, (0, 0, 0), (0, 0.58, 0.38))


def zero():
    n, f = 'zero', fur('zero', 0x718A40, 0.5)
    h = fuse([ell((0, 0.35, 0.07), (0.225, 0.195, 0.235), f), ell((0, 0.29, -0.14), (0.155, 0.115, 0.22), f, rot(-6, 0, 0)), ell((0, 0.265, -0.29), (0.12, 0.085, 0.10), f), ell((0, 0.13, 0.08), (0.14, 0.16, 0.14), f)]
             + both(lambda s: [ell((0.125 * s, 0.445, -0.02), (0.075, 0.055, 0.12), f), ell((0.15 * s, 0.26, 0.04), (0.10, 0.10, 0.13), f)]), f, 0.014, 8, 5600)
    lo = rel(0xA9BC6C, 0x718A40)
    tint(h, lambda p, q, c: mixc(mixc((1.05, 1.05, 1.0), (0.55, 0.62, 0.5), smooth(0.42, 0.62, fbm(p, 14, 3))), lo, smooth(0.235, 0.17, p.y)))
    e, l = eyes(0.135, 0.385, -0.095, 0.064, 0xE8DE62, 38, 1.05, lid=f, pupil=0.62, slit=0.42, brow=M('zero brow', 0x4B5E27, 0.6), browtilt=0.35)
    line = M('zero line', 0x2A3512, 0.6)
    smile(h, 0.135, 0.232, 0.035, line, 0.009, open_=0.55, teeth=False)
    teeth = [fang(h, x, 0.236 + 0.035 * (x / 0.135) ** 2, None, 0.03, 0.0095) for x in (-0.112, -0.06, 0.018, 0.085)]
    crest = [tube([(x, 0.50 - 0.05 * k, 0.17 + 0.07 * k), (x * 1.2, 0.545 - 0.05 * k, 0.235 + 0.07 * k), (x * 1.3, 0.56 - 0.05 * k, 0.30 + 0.07 * k)], [0.036, 0.024, 0.003], f, 10, 3) for k in range(3) for x in (0.0,)] \
        + both(lambda s: [tube([(0.17 * s, 0.38 - 0.09 * k, 0.18), (0.215 * s, 0.40 - 0.09 * k, 0.24), (0.235 * s, 0.415 - 0.09 * k, 0.295)], [0.032, 0.02, 0.003], f, 10, 3) for k in range(2)])
    nos = both(lambda s: ell((0.045 * s, 0.315, skin_z(h, 0.045 * s, 0.315) + 0.003), (0.011, 0.008, 0.008), line, None, 8))
    gold = M('zero gold', 0xE9C93C, 0.35)
    ring = torus((0, 0.035, 0.0), 0.30, 0.036, gold, None, 44, 12, 0.9)
    face = [h] + crest + nos + teeth + e
    # Fill the helmet better
    big = lambda p: V((p.x * 1.17, (p.y - 0.05) * 1.17 + 0.05, p.z * 1.17 + 0.015))
    for o in face + l + [o for k in RIG.values() for o in k[0]]:
        deform(o, big)
    for k in RIG.values():
        k[1] = tuple(big(V(k[1]))) if any(k[1]) else k[1]
    head(n, face + [ring], l)
    group(f'{n}.glass', [ell((0, 0.33, 0.0), (0.425, 0.40, 0.44), glass(), None, 48)])
    dk, amber = M('zero pack', 0x2E3B43, 0.45, 0.3), M('zero mark', 0xF7A41D, 0.4)
    pack = [box((0, 0.78, 0.415), (0.17, 0.19, 0.075), dk, 0.045, None, 4), box((0, 0.99, 0.40), (0.13, 0.035, 0.06), dk, 0.02)]
    # The Zig mark on the pack
    z = 0.4935
    pack += [plate([(-0.10, 0.075), (0.045, 0.075), (0.025, 0.045), (-0.08, 0.045)], 0.008, amber, None, (0, 0.785, z), 0.002), plate([(0.10, -0.075), (-0.045, -0.075), (-0.025, -0.045), (0.08, -0.045)], 0.008, amber, None, (0, 0.785, z), 0.002),
             plate([(0.115, 0.095), (0.055, 0.075), (-0.115, -0.095), (-0.055, -0.075)], 0.008, amber, None, (0, 0.785, z + 0.001), 0.002)]
    pack += both(lambda s: [lathe([(0.03, 0.05), (0.055, 0.03), (0.06, -0.03), (0.045, -0.06), (0.035, -0.05)], M('gunmetal', 0x59636B, 0.3, 0.8), 'y', 20, (0.095 * s, 0.57, 0.42)), tube([(0.12 * s, 0.93, 0.33), (0.155 * s, 0.93, 0.1), (0.13 * s, 0.76, -0.005), (0.15 * s, 0.62, 0.05)], 0.02, dk, 8, 5, flat=0.5)])
    torso(n, 0.95, 1.0, pack)
    arms(n, 0xE9C93C, 0.95)
    t = tube([(0, 0, 0), (0.02, -0.02, 0.2), (0.07, 0.07, 0.42), (0.10, 0.28, 0.52), (0.07, 0.48, 0.47), (0.0, 0.58, 0.38)], [0.11, 0.105, 0.085, 0.06, 0.035, 0.004], f, 18, 6)
    tint(t, lambda p, q, c: mixc((1, 1, 1), (0.6, 0.66, 0.5), smooth(0.42, 0.62, fbm(p, 12, 3))))
    sp = [tube([c, V(c) + V(d) * 0.05, V(c) + V(d) * 0.1], [0.03, 0.02, 0.003], f, 8, 2) for c, d in (((0.02, 0.07, 0.2), (0, 1, 0.3)), ((0.05, 0.12, 0.34), (0, 0.8, -0.3)), ((0.09, 0.22, 0.43), (0, 0.4, -0.9)), ((0.09, 0.36, 0.46), (0, 0.1, -1)))]
    group(f'{n}.tail', [t] + sp, (0, 0, 0), (0, 0.56, 0.4))


def glass():
    m = M('glass', 0xCFF3FA, 0.03)
    b = next(x for x in m.node_tree.nodes if x.type == 'BSDF_PRINCIPLED')
    b.inputs['Alpha'].default_value = 0.04
    return m


def duke():
    n = 'duke'
    bk = fur('duke', 0x17181C, 0.25)
    # A tall, slightly bent drop, black above and white below, with the famous nose
    prof = [(0.001, 0.86), (0.03, 0.845), (0.07, 0.79), (0.125, 0.68), (0.19, 0.55), (0.255, 0.42), (0.305, 0.30), (0.325, 0.19), (0.30, 0.09), (0.24, 0.02), (0.15, -0.01), (0.001, -0.015)]
    ps = [tuple(q) for q in spline(prof, 14)]
    h = lathe(ps, bk, 'y', 72, (0, 0, 0.02), None, deg=180)
    deform(h, lambda p: V((p.x + 0.05 * smooth(0.35, 0.9, p.y) ** 2, p.y, p.z + 0.16 * smooth(0.3, 0.9, p.y) ** 1.5)))
    wh = rel(0xF6F7FA, 0x17181C)
    # A curved line between the two halves, dipping under the nose
    tint(h, lambda p, q, c: mixc((1, 1, 1), wh, smooth(0.005, -0.005, p.y - (0.175 + 0.5 * p.x * p.x + 0.02 * math.sin(p.x * 9)))))
    red = M('duke nose', 0xE3202B, 0.12)
    z = skin_z(h, 0, 0.30)
    nose = [ell((0, 0.30, z - 0.045), (0.118, 0.112, 0.11), red, None, 36), ell((0.04, 0.352, z - 0.135), (0.026, 0.018, 0.012), white(), rot(-25, -20, 0), 14)]
    head(n, [h] + nose)
    seated(n, 0xF4F5F8, (0.86, 0.88, 0.95), None, 1.12, 0.35, scarf=True, feet=0x17181C)
    limbs(n, 0xF4F5F8, 0xFFFFFF, 0.4)


def suzanne():
    n, f = 'suzanne', fur('suzanne', 0x8A5430, 0.7)
    bpy.ops.mesh.primitive_monkey_add(size=2)
    o = bpy.context.object
    # Take out the built-in eyeballs, which are loose pieces
    bm = bmesh.new(); bm.from_mesh(o.data)
    seen, isl = set(), []
    for v in bm.verts:
        if v in seen:
            continue
        st, isle = [v], []
        seen.add(v)
        while st:
            a = st.pop(); isle.append(a)
            for e in a.link_edges:
                b = e.other_vert(a)
                if b not in seen:
                    seen.add(b); st.append(b)
        isl.append(isle)
    isl.sort(key=len)
    bmesh.ops.delete(bm, geom=[v for i in isl[:-1] for v in i], context='VERTS')
    k = 0.315
    # Blender's monkey faces -Y with Z up; ours faces +Y in Blender space
    for v in bm.verts:
        x, y, z = v.co
        t = max(0.0, -z)
        v.co = C @ V((x * k * (1.06 + 0.22 * t), z * k * (0.95 - 0.12 * t) + 0.37, y * k + 0.03))
    bm.to_mesh(o.data); bm.free()
    o.data.materials.clear(); o.data.materials.append(f)
    mod(o, 'SUBSURF', levels=2, render_levels=2)
    if 'Col' not in o.data.attributes:
        o.data.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT')
    o.data.attributes['Col'].data.foreach_set('color', [1.0] * (4 * len(o.data.vertices)))
    bake(o); fix(o); o.data.shade_smooth()
    nk = tint(ell((0, 0.11, 0.05), (0.125, 0.15, 0.125), f), lambda p, q, c: (0.9, 0.9, 0.9))
    face = rel(0xF1C08E, 0x8A5430)
    def skin(p, q, c):
        k = mixc((1.05, 1.05, 1.05), (0.62, 0.58, 0.55), fbm(p, 8))
        w = max(region(p, (0.115, 0.43, -0.24), (0.125, 0.115, 0.17), 0.12), region(p, (-0.115, 0.43, -0.24), (0.125, 0.115, 0.17), 0.12), region(p, (0, 0.20, -0.25), (0.165, 0.135, 0.2), 0.12), region(p, (0, 0.33, -0.27), (0.07, 0.12, 0.14), 0.12))
        ears = smooth(0.29, 0.33, abs(p.x)) * smooth(0.05, -0.1, q.z)
        return mixc(k, face, max(w, ears * 0.85))
    tint(o, skin)
    e, l = eyes(0.119, 0.440, -0.203, 0.080, 0x2B6FC9, 13, 1.14, lid=M('suzanne lid', 0xD9A06C, 0.7), pupil=0.5, brow=M('suzanne brow', 0x4A2A14, 0.85), browtilt=0.05)
    smile(o, 0.115, 0.185, 0.032, M('suzanne mouth', 0x5C2A1C, 0.7), 0.010)
    nos = both(lambda s: ell((0.022 * s, 0.288, skin_z(o, 0.022 * s, 0.288) + 0.003), (0.011, 0.008, 0.008), M('suzanne mouth', 0x5C2A1C, 0.7), rot(0, 0, 20 * s), 8))
    head(n, [o, nk] + nos + goggles(0.585, 0.05, 20, 0xFF8A1F, 0.262, 0x1E3FA8, 0.1, 0.082) + tuft((0, 0.63, 0.02), f, 3, 0.14, 24, 0.042) + e, l)
    t = tube([(0, 0, 0), (0, 0.0, 0.2), (0.1, 0.12, 0.36), (0.16, 0.36, 0.38), (0.06, 0.52, 0.36), (-0.04, 0.44, 0.36), (0.02, 0.36, 0.36)], [0.045, 0.045, 0.043, 0.04, 0.037, 0.033, 0.018], f, 14, 7)
    group(f'{n}.tail', [t], (0, 0, 0), (0, 0.58, 0.4))
    torso(n, 0.65); arms(n, 0xF1C08E)


def wilber():
    n, f = 'wilber', fur('wilber', 0x8B8074, 0.8)
    h = fuse([ell((0, 0.37, 0.04), (0.315, 0.265, 0.29), f), ell((0, 0.245, -0.20), (0.16, 0.115, 0.22), f), ell((0, 0.265, -0.36), (0.10, 0.08, 0.09), f), ell((0, 0.11, 0.06), (0.15, 0.13, 0.13), f)]
             + both(lambda s: [ell((0.19 * s, 0.24, -0.03), (0.16, 0.14, 0.19), f), tube([(0.25 * s, 0.26, 0.02), (0.37 * s, 0.20, 0.06), (0.42 * s, 0.14, 0.08)], [0.1, 0.06, 0.005], f), tube([(0.24 * s, 0.17, 0.02), (0.33 * s, 0.10, 0.06), (0.36 * s, 0.045, 0.07)], [0.085, 0.05, 0.005], f)]), f, tris=6000)
    lo = rel(0xD6CCBE, 0x8B8074)
    tint(h, lambda p, q, c: mixc(mixc((1.05, 1.05, 1.05), (0.58, 0.56, 0.55), fbm(p, 9)), lo, max(region(p, (0, 0.2, -0.27), (0.17, 0.085, 0.24)), 0.7 * region(p, (0.22, 0.16, -0.08), (0.14, 0.08, 0.2)), 0.7 * region(p, (-0.22, 0.16, -0.08), (0.14, 0.08, 0.2)))))
    e, l = eyes(0.112, 0.435, -0.235, 0.102, 0x26262C, 14, 1.24, lid=f, pupil=0.5, brow=M('wilber brow', 0x3B342E, 0.85), browtilt=-0.1)
    line = M('wilber line', 0x2E2622, 0.7)
    smile(h, 0.12, 0.19, 0.03, line, 0.010)
    nose = [ell((0, 0.315, -0.435), (0.082, 0.058, 0.055), black(), None, 26), ell((0.022, 0.348, -0.472), (0.026, 0.012, 0.01), white(), rot(-30, 0, 0), 12)]
    # A paintbrush held in the teeth, loaded with the kart's own colour
    a, b = V((-0.10, 0.185, -0.30)), V((0.42, 0.165, -0.42))
    d = (b - a).normalized()
    wood, tip = M('brush wood', 0xE0A33C, 0.35), paint()
    brush = [tube([a, a.lerp(b, 0.5), b], [0.011, 0.018, 0.015], wood, 12), tube([b - d * 0.01, b + d * 0.06], [0.019, 0.026], chrome(), 14, cap=True), tube([b + d * 0.055, b + d * 0.11, b + d * 0.155, b + d * 0.21 + V((0, 0.02, 0))], [0.027, 0.036, 0.026, 0.003], tip, 14, 4)]
    head(n, [h] + nose + brush + tuft((0, 0.60, 0.0), f, 3, 0.16) + e, l)
    pair(n, lambda s: ear(s, (0.2, 0.56, 0.07), (0.33, 0.88, 0.12), 0.12, f, M('wilber inner', 0x4B4038, 0.9)), (0.2, 0.58, 0.07))
    t = tube([(0, 0, 0), (0, 0.05, 0.16), (0.04, 0.18, 0.32), (0.05, 0.40, 0.38), (0.02, 0.58, 0.32)], [0.05, 0.09, 0.13, 0.115, 0.006], f, 18, 7)
    tint(t, lambda p, q, c: mixc((1, 1, 1), lo, smooth(0.40, 0.46, p.y)))
    group(f'{n}.tail', [t], (0, 0, 0), (0, 0.6, 0.42))
    torso(n, 0.65); arms(n, 0x8B8074)


def gnu():
    n, f = 'gnu', fur('gnu', 0x7D5A3C, 0.8)
    h = fuse([ell((0, 0.41, 0.05), (0.265, 0.235, 0.265), f), ell((0, 0.29, -0.13), (0.175, 0.17, 0.20), f), ell((0, 0.19, -0.27), (0.145, 0.115, 0.125), f), ell((0, 0.11, 0.07), (0.17, 0.14, 0.15), f)] + both(lambda s: ell((0.15 * s, 0.29, 0.02), (0.13, 0.14, 0.18), f)), f, tris=5800)
    lo, dkc = rel(0xCDB08C, 0x7D5A3C), rel(0x3D2A1C, 0x7D5A3C)
    tint(h, lambda p, q, c: mixc(mixc(mixc((1.05, 1.05, 1.05), (0.6, 0.56, 0.52), fbm(p, 9)), lo, region(p, (0, 0.18, -0.32), (0.155, 0.115, 0.13), 0.2)), dkc, 0.65 * region(p, (0, 0.40, -0.22), (0.05, 0.16, 0.2), 0.4)))
    e, l = eyes(0.142, 0.42, -0.185, 0.074, 0x7A4B1E, 26, 1.12, lid=f, pupil=0.55, brow=M('gnu brow', 0x33231A, 0.9), browtilt=-0.2)
    line = M('gnu line', 0x33201A, 0.7)
    smile(h, 0.095, 0.142, 0.022, line, 0.010)
    nos = both(lambda s: ell((0.062 * s, 0.232, skin_z(h, 0.062 * s, 0.232) + 0.006), (0.027, 0.02, 0.014), line, rot(0, 0, 24 * s), 12))
    ivory = M('gnu horn', 0xE6D3A8, 0.35)
    horns = both(lambda s: tint(tube([(0.10 * s, 0.60, 0.05), (0.26 * s, 0.625, 0.05), (0.40 * s, 0.655, 0.03), (0.445 * s, 0.79, 0.0), (0.36 * s, 0.89, -0.03), (0.285 * s, 0.86, -0.05)], [0.075, 0.066, 0.055, 0.042, 0.026, 0.004], ivory, 18, 7),
                                      lambda p, q, c: mixc((1, 1, 1), (0.45, 0.35, 0.25), 0.55 * smooth(0.3, 0.9, math.sin(p.x * 95 + p.y * 40)) * smooth(0.42, 0.2, abs(p.x)))))
    hair = M('gnu hair', 0x35241A, 0.9)
    fringe = [tube([(x, 0.62, 0.02), (x * 1.2 + 0.01, 0.615, -0.13), (x * 1.5, 0.53 - 0.03 * (k % 2), -0.215)], [0.05, 0.045, 0.004], hair, 10, 4) for k, x in enumerate((-0.085, -0.045, 0.0, 0.045, 0.085))]
    mane = [tube([(x, 0.60 - 0.09 * k, 0.24 + 0.01 * k), (x * 1.3, 0.56 - 0.09 * k, 0.36), (x * 1.5, 0.48 - 0.09 * k, 0.40)], [0.07, 0.05, 0.004], hair, 10, 4) for k in range(4) for x in (-0.07, 0.07)]
    # The beard
    beard = [tube([(x, 0.10, -0.25 + abs(x) * 0.5), (x * 1.15, 0.0, -0.275 + abs(x) * 0.4), (x * 0.7, -0.12 + abs(x) * 0.5, -0.25)], [0.045, 0.045, 0.004], M('gnu beard', 0xCDB08C, 0.9), 10, 5) for x in (-0.09, -0.045, 0, 0.045, 0.09)]
    head(n, [h] + nos + horns + fringe + mane + beard + e, l)
    pair(n, lambda s: ear(s, (0.245, 0.47, 0.08), (0.46, 0.385, 0.09), 0.075, f, M('gnu inner', 0xC98F74, 0.85)), (0.24, 0.47, 0.08))
    group(f'{n}.tail', [tube([(0, 0, 0), (0, -0.02, 0.16), (0.05, 0.02, 0.32)], [0.032, 0.026, 0.024], f, 12, 5)] + [tube([(0.05, 0.02, 0.31), (0.06 + a, 0.05 + b, 0.41), (0.07 + a * 0.6, 0.12 + b, 0.52)], [0.03, 0.045, 0.004], hair, 10, 4) for a, b in ((0, 0.02), (0.035, 0), (-0.035, 0), (0, -0.03))], (0, 0, 0), (0, 0.6, 0.4))
    torso(n, 0.65, 1.08); arms(n, 0x4A3424)


def godette():
    n, f = 'godette', fur('godette', 0xFFD3C0, 0.55)
    h = fuse([ell((0, 0.35, -0.005), (0.275, 0.275, 0.262), f, None, 28), ell((0, 0.225, -0.07), (0.20, 0.155, 0.185), f, None, 28), ell((0, 0.165, -0.12), (0.105, 0.075, 0.10), f), ell((0, 0.06, 0.05), (0.082, 0.13, 0.082), f)] + both(lambda s: ell((0.268 * s, 0.32, 0.02), (0.035, 0.06, 0.045), f)), f, tris=5200)
    pink = lin(0xF29C9C)
    tint(h, lambda p, q, c: mixc((1, 1, 1), tuple(a / b for a, b in zip(pink, lin(0xFFD3C0))), 0.7 * max(region(p, (0.165, 0.245, -0.18), (0.062, 0.036, 0.1), 0.6), region(p, (-0.165, 0.245, -0.18), (0.062, 0.036, 0.1), 0.6))))
    blue = M('godette hair', 0x3F86BE, 0.42)
    e, l = eyes(0.122, 0.325, -0.205, 0.08, 0x27C9A8, 20, 1.3, lash=M('lash', INK, 0.6), lid=f, pupil=0.45, brow=M('godette brow', 0x1F5D92, 0.7), browtilt=0.0)
    smile(h, 0.058, 0.187, 0.016, M('godette lip', 0xB4544F, 0.6), 0.0075, open_=0.95)
    nose = ell((0, 0.247, skin_z(h, 0, 0.247) + 0.012), (0.017, 0.015, 0.022), f, None, 10)
    # Hair: a cap open at the face, then a fringe of locks laid over it
    cap = cut(ell((0, 0.385, 0.03), (0.312, 0.30, 0.292), blue, None, 40), box((0, 0.20, -0.25), (0.262, 0.245, 0.25), blue, 0.05, rot(4, 0, 0)), 32, 0.012)
    strand = lambda p, q, c: mixc((1.12, 1.12, 1.1), (0.68, 0.72, 0.8), smooth(-0.6, 0.9, math.sin(p.x * 60 + p.y * 12 + math.sin(p.z * 22) * 1.5)))
    tint(cap, strand)
    wht = M('godette streak', 0xFAFBFF, 0.4)
    locks = []
    for k, (x, y, w) in enumerate(((-0.215, 0.40, 0.05), (-0.145, 0.445, 0.056), (-0.07, 0.462, 0.056), (0.0, 0.468, 0.054), (0.07, 0.452, 0.05), (0.14, 0.445, 0.056), (0.215, 0.40, 0.05))):
        z = -math.sqrt(max(0.0, 1 - (x / 0.30) ** 2)) * 0.268
        locks.append(tube([(x * 0.35, 0.672, -0.03), (x * 0.75, 0.60, z * 0.72), (x, y + 0.03, z), (x * 1.04 + 0.012, y - 0.045, z * 1.02 - 0.005)], [w * 0.6, w, w * 0.85, 0.004], wht if k == 4 else blue, 12, 5, flat=0.55))
    side = both(lambda s: tube([(0.262 * s, 0.42, -0.10), (0.285 * s, 0.30, -0.085), (0.272 * s, 0.16, -0.075), (0.25 * s, 0.09, -0.07)], [0.042, 0.04, 0.028, 0.003], blue, 12, 5, flat=0.7))
    nape = [tube([(x, 0.22, 0.25), (x * 1.1, 0.12, 0.25), (x * 1.2, 0.045, 0.215)], [0.06, 0.045, 0.004], blue, 10, 4) for x in (-0.13, -0.045, 0.045, 0.13)]
    stud = both(lambda s: ell((0.283 * s, 0.268, 0.0), 0.012, M('gold', 0xF7C948, 0.2, 1.0), None, 8))
    head(n, [h, nose, cap] + locks + side + nape + stud + e, l)
    def bun(s):
        c = V((0.245 * s, 0.63, 0.10))
        coil = [tube([c + V((0.088 * math.cos(a * 1.0 + t) * (1 - 0.0), 0.088 * math.sin(a + t), 0.06 * math.cos(3 * a))) for a in [TAU * k / 12 for k in range(13)]], 0.042, blue, 10, 2, cap=False) for t in (0,)]
        b = tint(ell(c, (0.108, 0.108, 0.10), blue, None, 24), lambda p, q, k: mixc((1.1, 1.1, 1.08), (0.7, 0.74, 0.82), smooth(-0.6, 0.9, math.sin(math.atan2(p.y - c.y, p.x - c.x) * 7 + 14 * (p - c).length * 6))))
        return [b] + coil + [torus(c - V((0.055 * s, 0.07, 0.02)), 0.062, 0.017, M('godette teal', 0x1FC7A5, 0.5), rot(0, 0, 38 * s), 22, 8)]
    pair(n, bun, (0.2, 0.55, 0.09))
    teal, ribbon, grey, w = M('godette teal', 0x1FC7A5, 0.5), M('godette ribbon', 0x1C1C22, 0.6), M('godette pack', 0x55565C, 0.7), M('godette white', 0xF7F8FB, 0.65)
    ex = both(lambda s: [plate([(0, 0), (0.115 * s, -0.012), (0.095 * s, -0.095), (0.022 * s, -0.062)], 0.018, teal, rot(-26, -s * 22, 0), (0.008 * s, 0.965, 0.02), 0.006),
                         plate([(0, 0), (0.10 * s, 0.045), (0.105 * s, -0.045)], 0.022, ribbon, rot(-14, -s * 10, 0), (0, 0.885, -0.028), 0.008),
                         plate([(0, 0), (0.055 * s, -0.015), (0.065 * s, -0.175), (0.02 * s, -0.15)], 0.014, ribbon, rot(-8, -s * 6, 0), (0.004 * s, 0.875, -0.03), 0.005)])
    ex += [ell((0, 0.885, -0.045), (0.021, 0.021, 0.013), M('godette hair', 0x3F86BE, 0.42), None, 14), box((0, 0.775, 0.40), (0.165, 0.165, 0.07), grey, 0.05, None, 4), box((0, 0.725, 0.475), (0.115, 0.075, 0.02), M('godette pack2', 0x3D3E44, 0.7), 0.015)]
    ex += both(lambda s: tube([(0.12 * s, 0.93, 0.32), (0.15 * s, 0.94, 0.12), (0.145 * s, 0.80, -0.0), (0.16 * s, 0.63, 0.04)], 0.019, grey, 8, 5, flat=0.5))
    ex += [torus((0, 0.845, 0.155), 0.196, 0.024, w, None, 36, 8, 1.5)]
    torso(n, 0.8, 0.88, ex); arms(n, 0xF7F8FB, 0.8)


CAST = dict(ferris=(ferris, 0x3C4454, 0xFF8A1F), tux=(tux, 0x23262F, 0xF7B500), gopher=(gopher, 0x1697C9, 0xF06A9B), konqi=(konqi, 0xC22A2A, 0xF4F6FA), zero=(zero, 0xF7A41D, 0x23262F),
            duke=(duke, 0xE0322B, 0x1697C9), suzanne=(suzanne, 0xFF8A1F, 0x1E3FA8), wilber=(wilber, 0x7A3FD0, 0xB9F04A), gnu=(gnu, 0x8A2B2B, 0xE0A526), godette=(godette, 0x3F86BE, 0x16B3A6))
