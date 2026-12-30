# Read in by coral.py: the road surface, walls, bridges, buildings and props.

COLS = 33


def surface(idx, skin, kind=0):
    """Lay the road along these samples. skin(i, lat) picks between paving, planks and pale stone."""
    u = np.linspace(-1, 1, COLS)
    I = np.repeat(np.asarray(idx)[:, None], COLS, 1)
    lat = np.where(u < 0, u * L.wl[I], u * L.wr[I])
    # Steep steps get their columns bunched up around them
    k = split(I)
    lat = np.where((np.abs(lat - PIER + 0.9) < 1.7), mix(lat, np.where(lat > PIER - 0.9, PIER, PIER - 1.7), k), lat)
    y = L.pos[I, 1] + L.bank[I] * lat + prof(I, lat)
    P = L.pos[I] + L.right[I] * lat[..., None]
    P[..., 1] = y
    du = np.gradient(P, axis=0)
    dv = np.gradient(P, axis=1)
    N = norm(np.cross(dv, du))
    N[N[..., 1] < 0] *= -1
    w = np.clip(np.stack(skin(I, lat), -1), 0, 1)
    C = np.concatenate([w, np.full((*w.shape[:2], 1), 0.5)], -1)
    s = np.arange(len(idx)) * L.ds + L.s[idx[0]]
    U = np.stack([lat, np.repeat(s[:, None], COLS, 1)], -1)
    k = np.arange(I.size).reshape(I.shape)
    a, b, d, e = k[:-1, :-1].ravel(), k[:-1, 1:].ravel(), k[1:, :-1].ravel(), k[1:, 1:].ravel()
    T = np.concatenate([np.stack([a, b, d], 1), np.stack([b, e, d], 1)])
    c.mesh(WAY, (P.reshape(-1, 3), N.reshape(-1, 3), C.reshape(-1, 4), U.reshape(-1, 2), T), 60)
    c.floor(P.reshape(-1, 3), T, N.reshape(-1, 3), kind)


def paving(i, lat):
    """Warm setts, with a pale border and bands across, boards on the pier, sand on the beach."""
    s = L.s[i]
    edge = np.minimum(lat + L.wl[i], L.wr[i] - lat)
    trim = smooth(1.5, 1.2, edge)
    k = split(i)
    boards = k * smooth(PIER - 0.6, PIER - 0.4, lat)
    sand = np.maximum(k * smooth(PIER - 0.4, PIER - 0.6, lat), 0)
    # A gutter of pale stone down the middle of the streets
    st_ = along(i, S['gate'][0], S['piazza'][0], 8)
    # The way in and out of the beach, and the cave, are sand all over
    loose = np.maximum(along(i, S['cave'][0] - 60, S['mouth'][1] + 4, 10) * 1.0, 0)
    loose = np.maximum(loose, along(i, *S['beach'], 12) * (1 - k) * 1.0)
    n_ = fbm(lat * 1.0, 0, s, 0.11, 3, 77)
    creep = smooth(0.35, 0.75, n_ + smooth(4, 0, edge) * 0.3) * along(i, S['hook'][0], S['hook'][0] + 40, 30)
    loose = np.maximum(loose, creep)
    pale = trim * (1 - loose) * (1 - k)
    base = (1 - loose) * (1 - k) * (1 - trim)
    return base, boards, pale


surface(run(land_at + 1, ramp_end + L.len), paving)

# ---- walls you can hit --------------------------------------------------------------

solid_run = run(land_at + 1, ramp_end + L.len)
for side in (-1, 1):
    c.edge(solid_run, side)
# Under the boardwalk
bw = run(BEACH[0] + 2, BEACH[1] - 2)
q = L.pos[bw] + L.right[bw] * (PIER - 0.5)
c.wall(q, L.pos[bw, 1] - 3, L.pos[bw, 1] - 0.55)

# ---- stonework ------------------------------------------------------------------------

m = Mesh()
CREAM, SAND_, STONE_, DARK, WHITE = 0xE9D6AE, 0xD9BE8E, 0xC9AE84, 0x8E7A62, 0xFFF6E4


def base(side, extra=0.0):
    w = (L.wr if side > 0 else L.wl) + extra
    return w, L.pos[:, 1] + L.bank * side * w + prof(ALL, side * w)


def parapet(idx, side, high=0.95, thick=0.5, wall=CREAM, cap=WHITE):
    b = base(side)
    m.sweep(L, idx, [(0, -0.4), (0, high), (thick, high), (thick, -1.4)], wall, side, b)
    m.sweep(L, idx, [(-0.09, high), (-0.09, high + 0.2), (thick + 0.09, high + 0.2), (thick + 0.09, high)], cap, side, b, closed=True)


def posts(idx, side, step, h, r, col, cap=WHITE):
    b = base(side)
    for i in idx[::step]:
        p = L.pos[i] + L.right[i] * side * (b[0][i] + 0.25)
        m.box((p[0], b[1][i] + h / 2 - 0.2, p[2]), (r, h / 2 + 0.2, r), col, L.right[i], L.tan[i], foot=0.7)
        m.box((p[0], b[1][i] + h + 0.1, p[2]), (r + 0.1, 0.1, r + 0.1), cap, L.right[i], L.tan[i])


