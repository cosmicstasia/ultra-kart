"""The twelve racers. Heads are modelled around the neck joint, facing -Z."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *

PINK, INK, CREAM = 0xF08FA8, 0x17131A, 0xFFF1DC


def fur(n, c, r=0.72): return M(f'{n} skin', c, r)


def eyes(x, y, z, r, iris, yaw=16, tall=1.22, lash=None, lid=None, pupil=0.5, brow=None, browtilt=0):
    """A pair of glossy eyes. Returns (eye parts, closed-lid parts)."""
    e, l = [], []
    wh, bk = white(), black()
    ir = M(f'iris {iris:06X}', iris, 0.12)
    for s in (-1, 1):
        q = rot(0, -s * yaw, 0)
        o = V((x * s, y, z))
        at = lambda dx, dy, dz: o + q @ V((dx * s, dy, dz))
        e += [ell(o, (r, r * tall, r * 0.55), wh, q, 24),
              ell(at(-r * 0.06, -r * 0.02, -r * 0.27), (r * 0.72, r * 0.92, r * 0.36), ir, q, 24),
              ell(at(-r * 0.07, 0, -r * 0.40), (r * pupil, r * pupil * 1.3, r * 0.27), bk, q, 20),
              ell(o + q @ V((r * 0.20, r * 0.42, -r * 0.60)), (r * 0.19, r * 0.22, r * 0.09), wh, q, 10),
              ell(o + q @ V((-r * 0.24, -r * 0.34, -r * 0.60)), (r * 0.09, r * 0.11, r * 0.06), wh, q, 8)]
        if lash:
            arc = [at(r * 1.04 * math.cos(a), r * tall * math.sin(a) * 1.03, -r * 0.14 - r * 0.2 * math.sin(a)) for a in (0.15, 0.7, 1.3, 1.9, 2.5, 2.95)]
            e.append(tube(arc, [r * 0.08, r * 0.13, r * 0.14, r * 0.13, r * 0.1, r * 0.03], lash, 8, 3))
        if brow:
            e.append(tube([at(-r * 0.75, r * (1.65 - browtilt), -r * 0.35), at(0.05 * r, r * 1.9, -r * 0.5), at(r * 0.95, r * (1.6 + browtilt), -r * 0.2)],
                          [r * 0.1, r * 0.2, r * 0.07], brow, 10, 4, flat=0.7))
        if lid:
            l.append(ell(o + q @ V((0, 0, -r * 0.03)), (r * 1.07, r * tall * 1.05, r * 0.74), lid, q, 20))
            l.append(tube([at(r * k, -r * 0.18 * (1 - k * k) - r * 0.06, -r * 0.74 * math.sqrt(max(0, 1 - k * k)) - r * 0.03) for k in (-0.95, -0.5, 0, 0.5, 0.95)], r * 0.06, M('lash', INK, 0.6), 6, 3))
    return e, l


def skin_z(h, x, y, lift=0.0):
    """Depth of a head's front surface at (x, y)."""
    hit = h.ray_cast(C @ V((x, y, -2)), C @ V((0, 0, 1)))
    return (Ci @ hit[1]).z - lift if hit[0] else -0.2


def smile(h, w, y, bend, m=None, r=0.011, lift=0.002):
    """A mouth line lying on head h."""
    pts = [(w * k, y + bend * k * k, skin_z(h, w * k, y + bend * k * k, lift)) for k in (-1, -0.75, -0.5, -0.25, 0, 0.25, 0.5, 0.75, 1)]
    return tube(pts, [r * 0.5] + [r] * 7 + [r * 0.5], m or M('mouth', 0x3A1A1E, 0.7), 8, 2)


def fang(h, x, y, m=None, l=0.045, r=0.016):
    z = skin_z(h, x, y, 0.004)
    return tube([(x, y + 0.006, z), (x, y - l * 0.5, z - 0.002), (x, y - l, z + 0.004)], [r, r * 0.75, 0.001], m or white(), 8, 2)


def tuft(c, m, n=3, l=0.17, spread=26, r=0.05, lean=-12):
    return [tube([c, V(c) + rot(lean, 0, (k - (n - 1) / 2) * -spread) @ V((0, l * 0.55, 0.0)),
                  V(c) + rot(lean * 3, 0, (k - (n - 1) / 2) * -spread * 1.5) @ V((0, l, 0))], [r, r * 0.8, 0.004], m, 10, 4) for k in range(n)]


def ear(s, base, tip, w, m, inner, d=0.05, dish=0.55):
    """Pointed ear: a dished, tapering cone with a soft lining."""
    b, t = V((base[0] * s, *base[1:])), V((tip[0] * s, *tip[1:]))
    ax = (t - b).normalized()
    fwd = V((0.25 * s, 0, -1))
    fwd = (fwd - ax * fwd.dot(ax)).normalized()
    side = ax.cross(fwd)
    def shell(k, off, mat, ln):
        vs, n, rows = [], 14, 9
        for i in range(rows + 1):
            u = i / rows
            ww = w * k * (1 - u ** 1.7) * (1 + 0.35 * math.sin(u * math.pi)) + 0.004
            for j in range(n):
                a = TAU * j / n
                f = math.cos(a)
                depth = d * k * (1 - u * 0.75) * (f if f < 0 else f * (1 - dish))
                vs.append(b + ax * (u * (t - b).length * ln) + side * math.sin(a) * ww + fwd * (depth + off * (1 - 0.6 * u)))
        fs = [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(rows) for j in range(n)]
        fs += [tuple(range(n)), tuple(rows * n + j for j in range(n))]
        return fix(mk(vs, fs, mat))
    return [shell(1, 0, m, 1), shell(0.66, d * 0.36, inner, 0.86)]


def goggles(y, z, tilt, lens, R=0.36, strap=0x3B2A22, lx=0.135, lr=0.105):
    q = rot(tilt, 0, 0)
    c = V((0, y, z))
    g = M(f'lens {lens:06X}', lens, 0.05, 0.3)
    out = [torus(c, R, 0.026, M('leather', strap, 0.7), q, 40, 8, 1.6)]
    for s in (-1, 1):
        a = rot(0, -s * 20, 0)
        o = c + q @ V((lx * s, 0, -R * 0.965))
        r2 = q @ a
        out += [lathe([(lr * 0.7, 0.05), (lr * 1.12, 0.045), (lr * 1.18, 0), (lr * 1.1, -0.045), (lr * 0.86, -0.05)], chrome(), 'z', 24, o, r2),
                ell(o + r2 @ V((0, 0, -0.02)), (lr * 0.95, lr * 0.95, 0.045), g, r2, 20)]
    out.append(box(c + q @ V((0, 0, -R * 1.02)), (0.035, 0.018, 0.018), chrome(), 0.01, q))
    return out


