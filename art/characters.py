"""The original racers. The parts they share are in anatomy.py, and the mascots in mascots.py."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from anatomy import *

CREAM = 0xFFF3E0


def fennick():
    n, f, cream = 'fennick', fur('fennick', 0xF0701C), fur('fennick cream', CREAM)
    ink = fur('fennick dark', 0x3A1C12)
    h = Clay()
    h.add(ball((0, 0.37, 0.03), (0.285, 0.255, 0.27)))
    h.add(limb([(0, 0.255, -0.10), (0, 0.235, -0.27), (0, 0.235, -0.385)], [0.150, 0.098, 0.052]), 0.09)
    h.both(lambda s: ball((0.155 * s, 0.245, -0.06), (0.135, 0.115, 0.15)), 0.06)
    h.add(limb([(0, 0.16, 0.05), (0, -0.05, 0.02)], [0.125, 0.092]), 0.07)
    # Cheek ruffs, in three pointed locks a side
    for a, b, r in (((0.20, 0.28, 0.02), (0.415, 0.205, 0.075), 0.085), ((0.19, 0.225, 0.0), (0.375, 0.105, 0.06), 0.085), ((0.13, 0.165, -0.02), (0.265, 0.02, 0.03), 0.075)):
        h.both(lambda s: limb([(a[0] * s, *a[1:]), ((a[0] * 0.45 + b[0] * 0.55) * s, a[1] * 0.42 + b[1] * 0.58 - 0.012, b[2]), (b[0] * s, *b[1:])], [r, r * 0.66, 0.004], 0.62, (0.35 * s, 0, -1)), 0.035)
    h.add(ball((0, 0.150, -0.225), (0.085, 0.062, 0.105)), 0.06)
    bald = Clay(); bald.ops = list(h.ops); bald.lo, bald.hi = h.lo, h.hi
    # A swept forelock
    for x, y, z, w, l in ((-0.035, 0.625, -0.11, 0.05, 0.13), (0.035, 0.64, -0.10, 0.055, 0.17), (0.10, 0.615, -0.08, 0.045, 0.12)):
        h.add(limb([(x * 0.6, y - 0.05, z + 0.07), (x, y + 0.01, z), (x + 0.045, y + 0.03 + l * 0.25, z - 0.06), (x + 0.095, y + 0.02 + l * 0.5, z - 0.06)], [w, w * 0.9, w * 0.6, 0.003], 0.7, (0, 0.5, -1)), 0.025)
    e = Eyes(0.122, 0.375, -0.140, 0.112, 15, (0.80, 0.92, 0.70), lid=0.80, mood=0.22, slant=0.12).set(h)
    o = h.mesh(f, 0.0075, 11000)
    # Cream mask: muzzle and cheeks, with a ragged edge on the ruff
    dye(o, flip(lambda x, y, z: np.maximum(y - (0.266 + 0.10 * step(-0.30, -0.12, z) * step(0.05, 0.16, x) - 0.075 * step(0.075, 0.0, x) * step(-0.34, -0.24, z) - 0.55 * np.clip(x - 0.21, 0, 1)), z - 0.01 - 0.55 * (0.25 - y))), cream, h)
    shade(o, lambda x, y, z: blend((1.12, 1.12, 1.06), (0.82, 0.74, 0.72), step(0.05, 0.3, z)))
    nose = Clay().add(ball((0, 0.262, -0.428), (0.046, 0.032, 0.032)), 0.01).add(ball((0, 0.240, -0.424), (0.02, 0.026, 0.024)), 0.02)
    nose.cuts(lambda s: ball((0.022 * s, 0.254, -0.458), (0.010, 0.007, 0.012)), 0.006)
    mouths(h, 0.098, 0.168, 0.045, 0x3A1A12, 0.0075, 0.085)
    line_ = line(h, [(0, 0.222), (0, 0.195), (0, 0.17)], 0.0045, M('mouth 3A1A12', 0x3A1A12, 0.7))
    brows(h, [(0.045, 0.485), (0.11, 0.515), (0.19, 0.497)], [0.008, 0.0155, 0.004], ink, 0.004)
    head(n, [o, nose.mesh(black(), 0.005, 700), line_, fang(h, 0.066, 0.186, 0.034, 0.011)] + e.balls(0x2FA052) + goggles(bald, 0x39C6F0), e.shut(f))

    def ear(s):
        c = Clay().add(limb([(0.165 * s, 0.53, 0.06), (0.225 * s, 0.69, 0.075), (0.265 * s, 0.86, 0.09)], [0.105, 0.088, 0.008], 0.55, (0.3 * s, 0, -1)), 0.01)
        c.cut(limb([(0.170 * s, 0.56, -0.005), (0.226 * s, 0.70, 0.025), (0.258 * s, 0.81, 0.055)], [0.066, 0.054, 0.004], 0.6, (0.3 * s, 0, -1)), 0.012)
        a = c.mesh(f, 0.007, 1500)
        dye(a, on(lambda x, y, z: -(y - 0.765 - 0.012 * np.sin(x * 170))), f)
        dye(a, on(lambda x, y, z: 0.765 - 0.012 * np.sin(x * 170 + z * 90) - y), ink, c)
        # Pale fluff inside
        fl = [tube([(0.155 * s + 0.03 * k * s, 0.545, 0.025), (0.175 * s + 0.030 * k * s, 0.61, 0.0), (0.195 * s + 0.026 * k * s, 0.68 - 0.02 * abs(k), 0.012)], [0.024, 0.02, 0.002], cream, 10, 4, flat=0.6) for k in (-1, 0, 1)]
        return [a] + fl
    pair(n, ear, (0.17, 0.56, 0.06))

    t = Clay().add(limb([(0, 0, 0), (0.02, 0.05, 0.14), (0.05, 0.19, 0.27), (0.06, 0.40, 0.31), (0.03, 0.62, 0.24)], [0.05, 0.095, 0.145, 0.135, 0.006]), 0.02)
    for a in range(5):
        q = TAU * a / 5
        t.add(limb([(0.055 + 0.07 * math.cos(q), 0.34, 0.30 + 0.07 * math.sin(q)), (0.05 + 0.115 * math.cos(q), 0.47, 0.285 + 0.115 * math.sin(q)), (0.045 + 0.09 * math.cos(q), 0.575, 0.27 + 0.09 * math.sin(q))], [0.06, 0.045, 0.003]), 0.03)
    tl = t.mesh(f, 0.011, 3400)
    dye(tl, on(lambda x, y, z: 0.375 + 0.030 * np.abs(((np.arctan2(z - 0.3, x - 0.055) * 1.9) % 2) - 1) - y), cream, t)
    group(f'{n}.tail', [tl], (0, 0, 0), (0, 0.6, 0.42))

    # A flying jacket with a sheepskin collar, and a scarf
    b = trunk(1.0)
    b.both(lambda s: ball((0.1 * s, 0.70, 0.045), (0.085, 0.09, 0.04)), 0.03)
    s_ = suit(0.55)
    j = b.mesh(s_, 0.010, 3600)
    dye(j, flip(lambda x, y, z: np.maximum(0.545 - y, y - 0.618)), dark(), b)
    wool = M('CLOTH wool', 0xFBEBD2, 0.95)
    puffs = [fleece([(0.125 * math.cos(a), 0.928 - 0.030 * max(0, -math.sin(a)), 0.148 + 0.125 * math.sin(a)) for a in [math.radians(-66 + 312 * i / 14) for i in range(15)]], 0.040, wool)]
    lap = both(lambda s: fleece([(0.060 * s, 0.898, 0.020), (0.092 * s, 0.85, 0.004), (0.112 * s, 0.795, 0.006)], [0.036, 0.034, 0.022], wool, 500))
    group(f'{n}.torso', [j] + puffs + lap + zip_(b, 0.80, 0.63) + scarf(b) + boots(M('CLOTH boot', 0x4A2A1A, 0.6)), (0, 0.5, 0.2))
    gloves(n, 0x4A2A1A, band=wool)


def goggles(h, lens, y=0.60, z=0.035, tilt=30, R=0.285, lx=0.105, r=0.078, strap=0x4A2A1A, frame=0x2A2C33):
    """Flying goggles pushed up on the forehead, their strap following the head."""
    q = rot(tilt, 0, 0)
    g, fr, st = M(f'EYE lens {lens:06X}', lens, 0.04, 0.35), M('goggle rubber', frame, 0.45), M('CLOTH strap', strap, 0.7)
    out, c = [], V((0, y - 0.02, z))
    path = [tuple(c + q @ V((math.cos(a) * R, 0, math.sin(a) * R))) for a in [math.radians(-52 + 284 * i / 26) for i in range(27)]]
    out.append(cord(h, path, 0.022, st, 0.004, 10, flat=0.3, fine=3))
    for s in (-1, 1):
        d = q @ V((lx * s, 0, -R * 1.2))
        p = settle(h, [tuple(c + d)], 0.022, 14)[0]
        o = V(tuple(map(float, p)))
        w = rot(0, -s * 24, 0)
        a = rot(tilt, 0, 0) @ w
        out += [lathe(curvy([(r * 0.86, 0.034), (r * 1.16, 0.026), (r * 1.22, 0.0), (r * 1.14, -0.022), (r * 1.0, -0.03), (r * 0.9, -0.022)], 3), fr, 'z', 30, o, a, deg=60),
                torus(o + a @ V((0, 0, -0.026)), r * 0.98, 0.0085, M('goggle brass', 0xE0A84A, 0.25, 1.0), a @ rot(90, 0, 0), 30, 8),
                ell(o + a @ V((0, 0, -0.010)), (r * 0.93, r * 0.93, 0.026), g, a, 26),
                ell(o + a @ V((-r * 0.32, r * 0.36, -0.031)), (r * 0.26, r * 0.11, 0.004), M('EYE glint', 0xFFFFFF, 0.1, 0, 1.5), a @ rot(0, 0, 35), 12)]
    a, b = (V(tuple(map(float, settle(h, [tuple(c + q @ V((lx * 0.35 * s, 0, -R * 1.2)))], 0.03, 14)[0]))) for s in (-1, 1))
    return out + [tube([a, (a + b) / 2 + V((0, 0.006, -0.004)), b], 0.012, fr, 10, 3)]


def fleece(path, r, m, tris=1500):
    """A roll of sheepskin or knitted wool."""
    c = Clay().add(limb(path, r), 0.02)
    def curl(p):
        q = p * 62
        return 0.0065 * np.sin(q[:, 0] + 1.3 * np.sin(q[:, 1])) * np.sin(q[:, 1] + 1.1 * np.sin(q[:, 2])) * np.sin(q[:, 2] + 1.2 * np.sin(q[:, 0]))
    return c.warp(curl).mesh(m, 0.008, tris)


def scarf(b, m=None, y=0.945, R=0.103, r=0.036):
    """A knotted neckerchief in the kart's trim colour."""
    t = m or piping()
    c = Clay().add(ring((0, y, 0.146), R, r, rot(9, 0, 0), 1.15), 0.02)
    c.add(ring((0, y - 0.022, 0.140), R + 0.012, r * 0.85, rot(14, 0, 0)), 0.012)
    # Whichever is further forward, the scarf or the chest
    def over(xy, lift):
        return [V(tuple(map(float, min(p, q, key=lambda v: v[2])))) for p, q in zip(front(c, xy, lift), front(b, xy, lift))]
    k = over([(0.036, y - 0.036)], 0.008)[0]
    out = []
    # Two tails hang from the knot, following the chest
    for x, l, w in ((0.052, 0.105, 0.040), (-0.030, 0.082, 0.034)):
        at = [(k.x + x * u, k.y - 0.012 - l * u) for u in (0.25, 0.55, 0.8, 1.0)]
        way = over(at, 0.016)
        out.append(ribbon([k + V((0, -0.004, 0.004))] + way, (1, 0.35 if x > 0 else -0.3, 0), [0.014, w * 0.55, w * 0.85, w * 0.8, 0.002], t, 0.009, 0.0045))
    knot = Clay().add(ball(k, (0.030, 0.026, 0.024)), 0.01)
    return [c.mesh(t, 0.008, 1400), knot.mesh(t, 0.006, 400)] + out