VIA = run(S['viaduct'][0] + 8, S['rock'][0] + 4)
for side in (-1, 1):
    parapet(VIA, side)
    posts(VIA, side, 8, 1.35, 0.42, CREAM)
    parapet(run(S['rock'][0] + 4, ramp_end - 6), side, 0.8, 0.45)
    posts(run(S['rock'][0] + 4, ramp_end - 6), side, 7, 1.15, 0.36, CREAM)
# The harbour's edge
Q = run(S['hook'][0] + 40, S['gate'][0] + L.len - 2)
b = base(1)
m.sweep(L, Q, [(0, -0.2), (0, 0.42), (0.75, 0.42), (0.75, -9)], [WHITE, WHITE, STONE_, STONE_], 1, b)
for i in Q[::5]:
    p = L.pos[i] + L.right[i] * (b[0][i] + 0.38)
    m.box((p[0], b[1][i] + 0.72, p[2]), (0.2, 0.32, 0.2), 0x2D4A5E, L.right[i], L.tan[i], rough=0.45)
    m.box((p[0], b[1][i] + 1.06, p[2]), (0.29, 0.09, 0.29), 0x2D4A5E, L.right[i], L.tan[i], rough=0.45)
parapet(run(S['hook'][0] - 4, S['hook'][0] + 40), 1, 0.6, 0.6, SAND_, CREAM)


cut = Mesh()


def stone(q, along):
    """A face of cut stone, its courses level. along: which way the wall runs."""
    q = np.asarray(q, float)
    n_ = norm(sum(np.cross(q[i] - q[0], q[i + 1] - q[0]) for i in range(1, len(q) - 1)))
    up_ = np.array([0, 1.0, 0]) if abs(n_[1]) < 0.7 else norm(np.cross(along, n_))
    cut.add(q, n_, (0, 0, 1, 0.5), np.stack([q @ along, q @ up_], 1), [(0, i, i + 1) for i in range(1, len(q) - 1)])


def viaduct(idx, gap=19.0):
    """Arches under a deck: a face each side, soffits, and piers down to whatever is below."""
    s0, s1 = 0, (len(idx) - 1) * L.ds
    # One wide arch stands astride the quay, and the rest share what is left
    low_ = run(S['hook'][0], S['gate'][0] + L.len)
    li, ll, la = L.nearest(L.pos[idx][:, 0], L.pos[idx][:, 2], low_)
    over_ = np.nonzero(np.abs(ll) < L.wl[li] + 1.0)[0]
    mid_, wide_ = (over_[0] + over_[-1]) / 2 * L.ds, (over_[-1] - over_[0]) * L.ds + 22
    a_, b_ = mid_ - wide_ / 2, mid_ + wide_ / 2
    ends = list(np.linspace(s0, a_, max(1, round((a_ - s0) / gap)) + 1)) + list(np.linspace(b_, s1, max(1, round((s1 - b_) / gap)) + 1))
    ends = np.array(ends)
    print('  arch over the quay', round(wide_), 'm')
    half = L.wl[idx] + 0.55
    P, Rt = L.pos[idx], L.right[idx]
    y = P[:, 1]
    s = np.arange(len(idx)) * L.ds
    pier = 1.7
    j_ = np.clip(np.searchsorted(ends, s, 'right') - 1, 0, len(ends) - 2)
    bay = ends[j_ + 1] - ends[j_]
    u = s - ends[j_]                    # metres into the bay
    r = bay / 2 - pier
    e = np.clip(np.abs(u - bay / 2) / r, 0, 1)
    rise = 6.0
    soff = y - 2.1 - rise * (1 - np.sqrt(1 - np.minimum(e, 1) ** 2))
    foot = np.array([ground_at(a[0], a[2]) for a in P]) - 2.5
    foot = np.minimum(np.maximum(foot, -8), y - 2.1)
    at_pier = np.abs(u - bay / 2) >= r
    bot = np.where(at_pier, foot, np.maximum(soff, foot))
    for side in (-1, 1):
        q = P + Rt * (side * half)[:, None]
        top = y + L.bank[idx] * side * half - 0.05
        for a in range(len(idx) - 1):
            z = a + 1
            lo = (bot[a], bot[z]) if at_pier[a] == at_pier[z] else (max(bot[a], soff[a]), max(bot[z], soff[z]))
            f = [(q[a][0], lo[0], q[a][2]), (q[z][0], lo[1], q[z][2]), (q[z][0], top[z], q[z][2]), (q[a][0], top[a], q[a][2])]
            if side < 0:
                f.reverse()
            stone(f, L.tan[idx[a]])
        # A string course below the parapet
    for side in (-1, 1):
        m.sweep(L, idx, [(0.5, -0.75), (0.95, -0.55), (0.95, -0.2), (0.5, -0.1)], WHITE, side, base(side), closed=True)
    for a in range(len(idx) - 1):
        z = a + 1
        if at_pier[a] and at_pier[z]:
            continue
        ya, yz = max(soff[a], foot[a]), max(soff[z], foot[z])
        l = lambda i, sd, yy: (*(P[i] + Rt[i] * sd * half[i])[[0]], yy, (P[i] + Rt[i] * sd * half[i])[2])
        stone([l(a, -1, ya), l(z, -1, yz), l(z, 1, yz), l(a, 1, ya)], Rt[a])
    # The sides of the piers, seen through the arches
    for end_ in ends:
        for sgn in (-1, 1):
            sj = np.clip(end_ + sgn * pier, 0, s1)
            i = int(round(sj / L.ds))
            i = min(max(i, 0), len(idx) - 1)
            w, tt = half[i], L.tan[idx[i]] * sgn
            if foot[i] > soff[i] - 0.5:
                continue
            a_, b_ = P[i] - Rt[i] * w, P[i] + Rt[i] * w
            f = [(a_[0], foot[i], a_[2]), (b_[0], foot[i], b_[2]), (b_[0], soff[i], b_[2]), (a_[0], soff[i], a_[2])]
            nrm = np.cross(np.subtract(f[1], f[0]), np.subtract(f[2], f[0]))
            stone(f if nrm @ tt > 0 else f[::-1], Rt[i])


