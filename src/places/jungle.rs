//! Deep green: a temple that swallowed a road, and a swamp that glows.
use super::*;

pub const LOOK: Look = Look {
    packs: &["jungle"],
    air: &[(Air::Birds, 0.6), (Air::Stream, 0.35)],
    top: (0x2E8CC4, 0.85),
    horizon: (0xE3EFC4, 1.),
    below: (0x4C6B3A, 0.55),
    sun: Vec3::new(-0.42, 0.66, -0.36),
    disc: 0.9991,
    sun_col: (0xFFEFB8, 1.1),
    cloud: (0xFFFDF0, 1.5),
    cover: 0.5,
    light: (11000., 0xFFF0C8),
    fog: 0xBFD6A4,
    fog_sun: (0xFFF8D3, 0.55),
    fog_far: 520.,
    env: 1150.,
    exposure: 0.12,
    bloom: 0.13,
    land: [skin(LEAVES, 0x9A7A50, 0x7C6440, 5.), skin(GRASS, 0x5FA038, 0x3C8030, 4.), skin(ROCK, 0x8D8A70, 0x6C6B56, 11.), skin(MOSS, 0xA8A488, 0x868468, 4.)],
    grow: (0.5, 1.9, 0.85),
    way: [skin(MOSS, 0xB4AE92, 0x97937A, 5.), skin(PLANKS, 0xA88460, 0x86664A, 3.4), skin(DIRT, 0x9A7A50, 0x7C6040, 5.), skin(GRASS, 0x5FA038, 0x3C8030, 4.)],
    blow: 0.75,
    paint: Paint::None,
    kerb: Kerb::Stripes(0xA09C84, 0x6F7259),
    rail: Rail::Wall(0x8F8C76, 0x7C7B64, 0x6F8F42),
    liquid: Some(Liquid { kind: Fluid::Water, deep: 0x0C3A2C, shallow: 0x3F9A6A }),
    weather: FIREFLIES,
    dust: [0.34, 0.25, 0.13],
    ..look::BASE
};

pub const TANGLEWOOD: TrackDef = TrackDef {
    name: "Tanglewood Temple",
    blurb: "Leap the broken bridge and dodge the guardians' marbles",
    shoulder: 4.,
    land: Land::Pools(1.2),
    look: &LOOK,
    place: tanglewood,
    tune: Tune { bpm: 126., root: 55., minor: true, chords: [0., 3., 5., 3., 0., 10., 8., 10.], seed: 118, kick: &[0, 3, 8, 11, 14], lead: Lead::Flute, perc: Perc::Hands, mode: MINOR, hook: &[(0, 2), (3, 4), (6, 5), (10, 4), (16, 7), (19, 6), (22, 4), (26, 2)], comp: Comp::Pluck, beat: Drums::Clave, low: Bassist::Sub, solo: Lead::Koto, ..BASE_TUNE },
    path: Path::Points(1.27, &[
        (0., 0., 8., 8.5, true),
        (80., 0., 8., 9.6, true),
        (141., -10., 9., 9.6, true),
        (193., -60., 13., 8.7, true),
        (163., -125., 19., 8., true),
        (103., -157., 24., 8., true),
        (42., -118., 30., 8., true),
        (35., -61., 32., 8., true),
        (56., 0., 32., 8., true),
        (33., 76., 28., 8., true),
        (-21., 106., 22., 8., true),
        (-85., 86., 14., 8., true),
        (-142., 80., 11., 8., true),
        (-169., 26., 10., 9.3, true),
        (-126., -34., 8., 9.6, true),
        (-72., -20., 8., 8.5, true),
    ]),
    ramps: &[
        RampDef { at: 0.66, lat: 0., half: FULL, len: 10., h: 2.2 },
        RampDef { at: 0.205, lat: -0.4, half: 3.2, len: 9., h: 1.8 },
    ],
    blocks: &[(0.15, 0.), (0.37, 0.), (0.75, 0.)],
    movers: &[(0.26, 0.8, 1.0), (0.28, 0.8, 1.3), (0.845, 0.8, 1.1), (0.935, 0.8, 1.), (0.953, 0.8, 1.2)],
    gaps: &[(0.6675, 13.)],
    bridges: &[(0.425, 0.545, 14.), (0.65, 0.7, 16.)],
    arches: &[0.08, 0.35, 0.6, 0.82],
    tide: (3., 3.),
    shortcut: Some((440., Route::Dash, Entry::Soft, "fern0")),
    boxes: &[(130., Lineup::Right), (258., Lineup::Left), (588., Lineup::Sweep), (852., Lineup::Split), (1098., Lineup::Left)],
    pads: &[(130., -0.46), (258., 0.45), (623., -0.48), (802., 0.55), (903., 0.), (1282., 0.47)],
    halls: &[Hall { from: 778., to: 890., shape: Room::Gothic, skin: Lining::Blocks(1.9, 1.4), hull: Hull::Pyramid, high: 14.5, grow: [8., 8.], dim: 0.4, cols: [0x8F9A72, 0x5F7048, 0x8A9468], light: [1., 0.62, 0.25], trims: &[Trim::Torches, Trim::Model("guardian", false, 0.36), Trim::Drips(0x4C7A34)] }],
    ..BASE
};

