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
    kerb: Kerb::Stripes(0xF08A6A, 0xF7F0E0),
    rail: Rail::Wall(0xA8B8AC, 0x98A89E, 0xC8D4C4),
    deck: 0x98A89E,
    weather: BUBBLES,
    dust: [0.8, 0.78, 0.6],
    roll: Roll::Hover,
    ..look::BASE
};

pub const SUNKEN: TrackDef = TrackDef {
    name: "Sunken City",
    blurb: "Float through drowned avenues, and ride the bubble jets",
    path: Path::Corners(0.92, &[
        (240., -55., 36., 6.),
        (240., 55., 36., 7.),
        (55., 55., 30., 11.),
        (55., 205., 36., 18.),
        (-55., 205., 36., 20.),
        (-55., 55., 30., 13.),
        (-215., 55., 36., 9.),
        (-215., -55., 36., 8.),
        (-55., -55., 30., 7.),
        (-55., -230., 36., 7.),
        (55., -230., 36., 7.),
        (55., -55., 30., 6.),
    ]),
    land: Land::Hills(14., 40.),
    look: &LOOK,
    place: sunken,
    tune: Tune { bpm: 118., root: 60., chords: [0., 4., 9., 5., 0., 4., 5., 7.], seed: 173, kick: &[0, 10], bass: &[0, 6, 12], lead: Lead::Bells, perc: Perc::Shaker, mode: LYDIAN, hook: &[(0, 4), (8, 5), (12, 3), (16, 6), (24, 4), (28, 2)], comp: Comp::Arp, beat: Drums::Half, low: Bassist::Sub, solo: Lead::Bells, busy: true, ..BASE_TUNE },
    width: 9.,
    gravity: 0.72,
    ramps: &[kicker(6.5, 0.4)],
    blocks: &[(4.3, 0.), (16.6, 0.)],
    movers: &[(12.4, 0.8, 0.8), (12.7, 0.8, 1.), (22.6, 0.75, 0.9)],
    machines: &[machine(0.4, -0.45, Act::Vent, 4., 0.), machine(0.6, 0.45, Act::Vent, 4., 0.5), machine(4.7, 0., Act::Vent, 3.6, 0.), machine(18.35, 0.4, Act::Vent, 4., 0.), machine(18.65, -0.4, Act::Vent, 4., 0.5)],
    zones: &[zone(22.1, 22.5, (-1., 1.), Does::Belt(7.))],
    glides: &[(9.9, 11.05)],
    arches: &[1.5, 5.5, 8.4, 13.5, 17.5, 21.5],
    surf: &[(5.5, 9.8, 1), (13.5, 15.5, 2)],
    paved: &[(17., 5.)],
    ..BASE
};

fn sunken(x: &mut Ctx) {
    x.arches("arch", 1.);
    x.landmarks(&["temple", "king"], true, 2.);
    x.landmarks(&["temple", "king", "temple"], false, 2.4);
    x.row(&["column0", "column0", "column1"], (18., 4.), 11., 0., 1.5, 1.);
    x.row(&["column0", "king", "column1"], (5.5, 9.4), 17., 0., 2., 1.);
    x.prop("chest", 3.5, 1., 1.6, 1.4, 0.);
    x.prop("chest", 13.5, -1., 1.6, 1.4, 0.);
    reef(x, 1.);
    let mid = x.t.pos.iter().sum::<Vec3>() / x.t.n as f32;
    x.moving("sub", Transform::from_scale(Vec3::splat(1.6)), Motion::Fly { s: 200., rate: 7., lat: 17., y: 9. });
    for k in 0..3 {
        x.moving("whale", Transform::from_scale(Vec3::splat(2.2)), Motion::Circle { c: mid + Vec3::Y * (34. + 9. * k as f32), r: 90. + 26. * k as f32, phase: k as f32 * 2.1, rate: 0.055 });
    }
}