def zib():
    n, f = 'zib', skin('zib', 0x4FD19A, 0.32)
    h = Clay()
    h.add(ball((0, 0.43, 0.03), (0.335, 0.255, 0.30)))
    h.add(ball((0, 0.24, -0.06), (0.205, 0.165, 0.215)), 0.14)
    h.add(ball((0, 0.135, -0.16), (0.10, 0.06, 0.08)), 0.09)
    h.add(limb([(0, 0.14, 0.05), (0, -0.06, 0.02)], [0.095, 0.075]), 0.08)
    h.both(lambda s: limb([(0.30 * s, 0.36, 0.05), (0.39 * s, 0.38, 0.09), (0.46 * s, 0.44, 0.13)], [0.065, 0.05, 0.012], 0.55, (0, 0, -1)), 0.05)
    e = Eyes(0.178, 0.355, -0.135, 0.098, 22, (0.82, 0.86, 0.78), lid=0.95, slant=0.05).set(h)
    mid = Eyes(0.0, 0.535, -0.150, 0.118, 0, (0.84, 0.86, 0.80), lid=0.97, pitch=8).set(h)
    o = h.mesh(f, 0.0075, 10000)
    shade(o, lambda x, y, z: blend((1.0, 1.0, 1.0), (0.42, 0.72, 1.05), step(0.42, 0.72, y - 0.12 * z)))
    spots = [(0.20, 0.60, 0.06, 0.036), (0.275, 0.53, 0.08, 0.026), (0.14, 0.655, 0.14, 0.024), (0.25, 0.60, 0.17, 0.034), (0.31, 0.45, 0.17, 0.028), (0.19, 0.665, 0.02, 0.016), (0.10, 0.63, 0.22, 0.04), (0.23, 0.48, 0.28, 0.03)]
    sp = settle(h, [q[:3] for q in spots])
    def dots(x, y, z):
        return np.minimum.reduce([np.sqrt((x - a[0]) ** 2 + (y - a[1]) ** 2 + (z - a[2]) ** 2) - q[3] for a, q in zip(sp, spots)])
    dye(o, flip(dots), skin('zib spot', 0x1E8FA6, 0.32), h)
    mouths(h, 0.098, 0.180, 0.034, 0x0F4A38, 0.0085, 0.070, teeth=0.22, tongue=0x8A5BE0)
    eyes_ = e.balls(0x9A35E0, 0.64)
    # The middle eye is made twice, so keep one of it
    pairs = {k: RIG.pop(k) for k in ('iris_l', 'iris_r')}
    third = mid.balls(0x9A35E0, 0.66)[:1]
    RIG.pop('iris_r'); RIG['iris_m'] = RIG.pop('iris_l'); RIG.update(pairs)
    brows(h, [(0.115, 0.468), (0.175, 0.480), (0.250, 0.452)], [0.007, 0.012, 0.004], skin('zib brow', 0x14705C, 0.4), 0.003)
    head(n, [o, fang(h, 0.055, 0.186, 0.030, 0.010)] + eyes_ + third, e.shut(f) + mid.shut(f)[:2])
    for x in [x for x in bpy.data.objects if not x.get('uk')]:
        bpy.data.objects.remove(x)
    bulb = M('zib bulb', 0xFF5AD0, 0.3, 0, 4)
    pair(n, lambda s: [Clay().add(limb([(0.12 * s, 0.63, 0.05), (0.165 * s, 0.79, 0.07), (0.275 * s, 0.90, 0.04)], [0.042, 0.021, 0.017]), 0.01).add(ball((0.285 * s, 0.915, 0.036), 0.032), 0.02).mesh(f, 0.007, 900), ell((0.30 * s, 0.937, 0.03), 0.050, bulb, None, 20)], (0.13, 0.65, 0.05))
    # A pressure suit: rubber ribs at the neck, a glowing ring and hoses
    b = trunk(0.95)
    b.add(ball((0, 0.79, 0.02), (0.105, 0.075, 0.045)), 0.03)
    j = b.mesh(suit(0.52), 0.010, 3200)
    dye(j, flip(lambda x, y, z: np.maximum(0.125 - x + 0.35 * (0.8 - y), y - 0.835)), piping(0.52), b)
    dye(j, flip(lambda x, y, z: np.maximum(0.55 - y, y - 0.612)), dark(), b)
    mt = M('zib metal', 0xDDE6F2, 0.22, 0.7)
    ribs = [torus((0, 0.945 + 0.021 * k, 0.146), 0.098 - 0.004 * k, 0.014, M('CLOTH rubber', 0x2A2F3A, 0.5), None, 30, 8) for k in range(3)]
    ringy = [lathe(curvy([(0.128, -0.012), (0.172, 0.004), (0.182, 0.022), (0.168, 0.034), (0.128, 0.022)], 3), mt, 'y', 40, (0, 0.905, 0.145), rot(6, 0, 0), deg=60), torus((0, 0.936, 0.142), 0.163, 0.0085, M('zib ring', 0x54F0C4, 0.3, 0, 4), rot(6, 0, 0), 36, 8)]
    z = float(front(b, [(0, 0.79)], 0)[0][2])
    unit = [box((0, 0.79, z - 0.006), (0.064, 0.042, 0.018), mt, 0.014, None, 4)] + [ell((x, 0.80, z - 0.026), (0.012, 0.012, 0.006), M(f'zib lamp {k}', k, 0.3, 0, 4), None, 12) for x, k in ((-0.034, 0xFF5AD0), (0, 0xFFC93C), (0.034, 0x54F0C4))] + [box((0, 0.768, z - 0.024), (0.042, 0.006, 0.004), dark(), 0.003)]
    hose = both(lambda s: cord(b, [(0.062 * s, 0.775, z), (0.12 * s, 0.735, 0.03), (0.19 * s, 0.74, 0.14), (0.15 * s, 0.79, 0.30)], 0.014, M('CLOTH rubber', 0x2A2F3A, 0.5), 0.008))
    group(f'{n}.torso', [j] + ribs + ringy + unit + hose + boots(mt), (0, 0.5, 0.2))
    gloves(n, 0xE6EDF6, band=mt, sleeve_=suit(0.52), fingers=3)


