//! Beneath the waves: a drowned city in shallow light, and a trench with none.
use super::*;

pub const LOOK: Look = Look {
    packs: &["sunken"],
    air: &[(Air::Bubbles, 0.6)],
    top: (0x3CC4E8, 1.),
    horizon: (0x1580B4, 0.85),
    below: (0x1A6A8E, 0.7),
    sun: Vec3::new(0.2, 0.92, 0.3),
    disc: 0.99,
    sun_col: (0xE8FFF6, 1.2),
    cloud: (0x7FE0F0, 1.),
    cover: 0.7,
    light: (7200., 0xFFF6DC),
    fog: 0x1A86B4,
    fog_sun: (0x7FE0F0, 0.25),
    fog_far: 420.,
    env: 1500.,
    saturation: 1.22,
    exposure: -0.1,
    bloom: 0.2,
    land: [skin(SAND, 0xE8DCA8, 0xCDBE8E, 6.), skin(MOSS, 0x7EB08E, 0x5A9480, 5.), skin(ROCK, 0x8EA6A4, 0x6A8690, 11.), skin(STONE, 0xB8C4B4, 0x98A89E, 4.).joint(1.)],
    grow: (-50., -49., 0.45),
    way: [skin(STONE, 0x8EA0A0, 0x74888C, 4.4).joint(1.), skin(TILES, 0x5AB8C0, 0xE8E0C0, 3.6).joint(0.8), skin(SAND, 0xE0D29C, 0xC8B888, 5.), skin(SAND, 0xE8DCA8, 0xCDBE8E, 5.)],
    blow: 1.,
    paint: Paint::None,
    weather: BUBBLES,
    dust: [0.8, 0.78, 0.6],
    roll: Roll::Hover,
    ..look::BASE
};

const ATLANTIS: Look = Look {
    fog_far: 620.,
    way: [skin(STONE, 0xA4B4AC, 0x8CA09C, 4.4).joint(1.), skin(STONE, 0xEADFC0, 0xD2C8A8, 4.).joint(0.9), skin(SAND, 0xE0D29C, 0xC8B888, 5.), skin(SAND, 0xE8DCA8, 0xCDBE8E, 5.)],
    paint: Paint::None,
    ..LOOK
};

pub const SUNKEN: TrackDef = TrackDef {
    name: "Sunken City",
    blurb: "Float through drowned avenues, and ride the bubble jets",
    course: "atlantis",
    look: &ATLANTIS,
    place: sunken,
    tune: Tune { bpm: 118., root: 60., chords: [0., 4., 9., 5., 0., 4., 5., 7.], seed: 173, kick: &[0, 10], bass: &[0, 6, 12], lead: Lead::Bells, perc: Perc::Shaker, mode: LYDIAN, hook: &[(0, 4), (8, 5), (12, 3), (16, 6), (24, 4), (28, 2)], comp: Comp::Arp, beat: Drums::Half, low: Bassist::Sub, solo: Lead::Bells, busy: true, ..BASE_TUNE },
    gravity: 0.72,
    ..BASE
};

fn sunken(x: &mut Ctx) {
    x.moving("sub", Transform::from_scale(Vec3::splat(1.6)), Motion::Fly { s: 200., rate: 7., lat: 17., y: 11. });
}

const DEEP: Look = Look {
    top: (0x0A3A5E, 0.8),
    horizon: (0x06203E, 0.9),
    below: (0x030E22, 0.9),
    disc: 0.985,
    sun_col: (0x7FD8F0, 0.5),
    cloud: (0x1A5A7E, 0.6),
    light: (3600., 0x7FC8F0),
    fog: 0x07284A,
    fog_sun: (0, 0.),
    fog_far: 230.,
    env: 4600.,
    exposure: 0.35,
    bloom: 0.3,
    land: [skin(SAND, 0x7E8CA0, 0x62708A, 6.), skin(MOSS, 0x3E7E88, 0x2A5E72, 5.), skin(ROCK, 0x56688A, 0x3E4E70, 12.), skin(STONE, 0x7888A0, 0x5E6E88, 4.).joint(1.)],
    way: [skin(STONE, 0x7E8CA4, 0x64728C, 4.4).joint(1.), skin(LAVA, 0x3E4A66, 0x28E8E0, 5.).glow(1.4), skin(SAND, 0x7E8CA0, 0x62708A, 5.), skin(SAND, 0x7E8CA0, 0x62708A, 5.)],
    weather: Weather { rate: 40., vel: Vec3::new(0., -0.35, 0.), stir: 0.5, size: 0.045, col: [0.5, 1.3, 1.5, 0.6], life: 3.4, lit: true, ..CALM },
    ..LOOK
};

const HADAL: Look = Look {
    fog_far: 480., exposure: 0.55, light: (4600., 0x9AD4FF), fog: 0x0A3A62, top: (0x1A6AA0, 0.9), horizon: (0x0A3A66, 0.9), way: [skin(METAL, 0x8A9AB0, 0x6E7E96, 4.), skin(TILES, 0x3A5A84, 0x2E4A70, 3.6).joint(0.8), skin(SAND, 0x9AA8C0, 0x7A88A4, 5.), skin(SAND, 0x7E8CA0, 0x62708A, 5.)], land: [skin(SAND, 0x8E9CB8, 0x6E7C9C, 6.), skin(MOSS, 0x3E9A98, 0x2A6E80, 5.), skin(ROCK, 0x5E70A0, 0x44548A, 12.), skin(STONE, 0x7888A0, 0x5E6E88, 4.).joint(1.)],
    paint: Paint::None,
    ..DEEP
};

pub const ABYSS: TrackDef = TrackDef {
    name: "Abyss Trench",
    blurb: "Off the edge of the shelf and down where things make their own light",
    course: "abyss",
    look: &HADAL,
    tune: Tune { bpm: 112., root: 50., minor: true, chords: [0., 8., 5., 7., 0., 3., 8., 7.], seed: 179, kick: &[0, 11], bass: &[0, 11], busy: true, lead: Lead::Bells, perc: Perc::None, mode: DORIAN, hook: &[(0, 6), (6, 4), (10, 5), (16, 3), (22, 4), (26, 1)], comp: Comp::Bows, beat: Drums::Break, low: Bassist::Sub, solo: Lead::Pulse, ..BASE_TUNE },
    gravity: 0.72,
    ..BASE
};
