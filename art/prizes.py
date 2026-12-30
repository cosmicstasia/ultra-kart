"""Parts that have to be won: see src/unlocks.rs. karts.py calls these. Same rules as garage.py."""
from garage import *


def feather(at, q, l, w, m, th=0.022, curl=0.0):
    """One feather growing from `at`: q takes +Y to its tip, and +Z to the way its face looks."""
    vs, n, k = [], 9, 5
    for i in range(n):
        t = i / (n - 1)
        h = w * math.sin(math.pi * (0.10 + 0.86 * t ** 0.8)) ** 0.62
        for j in range(k):
            u = j / (k - 1) * 2 - 1
            vs.append(V((u * h, l * (t - 0.05 * u * u * t), curl * t * t - 0.10 * h * u * u)))
    o = fix(mk([V(at) + q @ v for v in vs], [(i * k + j, i * k + j + 1, (i + 1) * k + j + 1, (i + 1) * k + j) for i in range(n - 1) for j in range(k - 1)], m))
    mod(o, 'SOLIDIFY', thickness=th, offset=0); bake(o)
    return [angle_shade(fix(o), 60)]


def along(d, flat):
    """A turn taking +Y to `d`, with +Z as near to `flat` as it will go."""
    y = V(d).normalized()
    z = V(flat)
    z = (z - y * z.dot(y)).normalized()
    return Matrix((y.cross(z), y, z)).transposed()


