//! Red rock country: mesas, ore trains and a mining town.
use super::*;

pub const LOOK: Look = Look {
    packs: &["canyon"],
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
    path: Path::Points(1.25, &[
        (0., 0., 8., 8.5, true),
        (80., 5., 8., 8.5, true),
        (145., 30., 10., 8., true),
        (172., 82., 14., 8., true),
        (135., 126., 18., 8., true),
        (75., 120., 20., 7.5, true),
        (25., 90., 17., 7.5, true),
        (-28., 90., 14., 8., true),
        (-50., 135., 10., 8., true),
        (-22., 185., 8., 8., true),
        (-55., 228., 8., 8., true),
        (-122., 225., 10., 8., true),
        (-152., 172., 14., 7.5, true),
        (-122., 116., 16., 7.5, true),
        (-150., 62., 12., 8., true),
        (-132., 12., 9., 8., true),
        (-70., -6., 8., 8.5, true),
    ]),
    ramps: &[
        RampDef { at: 0.318, lat: 0., half: FULL, len: 11., h: 2.6 },
        RampDef { at: 0.945, lat: -0.45, half: 3., len: 9., h: 1.8 },
    ],
    pads: &[(0.05, -0.4), (0.27, 0.35), (0.305, 0.), (0.65, 0.4), (0.8, -0.3)],
    boxes: &[0.1, 0.366, 0.55, 0.77],
    blocks: &[(0.17, 0.), (0.615, 0.1)],
    movers: &[(0.29, 0.8, 1.0), (0.87, 0.8, 0.9), (0.89, 0.8, 1.2)],
    glides: &[(0.318, 0.414)],
    hoops: &[(0.343, 0.8, 1.), (0.379, -0.9, 0.), (0.394, 0.2, -1.)],
    bridges: &[(0.3175, 0.4155, 27.)],
    arches: &[0.2, 0.5, 0.71],
    ..BASE
};

fn ember(x: &mut Ctx) {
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
    path: Path::Corners(0.86, &[
        (230., 0., 40., 8.),
        (230., 96., 30., 10.),
        (-20., 96., 30., 17.),
        (-20., 190., 30., 20.),
        (230., 190., 30., 26.),
        (230., 284., 38., 28.),
        (-112., 284., 44., 19.),
        (-112., 160., 40., 14.),
        (-196., 130., 40., 11.),
        (-196., 0., 44., 8.),
    ]),
    land: Land::Mesas(12.),
    look: &GULCH_LOOK,
    place: gulch,
    tune: Tune { bpm: 148., root: 55., chords: [0., 0., 5., 0., 7., 5., 0., 7.], seed: 103, kick: &[0, 4, 8, 12], bass: &[0, 4, 8, 12], lead: Lead::Twang, perc: Perc::Wood, mode: MIXO, hook: &[(0, 0), (2, 1), (4, 2), (6, 4), (8, 5), (10, 4), (12, 2), (16, 6), (18, 5), (20, 4), (24, 2), (28, 0)], comp: Comp::Strum, beat: Drums::Train, low: Bassist::Upright, solo: Lead::Koto, busy: true, ..BASE_TUNE },
    ramps: &[kicker(4.3, 0.4), kicker(16.5, -0.4)],
    blocks: &[(4.7, 0.), (14.5, 0.)],
    movers: &[(8.3, 0.8, 1.), (8.6, 0.8, 1.2)],
    machines: &[machine(0.7, 0., Act::Cross, 8., 0.), machine(12.8, 0., Act::Cross, 7., 0.4), machine(18.5, 0., Act::Cross, 8., 0.6), machine(4.5, 0., Act::Vent, 4., 0.)],
    gaps: &[(12.3, 13.)],
    bridges: &[(12.22, 12.46, 18.)],
    arches: &[7.5, 15.5],
    surf: &[(12.1, 12.6, 1), (6., 10., 2)],
    ..BASE
};

fn gulch(x: &mut Ctx) {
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
