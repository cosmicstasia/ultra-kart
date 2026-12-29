"""The parts racers have in common: eyes, mouths, brows, hands, sleeves and bodies.

Heads are modelled around the neck joint, facing -Z. A face has moving pieces, which `head`
turns into models of their own: NAME.iris_l/r, brows, jaw, and the mouths calm, happy and ow.
The irises turn about their pivots; the mouths are swapped for one another.
"""
from sculpt import *

INK = 0x17131A
RIG = {}


def rig(part, obs, pivot=None):
    """Set pieces aside to be animated apart from the head."""
    a = RIG.setdefault(part, [[], pivot or (0, 0, 0)])
    a[0] += obs
    if pivot:
        a[1] = tuple(pivot)


def head(name, parts, lids=None):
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


# Surfaces. The names tell the exporter which way the game should light them.
def fur(n, c, r=0.75): return M(f'FUR {n}', c, r)
def skin(n, c, r=0.5): return M(f'SKIN {n}', c, r)
def cloth(n, c, r=0.85): return M(f'CLOTH {n}', c, r)
def suit(r=0.7): return M(f'PAINT suit {r}', 0xF2541B, r)
def piping(r=0.7): return M(f'TRIM cloth {r}', 0xFFE9C9, r)


def front(clay, xy, lift=0.003, z0=-1.0):
    """Where lines from straight ahead meet the clay."""
    xy = np.array(xy, np.float32).reshape(-1, 2)
    p = np.concatenate([xy, np.full((len(xy), 1), z0, np.float32)], 1)
    for _ in range(60):
        p[:, 2] += np.clip(clay(p) - lift, -0.02, 0.12) * 0.8
    p[:, 2] = np.minimum(p[:, 2], 0.05)
    return p


def sheet(clay, w, top, bot, m, lift, n=20, rows=7, tight=1.0):
    """A decal between two curves of u in -1..1, seen from the front."""
    u = np.sin(np.linspace(-1, 1, n + 1) * math.pi / 2)
    xy = [(w * a, top(a) + (bot(a) - top(a)) * i / rows) for i in range(rows + 1) for a in u]
    p = front(clay, xy, lift)
    k = n + 1
    o = mk([tuple(map(float, q)) for q in p], [(i * k + j, i * k + j + 1, (i + 1) * k + j + 1, (i + 1) * k + j) for i in range(rows) for j in range(n)], m)
    fix_open(o)
    return o


def ribbon(path, side, wide, m, thick=0.007, fold=0.0, sub=5):
    """A strip of cloth along a path. `side` is the way its width runs, and `fold` how deeply it creases."""
    q = spline([(*p, w) for p, w in zip(path, wide)], sub)
    c, n, vs = [V(p[:3]) for p in q], 22, []
    for i, p in enumerate(q):
        t = (c[min(i + 1, len(c) - 1)] - c[max(i - 1, 0)]).normalized()
        a = V(side); a = (a - t * a.dot(t)).normalized(); up = a.cross(t)
        for j in range(n):
            x, y = math.cos(TAU * j / n), math.sin(TAU * j / n)
            x, y = math.copysign(abs(x) ** 0.7, x), math.copysign(abs(y) ** 0.6, y)
            vs.append(c[i] + a * (x * max(p[3], 0.0015)) + up * (y * thick * 0.5 * min(1, p[3] / 0.008) + fold * math.cos(x * math.pi * 1.5) * min(1, p[3] / 0.03)))
    k = len(q)
    fs = [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(k - 1) for j in range(n)]
    o = mk(vs, fs + [tuple(range(n))[::-1], tuple(range((k - 1) * n, k * n))], m)
    bm = bmesh.new(); bm.from_mesh(o.data)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(o.data); bm.free()
    return o


def line(clay, xy, r, m, lift=0.0, flat=0.8, sub=4):
    """A drawn line on the face, through (x, y) points seen from the front."""
    p = front(clay, xy, 0)
    return cord(clay, [tuple(map(float, q)) for q in p], r, m, lift, 8, flat=flat, fine=sub)


# ---- eyes ------------------------------------------------------------------

