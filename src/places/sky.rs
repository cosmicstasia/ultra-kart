//! Old marble on floating islands, in fair weather and in foul.
use super::*;

pub const LOOK: Look = Look {
    packs: &["sky"],
    air: &[(Air::Wind, 0.5), (Air::Birds, 0.2)],
    top: (0x2E7FE0, 1.),
    horizon: (0xCDEBFF, 1.1),
    below: (0xF4F8FF, 1.),
    cover: 0.5,
    fog: 0xD2ECFF,
    fog_far: 1300.,
    env: 1150.,
    exposure: 0.05,
    land: [skin(TILES, 0xF2EFE6, 0xDAD8D4, 4.).joint(0.6), skin(GRASS, 0x86C948, 0x55A83E, 4.), skin(ROCK, 0xD8CDBA, 0xB0A698, 11.), skin(TILES, 0xF2EFE6, 0xDAD8D4, 4.)],
    way: [skin(TILES, 0xEDE8DC, 0xCFCCC8, 4.).joint(0.8), skin(TILES, 0x7EB4E8, 0xF0F4FA, 4.).joint(0.6), skin(GRASS, 0x86C948, 0x55A83E, 4.), skin(TILES, 0xEDE8DC, 0xCFCCC8, 4.)],
    blow: 0.,
    gloss: (0.7, 0.),
    paint: Paint::Lines(0xF7C948, 0xF7C948),
    liquid: Some(Liquid { kind: Fluid::Cloud, deep: 0xB8D4F4, shallow: 0xFFFFFF }),
    dust: [0.95, 0.96, 1.],
    roll: Roll::Hover,
    ..look::BASE
};

const CITADEL: Look = Look {
    fog_far: 3000.,
    top: (0x1F74E8, 1.1),
    horizon: (0xA8DAFF, 1.1),
    fog: 0xB4DCFF,
    cover: 0.36,
    way: [skin(TILES, 0xEDE4D2, 0xD8CDBC, 4.).joint(0.8), skin(TILES, 0xA4C4EE, 0xBCD4F2, 4.).joint(0.6), skin(GRASS, 0x86C948, 0x55A83E, 4.), skin(TILES, 0xEDE4D2, 0xD8CDBC, 4.)],
    land: [skin(TILES, 0xF2EFE6, 0xDAD8D4, 4.).joint(0.6), skin(GRASS, 0x86C948, 0x55A83E, 4.), skin(ROCK, 0xE0D2BC, 0xB8A898, 13.), skin(TILES, 0xF2EFE6, 0xDAD8D4, 4.)],
    paint: Paint::None,
    ..LOOK
};

pub const CLOUDTOP: TrackDef = TrackDef {
    name: "Cloudtop Citadel",
    blurb: "Two great glides between islands in the sky",
    course: "cloudtop",
    crowd: false,
    look: &CITADEL,
    place: cloudtop,
    tune: Tune { bpm: 142., root: 64., chords: [0., 7., 5., 9., 0., 7., 5., 7.], seed: 223, kick: &[0, 7, 8], bass: &[0, 4, 6, 8, 12, 14], lead: Lead::Flute, perc: Perc::Shaker, mode: LYDIAN, hook: &[(0, 4), (4, 7), (12, 8), (16, 9), (22, 7), (24, 6), (28, 4)], comp: Comp::Bows, beat: Drums::Pop, low: Bassist::Upright, solo: Lead::Flute, busy: true, ..BASE_TUNE },
    ..BASE
};

fn cloudtop(x: &mut Ctx) {
    x.balloons(9);
}

const STORM: Look = Look {
    air: &[(Air::Rain, 0.7), (Air::Wind, 0.5)],
    top: (0x1E2844, 0.8),
    horizon: (0x6A7E9E, 0.75),
    below: (0x3A4866, 0.8),
    sun: Vec3::new(0.4, 0.6, 0.4),
    disc: 0.997,
    sun_col: (0xD8E4FF, 0.6),
    cloud: (0x7282A4, 0.8),
    cover: 0.78,
    light: (6200., 0xD0DCFF),
    fog: 0x56688C,
    fog_sun: (0xC8D8FF, 0.2),
    fog_far: 520.,
    env: 1900.,
    saturation: 1.,
    exposure: 0.2,
    bloom: 0.22,
    way: [skin(TILES, 0x9AA0B4, 0x7E849A, 4.).joint(0.8), skin(TILES, 0x5E7EB0, 0xA8B4CC, 4.).joint(0.6), skin(METAL, 0x8E98AE, 0x747E94, 4.), skin(TILES, 0x9AA0B4, 0x7E849A, 4.)],
    gloss: (0.3, 0.1),
    liquid: Some(Liquid { kind: Fluid::Cloud, deep: 0x3E4C6C, shallow: 0x93A2C0 }),
    weather: RAIN,
    ..LOOK
};

const TEMPEST: Look = Look {
    top: (0x1C2C66, 1.0), horizon: (0x8AB0D8, 0.85), below: (0x4A5A8A, 0.8), fog: 0x7088B4, fog_far: 1500., exposure: 0.4, saturation: 1.15, cover: 0.62, light: (7600., 0xE4ECFF), liquid: Some(Liquid { kind: Fluid::Cloud, deep: 0x44528A, shallow: 0xA8B8E0 }), way: [skin(METAL, 0x6E7E9E, 0x586888, 4.), skin(TILES, 0x4A6AB0, 0x3E5A98, 4.).joint(0.7), skin(PLANKS, 0xB87A4C, 0x9A623A, 3.6), skin(METAL, 0x6E7E9E, 0x586888, 4.)],
    paint: Paint::None,
    ..STORM
};

pub const THUNDER: TrackDef = TrackDef {
    name: "Thunderhead",
    blurb: "Around the tornado and over the thunder giant's drums",
    course: "thunderhead",
    crowd: false,
    look: &TEMPEST,
    tune: Tune { bpm: 156., root: 52., minor: true, chords: [0., 8., 10., 7., 0., 3., 8., 7.], seed: 227, kick: FOUR, bass: &[0, 2, 3, 6, 8, 10, 11, 14], lead: Lead::Organ, perc: Perc::Hands, mode: MINOR, hook: &[(0, 0), (2, 4), (4, 7), (8, 6), (10, 7), (12, 8), (16, 9), (20, 7), (22, 6), (24, 4)], comp: Comp::Bows, beat: Drums::Break, solo: Lead::Brass, busy: true, ..BASE_TUNE },
    ..BASE
};
