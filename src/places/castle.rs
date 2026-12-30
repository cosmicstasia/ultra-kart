//! A castle in the last warm light of a fair day, for battles. The stonework is drawn from the same
//! solids that karts bump into.
use super::*;
use crate::arena::{self, *};

pub const LOOK: Look = Look {
    packs: &["sky", "desert", "meadow"],
    air: &[(Air::Birds, 0.35), (Air::Wind, 0.25)],
    top: (0x3F86DC, 1.15),
    horizon: (0xFFE0B0, 1.35),
    below: (0xB59A78, 0.7),
    sun: Vec3::new(-0.62, 0.5, 0.46),
    disc: 0.9988,
    sun_col: (0xFFE2AE, 1.),
    cloud: (0xFFF0DC, 2.3),
    cover: 0.36,
    light: (12500., 0xFFE0B4),
    fog: 0xF2D3AE,
    fog_sun: (0xFFE9C4, 0.45),
    fog_far: 900.,
    env: 1050.,
    exposure: 0.1,
    land: [skin(DIRT, 0xC49A66, 0xA87E50, 5.), skin(GRASS, 0x8CBF4A, 0x5C9A3C, 4.), skin(BRICK, 0xE2C190, 0xC49E72, 5.5).joint(0.7), skin(STONE, 0xCDB592, 0xAE9880, 4.4).joint(1.)],
    dust: [0.8, 0.66, 0.46],
    ..look::BASE
};

const HI: f32 = 6.;
const HALF: f32 = 56.;
const BLUE: u32 = 0x1F6FB5;
const RED: u32 = 0xD23B34;
const GOLD: u32 = 0xF2B632;
const CREAM: u32 = 0xFFF1D2;

/// Pillars down one side of an arcade, `x` being its open edge.
const fn pillar(x: f32, z: f32) -> Solid {
    block([x - 0.8, z - 1.1, x + 0.8, z + 1.1], HI - 0.1)
}
const fn hedge(edges: [f32; 4]) -> Solid {
    block(edges, 2.3).of(Stuff::Hedge)
}
const fn thing(x: f32, z: f32, r: f32, high: f32) -> Solid {
    round(x, z, r, high).of(Stuff::Unseen)
}
const STALLS: [(f32, f32, f32); 3] = [(18., -33., -PI / 2.), (27., -20.5, 0.), (37.5, -20.5, 0.)];
const TREES: [(f32, f32); 4] = [(17., 23.), (-14., 39.), (13., -40.), (-42., -12.)];
const HAY: [(f32, f32, f32); 3] = [(23., 30., 0.4), (39.5, 14.5, 2.1), (30.5, 16.5, 3.9)];
const WELL: (f32, f32) = (35., 26.);
const FOUNTAIN: (f32, f32) = (-26., 28.);
const TOWER: f32 = 7.;

