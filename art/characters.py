"""The original racers, and the parts every racer is made from.

Heads are modelled around the neck joint, facing -Z. A face has moving pieces, which `head`
turns into models of their own: NAME.iris_l/r, brows, jaw, and the mouths calm, happy and ow.
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *

PINK, INK, CREAM = 0xF08FA8, 0x17131A, 0xFFF1DC


RIG = {}


def rig(part, obs, pivot=None):
    """Set pieces aside to be animated apart from the head."""
    a = RIG.setdefault(part, [[], pivot or (0, 0, 0)])
    a[0] += obs
    if pivot:
        a[1] = pivot


def fur(n, c, r=0.72): return M(f'{n} skin', c, r)


def eyes(x, y, z, r, iris, yaw=16, tall=1.22, lash=None, lid=None, pupil=0.5, brow=None, browtilt=0, slit=1.0):
    """A pair of glossy eyes. Returns (eye parts, closed-lid parts)."""
    e, l = [], []
    wh, bk = white(), black()
    ir = M(f'iris {iris:06X}', iris, 0.12)
    dk = tuple(int(((iris >> k) & 255) * 0.35) for k in (16, 8, 0))
    rim = M(f'iris rim {iris:06X}', dk[0] << 16 | dk[1] << 8 | dk[2], 0.2)
    for s in (-1, 1):
        q = rot(0, -s * yaw, 0)
        o = V((x * s, y, z))
        at = lambda dx, dy, dz: o + q @ V((dx * s, dy, dz))
        # Wide-set eyes turn inwards so both look at the same thing
        cx = -r * (0.03 + 0.0062 * yaw)
        e += [ell(o, (r, r * tall, r * 0.55), wh, q, 24)]
        rig('iris_l' if s < 0 else 'iris_r', [
              ell(at(cx, -r * 0.02, -r * 0.27), (r * 0.72, r * 0.72 * min(tall, 1.28), r * 0.36), ir, q, 24),
              ell(at(cx, -r * 0.02, -r * 0.255), (r * 0.78, r * 0.78 * min(tall, 1.28), r * 0.34), rim, q, 24),
              ell(at(cx * 1.15, 0, -r * 0.40), (r * pupil * slit, r * pupil * 1.3, r * 0.27), bk, q, 20),
              ell(o + q @ V((cx * s + r * 0.20, r * 0.42, -r * 0.60)), (r * 0.19, r * 0.22, r * 0.09), wh, q, 10),
              ell(o + q @ V((cx * s - r * 0.24, -r * 0.34, -r * 0.60)), (r * 0.09, r * 0.11, r * 0.06), wh, q, 8)], o)
        if lash:
            arc = [at(r * 1.04 * math.cos(a), r * tall * math.sin(a) * 1.03, -r * 0.14 - r * 0.2 * math.sin(a)) for a in (0.15, 0.7, 1.3, 1.9, 2.5, 2.95)]
            e.append(tube(arc, [r * 0.08, r * 0.13, r * 0.14, r * 0.13, r * 0.1, r * 0.03], lash, 8, 3))
        if brow:
            # On the sides of a narrow head the outer end would hang in the air
            wide = 0.95 - 0.02 * max(0, yaw - 20)
            rig('brows', [tube([at(-r * 0.75, r * (1.65 - browtilt), -r * 0.35), at(0.05 * r, r * 1.9, -r * 0.5), at(r * wide, r * (1.6 + browtilt), -r * 0.2)],
                          [r * 0.1, r * 0.2, r * 0.07], brow, 10, 4, flat=0.7)])
        if lid:
            l.append(ell(o + q @ V((0, 0, -r * 0.03)), (r * 1.07, r * tall * 1.05, r * 0.74), lid, q, 20))
            l.append(tube([at(r * k, -r * 0.18 * (1 - k * k) - r * 0.06, -r * 0.74 * math.sqrt(max(0, 1 - k * k)) - r * 0.03) for k in (-0.95, -0.5, 0, 0.5, 0.95)], r * 0.06, M('lash', INK, 0.6), 6, 3))
    return e, l


def skin_z(h, x, y, lift=0.0):
    """Depth of a head's front surface at (x, y)."""
    hit = h.ray_cast(C @ V((x, y, -2)), C @ V((0, 0, 1)))
    return (Ci @ hit[1]).z - lift if hit[0] else -0.2