def lottie():
    n, f = 'lottie', skin('lottie', 0xF9A3C0, 0.42)
    h = Clay()
    h.add(ball((0, 0.335, 0.02), (0.355, 0.245, 0.29)))
    h.add(ball((0, 0.245, -0.09), (0.315, 0.150, 0.235)), 0.12)
    h.add(limb([(0, 0.17, 0.05), (0, -0.06, 0.02)], [0.12, 0.085]), 0.09)
    h.both(lambda s: ball((0.215 * s, 0.225, -0.14), (0.085, 0.070, 0.085)), 0.07)
    # A low crest down the middle
    h.add(limb([(0, 0.565, -0.10), (0, 0.605, 0.05), (0, 0.56, 0.20), (0, 0.44, 0.31)], [0.012, 0.032, 0.036, 0.014], 0.5, (1, 0, 0)), 0.05)
    e = Eyes(0.212, 0.365, -0.150, 0.088, 26, (0.84, 0.95, 0.86), lid=1.0, slant=0.04).set(h)
    o = h.mesh(f, 0.0078, 9500)
    dye(o, throat(0.185, -0.02, 0.055), skin('lottie pale', 0xFFDCE4, 0.42), h)
    fk = [(0.10, 0.52, -0.13, 0.014), (0.16, 0.535, -0.06, 0.019), (0.055, 0.565, -0.055, 0.013), (0.225, 0.50, 0.02, 0.016), (0.13, 0.57, 0.04, 0.022), (0.20, 0.53, 0.11, 0.018)]
    sp = settle(h, [q[:3] for q in fk])
    dye(o, flip(lambda x, y, z: np.minimum.reduce([np.sqrt((x - a[0]) ** 2 + (y - a[1]) ** 2 + (z - a[2]) ** 2) - q[3] for a, q in zip(sp, fk)])), skin('lottie freckle', 0xE8709B, 0.42), h)
    cheek = []
    for s in (-1, 1):
        g = [(0.262 * s + 0.040 * math.cos(a) * k, 0.262 + 0.024 * math.sin(a) * k) for k in (0.001, 0.5, 1) for a in [TAU * i / 20 for i in range(21)]]
        p = front(h, g, 0.0028); m_ = mk([tuple(map(float, q)) for q in p], [(i * 21 + j, i * 21 + j + 1, (i + 1) * 21 + j + 1, (i + 1) * 21 + j) for i in range(2) for j in range(20)], skin('lottie blush', 0xF4608F, 0.6)); fix_open(m_); cheek.append(m_)
    mouths(h, 0.150, 0.222, 0.042, 0x9A2F58, 0.0095, 0.085, teeth=0, wide=0.72)
    brows(h, [(0.155, 0.480), (0.205, 0.494), (0.262, 0.472)], [0.006, 0.010, 0.004], skin('lottie brow', 0xC9457A, 0.6), 0.003)
    ln = M('mouth 9A2F58', 0x9A2F58, 0.7)
    nos = [ell(tuple(map(float, front(h, [(0.022 * s, 0.302)], -0.001)[0])), (0.008, 0.006, 0.005), ln, None, 10) for s in (-1, 1)]
    c0 = V(tuple(map(float, settle(h, [(-0.165, 0.585, -0.110)], 0.018)[0])))
    up = V(tuple(map(float, h.grad(A(*c0)[None])[0]))); sd = up.cross(V((0, 0, 1))).normalized(); fw = sd.cross(up)
    satin, bow = suit(0.6), []
    for s in (-1, 1):
        at = lambda x, y, z: c0 + sd * x * s + up * z - fw * y
        # A loop runs out, over and back to the knot, and a tail hangs below it
        bow.append(ribbon([at(0, 0.004, 0.012), at(0.040, 0.034, 0.034), at(0.092, 0.036, 0.044), at(0.116, 0.004, 0.044), at(0.092, -0.026, 0.040), at(0.040, -0.022, 0.030), at(0, -0.002, 0.012)],
                          up + fw * 0.2 + sd * 0.3 * s, [0.014, 0.030, 0.046, 0.050, 0.046, 0.030, 0.014], satin, 0.010, 0.003, 7))
        bow.append(ribbon([at(0.004, 0.006, 0.010), at(0.030, 0.040, 0.004), at(0.052, 0.078, -0.008), at(0.060, 0.092, -0.014)], sd * s + fw * 0.6, [0.010, 0.020, 0.024, 0.003], satin, 0.008, 0.003))
    bow.append(Clay().add(ball(c0 + up * 0.014, (0.021, 0.026, 0.024)), 0.004).mesh(satin, 0.005, 400))
    head(n, [o] + bow + nos + cheek + e.balls(0x4A1F4A, 0.74, 0.62, 1.1, glint=1.25) + e.lashes(0.085, 0.4), e.shut(f))
    g1, g2 = skin('lottie gill', 0xE23C78, 0.5), skin('lottie frill', 0xFF7FB0, 0.55)
    def gills(s):
        out = []
        for a, ln_, w in ((52, 0.30, 1.0), (16, 0.35, 1.1), (-20, 0.28, 0.95)):
            d = V((math.cos(math.radians(a)) * s, math.sin(math.radians(a)), 0.38)).normalized()
            b_ = V((0.275 * s, 0.35 + 0.0022 * a, 0.10))
            at = lambda t: b_ + d * ln_ * t + V((0, 0.085 * t * t, 0.05 * t))
            c = Clay().add(limb([at(t) for t in (0, 0.35, 0.7, 1)], [0.045, 0.036, 0.026, 0.010]), 0.02)
            out.append(c.mesh(g1, 0.0085, 420))
            side = d.cross(V((0, 0, 1))).normalized()
            for t in [0.24 + 0.095 * i for i in range(9)]:
                l = 0.092 * w * math.sin(math.pi * (0.22 + 0.72 * t)) ** 0.8
                for u in (-1, 1):
                    k = side * u
                    out.append(tube([at(t), at(t) + k * l * 0.55 + d * l * 0.18, at(t) + k * l + d * l * 0.62 + V((0, 0, 0.012))], [0.017, 0.0155, 0.004], g2, 7, 2, flat=0.6))
        return out
    pair(n, gills, (0.29, 0.36, 0.09))
    t = Clay().add(limb([(0, 0, 0), (0, 0.02, 0.2), (0.03, 0.12, 0.4), (0.02, 0.30, 0.52)], [0.08, 0.072, 0.05, 0.015]), 0.02)
    fn = slab([(0, 0.02), (0.12, 0.13), (0.3, 0.21), (0.46, 0.37), (0.57, 0.46), (0.54, 0.24), (0.42, 0.05), (0.25, -0.05), (0.1, -0.06)], 0.026, 0.012, (0.012, 0.02, 0.0), rot(0, -90, 0))
    group(f'{n}.tail', [t.mesh(f, 0.010, 900), Clay().add(fn).mesh(g2, 0.008, 1100)], (0, 0, 0), (0, 0.6, 0.38))
    # A hoodie, hood down, with drawstrings
    b = trunk(1.0, 1.03)
    j = b.mesh(suit(0.8), 0.010, 3000)
    hood = Clay().add(ring((0, 0.925, 0.165), 0.125, 0.042, rot(-10, 0, 0), 1.0, 1.05), 0.02)
    hood.add(limb([(-0.10, 0.915, 0.27), (0, 0.885, 0.325), (0.10, 0.915, 0.27)], [0.052, 0.074, 0.052]), 0.05)
    hd = hood.mesh(suit(0.8), 0.009, 1700)
    dye(hd, lambda p: np.hypot(p[:, 0], p[:, 2] - 0.160) - 0.118, piping(), hood)
    stri = both(lambda s: line(b, [(0.038 * s, 0.885), (0.044 * s, 0.82), (0.040 * s, 0.755)], 0.0075, piping(), 0.002, 1, 4)) + [ell(tuple(map(float, front(b, [(0.040 * s, 0.75)], 0.004)[0])), (0.010, 0.014, 0.010), chrome(), None, 10) for s in (-1, 1)]
    star = decal_star(b, (0.105, 0.80), 0.036, piping())
    group(f'{n}.torso', [j, hd] + stri + star + boots(M('CLOTH lottie shoe', 0xFFF1F5, 0.6), M('sole', 0xEDEDED, 0.7)), (0, 0.5, 0.2))
    bare(n, f, 4, 0.98, sleeve_=(suit(0.8), 0.95))


