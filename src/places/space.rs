//! The moon, and a station turning above it.
use super::*;

pub const LOOK: Look = Look {
    packs: &["space"],
    air: &[(Air::Hum, 0.4)],
    top: (0x03040C, 1.),
    horizon: (0x0E1430, 0.9),
    below: (0x05060E, 1.),
    sun: Vec3::new(-0.5, 0.5, 0.6),
    disc: 0.9988,
    sun_col: (0xFFFFFF, 1.6),
    cloud: (0x2A2458, 0.3),
    cover: 0.2,
    stars: 3.2,
    light: (11000., 0xFFF8EE),
    fog: 0x141830,
    fog_sun: (0, 0.),
    fog_far: 2400.,
    env: 3300.,
    saturation: 1.05,
    exposure: 0.,
    bloom: 0.2,
    land: [skin(SAND, 0xB6B4BC, 0x98969E, 7.), skin(DIRT, 0xA6A4AC, 0xC4C2CA, 8.), skin(ROCK, 0x9A98A4, 0x7C7A86, 12.), skin(METAL, 0xB8C0CC, 0x98A2B0, 4.)],
    grow: (-50., -49., 0.5),
    way: [skin(METAL, 0xA8B0BE, 0x8A92A2, 4.), skin(CONCRETE, 0xE6E8EE, 0xC4C8D2, 4.4), skin(CONCRETE, 0x8E92A0, 0x767A88, 5.), skin(SAND, 0xB6B4BC, 0x98969E, 6.)],
    blow: 0.9,
    gloss: (0.6, 0.35),
    paint: Paint::Lanes(0x9FE8FF, 1.),
    kerb: Kerb::Glow([0.2, 2.6, 4.5], [4.5, 1.6, 0.3]),
    rail: Rail::Pipes(0xF2F4F8, 0xFF7A2A, 0x8E97A6),
    deck: 0x8E97A6,
    dust: [0.7, 0.7, 0.74],
    roll: Roll::Roam,
    ..look::BASE
};

pub const MOON: TrackDef = TrackDef {
    name: "Tranquility Base",
    blurb: "One small jump for a kart: low gravity and long hang time",
    widths: &[(2., 4., 11.), (5.6, 7.4, 8.2), (11.1, 13., 11.)],
    path: Path::Corners(0.96, &[
        (-191., 0., 88., 8.),
        (-316., 144., 51., 12.),
        (-139., 292., 66., 20.),
        (-2., 102., 39., 27.),
        (137., 328., 52., 23.),
        (279., 120., 61., 12.),
        (169., 0., 66., 8.),
    ]),
    land: Land::Craters(60.),
    look: &LOOK,
    place: moon,
    tune: Tune { bpm: 124., root: 64., chords: [0., 7., 9., 4., 5., 0., 5., 7.], seed: 199, kick: &[0, 8], bass: &[0, 3, 6, 8, 11, 14], lead: Lead::Bells, mode: LYDIAN, hook: &[(0, 2), (8, 6), (12, 7), (16, 4), (24, 3)], comp: Comp::Arp, beat: Drums::Half, low: Bassist::Sub, solo: Lead::Bells, busy: true, ..BASE_TUNE },
    width: 9.5,
    gravity: 0.5,
    ramps: &[jump(2.5), kicker(6.4, -0.4), kicker(6.6, 0.4), jump(8.6), kicker(12.5, 0.4)],
    blocks: &[(8.2, 0.)],
    movers: &[(4.4, 0.8, 0.9), (4.7, 0.8, 1.1), (12.23, 0.75, 1.), (14.35, 0.8, 1.), (14.55, 0.8, 1.2)],
    machines: &[machine(0.4, -0.4, Act::Vent, 3.6, 0.), machine(0.6, 0.4, Act::Vent, 3.6, 0.5)],
    glides: &[(10.02, 11.15)],
    hoops: &[(10.310, -0.5, 0.8), (10.602, 0.21, 2.3), (10.894, 0.67, 0.5)],
    arches: &[1.5, 5.5, 9.4, 12.2],
    surf: &[(13.4, 0.8, 1), (5.6, 7.4, 2)],
    paved: &[(12.8, 1.)],
    boxes: &[(169., Lineup::Split), (376., Lineup::Left), (557., Lineup::Sweep), (735., Lineup::Right), (1045., Lineup::Left), (1327., Lineup::Split)],
    pads: &[(222., -0.21), (376., 0.45), (596., -0.46), (735., -0.5), (957., 0.21), (1148., 0.52), (1327., 0.)],
    ..BASE
};

fn moon(x: &mut Ctx) {
    conduit(x, 6.05, 6, [0xFF9022, 0xBDDEFF]);
    x.arches("arch", 1.);
    x.horizon("planet", -2.1, 900., 330., 3.6);
    x.landmarks(&["dome", "rocket", "dish"], true, 2.);
    x.landmarks(&["rocket", "dome", "dome", "dish", "rocket"], false, 2.4);
    x.row(&["dome", "dish", "lander"], (12.6, 1.), 24., 0., 4., 1.);
    x.row(&["solar"], (3.6, 4.4), 9., 0., 3., 1.1);
    x.row(&["solar"], (7.5, 8.4), 9., 0., 3., 1.1);
    x.row(&["flag"], (0.1, 13.9), 60., 0., 1.6, 1.);
    x.prop("lander", 8.5, 1., 4., 1.5, 0.);
    x.wild(&["rock0", "rock1", "rock2"], 260, (1.8, 80.), (0.4, 3.));
    x.wild(&["lander", "dish"], 14, (10., 60.), (0.9, 1.4));
    x.hang(&["satellite"], 8, (10., 60.), (24., 50.), (1.2, 2.));
}

