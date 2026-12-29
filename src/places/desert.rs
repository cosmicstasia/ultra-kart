//! Dunes, tombs, and a bazaar round a pool.
use super::*;

pub const LOOK: Look = Look {
    packs: &["coast", "desert"],
    air: &[(Air::Wind, 0.6)],
    top: (0x2E86D0, 0.95),
    horizon: (0xFFE6B8, 1.1),
    below: (0xC09058, 0.6),
    sun: Vec3::new(0.4, 0.6, -0.5),
    disc: 0.9989,
    sun_col: (0xFFF0C8, 1.3),
    cover: 0.24,
    light: (12500., 0xFFEBC4),
    fog: 0xF3D9A8,
    fog_sun: (0xFFF0C8, 0.5),
    fog_far: 900.,
    env: 1200.,
    saturation: 1.08,
    exposure: 0.,
    land: [skin(SAND, 0xF2CE8C, 0xE2B06C, 6.), skin(SAND, 0xE8BC78, 0xF6DCA4, 5.), skin(ROCK, 0xDDB27A, 0xC08E58, 12.), skin(STONE, 0xE6CA98, 0xCDAA76, 4.).joint(1.)],
    grow: (-50., -49., 0.5),
    strata: 0.5,
    way: [skin(STONE, 0xDEC08E, 0xC6A472, 4.5).joint(0.9), skin(TILES, 0x3E8FC0, 0xE8D2A0, 3.5).joint(0.8), skin(SAND, 0xE8BC78, 0xD6A464, 5.), skin(SAND, 0xF2CE8C, 0xE2B06C, 5.)],
    blow: 1.,
    paint: Paint::None,
    kerb: Kerb::Stripes(0x1F5FBF, 0xF7C948),
    rail: Rail::Wall(0xE6CA98, 0xD8B880, 0xF2DCAE),
    deck: 0xD2AE78,
    weather: Weather { rate: 40., vel: Vec3::new(5., 0.1, 1.5), stir: 1., size: 0.045, col: [0.95, 0.78, 0.5, 0.4], ..CALM },
    dust: [0.9, 0.72, 0.45],
    roll: Roll::Roam,
    ..look::BASE
};

pub const PHARAOH: TrackDef = TrackDef {
    name: "Pharaoh's Dunes",
    blurb: "Sandstorms, falling stones, and a flight round the great pyramid",
    widths: &[(2., 4., 11.), (6., 8., 8.1), (11.25, 13., 11.)],
    path: Path::Corners(1., &[
        (-233., 0., 68., 7.),
        (-207., 248., 50., 26.),
        (-53., 203., 42., 34.),
        (-81., 74., 32., 37.),
        (41., 78., 36., 40.),
        (94., 267., 46., 25.),
        (236., 174., 52., 11.),
        (201., 0., 62., 7.),
    ]),
    land: Land::Dunes(15.),
    look: &LOOK,
    place: pharaoh,
    tune: Tune { bpm: 128., root: 57., minor: true, chords: [0., 1., 0., 10., 0., 8., 1., 0.], seed: 151, kick: &[0, 3, 8, 11], bass: &[0, 3, 8, 11], lead: Lead::Flute, perc: Perc::Hands, mode: DUNES, hook: &[(0, 4), (3, 5), (4, 4), (6, 3), (8, 2), (11, 1), (12, 2), (16, 3), (19, 2), (20, 1), (24, 0)], comp: Comp::Bows, beat: Drums::Clave, low: Bassist::Sub, solo: Lead::Koto, ..BASE_TUNE },
    width: 9.5,
    ramps: &[kicker(0.6, 0.45), kicker(4.5, -0.4)],
    blocks: &[(2.3, 0.), (8.5, 0.)],
    movers: &[(2.6, 0.8, 0.8), (2.72, 0.8, 1.1), (12.5, 0.8, 0.9), (16.08, 0.8, 1.)],
    machines: &[machine(6.35, -0.5, Act::Stomp(3.4), 4., 0.), machine(6.65, 0.5, Act::Stomp(3.4), 4., 0.5), machine(12.75, 0., Act::Vent, 4., 0.)],
    zones: &[zone(14.2, 14.8, (-1., 1.), Does::Wind(9.)), zone(4.2, 4.42, (0.1, 1.), Does::Bog(0.6)), zone(16.28, 16.6, (-1., 0.05), Does::Bog(0.6))],
    glides: &[(10.12, 11.3)],
    hoops: &[(10.421, 0.65, 0.0), (10.748, 0.18, 1.3), (11.035, -0.31, 2.0)],
    arches: &[0.5, 5.5, 8.05, 13.5],
    surf: &[(5.5, 9.5, 1), (14.1, 14.9, 2)],
    shortcut: Some((663., Route::Cache, Entry::Soft, "cat")),
    boxes: &[(171., Lineup::Split), (251., Lineup::Right), (393., Lineup::Left), (875., Lineup::Right), (1117., Lineup::Sweep), (1373., Lineup::Left)],
    pads: &[(171., 0.), (393., 0.51), (534., -0.51), (780., -0.26), (972., 0.55), (1276., -0.47)],
    halls: &[Hall { from: 372., to: 464., shape: Room::Corbel, skin: Lining::Blocks(3., 1.5), hull: Hull::Pyramid, high: 16., grow: [9., 11.], dim: 0.3, cols: [0xD8A860, 0xB9803C, 0xE0B870], light: [1., 0.6, 0.22], trims: &[Trim::Torches, Trim::Model("column0", false, 0.62)] }],
    ..BASE
};