def swan():
    """On loan from the boating lake."""
    beak = M('swan beak', 0xFF8A1F, 0.3)
    b = tub([(-1.22, 0.56, 0.05, 0.05, 0.0), (-1.12, 0.54, 0.19, 0.17, 0.05), (-0.85, 0.50, 0.34, 0.25, 0.12), (-0.35, 0.48, 0.45, 0.25, 0.2), (0.30, 0.49, 0.48, 0.25, 0.2), (0.80, 0.55, 0.40, 0.24, 0.12), (1.12, 0.66, 0.22, 0.17, 0.05), (1.30, 0.76, 0.06, 0.06, 0.0)], w=0.37, y=1.0)
    p = [b, rim_roll(0.365, 0.69)] + chassis(0.38)
    # Neck and head, looking where it is going, and low enough to see over
    head = [tube([(0, 0.50, -0.86), (0, 0.80, -1.16), (0, 1.12, -1.30), (0, 1.40, -1.20), (0, 1.60, -1.09), (0, 1.70, -1.20), (0, 1.68, -1.34)], [0.20, 0.155, 0.105, 0.088, 0.086, 0.098, 0.085], paint(), 22, 6)]
    head += [ell((0, 1.675, -1.29), (0.108, 0.10, 0.155), paint(), rot(-14, 0, 0), 24)]
    head += [loft([(-1.63, 1.565, 0.035, 0.016, 0.0), (-1.58, 1.575, 0.055, 0.026, 0.0), (-1.46, 1.615, 0.055, 0.045, 0.0), (-1.36, 1.655, 0.066, 0.066, 0.0)], beak, 20, 5), ell((0, 1.672, -1.425), (0.026, 0.022, 0.045), black(), rot(-24, 0, 0), 14)]
    # A band round the neck and a crown, being royalty
    head += [torus((0, 1.12, -1.30), 0.108, 0.02, trim(), rot(-4, 0, 0), 30, 8), ell((0, 1.10, -1.42), (0.035, 0.045, 0.022), gold(), None, 14)]
    cr = [lathe([(0.066, 0.0), (0.072, 0.045), (0.060, 0.045), (0.054, 0.0)], gold(), 'y', 28, closed=True)] + [lathe([(0.001, 0.085), (0.021, 0.0)], gold(), 'y', 10, (0.063 * math.cos(TAU * k / 6), 0.036, 0.063 * math.sin(TAU * k / 6))) for k in range(6)] + [ell((0.063 * math.cos(TAU * k / 6), 0.122, 0.063 * math.sin(TAU * k / 6)), 0.013, M('gem 0', 0xFF3B6B, 0.08), None, 8) for k in range(6)]
    head += [move(o, (0, 1.755, -1.23), rot(-14, 0, 0), 1.15) for o in cr]
    for s in (-1, 1):
        head += [ell((0.092 * s, 1.70, -1.345), (0.018, 0.030, 0.027), black(), None, 14), ell((0.106 * s, 1.710, -1.357), 0.0075, white(), None, 6), loft([(-1.45, 1.655, 0.004, 0.006, 0, 0.048 * s), (-1.39, 1.685, 0.016, 0.016, 0, 0.072 * s), (-1.345, 1.695, 0.004, 0.006, 0, 0.090 * s)], black(), 10, 3)]
        # Wings half raised, cupped round the driver: three rows of feathers, the longest behind
        for row, (n, l, w, y, out, m) in enumerate(((7, 0.86, 0.120, 0.74, 0.60, trim()), (7, 0.66, 0.112, 0.80, 0.575, paint()), (6, 0.44, 0.100, 0.86, 0.545, paint()))):
            for k in range(n):
                t = k / (n - 1)
                at = V((out * s, y + 0.10 * t, 0.26 - 0.40 * t - 0.05 * row))
                d = V(((0.95 - 0.72 * t) * s, 0.10 + 0.68 * t, 0.72 - 0.04 * t))
                p += feather(at, along(d, (0.55 * s, 0.24, -0.72)), l * (0.78 + 0.22 * math.sin(math.pi * (0.2 + 0.6 * t))), w, m, 0.024, 0.10)
        p += [tube([(0.40 * s, 0.60, -0.66), (0.53 * s, 0.80, -0.50), (0.575 * s, 0.90, -0.16), (0.60 * s, 0.76, 0.28)], [0.07, 0.10, 0.105, 0.05], paint(), 18, 5)]
        p += arch(s, 0.70, 0.31, -0.78, 0.37, 0.13, trim(), 0.03)
        p += headlamp((0.27 * s, 0.58, -1.06), 0.07, chrome()) + [ell((0.15 * s, 0.66, 1.20), (0.045, 0.04, 0.035), tail(), None, 12)]
        # Webbed feet for steps
        p += [plate([(0, -0.10), (0.16, -0.17), (0.13, -0.05), (0.20, 0.0), (0.13, 0.05), (0.16, 0.17), (0, 0.10)], 0.035, beak, rot(90, 0, 0) @ rot(0, 0, 0 if s > 0 else 180), (0.47 * s, 0.27, -0.02), 0.012, 3), tube([(0.40 * s, 0.32, -0.02), (0.50 * s, 0.28, -0.02)], 0.045, beak, 12, 1)]
        p += pipe([(0.17 * s, 0.34, 0.80), (0.19 * s, 0.31, 1.0), (0.19 * s, 0.31, 1.16)], 0.043)
    # The neck is drawn tall, then tucked down without squashing the head
    p += [deform(o, lambda v: V((v.x, v.y - 0.42 * smooth(0.62, 1.42, v.y), v.z))) for o in head]
    # Tail
    for k in range(7):
        a = -48 + 16 * k
        p += feather((0.02 * (k - 3), 0.76, 1.02), rot(0, 0, -a * 0.55) @ along((math.sin(math.radians(a)) * 0.7, 0.75, 0.75), (0, 0.7, -0.7)), 0.42 - 0.012 * abs(k - 3), 0.075, paint() if k % 2 else trim(), 0.02, 0.06)
    on_top(b, -0.78, 0.11, 'swan')
    mast('swan', (0.27, 0.74, 0.62))
    p += fitted(b, bonnet=None, boot=None, vents=False)
    return group('body.swan', p)


def foil_box(c, h, m, seed=1, r_=None):
    """A box wrapped in crinkled foil."""
    o = box(c, h, m, 0.02, r_, 2)
    mod(o, 'SUBSURF', levels=2, render_levels=2, subdivision_type='SIMPLE'); bake(o)
    from mathutils import noise
    for v in o.data.vertices:
        v.co = v.co + V(noise.noise_vector(v.co * 11 + V((seed, 0, 0)))) * 0.013
    o.data.update()
    return angle_shade(fix(o), 14)