def torso(name, suit_k=0.62, wide=1.0, extra=None, belly=None):
    """Seated body in a race suit. The suit follows the kart's paint."""
    p = M('PAINT suit', 0xF2541B, 0.65)
    b = fuse([ell((0, 0.58, 0.2), (0.21 * wide, 0.16, 0.19), p), ell((0, 0.75, 0.17), (0.215 * wide, 0.2, 0.165), p),
              ell((0, 0.86, 0.16), (0.2 * wide, 0.09, 0.12), p), ell((0, 0.64, 0.10), (0.18 * wide, 0.14, 0.17), p)]
             + both(lambda s: [ell((0.18 * s * wide, 0.86, 0.15), 0.092, p), tube([(0.1 * s, 0.55, 0.12), (0.17 * s, 0.6, -0.16), (0.14 * s, 0.45, -0.42)], [0.12, 0.1, 0.075], p)]),
             p, 0.02, 7, 2400)
    def suit(q, n, c):
        side = smooth(0.105, 0.125, abs(q.x)) * smooth(0.165, 0.145, abs(q.x)) * smooth(0.62, 0.66, q.y)
        k = suit_k * (0.92 + 0.16 * fbm(q, 9))
        return mixc((k,) * 3, (1.6,) * 3, side * 0.5)
    tint(b, suit)
    t = trim()
    z = -0.012
    parts = [b, torus((0, 0.955, 0.15), 0.115, 0.036, t, None, 28, 10, 1.1),
             torus((0, 0.655, 0.175), 0.212 * wide, 0.018, dark(), None, 28, 8, 1.7), box((0, 0.655, 0.175 - 0.222 * wide), (0.04, 0.028, 0.014), chrome(), 0.008),
             tube([(0, 0.93, 0.045), (0, 0.84, z), (0, 0.76, z - 0.012), (0, 0.69, z - 0.01)], 0.008, chrome(), 6),
             lathe([(0.001, -0.012), (0.05, -0.012), (0.056, 0), (0.05, 0.01)], t, 'z', 20, (0.095 * wide, 0.80, 0.022), rot(-12, -20, 0))]
    parts += both(lambda s: [tube([(0.14 * s, 0.44, -0.40), (0.14 * s, 0.38, -0.46), (0.14 * s, 0.40, -0.60)], [0.075, 0.075, 0.06], dark()),
                             box((0.14 * s, 0.345, -0.52), (0.062, 0.018, 0.13), white(), 0.015)])
    return group(f'{name}.torso', parts + (extra or []), (0, 0.5, 0.2))


def arms(name, glove, k=0.62):
    p, g = M('PAINT suit', 0xF2541B, 0.65), M(f'{name} glove', glove, 0.55)
    u = tint(tube([(0, 0, 0), (0, 0.006, -0.1), (0, 0, -0.21)], [0.082, 0.074, 0.062], p, 14), lambda q, n, c: (k,) * 3)
    group(f'{name}.arm', [u, torus((0, 0, -0.045), 0.081, 0.012, trim(), rot(90, 0, 0), 18, 6)], (0, 0, 0))
    f = tint(tube([(0, 0, 0), (0, 0, -0.09), (0, 0, -0.16)], [0.064, 0.062, 0.055], p, 14), lambda q, n, c: (k,) * 3)
    hand = fuse([ell((0, 0, -0.225), (0.066, 0.058, 0.066), g, None, 14), ell((0, 0.052, -0.215), (0.028, 0.04, 0.032), g, None, 10)]
                + [ell((0, 0.025 - 0.03 * i, -0.276), (0.06, 0.02, 0.026), g, None, 10) for i in range(3)], g, 0.011, 3, 420)
    group(f'{name}.hand', [f, lathe([(0.055, 0.02), (0.076, 0.012), (0.08, -0.025), (0.06, -0.04)], g, 'z', 18, (0, 0, -0.155)), hand], (0, 0, 0))


def head(name, parts, lids=None, far=0.22):
    o = group(f'{name}.head', parts)
    if lids:
        group(f'{name}.lids', lids)
    return o


def pair(name, f, pivot):
    for s, k in ((-1, 'l'), (1, 'r')):
        group(f'{name}.ear_{k}', f(s), (pivot[0] * s, *pivot[1:]))


# ---- the cast --------------------------------------------------------------

def fennick():
    n, f = 'fennick', fur('fennick', 0xEF7A2A)
    h = fuse([ell((0, 0.35, 0.03), (0.33, 0.29, 0.30), f), ell((0, 0.21, -0.27), (0.125, 0.095, 0.19), f), ell((0, 0.225, -0.42), (0.066, 0.06, 0.08), f), ell((0, 0.1, 0.05), (0.15, 0.12, 0.13), f)]
             + both(lambda s: [ell((0.2 * s, 0.23, -0.05), (0.17, 0.135, 0.18), f), tube([(0.26 * s, 0.24, 0.0), (0.38 * s, 0.17, 0.05), (0.43 * s, 0.13, 0.08)], [0.1, 0.07, 0.006], f)]), f, tris=5200)
    cr = lin(CREAM)
    tint(h, lambda p, q, c: mixc(mixc((1, 1, 1), (0.8, 0.66, 0.55), 0.6 * fbm(p, 7)), tuple(a / b for a, b in zip(cr, lin(0xEF7A2A))),
         max(region(p, (0.2, 0.17, -0.12), (0.2, 0.13, 0.24)), region(p, (-0.2, 0.17, -0.12), (0.2, 0.13, 0.24)), region(p, (0, 0.16, -0.32), (0.13, 0.085, 0.3)))))
    e, l = eyes(0.148, 0.385, -0.235, 0.09, 0x2FA052, 20, lash=M('lash', INK, 0.6), lid=f, brow=M('fennick brow', 0x7A3411, 0.8), browtilt=0.25)
    head(n, [h, ell((0, 0.255, -0.485), (0.05, 0.04, 0.035), black()), smile(h, 0.13, 0.172, 0.03), fang(h, 0.07, 0.176)] + tuft((0, 0.6, -0.02), f, 3, 0.2) + e + goggles(0.56, 0.03, 24, 0x39C6F0, 0.325), l)
    pair(n, lambda s: ear(s, (0.2, 0.53, 0.05), (0.32, 0.96, 0.08), 0.125, f, M('fennick inner', 0x4A2418, 0.9)), (0.2, 0.55, 0.05))
    t = tube([(0, 0, 0), (0.02, 0.05, 0.16), (0.05, 0.2, 0.3), (0.06, 0.42, 0.34), (0.03, 0.62, 0.27)], [0.05, 0.1, 0.155, 0.14, 0.006], f, 18, 7)
    tint(t, lambda p, q, c: tuple(a / b for a, b in zip(cr, lin(0xEF7A2A))) if p.y > 0.42 + 0.05 * math.sin(math.atan2(p.x, p.z - 0.3) * 5) else (1, 1, 1))
    group(f'{n}.tail', [t], (0, 0, 0), (0, 0.6, 0.42))
    torso(n); arms(n, 0x2B1B17)


