"""Kart bodies, wheels and wings. Axles sit at z -0.78 and 0.72; the ground is y = 0."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *

HEAD, TAIL = 0xFFF3CC, 0xFF2A18


def lamp(): return M('headlamp', HEAD, 0.3, 0, 8)
def tail(): return M('taillamp', TAIL, 0.3, 0, 6)
def seatm(): return M('seat', 0x2A2C36, 0.75)
def glass(): return M('glass', 0x16222E, 0.05, 0.2)


def coil(a, b, r, m, turns=5):
    a, b = V(a), V(b)
    ax = (b - a).normalized()
    x = ax.cross(V((0, 0, 1))).normalized()
    y = ax.cross(x)
    n = turns * 8
    return tube([a + (b - a) * (k / n) + (x * math.cos(TAU * k / 8) + y * math.sin(TAU * k / 8)) * r for k in range(n + 1)], 0.012, m, 5, 1)


def chassis(pan=0.5):
    p = [box((0, 0.225, 0.0), (pan, 0.045, 1.0), dark(), 0.04, None, 2, (0.92, 0.97)),
         box((0, 0.42, 0.36), (0.27, 0.05, 0.22), seatm(), 0.04, rot(-6, 0, 0), 3),
         box((0, 0.70, 0.49), (0.26, 0.30, 0.055), seatm(), 0.05, rot(12, 0, 0), 4),
         box((0, 0.70, 0.445), (0.15, 0.25, 0.03), trim(), 0.025, rot(12, 0, 0), 3),
         tube([(0, 0.46, -0.52), (0, 0.72, -0.24)], 0.026, steel(), 10)]
    for s in (-1, 1):
        for z, y, w in ((-0.78, 0.30, 0.60), (0.72, 0.35, 0.62)):
            p += [tube([(0.2 * s, y - 0.06, z + d), (w * s, y - 0.02, z)], 0.022, steel(), 8) for d in (-0.14, 0.14)]
            p += [tube([(0.2 * s, y + 0.08, z), (w * s, y + 0.05, z)], 0.02, steel(), 8), coil((0.42 * s, y + 0.15, z), (0.57 * s, y + 0.01, z), 0.036, trim(), 4)]
            p += [lathe([(0.001, 0.02), (0.15, 0.02), (0.15, -0.02), (0.001, -0.02)], M('brake disc', 0x8F949C, 0.3, 1.0), 'x', 24, ((w - 0.03) * s, y, z)),
                  box(((w - 0.03) * s, y + 0.11, z + 0.05), (0.035, 0.05, 0.07), M('caliper', 0xE0352B, 0.35), 0.015)]
        p.append(box((0.34 * s, 0.225, -0.02), (0.03, 0.05, 0.95), chrome(), 0.02))
    return p


def pipe(pts, r, tip=1.35):
    a, b = V(pts[-2]), V(pts[-1])
    d = (b - a).normalized()
    q = V((0, 0, 1)).rotation_difference(d).to_matrix()
    return [tube(pts, r, chrome(), 14, 5, cap=False),
            lathe([(r * 0.9, -0.05), (r * tip, 0), (r * tip * 1.05, 0.05), (r * tip * 0.85, 0.05), (r * 0.8, -0.03), (0.001, -0.03)], chrome(), 'z', 20, b, q),
            ell(b - d * 0.015, (r * 0.86,) * 3, M('soot', 0x070708, 0.95), None, 10)]


def engine(z=0.80, y=0.5, w=0.24, heads=3):
    p = [box((0, y, z), (w, 0.15, 0.2), M('engine block', 0x3B3F49, 0.45, 0.7), 0.04, None, 3)]
    for s in (-1, 1):
        p.append(box((w * 0.62 * s, y + 0.17, z), (0.075, 0.06, 0.19), chrome(), 0.03, rot(0, 0, -s * 22), 3))
        for k in range(heads):
            zz = z - 0.13 + 0.26 * k / max(1, heads - 1)
            p.append(tube([(w * 0.95 * s, y + 0.09, zz), ((w + 0.09) * s, y + 0.02, zz + 0.03), ((w + 0.11) * s, y - 0.06, zz + 0.12)], 0.026, chrome(), 8))
    for k in range(3):
        p += [lathe([(0.03, 0), (0.035, 0.05), (0.062, 0.1), (0.052, 0.1), (0.028, 0.04), (0.001, 0.04)], chrome(), 'y', 16, (0, y + 0.15, z - 0.12 + 0.12 * k))]
    return p


def number(c, r_, s=0.15):
    return [lathe([(0.001, 0.008), (s * 0.96, 0.008), (s, 0), (s * 0.9, -0.01)], M('roundel', 0xF7F7F2, 0.35), 'z', 28, c, r_ @ rot(0, 180, 0)),
            lathe([(s * 0.97, 0.004), (s * 1.12, 0.004), (s * 1.12, -0.008), (s * 0.97, -0.008)], black(), 'z', 28, c, r_ @ rot(0, 180, 0), closed=True)]


def on_top(body, z, s):
    """Number roundel lying on a body's upper surface."""
    hit = body.ray_cast(C @ V((0, 3, z)), C @ V((0, -1, 0)))
    p, n = Ci @ hit[1], Ci @ hit[2]
    q = V((0, 0, -1)).rotation_difference(n).to_matrix()
    return number(p + n * 0.012, q, s)


