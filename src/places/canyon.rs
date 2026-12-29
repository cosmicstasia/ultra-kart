//! Red rock country: mesas, ore trains and a mining town.
use super::*;

pub const LOOK: Look = Look {
    packs: &["canyon", "western"],
    air: &[(Air::Wind, 0.6)],
    top: (0x3566B8, 0.85),
    horizon: (0xFFC08A, 1.05),
    below: (0x7A3B22, 0.5),
    sun: Vec3::new(-0.72, 0.27, 0.42),
    disc: 0.9988,
    sun_col: (0xFFC47E, 1.3),
    cloud: (0xFFD9C2, 1.35),
    light: (11500., 0xFFC892),
    fog: 0xEBB38F,
    fog_sun: (0xFFDC9F, 0.6),
    fog_far: 850.,
    env: 1300.,
    saturation: 1.06,
    exposure: 0.1,
    bloom: 0.13,
    land: [skin(DIRT, 0xD08A55, 0xE6B47C, 6.), skin(SAND, 0xDDA468, 0xC47A48, 5.), skin(ROCK, 0xC4683E, 0xA9502F, 13.), skin(PLANKS, 0x9A7048, 0x7E5836, 3.4)],
    grow: (-50., -49., 0.45),
    strata: 1.,
    way: [skin(ASPHALT, 0x7A6A62, 0x685850, 3.), skin(PLANKS, 0xB07F50, 0x8E6240, 3.4), skin(DIRT, 0xC98A58, 0xAE6C42, 5.), skin(SAND, 0xDDA468, 0xC98850, 5.)],
    blow: 0.85,
    kerb: Kerb::Stripes(0xF0A020, 0x2B2522),
    rail: Rail::Boards(0x9A5B33, 0x7E4727, 0x5E3620, 0x9A5B33),
    deck: 0x7E6A56,
    weather: DRIFT,
    dust: [0.62, 0.33, 0.18],
    ..look::BASE
};

pub const EMBER: TrackDef = TrackDef {
    name: "Ember Canyon",
    blurb: "Slide between red mesas, then soar across the canyon",
    shoulder: 4.,
    land: Land::Mesas(13.),
    look: &LOOK,
    place: ember,
    tune: Tune { bpm: 132., root: 57., minor: true, chords: [0., 0., 10., 8., 0., 3., 10., 7.], seed: 64, kick: &[0, 6, 10], bass: &[0, 3, 6, 8, 11, 14], lead: Lead::Twang, mode: DORIAN, hook: &[(0, 0), (3, 2), (4, 3), (8, 4), (14, 3), (16, 2), (19, 3), (20, 4), (24, 6)], comp: Comp::Strum, beat: Drums::Half, low: Bassist::Slap, solo: Lead::Flute, ..BASE_TUNE },
    path: Path::Points(1.26, &[
        (0., 0., 8., 8.5, true),
        (80., 5., 8., 9.6, true),
        (151., 34., 12., 9.6, true),
        (181., 91., 19., 8.7, true),
        (130., 134., 26., 8., true),
        (75., 120., 28., 7.5, true),
        (25., 83., 21., 7.5, true),
        (-28., 90., 14., 8., true),
        (-50., 136., 10., 8., true),
        (-34., 194., 8., 8., true),
        (-66., 241., 13., 8., true),
        (-136., 218., 17., 8., true),
        (-179., 174., 22., 7.5, true),
        (-137., 107., 23., 7.5, true),
        (-150., 58., 16., 9.3, true),
        (-132., 12., 10., 9.6, true),
        (-70., -6., 8., 8.5, true),
    ]),
    ramps: &[
        RampDef { at: 0.318, lat: 0., half: FULL, len: 11., h: 2.6 },
        RampDef { at: 0.945, lat: -0.45, half: 3., len: 9., h: 1.8 },
    ],
    blocks: &[(0.17, 0.), (0.615, 0.1)],
    movers: &[(0.29, 0.8, 1.0), (0.87, 0.8, 0.9), (0.89, 0.8, 1.2)],
    glides: &[(0.318, 0.414)],
    hoops: &[(0.343, 0.8, 1.), (0.379, -0.9, 0.), (0.394, 0.2, -1.)],
    bridges: &[(0.3175, 0.4155, 27.)],
    arches: &[0.2, 0.5, 0.71],
    shortcut: Some((794., Route::Vault, Entry::Gust, "cactus0")),
    boxes: &[(137., Lineup::Right), (327., Lineup::Left), (513., Lineup::Right), (738., Lineup::Left), (1110., Lineup::Split)],
    pads: &[(137., -0.45), (327., 0.52), (420., 0.), (633., -0.55), (933., 0.42), (1150., -0.44)],
    halls: &[Hall { from: 262., to: 388., shape: Room::Cave, skin: Lining::Strata, hull: Hull::Mound, high: 14., grow: [10., 9.], dim: 0.35, cols: [0x8E4636, 0xD9A878, 0x5E3248], light: [1., 0.76, 0.48], trims: &[Trim::Crystals(0x36D6C0), Trim::Lanterns(0xFFB44A)] }],
    ..BASE
};

