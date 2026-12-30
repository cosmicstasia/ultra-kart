//! Blossom on a mountain pass, and a river town lit by lanterns.
use super::*;

pub const LOOK: Look = Look {
    packs: &["coast", "sakura"],
    air: &[(Air::Birds, 0.5), (Air::Stream, 0.3)],
    top: (0x4E9AE0, 0.95),
    horizon: (0xFFE2E6, 1.05),
    below: (0x8EA8A0, 0.6),
    sun: Vec3::new(0.6, 0.45, -0.4),
    cloud: (0xFFF6F6, 1.6),
    light: (10800., 0xFFEFDC),
    fog: 0xEED8DC,
    fog_sun: (0xFFF3E0, 0.45),
    fog_far: 760.,
    saturation: 1.1,
    land: [skin(DIRT, 0xA8875E, 0x8E704E, 5.), skin(MOSS, 0x9CC468, 0x74A850, 4.), skin(SLATE, 0x9A9AA6, 0x7A7C8A, 10.), skin(STONE, 0xBDB6B0, 0x9C9896, 4.).joint(1.)],
    grow: (0.5, 1.8, 0.95),
    way: [skin(STONE, 0xB6AEA8, 0x9A9490, 4.).joint(0.9), skin(PLANKS, 0xB0573E, 0x94442F, 3.4), skin(SLATE, 0x8E8E9A, 0x767884, 5.), skin(LEAVES, 0xF4B8CC, 0xE898B4, 4.)],
    blow: 0.85,
    paint: Paint::None,
    liquid: Some(Liquid { kind: Fluid::Water, deep: 0x1E5E72, shallow: 0x6FC8BE }),
    weather: PETALS,
    dust: [0.95, 0.7, 0.78],
    ..look::BASE
};

const PASS: Look = Look {
    env: 2300.,
    fill: (0xFFE6E6, 0.6),
    horizon: (0xDCEEFF, 1.05),
    top: (0x2F86E0, 1.),
    fog: 0xDCE6F2,
    fog_far: 1700.,
    saturation: 1.18,
    way: [skin(STONE, 0xB6AEA8, 0x9A9490, 4.).joint(0.9), skin(PLANKS, 0xB0573E, 0x94442F, 3.4), skin(DIRT, 0xB09468, 0x967C54, 5.), skin(SAND, 0xF6E6D2, 0xE8D2BA, 5.)],
    blow: 0.35,
    paint: Paint::None,
    ..LOOK
};

pub const BLOSSOM: TrackDef = TrackDef {
    name: "Blossom Pass",
    blurb: "Up through the cherry trees, then a long glide past the pagoda",
    course: "blossom",
    look: &PASS,
    place: blossom,
    tune: Tune { bpm: 132., root: 62., minor: true, chords: [0., 5., 3., 10., 0., 8., 10., 7.], seed: 139, kick: &[0, 10], bass: &[0, 6, 10], lead: Lead::Koto, perc: Perc::Wood, mode: SAKURA, hook: &[(0, 5), (4, 4), (6, 3), (8, 2), (14, 3), (16, 4), (20, 3), (22, 1), (24, 0)], comp: Comp::Bows, beat: Drums::Half, low: Bassist::Upright, solo: Lead::Flute, ..BASE_TUNE },
    ..BASE
};

fn blossom(x: &mut Ctx) {
    x.grass(360, 14., 0.4, (0x4A7A34, 0xA8CC62), &[0xFFB3CC, 0xFFFFFF]);
}

const LANTERNS: Look = Look {
    air: &[(Air::Crickets, 0.5), (Air::Stream, 0.3)],
    top: (0x0A1030, 1.),
    horizon: (0x53408A, 0.8),
    below: (0x141A38, 0.8),
    sun: Vec3::new(-0.4, 0.5, 0.6),
    disc: 0.997,
    sun_col: (0xFFF0D0, 0.9),
    cloud: (0x3A3468, 0.7),
    cover: 0.36,
    stars: 1.6,
    light: (4600., 0xBFC8FF),
    fog: 0x35306A,
    fog_sun: (0, 0.),
    fog_far: 620.,
    env: 4200.,
    exposure: 0.25,
    bloom: 0.24,
    land: [skin(DIRT, 0x8E7458, 0x725C48, 5.), skin(MOSS, 0x6A9A5E, 0x4C7E4E, 4.), skin(SLATE, 0x7A7C92, 0x5E6078, 10.), skin(STONE, 0x9A94A0, 0x7C7886, 4.).joint(1.)],
    way: [skin(STONE, 0x9A929C, 0x7E7886, 4.).joint(0.9), skin(PLANKS, 0x9A4A38, 0x7E3A2C, 3.4), skin(SLATE, 0x70728A, 0x5A5C74, 5.), skin(LEAVES, 0xD88AA8, 0xB86A8E, 4.)],
    gloss: (0.5, 0.),
    liquid: Some(Liquid { kind: Fluid::Water, deep: 0x0A2246, shallow: 0x2E6A8E }),
    weather: Weather { rate: 40., ..PETALS },
    ..LOOK
};

const CANALS: Look = Look {
    packs: &["coast", "sakura"],
    top: (0x0E1650, 1.),
    horizon: (0x5A4AA8, 0.85),
    cloud: (0x4A4488, 0.8),
    fog: 0x443E86,
    fog_far: 1200.,
    light: (5200., 0xC8D0FF),
    exposure: 0.38,
    fill: (0xFFC8A0, 0.3),
    land: [skin(DIRT, 0x8E7458, 0x725C48, 5.), skin(MOSS, 0x6A9A5E, 0x4C7E4E, 4.), skin(SLATE, 0x7A7C92, 0x5E6078, 10.), skin(PAVING, 0x9A94A8, 0x827C92, 5.)],
    way: [skin(PAVING, 0xA8A0AC, 0x8E8898, 5.), skin(PLANKS, 0xB0563E, 0x94442F, 3.4), skin(DIRT, 0xA08868, 0x846E54, 5.), skin(TILES, 0x4A7EC0, 0x3A68A8, 4.)],
    paint: Paint::None,
    ..LANTERNS
};

pub const LANTERN: TrackDef = TrackDef {
    name: "Lantern Night",
    blurb: "Through a paper koi, off the bell hill, and skimming home along the canal",
    course: "lantern",
    look: &CANALS,
    tune: Tune { bpm: 122., root: 57., minor: true, chords: [0., 8., 3., 10., 5., 8., 10., 7.], seed: 149, kick: &[0, 7, 10], bass: &[0, 7, 10], lead: Lead::Koto, perc: Perc::Hands, mode: SAKURA, hook: &[(0, 2), (2, 3), (4, 5), (8, 4), (10, 3), (12, 5), (16, 7), (20, 5), (22, 4), (24, 3), (26, 2)], comp: Comp::Pluck, beat: Drums::Break, low: Bassist::Slap, solo: Lead::Koto, busy: true, ..BASE_TUNE },
    ..BASE
};