fn tanglewood(x: &mut Ctx) {
    sanctum(x);
    canopy_span(x);
    x.row(&["jungletree0", "jungletree1"], (0.12, 0.21), 12., 0., 6., 1.85);
    let t = x.t;
    x.landmarks(&["pyramid", "pyramid", "pyramid"], true, 1.5);
    x.landmarks(&["pyramid"], false, 1.9);
    x.arches("arch", 1.);
    for a in t.def().arches {
        // An avenue of columns and torches leads up to each arch
        for k in 0..5 {
            for side in [-1f32, 1.] {
                let s = a * t.len - 10. - 8. * k as f32;
                let f = t.frame(s);
                if f.bridge > 0. {
                    continue;
                }
                let p = t.point(s, side * (f.hw + t.shoulder + 1.7)) - Vec3::Y * 0.5;
                let broken = x.rng.f() < 0.3;
                x.place(if k % 2 == 1 { "torch" } else if broken { "pillar1" } else { "pillar0" }, at(p).with_rotation(x.facing(p)));
            }
        }
    }
    for k in 0..7 {
        x.prop("guardian", 0.05 + 0.137 * k as f32, if k % 2 == 0 { -1. } else { 1. }, 2.5, 1.1, 0.);
    }
    undergrowth(x);
}

/// The flooded sanctum: channels fed by falls from the walls, idols, and sun through a broken roof.
fn sanctum(x: &mut Ctx) {
    let sh = Shell::new(x.t, 0);
    let (mut m, mut w, mut b, mut v, mut l) = (Mb::new(), Mb::new(), Mb::new(), Mb::new(), Mb::new());
    let stone = hex(0x9AA47C);
    let n = 56;
    for side in [-1., 1.] {
        for i in 0..n {
            // Still water between barrier and wall
            let s = [i, i + 1].map(|i| mix(sh.h.from + 10., sh.h.to - 10., i as f32 / n as f32));
            let p = |s: f32, a: f32, y: f32| sh.by(s, side, mix(0.9, sh.aside(s, side) - 0.4, a), y);
            let mut q = [p(s[0], 0., 0.3), p(s[0], 1., 0.3), p(s[1], 1., 0.3), p(s[1], 0., 0.3)];
            if side < 0. {
                q.reverse();
            }
            w.quad(q, [[0.; 2]; 4], shade(hex(0x2FA6A0), 0.85 + 0.3 * hash2(i, 7)));
            m.tube(&[p(s[0], 0., 0.25), p(s[1], 0., 0.25)], &[0.32], stone, 6);
        }
    }
    for (k, s) in sh.along(14.).into_iter().enumerate() {
        let side = if k % 2 == 0 { -1. } else { 1. };
        let f = x.t.frame(s);
        // A spout in the wall, its fall, and foam where it lands
        let y = 8.2;
        let lip = sh.p(s, side * 0.95, y);
        m.cube(lip, Vec3::new(1.7, 0.45, 0.9), sh.facing(s, side), stone);
        for (a, c) in [(1.35, [0.5, 0.95, 1., 1.]), (0.9, [1., 1.25, 1.3, 1.])] {
            let d = f.right * -side * (0.9 + (1.4 - a) * 0.2);
            for j in 0..6 {
                let e = |j: f32| lip + d * (1. + 0.12 * j) - Vec3::Y * (y - 0.4) * (j / 6.).powf(1.5);
                let (u, l) = (e(j as f32), e(j as f32 + 1.));
                let q = [u - f.tan * a, u + f.tan * a, l + f.tan * a, l - f.tan * a];
                b.quad(q, [[0.; 2]; 4], c);
                b.quad([q[1], q[0], q[3], q[2]], [[0.; 2]; 4], c);
            }
        }
        let foot = lip + f.right * -side * 1.6 - Vec3::Y * (y - 0.35);
        b.sq(foot, Vec3::new(1.9, 0.5, 1.9), (1., 1.), Quat::IDENTITY, [1.1, 1.3, 1.3, 1.], 14);
        // Idols face the falls
        sh.stand(x, "guardian", s, -side, (sh.aside(s, -side) / 6.4).min(1.25));
        let p = sh.by(s + 5., side, 2.1, 0.36);
        x.place("lotus", at(p).with_scale(Vec3::splat(0.9)));
        // Sun through gaps where the roots came in
        if k % 2 == 1 {
            let top = sh.p(s, 0.2 * side, sh.tall(s) * 0.96);
            shaft(&mut l, top, sh.p(s + 3., -0.35 * side, -3.), (1.2, 3.8), [1.5, 1.4, 0.7, 0.32]);
            pool(&mut l, x.t, (s + 3., -0.35 * side * sh.wide(s, side)), (4.2, 4.2), [1.4, 1.2, 0.5, 0.5]);
            for n in 0..5 {
                let r = |i: i32| hash2(k as i32 * 9 + n, i);
                let a = top + f.tan * (r(1) - 0.5) * 6. + f.right * (r(2) - 0.5) * 5.;
                let long = 2. + 4. * r(3);
                v.tube(&[a, a + Vec3::new(0.2, -long * 0.5, 0.1), a - Vec3::Y * long], &[0.13, 0.1, 0.05], hex(0x4E7A2E), 6);
                v.sq(a - Vec3::Y * long, Vec3::new(0.34, 0.14, 0.34), (1., 1.), Quat::IDENTITY, hex(0x6FA83A), 8);
            }
        }
    }
    x.solid(m, 0.8, 0.);
    x.solid(w, 0.05, 0.);
    x.solid(v, 0.8, 0.);
    x.veil(b);
    x.beam(l);
}

