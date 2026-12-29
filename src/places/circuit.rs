//! Inside the machine: a motherboard at kart size, and the servers behind it.
use super::*;

pub const LOOK: Look = Look {
    packs: &["circuit"],
    air: &[(Air::Hum, 0.5)],
    top: (0x04181C, 1.),
    horizon: (0x0E5E5A, 0.7),
    below: (0x06241E, 0.9),
    sun: Vec3::new(0.5, 0.6, -0.4),
    disc: 0.998,
    sun_col: (0xBFFFF0, 0.5),
    cloud: (0x0E4A44, 0.5),
    cover: 0.4,
    stars: 0.6,
    light: (6400., 0xD8FFF0),
    fog: 0x0C3A38,
    fog_sun: (0, 0.),
    fog_far: 620.,
    env: 4000.,
    saturation: 1.1,
    exposure: 0.2,
    bloom: 0.24,
    land: [skin(CIRCUIT, 0x14603E, 0x5EE0A0, 10.).glow(-0.35), skin(CIRCUIT, 0x14603E, 0x5EE0A0, 10.).glow(-0.35), skin(CIRCUIT, 0x0E4A34, 0x3EB080, 12.), skin(CIRCUIT, 0x1A7048, 0x6EF0B0, 7.).glow(-0.6)],
    grow: (-50., -49., 1.),
    way: [skin(METAL, 0x5E6A6E, 0x4A565A, 4.), skin(METAL, 0xC8A04A, 0xA07E38, 3.4), skin(WAFER, 0x4A5A9A, 0x7EA0E8, 7.), skin(CIRCUIT, 0x14603E, 0x5EE0A0, 10.)],
    blow: 0.,
    gloss: (0.5, 0.45),
    paint: Paint::Lanes(0x8CFFC8, 1.2),
    kerb: Kerb::Glow([0.2, 4., 1.6], [0.2, 2.8, 4.6]),
    rail: Rail::Tubes([0.2, 2.6, 1.2], [0.2, 1.8, 2.8], 0xD8DEE6),
    deck: 0x1E2A2E,
    dust: [0.3, 0.8, 0.6],
    ..look::BASE
};

pub const MOTHERBOARD: TrackDef = TrackDef {
    name: "Motherboard",
    hover: &[(144., 355., -0.61)],
    blurb: "Follow the copper past chips, fans and falling keys",
    widths: &[(3., 5., 10.5), (7., 9., 8.), (15.45, 17., 10.6)],
    path: Path::Corners(1.1, &[
        (164., 0., 35., 5.),
        (254., 90., 35., 6.),
        (254., 178., 34., 8.),
        (180., 252., 28., 13.),
        (89., 252., 32., 20.),
        (27., 190., 27., 22.),
        (-33., 190., 27., 20.),
        (-104., 261., 28., 15.),
        (-176., 261., 32., 8.),
        (-176., 119., 32., 6.),
        (-240., 55., 26., 5.),
        (-240., 0., 28., 5.),
    ]),
    land: Land::Flat,
    look: &LOOK,
    place: motherboard,
    tune: Tune { bpm: 150., root: 57., minor: true, chords: [0., 8., 5., 7., 0., 8., 10., 10.], seed: 229, kick: FOUR, bass: OFFBEAT, busy: true, lead: Lead::Chip, mode: MINOR, hook: &[(0, 0), (1, 2), (2, 4), (4, 7), (8, 6), (9, 4), (10, 2), (12, 4), (16, 5), (17, 3), (18, 5), (20, 7), (24, 4)], comp: Comp::Arp, beat: Drums::Clap, solo: Lead::Pulse, ..BASE_TUNE },
    width: 9.,
    shoulder: 3.5,
    ramps: &[kicker(4.3, 0.4), kicker(23.8, -0.4)],
    blocks: &[(8.5, 0.), (22.5, 0.)],
    movers: &[(4.6, 0.75, 1.1), (4.8, 0.75, 1.3), (18.4, 0.75, 1.2)],
    machines: &[machine(12.4, -0.5, Act::Stomp(3.2), 3.8, 0.), machine(12.65, 0.5, Act::Stomp(3.2), 3.8, 0.5), machine(18.65, 0.5, Act::Stomp(3.2), 3.8, 0.), machine(18.85, -0.5, Act::Stomp(3.2), 3.8, 0.5), machine(20.5, 0., Act::Spring, 1., 0.), machine(24.22, -0.5, Act::Stomp(3.2), 3.8, 0.), machine(24.36, 0.5, Act::Stomp(3.2), 3.8, 0.5)],
    zones: &[zone(0.2, 0.8, (-0.35, 0.35), Does::Belt(9.)), zone(16.15, 16.85, (0., 1.), Does::Belt(9.)), zone(16.15, 16.85, (-1., 0.), Does::Belt(-6.))],
    glides: &[(13.8, 15.5)],
    hoops: &[(14.264, 0.6, 0.3), (14.586, 0.0, 0.3), (14.920, -0.6, 0.3)],
    arches: &[3.5, 11.5, 17.5, 21.5],
    surf: &[(5.5, 9.5, 1), (15.8, 17.2, 2), (19.5, 21.5, 1)],
    shortcut: Some((1004., Route::Dash, Entry::Needle, "led1")),
    boxes: &[(140., Lineup::Split), (334., Lineup::Left), (507., Lineup::Right), (739., Lineup::Sweep), (883., Lineup::Left), (1168., Lineup::Right), (1442., Lineup::Split)],
    pads: &[(140., 0.), (334., 0.52), (507., -0.51), (688., 0.46), (820., 0.), (1168., -0.47), (1442., 0.)],
    ..BASE
};

