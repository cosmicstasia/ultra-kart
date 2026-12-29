//! A fair that never closed, and the moor behind it.
use super::*;

pub const LOOK: Look = Look {
    packs: &["haunted"],
    air: &[(Air::Crickets, 0.5)],
    top: (0x140A30, 1.),
    horizon: (0x7A3A8E, 0.85),
    below: (0x1E1438, 0.8),
    sun: Vec3::new(0.45, 0.38, -0.7),
    disc: 0.9955,
    sun_col: (0xFFE6B0, 1.1),
    cloud: (0x4A2E6E, 0.7),
    cover: 0.5,
    stars: 1.4,
    light: (4800., 0xC8B4FF),
    fog: 0x46286A,
    fog_sun: (0xFFB868, 0.15),
    fog_far: 480.,
    env: 4200.,
    saturation: 1.1,
    exposure: 0.25,
    bloom: 0.26,
    land: [skin(DIRT, 0x6E5A70, 0x584660, 5.), skin(GRASS, 0x5E7E6A, 0x46604E, 4.), skin(ROCK, 0x6E6488, 0x524A6E, 11.), skin(STONE, 0x8078A0, 0x645C84, 4.).joint(1.)],
    grow: (-50., -49., 0.85),
    way: [skin(STONE, 0x7E7698, 0x68607E, 4.2).joint(1.), skin(PLANKS, 0x7E5E78, 0x64485E, 3.4), skin(DIRT, 0x6E5A70, 0x584660, 5.), skin(LEAVES, 0x9A5E4A, 0x7E4640, 4.)],
    blow: 0.8,
    paint: Paint::None,
    kerb: Kerb::Glow([4.5, 1.6, 0.2], [1.2, 4.2, 0.6]),
    rail: Rail::Boards(0x5A3A8E, 0xD8722A, 0x2E2640, 0x5A3A8E),
    deck: 0x4A3E5E,
    weather: Weather { rate: 22., col: [0.8, 2.2, 0.5, 0.6], ..FIREFLIES },
    dust: [0.45, 0.38, 0.5],
    ..look::BASE
};

pub const CARNIVAL: TrackDef = TrackDef {
    name: "Haunted Carnival",
    blurb: "Last ride of the night: falling coffins and rolling pumpkins",
    widths: &[(2., 3.6, 10.), (6., 7.4, 7.6), (10.8, 12., 10.1)],
    path: Path::Corners(0.91, &[
        (177., 0., 57., 8.),
        (260., 156., 47., 10.),
        (96., 197., 42., 18.),
        (12., 113., 57., 22.),
        (12., -125., 34., 24.),
        (-86., -216., 33., 20.),
        (-191., -79., 29., 13.),
        (-270., -165., 29., 13.),
        (-345., -72., 32., 8.),
        (-224., 0., 49., 8.),
    ]),
    land: Land::Hills(11., 42.),
    look: &LOOK,
    place: carnival,
    tune: Tune { bpm: 144., root: 57., minor: true, chords: [0., 5., 7., 0., 8., 5., 7., 0.], seed: 181, kick: &[0, 4, 8, 12], bass: &[0, 4, 8, 12], lead: Lead::Organ, perc: Perc::Shaker, mode: HARMONIC, hook: &[(0, 4), (2, 5), (4, 4), (6, 3), (8, 2), (12, 6), (16, 7), (18, 6), (20, 7), (24, 4)], comp: Comp::Skank, beat: Drums::March, low: Bassist::Upright, solo: Lead::MusicBox, busy: true, ..BASE_TUNE },
    ramps: &[kicker(4.5, 0.4), kicker(16.25, -0.4), kicker(20.17, 0.45)],
    blocks: &[(2.5, 0.), (12.6, 0.)],
    movers: &[(6.4, 0.8, 1.), (6.7, 0.8, 1.3), (20.62, 0.8, 1.2), (0.7, 0.8, 1.1)],
    machines: &[machine(8.18, -0.5, Act::Stomp(3.2), 3.8, 0.), machine(8.3, 0.5, Act::Stomp(3.2), 3.8, 0.5), machine(18.35, -0.5, Act::Stomp(3.2), 4., 0.), machine(18.65, 0.5, Act::Stomp(3.2), 4., 0.5), machine(8.85, 0., Act::Spring, 1., 0.)],
    gaps: &[(10.4, 11.)],
    bridges: &[(8.36, 8.7, 11.), (10.25, 10.8, 9.)],
    arches: &[1.5, 7.5, 11.5, 15.5],
    surf: &[(7.5, 11.5, 1)],
    shortcut: Some((891., Route::Cache, Entry::Needle, "pumpkin0")),
    boxes: &[(188., Lineup::Right), (353., Lineup::Left), (570., Lineup::Split), (769., Lineup::Sweep), (1105., Lineup::Right), (1389., Lineup::Left)],
    pads: &[(188., -0.54), (353., 0.44), (459., -0.48), (681., 0.55), (793., 0.), (1105., -0.47), (1357., -0.48)],
    halls: &[Hall { from: 272., to: 386., shape: Room::Vault, skin: Lining::Planks, hull: Hull::Gable, high: 13.5, grow: [7., 6.], dim: 0.35, cols: [0x5A3B5E, 0x2E2036, 0x4B3C5C], light: [0.6, 1., 0.45], trims: &[Trim::Lanterns(0x8CFF5A), Trim::Windows(0x8A3FD8), Trim::Chandeliers, Trim::Model("pumpkin0", false, 0.55)] }],
    ..BASE
};