/// Coral, weed and shoals of fish.
fn reef(x: &mut Ctx, share: f32) {
    let n = |k: f32| (k * share) as usize;
    x.wild(&["coral0", "coral1", "coral2", "table"], n(330.), (1.8, 50.), (0.7, 2.2));
    x.wild(&["kelp"], n(300.), (2., 60.), (0.8, 1.8));
    x.wild(&["anemone"], n(120.), (1.4, 30.), (0.6, 1.5));
    x.wild(&["rock0", "rock1", "rock2"], 110, (1.8, 70.), (0.5, 3.));
    x.wild(&["column1"], n(40.), (4., 60.), (0.9, 1.6));
    x.hang(&["jelly"], 46, (1., 30.), (3., 16.), (0.8, 2.));
    for k in 0..n(20.) {
        let s = x.rng.range(0., x.t.len);
        let f = x.t.frame(s);
        let c = f.pos + f.right * x.rng.range(-34., 34.) + Vec3::Y * x.rng.range(6., 15.);
        x.flock(if k % 2 == 0 { "fish0" } else { "fish1" }, 7, c, 3.5, (7., 13.), 0.8);
    }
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
    kerb: Kerb::Glow([0.1, 3., 3.4], [2.4, 0.5, 4.]),
    rail: Rail::Rope(0x5E6E88, 0x3FD8D0),
    weather: Weather { rate: 40., vel: Vec3::new(0., -0.35, 0.), stir: 0.5, size: 0.045, col: [0.5, 1.3, 1.5, 0.6], life: 3.4, lit: true, ..CALM },
    ..LOOK
};

pub const ABYSS: TrackDef = TrackDef {
    name: "Abyss Trench",
    blurb: "Down into the dark, against currents that push both ways",
    path: Path::Corners(1.05, &[
        (-155., 0., 40., 30.),
        (-175., 115., 34., 25.),
        (-62., 135., 28., 19.),
        (-62., 215., 28., 14.),
        (-190., 232., 36., 9.),
        (-155., 332., 42., 6.),
        (0., 322., 48., 6.),
        (52., 208., 40., 12.),
        (165., 228., 45., 18.),
        (228., 112., 48., 26.),
        (165., 0., 48., 30.),
    ]),
    land: Land::Gorge(24.),
    look: &DEEP,
    place: abyss,
    tune: Tune { bpm: 112., root: 50., minor: true, chords: [0., 8., 5., 7., 0., 3., 8., 7.], seed: 179, kick: &[0, 11], bass: &[0, 11], busy: true, lead: Lead::Bells, perc: Perc::None, mode: DORIAN, hook: &[(0, 6), (6, 4), (10, 5), (16, 3), (22, 4), (26, 1)], comp: Comp::Bows, beat: Drums::Break, low: Bassist::Sub, solo: Lead::Pulse, ..BASE_TUNE },
    gravity: 0.72,
    ramps: &[kicker(6.5, 0.4)],
    blocks: &[(10.6, 0.), (18.5, 0.)],
    movers: &[(2.5, 0.75, 0.9), (10.3, 0.8, 0.9), (16.5, 0.75, 1.)],
    machines: &[machine(4.5, 0., Act::Vent, 3.6, 0.), machine(12.3, -0.45, Act::Flame, 3.6, 0.), machine(12.5, 0.45, Act::Flame, 3.6, 0.5), machine(12.7, -0.45, Act::Flame, 3.6, 0.)],
    zones: &[zone(8.15, 8.85, (-1., 1.), Does::Wind(9.)), zone(14.15, 14.85, (-1., 1.), Does::Wind(-9.))],
    glides: &[(20.1, 21.)],
    arches: &[1.5, 7.5, 13.5, 17.5],
    surf: &[(5.5, 13.5, 1)],
    ..BASE
};

fn abyss(x: &mut Ctx) {
    x.arches("arch", 1.);
    x.landmarks(&["temple"], true, 1.6);
    x.row(&["column0", "column1"], (0., 1.), 18., 0., 1.6, 1.);
    reef(x, 0.55);
    // Glowing things light the way down
    x.hang(&["jelly"], 120, (0.5, 16.), (2.5, 12.), (0.8, 2.4));
    let n = (x.t.len / 42.) as usize;
    for k in 0..n {
        let f = x.t.frame((k as f32 + 0.5) / n as f32 * x.t.len);
        let c = [[0.25, 0.9, 1.], [0.9, 0.35, 1.], [0.3, 1., 0.65]][k % 3];
        x.lamp(f.pos + f.right * f.hw * if k % 2 == 0 { 0.7 } else { -0.7 } + Vec3::Y * 5., c, 2_600_000., 32.);
    }
    x.moving("sub", Transform::from_scale(Vec3::splat(1.5)), Motion::Fly { s: 0., rate: 6., lat: -15., y: 10. });
}