static KEEP: ArenaDef = ArenaDef {
    half: (HALF, HALF),
    solids: &[
        // The ring of ramparts: solid to north and south, arcades beneath to east and west
        block([-HALF, -HALF, HALF, -46.], HI),
        block([-HALF, 46., HALF, HALF], HI),
        deck([-HALF, -46., -46., 46.], 4.8, HI),
        deck([46., -46., HALF, 46.], 4.8, HI),
        pillar(-46.8, -36.9), pillar(-46.8, -24.6), pillar(-46.8, -12.3), pillar(-46.8, 0.), pillar(-46.8, 12.3), pillar(-46.8, 24.6), pillar(-46.8, 36.9),
        pillar(46.8, -36.9), pillar(46.8, -24.6), pillar(46.8, -12.3), pillar(46.8, 0.), pillar(46.8, 12.3), pillar(46.8, 24.6), pillar(46.8, 36.9),
        // The outer wall
        block([-60., -60., 60., -HALF], HI + 1.1),
        block([-60., HALF, 60., 60.], HI + 1.1),
        block([-60., -HALF, -HALF, HALF], HI + 1.1),
        block([HALF, -HALF, 60., HALF], HI + 1.1),
        round(-57.5, -57.5, TOWER, 14.),
        round(57.5, -57.5, TOWER, 14.),
        round(-57.5, 57.5, TOWER, 14.),
        round(57.5, 57.5, TOWER, 14.),
        // Up to them from two corners
        ramp_x([-46., -46., -22., -38.], HI, 0.),
        ramp_x([22., 38., 46., 46.], 0., HI),
        // The keep, with a crossroads underneath
        block([-14., -14., -4.5, -4.5], HI),
        block([4.5, -14., 14., -4.5], HI),
        block([-14., 4.5, -4.5, 14.], HI),
        block([4.5, 4.5, 14., 14.], HI),
        deck([-4.5, -14., 4.5, 14.], 4.6, HI),
        deck([-14., -4.5, -4.5, 4.5], 4.6, HI),
        deck([4.5, -4.5, 14., 4.5], 4.6, HI),
        Solid { low: 4.6, ..round(0., 0., 1.7, 9.).of(Stuff::Unseen) },
        ramp_x([-36., 5., -14., 13.], 0., HI),
        ramp_x([14., -13., 36., -5.], HI, 0.),
        // Bridges from the keep to the ramparts
        deck([-4., -46., 4., -14.], 4.9, HI),
        deck([-4., 14., 4., 46.], 4.9, HI),
        // A corner of the court each for the garden, the market, the fountain and the yard
        hedge([-40., -32., -27., -30.4]),
        hedge([-40., -30.4, -38.4, -21.]),
        hedge([-20., -32., -18.4, -18.]),
        hedge([-31., -19.6, -20., -18.]),
        block([15.9, -35.7, 19.8, -30.3], 3.2).of(Stuff::Unseen),
        block([24.3, -22.7, 29.7, -18.8], 3.2).of(Stuff::Unseen),
        block([34.8, -22.7, 40.2, -18.8], 3.2).of(Stuff::Unseen),
        thing(FOUNTAIN.0, FOUNTAIN.1, 4.6, 1.),
        thing(FOUNTAIN.0, FOUNTAIN.1, 1., 4.2),
        thing(WELL.0, WELL.1, 1.7, 3.4),
        thing(HAY[0].0, HAY[0].1, 1.7, 3.),
        thing(HAY[1].0, HAY[1].1, 1.7, 3.),
        thing(HAY[2].0, HAY[2].1, 1.7, 3.),
        thing(TREES[0].0, TREES[0].1, 0.7, 4.),
        thing(TREES[1].0, TREES[1].1, 0.7, 4.),
        thing(TREES[2].0, TREES[2].1, 0.7, 4.),
        thing(TREES[3].0, TREES[3].1, 0.7, 4.),
    ],
    boxes: &[
        (-9., HI, -9.), (9., HI, -9.), (-9., HI, 9.), (9., HI, 9.),
        (-26., HI, -51.), (26., HI, -51.), (-26., HI, 51.), (26., HI, 51.), (-51., HI, 0.), (51., HI, 0.),
        (0., 0., -29.), (0., 0., 29.), (-29., 0., -25.), (29., 0., -30.), (28., 0., 23.), (-36., 0., 20.),
        (-51.5, 0., -18.5), (-51.5, 0., 18.5), (51.5, 0., -18.5), (51.5, 0., 18.5),
    ],
    spawns: &[(-41., 0., -2.), (41., 0., 2.), (-8., 0., -36.), (8., 0., 36.), (-36., HI, -51.), (36., HI, 51.), (51., HI, -30.), (-51., HI, 30.)],
    springs: &[(41., -31.), (-41., 31.)],
    pads: &[(-51.5, 2.5), (51.5, 2.5), (0., 2.5)],
    scenes: [
        [(2., 25., 74.), (-12., 19., 60.), (0., 4., 0.), (-4., 3., 0.)],
        [(-43., 2.6, 42.), (-36., 3.4, 43.), (-24., 2.4, 26.), (-22., 2.6, 22.)],
        [(-2.5, 10.5, -42.), (2.5, 9.4, -30.), (0., 6.5, 0.), (0., 7., 0.)],
        [(43., 3.2, -42.), (36., 2.4, -41.), (24., 1.4, -24.), (18., 2., -20.)],
    ],
};

pub const COURTYARD: TrackDef = TrackDef {
    name: "Castle Courtyard",
    blurb: "Ramparts above, arcades below, and a keep in the middle",
    arena: Some(&KEEP),
    look: &LOOK,
    place: courtyard,
    tune: Tune { bpm: 156., root: 62., chords: [0., 0., 10., 5., 0., 0., 3., 10.], seed: 1066, kick: &[0, 6, 8, 14], bass: &[0, 3, 6, 8, 11, 14], lead: Lead::Brass, minor: true, perc: Perc::Hands, mode: DORIAN, hook: &[(0, 0), (3, 4), (4, 7), (8, 6), (11, 4), (14, 5), (16, 4), (19, 2), (20, 3), (24, 1), (28, 0)], comp: Comp::Strum, solo: Lead::Flute, ..BASE_TUNE },
    ..BASE
};

/// Weights for the ground shader: earth, grass, dressed stone and paving. Less than full is in shadow.
fn wall(k: f32) -> Col {
    [0., 0., k, 0.]
}

/// A flat patch cut into pieces of about `cell` metres, so that its colours can vary.
fn sheet(m: &mut Mb, q: [Vec3; 4], cell: f32, col: impl Fn(Vec3) -> Col) {
    let n = [(q[1] - q[0]).length(), (q[3] - q[0]).length()].map(|l| (l / cell).ceil().max(1.) as u32);
    let normal = (q[1] - q[0]).cross(q[3] - q[0]).normalize_or(Vec3::Y);
    let b = m.len() as u32;
    for j in 0..=n[1] {
        for i in 0..=n[0] {
            let (u, v) = (i as f32 / n[0] as f32, j as f32 / n[1] as f32);
            let p = q[0].lerp(q[1], u).lerp(q[3].lerp(q[2], u), v);
            m.vert(p, normal, [0.; 2], col(p));
        }
    }
    for j in 0..n[1] {
        for i in 0..n[0] {
            let k = b + j * (n[0] + 1) + i;
            m.idx.extend([k, k + 1, k + n[0] + 2, k, k + n[0] + 2, k + n[0] + 1]);
        }
    }
}