def moss():
    n, f = 'moss', fur('moss', 0x57C445, 0.32)
    h = fuse([ell((0, 0.27, 0.0), (0.41, 0.24, 0.34), f), ell((0, 0.19, -0.06), (0.37, 0.14, 0.32), f), ell((0, 0.09, 0.05), (0.17, 0.1, 0.14), f)] + both(lambda s: ell((0.215 * s, 0.48, -0.09), (0.15, 0.155, 0.145), f)), f, tris=5200)
    lo = tuple(a / b for a, b in zip(lin(0xE4F5B4), lin(0x57C445)))
    def skin(p, q, c):
        t = smooth(0.24, 0.185, p.y + 0.05 * abs(p.x)) * smooth(0.12, -0.05, p.z)
        sp = smooth(0.60, 0.68, fbm(p + V((3, 1, 7)), 6, 2)) * smooth(0.3, 0.38, p.y)
        return mixc(mixc((1, 1, 1), (0.42, 0.66, 0.45), sp), lo, t)
    tint(h, skin)
    e, l = eyes(0.215, 0.50, -0.165, 0.112, 0xF0A81C, 14, 1.08, lid=f, pupil=0.44)
    leaf = M('lily', 0x2E8B4A, 0.45)
    cap = lathe([(0.001, 0.035), (0.12, 0.03), (0.21, 0.0), (0.235, 0.012), (0.22, -0.012), (0.1, 0.0), (0.001, 0.0)], leaf, 'y', 36, (0, 0.545, 0.08), rot(-14, 0, 8))
    petals = [ell(V((0.08, 0.61, 0.07)) + rot(0, k * 72, 0) @ V((0.045, 0.012, 0)), (0.05, 0.016, 0.03), M('petal', 0xFFC2DC, 0.5), rot(0, k * 72, 0) @ rot(0, 0, 32), 12) for k in range(5)]
    head(n, [h, cap, ell((0.08, 0.625, 0.07), 0.026, M('pollen', 0xFFC21A, 0.6), None, 10), smile(h, 0.33, 0.205, 0.05, M('moss mouth', 0x24571F, 0.6), 0.013)] + petals
         + both(lambda s: [ell((0.045 * s, 0.335, -0.335), 0.013, M('moss mouth', 0x24571F, 0.6), None, 8), ell((0.29 * s, 0.25, -0.235), (0.05, 0.034, 0.02), M('blush', 0xF59A8A, 0.7), rot(0, -s * 42, 0), 12)]) + e, l)
    torso(n, 0.6, 1.05); arms(n, 0x57C445)


def cog():
    n = 'cog'
    sh, dk = M('cog shell', 0xB4C2CE, 0.28, 0.75), M('cog dark', 0x39434F, 0.4, 0.6)
    b = box((0, 0.34, 0.0), (0.33, 0.265, 0.29), sh, 0.11, None, 5)
    b = cut(b, box((0, 0.36, -0.30), (0.255, 0.165, 0.06), dk, 0.05, None, 4), 32, 0.008)
    g, g2 = M('cog led', 0x35E4FF, 0.3, 0, 5), M('cog bulb', 0xFF7A1C, 0.3, 0, 6)
    scr = ell((0, 0.36, -0.215), (0.262, 0.172, 0.075), M('cog screen', 0x05080D, 0.06), None, 28)
    ey = both(lambda s: [ell((0.112 * s, 0.385, -0.277), (0.046, 0.066, 0.02), g, None, 16), tube([(0.112 * s - 0.05, 0.487, -0.264), (0.112 * s, 0.5, -0.266), (0.112 * s + 0.05, 0.487, -0.264)], 0.009, g, 6)])
    mouth = tube([(-0.055, 0.283, -0.283), (0, 0.262, -0.285), (0.055, 0.283, -0.283)], 0.011, g, 8)
    dial = both(lambda s: [lathe([(0.001, 0.12), (0.055, 0.12), (0.07, 0.10), (0.07, 0.07), (0.115, 0.06), (0.125, 0.03), (0.125, -0.02)], trim() if k else dk, 'x', 24, (0.31 * s, 0.35, 0.02), rot(0, 0, 0) if s > 0 else rot(0, 180, 0)) for k in (1,)]
                + [tube([(0.36 * s, 0.42, 0.04), (0.40 * s, 0.6, 0.07)], [0.016, 0.012], chrome(), 8)])
    rivets = [ell((x * 0.27, y, -0.262), 0.014, chrome(), None, 8) for x in (-1, 1) for y in (0.135, 0.545)]
    vents = [box((k * 0.042, 0.128, -0.285), (0.011, 0.028, 0.012), dk, 0.006) for k in range(-2, 3)]
    neck = [torus((0, 0.0 + 0.03 * k, 0.03), 0.10 - 0.004 * k, 0.02, dk, None, 20, 6) for k in range(3)]
    top = [lathe([(0.001, 0.05), (0.09, 0.045), (0.12, 0.02), (0.13, -0.02)], dk, 'y', 24, (0, 0.605, 0.02))]
    lid = both(lambda s: tube([(0.112 * s - 0.048, 0.385, -0.29), (0.112 * s + 0.048, 0.385, -0.29)], 0.012, g, 6)) + [ell((0, 0.385, -0.225), (0.215, 0.085, 0.068), M('cog screen', 0x05080D, 0.06), None, 20)]
    head(n, [b, scr, mouth] + ey + dial + rivets + vents + neck + top, lid)
    group(f'{n}.ear_l', [tube([(0, 0, 0), (0, 0.1, 0.0), (0, 0.2, 0)], [0.018, 0.012, 0.01], chrome(), 8), ell((0, 0.235, 0), 0.05, g2, None, 16), torus((0, 0.19, 0), 0.026, 0.009, chrome(), None, 14, 6)], (0, 0, 0), (0, 0.64, 0.02))
    torso(n, 0.6, 1.02, [box((0, 0.76, 0.355), (0.14, 0.13, 0.05), dk, 0.03)]); arms(n, 0x39434F)


