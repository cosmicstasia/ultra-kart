//! A city above the clouds, all glass and light.
use super::*;

pub const LOOK: Look = Look {
    packs: &["neon"],
    air: &[(Air::Hum, 0.4)],
    top: (0x05061A, 1.),
    horizon: (0x3A1766, 0.75),
    below: (0x0B1030, 0.8),
    sun: Vec3::new(0.35, 0.5, -0.75),
    disc: 0.9982,
    sun_col: (0xBFD4FF, 0.55),
    cloud: (0x35265E, 0.6),
    cover: 0.36,
    stars: 2.2,
    aurora: 0.55,
    light: (4200., 0xB4C4FF),
    fog: 0x2B1754,
    fog_sun: (0, 0.),
    fog_far: 700.,
    env: 5200.,
    saturation: 1.1,
    exposure: 0.2,
    bloom: 0.24,
    land: [skin(CONCRETE, 0x3A3F5E, 0x2C3050, 5.), skin(METAL, 0x4A5078, 0x3A3F62, 3.), skin(CONCRETE, 0x30345A, 0x262A48, 8.), skin(TILES, 0x4B5280, 0x3C4268, 4.)],
    way: [skin(CONCRETE, 0x4C5078, 0x3E4268, 5.), skin(METAL, 0x5A6088, 0x484E74, 3.), skin(TILES, 0x565C88, 0x444A72, 4.), skin(CONCRETE, 0x4C5078, 0x3E4268, 5.)],
    blow: 0.,
    gloss: (0.32, 0.35),
    paint: Paint::Lanes(0xA8C8FF, 1.2),
    dust: [0.3, 0.5, 0.9],
    roll: Roll::Hover,
    ..look::BASE
};

const DUSK: Look = Look {
    top: (0x0A0A40, 1.), horizon: (0xD84A9A, 0.8), below: (0x2A1A6A, 0.9), fog: 0x4A3088, fog_far: 5200., fog_sun: (0xFF6A8A, 0.4), disc: 2., bloom: 0.2, sun: Vec3::new(0.8, 0.34, -0.3), light: (6500., 0xFFD0C0), env: 2600., aurora: 0., stars: 1.2, cloud: (0x8A4AB0, 0.7), exposure: 0.25, liquid: Some(Liquid { kind: Fluid::Cloud, deep: 0x1E1660, shallow: 0x6A58C8 }), way: [skin(CONCRETE, 0x50587E, 0x444C70, 5.), skin(METAL, 0x5E6A96, 0x4E5A84, 3.), skin(TILES, 0x7A74A8, 0x645E92, 4.), skin(CONCRETE, 0x50587E, 0x444C70, 5.)],
    paint: Paint::None,
    ..LOOK
};

pub const SKYWAY: TrackDef = TrackDef {
    name: "Neon Skyway",
    blurb: "Pink evening, high city: past the whale and into the claw machine",
    course: "skyway",
    crowd: false,
    look: &DUSK,
    tune: Tune { bpm: 154., root: 54., minor: true, chords: [0., 8., 3., 10., 0., 8., 5., 7.], seed: 90, kick: FOUR, bass: OFFBEAT, busy: true, lead: Lead::Saws, mode: MINOR, hook: &[(0, 7), (6, 6), (12, 4), (16, 5), (22, 4), (28, 2)], comp: Comp::Arp, beat: Drums::Clap, solo: Lead::Chip, ..BASE_TUNE },
    ..BASE
};

const STREET: Look = Look {
    packs: &["neon", "metro"],
    air: &[(Air::Rain, 0.7)],
    top: (0x080A22, 1.),
    horizon: (0x4E2A86, 0.7),
    fog: 0x2A1E58,
    fog_far: 420.,
    sun: Vec3::new(-0.4, 0.6, 0.6),
    stars: 0.7,
    aurora: 0.,
    cover: 0.6,
    land: [skin(TILES, 0x4B5078, 0x3C4066, 4.).joint(0.8), skin(TILES, 0x4B5078, 0x3C4066, 4.).joint(0.8), skin(CONCRETE, 0x3A3E60, 0x2C3050, 8.), skin(TILES, 0x565C88, 0x444A72, 3.5).joint(1.)],
    way: [skin(ASPHALT, 0x4A4E68, 0x3C4058, 3.), skin(METAL, 0x5A6088, 0x484E74, 3.), skin(TILES, 0x565C88, 0x444A72, 4.), skin(ASPHALT, 0x4A4E68, 0x3C4058, 3.)],
    gloss: (0.22, 0.15),
    paint: Paint::Lines(0xDCE4F8, 0xFFD23F),
    weather: Weather { rate: 150., ..RAIN },
    ..LOOK
};

const DOWNTOWN: Look = Look {
    fog_far: 760.,
    paint: Paint::None,
    ..STREET
};

pub const METRO: TrackDef = TrackDef {
    name: "Midnight Metro",
    blurb: "Rain-slick streets, square corners, and trains that will not stop",
    course: "metro",
    look: &DOWNTOWN,
    tune: Tune { bpm: 138., root: 53., minor: true, chords: [0., 3., 8., 10., 0., 3., 5., 7.], seed: 109, kick: FOUR, bass: OFFBEAT, lead: Lead::Pulse, perc: Perc::Shaker, mode: DORIAN, hook: &[(2, 4), (5, 4), (8, 6), (11, 4), (18, 3), (21, 3), (24, 2), (27, 0)], comp: Comp::Stab, beat: Drums::Clap, low: Bassist::Sub, solo: Lead::Saws, busy: true, ..BASE_TUNE },
    ..BASE
};