def rover():
    """Left in a car park on the Moon with the keys in."""
    leaf = M('gold foil', 0xF7A823, 0.25, 0.85)
    b = tub([(-1.16, 0.46, 0.34, 0.12, 0.9), (-1.10, 0.47, 0.40, 0.16, 0.9), (-0.60, 0.48, 0.45, 0.18, 0.9), (0.55, 0.48, 0.46, 0.18, 0.9), (1.02, 0.49, 0.42, 0.16, 0.9), (1.08, 0.49, 0.36, 0.12, 0.9)], w=0.37, y=0.98)
    p = [b, rim_roll(0.365, 0.645)] + chassis(0.42)
    # Batteries under foil up front, with a silver blanket over
    p += [foil_box((0, 0.66, -0.98), (0.27, 0.085, 0.15), leaf, 3), box((0, 0.755, -0.98), (0.20, 0.016, 0.115), white(), 0.008), foil_box((-0.27, 0.72, 0.86), (0.13, 0.15, 0.15), leaf, 7), foil_box((0.27, 0.70, 0.86), (0.13, 0.12, 0.15), leaf, 9)]
    p += [box((-0.27, 0.885, 0.86), (0.10, 0.018, 0.12), trim(), 0.01), box((0.27, 0.835, 0.86), (0.10, 0.018, 0.12), trim(), 0.01)]
    # The big gold dish, folded out like an umbrella
    d = lathe([(0.001, 0.0), (0.12, 0.016), (0.25, 0.068), (0.37, 0.155), (0.378, 0.145), (0.255, 0.052), (0.12, -0.002), (0.001, -0.018)], leaf, 'y', 40, deg=60)
    aimed = [d, torus((0, 0.15, 0), 0.374, 0.011, trim(), None, 40, 6), tube([(0, 0.0, 0), (0, 0.27, 0)], 0.012, chrome(), 8, 1), lathe([(0.001, 0.05), (0.035, 0.035), (0.04, 0.0), (0.001, -0.01)], white(), 'y', 16, (0, 0.27, 0)), ell((0, -0.02, 0), 0.05, chrome(), None, 14)] + [tube([V((0.0, 0.004, 0)), V((0.25 * math.cos(a), 0.074, 0.25 * math.sin(a))), V((0.37 * math.cos(a), 0.158, 0.37 * math.sin(a)))], 0.006, chrome(), 5, 3) for a in [TAU * k / 10 for k in range(10)]]
    p += [move(o, (0.25, 1.36, -1.10), rot(-34, -18, 0)) for o in aimed] + [tube([(0.25, 0.55, -1.02), (0.25, 1.0, -1.08), (0.25, 1.35, -1.10)], [0.03, 0.022, 0.022], white(), 12, 3)]
    # Television camera, for the folks at home
    p += [tube([(-0.25, 0.55, -1.02), (-0.25, 1.02, -1.06)], 0.02, white(), 10, 1), box((-0.25, 1.10, -1.06), (0.065, 0.06, 0.11), white(), 0.018, rot(4, 0, 0), 3), lathe([(0.001, 0.02), (0.035, 0.02), (0.05, 0.075), (0.056, 0.075), (0.045, 0.0)], black(), 'z', 20, (-0.25, 1.103, -1.16), rot(4, 180, 0)), ell((-0.25, 1.102, -1.19), (0.032, 0.032, 0.012), M('lens blue', 0x2B4CFF, 0.05, 0.4), None, 14), box((-0.25, 1.172, -1.06), (0.03, 0.02, 0.05), leaf, 0.008)]
    # Tube bumper and lamps
    p += [tube([(-0.44, 0.40, -1.06), (-0.40, 0.36, -1.32), (0.40, 0.36, -1.32), (0.44, 0.40, -1.06)], 0.035, trim(), 12), tube([(-0.38, 0.46, 1.02), (-0.34, 0.42, 1.24), (0.34, 0.42, 1.24), (0.38, 0.46, 1.02)], 0.03, trim(), 12)]
    for s in (-1, 1):
        p += headlamp((0.33 * s, 0.50, -1.20), 0.075, white()) + [tube([(0.33 * s, 0.38, -1.27), (0.33 * s, 0.48, -1.17)], 0.02, steel(), 8, 1)]
        # Mudguards of bright sheet, on stays
        for z, y, r, w in ((-0.78, 0.31, 0.40, 0.17), (0.72, 0.37, 0.47, 0.19)):
            pts = [math.radians(-72 + 9 * k) for k in range(17)]
            vs = [((0.73 + w * u) * s, y + (r + 0.02 - 0.02 * u * u) * math.cos(a), z + (r + 0.02 - 0.02 * u * u) * math.sin(a)) for a in pts for u in (-1, -0.5, 0, 0.5, 1)]
            o = fix(mk(vs, [(i * 5 + j, i * 5 + j + 1, (i + 1) * 5 + j + 1, (i + 1) * 5 + j) for i in range(16) for j in range(4)], paint()))
            mod(o, 'SOLIDIFY', thickness=0.022, offset=0); bake(o)
            p += [angle_shade(fix(o), 50)] + [tube([((0.73 + w * e) * s, y + r * math.cos(a), z + r * math.sin(a)) for a in pts], 0.013, trim(), 6, 1) for e in (-1, 1)]
            p += [tube([(0.38 * s, 0.52, z + e), (0.58 * s, y + r * 0.93, z + e * 1.4)], 0.016, chrome(), 8, 1) for e in (-0.10, 0.10)]
        # Side rails, sample bags and wire
        p += [tube([(0.40 * s, 0.55, -0.56), (0.47 * s, 0.70, -0.48), (0.51 * s, 0.73, -0.1), (0.47 * s, 0.70, 0.34), (0.40 * s, 0.55, 0.42)], 0.016, chrome(), 8), box((0.505 * s, 0.50, -0.02), (0.05, 0.10, 0.20), M('sample bag', 0xE9E4D4, 0.8), 0.035, None, 3), box((0.553 * s, 0.53, -0.02), (0.008, 0.014, 0.20), trim(), 0.004), box((0.556 * s, 0.49, -0.02), (0.008, 0.05, 0.022), dark(), 0.004)]
        p += [ell((0.24 * s, 0.50, 1.09), (0.05, 0.04, 0.03), tail(), None, 12), ell((0.10 * s, 0.50, 1.08), (0.035, 0.03, 0.03), M('indicator', 0xFFA01A, 0.3, 0, 4), None, 12)]
    # Scoop, tongs and rolled maps on the back rack
    p += [tube([(-0.12, 0.60, 0.90), (-0.13, 1.32, 1.06)], 0.013, steel(), 8, 1), box((-0.135, 1.38, 1.07), (0.05, 0.075, 0.02), steel(), 0.012, rot(14, 0, 0)), tube([(0.10, 0.60, 0.90), (0.12, 1.24, 1.05)], 0.013, trim(), 8, 1), torus((0.123, 1.29, 1.06), 0.045, 0.011, trim(), rot(76, 0, 0), 20, 6), tube([(0, 0.60, 0.94), (0, 0.98, 0.98)], 0.035, M('map roll', 0xF4F1E6, 0.8), 12, 1), box((0, 0.62, 0.93), (0.42, 0.03, 0.05), steel(), 0.012)]
    hit(b, 'rover', (0, 0.60, -0.70), (0, 1, 0), 0.10)
    mast('rover', (0.36, 0.64, 0.62))
    p += fitted(b, bonnet=None, boot=None, vents=False)
    return group('body.rover', p)


