"""Sculpting for the racers: smooth forms that flow into one another, eyes that sit in sockets behind
eyelids, and colours that meet along clean lines.

A `Clay` is a stack of soft additions and cuts, held as a distance field, that is turned into a mesh
once everything is in place. Fields take an (n, 3) array of points in game space and give a distance.
"""
from lib import *
import numpy as np

A = lambda *a: np.array(a, np.float32)


def npq(q):
    return np.array([list(r) for r in q], np.float32) if q is not None else None


# ---- fields ----------------------------------------------------------------

def ball(c, r, q=None):
    """Ellipsoid; r is one radius or three."""
    c, r, q = A(*c), A(*((r, r, r) if isinstance(r, (int, float)) else r)), npq(q)
    def f(p):
        v = p - c
        if q is not None:
            v = v @ q
        a = np.linalg.norm(v / r, axis=1)
        b = np.linalg.norm(v / (r * r), axis=1)
        return a * (a - 1) / np.maximum(b, 1e-5)
    f.lo, f.hi = c - r.max(), c + r.max()
    return f


def block(c, h, bev, q=None):
    c, h, q = A(*c), A(*h), npq(q)
    def f(p):
        v = p - c
        if q is not None:
            v = v @ q
        d = np.abs(v) - (h - bev)
        return np.linalg.norm(np.maximum(d, 0), axis=1) + np.minimum(d.max(1), 0) - bev
    m = float(np.linalg.norm(h))
    f.lo, f.hi = c - m, c + m
    return f


def limb(pts, rad, flat=1.0, face=(0, 0, -1), sub=5):
    """A tapering tube through points. `flat` under 1 squashes it along `face`, like a lock of hair."""
    rad = [rad] * len(pts) if isinstance(rad, (int, float)) else rad
    s = spline([(*p, r) for p, r in zip(pts, rad)], sub if len(pts) > 2 else 1)
    P = np.array([p[:3] for p in s], np.float32)
    R = np.maximum(np.array([p[3] for p in s], np.float32), 0.001)
    face = A(*face)
    def f(p):
        best = np.full(len(p), 1e9, np.float32)
        for a, b, ra, rb in zip(P[:-1], P[1:], R[:-1], R[1:]):
            ab = b - a
            t = np.clip((p - a) @ ab / max(float(ab @ ab), 1e-9), 0, 1)
            v = p - a - t[:, None] * ab
            if flat < 1:
                n = face - ab * float(face @ ab) / max(float(ab @ ab), 1e-9)
                n /= max(float(np.linalg.norm(n)), 1e-6)
                v = v + (v @ n)[:, None] * n * (1 / flat - 1)
            d = np.linalg.norm(v, axis=1) - (ra + (rb - ra) * t)
            best = np.minimum(best, d * (flat if flat < 1 else 1) ** 0.5)
        return best
    f.lo, f.hi = P.min(0) - R.max(), P.max(0) + R.max()
    return f


def ring(c, R, r, q=None, tall=1.0, oval=1.0):
    """Ring lying flat, `tall` stretches it upwards and `oval` front to back."""
    c, q = A(*c), npq(q)
    def f(p):
        v = p - c
        if q is not None:
            v = v @ q
        a = np.hypot(v[:, 0], v[:, 2] / oval) - R
        return np.hypot(a, v[:, 1] / tall) - r
    m = R * max(1, oval) + r * max(1, tall)
    f.lo, f.hi = c - m, c + m
    return f


def slab(poly, th, bev, c=(0, 0, 0), q=None):
    """A rounded cut-out of a 2D outline (x, y), th thick along z."""
    c, q, V2 = A(*c), npq(q), np.array(poly, np.float32)
    def f(p):
        v = p - c
        if q is not None:
            v = v @ q
        d = np.full(len(v), 1e9, np.float32); ins = np.zeros(len(v), bool)
        for i in range(len(V2)):
            a, b = V2[i], V2[i - 1]
            e, w = b - a, v[:, :2] - a
            t = np.clip(w @ e / max(float(e @ e), 1e-9), 0, 1)
            d = np.minimum(d, np.linalg.norm(w - t[:, None] * e, axis=1))
            hit = ((a[1] > v[:, 1]) != (b[1] > v[:, 1]))
            with np.errstate(divide='ignore', invalid='ignore'):
                x = (b[0] - a[0]) * (v[:, 1] - a[1]) / (b[1] - a[1]) + a[0]
            ins ^= hit & (v[:, 0] < x)
        d = np.where(ins, -d, d) + bev
        z = np.abs(v[:, 2]) - th / 2 + bev
        return np.minimum(np.maximum(d, z), 0) + np.hypot(np.maximum(d, 0), np.maximum(z, 0)) - bev
    m = float(np.abs(V2).max()) * 1.5 + th
    f.lo, f.hi = c - m, c + m
    return f