fn carnival(x: &mut Ctx) {
    ballroom(x);
    sails(x, 3.8, 5, [0xB42C63, 0x7740A8, 0xFD9540]);
    x.arches("arch", 1.);
    // The big wheel still turns
    if let Some(&(p, r)) = x.clearings(1, true).first() {
        let q = x.facing(p);
        let k = (r / 7.).min(2.2);
        x.keep.push((p, 7. * k));
        x.place("carousel", at(p).with_rotation(q).with_scale(Vec3::splat(k)));
        x.lamp(p + Vec3::Y * 9. * k, [1., 0.6, 0.25], 6_000_000., 50.);
    }
    x.landmarks(&["tent", "carousel", "tent"], true, 1.8);
    x.landmarks(&["mansion", "tent", "carousel", "tent"], false, 1.8);
    x.row(&["tent"], (17.6, 2.), 26., 0., 5., 1.);
    x.street("lamp", (0., 20.), 24., Some(([1., 0.5, 0.18], 1_700_000.)));
    x.strings((18., 2.), 24., &[0xFFB040, 0x7CFF6A, 0xB07CFF], 2.8);
    spooks(x, 26);
}

/// The ballroom of the big house: portraits that watch, a table laid for nobody, and dancers.
fn ballroom(x: &mut Ctx) {
    let sh = Shell::new(x.t, 0);
    let (gold, wood) = (hex(0xB98A3A), hex(0x4A2A3A));
    let (mut m, mut g) = (Mb::new(), Mb::new());
    let mid = (sh.h.from + sh.h.to) / 2.;
    let far = if sh.aside(mid, 1.) > sh.aside(mid, -1.) { 1. } else { -1. };
    for (k, s) in sh.along(9.5).into_iter().enumerate() {
        for side in [-1., 1.] {
            // Portraits high between the windows, each with eyes that glow
            let f = x.t.frame(s);
            let (up, out) = (Vec3::Y, f.right * -side);
            let r = |i: i32| hash2(k as i32 * 5 + i, side as i32 + 3);
            let (w, h) = (1.15 + 0.35 * r(1), 1.5 + 0.4 * r(2));
            let c = sh.p(s, side * 0.96, 7.4 + 0.5 * r(3));
            let q = sh.facing(s, side) * Quat::from_rotation_z(0.12 * (r(4) - 0.5));
            m.cube(c, Vec3::new(w + 0.22, h + 0.22, 0.12), q, gold);
            m.cube(c + out * 0.12, Vec3::new(w, h, 0.05), q, [hex(0x3A2A52), hex(0x24383A), hex(0x4A2230)][k % 3]);
            m.sq(c + out * 0.2 + up * 0.35, Vec3::new(0.46, 0.6, 0.12), (1., 1.), q, hex(0xD8CDB8), 14);
            m.sq(c + out * 0.2 - up * 0.85, Vec3::new(0.85, 0.6, 0.1), (0.8, 0.8), q, hex(0x2A1A30), 12);
            for e in [-0.17, 0.17] {
                g.sq(c + out * 0.31 + up * 0.42 + f.tan * e, Vec3::splat(0.08), (1., 1.), q, [1.2, 5., 0.6, 1.], 8);
            }
        }
    }
    // A long table with candles down the roomier side
    let (a, b) = (mid - 17., mid + 17.);
    let off = |s: f32| (sh.aside(s, far) * 0.5).max(1.6);
    let n = 22;
    for i in 0..n {
        let s = mix(a, b, i as f32 / (n - 1) as f32);
        let q = sh.facing(s, far);
        m.cube(sh.by(s, far, off(s), 1.25), Vec3::new(0.84, 0.09, 1.05), q, hex(0xE9E2F2));
        m.cube(sh.by(s, far, off(s), 1.02), Vec3::new(0.84, 0.16, 1.1), q, hex(0xC9BEDA));
        if i % 3 == 0 {
            m.cube(sh.by(s, far, off(s), 0.6), Vec3::new(0.14, 0.5, 0.8), q, wood);
        }
        if i % 2 == 0 {
            for d in [-1.9, 1.9] {
                // Tall-backed chairs
                let p = sh.by(s, far, off(s) + d, 0.);
                let back = x.t.frame(s).right * far * d.signum() * 0.36;
                m.cube(p + Vec3::Y * 0.75, Vec3::new(0.42, 0.08, 0.42), q, wood);
                m.cube(p + back + Vec3::Y * 1.45, Vec3::new(0.42, 1.3, 0.07), q, wood);
            }
            let p = sh.by(s, far, off(s), 1.35);
            m.tube(&[p, p + Vec3::Y * 0.1, p + Vec3::Y * 0.75], &[0.3, 0.07, 0.06], gold, 10);
            for d in [-0.32, 0., 0.32] {
                let e = p + x.t.frame(s).tan * d + Vec3::Y * (0.95 - 0.5 * d.abs());
                m.cyl(e - Vec3::Y * 0.25, e, 0.06, hex(0xF4EEDC), 7);
                g.sq(e + Vec3::Y * 0.16, Vec3::new(0.07, 0.17, 0.07), (1., 1.), Quat::IDENTITY, [4., 4.6, 1.2, 1.], 8);
            }
        }
    }
    x.solid(m, 0.6, 0.1);
    x.glow(g);
    // Couples waltz on the other side, in and out of the walls
    for (k, s) in sh.along(24.).into_iter().enumerate() {
        let c = sh.by(s, -far, sh.aside(s, -far) * 0.5, 0.7);
        for n in 0..2 {
            let m = Motion::Circle { c, r: 1.15, phase: k as f32 + n as f32 * PI, rate: 1.5 };
            x.moving("ghost", at(c).with_scale(Vec3::splat(1.5)), m);
        }
    }
}