def crystal(l, r, m, n=6):
    """A cut stone standing on the origin."""
    o = lathe([(0.001, 0.0), (r * 0.72, l * 0.10), (r, l * 0.62), (r * 0.45, l * 0.90), (0.001, l)], m, 'y', n, deg=1)
    o.data.shade_flat()
    return o


def prize_wheels():
    # Gem: a ring of cut stones round a brilliant
    p = [tire(0.40, 0.12, 0.76), barrel(dark(), 0.74, 0.38), torus((0.36, 0, 0), 0.74, 0.03, rim(), rot(0, 0, 90), 48, 8), torus((0.35, 0, 0), 0.235, 0.028, rim(), rot(0, 0, 90), 32, 8), lathe([(0.001, 0.0), (0.72, 0.0)], M('gem bed', 0x0D1024, 0.3), 'x', 36, (0.25, 0, 0))]
    cols = (0x2FE0FF, 0xFF4FB4)
    for k in range(8):
        q = rot(45 * k, 0, 0)
        p += [move(crystal(0.44, 0.125, M(f'cut gem {k % 2}', cols[k % 2], 0.04, 0.25, 0.45)), q @ V((0.33, 0.255, 0)), q, (0.72, 1, 1)), box(rot(22.5 + 45 * k, 0, 0) @ V((0.31, 0.48, 0)), (0.045, 0.24, 0.022), rim(), 0.014, rot(22.5 + 45 * k, 0, 0), 2)]
    g = lathe([(0.001, 0.115), (0.10, 0.105), (0.19, 0.045), (0.205, 0.0), (0.001, -0.10)], M('cut gem 2', 0xFFFFFF, 0.03, 0.2, 0.4), 'x', 10, (0.36, 0, 0), deg=1)
    g.data.shade_flat()
    p += [g] + [box(spin(k, 24, (0, 0.997, 0)), (0.20, 0.012, 0.022), dark(), 0.004, rot(15 * k, 0, 0) @ rot(0, 28 * (1 if k % 2 else -1), 0), 1) for k in range(24)]
    group('wheel.gem', p)
    # Pinwheel: folded card on a pin
    p = [tire(0.36, 0.14, 0.78), barrel(rim(), 0.76, 0.34), lathe([(0.001, 0.0), (0.74, 0.0)], M('pinwheel back', 0xF7F7F2, 0.5), 'x', 36, (0.10, 0, 0))]
    N = 8
    for k in range(N):
        q = rot(360 * k / N, 0, 0)
        def at(u, v):
            # From a straight fold on one side to an edge that stands up and curls back to the pin
            a = v * TAU / N * 1.12
            r = 0.05 + 0.69 * u
            lift = 0.17 * math.sin(math.pi * 0.62 * v) * (0.35 + 0.65 * u)
            return q @ V((0.14 + lift + 0.10 * (1 - u), r * math.cos(a), r * math.sin(a)))
        p.append(sheet_of(at, 8, 8, paint() if k % 2 else trim(), 0.016))
    p += [lathe([(0.001, 0.13), (0.07, 0.12), (0.11, 0.06), (0.11, -0.08)], gold(), 'x', 28, (0.27, 0, 0)), torus((0.31, 0, 0), 0.77, 0.028, rim(), rot(0, 0, 90), 48, 8)]
    group('wheel.pinwheel', p)