const ORBIT: Look = Look {
    top: (0x050412, 1.),
    horizon: (0x1E1448, 1.),
    below: (0x0A0A24, 1.),
    cloud: (0x5A2E8E, 0.5),
    cover: 0.5,
    stars: 3.4,
    aurora: 0.25,
    fog: 0x181438,
    env: 4200.,
    exposure: 0.1,
    bloom: 0.24,
    land: [skin(METAL, 0xB8C0CC, 0x98A2B0, 4.), skin(METAL, 0xB8C0CC, 0x98A2B0, 4.), skin(METAL, 0x98A2B0, 0x7E8898, 5.), skin(METAL, 0xB8C0CC, 0x98A2B0, 4.)],
    way: [skin(METAL, 0xC0C8D4, 0xA0A8B8, 4.), skin(WAFER, 0x4A5AA0, 0x8EA8F0, 6.), skin(METAL, 0xE8883E, 0xC86A2A, 3.4), skin(METAL, 0xC0C8D4, 0xA0A8B8, 4.)],
    blow: 0.,
    gloss: (0.4, 0.55),
    rail: Rail::Tubes([0.2, 1.8, 3.], [3., 1., 0.2], 0xC0C8D4),
    ..LOOK
};

pub const STATION: TrackDef = TrackDef {
    name: "Orbit Station",
    hover: &[(136., 616., -0.96)],
    blurb: "Slingshot past the satellites and jump an unguarded gap",
    widths: &[(4., 5., 7.8), (8.85, 10., 10.7), (12.8, 14., 10.6)],
    path: Path::Corners(1.08, &[
        (223., 0., 51., 17.),
        (322., 148., 62., 26.),
        (207., 278., 55., 31.),
        (54., 171., 44., 39.),
        (-149., 298., 49., 49.),
        (-292., 194., 46., 40.),
        (-114., 105., 34., 30.),
        (-201., 0., 37., 17.),
    ]),
    land: Land::Void,
    look: &ORBIT,
    place: station,
    tune: Tune { bpm: 148., root: 56., minor: true, chords: [0., 8., 3., 10., 5., 8., 3., 10.], seed: 211, kick: FOUR, bass: OFFBEAT, busy: true, lead: Lead::Saws, perc: Perc::Shaker, mode: LYDIAN, hook: &[(0, 4), (2, 6), (4, 7), (10, 6), (12, 8), (16, 7), (18, 4), (20, 6), (26, 3)], comp: Comp::Stab, beat: Drums::Clap, low: Bassist::Sub, solo: Lead::Pulse, ..BASE_TUNE },
    width: 9.,
    shoulder: 0.,
    steep: 9.,
    gravity: 0.7,
    open: &[(4.2, 4.8), (12.3, 12.8)],
    ramps: &[kicker(14.5, 0.4)],
    blocks: &[(10.5, 0.)],
    movers: &[(2.5, 0.75, 1.1), (12.91, 0.7, 1.2)],
    machines: &[machine(6.3, -0.45, Act::Spring, 1., 0.), machine(6.55, 0.45, Act::Spring, 1., 0.)],
    zones: &[zone(4.15, 4.85, (-1., 1.), Does::Belt(9.)), zone(16.2, 16.6, (-1., -0.1), Does::Belt(9.))],
    gaps: &[(12.35, 14.)],
    glides: &[(8.13, 8.84)],
    hoops: &[(8.306, 0.55, 1.6), (8.444, -0.3, 1.1), (8.607, -0.78, 0.0), (8.740, -0.36, -0.6)],
    arches: &[1.5, 5.5, 11.5, 15.4],
    surf: &[(4., 5., 1), (10., 11., 1)],
    shortcut: Some((1462., Route::Dash, Entry::Gust, "dish")),
    boxes: &[(142., Lineup::Sweep), (261., Lineup::Right), (539., Lineup::Left), (751., Lineup::Split), (905., Lineup::Right), (1190., Lineup::Left)],
    pads: &[(200., 0.51), (414., -0.46), (539., 0.49), (785., 0.), (1030., -0.51), (1238., 0.1), (1531., 0.45)],
    ..BASE
};

fn station(x: &mut Ctx) {
    conduit(x, 3.8, 9, [0x31C3FF, 0xBB7AFF]);
    x.arches("arch", 1.);
    x.horizon("planet", 1.4, 700., -330., 9.);
    x.horizon("station", 3.4, 330., 60., 3.2);
    let mid = x.t.pos.iter().sum::<Vec3>() / x.t.n as f32;
    x.moving("station", at(mid), Motion::Bob { base: mid + Vec3::new(-60., -6., 60.), amp: 1., rate: 0.2, spin: 0.05 });
    x.tunnel(&["arch"], (10.15, 10.85), 9., 0.95, Some([0.4, 0.8, 1.]));
    x.hang(&["asteroid0", "asteroid1"], 150, (5., 90.), (-34., 30.), (0.7, 4.));
    x.hang(&["satellite"], 14, (8., 50.), (-10., 24.), (1., 2.));
    x.traffic("satellite", 4, 9., 22., 14., 1.5);
}
