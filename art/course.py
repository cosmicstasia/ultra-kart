"""Toolkit for whole courses modelled as one place: a road line, land sculpted as a solid,
walls, and everything standing on it, written out as one file the game drives on.

Everything is in game space: X right, Y up, -Z forward, metres. Arrays are numpy.
"""
import math, os, struct, subprocess, sys
import numpy as np
import openvdb
from lib import HERE

DS = 1.5
LAND, WAY, SOLID, PAINT = 0, 1, 2, 3        # kinds of mesh
RAIL, GAP, DECK, INDOOR, FLAT = 1, 2, 4, 8, 16     # what a stretch of road is like
UP = np.array([0., 1, 0])


def smooth(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def mix(a, b, t): return a + (b - a) * t


def smin(a, b, k):
    h = np.clip(0.5 + 0.5 * (b - a) / k, 0, 1)
    return b + (a - b) * h - k * h * (1 - h)


def smax(a, b, k): return -smin(-a, -b, k)


def norm(v): return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)


def rgb(h): return np.array([(h >> s) & 255 for s in (16, 8, 0)], np.float32) / 255


# ---- noise -----------------------------------------------------------------

def _hash(x, y, z, seed):
    h = (x.astype(np.uint32) * np.uint32(374761393)) ^ (y.astype(np.uint32) * np.uint32(668265263)) ^ (z.astype(np.uint32) * np.uint32(2147483647 - 1274126177)) ^ np.uint32(seed * 1013 + 7)
    h = (h ^ (h >> np.uint32(13))) * np.uint32(1274126177)
    h = (h ^ (h >> np.uint32(15))) * np.uint32(2246822519)
    return ((h ^ (h >> np.uint32(16))) & np.uint32(0xFFFF)).astype(np.float32) / 65535


def noise(x, y, z, seed=0):
    x, y, z = np.broadcast_arrays(*(np.asarray(v, np.float32) for v in (x, y, z)))
    i = [np.floor(v).astype(np.int64) for v in (x, y, z)]
    f = [v - k for v, k in zip((x, y, z), i)]
    f = [v * v * (3 - 2 * v) for v in f]
    out = 0
    for a in (0, 1):
        for b in (0, 1):
            for c in (0, 1):
                w = (f[0] if a else 1 - f[0]) * (f[1] if b else 1 - f[1]) * (f[2] if c else 1 - f[2])
                out = out + w * _hash(i[0] + a, i[1] + b, i[2] + c, seed)
    return out


def fbm(x, y, z, k=1.0, o=4, seed=0):
    s, a, t = 0, 0.5, 0
    for n in range(o):
        s = s + a * noise(np.asarray(x) * k, np.asarray(y) * k, np.asarray(z) * k, seed + n * 17)
        t += a
        a *= 0.5
        k *= 2.03
    return s / t


def poly_dist(x, z, poly):
    """Distance to the outline of a polygon, positive inside."""
    d = np.full(x.shape, 1e9, np.float32)
    ins = np.zeros(x.shape, bool)
    for (ax, az), (bx, bz) in zip(poly, poly[1:] + poly[:1]):
        ex, ez = bx - ax, bz - az
        t = np.clip(((x - ax) * ex + (z - az) * ez) / (ex * ex + ez * ez), 0, 1)
        d = np.minimum(d, np.hypot(x - ax - t * ex, z - az - t * ez))
        if az != bz:
            ins ^= ((az > z) != (bz > z)) & (x < (bx - ax) * (z - az) / (bz - az) + ax)
    return np.where(ins, d, -d)


# ---- the road line -----------------------------------------------------------

def blur(v, r):
    out = v.copy()
    for _ in range(2):
        out = sum(np.roll(out, k, 0) for k in range(-r, r + 1)) / (2 * r + 1)
    return out