def decal_star(clay, c, r, m, n=5, k=0.46):
    """A star sewn on the chest."""
    rim = [(c[0] + r * (1 if i % 2 == 0 else k) * math.sin(math.pi * i / n), c[1] + r * (1 if i % 2 == 0 else k) * math.cos(math.pi * i / n)) for i in range(2 * n)]
    pts_ = [c]
    for q in (0.5, 1):
        pts_ += [(c[0] + (x - c[0]) * q, c[1] + (y - c[1]) * q) for x, y in rim]
    p, N = front(clay, pts_, 0.0045), 2 * n
    o = mk([tuple(map(float, q)) for q in p], [(0, 1 + i, 1 + (i + 1) % N) for i in range(N)] + [(1 + i, 1 + N + i, 1 + N + (i + 1) % N, 1 + (i + 1) % N) for i in range(N)], m)
    fix_open(o)
    return [o]


def finley():
    n, f = 'finley', skin('finley', 0x3F7FB0, 0.3)
    pale = skin('finley pale', 0xF1F7FA, 0.32)
    h = Clay()
    h.add(ball((0, 0.36, 0.05), (0.300, 0.255, 0.30)))
    h.add(limb([(0, 0.375, -0.10), (0, 0.365, -0.30), (0, 0.355, -0.43)], [0.200, 0.150, 0.070]), 0.10)
    h.add(ball((0, 0.175, -0.13), (0.205, 0.085, 0.205)), 0.05)
    h.add(limb([(0, 0.18, 0.06), (0, -0.06, 0.02)], [0.165, 0.092]), 0.10)
    h.add(slab([(-0.15, -0.08), (-0.06, 0.10), (0.03, 0.23), (0.13, 0.30), (0.115, 0.17), (0.155, -0.08)], 0.052, 0.024, (0, 0.60, 0.08), rot(0, -90, 0)), 0.045)
    for k in range(3):
        h.cuts(lambda s: limb([(0.31 * s, 0.35 - 0.01 * k, 0.09 + 0.05 * k), (0.30 * s, 0.285, 0.075 + 0.05 * k), (0.26 * s, 0.215, 0.085 + 0.05 * k)], [0.004, 0.011, 0.004]), 0.012)
    # The grin is a real opening
    lips = Clay(); lips.ops = list(h.ops); lips.lo, lips.hi = h.lo, h.hi
    lip = front(h, [(0.200 * u, 0.212 + 0.062 * abs(u) ** 2.2) for u in np.linspace(-1, 1, 13)], 0)
    inn = [V((-float(q[0]) * 0.9, 0, 0.02 - float(q[2]))).normalized() for q in lip]
    lip = [V(tuple(map(float, q))) for q in lip]
    gape = limb([q + i * 0.012 for q, i in zip(lip, inn)], [0.008] + [0.040 * (1 - abs(u) ** 3) ** 0.5 + 0.004 for u in np.linspace(-1, 1, 13)[1:-1]] + [0.008], sub=3)
    h.cut(gape, 0.010)
    e = Eyes(0.178, 0.425, -0.140, 0.096, 26, (0.82, 0.86, 0.72), lid=0.66, mood=0.24, slant=0.12).set(h)
    o = h.mesh(f, 0.0078, 11000)
    dye(o, flip(lambda x, y, z: y - (0.298 - 0.05 * step(-0.1, 0.25, z) + 0.035 * step(-0.2, -0.40, z))), pale, h)
    dye(o, lambda p: np.maximum(lips(p) + 0.007, gape(p) - 0.012), M('maw', 0x4A0E1A, 0.55), h)
    tooth, tt = M('tooth', 0xFFFBF2, 0.2), []
    def row(n_, off, deep, y, l, w, up):
        for i in range(n_):
            t_ = (i + off) / 12 * 10 + 1
            j = min(int(t_), 11); k = t_ - j
            c, inw = lip[j].lerp(lip[j + 1], k), inn[j].lerp(inn[j + 1], k).normalized()
            g = 0.55 + 0.45 * math.sqrt(max(0, 1 - ((t_ - 6) / 6) ** 2))
            c = c + inw * deep + V((0, y * g, 0))
            tt.append(tube([c - V((0, up * 0.014, 0)), c + V((0, up * l * 0.35 * g, 0)), c + V((0, up * l * g, 0))], [w * g, w * 0.8 * g, 0.001], tooth, 8, 2, flat=0.75))
    row(12, 0.5, 0.020, 0.036, 0.046, 0.0165, -1)
    row(11, 1.0, 0.030, -0.036, 0.032, 0.0135, 1)
    brows(h, [(0.085, 0.512), (0.150, 0.548), (0.235, 0.545)], [0.010, 0.016, 0.004], skin('finley dark', 0x1D4668, 0.5), 0.004)
    nos = both(lambda s: ell(tuple(map(float, front(h, [(0.045 * s, 0.400)], -0.001)[0])), (0.012, 0.006, 0.008), skin('finley dark', 0x1D4668, 0.5), rot(0, 0, 25 * s), 10))
    head(n, [o] + tt + nos + e.balls(0x18B8CC, 0.62, 0.46), e.shut(f))
    t = Clay().add(limb([(0, 0, 0), (0, 0.03, 0.18), (0, 0.1, 0.36)], [0.1, 0.075, 0.045]), 0.02)
    t.add(slab([(0.26, 0.05), (0.37, 0.24), (0.50, 0.45), (0.56, 0.44), (0.48, 0.20), (0.45, 0.08), (0.53, -0.07), (0.50, -0.13), (0.38, -0.03)], 0.045, 0.02, (0, 0.02, 0), rot(0, -90, 0)), 0.05)
    group(f'{n}.tail', [t.mesh(f, 0.009, 1800)], (0, 0, 0), (0, 0.6, 0.38))
    # A wetsuit with panels, and a whistle on a cord
    b = trunk(1.06)
    j = b.mesh(suit(0.52), 0.010, 3800)
    dye(j, flip(lambda x, y, z: np.maximum(0.118 + 0.55 * np.abs(y - 0.74) - x, z - 0.4)), M('CLOTH neoprene', 0x1B222C, 0.6), b)
    dye(j, flip(lambda x, y, z: np.abs(x - 0.108 - 0.55 * np.abs(y - 0.74)) - 0.010), piping(0.52), b)
    nk = Clay().add(ring((0, 0.952, 0.147), 0.092, 0.018, rot(4, 0, 0), 2.0), 0.01).mesh(M('CLOTH neoprene', 0x1B222C, 0.6), 0.008, 700)
    neckl = [cord(b, [(0.095 * s, 0.93, 0.08), (0.07 * s, 0.88, 0.02), (0.012 * s, 0.815, 0.02)], 0.006, piping(), 0.002) for s in (-1, 1)]
    wp = V(tuple(map(float, front(b, [(0, 0.795)], 0.010)[0])))
    wh = [tube([wp + V((-0.012, 0, 0)), wp + V((0.012, 0, 0))], 0.018, M('whistle', 0xFFC93C, 0.25), 14, 1), box(wp + V((0.022, 0.010, 0)), (0.022, 0.0075, 0.009), M('whistle', 0xFFC93C, 0.25), 0.004)]
    group(f'{n}.torso', [j, nk] + neckl + wh + boots(M('CLOTH neoprene', 0x1B222C, 0.6)), (0, 0.5, 0.2))
    bare(n, f, 4, 1.02, sleeve_=(suit(0.52), 0.95))