/// Darker where a wall meets the ground, and beneath decks.
fn soot(a: &Arena, p: Vec3, out: Vec3) -> f32 {
    let q = p + out * 0.8;
    let covered = a.ceiling(q.with_y(q.y.min(4.))).is_some();
    mix(0.68, 1., smooth(0., 2.2, p.y - a.floor(q))) * if covered { 0.72 } else { 1. }
}

/// Everything that is plainly stone: walls, tops, undersides, and a coping along every edge one can fall from.
fn masonry(x: &mut Ctx, a: &Arena) {
    let coping = hex(0xF0D9B0);
    for s in a.def.solids {
        let (mut m, mut trim) = (Mb::new(), Mb::new());
        match (s.shape, s.stuff) {
            (arena::Shape::Box([w, n, e, z]), Stuff::Stone | Stuff::Deck) => {
                let y = |p: Vec2| s.top_at(p);
                let c = [Vec2::new(w, z), Vec2::new(e, z), Vec2::new(e, n), Vec2::new(w, n)];
                let hi = c.map(|c| Vec3::new(c.x, y(c), c.y));
                let sloped = s.top.0 != s.top.1;
                // Worn down the middle of slopes and walks
                sheet(&mut m, hi, 2., |p| {
                    let k = 0.84 + 0.16 * noise(p.x * 0.35, p.z * 0.35, 0);
                    if sloped { [0.1 * k, 0., 0., 0.9 * k] } else { [0., 0., 0., k] }
                });
                let low = if s.stuff == Stuff::Deck { s.low } else { -1. };
                for k in 0..4 {
                    let (p, q) = (c[k], c[(k + 1) % 4]);
                    let out = Vec3::new(q.y - p.y, 0., p.x - q.x).normalize() * -1.;
                    let v = |c: Vec2, y: f32| Vec3::new(c.x, y, c.y);
                    if y(p).max(y(q)) - low > 0.05 {
                        sheet(&mut m, [v(p, low), v(q, low), v(q, y(q).max(low + 0.01)), v(p, y(p).max(low + 0.01))], 1.5, |p| wall(soot(a, p, out)));
                    }
                    // Coping stones wherever there is a drop beyond
                    let long = p.distance(q);
                    let count = (long / 1.6).round().max(1.) as usize;
                    for i in 0..count {
                        let at = |u: f32| p.lerp(q, (i as f32 + u) / count as f32);
                        let mid = at(0.5);
                        let top = v(mid, y(mid));
                        let beyond = a.floor(top + out * 0.5 + Vec3::Y * 0.3);
                        if top.y < 0.5 || top.y - beyond < 0.8 || a.push(top + out * 0.4, 0.3).is_some() || mid.abs().max_element() > HALF + 0.1 {
                            continue;
                        }
                        let (l, r) = (v(at(0.02), y(at(0.02))), v(at(0.98), y(at(0.98))));
                        let turn = Quat::from_rotation_arc(Vec3::X, (r - l).normalize());
                        let k = 0.86 + 0.2 * hash2((mid.x * 3.) as i32, (mid.y * 3.) as i32);
                        trim.cube((l + r) / 2. - out * 0.12 - Vec3::Y * 0.06, Vec3::new(l.distance(r) / 2., 0.2, 0.34), turn, scale_col(coping, k));
                    }
                }
                if s.stuff == Stuff::Deck {
                    let lo = [c[3], c[2], c[1], c[0]].map(|c| Vec3::new(c.x, s.low, c.y));
                    sheet(&mut m, lo, 3., |_| wall(0.52));
                }
            }
            (arena::Shape::Round(cx, cz, r), Stuff::Stone) => {
                // Towers flare out beneath their battlements
                let ring = |y: f32, r: f32, k: usize| {
                    let (s, c) = (k as f32 / 40. * TAU).sin_cos();
                    Vec3::new(cx + c * r, y, cz + s * r)
                };
                let top = s.top.0;
                let prof = [(-14., r + 1.2), (0., r), (top - 1.6, r), (top - 0.6, r + 0.8), (top + 0.6, r + 0.8), (top + 0.6, 0.)];
                for w in prof.windows(2) {
                    let bands = if w[1].0 - w[0].0 > 4. { 6 } else { 1 };
                    for b in 0..bands {
                        let f = |t: f32| (mix(w[0].0, w[1].0, t), mix(w[0].1, w[1].1, t));
                        let ((y0, r0), (y1, r1)) = (f(b as f32 / bands as f32), f((b + 1) as f32 / bands as f32));
                        for k in 0..40 {
                            let mid = ring(y0, r0, k);
                            let shadow = if (6.0..7.5).contains(&y0) { 0.8 } else { 1. };
                            let _ = mid;
                            m.quad([ring(y0, r0, k + 1), ring(y0, r0, k), ring(y1, r1, k), ring(y1, r1, k + 1)], [[0.; 2]; 4], wall(shadow));
                        }
                    }
                }
                for k in 0..14 {
                    let a = (k as f32 + 0.5) / 14. * TAU;
                    let p = Vec3::new(cx + a.cos() * (r + 0.4), top + 1.3, cz + a.sin() * (r + 0.4));
                    trim.cube(p, Vec3::new(0.95, 0.75, 0.42), turned(-a + PI / 2.), scale_col(coping, 0.92));
                }
            }
            (arena::Shape::Box([w, n, e, z]), Stuff::Hedge) => {
                let (c, h) = (Vec3::new((w + e) / 2., s.top.0 / 2. - 0.05, (n + z) / 2.), Vec3::new((e - w) / 2. + 0.12, s.top.0 / 2. + 0.05, (z - n) / 2. + 0.12));
                // Leaves: many small tilted blades over a solid heart
                trim.cube(c, h - 0.12, Quat::IDENTITY, hex(0x2F6B2C));
                let mut leaf = Mb::new();
                let area = h.x * h.z * 4. + (h.x + h.z) * h.y * 8.;
                for _ in 0..(area * 26.) as usize {
                    let (mut p, pick) = (Vec3::new(x.rng.range(-1., 1.), x.rng.range(-1., 1.), x.rng.range(-1., 1.)), x.rng.range(0., area));
                    let up = if pick < h.x * h.z * 4. { p.y = 1.; Vec3::Y } else if pick < h.x * h.z * 4. + h.x * h.y * 8. { p.z = p.z.signum(); Vec3::Z * p.z } else { p.x = p.x.signum(); Vec3::X * p.x };
                    let n = (up + x.rng.dir() * 0.8).normalize();
                    let (t, r) = (n.any_orthonormal_vector(), x.rng.range(0.1, 0.2));
                    let b = n.cross(t);
                    let q = c + p * h;
                    let k = x.rng.range(0.75, 1.2) * mix(0.6, 1.1, (q.y / 2.3).clamp(0., 1.));
                    let col = scale_col(hex(if x.rng.f() < 0.5 { 0x4F9A3C } else { 0x6DB545 }), k);
                    leaf.quad([q - t * r, q - b * r * 0.6, q + t * r, q + b * r * 0.6], [[0.; 2]; 4], col);
                }
                x.cloth(leaf);
                x.shade.push((c, h.x.min(h.z) + 1.4, 0.4));
            }
            _ => {}
        }
        if m.len() > 0 {
            let g = x.land.clone();
            x.pave(m, &g);
        }
        if trim.len() > 0 {
            x.solid(trim, 0.85, 0.);
        }
    }
}

