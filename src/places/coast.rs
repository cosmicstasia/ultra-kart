//! Moonlit Marina: lamplit quays and a drawbridge.
use super::*;

pub const LOOK: Look = Look {
    packs: &["coast"],
    air: &[(Air::Waves, 0.7), (Air::Birds, 0.25)],
    land: [skin(SAND, 0xEBCD90, 0xDDB678, 5.), skin(GRASS, 0x79BF45, 0x3F9A3E, 4.), skin(ROCK, 0xD0BA9A, 0xA39A88, 11.), skin(STONE, 0xA9A196, 0x8E8A88, 4.).joint(1.)],
    grow: (2.65, 4.35, 1.),
    way: [skin(ASPHALT, 0x666B78, 0x585C6A, 3.), skin(PLANKS, 0xC79A68, 0xAE8258, 3.4), skin(STONE, 0x9C9890, 0x86868C, 4.).joint(1.), skin(SAND, 0xEBCD90, 0xDDB678, 5.)],
    blow: 0.92,
    liquid: Some(Liquid { kind: Fluid::Water, deep: 0x0B4F80, shallow: 0x35D0C2 }),
    dust: [0.75, 0.66, 0.45],
    roll: Roll::Scuttle,
    ..look::BASE
};

const NIGHT: Look = Look {
    air: &[(Air::Waves, 0.6), (Air::Crickets, 0.4)],
    top: (0x0C1438, 1.),
    horizon: (0x6A4A9A, 0.85),
    below: (0x142244, 0.8),
    sun: Vec3::new(0.5, 0.34, -0.62),
    disc: 0.9965,
    sun_col: (0xFFF2D0, 1.1),
    cloud: (0x4A3E78, 0.7),
    cover: 0.42,
    stars: 1.8,
    light: (5200., 0xC4CCFF),
    fog: 0x3E3A78,
    fog_sun: (0xE0D0FF, 0.2),
    fog_far: 700.,
    env: 4000.,
    exposure: 0.25,
    bloom: 0.24,
    gloss: (0.6, 0.),
    liquid: Some(Liquid { kind: Fluid::Water, deep: 0x0A1E4E, shallow: 0x2E7EA8 }),
    weather: Weather { rate: 12., ..FIREFLIES },
    ..LOOK
};

const HARBOR: Look = Look {
    env: 4600.,
    fill: (0xC8B4FF, 0.4),
    fog_far: 1300.,
    land: [skin(SAND, 0xCDB488, 0xB89C70, 5.), skin(GRASS, 0x6FB05A, 0x43864A, 4.), skin(ROCK, 0xB0A8A4, 0x8C8690, 11.), skin(PAVING, 0xC8BCB4, 0xA89C9A, 4.)],
    way: [skin(ASPHALT, 0x6A6C7C, 0x5A5C6C, 3.), skin(PLANKS, 0xB88A5C, 0x966C46, 3.4), skin(PAVING, 0xD8C4B4, 0xB8A498, 4.), skin(SAND, 0xCDB488, 0xB89C70, 5.)],
    blow: 0.,
    paint: Paint::None,
    ..NIGHT
};

pub const MARINA: TrackDef = TrackDef {
    name: "Moonlit Marina",
    blurb: "Race round the harbor by lamplight and jump the open drawbridge",
    course: "marina",
    look: &HARBOR,
    place: marina,
    tune: Tune { bpm: 124., root: 62., chords: [0., 9., 5., 7., 4., 9., 2., 7.], seed: 107, kick: &[0, 8, 10], bass: &[0, 6, 8, 14], lead: Lead::MusicBox, perc: Perc::Shaker, hook: &[(0, 7), (4, 6), (6, 4), (10, 5), (16, 4), (20, 2), (24, 3), (28, 4)], comp: Comp::Pluck, beat: Drums::Clave, low: Bassist::Upright, solo: Lead::Bells, swing: 0.2, ..BASE_TUNE },
    ..BASE
};

fn marina(x: &mut Ctx) {
    x.leapers("dolphin", 4, 0.6, -1., 40., 1.);
    x.balloons(5);
}