def cockpit(z0=-0.62, z1=0.46, w=0.36, y=0.75, d=0.42):
    return loft([(z0, y, w * 0.55, d, 0.3), (z0 + 0.12, y, w * 0.85, d, 0.4), (-0.1, y, w, d, 0.5), (z1 - 0.12, y, w * 0.95, d, 0.5), (z1, y, w * 0.8, d, 0.4)], seatm(), 24, 3)


def rim_roll(w=0.36, y=0.6, z0=-0.62, z1=0.46, r=0.026):
    """Padded lip around the cockpit."""
    pts = [(math.sin(a) * w * 0.97, y + 0.05 * math.cos(a), (z0 + z1) / 2 - math.cos(a) * (z1 - z0) / 2 * 0.98) for a in [TAU * k / 24 for k in range(25)]]
    return tube(pts, r, rubber(), 8, 2)


def dart():
    b = loft([(-1.40, 0.30, 0.07, 0.05, 0.1), (-1.30, 0.32, 0.17, 0.085, 0.25), (-1.05, 0.37, 0.27, 0.13, 0.35), (-0.72, 0.43, 0.36, 0.18, 0.4),
              (-0.2, 0.47, 0.43, 0.215, 0.45), (0.3, 0.50, 0.42, 0.23, 0.45), (0.66, 0.53, 0.35, 0.22, 0.4), (0.92, 0.53, 0.26, 0.16, 0.35)], paint(), 32, 6)
    b = cut(b, cockpit(y=0.95, d=0.5), 30, 0.014)
    p = [b, rim_roll(0.355, 0.645)] + chassis(0.46) + engine(0.98, 0.52, 0.2)
    pods = []
    for s in (-1, 1):
        o = loft([(-0.46, 0.38, 0.13, 0.11, 0.6, 0.53 * s), (-0.38, 0.39, 0.16, 0.14, 0.55, 0.54 * s), (0.05, 0.40, 0.17, 0.15, 0.5, 0.56 * s), (0.36, 0.40, 0.12, 0.12, 0.4, 0.52 * s), (0.5, 0.40, 0.03, 0.05, 0.2, 0.46 * s)], paint(), 28, 5)
        o = cut(o, box((0.54 * s, 0.39, -0.46), (0.105, 0.085, 0.10), dark(), 0.03), 30, 0.008)
        o = cut(o, box((0.72 * s, 0.47, 0.02), (0.05, 0.02, 0.30), black(), 0.012, rot(4, 0, 0)), 30, 0.005)
        pods.append(o)
        p += [box((0.54 * s, 0.355 + 0.04 * k, -0.435), (0.10, 0.006, 0.03), chrome(), 0.004) for k in range(3)]
        p += [box((0.55 * s, 0.245, 0.03), (0.2, 0.018, 0.46), trim(), 0.015, None, 3)]
        p += pipe([(0.2 * s, 0.55, 0.9), (0.33 * s, 0.50, 1.02), (0.36 * s, 0.56, 1.18), (0.36 * s, 0.63, 1.32)], 0.052)
        p += [ell((0.205 * s, 0.405, -1.14), (0.062, 0.045, 0.06), lamp(), rot(0, -s * 25, 0), 16), tube([(0.13 * s, 0.445, -1.19), (0.215 * s, 0.462, -1.15), (0.285 * s, 0.425, -1.07)], 0.016, dark(), 8),
              tube([(0.40 * s, 0.66, -0.36), (0.50 * s, 0.75, -0.38)], 0.012, steel(), 6), ell((0.53 * s, 0.77, -0.38), (0.07, 0.045, 0.03), trim(), None, 16), ell((0.53 * s, 0.77, -0.36), (0.058, 0.035, 0.025), chrome(), None, 14),
              ell((0.23 * s, 0.53, 1.09), (0.055, 0.035, 0.03), tail(), None, 12)]
    p += pods
    p += on_top(b, -0.92, 0.13)
    # Front wing with end plates
    p += [loft([(-0.10, 0, 0.62, 0.006, 0.7), (-0.05, 0.012, 0.64, 0.022, 0.7), (0.06, 0.016, 0.64, 0.018, 0.7), (0.13, 0.024, 0.60, 0.004, 0.7)], trim(), 28, 3)]
    move(p[-1], (0, 0.20, -1.30))
    p += both(lambda s: plate([(-0.17, -0.07), (0.15, -0.07), (0.18, 0.09), (-0.08, 0.06)], 0.022, paint(), rot(0, 90, 0), (0.64 * s, 0.25, -1.30), 0.008))
    p += both(lambda s: box((0.12 * s, 0.26, -1.30), (0.015, 0.06, 0.05), dark(), 0.008))
    # Roll hoop
    p += [tube([(-0.25, 0.62, 0.62), (-0.23, 1.02, 0.63), (0, 1.13, 0.64), (0.23, 1.02, 0.63), (0.25, 0.62, 0.62)], 0.03, chrome(), 12)]
    return group('body.dart', p)