def trixie():
    n, f = 'trixie', skin('trixie', 0x8A63DA, 0.5)
    pale, hn = skin('trixie pale', 0xDCCBFF, 0.5), M('horn', 0xFFEFD0, 0.35)
    h = Clay()
    h.add(ball((0, 0.365, 0.02), (0.275, 0.235, 0.255)))
    h.add(limb([(0, 0.285, -0.10), (0, 0.27, -0.27), (0, 0.262, -0.355)], [0.170, 0.128, 0.085]), 0.09)
    h.both(lambda s: ball((0.17 * s, 0.245, -0.05), (0.13, 0.10, 0.145)), 0.07)
    h.add(ball((0, 0.170, -0.20), (0.115, 0.065, 0.13)), 0.07)
    h.add(limb([(0, 0.16, 0.05), (0, -0.06, 0.02)], [0.12, 0.088]), 0.08)
    h.both(lambda s: ball((0.115 * s, 0.53, -0.125), (0.075, 0.06, 0.075)), 0.05)
    h.add(ball((0, 0.385, -0.325), (0.055, 0.035, 0.05)), 0.04)
    e = Eyes(0.158, 0.395, -0.120, 0.104, 22, (0.82, 0.90, 0.74), lid=0.92, mood=0.06, slant=0.10).set(h)
    o = h.mesh(f, 0.0076, 10500)
    dye(o, throat(0.195, -0.05, 0.035), pale, h)
    shade(o, lambda x, y, z: blend((1.06, 1.04, 1.02), (0.74, 0.70, 0.86), step(0.5, 0.65, y) * 0.8))
    # The frill: a dished shield with scallops, each tipped with a spike
    q = rot(-22, 0, 0)
    pv = V((0, 0.36, 0.15))
    pts_ = [(math.cos(a) * 0.455 * (1 + 0.045 * math.cos(9 * (a + 0.31))), math.sin(a) * 0.455 * (1 + 0.045 * math.cos(9 * (a + 0.31)))) for a in [math.radians(-14 + 208 * k / 54) for k in range(55)]]
    fr = Clay().add(slab(pts_, 0.062, 0.028, pv, q))
    fr.cut(ball(pv + q @ V((0, 0.02, -0.30)), (0.40, 0.385, 0.29), q), 0.03)
    fr.add(ball(pv + q @ V((0, 0, -0.02)), (0.24, 0.22, 0.08), q), 0.06)
    fm = fr.mesh(skin('trixie frill', 0x6C45C2, 0.5), 0.0085, 3800)
    Q, PV = npq(q), A(*pv)
    def rim(p):
        v = (p - PV) @ Q
        a = np.arctan2(v[:, 1], v[:, 0])
        return np.maximum(np.hypot(v[:, 0], v[:, 1]) - 0.345 * (1 + 0.05 * np.cos(9 * (a + 0.31))), v[:, 2] - 0.018)
    dye(fm, rim, skin('trixie frill in', 0xF78FBE, 0.5), fr)
    spikes = []
    for k in range(9):
        a = math.radians(-4 + 188 * k / 8)
        d = V((math.cos(a), math.sin(a), 0))
        l = 0.115 if k % 2 == 0 else 0.09
        spikes.append(tube([pv + q @ (d * 0.435), pv + q @ (d * (0.435 + l * 0.5) + V((0, 0, -0.006))), pv + q @ (d * (0.435 + l) + V((0, 0, -0.022)))], [0.040, 0.028, 0.002], hn, 12, 3))
    band = lambda p, q_, c: mixc((1, 1, 1), (0.80, 0.66, 0.52), 0.55 * smooth(0.5, 1.0, math.sin(p.y * 150 + p.z * 90)))
    horns = both(lambda s: tint(tube([(0.115 * s, 0.545, -0.150), (0.140 * s, 0.68, -0.215), (0.165 * s, 0.80, -0.250), (0.170 * s, 0.90, -0.330)], [0.056, 0.044, 0.030, 0.002], hn, 18, 7), band)) + [tint(tube([(0, 0.395, -0.340), (0, 0.455, -0.380), (0, 0.525, -0.395)], [0.040, 0.029, 0.002], hn, 16, 6), band)]
    beak = Clay().add(ball((0, 0.290, -0.395), (0.082, 0.052, 0.068))).add(limb([(0, 0.290, -0.425), (0, 0.252, -0.462), (0, 0.212, -0.452)], [0.045, 0.032, 0.008]), 0.03)
    beak.cuts(lambda s: ball((0.030 * s, 0.312, -0.455), (0.010, 0.008, 0.014)), 0.006)
    mouths(h, 0.128, 0.198, 0.048, 0x36206A, 0.0095, 0.080, teeth=0.2)
    brows(h, [(0.080, 0.512), (0.150, 0.530), (0.228, 0.500)], [0.008, 0.014, 0.004], skin('trixie dark', 0x4A2E92, 0.6), 0.004)
    head(n, [o, fm, beak.mesh(hn, 0.006, 900)] + spikes + horns + e.balls(0x22B98C) + e.lashes(0.10, 0.42), e.shut(f))
    t = Clay().add(limb([(0, 0, 0), (0, 0.0, 0.2), (0.04, 0.06, 0.4), (0.03, 0.18, 0.55)], [0.12, 0.09, 0.055, 0.006]), 0.02)
    sp = [tube([(0.02 * k, 0.095 - 0.012 * k + 0.02 * k * k, 0.06 + 0.12 * k), (0.02 * k, 0.13 - 0.010 * k + 0.02 * k * k, 0.085 + 0.12 * k), (0.02 * k, 0.155 - 0.008 * k + 0.02 * k * k, 0.12 + 0.12 * k)], [0.030, 0.02, 0.002], hn, 10, 2) for k in range(4)]
    group(f'{n}.tail', [t.mesh(f, 0.010, 1300)] + sp, (0, 0, 0), (0, 0.58, 0.38))
    # A varsity jacket: pale sleeves, ribbed collar with stripes, and her letter
    b = trunk(1.08)
    j = b.mesh(suit(0.75), 0.010, 3000)
    dye(j, flip(lambda x, y, z: 0.150 - x - 0.35 * np.clip(0.86 - y, 0, 1) + 10 * (y < 0.70)), M('CLOTH cream', 0xFFF6E6, 0.8), b)
    rib = Clay().add(ring((0, 0.945, 0.147), 0.108, 0.026, rot(8, 0, 0), 1.3), 0.01)
    rb = rib.mesh(piping(), 0.008, 1200)
    dye(rb, lambda p: np.abs(p[:, 1] - 0.945 + 0.14 * (p[:, 2] - 0.147)) - 0.0065, M('CLOTH cream', 0xFFF6E6, 0.8), rib)
    tee = letter(b, [[(-0.032, 0.034), (0.032, 0.034), (0.032, 0.014), (-0.032, 0.014)], [(-0.011, 0.016), (0.011, 0.016), (0.011, -0.036), (-0.011, -0.036)]], (0.092, 0.80), M('CLOTH cream', 0xFFF6E6, 0.8), piping())
    snaps = [ell(tuple(map(float, front(b, [(0, y)], 0.002)[0])), (0.011, 0.011, 0.007), piping(0.4), None, 12) for y in (0.86, 0.80, 0.74, 0.68)]
    group(f'{n}.torso', [j, rb] + tee + snaps + boots(M('CLOTH trainer', 0xFFFFFF, 0.6)), (0, 0.5, 0.2))
    bare(n, f, 3, 1.05, sleeve_=(M('CLOTH cream', 0xFFF6E6, 0.8), 1.0))


