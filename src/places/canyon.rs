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
    weather: DRIFT,
    dust: [0.62, 0.33, 0.18],
    ..look::BASE
};

const EMBERS: Look = Look {
    top: (0x2468C8, 1.),
    horizon: (0xFFE2BC, 1.05),
    fog: 0xF2CDA6,
    env: 2300.,
    fill: (0xFFD0A8, 0.6),
    fog_far: 1700.,
    land: [skin(SAND, 0xE8A468, 0xD98A50, 6.), skin(SAND, 0xDDA468, 0xC47A48, 5.), skin(ROCK, 0xD0683A, 0xB0502E, 13.), skin(PLANKS, 0x9A7048, 0x7E5836, 3.4)],
    way: [skin(ASPHALT, 0x6E625C, 0x5E524C, 3.), skin(PLANKS, 0xB07F50, 0x8E6240, 3.4), skin(DIRT, 0xD0905C, 0xB87448, 5.), skin(SAND, 0xEDB87A, 0xDA9A5E, 5.)],
    liquid: Some(Liquid { kind: Fluid::Water, deep: 0x1E6E70, shallow: 0x6CC4AE }),
    blow: 0.,
    paint: Paint::None,
    ..LOOK
};

pub const EMBER: TrackDef = TrackDef {
    name: "Ember Canyon",
    blurb: "Slide between red mesas, then soar across the canyon",
    course: "ember",
    look: &EMBERS,
    place: ember,
    tune: Tune { bpm: 132., root: 57., minor: true, chords: [0., 0., 10., 8., 0., 3., 10., 7.], seed: 64, kick: &[0, 6, 10], bass: &[0, 3, 6, 8, 11, 14], lead: Lead::Twang, mode: DORIAN, hook: &[(0, 0), (3, 2), (4, 3), (8, 4), (14, 3), (16, 2), (19, 3), (20, 4), (24, 6)], comp: Comp::Strum, beat: Drums::Half, low: Bassist::Slap, solo: Lead::Flute, ..BASE_TUNE },
    ..BASE
};

fn ember(x: &mut Ctx) {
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

const BONANZA: Look = Look {
    top: (0x3A78C8, 1.), horizon: (0xFFD9A0, 1.1), fog: 0xE6CDA8, fog_far: 1900., env: 2200., grow: (0.6, 2.4, 0.8), land: [skin(DIRT, 0xC49A62, 0xA87C4C, 5.), skin(GRASS, 0xC2B04E, 0x94A044, 4.), skin(ROCK, 0xA08872, 0x7C6A62, 12.), skin(DIRT, 0xB08A5A, 0x94704A, 5.)], liquid: Some(Liquid { kind: Fluid::Water, deep: 0x1E6E70, shallow: 0x6CC4AE }), blow: 0.,
    paint: Paint::None,
    ..GULCH_LOOK
};

pub const GULCH: TrackDef = TrackDef {
    name: "Prospector's Gulch",
    blurb: "Through the old gold mine, and mind the trains",
    course: "gulch",
    look: &BONANZA,
    tune: Tune { bpm: 148., root: 55., chords: [0., 0., 5., 0., 7., 5., 0., 7.], seed: 103, kick: &[0, 4, 8, 12], bass: &[0, 4, 8, 12], lead: Lead::Twang, perc: Perc::Wood, mode: MIXO, hook: &[(0, 0), (2, 1), (4, 2), (6, 4), (8, 5), (10, 4), (12, 2), (16, 6), (18, 5), (20, 4), (24, 2), (28, 0)], comp: Comp::Strum, beat: Drums::Train, low: Bassist::Upright, solo: Lead::Koto, busy: true, ..BASE_TUNE },
    ..BASE
};