top = g.top()


def ground_at(x, z):
    i, j = int(np.clip(round(x - g.lo[0]), 0, g.dim[0] - 1)), int(np.clip(round(z - g.lo[2]), 0, g.dim[2] - 1))
    return top[i, j]


viaduct(VIA)

# ---- patterns laid into the road ---------------------------------------------------------

inlay = Mesh()


def on_road(s, lat, up=0.022):
    x = (np.asarray(s) % L.len) / L.ds
    i = x.astype(int) % n
    j, f = (i + 1) % n, (x % 1)[..., None]
    P = L.pos[i] * (1 - f) + L.pos[j] * f
    Rr = L.right[i] * (1 - f) + L.right[j] * f
    y = lambda k: L.bank[k] * lat + prof(k, lat)
    P = P + Rr * np.asarray(lat)[..., None]
    P[..., 1] += y(i) * (1 - f[..., 0]) + y(j) * f[..., 0] + up
    return P


def ribbon(s, a, b, col, alpha=0.6, up=0.022):
    """A strip of colour from a to b across the road, along the distances s."""
    s = np.asarray(s, float)
    a, b = np.broadcast_to(a, s.shape), np.broadcast_to(b, s.shape)
    p = np.stack([on_road(s, a, up), on_road(s, b, up)], 1).reshape(-1, 3)
    c_ = np.concatenate([np.broadcast_to(rgb(col), (len(p), 3)), np.full((len(p), 1), alpha)], 1)
    i = np.arange(len(s) - 1) * 2
    inlay.add(p, UP, c_, (0.7, 0), np.concatenate([np.stack([i, i + 1, i + 2], 1), np.stack([i + 1, i + 3, i + 2], 1)]))


def blot(s, lat, pts, col, alpha=0.7):
    """A flat shape on the road: points (along, across) about a spot."""
    pts = np.asarray(pts, float)
    p = on_road(s + pts[:, 0], lat + pts[:, 1], 0.028)
    c_ = np.concatenate([np.broadcast_to(rgb(col), (len(p), 3)), np.full((len(p), 1), alpha)], 1)
    m_ = len(p)
    area = sum(pts[i, 0] * pts[(i + 1) % m_, 1] - pts[(i + 1) % m_, 0] * pts[i, 1] for i in range(m_))
    t_ = [(0, i + 1, i) if area > 0 else (0, i, i + 1) for i in range(1, m_ - 1)]
    inlay.add(p, UP, c_, (0.7, 0), t_)


ln = L.len
TEAL, CORAL_, INK, GOLD_ = 0x1F7F8C, 0xE0583E, 0x24505E, 0xF5B83A
# Waves along the promenade, like the pavements of old harbours
sq_ = np.arange(ln - 74, ln + S['gate'][0] - 6, 0.5)
for side in (-1, 1):
    for k in range(3):
        mid_ = side * (6.55 - 1.25 * k) + 0.42 * np.sin(sq_ * 2 * math.pi / 6)
        ribbon(sq_, mid_ - 0.27, mid_ + 0.27, TEAL, 0.62)
# A rose of the winds before the start
for k in range(16):
    a, l_ = 2 * math.pi * k / 16, (4.4 if k % 4 == 0 else 3.3 if k % 2 == 0 else 2.2)
    d_, e_ = np.array([math.cos(a), math.sin(a)]), np.array([-math.sin(a), math.cos(a)])
    for q_, c_ in ((1, INK), (-1, 0xFFF3DC)):
        blot(16, 0, [d_ * 0.0, d_ * 0.9 + e_ * q_ * 0.45, d_ * l_], c_, 0.8)
# Diamonds down the streets, and a stripe either side
ss = np.arange(S['gate'][0] - 4, S['piazza'][0] + 8, 1.0)
for side in (-1, 1):
    ribbon(ss, side * 4.75, side * 5.05, CORAL_, 0.6)