def duchess():
    n, f = 'duchess', fur('duchess', 0x55486F)
    h = fuse([ell((0, 0.34, 0.02), (0.335, 0.285, 0.30), f), ell((0, 0.10, 0.05), (0.14, 0.12, 0.12), f)] + both(lambda s: [ell((0.19 * s, 0.24, -0.09), (0.16, 0.13, 0.17), f), ell((0.066 * s, 0.215, -0.265), (0.088, 0.07, 0.08), f), tube([(0.27 * s, 0.24, 0.02), (0.39 * s, 0.2, 0.05), (0.42 * s, 0.18, 0.06)], [0.09, 0.05, 0.005], f)]), f, tris=5200)
    lt = tuple(a / b for a, b in zip(lin(0xF3EAF7), lin(0x55486F)))
    tint(h, lambda p, q, c: mixc(mixc((1, 1, 1), (0.72, 0.68, 0.85), fbm(p, 6)), lt, max(region(p, (0.066, 0.205, -0.29), (0.1, 0.075, 0.1)), region(p, (-0.066, 0.205, -0.29), (0.1, 0.075, 0.1)), region(p, (0, 0.13, -0.24), (0.1, 0.07, 0.1)))))
    e, l = eyes(0.15, 0.375, -0.25, 0.098, 0xF2C230, 20, 1.12, lash=M('lash', INK, 0.6), lid=f, pupil=0.38)
    flick = both(lambda s: tube([(0.235 * s, 0.43, -0.235), (0.285 * s, 0.475, -0.215), (0.315 * s, 0.525, -0.20)], [0.018, 0.012, 0.002], M('lash', INK, 0.6), 8))
    half = both(lambda s: cut(ell((0.15 * s, 0.375, -0.255), (0.107, 0.124, 0.074), M('duchess lid', 0x7B63A6, 0.6), rot(0, -s * 20, 0), 24), box((0.15 * s, 0.30, -0.25), (0.2, 0.125, 0.2), M('duchess lid', 0x7B63A6, 0.6), 0, rot(0, 0, s * 9))))
    gold, gem = M('gold', 0xF7C948, 0.2, 1.0), M('ruby', 0xE0244A, 0.05)
    crown = [torus((0, 0.625, 0.03), 0.135, 0.02, gold, None, 32, 8, 1.3)]
    for k in range(7):
        a = TAU * k / 7 - math.pi / 2
        o = V((math.cos(a) * 0.135, 0.64, 0.03 + math.sin(a) * 0.135))
        crown += [tube([o, o * 1.0 + V((math.cos(a) * 0.02, 0.07, math.sin(a) * 0.02)), o + V((math.cos(a) * 0.035, 0.13, math.sin(a) * 0.035))], [0.038, 0.024, 0.006], gold, 8), ell(o + V((math.cos(a) * 0.037, 0.142, math.sin(a) * 0.037)), 0.019, gem if k % 2 else M('pearl', 0xFFF8F0, 0.15), None, 10)]
    wh = both(lambda s: [tube([(0.11 * s, 0.225 - 0.012 * k, -0.325), (0.27 * s, 0.24 - 0.035 * k, -0.30), (0.42 * s, 0.235 - 0.065 * k, -0.22)], [0.006, 0.005, 0.002], M('whisker', 0xFFFFFF, 0.5), 5, 4) for k in range(3)])
    head(n, [h, ell((0, 0.258, -0.335), (0.034, 0.024, 0.024), M('nose pink', PINK, 0.35)), smile(h, 0.085, 0.178, 0.028, r=0.009)] + e + flick + half + crown + wh, l)
    pair(n, lambda s: ear(s, (0.215, 0.50, 0.04), (0.30, 0.83, 0.05), 0.13, f, M('inner pink', PINK, 0.8)), (0.215, 0.52, 0.04))
    group(f'{n}.tail', [tube([(0, 0, 0), (-0.03, 0.04, 0.2), (-0.12, 0.2, 0.36), (-0.1, 0.45, 0.4), (-0.0, 0.62, 0.42), (0.06, 0.74, 0.36)], [0.05, 0.05, 0.047, 0.045, 0.043, 0.02], f, 14, 6)], (0, 0, 0), (0, 0.6, 0.42))
    pearls = [ell((0.125 * math.cos(a), 0.93 - 0.02 * math.cos(a * 2), 0.15 - 0.135 * math.sin(a)), 0.021, M('pearl', 0xFFF8F0, 0.15), None, 10) for a in [0.3 + 2.54 * k / 8 for k in range(9)]]
    torso(n, 0.62, 0.93, pearls); arms(n, 0xFFF4E2)


def boulder():
    n, f = 'boulder', fur('boulder', 0x80502F, 0.8)
    h = fuse([ell((0, 0.35, 0.03), (0.385, 0.33, 0.34), f), ell((0, 0.235, -0.26), (0.165, 0.12, 0.16), f), ell((0, 0.1, 0.05), (0.21, 0.14, 0.17), f)] + both(lambda s: [ell((0.24 * s, 0.22, -0.05), (0.18, 0.16, 0.2), f), ell((0.15 * s, 0.50, -0.24), (0.12, 0.05, 0.07), f)]), f, tris=5200)
    tan = tuple(a / b for a, b in zip(lin(0xE2BD92), lin(0x80502F)))
    tint(h, lambda p, q, c: mixc(mixc((1.1, 1.1, 1.1), (0.62, 0.58, 0.55), fbm(p, 8)), tan, max(region(p, (0, 0.215, -0.32), (0.17, 0.115, 0.17)), region(p, (0, 0.08, -0.2), (0.16, 0.1, 0.16)))))
    e, l = eyes(0.148, 0.405, -0.275, 0.072, 0x6A3E1C, 16, 1.1, lid=f, pupil=0.58)
    brow = both(lambda s: tube([(0.055 * s, 0.482, -0.335), (0.14 * s, 0.525, -0.325), (0.235 * s, 0.515, -0.265)], [0.026, 0.038, 0.012], M('boulder brow', 0x3E2413, 0.85), 10))
    band = [torus((0, 0.575, 0.045), 0.298, 0.034, trim(), rot(12, 0, 0), 40, 8, 1.5)] + both(lambda s: tube([(0.02 * s, 0.50, 0.345), (0.07 * s, 0.42, 0.41), (0.09 * s, 0.30, 0.43)], [0.03, 0.045, 0.02], trim(), 8, flat=0.35))
    tusk = both(lambda s: move(tube([(0, 0, 0), (0, 0.022, -0.004), (0, 0.045, 0)], [0.017, 0.014, 0.002], white(), 8, 2), (0.08 * s, 0.185, skin_z(h, 0.08 * s, 0.19, 0.006))))
    head(n, [h, fuse([ell((0, 0.312, -0.405), (0.066, 0.042, 0.04), black()), ell((0, 0.285, -0.405), (0.035, 0.03, 0.035), black())], black(), 0.01, 3, 300), smile(h, 0.13, 0.195, -0.022, r=0.013)] + e + brow + band + tusk, l)
    pair(n, lambda s: [ell((0.29 * s, 0.63, 0.06), (0.12, 0.12, 0.07), f, rot(0, -s * 15, 0), 20), ell((0.288 * s, 0.625, 0.012), (0.078, 0.078, 0.04), M('boulder inner', 0xD9AE86, 0.85), rot(0, -s * 15, 0), 16)], (0.25, 0.56, 0.06))
    torso(n, 0.62, 1.25); arms(n, 0x2B2F3A)
    group(f'{n}.tail', [ell((0, 0, 0.06), 0.09, f)], (0, 0, 0), (0, 0.6, 0.38))


