"""Buildings, landmarks and cave things for Coral Coast.  blender -b -P riviera.py -- riviera [PREVIEW.png]"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from props import *
from math import sin, cos, pi

#        plaster   shutters  floors half width ground  roof
VILLAS = [(0xF08F78, 0x2E7F86, 4, 3.6, 'shop', 'eave'),
          (0xF7C765, 0x2F8F5B, 3, 3.2, 'arch', 'eave'),
          (0xFDEBCB, 0xD9573F, 5, 3.4, 'shop', 'terrace'),
          (0xE47B52, 0xF6E7C8, 3, 4.2, 'arch', 'eave'),
          (0xF9DDA0, 0x3A78B5, 4, 3.0, 'shop', 'eave'),
          (0xF4A9A0, 0x3C8D6E, 3, 3.8, 'arch', 'terrace'),
          (0xBFDDDA, 0xE8754A, 4, 3.4, 'arch', 'eave'),
          (0xFFF4DE, 0x2A8FB0, 3, 4.4, 'shop', 'eave')]
FLOOR, DEEP = 3.0, 3.4
OCHRE = (0xD9704A, 0xCB6242, 0xE07F52)


def arched(c, w, h, m, d=0.06, n=9):
    """An upright panel with a round head: c is the middle of its foot, h its full height."""
    p = [(-w, 0), (w, 0)] + [(w * cos(pi * k / n), h - w + w * sin(pi * k / n)) for k in range(n + 1)]
    return plate(p, d * 2, m, None, c, 0.0)


def stucco(o, k=1.0):
    """Sun-bleached, stained towards the ground and under the eaves."""
    return tint(o, lambda p, n, c: tuple(v * (0.80 + 0.20 * smooth(-0.6, 3.0, p.y)) * (0.90 + 0.17 * fbm(p, 0.5)) * k for v in c[:3]))


def window(x, y, z, sh, tr_, gl, wide=0.46, tall=0.78, head=False):
    out = [box((x, y, z - 0.03), (wide + 0.1, tall + 0.1, 0.06), tr_, 0.02, None, 1), box((x, y, z - 0.08), (wide, tall, 0.04), gl, 0, None, 1), box((x, y, z - 0.12), (0.03, tall, 0.025), tr_, 0), box((x, y + 0.15, z - 0.12), (wide, 0.025, 0.025), tr_, 0)]
    out += [box((x, y - tall - 0.13, z - 0.12), (wide + 0.2, 0.06, 0.14), tr_, 0.015, None, 1)]
    if head:
        out += [box((x, y + tall + 0.16, z - 0.10), (wide + 0.22, 0.07, 0.12), tr_, 0.02, None, 1)]
    for s in (-1, 1):
        # Shutters thrown open, with slats
        q = rot(0, 9 * s, 0)
        c = V((x + s * (wide + 0.34), y, z - 0.10))
        out.append(box(c, (0.26, tall + 0.04, 0.035), sh, 0.01, q, 1))
        o = join([box(c + V((0, -tall + 0.16 + k * (2 * tall - 0.3) / 6, -0.045)), (0.2, 0.055, 0.02), sh, 0, rot(28, 9 * s, 0), 1) for k in range(7)])
        out.append(tint(o, lambda p, n, cc: tuple(v * 0.86 for v in cc[:3])))
    return out


def villas():
    tr_, st, gl, iron = M('villa trim', 0xFFF6E3, 0.7), M('villa stone', 0xDCC39A, 0.9), M('villa glass', 0x24424F, 0.08, 0.1), M('villa iron', 0x2B3A40, 0.5, 0.4)
    for k, (wall, shut, fl, w, ground, roof) in enumerate(VILLAS):
        wm, sh, rf = M(f'villa wall{k}', wall, 0.88), M(f'villa shutter{k}', shut, 0.6), M(f'villa roof{k % 3}', OCHRE[k % 3], 0.78)
        H, z = FLOOR * fl + 0.7, -DEEP
        p = [stucco(box((0, H / 2 - 0.5, 0), (w, H / 2 + 0.5, DEEP), wm, 0.05, None, 1)), box((0, -2.1, 0), (w + 0.08, 2.2, DEEP + 0.08), st, 0.05, None, 1)]
        p += [box((0, 0.28, z - 0.06), (w + 0.04, 0.32, 0.12), st, 0.03, None, 1)]
        # The ground floor
        if ground == 'shop':
            cl, wh = sh, M('canvas white', 0xFFFAF0, 0.8)
            p += awning((0, 3.05, z), w * 1.82, 1.35, cl, wh, 7, 0.6)
            for s in (-1, 1):
                x = s * w * 0.5
                p += [box((x, 1.45, z - 0.04), (w * 0.34, 1.1, 0.07), tr_, 0.03, None, 1), box((x, 1.45, z - 0.10), (w * 0.34 - 0.12, 0.98, 0.05), lamp_glow('villa warm', 0xFFD08A, 1.6), 0, None, 1), box((x, 1.45, z - 0.15), (0.03, 0.98, 0.03), tr_, 0)]
                p += [box((x, 0.36, z - 0.42), (w * 0.34, 0.1, 0.3), M('trunk', 0x7A5636, 0.9), 0.02, None, 1)]
                p += [ell((x - w * 0.27 + w * 0.54 * j / 5, 0.58, z - 0.44 + 0.1 * (j % 2)), 0.18, M(f'fruit{(j + k) % 4}', (0xFF9F1C, 0xE8372C, 0x8AC926, 0xFFD93D)[(j + k) % 4], 0.45), None, 8) for j in range(6)]
            p += [box((0, 1.2, z - 0.05), (0.46, 1.25, 0.08), sh, 0.03, None, 1), box((0, 1.7, z - 0.12), (0.3, 0.5, 0.03), gl, 0)]
        else:
            n = 2 if w < 4 else 3
            b = w * 2 / n
            for j in range(n):
                x = -w + b * (j + 0.5)
                p += [arched((x, 0.0, z - 0.02), b * 0.39, 2.75, tr_, 0.06), arched((x, 0.0, z - 0.07), b * 0.39 - 0.17, 2.56, M('villa shade', 0x4A3526, 0.95), 0.06)]
                p += [box((x + s * b * 0.36, 1.3, z - 0.02), (0.13, 0.12, 0.16), st, 0.02, None, 1) for s in (-1, 1)]
                if (j + k) % 2:
                    p += [arched((x, 0, z - 0.12), b * 0.39 - 0.24, 2.44, sh, 0.05)] + [box((x, 1.2, z - 0.18), (0.03, 1.1, 0.02), M('villa shade', 0x4A3526, 0.95), 0)]
                else:
                    p += [ell((x, 2.0, z - 0.22), 0.16, lamp_glow('villa lamp', 0xFFC878, 4), None, 10)]
        # Floors above
        cols = max(2, round(w * 2 / 2.35))
        for f in range(1, fl):
            y = 0.55 + FLOOR * f + 1.0
            p += [box((0, FLOOR * f + 0.42, z - 0.03), (w + 0.05, 0.09, 0.1), tr_, 0.02, None, 1)] if f < 2 or k % 2 else []
            for j in range(cols):
                x = (j - (cols - 1) / 2) * (w * 2 / cols)
                p += window(x, y, z, sh, tr_, gl, head=k % 3 == 0)
                if (j * 3 + f * 5 + k) % 4 == 0:
                    p += flowers((x, y - 0.98, z - 0.24), 0.5, k + j)
            if f == 1 + k % 2 and fl > 2:
                # A balcony with an iron rail
                y0, bw = FLOOR * f + 0.52, w * 0.62
                p += [box((0, y0 - 0.06, z - 0.52), (bw, 0.09, 0.56), st, 0.03, None, 1)] + [box((s * bw * 0.7, y0 - 0.32, z - 0.28), (0.1, 0.2, 0.28), st, 0.03, None, 1) for s in (-1, 1)]
                m_ = int(bw * 2 / 0.27)
                p += [tube([(-bw + 0.05 + (2 * bw - 0.1) * j / m_, y0, z - 1.02), (-bw + 0.05 + (2 * bw - 0.1) * j / m_, y0 + 0.9, z - 1.02)], 0.022, iron, 4, 1, cap=False) for j in range(m_ + 1)]
                p += [tube([(-bw + 0.04, y0 + 0.92, z), (-bw + 0.04, y0 + 0.92, z - 1.03), (bw - 0.04, y0 + 0.92, z - 1.03), (bw - 0.04, y0 + 0.92, z)], 0.035, iron, 5, 1)]
                p += flowers((-bw * 0.45, y0 + 0.75, z - 1.15), 0.55, k) + flowers((bw * 0.45, y0 + 0.75, z - 1.15), 0.55, k + 1)
        # Climbing flowers up one side
        if k in (1, 3, 5, 7):
            L = random.Random(k)
            fol, hue = M('foliage', 0xFFFFFF, 0.85), (0xE0358F, 0xFF6F91, 0xF2587A, 0xB14AED)[k // 2]
            for j in range(9):
                t = j / 8
                c = (w * 0.86 - 1.5 * t ** 1.6 + L.uniform(-0.3, 0.3), 0.6 + (H - 2.6) * t, z - 0.12)
                r = 0.72 - 0.3 * t
                p.append(blob(c, (r * 1.05, r * 0.9, r * 0.45), fol, k * 9 + j, 0x2F7F3B, 0x69B74B, 8, leafy=0.35))
                o = join([ell((c[0] + L.uniform(-r, r) * 0.85, c[1] + L.uniform(-r, r) * 0.7, c[2] - r * 0.42), (0.17, 0.15, 0.1), fol, None, 6) for _ in range(9)])
                p.append(tint(o, lambda q, n, cc: lin(hue)))
        # The back and the sides are only seen from above
        p += [box((x, FLOOR * f + 1.5, DEEP + 0.03), (0.5, 0.75, 0.05), gl, 0, None, 1) for f in range(1, fl) for x in (-w * 0.5, w * 0.5)]
        p += [box((x, FLOOR * f + 1.5, DEEP + 0.05), (0.2, 0.8, 0.04), sh, 0, None, 1) for f in range(1, fl) for s in (-1, 1) for x in (-w * 0.5 + s * 0.72, w * 0.5 + s * 0.72)]
        p += [box((s * (w + 0.02), FLOOR * f + 1.5, zz), (0.05, 0.75, 0.42), gl, 0, None, 1) for f in range(1, fl) for s in (-1, 1) for zz in (-1.3, 1.5)]
        p += [box((s * (w + 0.04), FLOOR * f + 1.5, zz + e * 0.62), (0.05, 0.8, 0.18), sh, 0, None, 1) for f in range(1, fl) for s in (-1, 1) for zz in (-1.3, 1.5) for e in (-1, 1)]
        if roof == 'eave':
            # The ridge runs along the street
            p += [box((0, H + 0.02, 0), (w + 0.12, 0.13, DEEP + 0.42), tr_, 0.04, None, 1)] + [box((x, H - 0.16, z - 0.2), (0.07, 0.09, 0.26), tr_, 0, None, 1) for x in [-w + 0.3 + (2 * w - 0.6) * j / 7 for j in range(8)]]
            rise = 1.75
            g_ = plate([(-DEEP - 0.1, 0), (DEEP + 0.1, 0), (0, rise)], w * 2, wm, rot(0, 90, 0), (0, H + 0.12, 0), 0)
            p += [g_] + [move(o, (0, 0, 0), rot(0, 90, 0)) for o in pitched(DEEP + 0.1, rise, w, 0.4, H + 0.14, rf, rows=8, tw=0.5)]
            p += [box((w * 0.45, H + 1.5, 1.1), (0.42, 0.95, 0.35), wm, 0.03, None, 1), box((w * 0.45, H + 2.5, 1.1), (0.52, 0.09, 0.45), rf, 0.02, None, 1)]
        else:
            # A roof terrace with a pergola, pots and washing out to dry
            p += [box((0, H + 0.02, 0), (w + 0.1, 0.12, DEEP + 0.14), tr_, 0.04, None, 1), box((0, H + 0.16, 0), (w - 0.2, 0.05, DEEP - 0.2), M('terrace tiles', 0xD98B62, 0.85), 0, None, 1)]
            p += [box((x, H + 0.5, zz), (hx, 0.42, hz), wm, 0.03, None, 1) for x, zz, hx, hz in ((0, z + 0.12, w, 0.14), (0, DEEP - 0.12, w, 0.14), (-w + 0.12, 0, 0.14, DEEP), (w - 0.12, 0, 0.14, DEEP))]
            wd = M('pergola', 0xFFF1D8, 0.8)
            p += [box((x, H + 1.5, zz), (0.08, 1.35, 0.08), wd, 0.01, None, 1) for x in (-w + 0.6, w * 0.25) for zz in (z + 0.7, 1.2)] + [box((-w + 0.4 + (w * 1.25) * j / 6, H + 2.9, -0.9), (0.05, 0.07, 2.4), wd, 0, None, 1) for j in range(7)]
            p += [blob((-w + 1.2 + j * 1.05, H + 2.98, -1.2 + 0.5 * (j % 2)), (0.8, 0.3, 0.9), M('foliage', 0xFFFFFF, 0.85), 60 + j + k, 0x2F7F3B, 0x7CC552, 8, leafy=0.4) for j in range(3 if w < 3.5 else 4)]
            for j, c_ in enumerate((0xFFFFFF, 0x7FC4D8, 0xF7B0A2)):
                p.append(sway(box((w * 0.32 + j * 0.62, H + 1.25, 1.2), (0.26, 0.45, 0.015), M(f'wash{j}', c_, 0.9), 0, None, 1), lambda q: 0.12))
            p.append(tube([(w * 0.25, H + 1.75, 1.2), (w - 0.1, H + 1.7, 1.2)], 0.015, iron, 4, 1))
        G(f'villa{k}', p, far=0.16, ao=2.0)


def landmarks():
    tr_, st, gl = M('villa trim', 0xFFF6E3, 0.7), M('villa stone', 0xDCC39A, 0.9), M('villa glass', 0x24424F, 0.08, 0.1)
    wall, rf, gold_ = M('tower wall', 0xF3B27A, 0.88), M('villa roof0', OCHRE[0], 0.78), M('gold', 0xF7C948, 0.2, 1.0)
    # The clock tower the road runs through. Clear 9 m either side of the middle, and 9 m high
    R_, top = 8.9, 14.5
    n = 20
    ar = [(-13.4, -4), (-R_, -4), (-R_, 1.2)] + [(-R_ * cos(pi * k / n), 1.2 + 8.2 * sin(pi * k / n)) for k in range(1, n)] + [(R_, 1.2), (R_, -4), (13.4, -4), (13.4, top), (-13.4, top)]
    p = [stucco(plate(ar, 7.0, wall, None, (0, 0, 0), 0.0))]
    for zz in (-3.56, 3.56):
        s = -1 if zz < 0 else 1
        # Voussoirs round the arch
        it = []
        for k in range(17):
            a = pi * (k + 0.5) / 17
            e = V((cos(a), sin(a) * 8.2 / R_, 0))
            it.append((V((cos(a) * (R_ + 0.55), 1.2 + sin(a) * 8.75, zz)), V((-sin(a), cos(a), 0)), e.normalized(), V((0, 0, s)), 0.83, 0.62 + 0.12 * (k % 2), 0.22, (1.0, 0.97, 0.92) if k % 2 else (0.9, 0.86, 0.8)))
        p.append(chips(it, tr_, 0.04))
        p += [box((x, 5.0, zz), (0.5, 9.4, 0.22), st, 0.06, None, 1) for x in (-12.9, 12.9, -9.95, 9.95)]
        p += [box((0, 11.0, zz), (13.6, 0.28, 0.42), tr_, 0.06, None, 1), box((0, 10.45, zz), (0.7, 0.9, 0.5), tr_, 0.08, None, 1)]
        for x in (-11.4, 11.4):
            p += [arched((x, 3.6, zz + 0.04 * s), 0.75, 3.0, tr_, 0.1), arched((x, 3.7, zz + 0.10 * s), 0.58, 2.7, gl, 0.1), box((x, 3.4, zz + 0.2 * s), (1.0, 0.14, 0.3), tr_, 0.03, None, 1)]
            # Long banners
            b = box((x, 8.9, zz + 0.32 * s), (0.82, 1.5, 0.02), M('riviera banner', 0x1E9BC4, 0.8), 0, None, 1)
            p += [b, box((x, 8.9, zz + 0.35 * s), (0.82, 0.25, 0.02), M('gold cloth', 0xFFCB3D, 0.8), 0, None, 1), plate([(-0.82, 0), (0, -0.7), (0.82, 0)], 0.04, M('riviera banner', 0x1E9BC4, 0.8), None, (x, 7.42, zz + 0.32 * s), 0)]
    # Battlements, then the belfry with its clocks
    p += [box((0, top + 0.1, 0), (13.8, 0.28, 3.95), tr_, 0.06, None, 1)] + [box((x, top + 0.95, zz), (0.5, 0.65, 0.32), wall, 0.05, None, 1) for zz in (-3.5, 3.5) for x in np_range(-13, 13, 1.9) if abs(x) > 4.6]
    p += [stucco(box((0, top + 5.0, 0), (4.3, 5.0, 3.6), wall, 0.08, None, 1))] + [box((0, y, 0), (4.6, 0.25, 3.9), tr_, 0.06, None, 1) for y in (top + 0.5, top + 7.6, top + 10.0)] + [box((x, top + 4.0, zz), (0.42, 3.6, 0.42), st, 0.05, None, 1) for x in (-4.1, 4.1) for zz in (-3.4, 3.4)]
    for zz in (-3.64, 3.64):
        s = -1 if zz < 0 else 1
        fc = (0, top + 4.2, zz)
        p += [lathe([(0.001, 0.0), (2.3, 0.0), (2.55, 0.10), (2.75, 0.10), (2.75, -0.25)], tr_, 'z', 36, fc, rot(0, 180 if s < 0 else 0, 0)), lathe([(2.42, 0.13), (2.72, 0.13), (2.72, 0.02), (2.42, 0.02)], gold_, 'z', 36, fc, rot(0, 180 if s < 0 else 0, 0), closed=True)]
        for k in range(12):
            a = TAU * k / 12
            p.append(box((fc[0] + 2.0 * sin(a), fc[1] + 2.0 * cos(a), zz + 0.08 * s), (0.07, 0.24 if k % 3 == 0 else 0.13, 0.05), M('clock ink', 0x1D2B38, 0.5), 0, rot(0, 0, -math.degrees(a)), 1))
        for a, l, w in ((-55, 1.15, 0.11), (62, 1.75, 0.075)):
            q = rot(0, 0, -a)
            p.append(box(V(fc) + q @ V((0, l / 2 - 0.1, 0)) + V((0, 0, 0.16 * s)), (w, l / 2 + 0.1, 0.03), M('clock ink', 0x1D2B38, 0.5), 0, q, 1))
        p += [arched((x, top + 7.95, zz), 0.8, 1.95, M('villa shade', 0x4A3526, 0.95), 0.1) for x in (-2.2, 0, 2.2)]
    p += hipped(4.3, 3.6, top + 10.2, 4.6, 0.6, rf, (0, 0, 0), 12, 0.55, (0.05, 0.05)) + [tube([(0, top + 14.6, 0), (0, top + 17.4, 0)], [0.12, 0.05], gold_, 8, 1), ell((0, top + 15.2, 0), 0.36, gold_, None, 14)]
    p.append(sway(plate([(0, 0), (2.4, 0.45), (0, 1.0)], 0.03, M('riviera flag', 0xE94F37, 0.8), rot(0, 20, 0), (0.05, top + 16.2, 0), 0), lambda q: 0.12 * max(0, abs(q.x))))
    p += [box((0, top + 9.0, 0), (0.01, 0.01, 0.01), st, 0)]
    G('clocktower', p, far=0.25, ao=4.0)

    # The church on the piazza: a front with a rose window, a dome and a bell tower
    ch = M('church wall', 0xFFF0D2, 0.88)
    p = [stucco(box((0, 5.5, 2), (6.2, 7.5, 6), ch, 0.06, None, 1)), plate([(-6.4, 0), (6.4, 0), (0, 3.6)], 1.0, ch, None, (0, 12.9, -3.7), 0.05)]
    p += [box((x, 5.6, -4.12), (0.5, 7.3, 0.3), tr_, 0.05, None, 1) for x in (-5.8, -3.1, 3.1, 5.8)] + [box((0, y, -4.15), (6.5, 0.24, 0.45), tr_, 0.05, None, 1) for y in (7.4, 12.9)]
    p += [arched((0, 0, -4.15), 1.75, 5.4, tr_, 0.2), arched((0, 0, -4.3), 1.4, 4.95, M('church door', 0x7B4A2B, 0.7), 0.15), box((0, 2.0, -4.48), (0.04, 1.9, 0.03), dark(), 0)] + [box((0, -0.1 - 0.28 * i, -5.0 - 0.45 * i), (3.4 + 0.3 * i, 0.16, 0.7), st, 0.03, None, 1) for i in range(3)]
    p += [lathe([(0.001, 0), (1.55, 0), (1.55, 0.2), (1.9, 0.2), (1.9, -0.1)], tr_, 'z', 32, (0, 9.9, -4.05), rot(0, 180, 0)), lathe([(0.001, 0.05), (1.5, 0.05)], M('rose glass', 0x3AA7C9, 0.1, 0, 1.2), 'z', 32, (0, 9.9, -4.1), rot(0, 180, 0))] + [box(V((0, 9.9, -4.28)) + rot(0, 0, 45 * k) @ V((0, 0.8, 0)), (0.06, 0.75, 0.05), tr_, 0, rot(0, 0, 45 * k), 1) for k in range(8)]
    p += [arched((x, 1.4, -4.12), 0.6, 4.2, tr_, 0.12) for x in (-4.45, 4.45)] + [arched((x, 1.55, -4.2), 0.42, 3.8, gl, 0.12) for x in (-4.45, 4.45)]
    dm = M('dome tiles', 0x2F9AA0, 0.45)
    p += [lathe([(4.3, 12.5), (4.3, 15.6), (4.6, 15.6), (4.6, 16.0), (4.2, 16.0)], ch, 'y', 32, (0, 0, 3))] + [cone(4.3, 15.95, 4.4, dm, (0, 0, 3), 10, 26, lambda t: 4.35 * math.sqrt(max(0, 1 - t * t * 0.985)), 0.05)] + [lathe([(0.8, 20.1), (0.8, 21.4), (1.0, 21.5), (0.5, 22.2), (0.08, 22.6), (0.05, 23.8), (0.001, 23.8)], tr_, 'y', 16, (0, 0, 3))]
    p += [move(o, (0, 0, 2)) for o in pitched(6.2, 3.3, 6, 0.3, 13.05, rf, rows=9, tw=0.5)]
    X = 8.3
    p += [stucco(box((X, 9, -1.5), (2.2, 11, 2.2), ch, 0.05, None, 1))] + [box((X, y, -1.5), (2.45, 0.2, 2.45), tr_, 0.05, None, 1) for y in (7.4, 14.6, 20.0)]
    for q in (0, 90, 180, 270):
        r = rot(0, q, 0)
        p += [plate([(-0.95, 0), (0.95, 0)] + [(0.95 * cos(pi * k / 8), 2.7 + 0.95 * sin(pi * k / 8)) for k in range(9)], 0.1, M('villa shade', 0x4A3526, 0.95), r, V((X, 15.5, -1.5)) + r @ V((0, 0, -2.2)), 0)]
    p += [lathe([(0.001, 17.9), (0.3, 17.8), (0.5, 17.0), (0.85, 16.4), (0.001, 16.4)], gold_, 'y', 18, (X, 0, -3.75))]
    p += hipped(2.2, 2.2, 20.2, 3.4, 0.4, rf, (X, 0, -1.5), 9, 0.5, (0.04, 0.04)) + [tube([(X, 23.4, -1.5), (X, 25.4, -1.5)], [0.09, 0.04], gold_, 7, 1), box((X, 24.8, -1.5), (0.45, 0.07, 0.07), gold_, 0.02)]
    G('church', p, far=0.2, ao=3.0)

    # The fountain: two leaping dolphins over a wide basin
    wt = M('fountain water', 0x53D3E6, 0.08)
    p = [lathe(curvy([(5.0, -0.6), (5.0, 0.5), (5.25, 0.62), (5.25, 0.86), (4.75, 0.9), (4.6, 0.5), (4.6, 0.1)], 3), tr_, 'y', 48), lathe([(0.001, 0.58), (4.65, 0.58)], wt, 'y', 40)]
    p += [lathe(curvy([(1.2, 0.1), (0.75, 1.0), (0.6, 2.1), (1.2, 2.5), (2.4, 2.85), (2.5, 3.05), (2.2, 3.05), (0.5, 2.9)], 4), tr_, 'y', 32), lathe([(0.001, 2.98), (2.25, 2.98)], wt, 'y', 28), lathe(curvy([(0.5, 2.9), (0.32, 3.6), (0.55, 4.0), (0.3, 4.3), (0.001, 4.4)], 4), tr_, 'y', 20)]
    br = M('fountain bronze', 0x3F9C92, 0.35, 0.55)
    for s in (-1, 1):
        body = loft([(-1.5, 0.35, 0.06, 0.06, 0), (-1.2, 0.3, 0.16, 0.15, 0), (-0.8, 0.12, 0.34, 0.33, 0), (0, 0.0, 0.42, 0.42, 0), (0.8, 0.1, 0.25, 0.25, 0), (1.4, 0.45, 0.09, 0.1, 0)], br, 16, 4)
        d_ = [body, plate([(-0.65, 0), (0, 0.24), (0.65, 0), (0, 0.1)], 0.07, br, rot(70, 0, 0), (0, 0.55, 1.55)), plate([(-0.3, 0), (0.3, 0), (0.42, 0.55)], 0.07, br, rot(0, 90, 0), (0, 0.38, 0.05))]
        p += [move(o, (s * 0.95, 4.5, 0), rot(0, 90 * s, 0) @ rot(-38, 0, 0), 1.05) for o in d_]
    for k in range(14):
        a = TAU * k / 14
        p.append(tube([(2.35 * cos(a), 3.0, 2.35 * sin(a)), (3.0 * cos(a), 2.7, 3.0 * sin(a)), (3.5 * cos(a), 0.6, 3.5 * sin(a))], [0.05, 0.07, 0.11], M('fountain spray', 0xD8FAFF, 0.1, 0, 0.5), 5, 4))
    G('fountain', p, far=0.3, ao=1.4)


def np_range(a, b, s):
    n = round((b - a) / s)
    return [a + (b - a) * k / n for k in range(n + 1)]


def dressing():
    tr_, st, iron, wood, fol = M('villa trim', 0xFFF6E3, 0.7), M('villa stone', 0xDCC39A, 0.9), M('villa iron', 0x2B3A40, 0.5, 0.4), M('trunk', 0x7A5636, 0.9), M('foliage', 0xFFFFFF, 0.85)
    # Washing strung across a street 14 m wide: scale x to fit
    for v, cols in enumerate(((0xFFFFFF, 0xF4807A, 0x5FBAD0, 0xFFD166, 0xFFFFFF, 0x7FC8A0), (0xFFD166, 0xFFFFFF, 0x4C8FD0, 0xFFFFFF, 0xEE6A5B, 0xF9E2B5))):
        L = random.Random(v)
        sag = lambda x: -1.0 * (1 - (x / 7) ** 2)
        p = [tube([(-7 + k, sag(-7 + k), 0) for k in range(15)], 0.02, M('line', 0xF2EAD8, 0.9), 4, 1)]
        x = -5.4
        while x < 5.4:
            w, h, c_ = L.uniform(0.32, 0.7), L.uniform(0.6, 1.15), L.choice(cols)
            m_ = M(f'cloth{c_:x}', c_, 0.9)
            pts = [(-w, 0), (-w, -h), (w, -h), (w, 0)] if L.random() < 0.6 else [(-w, 0), (-w - 0.24, -0.34), (-w, -0.44), (-w * 0.8, -h), (w * 0.8, -h), (w, -0.44), (w + 0.24, -0.34), (w, 0)]
            o = plate(pts, 0.02, m_, None, (x + w, sag(x + w), 0), 0)
            p.append(sway(o, lambda q, y=sag(x + w): 0.25 * max(0, y - q.y)))
            x += w * 2 + L.uniform(0.12, 0.5)
        G(f'washing{v}', p, far=0.6, ao=0)
    # Bunting on the same plan
    cols = (0xFF5A4E, 0xFFFFFF, 0x20A7C9, 0xFFC93A, 0x46B96B)
    p = [tube([(-7 + k, -1.3 * (1 - ((k - 7) / 7) ** 2), 0) for k in range(15)], 0.025, M('line', 0xF2EAD8, 0.9), 4, 1)]
    for k in range(17):
        x = -6.6 + 13.2 * k / 16
        y = -1.3 * (1 - (x / 7) ** 2)
        p.append(sway(plate([(-0.33, 0), (0.33, 0), (0, -0.75)], 0.02, M(f'pennant{k % 5}', cols[k % 5], 0.85), None, (x, y, 0), 0), lambda q, y=y: 0.3 * max(0, y - q.y)))
    G('bunting', p, far=0.6, ao=0)
    # A pot of flowers, a cafe table with its parasol, and a street lamp on a bracket
    p = [lathe(curvy([(0.34, 0), (0.5, 0.45), (0.56, 0.72), (0.48, 0.74)], 3), M('terracotta', 0xC9683F, 0.8), 'y', 18), blob((0, 1.05, 0), (0.62, 0.5, 0.62), fol, 5, 0x2F7F3B, 0x6CBB4E, 10, leafy=0.6)]
    o = join([ell((0.55 * cos(k * 2.4) * (0.4 + 0.6 * (k % 3) / 2), 1.42 - 0.1 * (k % 3), 0.55 * sin(k * 2.4) * (0.4 + 0.6 * (k % 3) / 2)), 0.13, fol, None, 6) for k in range(16)])
    p.append(tint(o, lambda q, n, c: lin(0xFF4F7B) if q.x + q.z > 0 else lin(0xFFB13D)))
    G('pot', p, far=0.35, ao=0.5)
    for v, c_ in enumerate((0xE94F37, 0x2B9EB3, 0xFFB32E)):
        cl = (M(f'parasol{v}', c_, 0.8), M('canvas white', 0xFFFAF0, 0.8))
        p = [lathe([(0.001, 0.98), (0.75, 0.98), (0.75, 0.92), (0.001, 0.92)], tr_, 'y', 20), tube([(0, 0, 0), (0, 3.2, 0)], 0.045, iron, 7, 1), lathe([(0.4, 0), (0.4, 0.06), (0.001, 0.06)], iron, 'y', 14)]
        for k in range(10):
            a, b = TAU * k / 10, TAU * (k + 1) / 10
            q = [(0, 3.25, 0), (1.75 * cos(b), 2.6, 1.75 * sin(b)), (1.75 * cos(a), 2.6, 1.75 * sin(a))]
            f_ = [(1.75 * cos(a), 2.6, 1.75 * sin(a)), (1.75 * cos(b), 2.6, 1.75 * sin(b)), (1.75 * cos(b), 2.36, 1.75 * sin(b)), (1.75 * cos(a), 2.36, 1.75 * sin(a))]
            for g_ in (q, f_):
                p.append(mk(g_ + [tuple(V(x) - V((0, 0.03, 0))) for x in g_], [tuple(range(len(g_))), tuple(reversed(range(len(g_), 2 * len(g_))))], cl[k % 2], False))
        for k in range(3):
            a = TAU * k / 3 + 0.4
            c0 = V((1.25 * cos(a), 0, 1.25 * sin(a)))
            p += [box(c0 + V((0, 0.5, 0)), (0.24, 0.035, 0.24), wood, 0.02, rot(0, -math.degrees(a), 0), 1), box(c0 + V((0.24 * cos(a), 0.82, 0.24 * sin(a))), (0.03, 0.3, 0.23), wood, 0.02, rot(0, -math.degrees(a), 0), 1)] + [tube([c0 + V((x, 0, z)), c0 + V((x, 0.5, z))], 0.02, iron, 4, 1) for x in (-0.18, 0.18) for z in (-0.18, 0.18)]
        G(f'cafe{v}', p, far=0.35, ao=0.8)
    # A slim cypress and an umbrella pine, the trees of this shore
    for v, h in enumerate((7.5, 9.5)):
        p = [tube([(0, -1, 0), (0, 1.4, 0)], [0.24, 0.18], wood, 8, 1)]
        n = 7
        for k in range(n):
            t = k / (n - 1)
            r = 1.05 * (1 - t) ** 0.65 * (0.55 + 0.45 * smooth(0, 0.18, t)) + 0.16
            p.append(blob((0.08 * sin(k * 2), 1.0 + (h - 1.4) * t, 0.08 * cos(k * 3)), (r, h / n * 0.95, r), fol, v * 20 + k, 0x1F5B34, 0x4E9A48, 9, y0=0.5, y1=h, leafy=0.5))
        G(f'tree.slim{v}', p, far=0.25, ao=1.0)
    for v in range(2):
        L = random.Random(v + 3)
        h = 6.2 + 1.6 * v
        p = [tube([(0, -1.2, 0), (0.25, h * 0.45, 0.1), (0.1 + 0.3 * v, h, 0)], [0.36, 0.26, 0.2], M('pine trunk', 0x9A6A48, 0.95), 9, 4)]
        for k in range(8):
            a, r = TAU * k / 7, 0 if k == 7 else 2.0
            c_ = (0.2 + r * cos(a), h + 0.5 + (0.75 if k == 7 else 0.1 * sin(k * 5)), r * sin(a))
            p += [blob(c_, (1.65, 0.72, 1.65), fol, 40 + v * 10 + k, 0x2C6B35, 0x7DBB4C, 10, y0=h - 0.4, y1=h + 1.6, leafy=0.55)]
            if r:
                p.append(tube([(0.12, h * 0.72, 0.05), (c_[0] * 0.75, h + 0.05, c_[2] * 0.75)], [0.13, 0.07], M('pine trunk', 0x9A6A48, 0.95), 6, 2))
        G(f'tree.pine{v}', p, far=0.25, ao=1.4)


def cave_():
    wood, iron = M('wreck wood', 0x7E5233, 0.85), M('wreck iron', 0x4A4038, 0.6, 0.6)
    # Glowing crystals in three colours
    for v, (c0, c1) in enumerate(((0x12C8D8, 0x0E7C8E), (0xF0409C, 0x8E2A7C), (0xFFA62A, 0xB5571A))):
        L = random.Random(v + 11)
        p = []
        for k in range(9):
            a, tilt, h = TAU * k / 8 + L.uniform(-0.2, 0.2), (0.1 if k == 8 else L.uniform(0.35, 0.85)), (3.4 if k == 8 else L.uniform(1.1, 2.4))
            d = V((sin(tilt) * cos(a), cos(tilt), sin(tilt) * sin(a)))
            r = 0.15 * h
            x = d.cross(V((0, 0, 1))).normalized(); y = d.cross(x)
            base_ = V((0.45 * cos(a), -0.3, 0.45 * sin(a))) if k < 8 else V((0, -0.3, 0))
            ring_ = lambda t, rr_: [base_ + d * t + (x * cos(TAU * j / 6) + y * sin(TAU * j / 6)) * rr_ for j in range(6)]
            vs = ring_(0, r * 0.8) + ring_(h * 0.78, r) + [base_ + d * h]
            fs = [(j, (j + 1) % 6, 6 + (j + 1) % 6, 6 + j) for j in range(6)] + [(6 + j, 6 + (j + 1) % 6, 12) for j in range(6)]
            o = fix(mk(vs, fs, M(f'crystal{v}', c0, 0.12, 0, 0.8), False))
            p.append(tint(o, lambda q, n, c, b=base_, d=d, h=h: mixc((0.16, 0.2, 0.3), (1, 1, 1), smooth(0.0, 0.9, (q - b).dot(d) / h))))
        G(f'crystal{v}', p, far=0.6, ao=0)
    # A ship's hull lies on the road, stove in at both ends: drive between its ribs. 8.6 m clear either side
    W_, H_ = 9.8, 9.5
    def rib(t):     # t: -1..1 across, round the hull upside down
        a = pi * (t + 1) / 2
        return V((-W_ * cos(a) * (1.0 if abs(cos(a)) < 0.9 else 1.0), H_ * sin(a) ** 0.72, 0))
    p = []
    Ln = 30
    for k in range(9):
        z = -Ln / 2 + Ln * k / 8
        sc = 1 - 0.16 * (abs(z) / (Ln / 2)) ** 3
        pts = [(rib(-1 + 2 * j / 14).x * sc, rib(-1 + 2 * j / 14).y * sc - 0.4 - 0.0 * j, z) for j in range(15)]
        if k in (0, 8):
            pts = pts[:6] if k == 0 else pts[8:]
        p.append(tube(pts, 0.34, wood, 7, 1))
    L = random.Random(5)
    for j in range(26):
        t = -1 + 2 * (j + 0.5) / 26
        a, b = rib(t - 1 / 26), rib(t + 1 / 26)
        c_, u = (a + b) / 2, (b - a)
        for q in range(8):
            z0 = -Ln / 2 + Ln * q / 8
            edge_ = q in (0, 7)
            if L.random() < (0.55 if edge_ else 0.16) or abs(t) < 0.10 and q in (3, 4, 5):
                continue        # holes, and one big one overhead where the light comes in
            g_ = L.uniform(0.72, 1.15)
            sc = 1 - 0.16 * (abs(z0 + Ln / 16) / (Ln / 2)) ** 3
            m_ = Matrix((V((0, 0, 1)), u.normalized(), V((0, 0, 1)).cross(u.normalized()))).transposed()
            o = box(V((c_.x * sc * 1.035, c_.y * sc * 1.035 - 0.4, z0 + Ln / 16)), (Ln / 16 * L.uniform(0.94, 1.02), u.length / 2 * sc - 0.02, 0.09), wood, 0, m_, 1)
            p.append(tint(o, lambda q_, n, c, g_=g_: (g_, g_ * 0.97, g_ * 0.92)))
    keel = [(0, H_ - 0.0, -Ln / 2 - 3), (0, H_ + 0.25, -Ln / 4), (0, H_ + 0.25, Ln / 4), (0, H_ - 0.4, Ln / 2 + 1.5)]
    p.append(tube(keel, 0.5, wood, 8, 3))
    p += [tube([(-7.6, 6.3, z), (7.6, 6.3, z)], 0.24, wood, 7, 1) for z in (-7.5, 7.5)]
    for x, z in ((-4.2, -7.5), (4.2, -7.5), (-4.2, 7.5), (4.2, 7.5)):
        p += [tube([(x, 6.2, z), (x, 5.3, z)], 0.03, iron, 4, 1), lathe([(0.001, 5.35), (0.32, 5.2), (0.3, 5.1), (0.001, 5.12)], iron, 'y', 10, (x, 0, z)), lathe([(0.001, 5.1), (0.22, 5.08), (0.26, 4.7), (0.001, 4.6)], lamp_glow('wreck lamp', 0xFFB24A, 7), 'y', 10, (x, 0, z)), lathe([(0.001, 4.62), (0.3, 4.62), (0.3, 4.5), (0.001, 4.5)], iron, 'y', 10, (x, 0, z))]
    G('wreckhull', p, far=0.4, ao=1.6)
    # Treasure: a chest and spilled gold
    gd = M('gold', 0xF7C948, 0.2, 1.0)
    p = [box((0, 0.5, 0), (1.0, 0.5, 0.62), wood, 0.04), lathe([(0.62, -1.0), (0.62, 1.0)], wood, 'x', 20, (0, 1.0, 0.1))] + [box((x, 0.6, 0), (0.1, 0.56, 0.66), gd, 0.02) for x in (-0.8, 0, 0.8)]
    L = random.Random(2)
    p += [lathe([(0.001, 0.03), (0.17, 0.03), (0.17, -0.03), (0.001, -0.03)], gd, 'y', 10, (L.gauss(0, 1.1), 0.05 + 0.25 * L.random(), -0.9 + L.gauss(0, 0.6)), rot(L.uniform(-40, 40), 0, L.uniform(-40, 40))) for _ in range(46)] + [ell((L.gauss(0, 0.8), 0.18, -1.0 + L.gauss(0, 0.4)), 0.17, M(f'gem{k % 3}', (0xE8274B, 0x2FB9E8, 0x3BD37A)[k % 3], 0.05, 0, 0.6), None, 7) for k in range(7)]
    G('treasure', p, far=0.4, ao=0.6)


def harbour_():
    """A tall ship to look down on from the viaduct."""
    wd, deckm, tr_, sail, rope_ = M('ship hull', 0x8A4F2D, 0.6), M('deck plank', 0xB98F62, 0.85), M('villa trim', 0xFFF6E3, 0.7), M('ship sail', 0xFFF4DC, 0.85), M('ship rope', 0x5A4632, 0.9)
    h = loft([(-13.5, 4.3, 0.2, 0.8, 0), (-10.5, 2.9, 1.7, 2.3, 0.1), (-4, 2.0, 3.1, 2.9, 0.25), (4, 2.0, 3.2, 2.9, 0.3), (10, 2.8, 2.7, 2.7, 0.35), (13, 3.7, 2.2, 2.0, 0.4)], wd, 28, 6)
    cut(h, box((0, 6.3, 0), (2.75, 2.6, 12.0), deckm, 0.2), 30, 0.0)
    tint(h, lambda p, n, c: lin(0x25465A) if p.y < 1.1 else (lin(0xF4C24A) if 2.7 < p.y < 3.15 else c))
    p = [h, box((0, 4.6, 10.2), (2.3, 1.0, 2.0), wd, 0.1), box((0, 5.65, 10.2), (2.5, 0.1, 2.2), deckm, 0.03)] + [box((s * 2.33, 4.7, 9.2 + k * 1.1), (0.04, 0.35, 0.32), lamp_glow('villa warm', 0xFFD08A, 1.6), 0) for s in (-1, 1) for k in range(3)]
    for z, ht, w in ((-7, 17, 3.6), (0.5, 20, 4.4), (7.5, 15, 3.2)):
        p.append(tube([(0, 2, z), (0, ht, z)], [0.28, 0.12], wd, 9, 1))
        for j, (y, k) in enumerate(((0.34, 1.0), (0.62, 0.8), (0.84, 0.55))):
            y0, ww = 3.4 + (ht - 3.4) * y, w * k
            p.append(tube([(-ww, y0 + 0.02, z - 0.2), (ww, y0 + 0.02, z - 0.2)], 0.1, wd, 6, 1))
            hh = (ht - 3.4) * 0.21
            vs = [(ww * 0.94 * (a / 4 - 1), y0 - 0.1 - hh * b / 3, z - 0.25 - 0.8 * sin(pi * a / 8) * sin(pi * b / 3 * 0.8)) for b in range(4) for a in range(9)]
            fs = [(b * 9 + a, b * 9 + a + 1, b * 9 + a + 10, b * 9 + a + 9) for b in range(3) for a in range(8)]
            o = mk(vs + [(x, y_, z_ + 0.03) for x, y_, z_ in vs], fs + [tuple(i + 36 for i in reversed(f)) for f in fs], sail)
            p.append(sway(o, lambda q: 0.04))
        p += [tube([(0, ht - 1, z), (s * 3.0, 4.6, z + 1.4)], 0.03, rope_, 4, 1) for s in (-1, 1)]
        p.append(sway(plate([(0, 0), (1.6, 0.3), (0, 0.7)], 0.03, M('riviera flag', 0xE94F37, 0.8), rot(0, 90, 0), (0, ht - 0.7, z), 0), lambda q: 0.1))
    p += [tube([(0, 4.4, -12.5), (0, 7.2, -18.5)], [0.2, 0.08], wd, 8, 1), tube([(0, 16.5, -7), (0, 7.2, -18.4)], 0.03, rope_, 4, 1), tube([(0, 19.5, 0.5), (0, 16.5, -7)], 0.03, rope_, 4, 1), tube([(0, 14.5, 7.5), (0, 19.5, 0.5)], 0.03, rope_, 4, 1)]
    G('tallship', p, far=0.3, ao=2.0)


def riviera():
    villas(); landmarks(); dressing(); cave_(); harbour_()


if __name__ == '__main__':
    a = sys.argv[sys.argv.index('--') + 1:]
    reset()
    riviera()
    save('riviera')
    if len(a) > 1:
        sheet(a[1])