/// The floor of the court: worn paths of cobbles between lawns.
fn court(x: &mut Ctx) {
    let path = |p: Vec3| {
        let d = [
            p.x.abs() - 5.5,
            p.z.abs() - 5.5,
            // Round the keep, along the arcades, and through each corner
            p.x.abs().max(p.z.abs()) - 18.5,
            44. - p.x.abs(),
            44. - p.z.abs().min(p.x.abs() + 30.),
            (Vec2::new(p.x - FOUNTAIN.0, p.z - FOUNTAIN.1).length() - 7.6).abs() - 2.4,
            (p.x - 29.).abs().max((p.z + 28.).abs()) - 9.5,
            ((p.x - p.z).abs() - 3.5).max(0.) + if p.x > 0. { 0. } else { 9. },
        ];
        let d = d.into_iter().fold(f32::MAX, f32::min);
        smooth(1.3, -1.3, d + 2.2 * (fbm(p.x * 0.22, p.z * 0.22, 3, 0) - 0.5))
    };
    let mut m = Mb::new();
    let h = HALF + 1.;
    sheet(&mut m, [Vec3::new(-h, 0., h), Vec3::new(h, 0., h), Vec3::new(h, 0., -h), Vec3::new(-h, 0., -h)], 1., |p| {
        let k = path(p);
        let bare = smooth(0.5, 0.75, fbm(p.x * 0.09 + 3., p.z * 0.09, 3, 0)) * 0.7;
        [(1. - k) * bare, (1. - k) * (1. - bare), 0., k]
    });
    let g = x.land.clone();
    x.pave(m, &g);
    // Grass stands up where nobody drives
    let a = x.t.arena.as_ref().unwrap();
    for gx in -4..4 {
        for gz in -4..4 {
            let mid = Vec3::new(gx as f32 + 0.5, 0., gz as f32 + 0.5) * 12.;
            let mut m = Mb::new();
            for _ in 0..170 {
                let p = Vec3::new(x.rng.range(-6., 6.), 0., x.rng.range(-6., 6.));
                if path(mid + p) < 0.12 && a.push(mid + p, 0.25).is_none() && a.floor(mid + p) < 0.1 {
                    crate::land::blades(&mut m, p, &mut x.rng, 6, 0.3, hex(0x3F7F2E), hex(0xA4D65A));
                }
            }
            if m.len() > 0 {
                m.finish(0.9, 0.);
                let h = x.meshes.add(m.packed());
                x.c.spawn((WorldPart, Mesh3d(h.clone()), MeshMaterial3d(x.kit.leafy.clone()), at(mid), NotShadowCaster, Lod::until(h, 70.)));
            }
        }
    }
}