def waddle():
    n, f = 'waddle', fur('waddle', 0x27345C, 0.5)
    h = fuse([ell((0, 0.34, 0.02), (0.335, 0.32, 0.315), f), ell((0, 0.12, 0.04), (0.2, 0.14, 0.17), f)] + both(lambda s: ell((0.16 * s, 0.24, -0.1), (0.17, 0.15, 0.17), f)), f, tris=5200)
    wh = tuple(a / b for a, b in zip(lin(0xFAFBFF), lin(0x27345C)))
    tint(h, lambda p, q, c: mixc(mixc((1, 1, 1), (0.7, 0.75, 0.9), fbm(p, 5)), wh, max(region(p, (0.12, 0.37, -0.25), (0.135, 0.15, 0.2), 0.08), region(p, (-0.12, 0.37, -0.25), (0.135, 0.15, 0.2), 0.08), region(p, (0, 0.2, -0.22), (0.235, 0.16, 0.24), 0.08))))
    bk = M('beak', 0xFF9A1F, 0.35)
    beak = fuse([ell((0, 0.275, -0.32), (0.105, 0.045, 0.12), bk), ell((0, 0.285, -0.41), (0.045, 0.03, 0.07), bk)], bk, 0.012, 5, 700)
    low = ell((0, 0.236, -0.31), (0.08, 0.026, 0.09), M('beak low', 0xE0701A, 0.4))
    e, l = eyes(0.122, 0.40, -0.262, 0.078, 0x2F6FD0, 15, 1.2, lid=M('waddle lid', 0xDDE3F2, 0.6), brow=M('waddle brow', 0x101830, 0.7), browtilt=-0.1)
    lea = M('cap leather', 0x7A4A2A, 0.6)
    cap = cut(ell((0, 0.37, 0.045), (0.36, 0.335, 0.335), lea, None, 32), box((0, 0.2, -0.24), (0.5, 0.26, 0.42), lea, 0, rot(24, 0, 0)), 32, 0.012)
    blush = both(lambda s: ell((0.215 * s, 0.27, -0.238), (0.042, 0.028, 0.02), M('blush', 0xF59A8A, 0.7), rot(0, -s * 40, 0), 12))
    head(n, [h, beak, low, cap] + e + blush + goggles(0.60, 0.05, 26, 0xFFB52E, 0.325), l)
    pair(n, lambda s: [tube([(0.33 * s, 0.33, 0.05), (0.365 * s, 0.2, 0.03), (0.35 * s, 0.07, 0.0)], [0.075, 0.07, 0.035], lea, 12, flat=0.5), ell((0.385 * s, 0.17, 0.02), 0.018, M('gold', 0xF7C948, 0.2, 1.0), None, 8)], (0.33, 0.36, 0.05))
    sc = M('scarf', 0xE8432F, 0.85)
    group(f'{n}.tail', [tube([(0, 0, 0), (0.03, 0.03, 0.16), (0.0, -0.02, 0.33), (0.05, 0.05, 0.52)], [0.05, 0.08, 0.085, 0.07], sc, 12, 5, flat=0.22)], (0, 0, 0), (0.06, 0.96, 0.27))
    torso(n, 0.6, 1.1, [torus((0, 0.95, 0.15), 0.14, 0.05, sc, None, 28, 10)]); arms(n, 0x27345C)


def zib():
    n, f = 'zib', fur('zib', 0x5FD9A6, 0.3)
    h = fuse([ell((0, 0.40, 0.02), (0.36, 0.28, 0.32), f), ell((0, 0.20, -0.04), (0.22, 0.19, 0.24), f), ell((0, 0.09, 0.05), (0.11, 0.1, 0.1), f)] + both(lambda s: ell((0.24 * s, 0.44, -0.02), (0.15, 0.16, 0.2), f)), f, tris=5200)
    tint(h, lambda p, q, c: mixc(mixc((1, 1, 1), (0.35, 0.62, 0.9), smooth(0.35, 0.75, p.y)), (0.25, 0.75, 0.85), smooth(0.62, 0.66, fbm(p + V((1, 5, 2)), 5, 2)) * smooth(0.0, 0.15, p.z + 0.1)))
    e, l = eyes(0.2, 0.38, -0.235, 0.088, 0x8A2BD0, 24, 1.15, lid=f)
    w, ir, bk = white(), M('iris 8A2BD0', 0x8A2BD0, 0.12), black()
    e += [ell((0, 0.50, -0.285), (0.105, 0.115, 0.06), w, None, 24), ell((0, 0.50, -0.32), (0.074, 0.085, 0.036), ir, None, 20), ell((0, 0.50, -0.336), (0.05, 0.06, 0.028), bk, None, 18), ell((0.024, 0.538, -0.356), (0.018, 0.02, 0.01), w, None, 8)]
    l += [ell((0, 0.50, -0.288), (0.112, 0.121, 0.079), f, None, 20)]
    head(n, [h, smile(h, 0.12, 0.185, 0.04, M('zib mouth', 0x14604A, 0.5), 0.013), fang(h, 0.055, 0.188, w, 0.034)] + e, l)
    bulb = M('zib bulb', 0xFF5AD0, 0.3, 0, 4)
    pair(n, lambda s: [tube([(0.13 * s, 0.64, 0.03), (0.17 * s, 0.79, 0.04), (0.27 * s, 0.90, 0.02)], [0.034, 0.02, 0.016], f, 10), ell((0.285 * s, 0.925, 0.015), 0.052, bulb, None, 16)], (0.13, 0.65, 0.03))
    collar = lathe([(0.13, 0.0), (0.2, 0.03), (0.235, 0.07), (0.225, 0.085), (0.18, 0.05), (0.12, 0.02)], M('collar', 0xDDE6F2, 0.2, 0.6), 'y', 32, (0, 0.93, 0.15))
    glow = torus((0, 1.008, 0.15), 0.23, 0.011, M('zib ring', 0x54F0C4, 0.3, 0, 4), None, 32, 6)
    torso(n, 0.62, 0.9, [collar, glow]); arms(n, 0xDDE6F2)