for s_ in np.arange(S['gate'][0], S['piazza'][0] + 4, 4.5):
    blot(s_, 0, [(-1.5, 0), (0, 0.8), (1.5, 0), (0, -0.8)], CORAL_, 0.62)
    blot(s_ + 2.25, 0, [(-0.55, 0), (0, 0.32), (0.55, 0), (0, -0.32)], TEAL, 0.62)
# Rings round the fountain
FOUNT = S['piazza'][0] + 1
FP = on_road(np.array([FOUNT]), np.array([0.0]), 0)[0]


def ring_at(r0, r1, col, alpha, parts=96, every=1, twist=0.0):
    for k in range(0, parts, every):
        a0, a1 = 2 * math.pi * k / parts, 2 * math.pi * (k + 1) / parts
        q_ = [FP + np.array([r * math.cos(a + (twist if r == r1 else 0)), 0.03, r * math.sin(a + (twist if r == r1 else 0))]) for r, a in ((r0, a0), (r1, a0), (r1, a1), (r0, a1))]
        c_ = [(*rgb(col), alpha)] * 4
        q_ = np.array(q_)
        i_, l_, a_ = L.nearest(q_[:, 0], q_[:, 2], run(*S['piazza']))
        q_[:, 1] = on_road(L.s[i_] + a_, l_, 0.03)[:, 1]
        inlay.add(q_, UP, c_, (0.7, 0), [(0, 2, 1), (0, 3, 2)])


ring_at(6.4, 7.0, TEAL, 0.65)
ring_at(7.4, 10.6, CORAL_, 0.55, 40, 2, 0.12)
ring_at(11.0, 11.5, TEAL, 0.65)
ring_at(11.9, 14.6, 0xFFF3DC, 0.5, 56, 2, -0.1)
# Chequers along the viaduct, chevrons round the rock
for side in (-1, 1):
    for k, s_ in enumerate(np.arange(S['viaduct'][0] + 14, S['rock'][0], 1.6)):
        for j in range(2):
            if (k + j) % 2 == 0:
                blot(s_, side * (5.95 - 0.8 * j), [(-0.8, -0.4), (0.8, -0.4), (0.8, 0.4), (-0.8, 0.4)], TEAL, 0.55)
for s_ in np.arange(S['rock'][0] + 4, ramp_end - 30, 7.5):
    for q_ in (-1, 1):
        blot(s_, 0, [(0, 0), (-1.7, q_ * 2.1), (-0.6, q_ * 2.1), (1.1, 0)], CORAL_, 0.55)

# ---- stones along the bends -----------------------------------------------------------------

