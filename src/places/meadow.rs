//! Farm country: mills, barns and animals, in summer and at harvest time.
use super::*;

pub const LOOK: Look = Look {
    packs: &["coast", "meadow"],
    air: &[(Air::Birds, 0.6)],
    land: [skin(DIRT, 0xA87E4E, 0x8E6A40, 5.), skin(GRASS, 0x86C948, 0x55A83E, 4.), skin(ROCK, 0xC9BBA0, 0xA09884, 11.), skin(STONE, 0xB8AE9C, 0x9A948A, 4.).joint(1.)],
    grow: (-50., -49., 0.95),
    way: [skin(ASPHALT, 0x74736F, 0x65645F, 3.), skin(PLANKS, 0xB98A58, 0x9A7048, 3.4), skin(DIRT, 0xB88C5A, 0x9E754A, 5.), skin(DIRT, 0xA87E4E, 0x8E6A40, 5.)],
    cover: 0.5,
    roll: Roll::Roam,
    ..look::BASE
};

const SUMMER: Look = Look {
    env: 2300.,
    fog_far: 1700.,
    saturation: 1.18,
    fill: (0xFFF0D0, 0.6),
    liquid: Some(Liquid { kind: Fluid::Water, deep: 0x1F6F8E, shallow: 0x6FD0D0 }),
    land: [skin(DIRT, 0xA87E4E, 0x8E6A40, 5.), skin(GRASS, 0x86C948, 0x55A83E, 4.), skin(ROCK, 0xC9BBA0, 0xA09884, 11.), skin(GRASS, 0xF2CF5A, 0xD9A83C, 4.)],
    way: [skin(ASPHALT, 0x74736F, 0x65645F, 3.), skin(PLANKS, 0xB98A58, 0x9A7048, 3.4), skin(DIRT, 0xB88C5A, 0x9E754A, 5.), skin(GRASS, 0xA2CC58, 0x86B648, 4.)],
    paint: Paint::None,
    ..LOOK
};

pub const WINDMILL: TrackDef = TrackDef {
    name: "Windmill Meadows",
    blurb: "Wide, sunny lanes, a covered bridge, and cows with right of way",
    course: "windmill",
    look: &SUMMER,
    place: windmill,
    tune: Tune { bpm: 138., root: 62., chords: [0., 5., 7., 0., 9., 5., 7., 7.], seed: 101, kick: &[0, 8], bass: &[0, 4, 8, 12], lead: Lead::Flute, perc: Perc::Wood, mode: PENTA, hook: &[(0, 2), (2, 3), (4, 5), (8, 4), (12, 3), (16, 5), (18, 6), (20, 7), (24, 5)], comp: Comp::Strum, beat: Drums::Pop, low: Bassist::Upright, solo: Lead::Twang, swing: 0.25, busy: true, ..BASE_TUNE },
    mover_model: ("cow", 0.78),
    ..BASE
};

fn windmill(x: &mut Ctx) {
    x.balloons(9);
    x.grass(480, 16., 0.46, (0x3F8A2C, 0xB4E05C), &[0xFFFFFF, 0xFFD23F, 0xFF6F91, 0xB98CFF]);
}

const AUTUMN: Look = Look {
    top: (0x2A6CC8, 0.95),
    horizon: (0xCFE2F0, 1.),
    sun: Vec3::new(-0.75, 0.32, 0.35),
    disc: 0.9988,
    sun_col: (0xFFD08A, 1.25),
    cloud: (0xFFF2E6, 1.6),
    light: (10800., 0xFFE0B8),
    fog: 0xCADAE4,
    fog_sun: (0xFFDFA6, 0.55),
    fog_far: 800.,
    saturation: 1.08,
    land: [skin(DIRT, 0x9A6E42, 0x7E5836, 5.), skin(GRASS, 0xC8B04A, 0x8E9A3A, 4.), skin(ROCK, 0xB8A68C, 0x90846E, 11.), skin(STONE, 0xB8AE9C, 0x9A948A, 4.).joint(1.)],
    way: [skin(DIRT, 0x9A7C5E, 0x7E6650, 5.), skin(PLANKS, 0xA87848, 0x8A6040, 3.4), skin(ASPHALT, 0x74706A, 0x65605A, 3.), skin(LEAVES, 0xD9A050, 0xB06A34, 4.)],
    paint: Paint::None,
    weather: Weather { rate: 34., vel: Vec3::new(1.4, -0.9, 0.4), stir: 1.6, size: 0.09, col: [0.9, 0.42, 0.1, 0.95], life: 3.4, ..CALM },
    ..LOOK
};

const GATHER: Look = Look {
    liquid: Some(Liquid { kind: Fluid::Water, deep: 0x2A5F6E, shallow: 0x7FC0B8 }), env: 1300., fog_far: 2600., saturation: 1.2, top: (0x1E62C8, 1.), light: (10200., 0xFFD9A4), land: [skin(DIRT, 0x9A6E42, 0x86603A, 5.), skin(GRASS, 0xC4B848, 0xA8A440, 4.), skin(ROCK, 0xB8A68C, 0x90846E, 11.), skin(LEAVES, 0xDCA248, 0xC07A38, 4.)], way: [skin(DIRT, 0xAE8660, 0x9C7654, 5.), skin(PLANKS, 0xB08050, 0x926844, 3.4), skin(STONE, 0xC8B496, 0xAE9C82, 3.).joint(0.6), skin(DIRT, 0x9C7050, 0x8A6246, 5.)],
    paint: Paint::None,
    ..AUTUMN
};

pub const HARVEST: TrackDef = TrackDef {
    name: "Harvest Hollow",
    blurb: "Runaway tractors, muddy fields, and a leap over the mill stream",
    course: "harvest",
    look: &GATHER,
    place: harvest,
    tune: Tune { bpm: 128., root: 57., chords: [0., 5., 0., 7., 9., 5., 7., 0.], seed: 113, kick: &[0, 6, 8], bass: &[0, 3, 8, 11], lead: Lead::Twang, perc: Perc::Hands, mode: MIXO, hook: &[(0, 4), (3, 4), (4, 5), (8, 4), (11, 2), (12, 0), (16, 3), (19, 3), (20, 4), (24, 2)], comp: Comp::Skank, beat: Drums::Train, low: Bassist::Upright, solo: Lead::Organ, swing: 0.33, busy: true, ..BASE_TUNE },
    ..BASE
};

fn harvest(x: &mut Ctx) {
    x.balloons(6);
    x.grass(420, 15., 0.5, (0x9A8428, 0xE8C860), &[0xD8481E, 0xF7A928]);
}