def brute():
    b = loft([(-1.30, 0.44, 0.40, 0.10, 0.75), (-1.24, 0.46, 0.46, 0.17, 0.75), (-0.95, 0.50, 0.47, 0.20, 0.7), (-0.5, 0.52, 0.47, 0.22, 0.65), (0.0, 0.50, 0.50, 0.22, 0.65), (0.5, 0.52, 0.50, 0.23, 0.65), (0.95, 0.54, 0.46, 0.2, 0.7), (1.06, 0.53, 0.40, 0.13, 0.7)], paint(), 32, 6)
    b = cut(b, cockpit(y=0.98, d=0.5, w=0.38), 30, 0.014)
    b = cut(b, box((0, 0.43, -1.32), (0.36, 0.10, 0.10), black(), 0.03, None, 3), 30, 0.01)
    p = [b, rim_roll(0.375, 0.66)] + chassis(0.48)
    p += [box((0.075 * k, 0.43, -1.255), (0.016, 0.095, 0.02), chrome(), 0.008) for k in range(-4, 5)]
    for s in (-1, 1):
        # Bulging arches, open over the wheels
        for z, w, h, r in ((-0.78, 0.15, 0.22, 0.42), (0.72, 0.17, 0.25, 0.49)):
            y = 0.30 if z < 0 else 0.36
            o = lathe([(r - 0.045, -w), (r, -w), (r + 0.05, -w * 0.6), (r + 0.06, 0), (r + 0.05, w * 0.6), (r, w), (r - 0.045, w)], paint(), 'x', 40, (0.70 * s, y, z), None, closed=True)
            o = cut(o, box((0.7 * s, y - 0.42, z), (0.5, 0.5, 1), dark(), 0), 30, 0.01)
            p.append(o)
            p += [ell((0.70 * s + w * 1.02 * s, y + (r + 0.012) * math.cos(a), z + (r + 0.012) * math.sin(a)), 0.017, chrome(), None, 8) for a in (-1.1, -0.55, 0, 0.55, 1.1)]
        p += [lathe([(0.001, 0.045), (0.05, 0.04), (0.092, 0.012), (0.10, -0.01), (0.09, -0.04)], lamp(), 'z', 24, (0.31 * s, 0.60, -1.235), rot(0, 180, 0)), torus((0.31 * s, 0.60, -1.225), 0.105, 0.02, chrome(), rot(90, 0, 0), 28, 8)]
        p += [box((0.33 * s, 0.56, 1.055), (0.085, 0.045, 0.02), tail(), 0.015)]
        p += [tube([(0.56 * s, 0.30, -0.36), (0.66 * s, 0.26, -0.2), (0.66 * s, 0.26, 0.14), (0.56 * s, 0.30, 0.26)], 0.055, chrome(), 14)]
        for k in range(3):
            p += pipe([(0.42 * s, 0.56, -0.95 + 0.13 * k), (0.52 * s, 0.60, -0.93 + 0.13 * k), (0.56 * s, 0.74, -0.90 + 0.13 * k)], 0.034, 1.25)
        p += [box((0.505 * s, 0.56, 0.15), (0.012, 0.03, 0.30), trim(), 0.008)]
    # Bull bar, hood scoop and blower
    p += [tube([(-0.44, 0.24, -1.33), (-0.40, 0.24, -1.42), (0.40, 0.24, -1.42), (0.44, 0.24, -1.33)], 0.052, chrome(), 14)] + both(lambda s: tube([(0.2 * s, 0.22, -1.40), (0.2 * s, 0.5, -1.42), (0.14 * s, 0.6, -1.36)], 0.03, chrome(), 10))
    sc = loft([(-1.0, 0.78, 0.13, 0.06, 0.6), (-0.95, 0.79, 0.16, 0.09, 0.6), (-0.72, 0.76, 0.17, 0.09, 0.5), (-0.60, 0.70, 0.13, 0.05, 0.4)], trim(), 24, 4)
    p += [cut(sc, box((0, 0.795, -1.0), (0.115, 0.055, 0.09), black(), 0.02), 30, 0.006)]
    p += [box((0, 0.80, 0.80), (0.28, 0.05, 0.2), dark(), 0.03)] + engine(0.80, 0.72, 0.2, 4)
    p += [tube([(-0.36, 0.66, 0.55), (-0.34, 1.12, 0.60), (0.34, 1.12, 0.60), (0.36, 0.66, 0.55)], 0.036, dark(), 12)] + [lathe([(0.001, 0.03), (0.05, 0.02), (0.06, -0.03)], lamp(), 'z', 18, (0.13 * k, 1.17, 0.58), rot(0, 180, 0)) for k in (-1.5, -0.5, 0.5, 1.5)]
    p += pipe([(0.2, 0.32, 0.9), (0.24, 0.28, 1.05), (0.24, 0.28, 1.2)], 0.06) + pipe([(-0.2, 0.32, 0.9), (-0.24, 0.28, 1.05), (-0.24, 0.28, 1.2)], 0.06)
    return group('body.brute', p)