def letter(clay, quads, c, m, back=None):
    """Block letters sewn on, each stroke a quad about c; `back` adds a border."""
    out = []
    for grow, mat, lift in ((0.007, back, 0.003), (0, m, 0.006)):
        if not mat:
            continue
        for q in quads:
            xs, ys = [x for x, _ in q], [y for _, y in q]
            x0, x1, y0, y1 = min(xs) - grow, max(xs) + grow, min(ys) - grow, max(ys) + grow
            g = [(c[0] + x0 + (x1 - x0) * i / 4, c[1] + y0 + (y1 - y0) * j / 4) for j in range(5) for i in range(5)]
            p = front(clay, g, lift)
            o = mk([tuple(map(float, v)) for v in p], [(j * 5 + i, j * 5 + i + 1, j * 5 + i + 6, j * 5 + i + 5) for j in range(4) for i in range(4)], mat)
            fix_open(o); out.append(o)
    return out


def cog():
    n = 'cog'
    sh, dk = M('cog shell', 0xC3D0DB, 0.26, 0.55), M('cog dark', 0x2E3742, 0.4, 0.5)
    b = Clay().add(block((0, 0.345, 0.01), (0.315, 0.245, 0.275), 0.105))
    b.add(block((0, 0.35, -0.235), (0.285, 0.205, 0.055), 0.05), 0.03)
    b.cut(block((0, 0.36, -0.305), (0.238, 0.155, 0.055), 0.05), 0.012)
    # Panel gaps round the back and over the top
    b.cut(slab([(-0.5, -0.004), (0.5, -0.004), (0.5, 0.004), (-0.5, 0.004)], 1.2, 0.002, (0, 0.345, 0.075), rot(90, 0, 0)), 0.006)
    o = b.mesh(sh, 0.0075, 6500)
    dye(o, lambda p: np.maximum.reduce([np.abs(p[:, 0]) - 0.232, np.abs(p[:, 1] - 0.36) - 0.150, p[:, 2] + 0.262]), dk, b)
    g, g2, scr_ = M('cog led', 0x35E4FF, 0.3, 0, 5), M('cog bulb', 0xFF7A1C, 0.3, 0, 6), M('EYE screen', 0x070C14, 0.05)
    scr = Clay().add(block((0, 0.36, -0.235), (0.240, 0.157, 0.040), 0.038)).warp(on(lambda x, y, z: 0.026 * np.clip(1 - (x / 0.26) ** 2, 0, 1) * np.clip(1 - ((y - 0.36) / 0.17) ** 2, 0, 1) * (z < -0.2)))
    sc = scr.mesh(scr_, 0.010, 1600)
    F = lambda xy, l=0.002: front(scr, xy, l)
    def pill(c, a, b_, m=g, l=0.003):
        xy = [(c[0] + a * k * math.copysign(abs(math.cos(t)) ** 0.75, math.cos(t)), c[1] + b_ * k * math.copysign(abs(math.sin(t)) ** 0.75, math.sin(t))) for k in (0.001, 0.5, 1) for t in [TAU * i / 24 for i in range(25)]]
        p = F(xy, l); o_ = mk([tuple(map(float, q)) for q in p], [(i * 25 + j, i * 25 + j + 1, (i + 1) * 25 + j + 1, (i + 1) * 25 + j) for i in range(2) for j in range(24)], m); fix_open(o_); return o_
    for s, k in ((-1, 'iris_l'), (1, 'iris_r')):
        c = V(tuple(map(float, F([(0.100 * s, 0.385)])[0])))
        rig(k, [pill((0.100 * s, 0.385), 0.040, 0.060)], c + V((0, 0, 0.09)))
        RIG[k][0].append(pill((0.100 * s + 0.014, 0.412), 0.010, 0.013, M('EYE glint', 0xFFFFFF, 0.1, 0, 1.5), 0.0055))
    ln = lambda xy, r=0.0085: line(scr, xy, r, g, 0.002, 0.5, 4)
    rig('brows', both(lambda s: ln([(0.100 * s - 0.045, 0.476), (0.100 * s, 0.488), (0.100 * s + 0.045, 0.476)], 0.007)))
    rig('calm', [ln([(-0.050, 0.290), (-0.025, 0.274), (0, 0.269), (0.025, 0.274), (0.050, 0.290)])])
    tp, bt = lambda u: 0.302 + 0.006 * u * u, lambda u: 0.302 + 0.006 * u * u - 0.060 * math.sqrt(max(0, 1 - u * u))
    rig('happy', [sheet(scr, 0.068, tp, bt, g, 0.003, 18, 5)])
    rig('ow', [line(scr, [(0.030 * math.cos(TAU * i / 16), 0.278 + 0.032 * math.sin(TAU * i / 16)) for i in range(17)], 0.0085, g, 0.002, 0.5, 2)])
    bez = cord(b, [(x, y, -0.33) for x, y in [(0.243 * math.copysign(abs(math.cos(t)) ** 0.42, math.cos(t)), 0.36 + 0.160 * math.copysign(abs(math.sin(t)) ** 0.42, math.sin(t))) for t in [TAU * i / 40 for i in range(41)]]], 0.0115, M('CLOTH rubber', 0x20262E, 0.5), 0.0, 8, fine=1)
    dial = both(lambda s: [lathe(curvy([(0.001, 0.105), (0.050, 0.104), (0.060, 0.092), (0.062, 0.070)], 2) + curvy([(0.092, 0.066), (0.104, 0.054), (0.106, 0.030), (0.100, -0.03)], 2), trim(), 'x', 32, (0.300 * s, 0.355, 0.02), None if s > 0 else rot(0, 180, 0)),
                             torus((0.385 * s, 0.355, 0.02), 0.075, 0.007, dk, rot(0, 0, 90), 28, 6)])
    bolts = [lathe([(0.001, 0.010), (0.011, 0.009), (0.013, 0.0), (0.013, -0.01)], chrome(), 'z', 12, V(tuple(map(float, front(b, [(x * 0.262, y)], 0)[0]))), rot(0, 180, 0)) for x in (-1, 1) for y in (0.180, 0.520)]
    grill = [box((k * 0.030, 0.168, float(front(b, [(k * 0.030, 0.168)], 0)[0][2])), (0.0075, 0.016, 0.008), dk, 0.005) for k in range(-3, 4)]
    neck = [torus((0, -0.045 + 0.034 * k, 0.012), 0.082, 0.022, M('CLOTH rubber', 0x20262E, 0.5), None, 26, 10, 0.95) for k in range(5)]
    cap = [lathe(curvy([(0.001, 0.052), (0.06, 0.050), (0.085, 0.034), (0.095, 0.0), (0.105, -0.02)], 3), dk, 'y', 28, (0, 0.590, 0.02))]
    lid = both(lambda s: ln([(0.100 * s - 0.040, 0.380), (0.100 * s, 0.372), (0.100 * s + 0.040, 0.380)], 0.009)) + [pill((0.100 * s, 0.388), 0.050, 0.072, scr_, 0.0065) for s in (-1, 1)]
    for x in lid[:2]:
        deform(x, lambda p: p + V((0, 0, -0.0075)))
    head(n, [o, sc, bez] + dial + bolts + grill + neck + cap, lid)
    group(f'{n}.ear_l', [tube([(0, -0.01, 0), (0, 0.03, 0)], 0.024, dk, 14, 1), tube([(0, 0, 0), (0, 0.1, 0.0), (0, 0.2, 0)], [0.014, 0.010, 0.008], chrome(), 10), ell((0, 0.235, 0), 0.046, g2, None, 20), torus((0, 0.192, 0), 0.024, 0.009, chrome(), None, 16, 8)], (0, 0, 0), (0, 0.64, 0.02))
    # A steel barrel of a chest in the kart's paint, with a gauge
    c = Clay().add(ball((0, 0.58, 0.2), (0.2, 0.15, 0.18)), 0.03).add(block((0, 0.775, 0.16), (0.200, 0.125, 0.150), 0.085), 0.05)
    c.both(lambda s: ball((0.190 * s, 0.862, 0.140), 0.080), 0.012)
    c.both(lambda s: limb([(0.1 * s, 0.55, 0.12), (0.165 * s, 0.6, -0.16), (0.14 * s, 0.45, -0.42)], [0.11, 0.088, 0.066]), 0.02)
    j = c.mesh(M('PAINT shell', 0xF2541B, 0.3), 0.0095, 3400)
    dye(j, flip(lambda x, y, z: np.maximum(np.abs(y - 0.655) - 0.024, z - 0.5)), dk, c)
    dye(j, flip(lambda x, y, z: np.sqrt((x - 0.19) ** 2 + (y - 0.862) ** 2 + (z - 0.14) ** 2) - 0.088), sh, c)
    z = float(front(c, [(0, 0.79)], 0)[0][2])
    gauge = [lathe(curvy([(0.001, -0.004), (0.050, -0.004), (0.056, -0.016), (0.066, -0.014), (0.070, 0.01)], 2), chrome(), 'z', 32, (0, 0.79, z)), lathe([(0.001, -0.008), (0.051, -0.008), (0.051, 0.0)], M('EYE dial', 0xF7F4E8, 0.15), 'z', 32, (0, 0.79, z)),
             tube([(0, 0.79, z - 0.012), (0.026, 0.815, z - 0.012)], [0.005, 0.002], M('dial needle', 0xE3202B, 0.4), 6, 1), ell((0, 0.79, z - 0.012), 0.007, dk, None, 10)]
    gauge += [box(V((0, 0.79, z - 0.010)) + rot(0, 0, a) @ V((0, 0.041, 0)), (0.0022, 0.0055, 0.0015), dk, 0, rot(0, 0, a)) for a in range(-120, 121, 40)]
    group(f'{n}.torso', [j] + gauge + boots(dk), (0, 0.5, 0.2))
    # Arms of jointed tube
    rb = M('CLOTH rubber', 0x20262E, 0.5)
    group(f'{n}.arm', [ell((0, 0, 0), 0.066, sh, None, 20)] + [torus((0, 0, -0.045 - 0.028 * k), 0.046, 0.017, rb, rot(90, 0, 0), 20, 8) for k in range(6)], (0, 0, 0))
    fore = [ell((0, 0, 0), 0.062, sh, None, 20), lathe(curvy([(0.040, -0.03), (0.056, -0.05), (0.062, -0.12), (0.058, -0.15), (0.040, -0.156)], 3), M('PAINT shell', 0xF2541B, 0.3), 'z', 24)]
    fs, _ = fist(sh, 3, 1.05)
    hands(n, fore, fs + [cuff(dk, -0.158, 0.047, 0.010, 1.4)])