def prize_wings():
    # Phoenix: feathers of fire, brighter towards the tips
    p = []
    hot = M('phoenix feather', 0xFFFFFF, 0.35, 0, 0.9)
    for s in (-1, 1):
        root = V((0.17 * s, 0.86, 0.96))
        for row, (n, l0, w, back) in enumerate(((8, 1.02, 0.098, 0.05), (7, 0.70, 0.088, 0.0), (5, 0.42, 0.075, -0.05))):
            for k in range(n):
                t = k / (n - 1)
                a = math.radians(4 + 80 * t)
                d = V((math.sin(math.radians(90) - a) * s, math.sin(a), 0.28))
                l = l0 * (0.66 + 0.42 * math.sin(math.pi * (0.22 + 0.62 * t)))
                at = root + V((0.10 * s * (1 - t), 0.08 * t, back + 0.012 * k))
                f = feather(at, along(d, (0.15 * s, 0, -1)), l, w, hot, 0.018, -0.16 * l)[0]
                p.append(tint(f, lambda q, _, c, at=at, l=l: mixc(mixc((0.45, 0.005, 0.02), (1.0, 0.10, 0.01), smooth(0.10, 0.55, (q - at).length / l)), (1.0, 0.52, 0.04), smooth(0.55, 1.05, (q - at).length / l))))
        p += [ell(root, (0.10, 0.12, 0.09), gold(), None, 18), tube([root, (0.19 * s, 0.58, 0.86)], 0.04, dark(), 10, 1), ell(root + V((0, 0, 0.09)), 0.04, M('phoenix eye', 0xFFB41F, 0.2, 0, 4), None, 12)]
    p += [tube([(-0.17, 0.86, 0.96), (0.17, 0.86, 0.96)], 0.035, gold(), 12, 1)]
    group('wing.phoenix', p)
    # Trophy: so that everyone behind can read it
    au = M('cup gold', 0xFFB21C, 0.18, 0.85)
    p = [box((0, 0.68, 1.06), (0.20, 0.085, 0.17), M('plinth', 0x15161C, 0.15), 0.02, None, 3, (0.9, 0.9)), box((0, 0.685, 1.225), (0.13, 0.045, 0.012), au, 0.008, rot(-6, 0, 0)), tube([(0, 0.55, 0.84), (0, 0.62, 1.0)], 0.06, dark(), 12, 1)]
    p += [lathe(curvy([(0.001, 0.0), (0.135, 0.0), (0.125, 0.035), (0.045, 0.085), (0.036, 0.15), (0.06, 0.18), (0.036, 0.21), (0.06, 0.25), (0.20, 0.36), (0.265, 0.52), (0.285, 0.72)], 3) + [(0.300, 0.725), (0.300, 0.75), (0.27, 0.75), (0.245, 0.52), (0.17, 0.39), (0.001, 0.32)], au, 'y', 48, (0, 0.765, 1.06), deg=50)]
    p += both(lambda s: tube([(0.275 * s, 1.44, 1.06), (0.40 * s, 1.49, 1.06), (0.46 * s, 1.36, 1.06), (0.36 * s, 1.20, 1.06), (0.21 * s, 1.13, 1.06)], [0.024, 0.026, 0.026, 0.022, 0.026], au, 12, 6))
    star = [((0.125 if k % 2 == 0 else 0.055) * math.sin(TAU * k / 10), (0.125 if k % 2 == 0 else 0.055) * math.cos(TAU * k / 10)) for k in range(10)]
    p += [plate(star, 0.05, trim(), rot(-10, 0, 0), (0, 1.33, 1.06 + 0.262 * e), 0.014, 3) for e in (1,)] + [torus((0, 1.475, 1.06), 0.297, 0.014, trim(), None, 48, 8)]
    p += [ell((0.17 * math.cos(a) * u, 1.46 + 0.05 * (1 - u), 1.06 + 0.17 * math.sin(a) * u), 0.075, M(f'cup fizz {k % 3}', (0xFFF3C4, 0xFFE28A, 0xFFFFFF)[k % 3], 0.3), None, 12) for k, (a, u) in enumerate([(TAU * j / 7, 1.0) for j in range(7)] + [(0, 0)])]
    p += [ell((0, 1.36, 1.06), (0.245, 0.10, 0.245), M('cup fizz 0', 0xFFF3C4, 0.3), None, 24)]
    group('wing.trophy', p)