def comet():
    b = loft([(-1.52, 0.34, 0.05, 0.03, 0.0), (-1.38, 0.36, 0.22, 0.08, 0.0), (-1.05, 0.40, 0.42, 0.14, 0.05), (-0.6, 0.45, 0.50, 0.19, 0.1), (0.0, 0.49, 0.47, 0.23, 0.15), (0.5, 0.52, 0.45, 0.25, 0.1), (0.95, 0.53, 0.34, 0.2, 0.05), (1.22, 0.53, 0.2, 0.12, 0.0)], paint(), 36, 7)
    b = cut(b, cockpit(y=1.0, d=0.5), 30, 0.014)
    p = [b, rim_roll(0.355, 0.675)] + chassis(0.42)
    ws = loft([(-0.68, 0.60, 0.20, 0.02, 0.0), (-0.60, 0.66, 0.31, 0.10, 0.0), (-0.44, 0.74, 0.34, 0.14, 0.0), (-0.36, 0.78, 0.33, 0.13, 0.0)], glass(), 28, 4)
    p += [cut(ws, box((0, 0.66, -0.22), (0.31, 0.24, 0.25), glass(), 0.0), 30)]
    p += [tube([(0.335 * math.cos(a), 0.775 + 0.135 * math.sin(a), -0.365) for a in [math.pi * k / 12 for k in range(13)]], 0.013, chrome(), 8, 2)]
    for s in (-1, 1):
        # Faired wheels, like little torpedoes
        for z, y, r, w in ((-0.78, 0.36, 0.36, 0.15), (0.72, 0.42, 0.42, 0.17)):
            o = loft([(z - r * 1.55, y - 0.06, 0.02, 0.02, 0, 0.74 * s), (z - r, y, w * 0.8, r * 0.62, 0, 0.74 * s), (z, y + 0.05, w * 1.12, r * 0.92, 0, 0.74 * s), (z + r, y + 0.02, w * 0.85, r * 0.6, 0, 0.74 * s), (z + r * 1.9, y + 0.06, 0.015, 0.03, 0, 0.74 * s)], paint(), 28, 5)
            o = cut(o, lathe([(0.001, 0.4), (r * 1.04, 0.4), (r * 1.04, -0.4), (0.001, -0.4)], dark(), 'x', 32, (0.78 * s, y - 0.06, z)), 30, 0.01)
            o = cut(o, box((0.74 * s, y - 0.5, z), (0.4, 0.42, 1.2), dark(), 0), 30, 0.01)
            p.append(o)
            p.append(loft([(z - 0.16, y + 0.02, 0.1, 0.022, 0.2, 0.52 * s), (z - 0.05, y + 0.02, 0.17, 0.045, 0.2, 0.52 * s), (z + 0.14, y + 0.02, 0.17, 0.014, 0.2, 0.52 * s)], trim(), 18, 3))
        p += [ell((0.27 * s, 0.445, -1.18), (0.075, 0.03, 0.12), lamp(), rot(-10, -s * 32, 0), 18)]
        p += [lathe([(0.13, -0.30), (0.17, -0.2), (0.18, 0.05), (0.15, 0.22), (0.12, 0.22), (0.12, 0.05), (0.03, 0.0), (0.001, -0.02)], chrome(), 'z', 28, (0.27 * s, 0.72, 0.98)),
              ell((0.27 * s, 0.72, 1.06), (0.115, 0.115, 0.06), M('jet core', 0xFF8A2A, 0.3, 0, 5), None, 18), torus((0.27 * s, 0.72, 0.90), 0.176, 0.016, trim(), rot(90, 0, 0), 28, 8),
              ell((0.27 * s, 0.72, 0.68), (0.10, 0.10, 0.13), dark(), None, 16)]
        p += [tube([(0.44 * s, 0.50, -0.55), (0.475 * s, 0.53, 0.0), (0.42 * s, 0.57, 0.6)], [0.004, 0.02, 0.004], trim(), 8)]
    p += [ell((0, 0.61, 1.1), (0.1, 0.05, 0.12), tail(), None, 16), tube([(0, 0.76, 0.56), (0, 0.80, 0.8), (0, 0.66, 1.18)], [0.1, 0.09, 0.01], paint(), 16)]
    p += on_top(b, -0.98, 0.15)
    return group('body.comet', p)


