//! Brass and steam: a works full of belts and hammers, and a clockwork city in the clouds.
use super::*;

pub const LOOK: Look = Look {
    packs: &["foundry"],
    air: &[(Air::Works, 0.5)],
    top: (0x4A5E80, 0.8),
    horizon: (0xF0B27A, 1.),
    below: (0x4A3428, 0.6),
    sun: Vec3::new(-0.6, 0.36, -0.5),
    disc: 0.998,
    sun_col: (0xFFC888, 1.1),
    cloud: (0xD8B49C, 1.1),
    cover: 0.62,
    light: (8600., 0xFFD2A0),
    fog: 0xB98A68,
    fog_sun: (0xFFC68A, 0.5),
    fog_far: 560.,
    env: 1600.,
    saturation: 1.05,
    exposure: 0.15,
    bloom: 0.16,
    land: [skin(CONCRETE, 0x8A7466, 0x6E5C52, 6.), skin(BRICK, 0x9A5E48, 0x7E4A3A, 4.), skin(BRICK, 0x8E5442, 0x6E4034, 5.), skin(BRICK, 0xA06A52, 0x865442, 4.).joint(0.8)],
    grow: (-50., -49., 0.5),
    way: [skin(CONCRETE, 0x7E766E, 0x68625C, 5.), skin(METAL, 0xA8875E, 0x8A6A48, 3.), skin(BRICK, 0xA8664E, 0x8A503E, 4.).joint(0.8), skin(CONCRETE, 0x7E6E62, 0x665A50, 5.)],
    blow: 0.4,
    gloss: (0.75, 0.15),
    paint: Paint::Lines(0xE8C060, 0xE8C060),
    kerb: Kerb::Stripes(0xF0B020, 0x23202A),
    rail: Rail::Pipes(0xC98F3C, 0xC46A3C, 0x3A3E48),
    deck: 0x5A5450,
    weather: Weather { rate: 18., ..EMBERS },
    dust: [0.5, 0.42, 0.36],
    ..look::BASE
};

pub const FOUNDRY: TrackDef = TrackDef {
    name: "Clockwork Foundry",
    blurb: "Pick the right belt and time the hammers",
    widths: &[(2., 3.7, 10.6), (7.9, 9., 8.), (15.1, 17., 10.5)],
    path: Path::Corners(1.04, &[
        (-202., 0., 33., 5.),
        (-202., 84., 26., 6.),
        (-54., 84., 23., 8.),
        (-54., 169., 25., 13.),
        (-228., 169., 26., 18.),
        (-228., 250., 29., 18.),
        (37., 250., 36., 14.),
        (122., 158., 43., 10.),
        (205., 145., 30., 6.),
        (185., 0., 42., 5.),
    ]),
    land: Land::Flat,
    look: &LOOK,
    place: foundry,
    tune: Tune { bpm: 140., root: 55., minor: true, chords: [0., 0., 3., 5., 0., 0., 10., 7.], seed: 163, kick: FOUR, bass: &[0, 3, 6, 8, 11, 14], lead: Lead::Brass, perc: Perc::Clank, mode: MINOR, hook: &[(0, 0), (2, 0), (6, 2), (8, 3), (10, 0), (16, 4), (18, 4), (22, 3), (24, 2), (28, 1)], comp: Comp::Stab, beat: Drums::March, solo: Lead::Saws, ..BASE_TUNE },
    width: 9.,
    ramps: &[kicker(19.4, 0.4)],
    blocks: &[(18.4, 0.)],
    movers: &[(16.4, 0.8, 1.), (16.7, 0.8, 1.3)],
    machines: &[
        machine(4.25, -0.5, Act::Stomp(3.2), 3.6, 0.),
        machine(4.5, 0.5, Act::Stomp(3.2), 3.6, 0.5),
        machine(4.75, -0.5, Act::Stomp(3.2), 3.6, 0.),
        machine(2.5, 0., Act::Vent, 4., 0.),
        machine(12.62, 0.45, Act::Vent, 4., 0.),
        machine(12.75, -0.45, Act::Vent, 4., 0.5),
        machine(20.45, 0.5, Act::Stomp(3.2), 3.6, 0.),
        machine(20.65, -0.5, Act::Stomp(3.2), 3.6, 0.5),
    ],
    zones: &[zone(8.1, 8.9, (0., 1.), Does::Belt(10.)), zone(8.1, 8.9, (-1., 0.), Does::Belt(-7.)), zone(12.15, 12.55, (-1., 0.), Does::Belt(10.)), zone(12.15, 12.55, (0., 1.), Does::Belt(-7.))],
    glides: &[(14.1, 15.2)],
    hoops: &[(14.400, 0.7, -0.3), (14.650, 0.15, 0.3), (14.860, -0.55, 1.3)],
    arches: &[0.5, 7.5, 11.5, 17.5],
    surf: &[(3.8, 5.2, 1), (7.9, 9., 1), (12., 12.9, 1), (17.5, 19.5, 2)],
    shortcut: Some((719., Route::Dash, Entry::Needle, "boiler")),
    boxes: &[(123., Lineup::Split), (278., Lineup::Left), (497., Lineup::Sweep), (801., Lineup::Right), (1073., Lineup::Left), (1308., Lineup::Split)],
    pads: &[(123., 0.), (412., -0.5), (554., 0.56), (801., -0.47), (1007., 0.), (1210., 0.39), (1425., -0.45)],
    halls: &[Hall { from: 296., to: 444., shape: Room::Flat, skin: Lining::Blocks(1.5, 0.7), hull: Hull::Works, high: 16.5, grow: [8., 6.], dim: 0.4, cols: [0x9A5238, 0x4A4E58, 0x8A4A34], light: [1., 0.55, 0.2], trims: &[Trim::Gears(0xC98A3A), Trim::Pipes(0xB8662E)] }],
    ..BASE
};

