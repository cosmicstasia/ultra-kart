//! High snow: pines, a ski village, and ice wherever it hurts.
use super::*;

pub const LOOK: Look = Look {
    packs: &["frost"],
    air: &[(Air::Wind, 0.6)],
    top: (0x2A66C0, 0.9),
    horizon: (0xD6E9FA, 1.),
    below: (0xAFC4DA, 0.7),
    sun: Vec3::new(0.55, 0.36, -0.55),
    disc: 0.9991,
    sun_col: (0xFFE9C4, 1.),
    cloud: (0xFFFFFF, 1.5),
    cover: 0.42,
    light: (8200., 0xFFEBD2),
    fog: 0xC9DFF3,
    fog_sun: (0xFFF3DC, 0.5),
    fog_far: 760.,
    env: 1000.,
    exposure: 0.,
    bloom: 0.12,
    land: [skin(SNOW, 0xE6EEFA, 0xDCE8F8, 6.), skin(SNOW, 0xF4F8FF, 0xE8F0FC, 9.), skin(ROCK, 0x7C879E, 0x5E6880, 12.), skin(STONE, 0xB8C2D4, 0x9CA8BE, 4.).joint(0.7)],
    way: [skin(ASPHALT, 0x707A8C, 0x606A7E, 3.), skin(PLANKS, 0x9A7450, 0x7C5A3C, 3.4), skin(STONE, 0xA8B2C6, 0x8C98AE, 4.).joint(0.8), skin(SNOW, 0xEEF4FE, 0xE2ECFA, 6.)],
    blow: 1.,
    weather: SNOWFALL,
    dust: [0.88, 0.92, 1.],
    ..look::BASE
};

const ALPINE: Look = Look {
    top: (0x1C62D0, 1.05), horizon: (0xC4E4FF, 1.), cloud: (0xFFFFFF, 1.9), cover: 0.34, light: (9800., 0xFFE6C2),
    fog_far: 2200., land: [skin(SNOW, 0xE6EEFA, 0xDCE8F8, 6.), skin(SNOW, 0xF4F8FF, 0xE8F0FC, 9.), skin(ROCK, 0x7C879E, 0x5E6880, 12.), skin(SNOW, 0x9AD2F0, 0x7EC0E6, 16.)], way: [skin(ASPHALT, 0x707A8C, 0x606A7E, 3.), skin(STONE, 0xA8B2C6, 0x8C98AE, 4.).joint(0.8), skin(SNOW, 0xA6DAF6, 0x8ECAEE, 9.), skin(SNOW, 0xEEF4FE, 0xE2ECFA, 6.)],
    paint: Paint::None,
    ..LOOK
};

pub const FROSTFALL: TrackDef = TrackDef {
    name: "Frostfall Peak",
    blurb: "Climb through the pines, then glide off the summit",
    course: "frostfall",
    look: &ALPINE,
    place: frostfall,
    tune: Tune { bpm: 138., root: 62., chords: [0., 5., 9., 7., 0., 5., 2., 7.], seed: 33, kick: &[0, 8, 11], lead: Lead::Bells, perc: Perc::Sleigh, mode: LYDIAN, hook: &[(0, 4), (4, 8), (8, 7), (12, 6), (16, 4), (20, 6), (24, 3)], comp: Comp::Bows, low: Bassist::Upright, solo: Lead::Flute, ..BASE_TUNE },
    ..BASE
};

fn frostfall(x: &mut Ctx) {
    x.balloons(4);
}

const FLOE_LOOK: Look = Look {
    packs: &["frost", "polar"],
    air: &[(Air::Wind, 0.5), (Air::Waves, 0.4)],
    top: (0x12306E, 0.95),
    horizon: (0x8ED0E8, 0.95),
    below: (0x3E7EA8, 0.7),
    sun: Vec3::new(-0.6, 0.24, 0.55),
    sun_col: (0xFFD8B0, 1.2),
    cloud: (0xE8D8F4, 1.1),
    cover: 0.34,
    stars: 0.6,
    aurora: 0.9,
    light: (7600., 0xFFE4D2),
    fog: 0x9FCBE4,
    fog_far: 900.,
    env: 1400.,
    exposure: 0.05,
    grow: (0.4, 1.4, 0.9),
    way: [skin(SNOW, 0xDCE8F6, 0xC4D8EE, 5.), skin(SLATE, 0x9FD0F0, 0xC8E8FA, 5.), skin(PLANKS, 0x9A7450, 0x7C5A3C, 3.4), skin(SNOW, 0xF2F6FF, 0xE2ECFA, 6.)],
    gloss: (0.6, 0.),
    paint: Paint::None,
    liquid: Some(Liquid { kind: Fluid::Water, deep: 0x0A3E6E, shallow: 0x58C0E0 }),
    weather: Weather { rate: 45., ..SNOWFALL },
    roll: Roll::Roam,
    ..LOOK
};

const PACK: Look = Look {
    fog_far: 1500., land: [skin(SNOW, 0xE6EEFA, 0xDCE8F8, 6.), skin(SNOW, 0xF4F8FF, 0xE8F0FC, 9.), skin(ROCK, 0x9AD6F4, 0x62AEE0, 12.), skin(STONE, 0xB8C2D4, 0x9CA8BE, 4.)],
    paint: Paint::None,
    ..FLOE_LOOK
};

pub const FLOE: TrackDef = TrackDef {
    name: "Penguin Floe",
    blurb: "Hop between the floes and dodge the locals on their bellies",
    course: "floe",
    look: &PACK,
    place: floe,
    tune: Tune { bpm: 142., root: 64., chords: [0., 5., 0., 7., 9., 5., 2., 7.], seed: 111, kick: &[0, 8, 11], bass: &[0, 4, 8, 12], lead: Lead::Bells, perc: Perc::Sleigh, mode: PENTA, hook: &[(0, 3), (2, 4), (4, 5), (8, 3), (10, 2), (12, 3), (16, 5), (18, 6), (20, 5), (24, 3), (26, 2)], comp: Comp::Pluck, beat: Drums::Pop, low: Bassist::Slap, solo: Lead::Chip, swing: 0.3, busy: true, ..BASE_TUNE },
    ..BASE
};

fn floe(x: &mut Ctx) {
    x.leapers("tail", 1, 2.5, 1., 34., 1.);
}