fn pharaoh(x: &mut Ctx) {
    tomb(x);
    x.tunnel(&["arch"], (8.45, 9.55), 16., 1.25, Some([1., 0.63, 0.25]));
    x.arches("arch", 1.);
    // The great pyramid fills the first loop of the road
    x.landmarks(&["pyramid", "cat"], true, 2.2);
    x.landmarks(&["pyramid", "cat", "pyramid", "pyramid"], false, 2.8);
    x.row(&["column0", "obelisk", "column0", "column1"], (0., 0.95), 15., 0., 1.6, 1.);
    x.row(&["column0", "column1", "column0"], (5.6, 9.4), 12., 0., 1.4, 1.);
    x.row(&["cat"], (15., 16.), 60., 1., 4., 0.8);
    x.row(&["obelisk"], (15., 16.), 24., -1., 3., 1.);
    camels(x, 26);
    x.wild(&["palm0", "palm1"], 60, (4., 50.), (0.9, 1.3));
    x.wild(&["rock0", "rock1", "rock2"], 120, (1.8, 70.), (0.4, 2.6));
    x.wild(&["column1", "jars"], 40, (3., 60.), (0.8, 1.4));
    x.skyline(&["pyramid"], 7, (170., 330.), (2.2, 4.), 1.);
    x.balloons(5);
    x.grass(70, 12., 0.42, (0x8E7A3E, 0xDCC878), &[]);
}