/// Stones wedged into an arch across an opening, from `a` to `b`, `deep` metres through.
fn vault(m: &mut Mb, a: Vec3, b: Vec3, top: f32, rise: f32, deep: f32) {
    let along = (b - a).normalize();
    let across = along.cross(Vec3::Y);
    let turn = Quat::from_rotation_arc(Vec3::X, along);
    let half = a.distance(b) / 2.;
    const N: usize = 13;
    for i in 0..N {
        let u = (i as f32 + 0.5) / N as f32 * PI;
        let y = |u: f32| top - rise * (1. - u.sin());
        let p = (a + b) / 2. - along * half * u.cos();
        let r = hash2(i as i32, (a.x + a.z * 7.) as i32);
        // The stones above the curve, up to the deck
        let hang = top - y(u);
        let wide = half * PI / N as f32 * u.sin().max(0.3) * 0.62;
        for side in [-1., 1.] {
            m.cube(p.with_y(top - hang / 2.) + across * side * (deep / 2. - 0.25), Vec3::new(wide, hang / 2. + 0.12, 0.25), turn, scale_col(hex(0xDDBE8E), 0.8 + 0.28 * r));
        }
    }
}

/// Long banners that hang from the walls, with a forked tail and a crown on each.
fn banner(cloth: &mut Mb, poles: &mut Mb, top: Vec3, out: Vec3, (w, long): (f32, f32), (a, b): (u32, u32)) {
    let r = out.cross(Vec3::Y).normalize();
    let top = top + out * 0.18;
    poles.cyl(top - r * (w + 0.25), top + r * (w + 0.25), 0.07, hex(GOLD), 8);
    let p = |u: f32, v: f32| {
        let fork = if v > 0.8 { (1. - (u.abs() * 2. - 1.).abs()) * 0. + (0.5 - u.abs()).max(0.) * (v - 0.8) * 3.2 } else { 0. };
        top + r * u * w - Vec3::Y * long * (v - fork * 0.35) + out * 0.12 * (v * 7. + u).sin() * v
    };
    const N: usize = 12;
    for j in 0..N {
        for i in 0..8 {
            let (u, v) = (|i: usize| i as f32 / 4. - 1., |j: usize| j as f32 / N as f32);
            let edge = i == 0 || i == 7 || j == 0;
            let mid = Vec2::new((u(i) + u(i + 1)) / 2., (v(j) - 0.42) * 2.6);
            let crest = mid.length() < 0.5;
            let c = hex(if edge { GOLD } else if crest { CREAM } else if (i / 4 + j / 6) % 2 == 0 { a } else { b });
            cloth.quad([p(u(i), v(j + 1)), p(u(i + 1), v(j + 1)), p(u(i + 1), v(j)), p(u(i), v(j))], [[0.; 2]; 4], c);
        }
    }
}

/// Little triangular flags on a line between two places.
fn bunting(cloth: &mut Mb, poles: &mut Mb, a: Vec3, b: Vec3) {
    let n = (a.distance(b) / 1.1) as usize;
    let p = |u: f32| a.lerp(b, u) - Vec3::Y * a.distance(b) * 0.055 * (1. - (u * 2. - 1.).powi(2));
    poles.tube(&(0..=14).map(|i| p(i as f32 / 14.)).collect::<Vec<_>>(), &[0.03], hex(CREAM), 4);
    let face = (b - a).cross(Vec3::Y).normalize();
    for i in 0..n {
        let u = (i as f32 + 0.5) / n as f32;
        let d = 0.38 / a.distance(b);
        let (l, r) = (p(u - d), p(u + d));
        let mut c = hex([RED, CREAM, BLUE, GOLD][i % 4]);
        let k = cloth.vert(l, face, [0.; 2], c);
        cloth.vert(r, face, [0.; 2], c);
        c[3] = 0.9;
        cloth.vert((l + r) / 2. - Vec3::Y * 0.8, face, [0.; 2], c);
        cloth.idx.extend([k, k + 1, k + 2]);
    }
}