CAST = dict(fennick=(fennick, 0xC2541B, 0xFFD37A), cog=(cog, 0x1697C9, 0xFF8A1F), zib=(zib, 0xE5348B, 0x54F0C4),
            lottie=(lottie, 0x16B3A6, 0xFFB3CF), finley=(finley, 0x0E6FB8, 0xF2F6FA), trixie=(trixie, 0xF06A9B, 0xB9F04A))


def livery(p, t):
    for m in bpy.data.materials:
        c = p if m.name.startswith('PAINT') else t if m.name.startswith('TRIM') else None
        if c is not None:
            mx = next(n for n in m.node_tree.nodes if n.type == 'MIX')
            [i for i in mx.inputs if i.type == 'RGBA'][0].default_value = (*lin(c), 1)


def pose(n):
    """Preview: head on the shoulders, hands on an imaginary wheel."""
    D = bpy.data.objects
    for o in D:
        k = o.name.split('.')[-1]
        if k in ('head', 'glass', 'jaw', 'brows', 'calm', 'happy', 'ow', 'iris_l', 'iris_r', 'iris_m', 'ear_l', 'ear_r'):
            o.location += C @ V((0, 0.955, 0.14))
        if k == 'lids':
            o.location += C @ V((0, 0.955, 0.14))
        # Only one mouth at a time, and eyes open
        o.hide_render = k in ('lids', 'happy', 'ow')
    for s in (-1, 1):
        sh, hand = V((0.2 * s, 0.865, 0.13)), V((0.158 * s, 0.75, -0.21))
        a, b, to = 0.21, 0.232, hand - sh
        d = min(to.length, a + b - 0.002); u = to.normalized()
        x = (a * a - b * b + d * d) / (2 * d)
        el = V((s * 0.8, -1, 0.2)); el = (el - u * el.dot(u)).normalized()
        j = sh + u * x + el * math.sqrt(max(0, a * a - x * x))
        for part, p, q in (('arm', sh, j), ('hand_l' if s < 0 else 'hand', j, sh + u * d)):
            o = D[f'{n}.{part}']
            if part == 'arm' and s > 0:
                o = copy(o)
            f = (q - p).normalized(); r = f.cross(V((0, 1, 0))).normalized(); up = r.cross(f)
            m = C @ Matrix((r, up, -f)).transposed() @ Ci
            o.matrix_world = Matrix.Translation(C @ p) @ m.to_4x4()