class Line:
    """A closed road line through control points.

    Each: (x, z, y, half width, to the left wall, to the right wall, name or None).
    A name starts a section that lasts until the next one.
    """

    def __init__(self, ctl, steep=5.0):
        c = np.array([p[:6] for p in ctl], float)
        n = len(c)
        dense, seg = [], []
        for i in range(n):
            p = [c[(i + k) % n] for k in (-1, 0, 1, 2)]
            # Centripetal, so close points never make loops
            t = [0.0]
            for a, b in zip(p, p[1:]):
                t.append(t[-1] + max(np.hypot(*(b[:2] - a[:2])), 1e-3) ** 0.5)
            for u in np.linspace(t[1], t[2], 40, endpoint=False):
                L = lambda a, b, ta, tb: a + (b - a) * (u - ta) / (tb - ta)
                a1, a2, a3 = L(p[0], p[1], t[0], t[1]), L(p[1], p[2], t[1], t[2]), L(p[2], p[3], t[2], t[3])
                b1, b2 = L(a1, a2, t[0], t[2]), L(a2, a3, t[1], t[3])
                q = L(b1, b2, t[1], t[2])
                f = (u - t[1]) / (t[2] - t[1])
                # Widths ease from one to the next without overshooting
                q[3:] = p[1][3:] + (p[2][3:] - p[1][3:]) * smooth(0, 1, f)
                dense.append(q)
                seg.append(i + f)
        dense, seg = np.array(dense), np.array(seg)
        step = np.hypot(*(np.roll(dense, -1, 0) - dense)[:, :2].T)
        cum = np.concatenate([[0], np.cumsum(step)])
        self.len = cum[-1]
        self.n = round(self.len / DS)
        self.ds = self.len / self.n
        s = np.arange(self.n) * self.ds
        loop = np.concatenate([dense, dense[:1]])
        v = np.stack([np.interp(s, cum, loop[:, k]) for k in range(6)], 1)
        self.at = np.interp(np.arange(n), np.append(seg, n), cum)     # where each control point lies
        self.pos = np.stack([v[:, 0], blur(v[:, 2], 5), v[:, 1]], 1)
        self.hw, self.wl, self.wr = v[:, 3], v[:, 4], v[:, 5]
        t = (np.roll(self.pos, -1, 0) - np.roll(self.pos, 1, 0)) * [1, 0, 1]
        self.tan = norm(t)
        self.right = np.stack([-self.tan[:, 2], np.zeros(self.n), self.tan[:, 0]], 1)
        self.curv = blur(np.sum((np.roll(self.tan, -1, 0) - np.roll(self.tan, 1, 0)) * self.right, 1) / (2 * self.ds), 3)
        self.bank = blur(np.clip(-self.curv * steep, -0.24, 0.24), 5)
        self.grade = (np.roll(self.pos[:, 1], -1) - self.pos[:, 1]) / self.ds
        self.line = blur(np.clip(self.curv * 40, -1, 1) * self.hw * 0.55, 8)
        self.flags = np.full(self.n, RAIL, int)
        self.day = np.ones(self.n)
        self.s = s
        # Named sections: (from, to) in metres
        names = [(self.at[i], p[6]) for i, p in enumerate(ctl) if len(p) > 6 and p[6]]
        self.sec = {}
        for (a, nm), (b, _) in zip(names, names[1:] + [(names[0][0] + self.len, '')]):
            self.sec[nm] = (a, b)

    def within(self, a, b):
        """Samples from a to b, in order, where b may lie past the end of the lap."""
        return np.arange(math.ceil(a / self.ds), math.floor(b / self.ds) + 1) % self.n

    def has(self, a, b):
        m = np.zeros(self.n, bool)
        m[self.within(a, b)] = True
        return m

    def frame(self, s):
        x = (s % self.len) / self.ds
        i = int(x) % self.n
        j, t = (i + 1) % self.n, x % 1
        g = lambda v: v[i] + (v[j] - v[i]) * t
        return g(self.pos), norm(g(self.tan)), norm(g(self.right)), g(self.bank), g(self.hw)

    def flatten(self, a, b, ease=18):
        """No banking from a to b."""
        for i in range(self.n):
            d = min((k for k in ((self.s[i] - a) % self.len,)), default=0)
            inside = d < (b - a)
            gap = 0 if inside else min((a - self.s[i]) % self.len, (self.s[i] - b) % self.len)
            k = smooth(0, ease, gap)
            self.bank[i] *= k
            self.line[i] *= k

    def nearest(self, x, z, among):
        """For each spot: the nearest of these samples, metres across and along from it."""
        x, z = np.asarray(x, np.float32), np.asarray(z, np.float32)
        shape = x.shape
        x, z = x.ravel(), z.ravel()
        among = np.asarray(among)
        px, pz = self.pos[among, 0].astype(np.float32), self.pos[among, 2].astype(np.float32)
        best = np.empty(len(x), int)
        for k in range(0, len(x), 60000):
            q = slice(k, k + 60000)
            best[q] = np.argmin((x[q, None] - px) ** 2 + (z[q, None] - pz) ** 2, 1)
        i = among[best]
        dx, dz = x - self.pos[i, 0], z - self.pos[i, 2]
        lat = dx * self.right[i, 0] + dz * self.right[i, 2]
        along = dx * self.tan[i, 0] + dz * self.tan[i, 2]
        return i.reshape(shape), lat.reshape(shape), along.reshape(shape)