fn undergrowth(x: &mut Ctx) {
    x.wild(&["jungletree0", "jungletree1"], 260, (5., 95.), (0.8, 1.7));
    x.wild(&["fern0", "fern1"], 300, (1.7, 26.), (0.8, 1.9));
    x.wild(&["banana"], 120, (2.6, 40.), (0.9, 1.7));
    x.wild(&["rock0", "rock1", "rock2"], 90, (1.8, 60.), (0.5, 2.6));
    let level = x.level();
    for p in x.spots(70, 6., 60., |p| p.y < level - 0.3) {
        let p = p.with_y(level + 0.02);
        x.moving("lotus", at(p), Motion::Bob { base: p, amp: 0.03, rate: 0.8, spin: 0.06 });
    }
    x.grass(330, 13., 0.55, (0x2C5E20, 0x9CCB4E), &[0xFF7A3D, 0xF24FA0, 0xFFE14A]);
}

const SWAMP_LOOK: Look = Look {
    packs: &["jungle", "swamp"],
    air: &[(Air::Crickets, 0.6), (Air::Bubbles, 0.25)],
    top: (0x0A1A30, 0.95),
    horizon: (0x2E6A5E, 0.8),
    below: (0x10241E, 0.8),
    sun: Vec3::new(0.4, 0.5, 0.6),
    disc: 0.9965,
    sun_col: (0xD8FFE8, 0.9),
    cloud: (0x2A4A56, 0.6),
    stars: 1.4,
    light: (4400., 0xB8E4E0),
    fog: 0x1E4A48,
    fog_sun: (0, 0.),
    fog_far: 330.,
    env: 4200.,
    exposure: 0.3,
    bloom: 0.26,
    land: [skin(DIRT, 0x6E5E44, 0x564A38, 5.), skin(MOSS, 0x5E8E4E, 0x3E7048, 4.), skin(ROCK, 0x6A7468, 0x4E5A52, 11.), skin(PLANKS, 0x7E6A50, 0x64523E, 3.4)],
    grow: (0.3, 1.2, 0.9),
    way: [skin(DIRT, 0x7E6A4E, 0x66563E, 5.), skin(PLANKS, 0x8E7658, 0x725C44, 3.4), skin(DIRT, 0x54483A, 0x40382E, 5.), skin(MOSS, 0x5E8E4E, 0x3E7048, 4.)],
    kerb: Kerb::Glow([0.3, 2.4, 2.8], [2.6, 0.5, 2.2]),
    rail: Rail::Rope(0x5E4E3A, 0xA89A78),
    liquid: Some(Liquid { kind: Fluid::Goo, deep: 0x123A2A, shallow: 0x3E8A5A }),
    weather: Weather { rate: 60., ..FIREFLIES },
    ..LOOK
};

