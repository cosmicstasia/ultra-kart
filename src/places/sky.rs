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
    kerb: Kerb::Stripes(0x3F6FD0, 0xF7C948),
    rail: Rail::Pipes(0xFFFDF6, 0xF2E6C0, 0xF7C948),
    deck: 0xE2DDD2,
    liquid: Some(Liquid { kind: Fluid::Cloud, deep: 0xB8D4F4, shallow: 0xFFFFFF }),
    dust: [0.95, 0.96, 1.],
    roll: Roll::Hover,
    ..look::BASE
};

pub const CLOUDTOP: TrackDef = TrackDef {
    name: "Cloudtop Citadel",
    blurb: "Two great glides between islands in the sky",
    widths: &[(2., 4., 11.), (6., 8., 8.), (10.75, 12.5, 11.)],
    path: Path::Corners(0.94, &[
        (162., 0., 59., 22.),
        (289., 75., 47., 30.),
        (216., 240., 64., 41.),
        (68., 240., 47., 51.),
        (18., 100., 36., 53.),
        (114., -165., 42., 44.),
        (-87., -191., 57., 34.),
        (-211., -99., 56., 24.),
        (-203., 0., 38., 22.),
    ]),
    land: Land::Void,
    look: &LOOK,
    place: cloudtop,
    tune: Tune { bpm: 142., root: 64., chords: [0., 7., 5., 9., 0., 7., 5., 7.], seed: 223, kick: &[0, 7, 8], bass: &[0, 4, 6, 8, 12, 14], lead: Lead::Flute, perc: Perc::Shaker, mode: LYDIAN, hook: &[(0, 4), (4, 7), (12, 8), (16, 9), (22, 7), (24, 6), (28, 4)], comp: Comp::Bows, beat: Drums::Pop, low: Bassist::Upright, solo: Lead::Flute, busy: true, ..BASE_TUNE },
    width: 9.5,
    shoulder: 0.,
    steep: 7.,
    ramps: &[kicker(4.5, 0.4), kicker(16.5, -0.4)],
    blocks: &[(6., 0.), (14.88, 0.)],
    movers: &[(6.5, 0.75, 1.), (12.5, 0.75, 1.1)],
    machines: &[machine(14.25, 0.4, Act::Spring, 1., 0.), machine(14.42, -0.4, Act::Spring, 1., 0.)],
    glides: &[(2.15, 3.12), (10.1, 10.8)],
    hoops: &[(2.519, -0.48, 1.2), (2.877, 0.27, 0.5), (10.276, 0.55, -0.4), (10.447, 0.58, 1.3), (10.658, -0.51, 0.8)],
    arches: &[1.5, 5.5, 9.4, 13.5, 17.4],
    surf: &[(5.5, 9.5, 1), (13.5, 15.5, 1)],
    boxes: &[(113., Lineup::Sweep), (245., Lineup::Right), (457., Lineup::Left), (644., Lineup::Split), (830., Lineup::Left), (1009., Lineup::Right), (1294., Lineup::Sweep)],
    pads: &[(169., -0.24), (311., 0.54), (457., 0.48), (719., 0.38), (1009., -0.55), (1140., 0.43), (1420., -0.52)],
    ..BASE
};

/// Floating islands beside and beneath the road, and clouds all round.
fn heavens(x: &mut Ctx, clouds: [&str; 2]) {
    x.hang(&["isle2", "isle0", "isle1", "isle0"], 90, (3., 80.), (-26., 3.), (1., 2.4));
    x.hang(&clouds, 120, (10., 150.), (-24., 26.), (1.4, 5.));
}

fn cloudtop(x: &mut Ctx) {
    x.tunnel(&["arch"], (6.6, 8.25), 19., 1.2, None);
    x.arches("arch", 1.);
    let t = x.t;
    // The citadel stands in the middle of the lap on an island of its own
    if let Some(&(p, r)) = x.clearings(1, true).first() {
        let y = t.pos[t.nearest(p.x, p.z).1].y;
        let k = (r / 9.).min(2.4);
        let q = x.facing(p);
        x.place("isle2", at(p.with_y(y - 3.)).with_scale(Vec3::new(k * 1.35, k * 1.6, k * 1.35)));
        x.place("citadel", at(p.with_y(y - 3.)).with_rotation(q).with_scale(Vec3::splat(k * 0.85)));
        x.keep.push((p, 12. * k));
    }
    x.street("column", (0., 18.), 27., None);
    heavens(x, ["cloud0", "cloud0"]);
    x.moving("skyship", Transform::from_scale(Vec3::splat(1.7)), Motion::Fly { s: 0., rate: 9., lat: 24., y: 11. });
    x.moving("skyship", Transform::from_scale(Vec3::splat(1.4)), Motion::Fly { s: 600., rate: -7., lat: -24., y: 7. });
    for k in 0..10 {
        let f = t.frame(k as f32 / 10. * t.len);
        x.flock("bird", 5, f.pos + Vec3::Y * 9., 9., (9., 20.), 1.3);
    }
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
    kerb: Kerb::Glow([0.4, 2.4, 5.], [4.5, 3.4, 0.4]),
    liquid: Some(Liquid { kind: Fluid::Cloud, deep: 0x3E4C6C, shallow: 0x93A2C0 }),
    weather: RAIN,
    ..LOOK
};