class Eyes:
    """A pair of round eyeballs set into sockets. `open` is the half width of the opening, then how far it
    reaches up and down; `slant` tips it up at the outer end, and `lid` caps the top at that share of its
    height, sloping by `mood` (positive looks determined, negative gentle)."""
    def __init__(self, x, y, z, R, yaw=14, open=(0.8, 0.9, 0.75), lid=2.0, mood=0.0, slant=0.0, thick=0.016, pitch=0, soft=0.03):
        self.x, self.y, self.z, self.R, self.yaw, self.pitch = x, y, z, R, yaw, pitch
        self.a, self.t, self.b = (k * R for k in open)
        self.lid, self.mood, self.slant, self.thick, self.soft = lid, mood, slant, thick, soft

    def frame(self, s):
        return V((self.x * s, self.y, self.z)), rot(self.pitch, -s * self.yaw, 0)

    def hole(self, s, grow=0.0):
        c, q = self.frame(s)
        c_, q_ = A(*c), npq(q)
        a, t, b = self.a + grow, self.t + grow, self.b + grow
        def f(p):
            v = (p - c_) @ q_
            u, w = v[:, 0] * s, -v[:, 2]
            h = v[:, 1] - self.slant * u
            k = np.hypot(u / a, h / np.where(h > 0, t, b))
            d = (k - 1) * min(a, b)
            d = np.maximum(d, (h - self.lid * self.t - self.mood * u) * 0.95)
            return np.maximum(d, self.R * 0.25 - w)
        f.lo, f.hi = c_ - self.R, c_ + self.R
        return f

    def set(self, clay):
        """Model lids round the eyeballs, then open them."""
        for s in (-1, 1):
            c, _ = self.frame(s)
            clay.add(ball(c, self.R + self.thick), self.soft)
        for s in (-1, 1):
            clay.cut(self.hole(s), 0.012)
        return self

    def dome(self, s, r, m, reach, uv=(0, 0), k=(1, 1), rings=8, seg=32, tone=None):
        """Part of a sphere about the eye's middle, facing `uv` (radians)."""
        c, q = self.frame(s)
        vs, col = [], []
        for i in range(rings + 1):
            for j in range(seg):
                e, a = i / rings, TAU * j / seg
                x, y = uv[0] + reach * e * math.cos(a) * k[0], uv[1] + reach * e * math.sin(a) * k[1]
                d = math.hypot(x, y); g = math.sin(d) / d if d > 1e-6 else 1
                vs.append(c + q @ V((x * g, y * g, -math.cos(d))) * r)
                col.append(tone(e, a) if tone else (1, 1, 1))
        fs = [(i * seg + j, i * seg + (j + 1) % seg, (i + 1) * seg + (j + 1) % seg, (i + 1) * seg + j) for i in range(rings) for j in range(seg)]
        o = mk(vs, fs, m)
        for d, k_ in zip(o.data.attributes['Col'].data, col):
            d.color = (*k_, 1)
        bm = bmesh.new(); bm.from_mesh(o.data)
        bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        g = bm.faces[0] if not bm.faces.ensure_lookup_table() else bm.faces[0]
        if (Ci @ g.normal).dot(Ci @ g.calc_center_median() - c) < 0:
            bmesh.ops.reverse_faces(bm, faces=bm.faces)
        bm.to_mesh(o.data); bm.free()
        return o

    def balls(self, iris, size=0.62, pupil=0.5, tall=1.12, slit=1.0, cross=0.1, up=0.0, white_=0xFFFFFF, glint=1.0):
        """Eyeballs, and the irises that move. size is a share of the eyeball; cross turns them inwards."""
        out = []
        wet = M('EYE white', 0xFFFFFF, 0.08)
        base = lin(white_)
        for s in (-1, 1):
            sh = lambda e, a: mixc(base, tuple(k * v for k, v in zip(base, (0.62, 0.66, 0.78))), smooth(0.25, 0.95, e * math.sin(a)))
            out.append(self.dome(s, self.R, wet, 1.55, rings=12, seg=36, tone=sh))
            at = (-s * cross, up)
            c = lin(iris)
            bright, deep = tuple(min(1, k * 1.7 + 0.05) for k in c), tuple(k * 0.22 for k in c)
            def tone(e, a):
                # Light pools at the bottom of an iris, and a dark ring runs round it
                k = mixc(deep, c, smooth(0.95, -0.5, math.sin(a) * e))
                k = mixc(k, bright, 0.85 * smooth(-0.1, -0.9, math.sin(a) * e))
                k = tuple(v * (1 + 0.16 * math.sin(a * 13 + 2) * smooth(0.3, 0.7, e)) for v in k)
                return mixc(k, tuple(v * 0.12 for v in c), smooth(0.83, 0.9, e))
            pal = M('EYE iris', 0xFFFFFF, 0.05)
            blk = lambda e, a: (0.004, 0.004, 0.007)
            c0, _ = self.frame(s)
            rig('iris_l' if s < 0 else 'iris_r', [
                self.dome(s, self.R * 1.006, pal, size, at, (1, tall), 12, 40, tone),
                self.dome(s, self.R * 1.013, pal, size * pupil, at, (slit, tall), 4, 28, blk),
                self.dome(s, self.R * 1.021, M('EYE glint', 0xFFFFFF, 0.1, 0, 1.5), size * 0.26 * glint, (at[0] + size * 0.32, at[1] + size * 0.42 * tall), (1, 1.15), 3, 18),
                self.dome(s, self.R * 1.021, M('EYE glint', 0xFFFFFF, 0.1, 0, 1.5), size * 0.12 * glint, (at[0] - size * 0.36, at[1] - size * 0.42 * tall), (1, 1), 2, 12)], c0)
        return out

    def shut(self, m, lash=None):
        """Closed lids: a cover over each opening, with a crease where they meet."""
        out, line_ = [], lash or M('lash', INK, 0.6)
        for s in (-1, 1):
            c, q = self.frame(s)
            r = self.R + self.thick * 0.72
            n, vs = 16, []
            top = min(self.t, self.lid * self.t + abs(self.mood) * self.a)
            for i in range(n + 1):
                for j in range(n + 1):
                    x, y = 2 * j / n - 1, 2 * i / n - 1
                    # Square to disc
                    dx, dy = x * math.sqrt(1 - y * y / 2), y * math.sqrt(1 - x * x / 2)
                    u = dx * self.a * 1.1
                    h = dy * (self.t if dy > 0 else self.b) * 1.1
                    h = min(h, self.lid * self.t + self.mood * u + 0.1 * self.R)
                    h += self.slant * u
                    vs.append(c + q @ V((u * s, h, -math.sqrt(max(r * r - u * u - h * h, 0)))))
            k = n + 1
            o = mk(vs, [(i * k + j, i * k + j + 1, (i + 1) * k + j + 1, (i + 1) * k + j) for i in range(n) for j in range(n)], m)
            fix_open(o); o.data.shade_smooth()
            out.append(o)
            arc = []
            for j in range(9):
                u = (j / 4 - 1) * self.a * 0.98
                h = -self.b * 0.5 * math.sqrt(max(0, 1 - (u / self.a) ** 2)) + self.slant * u
                arc.append(c + q @ (V((u * s, h, -math.sqrt(max(r * r - u * u - h * h, 0))))))
            out.append(tube(arc, [0.003] + [self.R * 0.05] * 7 + [0.003], line_, 6, 2))
        return out

    def lashes(self, r=0.09, flick=0.35, m=None):
        """A heavy upper lash line with a flick at the outer end."""
        out = []
        for s in (-1, 1):
            c, q = self.frame(s)
            R, pts_ = self.R + self.thick * 0.9, []
            for a in (2.9, 2.5, 2.0, 1.5, 1.0, 0.55, 0.2):
                u, h = math.cos(a) * self.a * 1.03, math.sin(a) * self.t * 1.03
                h = min(h, self.lid * self.t + self.mood * u + 0.004) + self.slant * u
                pts_.append(c + q @ V((u * s, h, -math.sqrt(max(R * R - u * u - h * h, 0)))))
            u, h = self.a * (1.03 + flick), self.t * (0.2 + flick * 1.1) + self.slant * self.a
            pts_.append(c + q @ V((u * s, h, -math.sqrt(max(R * R - self.a ** 2 - h * h, 0)) + 0.1 * self.R)))
            k = self.R * r
            out.append(tube(pts_, [k * 0.3, k * 0.7, k, k * 1.1, k * 1.15, k * 1.1, k, 0.002], m or M('lash', INK, 0.6), 8, 4))
        return out