/// The treasure chamber: heaps of gold under a shaft of sun, watched over by a great cat.
fn tomb(x: &mut Ctx) {
    let sh = Shell::new(x.t, 0);
    let gold = hex(0xFFC43A);
    let (mut m, mut b, mut g) = (Mb::new(), Mb::new(), Mb::new());
    let mid = (sh.h.from + sh.h.to) / 2.;
    let far = if sh.aside(mid, 1.) > sh.aside(mid, -1.) { 1. } else { -1. };
    sh.stand(x, "cat", mid, far, (sh.aside(mid, far) / 21.).min(0.62));
    for (k, s) in sh.along(7.).into_iter().enumerate() {
        for side in [-1., 1.] {
            let room = sh.aside(s, side);
            let r = |i: i32| hash2(k as i32 * 11 + i, side as i32 + 5);
            if room < 4. || (side == far && (s - mid).abs() < 9.) {
                continue;
            }
            // Coins, then whatever was thrown on top
            let big = (room * 0.42).min(3.);
            let p = sh.by(s, side, room - big - 0.2, 0.);
            m.sq(p, Vec3::new(big, big * 0.62, big), (1., 1.), Quat::IDENTITY, gold, 18);
            for n in 0..46 {
                let (a, d) = (TAU * r(n + 100), r(n + 200).sqrt());
                let y = big * 0.62 * (1. - d * d).max(0.).sqrt();
                let c = p + Vec3::new(a.cos() * d * big, y, a.sin() * d * big);
                let tilt = Quat::from_euler(EulerRot::XYZ, 1.4 * (r(n + 300) - 0.5), 0., 1.4 * (r(n + 400) - 0.5));
                m.tube(&[c - tilt * Vec3::Y * 0.04, c + tilt * Vec3::Y * 0.06], &[0.21], shade(gold, 0.8 + 0.5 * r(n)), 9);
            }
            for n in 0..3 {
                let tone = [hex(0xFF3A5A), hex(0x2FD6A0), hex(0x3A8CFF)][(k + n as usize) % 3];
                let d = Vec3::new(r(n + 60) - 0.5, 0., r(n + 63) - 0.5) * big;
                gem(&mut m, p + d + Vec3::Y * big * 0.42, Vec3::new(r(n + 50) - 0.5, 0.95, r(n + 53) - 0.5), 0.26, tone);
            }
            // Painted coffins stand open-eyed in between
            if k % 2 == 0 {
                let q = sh.facing(s + 3.5, side);
                let c = sh.by(s + 3.5, side, room - 1.1, 0.);
                m.sq(c + Vec3::Y * 1.9, Vec3::new(0.95, 1.95, 0.5), (0.5, 0.8), q, hex(0x1F6F9C), 16);
                for i in 0..5 {
                    m.sq(c + Vec3::Y * (0.6 + 0.5 * i as f32) + q * Vec3::NEG_Z * 0.08, Vec3::new(0.93 - 0.05 * i as f32, 0.09, 0.5), (0.4, 0.8), q, gold, 14);
                }
                m.sq(c + Vec3::Y * 3.35 + q * Vec3::NEG_Z * 0.15, Vec3::new(0.62, 0.72, 0.46), (0.8, 0.8), q, gold, 16);
                for e in [-0.22, 0.22] {
                    m.sq(c + Vec3::Y * 3.45 + q * Vec3::new(e, 0., -0.6), Vec3::new(0.13, 0.07, 0.06), (1., 1.), q, hex(0x1A1420), 8);
                }
            }
        }
    }
    // Lit signs cut in a band along both walls
    for s in sh.along(2.4) {
        for side in [-1., 1.] {
            let f = x.t.frame(s);
            let r = |i: i32| hash2((s * 3.) as i32 + i, side as i32 + 8);
            let y = 6.6;
            let wall = (0..=40).map(|i| sh.inner(s, 0.5 + side * i as f32 / 80.)).filter(|p| p.1 > y).map(|p| p.0.abs()).fold(0., f32::max);
            let c = sh.p(s, side * (wall - 0.04), y);
            let q = |a: f32, b: f32| c + f.tan * a + Vec3::Y * b;
            let col = [2.4, 1.1, 0.25, 1.];
            match (r(1) * 4.) as i32 {
                0 => drop(g.torus(q(0., 0.2), sh.facing(s, side) * Quat::from_rotation_x(PI / 2.), 0.34, Vec2::splat(0.07), 1., col, (16, 6))),
                1 => drop(g.tube(&[q(-0.5, 0.), q(-0.25, 0.3), q(0., 0.), q(0.25, 0.3), q(0.5, 0.)], &[0.07], col, 5)),
                2 => drop(g.tube(&[q(0., -0.5), q(0., 0.6), q(0.4, 0.3)], &[0.07], col, 5)),
                _ => drop(g.tube(&[q(-0.4, 0.4), q(0., 0.65), q(0.4, 0.4), q(0., 0.15), q(-0.4, 0.4)], &[0.07], col, 5)),
            };
        }
    }
    // Painted friezes: lapis, red and gold, one above the other
    for side in [-1f32, 1.] {
        for (y, r, c) in [(4.9, 0.17, 0x1F6FB8), (5.25, 0.13, 0xC8402E), (8.3, 0.13, 0xC8402E), (8.65, 0.17, 0x1F6FB8), (12.5, 0.3, 0xFFC43A)] {
            let pts: Vec<Vec3> = (0..=40).filter_map(|i| {
                let s = mix(sh.h.from + 1.5, sh.h.to - 1.5, i as f32 / 40.);
                let a = (0..=60).map(|i| sh.inner(s, 0.5 + side * i as f32 / 120.)).filter(|p| p.1 > y).map(|p| p.0.abs()).fold(0., f32::max);
                (a > 0.3).then(|| sh.p(s, side * (a - 0.012), y))
            }).collect();
            m.tube(&pts, &[r], hex(c), 6);
        }
    }
    // Noon through a hole at the apex, ringed with gold
    let top = sh.p(mid, 0., sh.tall(mid) - 0.7);
    let q = turned(yaw_of(x.t.frame(mid).tan));
    m.cube(top, Vec3::new(3.1, 0.25, 3.1), q, gold);
    g.cube(top - Vec3::Y * 0.3, Vec3::new(2.4, 0.1, 2.4), q, [7., 6., 4., 1.]);
    shaft(&mut b, top, sh.p(mid, 0.1, -4.), (2., 7.), [1.9, 1.3, 0.55, 0.22]);
    pool(&mut b, x.t, (mid, 0.), (8., 8.), [1.9, 1.3, 0.5, 0.2]);
    x.solid(m, 0.28, 0.75);
    x.glow(g);
    x.beam(b);
    x.lamp(sh.by(mid, far, 2., 6.), [1., 0.7, 0.25], 2_500_000., 26.);
}