/// Fans that turn, standing beside the road.
fn fans(x: &mut Ctx, n: usize) {
    for k in 0..n {
        let at_ = x.t.to_at((k as f32 + 0.4) / n as f32);
        let side = if k % 2 == 0 { 1. } else { -1. };
        let mut tr = x.beside(at_, side, 8.);
        if !x.fits(tr.translation, 5.5, 11.) {
            continue;
        }
        tr.scale = Vec3::splat(1.1);
        x.keep.push((tr.translation, 6.));
        x.turning("fan", tr, Vec3::new(0., 5.4, -0.1), 5.);
    }
}

fn parts(x: &mut Ctx) {
    x.wild(&["cap0", "cap1", "chip0", "chip1"], 170, (4., 80.), (0.7, 1.6));
    x.wild(&["resistor", "led0", "led1", "led2"], 190, (2.4, 60.), (0.6, 1.5));
    x.wild(&["sink"], 24, (8., 70.), (0.8, 1.6));
}

fn motherboard(x: &mut Ctx) {
    conduit(x, 6.05, 8, [0x1AFF9B, 0x39CCFF]);
    x.arches("arch", 1.);
    x.landmarks(&["cpu"], true, 2.2);
    x.landmarks(&["cpu", "sink", "sink"], false, 2.6);
    fans(x, 11);
    x.row(&["ram"], (0.3, 2.), 6., 1., 9., 1.1);
    x.row(&["ram"], (8.2, 9.), 6., 0., 6., 1.1);
    x.row(&["cap0", "cap1", "led0", "cap0", "led1", "chip1", "led2"], (0.1, 23.9), 12., 0., 1.6, 1.);
    parts(x);
    x.skyline(&["tower0", "tower1"], 40, (60., 190.), (1., 2.), 0.);
    x.hang(&["cursor"], 12, (6., 30.), (7., 18.), (1., 1.6));
}

const SERVERS: Look = Look {
    top: (0x060A1C, 1.),
    horizon: (0x1E3A8E, 0.75),
    below: (0x080E26, 0.9),
    sun_col: (0xC8D8FF, 0.5),
    cloud: (0x1A2A5E, 0.5),
    light: (5200., 0xD0DCFF),
    fog: 0x14245A,
    fog_far: 480.,
    env: 4800.,
    bloom: 0.28,
    land: [skin(WAFER, 0x2A3468, 0x5E7EE0, 9.), skin(WAFER, 0x2A3468, 0x5E7EE0, 9.), skin(METAL, 0x3A4468, 0x2A3254, 6.), skin(METAL, 0x4A5480, 0x3A4468, 4.)],
    way: [skin(METAL, 0x4E587E, 0x3E4668, 4.), skin(CIRCUIT, 0x24346E, 0x6EA8FF, 8.).glow(-0.9), skin(WAFER, 0x4A5A9A, 0x9EB8FF, 7.), skin(METAL, 0x4E587E, 0x3E4668, 4.)],
    paint: Paint::Lanes(0x9FC4FF, 1.3),
    kerb: Kerb::Glow([0.3, 1.6, 5.], [4., 0.4, 5.]),
    rail: Rail::Tubes([0.2, 1.2, 3.2], [2.6, 0.3, 3.], 0x5E688E),
    dust: [0.4, 0.5, 0.95],
    ..LOOK
};