def brows(clay, pts_, r, m, lift=0.004, flat=0.75):
    """Eyebrows through (x, y) points on the right side, mirrored."""
    rig('brows', [line(clay, [(x * s, y) for x, y in pts_], r, m, lift, flat, 5) for s in (-1, 1)])


# ---- mouths ----------------------------------------------------------------

def mouths(clay, w, y, bend, ink=0x3A1A1E, r=0.009, drop=0.09, teeth=0.26, wide=0.92, tongue=0xE8606F, lift=0.0, dimple=True, ow=None):
    """A closed smile, an open laugh and a startled O, for a mouth 2w wide at height y."""
    ln = M(f'mouth {ink:06X}', ink, 0.7)
    maw, red = M('maw', 0x4A0E1A, 0.55), M('tongue', tongue, 0.35)
    top = lambda u: y + bend * abs(u) ** 1.8
    ks = np.linspace(-1, 1, 15)
    calm = [line(clay, [(w * k, top(k)) for k in ks], [r * (0.35 + 0.75 * (1 - abs(k) ** 3)) for k in ks], ln, lift, 0.7, 3)]
    if dimple:
        calm += [line(clay, [(w * s * 0.965, top(1) - 0.012), (w * s * 1.02, top(1) + 0.004), (w * s * 0.995, top(1) + 0.02)], [r * 0.35, r * 0.85, r * 0.3], ln, lift, 0.7, 3) for s in (-1, 1)]
    rig('calm', calm)
    W = w * wide
    tp = lambda u: y + bend * abs(u * wide) ** 1.8 + 0.004
    bt = lambda u: tp(u) - drop * max(0, 1 - abs(u) ** 2.6) ** 0.62
    laugh = [sheet(clay, W, tp, bt, maw, lift + 0.003, 22, 8),
             sheet(clay, W * 0.62, lambda u: bt(u * 0.62) + drop * (0.16 + 0.24 * (1 - u * u)), lambda u: bt(u * 0.62) + drop * 0.05, red, lift + 0.0065, 14, 4)]
    if teeth:
        laugh.append(sheet(clay, W * 0.88, lambda u: tp(u * 0.88) - 0.001, lambda u: tp(u * 0.88) - 0.002 - drop * teeth * (1 - abs(u) ** 5), M('tooth', 0xFFFBF2, 0.2), lift + 0.0065, 18, 2))
    edge = [(W * k, tp(k)) for k in ks] + [(W * k, bt(k)) for k in ks[::-1][1:]]
    laugh.append(line(clay, edge, r * 0.75, ln, lift + 0.002, 0.8, 2))
    rig('happy', laugh)
    rx, ry = ow or (min(w * 0.4, 0.05), min(w * 0.52, 0.064))
    c = y - ry * 0.4
    el = lambda k: (lambda u: c + k * math.sqrt(max(0, 1 - u * u)))
    ring_ = [(rx * math.cos(a), c + ry * math.sin(a)) for a in [TAU * k / 18 for k in range(19)]]
    rig('ow', [sheet(clay, rx, el(ry), el(-ry), maw, lift + 0.003, 16, 8), line(clay, ring_, r * 0.8, ln, lift + 0.002, 0.8, 2),
               sheet(clay, rx * 0.66, lambda u: c - ry * 0.3, lambda u: c - ry * 0.82 * math.sqrt(max(0, 1 - 0.45 * u * u)), red, lift + 0.0065, 10, 3)])


