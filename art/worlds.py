"""More scenery, one set for each kind of place. Usage: blender -b -P worlds.py -- SET [PREVIEW.png]

Fronts face -Z. Things that span the road are built for a half-width of 13 metres."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from props import *

cos, sin, pi = math.cos, math.sin, math.pi


def ring(n, r=1.0, a0=0.0):
    """n directions round a circle: x, z, angle in degrees that turns -Z outwards."""
    return [(r * cos(a), r * sin(a), math.degrees(-a) - 90) for a in [a0 + TAU * k / n for k in range(n)]]


def star(n, r0, r1, a0=pi / 2):
    return [((r0 if k % 2 == 0 else r1) * cos(a0 + pi * k / n), (r0 if k % 2 == 0 else r1) * sin(a0 + pi * k / n)) for k in range(2 * n)]


def cogwheel(n, r0, r1, frac=0.5):
    """Outline of a gear with n teeth."""
    out = []
    for k in range(n):
        a = TAU * k / n
        d = TAU / n
        out += [(r * cos(a + d * f), r * sin(a + d * f)) for r, f in ((r0, 0.0), (r0, frac * 0.92), (r1, frac), (r1, 0.94))]
    return out


def mottled(o, lo, hi, k=0.7, top=None, t=0.7):
    """Weathered colour, optionally with something settled on top."""
    a, b, c = lin(lo), lin(hi), lin(top if top is not None else hi)
    return tint(o, lambda p, n, q: mixc(mixc(a, b, fbm(p, k)), c, (t if top is not None else 0) * smooth(0.4, 0.85, n.y + 0.4 * noise.noise(p * 0.9))))


def face(p, eye=(0.3, 0.2), size=0.14, y=0.0, z=-1.0, mouth=True):
    """Two friendly eyes and a smile on the front of something."""
    out = both(lambda s: [ell((eye[0] * s, y + eye[1], z), (size, size * 1.25, size * 0.45), white(), None, 14), ell((eye[0] * s * 0.92, y + eye[1] - size * 0.1, z - size * 0.36), (size * 0.5, size * 0.72, size * 0.25), black(), None, 10)])
    if mouth:
        out.append(tube([(-eye[0] * 0.8, y - 0.02, z - 0.02), (0, y - eye[0] * 0.45, z - 0.06), (eye[0] * 0.8, y - 0.02, z - 0.02)], size * 0.18, black(), 6))
    return p + out


def gable(w, h, d, over, th, m, y, c=(0, 0, 0)):
    """A pitched roof: half-width, rise, half-depth."""
    c = V(c)
    s = h / w
    return plate([(-w - over, -over * s), (0, h), (w + over, -over * s), (w + over, -over * s - th), (0, h - th), (-w - over, -over * s - th)], 2 * (d + over * 0.8), m, None, c + V((0, y + th, 0)), 0.02)


def pane(c, w, h, glow, frame, bars=True):
    c = V(c)
    p = [box(c, (w + 0.09, h + 0.09, 0.07), frame, 0.03), box(c + V((0, 0, -0.05)), (w, h, 0.05), glow, 0.01, None, 1)]
    return p + ([box(c + V((0, 0, -0.1)), (0.035, h, 0.03), frame, 0, None, 1), box(c + V((0, 0, -0.1)), (w, 0.035, 0.03), frame, 0, None, 1)] if bars else [])


def gold(): return M('gold', 0xF7C948, 0.2, 1.0)
def brass(): return M('brass', 0xC98F3C, 0.3, 0.9)
def copper(): return M('copper', 0xC46A3C, 0.35, 0.9)
def iron(): return M('iron', 0x4A4E58, 0.5, 0.7)
def leaf(): return M('foliage', 0xFFFFFF, 0.85)
def stone(): return M('stone', 0xFFFFFF, 0.9)


# ---- foundry: brass and steam --------------------------------------------------

def foundry():
    br, cu, ir, bk = brass(), copper(), iron(), M('brick', 0xFFFFFF, 0.9)
    hot, warm = lamp_glow('furnace', 0xFF8A2A, 5), lamp_glow('win warm', 0xFFC26B, 2.5)
    def bricks(o):
        a, b, c = lin(0x8E4632), lin(0xB5644A), lin(0x5E3228)
        return tint(o, lambda p, n, q: mixc(mixc(a, b, fbm(p, 1.6)), c, 0.55 * smooth(4, -1, p.y) + 0.25 * smooth(0.7, 1, abs(sin(p.y * 5)))))
    for k, (n, r) in enumerate(((16, 3.2), (11, 2.0))):
        m = (br, cu)[k]
        o = plate(cogwheel(n, r, r * 0.84), 0.5, m, None, (0, 0, 0), 0.05)
        p = [o, torus((0, 0, 0), r * 0.62, 0.12, ir, rot(90, 0, 0), 40, 8), lathe([(0.001, 0.5), (0.4, 0.48), (0.5, 0.3), (0.5, -0.3), (0.4, -0.48), (0.001, -0.5)], ir, 'z', 20)]
        p += [ell((r * 0.62 * x, r * 0.62 * z, -0.26), 0.14, chrome(), None, 8) for x, z, _ in ring(8)]
        G(f'gear{k}', p, far=0.4, ao=0.6)
    # Boiler on a cradle, with a dial for a face
    p = [lathe([(0.001, 4.6), (1.2, 4.5), (1.9, 3.9), (2.1, 3.2), (2.1, -3.2), (1.9, -3.9), (1.2, -4.5), (0.001, -4.6)], cu, 'z', 32, (0, 2.6, 0))] + [torus((0, 2.6, z), 2.12, 0.1, br, rot(90, 0, 0), 40, 8) for z in (-3, -1, 1, 3)]
    p += [box((0, 0.35, z), (2.3, 0.7, 0.4), ir, 0.08) for z in (-2.4, 2.4)] + [tube([(0, 4.5, 1.5), (0, 6.6, 1.5), (0, 7.2, 1.5)], [0.5, 0.45, 0.6], ir, 16), torus((0, 7.3, 1.5), 0.55, 0.09, br, None, 24, 6)]
    p += [lathe([(0.001, 0.16), (0.95, 0.16), (1.05, 0), (0.95, -0.1), (0.001, -0.1)], br, 'z', 28, (0, 2.8, -4.55), rot(0, 180, 0)), lathe([(0.001, 0.02), (0.82, 0.02)], white(), 'z', 28, (0, 2.8, -4.73), rot(0, 180, 0)), box((0.18, 3.0, -4.78), (0.05, 0.42, 0.02), M('hand red', 0xE0352B, 0.4), 0.01, rot(0, 0, -40))]
    p += both(lambda s: tube([(2.1 * s, 3.2, 0), (3.0 * s, 3.4, 0), (3.1 * s, 1.2, 0), (3.1 * s, -0.4, 0)], 0.22, br, 12, 5))
    G('boiler', p, far=0.3, ao=1.5)
    # Factory with a saw-tooth roof and a tall stack
    p = [bricks(box((0, 3.4, 0), (7, 4.2, 4.4), bk, 0.06, None, 1))]
    for k in range(4):
        x = -5.2 + 3.5 * k
        p += [plate([(-1.75, 0), (1.75, 0), (1.75, 1.9)], 8.9, M('roof steel', 0x5A6470, 0.5, 0.5), None, (x, 7.6, 0), 0.02), box((x + 1.76, 8.5, 0), (0.05, 0.75, 4.0), warm, 0, None, 1)]
    p += [q for k in range(5) for q in pane((-5.4 + 2.7 * k, 4.6, -4.42), 0.85, 1.2, warm, ir)] + door((0, -0.4, -4.45), 1.3, 1.5, M('steel door', 0x3A5A5E, 0.5, 0.4), ir)
    p += [bricks(lathe([(1.35, -1), (1.05, 12), (0.95, 17), (1.25, 17.2), (1.25, 18), (0.8, 18), (0.8, 16)], bk, 'y', 20, (5.0, 0, 2.2))), torus((5.0, 14, 2.2), 1.05, 0.12, ir, None, 24, 6)]
    p += behind(p, -4.42, 4.42, 0, 6)
    p += [bricks_on(walls(7, 7.6, 4.4, 0), bk, 16, 0.3, 0.12, 0.04, between(0x9A4E38, 0xD07A5C), 5), masonry(walls(7.05, 1.1, 4.45, -0.6), ir, 0.55, 1.4, 0.07)] + [bricks(box((x, 3.6, z), (0.32, 4.0, 0.14), bk, 0.04, None, 1)) for z in (-4.45, 4.45) for x in (-6.75, -4.05, -1.35, 1.35, 4.05, 6.75)] + [box((x, 7.5, z), (0.45, 0.2, 0.24), ir, 0.05, None, 1) for z in (-4.45, 4.45) for x in (-6.75, -4.05, -1.35, 1.35, 4.05, 6.75)]
    p += [box((-6.95 + 3.5 * k + 0.44 * i, 7.62 + (0.44 * i + 0.1) * 1.9 / 3.5, 0), (0.04, 0.05, 4.42), M('roof steel', 0x5A6470, 0.5, 0.5), 0, rot(0, 0, 28.5), 1) for k in range(4) for i in range(8)] + [round_wall(lambda y: 1.35 - 0.025 * y, 8.5, 13.4, bk, 0.36, 14, 0.04, (5.0, 0, 2.2), between(0x9A4E38, 0xD07A5C), 0.3)]
    p += [box((-5.6, 5.0, z), (0.6, 0.42, 0.2), M('roof steel', 0x5A6470, 0.5, 0.5), 0.05) for z in ()] + both(lambda s: [tube([(7.12 * s, -0.5, -3.6), (7.12 * s, 7.4, -3.6)], 0.09, ir, 6, 1), box((7.1 * s, 3.4, 0), (0.12, 1.5, 2.6), ir, 0.05), box((7.16 * s, 3.4, 0), (0.12, 1.35, 2.45), warm, 0.02, None, 1)] + [box((7.24 * s, 3.4, z), (0.08, 1.4, 0.05), ir, 0, None, 1) for z in (-1.6, -0.8, 0, 0.8, 1.6)] + [box((7.24 * s, y, 0), (0.08, 0.05, 2.5), ir, 0, None, 1) for y in (2.7, 3.4, 4.1)])
    G('factory', p, far=0.25, ao=2)
    # Clock tower with open works
    p = [bricks(box((0, 8, 0), (3.2, 9.5, 3.2), bk, 0.1, None, 1, (0.9, 0.9)))] + [box((0, y, 0), (3.5 - 0.02 * y, 0.35, 3.5 - 0.02 * y), br, 0.08) for y in (0, 6, 17.4)]
    p += [box((0, 20.6, 0), (3.3, 3.0, 3.3), ir, 0.15, None, 2), lathe([(3.9, 23.6), (3.6, 24.0), (1.0, 28.5), (0.25, 31), (0.001, 32)], cu, 'y', 8, (0, 0, 0), rot(0, 22.5, 0)), ell((0, 32.1, 0), 0.4, gold(), None, 14)]
    for f in range(4):
        q = rot(0, 90 * f, 0)
        p += [lathe([(0.001, 0), (2.4, 0), (2.4, 0.12), (2.7, 0.2), (2.75, 0), (2.7, -0.1)], br, 'z', 40, q @ V((0, 20.7, -3.33)), q @ rot(0, 180, 0)), lathe([(0.001, 0.14), (2.3, 0.14)], lamp_glow('dial', 0xFFE9B0, 2.2), 'z', 40, q @ V((0, 20.7, -3.33)), q @ rot(0, 180, 0))]
        p += [box(q @ V((2.0 * sin(a), 20.7 + 2.0 * cos(a), -3.5)), (0.07, 0.2, 0.04), black(), 0, q @ rot(0, 0, -math.degrees(a)), 1) for a in [TAU * k / 12 for k in range(12)]]
        p += [box(q @ V((0.45, 21.25, -3.55)), (0.1, 0.8, 0.04), black(), 0.01, q @ rot(0, 0, -40)), box(q @ V((-0.5, 20.4, -3.58)), (0.07, 1.0, 0.04), black(), 0.01, q @ rot(0, 0, 60))]
        p += [q_ for y in (3.4, 9.5, 13.5) for q_ in [move(o, (0, 0, 0), q) for o in pane((0, y, -3.12 + 0.012 * y), 0.7, 1.1, warm, ir)]]
    lean = lambda y: 3.2 - 0.0168 * (y + 1.5)
    p += [bricks_on([(q @ V((0, y, -lean(y + 1.5) + 0.02)), q @ V((1, 0, 0)), V((0, 1, 0)), q @ V((0, 0, -1)), lean(y) - 0.4, 3.6) for f in range(4) for q in [rot(0, 90 * f, 0)] for y in (0.5, 6.4, 9.6, 12.8)], bk, 6, 0.3, 0.13, 0.08, between(0x9A4E38, 0xD07A5C), 4), masonry(walls(3.3, 1.6, 3.3, -1.5), M('clock stone', 0xB8A890, 0.9), 0.52, 1.0, 0.08)]
    p += [over(chips([(q @ V((s * (lean(y) - 0.3), y, -lean(y))), q @ V((1, 0, 0)), V((0, 1, 0)), q @ V((0, 0, -1)), 0.42 if (i + f) % 2 else 0.3, 0.27, 0.1, shades()()) for f in range(4) for q in [rot(0, 90 * f, 0)] for s in (-1, 1) for i, y in enumerate([0.4 + 0.6 * j for j in range(28)])], M('clock stone', 0xB8A890, 0.9)), lambda o: o)]
    p += [torus(q @ V((0, 20.7, -3.42)), 2.55, 0.09, br, q @ rot(90, 0, 0), 36, 6) for f in range(4) for q in [rot(0, 90 * f, 0)]]
    G('clocktower', p, far=0.25, ao=2.5)
    # Girder gate over the road, with gears in its corners
    p = [box((0, 12.6, z), (15.4, 0.22, 0.3), ir, 0.03) for z in (-1, 1)] + [box((0, 14.6, z), (15.4, 0.22, 0.3), ir, 0.03) for z in (-1, 1)] + [tube([(-15 + 2.5 * k, 12.6, z), (-13.75 + 2.5 * k, 14.6, z), (-12.5 + 2.5 * k, 12.6, z)], 0.1, br, 6, 1) for k in range(12) for z in (-1, 1)]
    for s in (-1, 1):
        p += [box((14.7 * s, 5.8, 0), (0.75, 8.2, 1.2), ir, 0.08), move(plate(cogwheel(14, 2.7, 2.25), 0.4, br, None, (0, 0, 0), 0.04), (12.7 * s, 12.2, -1.5)), move(plate(cogwheel(10, 1.7, 1.35), 0.4, cu, None, (0, 0, 0), 0.04), (9.1 * s, 13.6, -1.5)), ell((12.7 * s, 12.2, -1.8), 0.5, ir, None, 14)]
        p += [tube([(13.7 * s, y, -1.0), (13.7 * s, y + 2.2, -1.0)], 0.3, cu, 12, 1) for y in (0, 3, 6)] + [ell((14.7 * s, 4 + 4 * k, -1.25), 0.25, hot, None, 10) for k in range(2)]
    G('arch', p, far=0.35, ao=1.5)
    p = [tube([(0, -1, 0), (0, 4.6, 0)], [0.17, 0.12], ir, 10), lathe([(0.36, -0.2), (0.36, 0.3), (0.2, 0.5)], ir, 'y', 12), ell((0, 5.1, 0), (0.42, 0.5, 0.42), warm, None, 14)] + [torus((0, y, 0), 0.40, 0.05, br, None, 18, 6) for y in (4.75, 5.1, 5.45)] + [lathe([(0.001, 5.5), (0.52, 5.5), (0.5, 5.6), (0.12, 5.95), (0.001, 6.0)], br, 'y', 20)]
    G('lamp', p, far=0.35, ao=0.5)
    # Pipes that climb out of the ground
    p = [tube([(x, -1, 0), (x, h, 0), (x + d, h + 0.9, 0), (x + d * 2.4, h + 0.9, 0)], r, m, 14, 5) for x, h, d, r, m in ((-1.6, 3.2, 0.9, 0.5, cu), (0.3, 2.1, 0.8, 0.36, br), (1.5, 4.0, -0.8, 0.42, ir))] + [torus((x, y, 0), r, 0.1, ir, None, 20, 6) for x, y, r in ((-1.6, 1, 0.56), (-1.6, 2.6, 0.56), (0.3, 1.2, 0.42), (1.5, 1.6, 0.48), (1.5, 3.2, 0.48))] + [torus((0.3, 1.7, -0.62), 0.34, 0.06, M('valve red', 0xE0352B, 0.4), rot(90, 0, 0), 20, 6), tube([(0.3, 1.7, 0), (0.3, 1.7, -0.62)], 0.06, ir, 8, 1)] + [tube([V((0.3, 1.7, -0.62)) + rot(0, 0, a) @ V((-0.34, 0, 0)), V((0.3, 1.7, -0.62)) + rot(0, 0, a) @ V((0.34, 0, 0))], 0.04, M('valve red', 0xE0352B, 0.4), 8, 1) for a in (0, 60, 120)]
    G('pipes', p, far=0.35, ao=0.8)
    # Crane that swings a crucible
    p = [box((0, 7, 0), (0.7, 8.5, 0.7), M('machine yellow', 0xFFC21A, 0.4), 0.08), box((0, 15.2, -3.0), (0.5, 0.55, 8), M('machine yellow', 0xFFC21A, 0.4), 0.08), box((0, 15, 4), (1.1, 1.1, 1.3), ir, 0.1), tube([(0, 14.8, -9.6), (0, 9.2, -9.6)], 0.07, dark(), 6, 1), lathe([(0.001, -1.6), (1.1, -1.5), (1.5, 0.6), (1.35, 0.6), (1.2, 0.3), (0.001, 0.3)], ir, 'y', 22, (0, 7.9, -9.6)), ell((0, 8.15, -9.6), (1.25, 0.15, 1.25), hot, None, 18), box((0, -0.4, 0), (1.8, 0.6, 1.8), ir, 0.1)]
    G('crane', p, far=0.3, ao=1.2)
    p = [box((0, 0.1, 0), (1.9, 0.55, 1.3), ir, 0.1), lathe([(1.2, 0.5), (0.7, 1.0), (0.65, 1.7), (1.1, 2.1)], ir, 'y', 4, (0, 0, 0), rot(0, 45, 0)), box((0, 2.5, 0), (1.7, 0.45, 0.85), M('anvil', 0x7C8592, 0.3, 0.8), 0.12), lathe([(0.45, 0), (0.36, -0.9), (0.05, -1.7), (0.001, -1.7)], M('anvil', 0x7C8592, 0.3, 0.8), 'x', 14, (-1.7, 2.6, 0))]
    G('block', face(p, (0.42, 0.12), 0.2, 2.45, -0.86), ao=1.2)
    p = [move(plate(cogwheel(12, 1.0, 0.8), 0.7, br, None, (0, 0, 0), 0.05), (0, 0, 0), rot(0, 90, 0)), torus((0, 0, 0), 0.55, 0.38, cu, rot(0, 0, 90), 28, 10)] + both(lambda s: ell((0.4 * s, 0, 0), (0.12, 0.3, 0.3), hot, None, 14))
    G('mover', p, ao=0.6)


# ---- sunken: ruins on the sea bed ------------------------------------------------

def sunken():
    st = stone()
    weed = lambda o: mottled(o, 0x8FA79A, 0xD8DCC4, 0.7, 0x4E8F6A, 0.6)
    gl = lamp_glow('pearl light', 0x7FF3FF, 4)
    def shaft(h, y0=0.6):
        o = lathe([(0.86, y0), (0.80, y0 + 0.3), (0.74, h * 0.5), (0.68, h)], st, 'y', 40)
        return deform(o, lambda p: V((p.x * (1 + 0.05 * cos(16 * math.atan2(p.z, p.x))), p.y, p.z * (1 + 0.05 * cos(16 * math.atan2(p.z, p.x))))))
    p = [weed(box((0, 0, 0), (1.25, 0.6, 1.25), st, 0.08)), weed(shaft(7.2)), weed(lathe([(0.7, 7.1), (1.05, 7.6), (1.15, 7.75)], st, 'y', 24)), weed(box((0, 8.0, 0), (1.3, 0.28, 1.3), st, 0.05))]
    G('column0', p, far=0.35, ao=1.2)
    p = [weed(box((0, 0, 0), (1.25, 0.6, 1.25), st, 0.08)), weed(cut(shaft(4.6), box((0.4, 4.4, 0), (1.6, 0.8, 1.6), st, 0, rot(0, 0, 28)), 30)), weed(move(shaft(3.4), (2.4, 0.5, 1.2), rot(0, 25, 84)))]
    G('column1', p, far=0.35, ao=1.2)
    # A temple that still stands
    p = [weed(box((0, -0.3 + 0.55 * k, 0), (10 - 0.8 * k, 0.3, 7 - 0.8 * k), st, 0.05, None, 1)) for k in range(3)]
    for x, z in [(x, z) for x in (-7.2, -4.3, -1.45, 1.45, 4.3, 7.2) for z in (-4.4, 4.4)] + [(x, 0) for x in (-7.2, 7.2)]:
        p += [weed(move(shaft(6.4, 0.2), (x, 1.0, z))), weed(box((x, 7.55, z), (1.0, 0.22, 1.0), st, 0.04, None, 1))]
    p += [weed(box((0, 8.3, 0), (8.6, 0.55, 5.6), st, 0.06)), weed(plate([(-9, 0), (0, 3.2), (9, 0)], 11.4, st, None, (0, 8.85, 0), 0.05)), weed(box((0, 3.6, 1.2), (4.2, 3.4, 2.4), st, 0.08)), box((0, 2.8, -1.25), (1.2, 2.2, 0.08), gl, 0.02), *[weed(o) for o in pitched(8.6, 3.05, 5.5, 0.55, 9.12, st, (0, 0, 0), 9, 0.75, 0.8, round_=0.0, lift=0.12)], over(masonry(walls(4.2, 6.4, 2.4, 0.4, (0, 0, 1.2)), st, 0.8, 1.5, 0.08, shades(0.75, 1.08)), weed), *[weed(box((-8.2 + 1.17 * i, 8.86, z), (0.3, 0.14, 0.2), st, 0.03, None, 1)) for i in range(15) for z in (-5.7, 5.7)], *[weed(box((-7.0 + 2.0 * i, 8.3, z), (0.5, 0.36, 0.1), st, 0.03, None, 1)) for i in range(8) for z in (-5.65, 5.65)], torus((0, 10.1, -5.75), 0.75, 0.16, gold(), rot(90, 0, 0), 28, 8), ell((0, 10.1, -5.75), 0.35, gl, None, 12)]
    G('temple', p, far=0.25, ao=2.5)
    # A great fish king on a plinth
    p = [weed(box((0, 0.6, 0), (2.6, 1.2, 2.6), st, 0.12)), weed(fuse([ell((0, 4.4, 0), (1.5, 2.6, 1.3), st), ell((0, 7.6, -0.1), (1.35, 1.25, 1.25), st), ell((0, 1.9, 0.1), (1.9, 0.9, 1.7), st), tube([(-1.3, 5.6, 0), (-2.2, 4.6, -0.6), (-2.3, 5.6, -1.4)], [0.5, 0.42, 0.36], st), tube([(1.3, 5.6, 0), (2.0, 4.0, -0.8), (0.8, 3.6, -1.4)], [0.5, 0.42, 0.36], st)] + [ell((0, 9.0 - 0.7 * k, 0.6 + 0.2 * k), (0.18, 0.7, 0.6), st) for k in range(3)], st, 0.12, 4, 4500))]
    p += [tube([(-2.35, 0.8, -1.4), (-2.35, 9.2, -1.4)], 0.13, brass(), 8, 1)] + [tube([(-2.35 + 0.62 * s, 9.9, -1.4), (-2.35 + 0.62 * s, 9.0, -1.4), (-2.35, 8.7, -1.4)], [0.02, 0.1, 0.1], brass(), 6) for s in (-1, 1)] + [tube([(-2.35, 9, -1.4), (-2.35, 10.3, -1.4)], [0.1, 0.02], brass(), 6, 1), lathe([(1.05, 8.5), (1.15, 8.7), (1.0, 8.75)], gold(), 'y', 24)] + [tube([(1.05 * x, 8.6, 1.05 * z), (1.2 * x, 9.35, 1.2 * z)], [0.14, 0.02], gold(), 6, 1) for x, z, _ in ring(8)]
    p += both(lambda s: ell((0.5 * s, 7.85, -1.18), (0.24, 0.3, 0.14), gl, None, 12))
    G('king', p, far=0.3, ao=1.8)
    for k, (lo, hi) in enumerate(((0xE2476B, 0xFFA7A0), (0xF08A2E, 0xFFD98A), (0x8E4FD0, 0xE0B0FF))):
        R.seed(20 + k)
        cm = M(f'coral{k}', 0xFFFFFF, 0.7)
        p = []
        def branch(a, d, l, r, n):
            b = a + d * l
            p.append(tube([a, a.lerp(b, 0.5) + V((rr(-0.1, 0.1), 0.05, rr(-0.1, 0.1))) * l, b], [r, r * 0.8, r * 0.68], cm, 7, 2))
            if n:
                for _ in range(3 if n > 1 else 2):
                    branch(b, (d + V((rr(-0.9, 0.9), rr(0.1, 0.5), rr(-0.9, 0.9)))).normalized(), l * 0.72, r * 0.68, n - 1)
        for _ in range(4):
            branch(V((rr(-0.4, 0.4), -0.2, rr(-0.4, 0.4))), V((rr(-0.5, 0.5), 1, rr(-0.5, 0.5))).normalized(), 1.0, 0.2, 2)
        a, b = lin(lo), lin(hi)
        G(f'coral{k}', [tint(o, lambda q, n, c: mixc(a, b, smooth(0, 2.4, q.y))) for o in p], far=0.35, ao=0.6)
    # Table coral
    p = [tube([(0, -0.3, 0), (0.1, 1.0, 0), (0, 1.8, 0)], [0.5, 0.3, 0.6], M('table coral', 0x3FB8A8, 0.7), 12)]
    for k, (x, y, z, r_) in enumerate(((0, 1.95, 0, 2.0), (0.9, 1.25, 0.5, 1.2), (-0.9, 0.8, -0.4, 1.0))):
        p.append(tint(rock((x, y, z), (r_, 0.24, r_), M('table top', 0xFFFFFF, 0.7), k + 3, 28, 0.3), lambda q, n, c, x=x, z=z, r_=r_: mixc(lin(0x1F8078), lin(0xA8F5DC), smooth(0.2 * r_, 1.1 * r_, math.hypot(q.x - x, q.z - z)))))
    G('table', p, far=0.35, ao=0.8)
    # Kelp that reaches for the light
    p = []
    for k in range(6):
        a, h = k * 1.05, rr(4.5, 8.5)
        x, z = 0.6 * cos(a), 0.6 * sin(a)
        stalk = lambda t: V((x + 0.5 * sin(t * 5 + k), h * t, z + 0.4 * cos(t * 4 + k)))
        q = [tube([stalk(t / 6) - V((0, 0.3, 0)) for t in range(7)], [0.07] * 6 + [0.02], leaf(), 5, 2, cap=False)]
        for i in range(int(h * 2)):
            t = (i + 1) / (h * 2 + 1)
            q.append(leafblade(stalk(t), (cos(i * 2.2 + k), 0, sin(i * 2.2 + k)), 1.0, 0.15, 0.2, leaf(), 0.7, 4, 0.2, (0x3E7A2E, 0xB8C94A), 0))
        for o in q:
            tint(o, lambda v, n, c: (*(lin(0x4E8A35) if c[0] > 0.99 else c[:3]), 1 - min(0.8, 0.055 * max(0, v.y))))
        p += q
    G('kelp', p, far=0.35, ao=0.4)
    p = [lathe([(0.001, -0.2), (0.9, -0.2), (0.75, 0.5), (0.7, 0.8), (0.001, 0.8)], M('anemone foot', 0xB0489C, 0.7), 'y', 20)] + [sway(tint(tube([(0.62 * r * x, 0.7, 0.62 * r * z), (0.85 * r * x, 1.2, 0.85 * r * z), (1.05 * r * x, 1.65, 1.05 * r * z)], [0.09, 0.08, 0.1], M('anemone', 0xFFFFFF, 0.5), 7, 3), lambda q, n, c: mixc(lin(0xFF7AC0), lin(0xFFF0A8), smooth(1.2, 1.7, q.y))), lambda q: 0.10 * max(0, q.y - 0.7)) for r, n in ((1.0, 14), (0.55, 8)) for x, z, _ in ring(n)]
    G('anemone', p, far=0.4, ao=0.4)
    # Treasure
    wd = M('chest wood', 0x7A4A28, 0.7)
    p = [box((0, 0.5, 0), (1.1, 0.55, 0.7), wd, 0.05), move(move(cut(lathe([(0.001, 1.1), (0.7, 1.1), (0.7, -1.1), (0.001, -1.1)], wd, 'x', 24), box((0, -0.5, 0), (2, 0.5, 2), M('chest lining', 0x3E2416, 0.9), 0), 40), (0, 0, -0.7)), (0, 1.05, 0.7), rot(58, 0, 0))] + [box((x, 0.5, 0), (0.09, 0.58, 0.73), gold(), 0.02) for x in (-0.8, 0.8)] + [ell((rr(-0.85, 0.85), rr(1.0, 1.25), rr(-0.5, 0.5)), (0.17, 0.05, 0.17), gold(), rot(rr(-40, 40), 0, rr(-40, 40)), 10) for _ in range(40)] + [ell((x, 1.25, -0.2), 0.16, lamp_glow(f'gem{i}', c, 1.5), None, 6) for i, (x, c) in enumerate(((-0.4, 0xFF3D6A), (0.15, 0x3DFFB0), (0.55, 0x5AA0FF)))]
    G('chest', p, far=0.4, ao=0.7)
    # Creatures
    jm = M('jelly', 0xFFFFFF, 0.2, 0, 0.8)
    p = [tint(lathe(curvy([(0.001, 1.0), (0.6, 0.85), (1.0, 0.35), (1.08, 0.0)]) + curvy([(0.95, -0.05), (0.7, 0.2), (0.001, 0.5)], 3), jm, 'y', 40, deg=60), lambda q, n, c: mixc(lin(0xFF6FD0), lin(0x9FE8FF), smooth(0, 1, q.y)))] + [sway(tint(tube([(0.75 * x, 0, 0.75 * z), (0.6 * x + 0.12, -1.2, 0.6 * z), (0.7 * x, -2.4, 0.7 * z)], [0.06, 0.045, 0.01], jm, 5, 3), lambda q, n, c: lin(0xFFB8EC)), lambda q: 0.12 * max(0, -q.y)) for x, z, _ in ring(9)] + [ell((0, 0.45, 0), (0.45, 0.25, 0.45), lamp_glow('jelly heart', 0xFFD0F6, 3), None, 14)]
    G('jelly', p, far=0.4, ao=0)
    for k, (c, d) in enumerate(((0xFF9A2E, 0xFFF4D8), (0x3FA7FF, 0xFFE14A))):
        f = M(f'fish{k}', 0xFFFFFF, 0.35)
        o = loft([(-1.0, 0, 0.06, 0.1, 0), (-0.7, 0, 0.24, 0.42, 0), (-0.1, 0, 0.3, 0.6, 0), (0.6, 0, 0.16, 0.32, 0), (0.95, 0, 0.05, 0.14, 0)], f, 18, 4)
        tint(o, lambda q, n, u: lin(d) if (0.5 < (q.z * 1.9 + 9) % 1) else lin(c))
        p = [o, plate([(0, 0.05), (0.7, 0.55), (0.55, 0), (0.7, -0.55)], 0.05, M(f'fin{k}', c, 0.5), rot(0, -90, 0), (0, 0, 0.8), 0.01), plate([(-0.4, 0), (0.1, 0.5), (0.5, 0)], 0.05, M(f'fin{k}', c, 0.5), rot(0, -90, 0), (0, 0.5, 0), 0.01)] + both(lambda s: [ell((0.2 * s, 0.12, -0.68), (0.07, 0.11, 0.11), white(), None, 10), ell((0.25 * s, 0.12, -0.7), (0.04, 0.06, 0.06), black(), None, 8)])
        G(f'fish{k}', p, far=0.4, ao=0)
    wh = M('whale', 0xFFFFFF, 0.45)
    o = loft([(-7, 0.3, 1.2, 1.0, 0.3), (-6, 0.2, 2.4, 2.0, 0.3), (-2.5, 0.2, 3.0, 2.8, 0.1), (2, 0.4, 2.2, 2.1, 0), (6, 0.9, 0.8, 0.8, 0), (8, 1.3, 0.35, 0.3, 0)], wh, 30, 6)
    tint(o, lambda q, n, c: mixc(lin(0xDCEBF2), lin(0x3E6C9E), smooth(-1.2, 0.2, q.y)))
    p = [o] + both(lambda s: [plate([(0, 0), (3.4, 0.7), (3.6, 1.4), (0.6, 1.2)], 0.25, M('whale fin', 0x3E6C9E, 0.5), rot(90, 0, 0) @ rot(0, 0 if s > 0 else 180, 0), (2.3 * s, -0.9, -2.2), 0.08), plate([(0, 0), (2.4, 0.9), (2.6, 1.7), (0.3, 1.0)], 0.2, M('whale fin', 0x3E6C9E, 0.5), rot(90, 0, 0) @ rot(0, 0 if s > 0 else 180, 0), (0.1 * s, 1.4, 7.6), 0.06), ell((2.5 * s, 0.1, -5.2), (0.2, 0.3, 0.3), white(), None, 12), ell((2.65 * s, 0.1, -5.3), (0.12, 0.18, 0.18), black(), None, 10)])
    G('whale', p, far=0.35, ao=0)
    sb = M('sub yellow', 0xFFC21A, 0.3)
    p = [loft([(-4.2, 0, 0.5, 0.5, 0), (-3.4, 0, 1.4, 1.4, 0), (-1, 0, 1.8, 1.8, 0), (2, 0, 1.6, 1.6, 0), (4, 0, 0.6, 0.6, 0)], sb, 28, 5), lathe([(0.9, 1.3), (0.8, 2.8), (0.001, 2.9)], sb, 'y', 20, (0, 0, -0.4)), tube([(0, 0, 3.6), (0, 0, 4.35)], 0.13, chrome(), 10, 1), tube([(0.3, 2.8, -0.4), (0.3, 3.8, -0.4), (0.3, 3.9, -0.9)], 0.09, chrome(), 8), torus((0, 0, 4.2), 0.9, 0.09, M('sub red', 0xE0452B, 0.4), rot(90, 0, 0), 24, 6)] + [box((0, 0, 4.25), (0.8, 0.14, 0.05), chrome(), 0.02, rot(0, 0, 45 + 90 * k) @ rot(25, 0, 0)) for k in range(2)] + both(lambda s: [x for z in (-2, 0, 1.8) for x in (torus((1.68 * s, 0.35, z), 0.42, 0.09, M('sub red', 0xE0452B, 0.4), rot(0, 0, 90), 20, 6), ell((1.62 * s, 0.35, z), (0.12, 0.4, 0.4), lamp_glow('win warm', 0xFFC26B, 2.5), None, 14))]) + [ell((0, -0.2, -4.1), 0.35, lamp_glow('headlight', 0xFFF6DC, 6), None, 12)]
    G('sub', p, far=0.35, ao=0.8)
    # Gate of leaning columns with a scallop above
    p = []
    for s in (-1, 1):
        p += [weed(box((14.5 * s, 0, 0), (1.7, 0.8, 1.7), st, 0.1)), weed(move(shaft(10.4), (14.5 * s, 0, 0), None, (1.5, 1, 1.5))), weed(box((14.5 * s, 10.9, 0), (1.8, 0.4, 1.8), st, 0.08)), ell((14.5 * s, 12.0, 0), 0.75, gl, None, 18)]
    p += [weed(box((-10.6 + 4.25 * k, 11.8 + 0.2 * sin(k * 2.0), 0), (2.08, 0.75, 1.3), st, 0.1, rot(0, 0, 1.5 * sin(k * 3)))) for k in range(6)]
    shell = []
    for k in range(11):
        a = math.radians(-75 + 15 * k)
        shell.append(tube([(0, 12.6, -0.4), (1.6 * sin(a), 12.6 + 1.6 * cos(a), -0.9), (3.0 * sin(a), 12.6 + 3.0 * cos(a), -0.4)], [0.15, 0.34, 0.42], M('scallop', 0xFFB7A0, 0.4), 10, 4))
    p += shell
    G('arch', p, far=0.35, ao=2)
    p = [weed(rock((0, 0, 0), (2.3, 0.7, 2.3), st, 3, 20, 0.2))]
    for s, q in ((1, rot(-8, 0, 0)), (-1, rot(42, 0, 0))):
        for k in range(9):
            a = math.radians(-64 + 16 * k)
            p.append(tint(tube([(0, 1.0, 1.4), V((0, 1.0, 1.4)) + q @ V((1.1 * sin(a), 0.42 * -s, -1.3 * cos(a))), V((0, 1.0, 1.4)) + q @ V((1.9 * sin(a), 0.05 * -s, -2.7 * cos(a)))], [0.18, 0.36, 0.3], M('clam', 0xFFFFFF, 0.4), 10, 4), lambda v, n, c: mixc(lin(0x8E5FD0), lin(0xF6DDFB), smooth(1.6, -1.0, v.z))))
    p += [ell((0, 1.55, 0.2), 0.62, lamp_glow('pearl', 0xE8FBFF, 1.6), None, 20)] + both(lambda s: ell((0.7 * s, 2.55, -0.9), (0.2, 0.26, 0.12), white(), None, 12)) + both(lambda s: ell((0.68 * s, 2.52, -1.0), (0.1, 0.14, 0.07), black(), None, 10))
    G('block', p, ao=1.2)
    pf = M('puffer', 0xFFFFFF, 0.5)
    p = [tint(ell((0, 0, 0), (0.92, 0.88, 0.95), pf, None, 26), lambda q, n, c: mixc(lin(0xFFF6D0), lin(0xF2B23A), smooth(-0.35, 0.25, q.y)))]
    for i in range(46):
        y = 1 - 2 * (i + 0.5) / 46
        a = i * 2.39996
        d = V((math.sqrt(1 - y * y) * cos(a), y, math.sqrt(1 - y * y) * sin(a)))
        if d.z < -0.72:
            continue
        p.append(tube([d * 0.84, d * 1.17], [0.075, 0.008], M('spine', 0xE88A2A, 0.6), 5, 1, cap=False))
    p += both(lambda s: [ell((0.42 * s, 0.24, -0.76), (0.22, 0.25, 0.14), white(), None, 14), ell((0.40 * s, 0.22, -0.88), (0.1, 0.13, 0.05), black(), None, 10), ell((1.0 * s, -0.05, 0.15), (0.3, 0.2, 0.05), M('spine', 0xE88A2A, 0.6), rot(0, 40 * s, 0), 10)]) + [torus((0, -0.18, -0.9), 0.14, 0.055, M('lip', 0xE8706A, 0.5), rot(90, 0, 0), 16, 6)]
    G('mover', p, ao=0.3)


# ---- haunted: a fair that never closed --------------------------------------------

def haunted():
    wd, vi, gr = M('old wood', 0x5E4A48, 0.9), M('violet paint', 0x5A3A8E, 0.6), M('green glow', 0x7CFF6A, 0.4, 0, 4)
    lit = lamp_glow('win warm', 0xFFB040, 3)
    st = stone()
    grey = lambda o: mottled(o, 0x5A5E70, 0x8E92A4, 0.9, 0x54704E, 0.5)
    def jack(c, r, mood=0, glow=True):
        """A carved pumpkin. mood 0 grins, 1 gapes."""
        c, om = V(c), M('pumpkin', 0xFFFFFF, 0.55)
        o = ell((0, 0, 0), (r, r * 0.8, r), om, None, 48)
        deform(o, lambda p: V((p.x, p.y, p.z)) * (1 - 0.10 * (0.5 + 0.5 * cos(10 * math.atan2(p.z, p.x))) * math.hypot(p.x, p.z) / r) + V((0, 0.0, 0)))
        a, b = lin(0xC94A12), lin(0xFF9A2A)
        tint(o, lambda p, n, q: mixc(a, b, 0.5 - 0.5 * cos(10 * math.atan2(p.z, p.x)) + 0.2 * p.y / r))
        move(o, c)
        g = lamp_glow('jack', 0xFFD23A, 5) if glow else black()
        z = lambda x, y: c + V((x * r, y * r, -r * math.sqrt(max(0.02, 1 - x * x - (y / 0.8) ** 2)) * 0.98))
        p = [o, tube([c + V((0, 0.72 * r, 0)), c + V((0.05 * r, 1.0 * r, 0)), c + V((0.25 * r, 1.15 * r, 0.05))], [0.16 * r, 0.10 * r, 0.09 * r], M('stalk', 0x5E7A35, 0.9), 7)]
        for s in (-1, 1):
            p.append(plate([(-0.17 * r, -0.12 * r), (0.17 * r, -0.12 * r), (0.05 * r * s, 0.17 * r)], 0.12 * r, g, rot(-10, 20 * s, 0), z(0.36 * s, 0.2), 0))
        if mood == 0:
            p += [plate([(-0.09 * r, 0.07 * r), (0.09 * r, 0.07 * r), (0.09 * r, -0.07 * r), (-0.09 * r, -0.07 * r)], 0.12 * r, g, rot(8, 62 * x, 0), z(x, -0.18 - 0.16 * (1 - (x / 0.6) ** 2)), 0) for x in (-0.55, -0.33, -0.11, 0.11, 0.33, 0.55)]
        else:
            p.append(ell(z(0, -0.22), (0.22 * r, 0.2 * r, 0.08 * r), g, None, 14))
        return p
    for k in range(2):
        G(f'pumpkin{k}', jack((0, 0.75, 0), 1.0, k) + (jack((1.35, 0.45, 0.3), 0.6, 1) if k else []) + [tube([(0.2, 1.7, 0), (0.9, 1.2, 0.8), (1.4, 0.1, 1.1), (2.2, 0.05, 0.8)], 0.05, M('stalk', 0x5E7A35, 0.9), 5, 4)], far=0.35, ao=0.6)
    # Striped tent with a light inside
    def stripes(o, a, b, n):
        return tint(o, lambda p, q, c: lin(a) if int((math.atan2(p.z, p.x) / TAU + 1) * n) % 2 else lin(b))
    cv = M('canvas', 0xFFFFFF, 0.85)
    p = [stripes(lathe([(5.6, -0.4), (5.2, 4.2)], cv, 'y', 48), 0x6A3FA8, 0xE8DCF2, 24), stripes(lathe([(6.0, 4.0), (5.3, 4.4), (2.6, 6.3), (0.4, 9.4), (0.001, 9.5)], cv, 'y', 48), 0x6A3FA8, 0xE8DCF2, 24), tube([(0, 9.2, 0), (0, 12, 0)], 0.08, wd, 6, 1), sway(plate([(0, 0), (1.9, -0.45), (0, -0.9)], 0.05, M('pennant', 0xFF8A2A, 0.8), None, (0, 11.9, 0), 0), lambda q: 0.1 * q.x)]
    p += [box((0, 1.5, -5.3), (1.3, 1.9, 0.12), lit, 0.1)] + both(lambda s: plate([(0, 0), (1.5, 0), (0.4, 3.6), (0, 3.6)], 0.12, vi, rot(0, 0 if s > 0 else 180, 0), (0.55 * s, -0.2, -5.6), 0.03)) + [ell((5.9 * x, 4.1, 5.9 * z), 0.16, lamp_glow(f'bulb{i % 2}', (0xFFB040, 0x7CFF6A)[i % 2], 5), None, 8) for i, (x, z, _) in enumerate(ring(22))]
    G('tent', p, far=0.3, ao=1.5)
    # Carousel: roof, poles and skeleton horses
    p = [lathe([(5.4, -0.3), (5.4, 0.35), (5.0, 0.5), (0.001, 0.5)], vi, 'y', 40), stripes(lathe([(5.9, 5.4), (5.6, 5.9), (1.0, 8.2), (0.001, 9.0)], cv, 'y', 48), 0xFF8A2A, 0x3A2A5E, 24), lathe([(5.9, 5.4), (5.9, 4.9), (5.7, 4.9), (5.7, 5.4)], gold(), 'y', 48), lathe([(1.0, 0.5), (0.9, 5.4), (0.9, 8.2)], gold(), 'y', 20), ell((0, 9.2, 0), 0.45, lamp_glow('orb', 0x7CFF6A, 5), None, 14)]
    for i, (x, z, a) in enumerate(ring(8)):
        y, q = 1.9 + 0.5 * (i % 2), rot(0, a + 90, 0)
        c = V((3.9 * x, y, 3.9 * z))
        bn = M('bone', 0xEDE6D2, 0.6)
        p += [tube([(3.9 * x, 0.5, 3.9 * z), (3.9 * x, 6.5, 3.9 * z)], 0.06, gold(), 8, 1), ell(c, (0.3, 0.38, 0.75), bn, q, 14), tube([c + q @ V((0, 0.2, -0.6)), c + q @ V((0, 0.85, -0.95)), c + q @ V((0, 0.8, -1.35))], [0.2, 0.17, 0.12], bn, 8)] + [tube([c + q @ V((0.2 * s, -0.2, 0.5 * t)), c + q @ V((0.22 * s, -0.75, 0.75 * t)), c + q @ V((0.22 * s, -1.1, 0.5 * t))], [0.1, 0.07, 0.06], bn, 6) for s in (-1, 1) for t in (-1, 1)] + [box(c + V((0, 0.35, 0)), (0.32, 0.08, 0.3), M(f'saddle{i % 3}', (0xE0352B, 0x3FA7D6, 0x8E3FD0)[i % 3], 0.5), 0.05, q)]
        p.append(ell((5.9 * x, 5.15, 5.9 * z), 0.15, lit, None, 8))
    G('carousel', p, far=0.3, ao=1.2)
    # Crooked mansion
    sl = M('slate', 0x34304A, 0.7)
    bd = M('boards', 0xFFFFFF, 0.9)
    clad = lambda o: tint(o, lambda p, n, c: mixc(lin(0x4E4668), lin(0x6E6690), 0.5 + 0.5 * sin(p.y * 9)))
    p = [clad(box((0, 4, 0), (6, 4.6, 4.2), bd, 0.05, None, 1)), gable(6, 4.6, 4.2, 0.7, 0.35, sl, 8.5), clad(box((-4.2, 7, -2.2), (2.2, 7.6, 2.2), bd, 0.05, None, 1)), lathe([(3.3, 14.4), (2.9, 14.8), (1.2, 18.6), (0.001, 22.5)], sl, 'y', 4, (-4.2, 0, -2.2), rot(0, 45, 0)), clad(box((4.6, 11.2, 0.6), (1.2, 3.2, 1.2), bd, 0.04, None, 1)), lathe([(1.9, 14.2), (0.001, 18.4)], sl, 'y', 4, (4.6, 0, 0.6), rot(0, 45, 0)), box((0.8, 2.6, -5.2), (3.2, 0.18, 1.2), sl, 0.05)]
    p += [tube([(x, -0.6, -6.1), (x, 2.6, -6.1)], 0.13, bd, 8, 1) for x in (-2.1, 0.0, 1.8, 3.7)] + door((0.9, -0.5, -4.3), 0.85, 1.35, M('door red', 0x7A1F2E, 0.5), dark())
    p += [x for c in ((-4.2, 2.6, -4.45), (-4.2, 7.0, -4.45), (-4.2, 11.6, -4.45), (3.9, 2.4, -4.25), (3.9, 6.2, -4.25), (0.6, 6.2, -4.25), (0.4, 10.4, -4.24), (4.6, 12.0, -0.65)) for x in pane(c, 0.6, 0.95, lit, dark())]
    p += [clad(plate([(-5.95, 0), (0, 4.5), (5.95, 0)], 8.3, bd, None, (0, 8.55, 0), 0))]
    p += behind(p, -4.11, 4.11)
    grim = between(0x443C5C, 0x776EA0)
    rf_ = shades(0.75, 1.35)
    p += [siding(walls(6, 9.1, 4.2, -0.6), bd, 0.4, 0.06, grim, None, 2.4), siding(walls(2.2, 15.2, 2.2, -0.6, (-4.2, 0, -2.2)), bd, 0.4, 0.06, grim), siding(walls(1.2, 6.4, 1.2, 8.0, (4.6, 0, 0.6)), bd, 0.36, 0.05, grim), siding([(V((0, 8.5, z)), V((-z, 0, 0)).normalized(), V((0, 1, 0)), V((0, 0, z)).normalized(), 6, 4.5) for z in (-4.15, 4.15)], bd, 0.4, 0.06, grim, lambda y: 6 - y / 0.7667)]
    p += pitched(6, 4.6, 4.2, 0.78, 8.9, sl, (0, 0, 0), 11, 0.5, 0.9, trim=dark(), shade=rf_, jag=0.12) + hipped(2.2, 2.2, 14.5, 7.4, 0.55, sl, (-4.2, 0, -2.2), 12, 0.42, shade=rf_, jag=0.1) + hipped(1.2, 1.2, 14.25, 4.2, 0.35, sl, (4.6, 0, 0.6), 8, 0.36, shade=rf_, jag=0.1)
    p += [tube([(-4.2, 21.5, -2.2), (-4.2, 23.6, -2.2)], [0.09, 0.02], dark(), 6, 1), tube([(4.6, 18.0, 0.6), (4.6, 19.6, 0.6)], [0.07, 0.02], dark(), 6, 1), box((-0.6, 13.2, 1.5), (0.5, 1.9, 0.5), M('sooty brick', 0x5A4048, 0.9), 0.05), masonry(walls(0.5, 3.4, 0.5, 11.6, (-0.6, 0, 1.5)), M('sooty brick', 0x5A4048, 0.9), 0.28, 0.45, 0.05)] + [box((c[0], c[1] + e, c[2] - 0.12), (0.85, 0.09, 0.2), dark(), 0.03) for c in ((-4.2, 2.6, -4.45), (-4.2, 7.0, -4.45), (-4.2, 11.6, -4.45), (3.9, 2.4, -4.25), (3.9, 6.2, -4.25), (0.6, 6.2, -4.25)) for e in (1.1, -1.08)]
    p += [box((c[0] + 0.92 * s, c[1], c[2] - 0.04), (0.24, 0.98, 0.06), vi, 0.03, rot(0, 0, 7 * s * ((i % 3) - 1))) for i, c in enumerate(((-4.2, 2.6, -4.45), (-4.2, 7.0, -4.45), (3.9, 2.4, -4.25), (3.9, 6.2, -4.25), (0.6, 6.2, -4.25))) for s in (-1, 1)]
    p += [tube([(-2.1 + 0.35 * i, 0.1, -6.1), (-2.1 + 0.35 * i, 0.75, -6.1)], 0.035, bd, 5, 1) for i in range(6)] + [tube([(-2.1, 0.78, -6.1), (0, 0.72, -6.1)], 0.05, bd, 6, 1)]
    for o in p:
        deform(o, lambda q: V((q.x + 0.012 * q.y * q.y * 0.35, q.y, q.z)))
    G('mansion', p, far=0.25, ao=2)
    outs = [[(-0.7, 0), (0.7, 0), (0.7, 1.4)] + [(0.7 * cos(a), 1.4 + 0.7 * sin(a)) for a in [pi * k / 8 for k in range(1, 8)]] + [(-0.7, 1.4)], [(-0.22, 0), (0.22, 0), (0.22, 1.1), (0.75, 1.1), (0.75, 1.5), (0.22, 1.5), (0.22, 2.2), (-0.22, 2.2), (-0.22, 1.5), (-0.75, 1.5), (-0.75, 1.1), (-0.22, 1.1)], [(-0.8, 0), (0.8, 0), (0.8, 1.7), (0.5, 1.7), (0.5, 2.0), (-0.5, 2.0), (-0.5, 1.7), (-0.8, 1.7)]]
    for k in range(3):
        p = [grey(plate(outs[k], 0.35, st, rot(rr(-6, 6), 0, rr(-7, 7)), (0, -0.1, 0), 0.05)), grey(rock((0, -0.1, -0.7), (1.0, 0.3, 1.0), st, k + 2, 14, 0.3))]
        G(f'grave{k}', p, far=0.4, ao=0.7)
    gm = M('ghost white', 0xFFFFFF, 0.4, 0, 0.7)
    o = lathe(curvy([(0.001, 1.78), (0.42, 1.66), (0.7, 1.2), (0.75, 0.5), (0.9, -0.5)]) + curvy([(0.62, -0.42), (0.45, 0.1), (0.001, 0.3)]), gm, 'y', 48, deg=60)
    deform(o, lambda q: q + V((0, 0.16 * sin(6 * math.atan2(q.z, q.x)) * smooth(0.2, -0.5, q.y), 0)))
    tint(o, lambda q, n, c: mixc(lin(0x9FC4FF), lin(0xF4F8FF), smooth(-0.6, 1.0, q.y)))
    p = [o] + both(lambda s: [ell((0.24 * s, 1.15, -0.6), (0.12, 0.18, 0.08), black(), None, 12), tube([(0.65 * s, 0.8, -0.1), (1.0 * s, 0.95, -0.45), (1.15 * s, 1.25, -0.55)], [0.17, 0.14, 0.08], gm, 8)]) + [ell((0, 0.75, -0.68), (0.12, 0.17, 0.07), black(), None, 12)]
    for o in p:
        sway(o, lambda q: 0.05 + 0.10 * max(0, 0.6 - q.y))
    G('ghost', p, far=0.4, ao=0)
    # A bare tree with a face
    bk = M('dead bark', 0x3E3440, 0.95)
    p = [tube([(0, -0.6, 0), (0.2, 2.0, 0), (-0.1, 4.4, 0.2), (0.4, 6.4, 0)], [1.0, 0.62, 0.5, 0.3], bk, 12, 4)]
    def limb(a, d, l, r, n):
        m = a + d * l * 0.5 + V((rr(-0.2, 0.2), rr(-0.2, 0.3), rr(-0.2, 0.2))) * l * 0.5
        b = a + d * l
        p.append(tube([a, m, b], [r, r * 0.75, r * 0.4], bk, 7, 3))
        if n:
            for _ in range(2):
                limb(b, (d + V((rr(-0.9, 0.9), rr(-0.2, 0.7), rr(-0.9, 0.9)))).normalized(), l * 0.62, r * 0.45, n - 1)
    for y, a in ((3.2, 0.2), (4.2, 2.6), (5.0, 4.4), (5.8, 1.2), (6.3, 3.6)):
        limb(V((0.1, y, 0)), V((cos(a), 0.55, sin(a))).normalized(), 2.4, 0.26, 2)
    p += [tube([(0.5 * x, 0.3, 0.5 * z), (1.6 * x, -0.1, 1.6 * z), (2.2 * x, -0.6, 2.2 * z)], [0.4, 0.2, 0.05], bk, 7) for x, z, _ in ring(6, 1, 0.3)]
    p += both(lambda s: ell((0.1 + 0.26 * s, 2.7, -0.50), (0.13, 0.19, 0.1), gr, rot(0, 0, 18 * s), 10)) + [ell((0.1, 2.1, -0.56), (0.24, 0.16, 0.09), gr, None, 12)]
    G('deadtree', p, far=0.3, ao=1.2)
    # Fairground gate: a huge grinning pumpkin over the road
    p = [tube([(-14.6, -1, 0), (-14.8, 6, 0), (-11.5, 12.0, 0), (0, 14.2, 0), (11.5, 12.0, 0), (14.8, 6, 0), (14.6, -1, 0)], [0.9, 0.7, 0.6, 0.6, 0.6, 0.7, 0.9], bk, 12, 6)] + [tube([(-13.7, 9.2, 0.2), (0, 11.6, 0.4), (13.7, 9.2, 0.2)], 0.2, bk, 8, 5)] + jack((0, 14.6, -0.4), 2.6, 0) + jack((-14.7, 0.6, -1.6), 1.3, 1) + jack((14.7, 0.6, -1.6), 1.3, 0)
    p += [ell((x, 11.42 - 0.0128 * x * x, 0.3), 0.24, lamp_glow(f'bulb{i % 2}', (0xFFB040, 0x7CFF6A)[i % 2], 5), None, 8) for i, x in enumerate(range(-11, 12, 2))]
    p += [box((-6.5 + 13 * i, 12.2, -0.8), (3.2, 0.9, 0.12), vi, 0.1, rot(0, 0, 6 - 12 * i)) for i in range(2)]
    G('arch', p, far=0.35, ao=1.5)
    p = [tube([(0, -0.8, 0), (0, 3.2, 0), (0.1, 4.3, 0), (0.9, 4.7, 0), (1.1, 4.2, 0)], [0.14, 0.09, 0.08, 0.07, 0.05], iron(), 8)] + jack((1.1, 3.55, 0), 0.48, 0)
    G('lamp', p, far=0.35, ao=0.4)
    p = [box((-1.6 + 0.4 * k, 0.8, 0), (0.05, 1.3 + 0.25 * (k % 2), 0.05), iron(), 0.01) for k in range(9)] + [ell((-1.6 + 0.4 * k, 2.2 + 0.25 * (k % 2), 0), (0.08, 0.16, 0.08), iron(), None, 6) for k in range(9)] + [box((0, y, 0), (1.8, 0.05, 0.07), iron(), 0.01) for y in (0.3, 1.7)]
    G('fence', p, far=0.5, ao=0.3)
    p = [lathe([(0.001, 0.2), (1.2, 0.25), (1.7, 0.9), (1.75, 1.7), (1.45, 2.3), (1.65, 2.45), (1.5, 2.5), (1.3, 2.25), (0.001, 2.2)], iron(), 'y', 32), ell((0, 2.22, 0), (1.35, 0.12, 1.35), gr, None, 20), torus((0, 1.6, 0), 1.75, 0.1, iron(), None, 32, 6)] + [ell((rr(-0.9, 0.9), 2.35, rr(-0.9, 0.9)), rr(0.12, 0.3), gr, None, 10) for _ in range(9)] + [tube([(1.4 * x, 0.6, 1.4 * z), (1.9 * x, -0.2, 1.9 * z)], [0.2, 0.12], iron(), 8, 1) for x, z, _ in ring(3, 1, pi / 2)] + [tube([(1.6 * cos(a), 0.15, 1.6 * sin(a)), (0.4 * cos(a), 0.25, 0.4 * sin(a))], 0.2, wd, 7, 1) for a in (0.2, 1.4, 2.7, 3.8, 5.1)] + [ell((0, 0.25, 0), (1.0, 0.25, 1.0), lamp_glow('embers', 0xFF6A1A, 4), None, 12)]
    G('block', p, ao=1)
    G('mover', jack((0, 0, 0), 0.98, 0), ao=0.2)
    # Falling coffin for the slamming block
    cw = M('coffin', 0x6A3A2A, 0.7)
    out = [(-1.0, -2.6), (1.0, -2.6), (1.9, 1.0), (1.1, 2.6), (-1.1, 2.6), (-1.9, 1.0)]
    p = [move(plate(out, 3.0, cw, None, (0, 0, 0), 0.12), (0, 1.6, 0), rot(0, 0, 90), (1, 1.12, 1))]
    p += [box((0, 1.6, z), (0.12, 0.9, 0.06), gold(), 0.02) for z in (-1.54, 1.54)] + [box((-0.45, 1.6, z), (0.55, 0.12, 0.06), gold(), 0.02) for z in (-1.54, 1.54)] + [tube([(x, 3.0, 0), (x * 0.3, 7, 0), (0, 12, 0)], 0.08, iron(), 6, 1) for x in (-2.2, 2.2)] + both(lambda s: ell((1.4 * s, 2.0, -1.55), (0.3, 0.36, 0.1), gr, None, 12))
    G('stomp', p, far=0.4, ao=0.8)
    p = [ell((0, 0, 0), (0.16, 0.16, 0.26), M('bat', 0x2E2640, 0.8), None, 12)] + both(lambda s: [sway(plate([(0, 0), (0.7, 0.28), (1.3, 0.05), (1.0, -0.12), (0.75, -0.02), (0.5, -0.22), (0.25, -0.05)], 0.03, M('bat', 0x2E2640, 0.8), rot(70, 0, 0) @ rot(0, 0 if s > 0 else 180, 0), (0.1 * s, 0.03, 0), 0), lambda q: 0.35 * abs(q.x)), ell((0.06 * s, 0.05, -0.24), 0.03, lamp_glow('eye red', 0xFF2F3E, 8), None, 6), tube([(0.08 * s, 0.12, -0.1), (0.12 * s, 0.28, -0.1)], [0.05, 0.005], M('bat', 0x2E2640, 0.8), 5, 1)])
    G('bat', p, ao=0)


# ---- volcano: basalt and fire ---------------------------------------------------------

def volcano():
    bs, hot = M('basalt', 0xFFFFFF, 0.85), lamp_glow('magma', 0xFF6A1A, 6)
    dkr = lambda o, k=0.6: mottled(o, 0x2A2630, 0x575260, k)
    for k in range(2):
        R.seed(4 + k)
        p = []
        for i in range(-3, 4):
            for j in range(-3, 4):
                x, z = 1.05 * (i + 0.5 * (j % 2)), 0.91 * j
                d = math.hypot(x, z)
                if d > 3.0:
                    continue
                h = (9 - 2.3 * d + rr(-1.2, 1.2)) * (1 if k else 0.62)
                p.append(dkr(lathe([(0.60, -1), (0.60, h), (0.5, h + 0.08), (0.001, h + 0.08)], bs, 'y', 6, (x, 0, z), rot(0, 30, 0), deg=20)))
        G(f'basalt{k}', p, far=0.35, ao=1.2)
    # The mountain itself, seen from afar
    o = lathe([(60, -6), (44, 6), (30, 20), (20, 36), (14, 48), (12.5, 50), (10.5, 48), (8, 44), (0.001, 43)], bs, 'y', 72)
    mod(o, 'SUBSURF', levels=1); bake(o)
    deform(o, lambda p: V((p.x, p.y, p.z)) * 1.0 + V((p.x, 0, p.z)) * (0.13 * noise.noise(p * 0.09) + 0.07 * sin(9 * math.atan2(p.z, p.x) + 0.06 * p.y)))
    def lava_run(p, n, c):
        a = math.atan2(p.z, p.x)
        run = max(smooth(0.055, 0.02, abs(((a - b + 0.12 * sin(p.y * 0.22 + b * 5) + pi) % TAU) - pi)) for b in (-1.9, -0.9, 0.5, 2.2, 3.0))
        return mixc(mixc(lin(0x2E2830), lin(0x5A4E54), fbm(p, 0.12)), (2.6, 0.55, 0.05), run * smooth(8, 26, p.y))
    p = [tint(o, lava_run), ell((0, 45, 0), (9, 1.6, 9), hot, None, 30)]
    G('volcano', p, far=0.4, ao=0)
    # Dragon ribs over the road
    bn = M('bone', 0xFFFFFF, 0.6)
    aged = lambda o: mottled(o, 0xB8A98C, 0xF2E9D2, 0.6)
    p = []
    for s in (-1, 1):
        for z, w in ((-1.6, 0.96), (1.6, 1.0)):
            p.append(aged(tube([(1.0 * s, 14.4, z), (7.5 * s, 14.6 * w, z), (13.2 * s, 10.5, z), (15.2 * s, 4.5, z * 1.2), (14.0 * s, -1.5, z * 1.3)], [0.62, 0.6, 0.55, 0.45, 0.12], bn, 12, 6)))
    p += [aged(fuse([ell((0, 14.7, z), (0.95, 0.8, 0.85), bn), ell((0, 15.8, z), (0.22, 0.9, 0.35), bn)], bn, 0.14, 3)) for z in (-1.7, 0, 1.7)]
    G('arch', p, far=0.35, ao=1)
    # Skull with fire in it
    p = [aged(fuse([ell((0, 3.4, 1.0), (2.4, 2.1, 2.6), bn), ell((0, 2.5, -2.0), (1.5, 1.1, 2.3), bn), ell((0, 2.9, -3.7), (1.0, 0.7, 0.8), bn)] + both(lambda s: [tube([(1.4 * s, 4.8, 1.2), (2.4 * s, 6.6, 2.4), (2.2 * s, 8.4, 3.6)], [0.6, 0.42, 0.06], bn), ell((1.5 * s, 4.1, -0.4), (0.75, 0.45, 0.9), bn)]), bn, 0.13, 4, 5000)), aged(fuse([ell((0, 0.7, -1.4), (1.35, 0.42, 2.7), bn), ell((0, 0.9, 1.0), (1.8, 0.6, 1.2), bn)], bn, 0.13, 3, 1600))]
    p += both(lambda s: ell((1.35 * s, 3.4, -1.15), (0.5, 0.45, 0.4), hot, None, 14)) + [aged(tube([(x, 1.75, z), (x, 1.05, z)], [0.18, 0.02], bn, 6, 1)) for x, z in ((-0.95, -3.3), (-0.4, -4.0), (0.4, -4.0), (0.95, -3.3), (-1.2, -2.4), (1.2, -2.4))]
    G('skull', p, far=0.3, ao=1.5)
    # Obsidian blades
    ob = M('obsidian', 0x1C1622, 0.08, 0.1)
    for k in range(2):
        R.seed(9 + k)
        p = []
        for i in range(6):
            a, l = i * 1.05, rr(2, 4.8) * (1.4 if i == 0 else 1)
            d = V((cos(a) * 0.4 * (i > 0), 1, sin(a) * 0.4 * (i > 0))).normalized()
            p.append(angle_shade(tube([V((0.7 * d.x, -0.5, 0.7 * d.z)), d * l * 0.6 + V((0.4 * d.x, 0, 0.4 * d.z)), d * l], [0.5, 0.42, 0.01], ob, 5, 1, cap=False), 15))
        p += [ell((0, 0.05, 0), (1.3, 0.12, 1.3), hot, None, 14)]
        G(f'obsidian{k}', p, far=0.45, ao=0.5)
    # Forge temple cut from black stone
    p = [dkr(box((0, 0.6 + 2.8 * k, 0), (9 - 1.9 * k, 1.5, 7 - 1.5 * k), bs, 0.2, None, 2, (0.93, 0.93))) for k in range(4)] + [box((0, 3.4, -7.0), (1.7, 3.0, 0.8), hot, 0.1)] + both(lambda s: [dkr(box((2.7 * s, 3.6, -7.3), (0.75, 4.2, 0.9), bs, 0.12)), dkr(tube([(5.5 * s, 6, -4.5), (6.6 * s, 10, -5.2), (5.8 * s, 13.5, -5.8)], [0.9, 0.6, 0.05], bs, 8)), lathe([(0.4, 0.4), (0.8, 1.4), (1.2, 1.6), (0.95, 1.4), (0.001, 1.2)], iron(), 'y', 14, (4.8 * s, 0.6, -8.4)), dkr(lathe([(0.9, -1.0), (0.75, 0.2), (0.4, 0.6), (0.4, 1.1), (0.001, 1.2)], bs, 'y', 8, (4.8 * s, 0, -8.4))), ell((4.8 * s, 2.5, -8.4), (0.7, 0.95, 0.7), hot, None, 12)]) + [dkr(box((0, 8.0, -7.4), (3.9, 0.7, 1.1), bs, 0.12)), ell((0, 12.8, 0), 1.5, hot, None, 18), torus((0, 12.4, 0), 2.0, 0.35, iron(), None, 28, 8)] + [tube([(1.6 * x, 10.2, 1.6 * z), (2.0 * x, 12.3, 2.0 * z)], 0.2, iron(), 8, 1) for x, z, _ in ring(4, 1, 0.8)]
    G('forge', p, far=0.3, ao=2)
    p = [dkr(lathe([(0.9, -0.5), (0.7, 0.4), (0.35, 0.9), (0.35, 2.4), (0.9, 3.0), (1.0, 3.3), (0.8, 3.3), (0.6, 3.0), (0.001, 3.0)], bs, 'y', 8)), ] + [sway(o, lambda q: 0.10 * max(0, q.y - 3.2)) for o in flame((0, 3.05, 0), 0.72, 2.1, (0xFF5A14, 0xFFA02A, 0xFFE07A))]
    G('brazier', p, far=0.4, ao=0.5)
    p = [dkr(rock((0, 0.8, 0), (2.4, 1.7, 2.4), bs, 4.4, 28, 0.35)), torus((0, 2.1, 0), 0.95, 0.4, bs, None, 20, 8), ell((0, 2.15, 0), (0.9, 0.35, 0.9), hot, None, 16)] + [tube([(0.9 * x, 2.1, 0.9 * z), (1.6 * x, 1.5, 1.6 * z), (2.2 * x, 0.2, 2.2 * z)], [0.16, 0.2, 0.26], hot, 7) for x, z, _ in ring(4, 1, 0.5)]
    tint(p[1], lambda q, n, c: lin(0x3A3440))
    G('block', p, ao=1)
    o = rock((0, 0, 0), 0.97, bs, 7.7, 34, 0.25, 9, 0.6, 30)
    tint(o, lambda q, n, c: mixc(lin(0x2E2830), (3.2, 0.75, 0.08), smooth(0.10, 0.02, abs(noise.noise(q * 2.6)))))
    G('mover', [o, ell((0, 0, 0), 0.85, hot, None, 18)], ao=0)
    fr = M('obsidian face', 0x3A3444, 0.4)
    p = [dkr(box((0, 1.9, 0), (3.0, 1.9, 2.0), bs, 0.35, None, 3)), dkr(box((0, 4.2, 0), (2.3, 0.7, 1.6), bs, 0.2)), tube([(0, 4.6, 0), (0, 12, 0)], 0.35, iron(), 10, 1)] + [x for z, s_ in ((-2.0, 1), (2.0, -1)) for s in (-1, 1) for x in (ell((1.05 * s, 2.4, z), (0.55, 0.34, 0.16), hot, rot(0, 0, 18 * s * -1), 14),)] + [box((-1.4 + 0.56 * k, 1.05, z), (0.2, 0.36, 0.1), hot, 0.04, None, 1) for k in range(6) for z in (-2.0, 2.0)]
    G('stomp', p, far=0.4, ao=1)


# ---- meadow: farm country ---------------------------------------------------------------

def meadow():
    wd, tr_, fol = M('trunk', 0x7A5636, 0.9), M('house trim', 0xFFF8EC, 0.6), leaf()
    warm = lamp_glow('win warm', 0xFFD48A, 1.6)
    # Windmill with sails of its own
    br = M('brick', 0xFFFFFF, 0.9)
    o = lathe([(3.4, -0.6), (3.1, 1), (2.3, 9), (2.1, 10)], br, 'y', 8, (0, 0, 0), rot(0, 22.5, 0))
    tint(o, lambda p, n, c: mixc(mixc(lin(0xF7EFE0), lin(0xE2D3B8), fbm(p, 0.8)), lin(0xB5644A), smooth(2.4, 2.0, p.y)))
    p = [o, lathe([(0.001, 9.9), (2.6, 9.9), (2.4, 10.3), (1.6, 11.8), (0.6, 12.8), (0.001, 13.0)], M('thatch', 0xB8743A, 0.95), 'y', 24), torus((0, 4.6, 0), 3.3, 0.12, wd, None, 28, 6), tube([(0, 10.8, 1), (0, 11.0, -3.0)], 0.28, wd, 10, 1)] + [tube([(3.3 * x, 4.6, 3.3 * z), (3.3 * x, 5.5, 3.3 * z)], 0.06, wd, 5, 1) for x, z, _ in ring(16)] + [torus((0, 5.5, 0), 3.3, 0.07, wd, None, 28, 6)] + door((0, -0.4, -3.05), 0.7, 1.2, M('door green', 0x3F7D4E, 0.6), tr_) + pane((0, 7.2, -2.35), 0.4, 0.55, warm, tr_)
    p[1] = cone(2.75, 9.75, 3.3, M('thatch', 0xB8743A, 0.95), (0, 0, 0), 8, 26, lambda t: 2.75 * max(0, 1 - t ** 1.6) ** 0.62, 0.1, 0.0, None, 0.3)
    p += [lathe([(2.4, 4.5), (3.36, 4.5), (3.36, 4.62), (2.4, 4.62)], wd, 'y', 24, closed=True)] + [tube([(2.7 * x, 3.7, 2.7 * z), (3.25 * x, 4.52, 3.25 * z)], 0.08, wd, 5, 1) for x, z, _ in ring(8, 1, pi / 8)]
    # Stone foot and patches of brick on each of the eight sides
    def side(y0, y1, r0, r1):
        a, b = r0 * cos(pi / 8), r1 * cos(pi / 8)
        out = []
        for k in range(8):
            g = TAU * k / 8
            e, u = V((cos(g), 0, sin(g))), V((0, y1 - y0, 0)) + V((cos(g), 0, sin(g))) * (b - a)
            out.append((e * a + V((0, y0, 0)), V((-sin(g), 0, cos(g))), u.normalized(), V((cos(g) * (y1 - y0), a - b, sin(g) * (y1 - y0))).normalized(), min(r0, r1) * sin(pi / 8), u.length))
        return out
    p += [masonry(side(-0.6, 1, 3.4, 3.1), stone(), 0.4, 0.7, 0.08, between(0x8A8478, 0xC4BCA8)), bricks_on(side(1, 9, 3.1, 2.3), M('mill brick', 0xC4735A, 0.9), 6, 0.24, 0.11, 0.04)] + [x for y, z in ((4.0, -2.62),) for x in pane((0, y + 1.9, -2.5), 0.36, 0.48, warm, tr_)] + [torus((0, 9.7, 0), 2.16, 0.12, wd, None, 24, 6)]
    p += [lathe([(0.001, 9.85), (2.6, 9.85), (2.3, 10.2), (1.5, 11.7), (0.001, 12.7)], M('thatch', 0xB8743A, 0.95), 'y', 16), ell((0, 13.05, 0), 0.2, wd, None, 10)]
    G('mill', p, far=0.3, ao=1.5)
    p = [ell((0, 0, 0), 0.42, wd, None, 14)]
    for k in range(4):
        q = rot(0, 0, 90 * k)
        p += [tube([q @ V((0, 0, 0)), q @ V((0, 7.2, 0))], [0.14, 0.07], wd, 6, 1), sway(box(q @ V((0.75, 4.2, 0.05)), (0.68, 2.9, 0.025), M('sail cloth', 0xFFF4DC, 0.9), 0.01, q, 1), lambda v: 0.02)] + [tube([q @ V((0, 1.4 + 0.7 * j, -0.02)), q @ V((1.45, 1.4 + 0.7 * j, -0.02))], 0.035, wd, 4, 1, cap=False) for j in range(9)]
    G('mill.rotor', p, far=0.35, ao=0)
    # Barn
    rd = M('barn red', 0xFFFFFF, 0.8)
    pl = lambda o: tint(o, lambda q, n, c: mixc(lin(0xA82A22), lin(0xD8483A), 0.5 + 0.5 * sin(q.x * 7 + q.z * 7) + 0.0))
    prof = [(-4.4, 0), (4.4, 0), (4.4, 4.6), (3.2, 7.0), (0, 8.8), (-3.2, 7.0), (-4.4, 4.6)]
    p = [pl(plate(prof, 13, rd, None, (0, -0.4, 0), 0.02)), plate([(-5.0, 4.0), (-3.5, 7.2), (0, 9.15), (3.5, 7.2), (5.0, 4.0), (4.8, 3.9), (3.3, 6.9), (0, 8.75), (-3.3, 6.9), (-4.8, 3.9)], 14, M('roof grey', 0x5E6470, 0.8), None, (0, -0.2, 0), 0.02)]
    p += [box((0, 1.7, -6.55), (1.9, 2.0, 0.1), M('barn red dark', 0x8E2019, 0.8), 0.03)] + [box(c, h, tr_, 0.02, q) for c, h, q in (((0, 3.75, -6.6), (2.05, 0.13, 0.1), None), ((-1.95, 1.7, -6.6), (0.13, 2.0, 0.1), None), ((1.95, 1.7, -6.6), (0.13, 2.0, 0.1), None), ((0, 1.7, -6.68), (0.1, 2.0, 0.05), None), ((-0.98, 1.7, -6.7), (0.09, 2.2, 0.05), rot(0, 0, 27)), ((0.98, 1.7, -6.7), (0.09, 2.2, 0.05), rot(0, 0, -27)))] + pane((0, 6.1, -6.55), 0.75, 0.75, M('hayloft', 0x3A2418, 0.9), tr_) + [lathe([(1.6, -0.5), (1.6, 9), (1.3, 10.2), (0.001, 10.8)], M('silo', 0xC9D0DB, 0.4, 0.5), 'y', 24, (6.8, 0, 3))] + [torus((6.8, y, 3), 1.62, 0.05, steel(), None, 28, 5) for y in range(1, 10, 2)]
    p += behind(p, -6.5, 6.5)
    up = lambda x: (4.6 + (4.4 - abs(x)) * 2.0 if abs(x) > 3.2 else 7.0 + (3.2 - abs(x)) * 1.8 / 3.2) - 0.05
    red = between(0x9A241D, 0xD24A3A)
    p += [battens([(V((0, -0.4, z)), V((-z / 6.5, 0, 0)), V((0, 1, 0)), V((0, 0, z / 6.5)), 4.38, 0) for z in (-6.5, 6.5)], rd, 0.4, 0.05, red, up), battens(walls(4.4, 4.5, 6.5, -0.4, (0, 0, 0), 'lr'), rd, 0.4, 0.05, red)]
    tin = M('roof grey', 0x5E6470, 0.8)
    for s in (-1, 1):
        for a, b in (((5.0, 3.8), (3.5, 7.0)), ((3.5, 7.0), (0, 8.95))):
            foot, top = V((a[0] * s, a[1], 0)), V((b[0] * s, b[1], 0))
            p.append(tiles(foot, (0, 0, 1), top - foot, V(((a[1] - b[1]) * -s, abs(a[0] - b[0]), 0)), 7.0, (top - foot).length, tin, 7, 0.55, 0.07, 0.0))
    p += [caps((0, 8.98, -7.05), (0, 8.98, 7.05), 0.2, tin), box((0, 9.5, 2.0), (0.7, 0.6, 0.7), tr_, 0.04), cone(1.15, 10.05, 0.95, tin, (0, 0, 2.0), 3, 12), lathe([(1.0, 10.05), (0.001, 10.95)], tin, 'y', 12, (0, 0, 2.0)), tube([(0, 10.9, 2.0), (0, 11.9, 2.0)], 0.04, dark(), 6, 1), plate([(-0.6, 0), (0.35, 0.0), (0.35, -0.16), (0.7, 0.09), (0.35, 0.34), (0.35, 0.18), (-0.6, 0.18)], 0.05, gold(), None, (0, 11.6, 2.0), 0.01)] + [box((x, 9.5 + 0.18 * i, 2.0 + 0.7 * q), (0.5, 0.05, 0.04), dark(), 0, rot(25, 0, 0), 1) for q in (-1, 1) for i in range(-2, 3) for x in (0,)]
    p += [masonry(walls(4.46, 0.9, 6.56, -0.7), stone(), 0.45, 0.9, 0.07, between(0x7E8484, 0xB8BCB4))] + [q for x in (-1, 1) for z in (-3.2, 0, 3.2) for q in [move(o, (4.42 * x, 1.9, z), rot(0, -90 * x, 0)) for o in pane((0, 0, 0), 0.6, 0.6, M('hayloft', 0x3A2418, 0.9), tr_)]]
    G('barn', p, far=0.25, ao=1.8)
    # Cottage with a thatched roof and flowers
    p = [box((0, 1.5, 0), (3.2, 2.0, 2.4), M('plaster', 0xFFF3DC, 0.9), 0.08), gable(3.2, 2.9, 2.4, 0.6, 0.45, M('thatch', 0xB8743A, 0.95), 3.3), plate([(-3.15, 0), (0, 2.7), (3.15, 0)], 4.7, M('plaster', 0xFFF3DC, 0.9), None, (0, 3.45, 0), 0), box((1.9, 6.0, 0.7), (0.4, 1.1, 0.4), M('chimney brick', 0xB5644A, 0.9), 0.05)] + door((0, -0.4, -2.42), 0.6, 1.15, M('door blue', 0x3A7CC4, 0.5), tr_) + [x for s in (-1.9, 1.9) for x in pane((s, 1.7, -2.42), 0.55, 0.6, warm, tr_)] + [x for s in (-1.9, 1.9) for x in flowers((s, 0.95, -2.65), 0.6, int(s))]
    p += behind(p, -2.42, 2.42, 0)
    th, bm, br_ = M('thatch', 0xB8743A, 0.95), M('beam', 0x5E3E28, 0.9), M('chimney brick', 0xB5644A, 0.9)
    p += pitched(3.2, 2.9, 2.4, 0.66, 3.72, th, (0, 0, 0), 9, ends=0.8, cap=th, **STRAW)
    p += [box((x, 1.7, z), (0.11, 1.8, 0.05), bm, 0.03) for z in (-2.42, 2.42) for x in (-3.1, -0.95, 0.95, 3.1)] + [box((0, y, z), (3.2, 0.11, 0.05), bm, 0.03) for z in (-2.42, 2.42) for y in (3.4,)] + [box((x, 4.4, z), (0.09, 1.0, 0.05), bm, 0.03, rot(0, 0, q)) for z in (-2.38, 2.38) for x, q in ((0, 0), (-0.85, -40), (0.85, 40))]
    p += both(lambda s: [box((3.22 * s, 1.7, z), (0.05, 1.8, 0.11), bm, 0.03) for z in (-2.3, -0.8, 0.8, 2.3)] + [box((3.22 * s, 1.75, 0), (0.05, 0.1, 2.35), bm, 0.03), box((3.22 * s, 3.35, 0), (0.05, 0.12, 2.4), bm, 0.03)] + [box((3.22 * s, 0.75, 1.55 * q), (0.05, 0.09, 1.2), bm, 0.03, rot(52 * q, 0, 0)) for q in (-1, 1)] + [move(o, (3.2 * s, 2.55, 0), rot(0, -90 * s, 0)) for o in pane((0, 0, 0), 0.5, 0.45, warm, tr_)])
    p += [masonry(walls(3.24, 0.75, 2.44, -0.5), stone(), 0.38, 0.6, 0.08, between(0x8A8478, 0xC4BCA8)), bricks_on(walls(3.2, 3.3, 2.4), br_, 5), masonry(walls(0.4, 2.0, 0.4, 5.1, (1.9, 0, 0.7)), br_, 0.2, 0.36, 0.04), box((1.9, 7.1, 0.7), (0.52, 0.1, 0.52), br_, 0.03)]
    G('cottage', p, far=0.3, ao=1.3)
    hy = M('hay', 0xFFFFFF, 0.95)
    def bale(c, r, w):
        o = lathe([(0.001, w), (r * 0.94, w), (r, w * 0.85), (r, -w * 0.85), (r * 0.94, -w), (0.001, -w)], hy, 'x', 28, (0, 0, 0))
        tint(o, lambda p, n, q: mixc(lin(0xB98A2E), lin(0xF6D872), 0.5 + 0.5 * sin(26 * math.hypot(p.y, p.z)) * (abs(n.x) > 0.7) + 0.25 * noise.noise(p * 9)))
        return move(o, c)
    G('hay', [bale((0, 0.85, 0), 0.95, 0.75), bale((1.7, 0.85, 0.2), 0.95, 0.75), move(bale((0, 0, 0), 0.95, 0.75), (0.85, 2.4, 0.1))], far=0.35, ao=0.8)
    # Beasts
    def beast(col, spots, head, n, sz, wool=False):
        bm = M(n, 0xFFFFFF, 0.9)
        body = fuse([ell((0, 1.25, 0.1), (0.62, 0.62, 1.05), bm)] + ([ell((0.45 * x, 1.3 + 0.35 * y, 0.95 * z), 0.42, bm) for x in (-1, 1) for y in (-1, 0, 1) for z in (-0.8, -0.2, 0.4, 0.95)] if wool else [ell((0, 1.55, -0.85), (0.4, 0.42, 0.5), bm)]), bm, 0.07, 3, 2600)
        tint(body, lambda p, q, c: mixc(lin(col), lin(spots), smooth(0.08, 0.16, noise.noise(p * 1.25 + V((3, 1, 4))))))
        hm = M(n + ' head', head, 0.7)
        p = [body, ell((0, 1.75, -1.35), (0.3, 0.32, 0.46), hm, rot(18, 0, 0), 18), ell((0, 1.6, -1.72), (0.24, 0.18, 0.16), M('muzzle', 0xF2B8A8, 0.6), None, 14)]
        p += both(lambda s: [ell((0.17 * s, 1.88, -1.66), (0.07, 0.1, 0.05), white(), None, 10), ell((0.165 * s, 1.87, -1.70), (0.04, 0.06, 0.03), black(), None, 8), ell((0.42 * s, 1.92, -1.15), (0.2, 0.08, 0.11), hm, rot(0, 0, -20 * s), 10), ell((0.09 * s, 1.62, -1.87), 0.025, black(), None, 6)] + [tube([(0.32 * s, 0.85, 0.65 * z), (0.32 * s, 0.05, 0.65 * z)], [0.15, 0.12], hm if wool else M(n + ' leg', col, 0.8), 9, 1) for z in (-1, 1.15)])
        if not wool:
            p += both(lambda s: tube([(0.2 * s, 2.05, -1.15), (0.38 * s, 2.3, -1.2)], [0.06, 0.015], M('horn', 0xE9DEC2, 0.5), 6, 1)) + [sway(tube([(0, 1.55, 0.95), (0.05, 1.2, 1.35), (0, 0.6, 1.3)], [0.05, 0.035, 0.09], hm, 6), lambda q: 0.1), torus((0, 1.52, -1.05), 0.36, 0.04, M('collar', 0xE0352B, 0.6), rot(60, 0, 0), 20, 6), ell((0, 1.21, -1.27), (0.1, 0.12, 0.1), gold(), None, 12)]
        G(n, [move(o, (0, 0, 0), None, sz) for o in p], far=0.35, ao=0.5)
    beast(0xF8F4EC, 0x2E2622, 0x4A3A34, 'cow', 1.15)
    beast(0xFBF7EE, 0xF1EADB, 0x4A3E3A, 'sheep', 0.9, True)
    # Sunflower: taller than a kart
    p = [sway(tube([(0, -0.3, 0), (0.1, 1.4, 0), (0, 2.7, 0)], [0.07, 0.06, 0.05], M('stem', 0x4E8F35, 0.8), 7), lambda q: 0.03 * max(0, q.y))]
    q = rot(-62, 0, 0)
    p += [ell(V((0, 2.75, -0.1)) + q @ V((0.52 * x, 0.0, 0.52 * z)), (0.24, 0.025, 0.1), M('sunflower', 0xFFC21A, 0.7), q @ rot(0, math.degrees(-math.atan2(z, x)), 0), 8) for x, z, _ in ring(15)] + [ell((0, 2.77, -0.12), (0.34, 0.1, 0.34), M('sun heart', 0x5A3418, 0.95), q, 16)] + [leafblade((0, y, 0), (cos(a), 0, sin(a)), 0.75, 0.2, 0.6, fol, 0.5, 5, 0.3, (0x3C7A2C, 0x8CC94A), 0) for y, a in ((0.8, 0.4), (1.2, 2.6), (1.7, 4.6))]
    G('sunflower', p, far=0.4, ao=0.3)
    R.seed(3)
    p = [tube([(0, -0.4, 0), (0.15, 1.3, 0), (0, 2.6, 0.1)], [0.4, 0.28, 0.2], wd, 9)] + [blob(c, r, fol, i, 0x3E8A34, 0xA8DB57, 14, 2, 5.5) for i, (c, r) in enumerate((((0, 4.1, 0), 1.7), ((1.3, 3.3, 0.4), 1.2), ((-1.2, 3.4, -0.4), 1.3), ((0.1, 3.2, -1.3), 1.1)))]
    p += [ell(c, 0.15, M('apple', 0xE8322E, 0.35), None, 10) for c in [land(p[1:], (0, 3.6, 0), (cos(a) * cos(e), sin(e), sin(a) * cos(e))) for a, e in [(rr(0, TAU), rr(-0.4, 0.8)) for _ in range(26)]] if c]
    G('appletree', p, far=0.3, ao=1.2)
    p = [tube([(0, -0.5, 0), (0, 2.8, 0)], 0.07, wd, 6, 1), tube([(-1.2, 2.0, 0), (1.2, 2.0, 0)], 0.06, wd, 6, 1), box((0, 1.7, 0), (0.42, 0.55, 0.2), M('shirt check', 0x3FA7D6, 0.9), 0.1), ell((0, 2.65, 0), 0.32, M('sack', 0xD9B27A, 0.95), None, 16), lathe([(0.001, 2.84), (0.65, 2.82), (0.33, 2.88), (0.26, 3.3), (0.001, 3.35)], M('straw hat', 0xE8C25A, 0.95), 'y', 20)] + both(lambda s: [box((0.75 * s, 2.0, 0), (0.42, 0.15, 0.13), M('shirt check', 0x3FA7D6, 0.9), 0.06), ell((0.11 * s, 2.7, -0.3), 0.045, black(), None, 8)] + [tube([(1.15 * s, 2.0, 0), (1.4 * s, 1.95 + 0.1 * k, 0.1 * k - 0.1)], [0.03, 0.01], hy, 4, 1) for k in range(3)]) + [tube([(-0.12, 2.52, -0.29), (0, 2.47, -0.32), (0.12, 2.52, -0.29)], 0.018, black(), 5)]
    G('scarecrow', p, far=0.4, ao=0.5)
    # Covered bridge over the road, one bay
    p = both(lambda s: [pl(box((14.2 * s, 5.0, 0), (0.2, 3.4, 5.0), rd, 0.02, None, 1)), box((14.2 * s, 0.2, 0), (0.25, 1.4, 5.0), M('barn red dark', 0x8E2019, 0.8), 0.02, None, 1), tube([(14.2 * s, -2, -4.6), (14.2 * s, 9, -4.6)], 0.3, wd, 8, 1)]) + [plate([(-15.6, 8.2), (0, 14.4), (15.6, 8.2), (15.4, 7.8), (0, 13.9), (-15.4, 7.8)], 10.4, M('roof grey', 0x5E6470, 0.8), None, (0, 0, 0), 0.02)] + [tube([(-14, 8.6, z), (14, 8.6, z)], 0.2, wd, 8, 1) for z in (-4.6, 0)] + [tube([(0, 8.6, z), (0, 13.8, z)], 0.16, wd, 7, 1) for z in (-4.6, 0)] + both(lambda s: [tube([(7 * s, 8.6, z), (0, 12.0, z)], 0.14, wd, 7, 1) for z in (-4.6, 0)])
    red = between(0x9A241D, 0xD24A3A)
    p += both(lambda s: [battens([(V((14.2 * s + 0.2 * q, 1.6, 0)), V((0, 0, 1)), V((0, 1, 0)), V((q, 0, 0)), 5.0, 6.8) for q in (-1, 1)], rd, 0.5, 0.05, red)])
    p += [tiles((15.7 * s, 8.18, 0), (0, 0, 1), (-15.7 * s, 6.3, 0), (6.3 * s, 15.7, 0), 5.2, 16.9, M('roof grey', 0x5E6470, 0.8), 16, 0.6, 0.09, 0.0) for s in (-1, 1)] + [caps((0, 14.45, -5.2), (0, 14.45, 5.2), 0.22, M('roof grey', 0x5E6470, 0.8))]
    G('bridge', p, far=0.4, ao=2)
    p = [tube([(-14.6, -1, 0), (-14.6, 9, 0)], 0.35, wd, 10, 1), tube([(14.6, -1, 0), (14.6, 9, 0)], 0.35, wd, 10, 1), tube([(-15.4, 9.2, 0), (15.4, 9.2, 0)], 0.3, wd, 10, 1), box((0, 10.6, 0), (6.5, 1.2, 0.16), M('sign wood', 0xC98F52, 0.8), 0.15), box((0, 10.6, -0.12), (6.1, 0.95, 0.1), M('sign cream', 0xFFF3DC, 0.7), 0.1)] + both(lambda s: [bale((14.6 * s, 0.9, -1.22), 0.95, 0.75), tube([(4 * s, 9.4, 0), (4 * s, 9.9, 0)], 0.05, steel(), 5, 1)]) + [ell((-4.4 + 2.2 * k, 10.6, -0.28), (0.62, 0.62, 0.12), M(f'fruit{k}', (0xE8322E, 0xFFC21A, 0xF57F20, 0x6BBF3A, 0x8E3FD0)[k], 0.5), None, 18) for k in range(5)]
    G('arch', p, far=0.4, ao=1)
    p = [bale((0, 1.25, 0), 1.3, 1.6)] + [move(bale((0, 0, 0), 1.0, 1.1), (0, 3.2, 0))]
    G('block', face(p, (0.45, 0.2), 0.2, 3.3, -1.02), ao=1.2)
    # A runaway tractor
    gr = M('tractor green', 0x2F8F4A, 0.35)
    p = [box((0, 0.85, -0.45), (0.34, 0.32, 0.75), gr, 0.1, None, 3), box((0, 0.75, 0.5), (0.4, 0.35, 0.35), gr, 0.08), box((0, 1.25, 0.75), (0.32, 0.3, 0.08), black(), 0.05), tube([(0.18, 1.1, -0.7), (0.18, 1.75, -0.7)], 0.05, chrome(), 8, 1), torus((0, 1.3, 0.15), 0.18, 0.03, black(), rot(60, 0, 0), 16, 6)] + both(lambda s: [lathe([(0.2, 0.18), (0.62, 0.2), (0.7, 0.1), (0.7, -0.1), (0.62, -0.2), (0.2, -0.18)], rubber(), 'x', 26, (0.68 * s, 0.7, 0.55)), ell((0.66 * s, 0.7, 0.55), (0.24, 0.3, 0.3), M('machine yellow', 0xFFC21A, 0.4), None, 14), lathe([(0.12, 0.12), (0.34, 0.13), (0.38, 0), (0.34, -0.13), (0.12, -0.12)], rubber(), 'x', 20, (0.5 * s, 0.38, -0.85)), ell((0.2 * s, 0.95, -1.2), (0.12, 0.15, 0.06), white(), None, 12), ell((0.19 * s, 0.94, -1.25), (0.06, 0.08, 0.03), black(), None, 8)]) + [tube([(-0.16, 0.68, -1.21), (0, 0.62, -1.23), (0.16, 0.68, -1.21)], 0.025, black(), 5)]
    G('mover', p, ao=0.5)
    p = [lathe([(1.0, -0.4), (1.0, 0.9), (0.85, 0.9), (0.85, 0.3), (0.001, 0.3)], M('well stone', 0xA8A29A, 0.95), 'y', 16)] + both(lambda s: tube([(0.95 * s, 0.4, 0), (0.95 * s, 2.5, 0)], 0.08, wd, 6, 1)) + [gable(1.3, 0.8, 0.9, 0.1, 0.12, M('thatch', 0xB8743A, 0.95), 2.4), tube([(-0.95, 1.9, 0), (0.95, 1.9, 0)], 0.09, wd, 8, 1), tube([(0.2, 1.9, 0), (0.2, 1.41, 0)], 0.02, dark(), 5, 1), lathe([(0.001, 0.85), (0.2, 0.85), (0.24, 1.2), (0.21, 1.2), (0.18, 0.9), (0.001, 0.9)], wd, 'y', 16, (0.2, 0, 0)), tube([(-0.02, 1.17, 0), (0.2, 1.42, 0), (0.42, 1.17, 0)], 0.018, dark(), 6, 5)]
    p += [round_wall(lambda y: 0.99, -0.4, 0.82, M('well stone', 0xA8A29A, 0.95), 0.3, 12, 0.07), torus((0, 0.88, 0), 0.94, 0.12, M('well stone', 0xA8A29A, 0.95), None, 20, 6, 0.6)] + pitched(1.3, 0.8, 0.9, 0.16, 2.56, M('thatch', 0xB8743A, 0.95), (0, 0, 0), 5, 0.26, 0.9, lift=0.05) + [tube([(0.95, 1.9, 0), (1.2, 1.9, 0), (1.2, 1.62, 0), (1.36, 1.62, 0)], 0.035, iron(), 6, 1)] + [torus((-0.2 + 0.08 * i, 1.9, 0), 0.105, 0.025, M('straw rope', 0xE8D29A, 0.95), rot(0, 0, 90), 12, 5) for i in range(8)]
    G('well', p, far=0.4, ao=0.8)


# ---- candy: everything looks edible --------------------------------------------------------

def candy():
    pk, wt, ch, mt = M('icing pink', 0xFF8FC0, 0.3), M('icing white', 0xFFF9F4, 0.35), M('chocolate', 0x5E3320, 0.3), M('mint', 0x8FF0CE, 0.3)
    ck = M('cookie', 0xFFFFFF, 0.85)
    dough = lambda o: tint(o, lambda p, n, c: mixc(lin(0xC98246), lin(0xF0BE7E), fbm(p, 2.2)))
    def sprinkle(at, n, r=0.09):
        return [tube([V(p) - d * r * 1.6, V(p) + d * r * 1.6], r * 0.55, M(f'sprinkle{i % 5}', (0xFF4F7B, 0xFFD23F, 0x3FC8F0, 0x7BE06A, 0xB07CFF)[i % 5], 0.3), 6, 1) for i, (p, d) in enumerate((at(i), V((rr(-1, 1), rr(-0.4, 0.4), rr(-1, 1))).normalized()) for i in range(n))]
    for k, (a, b) in enumerate(((0xFF4F8B, 0xFFF6FA), (0x3FC8F0, 0xFFF6B8), (0x8EE05A, 0xFF8AD0))):
        o = lathe([(0.001, 0.42), (1.2, 0.42), (1.6, 0.26), (1.72, 0), (1.6, -0.26), (1.2, -0.42), (0.001, -0.42)], M(f'lolly{k}', 0xFFFFFF, 0.12), 'z', 72, (0, 5.4, 0))
        tint(o, lambda p, n, c: lin(a) if ((math.atan2(p.y - 5.4, p.x) / TAU * 4 + math.hypot(p.x, p.y - 5.4) * 0.75) % 1) < 0.5 else lin(b))
        p = [o, tube([(0, -0.5, 0), (0, 4.0, 0)], 0.13, wt, 10, 1)] + both(lambda s: ell((0.42 * s, 3.55, 0), (0.42, 0.22, 0.12), M(f'bow{k}', a, 0.4), rot(0, 0, 22 * s), 14)) + [ell((0, 3.55, 0), 0.15, M(f'bow{k}', a, 0.4), None, 10)]
        G(f'lolly{k}', [move(q, (0, 0, 0), None, (1, 1 + 0.12 * k, 1)) for q in p], far=0.35, ao=0.3)
    def striped(o, ax, a=0xE8283A, b=0xFFF9F4, k=1.1):
        return tint(o, lambda p, n, c: lin(a) if ((p.dot(ax) * k + math.atan2(n.dot(V((0, 0, 1))), n.dot(V((1, 0, 0)))) / TAU) % 1) < 0.5 else lin(b))
    p = [striped(tube([(0, -0.5, 0), (0, 3.6, 0), (0.35, 4.8, 0), (1.2, 5.0, 0), (1.7, 4.2, 0)], [0.3] * 5, M('cane', 0xFFFFFF, 0.15), 18, 8), V((0, 1, 0)))]
    G('cane', p, far=0.35, ao=0.4)
    # Gingerbread house
    p = [dough(box((0, 1.8, 0), (3.2, 2.3, 2.6), ck, 0.12)), dough(plate([(-3.15, 0), (0, 3.1), (3.15, 0)], 5.0, ck, None, (0, 4.0, 0), 0)), gable(3.2, 3.2, 2.6, 0.7, 0.3, ch, 3.9), tube([(-3.9, 3.5, -3.0), (0, 7.4, -3.0), (3.9, 3.5, -3.0)], 0.24, wt, 10, 1)]
    p += [ell((x, 7.5 - 1.02 * abs(x), -3.2), 0.26, M(f'gum{i % 4}', (0xFF4F7B, 0xFFD23F, 0x7BE06A, 0x3FC8F0)[i % 4], 0.15), None, 14) for i, x in enumerate((-3.4, -2.55, -1.7, -0.85, 0, 0.85, 1.7, 2.55, 3.4))]
    p += [plate([(-0.7, 0), (0.7, 0), (0.7, 1.7)] + [(0.7 * cos(a), 1.7 + 0.7 * sin(a)) for a in [pi * k / 8 for k in range(1, 8)]] + [(-0.7, 1.7)], 0.2, ch, None, (0, -0.4, -2.65), 0.05), ell((0.42, 1.0, -2.8), 0.09, gold(), None, 8)] + [x for s in (-1.95, 1.95) for x in (lathe([(0.001, 0.1), (0.62, 0.1), (0.7, 0)], wt, 'z', 24, (s, 2.1, -2.62), rot(0, 180, 0)), lathe([(0.001, 0.12), (0.5, 0.12)], lamp_glow('win candy', 0xFFE07A, 2.2), 'z', 24, (s, 2.1, -2.64), rot(0, 180, 0)))] + [striped(tube([(3.3 * s, -0.5, -2.7), (3.3 * s, 3.9, -2.7)], 0.22, M('cane', 0xFFFFFF, 0.15), 14, 4), V((0, 1, 0))) for s in (-1, 1)]
    p += behind(p, -2.62, 2.62, 0, 4)
    R.seed(9)
    p += pitched(3.2, 3.2, 2.6, 0.72, 4.24, ch, (0, 0, 0), 7, 0.62, 0.8, round_=0.9, lift=0.14, shade=shades(0.8, 1.5))
    gum = lambda i: M(f'gum{i % 4}', (0xFF4F7B, 0xFFD23F, 0x7BE06A, 0x3FC8F0)[i % 4], 0.15)
    p += [ell((s * (0.5 + 0.8 * j), 7.62 - 0.8 * j - 0.38, -2.5 + 1.0 * i + 0.5 * (j % 2)), (0.2, 0.2, 0.2), gum(i + j), None, 10) for s in (-1, 1) for j in range(4) for i in range(6)]
    p += [tube([(3.95 * s, 3.45, -3.2 + 0.4 * i), (3.98 * s, 3.2 - l * 0.5, -3.2 + 0.4 * i), (3.98 * s, 3.1 - l, -3.2 + 0.4 * i)], [0.2, 0.14, 0.09], wt, 8, 2) for s in (-1, 1) for i, l in [(i, rr(0.1, 0.55)) for i in range(17)]] + [tube([(3.92 * s, 3.52, -3.3), (3.92 * s, 3.52, 3.3)], 0.2, wt, 8, 1) for s in (-1, 1)]
    p += both(lambda s: [tube([(3.24 * s, 0.35 + 0.28 * abs(math.sin(i * pi / 4)), -2.5 + 0.21 * i) for i in range(25)], 0.07, wt, 6, 2)] + [x for z in (-1.2, 1.2) for x in (lathe([(0.001, 0.1), (0.55, 0.1), (0.62, 0)], wt, 'x', 22, (3.2 * s, 2.1, z), rot(0, 0 if s > 0 else 180, 0)), lathe([(0.001, 0.12), (0.44, 0.12)], lamp_glow('win candy', 0xFFE07A, 2.2), 'x', 22, (3.22 * s, 2.1, z), rot(0, 0 if s > 0 else 180, 0)), tube([(3.36 * s, 1.62, z), (3.36 * s, 2.58, z)], 0.05, wt, 6, 1), tube([(3.36 * s, 2.1, z - 0.46), (3.36 * s, 2.1, z + 0.46)], 0.05, wt, 6, 1))] + [ell((3.24 * s, 3.4, z), 0.17, gum(j), None, 10) for j, z in enumerate((-2.0, -1.0, 0, 1.0, 2.0))])
    p += [tube([(-3.1 + 0.258 * i, 0.3 + 0.24 * abs(math.sin(i * pi / 4)), -2.76) for i in range(9)], 0.07, wt, 6, 2), tube([(1.03 + 0.258 * i, 0.3 + 0.24 * abs(math.sin(i * pi / 4)), -2.76) for i in range(9)], 0.07, wt, 6, 2)] + [tube([(s - 0.5, 2.1, -2.84), (s + 0.5, 2.1, -2.84)], 0.05, wt, 6, 1) for s in (-1.95, 1.95)] + [tube([(s, 1.6, -2.84), (s, 2.6, -2.84)], 0.05, wt, 6, 1) for s in (-1.95, 1.95)] + [torus((0, 4.7, -2.62), 0.5, 0.13, gum(0), rot(90, 0, 0), 20, 8), ell((0, 4.7, -2.68), 0.2, gum(1), None, 12)]
    p += [box((1.7, 6.9, 1.0), (0.42, 1.0, 0.42), ck, 0.1), ell((1.7, 7.95, 1.0), (0.55, 0.2, 0.55), wt, None, 14)]
    G('ginger', p, far=0.25, ao=1.3)
    def cupcake(c, s, col, cherry=True):
        c = V(c)
        cup = lathe([(0.75, 0), (1.05, 1.0), (0.95, 1.02), (0.001, 1.0)], M(f'cup{col:x}', 0xFFFFFF, 0.6), 'y', 48)
        deform(cup, lambda p: V((p.x * (1 + 0.05 * cos(20 * math.atan2(p.z, p.x))), p.y, p.z * (1 + 0.05 * cos(20 * math.atan2(p.z, p.x))))))
        tint(cup, lambda p, n, q: lin(0xFFF3DC) if cos(20 * math.atan2(p.z, p.x)) > 0 else lin(0xE86A9A))
        pts = []
        for i in range(60):
            t = i / 59
            r = 0.88 * (1 - t) ** 0.75
            pts.append((r * cos(t * 6.5 * pi), 1.05 + 1.25 * t, r * sin(t * 6.5 * pi)))
        ic = M(f'swirl{col:x}', col, 0.35)
        p = [cup, lathe([(0.98, 0.98), (0.8, 1.35), (0.3, 1.95), (0.001, 2.0)], ic, 'y', 24), tube(pts, [0.27 - 0.17 * i / 59 for i in range(60)], ic, 9, 1)]
        p += sprinkle(lambda i: ((0.98 - 0.36 * (i % 3)) * cos(i * 2.4), 1.4 + 0.33 * (i % 3), (0.98 - 0.36 * (i % 3)) * sin(i * 2.4)), 16, 0.07)
        if cherry:
            p += [ell((0, 2.52, 0), 0.24, M('cherry', 0xE0182E, 0.12), None, 16), tube([(0, 2.7, 0), (0.12, 3.05, 0)], 0.02, M('stem', 0x4E8F35, 0.8), 5, 1)]
        return [move(o, c, None, s) for o in p]
    for k, col in enumerate((0xFFA6D0, 0x9FE8FF)):
        G(f'cupcake{k}', cupcake((0, -0.1, 0), 2.0, col), far=0.3, ao=0.8)
    # The great cake
    p = []
    for k, (r, y, h, c) in enumerate(((9, 0, 5, 0xFFF3E0), (6.4, 5, 4.2, 0xFFB3D4), (3.8, 9.2, 3.6, 0xFFF3E0))):
        p += [lathe([(r, y - 0.5), (r, y + h - 0.4), (r - 0.4, y + h), (0.001, y + h)], M(f'sponge{k}', c, 0.5), 'y', 56), torus((0, y + 0.25, 0), r, 0.36, pk if k % 2 == 0 else wt, None, 56, 8), torus((0, y + h - 0.15, 0), r - 0.1, 0.34, wt if k % 2 == 0 else pk, None, 56, 8)]
        n = int(r * 3)
        p += [tube([((r + 0.02) * x, y + h - 0.2, (r + 0.02) * z), ((r + 0.12) * x, y + h - 0.6 - 0.9 * (0.5 + 0.5 * sin(i * 2.7)), (r + 0.12) * z)], [0.34, 0.24], wt if k % 2 == 0 else pk, 8, 1) for i, (x, z, _) in enumerate(ring(n))]
        p += [ell(((r - 0.8) * x, y + h + 0.3, (r - 0.8) * z), 0.42, M('cherry', 0xE0182E, 0.12), None, 14) for x, z, _ in ring(int(r * 1.6), 1, 0.2)] if k < 2 else []
    p += [x for i, (x_, z_, _) in enumerate(ring(6)) for x in (striped(tube([(2.4 * x_, 12.6, 2.4 * z_), (2.4 * x_, 15.2, 2.4 * z_)], 0.17, M('cane', 0xFFFFFF, 0.15), 10, 4), V((0, 1, 0)), (0xFF4F7B, 0x3FC8F0, 0xFFD23F)[i % 3]), sway(ell((2.4 * x_, 15.6, 2.4 * z_), (0.16, 0.34, 0.16), lamp_glow('candle', 0xFFC24A, 8), None, 8), lambda q: 0.05))] + [plate(star(5, 1.3, 0.55), 0.35, gold(), None, (0, 14.2, 0), 0.08), tube([(0, 12.6, 0), (0, 13.4, 0)], 0.09, gold(), 6, 1)]
    G('cake', p, far=0.25, ao=1.5)
    # Doughnut over the road
    ic = M('glaze', 0xFFFFFF, 0.2)
    p = [move(dough(torus((0, 0, 0), 15.6, 2.4, ck, None, 72, 16, 0.75)), (0, 0.6, 0), rot(90, 0, 0), (1, 0.92, 1))]
    g = torus((0, 0, 0), 15.6, 2.5, ic, None, 96, 16, 0.75)
    deform(g, lambda q: q if q.y > -0.1 + 0.5 * sin(11 * math.atan2(q.z, q.x)) else V((q.x, q.y, q.z)) * 0.985 + V((q.x, 0, q.z)).normalized() * 0 + V((0, 0.35, 0)))
    tint(g, lambda q, n, c: lin(0xFF8FC0))
    p.append(move(g, (0, 0.6, -0.06), rot(-90, 0, 0), (1, 0.92, 1)))
    def on_ring(i):
        a = pi * (0.03 + 0.94 * ((i * 0.618) % 1))
        r = 15.6 + 1.3 * sin(i * 1.7)
        x, y = r * cos(a), 0.6 + 0.92 * r * sin(a)
        return tuple(land([g], (x, y, 0), (0, 0, -1)) or (x, y, -1.9))
    p += sprinkle(on_ring, 90, 0.26)
    G('arch', p, far=0.35, ao=1.5)
    p = []
    for k, (c, y, r) in enumerate(((0xFF6FA8, 0, 1.4), (0xFFD23F, 0, 1.0), (0x7BE06A, 0, 0.8))):
        x, z = ((-0.9, 0.2), (1.3, -0.3), (0.3, -1.4))[k]
        p.append(lathe([(r, -0.2), (r * 0.96, r * 0.3), (r * 0.7, r * 1.1), (r * 0.3, r * 1.4), (0.001, r * 1.45)], M(f'gumdrop{k}', c, 0.35), 'y', 24, (x, y, z)))
    G('gumdrops', p, far=0.4, ao=0.5)
    fl = M('floss', 0xFFFFFF, 0.95)
    p = [striped(tube([(0, -0.5, 0), (0.1, 2.0, 0), (0, 3.6, 0)], [0.32, 0.24, 0.2], M('cane', 0xFFFFFF, 0.15), 12, 5), V((0, 1, 0)))] + [blob(c, r, fl, i + 5, 0xF06FB0, 0xFFD6EC, 16, 3, 6.6, 0) for i, (c, r) in enumerate((((0, 5.0, 0), 1.9), ((1.4, 4.2, 0.4), 1.3), ((-1.3, 4.3, -0.4), 1.4), ((0.1, 4.0, -1.4), 1.2), ((0.2, 4.1, 1.3), 1.2)))]
    G('flosstree', p, far=0.3, ao=1)
    p = [lathe([(0.001, -1.2), (0.25, -0.6), (1.35, 3.0), (1.45, 3.1), (1.3, 3.2), (0.001, 3.2)], M('cone', 0xE0A050, 0.8), 'y', 28)] + [ell((0.55 * cos(a), 3.7 + 1.0 * (i // 3), 0.55 * sin(a) * (1 - i // 3)), 1.05 - 0.1 * (i // 3), M(f'scoop{i}', (0xFFB3D4, 0xFFF3DC, 0x9FE8C8, 0x8A5236)[i], 0.6), None, 20) for i, a in enumerate((0, 2.1, 4.2, 0))] + [ell((0, 5.8, 0), 0.3, M('cherry', 0xE0182E, 0.12), None, 14), tube([(0.3, 4.6, 0.3), (0.9, 6.6, 0.9)], 0.17, ch, 8, 1)]
    G('cone', p, far=0.3, ao=0.8)
    # Kitchen things for the bakery at night
    st = steel()
    p = [box((0, 4.5, 0), (4.5, 5.2, 3.5), M('oven red', 0xD8362E, 0.25), 0.4, None, 3), box((0, 3.4, -3.5), (3.4, 2.4, 0.2), dark(), 0.3), box((0, 3.4, -3.68), (2.7, 1.7, 0.1), lamp_glow('oven glow', 0xFFA02A, 3.5), 0.2), tube([(-3.0, 6.4, -4.1), (3.0, 6.4, -4.1)], 0.2, chrome(), 10, 1)] + both(lambda s: tube([(3.0 * s, 6.4, -4.1), (3.0 * s, 6.4, -3.4)], 0.14, chrome(), 8, 1)) + [lathe([(0.001, 0.4), (0.45, 0.4), (0.5, 0)], wt, 'z', 18, (-3.2 + 1.6 * k, 8.3, -3.5), rot(0, 180, 0)) for k in range(5)] + [tube([(0, 9.5, 1), (0, 14, 1)], 0.9, M('oven pipe', 0x8E97A6, 0.4, 0.7), 18, 1)]
    p += [box((0, 2.0 + 0.7 * i, 3.52), (3.0, 0.14, 0.08), dark(), 0.03) for i in range(7)] + [box((3.2, 7.8, 3.6), (0.5, 0.4, 0.2), dark(), 0.06), tube([(3.2, 7.6, 3.7), (3.3, 4, 3.9), (3.1, -0.4, 3.7)], 0.12, black(), 8)]
    G('oven', p, far=0.3, ao=1.5)
    p = [lathe([(0.001, -0.2), (2.1, -0.2), (2.3, 0.2), (2.5, 4.4), (2.3, 4.4), (2.1, 3.6), (0.001, 3.6)], M('mug', 0x3FA7D6, 0.2), 'y', 36), torus((2.9, 2.2, 0), 1.15, 0.3, M('mug', 0x3FA7D6, 0.2), rot(90, 0, 0), 28, 10), lathe([(0.001, 3.7), (2.2, 3.7)], M('cocoa', 0x6A3A22, 0.2), 'y', 32)] + [ell((rr(-1.2, 1.2), 3.9, rr(-1.2, 1.2)), (0.5, 0.35, 0.5), wt, None, 14) for _ in range(5)] + [plate(star(5, 0.9, 0.4), 0.1, wt, None, (0, 2.2, -2.42), 0.03)]
    G('mug', p, far=0.35, ao=1)
    p = []
    for k in range(4):
        o = dough(lathe([(0.001, 0.28), (1.4, 0.28), (1.7, 0.12), (1.7, -0.1), (1.4, -0.2), (0.001, -0.2)], ck, 'y', 32, (rr(-0.2, 0.2), 0.2 + 0.46 * k, rr(-0.2, 0.2))))
        p += [o] + [ell((1.45 * math.sqrt(rr(0, 1)) * cos(a), 0.46 + 0.46 * k, 1.45 * math.sqrt(rr(0, 1)) * sin(a)), (0.17, 0.11, 0.17), ch, None, 8) for a in [rr(0, TAU) for _ in range(9 if k < 3 else 16)]]
    G('cookies', p, far=0.35, ao=0.5)
    wdn = M('pin wood', 0xE0B070, 0.6)
    p = [lathe([(0.001, 7.2), (1.55, 7.1), (1.6, 6.8), (1.6, -6.8), (1.55, -7.1), (0.001, -7.2)], wdn, 'z', 36, (0, 1.6, 0))] + both(lambda s: lathe([(0.45, 7.0), (0.45, 7.6), (0.62, 8.0), (0.6, 9.0), (0.001, 9.3)], M('handle red', 0xE0352B, 0.3), 'z', 20, (0, 1.6, 0), rot(0, 0 if s > 0 else 180, 0)))
    G('cross', p, far=0.4, ao=0.8)
    G('block', face(cupcake((0, -0.1, 0), 1.7, 0xB6F0A0), (0.5, 0.2), 0.24, 0.75, -1.72), ao=0.8)
    o = ell((0, 0, 0), 0.97, M('gumball', 0xFFFFFF, 0.06), None, 72)
    tint(o, lambda q, n, c: lin((0xFF4F7B, 0xFFF9F4, 0x3FC8F0, 0xFFF9F4)[int((math.atan2(q.z, q.x) / TAU + q.y * 0.35 + 2) * 8) % 4]))
    G('mover', [o], ao=0)
    p = [move(o, (0, 0.35, 0), None, (1.95, 1.25, 1.35)) for o in [lathe([(0.001, 0), (1.45, 0), (1.5, 0.3), (1.25, 1.5), (1.0, 2.2), (0.001, 2.4)], M('jelly red', 0xF0304A, 0.06), 'y', 28)]] + [box((0, 0.2, 0), (3.0, 0.22, 2.1), wt, 0.12), tube([(0, 3.2, 0), (0, 12, 0)], 0.2, wt, 10, 1)]
    G('stomp', face(p, (0.8, 0.5), 0.36, 1.4, -1.95), far=0.4, ao=0.6)


# ---- space: the moon, and a station above it --------------------------------------------------

def space():
    wt, gr, og = M('hull', 0xEDF1F6, 0.35, 0.2), M('hull grey', 0x8E97A6, 0.4, 0.5), M('hull orange', 0xFF7A2A, 0.4)
    cy, warm = lamp_glow('cyan', 0x4FE0FF, 4), lamp_glow('win warm', 0xFFD48A, 2.5)
    # Habitat dome with a garden
    p = [lathe([(6.6, -0.6), (6.6, 0.8), (6.2, 1.1), (6.2, -0.6)], wt, 'y', 40), torus((0, 0.95, 0), 6.4, 0.16, og, None, 48, 6), ell((0, 0.4, 0), (6.0, 0.7, 6.0), M('garden', 0x4E9A3E, 0.9), None, 28)]
    gb = [(6.2 * cos(a) , 6.0 * sin(a)) for a in [pi / 2 * k / 8 for k in range(9)]]
    for x, z, _ in ring(12):
        p.append(tube([(r * x, 1.0 + h, r * z) for r, h in gb], 0.09, wt, 6, 2, cap=False))
    p += [torus((0, 1.0 + 6.0 * sin(a), 0), 6.2 * cos(a), 0.08, wt, None, 40, 5) for a in (0.45, 0.9, 1.25)]
    p += [x for k, (x_, z_) in enumerate(((0, 0), (2.8, 1.2), (-2.4, 1.8), (-1.2, -2.8), (2.0, -2.4))) for x in (tube([(x_, 0.5, z_), (x_, 2.2, z_)], [0.2, 0.12], M('trunk', 0x7A5636, 0.9), 7, 1), blob((x_, 3.0, z_), 1.2, leaf(), k, 0x2E7E3A, 0x9ED054, 12, 2, 4.4))] + [box((0, 1.0, -6.6), (1.3, 1.4, 1.0), wt, 0.2), box((0, 0.9, -7.62), (0.8, 1.1, 0.06), cy, 0.1)]
    G('dome', p, far=0.3, ao=1.2)
    # Rocket on its pad
    p = [lathe([(0.001, 3), (1.7, 3), (2.1, 6), (2.2, 11), (1.9, 16), (1.1, 20.5), (0.001, 23.5)], wt, 'y', 36), lathe([(2.02, 15.0), (1.55, 18.4), (0.001, 23.6)], M('nose red', 0xE0352B, 0.3), 'y', 36), torus((0, 7, 0), 2.17, 0.14, og, None, 40, 6), lathe([(0.8, 3), (1.5, 1.4), (1.3, 1.4), (0.7, 2.8)], gr, 'y', 24), torus((0, 12, -2.05), 0.75, 0.16, gr, rot(90, 0, 0), 28, 8), ell((0, 12, -2.0), (0.7, 0.7, 0.22), cy, None, 18)]
    p += [x for x_, z_, a in ring(4, 1, pi / 4) for x in (plate([(1.6, 8), (3.9, 3.4), (4.1, 0.2), (3.4, 0.2), (1.6, 3.4)], 0.32, M('nose red', 0xE0352B, 0.3), rot(0, a - 90, 0), (0, 0, 0), 0.08),)] + [lathe([(5.4, -0.6), (5.4, 0.2), (0.001, 0.2)], gr, 'y', 32)]
    p += [box((6.2, 8.5, 0), (0.7, 9, 0.7), og, 0.05, None, 1)] + [box((4.2, y, 0), (1.7, 0.14, 0.4), gr, 0.03) for y in (6, 11, 15)] + [ell((6.2, 17.8, 0), 0.3, lamp_glow('beacon red', 0xFF2A1C, 9), None, 8)]
    G('rocket', p, far=0.3, ao=1.5)
    p = [lathe([(0.9, -0.4), (0.6, 0.6), (0.45, 2.6), (0.001, 2.7)], gr, 'y', 14), move(lathe([(0.001, 0), (1.4, 0.25), (2.6, 0.95), (3.0, 1.4), (2.85, 1.42), (2.4, 1.0), (1.3, 0.38), (0.001, 0.14)], wt, 'y', 36), (0, 3.0, 0), rot(-48, 0, 0)), tube([V((0, 3.0, 0)) + rot(-48, 0, 0) @ V((0, 0.1, 0)), V((0, 3.0, 0)) + rot(-48, 0, 0) @ V((0, 2.2, 0))], 0.07, gr, 6, 1), ell(V((0, 3.0, 0)) + rot(-48, 0, 0) @ V((0, 2.3, 0)), 0.24, cy, None, 12)]
    G('dish', p, far=0.35, ao=0.8)
    pn = M('solar', 0x1E3F9E, 0.15, 0.4)
    p = [tube([(0, -0.5, 0), (0, 2.6, 0)], 0.14, gr, 8, 1)] + [box(V((0, 2.7, 0)) + rot(-32, 0, 0) @ V((x, 0, z)), (0.72, 0.05, 0.62), pn, 0.02, rot(-32, 0, 0), 1) for x in (-2.3, -0.77, 0.77, 2.3) for z in (-0.68, 0.68)] + [box((0, 2.62, 0.02), (3.1, 0.05, 1.36), wt, 0.02, rot(-32, 0, 0), 1)]
    G('solar', p, far=0.4, ao=0.5)
    # Tunnel section: ring with lit strip
    pts = [(-13.4, -1, 0), (-14.6, 4, 0), (-12.2, 9.6, 0), (-6.5, 12.8, 0), (0, 13.6, 0), (6.5, 12.8, 0), (12.2, 9.6, 0), (14.6, 4, 0), (13.4, -1, 0)]
    p = [tube(pts, 0.75, wt, 14, 5, flat=1.0)] + [tube([(x * 0.965, y * 0.965, z) for x, y, z in pts], 0.14, cy, 6, 5)] + [tube([(x * 1.0, y, z) for x, y, _ in pts], 0.32, og, 8, 5) for z in (-1.1, 1.1)] + both(lambda s: [box((14.8 * s, 0, 0), (1.3, 1.6, 1.9), gr, 0.15), box((13.4 * s, 0.6, 0), (0.08, 0.5, 1.3), warm, 0.02)])
    G('arch', p, far=0.35, ao=1)
    p = [box((0, 1.2, 0), (0.9, 0.35, 1.5), wt, 0.12, None, 3), box((0, 1.8, 0.3), (0.6, 0.4, 0.6), M('visor', 0xFFB53A, 0.08, 0.6), 0.18, None, 3), tube([(0.5, 1.5, 0.9), (0.5, 2.7, 0.9)], 0.03, gr, 5, 1), ell((0.5, 2.75, 0.9), 0.09, lamp_glow('beacon red', 0xFF2A1C, 9), None, 8)] + both(lambda s: [x for z in (-1.1, 0, 1.1) for x in (lathe([(0.15, 0.2), (0.45, 0.22), (0.5, 0), (0.45, -0.22), (0.15, -0.2)], rubber(), 'x', 18, (1.05 * s, 0.5, z)), ell((1.1 * s, 0.5, z), (0.16, 0.2, 0.2), og, None, 10))] + [ell((0.35 * s, 1.3, -1.5), 0.14, lamp_glow('headlight', 0xFFF6DC, 6), None, 10)])
    G('mover', [move(o, (0, 0, 0), None, 0.95) for o in p], ao=0.5)
    # Lander in gold foil
    fo = M('foil', 0xE8B23A, 0.25, 0.9)
    p = [lathe([(0.001, 1.6), (1.9, 1.6), (2.0, 2.2), (2.0, 3.2), (1.5, 3.4), (0.001, 3.4)], fo, 'y', 8), box((0, 4.3, 0), (1.2, 0.95, 1.1), wt, 0.3, None, 3), lathe([(0.3, 1.65), (0.5, 1.4), (0.8, 0.9), (0.74, 0.9), (0.4, 1.4), (0.001, 1.5)], gr, 'y', 24), plate([(-0.3, -0.3), (0.3, -0.3), (0, 0.35)], 0.05, dark(), rot(-15, 0, 0), (-0.5, 4.5, -1.12), 0), plate([(-0.3, -0.3), (0.3, -0.3), (0, 0.35)], 0.05, dark(), rot(-15, 0, 0), (0.5, 4.5, -1.12), 0), box((0, 3.3, -1.7), (0.45, 0.08, 0.5), gr, 0.02), tube([(0.6, 5.2, 0), (0.6, 6.2, 0)], 0.04, gr, 5, 1)] + [x for x_, z_, _ in ring(4, 1, pi / 4) for x in (tube([(1.7 * x_, 2.6, 1.7 * z_), (3.2 * x_, 0.2, 3.2 * z_)], 0.11, fo, 7, 1), tube([(1.7 * x_, 1.8, 1.7 * z_), (3.0 * x_, 0.6, 3.0 * z_)], 0.07, fo, 6, 1), lathe([(0.001, 0.12), (0.55, 0.05), (0.6, -0.1), (0.001, -0.1)], gr, 'y', 14, (3.25 * x_, 0.12, 3.25 * z_)))]
    G('lander', p, far=0.35, ao=0.8)
    for k in range(2):
        o = rock((0, 0, 0), (2.4, 2.0, 2.2), stone(), 3.3 + 4 * k, 34, 0.7, 9, 0.7, 30)
        for i in range(9):
            a, y = i * 2.4 + k, 0.8 - 0.2 * i
            d = V((cos(a) * math.sqrt(max(0, 1 - y * y)), y, sin(a) * math.sqrt(max(0, 1 - y * y))))
            deform(o, lambda q: q * (1 - 0.16 * smooth(0.955, 0.99, q.normalized().dot(d)) + 0.05 * smooth(0.93, 0.955, q.normalized().dot(d)) * smooth(0.975, 0.955, q.normalized().dot(d))))
        mottled(o, (0x5E5A66, 0x6E5848)[k], (0xA29CA8, 0xB89A80)[k], 0.6)
        G(f'asteroid{k}', [o], far=0.35, ao=0.8)
    p = [box((0, 0, 0), (0.9, 0.9, 1.2), fo, 0.1), move(lathe([(0.001, 0), (0.9, 0.2), (1.4, 0.6), (1.3, 0.62), (0.001, 0.1)], wt, 'y', 24), (0, 0.9, 0))] + both(lambda s: [box((3.2 * s, 0, 0), (2.0, 0.05, 0.85), pn, 0.02), tube([(0.9 * s, 0, 0), (1.3 * s, 0, 0)], 0.07, gr, 6, 1)] + [box((1.9 * s + 0.65 * s * k, 0, 0), (0.03, 0.07, 0.87), wt, 0, None, 1) for k in range(5)])
    G('satellite', p, far=0.4, ao=0.4)
    # Home, seen from a long way off
    o = ell((0, 0, 0), 30, M('planet', 0xFFFFFF, 0.8), None, 120)
    def world(q, n, c):
        d = q.normalized()
        l = noise.fractal(d * 1.7, 1, 2, 5)
        cl = noise.fractal(d * 2.6 + V((9, 2, 5)), 1, 2, 5)
        land = mixc(lin(0x4E9A3E), lin(0xC9A860), smooth(0.1, 0.45, l))
        b = mixc(lin(0x1E5FC4), land, smooth(0.02, 0.07, l))
        b = mixc(b, lin(0xF6FAFF), smooth(0.82, 0.9, abs(d.y) + 0.1 * l))
        return mixc(b, (1, 1, 1), 0.9 * smooth(0.12, 0.35, cl))
    G('planet', [tint(o, world)], ao=0)
    p = []
    for k in range(3):
        p += [move(torus((0, 0, 0), 13 - 0.0 * k, 1.5, wt, None, 60, 12), (0, 5.0 * (k - 1), 0))] + [tube([(0, 5.0 * (k - 1), 0), (13 * x, 5.0 * (k - 1), 13 * z)], 0.5, gr, 8, 1) for x, z, _ in ring(6)] + [ell((14.4 * x, 5.0 * (k - 1), 14.4 * z), 0.3, warm if i % 3 else cy, None, 6) for i, (x, z, _) in enumerate(ring(36))]
    p += [lathe([(0.001, -13), (2.2, -11), (2.6, -6), (2.6, 6), (2.2, 11), (0.6, 13), (0.3, 19), (0.001, 19)], wt, 'y', 28)] + [box((x * 9, 14 * s, 0), (5, 0.12, 2.0), pn, 0.02) for x in (-1, 1) for s in (-1, 1)] + [tube([(-6, 14 * s, 0), (6, 14 * s, 0)], 0.25, gr, 8, 1) for s in (-1, 1)]
    G('station', p, far=0.35, ao=1)
    p = [tube([(0, -0.5, 0), (0, 5.4, 0)], 0.06, chrome(), 8, 1), sway(plate([(0, 0), (2.6, 0), (2.6, -1.6), (0, -1.6)], 0.04, og, None, (0.02, 5.3, 0), 0), lambda q: 0.05 * max(0, q.x)), plate(star(5, 0.55, 0.24), 0.07, wt, None, (1.3, 4.5, 0), 0), rock((0, 0, 0), (0.7, 0.4, 0.7), stone(), 3, 12)]
    tint(p[-1], lambda q, n, c: lin(0x9A98A2))
    G('flag', p, far=0.4, ao=0.3)
    p = [box((0, 0.9, 0), (1.5, 0.9, 1.5), wt, 0.15, None, 2), box((0, 0.9, 0), (1.54, 0.2, 1.54), og, 0.05), box((0, 2.4, 0), (1.0, 0.6, 1.0), gr, 0.1), ell((0, 3.5, 0), 0.6, cy, None, 18), torus((0, 3.5, 0), 0.9, 0.07, gr, rot(20, 0, 10), 28, 6)] + [box((1.52 * x, 0.9 + 0.5 * s, 1.52 * z), (0.25, 0.1, 0.25), dark(), 0.02) for x in (-1, 1) for z in (-1, 1) for s in (-1, 1)]
    G('block', p, ao=0.8)


# ---- sakura: blossom and lanterns -----------------------------------------------------------------

def sakura():
    rd, wd, tl = M('lacquer', 0xD8362E, 0.35), M('dark wood', 0x4A3228, 0.7), M('roof tile', 0x3A4560, 0.5)
    pl, warm, st = M('plaster', 0xFFF6E8, 0.9), lamp_glow('paper', 0xFFD08A, 2.2), stone()
    grey = lambda o: mottled(o, 0x7E8484, 0xB8BCB4, 0.9, 0x6E8F50, 0.55)
    bk, fol = M('cherry bark', 0x4E3A3A, 0.95), leaf()
    for v in range(2):
        R.seed(12 + v)
        p = [tube([(0, -0.5, 0), (0.4, 1.6, 0.1), (-0.1, 3.0, 0), (0.3, 4.2, 0.1)], [0.62, 0.42, 0.34, 0.22], bk, 10, 4)]
        cl = [((0.3, 5.6, 0), 1.9)]
        for k in range(5 + v):
            a = TAU * k / (5 + v) + 0.4 * v
            r, y = rr(2.0, 2.9), rr(3.9, 5.2)
            p.append(tube([(0, 2.6 + 0.2 * k, 0), (r * 0.5 * cos(a), y - 0.9, r * 0.5 * sin(a)), (r * cos(a), y - 0.2, r * sin(a))], [0.24, 0.16, 0.08], bk, 7, 3))
            cl.append(((r * cos(a), y + 0.4, r * sin(a)), rr(1.25, 1.65)))
        lo, hi = ((0xE86A9A, 0xFFDDE8), (0xF090B4, 0xFFF3F6))[v]
        p += [blob(c, (r, r * 0.72, r), fol, i + 7 * v, lo, hi, 16, 3.4, 7.2) for i, (c, r) in enumerate(cl)]
        G(f'cherry{v}', p, far=0.3, ao=1)
    def roof(y, w, d, h):
        """A curved roof with turned-up corners."""
        n = 10
        vs, fs = [], []
        for j in range(5):
            t = j / 4
            for f in range(4):
                for i in range(n):
                    u = i / n * 2 - 1
                    r = 1 - 0.82 * t
                    lift = 0.42 * h * abs(u) ** 3 * (1 - t) ** 2
                    e = V((u * w * r, 0, -d * r)) if f % 2 == 0 else V((u * d * r, 0, -w * r))
                    q = rot(0, -90 * f, 0) @ e
                    vs.append((q.x, y + h * (t ** 1.55) + lift, q.z))
        m = 4 * n
        for j in range(4):
            fs += [(j * m + i, j * m + (i + 1) % m, (j + 1) * m + (i + 1) % m, (j + 1) * m + i) for i in range(m)]
        fs += [tuple(4 * m + i for i in range(m)), tuple(reversed(range(m)))]
        o = angle_shade(fix(mk(vs, fs, tl)), 35)
        ribs, k = [], max(5, int(w * 1.7))
        for f in range(4):
            a, b, q = (w, d, rot(0, -90 * f, 0)) if f % 2 == 0 else (d, w, rot(0, -90 * f, 0))
            for i in range(-k + 1, k):
                u = i / k
                pts = []
                for t in (0, 0.2, 0.42, 0.68, 1):
                    r = 1 - 0.82 * t
                    # The skin is flat between its rings, so ride a little above it
                    pts.append(q @ V((u * a * r, 0, -b * r)) + V((0, y + h * (t ** 1.55) + 0.42 * h * abs(u) ** 3 * (1 - t) ** 2 + 0.07, 0)))
                ribs.append(tube(pts, 0.085, tl, 5, 1, cap=False))
            ribs.append(tube([q @ V((u * a, 0, -b - 0.03)) + V((0, y + 0.42 * h * abs(u) ** 3 - 0.02, 0)) for u in [j / 5 - 1 for j in range(11)]], 0.1, rd, 5, 1, cap=False))
        return ribs + [o, box((0, y + h + 0.05, 0), (w * 0.2, 0.16, d * 0.2), rd, 0.05)] + [tube([V((sx * w, y + 0.42 * h, sz * d)), V((sx * w * 0.55, y + h * 0.36, sz * d * 0.55)), V((sx * w * 0.18, y + h * 1.0, sz * d * 0.18))], 0.12, gold(), 6, 4) for sx in (-1, 1) for sz in (-1, 1)]
    p = [grey(box((0, 0, 0), (5.2, 0.8, 5.2), st, 0.1))]
    for k in range(5):
        w, y = 3.7 - 0.48 * k, 0.8 + 4.0 * k
        p += [box((0, y + 1.3, 0), (w, 1.4, w), pl, 0.04, None, 1)] + [tube([(w * sx, y, w * sz), (w * sx, y + 2.8, w * sz)], 0.2, rd, 8, 1) for sx in (-1, 1) for sz in (-1, 1)] + [box((0, y + 0.15, 0), (w + 0.5, 0.14, w + 0.5), rd, 0.03), box((0, y + 2.6, 0), (w + 0.2, 0.16, w + 0.2), rd, 0.03)]
        for f in range(4):
            q = rot(0, 90 * f, 0)
            p += [box(q @ V((0, y + 1.4, -w - 0.03)), (w * 0.32, 0.85, 0.05), warm, 0, q, 1)] + [box(q @ V((x * w * 0.32, y + 1.4, -w - 0.09)), (0.04, 0.9, 0.03), wd, 0, q, 1) for x in (-1, -0.33, 0.33, 1)]
        p += roof(y + 2.75, w + 1.7, w + 1.7, 1.35)
        # A railed gallery on every floor, and brackets under the eaves
        p += [tube([q @ V((-w - 0.45, y + 0.75, -w - 0.45)), q @ V((w + 0.45, y + 0.75, -w - 0.45))], 0.05, rd, 5, 1) for q in [rot(0, 90 * f, 0) for f in range(4)]] + [tube([q @ V((x * (w + 0.45), y + 0.2, -w - 0.45)), q @ V((x * (w + 0.45), y + 0.8, -w - 0.45))], 0.04, rd, 4, 1, cap=False) for q in [rot(0, 90 * f, 0) for f in range(4)] for x in (-1, -0.75, -0.5, -0.25, 0, 0.25, 0.5, 0.75)] + [box(q @ V((x * w, y + 2.5, -w - 0.5)), (0.09, 0.1, 0.45), wd, 0.02, q, 1) for q in [rot(0, 90 * f, 0) for f in range(4)] for x in (-0.8, -0.4, 0, 0.4, 0.8)]
    p += [lathe([(0.45, 20.7), (0.3, 21.6), (0.12, 22.4), (0.1, 26), (0.001, 26.4)], gold(), 'y', 12)] + [torus((0, 23 + 0.6 * k, 0), 0.42 - 0.04 * k, 0.07, gold(), None, 18, 6) for k in range(5)]
    G('pagoda', p, far=0.25, ao=1.5)
    # Torii gate over the road
    p = both(lambda s: [tube([(14.3 * s, -1.5, 0), (13.9 * s, 12, 0)], [0.85, 0.7], rd, 18, 1), lathe([(1.15, -1), (1.1, 0.7), (0.95, 0.8)], M('black lacquer', 0x23202A, 0.4), 'y', 20, (14.25 * s, 0, 0))]) + [box((0, 9.0, 0), (15.8, 0.55, 0.42), rd, 0.08), tube([(-17.4, 13.6, 0), (-9, 12.6, 0), (0, 12.35, 0), (9, 12.6, 0), (17.4, 13.6, 0)], 0.62, rd, 4, 5, flat=1.0), tube([(-17.9, 14.35, 0), (-9, 13.3, 0), (0, 13.05, 0), (9, 13.3, 0), (17.9, 14.35, 0)], 0.62, M('black lacquer', 0x23202A, 0.4), 4, 5), box((0, 10.7, 0), (0.95, 1.35, 0.35), M('black lacquer', 0x23202A, 0.4), 0.06), box((0, 10.7, -0.3), (0.7, 1.1, 0.12), gold(), 0.05)]
    rp = M('straw rope', 0xE8D29A, 0.95)
    p += [tube([(-13.4, 8.6, -0.6), (-6.5, 7.5, -0.7), (0, 7.9, -0.7), (6.5, 7.5, -0.7), (13.4, 8.6, -0.6)], [0.16, 0.34, 0.26, 0.34, 0.16], rp, 10, 6)] + [sway(plate([(0, 0), (0.5, 0), (0.5, -0.5), (0.8, -0.5), (0.8, -1.1), (0.4, -1.1), (0.4, -0.55), (0, -0.55)], 0.03, M('paper white', 0xFFFFFF, 0.9), None, (x, 7.5, -0.72), 0), lambda q: 0.08 * max(0, 7.6 - q.y)) for x in (-9.4, -4.6, 3.8, 8.6)]
    G('arch', p, far=0.35, ao=1.2)
    p = [grey(o) for o in (lathe([(0.8, -0.3), (0.75, 0.3), (0.3, 0.5), (0.28, 1.7), (0.7, 1.95), (0.7, 2.1)], st, 'y', 6), lathe([(0.55, 2.1), (0.55, 2.9)], st, 'y', 6), lathe([(0.001, 2.88), (1.05, 2.85), (0.95, 3.0), (0.35, 3.5), (0.15, 3.6), (0.2, 3.85), (0.001, 4.05)], st, 'y', 6))] + [box((0.49 * x, 2.5, 0.49 * z), (0.2, 0.24, 0.05), lamp_glow('lantern', 0xFFB75E, 7), 0, rot(0, a, 0), 1) for x, z, a in ring(6, 1, pi / 6)]
    G('toro', p, far=0.35, ao=0.6)
    bm = M('bamboo', 0xFFFFFF, 0.5)
    p = []
    for k in range(9):
        x, z, h = rr(-1.3, 1.3), rr(-1.3, 1.3), rr(7, 11)
        stalk = spline([(x, -0.4, z), (x + 0.1, h * 0.5, z), (x + rr(-0.7, 0.7), h, z + rr(-0.7, 0.7))], 12)
        o = tube([tuple(q) for q in stalk], [0.13 - 0.08 * i / 24 for i in range(25)], bm, 8, 1)
        tint(o, lambda q, n, c: mixc(lin(0x5E9A3A), lin(0xD8E08A), smooth(0.06, 0.0, abs((q.y * 0.9) % 1 - 0.5) - 0.42) * 0 + (0.8 if (q.y * 0.9) % 1 < 0.08 else 0.1)))
        p.append(sway(o, lambda q: 0.004 * max(0, q.y) ** 1.6))
        for j in range(9):
            a, y = rr(0, TAU), h * rr(0.5, 1.0)
            at = min(stalk, key=lambda q: abs(q.y - y))
            p.append(sway(leafblade(at, (cos(a), 0, sin(a)), rr(0.7, 1.3), 0.12, 0.8, fol, 0.5, 4, 0.3, (0x4E8F35, 0xB4DB62), 0), lambda q: 0.004 * max(0, q.y) ** 1.6))
    G('bamboo', p, far=0.35, ao=0.8)
    p = [box((0, 0.1, 0), (4.2, 0.4, 3.2), wd, 0.05), box((0, 1.9, 0.3), (3.5, 1.5, 2.4), pl, 0.04, None, 1)] + [tube([(4.0 * sx, 0.3, 3.0 * sz), (4.0 * sx, 3.6, 3.0 * sz)], 0.14, wd, 8, 1) for sx in (-1, 0.33, -0.33, 1) for sz in (-1, 1)] + [box((-1.75 + 1.17 * k, 1.75, -2.12), (0.54, 1.2, 0.05), warm, 0.01, None, 1) for k in range(4)] + [box((-2.35 + 1.17 * k, 1.75, -2.18), (0.05, 1.3, 0.05), wd, 0, None, 1) for k in range(5)] + roof(3.5, 5.4, 4.4, 2.2) + [tube([(-3.4 + 1.7 * k, 4.0, -3.3), (-3.4 + 1.7 * k, 3.0, -3.3)], 0.025, wd, 5, 1) for k in range(5)] + [ell((-3.4 + 1.7 * k, 2.8, -3.3), (0.24, 0.32, 0.24), lamp_glow('red lantern', 0xFF5A3A, 3.5), None, 12) for k in range(5)]
    p += behind(p, -2.1, 2.7, 0.8, 3)
    G('teahouse', p, far=0.3, ao=1.3)
    # Arched footbridge
    p = [tube([(-5, 0.2, z), (0, 2.2, z), (5, 0.2, z)], 0.22, rd, 8, 6) for z in (-1.3, 1.3)] + [box((-4.6 + 0.7 * k, 0.25 + 2.0 * (1 - ((-4.6 + 0.7 * k) / 5) ** 2), 0), (0.32, 0.08, 1.4), wd, 0.02, rot(0, 0, -math.degrees(math.atan(-0.16 * (-4.6 + 0.7 * k)))), 1) for k in range(14)] + [tube([(-5, 1.3, z), (0, 3.4, z), (5, 1.3, z)], 0.12, rd, 8, 6) for z in (-1.3, 1.3)] + [tube([(x, 0.1 + 2.0 * (1 - (x / 5) ** 2), z), (x, 1.4 + 2.0 * (1 - (x / 5) ** 2), z)], 0.11, rd, 8, 1) for x in (-4.8, -2.4, 0, 2.4, 4.8) for z in (-1.3, 1.3)]
    G('footbridge', p, far=0.35, ao=0.6)
    p = [loft([(-1.0, 0, 0.12, 0.12, 0), (-0.75, 0, 0.3, 0.3, 0), (-0.1, 0.03, 0.36, 0.4, 0), (0.7, 0.05, 0.14, 0.2, 0), (1.0, 0.05, 0.05, 0.12, 0)], M('koi', 0xFFFFFF, 0.25), 18, 5)]
    tint(p[0], lambda q, n, c: mixc(lin(0xFFF6EE), lin(0xFF5A2A), smooth(0.02, 0.1, noise.noise(q * 1.8 + V((5, 0, 2))) + 0.12 * smooth(-0.2, 0.3, q.y))))
    p += [sway(plate([(0, 0), (0.7, 0.45), (0.5, 0), (0.7, -0.35)], 0.03, M('koi fin', 0xFFC0A0, 0.4), rot(0, -90, 0), (0, 0.05, 0.9), 0), lambda q: 0.1)] + both(lambda s: [ell((0.24 * s, 0.1, -0.78), 0.06, black(), None, 8), ell((0.42 * s, -0.12, -0.35), (0.24, 0.02, 0.14), M('koi fin', 0xFFC0A0, 0.4), rot(0, 0, -25 * s), 10)])
    G('koi', p, ao=0)
    p = [grey(box((0, 0.1, 0), (2.0, 0.5, 2.0), st, 0.12)), grey(box((0, 0.9, 0), (1.5, 0.4, 1.5), st, 0.1)), lathe([(1.15, 1.2), (1.3, 1.4), (1.05, 2.0), (0.95, 3.2), (0.6, 3.8), (0.001, 3.9)], M('bell bronze', 0x6E8F70, 0.4, 0.7), 'y', 32), torus((0, 3.95, 0), 0.28, 0.09, M('bell bronze', 0x6E8F70, 0.4, 0.7), rot(90, 0, 0), 18, 6)] + [torus((0, y, 0), r, 0.06, M('bell bronze', 0x6E8F70, 0.4, 0.7), None, 32, 6) for y, r in ((1.7, 1.2), (3.0, 1.0))]
    G('block', p, ao=0.8)
    o = ell((0, 0, 0), (0.97, 0.95, 0.95), M('daruma', 0xFFFFFF, 0.3), None, 32)
    tint(o, lambda q, n, c: lin(0xFFF3E0) if q.z < -0.45 and math.hypot(q.x, q.y - 0.15) < 0.55 else lin(0xD8261E))
    p = [o] + both(lambda s: [ell((0.23 * s, 0.2, -0.86), (0.16, 0.16, 0.08), white(), None, 14), ell((0.23 * s, 0.2, -0.93), 0.07, black(), None, 10), tube([(0.08 * s, 0.42, -0.86), (0.25 * s, 0.5, -0.82), (0.44 * s, 0.38, -0.78)], [0.03, 0.06, 0.02], black(), 6)]) + [tube([(-0.25, -0.12, -0.90), (0, -0.05, -0.95), (0.25, -0.12, -0.90)], 0.035, black(), 6)] + [tube([(0.25 * k, -0.45, -0.80 + 0.06 * abs(k)), (0.3 * k, -0.7, -0.62)], 0.05, gold(), 6, 1) for k in (-1, 0, 1)]
    G('mover', p, ao=0)
    bz = M('temple bronze', 0x5E8A78, 0.4, 0.7)
    p = [move(lathe([(2.6, 0), (3.0, 0.3), (2.9, 0.7), (2.45, 1.5), (2.3, 4.2), (1.6, 5.4), (0.001, 5.7)], bz, 'y', 40), (0, 0, 0), None, (1, 0.72, 0.68)), torus((0, 4.4, 0), 0.5, 0.16, bz, rot(90, 0, 0), 20, 8), tube([(0, 4.7, 0), (0, 12, 0)], 0.16, M('straw rope', 0xE8D29A, 0.95), 8, 1)] + [ell((2.35 * x, y, 1.62 * z), 0.13, gold(), None, 8) for y in (2.3, 2.7) for x, z, _ in ring(16)]
    G('stomp', face(p, (0.7, 0.3), 0.3, 1.5, -1.75), far=0.4, ao=0.8)
    p = [lathe(curvy([(0.5, 0.42), (0.6, 0.3), (0.66, 0), (0.6, -0.3), (0.5, -0.42)], 3) + curvy([(0.46, -0.42), (0.56, 0), (0.46, 0.42)], 3), lamp_glow('sky lantern', 0xFFA64A, 2.6), 'y', 26, closed=True), torus((0, -0.42, 0), 0.5, 0.05, wd, None, 18, 5), torus((0, 0.42, 0), 0.5, 0.05, wd, None, 18, 5)]
    G('skylantern', p, ao=0)


# ---- desert: tombs and a bazaar ----------------------------------------------------------------------

def desert():
    st, gd, bl = stone(), gold(), M('lapis', 0x1F5FBF, 0.35)
    sd = lambda o, k=0.6: mottled(o, 0xC99A5E, 0xF0D29A, k)
    cloth = lambda n, c: M(f'cloth {n}', c, 0.85)
    warm = lamp_glow('win warm', 0xFFC26B, 2.2)
    # Pyramid with courses of stone and a gold cap
    p = []
    for k in range(14):
        s = 18 * (1 - k / 15)
        p.append(sd(box((0, 0.6 + 1.25 * k, 0), (s, 0.68, s), st, 0.05, None, 1), 0.4))
    p += [lathe([(2.6, 17.6), (0.001, 20.6)], gd, 'y', 4, (0, 0, 0), rot(0, 45, 0)), sd(box((0, 2.0, -17.2), (3.0, 3.0, 2.2), st, 0.12)), box((0, 1.6, -19.42), (1.4, 2.0, 0.06), warm, 0.02)] + both(lambda s: [sd(box((2.6 * s, 2.0, -19.5), (0.6, 3.2, 0.6), st, 0.1)), ell((2.6 * s, 5.5, -19.5), 0.4, gd, None, 12)])
    G('pyramid', p, far=0.35, ao=2)
    # A great cat, resting
    p = [sd(fuse([ell((0, 2.6, 1.5), (2.4, 2.3, 5.2), st), ell((0, 5.0, -3.2), (1.7, 2.6, 1.7), st), ell((0, 8.2, -3.9), (1.75, 1.6, 1.7), st), ell((0, 7.6, -5.2), (0.8, 0.6, 0.7), st)] + both(lambda s: [tube([(1.5 * s, 1.1, -2.5), (1.6 * s, 0.9, -6.0), (1.6 * s, 0.9, -8.2)], [0.95, 0.8, 0.85], st), ell((2.2 * s, 1.9, 4.6), (1.1, 1.9, 2.0), st), tube([(1.0 * s, 9.2, -3.7), (1.35 * s, 11.0, -3.5)], [0.65, 0.05], st)]), st, 0.16, 4, 7000)), sd(box((0, -0.3, -1), (4.2, 0.7, 9.2), st, 0.15))]
    p += [torus((0, 6.2, -3.5), 1.75, 0.3, gd, rot(14, 0, 0), 32, 8), torus((0, 5.7, -3.45), 1.9, 0.22, bl, rot(14, 0, 0), 32, 8)] + both(lambda s: [ell((0.75 * s, 8.55, -5.35), (0.36, 0.2, 0.12), lamp_glow('jade', 0x49FFC0, 5), rot(0, 0, 12 * s), 12), tube([(0.4 * s, 8.5, -5.42), (0.85 * s, 8.85, -5.32), (1.35 * s, 8.6, -5.05)], 0.08, black(), 6)]) + [plate([(-0.24, 0.14), (0.24, 0.14), (0, -0.14)], 0.12, black(), None, (0, 7.9, -5.85), 0.02)]
    G('cat', p, far=0.25, ao=2)
    p = [sd(box((0, 0.2, 0), (1.5, 0.7, 1.5), st, 0.1)), sd(lathe([(1.25, 0.8), (0.85, 11)], st, 'y', 4, (0, 0, 0), rot(0, 45, 0), deg=20)), lathe([(0.9, 11), (0.001, 12.6)], gd, 'y', 4, (0, 0, 0), rot(0, 45, 0), deg=20)] + [plate([(-w, -h), (w, -h), (w, h), (-w, h)], 0.06, bl if k % 2 else gd, None, (0, 2.2 + 1.25 * k, -0.86 + 0.025 * (1.25 * k)), 0.01) for k, (w, h) in enumerate(((0.35, 0.3), (0.12, 0.42), (0.4, 0.12), (0.3, 0.3), (0.1, 0.4), (0.3, 0.12), (0.22, 0.25)))]
    G('obelisk', p, far=0.35, ao=1)
    # Temple gate over the road
    p = []
    for s in (-1, 1):
        p += [sd(box((16.4 * s, 5.8, 0), (3.2, 7.4, 2.2), st, 0.15, None, 2, (0.88, 0.8))), sd(box((16.4 * s, 13.6, 0), (3.2, 0.5, 2.1), st, 0.15)), plate([(-1.1, -1.6), (1.1, -1.6), (1.1, 1.6), (-1.1, 1.6)], 0.1, bl, rot(3, 0, 0), (16.4 * s, 6.2, -2.08), 0.03), ell((16.4 * s, 6.9, -2.18), (0.62, 0.62, 0.1), gd, None, 18), tube([(12.6 * s, 0.2, -1.4), (12.6 * s, 15.8, -1.4)], 0.12, M('dark wood', 0x4A3228, 0.7), 7, 1), sway(plate([(0, 0), (2.6, -0.3), (2.2, -0.9), (2.6, -1.5), (0, -1.8)], 0.05, cloth('red', 0xE0352B), rot(0, 0 if s > 0 else 180, 0), (12.7 * s, 15.6, -1.4), 0), lambda q: 0.07 * abs(q.x - 12.7 * s))]
    p += [sd(box((0, 11.0, 0), (13.6, 1.0, 1.7), st, 0.12)), sd(box((0, 12.3, 0), (14.2, 0.35, 2.0), st, 0.1)), ell((0, 11.1, -1.75), (0.95, 0.95, 0.2), gd, None, 24)] + both(lambda s: [plate([(0.9, -0.2), (6.4, 0.75), (6.6, 0.35), (5.4, -0.1), (3.6, -0.35), (0.9, -0.6)], 0.14, bl, rot(0, 0 if s > 0 else 180, 0), (0, 11.2, -1.76), 0.02)]) + [box((x, 11.0, -1.74), (0.1, 0.7, 0.05), gd, 0.01) for x in range(-12, 13, 3) if abs(x) > 7]
    p += behind(p, -1.98, 1.98)
    G('arch', p, far=0.35, ao=2)
    p = [sd(lathe([(1.3, -0.6), (1.3, 0.3), (0.95, 0.5), (0.9, 6.2), (1.3, 7.2), (1.5, 7.6), (1.1, 7.6), (0.001, 7.6)], st, 'y', 20))] + [torus((0, y, 0), 0.95, 0.09, m, None, 24, 6) for y, m in ((1.4, bl), (1.7, gd), (5.3, gd), (5.6, bl))]
    G('column0', p, far=0.35, ao=1)
    p = [sd(cut(lathe([(1.3, -0.6), (1.3, 0.3), (0.95, 0.5), (0.9, 4.0), (0.001, 4.0)], st, 'y', 20), box((0.6, 3.9, 0), (1.6, 0.8, 1.8), st, 0, rot(0, 0, 25)), 30)), torus((0, 1.4, 0), 0.97, 0.09, bl, None, 24, 6), sd(rock((1.9, 0.2, 0.8), 0.8, st, 3, 14))]
    G('column1', p, far=0.35, ao=1)
    # Bazaar
    for k, (a, b) in enumerate(((0xE0352B, 0xFFF3DC), (0x1F8FBF, 0xFFD98A), (0x8E3FD0, 0xFFE6F4))):
        cw = M('stripe cloth', 0xFFFFFF, 0.85)
        o = mk([(-2.6 + 0.26 * i, 3.4 - 0.9 * j / 6 + 0.12 * sin(i * 1.1) * (j / 6), -2.1 + 3.4 * (1 - j / 6)) for j in range(7) for i in range(21)], [(j * 21 + i, j * 21 + i + 1, (j + 1) * 21 + i + 1, (j + 1) * 21 + i) for j in range(6) for i in range(20)], cw)
        tint(o, lambda q, n, c: (*(lin(a) if int((q.x + 2.6) / 0.52) % 2 else lin(b)), 0.97))
        p = [o] + [tube([(2.4 * sx, -0.3, z), (2.4 * sx, h, z)], 0.07, M('dark wood', 0x4A3228, 0.7), 6, 1) for sx in (-1, 1) for z, h in ((-2.0, 2.5), (1.2, 3.35))] + [box((0, 0.55, -0.9), (2.2, 0.6, 0.8), M('sign wood', 0xC98F52, 0.8), 0.05)]
        R.seed(k)
        if k == 0:
            p += [ell((-1.7 + 0.38 * i, 1.28 + 0.1 * (j % 2), -1.4 + 0.4 * j), 0.19, M(f'fruit{(i + j) % 4}', (0xF57F20, 0xE8322E, 0xFFC21A, 0x6BBF3A)[i // 3 % 4], 0.5), None, 10) for i in range(10) for j in range(3)]
        elif k == 1:
            p += [lathe([(0.001, 0), (0.2, 0), (0.34, 0.3), (0.28, 0.6), (0.12, 0.72), (0.16, 0.9)], M(f'pot{i % 3}', (0xC4683E, 0x1F8FBF, 0xF0D29A)[i % 3], 0.5), 'y', 16, (-1.7 + 0.7 * i, 1.15, -0.9)) for i in range(6)]
        else:
            p += [tube([(-1.8 + 0.6 * i, 1.35, -1.6), (-1.8 + 0.6 * i, 1.35, -0.2)], 0.2, cloth(i, (0xE0352B, 0xFFC21A, 0x1F8FBF, 0x46B96B, 0x8E3FD0, 0xF57F20, 0xFF6FA8)[i]), 10, 1) for i in range(7)]
        G(f'stall{k}', p, far=0.35, ao=0.8)
    pl = M('mud plaster', 0xFFFFFF, 0.95)
    mud = lambda o: mottled(o, 0xD9AE78, 0xF6DDB4, 0.5)
    for k in range(3):
        h, w = (3.0, 4.4, 2.6)[k], (3.0, 2.6, 3.6)[k]
        p = [mud(box((0, h - 0.6, 0), (w, h, 2.8), pl, 0.18, None, 2)), mud(box((0, 2 * h - 0.45, 0), (w + 0.12, 0.22, 2.92), pl, 0.1))] + [tube([(-w + 0.7 + 0.9 * i, 2 * h - 1.1, -3.3), (-w + 0.7 + 0.9 * i, 2 * h - 1.1, -2.6)], 0.11, M('dark wood', 0x4A3228, 0.7), 6, 1) for i in range(int(w * 2 / 0.9))]
        p += [plate([(-0.65, 0), (0.65, 0), (0.65, 1.6), (0, 2.5), (-0.65, 1.6)], 0.14, M('door teal', 0x1F8F8A, 0.6), None, (-0.8, -0.5, -2.82), 0.02)] + [plate([(-0.4, -0.5), (0.4, -0.5), (0.4, 0.3), (0, 0.8), (-0.4, 0.3)], 0.1, warm, None, (x, y, -2.83), 0) for x, y in ((1.2, 1.8), (-0.9, 5.6), (1.0, 5.6))[:1 if h < 4 else 3]]
        if k == 1:
            p += [lathe([(2.2, 8.2), (2.35, 8.9), (1.9, 10.4), (0.8, 11.6), (0.12, 12.3), (0.1, 13.2), (0.001, 13.2)], M('dome blue', 0x1F8FBF, 0.3), 'y', 32), torus((0, 13.6, 0), 0.32, 0.07, gd, rot(90, 0, 0), 18, 6)]
        if k == 2:
            p += [sway(o, lambda q: 0.03) for o in awning((0, 3.4, -2.85), 3.0, 1.6, M('awn a', 0xE0352B, 0.8), M('awn b', 0xFFF3DC, 0.8))]
        p += behind(p, -2.78, 2.78)
        p += [bricks_on(walls(w, 2 * h - 1.0, 2.8, -0.2), M('mud brick', 0xC98F5C, 0.95), 9, 0.26, 0.12, 0.05, None, 4)]
        p += both(lambda s: [tube([((w - 0.4) * s, 2 * h - 1.1, -2.2 + 0.9 * i), ((w + 0.5) * s, 2 * h - 1.1, -2.2 + 0.9 * i)], 0.11, M('dark wood', 0x4A3228, 0.7), 6, 1) for i in range(6)] + [plate([(-0.42, -0.6), (0.42, -0.6), (0.42, 0.35), (0, 0.95), (-0.42, 0.35)], 0.14, M('door teal', 0x1F8F8A, 0.6), rot(0, 90, 0), ((w + 0.02) * s, y, z), 0.02) for y in ([h * 0.75] if h < 4 else [2.0, 5.6]) for z in (-1.2, 1.2)] + [plate([(-0.3, -0.48), (0.3, -0.48), (0.3, 0.28), (0, 0.72), (-0.3, 0.28)], 0.14, warm, rot(0, 90, 0), ((w + 0.05) * s, y, z), 0) for y in ([h * 0.75] if h < 4 else [2.0, 5.6]) for z in (-1.2, 1.2)])
        p += [mud(box((x * (w - 0.25), 2 * h - 0.12, z * 2.62), (0.3, 0.3, 0.3), pl, 0.1, None, 2, (0.6, 0.6))) for x in (-1, 1) for z in (-1, 1)] + [mud(box((x, 2 * h - 0.18, z), (0.24, 0.2, 0.16), pl, 0.06)) for z in (-2.76, 2.76) for x in [-w + 1.0 + 0.75 * i for i in range(int((2 * w - 1.4) / 0.75))]]
        G(f'house{k}', p, far=0.3, ao=1.3)
    bark, lf = M('palm bark', 0x9A7650, 0.9), M('palm leaf', 0xFFFFFF, 0.6)
    for v in range(2):
        R.seed(30 + v)
        h = 7.5 + 1.8 * v
        tr = tube([(0, -0.4, 0), (0.5, h * 0.5, 0), (0.9 - 1.2 * v, h, 0)], [0.42, 0.3, 0.26], bark, 10, 8)
        tint(tr, lambda q, n, c: ((0.55 + 0.5 * ((q.y * 2.4) % 1),) * 3))
        top = V((0.9 - 1.2 * v, h, 0))
        p = [tr] + [ell(top + V((0.3 * cos(a), -0.45, 0.3 * sin(a))), (0.2, 0.34, 0.2), M('dates', 0xB5541E, 0.5), None, 10) for a in (0, 1.6, 3.1, 4.7)]
        for k in range(12):
            p += frond(top, k / 12 * TAU, rr(2.6, 3.3), rr(0.4, 0.9), lf, (0x3E8A3A, 0xB4CF55))
        G(f'palm{v}', p, far=0.3, ao=1.2)
    # Camel in a rug
    cm = M('camel', 0xFFFFFF, 0.9)
    body = fuse([ell((0, 2.2, 0.1), (0.7, 0.72, 1.35), cm), ell((0, 2.95, 0.15), (0.42, 0.62, 0.55), cm), tube([(0, 2.4, -1.1), (0, 2.3, -1.8), (0, 3.2, -2.2), (0, 3.7, -2.35)], [0.45, 0.32, 0.26, 0.24], cm), ell((0, 3.75, -2.7), (0.25, 0.24, 0.45), cm)] + [tube([(0.38 * sx, 1.9, z), (0.38 * sx, 1.0, z), (0.38 * sx, 0.05, z)], [0.28, 0.17, 0.15], cm) for sx in (-1, 1) for z in (-0.85, 1.05)], cm, 0.07, 4, 3600)
    p = [mottled(body, 0xC08A50, 0xE0B478, 1.0), box((0, 2.7, 0.15), (0.75, 0.06, 0.6), cloth('red', 0xE0352B), 0.05)] + both(lambda s: [box((0.74 * s, 2.2, 0.15), (0.05, 0.5, 0.6), cloth('red', 0xE0352B), 0.04), ell((0.2 * s, 3.88, -2.75), (0.06, 0.07, 0.07), black(), None, 8), mottled(ell((0.2 * s, 3.98, -2.42), (0.07, 0.15, 0.06), cm, rot(0, 0, -18 * s), 10), 0xA8743E, 0xC89A60)] + [ell((0.76 * s, 1.68, -0.35 + 0.33 * i), 0.07, gd, None, 6) for i in range(4)])
    G('camel', p, far=0.35, ao=0.6)
    p = [lathe([(0.001, -0.1), (0.7, 0), (1.05, 0.9), (0.95, 1.7), (0.5, 2.2), (0.6, 2.5), (0.5, 2.5), (0.4, 2.2)], M('clay', 0xB5643A, 0.7), 'y', 24), torus((0, 1.2, 0), 1.06, 0.07, bl, None, 28, 6), lathe([(0.001, -0.1), (0.45, 0), (0.68, 0.6), (0.6, 1.1), (0.32, 1.45), (0.4, 1.65)], M('clay light', 0xE0A868, 0.7), 'y', 20, (1.6, 0, 0.3))] + both(lambda s: tube([(0.5 * s, 2.3, 0), (1.05 * s, 2.2, 0), (0.95 * s, 1.6, 0)], 0.08, M('clay', 0xB5643A, 0.7), 7))
    G('jars', p, far=0.4, ao=0.5)
    # Flying carpet
    o = mk([(-1.4 + 0.28 * i, 0.16 * sin(j * 0.9), -2.0 + 0.27 * j) for j in range(16) for i in range(11)], [(j * 11 + i, j * 11 + i + 1, (j + 1) * 11 + i + 1, (j + 1) * 11 + i) for j in range(15) for i in range(10)], M('carpet', 0xFFFFFF, 0.9))
    tint(o, lambda q, n, c: (*(lin(0xFFC21A) if abs(q.x) > 1.2 or abs(q.z) > 1.8 else lin(0x1F5FBF) if abs(abs(q.x) + abs(q.z) * 0.7 - 0.8) < 0.16 else lin(0xD8262E)), 0.88))
    p = [o] + [sway(tube([(1.3 * sx, 0, 2.0 * sz), (1.5 * sx, -0.3, 2.3 * sz)], [0.08, 0.02], gd, 6, 1), lambda q: 0.12) for sx in (-1, 1) for sz in (-1, 1)] + [ell((0, 0.35, 0.3), (0.5, 0.3, 0.4), cloth('cushion', 0x8E3FD0), None, 14)]
    G('carpet', p, far=0.4, ao=0)
    p = [sd(box((0, 0.2, 0), (1.9, 0.6, 1.9), st, 0.12)), lathe([(1.0, 0.8), (1.25, 1.6), (1.1, 2.9), (0.7, 3.2), (0.001, 3.2)], M('canopic', 0xF6E6C4, 0.4), 'y', 28), torus((0, 2.9, 0), 1.1, 0.14, gd, None, 30, 8), torus((0, 1.2, 0), 1.18, 0.1, bl, None, 30, 8), ell((0, 3.8, 0), (0.75, 0.68, 0.72), gd, None, 22)] + both(lambda s: [tube([(0.42 * s, 4.2, 0), (0.6 * s, 4.95, 0.05)], [0.27, 0.02], gd, 8, 1), ell((0.28 * s, 3.95, -0.62), (0.15, 0.1, 0.07), bl, None, 10), ell((0.28 * s, 3.95, -0.67), 0.05, white(), None, 8)]) + [ell((0, 3.68, -0.72), (0.09, 0.06, 0.05), black(), None, 8)]
    G('block', p, ao=0.8)
    # Scarab rolling its ball
    p = [rock((0, 0.98, -0.75), 0.92, M('sand ball', 0xC9A066, 0.95), 3, 22, 0.1, 9, 0), ell((0, 0.6, 0.85), (0.6, 0.45, 0.8), M('scarab', 0x1F6FBF, 0.15, 0.6), None, 24), ell((0, 0.6, 0.15), (0.42, 0.34, 0.3), M('scarab head', 0x1A3F7E, 0.2, 0.6), None, 18), box((0, 1.02, 0.95), (0.02, 0.04, 0.7), gd, 0.01)] + both(lambda s: [tube([(0.45 * s, 0.5, z), (0.95 * s, 0.6, z + 0.1), (1.1 * s, 0.05, z + 0.2)], 0.06, M('scarab head', 0x1A3F7E, 0.2, 0.6), 6) for z in (0.4, 0.85, 1.3)] + [ell((0.2 * s, 0.85, -0.03), 0.1, white(), None, 10), ell((0.2 * s, 0.87, -0.11), 0.05, black(), None, 8)])
    G('mover', p, ao=0.4)
    p = [sd(box((0, 1.8, 0), (3.0, 1.8, 2.0), st, 0.2, None, 2)), box((0, 3.4, 0), (3.06, 0.2, 2.06), gd, 0.06), box((0, 0.3, 0), (3.06, 0.22, 2.06), bl, 0.06), tube([(0, 3.6, 0), (0, 12, 0)], 0.35, M('mud plaster', 0xF6DDB4, 0.95), 10, 1)] + [x for z in (-2.03, 2.03) for x in (plate([(-1.5, 0), (0, 0.55), (1.5, 0), (0, -0.55)], 0.1, gd, None, (0, 1.95, z), 0.03), ell((0, 1.95, z * 1.02), (0.42, 0.42, 0.1), bl, None, 16), ell((0, 1.95, z * 1.05), (0.18, 0.2, 0.08), black(), None, 12))]
    G('stomp', p, far=0.4, ao=0.8)


# ---- sky: islands and old marble ---------------------------------------------------------------------

def sky():
    st, gd, fol = stone(), gold(), leaf()
    mar = lambda o: mottled(o, 0xD9DCE6, 0xFFFDF6, 0.4)
    gl = lamp_glow('sky crystal', 0x8FE6FF, 4)
    for k in range(3):
        R.seed(50 + k)
        r, d = (6, 4, 9)[k], (8, 5, 12)[k]
        o = ell((0, 0, 0), 1, st, None, 44)
        def isle(q):
            u = q.normalized()
            n = noise.noise(u * 2 + V((k * 5, 0, 0))) + 0.5 * noise.noise(u * 5)
            if u.y > 0:
                return V((u.x * r * (1 + 0.12 * n), u.y * r * 0.13 + 0.25 * n, u.z * r * (1 + 0.12 * n)))
            w = (1 + u.y) ** 0.75
            f = math.hypot(u.x, u.z) or 1
            return V((u.x / f * r * w * (1 + 0.12 * n), u.y * d * (1 + 0.35 * n), u.z / f * r * w * (1 + 0.12 * n)))
        deform(o, isle)
        angle_shade(o, 32)
        a, b, g0, g1 = lin(0x9A8472), lin(0xCDBBA2), lin(0x55A63C), lin(0xA8DB57)
        tint(o, lambda q, n, c: mixc(mixc(a, b, 0.5 + 0.5 * sin(q.y * 2.2 + 2 * noise.noise(q * 0.4))), mixc(g0, g1, fbm(q, 0.4)), smooth(-0.5, -0.1, q.y) * smooth(-0.1, 0.35, n.y)))
        p = [o]
        for i in range((4, 2, 8)[k]):
            a_, rad = rr(0, TAU), r * math.sqrt(rr(0.05, 0.55))
            x, z = rad * cos(a_), rad * sin(a_)
            p += [tube([(x, 0, z), (x, 2.4, z)], [0.22, 0.13], M('trunk', 0x7A5636, 0.9), 7, 1), blob((x, 3.3, z), rr(1.1, 1.6), fol, i, 0x3A8A3A, 0xA8DB57, 12, 2, 5), blob((x + 0.6, 2.7, z - 0.4), 0.9, fol, i + 20, 0x3A8A3A, 0xA8DB57, 10, 2, 5)]
        for i in range(8):
            a_ = rr(0, TAU)
            x, z = r * 0.95 * cos(a_), r * 0.95 * sin(a_)
            p.append(sway(tube([(x, 0, z), (x * 1.04, -1.2, z * 1.04), (x, -2.6, z)], [0.09, 0.07, 0.02], M('vine', 0x4F7D31, 0.8), 5, 3), lambda q: 0.05 * max(0, -q.y)))
        G(f'isle{k}', p, far=0.3, ao=1.2)
    # Citadel on a rock of its own
    p = [mar(box((0, 1, 0), (9, 1.6, 9), st, 0.2)), mar(box((0, 7, 0), (5.4, 5, 5.4), st, 0.12))]
    for sx, sz in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
        p += [mar(lathe([(1.9, 0), (1.7, 11), (2.1, 11.6), (2.1, 12.8), (1.7, 12.8)], st, 'y', 20, (6.6 * sx, 1, 6.6 * sz))), lathe([(2.3, 13.6), (1.2, 16.6), (0.001, 19.5)], M('citadel roof', 0x3F6FD0, 0.35), 'y', 20, (6.6 * sx, 0, 6.6 * sz)), ell((6.6 * sx, 19.7, 6.6 * sz), 0.3, gd, None, 10)]
    p += [mar(lathe([(3.3, 11), (3.0, 20), (3.6, 21), (3.6, 22.4), (3.0, 22.4)], st, 'y', 28)), lathe([(3.9, 22.2), (3.7, 23.2), (2.0, 26.4), (0.3, 29.6), (0.001, 30.5)], gd, 'y', 28), ell((0, 31.2, 0), 0.7, gl, None, 16)] + [plate([(-1.4, 0), (1.4, 0), (1.4, 3), (0, 4.8), (-1.4, 3)], 0.3, M('citadel door', 0x3F6FD0, 0.35), None, (0, 2.4, -5.5), 0.05)] + [plate([(-0.35, -0.9), (0.35, -0.9), (0.35, 0.6), (0, 1.2), (-0.35, 0.6)], 0.2, gl, rot(0, a, 0), (r * sin(math.radians(a)) * -1, y, -r * cos(math.radians(a))), 0) for a, r, y in [(a, 3.15, 16) for a in range(0, 360, 60)] + [(0, 5.45, 9.4)]]
    pale = between(0xC9D3E6, 0xFFFFFF)
    p += [bricks_on(walls(5.4, 9.6, 5.4, 2.3), st, 9, 0.5, 0.24, 0.06, pale, 5), quoins(5.4, 5.4, 2.4, 11.8, st, 0.7, 1.2, 0.75, 0.1, (0, 0, 0), pale)] + [round_wall(lambda y: 1.9 - 0.018 * y, 1.6, 11.6, st, 0.55, 13, 0.06, (6.6 * a, 0.5, 6.6 * b), pale, 0.35) for a in (-1, 1) for b in (-1, 1)] + [round_wall(lambda y: 3.3 - 0.033 * (y - 11), 12.2, 19.8, st, 0.6, 20, 0.06, (0, 0, 0), pale, 0.35)]
    p += [cone(2.42, 13.5, 6.1, M('citadel roof', 0x3F6FD0, 0.35), (6.6 * a, 0, 6.6 * b), 8, 18, lambda t: 2.42 * (1 - t) ** 1.12 + 0.02, 0.1) for a in (-1, 1) for b in (-1, 1)] + [mar(box(rot(0, 90 * f, 0) @ V((x, 12.35, -5.2)), (0.4, 0.45, 0.25), st, 0.06, rot(0, 90 * f, 0), 1)) for f in range(4) for x in (-4, -2.67, -1.33, 0, 1.33, 2.67, 4)] + [mar(box((3.35 * cos(a), 22.7, 3.35 * sin(a)), (0.22, 0.4, 0.42), st, 0.06, rot(0, math.degrees(-a), 0), 1)) for a in [TAU * i / 12 for i in range(12)]] + [torus((0, y, 0), r, 0.1, gd, None, 28, 5) for y, r in ((23.25, 3.72), (26.4, 2.05), (28.2, 1.12))]
    p += [tube([(6.6 * a, 19.7, 6.6 * b), (6.6 * a, 21.8, 6.6 * b)], 0.05, gd, 5, 1) for a in (-1, 1) for b in (-1, 1)] + [sway(plate([(0, 0), (1.3, -0.3), (0, -0.62)], 0.04, M('citadel door', 0x3F6FD0, 0.35), None, (6.6 * a, 21.75, 6.6 * b), 0), lambda q: 0.05) for a in (-1, 1) for b in (-1, 1)]
    G('citadel', p, far=0.25, ao=2)
    def shaft(h, r=0.8):
        o = lathe([(r * 1.1, 0.5), (r, 0.9), (r * 0.9, h)], st, 'y', 40)
        return mar(deform(o, lambda q: V((q.x * (1 + 0.05 * cos(16 * math.atan2(q.z, q.x))), q.y, q.z * (1 + 0.05 * cos(16 * math.atan2(q.z, q.x)))))))
    p = [mar(box((0, 0, 0), (1.2, 0.5, 1.2), st, 0.08)), shaft(6.4), mar(box((0, 6.7, 0), (1.15, 0.3, 1.15), st, 0.06)), ell((0, 7.6, 0), 0.62, gl, None, 18), torus((0, 7.6, 0), 0.9, 0.07, gd, rot(24, 0, 10), 28, 6)]
    G('column', p, far=0.35, ao=0.8)
    p = both(lambda s: [mar(box((14.4 * s, 0, 0), (1.6, 0.7, 1.6), st, 0.1)), move(shaft(10, 1.05), (14.4 * s, 0, 0)), mar(box((14.4 * s, 10.3, 0), (1.5, 0.4, 1.5), st, 0.08)), plate([(0, 0), (3.4, 2.4), (4.0, 1.2), (3.0, 0.9), (3.6, 0.1), (2.5, 0), (2.9, -0.8), (1.2, -0.7)], 0.3, gd, rot(0, 0 if s > 0 else 180, 0), (14.6 * s, 11.6, 0), 0.05)]) + [mar(tube([(-14.4, 10.9, 0), (-8, 13.4, 0), (0, 14.3, 0), (8, 13.4, 0), (14.4, 10.9, 0)], [0.95, 0.85, 0.85, 0.85, 0.95], st, 14, 6)), ell((0, 14.4, 0), 1.35, gl, None, 24), torus((0, 14.4, 0), 1.9, 0.16, gd, rot(90, 0, 0), 40, 8), torus((0, 14.4, 0), 2.3, 0.1, gd, rot(70, 0, 25), 40, 6)]
    G('arch', p, far=0.35, ao=1)
    for k in range(2):
        R.seed(70 + k)
        cm = M('cloud', 0xFFFFFF, 0.95)
        o = fuse([ell((rr(-4.2, 4.2) * (1 - i / 16), rr(-0.3, 0.6) + 1.4 * (1 - i / 14) * (i % 3 == 0), rr(-1.6, 1.6)), rr(1.1, 2.0), cm, None, 12) for i in range(12)], cm, 0.35, 8, 2600)
        deform(o, lambda q: V((q.x, max(q.y, -0.5 + 0.2 * noise.noise(q)), q.z)))
        tint(o, lambda q, n, c: mixc(lin((0xB8C8EA, 0x6E7898)[k]), lin((0xFFFFFF, 0xB6BED4)[k]), smooth(-0.8, 1.8, q.y + n.y)))
        G(f'cloud{k}', [o], far=0.4, ao=0)
    # Sailing ship of the air
    hw = M('hull wood', 0xA8683A, 0.6)
    p = [loft([(-5.5, 0.9, 0.15, 0.5, 0.2), (-4, 0.2, 1.0, 1.0, 0.3), (-1, -0.1, 1.6, 1.3, 0.4), (3, 0.0, 1.5, 1.2, 0.4), (4.8, 0.6, 1.1, 0.9, 0.5)], hw, 24, 5), box((0, 0.95, 0.2), (1.5, 0.08, 4.0), M('deck wood', 0xD9A668, 0.7), 0.02), loft([(-6, 7.5, 0.3, 0.3, 0), (-4.5, 7.5, 1.7, 1.6, 0), (0, 7.5, 2.5, 2.4, 0), (4.5, 7.5, 1.6, 1.5, 0), (6.2, 7.5, 0.3, 0.3, 0)], M('balloon', 0xFFFFFF, 0.6), 28, 5)]
    tint(p[-1], lambda q, n, c: lin(0xE85A4F) if int((math.atan2(q.y - 7.5, q.x) / TAU + 1) * 12) % 2 else lin(0xFFF3DC))
    p += [tube([(1.3 * s, 1.0, z), (1.6 * s, 6.0, z * 1.1)], 0.04, dark(), 4, 1) for s in (-1, 1) for z in (-2.8, 0, 2.8)] + [box((0, 1.7, 3.4), (1.0, 0.8, 0.9), hw, 0.08), torus((0, 1.6, 5.4), 0.8, 0.09, gd, rot(90, 0, 0), 24, 6), tube([(0, 1.6, 4.2), (0, 1.6, 5.5)], 0.12, iron(), 10, 1)] + [box((0, 1.6, 5.4), (0.75, 0.12, 0.04), hw, 0.02, rot(0, 0, 90 * k + 45)) for k in range(2)] + both(lambda s: [plate([(0, 0), (3.2, 1.0), (3.4, 0), (2.4, -0.7), (0, -0.8)], 0.08, M('wing cloth', 0xFFF3DC, 0.8), rot(65, 0, 0) @ rot(0, 0 if s > 0 else 180, 0), (1.5 * s, 0.6, 0.5), 0.02)])
    G('skyship', p, far=0.3, ao=0.8)
    p = [ell((0, 0, 0), (0.22, 0.2, 0.42), M('bird', 0xFFF8EC, 0.8), None, 12), tube([(0, 0.05, -0.36), (0, 0, -0.62)], [0.09, 0.01], M('beak', 0xFFA02A, 0.5), 6, 1)] + both(lambda s: [sway(plate([(0, -0.15), (0.6, 0.0), (1.3, -0.1), (0.7, 0.28), (0, 0.24)], 0.04, M('bird wing', 0x5AA0E8, 0.8), rot(90, 0, 0) @ rot(0, 0 if s > 0 else 180, 0), (0.15 * s, 0.06, 0), 0), lambda q: 0.35 * max(0, abs(q.x) - 0.15)), ell((0.12 * s, 0.09, -0.3), 0.035, black(), None, 6)])
    G('bird', p, ao=0)
    # Lightning tower for the storm
    ir = iron()
    p = [mar(lathe([(1.4, -0.5), (1.0, 1), (0.8, 8)], st, 'y', 8)), tube([(0, 8, 0), (0, 14, 0)], [0.16, 0.05], copper(), 8, 1), ell((0, 14, 0), 0.4, gl, None, 14)] + [torus((0, 8.6 + 0.9 * k, 0), 1.2 - 0.18 * k, 0.11, copper(), None, 28, 8) for k in range(5)] + [tube([rot(0, 60 * j + 30 * k, 0) @ V((s * (1.2 - 0.18 * k), 0, 0)) + V((0, 8.6 + 0.9 * k, 0)) for s in (-1, 1)], 0.05, copper(), 6, 1) for k in range(5) for j in range(3)]
    G('rod', p, far=0.35, ao=0.8)
    # A bell in a frame, for turning points
    p = [mar(box((0, 0, 0), (2.0, 0.5, 1.4), st, 0.1))] + both(lambda s: tube([(1.7 * s, 0.3, 0), (1.4 * s, 4.6, 0)], [0.24, 0.18], M('marble post', 0xF2F0EA, 0.6), 8, 1)) + [box((0, 4.7, 0), (1.9, 0.2, 0.25), gd, 0.05), lathe([(1.15, 1.7), (1.0, 2.2), (0.75, 3.4), (0.4, 4.1), (0.001, 4.25)], gd, 'y', 28), ell((0, 1.7, 0), 0.26, ir, None, 14), tube([(0, 4.65, 0), (0, 1.75, 0)], 0.07, ir, 8, 1)]
    G('bell', p, far=0.35, ao=0.8)
    p = [mar(lathe([(2.1, -0.3), (2.0, 0.4), (1.3, 0.7), (1.1, 1.1)], st, 'y', 28)), mar(fuse([ell((0, 2.2, 0), (0.85, 1.2, 0.7), st), ell((0, 3.7, -0.1), (0.62, 0.62, 0.6), st), tube([(0, 3.7, -0.5), (0, 3.55, -1.0)], [0.24, 0.05], st)] + both(lambda s: [plate([(0, 0), (1.9, 1.6), (2.1, 0.5), (1.8, -0.3), (1.3, -0.9), (0.2, -0.9)], 0.3, st, rot(0, 0 if s > 0 else 180, 0), (0.55 * s, 2.7, 0.25), 0)]), st, 0.07, 3, 3600))] + both(lambda s: ell((0.26 * s, 3.85, -0.56), (0.1, 0.13, 0.07), gl, None, 10))
    G('block', p, ao=0.8)
    cm = M('storm', 0xFFFFFF, 0.95)
    o = fuse([ell((0.55 * cos(i * 1.3), 0.35 * sin(i * 2.1), 0.5 * sin(i * 1.3)), 0.52, cm, None, 12) for i in range(9)], cm, 0.07, 5, 1600)
    tint(o, lambda q, n, c: mixc(lin(0x4A5070), lin(0x9AA4C4), smooth(-0.6, 0.8, q.y)))
    p = [o] + both(lambda s: [ell((0.27 * s, 0.12, -0.88), (0.15, 0.17, 0.08), white(), None, 12), ell((0.25 * s, 0.10, -0.95), (0.07, 0.09, 0.04), black(), None, 8), box((0.3 * s, 0.36, -0.9), (0.2, 0.05, 0.05), black(), 0.02, rot(0, 0, -20 * s))]) + [plate([(0.0, 0), (0.25, 0), (0.1, -0.3), (0.28, -0.3), (-0.1, -0.85), (0.02, -0.42), (-0.15, -0.42)], 0.1, lamp_glow('spark', 0xFFE14A, 7), None, (x, -0.5, 0), 0) for x in (-0.4, 0.35)]
    G('mover', p, ao=0)


# ---- circuit: inside the machine -------------------------------------------------------------------------

def circuit():
    ep, pin, wt = M('epoxy', 0x1A1E22, 0.4), M('tin', 0xD8DEE6, 0.25, 0.9), M('silk', 0xE8F4EA, 0.6)
    gn, cy, am, rd = lamp_glow('led green', 0x4DFF8A, 5), lamp_glow('cyan', 0x3FE0FF, 5), lamp_glow('led amber', 0xFFB53A, 5), lamp_glow('led red', 0xFF4A3A, 5)
    gd = gold()
    def chip(w, h, d, n, y=0.0):
        p = [box((0, y + h + 0.3, 0), (w, h, d), ep, 0.12, None, 2), ell((-w * 0.8, y + 2 * h + 0.3, -d * 0.75), (0.25, 0.04, 0.25), wt, None, 12)]
        for i in range(n):
            x = (i - (n - 1) / 2) * 2 * w / n
            for s in (-1, 1):
                p.append(tube([(x, y + h + 0.3, d * s), (x, y + h + 0.3, (d + 0.4) * s), (x, y - 0.4, (d + 0.5) * s)], 0.13, pin, 4, 1, cap=False))
        return p
    G('chip0', chip(4.2, 0.8, 2.4, 9) + [box((0, 1.92, z), (2.2 - 0.6 * k, 0.03, 0.16), wt, 0, None, 1) for k, z in enumerate((-0.5, 0.2))], far=0.35, ao=0.8)
    G('chip1', chip(2.4, 1.0, 2.4, 6) + [torus((0, 2.33, 0), 0.9, 0.1, cy, None, 28, 6)], far=0.35, ao=0.8)
    # Skyscraper chips with rows of light
    for k in range(2):
        w, h = (5.5, 4.0)[k], (34, 48)[k]
        p = [box((0, h / 2 - 4, 0), (w, h / 2 + 4, w), ep, 0.25, None, 1)]
        for f in range(4):
            q = rot(0, 90 * f, 0)
            for i in range(-2, 3):
                R.seed(i + 9 * f + 50 * k)
                y = 2.0
                while y < h - 4:
                    l = rr(1, 6)
                    if R.random() < 0.7:
                        p.append(box(q @ V((i * w * 0.36, y + l / 2, -w - 0.03)), (0.14, min(l, h - 1 - y) / 2, 0.05), (gn, cy, gn, am)[R.randrange(4)], 0, q, 1))
                    y += l + rr(0.6, 2)
            p += [tube([q @ V((i * w * 0.3, 1.5, -w)), q @ V((i * w * 0.3, 1.5, -w - 0.7)), q @ V((i * w * 0.3, -5, -w - 0.9))], 0.28, pin, 5, 1, cap=False) for i in range(-3, 4)]
        p += [box((0, h + 0.3, 0), (w * 0.7, 0.5, w * 0.7), pin, 0.1, None, 1), ell((0, h + 1.6, 0), 0.6, (cy, rd)[k], None, 10)]
        G(f'tower{k}', p, far=0.4, ao=0)
    for k, (c, c2) in enumerate(((0x2B4FBF, 0xD8DEE6), (0x7A2FBF, 0xFFD23F))):
        h = 5 + 2.4 * k
        p = [lathe([(1.7, 0), (1.75, 0.4), (1.6, 0.6), (1.75, 0.8), (1.75, h - 0.3), (1.55, h), (0.001, h)], M(f'cap{k}', c, 0.3), 'y', 32), lathe([(1.45, h + 0.02), (0.001, h + 0.05)], pin, 'y', 32), box((0, h * 0.5, -1.62), (0.5, h * 0.42, 0.2), M(f'capstripe{k}', c2, 0.4), 0.05, None, 1)] + [box((0, h + 0.07, 0), (1.2, 0.03, 0.06), dark(), 0, rot(0, a, 0), 1) for a in (0, 90)] + [box((0, h * 0.24 * j + 1.0, -1.86), (0.25, 0.05, 0.03), dark(), 0, None, 1) for j in range(1, 4)]
        G(f'cap{k}', p, far=0.35, ao=0.7)
    rs = M('resistor', 0xE0C08A, 0.4)
    p = [lathe([(0.001, 2.0), (0.75, 1.95), (0.95, 1.5), (0.8, 1.0), (0.75, 0), (0.8, -1.0), (0.95, -1.5), (0.75, -1.95), (0.001, -2.0)], rs, 'x', 26, (0, 2.0, 0))] + [torus((x, 2.0, 0), r, 0.1, M(f'band{i}', c, 0.4), rot(0, 0, 90), 26, 6) for i, (x, r, c) in enumerate(((-1.4, 0.93, 0xE0352B), (-0.6, 0.74, 0x8E3FD0), (0.1, 0.72, 0xF57F20), (1.4, 0.93, 0xF7C948)))] + both(lambda s: tube([(1.9 * s, 2.0, 0), (3.0 * s, 2.0, 0), (3.2 * s, -0.5, 0)], 0.12, pin, 7, 3))
    G('resistor', p, far=0.4, ao=0.5)
    for k, (g, n) in enumerate(((rd, 'red'), (gn, 'green'), (am, 'amber'))):
        p = [lathe([(0.001, 1.5), (1.0, 1.5), (1.0, 1.8), (0.85, 1.85), (0.85, 3.2)] + [(0.85 * cos(a), 3.2 + 0.95 * sin(a)) for a in [pi / 2 * i / 9 for i in range(1, 10)]], M(f'lens {n}', (0xFF6A5A, 0x7CFFA8, 0xFFD07A)[k], 0.15, 0, 1.2), 'y', 32), ell((0, 2.9, 0), (0.45, 0.6, 0.45), g, None, 14), tube([(0, 1.5, 0), (0, 2.6, 0)], 0.12, pin, 8, 1)] + both(lambda s: tube([(0.35 * s, 1.6, 0), (0.35 * s, -0.6, 0)], 0.08, pin, 6, 1))
        G(f'led{k}', p, far=0.4, ao=0.2)
    p = [box((0, 0.3, 0), (4.2, 0.4, 4.2), M('sink', 0xB6BEC8, 0.35, 0.8), 0.08)] + [box((-3.9 + 0.78 * k, 2.6, 0), (0.12, 2.4, 4.1), M('sink', 0xB6BEC8, 0.35, 0.8), 0.03, None, 1) for k in range(11)]
    G('sink', p, far=0.35, ao=1)
    p = [box((sx * 5.2, 5.4 + sy * 5.2, 0), (0.5, 0.5, 1.1), dark(), 0.15) for sx in (-1, 1) for sy in (-1, 1)] + [torus((0, 5.4, 0), 5.2, 0.55, dark(), rot(90, 0, 0), 48, 8, 2.0), torus((0, 5.4, -1.0), 4.9, 0.12, cy, rot(90, 0, 0), 48, 6), lathe([(0.001, 0.5), (1.3, 0.5), (1.4, -0.5), (0.001, -0.5)], dark(), 'z', 24, (0, 5.4, 0.6))] + [tube([(0, 5.4, 0.7), (4.9 * cos(a), 5.4 + 4.9 * sin(a), 0.7)], 0.18, dark(), 6, 1) for a in (0.8, 2.36, 3.93, 5.5)]
    p += [tube([(sx * 3.6, 5.4 + sy * 3.6, 0), (sx * 5.1, 5.4 + sy * 5.1, 0)], 0.42, dark(), 8, 1) for sx in (-1, 1) for sy in (-1, 1)]
    G('fan', p, far=0.35, ao=0.6)
    p = [lathe([(0.001, 0.55), (1.0, 0.5), (1.3, 0.2), (1.3, -0.4)], M('fan hub', 0x2B2F3A, 0.4), 'z', 24, (0, 0, 0), rot(0, 180, 0)), ell((0, 0, -0.5), (0.5, 0.5, 0.08), cy, None, 16)]
    for k in range(7):
        q = rot(0, 0, 360 / 7 * k)
        vs = [q @ V((r * sin(a), r * cos(a), z)) for r in (1.1, 2.8, 4.5) for a, z in ((-0.30 + 0.05 * r, 0.42), (0.0 + 0.07 * r, 0.05), (0.30 + 0.05 * r, -0.36))]
        o = mk(vs, [(j * 3 + i, j * 3 + i + 1, (j + 1) * 3 + i + 1, (j + 1) * 3 + i) for j in range(2) for i in range(2)], M('fan blade', 0x5A6478, 0.35))
        mod(o, 'SOLIDIFY', thickness=0.1); mod(o, 'SUBSURF', levels=1); bake(o)
        p.append(angle_shade(o, 50))
    G('fan.rotor', p, far=0.4, ao=0)
    # Memory boards standing in their sockets
    p = [box((0, 0.5, 0), (7.6, 0.7, 0.7), ep, 0.08), box((0, 4.0, 0), (7.0, 3.0, 0.16), M('board blue', 0x1F4FAF, 0.4), 0.04)] + [box((-5.4 + 2.15 * k, 4.3, z), (0.8, 1.5, 0.16), ep, 0.05, None, 1) for k in range(6) for z in (-0.3, 0.3)] + [box((-6.4 + 0.44 * k, 1.35, -0.19), (0.13, 0.35, 0.03), gd, 0, None, 1) for k in range(30)] + [box((0, 6.85, 0), (6.8, 0.16, 0.24), cy, 0.05, None, 1)]
    G('ram', p, far=0.35, ao=0.7)
    # Processor: the heart of the board
    p = [box((0, 0.2, 0), (11, 0.7, 11), M('board green', 0x1F7A4E, 0.4), 0.1), box((0, 1.6, 0), (7.5, 0.9, 7.5), M('lid', 0xC4CCD6, 0.25, 0.85), 0.35, None, 3), box((0, 2.56, 0), (3.6, 0.05, 3.6), dark(), 0.02, None, 1), plate(star(4, 2.4, 0.8), 0.1, cy, rot(90, 0, 0), (0, 2.68, 0), 0.02)] + [ell((x * 10, 0.95, z * 10), 0.35, gd, None, 8) for x in [i / 7 - 1 for i in range(15)] for z in (-1, 1)] + [ell((x * 10, 0.95, z * 10), 0.35, gd, None, 8) for z in [i / 7 - 1 for i in range(1, 14)] for x in (-1, 1)] + [torus((0, 5.5 + 2.2 * k, 0), 5.5 - 1.1 * k, 0.12, (cy, gn, cy)[k], None, 48, 6) for k in range(3)] + [ell((0, 11.6, 0), 1.1, cy, None, 20)]
    G('cpu', p, far=0.35, ao=1)
    # Socket over the road
    p = both(lambda s: [box((14.6 * s, 5.2, 0), (1.1, 7.2, 1.8), ep, 0.2)] + [box((14.6 * s, 0.8 + 2.1 * k, -1.86), (0.7, 0.55, 0.08), gd, 0.03) for k in range(6)] + [box((13.46 * s, 5.4, 0), (0.05, 6.4, 0.18), cy, 0.02, None, 1)]) + [box((0, 13.0, 0), (15.7, 1.1, 1.8), ep, 0.2), box((0, 11.86, 0), (13.2, 0.05, 0.18), cy, 0.02, None, 1)] + [box((-12 + 2 * k, 13.0, -1.86), (0.6, 0.6, 0.08), gd, 0.03) for k in range(13)] + [tube([(-9 + 6 * k, 14, 0.8), (-9 + 6 * k, 16.6, 1.5), (-7 + 5 * k, 18.0, 4)], 0.4, M(f'wire{k}', (0xE0352B, 0xFFC21A, 0x2B78D0, 0x46B96B)[k], 0.4), 10, 5) for k in range(4)]
    G('arch', p, far=0.35, ao=1.2)
    rk = M('rack', 0x23262F, 0.4, 0.4)
    p = [box((0, 4.2, 0), (2.4, 5, 2.0), rk, 0.12)] + [box((0, 0.6 + 0.72 * k, -2.02), (2.1, 0.29, 0.05), M('blade', 0x3A3F4C, 0.4, 0.4), 0.03, None, 1) for k in range(11)] + [box((-1.8 + 0.28 * i, 0.6 + 0.72 * k, -2.09), (0.08, 0.08, 0.03), (gn, cy, gn, am, rd)[(i * 3 + k * 5) % 5], 0, None, 1) for k in range(11) for i in range(5) if (i + 2 * k) % 4] + [box((1.2, 0.6 + 0.72 * k, -2.08), (0.7, 0.05, 0.02), dark(), 0, None, 1) for k in range(11)]
    p += [box((0, 0.9 + 0.55 * i, 2.02), (2.0, 0.07, 0.04), M('blade', 0x3A3F4C, 0.4, 0.4), 0.02, None, 1) for i in range(12)] + [tube([(x, 7.6, 2.1), (x + 0.2, 4.5, 2.3), (x - 0.15, 1.2, 2.2), (x, -0.4, 2.1)], 0.09, m, 7) for x, m in ((-1.5, cy), (-1.2, am), (1.4, gn))]
    G('rack', p, far=0.35, ao=1)
    p = [plate([(0, 0), (0, -3.4), (0.8, -2.7), (1.35, -3.9), (1.95, -3.6), (1.4, -2.45), (2.45, -2.4)], 0.5, white(), None, (-0.9, 1.8, 0), 0.05), plate([(-0.18, 0.4), (-0.18, -3.85), (0.75, -3.05), (1.25, -4.2), (2.25, -3.75), (1.7, -2.65), (2.95, -2.6)], 0.4, black(), None, (-0.9, 1.8, 0.06), 0.03)]
    G('cursor', p, far=0.4, ao=0)
    p = [box((0, 0.4, 0), (1.6, 0.5, 1.6), ep, 0.1), lathe([(1.0, 0.8), (1.0, 3.4)], M('ferrite', 0x4A4E58, 0.6), 'y', 24)] + [torus((0, 1.0 + 0.24 * k, 0), 1.12, 0.14, copper(), None, 32, 8) for k in range(10)] + [lathe([(0.001, 3.38), (1.35, 3.4), (1.35, 3.75), (0.001, 3.8)], M('ferrite', 0x4A4E58, 0.6), 'y', 24)]
    G('block', face(p, (0.45, 0.25), 0.22, 2.1, -1.24), ao=0.7)
    p = [move(box((0, 0, 0), (0.72, 0.72, 0.72), M('packet', 0x1A4F6E, 0.2, 0, 0.6), 0.12, None, 2), (0, 0, 0))] + [tube([V(a) * 0.76, V(b) * 0.76], 0.06, cy, 6, 1) for a in [(x, y, z) for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)] for b in [(x, y, z) for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)] if sum(abs(i - j) for i, j in zip(a, b)) == 2 and a < b] + [box(V(d) * 0.75, (0.12 if d[0] == 0 else 0.02, 0.36 if d[1] == 0 else 0.02, 0.12 if d[2] == 0 else 0.02), gn, 0, None, 1) for d in ((1, 0, 0), (-1, 0, 0), (0, 0, 1), (0, 0, -1))]
    G('mover', p, ao=0)
    kc = M('keycap', 0xF2F4F8, 0.4)
    p = [box((0, 1.5, 0), (3.0, 1.5, 2.0), kc, 0.4, None, 4, (0.84, 0.8)), box((0, 0.3, 0), (2.7, 0.3, 1.8), cy, 0.1), tube([(0, 3, 0), (0, 12, 0)], 0.4, dark(), 12, 1)] + [box((-0.2, 3.04, 0), (1.1, 0.04, 0.12), dark(), 0, None, 1)] + [x for z in (-1.86, 1.86) for x in (tube([(1.0, 2.0, z), (1.0, 1.4, z * 1.03), (-0.6, 1.4, z * 1.03)], 0.13, dark(), 6, 1), plate([(-0.5, 0), (0.1, 0.45), (0.1, -0.45)], 0.12, dark(), None, (-0.7, 1.4, z * 1.03), 0))]
    G('stomp', p, far=0.4, ao=0.6)


# ---- what the older places gained ------------------------------------------------------------------------------

def western():
    """A mining town for the canyon."""
    pl = M('plank wall', 0xFFFFFF, 0.9)
    tr_, warm, wd = M('house trim', 0xFFF8EC, 0.6), lamp_glow('win warm', 0xFFC26B, 2.2), M('old wood', 0x8A5A36, 0.9)
    for k, (a, b, h) in enumerate(((0xA8683A, 0xC98F52, 6.4), (0x7E9AA0, 0xA8C0C0, 5.4), (0xB5543A, 0xD87A56, 7.2))):
        w = 3.6
        board = lambda o: tint(o, lambda q, n, c: mixc(lin(a), lin(b), 0.5 + 0.5 * sin(q.y * 11)))
        p = [board(box((0, 2.0, 0.6), (w, 2.6, 3.0), pl, 0.04, None, 1)), board(plate([(-w - 0.2, 0), (w + 0.2, 0), (w + 0.2, h - 1.4), (w - 0.8, h - 1.4), (w - 1.2, h - 0.5), (-w + 1.2, h - 0.5), (-w + 0.8, h - 1.4), (-w - 0.2, h - 1.4)], 0.25, pl, None, (0, -0.5, -2.5), 0.03)), box((0, h - 0.95, -2.5), (w - 1.0, 0.13, 0.28), tr_, 0.04), box((0, h - 1.9, -2.68), (w - 1.1, 0.5, 0.08), M(f'sign{k}', (0x5E2A1E, 0x23404A, 0x3A2A1E)[k], 0.7), 0.04)]
        p += [box((0, 3.0, -3.6), (w + 0.3, 0.1, 1.3), wd, 0.03, rot(-8, 0, 0)), box((0, -0.45, -3.6), (w + 0.2, 0.15, 1.4), wd, 0.03)] + [tube([(x, -0.6, -4.7), (x, 2.85, -4.7)], 0.1, wd, 7, 1) for x in (-w, -w / 3, w / 3, w)]
        p += door((0, -0.35, -2.66), 0.7, 1.2, M(f'swing{k}', (0x5E3620, 0xE8D9B8, 0x2E5E4E)[k], 0.7), tr_) + [x for s in (-2.2, 2.2) for x in pane((s, 1.3, -2.66), 0.6, 0.75, warm, tr_)]
        n = (lambda: plate(star(5, 0.42, 0.18), 0.08, gold(), None, (0, 0, 0), 0.01), lambda: ell((0, 0, 0), (0.42, 0.42, 0.06), gold(), None, 16), lambda: torus((0, 0, 0), 0.34, 0.08, gold(), rot(90, 0, 0), 20, 6))[k]()
        p += [move(n, (0, h - 1.9, -2.8))] + [box((x, h - 1.9, -2.79), (0.55, 0.06, 0.03), tr_, 0, None, 1) for x in (-1.5, 1.5)]
        p += behind(p, -2.62, 3.58, 0, 2.9)
        two, thin = between(a, b), 0.045
        p += [siding(walls(w, 5.1, 3.0, -0.5, (0, 0, 0.6), 'lrb'), pl, 0.34, thin, two, None, 2.2), siding([(V((0, -0.5, -2.63)), V((-1, 0, 0)), V((0, 1, 0)), V((0, 0, -1)), w + 0.18, h - 1.45)], pl, 0.32, 0.04, two, None, 2.0)]
        p += [box((x, (h - 1.5) / 2 - 0.4, -2.66), (0.14, (h - 1.2) / 2, 0.1), tr_, 0.03) for x in (-w - 0.1, w + 0.1)] + [box((x, h - 1.12, -2.6), (0.13, 0.22, 0.24), tr_, 0.04) for x in [-w + 1.4 + i * (2 * w - 2.8) / 6 for i in range(7)]] + both(lambda s: box((s * (w - 0.35), h - 1.84, -2.55), (0.62, 0.09, 0.24), tr_, 0.03))
        p += [tiles((0, 2.92, -4.93), (1, 0, 0), (0, 0.14, 1), (0, 1, -0.14), w + 0.3, 2.35, wd, 4, 0.4, 0.06, 0.0)] + [tube([(x, 2.2, -4.7), (x + 0.55 * q, 2.8, -4.7)], 0.05, wd, 5, 1) for x in (-w, -w / 3, w / 3, w) for q in (-1, 1) if abs(x + 0.4 * q) < w] + [box((x, -0.28, -3.6), (0.02, 0.03, 1.4), dark(), 0, None, 1) for x in [-w + 0.36 * i for i in range(21)]]
        p += both(lambda s: [move(o, ((w + 0.02) * s, 1.7, z), rot(0, -90 * s, 0)) for z in (-0.8, 1.9) for o in pane((0, 0, 0), 0.5, 0.7, warm, tr_)]) + [box((2.7, -0.0, -3.1), (0.3, 0.3, 0.25), wd, 0.03), lathe([(0.001, 0.75), (0.26, 0.75), (0.32, 0.38), (0.26, 0), (0.001, 0)], wd, 'y', 14, (-2.95, -0.3, -3.2)), torus((-2.95, 0.05, -3.2), 0.305, 0.02, iron(), None, 14, 4), torus((-2.95, 0.3, -3.2), 0.3, 0.02, iron(), None, 14, 4)]
        G(f'shop{k}', p, far=0.3, ao=1.3)
    st = M('tank wood', 0x9A6A42, 0.9)
    p = [lathe([(2.3, 7), (2.45, 11.2)], st, 'y', 20), lathe([(2.8, 11.1), (0.001, 13.4)], M('tank roof', 0x5E4A3E, 0.9), 'y', 20), lathe([(2.3, 7), (0.001, 7)], st, 'y', 20)] + [torus((0, y, 0), 2.36 + 0.035 * (y - 7), 0.06, iron(), None, 32, 5) for y in (7.6, 9, 10.4)] + [tube([(2.6 * x, -0.6, 2.6 * z), (1.6 * x, 7, 1.6 * z)], 0.17, wd, 7, 1) for x, z, _ in ring(4, 1.0, pi / 4)] + [tube([(2.2 * x1, 2.4, 2.2 * z1), (2.2 * x2, 2.4, 2.2 * z2)], 0.09, wd, 5, 1) for (x1, z1, _), (x2, z2, _) in zip(ring(4, 1, pi / 4), ring(4, 1, pi / 4 + pi / 2))] + [tube([(0, 7.4, -2.2), (0, 6.6, -3.4), (0, 5.2, -3.6)], 0.2, iron(), 9)]
    p += [cone(2.95, 11.1, 2.45, M('tank roof', 0x5E4A3E, 0.9), (0, 0, 0), 6, 20), battens([(V((2.36 * cos(a), 7.05, 2.36 * sin(a))), V((-sin(a), 0, cos(a))), V((0.036 * cos(a), 1, 0.036 * sin(a))), V((cos(a), 0, sin(a))), 0.37, 4.05) for a in [TAU * i / 20 for i in range(20)]], st, 0.37, 0.04), tube([(2.3, -0.5, 1.2), (1.75, 7.0, 1.2)], 0.04, iron(), 5, 1), tube([(2.3, -0.5, 1.7), (1.75, 7.0, 1.7)], 0.04, iron(), 5, 1)] + [tube([(2.27 - 0.073 * y, y, 1.2), (2.27 - 0.073 * y, y, 1.7)], 0.03, iron(), 4, 1, cap=False) for y in [0.45 * i for i in range(16)]]
    G('watertower', p, far=0.35, ao=0.8)
    # Pit props for a tunnel, 13 metres either way
    p = both(lambda s: [box((13.8 * s, 4.6, 0), (0.45, 6.2, 0.5), wd, 0.05), tube([(13.5 * s, 7.6, 0), (10.6 * s, 10.6, 0)], 0.3, wd, 7, 1), box((14.6 * s, 4.6, 2.2), (0.12, 6.2, 2.4), M('old wood dark', 0x5E3E28, 0.95), 0.02, None, 1)]) + [box((0, 11.0, 0), (14.8, 0.5, 0.5), wd, 0.05), box((0, 11.7, 2.2), (14.8, 0.12, 2.4), M('old wood dark', 0x5E3E28, 0.95), 0.02, None, 1)] + [ell((13.0 * s, 6.4, -0.7), (0.24, 0.32, 0.24), lamp_glow('lantern', 0xFFB75E, 7), None, 10) for s in (-1, 1)]
    G('timber', p, far=0.4, ao=1)
    # Crystals of gold in rock
    p = [rock((0, 0.4, 0), (1.5, 1.1, 1.3), M('ore rock', 0x7A4A36, 0.95), 5, 20)] + [angle_shade(tube([(0.6 * x, 0.6, 0.6 * z), (1.15 * x, 1.7 + 0.5 * (i % 2), 1.15 * z)], [0.24, 0.02], M('gold ore', 0xFFC83A, 0.15, 0.7, 0.25), 5, 1, cap=False), 15) for i, (x, z, _) in enumerate(ring(7))]
    G('gold', p, far=0.4, ao=0.5)
    # Runaway mine train for crossings: nose towards -Z
    ir, bk = iron(), M('loco', 0x2E3A44, 0.4, 0.4)
    p = [lathe([(0.001, -6.6), (0.9, -6.5), (1.05, -6.2), (1.05, -2.6)], bk, 'z', 22, (0, 1.9, 0)), box((0, 0.9, -4.4), (1.0, 0.25, 2.6), M('hook red', 0xE0352B, 0.35), 0.05), box((0, 2.4, -1.7), (1.15, 1.5, 1.0), M('hook red', 0xE0352B, 0.35), 0.08), box((0, 4.0, -1.7), (1.35, 0.12, 1.25), bk, 0.04), lathe([(0.28, 2.8), (0.3, 3.9), (0.5, 4.3), (0.3, 4.3)], bk, 'y', 14, (0, 0, -5.4)), ell((0, 2.2, -6.7), 0.32, lamp_glow('headlight', 0xFFF6DC, 6), None, 12), plate([(-1.1, 0), (1.1, 0), (0.7, 0.8), (-0.7, 0.8)], 0.3, gold(), rot(-30, 0, 0), (0, 0.15, -7.0), 0.03)]
    for z in (1.6, 5.6):
        p += [box((0, 1.5, z), (1.15, 0.75, 1.7), wd, 0.05), rock((0, 2.3, z), (1.0, 0.5, 1.5), M('ore', 0xD8A23A, 0.4, 0.5), z, 14), box((0, 0.7, z), (0.9, 0.12, 1.8), ir, 0.03)]
    p += both(lambda s: [lathe([(0.12, 0.09), (0.5, 0.09), (0.55, 0), (0.5, -0.09), (0.12, -0.09)], ir, 'x', 18, (0.95 * s, 0.5, z)) for z in (-5.8, -4.4, -3.0, -1.4, 0.7, 2.5, 4.7, 6.5)])
    G('cross', p, far=0.4, ao=0.7)


def metro():
    """Street level for the city."""
    c1, c2, c3, gn = lamp_glow('cyan', 0x2FD8FF, 5), lamp_glow('magenta', 0xFF3FC4, 5), lamp_glow('amber', 0xFFB53A, 4), lamp_glow('led green', 0x4DFF8A, 5)
    dk, md, warm = M('tower', 0x1A1C34, 0.35, 0.5), M('tower light', 0x3A4068, 0.4, 0.5), lamp_glow('win warm', 0xFFC982, 1.6)
    # Shops with lit fronts
    for k, (g, h) in enumerate(((c1, c3), (c2, c1), (c3, c2))):
        p = [box((0, 5.6, 0.5), (4.0, 6.2, 3.4), dk, 0.12, None, 1), box((0, 1.4, -3.0), (3.4, 1.5, 0.08), warm if k != 1 else lamp_glow('win pink', 0xFF7AC8, 1.8), 0.05, None, 1), box((0, 3.4, -3.9), (3.9, 0.14, 1.0), md, 0.05), box((0, 3.4, -4.92), (3.9, 0.1, 0.05), g, 0.02, None, 1), box((0, 4.6, -3.1), (3.3, 0.75, 0.14), md, 0.08)]
        p += [box((-2.4 + 1.2 * i, 4.6, -3.28), (0.42 - 0.2 * (i % 2), 0.45, 0.05), h, 0.1, rot(0, 0, 45 * (i % 3)), 2) for i in range(5)] + [box((x, y, -2.94), (0.7, 0.75, 0.05), warm if (x * 7 + y * 3 + k) % 3 > 1 else dark(), 0.02, None, 1) for x in (-2.6, -0.9, 0.9, 2.6) for y in (6.8, 9.2)] + [box((-1.1 * j, 1.4, -3.12), (0.06, 1.5, 0.05), dk, 0, None, 1) for j in range(-2, 3)]
        p += [box((4.3, 7.2, -3.0), (0.25, 3.4, 0.8), md, 0.06)] + [x for z in (0,) for x in [box((4.3 + 0.27 * s, 9.6 - 1.15 * i, -3.0), (0.03, 0.38, 0.5), (g, h)[i % 2], 0.08, None, 2) for i in range(5) for s in (-1, 1)]] + [box((1.6, 12.2, 1.0), (0.9, 0.7, 0.9), md, 0.1)]
        p += behind(p, -2.92, 3.9, 6) + [box((-1.6, 1.0, 3.95), (0.85, 1.6, 0.08), md, 0.05), box((-1.6, 3.0, 4.05), (0.5, 0.06, 0.12), g, 0.02, None, 1), box((1.9, 3.6, 4.2), (0.7, 0.55, 0.35), md, 0.08), box((3.1, 5.6, 4.0), (0.12, 6.0, 0.12), md, 0.03)]
        # Panels, side windows, pipes, cooling units and a parapet
        seam = shades(0.75, 1.5)
        p += [chips([(o + r * x + V((0, 1, 0)) * y, r, u, n, 0.92 if abs(n.x) > 0.5 else 1.27, 0.92, 0.05, seam()) for o, r, u, n, hw, hh in walls(4.0, 12.4, 3.4, -0.6, (0, 0, 0.5), 'lr') for x in ((-2.0, 0.0, 2.0) if abs(n.x) > 0.5 else ()) for y in (1.4, 3.4, 5.4, 7.4, 9.4, 11.3)], dk, 0.05)]
        p += both(lambda s: [box((4.06 * s, y, z), (0.05, 0.72, 0.62), warm if (int(y) + int(z * 2) + k) % 3 else dark(), 0.02, None, 1) for y in (4.8, 6.8, 8.8) for z in (-1.5, 0.5, 2.5)] + [box((4.12 * s, y - 0.86, z), (0.14, 0.05, 0.72), md, 0.02, None, 1) for y in (4.8, 6.8, 8.8) for z in (-1.5, 0.5, 2.5)] + [tube([(4.15 * s, -0.4, 3.5), (4.15 * s, 11.6, 3.5)], 0.08, md, 6, 1), tube([(4.12 * s, 11.2, -2.7), (4.12 * s, 0.2, -2.7)], 0.05, g, 5, 1)] + [box((4.35 * s, 3.1, 1.5), (0.32, 0.36, 0.5), md, 0.06)] + [box((4.0 * s, 12.0, 0.5), (0.14, 0.4, 3.5), md, 0.05)]) + [box((0, 12.0, z), (4.1, 0.4, 0.14), md, 0.05) for z in (-2.95, 3.95)] + [box((x, y - 0.86, -3.05), (0.8, 0.06, 0.16), md, 0.02, None, 1) for x in (-2.6, -0.9, 0.9, 2.6) for y in (6.8, 9.2)]
        p += [lathe([(0.6, 11.8), (0.6, 13.0), (0.001, 13.4)], md, 'y', 14, (-2.2, 0, 1.6)), tube([(-0.6, 11.8, 2.4), (-0.6, 14.6, 2.4)], 0.04, md, 5, 1), tube([(-1.1, 14.2, 2.4), (-0.1, 14.2, 2.4)], 0.025, md, 4, 1), tube([(-0.95, 13.8, 2.4), (-0.25, 13.8, 2.4)], 0.025, md, 4, 1)] + [box((-3.6 + 0.8 * i, 3.62, -4.6), (0.05, 0.12, 0.3), g, 0.02, None, 1) for i in range(10)]
        G(f'shop{k}', p, far=0.35, ao=0)
    # Station frame over the road
    p = both(lambda s: [box((14.0 * s, 5.0, 0), (0.6, 6.4, 0.9), md, 0.1), tube([(13.6 * s, 9.2, 0), (9.5 * s, 11.8, 0)], 0.35, md, 8, 1), box((13.34 * s, 5.0, 0), (0.05, 5.4, 0.12), c1 if s < 0 else c2, 0, None, 1)]) + [box((0, 12.0, 0), (14.8, 0.5, 0.9), md, 0.1), box((0, 11.44, 0), (9.6, 0.05, 0.14), warm, 0, None, 1), box((0, 10.2, 0), (3.4, 0.75, 0.18), dk, 0.08)] + [plate([(-0.35, -0.35), (0.25, 0), (-0.35, 0.35)], 0.05, c1, None, (-2.2 + 1.1 * i, 10.2, -0.22), 0) for i in range(5)] + [tube([(x, 11.6, 0), (x, 10.9, 0)], 0.05, md, 5, 1) for x in (-3, 3)]
    G('frame', p, far=0.4, ao=0)
    p = [tube([(0, -0.5, 0), (0, 5.6, 0), (0, 6.6, -0.8), (0, 6.7, -2.0)], [0.14, 0.1, 0.09, 0.08], md, 8), box((0, 6.6, -2.1), (0.22, 0.06, 0.75), c1, 0.03), torus((0, 1.2, 0), 0.24, 0.05, c2, None, 18, 6)]
    G('lamp', p, far=0.4, ao=0)
    # Tree of light
    p = [tube([(0, -0.4, 0), (0.1, 1.8, 0), (0, 3.2, 0)], [0.2, 0.13, 0.1], md, 8)]
    R.seed(4)
    for i in range(40):
        a, e = rr(0, TAU), rr(-0.4, 1.4)
        d = V((cos(a) * cos(e), sin(e), sin(a) * cos(e)))
        c = V((0, 4.3, 0)) + d * rr(1.0, 1.9)
        p.append(tube([(0, 2.9 + 0.3 * (i % 3), 0), V((0, 3.6, 0)).lerp(c, 0.5), c], [0.045, 0.03, 0.015], md, 4, 2, cap=False))
        p.append(box(c, (0.17, 0.17, 0.17), (c2, lamp_glow('win pink', 0xFF7AC8, 1.8), c1)[i % 3], 0, rot(rr(0, 90), rr(0, 90), 0), 1))
    G('holotree', p, far=0.5, ao=0)
    p = [box((0, 1.2, 0), (0.75, 1.6, 0.6), M('vend', 0xE0489C, 0.3), 0.1), box((-0.12, 1.45, -0.6), (0.5, 0.95, 0.04), lamp_glow('win cyan', 0x74D8FF, 1.8), 0.02, None, 1)] + [lathe([(0.09, 0), (0.09, 0.25), (0.05, 0.3)], M(f'can{i % 3}', (0xFF5A3A, 0xFFD23F, 0x5AFF9A)[i % 3], 0.3), 'y', 8, (-0.45 + 0.22 * (i % 4), 0.8 + 0.5 * (i // 4), -0.66)) for i in range(12)] + [box((0.55, 1.5, -0.62), (0.1, 0.35, 0.03), c3, 0.01, None, 1)]
    p += [box((0, 0.7 + 0.16 * i, 0.61), (0.5, 0.04, 0.03), dark(), 0.01, None, 1) for i in range(6)] + [box((0, 2.1, 0.61), (0.42, 0.22, 0.03), M('vend dark', 0x8E2A62, 0.4), 0.02)]
    G('vending', p, far=0.4, ao=0)
    # The train that crosses: nose towards -Z
    hl = M('train', 0xE8EEF6, 0.2, 0.3)
    p = [loft([(-8.8, 1.3, 0.5, 0.5, 0.4), (-8.2, 1.6, 1.2, 1.1, 0.6), (-6.4, 2.0, 1.6, 1.65, 0.75), (0, 2.0, 1.62, 1.7, 0.8), (8.4, 2.0, 1.62, 1.7, 0.8), (8.8, 2.0, 1.5, 1.55, 0.8)], hl, 28, 4), box((0, 2.75, -7.55), (0.95, 0.42, 0.5), glass_(), 0.2, rot(-32, 0, 0), 3), box((0, 0.35, 0), (1.35, 0.3, 8.0), dark(), 0.1)] + both(lambda s: [box((1.6 * s, 2.55, -4.6 + 2.35 * k), (0.06, 0.5, 0.9), warm, 0.08, None, 1) for k in range(6)] + [box((1.64 * s, 1.35, 0.4), (0.04, 0.1, 7.6), c2, 0.02, None, 1), ell((0.75 * s, 1.35, -8.55), (0.2, 0.13, 0.14), lamp_glow('headlight', 0xFFF6DC, 6), None, 10)])
    G('cross', p, far=0.4, ao=0)


def polar():
    """Sea ice and those who live on it."""
    ic, sn, bk = M('ice', 0xFFFFFF, 0.12), M('snow', 0xF7FAFF, 0.75), black()
    def icy(o, lo=0x3F9AD8, hi=0xF4FAFF, y0=-2, y1=3):
        return tint(o, lambda q, n, c: mixc(lin(lo), lin(hi), smooth(y0, y1, q.y + 1.6 * n.y)))
    for k in range(2):
        R.seed(6 + k)
        s = (1.0, 1.7)[k]
        o = rock((0, 1.5 * s, 0), (4.2 * s, 5.0 * s, 3.6 * s), ic, 2.2 + 3 * k, 26, 0.6, 9, 0.95, 24)
        G(f'berg{k}', [icy(o, 0x2E8FD0, 0xFAFDFF, -3 * s, 5 * s)], far=0.35, ao=2)
    p = [icy(rock((0, 0, 0), (2.6, 0.5, 2.2), ic, 5, 22, 0.35, 0.6), 0x3F9AD8, 0xFFFFFF, -0.5, 0.6)]
    G('floe', p, far=0.4, ao=0)
    def penguin(c, s=1.0, scarf=0xE8432F, yaw=0):
        c, q = V(c), rot(0, yaw, 0)
        bl, og = M('penguin', 0x23283A, 0.6), M('beak', 0xFFA02A, 0.5)
        o = ell((0, 0.62, 0), (0.42, 0.62, 0.38), M('penguin body', 0xFFFFFF, 0.6), None, 24)
        tint(o, lambda v, n, u: lin(0xFFFFFF) if v.z < -0.1 and abs(v.x) < 0.33 else lin(0x23283A))
        p = [o, ell((0, 1.32, 0), (0.32, 0.31, 0.31), bl, None, 20), ell((0, 1.26, -0.13), (0.22, 0.2, 0.2), white(), None, 14), tube([(0, 1.3, -0.3), (0, 1.27, -0.5)], [0.08, 0.01], og, 7, 1), torus((0, 1.06, 0), 0.3, 0.08, M(f'scarf{scarf:x}', scarf, 0.85), None, 20, 6)] + both(lambda e: [ell((0.44 * e, 0.68, 0), (0.09, 0.4, 0.2), bl, rot(0, 0, 14 * e), 12), ell((0.17 * e, 0.05, -0.18), (0.15, 0.06, 0.24), og, None, 10), ell((0.12 * e, 1.4, -0.27), 0.045, bk, None, 8)])
        return [move(o, c, q, s) for o in p]
    for k, c in enumerate((0xE8432F, 0x2B78D0)):
        G(f'penguin{k}', penguin((0, 0, 0), 1.25, c), far=0.35, ao=0.3)
    p = [icy(lathe([(2.6, -0.4), (2.5, 0.6), (2.0, 1.8), (1.1, 2.5), (0.001, 2.75)], sn, 'y', 32), 0xBFDDF2, 0xFFFFFF, -1, 2.4), icy(tube([(0, 0.2, -2.0), (0, 0.2, -3.4)], 1.15, sn, 20, 1, cap=False), 0xBFDDF2, 0xFFFFFF, -1, 2), ell((0, 0.4, -3.42), (0.72, 0.85, 0.06), lamp_glow('cabin window', 0xFFC26B, 3), None, 16)] + [torus((0, y, 0), r, 0.03, M('ice joint', 0x9CC4E4, 0.6), None, 32, 4) for y, r in ((0.5, 2.53), (1.2, 2.27), (1.8, 2.02), (2.25, 1.5))]
    dome = lambda y: (2.6 - 0.1 * (y + 0.4)) if y < 0.6 else 2.5 * math.sqrt(max(0.0, 1 - ((y - 0.3) / 2.5) ** 2)) + 0.02
    p += [round_wall(dome, -0.4, 2.35, sn, 0.46, 15, 0.09, (0, 0, 0), between(0xC4DDF0, 0xFFFFFF)), torus((0, 0.2, -3.38), 1.12, 0.13, sn, rot(90, 0, 0), 24, 8)]
    G('igloo', p, far=0.35, ao=0.8)
    p = [tube([(0, -0.4, 0), (0, 3.4, 0)], 0.09, M('old wood', 0x8A5A36, 0.9), 6, 1)] + [box((0.25 * (-1) ** k, 2.9 - 0.55 * k, -0.1), (0.85, 0.2, 0.06), M(f'arrow{k}', (0xE8432F, 0x2B78D0, 0xFFC21A)[k], 0.7), 0.05, rot(0, 0, 6 * (-1) ** k)) for k in range(3)] + [ell((0, 3.5, 0), (0.25, 0.12, 0.25), sn, None, 10)]
    G('sign', p, far=0.5, ao=0.3)
    # Whale's tail that rises between floes
    wm = M('whale fin', 0x35567E, 0.4)
    p = [tube([(0, -2.5, 0.6), (0, 0.6, 0.2), (0, 2.4, 0)], [0.8, 0.5, 0.35], wm, 14)] + both(lambda s: plate([(0, 0), (1.4, 1.3), (3.0, 1.7), (3.3, 1.2), (2.0, 0.4), (0.3, -0.5)], 0.28, wm, rot(-12, 0 if s > 0 else 180, 0), (0.05 * s, 2.6, 0), 0.08))
    G('tail', p, far=0.4, ao=0.4)
    # One on its belly, looking where it slides
    p = penguin((0, 0, 0), 1.35, 0xFFC21A)
    head = p[1:5] + [o for i, o in enumerate(p[5:]) if i % 3 == 2]
    G('mover', [move(o, (0, -0.95, -0.75)) if any(o is h for h in head) else move(o, (0, 0.42, 0.55), rot(-84, 0, 0)) for o in p], ao=0.2)


def swamp():
    """Glowing things for the swamp."""
    bark, fol = M('swamp bark', 0x4A4438, 0.95), leaf()
    for k, (c, g) in enumerate(((0x3FD0FF, 0x9FF0FF), (0xFF6FD0, 0xFFC8F0), (0x8AFF5A, 0xE0FFB0))):
        R.seed(k)
        p = []
        for i in range(3):
            x, z, h, r = ((0, 0, 3.6, 1.7), (1.5, 0.5, 2.1, 1.0), (-1.1, 0.9, 1.4, 0.75))[i]
            cap = lathe([(0.001, h + 0.62 * r), (0.5 * r, h + 0.52 * r), (0.9 * r, h + 0.15 * r), (r, h - 0.12 * r), (0.85 * r, h - 0.1 * r), (0.001, h + 0.05 * r)], M(f'shroom{k}', 0xFFFFFF, 0.35, 0, 1.1), 'y', 28, (x, 0, z))
            tint(cap, lambda q, n, u: mixc(lin(c), lin(g), smooth(h + 0.7 * r, h - 0.1 * r, q.y)))
            p += [cap, tube([(x * 0.8, -0.3, z * 0.8), (x * 0.95, h * 0.5, z), (x, h, z)], [0.2 * r + 0.08, 0.13 * r + 0.05, 0.16 * r + 0.04], M('shroom stem', 0xE8E0D0, 0.7), 10)] + [ell((x + 0.62 * r * cos(a), h + 0.36 * r, z + 0.62 * r * sin(a)), (0.14 * r, 0.07 * r, 0.14 * r), lamp_glow(f'spot{k}', g, 3), None, 8) for a in (0.3, 1.9, 3.4, 4.9)]
        G(f'shroom{k}', p, far=0.35, ao=0.5)
    # Stilt hut
    pl, tl, warm = M('swamp boards', 0x6E5A44, 0.95), M('thatch dark', 0x6A5A34, 0.95), lamp_glow('win warm', 0xFFB040, 3)
    p = [box((0, 3.0, 0), (3.6, 0.18, 3.0), pl, 0.04), box((0, 4.85, 0.4), (2.5, 1.85, 2.1), pl, 0.05), lathe([(4.2, 5.9), (3.7, 6.3), (1.0, 8.6), (0.001, 9.2)], tl, 'y', 4, (0, 0, 0.3), rot(0, 45, 0))] + [tube([(3.2 * sx, -2.0, 2.6 * sz), (3.0 * sx, 3.2, 2.4 * sz)], 0.18, bark, 7, 1) for sx in (-1, 0, 1) for sz in (-1, 1)] + door((0, 3.1, -1.72), 0.6, 1.1, M('door green', 0x3F7D4E, 0.6), bark) + [x for s in (-1.6, 1.6) for x in pane((s, 4.8, -1.72), 0.45, 0.5, warm, bark)] + [tube([(-3.4 + 0.97 * k, 3.1, -2.9), (-3.4 + 0.97 * k, 4.0, -2.9)], 0.06, bark, 5, 1) for k in range(8)] + [tube([(-3.4, 4.0, -2.9), (3.4, 4.0, -2.9)], 0.06, bark, 5, 1), tube([(2.6, 6.05, -2.3), (2.88, 5.86, -2.58), (2.9, 4.95, -2.6)], 0.035, bark, 5, 2), ell((2.9, 4.7, -2.6), (0.24, 0.3, 0.24), lamp_glow('lantern', 0xFFB75E, 7), None, 10)]
    p += behind(p, -1.72, 2.52, 4)
    p += hipped(2.9, 2.9, 5.95, 3.1, 0.12, tl, (0, 0, 0.3), 9, cap=tl, **STRAW) + [siding(walls(2.5, 3.7, 2.1, 3.0, (0, 0, 0.4)), pl, 0.34, 0.05, None, None, 1.6)] + [box((sx * 2.5, 4.85, 0.4 + sz * 2.1), (0.13, 1.85, 0.13), bark, 0.04) for sx in (-1, 1) for sz in (-1, 1)] + [box((-3.4 + 0.42 * i, 3.19, 0), (0.18, 0.04, 3.05), pl, 0.02, rot(0, dr(-1, 1), 0), 1) for i in range(17)]
    p += [tube([(0.9, 7.6, 1.6), (0.9, 9.3, 1.6), (1.1, 9.7, 1.6)], 0.16, iron(), 8, 2), tube([(-2.4, 2.9, -2.9), (-2.45, 1.2, -2.95), (-2.4, 0.0, -2.9)], 0.03, M('straw rope', 0xE8D29A, 0.95), 5, 2)]
    G('hut', p, far=0.35, ao=1.2)
    # Cypress standing on its knees, hung with moss
    R.seed(8)
    p = [tube([(0, 0.8, 0), (0.2, 4.5, 0), (-0.1, 9, 0)], [0.85, 0.5, 0.3], bark, 12, 4)] + [tube([(0.4 * x, 1.6, 0.4 * z), (1.3 * x, 0.4, 1.3 * z), (1.9 * x, -1.4, 1.9 * z)], [0.42, 0.3, 0.22], bark, 8, 3) for x, z, _ in ring(6, 1, 0.3)]
    for i in range(7):
        a, r = i * 0.9, rr(2.2, 3.4)
        y = 7.6 + 0.35 * i
        p += [tube([(0, y - 1.5, 0), (r * 0.6 * cos(a), y - 0.2, r * 0.6 * sin(a)), (r * cos(a), y, r * sin(a))], [0.24, 0.15, 0.07], bark, 6, 3), blob((r * cos(a), y + 0.4, r * sin(a)), (1.8, 0.9, 1.8), fol, i, 0x24503A, 0x6FA05A, 12, 6.5, 11)]
        for j in range(4):
            b, l = rr(0, TAU), rr(1.2, 3.2)
            x, z = r * cos(a) + 1.2 * cos(b), r * sin(a) + 1.2 * sin(b)
            p.append(sway(tint(tube([(x, y + 0.2, z), (x + 0.1, y - l * 0.5, z), (x, y - l, z)], [0.16, 0.12, 0.02], fol, 5, 3), lambda q, n, c: mixc(lin(0x4A6A4A), lin(0x9AB08A), fbm(q, 1.5))), lambda q: 0.12))
    G('cypress', p, far=0.3, ao=1.2)
    # Reeds and a frog on its pad
    p = [sway(leafblade((rr(-0.6, 0.6), -0.2, rr(-0.6, 0.6)), (cos(a), 0, sin(a)), 0.5, 0.06, 0.2, fol, rr(3.0, 5.0), 5, 0.2, (0x3A6A34, 0xA8C060), 0), lambda q: 0.05 * max(0, q.y)) for a in [rr(0, TAU) for _ in range(22)]] + [x for i in range(5) for x in (tube([(0.5 * cos(i * 1.3), -0.2, 0.5 * sin(i * 1.3)), (0.6 * cos(i * 1.3), 2.4 + 0.2 * i, 0.6 * sin(i * 1.3))], 0.03, M('stem', 0x4E8F35, 0.8), 5, 1), ell((0.6 * cos(i * 1.3), 2.6 + 0.2 * i, 0.6 * sin(i * 1.3)), (0.09, 0.32, 0.09), M('reed', 0x6A4428, 0.95), None, 8))]
    G('reeds', p, far=0.4, ao=0.3)
    fg = M('frog', 0x5AC04A, 0.35)
    p = [ell((0, -0.02, 0), (1.5, 0.05, 1.4), M('lily', 0x2E8B4A, 0.45), None, 24), ell((0, 0.42, 0.1), (0.5, 0.4, 0.55), fg, None, 20), ell((0, 0.62, -0.3), (0.46, 0.27, 0.32), fg, None, 18), ell((0, 0.36, -0.36), (0.36, 0.2, 0.26), M('frog belly', 0xE8F0A8, 0.5), None, 14)] + both(lambda s: [ell((0.25 * s, 0.9, -0.36), 0.16, fg, None, 14), ell((0.26 * s, 0.92, -0.48), (0.1, 0.11, 0.06), M('frog eye', 0xFFD23F, 0.15, 0, 0.8), None, 12), ell((0.26 * s, 0.92, -0.53), (0.04, 0.08, 0.03), black(), None, 8), ell((0.55 * s, 0.22, 0.35), (0.2, 0.2, 0.4), fg, rot(0, 20 * s, 0), 12), ell((0.42 * s, 0.05, -0.35), (0.16, 0.05, 0.2), fg, None, 10)])
    G('frog', p, far=0.4, ao=0.2)


if __name__ == '__main__':
    a = sys.argv[sys.argv.index('--') + 1:]
    reset()
    globals()[a[0]]()
    save(a[0])
    if len(a) > 1:
        sheet(a[1])
