//! Fire under the road: a ring round the crater, and a rift full of lava.
use super::*;

pub const LOOK: Look = Look {
    packs: &["volcano"],
    air: &[(Air::Lava, 0.7)],
    top: (0x2A1420, 0.9),
    horizon: (0xE8703A, 0.85),
    below: (0x3A120C, 0.8),
    sun: Vec3::new(-0.55, 0.34, -0.5),
    disc: 0.998,
    sun_col: (0xFF9A50, 1.2),
    cloud: (0x7A3228, 0.8),
    cover: 0.66,
    light: (7400., 0xFFDCC0),
    fog: 0x6E4038,
    fog_sun: (0xFF8A40, 0.5),
    fog_far: 640.,
    env: 2000.,
    saturation: 1.08,
    exposure: 0.2,
    bloom: 0.24,
    land: [skin(DIRT, 0x4E4248, 0x3A3036, 6.), skin(SLATE, 0x5A5660, 0x3E3C46, 7.), skin(ROCK, 0x4A4048, 0x342C34, 12.), skin(SLATE, 0x5E545C, 0x463E46, 5.).joint(1.)],
    grow: (-50., -49., 0.3),
    way: [skin(SLATE, 0x74707A, 0x5A5660, 5.).joint(0.8), skin(METAL, 0x6E5E5A, 0x564A48, 3.), skin(LAVA, 0x4A4046, 0xFF5A14, 6.).glow(1.5), skin(DIRT, 0x4E4248, 0x3A3036, 5.)],
    blow: 0.7,
    paint: Paint::Lines(0xE8A050, 0xE8A050),
    kerb: Kerb::Stripes(0xE8502A, 0x2E2830),
    rail: Rail::Wall(0x4E444C, 0x423A42, 0x6A5E66),
    deck: 0x3E363E,
    liquid: Some(Liquid { kind: Fluid::Lava, deep: 0xC82A08, shallow: 0xFFB030 }),
    weather: EMBERS,
    dust: [0.35, 0.28, 0.28],
    ..look::BASE
};

pub const CALDERA: TrackDef = TrackDef {
    name: "Cinder Caldera",
    blurb: "Circle the crater between fire jets and fresh lava",
    path: Path::Corners(1.12, &[
        (89., -154., 100., 9.),
        (172., -46., 100., 10.),
        (154., 89., 100., 13.),
        (57., 176., 52., 18.),
        (-27., 109., 38., 21.),
        (-137., 124., 52., 18.),
        (-178., -6., 100., 12.),
        (-110., -140., 100., 9.),
    ]),
    land: Land::Hills(26., 60.),
    look: &LOOK,
    place: caldera,
    tune: Tune { bpm: 150., root: 52., minor: true, chords: [0., 0., 8., 10., 0., 0., 3., 1.], seed: 193, kick: FOUR, bass: &[0, 2, 3, 6, 8, 10, 11, 14], lead: Lead::Brass, perc: Perc::Hands, mode: DUNES, hook: &[(0, 0), (4, 1), (6, 2), (8, 4), (12, 3), (16, 2), (20, 4), (22, 5), (24, 7)], comp: Comp::Stab, beat: Drums::Break, low: Bassist::Slap, solo: Lead::Saws, ..BASE_TUNE },
    width: 9.,
    tide: (5., 5.),
    ramps: &[kicker(14.5, -0.4)],
    blocks: &[(8.5, 0.), (13.4, 0.)],
    movers: &[(6.4, 0.8, 1.1), (6.7, 0.8, 1.3), (12.5, 0.8, 1.2)],
    machines: &[machine(0.3, 0.45, Act::Flame, 3.4, 0.), machine(0.55, -0.45, Act::Flame, 3.4, 0.5), machine(2.5, 0., Act::Vent, 4., 0.), machine(10.4, -0.45, Act::Flame, 3.4, 0.), machine(10.7, 0.45, Act::Flame, 3.4, 0.5)],
    glides: &[(4.05, 5.2)],
    arches: &[1.5, 3.6, 9.5, 13.5],
    surf: &[(7.5, 11.5, 2)],
    ..BASE
};

fn caldera(x: &mut Ctx) {
    x.arches("arch", 1.);
    // The road runs right round the crater
    let mid = x.t.pos.iter().sum::<Vec3>() / x.t.n as f32;
    if let Some(&(p, r)) = x.clearings(1, true).first() {
        x.keep.push((p, r));
        x.place("volcano", at(p.with_y(mid.y - 9.)).with_rotation(turned(1.)).with_scale(Vec3::splat(r / 52.)));
    }
    x.landmarks(&["skull", "forge"], true, 2.2);
    x.landmarks(&["forge", "skull", "forge"], false, 2.2);
    x.street("brazier", (0., 16.), 30., Some(([1., 0.42, 0.12], 2_000_000.)));
    cinders(x);
}