def fang(clay, x, y, l=0.04, r=0.013, m=None):
    p = front(clay, [(x, y)], 0.0)[0]
    a = V(tuple(map(float, p)))
    return tube([a + V((0, 0.006, 0.004)), a + V((0, -l * 0.5, -0.004)), a + V((0, -l, 0.002))], [r, r * 0.72, 0.001], m or M('tooth', 0xFFFBF2, 0.2), 10, 3)


# ---- arms and hands --------------------------------------------------------

def sleeve(m, k=1.0, fat=1.0, folds=True):
    """Upper arm and forearm, with folds gathered at the elbow."""
    u = Clay().add(limb([(0, 0, 0.0), (0, 0.004, -0.1), (0, 0, -0.21)], [0.08 * fat, 0.07 * fat, 0.066 * fat]), 0.02)
    f = Clay().add(limb([(0, 0, 0), (0, 0, -0.08), (0, 0, -0.15)], [0.066 * fat, 0.064 * fat, 0.056 * fat]), 0.02)
    if folds:
        for z, d in ((-0.165, 0.004), (-0.19, 0.007), (-0.215, 0.006)):
            u.add(ring((0, 0, z), 0.060 * fat, 0.011 + d * 0.3, rot(90, 0, 0)), 0.012)
        for z in (-0.012, -0.036):
            f.add(ring((0, 0, z), 0.058 * fat, 0.013, rot(90, 0, 0)), 0.012)
    a, b = u.mesh(m, 0.008, 700), f.mesh(m, 0.008, 520)
    for o in (a, b):
        shade(o, lambda x, y, z: np.full(len(x), k, np.float32))
    return a, b