def bubble():
    b = loft([(-1.22, 0.42, 0.20, 0.13, 0.1), (-1.12, 0.44, 0.34, 0.20, 0.15), (-0.75, 0.48, 0.44, 0.25, 0.15), (-0.2, 0.47, 0.50, 0.26, 0.2), (0.4, 0.49, 0.52, 0.28, 0.2), (0.85, 0.50, 0.44, 0.25, 0.1), (1.12, 0.48, 0.24, 0.14, 0.0)], paint(), 36, 6)
    tint(b, lambda p, n, c: c)
    b = cut(b, cockpit(y=1.0, d=0.52, w=0.38), 30, 0.014)
    p = [b, rim_roll(0.375, 0.67)] + chassis(0.42)
    # Two-tone lower skirt, grille, and round everything
    p += [tube([(0.52 * math.sin(a), 0.37, -0.08 - 1.14 * math.cos(a)) for a in [math.radians(-150 + 300 * k / 24) for k in range(25)]], 0.032, chrome(), 10, 2)]
    p += [ell((0, 0.45, -1.205), (0.17, 0.085, 0.05), black(), None, 20), torus((0, 0.45, -1.21), 0.17, 0.018, chrome(), rot(90, 0, 0) , 32, 8)]
    deform(p[-1], lambda q: V((q.x, 0.45 + (q.y - 0.45) * 0.52, q.z)))
    p += [box((0, 0.45 + 0.035 * k, -1.245), (0.145 - 0.05 * abs(k), 0.006, 0.012), chrome(), 0.004) for k in (-1, 0, 1)]
    for s in (-1, 1):
        for z, y, r, w in ((-0.78, 0.33, 0.40, 0.17), (0.72, 0.39, 0.46, 0.19)):
            o = ell((0.68 * s, y + 0.05, z), (w * 1.35, r * 0.98, r * 1.25), trim(), None, 32)
            o = cut(o, lathe([(0.001, 0.4), (r * 0.98, 0.4), (r * 0.98, -0.4), (0.001, -0.4)], dark(), 'x', 32, (0.84 * s, y - 0.03, z)), 30, 0.012)
            o = cut(o, box((0.7 * s, y - 0.45, z), (0.5, 0.42, 1), dark(), 0), 30, 0.01)
            p.append(o)
        p += [lathe([(0.02, 0.16), (0.07, 0.10), (0.10, 0.02), (0.105, -0.03), (0.09, -0.04)], paint(), 'z', 24, (0.33 * s, 0.66, -1.0)), lathe([(0.001, 0.035), (0.05, 0.03), (0.088, 0.0)], lamp(), 'z', 24, (0.33 * s, 0.66, -1.04), rot(0, 180, 0)), torus((0.33 * s, 0.66, -1.035), 0.097, 0.016, chrome(), rot(90, 0, 0), 28, 8)]
        p += [box((0.60 * s, 0.24, -0.02), (0.13, 0.022, 0.36), rubber(), 0.02, None, 3), box((0.60 * s, 0.262, -0.02), (0.10, 0.008, 0.30), chrome(), 0.004)]
        p += [lathe([(0.001, 0.05), (0.04, 0.045), (0.055, 0.0)], tail(), 'z', 18, (0.30 * s, 0.52, 1.02)), torus((0.30 * s, 0.52, 1.03), 0.056, 0.012, chrome(), rot(90, 0, 0), 20, 6)]
        p += pipe([(0.16 * s, 0.30, 0.85), (0.18 * s, 0.27, 1.05), (0.18 * s, 0.27, 1.22)], 0.05)
    p += on_top(b, -0.84, 0.13)
    # Little windscreen and spare wheel
    p += [tube([(0.30 * math.cos(a), 0.68 + 0.17 * math.sin(a), -0.55 + 0.05 * math.sin(a)) for a in [math.pi * k / 12 for k in range(13)]], 0.016, chrome(), 8, 2), ell((0, 0.68, -0.55), (0.29, 0.165, 0.012), glass(), rot(-14, 0, 0), 24)]
    p += [torus((0, 0.70, 0.92), 0.15, 0.06, rubber(), rot(68, 0, 0), 28, 10), ell((0, 0.70, 0.92), (0.10, 0.03, 0.10), chrome(), rot(68, 0, 0), 18)]
    return group('body.bubble', p)


# ---- wheels: radius 1, axle along X, outer face at +X ----------------------

def tyre(w=0.42, shoulder=0.12, prof=0.72):
    r = [(prof, -w), (0.88, -w * 1.06), (0.965, -w * 0.96), (1.0, -w * 0.96 + shoulder * 1.4), (1.0, w * 0.96 - shoulder * 1.4), (0.965, w * 0.96), (0.88, w * 1.06), (prof, w), (prof - 0.04, w * 0.7), (prof - 0.04, -w * 0.7)]
    return lathe(r, rubber(), 'x', 40, closed=True, deg=50)


def barrel(m, r=0.70, w=0.40):
    return lathe([(r, -w), (r + 0.03, -w * 1.02), (r - 0.05, -w * 0.9), (r - 0.09, 0), (r - 0.05, w * 0.88), (r + 0.03, w * 1.03), (r, w), (r - 0.06, w * 0.95)], m, 'x', 40, closed=True)


def nuts(x, r, n=5):
    return [lathe([(0.001, 0.03), (0.028, 0.03), (0.034, 0)], steel(), 'x', 6, (x, r * math.cos(TAU * k / n), r * math.sin(TAU * k / n))) for k in range(n)]