fn cinders(x: &mut Ctx) {
    x.wild(&["basalt0", "basalt1"], 150, (4., 85.), (0.7, 2.));
    x.wild(&["obsidian0", "obsidian1"], 110, (2.4, 50.), (0.7, 1.7));
    x.wild(&["rock0", "rock1", "rock2"], 170, (1.8, 70.), (0.5, 3.));
    x.wild(&["skull"], 7, (12., 60.), (0.7, 1.5));
}

const RIFT: Look = Look {
    top: (0x120C22, 0.9),
    horizon: (0x8E2A3A, 0.85),
    below: (0x2A0C14, 0.8),
    sun: Vec3::new(0.5, 0.5, 0.5),
    sun_col: (0xC8A0FF, 0.8),
    cloud: (0x46203E, 0.7),
    stars: 0.7,
    light: (5200., 0xD8B0E8),
    fog: 0x4E1C2C,
    fog_sun: (0xFF7040, 0.25),
    fog_far: 460.,
    env: 3200.,
    land: [skin(SLATE, 0x3E3646, 0x2E2836, 6.), skin(LAVA, 0x3A3240, 0xFF3A28, 8.).glow(1.8), skin(SLATE, 0x3A3244, 0x2A2434, 9.), skin(SLATE, 0x5E545C, 0x463E46, 5.).joint(1.)],
    way: [skin(SLATE, 0x564C5E, 0x423A4A, 5.).joint(0.8), skin(METAL, 0x6E5E6A, 0x564A56, 3.), skin(LAVA, 0x423A48, 0xFF3A28, 6.).glow(1.5), skin(SLATE, 0x3E3646, 0x2E2836, 5.)],
    gloss: (0.6, 0.1),
    kerb: Kerb::Glow([5., 0.8, 0.2], [5., 0.8, 0.2]),
    ..LOOK
};

pub const RIFT_TRACK: TrackDef = TrackDef {
    name: "Obsidian Rift",
    blurb: "Hammers, hairpins, and one long leap over the fire",
    path: Path::Corners(1.05, &[
        (-202., 0., 36., 12.),
        (-202., 105., 30., 17.),
        (-62., 105., 28., 23.),
        (-62., 192., 28., 27.),
        (-178., 235., 34., 31.),
        (-125., 338., 45., 34.),
        (62., 328., 48., 32.),
        (92., 205., 42., 18.),
        (205., 185., 42., 14.),
        (212., 0., 48., 12.),
    ]),
    land: Land::Gorge(22.),
    look: &RIFT,
    place: rift,
    tune: Tune { bpm: 158., root: 50., minor: true, chords: [0., 1., 0., 8., 0., 1., 10., 7.], seed: 197, kick: FOUR, bass: &[0, 2, 3, 6, 8, 10, 11, 14], lead: Lead::Saws, perc: Perc::Clank, mode: MINOR, hook: &[(0, 7), (2, 7), (4, 6), (6, 4), (12, 5), (16, 4), (18, 4), (20, 2), (22, 0), (28, 1)], comp: Comp::Strum, beat: Drums::Break, low: Bassist::Synth, solo: Lead::Organ, busy: true, ..BASE_TUNE },
    ramps: &[kicker(18.4, 0.4)],
    blocks: &[(2.5, 0.), (8.5, 0.)],
    movers: &[(6.5, 0.8, 1.2), (16.5, 0.8, 1.2)],
    machines: &[machine(4.3, -0.5, Act::Stomp(3.2), 3.4, 0.), machine(4.5, 0.5, Act::Stomp(3.2), 3.4, 0.5), machine(4.7, -0.5, Act::Stomp(3.2), 3.4, 0.), machine(10.4, 0.45, Act::Flame, 3.2, 0.), machine(10.65, -0.45, Act::Flame, 3.2, 0.5), machine(18.6, -0.45, Act::Flame, 3.2, 0.), machine(18.75, 0.45, Act::Flame, 3.2, 0.5)],
    gaps: &[(12.3, 13.)],
    glides: &[(14.05, 15.2)],
    bridges: &[(12.15, 12.65, 16.)],
    arches: &[0.5, 7.5, 11.4, 17.5],
    surf: &[(3.6, 5.4, 1), (9.5, 11.5, 2)],
    tide: (7., 7.),
    ..BASE
};

fn rift(x: &mut Ctx) {
    x.arches("arch", 1.);
    x.horizon("volcano", 4.4, 340., 0., 3.4);
    x.landmarks(&["forge"], true, 1.8);
    x.row(&["basalt0", "obsidian0", "basalt1", "obsidian1"], (0., 20.), 18., 0., 2.4, 1.);
    x.street("brazier", (0., 20.), 28., Some(([1., 0.32, 0.12], 2_300_000.)));
    cinders(x);
}