fn spooks(x: &mut Ctx, ghosts: usize) {
    x.row(&["pumpkin0", "pumpkin1"], (0.2, 19.9), 13., 0., 1.3, 0.8);
    x.wild(&["deadtree"], 150, (4., 80.), (0.8, 1.6));
    x.wild(&["grave0", "grave1", "grave2"], 170, (2.4, 40.), (0.8, 1.3));
    x.wild(&["pumpkin0", "pumpkin1"], 110, (1.8, 50.), (0.5, 1.7));
    x.wild(&["rock0", "rock1"], 60, (2., 60.), (0.5, 2.));
    x.hang(&["ghost"], ghosts, (1.5, 18.), (1.4, 5.), (1., 1.7));
    for k in 0..9 {
        let f = x.t.frame(k as f32 / 9. * x.t.len);
        x.flock("bat", 5, f.pos + Vec3::Y * 15., 9., (8., 18.), 1.3);
    }
    x.grass(330, 14., 0.5, (0x2A3E3E, 0x7E9A7A), &[0xB07CFF, 0x7CFF9A]);
}

const MOOR: Look = Look {
    air: &[(Air::Wind, 0.6), (Air::Crickets, 0.25)],
    top: (0x1A2A40, 0.9),
    horizon: (0x7E9A94, 0.7),
    below: (0x26343A, 0.8),
    sun: Vec3::new(-0.5, 0.3, 0.6),
    disc: 0.993,
    sun_col: (0xE0FFF0, 0.9),
    cloud: (0x5E767E, 0.7),
    cover: 0.68,
    stars: 0.5,
    light: (5200., 0xC4E0E0),
    fog: 0x5E7E7E,
    fog_sun: (0xD0F0E0, 0.3),
    fog_far: 250.,
    env: 3000.,
    saturation: 0.98,
    land: [skin(DIRT, 0x5E5448, 0x4A4238, 5.), skin(GRASS, 0x7E8A54, 0x5A7050, 4.), skin(ROCK, 0x6A7478, 0x505A60, 11.), skin(STONE, 0x7E8688, 0x646C70, 4.).joint(1.)],
    grow: (0.4, 1.6, 0.85),
    way: [skin(STONE, 0x7E8482, 0x666C6C, 4.2).joint(1.), skin(PLANKS, 0x7E6A56, 0x645242, 3.4), skin(DIRT, 0x5E5040, 0x4A4034, 5.), skin(DIRT, 0x5E5448, 0x4A4238, 5.)],
    kerb: Kerb::Stripes(0x5E6E6A, 0x8E9A92),
    rail: Rail::Rope(0x4A4038, 0x8E8470),
    liquid: Some(Liquid { kind: Fluid::Goo, deep: 0x1E3A2A, shallow: 0x4E7E4E }),
    weather: Weather { rate: 30., col: [0.5, 2., 1.4, 0.6], ..FIREFLIES },
    ..LOOK
};