def prize_gliders():
    # Butterfly: the same on both sides, as everything is in a mirror
    p, edge = [], M('butterfly edge', 0x15161C, 0.4)
    for s in (-1, 1):
        for front, (a0, a1, R, z0) in enumerate(((2, 62, 1.62, 0.12), (-66, -4, 2.42, -0.10))):
            def at(u, v, up=0.0, a0=a0, a1=a1, R=R, z0=z0, front=front):
                a = math.radians(a0 + (a1 - a0) * u)
                # Scalloped at the edge, fullest at the leading corner
                full = (0.72 + 0.28 * math.sin(math.pi * (0.95 - 0.62 * u if front else 0.25 + 0.5 * u)) ** 0.8)
                r = R * full * (0.05 + 0.95 * v) * (1 - 0.035 * (0.5 - 0.5 * math.cos(TAU * 5 * u)) * v ** 6)
                x = r * math.cos(a)
                return V((s * (0.06 + x), 2.46 + 0.30 * (x / 2.2) ** 1.0 + 0.12 * math.sin(math.pi * v) + up - 0.03 * front, z0 + r * math.sin(a)))
            p += [sheet_of(lambda u, v: at(u, 0.88 * v), 14, 10, paint(), 0.026), sheet_of(lambda u, v: at(u, 0.86 + 0.14 * v), 20, 3, edge, 0.034)]
            p += [tube([at(u, v / 6, 0.012) for v in range(7)], [0.022] * 5 + [0.016, 0.012], edge, 6, 2) for u in (0.0, 0.2, 0.4, 0.6, 0.8, 1.0)]
            # Panes and pearls
            for k in range(5):
                u = 0.1 + 0.2 * k
                p.append(sheet_of(lambda a, b, u=u: at(u + 0.062 * (2 * a - 1) * math.sin(math.pi * (0.12 + 0.76 * b)), 0.46 + 0.32 * b, 0.0), 5, 6, trim(), 0.05))
                p.append(ell(at(u, 0.935), (0.045, 0.03, 0.045), white(), None, 12))
        p += [tube([(0.03 * s, 2.56, -0.62), (0.12 * s, 2.72, -0.92), (0.26 * s, 2.80, -1.12)], [0.014, 0.011, 0.010], edge, 8), ell((0.265 * s, 2.802, -1.125), 0.035, trim(), None, 12)]
    p += [loft([(-0.72, 2.52, 0.02, 0.02, 0), (-0.60, 2.53, 0.09, 0.09, 0), (-0.42, 2.50, 0.085, 0.085, 0), (-0.20, 2.50, 0.13, 0.12, 0), (0.15, 2.49, 0.10, 0.10, 0), (0.75, 2.44, 0.07, 0.07, 0), (0.98, 2.42, 0.02, 0.02, 0)], edge, 22, 5)]
    p += rigging(0.10, 2.44, -0.22, 0.42)
    group('glider.butterfly', p)
    # Balloons: enough of them, and anything flies
    p = [torus((0, 1.62, 0.52), 0.055, 0.016, chrome(), None, 20, 8)]
    spots = [(0, 3.62, 0.05), (-0.62, 3.42, -0.18), (0.62, 3.42, 0.12), (-0.30, 3.30, 0.58), (0.32, 3.30, -0.52), (-1.12, 3.02, 0.22), (1.12, 3.02, -0.12), (-0.72, 2.92, -0.62), (0.72, 2.92, 0.62), (-0.52, 2.78, 0.88), (0.50, 2.78, -0.92), (0.02, 2.80, -0.12), (-1.32, 2.52, -0.38), (1.32, 2.52, 0.38)]
    ms = (paint, trim, lambda: M('balloon white', 0xF7F7F2, 0.14))
    for k, c in enumerate(spots):
        m, c = ms[k % 3](), V(c)
        d = (V((0, 1.62, 0.52)) - c).normalized()
        q = along(-d, (0, 0, 1))
        r = 0.40 + 0.05 * ((k * 7) % 3 - 1)
        o = deform(ell((0, 0, 0), (r, r * 1.16, r), m, None, 26), lambda v: V((v.x * (1 + 0.16 * v.y / r), v.y, v.z * (1 + 0.16 * v.y / r))))
        knot = c + d * r * 1.16
        p += [move(o, c, q), move(lathe([(0.001, 0.06), (0.028, 0.02), (0.05, -0.03), (0.001, -0.015)], m, 'y', 12), knot + d * 0.02, q), tube([knot, knot.lerp(V((0, 1.62, 0.52)), 0.5) + V((0.03 * (k % 3 - 1), 0, 0)), (0, 1.62, 0.52)], 0.007, white(), 5, 4)]
    p += both(lambda s: tube([(0.045 * s, 1.62, 0.52), (0.30 * s, 1.40, 0.60), (0.33 * s, 0.55, 0.66)], 0.022, chrome(), 10, 4))
    group('glider.balloons', p)