/// A steep roof of slates, with a gold ball and a pennant that turns in the wind.
fn spire(x: &mut Ctx, base: Vec3, r: f32, high: f32, col: u32) {
    let mut m = Mb::new();
    const ROWS: usize = 12;
    for j in 0..ROWS {
        let at = |v: f32| (base.y + high * v, r * (1. - v).powf(1.12) + 0.05);
        let ((y0, r0), (y1, r1)) = (at(j as f32 / ROWS as f32), at((j + 1) as f32 / ROWS as f32));
        for k in 0..28 {
            let dir = |k: f32| Vec3::new((k / 28. * TAU).cos(), 0., (k / 28. * TAU).sin());
            let k = k as f32 + (j % 2) as f32 * 0.5;
            let p = |k: f32, r: f32, y: f32| Vec3::new(base.x, y, base.z) + dir(k) * r;
            let c = scale_col(hex(col), 0.75 + 0.45 * hash2(k as i32 * 3, j as i32 + col as i32 % 97));
            m.quad([p(k + 1., r0 + 0.14, y0 - 0.1), p(k, r0 + 0.14, y0 - 0.1), p(k, r1, y1), p(k + 1., r1, y1)], [[0.; 2]; 4], c);
        }
    }
    let tip = base + Vec3::Y * high;
    m.cyl(tip - Vec3::Y * 0.3, tip + Vec3::Y * 3.4, 0.09, hex(GOLD), 8);
    m.sq(tip + Vec3::Y * 0.3, Vec3::splat(0.36), (1., 1.), Quat::IDENTITY, hex(GOLD), 14);
    x.solid(m, 0.55, 0.05);
    pennant(x, tip + Vec3::Y * 3.2, if col == BLUE { RED } else { BLUE });
}
fn pennant(x: &mut Ctx, top: Vec3, col: u32) {
    let mut f = Mb::new();
    for i in 0..8 {
        let p = |i: usize, s: f32| {
            let u = i as f32 / 8.;
            Vec3::new(0.15 * (u * 8.).sin() * u, s * 0.6 * (1. - u * 0.85) - 0.6, -3. * u)
        };
        f.quad([p(i, -1.), p(i + 1, -1.), p(i + 1, 1.), p(i, 1.)], [[0.; 2]; 4], hex(if i % 2 == 0 { col } else { GOLD }));
    }
    f.finish(0.8, 0.);
    let h = x.meshes.add(f.packed());
    let rest = turned(0.7);
    x.c.spawn((WorldPart, Mesh3d(h), MeshMaterial3d(x.kit.leafy.clone()), at(top).with_rotation(rest), Motion::Swing { rest, axis: Vec3::Y, reach: 0.3, rate: 1.7, phase: top.x }));
}