# ---- land as a solid -----------------------------------------------------------

class Solid:
    """A block of space, negative inside the land."""

    def __init__(self, lo, hi, vox=1.0):
        self.lo, self.vox = np.array(lo, float), vox
        self.dim = np.round((np.array(hi) - lo) / vox).astype(int) + 1
        self.x, self.y, self.z = (np.float32(lo[k]) + np.arange(self.dim[k], dtype=np.float32) * vox for k in range(3))
        self.X, self.Z = np.meshgrid(self.x, self.z, indexing='ij')
        self.d = np.full(self.dim, 50, np.float32)

    def cube(self):
        return self.x[:, None, None], self.y[None, :, None], self.z[None, None, :]

    def roughen(self, f, reach=5.0):
        """Add f(x, y, z) to the distance near the surface."""
        i = np.nonzero(np.abs(self.d) < reach)
        self.d[i] += f(self.x[i[0]], self.y[i[1]], self.z[i[2]]).astype(np.float32)

    def road(self, line, among, prof, over=0.14, side=1.2, slope=1.1, head=None, fill=True, rough=0.0, open_=0.3, lid=None):
        """Hold up the road along these samples, and clear the air above it.

        prof(i, lat) is the height of the surface over the line. head(i, lat) is how high the ceiling
        is, for tunnels. lid: leave whatever is more than this far above.
        """
        i, lat, along = line.nearest(self.X, self.Z, among)
        wl, wr = line.wl[i], line.wr[i]
        out = np.maximum(np.maximum(lat - wr, -lat - wl), 0)
        # Ends are cut square
        ends = np.isin(i, [among[0], among[-1]]) & (np.abs(along) > 2.5)
        near = (out < 26) & ~ends
        cx, cz = np.nonzero(near)
        i, lat, along, out = (v[near] for v in (i, lat, along, out))
        on = np.clip(lat, -line.wl[i], line.wr[i])
        y = line.pos[i, 1] + line.grade[i] * along + on * line.bank[i] + prof(i, on)
        Y = self.y[None, :]
        col = self.d[cx, :, cz]
        # Well below the middle of the road, so that nothing shows through where it bends
        up = Y - (y - over - 0.6 * smooth(0.2, 2.2, np.minimum(lat + line.wl[i], line.wr[i] - lat)))[:, None]
        o = out[:, None]
        if fill:
            col = np.minimum(col, np.maximum(up + np.maximum(o - side, 0) * slope, o - 22) * 0.75)
        if head is None:
            # An open cutting, wider towards the top
            hole = np.maximum(-up, o - 0.4 - np.maximum(up, 0) * open_)
            if lid:
                hole = np.maximum(hole, up - lid)
        else:
            h = head(i, on)[:, None]
            half = ((line.wl[i] + line.wr[i]) / 2)[:, None]
            u = np.abs(lat + (line.wl[i] - line.wr[i]) / 2)[:, None]
            # The roof stays level where the road leans
            v = np.maximum(up - np.maximum(line.pos[i, 1] + line.grade[i] * along - y, 0)[:, None], 0) / h
            # A rounded vault that starts wider than the floor
            r = np.sqrt((u / (half + 2.2)) ** 2 + (v * 0.98) ** 2.6)
            hole = np.maximum(-up, (r - 1) * np.minimum(half, h))
            if rough:
                k = np.abs(hole) < 5
                a, b = np.nonzero(k)
                n = fbm(self.x[cx[a]], self.y[b] * 1.3, self.z[cz[a]], 0.13, 3, 5) - 0.5
                hole[a, b] += rough * n * 2 * smooth(1.6, 4.0, up[a, b])
        col = np.maximum(col, -hole)
        self.d[cx, :, cz] = col

    def light(self):
        """How much sky each spot sees, 0 to 1, for shading."""
        air = self.d > 0
        shut = np.maximum.accumulate((~air)[:, ::-1, :], 1)[:, ::-1, :]
        self.lit = np.clip(box3((air & ~shut).astype(np.float32), 5) * 1.35 + box3((air & ~shut).astype(np.float32), 2) * 0.75, 0, 1)
        return self.lit

    def sample(self, a, p):
        q = (p - self.lo) / self.vox
        q = np.clip(q, 0, self.dim - 1.001)
        i = q.astype(int)
        f = (q - i).astype(np.float32)
        out = 0
        for c in np.ndindex(2, 2, 2):
            w = np.prod(np.where(c, f, 1 - f), 1)
            out = out + w * a[i[:, 0] + c[0], i[:, 1] + c[1], i[:, 2] + c[2]]
        return out

    def skin(self, adaptivity=0.0):
        """The surface: corners, triangles and smooth normals."""
        g = openvdb.FloatGrid(50.0)
        g.copyFromArray(np.clip(self.d, -4, 4))
        g.transform = openvdb.createLinearTransform(voxelSize=1.0)
        p, tri, quad = g.convertToPolygons(isovalue=0.0, adaptivity=adaptivity)
        t = np.concatenate([tri, quad[:, [0, 1, 2]], quad[:, [0, 2, 3]]]).astype(np.int64)
        p = p * self.vox + self.lo
        e = 0.7
        n = np.stack([self.sample(self.d, p + np.eye(3)[k] * e) - self.sample(self.d, p - np.eye(3)[k] * e) for k in range(3)], 1)
        n = norm(n)
        # Face the open air
        fn = np.cross(p[t[:, 1]] - p[t[:, 0]], p[t[:, 2]] - p[t[:, 0]])
        flip = np.sum(fn * n[t[:, 0]], 1) < 0
        t[flip] = t[flip][:, ::-1]
        return p, t, n

    def top(self):
        """Height of the highest ground over each column, and the lowest ground with air above it."""
        solid = self.d < 0
        k = self.dim[1] - 1 - np.argmax(solid[:, ::-1, :], 1)
        k = np.where(solid.any(1), k, 0)
        a = np.take_along_axis(self.d, k[:, None, :], 1)[:, 0]
        b = np.take_along_axis(self.d, np.minimum(k + 1, self.dim[1] - 1)[:, None, :], 1)[:, 0]
        return self.y[k] + self.vox * np.clip(a / np.minimum(a - b, -1e-3), 0, 1)