fn camels(x: &mut Ctx, n: usize) {
    for (k, p) in x.spots(n, 4., 45., |_| true).into_iter().enumerate() {
        if x.fits(p, 1.8, 4.) {
            x.keep.push((p, 2.));
            let q = turned(x.rng.range(0., TAU));
            x.moving("camel", at(p), Motion::Swing { rest: q, axis: Vec3::Y, reach: 0.2, rate: 0.4, phase: k as f32 });
        }
    }
}

const DUSK: Look = Look {
    air: &[(Air::Crickets, 0.4), (Air::Wind, 0.3)],
    top: (0x2B3F94, 0.9),
    horizon: (0xFF9E6A, 1.1),
    below: (0x6A4048, 0.6),
    sun: Vec3::new(-0.7, 0.22, 0.45),
    disc: 0.998,
    sun_col: (0xFFB868, 1.5),
    cloud: (0xF0A0A0, 1.1),
    cover: 0.36,
    stars: 0.7,
    light: (9000., 0xFFBE84),
    fog: 0xD98E78,
    fog_sun: (0xFFC07A, 0.6),
    fog_far: 680.,
    env: 1900.,
    exposure: 0.15,
    bloom: 0.17,
    grow: (0.3, 1.4, 0.5),
    land: [skin(SAND, 0xE8BC80, 0xD49E62, 6.), skin(GRASS, 0x8EA84E, 0x6E9444, 4.), skin(ROCK, 0xC89A6E, 0xA87850, 12.), skin(TILES, 0xE0BE8E, 0xC89E6E, 4.).joint(1.)],
    way: [skin(TILES, 0xD8B484, 0xBE9468, 3.6).joint(1.), skin(TILES, 0x3E9A9E, 0xE8D2A0, 3.).joint(0.8), skin(SAND, 0xE8BC78, 0xD6A464, 5.), skin(SAND, 0xE8BC80, 0xD49E62, 5.)],
    blow: 0.5,
    kerb: Kerb::Stripes(0xD8362E, 0xF7C948),
    liquid: Some(Liquid { kind: Fluid::Water, deep: 0x14606E, shallow: 0x58C8B8 }),
    weather: CALM,
    ..LOOK
};