fn ember(x: &mut Ctx) {
    mineworks(x);
    x.tunnel(&["timber"], (0.124, 0.173), 10., 1.15, Some([1., 0.48, 0.16]));
    let t = x.t;
    x.arches("arch", 1.05);
    // An ore train circling the middle of the canyon on its trestle
    if let Some(&(p, r)) = x.clearings(1, true).first() {
        ore_train(x, p, r - 5.);
        x.place("mine", at(p).with_rotation(turned(0.7)).with_scale(Vec3::splat(1.3)));
    }
    windmills(x, 9);
    let _ = t;
    dry_land(x);
}

/// The old crystal mine: carts on rails, timber props, and the seams they were digging.
fn mineworks(x: &mut Ctx) {
    let sh = Shell::new(x.t, 0);
    let (wood, iron) = (hex(0x6B4426), hex(0x4A4440));
    let (mut m, mut g) = (Mb::new(), Mb::new());
    // Props stand hard against the barrier, so the cavern opens out behind them
    for s in sh.along(17.) {
        let tan = x.t.frame(s).tan;
        for side in [-1., 1.] {
            let q = sh.facing(s, side);
            for d in [-1.9, 1.9] {
                let foot = sh.by(s, side, 0.9, 0.) + tan * d;
                m.cube(foot + Vec3::Y * 4.6, Vec3::new(0.36, 4.7, 0.36), q, wood);
                m.tube(&[foot + Vec3::Y * 6.4, foot + Vec3::Y * 9. + tan * -d * 0.8], &[0.2], shade(wood, 0.8), 6);
            }
            m.cube(sh.by(s, side, 0.9, 9.4), Vec3::new(2.9, 0.4, 0.45), q, shade(wood, 1.15));
        }
        // A beam right across, with a lamp on a chain
        let (a, b) = (sh.by(s, -1., 0.9, 10.), sh.by(s, 1., 0.9, 10.));
        m.tube(&[a, a.lerp(b, 0.5) - Vec3::Y * 0.2, b], &[0.42, 0.36, 0.42], wood, 6);
        let l = a.lerp(b, 0.5) - Vec3::Y * 1.5;
        m.cyl(l + Vec3::Y * 0.4, l + Vec3::Y * 1.4, 0.04, iron, 5);
        m.cyl(l + Vec3::Y * 0.34, l + Vec3::Y * 0.5, 0.42, iron, 12);
        g.sq(l, Vec3::new(0.3, 0.38, 0.3), (0.8, 1.), Quat::IDENTITY, [5., 3., 1.2, 1.], 12);
    }
    // Rails down the roomier side
    let (a, b) = (sh.h.from + 22., sh.h.to - 22.);
    let mid = (a + b) / 2.;
    let side = if sh.aside(mid, 1.) > sh.aside(mid, -1.) { 1. } else { -1. };
    let off = 3.6;
    for d in [-0.62, 0.62] {
        let pts: Vec<Vec3> = (0..=60).map(|i| sh.by(mix(a - 4., b + 4., i as f32 / 60.), side, off + d, 0.36)).collect();
        m.tube(&pts, &[0.07], hex(0xA9A29A), 5);
    }
    for i in 0..((b - a + 8.) / 1.3) as usize {
        let s = a - 4. + i as f32 * 1.3;
        m.cube(sh.by(s, side, off, 0.2), Vec3::new(0.17, 0.08, 1.05), sh.facing(s, side), shade(wood, 0.7));
    }
    x.solid(m, 0.8, 0.);
    x.glow(g);
    for k in 0..3 {
        let mut c = Mb::new();
        let tub = |v: f32| [Vec3::new(-0.62 - 0.2 * v, 0.5 + v, -1. - 0.2 * v), Vec3::new(0.62 + 0.2 * v, 0.5 + v, -1. - 0.2 * v), Vec3::new(0.62 + 0.2 * v, 0.5 + v, 1. + 0.2 * v), Vec3::new(-0.62 - 0.2 * v, 0.5 + v, 1. + 0.2 * v)];
        let (lo, hi) = (tub(0.), tub(1.));
        for i in 0..4 {
            let j = (i + 1) % 4;
            c.quad([lo[j], lo[i], hi[i], hi[j]], [[0.; 2]; 4], shade(iron, 1.2));
        }
        let rim: Vec<Vec3> = (0..5).map(|i| hi[i % 4]).collect();
        c.tube(&rim, &[0.09], hex(0xD08A3A), 6);
        for (w, d) in [(-0.62, -0.6), (0.62, -0.6), (-0.62, 0.6), (0.62, 0.6)] {
            c.cyl(Vec3::new(w - 0.08, 0.3, d), Vec3::new(w + 0.08, 0.3, d), 0.28, shade(iron, 0.7), 14);
        }
        for n in 0..5 {
            let r = |i: i32| hash2(n + k * 9, i);
            let p = Vec3::new(r(1) - 0.5, 1.3, 1.5 * (r(2) - 0.5));
            gem(&mut c, p, Vec3::new(r(3) - 0.5, 0.9 + 0.5 * r(4), r(5) - 0.5), 0.24, hex(0x36D6C0));
        }
        let m = Motion::Shuttle { from: a, to: b, side, off, y: 0.12, phase: 0.16 * k as f32, rate: 0.21 };
        x.solid(c, 0.5, 0.3).insert(m);
    }
    for (i, s) in sh.along(24.).into_iter().enumerate() {
        sh.stand(x, "gold", s, -side, 1.2 + 0.4 * (i % 2) as f32);
    }
}