pub const MAINFRAME: TrackDef = TrackDef {
    name: "Mainframe",
    hover: &[(503., 766., -0.79)],
    blurb: "The last race: every trap in the book, and no slow corners",
    widths: &[(2., 4., 10.), (9., 11., 7.5), (12.65, 14., 10.4)],
    path: Path::Corners(0.745, &[
        (240., 0., 35., 6.),
        (240., 274., 34., 14.),
        (-72., 274., 31., 17.),
        (-72., 80., 25., 25.),
        (134., 80., 26., 40.),
        (134., 168., 24., 43.),
        (-181., 168., 27., 38.),
        (-181., 258., 27., 34.),
        (-277., 258., 31., 16.),
        (-277., 0., 31., 6.),
    ]),
    land: Land::Flat,
    look: &SERVERS,
    place: mainframe,
    tune: Tune { bpm: 162., root: 54., minor: true, chords: [0., 10., 8., 7., 0., 10., 3., 5.], seed: 233, kick: FOUR, bass: &[0, 2, 3, 6, 8, 10, 11, 14], busy: true, lead: Lead::Saws, perc: Perc::Clank, mode: HARMONIC, hook: &[(0, 7), (3, 7), (6, 6), (8, 7), (12, 4), (16, 5), (19, 5), (22, 4), (24, 6), (28, 2)], comp: Comp::Stab, beat: Drums::Break, low: Bassist::Synth, solo: Lead::Chip, ..BASE_TUNE },
    width: 8.5,
    shoulder: 3.,
    steep: 7.,
    ramps: &[kicker(18.65, 0.4)],
    blocks: &[(2.7, 0.), (18.2, 0.), (20.6, 0.)],
    movers: &[(4.3, 0.75, 1.3), (4.45, 0.75, 1.5), (6.4, 0.75, 1.3), (20.22, 0.75, 1.3)],
    machines: &[
        machine(2.3, -0.5, Act::Stomp(3.1), 3.2, 0.),
        machine(2.5, 0.5, Act::Stomp(3.1), 3.2, 0.5),
        machine(8.35, 0.5, Act::Stomp(3.1), 3.2, 0.),
        machine(8.65, -0.5, Act::Stomp(3.1), 3.2, 0.5),
        machine(18.35, -0.45, Act::Bolt, 4., 0.),
        machine(18.45, 0.45, Act::Bolt, 4., 0.5),
        machine(0.4, 0., Act::Bolt, 4., 0.25),
    ],
    zones: &[zone(4.6, 4.92, (0., 1.), Does::Belt(-7.)), zone(4.6, 4.92, (-1., 0.), Does::Belt(10.)), zone(12.76, 12.95, (-1., 1.), Does::Belt(8.))],
    glides: &[(12.18, 12.7)],
    hoops: &[(12.322, -0.45, 0.0), (12.432, 0.33, 1.3), (12.536, 0.55, 1.1), (12.628, -0.24, -0.4)],
    arches: &[3.5, 7.5, 13.5, 17.5],
    surf: &[(4.5, 5., 2), (9., 11.6, 1), (15., 17., 1)],
    boxes: &[(129., Lineup::Right), (395., Lineup::Split), (552., Lineup::Left), (712., Lineup::Right), (923., Lineup::Right), (1025., Lineup::Left), (1120., Lineup::Split), (1462., Lineup::Sweep)],
    pads: &[(129., -0.49), (359., 0.51), (552., 0.46), (712., -0.5), (948., -0.46), (1120., 0.), (1268., 0.54), (1533., -0.48)],
    ..BASE
};

fn mainframe(x: &mut Ctx) {
    conduit(x, 9.05, 10, [0x247DFF, 0xEF52FF]);
    x.arches("arch", 1.);
    x.landmarks(&["cpu"], true, 1.8);
    x.town(&["rack"], (0., 20.), 2, 3., 1.35);
    fans(x, 8);
    parts(x);
    let (lo, hi) = x.t.bounds();
    let mut stood: Vec<Vec3> = vec![];
    for _ in 0..500 {
        let p = Vec3::new(x.rng.range(lo.x - 170., hi.x + 170.), 0., x.rng.range(lo.y - 170., hi.y + 170.));
        let p = p.with_y(x.t.terrain(p.x, p.z));
        if stood.iter().any(|q| q.distance(p) < 24.) || !x.fits(p, 9., 60.) {
            continue;
        }
        stood.push(p);
        x.place(if stood.len() % 2 == 0 { "tower0" } else { "tower1" }, at(p));
    }
    x.hang(&["cursor"], 10, (6., 24.), (8., 18.), (1., 1.6));
    x.traffic("mover", 14, 24., 13.5, 7., 0.8);
    x.traffic("mover", 14, -20., -13.5, 9., 0.8);
}
