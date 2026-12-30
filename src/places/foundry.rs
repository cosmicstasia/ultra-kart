//! Brass and steam: a works full of belts and hammers, and a clockwork city in the clouds.
use super::*;

pub const LOOK: Look = Look {
    packs: &["foundry"],
    air: &[(Air::Works, 0.5)],
    top: (0x4A5E80, 0.8),
    horizon: (0xF0B27A, 1.),
    below: (0x4A3428, 0.6),
    sun: Vec3::new(-0.6, 0.36, -0.5),
    disc: 0.998,
    sun_col: (0xFFC888, 1.1),
    cloud: (0xD8B49C, 1.1),
    cover: 0.62,
    light: (8600., 0xFFD2A0),
    fog: 0xB98A68,
    fog_sun: (0xFFC68A, 0.5),
    fog_far: 560.,
    env: 1600.,
    saturation: 1.05,
    exposure: 0.15,
    bloom: 0.16,
    land: [skin(CONCRETE, 0x8A7466, 0x6E5C52, 6.), skin(BRICK, 0x9A5E48, 0x7E4A3A, 4.), skin(BRICK, 0x8E5442, 0x6E4034, 5.), skin(BRICK, 0xA06A52, 0x865442, 4.).joint(0.8)],
    grow: (-50., -49., 0.5),
    way: [skin(CONCRETE, 0x7E766E, 0x68625C, 5.), skin(METAL, 0xA8875E, 0x8A6A48, 3.), skin(BRICK, 0xA8664E, 0x8A503E, 4.).joint(0.8), skin(CONCRETE, 0x7E6E62, 0x665A50, 5.)],
    blow: 0.4,
    gloss: (0.75, 0.15),
    paint: Paint::Lines(0xE8C060, 0xE8C060),
    weather: Weather { rate: 18., ..EMBERS },
    dust: [0.5, 0.42, 0.36],
    ..look::BASE
};

const WORKS: Look = Look {
    fog_far: 1700.,
    top: (0x3E6AA8, 0.9),
    horizon: (0xF6C08A, 1.),
    cloud: (0xF0D0B8, 1.2),
    cover: 0.46,
    fog: 0xB4A094,
    light: (9200., 0xFFDDB4),
    land: [skin(CONCRETE, 0x8E8E90, 0x74747A, 6.), skin(BRICK, 0x9A5E48, 0x7E4A3A, 4.), skin(BRICK, 0x8E5442, 0x6E4034, 5.), skin(BRICK, 0x9A6A56, 0x805044, 4.).joint(0.8)],
    way: [skin(CONCRETE, 0x84868C, 0x6C6E76, 5.), skin(METAL, 0xA8875E, 0x8A6A48, 3.), skin(BRICK, 0xA8664E, 0x8A503E, 4.).joint(0.8), skin(CONCRETE, 0x7E6E62, 0x665A50, 5.)], liquid: Some(Liquid { kind: Fluid::Lava, deep: 0xC82A08, shallow: 0xFFB030 }),
    paint: Paint::None,
    ..LOOK
};

pub const FOUNDRY: TrackDef = TrackDef {
    name: "Clockwork Foundry",
    blurb: "Pick the right belt and time the hammers",
    course: "clockwork",
    look: &WORKS,
    place: foundry,
    tune: Tune { bpm: 140., root: 55., minor: true, chords: [0., 0., 3., 5., 0., 0., 10., 7.], seed: 163, kick: FOUR, bass: &[0, 3, 6, 8, 11, 14], lead: Lead::Brass, perc: Perc::Clank, mode: MINOR, hook: &[(0, 0), (2, 0), (6, 2), (8, 3), (10, 0), (16, 4), (18, 4), (22, 3), (24, 2), (28, 1)], comp: Comp::Stab, beat: Drums::March, solo: Lead::Saws, ..BASE_TUNE },
    ..BASE
};

fn foundry(x: &mut Ctx) {
    x.balloons(4);
}

const GEARSKY: Look = Look {
    air: &[(Air::Wind, 0.5), (Air::Works, 0.2)],
    top: (0x4E7ABE, 0.9),
    horizon: (0xFFD8A0, 1.1),
    below: (0xD8A878, 0.8),
    sun: Vec3::new(0.55, 0.3, 0.6),
    cloud: (0xFFEAD0, 1.6),
    cover: 0.55,
    light: (10500., 0xFFE0B4),
    fog: 0xE8C49C,
    fog_far: 900.,
    env: 1300.,
    land: [skin(METAL, 0xA8875E, 0x8A6A48, 4.), skin(METAL, 0xA8875E, 0x8A6A48, 4.), skin(METAL, 0x7E6A58, 0x665648, 5.), skin(BRICK, 0xA06A52, 0x865442, 4.)],
    way: [skin(METAL, 0xB08E64, 0x90704C, 3.6), skin(METAL, 0x7E8694, 0x666E7C, 3.), skin(BRICK, 0xA8664E, 0x8A503E, 4.).joint(0.8), skin(METAL, 0xB08E64, 0x90704C, 3.6)],
    blow: 0.,
    gloss: (0.6, 0.4),
    liquid: Some(Liquid { kind: Fluid::Cloud, deep: 0xE8C49C, shallow: 0xFFF2DC }),
    weather: CALM,
    ..LOOK
};

const CLOCKTOWN: Look = Look {
    fog_far: 3200., top: (0x2E62D8, 1.05),
    horizon: (0xFFC8B0, 1.1),
    below: (0xE8C0C8, 0.9),
    cloud: (0xFFF0E8, 1.7),
    cover: 0.4,
    fog: 0xE6C6CC,
    light: (11000., 0xFFE8CC),
    liquid: Some(Liquid { kind: Fluid::Cloud, deep: 0xC4A8D0, shallow: 0xFFF4F0 }), way: [skin(TILES, 0x5676B4, 0x486499, 4.).joint(0.7), skin(BRICK, 0x9C5A3C, 0x7C4630, 4.).joint(0.7), skin(METAL, 0x4A8A92, 0x38707A, 3.), skin(TILES, 0xF6ECD8, 0xE4D6BC, 4.)],
    paint: Paint::None,
    ..GEARSKY
};

pub const GEARSPIRE: TrackDef = TrackDef {
    name: "Gearspire",
    blurb: "Over a pocket watch, around the sun and through a music box",
    course: "gearspire",
    crowd: false,
    look: &CLOCKTOWN,
    tune: Tune { bpm: 144., root: 58., chords: [0., 5., 9., 7., 0., 5., 2., 7.], seed: 167, kick: &[0, 8, 14], bass: &[0, 4, 6, 8, 12, 14], lead: Lead::Brass, perc: Perc::Clank, hook: &[(0, 2), (2, 4), (4, 7), (8, 6), (10, 5), (12, 4), (16, 5), (18, 3), (20, 5), (24, 8)], comp: Comp::Pluck, beat: Drums::March, low: Bassist::Upright, solo: Lead::MusicBox, busy: true, ..BASE_TUNE },
    ..BASE
};
