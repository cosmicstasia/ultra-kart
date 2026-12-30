//! Deep green: a temple that swallowed a road, and a swamp that glows.
use super::*;

pub const LOOK: Look = Look {
    packs: &["jungle"],
    air: &[(Air::Birds, 0.6), (Air::Stream, 0.35)],
    top: (0x2E8CC4, 0.85),
    horizon: (0xE3EFC4, 1.),
    below: (0x4C6B3A, 0.55),
    sun: Vec3::new(-0.42, 0.66, -0.36),
    disc: 0.9991,
    sun_col: (0xFFEFB8, 1.1),
    cloud: (0xFFFDF0, 1.5),
    cover: 0.5,
    light: (11000., 0xFFF0C8),
    fog: 0xBFD6A4,
    fog_sun: (0xFFF8D3, 0.55),
    fog_far: 520.,
    env: 1150.,
    exposure: 0.12,
    bloom: 0.13,
    land: [skin(LEAVES, 0x9A7A50, 0x7C6440, 5.), skin(GRASS, 0x5FA038, 0x3C8030, 4.), skin(ROCK, 0x8D8A70, 0x6C6B56, 11.), skin(MOSS, 0xA8A488, 0x868468, 4.)],
    grow: (0.5, 1.9, 0.85),
    way: [skin(MOSS, 0xB4AE92, 0x97937A, 5.), skin(PLANKS, 0xA88460, 0x86664A, 3.4), skin(DIRT, 0x9A7A50, 0x7C6040, 5.), skin(GRASS, 0x5FA038, 0x3C8030, 4.)],
    blow: 0.75,
    paint: Paint::None,
    liquid: Some(Liquid { kind: Fluid::Water, deep: 0x0C3A2C, shallow: 0x3F9A6A }),
    weather: FIREFLIES,
    dust: [0.34, 0.25, 0.13],
    ..look::BASE
};

const TEMPLE: Look = Look {
    env: 2100.,
    fill: (0xF4F0C8, 0.5),
    fog_far: 1900.,
    top: (0x2478D0, 1.),
    horizon: (0xE4F4D8, 1.),
    fog: 0xCBE2C0,
    land: [skin(LEAVES, 0x9A7A50, 0x7C6440, 5.), skin(GRASS, 0x62A83A, 0x3C8030, 4.), skin(ROCK, 0x8D8A70, 0x6C6B56, 11.), skin(MOSS, 0xC4BC98, 0x9C9878, 4.)],
    way: [skin(MOSS, 0xBCB494, 0x9A967A, 5.), skin(PLANKS, 0xA88460, 0x86664A, 3.4), skin(DIRT, 0xA88456, 0x886846, 5.), skin(GRASS, 0x5FA038, 0x3C8030, 4.)],
    blow: 0.4,
    paint: Paint::None,
    ..LOOK
};

pub const TANGLEWOOD: TrackDef = TrackDef {
    name: "Tanglewood Temple",
    blurb: "Leap the broken bridge and dodge the guardians' marbles",
    course: "tangle",
    look: &TEMPLE,
    place: tanglewood,
    tune: Tune { bpm: 126., root: 55., minor: true, chords: [0., 3., 5., 3., 0., 10., 8., 10.], seed: 118, kick: &[0, 3, 8, 11, 14], lead: Lead::Flute, perc: Perc::Hands, mode: MINOR, hook: &[(0, 2), (3, 4), (6, 5), (10, 4), (16, 7), (19, 6), (22, 4), (26, 2)], comp: Comp::Pluck, beat: Drums::Clave, low: Bassist::Sub, solo: Lead::Koto, ..BASE_TUNE },
    ..BASE
};

fn tanglewood(x: &mut Ctx) {
    x.grass(420, 14., 0.5, (0x2F6A24, 0x8CC048), &[0xFF7A5A, 0xFFD23F]);
}

const SWAMP_LOOK: Look = Look {
    packs: &["jungle", "swamp"],
    air: &[(Air::Crickets, 0.6), (Air::Bubbles, 0.25)],
    top: (0x0A1A30, 0.95),
    horizon: (0x2E6A5E, 0.8),
    below: (0x10241E, 0.8),
    sun: Vec3::new(0.4, 0.5, 0.6),
    disc: 0.9965,
    sun_col: (0xD8FFE8, 0.9),
    cloud: (0x2A4A56, 0.6),
    stars: 1.4,
    light: (4400., 0xB8E4E0),
    fog: 0x1E4A48,
    fog_sun: (0, 0.),
    fog_far: 330.,
    env: 4200.,
    exposure: 0.3,
    bloom: 0.26,
    land: [skin(DIRT, 0x6E5E44, 0x564A38, 5.), skin(MOSS, 0x5E8E4E, 0x3E7048, 4.), skin(ROCK, 0x6A7468, 0x4E5A52, 11.), skin(PLANKS, 0x7E6A50, 0x64523E, 3.4)],
    grow: (0.3, 1.2, 0.9),
    way: [skin(DIRT, 0x7E6A4E, 0x66563E, 5.), skin(PLANKS, 0x8E7658, 0x725C44, 3.4), skin(DIRT, 0x54483A, 0x40382E, 5.), skin(MOSS, 0x5E8E4E, 0x3E7048, 4.)],
    liquid: Some(Liquid { kind: Fluid::Goo, deep: 0x123A2A, shallow: 0x3E8A5A }),
    weather: Weather { rate: 60., ..FIREFLIES },
    ..LOOK
};

const BAYOU: Look = Look {
    packs: &["coast", "jungle", "swamp"],
    fog_far: 900.,
    top: (0x141450, 1.),
    horizon: (0x8A5AA0, 0.85),
    below: (0x1C2A4A, 0.8),
    cloud: (0x6A4E96, 0.8),
    fog: 0x4A5088,
    fill: (0xC0B0FF, 0.35),
    liquid: Some(Liquid { kind: Fluid::Goo, deep: 0x0E2A4A, shallow: 0x2E7E8A }),
    light: (5800., 0xC8E8F0),
    exposure: 0.42,
    land: [skin(DIRT, 0x7A6650, 0x5E5040, 5.), skin(MOSS, 0x5E9E56, 0x3E7E54, 4.), skin(ROCK, 0x6A7468, 0x4E5A52, 11.), skin(MOSS, 0x3EC8A8, 0x58E8C0, 4.)],
    way: [skin(DIRT, 0x957A58, 0x7A6248, 5.), skin(PLANKS, 0xA88A66, 0x8E7354, 3.4), skin(SNOW, 0x5CB254, 0x86D064, 6.), skin(SNOW, 0xF0785A, 0xF89A72, 6.)],
    paint: Paint::None,
    ..SWAMP_LOOK
};

pub const SWAMP: TrackDef = TrackDef {
    name: "Firefly Swamp",
    blurb: "Up a stair of toadstools and down to a steamer that never stopped the party",
    course: "firefly",
    look: &BAYOU,
    tune: Tune { bpm: 116., root: 50., minor: true, chords: [0., 3., 0., 5., 0., 10., 5., 7.], seed: 119, kick: &[0, 3, 10], bass: &[0, 3, 8, 11], lead: Lead::MusicBox, perc: Perc::Hands, mode: BLUES, hook: &[(0, 0), (3, 1), (6, 2), (7, 3), (8, 2), (12, 1), (16, 0), (22, 5), (24, 4), (28, 2)], comp: Comp::Skank, beat: Drums::Half, low: Bassist::Upright, solo: Lead::Twang, swing: 0.33, busy: true, ..BASE_TUNE },
    ..BASE
};