fn courtyard(x: &mut Ctx) {
    let a = x.t.arena.as_ref().unwrap();
    court(x);
    masonry(x, a);
    let (mut m, mut cloth, mut poles) = (Mb::new(), Mb::new(), Mb::new());
    let stone = hex(0xF0D9B0);

    // Battlements all round the outside
    for k in 0..4 {
        let q = turned(k as f32 * PI / 2.);
        for i in 0..34 {
            let d = (i as f32 - 16.5) * 2.9;
            let r = 0.86 + 0.2 * hash2(i, k);
            m.cube(q * Vec3::new(d, HI + 1.75, -HALF - 0.55), Vec3::new(0.95, 0.68, 0.45), q, scale_col(stone, r));
            m.cube(q * Vec3::new(d, HI + 2.5, -HALF - 0.55), Vec3::new(1.05, 0.1, 0.55), q, scale_col(stone, r * 1.06));
        }
        m.cube(q * Vec3::new(0., HI + 1.05, -HALF - 0.5), Vec3::new(HALF - 5., 0.12, 0.6), q, scale_col(stone, 0.95));
    }
    // Round arches: along the arcades, and at each mouth of the crossroads
    for side in [-1f32, 1.] {
        for i in 0..6 {
            let z = -36.9 + 12.3 * i as f32;
            vault(&mut m, Vec3::new(side * 46.8, 0., z + 1.1), Vec3::new(side * 46.8, 0., z + 11.2), 4.86, 1.5, 1.5);
        }
        vault(&mut m, Vec3::new(-4.5, 0., side * 13.2), Vec3::new(4.5, 0., side * 13.2), 4.66, 1.4, 1.5);
        vault(&mut m, Vec3::new(side * 13.2, 0., -4.5), Vec3::new(side * 13.2, 0., 4.5), 4.66, 1.4, 1.5);
        vault(&mut m, Vec3::new(-3.9, 0., side * 45.4), Vec3::new(3.9, 0., side * 45.4), 4.96, 1.2, 1.);
        // Posts that carry the bridges
        for z in [24.7, 35.] {
            for e in [-3.6, 3.6] {
                m.cube(Vec3::new(e, 4.72, side * z), Vec3::new(0.55, 0.2, 1.4), Quat::IDENTITY, scale_col(stone, 0.8));
            }
        }
    }
    x.solid(m, 0.85, 0.);

    // Towers
    for (i, (sx, sz)) in [(-1., -1.), (1., -1.), (1., 1.), (-1., 1.)].into_iter().enumerate() {
        spire(x, Vec3::new(57.5 * sx, 14.6, 57.5 * sz), TOWER * 0.9, 11., if i % 2 == 0 { BLUE } else { RED });
        // Lit windows that look over the court
        let mut g = Mb::new();
        let mut frame = Mb::new();
        for turn in [-0.5f32, 0., 0.5] {
            let dir = Quat::from_rotation_y(turn) * Vec3::new(-sx, 0., -sz).normalize();
            let p = Vec3::new(57.5 * sx, 10.4, 57.5 * sz) + dir * TOWER;
            let q = turned(yaw_of(dir));
            g.cube(p, Vec3::new(0.38, 0.85, 0.06), q, [3.2, 1.7, 0.6, 1.]);
            frame.cube(p + Vec3::Y * 1., Vec3::new(0.62, 0.16, 0.2), q, stone);
            frame.cube(p - Vec3::Y * 1., Vec3::new(0.62, 0.12, 0.26), q, stone);
        }
        x.glow(g);
        x.solid(frame, 0.8, 0.);
    }

    // The bell on top of the keep
    let mut m = Mb::new();
    for (px, pz) in [(-1.25, -1.25), (1.25, -1.25), (1.25, 1.25), (-1.25, 1.25)] {
        m.cyl(Vec3::new(px, HI, pz), Vec3::new(px, 9.6, pz), 0.24, stone, 12);
    }
    m.cyl(Vec3::Y * (HI - 0.05), Vec3::Y * (HI + 0.42), 2.1, scale_col(stone, 0.95), 28);
    m.cyl(Vec3::Y * 9.5, Vec3::Y * 9.9, 2.05, stone, 28);
    m.cyl(Vec3::new(-1.3, 9.2, 0.), Vec3::new(1.3, 9.2, 0.), 0.1, hex(0x6A4630), 8);
    m.cyl(Vec3::Y * 7.55, Vec3::Y * 7.72, 0.86, hex(GOLD), 24);
    m.cyl(Vec3::Y * 7.72, Vec3::Y * 8.5, 0.66, hex(GOLD), 24);
    m.sq(Vec3::Y * 8.5, Vec3::new(0.66, 0.5, 0.66), (1., 1.), Quat::IDENTITY, hex(GOLD), 20);
    m.sq(Vec3::Y * 7.5, Vec3::splat(0.2), (1., 1.), Quat::IDENTITY, hex(0x8A5A20), 12);
    x.solid(m, 0.35, 0.15);
    spire(x, Vec3::Y * 9.9, 2.5, 4.6, RED);

    // Banners on the faces of the keep and along the ramparts
    for k in 0..4 {
        let q = turned(k as f32 * PI / 2.);
        let out = q * Vec3::NEG_Z;
        for e in [-9.2, 9.2] {
            // Not where a ramp runs up
            let p = q * Vec3::new(e, 5.5, -14.);
            if a.floor((p + out * 1.5).with_y(5.)) < 0.1 {
                banner(&mut cloth, &mut poles, p, out, (1.25, 4.4), if k % 2 == 0 { (BLUE, 0x2B86D0) } else { (RED, 0xE8584A) });
            }
        }
    }
    for side in [-1f32, 1.] {
        for d in [-16.5, -10., 10., 16.5] {
            let out = Vec3::Z * -side;
            banner(&mut cloth, &mut poles, Vec3::new(d, 5.5, side * 46.), out, (1.1, 4.), if d.abs() < 12. { (RED, 0xE8584A) } else { (BLUE, 0x2B86D0) });
        }
    }
    // Flags strung from the keep to the walls
    for (sx, sz) in [(-1f32, -1f32), (1., -1.), (1., 1.), (-1., 1.)] {
        let mast = |p: Vec3, poles: &mut Mb| {
            poles.cyl(p, p + Vec3::Y * 5., 0.1, hex(0x8A5A38), 8);
            poles.sq(p + Vec3::Y * 5.05, Vec3::splat(0.2), (1., 1.), Quat::IDENTITY, hex(GOLD), 10);
            p + Vec3::Y * 4.8
        };
        let from = mast(Vec3::new(13.6 * sx, HI, 13.6 * sz), &mut poles);
        for to in [Vec3::new(45.6 * sx, HI + 0.1, 18. * sz), Vec3::new(18. * sx, HI + 0.1, 45.6 * sz)] {
            let to = mast(to + Vec3::new(0.8 * sx, 0., 0.8 * sz) * 0., &mut poles);
            bunting(&mut cloth, &mut poles, from, to);
        }
    }
    x.cloth(cloth);
    x.solid(poles, 0.5, 0.05);

    fountain(x);
    // The market, the yard and the garden
    for (i, (px, pz, yaw)) in STALLS.into_iter().enumerate() {
        x.place(["stall0", "stall1", "stall2"][i], at(Vec3::new(px, 0., pz)).with_rotation(turned(yaw)));
    }
    x.place("jars", at(Vec3::new(21.6, 0., -37.4)).with_scale(Vec3::splat(0.8)));
    x.place("well", at(Vec3::new(WELL.0, 0., WELL.1)).with_rotation(turned(0.6)));
    for (px, pz, yaw) in HAY {
        // Its middle is off to one side
        x.place("hay", at(Vec3::new(px, 0., pz) - turned(yaw) * Vec3::X * 0.85).with_rotation(turned(yaw)));
    }
    for (i, (px, pz)) in TREES.into_iter().enumerate() {
        x.place("appletree", at(Vec3::new(px, 0., pz)).with_rotation(turned(i as f32 * 1.7)).with_scale(Vec3::splat(0.95)));
    }
    // Torches under the arcades and in the crossroads, where the sun does not reach
    let (mut iron, mut fire) = (Mb::new(), Mb::new());
    let mut torch = |x: &mut Ctx, p: Vec3, out: Vec3, lit: bool| {
        iron.tube(&[p, p + out * 0.45 - Vec3::Y * 0.1, p + out * 0.5 + Vec3::Y * 0.25], &[0.05, 0.06, 0.13], hex(0x33302E), 8);
        fire.sq(p + out * 0.5 + Vec3::Y * 0.46, Vec3::new(0.13, 0.26, 0.13), (1., 1.), Quat::IDENTITY, [7., 2.9, 0.6, 1.], 10);
        if lit {
            x.lamp(p + out * 1.2 + Vec3::Y * 0.4, [1., 0.55, 0.22], 420_000., 17.);
        }
    };
    for side in [-1f32, 1.] {
        for i in 0..7 {
            torch(x, Vec3::new(side * HALF, 3., -36.9 + 12.3 * i as f32), Vec3::X * -side, i % 2 == 1);
        }
        for e in [-1f32, 1.] {
            torch(x, Vec3::new(e * 4.5, 3., side * 8.), Vec3::X * -e, false);
        }
        x.lamp(Vec3::new(0., 3.6, side * 7.), [1., 0.6, 0.28], 380_000., 15.);
    }
    x.solid(iron, 0.5, 0.6);
    x.glow(fire);

    // A town and hills outside the walls
    let mut r = Rng::new(77);
    for i in 0..34 {
        let a = i as f32 / 34. * TAU + r.range(-0.06, 0.06);
        let d = r.range(105., 170.);
        let p = Vec3::new(a.cos() * d, 0., a.sin() * d);
        let p = p.with_y(x.t.terrain(p.x, p.z) - 0.4);
        let name = ["cottage", "cottage", "barn", "appletree", "appletree"][i % 5];
        x.place(name, at(p).with_rotation(turned(yaw_of(-p.with_y(0.)) + r.range(-0.5, 0.5))).with_scale(Vec3::splat(r.range(1.4, 1.9))));
    }
    for (k, (px, pz)) in [(-165f32, 60f32), (150., -85.), (48., -168.)].into_iter().enumerate() {
        let p = Vec3::new(px, x.t.terrain(px, pz) - 0.5, pz);
        x.turning("mill", at(p).with_rotation(turned(yaw_of(-p.with_y(0.)))).with_scale(Vec3::splat(1.7)), Vec3::new(0., 10.4, -4.2), 0.5 + 0.1 * k as f32);
    }
    x.flock("bird", 9, Vec3::Y * 24., 34., (14., 30.), 1.2);
    x.balloons(6);
}