pub const SWAMP: TrackDef = TrackDef {
    name: "Firefly Swamp",
    blurb: "Glowing toadstools to bounce on, and mud that will not let go",
    widths: &[(2., 4., 10.), (6., 7.8, 7.5), (12.8, 14.3, 10.)],
    path: Path::Corners(1.035, &[
        (129., -181., 55., 5.),
        (46., -20., 31., 7.),
        (258., 3., 51., 10.),
        (130., 206., 64., 12.),
        (28., 68., 33., 8.),
        (-170., 190., 50., 6.),
        (-244., 38., 46., 5.),
        (-78., -64., 33., 9.),
        (-127., -181., 48., 5.),
    ]),
    land: Land::Pools(1.4),
    look: &SWAMP_LOOK,
    place: swamp,
    tune: Tune { bpm: 116., root: 50., minor: true, chords: [0., 3., 0., 5., 0., 10., 5., 7.], seed: 119, kick: &[0, 3, 10], bass: &[0, 3, 8, 11], lead: Lead::MusicBox, perc: Perc::Hands, mode: BLUES, hook: &[(0, 0), (3, 1), (6, 2), (7, 3), (8, 2), (12, 1), (16, 0), (22, 5), (24, 4), (28, 2)], comp: Comp::Skank, beat: Drums::Half, low: Bassist::Upright, solo: Lead::Twang, swing: 0.33, busy: true, ..BASE_TUNE },
    tide: (3.2, 3.2),
    ramps: &[kicker(8.5, 0.4)],
    blocks: &[(4.5, 0.), (14.5, 0.)],
    movers: &[(2.5, 0.8, 1.), (10.5, 0.8, 1.1)],
    machines: &[machine(6.35, -0.45, Act::Spring, 1., 0.), machine(6.65, 0.45, Act::Spring, 1., 0.), machine(12.2, 0., Act::Spring, 1., 0.), machine(16.6, 0.45, Act::Spring, 1., 0.)],
    zones: &[zone(4.65, 4.95, (-1., 0.1), Does::Bog(0.6)), zone(10.1, 10.4, (-0.1, 1.), Does::Bog(0.6)), zone(16.2, 16.8, (-1., 0.3), Does::Bog(0.62))],
    gaps: &[(12.45, 10.)],
    bridges: &[(12.3, 12.85, 6.)],
    surf: &[(12.2, 13., 1), (17.4, 0.9, 1), (4.6, 5., 2), (10., 10.5, 2), (16.1, 16.9, 2)],
    shortcut: Some((753., Route::Cache, Entry::Soft, "shroom1")),
    boxes: &[(135., Lineup::Right), (394., Lineup::Split), (592., Lineup::Left), (958., Lineup::Sweep), (1270., Lineup::Left)],
    pads: &[(135., -0.52), (260., -0.34), (438., 0.54), (592., 0.51), (993., -0.46), (1415., -0.45)],
    halls: &[Hall { from: 1096., to: 1194., shape: Room::Cave, skin: Lining::Bark, hull: Hull::Trunk, high: 11.5, grow: [4., 3.], dim: 0.45, cols: [0xA8623A, 0x7A4A2C, 0x5A3A26], light: [1., 0.8, 0.5], trims: &[Trim::Stars(0xB8FF9A)] }],
    ..BASE
};