def wheels():
    # Street: five split spokes
    p = [tyre(), barrel(chrome())]
    p += [box(rot(360 * k / 24, 0, 0) @ V((x, 0.995, 0)), (0.13, 0.012, 0.018), dark(), 0.004, rot(360 * k / 24, 0, 0) @ rot(0, 28 * (1 if x > 0 else -1), 0), 1) for k in range(24) for x in (-0.17, 0.17)]
    p += [tube([rot(72 * k + d * 9, 0, 0) @ V((0.30, 0.10, 0)), rot(72 * k + d * 13, 0, 0) @ V((0.37, 0.38, 0)), rot(72 * k + d * 15, 0, 0) @ V((0.33, 0.68, 0))], [0.07, 0.05, 0.055], chrome(), 8, 3) for k in range(5) for d in (-1, 1)]
    p += [lathe([(0.001, 0.13), (0.09, 0.12), (0.15, 0.04), (0.17, -0.05)], trim(), 'x', 24, (0.30, 0, 0))] + nuts(0.37, 0.2)
    p += [torus((0.435, 0, 0), 0.86, 0.012, trim(), rot(0, 0, 90), 48, 6, 1.0)]
    group('wheel.street', p)
    # Mudder: chunky lugs and a beadlock ring
    p = [tyre(0.50, 0.10, 0.66), barrel(dark(), 0.64, 0.46)]
    for k in range(16):
        q = rot(360 * k / 16, 0, 0)
        p += [box(q @ V((0.27 * s, 1.0, 0.09 * s)), (0.20, 0.055, 0.105), rubber(), 0.025, q @ rot(0, 14 * s, 0), 1, (0.88, 0.8)) for s in (-1, 1)]
        p += [box(q @ V((0.53 * s, 0.90, 0.09 * s)), (0.028, 0.09, 0.10), rubber(), 0.02, q, 1) for s in (-1, 1)]
    p += [lathe([(0.56, 0.0), (0.69, 0.0), (0.70, 0.05), (0.66, 0.08), (0.58, 0.07)], paint(), 'x', 40, (0.42, 0, 0), None, closed=True)]
    p += [lathe([(0.001, 0.02), (0.02, 0.02), (0.026, 0)], chrome(), 'x', 6, (0.495, 0.625 * math.cos(TAU * k / 14), 0.625 * math.sin(TAU * k / 14))) for k in range(14)]
    p += [box(rot(60 * k, 0, 0) @ V((0.36, 0.36, 0)), (0.05, 0.27, 0.11), steel(), 0.035, rot(60 * k, 0, 0), 2, (1, 1.3)) for k in range(6)]
    p += [lathe([(0.001, 0.16), (0.1, 0.15), (0.16, 0.08), (0.18, -0.04)], trim(), 'x', 24, (0.36, 0, 0))]
    group('wheel.mudder', p)
    # Turbine: swept blades under a rim band
    p = [tyre(0.40, 0.10, 0.78), barrel(steel(), 0.76, 0.38)]
    p += [tube([rot(30 * k, 0, 0) @ V((0.29, 0.14, 0)), rot(30 * k + 14, 0, 0) @ V((0.36, 0.42, 0)), rot(30 * k + 34, 0, 0) @ V((0.30, 0.74, 0))], [0.05, 0.085, 0.10], chrome() if k % 2 else trim(), 8, 4, flat=0.35) for k in range(12)]
    p += [lathe([(0.001, 0.2), (0.06, 0.18), (0.14, 0.09), (0.18, 0.0)], paint(), 'x', 28, (0.30, 0, 0)), torus((0.37, 0, 0), 0.765, 0.03, chrome(), rot(0, 0, 90), 48, 8)]
    p += [lathe([(0.999, x - 0.02), (0.985, x), (0.999, x + 0.02)], dark(), 'x', 40) for x in (-0.2, 0, 0.2)]
    group('wheel.turbine', p)
    # Halo: hubless ring of light
    g = M('halo glow', 0x4DE8FF, 0.3, 0, 5)
    p = [tyre(0.38, 0.12, 0.80), barrel(dark(), 0.78, 0.36)]
    p += [torus((0.385, 0, 0), 0.70, 0.035, g, rot(0, 0, 90), 48, 8), torus((-0.385, 0, 0), 0.70, 0.03, g, rot(0, 0, 90), 40, 6)]
    p += [box(rot(120 * k, 0, 0) @ V((0.27, 0.36, 0)), (0.045, 0.36, 0.075), paint(), 0.03, rot(120 * k, 0, 0), 3, (1, 0.6)) for k in range(3)]
    p += [box(rot(120 * k, 0, 0) @ V((0.325, 0.40, 0)), (0.008, 0.24, 0.016), g, 0.006, rot(120 * k, 0, 0), 1) for k in range(3)]
    p += [lathe([(0.001, 0.09), (0.10, 0.08), (0.17, 0.02), (0.18, -0.06)], chrome(), 'x', 28, (0.30, 0, 0)), torus((0.375, 0, 0), 0.115, 0.016, g, rot(0, 0, 90), 28, 6)]
    p += [box(rot(360 * k / 30, 0, 0) @ V((0, 0.997, 0)), (0.26, 0.01, 0.015), dark(), 0.004, rot(360 * k / 30, 0, 0), 1) for k in range(30)]
    group('wheel.halo', p)


# ---- rear wings ------------------------------------------------------------

def foil(w, c, t, m, at, tilt=0):
    o = loft([(-c, 0, w, t * 0.25, 0.8), (-c * 0.7, 0.006, w, t, 0.8), (0, 0.004, w, t * 0.85, 0.8), (c, 0, w * 0.98, t * 0.12, 0.8)], m, 28, 4)
    return move(o, at, rot(tilt, 0, 0))


