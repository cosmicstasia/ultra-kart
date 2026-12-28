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
    kerb: Kerb::Stripes(0xD8362E, 0xF7F0E6),
    rail: Rail::Pipes(0xD8362E, 0xC82E28, 0x23202A),
    deck: 0x8E3A2E,
    liquid: Some(Liquid { kind: Fluid::Water, deep: 0x1E5E72, shallow: 0x6FC8BE }),
    weather: PETALS,
    dust: [0.95, 0.7, 0.78],
    ..look::BASE
};

pub const BLOSSOM: TrackDef = TrackDef {
    name: "Blossom Pass",
    blurb: "Up through the cherry trees, then a long glide past the pagoda",
    path: Path::Corners(1.06, &[
        (155., 0., 50., 9.),
        (235., 85., 42., 13.),
        (150., 162., 32., 18.),
        (232., 242., 38., 23.),
        (120., 325., 48., 28.),
        (0., 252., 38., 30.),
        (-62., 335., 38., 25.),
        (-185., 285., 46., 18.),
        (-150., 165., 40., 13.),
        (-242., 82., 45., 9.),
        (-172., 0., 45., 8.),
    ]),
    land: Land::Ridges(62.),
    look: &LOOK,
    place: blossom,
    tune: Tune { bpm: 132., root: 62., minor: true, chords: [0., 5., 3., 10., 0., 8., 10., 7.], seed: 139, kick: &[0, 10], bass: &[0, 6, 10], lead: Lead::Koto, perc: Perc::Wood, mode: SAKURA, hook: &[(0, 5), (4, 4), (6, 3), (8, 2), (14, 3), (16, 4), (20, 3), (22, 1), (24, 0)], comp: Comp::Bows, beat: Drums::Half, low: Bassist::Upright, solo: Lead::Flute, ..BASE_TUNE },
    width: 8.5,
    ramps: &[kicker(6.5, -0.4), kicker(18.5, 0.45)],
    blocks: &[(2.5, 0.), (16.5, 0.)],
    movers: &[(4.4, 0.8, 1.), (4.7, 0.8, 1.2), (14.5, 0.8, 1.1)],
    glides: &[(11.75, 13.3)],
    arches: &[0.5, 3.9, 9.5, 15.5, 20.5],
    surf: &[(9.9, 11.8, 1), (16., 18., 2)],
    tide: (3.5, 3.5),
    ..BASE
};

fn blossom(x: &mut Ctx) {
    x.arches("arch", 1.);
    x.landmarks(&["pagoda", "teahouse"], true, 1.7);
    x.landmarks(&["pagoda", "teahouse", "teahouse"], false, 2.);
    x.row(&["cherry0", "cherry1"], (20.2, 2.5), 13., 0., 2.5, 1.15);
    x.street("toro", (20., 5.), 18., None);
    x.row(&["teahouse"], (21., 22.), 40., -1., 6., 1.1);
    x.row(&["bamboo"], (5.5, 9.5), 6., 0., 1.4, 1.);
    garden(x);
}

fn garden(x: &mut Ctx) {
    x.wild(&["cherry0", "cherry1"], 260, (4., 85.), (0.9, 1.7));
    x.wild(&["bamboo"], 90, (3., 40.), (0.8, 1.3));
    x.wild(&["bush"], 120, (1.6, 30.), (0.6, 1.3));
    x.wild(&["rock0", "rock1", "rock2"], 110, (1.8, 60.), (0.5, 2.6));
    x.wild(&["toro"], 40, (2., 16.), (0.9, 1.2));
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

pub const LANTERN: TrackDef = TrackDef {
    name: "Lantern Night",
    blurb: "Festival streets, great bells that fall, and a sky full of lights",
    path: Path::Corners(1., &[
        (-185., 0., 34., 6.),
        (-185., 95., 28., 6.),
        (-72., 112., 30., 8.),
        (-100., 212., 35., 13.),
        (-215., 252., 40., 18.),
        (-132., 345., 45., 21.),
        (32., 315., 45., 15.),
        (42., 192., 35., 9.),
        (155., 212., 40., 7.),
        (205., 112., 38., 6.),
        (205., 0., 38., 6.),
    ]),
    land: Land::Pools(1.6),
    look: &LANTERNS,
    place: lantern,
    tune: Tune { bpm: 122., root: 57., minor: true, chords: [0., 8., 3., 10., 5., 8., 10., 7.], seed: 149, kick: &[0, 7, 10], bass: &[0, 7, 10], lead: Lead::Koto, perc: Perc::Hands, mode: SAKURA, hook: &[(0, 2), (2, 3), (4, 5), (8, 4), (10, 3), (12, 5), (16, 7), (20, 5), (22, 4), (24, 3), (26, 2)], comp: Comp::Pluck, beat: Drums::Break, low: Bassist::Slap, solo: Lead::Koto, busy: true, ..BASE_TUNE },
    ramps: &[kicker(20.5, 0.4)],
    blocks: &[(2.5, 0.), (16.6, 0.)],
    movers: &[(6.5, 0.8, 1.1), (18.4, 0.8, 1.2)],
    machines: &[machine(4.4, -0.5, Act::Stomp(3.2), 4., 0.), machine(4.62, 0.5, Act::Stomp(3.2), 4., 0.5), machine(14.35, 0.5, Act::Stomp(3.2), 4.4, 0.25), machine(14.65, -0.5, Act::Stomp(3.2), 4.4, 0.75)],
    glides: &[(11.25, 12.45)],
    bridges: &[(18.1, 18.8, 6.)],
    arches: &[0.5, 9.5, 21.5],
    surf: &[(18., 18.9, 1), (7.5, 9.5, 2)],
    paved: &[(19.6, 5.1)],
    tide: (3.6, 3.6),
    ..BASE
};

fn lantern(x: &mut Ctx) {
    x.arches("arch", 1.);
    x.landmarks(&["pagoda"], true, 1.6);
    x.landmarks(&["pagoda", "pagoda"], false, 2.);
    x.town(&["teahouse"], (19.7, 5.), 2, 5., 1.05);
    x.street("toro", (0., 22.), 24., Some(([1., 0.55, 0.24], 1_900_000.)));
    x.strings((19.8, 5.), 26., &[0xFF5A3A, 0xFFB040, 0xFF7A50], 3.2);
    // Paper lanterns let go over the river
    x.hang(&["skylantern"], 130, (0., 60.), (5., 45.), (0.8, 1.7));
    for (k, name) in ["footbridge", "footbridge", "footbridge"].into_iter().enumerate() {
        let level = x.level();
        if let Some(&p) = x.spots(1, 12., 40., |p| p.y < level - 1.).first() {
            x.place(name, at(p.with_y(level + 0.2)).with_rotation(turned(k as f32 * 1.1)).with_scale(Vec3::splat(1.6)));
        }
    }
    garden(x);
}
