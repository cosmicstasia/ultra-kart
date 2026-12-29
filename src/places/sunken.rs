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
    widths: &[(2., 4., 10.6), (6., 8., 7.9), (11., 12.8, 10.6)],
    path: Path::Corners(1.01, &[
        (249., -40., 48., 6.),
        (249., 79., 43., 7.),
        (72., 79., 32., 12.),
        (40., 246., 38., 22.),
        (-85., 181., 44., 22.),
        (-65., 64., 31., 13.),
        (-237., 64., 49., 10.),
        (-202., -76., 43., 9.),
        (-51., -43., 34., 6.),
        (-24., -184., 37., 5.),
        (73., -202., 35., 5.),
        (73., -40., 31., 6.),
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
    machines: &[machine(0.86, -0.45, Act::Vent, 4., 0.), machine(1.44, 0.45, Act::Vent, 4., 0.5), machine(4.7, 0., Act::Vent, 3.6, 0.), machine(18.35, 0.4, Act::Vent, 4., 0.), machine(18.65, -0.4, Act::Vent, 4., 0.5)],
    zones: &[zone(22.1, 22.5, (-1., 1.), Does::Belt(7.))],
    glides: &[(9.45, 11.35)],
    hoops: &[(10.039, 0.5, -0.8), (10.608, 0.5, 1.8), (11.019, -0.4, 0.6)],
    arches: &[1.5, 5.5, 8.4, 13.5, 17.5, 21.5],
    surf: &[(5.5, 9.8, 1), (13.5, 15.5, 2)],
    paved: &[(17., 5.)],
    shortcut: Some((477., Route::Vault, Entry::Gust, "coral1")),
    boxes: &[(174., Lineup::Split), (374., Lineup::Left), (684., Lineup::Right), (895., Lineup::Sweep), (1130., Lineup::Left), (1395., Lineup::Right)],
    pads: &[(174., 0.), (374., 0.51), (588., -0.25), (847., 0.55), (1002., -0.46), (1304., 0.43)],
    ..BASE
};

fn sunken(x: &mut Ctx) {
    x.tunnel(&["arch"], (6.05, 7.42), 17., 1.2, Some([0.26, 0.9, 1.]));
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
    hover: &[(86., 329., 0.59)],
    blurb: "Down into the dark, against currents that push both ways",
    widths: &[(3., 5.4, 10.), (8., 10.5, 7.5), (20.95, 22., 10.3)],
    path: Path::Corners(1.02, &[
        (-106., 0., 52., 42.),
        (-246., 69., 41., 31.),
        (-104., 149., 32., 21.),
        (-136., 245., 32., 14.),
        (-259., 241., 36., 8.),
        (-146., 348., 47., 6.),
        (20., 302., 53., 6.),
        (45., 142., 38., 15.),
        (181., 203., 40., 21.),
        (245., 102., 53., 32.),
        (174., 0., 52., 42.),
    ]),
    land: Land::Gorge(24.),
    look: &DEEP,
    place: abyss,
    tune: Tune { bpm: 112., root: 50., minor: true, chords: [0., 8., 5., 7., 0., 3., 8., 7.], seed: 179, kick: &[0, 11], bass: &[0, 11], busy: true, lead: Lead::Bells, perc: Perc::None, mode: DORIAN, hook: &[(0, 6), (6, 4), (10, 5), (16, 3), (22, 4), (26, 1)], comp: Comp::Bows, beat: Drums::Break, low: Bassist::Sub, solo: Lead::Pulse, ..BASE_TUNE },
    gravity: 0.72,
    ramps: &[kicker(6.5, 0.4)],
    blocks: &[(10.6, 0.), (18.5, 0.)],
    movers: &[(2.5, 0.75, 0.9), (16.5, 0.75, 1.), (22.55, 0.8, 0.9)],
    machines: &[machine(4.5, 0., Act::Vent, 3.6, 0.), machine(12.3, -0.45, Act::Flame, 3.6, 0.), machine(12.5, 0.45, Act::Flame, 3.6, 0.5), machine(12.7, -0.45, Act::Flame, 3.6, 0.)],
    zones: &[zone(7.52, 9.42, (-1., 1.), Does::Wind(9.)), zone(14.15, 14.85, (-1., 1.), Does::Wind(-9.))],
    glides: &[(19.72, 21.42)],
    hoops: &[(20.262, -0.65, 1.5), (20.769, -0.35, 0.0), (21.120, 0.4, -0.6)],
    arches: &[1.5, 7.5, 13.5, 17.5],
    surf: &[(5.5, 13.5, 1)],
    shortcut: Some((963., Route::Cache, Entry::Gust, "anemone")),
    boxes: &[(133., Lineup::Left), (303., Lineup::Split), (532., Lineup::Right), (676., Lineup::Left), (1294., Lineup::Sweep), (1410., Lineup::Right)],
    pads: &[(133., 0.49), (405., -0.46), (532., -0.51), (858., 0.42), (1115., -0.45), (1220., 0.)],
    halls: &[Hall { from: 658., to: 812., shape: Room::Vault, skin: Lining::Glass, hull: Hull::Bare, high: 12.5, grow: [3., 2.], dim: 0.85, cols: [0x35506E, 0x6E8AA6, 0x35506E], light: [0.3, 0.8, 1.], trims: &[Trim::Strips(0x2BE8D8)] }],
    ..BASE
};

fn abyss(x: &mut Ctx) {
    aquarium(x);
    conduit(x, 9.1, 9, [0x1DF2D4, 0x9376FF]);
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

/// Outside the glass: a whale that keeps pace overhead, shoals, and a sub at its moorings.
fn aquarium(x: &mut Ctx) {
    let sh = Shell::new(x.t, 0);
    let mid = (sh.h.from + sh.h.to) / 2.;
    let f = x.t.frame(mid);
    let c = sh.p(mid, 0., sh.tall(mid) + 8.) + f.right * 30.;
    x.moving("whale", at(c).with_scale(Vec3::splat(1.7)), Motion::Circle { c, r: 30., phase: 2., rate: 0.13 });
    for (k, s) in sh.along(17.).into_iter().enumerate() {
        for n in 0..5 {
            let r = |i: i32| hash2(k as i32 * 7 + n, i);
            let side = if n % 2 == 0 { -1. } else { 1. };
            let c = sh.p(s, side * 0.5 * r(1), sh.tall(s) + 2.5 + 3. * r(2));
            let m = Motion::Circle { c, r: 5. + 7. * r(3), phase: TAU * r(4), rate: 0.35 + 0.2 * r(5) };
            x.moving(if k % 2 == 0 { "fish0" } else { "fish1" }, at(c).with_scale(Vec3::splat(0.9 + 0.8 * r(6))), m);
        }
        // Garden beds inside, under the lit strips
        for (side, name) in [(-1., ["anemone", "coral0"][k % 2]), (1., ["coral1", "coral2"][k % 2])] {
            sh.stand(x, name, s, side, 1.1);
        }
    }
    let side = -f.curv.signum();
    let p = sh.by(mid, side, sh.aside(mid, side) + 8., 5.5);
    x.moving("sub", at(p).with_rotation(turned(yaw_of(f.tan))).with_scale(Vec3::splat(1.3)), Motion::Bob { base: p, amp: 0.7, rate: 0.6, spin: 0. });
}