/// Gears that turn, set upright beside the road.
fn gears(x: &mut Ctx, n: usize, (near, far): (f32, f32), size: (f32, f32)) {
    for (k, p) in x.spots(n, near, far, |_| true).into_iter().enumerate() {
        let s = x.rng.range(size.0, size.1);
        let r = 3.3 * s;
        if !x.fits(p, r * 0.7, r * 1.6) {
            continue;
        }
        let q = x.facing(p);
        x.keep.push((p, r));
        x.moving(if k % 2 == 0 { "gear0" } else { "gear1" }, at(p + Vec3::Y * r * 0.62).with_rotation(q).with_scale(Vec3::splat(s)), Motion::Spin { axis: Vec3::Z, rate: if k % 2 == 0 { 0.5 } else { -0.8 } / s });
    }
}

fn foundry(x: &mut Ctx) {
    pour(x);
    conduit(x, 5.7, 6, [0xFF731F, 0xFFD151]);
    x.arches("arch", 1.);
    x.landmarks(&["clocktower"], true, 1.6);
    x.landmarks(&["clocktower", "crane"], false, 2.);
    x.town(&["factory", "boiler"], (0., 20.), 2, 7., 1.1);
    gears(x, 60, (3., 40.), (0.8, 2.6));
    x.street("lamp", (0., 20.), 26., Some(([1., 0.6, 0.28], 1_500_000.)));
    x.row(&["pipes", "crane", "pipes", "boiler"], (0.2, 19.8), 21., 0., 1.6, 1.);
    x.wild(&["pipes"], 90, (2., 50.), (0.8, 1.9));
    x.skyline(&["factory", "clocktower", "factory"], 26, (50., 150.), (1.8, 3.4), 0.5);
}