def patch(h, w, top, bot, m, lift, n=14, rows=6, r_=None):
    """A decal lying on the front of head h, between two curves of u in -1..1."""
    vs = []
    for i in range(rows + 1):
        for j in range(n + 1):
            u = 2 * j / n - 1
            x, y = w * u, top(u) + (bot(u) - top(u)) * i / rows
            vs.append((x, y, skin_z(h, x, y, lift)))
    k = n + 1
    return mk(vs, [(i * k + j, i * k + j + 1, (i + 1) * k + j + 1, (i + 1) * k + j) for i in range(rows) for j in range(n)], m)


def smile(h, w, y, bend, m=None, r=0.011, lift=0.002, open_=0.62, teeth=True):
    """Mouths for head h: a closed smile, an open laugh and a startled O."""
    line = m or M('mouth', 0x3A1A1E, 0.7)
    top = lambda u: y + bend * u * u
    at = lambda u, v: (w * u, v, skin_z(h, w * u, v, lift))
    rig('calm', [tube([at(k, top(k)) for k in (-1, -0.75, -0.5, -0.25, 0, 0.25, 0.5, 0.75, 1)], [r * 0.5] + [r] * 7 + [r * 0.5], line, 8, 2)])
    d = min(w * open_, 0.095)
    bot = lambda u: top(u) - d * max(0, 1 - abs(u) ** 2.4) ** 0.6
    ks = [i / 6 - 1 for i in range(13)]
    maw, red = M('maw', 0x5A1420, 0.6), M('tongue', 0xF0697A, 0.4)
    laugh = [patch(h, w * 0.97, top, bot, maw, lift + 0.004),
             tube([at(k, top(k)) for k in ks], r * 0.9, line, 8, 1), tube([at(k * 0.985, bot(k * 0.985)) for k in ks], r * 0.75, line, 8, 1),
             patch(h, w * 0.6, lambda u: bot(u * 0.6) + d * 0.5 * (1 - u * u) + 0.002, lambda u: bot(u * 0.6) + 0.003, red, lift + 0.008, 10, 3)]
    if teeth:
        laugh.append(patch(h, w * 0.82, lambda u: top(u * 0.82) - r * 0.4, lambda u: top(u * 0.82) - r * 0.4 - d * 0.24 * (1 - abs(u) ** 4), white(), lift + 0.007, 12, 2))
    rig('happy', laugh)
    rx, ry = min(w * 0.42, 0.06), min(w * 0.5, 0.068)
    c = y - ry * 0.35
    rig('ow', [patch(h, rx, lambda u: c + ry * math.sqrt(max(0, 1 - u * u)), lambda u: c - ry * math.sqrt(max(0, 1 - u * u)), maw, lift + 0.004, 12, 6),
               tube([(rx * math.cos(a), c + ry * math.sin(a), skin_z(h, rx * math.cos(a), c + ry * math.sin(a), lift)) for a in [TAU * k / 16 for k in range(17)]], r * 0.9, line, 8, 1, cap=False),
               patch(h, rx * 0.62, lambda u: c - ry * 0.35, lambda u: c - ry * 0.8 * math.sqrt(max(0, 1 - 0.4 * u * u)), red, lift + 0.008, 8, 2)])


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
    for k, (obs, piv) in RIG.items():
        group(f'{name}.{k}', obs, piv)
    RIG.clear()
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