def fist(m, fingers=4, size=1.0, tris=1500, claws=None, vox=0.0045):
    """A right hand closed round a wheel: back of the hand outwards, thumb over the top."""
    k = size
    c = Clay().add(limb([(0, 0, -0.14), (0, 0, -0.18)], [0.040 * k, 0.046 * k]), 0.02)
    c.add(ball((0.006 * k, 0.002, -0.218), (0.043 * k, 0.062 * k, 0.050 * k)), 0.03)
    out = []
    h = 0.112 * k / fingers
    for i in range(fingers):
        y = (0.041 - 0.112 * (i + 0.12) / fingers) * k
        r = h * (0.62 if i < fingers - 1 else 0.54)
        z = -0.262 - (0.010 if 0 < i < fingers - 1 else 0.0)
        c.add(limb([(0.030 * k, y, -0.225), (0.034 * k, y, z - 0.004), (0.004 * k, y - 0.001, z - 0.030 * k), (-0.034 * k, y - 0.002, z - 0.014 * k), (-0.040 * k, y - 0.002, z + 0.020 * k)], [r * 0.9, r * 1.06, r, r * 0.95, r * 0.85], sub=3), 0.006)
        if claws:
            out.append(tube([(-0.034 * k, y, z - 0.020 * k), (-0.056 * k, y, z - 0.012 * k), (-0.064 * k, y - 0.002, z + 0.012 * k)], [r * 0.55, r * 0.42, 0.001], claws, 8, 3))
    c.add(limb([(-0.012 * k, 0.030 * k, -0.185), (-0.034 * k, 0.062 * k, -0.222), (-0.044 * k, 0.056 * k, -0.262), (-0.040 * k, 0.040 * k, -0.292)], [0.024 * k, 0.024 * k, 0.021 * k, 0.017 * k], sub=3), 0.012)
    return [c.mesh(m, vox, tris)] + out, c


def hands(name, fore, parts):
    """The right hand, and its mirror image for the left."""
    left = [copy(o) for o in fore + parts]
    for o in left:
        mirror(o)
    group(f'{name}.hand', fore + parts)
    group(f'{name}.hand_l', left)


def mirror(o):
    o.data.transform(Matrix.Diagonal((-1, 1, 1, 1)))
    bm = bmesh.new(); bm.from_mesh(o.data)
    bmesh.ops.reverse_faces(bm, faces=bm.faces)
    bm.to_mesh(o.data); bm.free()
    a = o.data.attributes.get('Nrm')
    if a:
        n = np.empty(len(a.data) * 3, np.float32); a.data.foreach_get('vector', n); n[0::3] *= -1
        a.data.foreach_set('vector', n)
    return o


def cuff(m, z=-0.142, R=0.054, r=0.012, wide=1.9):
    return ring_mesh((0, 0, z), R, r, m, rot(90, 0, 0), wide)


def ring_mesh(c, R, r, m, q=None, tall=1.0, seg=28, sides_=10):
    return torus(c, R, r, m, q, seg, sides_, tall)


def gloves(name, glove, k=0.95, fingers=4, size=1.0, band=None, sleeve_=None, fat=1.0, claws=None):
    """Sleeves in the suit's cloth and gloves with a strap at the wrist."""
    s = sleeve_ or suit()
    a, b = sleeve(s, k, fat)
    group(f'{name}.arm', [a])
    g = M(f'CLOTH {name} glove', glove, 0.6)
    f, clay = fist(g, fingers, size)
    hands(name, [b], f + [cuff(band or piping(), -0.146, 0.052 * fat, 0.013, 1.8), cuff(g, -0.170, 0.047 * size, 0.008, 1.4)])


def throat(y0, z0=-0.02, rise=0.0, fall=2.2):
    """A paler underside: below y0 at the front, falling away towards the back of the neck."""
    return flip(lambda x, y, z: y - (y0 + rise * step(0.05, 0.22, x) - fall * np.clip(z - z0, 0, 1)))


def bare(name, m, fingers=4, size=1.0, band=None, fat=0.92, claws=None, palm=None, sleeve_=None):
    """Bare hands with a wristband in the kart's trim colour. The arms are bare too, unless sleeve_ names
    a (cloth, brightness)."""
    a, b = sleeve(*sleeve_, 1.0) if sleeve_ else sleeve(m, 1.0, fat, folds=False)
    fat = 1.0 if sleeve_ else fat
    group(f'{name}.arm', [a])
    f, clay = fist(palm or m, fingers, size, claws=claws)
    hands(name, [b], f + [cuff(band or piping(), -0.140, 0.052 * fat, 0.011, 1.9)])