/// The casting floor: ladles of melt on an overhead rail, and a glowing channel beneath.
fn pour(x: &mut Ctx) {
    let sh = Shell::new(x.t, 0);
    let mid = (sh.h.from + sh.h.to) / 2.;
    let far = if sh.aside(mid, 1.) > sh.aside(mid, -1.) { 1. } else { -1. };
    let (a, b) = (sh.h.from + 20., sh.h.to - 20.);
    let iron = hex(0x3E4148);
    let hot = [7., 2.3, 0.35, 1.];
    let (mut m, mut g) = (Mb::new(), Mb::new());
    let off = 3.7;
    let n = 50;
    for i in 0..n {
        // The channel, and the kerbs that hold it
        let s = [i, i + 1].map(|i| mix(a, b, i as f32 / n as f32));
        let p = |s: f32, d: f32, y: f32| sh.by(s, far, off + d, y);
        let mut q = [p(s[0], -0.9, 0.34), p(s[0], 0.9, 0.34), p(s[1], 0.9, 0.34), p(s[1], -0.9, 0.34)];
        if far < 0. {
            q.reverse();
        }
        g.quad(q, [[0.; 2]; 4], scale_col(hot, 0.35 + 0.35 * hash2(i, 3)));
        for d in [-1.1, 1.1] {
            m.tube(&[p(s[0], d, 0.35), p(s[1], d, 0.35)], &[0.3], iron, 6);
        }
        m.tube(&[p(s[0], 0., 11.4), p(s[1], 0., 11.4)], &[0.24], hex(0xD8A030), 6);
        if i % 5 == 2 {
            m.cyl(p(s[0], 0., 11.4), p(s[0], 0., 16.), 0.12, iron, 6);
        }
    }
    x.solid(m, 0.5, 0.6);
    x.glow(g);
    for k in 0..3 {
        // Bucket, bail, trolley, and the stream it pours
        let y = 6.4;
        let (mut c, mut l) = (Mb::new(), Mb::new());
        c.tube(&[Vec3::Y * (y - 1.6), Vec3::Y * (y - 1.4), Vec3::Y * y, Vec3::Y * (y + 0.15)], &[0.7, 1., 1.35, 1.5], iron, 20);
        c.tube(&[Vec3::new(-1.45, y - 0.3, 0.), Vec3::new(-1.3, y + 2., 0.), Vec3::new(0., y + 3., 0.), Vec3::new(1.3, y + 2., 0.), Vec3::new(1.45, y - 0.3, 0.)], &[0.13], hex(0xC98A3A), 8);
        c.cyl(Vec3::Y * (y + 3.), Vec3::Y * 11., 0.09, iron, 6);
        c.cube(Vec3::Y * 11.3, Vec3::new(0.5, 0.35, 0.8), Quat::IDENTITY, hex(0xD8A030));
        l.cyl(Vec3::Y * (y + 0.1), Vec3::Y * (y + 0.2), 1.25, hot, 20);
        l.tube(&[Vec3::new(0., y, -1.3), Vec3::new(0., y - 0.5, -1.7), Vec3::new(0., 0.3, -1.8)], &[0.2, 0.16, 0.2], hot, 8);
        let m = Motion::Shuttle { from: a + 3., to: b - 3., side: far, off, y: 0., phase: 0.9 * k as f32, rate: 0.12 };
        x.solid(c, 0.4, 0.8).insert(m.clone());
        x.glow(l).insert(m);
    }
    for (k, s) in sh.along(21.).into_iter().enumerate() {
        sh.stand(x, ["boiler", "pipes"][k % 2], s, -far, 0.95);
        x.lamp(sh.by(s, far, off, 2.2), [1., 0.36, 0.06], 3_200_000., 22.);
    }
}

const GEARSKY: Look = Look {
    air: &[(Air::Wind, 0.5), (Air::Works, 0.2)],
    top: (0x4E7ABE, 0.9),
    horizon: (0xFFD8A0, 1.1),
    below: (0xD8A878, 0.8),
    sun: Vec3::new(0.55, 0.3, 0.6),
    cloud: (0xFFEAD0, 1.6),
    cover: 0.55,
    light: (10500., 0xFFE0B4),
    fog: 0xE8C49C,
    fog_far: 900.,
    env: 1300.,
    land: [skin(METAL, 0xA8875E, 0x8A6A48, 4.), skin(METAL, 0xA8875E, 0x8A6A48, 4.), skin(METAL, 0x7E6A58, 0x665648, 5.), skin(BRICK, 0xA06A52, 0x865442, 4.)],
    way: [skin(METAL, 0xB08E64, 0x90704C, 3.6), skin(METAL, 0x7E8694, 0x666E7C, 3.), skin(BRICK, 0xA8664E, 0x8A503E, 4.).joint(0.8), skin(METAL, 0xB08E64, 0x90704C, 3.6)],
    blow: 0.,
    gloss: (0.6, 0.4),
    deck: 0x8A6A48,
    liquid: Some(Liquid { kind: Fluid::Cloud, deep: 0xE8C49C, shallow: 0xFFF2DC }),
    weather: CALM,
    ..LOOK
};