if __name__ == '__main__':
    a = sys.argv[sys.argv.index('--') + 1:]
    n = a[0]
    reset()
    import mascots
    fn, p, t = {**CAST, **mascots.CAST}[n]
    fn()
    livery(p, t)
    save(n)
    if len(a) > 1:
        pose(n)
        D = bpy.data.objects
        spp = int(a[2]) if len(a) > 2 else 24
        if len(a) > 3:
            # A sheet of views instead: three quarters, front, side, back, and the other faces
            studio((620, 620), (0.75, 1.45, -2.6), (0, 1.22, 0.1), 62, spp, False, 1.1)
            show = lambda on_: [setattr(D[f'{n}.{k}'], 'hide_render', k != on_) for k in ('calm', 'happy', 'ow') if f'{n}.{k}' in D]
            for i, (eye, k) in enumerate((((1.0, 1.5, -2.5), 'calm'), ((0, 1.35, -2.72), 'calm'), ((2.7, 1.4, 0.1), 'calm'), ((-0.8, 1.9, 2.5), 'calm'), ((0.6, 1.3, -2.6), 'happy'), ((-0.6, 1.3, -2.6), 'ow'))):
                show(k)
                if k == 'ow' and f'{n}.lids' in D:
                    D[f'{n}.lids'].hide_render = False
                aim(eye, (0, 1.24, 0.08)); shoot(f'{a[1]}{i}.png')
        else:
            studio((512, 512), (0.75, 1.45, -2.6), (0, 1.36, 0.1), 75, spp, True, 1.1)
            # Fill the frame with the head, whatever its shape
            from bpy_extras.object_utils import world_to_camera_view as seen
            sc = bpy.context.scene; cam = sc.camera; bpy.context.view_layer.update()
            q = [seen(sc, cam, o.matrix_world @ v.co) for o in D if o.name.split('.')[-1] in ('head', 'ear_l', 'ear_r') for v in o.data.vertices]
            x0, x1, y0, y1 = min(p.x for p in q), max(p.x for p in q), min(p.y for p in q), max(p.y for p in q)
            k = min(0.80 / (y1 - y0), 0.95 / (x1 - x0))
            cam.data.lens *= k
            cam.data.shift_x, cam.data.shift_y = ((x0 + x1) / 2 - 0.5) * k, (y1 - 0.5) * k - 0.47
            shoot(a[1])
