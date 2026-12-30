//! A fair that never closed, and the moor behind it.
use super::*;

pub const LOOK: Look = Look {
    packs: &["haunted"],
    air: &[(Air::Crickets, 0.5)],
    top: (0x140A30, 1.),
    horizon: (0x7A3A8E, 0.85),
    below: (0x1E1438, 0.8),
    sun: Vec3::new(0.45, 0.38, -0.7),
    disc: 0.9955,
    sun_col: (0xFFE6B0, 1.1),
    cloud: (0x4A2E6E, 0.7),
    cover: 0.5,
    stars: 1.4,
    light: (4800., 0xC8B4FF),
    fog: 0x46286A,
    fog_sun: (0xFFB868, 0.15),
    fog_far: 480.,
    env: 4200.,
    saturation: 1.1,
    exposure: 0.25,
    bloom: 0.26,
    land: [skin(DIRT, 0x6E5A70, 0x584660, 5.), skin(GRASS, 0x5E7E6A, 0x46604E, 4.), skin(ROCK, 0x6E6488, 0x524A6E, 11.), skin(STONE, 0x8078A0, 0x645C84, 4.).joint(1.)],
    grow: (-50., -49., 0.85),
    way: [skin(STONE, 0x7E7698, 0x68607E, 4.2).joint(1.), skin(PLANKS, 0x7E5E78, 0x64485E, 3.4), skin(DIRT, 0x6E5A70, 0x584660, 5.), skin(LEAVES, 0x9A5E4A, 0x7E4640, 4.)],
    blow: 0.8,
    paint: Paint::None,
    weather: Weather { rate: 22., col: [0.8, 2.2, 0.5, 0.6], ..FIREFLIES },
    dust: [0.45, 0.38, 0.5],
    ..look::BASE
};

const FAIR: Look = Look {
    packs: &["haunted", "coast"], fog_far: 1100., horizon: (0x74488E, 0.85), top: (0x0A1858, 1.2),
    fog: 0x4E427E,
    cloud: (0x5A4A8E, 0.8),
    exposure: 0.42,
    light: (5600., 0xD8D0FF),
    land: [skin(DIRT, 0x8A6E62, 0x6E564E, 5.), skin(GRASS, 0x5E8E5E, 0x46704A, 4.), skin(ROCK, 0x6E6488, 0x524A6E, 11.), skin(STONE, 0x8078A0, 0x645C84, 4.).joint(1.)],
    way: [skin(STONE, 0x9A94A8, 0x827C92, 4.2).joint(1.), skin(PLANKS, 0xC49468, 0xA27850, 3.4), skin(DIRT, 0xA08268, 0x846A54, 5.), skin(LEAVES, 0xC07A4A, 0x9E6040, 4.)],
    paint: Paint::None,
    ..LOOK
};

pub const CARNIVAL: TrackDef = TrackDef {
    name: "Haunted Carnival",
    blurb: "Last ride of the night: falling coffins and rolling pumpkins",
    course: "carnival",
    look: &FAIR,
    place: carnival,
    tune: Tune { bpm: 144., root: 57., minor: true, chords: [0., 5., 7., 0., 8., 5., 7., 0.], seed: 181, kick: &[0, 4, 8, 12], bass: &[0, 4, 8, 12], lead: Lead::Organ, perc: Perc::Shaker, mode: HARMONIC, hook: &[(0, 4), (2, 5), (4, 4), (6, 3), (8, 2), (12, 6), (16, 7), (18, 6), (20, 7), (24, 4)], comp: Comp::Skank, beat: Drums::March, low: Bassist::Upright, solo: Lead::MusicBox, busy: true, ..BASE_TUNE },
    ..BASE
};

fn carnival(x: &mut Ctx) {
    x.balloons(4);
}

const MOOR: Look = Look {
    air: &[(Air::Wind, 0.6), (Air::Crickets, 0.25)],
    top: (0x1A2A40, 0.9),
    horizon: (0x7E9A94, 0.7),
    below: (0x26343A, 0.8),
    sun: Vec3::new(-0.5, 0.3, 0.6),
    disc: 0.993,
    sun_col: (0xE0FFF0, 0.9),
    cloud: (0x5E767E, 0.7),
    cover: 0.68,
    stars: 0.5,
    light: (5200., 0xC4E0E0),
    fog: 0x5E7E7E,
    fog_sun: (0xD0F0E0, 0.3),
    fog_far: 250.,
    env: 3000.,
    saturation: 0.98,
    land: [skin(DIRT, 0x5E5448, 0x4A4238, 5.), skin(GRASS, 0x7E8A54, 0x5A7050, 4.), skin(ROCK, 0x6A7478, 0x505A60, 11.), skin(STONE, 0x7E8688, 0x646C70, 4.).joint(1.)],
    grow: (0.4, 1.6, 0.85),
    way: [skin(STONE, 0x7E8482, 0x666C6C, 4.2).joint(1.), skin(PLANKS, 0x7E6A56, 0x645242, 3.4), skin(DIRT, 0x5E5040, 0x4A4034, 5.), skin(DIRT, 0x5E5448, 0x4A4238, 5.)],
    liquid: Some(Liquid { kind: Fluid::Goo, deep: 0x1E3A2A, shallow: 0x4E7E4E }),
    weather: Weather { rate: 30., col: [0.5, 2., 1.4, 0.6], ..FIREFLIES },
    ..LOOK
};

const MANOR: Look = Look {
    top: (0x101E5A, 1.1), horizon: (0x5AA8B8, 0.75), below: (0x1C3A4A, 0.8), sun: Vec3::new(-0.5, 0.42, -0.62), stars: 1.2, cover: 0.45, cloud: (0x4E7A94, 0.8), light: (6400., 0xCFE4FF), fog: 0x3A5C7C, fog_far: 1000., exposure: 0.4, saturation: 1.12, bloom: 0.24, liquid: Some(Liquid { kind: Fluid::Water, deep: 0x0C2C40, shallow: 0x2E7E7A }), way: [skin(STONE, 0x8E8E94, 0x747682, 4.2).joint(1.), skin(PLANKS, 0x8A5A40, 0x6E4632, 3.4), skin(DIRT, 0x7A6656, 0x60504A, 5.), skin(DIRT, 0x5E5448, 0x4A4238, 5.)], land: [skin(DIRT, 0x6A5C50, 0x524840, 5.), skin(GRASS, 0x84924E, 0x66783E, 4.), skin(ROCK, 0x6E7C90, 0x54627A, 11.), skin(GRASS, 0xA06AA0, 0x7A5084, 4.)],
    paint: Paint::None,
    ..MOOR
};

pub const WRAITH: TrackDef = TrackDef {
    name: "Wraithmoor",
    blurb: "In by the front door, through the ball and out of the window",
    course: "wraithmoor",
    look: &MANOR,
    tune: Tune { bpm: 120., root: 52., minor: true, chords: [0., 1., 8., 7., 0., 3., 1., 7.], seed: 191, kick: &[0, 6], bass: &[0, 6, 8], lead: Lead::Organ, perc: Perc::None, mode: HARMONIC, hook: &[(0, 0), (6, 2), (8, 4), (14, 5), (16, 6), (24, 4), (28, 1)], comp: Comp::Bows, beat: Drums::Half, low: Bassist::Sub, solo: Lead::Flute, busy: true, ..BASE_TUNE },
    ..BASE
};
