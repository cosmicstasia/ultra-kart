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
    kerb: Kerb::Stripes(0x1F5FBF, 0xF7C948),
    rail: Rail::Wall(0xE6CA98, 0xD8B880, 0xF2DCAE),
    deck: 0xD2AE78,
    weather: Weather { rate: 40., vel: Vec3::new(5., 0.1, 1.5), stir: 1., size: 0.045, col: [0.95, 0.78, 0.5, 0.4], ..CALM },
    dust: [0.9, 0.72, 0.45],
    roll: Roll::Roam,
    ..look::BASE
};

pub const PHARAOH: TrackDef = TrackDef {
    name: "Pharaoh's Dunes",
    blurb: "Sandstorms, falling stones, and a flight round the great pyramid",
    widths: &[(2., 4., 11.), (6., 8., 8.1), (11.25, 13., 11.)],
    path: Path::Corners(1., &[
        (-233., 0., 68., 7.),
        (-207., 248., 50., 26.),
        (-53., 203., 42., 34.),
        (-81., 74., 32., 37.),
        (41., 78., 36., 40.),
        (94., 267., 46., 25.),
        (236., 174., 52., 11.),
        (201., 0., 62., 7.),
    ]),
    land: Land::Dunes(15.),
    look: &LOOK,
    place: pharaoh,
    tune: Tune { bpm: 128., root: 57., minor: true, chords: [0., 1., 0., 10., 0., 8., 1., 0.], seed: 151, kick: &[0, 3, 8, 11], bass: &[0, 3, 8, 11], lead: Lead::Flute, perc: Perc::Hands, mode: DUNES, hook: &[(0, 4), (3, 5), (4, 4), (6, 3), (8, 2), (11, 1), (12, 2), (16, 3), (19, 2), (20, 1), (24, 0)], comp: Comp::Bows, beat: Drums::Clave, low: Bassist::Sub, solo: Lead::Koto, ..BASE_TUNE },
    width: 9.5,
    ramps: &[kicker(0.6, 0.45), kicker(4.5, -0.4)],
    blocks: &[(2.3, 0.), (8.5, 0.)],
    movers: &[(2.6, 0.8, 0.8), (2.72, 0.8, 1.1), (12.5, 0.8, 0.9)],
    machines: &[machine(6.35, -0.5, Act::Stomp(3.4), 4., 0.), machine(6.65, 0.5, Act::Stomp(3.4), 4., 0.5), machine(12.75, 0., Act::Vent, 4., 0.)],
    zones: &[zone(14.2, 14.8, (-1., 1.), Does::Wind(9.)), zone(4.2, 4.42, (0.1, 1.), Does::Bog(0.6))],
    glides: &[(10.12, 11.3)],
    hoops: &[(10.421, 0.65, 0.0), (10.748, 0.18, 1.3), (11.035, -0.31, 2.0)],
    arches: &[0.5, 5.5, 8.05, 13.5],
    surf: &[(5.5, 9.5, 1), (14.1, 14.9, 2)],
    shortcut: Some((663., Route::Cache, Entry::Soft, "cat")),
    boxes: &[(171., Lineup::Split), (251., Lineup::Right), (393., Lineup::Left), (875., Lineup::Right), (1117., Lineup::Sweep), (1373., Lineup::Left)],
    pads: &[(171., 0.), (393., 0.51), (534., -0.51), (780., -0.26), (972., 0.55), (1276., -0.47)],
    ..BASE
};

fn pharaoh(x: &mut Ctx) {
    x.tunnel(&["arch"], (8.45, 9.55), 16., 1.25, Some([1., 0.63, 0.25]));
    x.arches("arch", 1.);
    // The great pyramid fills the first loop of the road
    x.landmarks(&["pyramid", "cat"], true, 2.2);
    x.landmarks(&["pyramid", "cat", "pyramid", "pyramid"], false, 2.8);
    x.row(&["column0", "obelisk", "column0", "column1"], (0., 0.95), 15., 0., 1.6, 1.);
    x.row(&["column0", "column1", "column0"], (5.6, 9.4), 12., 0., 1.4, 1.);
    x.row(&["cat"], (15., 16.), 60., 1., 4., 0.8);
    x.row(&["obelisk"], (15., 16.), 24., -1., 3., 1.);
    camels(x, 26);
    x.wild(&["palm0", "palm1"], 60, (4., 50.), (0.9, 1.3));
    x.wild(&["rock0", "rock1", "rock2"], 120, (1.8, 70.), (0.4, 2.6));
    x.wild(&["column1", "jars"], 40, (3., 60.), (0.8, 1.4));
    x.skyline(&["pyramid"], 7, (170., 330.), (2.2, 4.), 1.);
    x.balloons(5);
    x.grass(70, 12., 0.42, (0x8E7A3E, 0xDCC878), &[]);
}