/// A train that circles `p` on a trestle.
fn ore_train(x: &mut Ctx, p: Vec3, r: f32) {
    let n = (TAU * r / 7.7).floor().max(8.);
    let deck = p.y + 12.;
    for k in 0..n as usize {
        let a = k as f32 / n * TAU;
        x.place("trestle", at(Vec3::new(p.x + a.cos() * r, deck, p.z + a.sin() * r)).with_rotation(turned(-a)));
    }
    for k in 0..5 {
        let phase = -(k as f32 * 6.6 + if k > 0 { 0.8 } else { 0. }) / r;
        x.moving(if k == 0 { "train" } else { "wagon" }, at(p), Motion::Circle { c: p.with_y(deck), r, phase, rate: 8. / r });
    }
    x.keep.push((p, r + 5.));
}

fn windmills(x: &mut Ctx, n: usize) {
    for (k, p) in x.spots(n, 9., 42., |_| true).into_iter().enumerate() {
        if !x.fits(p, 5., 14.) {
            continue;
        }
        let q = x.facing(p);
        x.keep.push((p, 6.));
        x.place("windmill", at(p).with_rotation(q).with_scale(Vec3::splat(1.2)));
        x.moving("windmill.rotor", at(p + q * Vec3::new(0., 12.36, -0.72)).with_rotation(q).with_scale(Vec3::splat(1.2)), Motion::Spin { axis: Vec3::Z, rate: 1.1 + 0.2 * k as f32 });
    }
}

fn dry_land(x: &mut Ctx) {
    x.wild(&["cactus0", "cactus1", "cactus2"], 140, (1.8, 45.), (0.7, 1.35));
    x.wild(&["rock0", "rock1", "rock2"], 200, (1.7, 60.), (0.4, 3.));
    x.wild(&["hoodoo0", "hoodoo1"], 46, (7., 60.), (0.7, 1.5));
    x.wild(&["deadtree"], 30, (2.4, 40.), (0.9, 1.5));
    x.balloons(8);
    x.grass(130, 16., 0.5, (0x8A6A35, 0xE2C36F), &[]);
}

const GULCH_LOOK: Look = Look {
    packs: &["canyon", "western"],
    top: (0x3E7AC8, 0.9),
    horizon: (0xFFD8A0, 1.05),
    sun: Vec3::new(0.62, 0.4, 0.4),
    fog: 0xE8C49A,
    way: [skin(DIRT, 0xC08A5A, 0xA8744A, 5.), skin(PLANKS, 0xB07F50, 0x8E6240, 3.4), skin(DIRT, 0x8E6A52, 0x74543E, 5.), skin(SAND, 0xDDA468, 0xC98850, 5.)],
    paint: Paint::None,
    ..LOOK
};