pub const GEARSPIRE: TrackDef = TrackDef {
    name: "Gearspire",
    hover: &[(321., 591., -0.56)],
    blurb: "A clockwork city in the clouds, with the road looped over itself",
    widths: &[(3., 4.9, 10.4), (6., 7., 7.8), (8.85, 10., 10.7)],
    path: Path::Corners(1.04, &[
        (141., 0., 55., 18.),
        (318., 111., 42., 28.),
        (194., 231., 48., 40.),
        (-12., 135., 54., 52.),
        (-12., -130., 48., 48.),
        (-119., -196., 49., 41.),
        (-209., -110., 60., 28.),
        (-206., 0., 39., 18.),
    ]),
    land: Land::Void,
    look: &GEARSKY,
    place: gearspire,
    tune: Tune { bpm: 144., root: 58., chords: [0., 5., 9., 7., 0., 5., 2., 7.], seed: 167, kick: &[0, 8, 14], bass: &[0, 4, 6, 8, 12, 14], lead: Lead::Brass, perc: Perc::Clank, hook: &[(0, 2), (2, 4), (4, 7), (8, 6), (10, 5), (12, 4), (16, 5), (18, 3), (20, 5), (24, 8)], comp: Comp::Pluck, beat: Drums::March, low: Bassist::Upright, solo: Lead::MusicBox, busy: true, ..BASE_TUNE },
    width: 9.,
    shoulder: 0.,
    steep: 8.,
    open: &[(8.3, 8.7)],
    ramps: &[kicker(15.4, 0.4)],
    blocks: &[(10.5, 0.)],
    movers: &[(4.4, 0.75, 1.), (4.7, 0.75, 1.2), (13.5, 0.7, 1.)],
    machines: &[machine(2.4, 0.5, Act::Stomp(3.), 4., 0.), machine(2.6, -0.5, Act::Stomp(3.), 4., 0.5), machine(12.5, 0., Act::Vent, 4., 0.)],
    zones: &[zone(6.15, 6.75, (-1., 1.), Does::Belt(8.)), zone(16.45, 16.72, (0., 1.), Does::Belt(8.)), zone(16.45, 16.72, (-1., 0.), Does::Belt(-6.))],
    glides: &[(8.15, 8.82)],
    hoops: &[(8.312, -0.35, 0.0), (8.447, -0.7, 1.8), (8.647, 0.5, 1.2), (8.735, 0.7, 0.0)],
    arches: &[3.5, 11.5, 14.9],
    surf: &[(6., 7., 1), (10., 11., 2)],
    boxes: &[(194., Lineup::Sweep), (393., Lineup::Left), (589., Lineup::Right), (918., Lineup::Right), (1160., Lineup::Split), (1461., Lineup::Left)],
    pads: &[(131., -0.5), (393., 0.52), (550., -0.41), (793., 0.22), (1042., -0.48), (1342., 0.41), (1461., 0.52)],
    ..BASE
};

