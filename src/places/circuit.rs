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
    dust: [0.3, 0.8, 0.6],
    ..look::BASE
};

const BENCH: Look = Look {
    top: (0x3A78D0, 1.0), horizon: (0x9AD0F0, 1.0), below: (0x6A90A0, 0.9), stars: 0., cover: 0., sun: Vec3::new(-0.45, 0.62, -0.5), light: (9500., 0xFFF4E4), fog: 0xB0CCD8, fog_far: 6000., saturation: 1.22,
    exposure: 0., env: 2600., land: [skin(CIRCUIT, 0x12784A, 0x3EB87A, 12.), skin(CIRCUIT, 0x12784A, 0x3EB87A, 12.), skin(SAND, 0x2A7A88, 0x246C7A, 20.), skin(CIRCUIT, 0x1A7048, 0x6EF0B0, 7.)], way: [skin(METAL, 0x46587A, 0x3A4A68, 4.), skin(METAL, 0xB8C2CC, 0x98A4B0, 4.), skin(METAL, 0xC87A48, 0xA8623A, 4.), skin(METAL, 0x5A6A80, 0x4A586C, 4.)],
    paint: Paint::None,
    ..LOOK
};

pub const MOTHERBOARD: TrackDef = TrackDef {
    name: "Motherboard",
    blurb: "A circuit board on the repair bench, disk still spinning",
    course: "motherboard",
    look: &BENCH,
    tune: Tune { bpm: 150., root: 57., minor: true, chords: [0., 8., 5., 7., 0., 8., 10., 10.], seed: 229, kick: FOUR, bass: OFFBEAT, busy: true, lead: Lead::Chip, mode: MINOR, hook: &[(0, 0), (1, 2), (2, 4), (4, 7), (8, 6), (9, 4), (10, 2), (12, 4), (16, 5), (17, 3), (18, 5), (20, 7), (24, 4)], comp: Comp::Arp, beat: Drums::Clap, solo: Lead::Pulse, ..BASE_TUNE },
    ..BASE
};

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
    dust: [0.4, 0.5, 0.95],
    ..LOOK
};

const PAPER: Look = Look {
    top: (0x1488F0, 1.25), horizon: (0xB8E4FF, 1.35), below: (0xDDEEFA, 1.), fog: 0xBCE4FF, fog_far: 9000., saturation: 1.3, stars: 0., aurora: 0., sun: Vec3::new(-0.45, 0.72, 0.4), sun_col: (0xFFFFFF, 0.8), cloud: (0xFFFFFF, 0.8), cover: 0.3, light: (11500., 0xFFF8EC), env: 1700., bloom: 0.07, exposure: 0.02, way: [skin(TILES, 0xA4B2C6, 0x94A4BA, 6.), skin(METAL, 0x8E9EC0, 0x7C8CB0, 4.), skin(WAFER, 0x6A86B4, 0xB8D0F4, 7.), skin(TILES, 0xC8A8D8, 0xB894CC, 5.).joint(0.6)],
    paint: Paint::None,
    ..SERVERS
};

pub const MAINFRAME: TrackDef = TrackDef {
    name: "Mainframe",
    blurb: "The last race: in through the screen and once around the core",
    course: "mainframe",
    look: &PAPER,
    tune: Tune { bpm: 162., root: 54., minor: true, chords: [0., 10., 8., 7., 0., 10., 3., 5.], seed: 233, kick: FOUR, bass: &[0, 2, 3, 6, 8, 10, 11, 14], busy: true, lead: Lead::Saws, perc: Perc::Clank, mode: HARMONIC, hook: &[(0, 7), (3, 7), (6, 6), (8, 7), (12, 4), (16, 5), (19, 5), (22, 4), (24, 6), (28, 2)], comp: Comp::Stab, beat: Drums::Break, low: Bassist::Synth, solo: Lead::Chip, ..BASE_TUNE },
    ..BASE
};