def clover():
    n, f = 'clover', fur('clover', 0xF6EEE0, 0.8)
    h = fuse([ell((0, 0.34, 0.02), (0.325, 0.29, 0.30), f), ell((0, 0.1, 0.05), (0.14, 0.12, 0.12), f)] + both(lambda s: [ell((0.18 * s, 0.24, -0.08), (0.16, 0.14, 0.17), f), ell((0.06 * s, 0.225, -0.255), (0.085, 0.07, 0.07), f)]), f, tris=5200)
    tint(h, lambda p, q, c: mixc((1, 1, 1), lin(0xF7B7BE), 0.75 * max(region(p, (0.225, 0.235, -0.18), (0.08, 0.055, 0.12), 0.5), region(p, (-0.225, 0.235, -0.18), (0.08, 0.055, 0.12), 0.5))))
    e, l = eyes(0.145, 0.375, -0.245, 0.098, 0x3C7FE0, 18, 1.28, lash=M('lash', INK, 0.6), lid=f)
    nose = ell((0, 0.268, -0.322), (0.034, 0.025, 0.022), M('nose pink', PINK, 0.35))
    teeth = both(lambda s: box((0.021 * s, 0.158, skin_z(h, 0, 0.17, 0.006)), (0.019, 0.03, 0.010), white(), 0.008))
    leaf = M('clover leaf', 0x36A345, 0.5)
    lucky = [ell(V((0.255, 0.545, -0.085)) + rot(0, 0, 90 * k + 45) @ V((0.036, 0, 0)), (0.038, 0.03, 0.012), leaf, rot(0, 0, 90 * k + 45), 12) for k in range(4)]
    band = torus((0, 0.345, 0.07), 0.300, 0.022, trim(), rot(82, 0, 0), 40, 8, 1.7)
    head(n, [h, nose, smile(h, 0.085, 0.188, 0.028, r=0.009), band] + teeth + e + lucky + tuft((0, 0.60, -0.08), f, 3, 0.1, 30, 0.04), l)
    inn = M('inner pink', PINK, 0.8)
    def lop(s):
        if s < 0:
            p, r = [(-0.13, 0.56, 0.05), (-0.17, 0.76, 0.07), (-0.2, 0.98, 0.08), (-0.22, 1.16, 0.06)], [0.06, 0.098, 0.09, 0.01]
        else:
            p, r = [(0.13, 0.56, 0.05), (0.18, 0.78, 0.06), (0.24, 0.94, 0.02), (0.33, 0.93, -0.06), (0.38, 0.80, -0.09)], [0.06, 0.095, 0.095, 0.09, 0.012]
        o = tube(p, r, f, 16, 6, flat=0.45)
        q = tube([V(a) + V((0, 0, -0.026)) for a in p[:-1]], [k * 0.62 for k in r[:-1]], inn, 12, 6, flat=0.40)
        return [o, q]
    pair(n, lop, (0.13, 0.57, 0.05))
    group(f'{n}.tail', [fuse([ell((0, 0, 0.07), 0.085, f)] + [ell(V((0, 0, 0.07)) + V((math.cos(k), math.sin(k * 2), math.sin(k))) * 0.05, 0.05, f, None, 10) for k in range(7)], f, 0.014, 3, 500)], (0, 0, 0), (0, 0.62, 0.38))
    torso(n, 0.65, 0.95); arms(n, 0xFFFFFF)


def lottie():
    n, f = 'lottie', fur('lottie', 0xF9A9C4, 0.35)
    h = fuse([ell((0, 0.31, 0.0), (0.385, 0.255, 0.32), f), ell((0, 0.24, -0.08), (0.33, 0.17, 0.28), f), ell((0, 0.1, 0.05), (0.15, 0.1, 0.13), f)], f, tris=4600)
    tint(h, lambda p, q, c: mixc(mixc((1, 1, 1), (1.12, 1.35, 1.25), smooth(0.24, 0.14, p.y)), (0.86, 0.45, 0.62), 0.7 * smooth(0.64, 0.69, fbm(p + V((4, 4, 1)), 8, 2)) * smooth(0.42, 0.5, p.y)))
    e, l = eyes(0.245, 0.345, -0.215, 0.066, 0x3B1D3A, 34, 1.1, lid=f, pupil=0.62)
    fin = plate([(0.0, 0.0), (0.09, 0.09), (0.2, 0.12), (0.33, 0.07), (0.42, -0.04), (0.2, -0.06)], 0.03, M('lottie fin', 0xF0709F, 0.45), rot(0, -90, 0), (0, 0.52, -0.12), 0.012)
    bow = M('lottie bow', 0x55D6E0, 0.5)
    head(n, [h, fin, smile(h, 0.24, 0.225, 0.05, M('lottie mouth', 0xA83A63, 0.6), 0.013)] + both(lambda s: [ell((0.255 * s, 0.245, -0.24), (0.05, 0.032, 0.02), M('blush2', 0xF4739A, 0.7), rot(0, -s * 45, 0), 12), ell((0.02 * s, 0.30, skin_z(h, 0.02, 0.30)), 0.009, M('lottie mouth', 0xA83A63, 0.6), None, 6)]) + e
         + [ell((-0.2, 0.56, -0.08), 0.032, bow, None, 12)] + both(lambda s: ell((-0.2 + 0.066 * s, 0.565 + 0.015 * s, -0.08), (0.06, 0.044, 0.026), bow, rot(0, 0, 14 * s), 14)), l)
    g1, g2 = M('gill', 0xE8447E, 0.5), M('gill frill', 0xFF7FB0, 0.6)
    def gills(s):
        out = []
        for a, ln in ((48, 0.30), (14, 0.34), (-20, 0.28)):
            d = V((math.cos(math.radians(a)) * s, math.sin(math.radians(a)), 0.35)).normalized()
            b = V((0.30 * s, 0.34 + 0.0022 * a, 0.08))
            pts = [b + d * ln * t + V((0, 0.06 * t * t, 0.04 * t)) for t in (0, 0.35, 0.7, 1)]
            out.append(tube(pts, [0.04, 0.032, 0.024, 0.01], g1, 10))
            for t in [0.3 + 0.1 * i for i in range(8)]:
                c = b + d * ln * t + V((0, 0.06 * t * t, 0.04 * t))
                for u in (-1, 1):
                    k = d.cross(V((0, 0, 1))).normalized() * u
                    out.append(tube([c, c + k * 0.045 + d * 0.02, c + k * 0.075 + d * 0.055], [0.014, 0.012, 0.004], g2, 6, 2))
        return out
    pair(n, gills, (0.32, 0.35, 0.08))
    t = tube([(0, 0, 0), (0, 0.02, 0.2), (0.03, 0.12, 0.4), (0.02, 0.3, 0.52)], [0.075, 0.07, 0.05, 0.015], f, 14, 5)
    fn = plate([(0, 0), (0.12, 0.10), (0.3, 0.17), (0.46, 0.33), (0.55, 0.42), (0.52, 0.24), (0.42, 0.08), (0.2, 0.0)], 0.022, M('lottie fin', 0xF0709F, 0.45), rot(0, -90, 0), (0.01, 0.02, 0.0), 0.008)
    group(f'{n}.tail', [t, fn], (0, 0, 0), (0, 0.6, 0.38))
    torso(n, 0.65, 0.95); arms(n, 0xF9A9C4)