def either(*fs):
    f = lambda p: np.minimum.reduce([g(p) for g in fs])
    f.lo, f.hi = np.minimum.reduce([g.lo for g in fs]), np.maximum.reduce([g.hi for g in fs])
    return f


def sides(make):
    """The same thing on the left and the right: make(-1), make(1)."""
    return either(make(-1), make(1))


def flip(f):
    """Turn an f(x, y, z) for the right side into a field for whichever side is nearer."""
    return lambda p: f(np.abs(p[:, 0]), p[:, 1], p[:, 2])


def on(f):
    return lambda p: f(p[:, 0], p[:, 1], p[:, 2])


def step(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


# ---- clay ------------------------------------------------------------------

class Clay:
    def __init__(self):
        self.ops = []
        self.lo, self.hi = A(9, 9, 9), A(-9, -9, -9)

    def add(self, f, k=0.04):
        """Lay on a form, blending over about k."""
        self.ops.append(('+', f, k))
        self.lo, self.hi = np.minimum(self.lo, f.lo), np.maximum(self.hi, f.hi)
        return self

    def cut(self, f, k=0.01):
        self.ops.append(('-', f, k))
        return self

    def both(self, make, k=0.04):
        return self.add(make(-1), k).add(make(1), k)

    def cuts(self, make, k=0.01):
        return self.cut(make(-1), k).cut(make(1), k)

    def warp(self, g):
        """Push the surface out by g(points)."""
        self.ops.append(('w', g, 0))
        return self

    def __call__(self, p):
        p = p.astype(np.float32)
        d = np.full(len(p), 1e3, np.float32)
        for op, f, k in self.ops:
            if op == 'w':
                d = d - f(p)
                continue
            # Only bother with the points this form can reach
            e = f(p)
            if op == '+':
                h = np.maximum(k - np.abs(d - e), 0) / max(k, 1e-6)
                d = np.minimum(d, e) - h * h * k * 0.25
            else:
                h = np.maximum(k - np.abs(d + e), 0) / max(k, 1e-6)
                d = np.maximum(d, -e) + h * h * k * 0.25
        return d

    def grad(self, p, e=0.0015):
        g = np.stack([self(p + A(*(e * (i == j) for j in range(3)))) - self(p - A(*(e * (i == j) for j in range(3)))) for i in range(3)], 1)
        return g / np.maximum(np.linalg.norm(g, axis=1, keepdims=True), 1e-9)

    def mesh(self, m, vox=0.008, tris=9000, keep=True):
        """Surface nets, pulled exactly onto the surface, then thinned to about `tris`."""
        lo, hi = self.lo - vox * 3, self.hi + vox * 3
        n = np.ceil((hi - lo) / vox).astype(int) + 1
        ax = [lo[i] + vox * np.arange(n[i], dtype=np.float32) for i in range(3)]
        # Coarse pass first, and only look closely where the surface can be
        D = np.empty(n, np.float32)
        X, Y, Z = np.meshgrid(*ax, indexing='ij')
        P = np.stack([X.ravel(), Y.ravel(), Z.ravel()], 1)
        d = np.empty(len(P), np.float32)
        for i in range(0, len(P), 400000):
            d[i:i + 400000] = self(P[i:i + 400000])
        D = d.reshape(n)
        IN = D < 0
        c = [IN[a:n[0] - 1 + a, b:n[1] - 1 + b, g:n[2] - 1 + g] for a in (0, 1) for b in (0, 1) for g in (0, 1)]
        s = sum(x.astype(np.int8) for x in c)
        act = (s > 0) & (s < 8)
        cell = np.argwhere(act)
        idx = np.full(act.shape, -1, np.int32); idx[act] = np.arange(len(cell))
        acc, cnt = np.zeros((len(cell), 3), np.float32), np.zeros(len(cell), np.float32)
        for a in range(3):
            o = [i for i in range(3) if i != a]
            for u in (0, 1):
                for w in (0, 1):
                    p0 = cell.copy(); p0[:, o[0]] += u; p0[:, o[1]] += w
                    p1 = p0.copy(); p1[:, a] += 1
                    d0, d1 = D[tuple(p0.T)], D[tuple(p1.T)]
                    x = (d0 < 0) != (d1 < 0)
                    t = np.where(x, d0 / np.where(x, d0 - d1, 1), 0)
                    q = p0.astype(np.float32); q[:, a] += t
                    acc += q * x[:, None]; cnt += x
        v = lo + vox * acc / cnt[:, None]
        fs = []
        for a in range(3):
            b, g = (a + 1) % 3, (a + 2) % 3
            sl0, sl1 = [slice(None)] * 3, [slice(None)] * 3
            sl0[a], sl1[a] = slice(0, -1), slice(1, None)
            x = np.argwhere(IN[tuple(sl0)] != IN[tuple(sl1)])
            x = x[(x[:, b] > 0) & (x[:, g] > 0)]
            inside = IN[tuple(x.T)]
            q = []
            for db, dg in ((1, 1), (0, 1), (0, 0), (1, 0)):
                y = x.copy(); y[:, b] -= db; y[:, g] -= dg
                q.append(idx[tuple(y.T)])
            q = np.stack(q, 1)
            q[~inside] = q[~inside][:, ::-1]
            fs.append(q)
        fs = np.concatenate(fs)
        for _ in range(3):
            d = self(v); g = self.grad(v)
            v = v - g * np.clip(d, -vox * 0.6, vox * 0.6)[:, None]
        o = mk([tuple(map(float, p)) for p in v], [tuple(map(int, f)) for f in fs], m)
        fix(o)
        n = sum(len(p.vertices) - 2 for p in o.data.polygons)
        if tris and n > tris:
            mod(o, 'DECIMATE', ratio=tris / n)
            bake(o)
        o.data.shade_smooth()
        if keep:
            self.true(o)
        return o

    def true(self, o):
        """Shade by the sculpture itself, not by its triangles."""
        p = pts(o)
        g = self.grad(p, 0.003)
        a = o.data.attributes.get('Nrm') or o.data.attributes.new('Nrm', 'FLOAT_VECTOR', 'POINT')
        a.data.foreach_set('vector', np.stack([g[:, 0], -g[:, 2], g[:, 1]], 1).astype(np.float32).ravel())


def pts(o):
    """An object's vertices in game space."""
    n = len(o.data.vertices)
    c = np.empty(n * 3, np.float32); o.data.vertices.foreach_get('co', c); c = c.reshape(-1, 3)
    return np.stack([c[:, 0], c[:, 2], -c[:, 1]], 1)


def dye(o, field, m, clay=None):
    """Give everything where field < 0 another material, splitting faces so that the edge is a clean curve."""
    me = o.data
    # Finer triangles along the line, so that it can bend
    for _ in range(2):
        bm = bmesh.new(); bm.from_mesh(me)
        p = pts(o); val = np.abs(field(p))
        es = [e for e in bm.edges if e.calc_length() > 0.016 and min(val[e.verts[0].index], val[e.verts[1].index]) < e.calc_length() * 0.8]
        if es:
            n0 = len(bm.verts)
            bmesh.ops.subdivide_edges(bm, edges=es, cuts=1)
            bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 3])
            bm.verts.ensure_lookup_table()
            if clay:
                new = [v for v in bm.verts if v.index >= n0 or v.index < 0]
                q = settle(clay, [tuple(Ci @ v.co) for v in new], 0, 3)
                for v, w in zip(new, q):
                    v.co = C @ V(tuple(map(float, w)))
            bm.to_mesh(me); me.shade_smooth()
        bm.free()
    bm = bmesh.new(); bm.from_mesh(me)
    p = pts(o)
    val = field(p)
    # Corners almost on the line are taken to be on it, so that no slivers are left
    es = [e for e in bm.edges]
    ix = np.array([(e.verts[0].index, e.verts[1].index) for e in es])
    a, b = val[ix[:, 0]], val[ix[:, 1]]
    x = np.nonzero((a < 0) != (b < 0))[0]
    if len(x):
        pa, pb = p[ix[x, 0]], p[ix[x, 1]]
        l, h, fa = np.zeros(len(x), np.float32), np.ones(len(x), np.float32), a[x] < 0
        for _ in range(12):
            mid = (l + h) / 2
            s = (field(pa + (pb - pa) * mid[:, None]) < 0) == fa
            l, h = np.where(s, mid, l), np.where(s, h, mid)
        new = set()
        for i, t in zip(x, np.clip((l + h) / 2, 0.02, 0.98)):
            e = es[i]
            _, v = bmesh.utils.edge_split(e, e.verts[0] if e.verts[0].index == ix[i, 0] else e.verts[1], float(t))
            new.add(v)
        for f in list({f for v in new for f in v.link_faces}):
            on_ = [v for v in f.verts if v in new]
            if len(on_) == 2 and not any(e.other_vert(on_[0]) == on_[1] for e in on_[0].link_edges):
                bmesh.utils.face_split(f, *on_)
        bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4])
    names = [k.name if k else '' for k in me.materials]
    if m.name not in names:
        me.materials.append(m); names.append(m.name)
    k = names.index(m.name)
    fl = list(bm.faces)
    c = np.array([tuple(Ci @ f.calc_center_median()) for f in fl], np.float32)
    for f, d in zip(fl, field(c)):
        if d < 0:
            f.material_index = k
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
    bm.to_mesh(me); bm.free()
    if clay:
        clay.true(o)
    return o