def prize_toppers():
    y = 0.62
    def T(n, obs, pole=0.62):
        g = [tube([(0, 0, 0), (0, pole, 0)], [0.012, 0.006], chrome(), 8, 1), lathe([(0.001, 0.05), (0.016, 0.045), (0.03, 0.0), (0.001, -0.02)], dark(), 'y', 14)]
        group('top.' + n, g + obs)
    ball = ell((0, y + 0.09, 0), 0.105, M('mirror tile', 0xEAF2FF, 0.06, 1.0), None, 20)
    # Every tile leans its own way, so that they flash one at a time
    R = random.Random(4)
    mod(ball, 'EDGE_SPLIT', use_edge_angle=False, use_edge_sharp=False)
    for e in ball.data.edges: e.use_edge_sharp = True
    ball.modifiers[0].use_edge_sharp = True
    bake(ball); ball.data.shade_flat()
    for q in ball.data.polygons:
        n, w = q.normal.copy(), V((R.uniform(-1, 1), R.uniform(-1, 1), R.uniform(-1, 1))) * 0.16
        mid = q.center.copy()
        for i in q.vertices:
            v = ball.data.vertices[i]
            v.co = mid + (v.co - mid) * 0.955 + n * w.dot(v.co - mid)
    T('disco', [ball, ell((0, y + 0.09, 0), 0.099, black(), None, 20), lathe([(0.001, 0.03), (0.022, 0.025), (0.026, 0.0)], chrome(), 'y', 14, (0, y + 0.185, 0))])
    fruit = [ell((0, y + 0.085, 0), (0.078, 0.108, 0.078), M('pineapple', 0xE79A1C, 0.55), None, 22)]
    for i in range(7):
        for j in range(9):
            h, a = -0.78 + 0.26 * i, TAU * (j + 0.5 * (i % 2)) / 9
            r = math.sqrt(1 - h * h)
            c = V((0.078 * r * math.cos(a), 0.108 * h, 0.078 * r * math.sin(a)))
            n = V((c.x / 0.078 ** 2, c.y / 0.108 ** 2, c.z / 0.078 ** 2)).normalized()
            fruit.append(move(lathe([(0.001, 0.016), (0.0225 * (0.45 + 0.55 * r), 0.0), (0.001, -0.008)], M('pineapple eye', 0xFFC234, 0.45), 'y', 4, deg=10), V((0, y + 0.085, 0)) + c, along(n, (0, 1, 0.01))))
    for ring, (n, l, lean) in enumerate(((7, 0.115, 0.95), (6, 0.145, 0.5), (4, 0.165, 0.16))):
        for k in range(n):
            a = TAU * (k + 0.5 * ring) / n
            fruit += feather((0.014 * math.cos(a), y + 0.18, 0.014 * math.sin(a)), along((lean * math.cos(a), 1, lean * math.sin(a)), (-math.cos(a), lean, -math.sin(a))), l, 0.02, M('pineapple leaf', 0x3E9B3A, 0.5), 0.006, -0.03)
    T('pineapple', fruit)
    pl = tint(ell((0, 0, 0), 0.085, M('planet', 0xFFFFFF, 0.5), None, 28), lambda q, _, c: mixc((0.95, 0.50, 0.20), (1.0, 0.80, 0.50), 0.5 + 0.5 * math.sin(q.y * 95 + 0.7 * math.sin(q.y * 37))))
    ring = tint(lathe([(0.108, 0.002), (0.13, 0.004), (0.155, 0.004), (0.18, 0.001), (0.18, -0.001), (0.155, -0.004), (0.13, -0.004), (0.108, -0.002)], M('planet ring', 0xFFFFFF, 0.4), 'y', 44, closed=True), lambda q, _, c: mixc((0.45, 0.30, 0.85), (0.80, 0.90, 1.0), 0.5 + 0.5 * math.sin(math.hypot(q.x, q.z) * 210)))
    # Three hair-thin stays hold the ring
    stay = [tube([(0, 0, 0), (0.12 * math.cos(a), 0, 0.12 * math.sin(a))], 0.004, chrome(), 5, 1) for a in (0.3, 2.4, 4.5)]
    T('planet', [move(o, (0, y + 0.08, 0), rot(16, 0, 22)) for o in [pl, ring] + stay])
    au = M('cup gold', 0xFFB21C, 0.18, 0.85)
    star = [((0.062 if k % 2 == 0 else 0.027) * math.sin(TAU * k / 10), (0.062 if k % 2 == 0 else 0.027) * math.cos(TAU * k / 10)) for k in range(10)]
    T('medal', [lathe([(0.001, 0.014), (0.088, 0.014), (0.092, 0.022), (0.105, 0.022), (0.11, 0.0), (0.105, -0.022), (0.092, -0.022), (0.088, -0.014), (0.001, -0.014)], au, 'z', 36, (0, y + 0.06, 0)), plate(star, 0.056, M('medal star', 0xFFF0B0, 0.2, 0.9), None, (0, y + 0.06, 0), 0.008), torus((0, y + 0.178, 0), 0.02, 0.006, au, rot(90, 0, 0), 16, 6)]
      + [plate([(-0.026, 0), (0.026, 0), (0.026, 0.15), (-0.026, 0.15)], 0.007, trim() if s > 0 else paint(), rot(0, 0, 24 * s), (0, y + 0.175, 0.005 * s), 0.002) for s in (-1, 1)] + [box((0, y + 0.315, 0), (0.10, 0.013, 0.012), au, 0.005)])


def everything():
    for f in (swan, rover, prize_wheels, prize_wings, prize_gliders, prize_toppers):
        f()
