//! Fire under the road: a ring round the crater, and a rift full of lava.
use super::*;

pub const LOOK: Look = Look {
    packs: &["volcano"],
    air: &[(Air::Lava, 0.7)],
    top: (0x2A1420, 0.9),
    horizon: (0xE8703A, 0.85),
    below: (0x3A120C, 0.8),
    sun: Vec3::new(-0.55, 0.34, -0.5),
    disc: 0.998,
    sun_col: (0xFF9A50, 1.2),
    cloud: (0x7A3228, 0.8),
    cover: 0.66,
    light: (7400., 0xFFDCC0),
    fog: 0x6E4038,
    fog_sun: (0xFF8A40, 0.5),
    fog_far: 640.,
    env: 2000.,
    saturation: 1.08,
    exposure: 0.2,
    bloom: 0.24,
    land: [skin(DIRT, 0x4E4248, 0x3A3036, 6.), skin(SLATE, 0x5A5660, 0x3E3C46, 7.), skin(ROCK, 0x4A4048, 0x342C34, 12.), skin(SLATE, 0x5E545C, 0x463E46, 5.).joint(1.)],
    grow: (-50., -49., 0.3),
    way: [skin(SLATE, 0x74707A, 0x5A5660, 5.).joint(0.8), skin(METAL, 0x6E5E5A, 0x564A48, 3.), skin(LAVA, 0x4A4046, 0xFF5A14, 6.).glow(1.5), skin(DIRT, 0x4E4248, 0x3A3036, 5.)],
    blow: 0.7,
    paint: Paint::Lines(0xE8A050, 0xE8A050),
    liquid: Some(Liquid { kind: Fluid::Lava, deep: 0xC82A08, shallow: 0xFFB030 }),
    weather: EMBERS,
    dust: [0.35, 0.28, 0.28],
    ..look::BASE
};

const ASHES: Look = Look {
    env: 2100., fog_far: 2900., top: (0x16286A, 1.), horizon: (0xD87A86, 1.), fog: 0x6E5A80, fog_sun: (0xFF9A60, 0.5), light: (11000., 0xFFE2C4), cloud: (0xE88A78, 1.1), cover: 0.42, sun: Vec3::new(-0.55, 0.4, 0.5), land: [skin(DIRT, 0x5E525A, 0x4A4048, 6.), skin(DIRT, 0xD8C090, 0xC0A470, 5.), skin(ROCK, 0x5E525C, 0x443A44, 12.), skin(LAVA, 0x4A4046, 0xFF5A14, 8.).glow(1.4)], way: [skin(SLATE, 0x7E7884, 0x6E6874, 5.).joint(0.8), skin(SLATE, 0x8A7470, 0x766260, 3.), skin(LAVA, 0x5A5058, 0xFF5A14, 9.).glow(0.9), skin(DIRT, 0xB49A72, 0xA08660, 5.)],
    paint: Paint::None,
    ..LOOK
};

pub const CALDERA: TrackDef = TrackDef {
    name: "Cinder Caldera",
    blurb: "Circle the crater between fire jets and fresh lava",
    course: "cinder",
    look: &ASHES,
    place: caldera,
    tune: Tune { bpm: 150., root: 52., minor: true, chords: [0., 0., 8., 10., 0., 0., 3., 1.], seed: 193, kick: FOUR, bass: &[0, 2, 3, 6, 8, 10, 11, 14], lead: Lead::Brass, perc: Perc::Hands, mode: DUNES, hook: &[(0, 0), (4, 1), (6, 2), (8, 4), (12, 3), (16, 2), (20, 4), (22, 5), (24, 7)], comp: Comp::Stab, beat: Drums::Break, low: Bassist::Slap, solo: Lead::Saws, ..BASE_TUNE },
    ..BASE
};

fn caldera(x: &mut Ctx) {
    x.balloons(2);
}

const RIFT: Look = Look {
    top: (0x120C22, 0.9),
    horizon: (0x8E2A3A, 0.85),
    below: (0x2A0C14, 0.8),
    sun: Vec3::new(0.5, 0.5, 0.5),
    sun_col: (0xC8A0FF, 0.8),
    cloud: (0x46203E, 0.7),
    stars: 0.7,
    light: (5200., 0xD8B0E8),
    fog: 0x4E1C2C,
    fog_sun: (0xFF7040, 0.25),
    fog_far: 460.,
    env: 3200.,
    land: [skin(SLATE, 0x3E3646, 0x2E2836, 6.), skin(LAVA, 0x3A3240, 0xFF3A28, 8.).glow(1.8), skin(SLATE, 0x3A3244, 0x2A2434, 9.), skin(SLATE, 0x5E545C, 0x463E46, 5.).joint(1.)],
    way: [skin(SLATE, 0x564C5E, 0x423A4A, 5.).joint(0.8), skin(METAL, 0x6E5E6A, 0x564A56, 3.), skin(LAVA, 0x423A48, 0xFF3A28, 6.).glow(1.5), skin(SLATE, 0x3E3646, 0x2E2836, 5.)],
    gloss: (0.6, 0.1),
    ..LOOK
};

const ARMORY: Look = Look {
    gloss: (0.92, 0.), top: (0x14164E, 1.), horizon: (0xF0703A, 1.), fog: 0x5E3446, fog_sun: (0xFF7040, 0.4), fog_far: 1500., light: (9500., 0xE6DCF4), env: 1900., stars: 0.7, cloud: (0x7A3460, 0.9), sun: Vec3::new(-0.45, 0.6, 0.6), liquid: Some(Liquid { kind: Fluid::Lava, deep: 0xD8300E, shallow: 0xFFB43A }), land: [skin(SLATE, 0x565666, 0x444454, 6.), skin(DIRT, 0x7A5A5C, 0x64484E, 5.), skin(ROCK, 0x4A4A5E, 0x32323F, 12.), skin(LAVA, 0x4A3A50, 0xFF5A14, 8.).glow(1.4)], way: [skin(SLATE, 0x8E8A98, 0x7A7686, 5.).joint(0.8), skin(METAL, 0x9AA2C0, 0x828AAA, 4.), skin(SLATE, 0x6A5490, 0x54407A, 4.).joint(0.8), skin(DIRT, 0x6E5478, 0x584264, 5.)],
    paint: Paint::None,
    ..RIFT
};

pub const RIFT_TRACK: TrackDef = TrackDef {
    name: "Obsidian Rift",
    blurb: "Along a sword, through a helmet and down the rift to the forge",
    course: "rift",
    look: &ARMORY,
    tune: Tune { bpm: 158., root: 50., minor: true, chords: [0., 1., 0., 8., 0., 1., 10., 7.], seed: 197, kick: FOUR, bass: &[0, 2, 3, 6, 8, 10, 11, 14], lead: Lead::Saws, perc: Perc::Clank, mode: MINOR, hook: &[(0, 7), (2, 7), (4, 6), (6, 4), (12, 5), (16, 4), (18, 4), (20, 2), (22, 0), (28, 1)], comp: Comp::Strum, beat: Drums::Break, low: Bassist::Synth, solo: Lead::Organ, busy: true, ..BASE_TUNE },
    ..BASE
};
