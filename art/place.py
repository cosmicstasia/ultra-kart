"""What modelled courses are put together from: roads, tunnels, bridges, fences, towns and planting.

A course script makes a `Place` from its road line, shapes the land, then dresses it. Spans of road are
(from, to) in metres. `P.on('mill', 5, -10)` is the section called mill, starting 5 m late and ending 10 m early.
Weights choose between the four surfaces that the look in `src/places` gives the road (or the land).
"""
import contextlib, random, zlib
from course import *

GLOW = 200


# ---- shapes, as distances ---------------------------------------------------------

def d_ball(x, y, z, r): return np.sqrt(x * x + y * y + z * z) - r
def d_egg(x, y, z, r):
    k = np.sqrt((x / r[0]) ** 2 + (y / r[1]) ** 2 + (z / r[2]) ** 2)
    return (k - 1) * min(r)
def d_box(x, y, z, h, r=0.0):
    a, b, c = np.abs(x) - h[0] + r, np.abs(y) - h[1] + r, np.abs(z) - h[2] + r
    return np.sqrt(np.maximum(a, 0) ** 2 + np.maximum(b, 0) ** 2 + np.maximum(c, 0) ** 2) + np.minimum(np.maximum(np.maximum(a, b), c), 0) - r
def d_rod(x, y, z, a, b, ra, rb=None):
    """A rod from a to b with round ends, ra thick at a and rb at b."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    e = b - a
    t = np.clip(((x - a[0]) * e[0] + (y - a[1]) * e[1] + (z - a[2]) * e[2]) / (e @ e), 0, 1)
    return np.sqrt((x - a[0] - e[0] * t) ** 2 + (y - a[1] - e[1] * t) ** 2 + (z - a[2] - e[2] * t) ** 2) - (ra + ((ra if rb is None else rb) - ra) * t)
def d_path(x, y, z, pts, r, k=0.0):
    """A bent rod. r: one thickness, or one for each point."""
    r = [r] * len(pts) if np.isscalar(r) else r
    out = None
    for a, b, ra, rb in zip(pts, pts[1:], r, r[1:]):
        d = d_rod(x, y, z, a, b, ra, rb)
        out = d if out is None else smin(out, d, k) if k else np.minimum(out, d)
    return out
def d_ring(x, y, z, r, thick):
    """A ring lying flat."""
    return np.hypot(np.hypot(x, z) - r, y) - thick
def d_drum(x, y, z, r, h, e=0.0):
    a, b = np.hypot(x, z) - r + e, np.abs(y) - h + e
    return np.minimum(np.maximum(a, b), 0) + np.hypot(np.maximum(a, 0), np.maximum(b, 0)) - e
def d_cone(x, y, z, r0, r1, h):
    """From radius r0 at y = 0 to r1 at y = h."""
    r = r0 + (r1 - r0) * np.clip(y / h, 0, 1)
    k = h / math.hypot(h, r0 - r1)
    return np.maximum((np.hypot(x, z) - r) * k, np.maximum(-y, y - h))
def turn(x, z, a):
    """Coordinates seen from something turned by a."""
    c, s = math.cos(a), math.sin(a)
    return x * c - z * s, x * s + z * c


def tint(a, b, k=0.5):
    """A colour some of the way from a to b, as a number."""
    c = np.clip(rgb(a) * (1 - k) + rgb(b) * k, 0, 1)
    return sum(int(round(float(v) * 255)) << s for v, s in zip(c, (16, 8, 0)))


def sizes(packs):
    """Width, height and depth of every model in some packs, and how low each reaches."""
    out = {}
    for n in packs:
        b = zlib.decompress(open(f'{HERE}/../assets/models/{n}.ukm', 'rb').read())
        k = 4
        for _ in range(struct.unpack_from('<I', b)[0]):
            l = b[k]
            nm = b[k + 1:k + 1 + l].decode()
            k += 1 + l
            nv, ni = struct.unpack_from('<II', b, k + 12)
            k += 20
            p = np.frombuffer(b, np.dtype([('p', '<f4', 3), ('_', 'u1', 12)]), nv, k)['p']
            k += nv * 24 + ni * 4
            if not nm.endswith('.far'):
                out[nm] = (*(p.max(0) - p.min(0)), p.min(0)[1], np.abs(p[:, 0]).max(), np.abs(p[:, 2]).max())
    return out


class Place:
    def __init__(self, name, ctl, packs, seed=4, steep=5.0, zoom=1.0):
        ctl = [(k[0] * zoom, k[1] * zoom, *k[2:]) for k in ctl]
        self.L = L = Line(ctl, steep)
        self.S, self.n, self.len = L.sec, L.n, L.len
        self.all = np.arange(L.n)
        self.R = random.Random(seed)
        self.c = Course(name, L)
        self.m, self.cut, self.ink = Mesh(), Mesh(), Mesh()
        self.size = sizes(['common', 'machines', 'rocks'] + list(packs))
        self.shape, self.tunnels, self.gaps = [], [], []
        self.covered = np.zeros((L.n, 2), bool)
        self.g = None
        self.parts, self.sown = 0, []
        self.unseen = []        # spans where karts skim over whatever lies below, such as water
        self.sheer = None
        for k, (a, b) in self.S.items():
            print(f'  {k:10}{a:6.0f}{b:6.0f}  {L.pos[int(a / L.ds) % L.n].round()}')
        bad = self.tight()
        if bad:
            print('  TIGHT', bad)

    # ---- where -----------------------------------------------------------------

    def on(self, name, a=0.0, b=0.0):
        s = self.S[name]
        return s[0] + a, s[1] + b

    def run(self, span): return self.L.within(*span)

    def i(self, s): return int((s % self.len) / self.L.ds) % self.n

    def along(self, i, span, ease=14.0):
        """1 within the span, easing out over that many metres outside it."""
        a, b = span
        s = self.L.s[i]
        half = (b - a) / 2
        d = np.abs((s - (a + b) / 2 + self.len / 2) % self.len - self.len / 2) - half
        return smooth(ease, 0, d)

    def tight(self):
        """Places where the road bends harder than it is wide, or runs into itself."""
        L, out = self.L, []
        for i in range(0, self.n, 4):
            w = max(L.wl[i], L.wr[i])
            if abs(L.curv[i]) * (w + 1.5) > 1:
                out.append(f'bend {L.s[i]:.0f}')
            d = np.hypot(L.pos[:, 0] - L.pos[i, 0], L.pos[:, 2] - L.pos[i, 2])
            far = np.abs((L.s - L.s[i] + self.len / 2) % self.len - self.len / 2) > 45
            hit = far & (d < w + np.maximum(L.wl, L.wr) + 2) & (np.abs(L.pos[:, 1] - L.pos[i, 1]) < 9.2)
            if hit.any():
                out.append(f'meets {L.s[i]:.0f}/{L.s[np.nonzero(hit)[0][0]]:.0f}')
        return out[:14]

    def prof(self, i, lat):
        i, lat = np.asarray(i), np.asarray(lat, float)
        y = np.zeros(np.broadcast(i, lat).shape)
        for f in self.shape:
            y = y + f(i, lat)
        return y

    def spot(self, s, lat=0.0, up=0.0):
        """A place on the road, and the ways along and across it."""
        p, t, r, bank, _ = self.L.frame(s)
        i = self.i(s)
        on = np.clip(lat, -self.L.wl[i], self.L.wr[i])
        q = p + r * lat
        q[1] = p[1] + bank * on + float(self.prof(i, on)) + up
        return q, t, r

    def edge(self, s, side, off=0.0, up=0.0):
        """A place that far outside the wall of the road."""
        i = self.i(s)
        return self.spot(s, side * ((self.L.wr if side > 0 else self.L.wl)[i] + off), up)

    # ---- what the road does ------------------------------------------------------

    def flat(self, span): self.L.flatten(*span)

    def lift(self, up):
        """Raise the road's line itself, sample by sample."""
        L = self.L
        L.pos[:, 1] += up
        L.grade = (np.roll(L.pos[:, 1], -1) - L.pos[:, 1]) / L.ds

    def hump(self, span, high, ease=20.0): self.lift(high * self.along(self.all, span, ease))

    def camber(self, span, high, power=2.0, ease=16.0):
        """Curl the sides up (or down) by this much."""
        L = self.L
        self.shape.append(lambda i, lat: high * self.along(i, span, ease) * np.abs(lat / np.where(lat > 0, L.wr[i], L.wl[i])) ** power)

    def waves(self, span, high, every, ease=14.0):
        self.lift(high * self.along(self.all, span, ease) * (0.5 - 0.5 * np.cos((self.L.s - span[0]) * 2 * math.pi / every)))

    def deck(self, span): self.L.flags[self.run(span)] |= DECK

    def indoor(self, span, day=0.3, ease=20.0):
        L = self.L
        for i in self.run(span):
            L.flags[i] |= INDOOR
            d = min((L.s[i] - span[0]) % self.len, (span[1] - L.s[i]) % self.len)
            L.day[i] = min(L.day[i], mix(1, day, smooth(0, ease, d)))

    def tunnel(self, span, high=11.0, day=0.3, rough=2.0, ease=20.0):
        """Bored through the land. high: metres, or high(i, lat)."""
        self.tunnels.append((span, high if callable(high) else (lambda i, lat: np.full(np.shape(i), float(high))), rough))
        self.indoor(span, day, ease)

    def flight(self, a, b, hoops=((0.2, -4, 0.5), (0.4, 5, 1.6), (0.6, 0, 0.4), (0.8, -4, -0.8))):
        """No road from a to b, and a glider ramp before it."""
        L = self.L
        L.flags[self.run((a, b))] |= GAP
        L.flatten(a - 18, b + 26)
        self.gaps.append((a, b))
        self.c.mark('glide', a - 11, 0, b + 4)
        for u, d, y in hoops:
            self.c.mark('hoop', a + (b - a) * u, d, y)

    def jump(self, a, far):
        """No road for this many metres, and a ramp that clears them at speed."""
        self.L.flags[self.run((a, a + far))] |= GAP
        self.L.flatten(a - 14, a + far + 14)
        self.gaps.append((a, a + far))
        self.c.mark('jump', a - 10)

    # ---- marks -------------------------------------------------------------------

    def boxes(self, s, *lats):
        for d in lats:
            self.c.mark('box', s, d)

    def pads(self, *at):
        for s, d in at:
            self.c.mark('pad', s, d)

    def kick(self, s, d=0.0, half=2.6, far=8.5, high=1.6): self.c.mark('ramp', s, d, half, far, high)

    def machine(self, kind, s, d=0.0, every=4.0, phase=0.0, half=3.0): self.c.mark(kind, s, d, every, phase, half)

    def zone(self, kind, span, lat, v): self.c.mark(kind, span[0], lat[0], span[1], lat[1], v)

    def island(self, s, d, r):
        """Something round to steer about."""
        self.c.mark('island', s, d, r)
        self.post(self.spot(s, d)[0], r)

    def split(self, span, d, half):
        """A long divider with a lane each side."""
        L = self.L
        self.c.mark('split', span[0], d, span[1], half)
        i = self.run(span)
        for sd in (-1, 1):
            q = L.pos[i] + L.right[i] * (d + sd * half)
            self.c.wall(q, L.pos[i, 1] - 2, L.pos[i, 1] + 5)
        for j in (i[0], i[-1]):
            q = [L.pos[j] + L.right[j] * (d + sd * half) for sd in (-1, 1)]
            self.c.wall(q, L.pos[j, 1] - 2, L.pos[j, 1] + 5)

    def post(self, p, r, low=2.0, high=5.0, parts=16):
        self.c.wall([np.asarray(p) + r * np.array([math.cos(a), 0, math.sin(a)]) for a in np.linspace(0, 2 * math.pi, parts, endpoint=False)], p[1] - low, p[1] + high, closed=True)

    # ---- the land ------------------------------------------------------------------

    def land(self, lo, hi, height, k=0.85):
        """Start from ground of this height(x, z)."""
        self.g = g = Solid(lo, hi)
        self.height = height
        g.d = ((g.y[None, :, None] - height(g.X, g.Z)[:, None, :]) * k).astype(np.float32)
        print('  solid', g.dim)
        return g

    def settle(self, height, reach=60.0, flat=10.0, skip=(), low=0.0):
        """The same ground, but easing up or down to meet the road before it gets there. Use as the height for land()."""
        L = self.L
        among = np.ones(self.n, bool)
        among[(L.flags & (GAP | DECK)) > 0] = False
        for t in self.tunnels:
            among[self.run(t[0])] = False
        for a in skip:
            among[self.run(a)] = False
        k = self.all[among][::4]
        px, pz, py = L.pos[k, 0], L.pos[k, 2], L.pos[k, 1] - low
        w = np.maximum(L.wl[k], L.wr[k])

        def f(x, z):
            x, z = np.broadcast_arrays(np.asarray(x, float), np.asarray(z, float))
            y = np.array(height(x, z), float) * np.ones(x.shape)
            q = np.nonzero((x > px.min() - reach - 20) & (x < px.max() + reach + 20) & (z > pz.min() - reach - 20) & (z < pz.max() + reach + 20))
            X, Z = x[q], z[q]
            out = y[q]
            for a in range(0, len(X), 40000):
                s = slice(a, a + 40000)
                d = np.maximum(np.hypot(X[s, None] - px, Z[s, None] - pz) - w, 0.5)
                v = d ** -4
                on = (v * py).sum(1) / v.sum(1)
                e = smooth(reach, flat, d.min(1))
                out[s] = out[s] * (1 - e) + on * e
            y[q] = out
            return y
        return f

    def patch(self, x, z, half, yaw, high, w, ridge=0.0, every=2.0, step=2.0, sides=True, clear=2.0):
        """A field: a crop standing this high, squared off, laid over the land. ridge: height of ploughed rows."""
        L = self.L
        ca, sa = math.cos(yaw), math.sin(yaw)
        fine = min(step, every / 4) if ridge else step
        U = np.linspace(-half[0], half[0], max(2, round(2 * half[0] / fine) + 1))
        V = np.linspace(-half[1], half[1], max(2, round(2 * half[1] / (step * 1.5)) + 1))
        u, v = np.meshgrid(U, V, indexing='ij')
        X, Z = x + u * ca - v * sa, z + u * sa + v * ca
        i, lat, _ = L.nearest(X, Z, self.all)
        if (np.abs(lat) < np.where(lat > 0, L.wr[i], L.wl[i]) + clear).any() and (np.hypot(X - L.pos[i, 0], Z - L.pos[i, 2]) < np.maximum(L.wl[i], L.wr[i]) + clear).any():
            return False
        Y = np.vectorize(self.y)(X, Z)
        if Y.max() - Y.min() > 0.45 * (half[0] + half[1]) or Y.min() < 0.8 or not self.c.fits((x, 0, z), (ca, 0, sa), (half[0], half[1])):
            return False
        lay = Y + high + ridge * (0.5 + 0.5 * np.cos(u * 2 * math.pi / every)) + (0.16 * (noise(X * 0.6, 0, Z * 0.6, 3) - 0.5) if high > 0.3 else 0)
        P = np.stack([X, lay, Z], -1)
        N = norm(np.cross(np.gradient(P, axis=1), np.gradient(P, axis=0)))
        N = np.where(N[..., 1:2] < 0, -N, N)
        k = np.arange(u.size).reshape(u.shape)
        p, q, d, r = k[:-1, :-1].ravel(), k[1:, :-1].ravel(), k[:-1, 1:].ravel(), k[1:, 1:].ravel()
        T = np.concatenate([np.stack([p, d, q], 1), np.stack([q, d, r], 1)])
        w = np.array(w, float)
        ps, ns, ws, ts, c = [P.reshape(-1, 3)], [N.reshape(-1, 3)], [np.tile(w, (u.size, 1))], [T], u.size
        if sides:
            for e, o in ((P[0], (-ca, 0, -sa)), (P[-1], (ca, 0, sa)), (P[:, 0], (sa, 0, -ca)), (P[:, -1], (-sa, 0, ca))):
                m = len(e)
                foot = e - UP * (high + ridge + 0.8)
                q_ = np.concatenate([e, foot])
                a = np.arange(m - 1)
                t = np.concatenate([np.stack([a, a + 1, a + m], 1), np.stack([a + 1, a + m + 1, a + m], 1)])
                g = np.cross(q_[t[0][1]] - q_[t[0][0]], q_[t[0][2]] - q_[t[0][0]])
                if g @ np.array(o) < 0:
                    t = t[:, ::-1]
                ps.append(q_), ns.append(np.tile(np.array(o, float), (2 * m, 1))), ws.append(np.concatenate([np.tile(w, (m, 1)), np.tile(w * 0.5, (m, 1))])), ts.append(t + c)
                c += 2 * m
        self.sown.append((np.concatenate(ps), np.concatenate(ns), np.concatenate(ws), np.concatenate(ts)))
        self.c.taken.append((np.array([x, z]), np.array([ca, sa]), np.array([-sa, ca]), half[0], half[1]))
        return True

    def near(self, x, z, r):
        """Slices of the block within r of a spot."""
        g = self.g
        a = np.searchsorted(g.x, x - r), np.searchsorted(g.x, x + r)
        b = np.searchsorted(g.z, z - r), np.searchsorted(g.z, z + r)
        return slice(*a), slice(None), slice(*b)

    def add(self, at, reach, f, blend=2.0, rough=0.0, seed=9, yaw=0.0, cut=False):
        """Join a shape to the land, or cut it out. f(x, y, z) is its distance, seen from `at`."""
        g = self.g
        q = self.near(at[0], at[2], reach)
        x, z = turn(g.x[q[0]][:, None, None] - at[0], g.z[q[2]][None, None, :] - at[2], yaw)
        x, y, z = np.broadcast_arrays(x, g.y[None, :, None] - at[1], z)
        d = f(x, y, z).astype(np.float32)
        if rough:
            # Only cliffs are rough
            up = np.gradient(d, axis=1)
            k = np.nonzero((np.abs(d) < 5) & (up < 0.72))
            d[k] += (rough * strata(x[k] + at[0], y[k] + at[1], z[k] + at[2], seed) * smooth(0.72, 0.5, up[k])).astype(np.float32)
        old = g.d[q]
        if cut:
            g.d[q] = smax(old, -d, blend) if blend else np.maximum(old, -d)
        else:
            g.d[q] = smin(old, d, blend) if blend else np.minimum(old, d)

    def crag(self, at, r, top, flare=0.14, power=2.0, yaw=0.0, rough=1.0, blend=2.5, seed=9, foot=None):
        """A sheer-sided mass of rock. top: height, or top(x, z)."""
        foot = self.g.lo[1] if foot is None else foot

        def f(x, y, z):
            ang = np.arctan2(z[:, 0], x[:, 0])
            wob = 1 + 0.32 * (fbm(np.cos(ang) * 2 + at[0], 0, np.sin(ang) * 2, 0.9, 3, seed) - 0.5)
            e = (np.abs(x[:, 0] / r[0]) ** power + np.abs(z[:, 0] / r[1]) ** power) ** (1 / power) / wob
            side = (e - 1) * min(r)
            Y = y + 0.0
            t = top(x[:, 0] + at[0], z[:, 0] + at[1]) if callable(top) else np.full(e.shape, float(top))
            d = side[:, None, :] + (Y - foot - (np.mean(t) - foot) * 0.5) * flare
            return smax(d, (Y - t[:, None, :]) * 0.9, 3.0)
        self.add((at[0], 0, at[1]), max(r) * 1.35 + flare * 30 + 6, f, blend, rough, seed, yaw)

    def roads(self, side=1.2, slope=1.1, open_=0.3, over=0.14, cliffs=None, skip=(), bare=()):
        """Seat every stretch of road on the land and clear the air above it, lowest first.

        slope: how steeply the ground falls away, or slope(s) for each stretch (None: nothing is added under it). cliffs: roughness of what holds up the road.
        bare: bridges with something built round them, which are left alone otherwise.
        """
        L = self.L
        kind = np.zeros(self.n, int)
        kind[(L.flags & (GAP | DECK)) > 0] = -1
        for a in skip:
            kind[self.run(a)] = -1
        for k, t in enumerate(self.tunnels):
            i = self.run(t[0])
            kind[i[kind[i] >= 0]] = k + 1
        # Bridges are not held up by the land, but nothing may lie on them
        kind[((L.flags & DECK) > 0) & ((L.flags & (GAP | INDOOR)) == 0) & (kind < 0)] = -2
        for a in bare:
            kind[self.run(a)] = -2
        for a in skip:
            kind[self.run(a)] = -1
        cut = np.nonzero(kind != np.roll(kind, 1))[0]
        cut = list(cut) if len(cut) else [0]
        runs = []
        for a, b in zip(cut, cut[1:] + [cut[0] + self.n]):
            if kind[a] == -1:
                continue
            # In pieces, as the nearest road is found within one at a time
            m = max(1, round((b - a) / 90))
            for q in range(m):
                p0, p1 = a + (b - a) * q // m, a + (b - a) * (q + 1) // m
                i0 = p0 - (2 if kind[a] == 0 or q else 0)
                i1 = p1 + (2 if kind[a] == 0 or q < m - 1 else 0)
                runs.append((np.arange(i0, i1) % self.n, kind[a]))
        runs.sort(key=lambda r: L.pos[r[0], 1].mean() + (100 if r[1] > 0 else 0))
        for idx, k in runs:
            sl = slope(L.s[idx[len(idx) // 2]]) if callable(slope) else slope
            if k == -2:
                self.g.road(L, idx, self.prof, over=0.5, open_=0.5, fill=False)
            elif k:
                _, head, rough = self.tunnels[k - 1]
                self.g.road(L, idx, self.prof, over=0.7, side=side, slope=sl or 1, head=head, rough=rough, fill=sl is not None)
            else:
                self.g.road(L, idx, self.prof, over=over, side=side, slope=sl or 1, open_=open_(L.s[idx[len(idx) // 2]]) if callable(open_) else open_, fill=sl is not None)
        if cliffs:
            g = self.g
            i, lat, _ = L.nearest(g.X, g.Z, self.all[(L.flags & (GAP | DECK)) == 0])
            out = np.abs(lat) - np.where(lat > 0, L.wr[i], L.wl[i])
            k = np.nonzero((np.abs(g.d) < 6) & (out > 1.4)[:, None, :] & (np.abs(g.y[None, :, None] - L.pos[i, 1][:, None, :]) > 1.8))
            up = g.d[k[0], np.minimum(k[1] + 1, g.dim[1] - 1), k[2]] - g.d[k]
            q = up < 0.72
            k, up = tuple(v[q] for v in k), up[q]
            g.d[k] += (cliffs * strata(g.x[k[0]], g.y[k[1]], g.z[k[2]]) * smooth(1.4, 6, out[k[0], k[2]]) * smooth(0.72, 0.5, up)).astype(np.float32)
        # What holds up one road must not lie on another beside it
        for idx, k in runs:
            if k <= 0:
                self.g.road(L, idx, self.prof, over=0.5 if k else over, open_=0.1, fill=False, lid=9)
            else:                                                                    # nor one piece of a tunnel in the next
                _, head, rough = self.tunnels[k - 1]
                self.g.road(L, idx, self.prof, over=0.7, head=head, rough=rough, fill=False)

    def y(self, x, z):
        """Height of the land."""
        g = self.g
        if g is None:
            return -60.0
        if not hasattr(self, 'top'):
            self.top = g.top()
        if not (g.lo[0] <= x <= g.x[-1] and g.lo[2] <= z <= g.z[-1]):
            return float(self.far(np.array([[x]]), np.array([[z]]))[0, 0]) if hasattr(self, 'far') else g.lo[1]
        return self.top[int(np.clip(round(x - g.lo[0]), 0, g.dim[0] - 1)), int(np.clip(round(z - g.lo[2]), 0, g.dim[2] - 1))]

    def skin(self, weigh, adaptivity=0.03, base=None, least=600, ceiling=None, coarse=(55, 2.6, 130, 5.0)):
        """Turn the block into ground. weigh(p, n, shade) gives shares of the look's four land surfaces."""
        g = self.g
        light = g.light()
        p, t, n = g.skin(adaptivity)
        mid = p[t].mean(1)
        base = g.lo[1] + 0.6 if base is None else base
        top = g.y[-1] - 1 if ceiling is None else ceiling
        keep = (mid[:, 1] > base) & (mid[:, 1] < top)
        for k, v in ((0, g.x), (2, g.z)):
            keep &= (mid[:, k] > v[0] + 1) & (mid[:, k] < v[-1] - 1)
        t = whole(t[keep], len(p), least)
        used, t = np.unique(t, return_inverse=True)
        p, n, t = p[used], n[used], t.reshape(-1, 3)
        p, n, t = self.thin(p, n, t, *coarse)
        shade = np.clip(g.sample(light, p + n * 1.6), 0, 1)
        w = np.stack(np.broadcast_arrays(*weigh(p, n, shade)), 1)
        w = np.clip(w, 0, None)
        w = w / np.maximum(w.sum(1, keepdims=True), 1e-6) * mix(0.42, 1, shade)[:, None]
        self.c.mesh(LAND, (p, n, w, np.zeros((len(p), 2)), t))
        self.y(0, 0)
        print('  land', len(t), 'tris')

    def thin(self, p, n, t, near, a, off, b):
        """Merge corners that are far from the road: into cells a wide beyond near metres, and b beyond off."""
        L = self.L
        k = self.all[::6]
        d = np.empty(len(p))
        for q in range(0, len(p), 100000):
            v = p[q:q + 100000]
            d[q:q + 100000] = np.sqrt(((v[:, None, [0, 2]] - L.pos[None, k][:, :, [0, 2]]) ** 2).sum(2).min(1))
        cell = np.where(d > off, b, a)
        key = np.floor(p / cell[:, None]).astype(np.int64)
        code = (key[:, 0] + 4096) * 2 ** 40 + (key[:, 1] + 4096) * 2 ** 20 + (key[:, 2] + 4096) + np.where(d > off, 2 ** 60, 0)
        code = np.where(d > near, code, -1 - np.arange(len(p)))
        _, to = np.unique(code, return_inverse=True)
        to = to.reshape(-1)
        m = to.max() + 1
        c = np.bincount(to, minlength=m)[:, None]
        P = np.stack([np.bincount(to, p[:, j], m) for j in range(3)], 1) / c
        N = norm(np.stack([np.bincount(to, n[:, j], m) for j in range(3)], 1) + 1e-6)
        T = to[t]
        ok = (T[:, 0] != T[:, 1]) & (T[:, 1] != T[:, 2]) & (T[:, 0] != T[:, 2])
        T = T[ok]
        used, T = np.unique(T, return_inverse=True)
        return P[used], N[used], T.reshape(-1, 3)

    def wild(self, p, n, shade, grow=(-99, -98), steep=(0.86, 0.68), seed=2, bare=0.0):
        """The usual shares: soil, growth above a height, and rock where it is steep or dark."""
        v1 = fbm(p[:, 0], p[:, 1], p[:, 2], 0.05, 4, seed)
        v2 = fbm(p[:, 0], 0, p[:, 2], 0.13, 3, seed + 10)
        rock = np.maximum(smooth(steep[0], steep[1], n[:, 1] + (v2 - 0.5) * 0.12), smooth(0.35, 0.1, shade))
        grass = smooth(grow[0], grow[1], p[:, 1] + (v1 - 0.5) * 3) * smooth(0.25, 0.5, shade + (v2 - 0.5) * 0.3) * (1 - bare * smooth(0.45, 0.65, v1))
        return (1 - grass) * (1 - rock), grass * (1 - rock), rock, 0 * rock

    def lane(self, p, reach=3.0, soft=4.0):
        """How close ground is to the walls of the road, 1 right beside it."""
        L = self.L
        i, lat, _ = L.nearest(p[:, 0], p[:, 2], self.all[(L.flags & (GAP | DECK)) == 0])
        off = np.abs(lat) - np.where(lat > 0, L.wr[i], L.wl[i])
        return smooth(reach + soft, reach, off + (fbm(p[:, 0], 0, p[:, 2], 0.13, 3, 12) - 0.5) * 6) * (np.abs(p[:, 1] - L.pos[i, 1]) < 5)

    def hills(self, far, box, step=9.0, weigh=None, sink=4.0, under=-1e9, tile=260):
        """Ground that carries on to the horizon, as a plain sheet of height far(x, z)."""
        g = self.g
        self.far = far
        X, Z = np.meshgrid(np.arange(box[0], box[2], step), np.arange(box[1], box[3], step), indexing='ij')
        Y = far(X, Z)
        N = norm(np.stack([far(X - 3, Z) - far(X + 3, Z), np.full(X.shape, 6.0), far(X, Z - 3) - far(X, Z + 3)], -1))
        inside = (X > g.lo[0] + 3) & (X < g.x[-1] - 3) & (Z > g.lo[2] + 3) & (Z < g.z[-1] - 3)
        Y = np.where(inside, Y - sink, Y)
        p, n = np.stack([X, Y, Z], -1).reshape(-1, 3), N.reshape(-1, 3)
        w = np.stack(np.broadcast_arrays(*weigh(p, n, np.ones(len(p)))), 1)
        i = np.arange(X.size).reshape(X.shape)
        q = np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 4)
        ins = inside.reshape(-1)[q].all(1)
        q = q[~ins & (p[q, 1].max(1) > under)]
        self.c.mesh(LAND, (p, n, w, np.zeros((len(p), 2)), np.concatenate([q[:, [0, 1, 2]], q[:, [0, 2, 3]]])), tile)

    def sheet(self, y, w=(1, 0, 0, 0), half=1500, mid=(0, 0)):
        """A level floor as far as anyone can see, such as a sea bed."""
        x, z = mid
        self.c.mesh(LAND, (np.array([(x - half, y, z - half), (x - half, y, z + half), (x + half, y, z + half), (x + half, y, z - half)], float), np.tile(UP, (4, 1)), np.tile(np.array(w, float), (4, 1)), np.zeros((4, 2)), np.array([(0, 1, 2), (0, 2, 3)])), 9999)

    # ---- the road itself ----------------------------------------------------------

    def lay(self, *spans, trim=None, soft=3, rag=0.9):
        """Surface the whole lap. spans: (surface 0-3, span, ease). trim: (surface, metres) along the edges.

        Where the walls stand back from the road, the ground between is verge, which slows karts.
        """
        L = self.L
        drive = self.all[(L.flags & GAP) == 0]
        cut = np.nonzero(np.diff(drive) > 1)[0] + 1
        parts = np.split(drive, cut)
        if len(parts) > 1 and parts[0][0] == 0 and parts[-1][-1] == self.n - 1:
            parts[0] = np.concatenate([parts.pop(), parts[0]])
        elif len(parts) == 1 and len(drive) == self.n:
            parts = [np.append(drive, 0)]

        def weigh(i, lat):
            w = np.zeros((*np.broadcast(i, lat).shape, 4))
            w[..., 0] = 1
            for k, span, *e in spans:
                a = self.along(i, span, e[0] if e else 10)[..., None]
                to = np.zeros(4)
                to[k] = 1
                w = w * (1 - a) + to * a
            hw = L.hw[i]
            if trim:
                a = smooth(trim[1] + 0.3, trim[1], hw - np.abs(lat))[..., None]
                to = np.zeros(4)
                to[trim[0]] = 1
                # Only along the usual surface
                a = a * w[..., :1]
                w = w * (1 - a) + to * a
            verge = np.where(lat > 0, L.wr[i], L.wl[i]) - hw
            n = fbm(L.pos[i, 0] + L.right[i, 0] * lat, 0, L.pos[i, 2] + L.right[i, 2] * lat, 0.35, 3, 77) - 0.5
            a = (smooth(-rag, rag * 0.3, np.abs(lat) - hw + n * 1.8 * rag) * (verge > 1.6))[..., None]
            to = np.zeros(4)
            to[soft] = 1
            return w * (1 - a) + to * a

        for idx in parts:
            for a in range(0, len(idx) - 1, 200):
                j = idx[a:a + 201]
                self.strip(j, lambda i: -np.minimum(L.hw[i], L.wl[i]), lambda i: np.minimum(L.hw[i], L.wr[i]), 25, weigh, 0, True)
                for sd, w in ((-1, L.wl), (1, L.wr)):
                    out = w[j] - L.hw[j] > 0.05
                    if not out.any():
                        continue
                    slow = (w[j] - L.hw[j]).max() > 1.7
                    f = lambda i: sd * np.minimum(L.hw[i], w[i])
                    h = lambda i: sd * w[i]
                    self.strip(j, *((f, h) if sd > 0 else (h, f)), 7 if slow else 3, weigh, 1 if slow else 0, True)

    def strip(self, idx, a, b, cols, weigh, kind, drive):
        L = self.L
        u = np.linspace(0, 1, cols)
        I = np.repeat(np.asarray(idx)[:, None], cols, 1)
        lat = a(I) * (1 - u) + b(I) * u
        P = L.pos[I] + L.right[I] * lat[..., None]
        P[..., 1] = L.pos[I, 1] + L.bank[I] * lat + self.prof(I, lat)
        # Slopes from the whole shape of the road, so strips meet without a crease
        e = 0.4
        rise = L.bank[I] + (self.prof(I, lat + e) - self.prof(I, lat - e)) / (2 * e)
        ahead, back = (I + 1) % self.n, (I - 1) % self.n
        h = lambda k: L.pos[k, 1] + L.bank[k] * lat + self.prof(k, lat)
        go = (h(ahead) - h(back)) / (2 * L.ds * np.maximum(1 - lat * L.curv[I], 0.3))
        N = norm(UP - L.right[I] * rise[..., None] - L.tan[I] * go[..., None])
        w = np.clip(weigh(I, lat), 0, 1)
        C = np.concatenate([w[..., :3], np.full((*w.shape[:2], 1), 0.5)], -1)
        s = np.arange(len(idx)) * L.ds + L.s[idx[0]]
        U = np.stack([lat, np.repeat(s[:, None], cols, 1)], -1)
        k = np.arange(I.size).reshape(I.shape)
        p, q, d, r = k[:-1, :-1].ravel(), k[:-1, 1:].ravel(), k[1:, :-1].ravel(), k[1:, 1:].ravel()
        T = np.concatenate([np.stack([p, q, d], 1), np.stack([q, r, d], 1)])
        seen = T
        if self.unseen:
            hide = np.zeros(self.n, bool)
            for a_ in self.unseen:
                hide[self.run(a_)] = True
            seen = T[~hide[I.ravel()[T]].any(1)]
        if len(seen):
            self.c.mesh(WAY, (P.reshape(-1, 3), N.reshape(-1, 3), C.reshape(-1, 4), U.reshape(-1, 2), seen), 60)
        if drive:
            self.c.floor(P.reshape(-1, 3), T, N.reshape(-1, 3), kind)

    def walls(self, *open_, inset=0.0):
        """Something solid along both sides of the road, except on the open spans: (span, side) with side 0 for both."""
        L = self.L
        for side in (-1, 1):
            ok = (L.flags & GAP) == 0
            for span, sd in open_:
                if sd in (0, side):
                    ok[self.run(span)] = False
            for idx in self.groups(ok):
                if len(idx) > 1:
                    self.c.edge(idx, side, inset=inset)
            for i in self.all[~ok & ((L.flags & GAP) == 0)]:
                L.flags[i] &= ~RAIL

    def groups(self, ok):
        """Runs of samples for which ok holds, round the join of the lap too."""
        if ok.all():
            return [np.append(self.all, 0)]
        start = int(np.nonzero(~ok)[0][0])
        i = np.roll(self.all, -start)
        i = i[ok[i]]
        if not len(i):
            return []
        cut = np.nonzero((np.diff(i) % self.n) != 1)[0] + 1
        return np.split(i, cut)

    # ---- painted on the road --------------------------------------------------------

    def paint(self, s, lat, up=0.022):
        L = self.L
        s, lat = np.broadcast_arrays(np.asarray(s, float), np.asarray(lat, float))
        x = (s % self.len) / L.ds
        i = x.astype(int) % self.n
        j, f = (i + 1) % self.n, x % 1
        P = L.pos[i] * (1 - f)[..., None] + L.pos[j] * f[..., None]
        P = P + (L.right[i] * (1 - f)[..., None] + L.right[j] * f[..., None]) * lat[..., None]
        y = lambda k: L.bank[k] * lat + self.prof(k, lat)
        P[..., 1] += y(i) * (1 - f) + y(j) * f + up
        return P

    def ribbon(self, s, a, b, col, alpha=0.6, up=0.022):
        s = np.asarray(s, float)
        a, b = np.broadcast_to(a, s.shape), np.broadcast_to(b, s.shape)
        p = np.stack([self.paint(s, a, up), self.paint(s, b, up)], 1).reshape(-1, 3)
        c = np.concatenate([np.broadcast_to(rgb(col), (len(p), 3)), np.full((len(p), 1), alpha)], 1)
        i = np.arange(len(s) - 1) * 2
        self.ink.add(p, UP, c, (0.7, 0), np.concatenate([np.stack([i, i + 1, i + 2], 1), np.stack([i + 1, i + 3, i + 2], 1)]))

    def line(self, span, lat, wide, col, alpha=0.8, dash=0.0, gap=0.0):
        """A stripe, or dashes. lat: metres, or lat(s)."""
        s = span[0]
        while s < span[1]:
            e = min(span[1], s + dash) if dash else span[1]
            q = np.arange(s, e + 0.01, 1.0 if dash and dash < 6 else 1.5)
            if len(q) > 1:
                x = lat(q) if callable(lat) else lat
                self.ribbon(q, x - wide / 2, x + wide / 2, col, alpha)
            s = e + gap + (0 if dash else 1)

    def sides(self, span, inset, wide, col, alpha=0.85, dash=0.0, gap=0.0):
        """The same along both edges of the road, wherever they run."""
        L = self.L
        for sd in (-1, 1):
            self.line(span, lambda q, sd=sd: sd * (np.interp(q % self.len, L.s, L.hw) - inset), wide, col, alpha, dash, gap)

    def blot(self, s, lat, pts, col, alpha=0.7, up=0.028):
        """A flat shape with its corners at (along, across) from a spot."""
        pts = np.asarray(pts, float)
        p = self.paint(s + pts[:, 0], lat + pts[:, 1], up)
        c = np.concatenate([np.broadcast_to(rgb(col), (len(p), 3)), np.full((len(p), 1), alpha)], 1)
        m = len(p)
        area = sum(pts[i, 0] * pts[(i + 1) % m, 1] - pts[(i + 1) % m, 0] * pts[i, 1] for i in range(m))
        self.ink.add(p, UP, c, (0.7, 0), [(0, i + 1, i) if area > 0 else (0, i, i + 1) for i in range(1, m - 1)])

    def disc(self, s, lat, r, col, alpha=0.6, parts=20, up=0.026):
        self.blot(s, lat, [(r * math.cos(a), r * math.sin(a)) for a in np.linspace(0, 2 * math.pi, parts, endpoint=False)], col, alpha, up)

    # ---- along the sides --------------------------------------------------------------

    def rim(self, side, extra=0.0):
        L = self.L
        w = (L.wr if side > 0 else L.wl) + extra
        return w, L.pos[:, 1] + L.bank * side * w + self.prof(self.all, side * w)

    def solid_runs(self, span):
        i = self.run(span)
        L = self.L
        ok = np.zeros(self.n, bool)
        ok[i[(L.flags[i] & GAP) == 0]] = True
        return [q for q in self.groups(ok) if len(q) > 1]

    def fence(self, span, side, rails, posts=None, off=0.0, sway=None):
        """rails: (low, high, thick, colour[, finish, rough]). posts: (every how many samples, high, half width, colour[, cap colour])."""
        L = self.L
        if side == 0:
            for sd in (-1, 1):
                self.fence(span, sd, rails, posts, off, sway)
            return
        b = self.rim(side, off)
        for idx in self.solid_runs(span):
            for lo, hi, thick, col, *fin in rails:
                code, rough = (fin + [0, 0.8][len(fin):])[:2] if fin else (0, 0.8)
                self.m.sweep(L, idx, [(0, lo), (0, hi), (thick, hi), (thick, lo)], col, side, b, rough, code, closed=lo > 0, ends=lo > 0)
            if posts:
                every, high, r, col, *cap = posts
                for i in idx[every // 2::every]:
                    p = L.pos[i] + L.right[i] * side * (b[0][i] + max(k[2] for k in rails) / 2)
                    self.m.box((p[0], b[1][i] + high / 2 - 0.3, p[2]), (r, high / 2 + 0.3, r), col, L.right[i], L.tan[i], foot=0.7)
                    if cap:
                        self.m.box((p[0], b[1][i] + high + 0.08, p[2]), (r + 0.08, 0.1, r + 0.08), cap[0], L.right[i], L.tan[i])

    def curb(self, cols, span=None, least=0.012, wide=0.3, high=0.17, skip=()):
        """Striped stones round the inside of bends."""
        L = self.L
        ok = np.ones(self.n, bool)
        if span:
            ok[:] = False
            ok[self.run(span)] = True
        for s in skip:
            ok[self.run(s)] = False
        for i in self.all[::2]:
            if not ok[i] or L.flags[i] & GAP or abs(L.curv[i]) < least:
                continue
            side = np.sign(L.curv[i])
            w = min((L.wr if side > 0 else L.wl)[i] - wide, L.hw[i])
            j = (i + 1) % self.n
            p = [L.pos[k] + L.right[k] * side * w for k in (i, j)]
            y = [L.pos[k][1] + L.bank[k] * side * w + float(self.prof(k, side * w)) for k in (i, j)]
            mid = (p[0] + p[1]) / 2
            self.m.box((mid[0], sum(y) / 2 + high - 0.03, mid[2]), (wide, high, L.ds * 0.96), cols[(i // 2) % len(cols)], L.right[i], L.tan[i] + UP * L.grade[i], rough=0.5, foot=0.8)

    # ---- what holds the road up --------------------------------------------------------

    def stone(self, q, along, w=(0, 0, 1)):
        """A face laid with one of the road's surfaces, its courses level."""
        q = np.asarray(q, float)
        n = sum(np.cross(q[i] - q[0], q[i + 1] - q[0]) for i in range(1, len(q) - 1))
        if n @ n < 1e-6:
            return
        n = norm(n)
        up = np.array([0, 1.0, 0]) if abs(n[1]) < 0.7 else norm(np.cross(along, n))
        self.cut.add(q, n, (*w, 0.5), np.stack([q @ along, q @ up], 1), [(0, i, i + 1) for i in range(1, len(q) - 1)])

    def block(self, c, h, x=(1, 0, 0), z=(0, 0, 1), w=(0, 0, 1)):
        """A block faced with a surface."""
        c, x, z = np.asarray(c, float), norm(np.asarray(x, float)), norm(np.asarray(z, float))
        ax = (x * h[0], np.cross(z, x) * h[1], z * h[2])
        for k in range(3):
            for s in (-1, 1):
                a, b = ax[(k + 1) % 3], ax[(k + 2) % 3]
                q = [c + s * ax[k] + i * a + j * b for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
                self.stone(q if s > 0 else q[::-1], (z, x, x)[k], w)

    def slab(self, span, thick=1.2, col=0x7A7466, under=None, over=0.5, rough=0.8, code=0):
        """The sides and belly of a road held up in the air."""
        L = self.L
        for idx in self.solid_runs(span):
            for sd in (-1, 1):
                b = self.rim(sd)
                self.m.sweep(L, idx, [(0, -0.02), (over, -0.02), (over, -thick * 0.6), (-1.2, -thick)], [col, col, under or col, col], sd, b, rough, code)
            l, r = self.rim(-1), self.rim(1)
            for a, z in zip(idx, idx[1:]):
                q = [L.pos[a] - L.right[a] * (l[0][a] - 1.2), L.pos[z] - L.right[z] * (l[0][z] - 1.2), L.pos[z] + L.right[z] * (r[0][z] - 1.2), L.pos[a] + L.right[a] * (r[0][a] - 1.2)]
                for v, y in zip(q, (l[1][a], l[1][z], r[1][z], r[1][a])):
                    v[1] = y - thick
                self.m.face(q, under or col, rough, code, shade=[0.7] * 4)
            for e, s in ((idx[0], -1), (idx[-1], 1)):
                w0, w1 = l[0][e], r[0][e]
                ya, yb = l[1][e], r[1][e]
                # Its top follows the road, which may be dished
                top = [(-w0 - over, ya)] + [(d, L.pos[e][1] + L.bank[e] * d + float(self.prof(e, np.array(d)))) for d in np.linspace(-w0, w1, 9)] + [(w1 + over, yb)]
                for (d0, y0), (d1, y1) in zip(top, top[1:]):
                    q = [L.pos[e] + L.right[e] * d for d in (d0, d1)]
                    f = [(q[0][0], min(ya, yb) - thick, q[0][2]), (q[1][0], min(ya, yb) - thick, q[1][2]), (q[1][0], y1, q[1][2]), (q[0][0], y0, q[0][2])]
                    n = np.cross(np.subtract(f[1], f[0]), np.subtract(f[2], f[0]))
                    self.m.face(f if n @ L.tan[e] * s > 0 else f[::-1], col, rough, code)

    def floor_y(self, p, low=-1e9): return max(self.y(p[0], p[2]), low)

    def arches(self, span, bay=19.0, pier=1.7, rise=6.0, thick=2.1, w=(0, 0, 1), low=-8.0, trim=0xFFF6E4, over=None):
        """Round arches under a deck, faced with stone. over: a span of lower road that one wide arch stands astride."""
        L = self.L
        idx = self.run(span)
        end = (len(idx) - 1) * L.ds
        if over is not None:
            li, ll, _ = L.nearest(L.pos[idx][:, 0], L.pos[idx][:, 2], self.run(over))
            hit = np.nonzero(np.abs(ll) < L.wl[li] + 1.0)[0]
            mid, wide = (hit[0] + hit[-1]) / 2 * L.ds, (hit[-1] - hit[0]) * L.ds + 22
            a, b = max(mid - wide / 2, 1), min(mid + wide / 2, end - 1)
            ends = np.concatenate([np.linspace(0, a, max(1, round(a / bay)) + 1), np.linspace(b, end, max(1, round((end - b) / bay)) + 1)])
        else:
            ends = np.linspace(0, end, max(1, round(end / bay)) + 1)
        P, Rt, y = L.pos[idx], L.right[idx], L.pos[idx][:, 1]
        hl, hr = L.wl[idx] + 0.55, L.wr[idx] + 0.55
        s = np.arange(len(idx)) * L.ds
        j = np.clip(np.searchsorted(ends, s, 'right') - 1, 0, len(ends) - 2)
        size, u = ends[j + 1] - ends[j], s - ends[j]
        r = size / 2 - pier
        e = np.abs(u - size / 2) / np.maximum(r, 0.1)
        soff = y - thick - rise * (1 - np.sqrt(1 - np.minimum(e, 1) ** 2))
        foot = np.minimum(np.array([self.floor_y(a, low + 2.5) for a in P]) - 2.5, y - thick)
        solid = np.abs(u - size / 2) >= r
        bot = np.where(solid, foot, np.maximum(soff, foot))
        at = lambda i, sd, yy: (P[i] + Rt[i] * (sd * (hr if sd > 0 else hl)[i])) * [1, 0, 1] + UP * yy
        for sd in (-1, 1):
            top = y + L.bank[idx] * sd * (hr if sd > 0 else hl) - 0.05
            for a in range(len(idx) - 1):
                z = a + 1
                lo = (bot[a], bot[z]) if solid[a] == solid[z] else (max(bot[a], soff[a]), max(bot[z], soff[z]))
                f = [at(a, sd, lo[0]), at(z, sd, lo[1]), at(z, sd, top[z]), at(a, sd, top[a])]
                self.stone(f if sd > 0 else f[::-1], L.tan[idx[a]], w)
            self.m.sweep(L, idx, [(0.5, -0.75), (0.95, -0.55), (0.95, -0.2), (0.5, -0.1)], trim, sd, self.rim(sd), closed=True)
        for a in range(len(idx) - 1):
            z = a + 1
            if solid[a] and solid[z]:
                continue
            ya, yz = max(soff[a], foot[a]), max(soff[z], foot[z])
            self.stone([at(a, -1, ya), at(z, -1, yz), at(z, 1, yz), at(a, 1, ya)], Rt[a], w)
        for en in ends:
            for sg in (-1, 1):
                i = min(max(int(round(np.clip(en + sg * pier, 0, end) / L.ds)), 0), len(idx) - 1)
                if foot[i] > soff[i] - 0.5:
                    continue
                f = [at(i, -1, foot[i]), at(i, 1, foot[i]), at(i, 1, soff[i]), at(i, -1, soff[i])]
                n = np.cross(f[1] - f[0], f[2] - f[0])
                self.stone(f if n @ L.tan[idx[i]] * sg > 0 else f[::-1], Rt[i], w)

    def through(self, p, idx, wide, high, low=0.8):
        """Whether points lie where the road (its samples idx) runs, with this much room beside and above it."""
        L = self.L
        i, lat, _ = L.nearest(p[..., 0], p[..., 2], idx)
        y = L.pos[i, 1]
        near = np.abs((p[..., 0] - L.pos[i, 0]) * L.tan[i, 0] + (p[..., 2] - L.pos[i, 2]) * L.tan[i, 2]) < 2.5
        up = high(lat) if callable(high) else high
        return near & (np.abs(lat) < np.where(lat > 0, L.wr[i], L.wl[i]) + wide) & (p[..., 1] > y - low) & (p[..., 1] < y + up)

    def wall(self, q, along, w=(0, 0, 1), way=None, wide=1.0, high=12.0, col=None, cell=1.2, rough=0.8):
        """A flat face, less what the road runs through. high: metres, or high(lat) for an arch."""
        q = np.asarray(q, float)
        lay = (lambda f: self.stone(f, along, w)) if col is None else (lambda f: self.m.face(f, col, rough))
        nu, nv = max(1, round(np.linalg.norm(q[1] - q[0]) / cell)), max(1, round(np.linalg.norm(q[3] - q[0]) / cell))
        pt = lambda u, v: mix(mix(q[0], q[1], u), mix(q[3], q[2], u), v)
        if way is None:
            return lay(q)
        U, V = np.meshgrid((np.arange(nu) + 0.5) / nu, (np.arange(nv) + 0.5) / nv)
        hit = self.through(pt(U[..., None], V[..., None]), self.run(way), wide, high)
        if not hit.any():
            return lay(q)
        j = 0
        while j < nv:                 # rows that are cut alike go together
            e = j + 1
            while e < nv and (hit[e] == hit[j]).all():
                e += 1
            i = 0
            while i < nu:
                k = i + 1
                while k < nu and hit[j, k] == hit[j, i]:
                    k += 1
                if not hit[j, i]:
                    lay([pt(i / nu, j / nv), pt(k / nu, j / nv), pt(k / nu, e / nv), pt(i / nu, e / nv)])
                i = k
            j = e

    def works(self, at, x, z, w, d, h, bays=4, roof='saw', trim=0xD8C0A0, iron=0x2E3238, glow=0xFFC070, slate=0x4A4650, wall=(0, 0, 1), lit=0.8, tall=0.55):
        """A brick works: w, d are half sizes along x and z, h its height. Piers, tall lit windows and a roof."""
        at, x, z, m = np.asarray(at, float), norm(np.asarray(x, float)), norm(np.asarray(z, float)), self.m
        self.block(at + UP * (h / 2 - 2), (w, h / 2 + 2, d), x, z, wall)
        m.box(at + UP * (h - 0.35), (w + 0.35, 0.45, d + 0.35), trim, x, z, 0.8)
        for out, along, a, b in ((z, x, d, w), (-z, x, d, w), (x, z, w, d), (-x, z, w, d)):
            n = max(1, round(b / 3.4))
            step = 2 * b / n
            for k in range(n + 1):
                o = at + out * (a + 0.12) + along * (-b + k * step)
                self.block(o + UP * (h / 2 - 1.4), (0.5, h / 2 + 1, 0.42), along, out, wall)
            for k in range(n):
                o = at + out * (a + 0.05) + along * (-b + (k + 0.5) * step) + UP * h * 0.48
                hw, hh = step * 0.27, h * tall / 2
                on = self.R.random() < lit
                m.box(o, (hw, hh, 0.06), glow if on else 0x3A4654, along, out, 0.35 if on else 0.3, GLOW if on else 0)
                for v in np.linspace(-1, 1, max(3, round(hh))):
                    m.box(o + UP * hh * v + out * 0.08, (hw + 0.12, 0.09, 0.07), iron, along, out)
                for u in (-1, 0, 1):
                    m.box(o + along * hw * u + out * 0.08, (0.09, hh, 0.07), iron, along, out)
                m.box(o + UP * (hh + 0.35) + out * 0.12, (hw + 0.4, 0.3, 0.16), trim, along, out, 0.8)
        top = at + UP * h
        if roof == 'saw':
            for k in range(bays):
                a0, a1 = -w + 2 * w * k / bays, -w + 2 * w * (k + 1) / bays
                hi = min(5.5, (a1 - a0) * 0.55)
                p = lambda a, y, s: top + x * a + UP * y + z * s * d
                m.face([p(a0, 0, 1), p(a1, hi, 1), p(a1, hi, -1), p(a0, 0, -1)], slate, 0.7)
                m.face([p(a1, 0, -1), p(a1, hi, -1), p(a1, hi, 1), p(a1, 0, 1)], glow, 0.22, GLOW)
                m.face([p(a0, 0, 1), p(a1, 0, 1), p(a1, hi, 1)], 0x8A5444, 0.9), m.face([p(a0, 0, -1), p(a1, hi, -1), p(a1, 0, -1)], 0x8A5444, 0.9)
                for s in np.linspace(-1, 1, 9):
                    m.box(top + x * (a1 + 0.05) + UP * hi / 2 + z * s * d, (0.1, hi / 2, 0.1), iron, x, z)
        else:
            hi = w * 0.5
            p = lambda a, y, s: top + x * a + UP * y + z * s * (d + 0.6)
            for sg in (-1, 1):
                f = [p(sg * (w + 0.8), -0.3, 1), p(0, hi, 1), p(0, hi, -1), p(sg * (w + 0.8), -0.3, -1)]
                m.face(f if sg < 0 else f[::-1], slate, 0.7)
                g = [p(-w, 0, sg), p(w, 0, sg), p(0, hi, sg)]
                m.face(g if sg > 0 else g[::-1], 0x8A5444, 0.9)

    def chimney(self, at, r, h, col=0x9A5A46, band=0xE8D8C0, foot=1.35):
        """A brick stack with a ringed crown."""
        self.lathe(at, [(r * foot, -4), (r * foot, h * 0.08), (r * 1.12, h * 0.1), (r * 0.98, h * 0.4), (r * 0.94, h * 0.5), (r * 0.8, h * 0.88), (r * 0.98, h * 0.9), (r * 0.98, h * 0.95), (r * 0.82, h * 0.96), (r * 0.82, h), (r * 0.6, h), (r * 0.6, h - 2)],
                   [col, col, col, band, col, band, band, band, col, col, 0x2A2422], 18, 0.9)

    def cog(self, at, axis, r, teeth, thick, col, hole=0.0, spokes=0, tooth=0.12, side=None, rough=0.4):
        """A cog wheel. axis: which way its face looks. hole: how far out from the middle it is open."""
        at, ax = np.asarray(at, float), norm(np.asarray(axis, float))
        u = norm(np.cross(ax, [0, 1, 0] if abs(ax[1]) < 0.9 else [1, 0, 0]))
        v = np.cross(ax, u)
        n = teeth * 4
        rad = lambda k: r * (1 + (tooth if k % 4 in (1, 2) else 0) - tooth / 2)
        ang = lambda k: 2 * math.pi * (k + (0.18 if k % 4 == 1 else -0.18 if k % 4 == 2 else 0)) / n
        P_ = lambda a, q, y: at + (u * math.cos(a) + v * math.sin(a)) * q + ax * y
        side, h = side or col, thick / 2
        for k in range(n):
            a, b = ang(k), ang(k + 1)
            ra, rb = rad(k), rad(k + 1)
            self.m.face([P_(a, ra, -h), P_(b, rb, -h), P_(b, rb, h), P_(a, ra, h)], side, rough)
            for sg in (-1, 1):
                f = [P_(a, hole, sg * h), P_(a, ra, sg * h), P_(b, rb, sg * h), P_(b, hole, sg * h)] if hole else [at + ax * sg * h, P_(a, ra, sg * h), P_(b, rb, sg * h)]
                self.m.face(f if sg > 0 else f[::-1], col, rough)
            if hole:
                self.m.face([P_(b, hole, -h), P_(a, hole, -h), P_(a, hole, h), P_(b, hole, h)], side, rough)
        for k in range(spokes):
            a = 2 * math.pi * k / spokes
            self.beam(P_(a, r * 0.05, 0), P_(a, hole + r * 0.05, 0), (thick * 0.42, r * 0.05), col, rough, up=ax)
        if spokes:
            self.tube([at - ax * h * 1.5, at + ax * h * 1.5], r * 0.14, side, 18, rough)

    def clump(self, at, w, h, col, tip=None, parts=(12, 6), seed=0.0, under=0.55, rough=0.95):
        """A lump of leaves, w wide and h high above its middle, paler on top."""
        n, m = parts
        a = np.arange(n + 1) * 2 * math.pi / n
        v = np.linspace(-0.9, 1.5708, m)
        A, B = np.meshgrid(a, v, indexing='ij')
        d = np.stack([np.cos(A) * np.cos(B), np.sin(B), np.sin(A) * np.cos(B)], -1)
        k = 0.8 + 0.42 * fbm(d[..., 0] * 1.6 + seed, d[..., 1] * 1.6 + seed * 0.7, d[..., 2] * 1.6, 1.0, 2, 5)
        q = d * k[..., None] * [w, 1, w]
        q[..., 1] *= np.where(B > 0, h, h * under)
        t = np.clip(d[..., 1] * 0.6 + 0.45 + (k - 1) * 1.2, 0, 1)[..., None]
        c = np.ones((*A.shape, 4))
        c[..., :3] = mix(rgb(tint(col, 0, 0.35)), rgb(tip or tint(col, 0xE8F8A0, 0.3)), t)
        i = (np.arange(n)[:, None] * m + np.arange(m - 1)).ravel()
        T = np.concatenate([np.stack([i, i + 1, i + m], 1), np.stack([i + 1, i + m + 1, i + m], 1)])
        self.m.add(np.asarray(at, float) + q.reshape(-1, 3), norm(d.reshape(-1, 3) * [1, w / max(h, 0.1), 1]), c.reshape(-1, 4), (rough, 0), T)

    def pine(self, x, z, h, col=0x3E6A3E, tip=0x6E9A52, y=None, plain=False):
        """A tall conifer."""
        R = self.R
        o = np.array([x, self.y(x, z) if y is None else y, z])
        self.tube([o - UP * 0.5, o + UP * h * 0.4], [h * 0.028, h * 0.02], 0x5E4330, 5, 0.95, caps=False)
        n = 3 if plain else 4
        a = R.uniform(0, 6)
        for k in range(n):
            u = k / n
            b, r = h * (0.14 + 0.78 * u), h * 0.2 * (1 - u * 0.72) * R.uniform(0.9, 1.1)
            c = tint(col, tip, u)
            self.lathe(o + UP * b, [(r, -h * 0.025), (r * 0.40, h * 0.13), (0.02, h * 0.3)] if not plain else [(r, 0), (0.02, h * 0.34)], [c, tint(c, tip, 0.3)], 5 if plain else 7, 0.95, yaw=a + k)

    def leafy(self, x, z, h, col, trunk=0xE8E0D0, y=None, plain=False):
        """A round-headed tree in a few soft masses."""
        R = self.R
        o = np.array([x, self.y(x, z) if y is None else y, z])
        self.tube([o - UP * 0.5, o + UP * h * 0.62], [h * 0.03, h * 0.015], trunk, 5, 0.9, caps=False)
        if plain:
            r, c = h * R.uniform(0.24, 0.3), col
            self.lathe(o + UP * h * 0.62, [(0.02, -r), (r, -r * 0.3), (r * 0.8, r * 0.5), (0.02, r * 1.15)], [tint(c, 0, 0.3), c, c], 6, 0.95, yaw=R.uniform(0, 6))
            return
        for k in range(4):
            a, r = k * 2.1 + R.uniform(0, 1), h * R.uniform(0.15, 0.2)
            e = o + UP * h * (0.5 + 0.13 * k) + np.array([math.cos(a), 0, math.sin(a)]) * h * 0.11 * (k < 3)
            c = tint(col, 0xFFFFFF, 0.05 * k)
            self.lathe(e, [(0.02, -r * 0.8), (r * 0.8, -r * 0.45), (r, r * 0.1), (r * 0.62, r * 0.72), (0.02, r)], [tint(c, 0, 0.35), tint(c, 0, 0.12), c, c], 7, 0.95, yaw=a)

    def rails(self, pts, gauge=0.95, tie=0x5E4330, steel=0x9AA2AE):
        """A railway along some points."""
        pts = [np.asarray(p, float) for p in pts]
        for k, (a, b) in enumerate(zip(pts, pts[1:])):
            d = b - a
            l = np.linalg.norm(d)
            d = d / l
            r = norm(np.cross(d, UP))
            for s in (-1, 1):
                self.beam(a + r * s * gauge + UP * 0.22, b + r * s * gauge + UP * 0.22, (0.07, 0.09), steel, 0.35)
            for u in np.arange(0.4, l, 1.3):
                self.m.box(a + d * u + UP * 0.08, (gauge + 0.65, 0.1, 0.2), tie, r, d, 0.95, skip=((1, -1), (0, 1), (0, -1)))

    def bigtop(self, at, r, wall, high, cols, sides=24, way=None, open_=14.0, yaw=0.0, flag=0xE84A3A, both=True, scallop=0.0):
        """A striped circus tent. way: the stretch of road that runs through it."""
        at, m = np.asarray(at, float), self.m
        idx = self.run(way) if way else None
        e = lambda a, q, y: at + np.array([math.cos(a) * q, y, math.sin(a) * q])
        f2 = lambda q, c: (m.face(q, c, 0.85), m.face(q[::-1], tint(c, 0, 0.35), 0.9)) if both else m.face(q, c, 0.85)
        prof = [(r * 1.03, wall), (r * 0.62, wall + (high - wall) * 0.30), (r * 0.27, wall + (high - wall) * 0.64), (r * 0.02, high)]
        for k in range(sides):
            a, b = yaw + 2 * math.pi * k / sides, yaw + 2 * math.pi * (k + 1) / sides
            c = cols[k % len(cols)]
            for (r0, y0), (r1, y1) in zip(prof, prof[1:]):
                f2([e(b, r0, y0), e(a, r0, y0), e(a, r1, y1), e(b, r1, y1)], c)
            for j in range(2):                                    # the hem hangs in points
                u, v = mix(a, b, j / 2), mix(a, b, (j + 1) / 2)
                f2([e(v, r * 1.035, wall), e((u + v) / 2, r * 1.04, wall - r * 0.05 - 0.4), e(u, r * 1.035, wall)], cols[(k + 1) % len(cols)])
            mid = e((a + b) / 2, r, 0)
            if idx is not None:
                i, lat, _ = self.L.nearest(np.array([mid[0]]), np.array([mid[2]]), idx)
                if abs(lat[0]) < open_:
                    continue
            f2([e(b, r, -2), e(a, r, -2), e(a, r, wall), e(b, r, wall)], c)
        self.tube([at + UP * (high - 1), at + UP * (high + r * 0.12 + 2)], r * 0.012 + 0.08, 0xF0E8D8, 6)
        t = at + UP * (high + r * 0.12 + 2)
        d = np.array([1.0, 0, 0.3]) * (r * 0.1 + 1.2)
        q = [t, t + d - UP * (r * 0.02 + 0.4), t - UP * (r * 0.05 + 1.0)]
        m.face(q, flag), m.face(q[::-1], flag)

    def tiers(self, at, yaw, base, half, step, back, n, w=(1, 0, 0), way=None, wide=1.1, high=13.9, trim=None):
        """A stepped pyramid of cut stone. way: the stretch of road that runs through it, left open to `wide` metres past
        its walls and `high` above it."""
        ax, az = np.array([math.cos(yaw), 0, -math.sin(yaw)]), np.array([math.sin(yaw), 0, math.cos(yaw)])
        at = np.asarray(at, float) * [1, 0, 1]
        lay = lambda q, along: self.wall(q, along, w, way, wide, high)
        idx = self.run(way) if way else None
        for k in range(n):
            y0, y1 = base + k * step, base + (k + 1) * step
            h0, h1 = half - k * back, half - k * back - step * 0.10
            for out, along in ((az, ax), (ax, -az), (-az, -ax), (-ax, az)):
                lay([at - along * h0 + out * h0 + UP * y0, at + along * h0 + out * h0 + UP * y0, at + along * h1 + out * h1 + UP * y1, at - along * h1 + out * h1 + UP * y1], along)
                e = max(h1 - back - 0.6, 0) if k < n - 1 else 0
                lay([at - along * h1 + out * h1 + UP * y1, at + along * h1 + out * h1 + UP * y1, at + along * e + out * e + UP * y1, at - along * e + out * e + UP * y1], along)
                if trim:
                    o = at + out * (h1 + 0.05) + UP * (y1 - 0.45)
                    if idx is None or not self.through(o + along * np.linspace(-h1, h1, 120)[:, None], idx, wide, high).any():
                        self.m.box(o, (h1 + 0.25, 0.45, 0.3), trim, along, out, 0.9)

    def beam(self, a, b, r, col, rough=0.8, code=0, up=UP):
        """A square bar from a to b."""
        a, b = np.asarray(a, float), np.asarray(b, float)
        d = b - a
        l = np.linalg.norm(d)
        if l < 0.01:
            return
        z = d / l
        x = np.cross(up, z)
        x = norm(x) if np.linalg.norm(x) > 0.05 else np.array([1.0, 0, 0])
        rx, ry = (r, r) if np.isscalar(r) else r
        self.m.box((a + b) / 2, (rx, ry, l / 2), col, x, z, rough, code)

    def tube(self, pts, r, col, sides=8, rough=0.7, code=0, caps=True):
        """A round pipe through some points."""
        pts = [np.asarray(p, float) for p in pts]
        r = [r] * len(pts) if np.isscalar(r) else r
        rings, last = [], None
        for i, p in enumerate(pts):
            d = norm(pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)])
            x = np.cross(d, UP if abs(d[1]) < 0.95 else [1.0, 0, 0]) if last is None else last - d * (last @ d)
            last = x = norm(x)
            y = np.cross(d, x)
            a = np.arange(sides) * 2 * math.pi / sides
            rings.append((p, np.cos(a)[:, None] * x + np.sin(a)[:, None] * y, r[i]))
        P = np.concatenate([c + n * q for c, n, q in rings])
        N = np.concatenate([n for _, n, _ in rings])
        C = np.ones((len(P), 4))
        C[:, :3] = rgb(col)
        t = []
        for i in range(len(pts) - 1):
            for k in range(sides):
                a, b = i * sides + k, i * sides + (k + 1) % sides
                t += [(a, b, a + sides), (b, b + sides, a + sides)]
        self.m.add(P, N, C, (rough, code), t)
        if caps:
            for i, s in ((0, -1), (len(pts) - 1, 1)):
                q = [rings[i][0] + n * rings[i][2] for n in rings[i][1]]
                self.m.face(q if s > 0 else q[::-1], col, rough, code)

    def arcs(self, span, every, high, r, cols, off=0.6, parts=20, rough=0.5, code=0, power=1.0, foot=0.6):
        """Hoops over the road from side to side, striped if there is more than one colour."""
        cols = cols if isinstance(cols, (list, tuple)) else [cols]
        s = span[0]
        while s <= span[1]:
            i = self.i(s)
            L = self.L
            if not L.flags[i] & GAP:
                q = []
                for a in np.linspace(0, math.pi, parts + 1):
                    x = -math.copysign(abs(math.cos(a)) ** power, math.cos(a))
                    lat = x * ((L.wr if x > 0 else L.wl)[i] + off + r)
                    q.append(self.spot(s, lat, high * math.sin(a) ** power - foot)[0])
                self.striped(q, r, cols, rough, code)
            s += every

    def striped(self, pts, r, cols, rough=0.5, code=0, sides=10):
        """A pipe through some points that changes colour at each one."""
        n = len(cols)
        if n == 1:
            return self.tube(pts, r, cols[0], sides, rough, code)
        for k in range(len(pts) - 1):
            self.tube(pts[k:k + 2], r, cols[k % n], sides, rough, code, caps=k in (0, len(pts) - 2))

    def lathe(self, at, prof, col, sides=20, rough=0.7, code=0, yaw=0.0):
        """Turn an outline [(radius, height)] about an upright axis. col: one, or one for each step."""
        at = np.asarray(at, float)
        a = np.arange(sides + 1) * 2 * math.pi / sides + yaw
        ring = np.stack([np.cos(a), 0 * a, np.sin(a)], 1)
        for k, ((r0, y0), (r1, y1)) in enumerate(zip(prof, prof[1:])):
            n = norm(ring * (y1 - y0) + UP * (r0 - r1))
            p = np.concatenate([at + ring * r0 + UP * y0, at + ring * r1 + UP * y1])
            c = np.ones((len(p), 4))
            c[:, :3] = rgb(col[k % len(col)] if isinstance(col, (list, tuple)) else col)
            i = np.arange(sides)
            m = sides + 1
            self.m.add(p, np.concatenate([n, n]), c, (rough, code), np.concatenate([np.stack([i, i + m, i + 1], 1), np.stack([i + 1, i + m, i + m + 1], 1)]))

    def over_road(self, i, a, pad=0.0):
        """Whether something let down from here, beside sample i, would stand on some other stretch of road."""
        L = self.L
        d = np.hypot(L.pos[:, 0] - a[0], L.pos[:, 2] - a[2])
        far = np.abs((self.all - i + self.n // 2) % self.n - self.n // 2) * L.ds > 25
        return bool((far & ((L.flags & GAP) == 0) & (d < np.maximum(L.wl, L.wr) + 0.8 + pad) & (L.pos[:, 1] < a[1] - 2)).any())

    def trestle(self, span, col=0x8A5E3A, step=8, r=0.28, low=-1e9, brace=6.0, beam=None):
        """Legs with cross braces, down to whatever is below."""
        L = self.L
        for idx in self.solid_runs(span):
            for i in idx[step // 2::step]:
                p, t, rt = L.pos[i], L.tan[i], L.right[i]
                y0 = p[1] - max(0.8, r * 1.3 + 0.2)
                if any(self.over_road(i, p - UP + rt * sd * (L.wr if sd > 0 else L.wl)[i], r) for sd in (-1, 1)):
                    continue
                legs = []
                for sd in (-1, 1):
                    w = (L.wr if sd > 0 else L.wl)[i] - 0.6
                    a = p + rt * sd * w
                    a[1] = y0 + L.bank[i] * sd * w
                    f = a + rt * sd * 0.0
                    y = self.floor_y(f, low) - 0.8
                    lean = max(0, y0 - y) * 0.11
                    f = f + rt * sd * lean
                    f[1] = min(y, y0)
                    self.beam(a, f, r, col, up=t)
                    legs.append((a, f))
                self.beam(legs[0][0] + UP * 0.1, legs[1][0] + UP * 0.1, (r, r * 1.2), beam or col)
                h = min(l[0][1] - l[1][1] for l in legs)
                k = 0
                while (k + 1) * brace < h:
                    q = [[a + (f - a) * ((k + e) * brace / max(a[1] - f[1], 0.1)) for e in (0, 1)] for a, f in legs]
                    self.beam(q[0][0], q[1][1], r * 0.55, col, up=t)
                    self.beam(q[1][0], q[0][1], r * 0.55, col, up=t)
                    self.beam(q[0][1], q[1][1], r * 0.7, col)
                    k += 1

    def truss(self, span, high=6.5, col=0xB8402E, step=5, r=0.22, roof=True):
        """Girders beside and over the road."""
        L = self.L
        for idx in self.solid_runs(span):
            k = idx[::step]
            q = []
            for i in k:
                q.append([L.pos[i] + L.right[i] * sd * ((L.wr if sd > 0 else L.wl)[i] + 0.35) + UP * (L.bank[i] * sd * L.wl[i]) for sd in (-1, 1)])
            for a, b in zip(q, q[1:]):
                for sd in (0, 1):
                    self.beam(a[sd] + UP * high, b[sd] + UP * high, r * 1.2, col, 0.5)
                    self.beam(a[sd] - UP * 0.3, b[sd] - UP * 0.3, r * 1.4, col, 0.5)
                    self.beam(a[sd] - UP * 0.3, b[sd] + UP * high, r * 0.8, col, 0.5)
                    self.beam(b[sd] - UP * 0.3, a[sd] + UP * high, r * 0.8, col, 0.5)
                if roof:
                    self.beam(a[0] + UP * high, b[1] + UP * high, r * 0.7, col, 0.5)
            for a in q:
                for sd in (0, 1):
                    self.beam(a[sd] - UP * 0.5, a[sd] + UP * high, r * 1.3, col, 0.5)
                self.beam(a[0] + UP * high, a[1] + UP * high, r * 1.3, col, 0.5)

    def shell(self, span, prof, w=None, col=0x8A7A66, step=1, rough=0.8, code=0, ribs=None, shade=1.0, both=False, caps=None, out=False):
        """A room that the road runs through. prof: its inside, from the foot of the left wall over to the right one,
        as (share of the way across from -1 to 1, metres out, metres up). w: a surface to face it with. out: seen from
        outside instead."""
        L = self.L
        for idx in self.solid_runs(span):
            lo = (self.rim(-1)[1] + self.rim(1)[1]) / 2
            ring = []
            for i in idx:
                q = []
                for f, o, up in prof:
                    lat = f * (L.wr if f > 0 else L.wl)[i] + math.copysign(o, f)
                    v = L.pos[i] + L.right[i] * lat
                    v[1] = (self.rim(1)[1] if False else lo)[i] + up if up > 1.5 else L.pos[i][1] + L.bank[i] * lat + up
                    q.append(v)
                ring.append(q)
            for a in range(0, len(idx) - 1):
                for k in range(len(prof) - 1):
                    f = [ring[a][k], ring[a + 1][k], ring[a + 1][k + 1], ring[a][k + 1]]
                    mid = L.pos[idx[a]] + UP * 3
                    n = np.cross(f[1] - f[0], f[2] - f[0])
                    if (n @ (mid - f[0]) < 0) != out:
                        f = f[::-1]
                    c = col[k % len(col)] if isinstance(col, (list, tuple)) else col
                    if w and c is not None and c != -1:
                        self.stone(f, L.tan[idx[a]], w)
                    elif c != -1:
                        self.m.face(f, c, rough, code, shade=[shade] * 4)
                        if both:
                            self.m.face(f[::-1], c, rough, code)
            if caps is not None:
                for q in (ring[0], ring[-1]):
                    m = sum(q) / len(q)
                    for a, b in zip(q, q[1:]):
                        self.m.face([a, b, m], caps, rough), self.m.face([b, a, m], caps, rough)
            if ribs:
                every, r, c = ribs
                for a in range(every // 2, len(idx), every):
                    for k in range(len(prof) - 1):
                        self.beam(ring[a][k], ring[a][k + 1], r, c, 0.6, up=L.tan[idx[a]])

    def hollow(self, span, inner, outer, cin, cout, cap, w=None, step=1, rough=0.8):
        """A thick-walled room: an inside, an outside and what joins them at the ends. inner and outer: outlines with as many
        points each, as for shell()."""
        self.shell(span, inner, w, cin, step, rough), self.shell(span, outer, w, cout, step, rough, out=True)
        for s, sg in zip(span, (-1, 1)):
            q, t, r = self.spot(s)
            i = self.i(s)
            at = lambda f, o, up: q + r * (f * (self.L.wr if f > 0 else self.L.wl)[i] + math.copysign(o, f)) + UP * up
            for (a, b), (d, e) in zip(zip(inner, inner[1:]), zip(outer, outer[1:])):
                f = [at(*a), at(*b), at(*e), at(*d)]
                self.m.face(f if np.cross(f[1] - f[0], f[2] - f[0]) @ t * sg > 0 else f[::-1], cap, rough)

    def portal(self, s, prof, wide, high, w=None, col=0x8A7A66, thick=1.2, face=None):
        """The wall around the mouth of a room or tunnel, wide to each side of the road and high."""
        L, i = self.L, self.i(s)
        q = []
        for f, out, up in prof:
            lat = f * (L.wr if f > 0 else L.wl)[i] + math.copysign(out, f)
            q.append((lat, up))
        at = lambda lat, up, k: L.pos[i] + L.right[i] * lat + L.tan[i] * k + UP * up
        for k, sg in ((-thick / 2, -1), (thick / 2, 1)):
            # Between the opening and a rectangle round it
            for (x0, y0), (x1, y1) in zip(q, q[1:]):
                e0, e1 = [(max(-wide, min(wide, x * 1.0)), high) for x in (x0, x1)]
                f = [at(x0, y0, k), at(x1, y1, k), at(e1[0], high, k), at(e0[0], high, k)]
                n = np.cross(f[1] - f[0], f[2] - f[0]) + np.cross(f[2] - f[0], f[3] - f[0])
                if n @ L.tan[i] * sg < 0:
                    f = f[::-1]
                self.stone(f, L.right[i], w) if w else self.m.face(f, col)
            for x0, x1 in ((-wide, q[0][0]), (q[-1][0], wide)):
                f = [at(x0, -3, k), at(x1, -3, k), at(x1, high, k), at(x0, high, k)]
                n = np.cross(f[1] - f[0], f[2] - f[0])
                if n @ L.tan[i] * sg < 0:
                    f = f[::-1]
                self.stone(f, L.right[i], w) if w else self.m.face(f, col)
        # Its thickness
        out = [(-wide, -3), (-wide, high), (wide, high), (wide, -3)]
        for ring in (q, out):
            for (x0, y0), (x1, y1) in zip(ring, ring[1:]):
                f = [at(x0, y0, -thick / 2), at(x0, y0, thick / 2), at(x1, y1, thick / 2), at(x1, y1, -thick / 2)]
                n = np.cross(f[1] - f[0], f[2] - f[0])
                mid = L.pos[i] + UP * 3
                if (n @ (mid - f[0]) < 0) == (ring is q):
                    f = f[::-1]
                self.stone(f, L.tan[i], w) if w else self.m.face(f, col)

    # ---- things modelled as solids ------------------------------------------------------

    def sculpt(self, at, lo, hi, f, col, yaw=0.0, vox=0.5, rough=0.8, code=0, adaptivity=0.02, scale=1.0, mesh=None):
        """A smooth coloured shape. f(x, y, z): distance. col: a colour, or col(p, n) giving red, green and blue."""
        lo, hi = np.array(lo, float), np.array(hi, float)
        dim = np.ceil((hi - lo) / vox).astype(int) + 1
        x, y, z = (lo[k] + np.arange(dim[k]) * vox for k in range(3))
        d = f(*np.broadcast_arrays(x[:, None, None], y[None, :, None], z[None, None, :]))
        d = np.asarray(d, np.float32)
        s = Solid.__new__(Solid)
        s.lo, s.vox, s.dim, s.d = lo, vox, dim, d / vox
        p, t, n = s.skin(adaptivity)
        c = np.ones((len(p), 4))
        c[:, :3] = rgb(col) if isinstance(col, int) else col(p, n)
        ca, sa = math.cos(yaw), math.sin(yaw)
        spin = lambda v: np.stack([v[:, 0] * ca + v[:, 2] * sa, v[:, 1], v[:, 2] * ca - v[:, 0] * sa], 1)
        (mesh or self.m).add(spin(p) * scale + np.asarray(at, float), spin(n), c, (rough, code), t)

    # ---- props -----------------------------------------------------------------------------

    def put(self, name, s, lat, up=0.0, yaw=0.0, sc=1.0, face='on', **k):
        """Stand a model at a place on the road. face: on along the road, in towards its middle."""
        q, t, r = self.spot(s, lat, up)
        d = {'on': t, 'back': -t, 'in': -r * (1 if lat > 0 else -1), 'out': r * (1 if lat > 0 else -1)}[face]
        self.c.prop(name, q, turned(d) + yaw, sc, **k)
        return q

    def keep(self, step=3, pad=0.0):
        """Nothing gets built on the road from now on."""
        L = self.L
        for i in self.all[::step]:
            if L.flags[i] & (GAP | INDOOR):
                continue
            if L.flags[i] & DECK and L.pos[i][1] - self.y(L.pos[i][0], L.pos[i][2]) > 20:
                continue
            mid = L.pos[i] + L.right[i] * (L.wr[i] - L.wl[i]) / 2
            self.c.taken.append((mid[[0, 2]], L.right[i][[0, 2]], L.tan[i][[0, 2]], (L.wl[i] + L.wr[i]) / 2 - 0.05 + pad, step * 0.8))

    def sky(self, span, wide=15.0, step=6):
        """Nothing gets built under a flight, for this far to each side."""
        L = self.L
        for i in self.run(span)[::step]:
            self.c.taken.append((L.pos[i][[0, 2]], L.right[i][[0, 2]], L.tan[i][[0, 2]], wide, step * 0.8))

    def row(self, names, span, side, off=0.3, gap=0.1, sc=(0.95, 1.08), face='in', drop=9.0, base=None, up=0.0, mark=True, least=-1e9, turn_=0.0, **k):
        """Models in a row along the wall, side by side with this gap. base: colour of a plinth down to the ground."""
        if side == 0:
            for sd in (-1, 1):
                self.row(names, span, sd, off, gap, sc, face, drop, base, up, mark, least, turn_, **k)
            return
        L, c, R = self.L, self.c, self.R
        s, last = span[0], []
        while s < span[1]:
            nm = R.choice([n for n in names if n not in last[-min(2, len(names) - 1):]] or names) if len(names) > 1 else names[0]
            z = R.uniform(*sc) if not np.isscalar(sc) else sc
            size = self.size[nm]
            w, d = size[4] * z, size[5] * z
            if face in ('on', 'back'):
                w, d = d, w
            i = self.i(s + w)
            belly = w * w * abs(L.curv[i]) / 2 if L.curv[i] * side < 0 else 0
            q, t, r = self.edge(s + w, side, off + d + belly, up)
            g = self.y(q[0], q[2])
            lo = min(self.y(*(q + t * a * w + r * b * d)[[0, 2]]) for a in (-0.9, 0.9) for b in (-0.9, 0.9)) if self.g is not None else q[1]
            if q[1] - lo > drop or q[1] - lo < -6 or lo < least or L.flags[i] & GAP or not c.fits(q, t, (w, d)):
                s += 1.5
                continue
            if base is None and drop < 90:
                q[1] = min(q[1], max(lo, q[1] - 2.5)) + (0.0 if q[1] - lo < 0.5 else 0.15)
            if base is not None and q[1] - lo > 0.4:
                self.m.box((q[0], (q[1] + lo) / 2 - 0.8, q[2]), (w * 0.98, (q[1] - lo) / 2 + 0.8, d * 0.98), base, t, r, foot=0.7)
            f = {'in': -r * side, 'out': r * side, 'on': t, 'back': -t}[face]
            c.prop(nm, q, turned(f) + turn_, z, **k)
            if mark:
                self.covered[L.within(s - 0.5, s + 2 * w + 0.5), (side + 1) // 2] = True
            last.append(nm)
            s += 2 * w + (R.uniform(*gap) if not np.isscalar(gap) else gap)

    def scatter(self, names, count, box, ok=None, size=(0.85, 1.3), half=None, clear=2.2, steep=2.4, tries=9, sink=0.12, pad=0.0):
        """Plant models about. box: x, z, x, z. ok(x, y, z) says where they may grow."""
        L, R, g = self.L, self.R, self.g
        done = 0
        idx = self.all[(L.flags & GAP) == 0]
        for _ in range(count * tries):
            if done >= count:
                break
            x, z = R.uniform(box[0], box[2]), R.uniform(box[1], box[3])
            y = self.y(x, z)
            if ok and not ok(x, y, z):
                continue
            inn = g is not None and g.lo[0] + 4 < x < g.x[-1] - 4 and g.lo[2] + 4 < z < g.z[-1] - 4
            if inn:
                i, lat, al = L.nearest(np.array([x]), np.array([z]), idx)
                if abs(al[0]) < 3 and abs(lat[0]) - (L.wr if lat[0] > 0 else L.wl)[i[0]] < clear and not (L.flags[i[0]] & INDOOR and y > L.pos[i[0], 1] + 8):
                    continue
                if max(abs(self.y(x + 2, z) - y), abs(self.y(x, z + 2) - y)) > steep:
                    continue
            nm = R.choice(names)
            z_ = R.uniform(*size)
            h = half * z_ if half else min(self.size[nm][4], self.size[nm][5]) * z_ * 0.8
            if self.c.fits((x, y, z), (1, 0, 0), (h, h), pad):
                self.c.prop(nm, (x, y - sink, z), R.uniform(0, 6.28), z_)
                done += 1
        return done

    def verge(self, names, every, span=None, off=(0.5, 5.0), size=(0.8, 1.2), side=0, least=-1e9, drop=2.5):
        """Small plants and stones just beyond the wall, about this many metres apart."""
        L, R = self.L, self.R
        a, b = span or (0, self.len)
        s = a
        while s < b:
            sd = side or R.choice((-1, 1))
            i = self.i(s)
            if not L.flags[i] & (GAP | INDOOR | DECK) and not self.covered[i, (sd + 1) // 2]:
                q, _, _ = self.edge(s, sd, R.uniform(*off))
                y = self.y(q[0], q[2])
                if abs(y - q[1]) < drop and y > least:
                    nm = R.choice(names)
                    z = R.uniform(*size)
                    h = min(self.size[nm][4], self.size[nm][5]) * z * 0.7
                    if self.c.fits(q, (1, 0, 0), (h, h)):
                        self.c.prop(nm, (q[0], y - 0.08, q[2]), R.uniform(0, 6.28), z)
            s += every * R.uniform(0.5, 1.5)

    def lamp(self, p, col, lumens=1_200_000, reach=24): self.c.prop('@lamp', p, scale=(*rgb(col),), args=(lumens, reach, 0, 0))

    def poles(self, span, side, every=34, high=9.0, off=5.0, col=0x6E4E34, wires=3):
        """Telegraph poles and their wires."""
        s, last = span[0], None
        while s < span[1]:
            q, t, r = self.edge(s, side, off)
            y = self.y(q[0], q[2])
            if self.L.flags[self.i(s)] & (GAP | INDOOR) or not self.c.fits((q[0], y, q[2]), (1, 0, 0), (0.6, 0.6)):
                last = None
                s += every
                continue
            p = np.array([q[0], y - 0.6, q[2]])
            self.tube([p, p + UP * (high + 0.6)], [0.2, 0.15], col, 7)
            ends = []
            for h in (high - 0.7, high - 1.9):
                self.beam(p + UP * h - r * 1.5, p + UP * h + r * 1.5, 0.11, col)
                ends += [p + UP * (h + 0.3) + r * k for k in (-1.3, 1.3)]
            for e in ends:
                self.m.box(e, (0.07, 0.16, 0.07), 0xBFD8D0)
            if last:
                for a, b in list(zip(last, ends))[:wires + 1]:
                    u = np.linspace(0, 1, 6)
                    self.tube(a + (b - a) * u[:, None] - UP * (4 * u * (1 - u))[:, None], 0.025, 0x1E1A18, 3, caps=False)
            last = ends
            s += every

    def houses(self, at, along, back, n, col=(0xD9A070, 0xCF9060, 0xE2B084), tiers=3, size=5.0, dark=0x3A2420, wood=0x6B4426, trim=None):
        """Mud-brick houses stacked in steps. at: front left corner on the ground; n along, going back and up."""
        R = self.R
        at, along, back = np.asarray(at, float), norm(np.asarray(along, float)), norm(np.asarray(back, float))
        for t in range(tiers):
            for k in range(t // 2, n - t // 2):
                if t and R.random() < 0.22:
                    continue
                w, d, h = size * R.uniform(0.84, 0.98), size * R.uniform(0.8, 1.0), size * R.uniform(0.66, 0.8)
                p = at + along * (k + 0.5) * size + back * (t * size * 0.8 + d / 2 + R.uniform(0, 0.8)) + UP * (t * size * 0.68)
                c = R.choice(col)
                low = 6.0 if t == 0 else 0.0
                self.m.box(p + UP * (h / 2 - low / 2), (w / 2, h / 2 + low / 2, d / 2), c, along, back, 0.95, foot=0.85)
                self.m.box(p + UP * (h + 0.12), (w / 2 + 0.12, 0.22, d / 2 + 0.12), trim or c, along, back, 0.95)
                f = p - back * (d / 2 + 0.03)
                if R.random() < 0.55:
                    self.m.box(f + UP * 1.1, (0.62, 1.15, 0.06), dark, along, back)
                    self.beam(f + UP * 2.35 - along * 0.85, f + UP * 2.35 + along * 0.85, 0.12, wood)
                for sd in (-1, 1):
                    if R.random() < 0.7:
                        self.m.box(f + UP * h * 0.6 + along * sd * w * 0.3, (0.36, 0.42, 0.06), dark, along, back)
                for q in np.linspace(-0.36, 0.36, 5):
                    self.beam(f + UP * (h - 0.5) + along * q * w + back * 0.3, f + UP * (h - 0.5) + along * q * w - back * 0.5, 0.1, wood)
                if t < tiers - 1 and R.random() < 0.4:
                    a = f + along * w * 0.2 - back * 1.1
                    b = f + along * w * 0.2 + UP * (h + 0.9)
                    for sd in (-0.28, 0.28):
                        self.beam(a + along * sd, b + along * sd, 0.06, wood)
                    for u in np.linspace(0.12, 0.95, 7):
                        self.beam(a + (b - a) * u - along * 0.32, a + (b - a) * u + along * 0.32, 0.045, wood)

    def string(self, a, b, sag, n, col, r=0.12, wire=0x2A2622, glow=5.0):
        """Bulbs on a wire. col: one, or several in turn."""
        a, b = np.asarray(a, float), np.asarray(b, float)
        u = np.linspace(0, 1, n + 2)
        p = a + (b - a) * u[:, None] - UP * (sag * 4 * u * (1 - u))[:, None]
        self.tube(p, 0.03, wire, 4, caps=False)
        cols = col if isinstance(col, (list, tuple)) else [col]
        for k, q in enumerate(p[1:-1]):
            self.m.box(q - UP * (r * 1.4), (r, r * 1.25, r), cols[k % len(cols)], rough=glow / 12, code=GLOW)

    def crowd(self, o, t, f, wide=7.5, rows=4, wood=(0x9A6238, 0x5A3820), col=(0xD8303C, 0x2B78D0, 0xFFC23A, 0x3AA060, 0xFF7AC0, 0xFF8A3A), full=0.85):
        """Benches in steps with people on them, facing f. t: along the benches."""
        R = self.R
        o = np.asarray(o, float)
        for k in range(rows):
            b = o - f * k * 1.5
            self.m.box(b + UP * (k * 1.1 - 0.4), (wide, 1.7, 0.75), wood[k % 2], t, f)
            for u in np.arange(-wide + 0.7, wide - 0.4, 1.25):
                if R.random() < full:
                    p = b + UP * (k * 1.1 + 1.3) + t * (u + R.uniform(-0.2, 0.2))
                    self.lathe(p, [(0.42, 0), (0.46, 0.6), (0.2, 1.05)], R.choice(col), 7, 0.9)
                    self.lathe(p + UP * 1.0, [(0.05, 0), (0.29, 0.25), (0.28, 0.45), (0.05, 0.66)], [0xF0C8A0, 0xF0C8A0, R.choice((0xD8303C, 0xFFFFFF, 0x2B78D0))], 7, 0.9)

    @contextlib.contextmanager
    def part(self, *at, yaw=0.0, tilt=0.0, roll=0.0, move=5, args=(0.3, 0, 0, 0)):
        """Whatever is built inside this, about the origin, becomes one thing that moves, standing at each of these places.
        move: 2, 5 and 6 spin about Z, Y and X at args[0]; 7 and 8 swing about Z and Y by args[0], at args[1], starting at args[2]; 9 rises and falls
        by args[0], at args[1]."""
        was, self.m = self.m, Mesh()
        yield
        self.m, m = was, self.m
        k = self.parts
        self.parts += 1
        p, n, c, u, t = m.all()
        self.c.meshes.append((16 + k, p, n, c, u, t.reshape(-1)))
        for q in at:
            self.c.prop(f'@part{k}', q, yaw, 1.0, tilt, roll, move, args)

    def save(self, sea=None):
        """Write it all out. sea: the usual level of the water, if there is any."""
        c, g = self.c, self.g
        for k, m, tile in ((SOLID, self.m, 60), (PAINT, self.ink, 60), (WAY, self.cut, 60)):
            if m.k:
                c.mesh(k, m, tile)
        if self.sown:
            at = np.cumsum([0] + [len(q[0]) for q in self.sown])
            p, n, w = (np.concatenate([q[k] for q in self.sown]) for k in range(3))
            c.mesh(LAND, (p, n, w, np.zeros((len(p), 2)), np.concatenate([q[3] + k for q, k in zip(self.sown, at)])), 60)
        if g is None:
            L = self.L
            lo = np.floor(np.array([L.pos[:, 0].min(), L.pos[:, 2].min()]) - 40)
            c.save(np.full((4, 4), -60.0), lo, 4.0, np.ones((4, 4)))
            return
        top, low = self.top, self.top
        if sea is not None:
            # The water wants the ground under an arch, not the arch
            a, b = int(np.searchsorted(g.y, sea + 0.4)), int(np.searchsorted(g.y, sea + 2.6))
            air = (g.d[:, a:b] > 0).any(1)
            below = g.d[:, :b] < 0
            k = b - 1 - np.argmax(below[:, ::-1], 1)
            low = np.where(air, np.where(below.any(1), g.y[k] + 0.5, g.lo[1]), top)
        q = np.stack([g.X, np.minimum(top, g.y[-1] - 3) + 1.6, g.Z], -1).reshape(-1, 3)
        c.save(low, (g.lo[0], g.lo[2]), 1.0, np.clip(g.sample(g.lit, q).reshape(top.shape), 0, 1))


def strata(x, y, z, seed=9):
    """Ledges, cracks and boulders in a cliff."""
    w = fbm(x, y, z, 0.035, 3, seed + 12)
    q = y * 0.17 + w * 3.4
    ledge = np.abs((q % 1.0) - 0.5) * 2
    lumps = fbm(x, y * 0.6, z, 0.085, 4, seed) - 0.5
    crack = np.abs(noise(x * 0.16, y * 0.03, z * 0.16, seed + 22) - 0.5) * 2
    soft = fbm(x, y, z, 0.022, 2, seed + 54)
    big = fbm(x, y * 0.35, z, 0.04, 3, seed + 62) - 0.5
    return mix(0.25, 1.15, smooth(0.35, 0.65, soft)) * (smooth(0.1, 0.9, ledge) - 0.5) + 2.6 * lumps + 6.5 * big - 1.3 * smooth(0.13, 0.0, crack)