fn swamp(x: &mut Ctx) {
    hollow(x);
    x.strings((10.1, 11.3), 17., &[0x60FFCF, 0xB599FF, 0xB7F751], 2.6);
    let level = x.level();
    x.landmarks(&["pyramid"], false, 1.5);
    x.row(&["hut"], (17., 1.8), 24., 0., 4., 1.1);
    x.street("torch", (0., 18.), 36., Some(([0.5, 1., 0.75], 1_700_000.)));
    x.strings((17.2, 0.8), 22., &[0x9FF0C0, 0xFFD27A, 0xB0A0FF], 2.8);
    x.row(&["shroom0", "shroom1", "shroom2"], (0.1, 17.9), 14., 0., 1.4, 1.);
    x.wild(&["shroom0", "shroom1", "shroom2"], 190, (2.4, 55.), (0.6, 2.4));
    x.wild(&["cypress"], 190, (5., 85.), (0.9, 1.7));
    for (k, p) in x.spots(170, 5., 60., |p| p.y < level - 0.3).into_iter().enumerate() {
        let p = p.with_y(level + 0.02);
        if k % 4 == 0 {
            x.moving("frog", at(p), Motion::Bob { base: p, amp: 0.04, rate: 0.9, spin: 0. });
        } else if k % 4 == 1 {
            x.moving("lotus", at(p), Motion::Bob { base: p, amp: 0.03, rate: 0.8, spin: 0.06 });
        } else {
            let q = turned(x.rng.range(0., TAU));
            x.place(if k % 4 == 2 { "reeds" } else { "cypress" }, at(p - Vec3::Y * 0.3).with_rotation(q));
        }
    }
    x.wild(&["fern0", "fern1"], 200, (1.7, 26.), (0.8, 1.7));
    x.wild(&["rock0", "rock1"], 60, (1.8, 60.), (0.5, 2.));
    x.grass(260, 13., 0.55, (0x1E4A34, 0x6EA868), &[0x7FF0FF, 0xFF9FE0]);
}