def whole(t, n, least):
    """Drop loose pieces of a mesh with fewer triangles than this."""
    root = np.arange(n)
    while True:
        low = root[t].min(1)
        new = root.copy()
        for k in range(3):
            np.minimum.at(new, t[:, k], low)
        new = new[new]
        if (new == root).all():
            break
        root = new
    size = np.bincount(root[t[:, 0]], minlength=n)
    return t[size[root[t[:, 0]]] >= least]


def box3(a, r):
    for ax in range(3):
        n = a.shape[ax]
        pad = [(0, 0)] * 3
        pad[ax] = (r + 1, r)
        c = np.cumsum(np.pad(a, pad, 'edge'), ax, dtype=np.float64)
        hi = np.take(c, np.arange(n) + 2 * r + 1, ax)
        lo = np.take(c, np.arange(n), ax)
        a = ((hi - lo) / (2 * r + 1)).astype(np.float32)
    return a


# ---- meshes -------------------------------------------------------------------

class Mesh:
    def __init__(self):
        self.p, self.n, self.c, self.u, self.t, self.k = [], [], [], [], [], 0

    def add(self, p, n, c, u, t):
        self.p.append(np.asarray(p, np.float32).reshape(-1, 3))
        m = len(self.p[-1])
        self.n.append(np.broadcast_to(np.asarray(n, np.float32), (m, 3)))
        self.c.append(np.broadcast_to(np.asarray(c, np.float32), (m, 4)))
        self.u.append(np.broadcast_to(np.asarray(u, np.float32), (m, 2)))
        self.t.append(np.asarray(t, np.int64).reshape(-1, 3) + self.k)
        self.k += m

    def all(self):
        return [np.concatenate(v) for v in (self.p, self.n, self.c, self.u, self.t)]

    # Solid things: colours are 0xRRGGBB, u holds roughness 0..1 and a finish code

    def face(self, pts, col, rough=0.8, code=0, n=None, shade=None):
        """A flat polygon, wound anticlockwise from the front."""
        p = np.asarray(pts, float)
        if n is None:
            n = norm(sum(np.cross(p[i] - p[0], p[i + 1] - p[0]) for i in range(1, len(p) - 1)))
        c = np.ones((len(p), 4))
        c[:, :3] = rgb(col) if isinstance(col, int) else col
        if shade is not None:
            c[:, :3] *= np.asarray(shade)[:, None]
        self.add(p, n, c, (rough, code), [(0, i, i + 1) for i in range(1, len(p) - 1)])

    def box(self, c, h, col, x=(1, 0, 0), z=(0, 0, 1), rough=0.8, code=0, foot=1.0, skip=()):
        """A block: centre, half sizes, and which ways its x and z point. foot darkens its lower edge."""
        c, x, z = np.asarray(c, float), norm(np.asarray(x, float)), norm(np.asarray(z, float))
        y = np.cross(z, x)
        ax = (x * h[0], y * h[1], z * h[2])
        for k in range(3):
            for s in (-1, 1):
                if (k, s) in skip:
                    continue
                a, b = ax[(k + 1) % 3], ax[(k + 2) % 3]
                q = [c + s * ax[k] + i * a + j * b for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
                if s < 0:
                    q.reverse()
                sh = [1.0 if v[1] > c[1] else foot for v in q]
                self.face(q, col, rough, code, shade=sh)

    def sweep(self, line, idx, prof, col, side=1, base=None, rough=0.8, code=0, closed=False, ends=True, uv=None):
        """Run a cross-section [(across, up)] along these samples. base(i) gives where (0, 0) lies: (lat, y).

        `across` counts outwards from the road. Every edge is crisp. col is one colour or one an edge.
        """
        idx = np.asarray(idx)
        if len(idx) < 2:
            return
        lat, y = base
        o = line.pos[idx] * [1, 0, 1] + line.right[idx] * (side * lat[idx])[:, None] + np.outer(y[idx], UP)
        r = line.right[idx] * side
        q = [o + r * a + UP * b for a, b in prof]
        m = len(prof)
        cols = [col] * m if isinstance(col, int) else col
        for k in range(m if closed else m - 1):
            a, b = q[k], q[(k + 1) % m]
            da, db = np.subtract(prof[(k + 1) % m], prof[k])
            n = norm(r * -db + UP * da) * 1.0
            # Normals point away from the inside, which lies to the right of the way round
            p = np.stack([a, b], 1).reshape(-1, 3)
            c = np.ones((len(p), 4))
            c[:, :3] = rgb(cols[k])
            i = np.arange(len(idx) - 1) * 2
            t = np.concatenate([np.stack([i, i + 1, i + 2], 1), np.stack([i + 1, i + 3, i + 2], 1)])
            fn = np.cross(p[t[0, 1]] - p[t[0, 0]], p[t[0, 2]] - p[t[0, 0]])
            if fn @ n[0] < 0:
                t = t[:, ::-1]
            self.add(p, np.repeat(n, 2, 0), c, (rough, code), t)
        if ends and closed:
            for e, s in ((0, -1), (-1, 1)):
                p = [v[e] for v in q]
                nn = line.tan[idx[e]] * s
                area = sum(np.cross(p[i] - p[0], p[i + 1] - p[0]) for i in range(1, len(p) - 1))
                self.face(p if area @ nn > 0 else p[::-1], cols[0], rough, code)


def turned(d):
    """The turn about Y that points a model's front (-Z) along d."""
    return math.atan2(-d[0], -d[2])


# ---- the file -------------------------------------------------------------------

class Course:
    def __init__(self, name, line):
        self.name, self.line = name, line
        self.meshes, self.walls, self.floors, self.props, self.marks = [], [], [], [], []
        self.taken = []

    def wall(self, pts, y0, y1, closed=False):
        """Something solid seen from above: a run of points, and how low and high it stands."""
        pts = [np.asarray(p, float) for p in pts]
        n = len(pts)
        lo = np.broadcast_to(y0, n)
        hi = np.broadcast_to(y1, n)
        for i in range(n if closed else n - 1):
            j = (i + 1) % n
            a, b = pts[i], pts[j]
            self.walls.append((a[0], a[-1], b[0], b[-1], min(lo[i], lo[j]), max(hi[i], hi[j])))

    def edge(self, idx, side, high=6.0, low=2.0, inset=0.0):
        """A wall along the side of the road."""
        L = self.line
        w = (L.wr if side > 0 else L.wl) - inset
        p = L.pos[idx] + L.right[idx] * (side * w[idx])[:, None]
        y = L.pos[idx, 1] + L.bank[idx] * side * w[idx]
        self.wall(p, y - low, y + high)

    def floor(self, p, t, n, kind=0):
        """Somewhere to drive: 0 road, 1 soft ground, 2 sand that counts as road."""
        self.floors.append((np.asarray(p, np.float32), np.asarray(t, np.int64), np.asarray(n, np.float32), kind))

    def mesh(self, kind, m, tile=48.0, reach=None):
        """Split a mesh into tiles, so those out of sight are skipped."""
        p, n, c, u, t = m.all() if isinstance(m, Mesh) else m
        mid = p[t].mean(1)
        key = np.floor(mid[:, [0, 2]] / tile).astype(int)
        # Far from the road, where nothing is ever close, a few big tiles do
        cells, back = np.unique(key, axis=0, return_inverse=True)
        at = self.line.pos[::4][:, [0, 2]]
        far = np.array([np.hypot(*((c + 0.5) * tile - at).T).min() > 130 for c in cells])[back.reshape(-1)]
        key = np.where(far[:, None], np.floor(key / 5).astype(int) + 100000, key)
        _, which = np.unique(key, axis=0, return_inverse=True)
        which = which.reshape(-1)
        for k in range(which.max() + 1):
            q = t[which == k]
            used, idx = np.unique(q, return_inverse=True)
            self.meshes.append((kind, p[used], n[used], c[used], u[used], idx.reshape(-1)))

    def prop(self, name, p, yaw=0.0, scale=1.0, tilt=0.0, roll=0.0, move=0, args=(0, 0, 0, 0)):
        s = (scale,) * 3 if np.isscalar(scale) else scale
        self.props.append((name, tuple(map(float, p)), (yaw, tilt, roll), s, move, tuple(args)))

    def mark(self, kind, s, d=0.0, *more):
        self.marks.append((kind, s % self.line.len, d, *more))

    def fits(self, c, x, half, pad=0.0):
        """Whether an oblong of ground is still free. Takes it if so."""
        c, x = np.asarray(c, float)[[0, 2]], norm(np.asarray(x, float)[[0, 2]])
        z = np.array([-x[1], x[0]])
        me = (c, x, z, half[0] + pad, half[1] + pad)
        for o in self.taken:
            d = o[0] - c
            if d @ d > (sum(me[3:]) + sum(o[3:])) ** 2:
                continue
            apart = False
            for ax in (me[1], me[2], o[1], o[2]):
                ext = lambda b: b[3] * abs(b[1] @ ax) + b[4] * abs(b[2] @ ax)
                apart |= abs(d @ ax) > ext(me) + ext(o)
            if not apart:
                return False
        self.taken.append(me)
        return True

    def save(self, ground, corner, step, light):
        """ground and light: grids of the height of the land and how open it is, by x then z."""
        L, out = self.line, []
        w = lambda f, *v: out.append(struct.pack('<' + f, *v))
        w('4sIf', b'UKC2', L.n, L.ds)
        cols = [L.pos[:, 0], L.pos[:, 1], L.pos[:, 2], L.hw, L.wl, L.wr, L.bank, L.curv, L.line, L.day, L.flags]
        out.append(np.stack(cols, 1).astype('<f4').tobytes())
        w('I', len(self.marks))
        for kind, *v in self.marks:
            v = (list(v) + [0] * 7)[:7]
            w('B', len(kind)); out.append(kind.encode()); w('7f', *v)
        w('I', len(self.walls))
        out.append(np.array(self.walls, '<f4').tobytes())
        w('I', len(self.floors))
        for p, t, n, k in self.floors:
            out.append(pack_mesh(k, p, n, np.zeros((len(p), 4)), np.zeros((len(p), 2)), t))
        w('IIfff', *ground.shape, *corner, step)
        out.append(deltas(np.round(ground.T * 512)))
        out.append(np.round(np.clip(light.T, 0, 1) * 255).astype(np.uint8).tobytes())
        w('I', len(self.meshes))
        for m in self.meshes:
            out.append(pack_mesh(*m))
        w('I', len(self.props))
        for name, p, r, s, move, a in self.props:
            w('B', len(name)); out.append(name.encode())
            w('3f3f3fI4f', *p, *r, *s, move, *a)
        raw = b''.join(out)
        path = f'{HERE}/../assets/courses/{self.name}.ukc'
        os.makedirs(os.path.dirname(path), exist_ok=True)
        subprocess.run(['zstd', '-q', '-f', '-16' if len(sys.argv) and 'draft' in sys.argv else '-19', '-T0', '-o', path + '.new'], input=raw, check=True)
        os.replace(path + '.new', path)
        tris = sum(np.size(m[5]) for m in self.meshes) // 3
        print(f'{self.name}: lap {L.len:.0f} m, {len(self.meshes)} meshes, {tris} tris, {len(self.walls)} walls, {len(self.props)} props, {len(raw) / 1e6:.1f} MB, {os.path.getsize(path) / 1e6:.2f} MB packed')


def planes(v):
    v = v.astype(np.uint32)
    assert v.max(initial=0) < 1 << 24
    return b''.join(((v >> s) & 255).astype(np.uint8).tobytes() for s in (0, 8, 16))


def deltas(v):
    """Whole numbers as differences, folded so small ones of either sign are small."""
    v = np.asarray(v).ravel().astype(np.int64)
    d = np.diff(v, prepend=0)
    return planes(np.where(d < 0, -2 * d - 1, 2 * d))


def pack_mesh(kind, p, n, c, u, t):
    """Close triangles together, vertices in the order they are first used, everything as differences."""
    p, n, c, u, t = np.asarray(p, float), np.asarray(n, float), np.asarray(c, float), np.asarray(u, float), np.asarray(t, np.int64).reshape(-1, 3)
    q = np.round(p * 512).astype(np.int64)
    # Nothing thinner than the grid
    a, b, d = q[t[:, 0]], q[t[:, 1]], q[t[:, 2]]
    t = t[(a != b).any(1) & (b != d).any(1) & (a != d).any(1)]
    # Same place, same looks: same vertex
    n = norm(n)
    k = np.abs(n).sum(1, keepdims=True)
    o = n / np.maximum(k, 1e-9)
    f = np.where(o[:, 2:] < 0, (1 - np.abs(o[:, [1, 0]])) * np.where(o[:, :2] < 0, -1, 1), o[:, :2])
    rec = np.concatenate([q, np.round(u * 512), np.round(f * 2047), np.round(np.clip(c, 0, 1) * 255)], 1).astype(np.int64)
    rec, where = np.unique(rec, axis=0, return_inverse=True)
    t = where.reshape(-1)[t]
    mid = rec[t, :3].sum(1)
    mid = ((mid - mid.min(0)) // 3 // 512 // 2).astype(np.int64) if len(t) else mid
    key = np.zeros(len(t), np.int64)
    for bit in range(12):
        for ax in range(3):
            key |= ((mid[:, ax] >> bit) & 1) << (3 * bit + ax)
    t = t[np.argsort(key, kind='stable')]
    flat = t.reshape(-1)
    seen, first = np.unique(flat, return_index=True)
    order = seen[np.argsort(first)]
    new = np.zeros(len(rec), np.int64)
    new[order] = np.arange(len(order))
    flat, rec = new[flat], rec[order]
    top = np.maximum.accumulate(np.concatenate([[-1], flat[:-1]])) + 1 if len(flat) else flat
    out = [struct.pack('<III', kind, len(rec), len(flat))]
    out += [deltas(rec[:, k]) for k in range(7)]
    out += [rec[:, 7 + k].astype(np.uint8).tobytes() for k in range(4)]
    out.append(planes(top - flat))
    return b''.join(out)