pub const THUNDER: TrackDef = TrackDef {
    name: "Thunderhead",
    hover: &[(102., 376., 0.73)],
    blurb: "Lightning strikes twice here. Watch the rings, mind the wind",
    widths: &[(2., 3.9, 10.6), (4., 5., 7.8), (6.6, 8.2, 10.7)],
    path: Path::Corners(1.12, &[
        (-166., 0., 54., 20.),
        (-216., 158., 42., 32.),
        (-82., 145., 33., 43.),
        (-82., -141., 51., 48.),
        (127., -166., 65., 38.),
        (246., -82., 45., 22.),
        (139., 0., 35., 20.),
    ]),
    land: Land::Void,
    look: &STORM,
    place: thunder,
    tune: Tune { bpm: 156., root: 52., minor: true, chords: [0., 8., 10., 7., 0., 3., 8., 7.], seed: 227, kick: FOUR, bass: &[0, 2, 3, 6, 8, 10, 11, 14], lead: Lead::Organ, perc: Perc::Hands, mode: MINOR, hook: &[(0, 0), (2, 4), (4, 7), (8, 6), (10, 7), (12, 8), (16, 9), (20, 7), (22, 6), (24, 4)], comp: Comp::Bows, beat: Drums::Break, solo: Lead::Brass, busy: true, ..BASE_TUNE },
    width: 9.,
    shoulder: 0.,
    steep: 8.,
    open: &[(4.3, 4.7), (10.35, 10.65)],
    ramps: &[kicker(12.4, -0.4)],
    movers: &[(2.4, 0.75, 1.2), (10.2, 0.75, 1.2)],
    blocks: &[(8.75, 0.)],
    machines: &[
        machine(0.4, -0.45, Act::Bolt, 4.4, 0.),
        machine(0.55, 0.45, Act::Bolt, 4.4, 0.5),
        machine(2.65, 0., Act::Bolt, 4.4, 0.25),
        machine(8.6, 0.4, Act::Bolt, 4., 0.),
        machine(10.8, -0.4, Act::Bolt, 4., 0.5),
        machine(12.6, 0.4, Act::Bolt, 4., 0.),
        machine(12.75, -0.4, Act::Bolt, 4., 0.5),
    ],
    zones: &[zone(4.15, 4.85, (-1., 1.), Does::Wind(8.)), zone(10.15, 10.7, (-1., 1.), Does::Wind(-8.))],
    glides: &[(6.1, 6.62)],
    hoops: &[(6.229, -0.6, 1.4), (6.339, -0.17, 0.0), (6.449, 0.52, -0.5), (6.555, 0.12, 0.7)],
    arches: &[1.6, 5.5, 9.5, 13.4],
    surf: &[(4., 5., 2), (9.5, 11.5, 1)],
    shortcut: Some((729., Route::Dash, Entry::Gust, "rod")),
    boxes: &[(162., Lineup::Left), (328., Lineup::Right), (559., Lineup::Sweep), (838., Lineup::Left), (978., Lineup::Split), (1158., Lineup::Right)],
    pads: &[(162., 0.46), (328., -0.49), (472., 0.), (838., 0.51), (978., 0.), (1314., -0.44)],
    ..BASE
};

fn thunder(x: &mut Ctx) {
    conduit(x, 2.25, 7, [0x88C4FF, 0xFFC744]);
    x.arches("arch", 1.);
    x.street("rod", (0., 14.), 46., Some(([0.55, 0.75, 1.], 2_600_000.)));
    heavens(x, ["cloud1", "cloud1"]);
    x.moving("skyship", Transform::from_scale(Vec3::splat(1.8)), Motion::Fly { s: 200., rate: 12., lat: 25., y: 9. });
}