fn camels(x: &mut Ctx, n: usize) {
    for (k, p) in x.spots(n, 4., 45., |_| true).into_iter().enumerate() {
        if x.fits(p, 1.8, 4.) {
            x.keep.push((p, 2.));
            let q = turned(x.rng.range(0., TAU));
            x.moving("camel", at(p), Motion::Swing { rest: q, axis: Vec3::Y, reach: 0.2, rate: 0.4, phase: k as f32 });
        }
    }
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
    kerb: Kerb::Stripes(0xD8362E, 0xF7C948),
    liquid: Some(Liquid { kind: Fluid::Water, deep: 0x14606E, shallow: 0x58C8B8 }),
    weather: CALM,
    ..LOOK
};

pub const OASIS: TrackDef = TrackDef {
    name: "Oasis Bazaar",
    blurb: "Tight market streets at dusk, where a wrong turn costs the pots",
    widths: &[(2., 3.5, 9.8), (6., 8., 7.4), (14.85, 16., 10.)],
    path: Path::Corners(1.06, &[
        (154., 0., 27., 6.),
        (154., 81., 24., 6.),
        (82., 81., 22., 7.),
        (82., 154., 23., 10.),
        (216., 143., 30., 14.),
        (240., 248., 41., 18.),
        (114., 262., 33., 19.),
        (21., 183., 26., 14.),
        (-71., 285., 35., 10.),
        (-128., 163., 29., 7.),
        (-206., 148., 32., 6.),
        (-206., 68., 23., 6.),
        (-124., 68., 21., 6.),
        (-124., 0., 24., 6.),
    ]),
    land: Land::Pools(2.),
    look: &DUSK,
    place: oasis,
    tune: Tune { bpm: 136., root: 59., minor: true, chords: [0., 1., 5., 0., 8., 10., 1., 0.], seed: 157, kick: &[0, 6, 8, 14], bass: &[0, 6, 8, 14], busy: true, lead: Lead::Koto, perc: Perc::Hands, mode: DUNES, hook: &[(0, 0), (2, 2), (4, 4), (6, 5), (8, 7), (10, 5), (12, 4), (16, 5), (18, 4), (20, 2), (22, 1), (24, 2)], comp: Comp::Strum, beat: Drums::Clave, low: Bassist::Slap, solo: Lead::Flute, ..BASE_TUNE },
    width: 8.,
    shoulder: 3.5,
    ramps: &[kicker(12.5, 0.4), kicker(28.4, -0.4)],
    blocks: &[(4.5, 0.), (8.4, 0.), (16.5, 0.), (20.5, 0.)],
    movers: &[(8.75, 0.75, 1.2), (18.5, 0.75, 1.), (0.6, 0.75, 1.1)],
    machines: &[machine(10.35, -0.4, Act::Spring, 1., 0.), machine(10.65, 0.4, Act::Spring, 1., 0.)],
    gaps: &[(14.45, 11.)],
    bridges: &[(14.35, 14.85, 7.)],
    arches: &[2.5, 11.5, 19.5, 27.5],
    surf: &[(3.5, 9.5, 1), (19.5, 21.5, 1)],
    paved: &[(21.5, 10.)],
    tide: (4., 4.),
    boxes: &[(155., Lineup::Left), (335., Lineup::Right), (474., Lineup::Sweep), (690., Lineup::Split), (939., Lineup::Left), (1183., Lineup::Right), (1329., Lineup::Sweep)],
    pads: &[(155., 0.47), (301., -0.49), (601., 0.45), (730., -0.14), (939., 0.53), (1183., -0.51), (1391., 0.49)],
    ..BASE
};

fn oasis(x: &mut Ctx) {
    sails(x, 3.85, 6, [0xDA3E31, 0xFFA41A, 0x009E9F]);
    x.arches("arch", 0.92);
    x.town(&["house0", "house1", "house2"], (21.6, 9.9), 3, 5.5, 1.2);
    x.row(&["stall0", "jars", "stall1", "stall2"], (22., 9.5), 9.5, 0., 0.9, 1.);
    x.strings((22., 9.8), 24., &[0xFFB040, 0xFF6A4A, 0x5AD0C0], 2.6);
    x.landmarks(&["cat", "pyramid"], false, 1.6);
    // Carpets fly over the market
    x.traffic("carpet", 5, 13., 13.5, 9., 1.3);
    x.traffic("carpet", 4, -11., -13.5, 11.5, 1.3);
    camels(x, 22);
    x.wild(&["palm0", "palm1"], 230, (2.6, 60.), (0.8, 1.35));
    x.wild(&["bush"], 110, (1.6, 40.), (0.6, 1.2));
    x.wild(&["rock0", "rock1", "jars"], 60, (2., 50.), (0.5, 1.4));
    x.grass(240, 14., 0.5, (0x4E7A34, 0xC4CC62), &[0xFF7A50, 0xFFFFFF]);
}