pub const OASIS: TrackDef = TrackDef {
    name: "Oasis Bazaar",
    blurb: "Tight market streets at dusk, where a wrong turn costs the pots",
    widths: &[(2., 3.5, 9.8), (6., 8., 7.4), (14.85, 16., 10.)],
    path: Path::Corners(1.06, &[
        (154., 0., 27., 6.),
        (154., 81., 24., 6.),
        (82., 81., 22., 7.),
        (82., 154., 23., 10.),
        (216., 143., 30., 14.),
        (240., 248., 41., 18.),
        (114., 262., 33., 19.),
        (21., 183., 26., 14.),
        (-71., 285., 35., 10.),
        (-128., 163., 29., 7.),
        (-206., 148., 32., 6.),
        (-206., 68., 23., 6.),
        (-124., 68., 21., 6.),
        (-124., 0., 24., 6.),
    ]),
    land: Land::Pools(2.),
    look: &DUSK,
    place: oasis,
    tune: Tune { bpm: 136., root: 59., minor: true, chords: [0., 1., 5., 0., 8., 10., 1., 0.], seed: 157, kick: &[0, 6, 8, 14], bass: &[0, 6, 8, 14], busy: true, lead: Lead::Koto, perc: Perc::Hands, mode: DUNES, hook: &[(0, 0), (2, 2), (4, 4), (6, 5), (8, 7), (10, 5), (12, 4), (16, 5), (18, 4), (20, 2), (22, 1), (24, 2)], comp: Comp::Strum, beat: Drums::Clave, low: Bassist::Slap, solo: Lead::Flute, ..BASE_TUNE },
    width: 8.,
    shoulder: 3.5,
    ramps: &[kicker(12.5, 0.4), kicker(28.4, -0.4)],
    blocks: &[(8.4, 0.), (16.5, 0.), (20.5, 0.)],
    movers: &[(8.75, 0.75, 1.2), (18.5, 0.75, 1.), (0.6, 0.75, 1.1)],
    machines: &[machine(10.35, -0.4, Act::Spring, 1., 0.), machine(10.65, 0.4, Act::Spring, 1., 0.)],
    gaps: &[(14.45, 11.)],
    bridges: &[(14.35, 14.85, 7.)],
    arches: &[2.5, 11.5, 19.5, 27.5],
    surf: &[(3.5, 9.5, 1), (19.5, 21.5, 1)],
    paved: &[(21.5, 10.)],
    tide: (4., 4.),
    boxes: &[(155., Lineup::Left), (335., Lineup::Right), (474., Lineup::Sweep), (690., Lineup::Split), (939., Lineup::Left), (1183., Lineup::Right), (1329., Lineup::Sweep)],
    pads: &[(155., 0.47), (301., -0.49), (601., 0.45), (730., -0.14), (939., 0.53), (1183., -0.51), (1391., 0.49)],
    ..BASE
};

fn oasis(x: &mut Ctx) {
    sails(x, 3.85, 6, [0xDA3E31, 0xFFA41A, 0x009E9F]);
    x.arches("arch", 0.92);
    x.town(&["house0", "house1", "house2"], (21.6, 9.9), 3, 5.5, 1.2);
    x.row(&["stall0", "jars", "stall1", "stall2"], (22., 9.5), 9.5, 0., 0.9, 1.);
    x.strings((22., 9.8), 24., &[0xFFB040, 0xFF6A4A, 0x5AD0C0], 2.6);
    x.landmarks(&["cat", "pyramid"], false, 1.6);
    // Carpets fly over the market
    x.traffic("carpet", 5, 13., 13.5, 9., 1.3);
    x.traffic("carpet", 4, -11., -13.5, 11.5, 1.3);
    camels(x, 22);
    x.wild(&["palm0", "palm1"], 230, (2.6, 60.), (0.8, 1.35));
    x.wild(&["bush"], 110, (1.6, 40.), (0.6, 1.2));
    x.wild(&["rock0", "rock1", "jars"], 60, (2., 50.), (0.5, 1.4));
    x.grass(240, 14., 0.5, (0x4E7A34, 0xC4CC62), &[0xFF7A50, 0xFFFFFF]);
}