# ---- bodies ----------------------------------------------------------------

def trunk(wide=1.0, belly=1.0, neck=0.082, legs=True):
    """The clay of a seated body: neck at (0, 1, 0.14), hips in the seat."""
    c = Clay()
    c.add(ball((0, 0.58, 0.2), (0.205 * wide, 0.16, 0.185)), 0.05)
    c.add(ball((0, 0.70, 0.17), (0.192 * wide * belly, 0.17, 0.158 * belly)), 0.08)
    c.add(ball((0, 0.81, 0.16), (0.196 * wide, 0.115, 0.13)), 0.06)
    c.both(lambda s: ball((0.168 * s * wide, 0.862, 0.145), (0.074, 0.066, 0.076)), 0.05)
    c.add(limb([(0, 0.86, 0.155), (0, 0.935, 0.147)], [neck * 1.25, neck * 0.9]), 0.075)
    if legs:
        c.both(lambda s: limb([(0.1 * s, 0.55, 0.12), (0.165 * s, 0.6, -0.16), (0.14 * s, 0.45, -0.42)], [0.12, 0.098, 0.072]), 0.05)
    return c


def boots(m, sole=None, wide=1.0):
    s_ = sole or M('sole', 0xEDEDED, 0.7)
    return both(lambda s: [tube([(0.14 * s, 0.45, -0.40), (0.14 * s, 0.39, -0.45), (0.142 * s, 0.39, -0.60)], [0.078, 0.078, 0.062 * wide], m, 14, 4), box((0.142 * s, 0.342, -0.53), (0.066 * wide, 0.016, 0.135), s_, 0.014)])


def collar(m, R=0.105, h=0.05, y=0.948, r=0.017, gap=0.05, flare=0.02, lining=None):
    """A stand-up collar, open at the front."""
    vs, n, rows = [], 40, 5
    prof = [(R + 0.012, -h * 0.75), (R + 0.004, -h * 0.2), (R + flare * 0.5, h * 0.45), (R + flare, h), (R + flare - r * 0.5, h * 1.13), (R + flare - r, h), (R + flare * 0.5 - r, h * 0.4), (R - r + 0.004, -h * 0.75)]
    k = len(prof)
    a0 = math.asin(min(0.95, gap / R))
    for i in range(n + 1):
        a = -math.pi / 2 + a0 + (TAU - 2 * a0) * i / n
        dip = 1 - 0.35 * smooth(0.75, 0.0, min(i, n - i) / n * 6)
        for rr, y_ in prof:
            vs.append((rr * math.cos(a), y + (y_ * dip if y_ > 0 else y_), 0.148 + rr * math.sin(a) * 0.97))
    fs = [(i * k + j, i * k + (j + 1) % k, (i + 1) * k + (j + 1) % k, (i + 1) * k + j) for i in range(n) for j in range(k)]
    fs += [tuple(range(k)), tuple(reversed([n * k + j for j in range(k)]))]
    return angle_shade(fix(mk(vs, fs, m)), 60)


def badge(clay, x, y, r, m, m2=None):
    """A round patch on the chest with a stitched edge."""
    p = front(clay, [(x + r * i / 5 * math.cos(TAU * j / 24), y + r * i / 5 * math.sin(TAU * j / 24)) for i in range(6) for j in range(24)], 0.004)
    fs = [(i * 24 + j, i * 24 + (j + 1) % 24, (i + 1) * 24 + (j + 1) % 24, (i + 1) * 24 + j) for i in range(5) for j in range(24)]
    o = mk([tuple(map(float, q)) for q in p], fs, m)
    fix_open(o)
    return [o, line(clay, [(x + r * math.cos(TAU * j / 16), y + r * math.sin(TAU * j / 16)) for j in range(17)], 0.005, m2 or m, 0.003, 0.9, 2)]


def zip_(clay, y0, y1, x=0.0, m=None):
    z = m or chrome()
    pts_ = [(x, y0 + (y1 - y0) * i / 6) for i in range(7)]
    p = front(clay, [pts_[0]], 0.004)[0]
    return [line(clay, pts_, 0.0065, z, 0.0, 0.8, 3), box(V(tuple(map(float, p))) + V((0, -0.018, -0.005)), (0.0075, 0.018, 0.004), z, 0.003)]


def seam(clay, path, m=None, r=0.0032):
    """Stitching along the surface."""
    return cord(clay, path, r, m or dark(), 0.0, 6, fine=5)