fn fountain(x: &mut Ctx) {
    let c = Vec3::new(FOUNTAIN.0, 0., FOUNTAIN.1);
    let stone = hex(0xEBD8B8);
    let mut m = Mb::new();
    let (mut water, mut spray) = (Mb::new(), Mb::new());
    m.torus(c + Vec3::Y * 0.5, Quat::IDENTITY, 4.35, Vec2::new(0.3, 0.55), 1., stone, (48, 12));
    m.torus(c + Vec3::Y * 0.98, Quat::IDENTITY, 4.35, Vec2::new(0.42, 0.13), 1., scale_col(stone, 1.06), (48, 8));
    m.cyl(c, c + Vec3::Y * 2.3, 0.62, scale_col(stone, 0.95), 18);
    m.torus(c + Vec3::Y * 2.35, Quat::IDENTITY, 1.35, Vec2::new(0.3, 0.22), 1., stone, (32, 10));
    m.cyl(c + Vec3::Y * 2.1, c + Vec3::Y * 2.3, 1.4, stone, 28);
    m.cyl(c + Vec3::Y * 2.2, c + Vec3::Y * 3.6, 0.3, stone, 14);
    m.sq(c + Vec3::Y * 3.85, Vec3::splat(0.42), (1., 1.), Quat::IDENTITY, hex(GOLD), 18);
    x.solid(m, 0.6, 0.);
    water.cyl(c + Vec3::Y * 0.5, c + Vec3::Y * 0.78, 4.2, hex(0x3FA7C8), 40);
    water.cyl(c + Vec3::Y * 2.35, c + Vec3::Y * 2.46, 1.25, hex(0x63C3DC), 28);
    x.solid(water, 0.06, 0.1);
    for k in 0..18 {
        let (s, u) = (k as f32 / 18. * TAU).sin_cos();
        let arc = |r0: f32, r1: f32, y0: f32, up: f32, y1: f32| (0..=8).map(|i| {
            let t = i as f32 / 8.;
            c + Vec3::new(u, 0., s) * mix(r0, r1, t) + Vec3::Y * (mix(y0, y1, t) + up * 4. * t * (1. - t))
        }).collect::<Vec<_>>();
        spray.tube(&arc(1.4, 3., 2.45, 0.35, 0.8), &[0.05, 0.09], [0.85, 0.95, 1., 0.55], 5);
        if k % 3 == 0 {
            spray.tube(&arc(0.2, 0.95, 4.1, 0.45, 2.5), &[0.04, 0.07], [0.85, 0.95, 1., 0.55], 5);
        }
    }
    x.veil(spray);
    x.shade.push((c, 4.6, 0.3));
}