def wings():
    p = [foil(0.70, 0.17, 0.035, paint(), (0, 1.06, 1.08), 10), foil(0.70, 0.085, 0.02, trim(), (0, 1.17, 1.24), 26)]
    p += both(lambda s: plate([(-0.24, -0.14), (0.16, -0.14), (0.26, 0.18), (0.10, 0.20), (-0.22, 0.06)], 0.03, trim(), rot(0, -90, 0), (0.71 * s, 1.07, 1.10), 0.012))
    p += both(lambda s: tube([(0.24 * s, 0.60, 0.88), (0.27 * s, 0.85, 1.0), (0.30 * s, 1.04, 1.08)], [0.032, 0.026, 0.026], dark(), 10, flat=0.6))
    group('wing.blade', p)
    p = []
    for s in (-1, 1):
        f = plate([(-0.02, 0.0), (0.30, 0.02), (0.62, 0.46), (0.60, 0.52), (0.42, 0.50), (0.18, 0.24)], 0.055, paint(), rot(0, -90, 0) @ rot(0, 0, 0), (0.40 * s, 0.60, 0.62), 0.02, 3)
        f = deform(f, lambda q: V((q.x + 0.32 * s * max(0, q.y - 0.6), q.y, q.z)))
        g = plate([(0.40, 0.42), (0.60, 0.50), (0.62, 0.46), (0.56, 0.38)], 0.072, trim(), rot(0, -90, 0), (0.40 * s, 0.60, 0.62), 0.015)
        g = deform(g, lambda q: V((q.x + 0.32 * s * max(0, q.y - 0.6), q.y, q.z)))
        p += [f, g, ell((0.575 * s, 1.13, 1.235), (0.02, 0.02, 0.03), tail(), None, 10)]
    p += [foil(0.42, 0.10, 0.02, dark(), (0, 0.78, 1.08), 8)]
    group('wing.fins', p)
    p = [lathe([(0.10, -0.34), (0.17, -0.28), (0.19, 0.0), (0.18, 0.24), (0.14, 0.34), (0.11, 0.34), (0.12, 0.2), (0.02, 0.1), (0.001, 0.1)], paint(), 'z', 32, (0, 1.03, 1.02)),
         ell((0, 1.03, 0.72), (0.08, 0.08, 0.12), chrome(), None, 18), ell((0, 1.03, 1.27), (0.11, 0.11, 0.05), M('jet core', 0xFF8A2A, 0.3, 0, 5), None, 18), torus((0, 1.03, 0.70), 0.13, 0.03, chrome(), rot(90, 0, 0), 32, 8), torus((0, 1.03, 1.18), 0.18, 0.022, trim(), rot(90, 0, 0), 32, 8)]
    p += [box(rot(0, 0, 60 * k) @ V((0.11, 0, 0)) + V((0, 1.03, 0.74)), (0.055, 0.008, 0.03), steel(), 0.004, rot(0, 0, 60 * k), 1) for k in range(6)]
    p += both(lambda s: foil(0.17, 0.12, 0.022, trim(), (0.34 * s, 1.03, 1.06), 6)) + [tube([(0, 0.62, 0.9), (0, 0.9, 1.0)], [0.075, 0.05], dark(), 12, flat=0.5)]
    p += both(lambda s: ell((0.52 * s, 1.03, 1.08), (0.026, 0.055, 0.12), paint(), None, 14))
    group('wing.jet', p)
    p = [move(loft([(-0.12, 0, 0.40, 0.02, 0.4), (0.0, 0.02, 0.45, 0.04, 0.4), (0.14, 0.08, 0.47, 0.03, 0.4), (0.20, 0.11, 0.46, 0.008, 0.4)], paint(), 28, 5), (0, 0.70, 0.98))]
    p += [tube([(0.46 * math.cos(a), 0.795 + 0.012 * math.sin(a), 1.175) for a in [math.pi * k / 10 for k in range(11)]], 0.012, trim(), 8, 1), box((0, 0.74, 1.13), (0.20, 0.018, 0.012), tail(), 0.008)]
    p += both(lambda s: tube([(0.14 * s, 0.66, 1.0), (0.14 * s, 0.72, 1.02)], 0.03, dark(), 8))
    p += [tube([(0.36, 0.66, 0.85), (0.40, 1.2, 0.98), (0.42, 1.62, 1.12)], [0.012, 0.008, 0.006], chrome(), 6), plate([(0, 0), (0.30, -0.07), (0.0, -0.17)], 0.012, trim(), rot(0, -78, 0), (0.42, 1.60, 1.12), 0.004)]
    group('wing.duck', p)


def steering():
    p = [torus((0, 0, 0), 0.155, 0.026, rubber(), rot(90, 0, 0), 32, 10), ell((0, 0, 0.012), (0.05, 0.05, 0.022), trim(), None, 16)]
    p += [tube([(0, 0, 0.01), rot(0, 0, a) @ V((0.15, 0, 0))], 0.016, chrome(), 8, flat=0.6) for a in (0, 180, 270)]
    group('steering', p)


