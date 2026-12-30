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
    dust: [0.7, 0.7, 0.74],
    roll: Roll::Roam,
    ..look::BASE
};

const LUNA: Look = Look {
    env: 2300., fog: 0x20243C, top: (0x04061A, 1.), horizon: (0x18204A, 0.9), light: (12500., 0xFFF4E2), land: [skin(SAND, 0xC2BEC6, 0xA6A2AC, 7.), skin(DIRT, 0xB4B0BA, 0xCAC6CE, 8.), skin(ROCK, 0xA4A2B0, 0x827F8E, 12.), skin(GRASS, 0x74C850, 0x4CA848, 4.)], sun: Vec3::new(0.12, 0.5, 0.7), way: [skin(CONCRETE, 0x767C8E, 0x686E80, 4.), skin(CONCRETE, 0xD4D8E0, 0xC0C4CE, 4.4), skin(METAL, 0xA8B0BE, 0x949CAC, 4.), skin(SAND, 0xA8A4AE, 0x94909C, 6.)],
    paint: Paint::None,
    ..LOOK
};

pub const MOON: TrackDef = TrackDef {
    name: "Tranquility Base",
    blurb: "One small jump for a kart: low gravity and long hang time",
    course: "tranquility",
    look: &LUNA,
    place: moon,
    tune: Tune { bpm: 124., root: 64., chords: [0., 7., 9., 4., 5., 0., 5., 7.], seed: 199, kick: &[0, 8], bass: &[0, 3, 6, 8, 11, 14], lead: Lead::Bells, mode: LYDIAN, hook: &[(0, 2), (8, 6), (12, 7), (16, 4), (24, 3)], comp: Comp::Arp, beat: Drums::Half, low: Bassist::Sub, solo: Lead::Bells, busy: true, ..BASE_TUNE },
    gravity: 0.5,
    ..BASE
};

fn moon(x: &mut Ctx) {
    x.horizon("planet", -2.1, 900., 330., 3.6);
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
    ..LOOK
};

const STARDOCK: Look = Look {
    fog_far: 9000., env: 4300., stars: 2.2, sun: Vec3::new(0.5, 0.6, -0.5), light: (11500., 0xFFF6EA), horizon: (0x2A1E6A, 1.), cloud: (0x7A3AA8, 0.6), way: [skin(METAL, 0x9AA2B4, 0x848CA0, 4.), skin(WAFER, 0x3A52B0, 0x7E9CF0, 6.), skin(METAL, 0x5E6C90, 0x4E5A7C, 4.), skin(SNOW, 0xB4E0F8, 0x96CCEE, 7.)],
    paint: Paint::None,
    ..ORBIT
};

pub const STATION: TrackDef = TrackDef {
    name: "Orbit Station",
    blurb: "Through the turning wheels, past the telescope and out to a comet",
    course: "orbit",
    crowd: false,
    look: &STARDOCK,
    tune: Tune { bpm: 148., root: 56., minor: true, chords: [0., 8., 3., 10., 5., 8., 3., 10.], seed: 211, kick: FOUR, bass: OFFBEAT, busy: true, lead: Lead::Saws, perc: Perc::Shaker, mode: LYDIAN, hook: &[(0, 4), (2, 6), (4, 7), (10, 6), (12, 8), (16, 7), (18, 4), (20, 6), (26, 3)], comp: Comp::Stab, beat: Drums::Clap, low: Bassist::Sub, solo: Lead::Pulse, ..BASE_TUNE },
    gravity: 0.7,
    ..BASE
};