def shade(o, f):
    """Like tint, all at once: f(x, y, z) gives an (n,) brightness or an (n, 3) colour to multiply by."""
    p = pts(o)
    k = f(p[:, 0], p[:, 1], p[:, 2])
    k = np.repeat(k[:, None], 3, 1) if k.ndim == 1 else k
    a = o.data.attributes['Col']
    c = np.empty(len(p) * 4, np.float32); a.data.foreach_get('color', c); c = c.reshape(-1, 4)
    c[:, :3] *= k
    a.data.foreach_set('color', c.ravel())
    return o


def blend(a, b, t):
    """Mix colours a and b by an array."""
    return A(*a)[None] + (A(*b) - A(*a))[None] * t[:, None]


# ---- things laid on the surface --------------------------------------------

def settle(clay, p, lift=0.0, rounds=6):
    """Drop points onto the clay, `lift` above it."""
    p = np.array(p, np.float32).reshape(-1, 3)
    for _ in range(rounds):
        p = p - clay.grad(p) * (np.clip(clay(p), -0.05, 0.05) - lift)[:, None]
    return p


def cord(clay, path, r, m, lift=0.0, sides=8, sub=4, flat=1.0, fine=6):
    """A cord, seam or eyebrow that lies along the surface through the points of `path`."""
    rad = [r] * len(path) if isinstance(r, (int, float)) else r
    s = spline([(*p, k) for p, k in zip(path, rad)], fine)
    P = settle(clay, [p[:3] for p in s], lift)
    N = clay.grad(P)
    vs, n = [], len(P)
    R = [max(p[3], 0.0008) for p in s]
    # Rounded ends
    for i in range(n):
        t = P[min(i + 1, n - 1)] - P[max(i - 1, 0)]
        t = t / max(np.linalg.norm(t), 1e-6)
        u = N[i] - t * (N[i] @ t); u /= max(np.linalg.norm(u), 1e-6)
        w = np.cross(t, u)
        e = 0.45 if i in (0, n - 1) else 1
        for j in range(sides):
            a = TAU * j / sides
            vs.append(tuple(map(float, P[i] + (w * math.cos(a) + u * math.sin(a) * flat) * R[i] * e)))
    fs = [(i * sides + j, i * sides + (j + 1) % sides, (i + 1) * sides + (j + 1) % sides, (i + 1) * sides + j) for i in range(n - 1) for j in range(sides)]
    fs += [tuple(reversed(range(sides))), tuple((n - 1) * sides + j for j in range(sides))]
    o = fix(mk(vs, fs, m))
    return angle_shade(o, 70)


def decal(clay, grid, m, lift=0.003):
    """A thin skin over the surface; grid is rows of points."""
    R, K = len(grid), len(grid[0])
    p = settle(clay, [q for r in grid for q in r], lift)
    o = mk([tuple(map(float, q)) for q in p], [(i * K + j, i * K + j + 1, (i + 1) * K + j + 1, (i + 1) * K + j) for i in range(R - 1) for j in range(K - 1)], m)
    fix_open(o)
    return o


def fix_open(o):
    """Face an open sheet towards the front (-Z in the game)."""
    bm = bmesh.new(); bm.from_mesh(o.data)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    if sum((f.normal.y * f.calc_area() for f in bm.faces)) < 0:
        bmesh.ops.reverse_faces(bm, faces=bm.faces)
    bm.to_mesh(o.data); bm.free()