def rascal():
    n, f = 'rascal', fur('rascal', 0x8D939E, 0.8)
    h = fuse([ell((0, 0.34, 0.02), (0.335, 0.28, 0.30), f), ell((0, 0.215, -0.26), (0.115, 0.09, 0.17), f), ell((0, 0.1, 0.05), (0.15, 0.12, 0.13), f)] + both(lambda s: [ell((0.2 * s, 0.24, -0.06), (0.16, 0.13, 0.17), f), tube([(0.26 * s, 0.24, 0.0), (0.39 * s, 0.19, 0.04), (0.43 * s, 0.17, 0.06)], [0.09, 0.055, 0.005], f)]), f, tris=5600)
    d = lin(0x8D939E)
    mk_, wh = tuple(a / b for a, b in zip(lin(0x25262E), d)), tuple(a / b for a, b in zip(lin(0xF4F4F2), d))
    def skin(p, q, c):
        k = mixc((1.05, 1.05, 1.05), (0.65, 0.66, 0.7), fbm(p, 8))
        w = max(region(p, (0, 0.2, -0.32), (0.125, 0.1, 0.2)), *(region(p, (s * 0.17, 0.485, -0.2), (0.17, 0.05, 0.16)) for s in (-1, 1)), *(region(p, (s * 0.26, 0.21, -0.12), (0.16, 0.05, 0.2)) for s in (-1, 1)))
        k = mixc(k, wh, w)
        m = max(*(region(p, (s * 0.185, 0.355 - 0.12 * max(0, abs(p.x) - 0.18), -0.2), (0.175, 0.098, 0.24), 0.1) for s in (-1, 1)), region(p, (0, 0.33, -0.3), (0.03, 0.16, 0.12)))
        return mixc(k, mk_, m)
    tint(h, skin)
    e, l = eyes(0.148, 0.365, -0.238, 0.084, 0xC97B1E, 20, 1.12, lid=M('rascal lid', 0x3A3B45, 0.8), pupil=0.5)
    cp = trim()
    cap = cut(ell((0, 0.44, 0.05), (0.325, 0.235, 0.315), cp, None, 32), box((0, 0.2, 0), (0.6, 0.265, 0.6), cp, 0, rot(-9, 0, 0)), 32, 0.01)
    bill = plate([(0.17 * math.cos(a), 0.19 * math.sin(a)) for a in [math.pi * k / 14 for k in range(15)]], 0.022, paint(), rot(90 + 12, 0, 0), (0, 0.475, 0.30), 0.008)
    head(n, [h, cap, bill, ell((0, 0.672, 0.05), 0.024, paint(), None, 10), ell((0, 0.262, -0.425), (0.045, 0.035, 0.032), black()), smile(h, 0.12, 0.172, 0.035), fang(h, 0.07, 0.178)] + e, l)
    pair(n, lambda s: [ell((0.265 * s, 0.61, 0.05), (0.1, 0.115, 0.055), f, rot(0, -s * 15, -s * 18), 18), ell((0.263 * s, 0.605, 0.012), (0.066, 0.078, 0.03), M('rascal inner', 0x34343D, 0.9), rot(0, -s * 15, -s * 18), 14)], (0.24, 0.53, 0.05))
    t = tube([(0, 0, 0), (0.0, 0.03, 0.18), (0.05, 0.16, 0.36), (0.1, 0.38, 0.44), (0.12, 0.58, 0.42)], [0.06, 0.105, 0.125, 0.115, 0.03], f, 16, 8)
    tint(t, lambda p, q, c: mk_ if math.sin((p.z + p.y) * 22) > 0.15 else (1, 1, 1))
    group(f'{n}.tail', [t], (0, 0, 0), (0, 0.6, 0.42))
    torso(n, 0.6); arms(n, 0x25262E)


def finley():
    n, f = 'finley', fur('finley', 0x4D83AC, 0.28)
    h = fuse([ell((0, 0.33, 0.04), (0.335, 0.285, 0.33), f), ell((0, 0.33, -0.25), (0.22, 0.165, 0.24), f), ell((0, 0.35, -0.42), (0.1, 0.085, 0.12), f), ell((0, 0.12, 0.05), (0.2, 0.13, 0.17), f), ell((0, 0.17, -0.14), (0.21, 0.09, 0.2), f)], f, tris=5200)
    be = tuple(a / b for a, b in zip(lin(0xF3F8FB), lin(0x4D83AC)))
    tint(h, lambda p, q, c: mixc(mixc((1, 1, 1), (0.72, 0.8, 0.9), fbm(p, 5)), be, smooth(0.285, 0.25, p.y - 0.08 * smooth(0, -0.4, p.z))))
    e, l = eyes(0.215, 0.40, -0.215, 0.076, 0x1FB5C9, 36, 1.05, lid=f, brow=M('finley brow', 0x27506F, 0.6), browtilt=0.35)
    fin = plate([(-0.13, -0.05), (-0.03, 0.14), (0.05, 0.25), (0.135, 0.29), (0.10, 0.14), (0.13, -0.05)], 0.05, f, rot(0, -90, 0), (0, 0.60, 0.06), 0.02, 3)
    mw = [(0.235 * k, 0.20 + 0.05 * k * k) for k in [i / 6 - 1 for i in range(13)]]
    mouth = tube([(x, y, skin_z(h, x, y, -0.006)) for x, y in mw], [0.01, 0.022, 0.03] + [0.034] * 7 + [0.03, 0.022, 0.01], M('finley mouth', 0x571C2C, 0.6), 10, 2)
    teeth = [fang(h, 0.235 * k, 0.232 + 0.05 * k * k, None, 0.042, 0.017) for k in [i / 6 - 1 for i in range(1, 12)]]
    gill = both(lambda s: [tube([(0.315 * s, 0.33 + 0.0 * k, 0.06 + 0.055 * k), (0.325 * s, 0.27, 0.05 + 0.055 * k), (0.29 * s, 0.2, 0.06 + 0.055 * k)], 0.009, M('gill slit', 0x27506F, 0.6), 6) for k in range(3)])
    head(n, [h, fin, mouth] + teeth + gill + e + both(lambda s: ell((0.045 * s, 0.375, -0.515), 0.011, M('gill slit', 0x27506F, 0.6), None, 6)), l)
    t = tube([(0, 0, 0), (0, 0.03, 0.18), (0, 0.1, 0.36)], [0.1, 0.075, 0.045], f, 14, 5)
    fl = plate([(0.28, 0.06), (0.38, 0.22), (0.50, 0.42), (0.54, 0.40), (0.47, 0.18), (0.45, 0.08), (0.52, -0.06), (0.49, -0.11), (0.38, -0.02)], 0.04, f, rot(0, -90, 0), (0, 0.02, 0), 0.014)
    group(f'{n}.tail', [t, fl], (0, 0, 0), (0, 0.6, 0.38))
    torso(n, 0.6, 1.05); arms(n, 0x4D83AC)