fn gearspire(x: &mut Ctx) {
    escapement(x);
    conduit(x, 5.7, 7, [0xFFBA36, 0x31D9D0]);
    x.arches("arch", 1.);
    let t = x.t;
    let (lo, hi) = t.bounds();
    // Towers rise out of the cloud, some with a gear about them
    let mut stood: Vec<Vec2> = vec![];
    for _ in 0..900 {
        let p = Vec2::new(x.rng.range(lo.x - 230., hi.x + 230.), x.rng.range(lo.y - 230., hi.y + 230.));
        let (d, i) = t.nearest(p.x, p.y);
        if d < 26. || stood.iter().any(|q| q.distance(p) < 36.) || t.aloft(p.x, p.y).is_some_and(|a| a.0 < 9.) {
            continue;
        }
        stood.push(p);
        let k = x.rng.range(1.1, 1.8) + smooth(60., 220., d) * 1.2;
        let y = t.pos[i].y - x.rng.range(14., 30.) * k;
        let q = turned((x.rng.index(4) as f32) * PI / 2.);
        x.place(if stood.len() % 3 == 0 { "factory" } else { "clocktower" }, at(Vec3::new(p.x, y, p.y)).with_rotation(q).with_scale(Vec3::splat(k)));
        if stood.len() % 2 == 0 {
            x.moving("gear0", at(Vec3::new(p.x, y + 13. * k, p.y)).with_rotation(q * Quat::from_rotation_x(PI / 2.)).with_scale(Vec3::splat(k * 1.9)), Motion::Spin { axis: Vec3::Z, rate: 0.3 });
        }
    }
    // Great wheels beneath the road, as if they turned it
    for k in 0..26 {
        let s = (k as f32 + 0.5) / 26. * t.len;
        if t.flight(s).is_some() {
            continue;
        }
        let f = t.frame(s);
        let side = if k % 2 == 0 { 1. } else { -1. };
        let size = x.rng.range(1.8, 3.2);
        let p = f.pos + f.right * side * (f.hw + 0.9) - Vec3::Y * (3.3 * size - 0.3);
        if t.nearest(p.x, p.z).0 < f.hw + 0.5 {
            continue;
        }
        x.moving(if k % 3 == 0 { "gear1" } else { "gear0" }, at(p).with_rotation(turned(yaw_of(f.right))).with_scale(Vec3::splat(size)), Motion::Spin { axis: Vec3::Z, rate: side * 0.9 / size });
    }
    x.street("lamp", (0., 16.), 30., None);
    x.balloons(7);
}

/// A working clock around the approach to the upper viaduct. Only the
/// hands move. Their lowest point is still above the launch arch.
fn escapement(x: &mut Ctx) {
    let f = x.t.frame(x.s(6.77));
    let q = turned(yaw_of(f.tan));
    let hub = f.pos + Vec3::Y * 19.;
    let (mut brass, mut light) = (Mb::new(), Mb::new());
    let gold = hex(0xF3AB44);
    let dark = hex(0x3A2736);
    let face = q * Quat::from_rotation_x(PI / 2.);
    for side in [-1., 1.] {
        let foot = f.pos + f.right * side * (f.hw + x.t.shoulder + 1.25);
        brass.tube(&[foot - Vec3::Y, foot + Vec3::Y * 14., hub + f.right * side * 7.], &[1.1, 0.8, 0.7], gold, 12);
    }
    brass.cyl(hub, hub + f.tan * 1.8, 8., dark, 56);
    brass.torus(hub, face, 8., Vec2::splat(0.62), 1., gold, (56, 10));
    light.torus(hub, face, 7.24, Vec2::splat(0.12), 1., [0.3, 4., 3.6, 1.], (56, 6));
    for i in 0..60 {
        let r = q * Quat::from_rotation_z(i as f32 * TAU / 60.);
        let h = if i % 5 == 0 { 0.65 } else { 0.19 };
        light.cube(hub + r * Vec3::new(0., 7. - h, 0.08), Vec3::new(0.13, h, 0.09), r, [4., 2.4, 0.6, 1.]);
    }
    x.solid(brass, 0.31, 0.54);
    x.glow(light);
    for (len, rate, depth) in [(5.8, -0.85, 0.55), (4., -0.85 / 12., 0.92)] {
        let mut hand = Mb::new();
        hand.tube(&[-Vec3::Y, Vec3::ZERO, Vec3::Y * len], &[0.24, 0.42, 0.1], [5., 3.6, 1., 1.], 10);
        x.glow(hand).insert((at(hub - f.tan * depth).with_rotation(q), Motion::Spin { axis: Vec3::Z, rate }));
    }
}