pub const WRAITH: TrackDef = TrackDef {
    name: "Wraithmoor",
    blurb: "Lost in the fog: broken causeways, clinging mud, and the wind",
    widths: &[(2., 2.9, 7.5), (4., 6., 10.), (10.75, 12.1, 10.2)],
    path: Path::Corners(1.09, &[
        (-147., 0., 62., 6.),
        (-275., 45., 38., 7.),
        (-188., 153., 43., 13.),
        (-53., 148., 38., 21.),
        (-64., 256., 37., 25.),
        (78., 300., 56., 19.),
        (128., 169., 35., 10.),
        (241., 169., 45., 8.),
        (216., 65., 53., 6.),
        (105., 0., 59., 6.),
    ]),
    land: Land::Pools(1.8),
    look: &MOOR,
    place: wraith,
    tune: Tune { bpm: 120., root: 52., minor: true, chords: [0., 1., 8., 7., 0., 3., 1., 7.], seed: 191, kick: &[0, 6], bass: &[0, 6, 8], lead: Lead::Organ, perc: Perc::None, mode: HARMONIC, hook: &[(0, 0), (6, 2), (8, 4), (14, 5), (16, 6), (24, 4), (28, 1)], comp: Comp::Bows, beat: Drums::Half, low: Bassist::Sub, solo: Lead::Flute, busy: true, ..BASE_TUNE },
    ramps: &[kicker(18.5, 0.4)],
    blocks: &[(4.6, 0.), (14.5, 0.)],
    movers: &[(6.4, 0.8, 1.), (6.7, 0.8, 1.2), (16.5, 0.8, 1.1)],
    machines: &[machine(4.35, 0., Act::Bolt, 5., 0.), machine(19.12, -0.4, Act::Bolt, 5., 0.3), machine(19.96, 0.4, Act::Bolt, 5., 0.8)],
    zones: &[zone(2.2, 2.8, (0., 1.), Does::Bog(0.6)), zone(12.3, 12.8, (-1., 0.), Does::Bog(0.6)), zone(16.1, 16.85, (-1., 1.), Does::Wind(8.))],
    gaps: &[(10.25, 11.), (8.25, 10.)],
    bridges: &[(8.1, 8.65, 8.), (10.1, 10.75, 8.)],
    arches: &[0.6, 7.5, 13.5],
    surf: &[(8., 11., 1), (2.1, 2.9, 2), (12.2, 12.9, 2)],
    tide: (4., 4.),
    shortcut: Some((521., Route::Cache, Entry::Soft, "pumpkin1")),
    boxes: &[(109., Lineup::Split), (284., Lineup::Left), (640., Lineup::Right), (855., Lineup::Left), (1132., Lineup::Right)],
    pads: &[(109., 0.), (250., -0.51), (566., 0.18), (662., -0.18), (855., 0.43), (1026., -0.42)],
    ..BASE
};

fn wraith(x: &mut Ctx) {
    x.row(&["fence"], (5.1, 6.2), 3.8, 0., 0.8, 1.3);
    x.arches("arch", 1.);
    x.landmarks(&["mansion"], true, 1.5);
    x.landmarks(&["mansion", "mansion"], false, 1.8);
    x.street("lamp", (0., 20.), 34., Some(([0.75, 1., 0.5], 1_500_000.)));
    x.row(&["fence"], (19.2, 1.), 3.8, 0., 0.7, 1.);
    x.row(&["fence"], (12.9, 14.), 3.8, 0., 0.7, 1.);
    spooks(x, 40);
}
