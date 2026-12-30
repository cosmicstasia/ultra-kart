//! Dunes, tombs, and a bazaar round a pool.
use super::*;

pub const LOOK: Look = Look {
    packs: &["coast", "desert"],
    air: &[(Air::Wind, 0.6)],
    top: (0x2E86D0, 0.95),
    horizon: (0xFFE6B8, 1.1),
    below: (0xC09058, 0.6),
    sun: Vec3::new(0.4, 0.6, -0.5),
    disc: 0.9989,
    sun_col: (0xFFF0C8, 1.3),
    cover: 0.24,
    light: (12500., 0xFFEBC4),
    fog: 0xF3D9A8,
    fog_sun: (0xFFF0C8, 0.5),
    fog_far: 900.,
    env: 1200.,
    saturation: 1.08,
    exposure: 0.,
    land: [skin(SAND, 0xF2CE8C, 0xE2B06C, 6.), skin(SAND, 0xE8BC78, 0xF6DCA4, 5.), skin(ROCK, 0xDDB27A, 0xC08E58, 12.), skin(STONE, 0xE6CA98, 0xCDAA76, 4.).joint(1.)],
    grow: (-50., -49., 0.5),
    strata: 0.5,
    way: [skin(STONE, 0xDEC08E, 0xC6A472, 4.5).joint(0.9), skin(TILES, 0x3E8FC0, 0xE8D2A0, 3.5).joint(0.8), skin(SAND, 0xE8BC78, 0xD6A464, 5.), skin(SAND, 0xF2CE8C, 0xE2B06C, 5.)],
    blow: 1.,
    paint: Paint::None,
    weather: Weather { rate: 40., vel: Vec3::new(5., 0.1, 1.5), stir: 1., size: 0.045, col: [0.95, 0.78, 0.5, 0.4], ..CALM },
    dust: [0.9, 0.72, 0.45],
    roll: Roll::Roam,
    ..look::BASE
};

const NILE: Look = Look {
    top: (0x1E7CDC, 1.),
    horizon: (0xD8ECF4, 1.1),
    fog: 0xEBE2CC,
    fog_far: 2600.,
    way: [skin(STONE, 0xE6CC9A, 0xD0B07E, 4.5).joint(0.9), skin(STONE, 0xC89480, 0xAE7C6A, 4.).joint(0.5), skin(SAND, 0xE8BC78, 0xD6A464, 5.), skin(SAND, 0xF2CE8C, 0xE2B06C, 5.)],
    liquid: Some(Liquid { kind: Fluid::Water, deep: 0x14607E, shallow: 0x4EC0B4 }), land: [skin(SAND, 0xF2CE8C, 0xE2B06C, 6.), skin(GRASS, 0x8EAE48, 0x6E9A3E, 4.), skin(ROCK, 0xDDB27A, 0xC08E58, 12.), skin(STONE, 0xE6CA98, 0xCDAA76, 4.).joint(1.)],
    paint: Paint::None,
    ..LOOK
};

pub const PHARAOH: TrackDef = TrackDef {
    name: "Pharaoh's Dunes",
    blurb: "Sandstorms, falling stones, and a flight round the great pyramid",
    course: "pharaoh",
    look: &NILE,
    place: pharaoh,
    tune: Tune { bpm: 128., root: 57., minor: true, chords: [0., 1., 0., 10., 0., 8., 1., 0.], seed: 151, kick: &[0, 3, 8, 11], bass: &[0, 3, 8, 11], lead: Lead::Flute, perc: Perc::Hands, mode: DUNES, hook: &[(0, 4), (3, 5), (4, 4), (6, 3), (8, 2), (11, 1), (12, 2), (16, 3), (19, 2), (20, 1), (24, 0)], comp: Comp::Bows, beat: Drums::Clave, low: Bassist::Sub, solo: Lead::Koto, ..BASE_TUNE },
    ..BASE
};

fn pharaoh(x: &mut Ctx) {
    x.balloons(6);
}

const DUSK: Look = Look {
    air: &[(Air::Crickets, 0.4), (Air::Wind, 0.3)],
    top: (0x2B3F94, 0.9),
    horizon: (0xFF9E6A, 1.1),
    below: (0x6A4048, 0.6),
    sun: Vec3::new(-0.7, 0.22, 0.45),
    disc: 0.998,
    sun_col: (0xFFB868, 1.5),
    cloud: (0xF0A0A0, 1.1),
    cover: 0.36,
    stars: 0.7,
    light: (9000., 0xFFBE84),
    fog: 0xD98E78,
    fog_sun: (0xFFC07A, 0.6),
    fog_far: 680.,
    env: 1900.,
    exposure: 0.15,
    bloom: 0.17,
    grow: (0.3, 1.4, 0.5),
    land: [skin(SAND, 0xE8BC80, 0xD49E62, 6.), skin(GRASS, 0x8EA84E, 0x6E9444, 4.), skin(ROCK, 0xC89A6E, 0xA87850, 12.), skin(TILES, 0xE0BE8E, 0xC89E6E, 4.).joint(1.)],
    way: [skin(TILES, 0xD8B484, 0xBE9468, 3.6).joint(1.), skin(TILES, 0x3E9A9E, 0xE8D2A0, 3.).joint(0.8), skin(SAND, 0xE8BC78, 0xD6A464, 5.), skin(SAND, 0xE8BC80, 0xD49E62, 5.)],
    blow: 0.5,
    liquid: Some(Liquid { kind: Fluid::Water, deep: 0x14606E, shallow: 0x58C8B8 }),
    weather: CALM,
    ..LOOK
};

const BAZAAR: Look = Look {
    env: 1500., fog_far: 3400., saturation: 1.14, top: (0x1E3596, 1.), horizon: (0xFFA880, 1.05), fog: 0xB88AA0, fog_sun: (0xFFC890, 0.6), light: (10500., 0xFFCFA0), cloud: (0xFFB8B0, 1.4), way: [skin(STONE, 0xD8B484, 0xC8A070, 3.6).joint(1.), skin(TILES, 0xEAD8B4, 0xD8C298, 3.).joint(0.6), skin(PLANKS, 0xB07A48, 0x966238, 3.4), skin(SAND, 0xE8BC80, 0xD9A86C, 5.)],
    paint: Paint::None,
    ..DUSK
};

pub const OASIS: TrackDef = TrackDef {
    name: "Oasis Bazaar",
    blurb: "Tight market streets at dusk, where a wrong turn costs the pots",
    course: "bazaar",
    look: &BAZAAR,
    place: oasis,
    tune: Tune { bpm: 136., root: 59., minor: true, chords: [0., 1., 5., 0., 8., 10., 1., 0.], seed: 157, kick: &[0, 6, 8, 14], bass: &[0, 6, 8, 14], busy: true, lead: Lead::Koto, perc: Perc::Hands, mode: DUNES, hook: &[(0, 0), (2, 2), (4, 4), (6, 5), (8, 7), (10, 5), (12, 4), (16, 5), (18, 4), (20, 2), (22, 1), (24, 2)], comp: Comp::Strum, beat: Drums::Clave, low: Bassist::Slap, solo: Lead::Flute, ..BASE_TUNE },
    ..BASE
};

fn oasis(x: &mut Ctx) {
    x.balloons(3);
    x.grass(240, 14., 0.5, (0x4E7A34, 0xC4CC62), &[0xFF7A50, 0xFFFFFF]);
}