pub const GULCH: TrackDef = TrackDef {
    name: "Prospector's Gulch",
    blurb: "Through the old gold mine, and mind the trains",
    widths: &[(2., 4., 10.), (6.1, 8.6, 7.5), (12.48, 14., 10.)],
    path: Path::Corners(0.86, &[
        (222., 0., 39., 8.),
        (225., 114., 36., 12.),
        (-41., 86., 31., 22.),
        (-28., 189., 28., 26.),
        (242., 226., 33., 33.),
        (193., 324., 42., 34.),
        (-117., 284., 52., 21.),
        (-111., 153., 34., 12.),
        (-211., 113., 42., 10.),
        (-185., 0., 39., 8.),
    ]),
    land: Land::Mesas(12.),
    look: &GULCH_LOOK,
    place: gulch,
    tune: Tune { bpm: 148., root: 55., chords: [0., 0., 5., 0., 7., 5., 0., 7.], seed: 103, kick: &[0, 4, 8, 12], bass: &[0, 4, 8, 12], lead: Lead::Twang, perc: Perc::Wood, mode: MIXO, hook: &[(0, 0), (2, 1), (4, 2), (6, 4), (8, 5), (10, 4), (12, 2), (16, 6), (18, 5), (20, 4), (24, 2), (28, 0)], comp: Comp::Strum, beat: Drums::Train, low: Bassist::Upright, solo: Lead::Koto, busy: true, ..BASE_TUNE },
    ramps: &[kicker(4.3, 0.4), kicker(16.5, -0.4)],
    blocks: &[(4.86, 0.), (14.5, 0.)],
    movers: &[(8.3, 0.8, 1.), (8.6, 0.8, 1.2)],
    machines: &[machine(0.7, 0., Act::Cross, 8., 0.), machine(12.8, 0., Act::Cross, 7., 0.4), machine(18.5, 0., Act::Cross, 8., 0.6), machine(4.5, 0., Act::Vent, 4., 0.), machine(20.45, 0., Act::Cross, 7., 0.2)],
    gaps: &[(12.3, 13.)],
    bridges: &[(12.22, 12.46, 18.)],
    arches: &[7.5, 15.5],
    surf: &[(12.1, 12.6, 1), (6., 10., 2)],
    boxes: &[(187., Lineup::Left), (536., Lineup::Sweep), (755., Lineup::Split), (1054., Lineup::Right), (1408., Lineup::Left)],
    pads: &[(187., 0.55), (448., -0.4), (755., 0.), (882., 0.17), (1089., -0.43), (1408., 0.5)],
    ..BASE
};

fn gulch(x: &mut Ctx) {
    x.row(&["hoodoo0", "hoodoo1"], (3.8, 5.6), 13., 0., 7., 1.65);
    x.arches("arch", 1.05);
    x.town(&["shop0", "shop1", "shop2"], (17.8, 1.2), 1, 5., 1.2);
    x.tunnel(&["timber"], (8.08, 8.92), 9., 1., Some([1., 0.55, 0.22]));
    x.strings((19., 0.6), 34., &[0xD8482E, 0xFFF3DC, 0x2B78A0], 0.);
    for (k, at_) in [1.5, 5.2, 11.5, 13.4, 15.2].into_iter().enumerate() {
        x.prop("watertower", at_, if k % 2 == 0 { 1. } else { -1. }, 3., 1.1, 0.);
    }
    x.row(&["gold"], (6., 11.), 12., 0., 1.4, 0.9);
    if let Some(&(p, r)) = x.clearings(1, true).first() {
        ore_train(x, p, r - 5.);
        x.place("mine", at(p).with_rotation(turned(0.7)).with_scale(Vec3::splat(1.3)));
    }
    // Rails where the trains go over
    for m in x.t.def().machines.iter().filter(|m| m.act == Act::Cross) {
        let f = x.t.frame(x.s(m.at));
        let mut rails = Mb::new();
        let w = f.hw + x.t.shoulder;
        for side in [-0.95f32, 0.95] {
            rails.tube(&[x.t.point(x.s(m.at) + side, -w) + Vec3::Y * 0.04, x.t.point(x.s(m.at) + side, w) + Vec3::Y * 0.04], &[0.07], hex(0x9AA2AE), 6);
        }
        x.solid(rails, 0.3, 0.9);
    }
    windmills(x, 6);
    dry_land(x);
}