/// The hollow log: shelves of fungus, rot-holes that let the moon in, and what lives there.
fn hollow(x: &mut Ctx) {
    let sh = Shell::new(x.t, 0);
    let (mut m, mut g, mut b) = (Mb::new(), Mb::new(), Mb::new());
    for (k, s) in sh.along(6.5).into_iter().enumerate() {
        for side in [-1., 1.] {
            let r = |i: i32| hash2(k as i32 * 7 + i, side as i32 + 6);
            // Brackets growing in steps up the wall
            for n in 0..3 {
                let u = 0.5 + side * (0.40 - 0.06 * n as f32 - 0.03 * r(n));
                let (a, y) = sh.inner(s, u);
                let p = sh.p(s + 1.1 * (n as f32 - 1.) + r(n + 9), a * 0.97, y);
                let big = 1.5 - 0.3 * n as f32 + 0.5 * r(n + 3);
                m.sq(p + Vec3::Y * 0.1, Vec3::new(big, 0.38, big), (1., 1.), Quat::IDENTITY, [hex(0xE8843A), hex(0xD85A7A), hex(0xE8C46A)][(k + n as usize) % 3], 16);
                g.sq(p - Vec3::Y * 0.2, Vec3::new(big * 0.66, 0.13, big * 0.66), (1., 1.), Quat::IDENTITY, [0.16, 0.75, 0.46, 1.], 14);
            }
        }
        if k % 3 == 1 {
            let x0 = if k % 2 == 0 { 0.35 } else { -0.35 };
            let top = sh.p(s, x0, sh.tall(s) * 0.86);
            m.torus(top, Quat::from_rotation_z(-x0), 1.3, Vec2::splat(0.4), 1., hex(0x5A3A20), (18, 8));
            g.sq(top + Vec3::Y * 0.1, Vec3::new(1.2, 0.1, 1.2), (1., 1.), Quat::from_rotation_z(-x0), [0.7, 1.5, 1.6, 1.], 16);
            shaft(&mut b, top, sh.p(s, x0 * 0.4, -3.), (1.2, 3.4), [0.5, 1.3, 1.3, 0.34]);
            pool(&mut b, x.t, (s, x0 * 0.4 * sh.wide(s, x0)), (3.6, 3.6), [0.4, 1.1, 1.1, 0.5]);
        }
    }
    x.solid(m, 0.6, 0.);
    x.glow(g);
    x.beam(b);
    for (k, s) in sh.along(13.).into_iter().enumerate() {
        let side = if k % 2 == 0 { -1. } else { 1. };
        sh.stand(x, ["shroom0", "shroom2"][k % 2], s, side, 0.85);
        sh.stand(x, "frog", s, -side, 1.2);
    }
}

/// Lash the treetop road to pairs of carved towers. Follow the deck's
/// actual curve over the lower road so the hangers never cut the apex.
fn canopy_span(x: &mut Ctx) {
    let mut mesh = Mb::new();
    let t = x.t;
    let (start, end) = (x.s(0.43), x.s(0.54));
    let rope = hex(0xCFA253);
    for side in [-1., 1.] {
        let base = |u| {
            let s = mix(start, end, u);
            t.point(s, side * (t.frame(s).hw + t.shoulder + 0.8))
        };
        for span in 0..2 {
            let mut cable = vec![];
            for n in 0..=24 {
                let a = n as f32 / 24.;
                let foot = base((span as f32 + a) * 0.5);
                let high = foot + Vec3::Y * (3. + 10. * (2. * a - 1.).powi(2));
                cable.push(high);
                if n % 2 == 1 {
                    mesh.cyl(foot, high, 0.085, rope, 6);
                    mesh.sq(high, Vec3::splat(0.28), (1., 1.), Quat::IDENTITY, hex(0x77412C), 8);
                }
            }
            mesh.tube(&cable, &[0.24], hex(0x623627), 9);
        }
        for u in [0., 0.5, 1.] {
            let p = base(u);
            mesh.cyl(p - Vec3::Y, p + Vec3::Y * 14., 0.74, hex(0x61412A), 10);
            for h in [2., 2.45, 10.8, 11.25, 11.7, 13.55] {
                mesh.torus(p + Vec3::Y * h, Quat::IDENTITY, 0.76, Vec2::splat(0.17), 1., rope, (12, 6));
            }
            x.place("guardian", at(p + Vec3::Y * 14.).with_rotation(turned(yaw_of(-t.frame(mix(start, end, u)).tan))).with_scale(Vec3::splat(0.65)));
        }
    }
    x.solid(mesh, 0.76, 0.);
}