def cog():
    n = 'cog'
    sh, dk = M('cog shell', 0xB4C2CE, 0.28, 0.75), M('cog dark', 0x39434F, 0.4, 0.6)
    b = box((0, 0.34, 0.0), (0.33, 0.265, 0.29), sh, 0.11, None, 5)
    b = cut(b, box((0, 0.36, -0.30), (0.255, 0.165, 0.06), dk, 0.05, None, 4), 32, 0.008)
    g, g2 = M('cog led', 0x35E4FF, 0.3, 0, 5), M('cog bulb', 0xFF7A1C, 0.3, 0, 6)
    scr = ell((0, 0.36, -0.215), (0.262, 0.172, 0.075), M('cog screen', 0x05080D, 0.06), None, 28)
    for s, k in ((-1, 'iris_l'), (1, 'iris_r')):
        rig(k, [ell((0.112 * s, 0.385, -0.277), (0.046, 0.066, 0.02), g, None, 16)], (0.112 * s, 0.385, -0.277))
    rig('brows', both(lambda s: [tube([(0.112 * s - 0.05, 0.487, -0.264), (0.112 * s, 0.5, -0.266), (0.112 * s + 0.05, 0.487, -0.264)], 0.009, g, 6)]))
    rig('calm', [tube([(-0.055, 0.283, -0.283), (0, 0.262, -0.285), (0.055, 0.283, -0.283)], 0.011, g, 8)])
    rig('happy', [tube([(-0.075, 0.292, -0.281), (-0.045, 0.255, -0.284), (0, 0.243, -0.285), (0.045, 0.255, -0.284), (0.075, 0.292, -0.281), (-0.075, 0.292, -0.281)], 0.011, g, 8, 2)])
    rig('ow', [torus((0, 0.268, -0.284), 0.03, 0.01, g, rot(90, 0, 0), 18, 8)])
    dial = both(lambda s: [lathe([(0.001, 0.12), (0.055, 0.12), (0.07, 0.10), (0.07, 0.07), (0.115, 0.06), (0.125, 0.03), (0.125, -0.02)], trim() if k else dk, 'x', 24, (0.31 * s, 0.35, 0.02), rot(0, 0, 0) if s > 0 else rot(0, 180, 0)) for k in (1,)]
                + [tube([(0.36 * s, 0.42, 0.04), (0.40 * s, 0.6, 0.07)], [0.016, 0.012], chrome(), 8)])
    rivets = [ell((x * 0.27, y, -0.262), 0.014, chrome(), None, 8) for x in (-1, 1) for y in (0.135, 0.545)]
    vents = [box((k * 0.042, 0.128, -0.285), (0.011, 0.028, 0.012), dk, 0.006) for k in range(-2, 3)]
    neck = [torus((0, 0.0 + 0.03 * k, 0.03), 0.10 - 0.004 * k, 0.02, dk, None, 20, 6) for k in range(3)]
    top = [lathe([(0.001, 0.05), (0.09, 0.045), (0.12, 0.02), (0.13, -0.02)], dk, 'y', 24, (0, 0.605, 0.02))]
    lid = both(lambda s: tube([(0.112 * s - 0.048, 0.385, -0.29), (0.112 * s + 0.048, 0.385, -0.29)], 0.012, g, 6)) + [ell((0, 0.385, -0.225), (0.215, 0.085, 0.068), M('cog screen', 0x05080D, 0.06), None, 20)]
    head(n, [b, scr] + dial + rivets + vents + neck + top, lid)
    group(f'{n}.ear_l', [tube([(0, 0, 0), (0, 0.1, 0.0), (0, 0.2, 0)], [0.018, 0.012, 0.01], chrome(), 8), ell((0, 0.235, 0), 0.05, g2, None, 16), torus((0, 0.19, 0), 0.026, 0.009, chrome(), None, 14, 6)], (0, 0, 0), (0, 0.64, 0.02))
    torso(n, 0.6, 1.02, [box((0, 0.76, 0.355), (0.14, 0.13, 0.05), dk, 0.03)]); arms(n, 0x39434F)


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


CAST = dict(fennick=(fennick, 0xF2541B, 0xFFE9C9), cog=(cog, 0x1697C9, 0xFF8A1F), zib=(zib, 0xE5348B, 0x54F0C4),
            lottie=(lottie, 0x16B3A6, 0xFFB3CF), finley=(finley, 0x0E6FB8, 0xF2F6FA), trixie=(trixie, 0xF06A9B, 0xB9F04A))


def livery(p, t):
    for m in bpy.data.materials:
        c = p if m.name.startswith('PAINT') else t if m.name.startswith('TRIM') else None
        if c is not None:
            mx = next(n for n in m.node_tree.nodes if n.type == 'MIX')
            [i for i in mx.inputs if i.type == 'RGBA'][0].default_value = (*lin(c), 1)


def pose(n):
    """Preview: head on the shoulders, arms on an imaginary wheel."""
    for o in bpy.data.objects:
        k = o.name.split('.')[-1]
        if k in ('head', 'glass', 'jaw', 'brows', 'calm', 'happy', 'ow', 'iris_l', 'iris_r', 'ear_l', 'ear_r'):
            o.location += C @ V((0, 1.0, 0.14))
        # Only one mouth at a time, and eyes open
        o.hide_render = k in ('lids', 'happy', 'ow')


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
        studio((512, 512), (0.75, 1.45, -2.6), (0, 1.36, 0.1), 75, int(a[2]) if len(a) > 2 else 24, True, 1.1)
        D = bpy.data.objects
        if len(a) > 3:
            # Try another face: happy, ow or lids
            for k in (a[3], 'calm'):
                if f'{n}.{k}' in D:
                    D[f'{n}.{k}'].hide_render = k == 'calm'
        for k in ('arm', 'hand'):
            D[f'{n}.{k}'].hide_render = True
        shoot(a[1])