for i in ALL[::2]:
    if L.flags[i] & (GAP | INDOOR) or sec[i] in ('beach', 'piazza', 'mouth'):
        continue
    if abs(L.curv[i]) > 0.012:
        side = np.sign(L.curv[i])
        w_ = (L.wr if side > 0 else L.wl)[i] - 0.32
        j = (i + 1) % n
        p_ = [L.pos[k] + L.right[k] * side * w_ for k in (i, j)]
        y_ = [L.pos[k][1] + L.bank[k] * side * w_ + 0.02 for k in (i, j)]
        mid_ = (p_[0] + p_[1]) / 2
        m.box((mid_[0], sum(y_) / 2 + 0.14, mid_[2]), (0.3, 0.17, L.ds * 0.96), (0xE0483A, 0xFFF6E4)[(i // 2) % 2], L.right[i], L.tan[i] + UP * L.grade[i], rough=0.5, foot=0.8)

# ---- the town ---------------------------------------------------------------------------

VILLA = {'villa0': 3.6, 'villa1': 3.2, 'villa2': 3.4, 'villa3': 4.2, 'villa4': 3.0, 'villa5': 3.8, 'villa6': 3.4, 'villa7': 4.4}
DEEP_ = 3.4
names_ = list(VILLA)
# Nobody builds on the road
for i in ALL[::3]:
    if not L.flags[i] & (GAP | INDOOR | DECK):
        w_ = (L.wl[i] + L.wr[i]) / 2
        c.taken.append((L.pos[i][[0, 2]] + L.right[i][[0, 2]] * (L.wr[i] - L.wl[i]) / 2, L.right[i][[0, 2]], L.tan[i][[0, 2]], w_ - 0.05, 2.4))
for i in deck[::4]:
    if L.pos[i][1] - ground_at(L.pos[i][0], L.pos[i][2]) < 20:
        c.taken.append((L.pos[i][[0, 2]], L.right[i][[0, 2]], L.tan[i][[0, 2]], L.wl[i] + 1.2, 3.4))
covered = np.zeros((n, 2), bool)
last = [None]


def villa(name, p_, facing, sc=1.0, pad=0.0, steep=16):
    w_, d_ = VILLA[name] * sc, DEEP_ * sc
    x_ = np.array([-facing[2], 0, facing[0]])
    if not c.fits(p_, x_, (w_, d_), pad):
        return False
    lo = min(ground_at(p_[0] + a * x_[0] * w_ + b * facing[0] * d_, p_[2] + a * x_[2] * w_ + b * facing[2] * d_) for a in (-1, 1) for b in (-1, 1))
    if lo < 1.5 or p_[1] - lo > steep:
        c.taken.pop()
        return False
    if p_[1] - lo > 3.5:
        m.box((p_[0], (p_[1] + lo) / 2 - 1.6, p_[2]), (w_ * 0.99, (p_[1] - lo) / 2 + 0.6, d_ * 0.99), 0xDCC39A, x_, facing, foot=0.6)
    c.prop(name, p_, turned(facing), sc)
    return True


def terrace(a, b, side, sc0=1.0, off=0.25, pool=names_):
    """Houses shoulder to shoulder along the wall of the road."""
    s_ = a
    while s_ < b:
        nm = R.choice([k for k in pool if k not in last])
        for sc in (sc0 * R.uniform(0.98, 1.1), sc0 * 0.92):
            w_ = VILLA[nm] * sc
            P_, T_, Rr_, bk, _h = L.frame(s_ + w_)
            i = int(((s_ + w_) % ln) / L.ds) % n
            wall_ = (L.wr if side > 0 else L.wl)[i]
            # Corners swing into the road where it bends towards the house
            swing = max(0, -L.curv[i] * side) * 0 + max(0, L.curv[i] * side) * 0
            belly = w_ * w_ * abs(L.curv[i]) / 2 if L.curv[i] * side < 0 else 0
            q_ = P_ + Rr_ * side * (wall_ + DEEP_ * sc + off + belly)
            q_[1] = min(P_[1] + side * bk * wall_, L.frame(s_)[0][1] + 0.3, L.frame(s_ + 2 * w_)[0][1] + 0.3) - 0.05
            if villa(nm, q_, -Rr_ * side, sc):
                covered[L.within(s_ - 0.5, s_ + 2 * w_ + 0.5), (side + 1) // 2] = True
                last[:] = ([nm] + last)[:3]
                s_ += 2 * w_ + 0.06
                break
        else:
            s_ += 1.0


# Landmarks first
def landmark(name, p_, facing, half, sc=1.0):
    x_ = np.array([-facing[2], 0, facing[0]])
    c.taken.append((np.asarray(p_)[[0, 2]], x_[[0, 2]], np.asarray(facing)[[0, 2]], half[0] * sc, half[1] * sc))
    c.prop(name, p_, turned(facing), sc)


GATE = S['street'][0] - 17
P_, T_, Rr_, _b, _h = L.frame(GATE)
landmark('clocktower', P_ - UP * 0.1, -T_, (13.9, 4.0))
for sd in (-1, 1):
    covered[L.within(GATE - 4, GATE + 4), (sd + 1) // 2] = True
    q_ = [P_ + Rr_ * sd * a + T_ * b for a, b in ((8.0, -3.6), (8.0, 3.6))]
    c.wall(q_, P_[1] - 3, P_[1] + 8)
P_, T_, Rr_, _b, _h = L.frame(S['piazza'][0] - 2)
q_ = P_ + Rr_ * (18.0 + 5.4)
landmark('church', q_ + UP * 0.35, -Rr_, (10.6, 7.6))
covered[L.within(S['piazza'][0] - 12, S['piazza'][0] + 9), 1] = True
c.prop('fountain', FP - UP * 0.02, 0.3, 0.95)
c.wall([FP + 5.05 * np.array([math.cos(a), 0, math.sin(a)]) for a in np.linspace(0, 2 * math.pi, 24, endpoint=False)], FP[1] - 2, FP[1] + 4, closed=True)
c.mark('island', FOUNT, 0, 5.05)

terrace(ln - 80, ln + S['gate'][0] + 14, -1, 1.06)
terrace(S['gate'][0] + 14, GATE - 4, -1)
terrace(S['gate'][0] + 26, GATE - 4, 1)
terrace(GATE + 5, S['piazza'][0] + 40, 1)
terrace(GATE + 5, S['piazza'][0] + 40, -1)
terrace(S['piazza'][0] + 40, S['viaduct'][0] + 6, -1)
terrace(S['piazza'][0] + 40, S['viaduct'][0] + 6, 1)
terrace(S['hook'][0] + 6, ln - 84, -1, 0.95)
# The rest climbs the hill in rows
for z in np.arange(-19, -200, -10.2):
    x = -92 + R.uniform(0, 5)
    while x < 150:
        nm = R.choice(names_)
        q_ = np.array([x, 0, z + R.uniform(-1.2, 1.2)])
        q_[1] = ground_at(q_[0], q_[2]) + 0.4
        a = R.uniform(-0.12, 0.12)
        thin = 1.0 if z > -128 else 0.5 if z > -160 else 0.25
        if R.random() < thin and villa(nm, q_, np.array([math.sin(a), 0, math.cos(a)]), R.uniform(0.9, 1.05), 0.12, 7):
            x += VILLA[nm] * 2.1
        else:
            x += 2.0

# Where nobody built, a garden wall with something growing over it
for side in (-1, 1):
    idx = [i for i in run(S['gate'][0] - 12, S['viaduct'][0] + 9) if not covered[i, (side + 1) // 2]]
    runs = []
    for i in idx:
        if runs and i == runs[-1][-1] + 1:
            runs[-1].append(i)
        else:
            runs.append([i])
    for r_ in runs:
        r_ = [max(r_[0] - 1, 0)] + r_ + [r_[-1] + 1]
        parapet(np.array(r_), side, 1.15, 0.55)
        for i in r_[1:-1:4]:
            w_ = (L.wr if side > 0 else L.wl)[i]
            q_ = L.pos[i] + L.right[i] * side * (w_ + 0.28)
            q_[1] += L.bank[i] * side * w_ + 1.3
            c.prop('pot', q_, R.uniform(0, 6), 0.62)
k = run(S['hook'][0] - 4, ln - 74)
for r_ in np.split(k, np.nonzero(np.diff(covered[k, 0].astype(int)))[0] + 1):
    if not covered[r_[0], 0] and len(r_) > 2:
        parapet(r_, -1, 0.7, 0.6, SAND_, CREAM)


def beside(s_, side, off, up=0.0):
    P_, T_, Rr_, bk, _h = L.frame(s_)
    i = int((s_ % ln) / L.ds) % n
    w_ = (L.wr if side > 0 else L.wl)[i]
    q_ = P_ + Rr_ * side * (w_ + off)
    q_[1] = P_[1] + side * bk * w_ + up
    return q_, T_, Rr_


# Washing and bunting over the streets
for k_, s_ in enumerate(np.arange(S['gate'][0] + 8, S['piazza'][0] - 14, 13.0)):
    if abs(s_ - GATE) < 9:
        continue
    P_, T_, Rr_, _b, _h = L.frame(s_)
    wide_ = L.wl[int(s_ / L.ds)] + L.wr[int(s_ / L.ds)] + 0.9
    c.prop(('washing0', 'bunting', 'washing1', 'bunting')[k_ % 4], P_ + UP * (8.6 + 0.9 * (k_ % 3)), turned(T_) + R.uniform(-0.08, 0.08), (wide_ / 14, 1, 1))
for a in range(8):
    # From the fountain's lamp to the roofs
    b = 2 * math.pi * a / 8 + 0.25
    q_ = FP + np.array([math.cos(b) * 11.2, 9.4, math.sin(b) * 11.2])
    c.prop('bunting', q_, -b, (0.98, 1, 1))
# Street cafes against the walls of the piazza
for k_, (ds_, sd) in enumerate(((-16, -1), (-9, -1), (-2, -1), (5, -1), (12, -1), (14, 1), (20, 1))):
    s_ = S['piazza'][0] + ds_
    q_, T_, Rr_ = beside(s_, sd, -1.35)
    c.prop(f'cafe{k_ % 3}', q_, R.uniform(0, 6))
# One low wall runs past them all, easing in and out, so that nobody gets caught between two tables
for sd, a_, b_ in ((-1, -16, 12), (1, 14, 20)):
    front = [beside(S['piazza'][0] + a_ - 6, sd, 0.3)[0]] + [beside(S['piazza'][0] + x_, sd, -2.3)[0] for x_ in np.arange(a_ - 1, b_ + 1.1, 2)] + [beside(S['piazza'][0] + b_ + 6, sd, 0.3)[0]]
    c.wall(front, FP[1] - 1, FP[1] + 3)
# Lamps on the quay, with palms between them
for k_, s_ in enumerate(np.arange(ln - 76, ln + S['gate'][0] - 8, 15.0)):
    q_, T_, Rr_ = beside(s_, 1, 0.4, 0.4)
    c.prop('lamp', q_, turned(Rr_))

# ---- the harbour ---------------------------------------------------------------------------

def boat(name, x, z, yaw, sc=1.0, rate=0.9):
    c.prop(name, (x, 0, z), yaw, sc, move=1, args=(rate, 0, 0, 0))


for k_, x in enumerate((-30, 2, 34, 66, 92)):
    for j in range(2 + k_ % 2):
        c.prop('jetty', (x, 2.55, 13.4 + 7.8 * j), 0)
    for sd in (-1, 1):
        boat(('trawler', 'boat', 'rowboat')[(k_ * 2 + (sd > 0)) % 3], x + sd * 4.4, 17 + R.uniform(0, 6), R.uniform(-0.1, 0.1) + (math.pi if R.random() < 0.5 else 0))
boat('tallship', 18, 39, 1.15, 1.0, 0.5)
boat('tallship', 104, 36, 2.6, 0.85, 0.5)
boat('tallship', -34, 104, 0.5, 1.0, 0.5)
for x, z in ((50, 34), (-14, 27), (-4, 88), (30, 100), (-60, 70), (-76, 48), (132, 30), (150, 70), (10, 178), (-40, 210), (-215, -10), (-232, -40), (-222, 14)):
    boat(R.choice(('boat', 'trawler', 'boat', 'rowboat')), x, z, R.uniform(0, 6))
for k_ in range(14):
    q_, T_, Rr_ = beside(BEACH[0] + 4 + k_ * 8.5, -1, 1.2)
    boat('buoy', q_[0], q_[2], 0, 0.9, 1.7)
for k_ in range(5):
    c.prop('dolphin', (-52 + k_ * 5, 0, 118 + 5 * math.sin(k_ * 2)), 1.6, 1.2, move=4, args=(12, 2, 4.2, k_ * 0.5))
for k_ in range(12):
    c.prop('gull', (R.uniform(-70, 110), R.uniform(16, 34), R.uniform(0, 90)), 0, 1, move=3, args=(R.uniform(7, 16), R.uniform(0, 6), R.uniform(0.35, 0.6), 0))
c.prop('lighthouse', (ROCK[0], ground_at(*ROCK) - 0.5, ROCK[1]), 0.6, 1.9)

# ---- the cave --------------------------------------------------------------------------------

def lamp(p_, col, lumens, reach):
    c.prop('@lamp', p_, scale=(*rgb(col),), args=(lumens, reach, 0, 0))


P_, T_, Rr_, _b, _h = L.frame(WRECK)
c.prop('wreckhull', P_ + UP * 0.1, turned(T_), (0.94, 1, 1))
for u_ in (-7.5, 7.5):
    lamp(P_ + T_ * u_ + UP * 5.2, 0xFFA850, 2_600_000, 26)
HUES = (0x35E8E0, 0xFF6FC0, 0xFFC04A)
for k_, s_ in enumerate(np.arange(S['cave'][0] - 2, WRECK - 17, 7.5)):
    for sd in (-1, 1):
        q_, T_, Rr_ = beside(s_ + 3 * (sd > 0), sd, R.uniform(0.4, 1.4))
        i = int((s_ % ln) / L.ds) % n
        q_[1] += prof(i, L.wl[i]) - 0.3
        hue = 0 if (k_ + (sd > 0)) % 3 else 1
        c.prop(f'crystal{hue}', q_, R.uniform(0, 6), R.uniform(0.9, 1.7), tilt=0.0)
        if k_ % 2 == (sd > 0):
            lamp(q_ + UP * 3 - Rr_ * sd * 1.5, HUES[hue], 1_500_000, 26)
q_, T_, Rr_ = beside(WRECK - 21, 1, -0.4)
c.prop('treasure', q_, turned(-Rr_), 1.1)
lamp(q_ + UP * 2.4 - Rr_, 0xFFC860, 700_000, 14)

# ---- the beach ---------------------------------------------------------------------------------

for k_, s_ in enumerate(np.arange(BEACH[0] + 2, BEACH[1] + 6, 8.6)):
    nm = ('tikibar', 'boards', 'umbrella0', 'tikibar', 'umbrella1', 'tower')[k_ % 6]
    q_, T_, Rr_ = beside(s_, 1, {'tikibar': 3.6, 'tower': 3.4}.get(nm, 1.8))
    q_[1] = max(ground_at(q_[0], q_[2]), 1.4)
    c.prop(nm, q_, turned(-Rr_) + (math.pi if nm.startswith('umb') else 0), 1.15)
    c.taken.append((q_[[0, 2]], Rr_[[0, 2]], T_[[0, 2]], 3, 3))
# Posts and rope along the boardwalk
rb = run(BEACH[0] - 4, BEACH[1] + 2)
b_ = base(1, -0.05)
for i in rb[::3]:
    q_ = L.pos[i] + L.right[i] * b_[0][i]
    m.box((q_[0], b_[1][i] + 0.35, q_[2]), (0.13, 0.85, 0.13), 0xFFF6E4, L.right[i], L.tan[i], foot=0.8)
m.sweep(L, rb, [(-0.05, 0.72), (-0.05, 0.86), (0.05, 0.86), (0.05, 0.72)], 0x2B9EB3, 1, b_, closed=True)
m.sweep(L, rb, [(-0.05, 0.32), (-0.05, 0.44), (0.05, 0.44), (0.05, 0.32)], 0x2B9EB3, 1, b_, closed=True)
# The boardwalk's seaward edge stands on piles
b_ = (np.full(n, PIER - 0.35), L.pos[:, 1])
m.sweep(L, bw, [(0.0, 0.03), (-0.22, 0.03), (-0.22, -0.34), (0.0, -0.34)], [0xFFF6E4, 0xFFF6E4, 0x8E6A48, 0x8E6A48], 1, b_, closed=True)
for i in bw[::3]:
    q_ = L.pos[i] + L.right[i] * (PIER - 0.62)
    m.box((q_[0], L.pos[i][1] - 1.2, q_[2]), (0.16, 1.25, 0.16), 0x9A7450, L.right[i], L.tan[i], foot=0.6)

# ---- what grows ------------------------------------------------------------------------------------

def dist_road(x, z):
    i, lat, al = L.nearest(np.array([x]), np.array([z]), ALL)
    return abs(lat[0]) - L.wr[i[0]] if abs(al[0]) < 3 else 99, i[0]


def plant(names, count, box_, ok, size=(0.85, 1.3), half=1.2, tries=9):
    done = 0
    for _ in range(count * tries):
        if done >= count:
            break
        x, z = R.uniform(box_[0], box_[2]), R.uniform(box_[1], box_[3])
        inn = g.lo[0] + 4 < x < g.x[-1] - 4 and g.lo[2] + 4 < z < g.z[-1] - 4
        y = ground_at(x, z) if inn else float(far(np.array([[x]]), np.array([[z]]))[0, 0])
        if not ok(x, y, z) or inn and dist_road(x, z)[0] < 2.2:
            continue
        if inn and max(abs(ground_at(x + 2, z) - y), abs(ground_at(x, z + 2) - y)) > 2.4:
            continue
        if c.fits((x, y, z), (1, 0, 0), (half, half)):
            c.prop(R.choice(names), (x, y - 0.1, z), R.uniform(0, 6.28), R.uniform(*size))
            done += 1


PINES, SLIM = ['tree.pine0', 'tree.pine1'], ['tree.slim0', 'tree.slim1', 'tree.slim1']
plant(SLIM, 60, (-96, -190, 150, -20), lambda x, y, z: y > 4, half=0.9)
plant(PINES + ['tree'] * 3, 130, (-250, -192, 165, -84), lambda x, y, z: y > 4.6, half=2.6)
plant(['palm0', 'palm1', 'palm2'], 44, (-215, -110, -98, 40), lambda x, y, z: 2.0 < y < 8, half=1.6)
plant(PINES + SLIM, 34, (-215, 40, -92, 160), lambda x, y, z: y > 9, half=2.2)
plant(PINES[:1] + ['bush'], 16, (40, 70, 116, 140), lambda x, y, z: y > 33, (0.6, 0.9), 1.8)
plant(PINES + ['tree'] * 4, 230, (-420, -430, 330, -196), lambda x, y, z: y > 6, (1.3, 2.3), 3)
plant(['bush'], 110, (-215, -150, 160, 40), lambda x, y, z: y > 3.4, (0.7, 1.4), 1.0)

c.mesh(SOLID, m, 60)
c.mesh(PAINT, inlay, 60)
c.mesh(WAY, cut, 60)

# ---- marks ---------------------------------------------------------------------------------

c.mark('glide', ramp_end - 11, 0, land_at + 4)
c.mark('low', BEACH[0], PIER - 0.7, BEACH[1])


def boxes(s_, *lats):
    for l_ in lats:
        c.mark('box', s_, l_)


boxes(70, -4.8, -1.6, 1.6, 4.8)
boxes(FOUNT + 0, -11.5, -8.5, 8.5, 11.5)
boxes(S['rock'][0] + 44, -4.2, -1.4, 1.4, 4.2)
boxes(S['cave'][0] + 44, -5.0, 0, 5.0)
boxes(BEACH[0] + 62, 2.4, 5.4, 8.4)
boxes(BEACH[0] + 50, -5, -9)
for s_, d_ in ((100, 3.6), (S['street'][0] + 96, -2.6), (S['viaduct'][0] + 62, 3.4), (S['viaduct'][0] + 118, -3.4), (ramp_end - 32, 0),
               (S['cave'][0] + 66, 5.4), (S['mouth'][0] + 18, 0), (BEACH[0] + 26, -6), (BEACH[0] + 78, -6.8), (BEACH[0] + 38, 5), (S['hook'][0] + 62, -3.4)):
    c.mark('pad', s_, d_)
# Kickers: a plank off the sand onto the boardwalk, and trick ramps
for s_, d_, half_, l_, h_ in ((BEACH[0] + 88, -5.0, 2.6, 9, 2.3), (BEACH[0] + 84, 6.0, 2.4, 8, 1.5), (S['viaduct'][0] + 86, 0, 2.4, 8, 1.4), (S['street'][0] + 60, 2.6, 2.0, 7, 1.2)):
    c.mark('ramp', s_, d_, half_, l_, h_)
fl = land_at - ramp_end
for u_, d_, y_ in ((0.16, -4, 0.5), (0.34, 5, 1.6), (0.52, 0, 0.4), (0.7, -5, -0.8), (0.86, 3, 0)):
    c.mark('hoop', ramp_end + fl * u_, d_, y_)

# The sea map wants the ground under an arch, not the arch
air_ = (g.d > 0) & (g.y[None, :, None] > 0.4) & (g.y[None, :, None] < 2.6)
below = g.d[:, :int(np.searchsorted(g.y, 2.6)), :] < 0
kb = below.shape[1] - 1 - np.argmax(below[:, ::-1, :], 1)
low_top = np.where(air_.any(1), np.where(below.any(1), g.y[kb] + 0.5, -8), top)
c.save(low_top, (g.lo[0], g.lo[2]), 1.0, np.clip(g.sample(light, np.stack([g.X, np.minimum(top, 49) + 1.6, g.Z], -1).reshape(-1, 3)).reshape(top.shape), 0, 1))