def glider():
    """The wing that opens in flight. It hangs over the driver, nose towards -Z."""
    W, N, K = 2.25, 16, 8
    mix = lambda a, b, t: a + (b - a) * t
    def at(u, v, lift=0.0):
        a = abs(u)
        z0, z1 = -1.0 + 1.05 * a ** 1.5, 0.72 + 0.5 * a - 0.10 * abs(math.sin(u * math.pi * N / 4))
        y = 2.52 + 0.30 * (1 - a ** 2.2) - 0.05 * a + 0.13 * math.sin(math.pi * min(1, v * 1.25)) * (1 - 0.5 * a) - 0.10 * v
        return V((u * W, y + lift, mix(z0, z1, v)))
    p = []
    for i in range(N):
        # Broad stripes: trim at the tips and down the middle
        u0, u1 = -1 + 2 * i / N, -1 + 2 * (i + 1) / N
        m = trim() if i in (0, 3, 7, 8, 12, 15) else paint()
        n = 5
        vs = [at(u0 + (u1 - u0) * a / n, b / K, 0.035 * math.sin(math.pi * a / n)) for b in range(K + 1) for a in range(n + 1)]
        o = mk(vs, [(b * (n + 1) + a, (b + 1) * (n + 1) + a, (b + 1) * (n + 1) + a + 1, b * (n + 1) + a + 1) for b in range(K) for a in range(n)], m)
        mod(o, 'SOLIDIFY', thickness=0.035); bake(o)
        p.append(fix(o))
    p += [tube([at(-1 + 2 * k / 24, 0.0, 0.01) for k in range(25)], 0.045, dark(), 10, 1)]
    p += [tube([at(u, v / 6, -0.035) for v in range(7)], 0.022, steel(), 8, 1) for u in (-0.75, -0.375, 0, 0.375, 0.75)]
    p += both(lambda s: ell(at(0.99 * s, 0.35), (0.06, 0.05, 0.34), M('wing tip', 0x7FE8FF, 0.3, 0, 5), None, 14))
    # Struts down to the seat back, and a little tail fin
    p += both(lambda s: tube([at(0.375 * s, 0.22, -0.03), (0.42 * s, 1.25, 0.42), (0.33 * s, 0.55, 0.62)], 0.026, chrome(), 10, 3))
    p += both(lambda s: tube([at(0.375 * s, 0.86, -0.03), (0.40 * s, 1.30, 0.72), (0.33 * s, 0.55, 0.70)], 0.022, chrome(), 10, 3))
    p += [plate([(0.25, 0.0), (0.85, -0.06), (1.05, 0.42), (0.80, 0.40)], 0.035, trim(), rot(0, -90, 0), (0, 2.80, 0), 0.012)]
    group('glider', p)


if __name__ == '__main__':
    a = sys.argv[sys.argv.index('--') + 1:]
    reset()
    for f in (dart, brute, comet, bubble, wheels, wings, steering, glider):
        f()
    D = bpy.data.objects
    for o in D:
        if o.name.startswith('body'):
            o['ao'] = 0.55
    save('karts')
    if len(a) > 0:
        ps = [(0xF2541B, 0xFFE9C9), (0x2B62D9, 0xFFC21A), (0xE5348B, 0x54F0C4), (0x16B3A6, 0xFFF4E2)]
        bs, ws, sp = ['dart', 'brute', 'comet', 'bubble'], ['street', 'mudder', 'turbine', 'halo'], ['blade', 'duck', 'fins', 'jet']
        for o in D:
            o.hide_render = True
        studio((760, 560), (0, 0, 0), (0, 0, 1), 60, 24, False, 1.2)
        g = bpy.data.objects.new('floor', bpy.data.meshes.new('floor'))
        fl = box((0, -0.05, 0), (30, 0.05, 30), M('floor', 0x9DB7C9, 0.8), 0)
        for i in range(4):
            for m, c in (('PAINT', ps[i][0]), ('TRIM', ps[i][1])):
                mx = next(n for n in D and bpy.data.materials[m].node_tree.nodes if n.type == 'MIX')
                [k for k in mx.inputs if k.type == 'RGBA'][0].default_value = (*lin(c), 1)
            show = [D['body.' + bs[i]], D['wing.' + sp[i]]]
            st = D['steering'].copy(); st.location = C @ V((0, 0.75, -0.21)); bpy.context.scene.collection.objects.link(st)
            st.rotation_euler = (math.radians(-38), 0, 0)
            show.append(st)
            for x, z, r in ((-0.72, -0.78, 0.3), (0.72, -0.78, 0.3), (-0.76, 0.72, 0.36), (0.76, 0.72, 0.36)):
                w = D['wheel.' + ws[i]].copy()
                bpy.context.scene.collection.objects.link(w)
                w.location, w.scale = C @ V((x, r, z)), (r, r, r)
                if x < 0:
                    w.rotation_euler = (0, 0, math.pi)
                show.append(w)
            for o in show:
                o.hide_render = False
            aim((2.6, 1.9, -3.4), (0, 0.5, 0)); shoot(f'{a[0]}/kart{i}f.png')
            aim((-2.4, 1.9, 3.5), (0, 0.55, 0)); shoot(f'{a[0]}/kart{i}b.png')
            for o in show:
                o.hide_render = True