def trixie():
    n, f = 'trixie', fur('trixie', 0x8E6AD8, 0.5)
    h = fuse([ell((0, 0.33, 0.0), (0.30, 0.255, 0.29), f), ell((0, 0.25, -0.26), (0.175, 0.145, 0.18), f), ell((0, 0.1, 0.05), (0.15, 0.12, 0.13), f)] + both(lambda s: [ell((0.19 * s, 0.235, -0.06), (0.14, 0.12, 0.16), f), ell((0.13 * s, 0.50, -0.14), (0.09, 0.075, 0.09), f)]), f, tris=4800)
    lt = tuple(a / b for a, b in zip(lin(0xE7D8FF), lin(0x8E6AD8)))
    tint(h, lambda p, q, c: mixc(mixc((1, 1, 1), (0.72, 0.65, 0.85), smooth(0.45, 0.7, fbm(p, 7, 2))), lt, smooth(0.19, 0.13, p.y)))
    fr = M('trixie frill', 0x7450C4, 0.55)
    pts = [(math.cos(a) * 0.47 * (1 + 0.05 * math.cos(9 * a)), math.sin(a) * 0.46 * (1 + 0.05 * math.cos(9 * a))) for a in [math.radians(-28 + 236 * k / 44) for k in range(45)]]
    frill = plate(pts, 0.05, fr, rot(-20, 0, 0), (0, 0.37, 0.17), 0.018, 3)
    inner = plate([(x * 0.80, y * 0.80) for x, y in pts], 0.05, M('trixie frill in', 0xF59AC0, 0.6), rot(-20, 0, 0), (0, 0.372, 0.153), 0.014)
    hn = M('horn', 0xFFF0D2, 0.35)
    spikes = []
    for k in range(9):
        a = math.radians(-18 + 216 * k / 8)
        q = rot(-20, 0, 0)
        d = V((math.cos(a), math.sin(a), 0))
        o = V((0, 0.37, 0.17))
        spikes.append(tube([o + q @ (d * 0.45), o + q @ (d * 0.51), o + q @ (d * 0.57)], [0.04, 0.026, 0.003], hn, 8, 2))
    horns = both(lambda s: tube([(0.13 * s, 0.53, -0.16), (0.155 * s, 0.68, -0.25), (0.15 * s, 0.80, -0.38)], [0.052, 0.036, 0.003], hn, 12)) + [tube([(0, 0.36, -0.36), (0, 0.44, -0.42), (0, 0.51, -0.45)], [0.044, 0.028, 0.003], hn, 12)]
    beak = fuse([ell((0, 0.265, -0.40), (0.075, 0.05, 0.065), hn), ell((0, 0.225, -0.445), (0.04, 0.045, 0.035), hn)], hn, 0.011, 5, 500)
    e, l = eyes(0.185, 0.385, -0.215, 0.085, 0x27B58E, 30, 1.15, lash=M('lash', INK, 0.6), lid=f)
    head(n, [h, frill, inner, beak, smile(h, 0.16, 0.185, 0.045, M('trixie mouth', 0x3D2570, 0.6), 0.012)] + spikes + horns + e, l)
    group(f'{n}.tail', [tube([(0, 0, 0), (0, 0.0, 0.2), (0.04, 0.06, 0.4), (0.03, 0.18, 0.55)], [0.11, 0.085, 0.05, 0.006], f, 14, 5)], (0, 0, 0), (0, 0.58, 0.38))
    torso(n, 0.62, 1.08); arms(n, 0x8E6AD8)


CAST = dict(fennick=(fennick, 0xF2541B, 0xFFE9C9), moss=(moss, 0x2FB344, 0xFFD23F), cog=(cog, 0x1697C9, 0xFF8A1F), duchess=(duchess, 0x7A3FD0, 0xF7C948),
            boulder=(boulder, 0xC22A2A, 0x2B2F3A), waddle=(waddle, 0x1E3FA8, 0x9FE8FF), zib=(zib, 0xE5348B, 0x54F0C4), clover=(clover, 0xF7B500, 0xFFFFFF),
            lottie=(lottie, 0x16B3A6, 0xFFB3CF), rascal=(rascal, 0x3C4454, 0xFF5A36), finley=(finley, 0x0E6FB8, 0xF2F6FA), trixie=(trixie, 0xF06A9B, 0xB9F04A))


def livery(p, t):
    for m in bpy.data.materials:
        c = p if m.name.startswith('PAINT') else t if m.name.startswith('TRIM') else None
        if c is not None:
            mx = next(n for n in m.node_tree.nodes if n.type == 'MIX')
            [i for i in mx.inputs if i.type == 'RGBA'][0].default_value = (*lin(c), 1)


def pose(n):
    """Preview: head on the shoulders, arms on an imaginary wheel."""
    D = bpy.data.objects
    for k in ('head', 'lids', 'ear_l', 'ear_r'):
        if f'{n}.{k}' in D:
            D[f'{n}.{k}'].location += C @ V((0, 1.0, 0.14))
    if f'{n}.lids' in D:
        D[f'{n}.lids'].hide_render = True


if __name__ == '__main__':
    a = sys.argv[sys.argv.index('--') + 1:]
    n = a[0]
    reset()
    fn, p, t = CAST[n]
    fn()
    livery(p, t)
    save(n)
    if len(a) > 1:
        pose(n)
        studio((512, 512), (0.75, 1.45, -2.6), (0, 1.36, 0.1), 75, int(a[2]) if len(a) > 2 else 24, True, 1.1)
        D = bpy.data.objects
        for k in ('arm', 'hand'):
            D[f'{n}.{k}'].hide_render = True
        shoot(a[1])
