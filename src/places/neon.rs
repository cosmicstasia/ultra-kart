//! A city above the clouds, all glass and light.
use super::*;

pub const LOOK: Look = Look {
    packs: &["neon"],
    air: &[(Air::Hum, 0.4)],
    top: (0x05061A, 1.),
    horizon: (0x3A1766, 0.75),
    below: (0x0B1030, 0.8),
    sun: Vec3::new(0.35, 0.5, -0.75),
    disc: 0.9982,
    sun_col: (0xBFD4FF, 0.55),
    cloud: (0x35265E, 0.6),
    cover: 0.36,
    stars: 2.2,
    aurora: 0.55,
    light: (4200., 0xB4C4FF),
    fog: 0x2B1754,
    fog_sun: (0, 0.),
    fog_far: 700.,
    env: 5200.,
    saturation: 1.1,
    exposure: 0.2,
    bloom: 0.24,
    land: [skin(CONCRETE, 0x3A3F5E, 0x2C3050, 5.), skin(METAL, 0x4A5078, 0x3A3F62, 3.), skin(CONCRETE, 0x30345A, 0x262A48, 8.), skin(TILES, 0x4B5280, 0x3C4268, 4.)],
    way: [skin(CONCRETE, 0x4C5078, 0x3E4268, 5.), skin(METAL, 0x5A6088, 0x484E74, 3.), skin(TILES, 0x565C88, 0x444A72, 4.), skin(CONCRETE, 0x4C5078, 0x3E4268, 5.)],
    blow: 0.,
    gloss: (0.32, 0.35),
    paint: Paint::Lanes(0xA8C8FF, 1.2),
    kerb: Kerb::Glow([0.1, 3.2, 5.], [5., 0.35, 3.4]),
    rail: Rail::Tubes([0.15, 1.6, 2.6], [2.6, 0.2, 1.8], 0x2B2F45),
    deck: 0x2B3054,
    dust: [0.3, 0.5, 0.9],
    roll: Roll::Hover,
    ..look::BASE
};

pub const SKYWAY: TrackDef = TrackDef {
    name: "Neon Skyway",
    hover: &[(91., 371., -0.69)],
    blurb: "Midnight in the clouds, and a flight between the towers",
    shoulder: 0.,
    steep: 9.,
    land: Land::Void,
    look: &LOOK,
    place: skyway,
    tune: Tune { bpm: 154., root: 54., minor: true, chords: [0., 8., 3., 10., 0., 8., 5., 7.], seed: 90, kick: FOUR, bass: OFFBEAT, busy: true, lead: Lead::Saws, mode: MINOR, hook: &[(0, 7), (6, 6), (12, 4), (16, 5), (22, 4), (28, 2)], comp: Comp::Arp, beat: Drums::Clap, solo: Lead::Chip, ..BASE_TUNE },
    path: Path::Points(1.37, &[
        (0., 0., 20., 9., true),
        (90., 0., 20., 10.1, true),
        (170., 15., 24., 10.6, true),
        (199., 82., 31., 9.2, true),
        (150., 146., 38., 8.5, true),
        (82., 122., 44., 8.5, false),
        (41., 72., 48., 8.5, false),
        (26., 0., 51., 8., true),
        (2., -77., 44., 8., true),
        (-74., -135., 37., 8.5, true),
        (-149., -102., 31., 8.5, true),
        (-171., -40., 26., 9.8, true),
        (-137., 10., 22., 10.1, false),
        (-75., 6., 20., 9., true),
    ]),
    ramps: &[
        RampDef { at: 0.40, lat: 0., half: FULL, len: 10., h: 2.2 },
        RampDef { at: 0.495, lat: 0., half: FULL, len: 11., h: 2.6 },
        RampDef { at: 0.92, lat: 0.45, half: 3., len: 9., h: 1.8 },
    ],
    blocks: &[(0.17, 0.), (0.66, 0.)],
    movers: &[(0.29, 0.75, 0.8), (0.72, 0.75, 1.0), (0.74, 0.75, 1.3)],
    gaps: &[(0.4075, 12.)],
    glides: &[(0.495, 0.605)],
    hoops: &[(0.522, 0.9, 1.5), (0.538, -0.9, -1.), (0.566, 0.7, 2.), (0.582, -0.4, -1.)],
    shortcut: Some((474., Route::Dash, Entry::Needle, "shard")),
    boxes: &[(146., Lineup::Left), (350., Lineup::Sweep), (680., Lineup::Right), (826., Lineup::Left), (1143., Lineup::Split)],
    pads: &[(146., 0.52), (319., -0.54), (566., 0.28), (699., -0.31), (935., 0.64), (1143., 0.), (1292., -0.46)],
    ..BASE
};

fn skyway(x: &mut Ctx) {
    conduit(x, 0.08, 10, [0x15EFFF, 0xFF36DF]);
    let t = x.t;
    towers(x, 1400);
    billboards(x, 11);
    // Flying traffic in two lanes, and an airship over it all
    x.traffic("flyer0", 8, 19., 15., 9., 1.25);
    x.traffic("flyer1", 8, -15., -16., 5., 1.25);
    let (lo, hi) = t.bounds();
    let mid = (lo + hi) / 2.;
    x.moving("airship", Transform::from_scale(Vec3::splat(2.2)), Motion::Circle { c: Vec3::new(mid.x, 78., mid.y), r: 115., phase: 0., rate: 0.05 });
    rings(x, 12);
    x.hang(&["shard"], 60, (6., 26.), (-6., 14.), (0.4, 1.3));
}

fn towers(x: &mut Ctx, tries: usize) {
    let t = x.t;
    let (lo, hi) = t.bounds();
    let mut placed: Vec<Vec2> = vec![];
    for _ in 0..tries {
        let p = Vec2::new(x.rng.range(lo.x - 260., hi.x + 260.), x.rng.range(lo.y - 260., hi.y + 260.));
        let (d, i) = t.nearest(p.x, p.y);
        if d < 34. || placed.iter().any(|q| q.distance(p) < 32.) {
            continue;
        }
        placed.push(p);
        // Rooftops stay low near the road, tall in the distance
        let top = t.pos[i].y + x.rng.range(-26., 6.) + smooth(35., 150., d) * x.rng.range(0., 85.);
        // Fliers skim the rooftops, but never meet one
        let top = t.aloft(p.x, p.y).filter(|a| a.0 < 16.).map_or(top, |a| top.min(a.1 - 3.));
        let k = x.rng.index(3);
        let h = [80.5, 67., 63.2][k];
        let w = x.rng.range(0.85, 1.35);
        let yaw = x.rng.index(4) as f32 * PI / 2.;
        x.place(["tower0", "tower1", "tower2"][k], Transform { translation: Vec3::new(p.x, top - h * w, p.y), rotation: turned(yaw), scale: Vec3::splat(w) });
    }
}

/// Hologram billboards on the outside of the bends.
fn billboards(x: &mut Ctx, n: usize) {
    let t = x.t;
    for k in 0..n {
        let s = (k as f32 + 0.35) / n as f32 * t.len;
        let f = t.frame(s);
        let side = if f.curv > 0. { -1. } else { 1. };
        let p = f.pos + f.right * side * (f.hw + t.shoulder + 7.5) + Vec3::Y * 4.6;
        if t.nearest(p.x, p.z).0 < 14. || t.flight(s).is_some() {
            continue;
        }
        let look = -f.right * side * 0.75 - f.tan * 0.65;
        x.place(["billboard0", "billboard1", "billboard2"][k % 3], at(p).with_rotation(turned(yaw_of(look))));
    }
}

/// Lit hoops over the road, which light the tarmac beneath them.
fn rings(x: &mut Ctx, n: usize) {
    for k in 0..n {
        let s = (k as f32 + 0.5) / n as f32 * x.t.len;
        if x.t.flight(s).is_some() {
            continue;
        }
        let f = x.t.frame(s);
        let mut m = Mb::new();
        let c = [[0.2, 2.6, 4.5, 1.], [4.5, 0.4, 3., 1.], [2., 0.7, 5., 1.]][k % 3];
        let q = turned(yaw_of(f.tan)) * Quat::from_rotation_x(PI / 2.);
        let radius = (f.hw + x.t.shoulder) * f.bank.hypot(1.) + 2.6;
        m.torus(f.pos + Vec3::Y * 1.5, q, radius, Vec2::splat(0.16), 1., c, (56, 8));
        x.glow(m);
        x.lamp(f.pos + Vec3::Y * 7., [c[0] / 5., c[1] / 5., c[2] / 5.], 1_100_000., 34.);
    }
}

const STREET: Look = Look {
    packs: &["neon", "metro"],
    air: &[(Air::Rain, 0.7)],
    top: (0x080A22, 1.),
    horizon: (0x4E2A86, 0.7),
    fog: 0x2A1E58,
    fog_far: 420.,
    sun: Vec3::new(-0.4, 0.6, 0.6),
    stars: 0.7,
    aurora: 0.,
    cover: 0.6,
    land: [skin(TILES, 0x4B5078, 0x3C4066, 4.).joint(0.8), skin(TILES, 0x4B5078, 0x3C4066, 4.).joint(0.8), skin(CONCRETE, 0x3A3E60, 0x2C3050, 8.), skin(TILES, 0x565C88, 0x444A72, 3.5).joint(1.)],
    way: [skin(ASPHALT, 0x4A4E68, 0x3C4058, 3.), skin(METAL, 0x5A6088, 0x484E74, 3.), skin(TILES, 0x565C88, 0x444A72, 4.), skin(ASPHALT, 0x4A4E68, 0x3C4058, 3.)],
    gloss: (0.22, 0.15),
    paint: Paint::Lines(0xDCE4F8, 0xFFD23F),
    kerb: Kerb::Glow([0.1, 2.6, 4.2], [4.2, 0.35, 3.]),
    weather: Weather { rate: 150., ..RAIN },
    ..LOOK
};

pub const METRO: TrackDef = TrackDef {
    name: "Midnight Metro",
    blurb: "Rain-slick streets, square corners, and trains that will not stop",
    widths: &[(3., 5., 10.6), (6., 8., 7.8), (16.8, 18., 10.5)],
    path: Path::Corners(0.99, &[
        (210., 0., 32., 17.),
        (210., 135., 28., 12.),
        (68., 135., 24., 2.),
        (68., -91., 25., 2.),
        (-28., -91., 25., 4.),
        (-28., -204., 28., 9.),
        (-172., -204., 34., 10.),
        (-172., -86., 26., 11.),
        (-258., -86., 25., 15.),
        (-258., 0., 30., 17.),
    ]),
    land: Land::Flat,
    look: &STREET,
    place: metro,
    tune: Tune { bpm: 138., root: 53., minor: true, chords: [0., 3., 8., 10., 0., 3., 5., 7.], seed: 109, kick: FOUR, bass: OFFBEAT, lead: Lead::Pulse, perc: Perc::Shaker, mode: DORIAN, hook: &[(2, 4), (5, 4), (8, 6), (11, 4), (18, 3), (21, 3), (24, 2), (27, 0)], comp: Comp::Stab, beat: Drums::Clap, low: Bassist::Sub, solo: Lead::Saws, busy: true, ..BASE_TUNE },
    width: 9.,
    arches: &[],
    paved: &[(0., 1.)],
    ramps: &[kicker(6.25, -0.4), kicker(18.5, 0.4)],
    blocks: &[(12.6, 0.), (4.7, 0.)],
    movers: &[(2.5, 0.8, 1.1), (10.5, 0.8, 1.2), (14.5, 0.75, 1.3), (20.55, 0.8, 1.2), (20.7, 0.8, 1.4)],
    machines: &[machine(4.4, 0., Act::Cross, 6., 0.), machine(8.5, 0., Act::Cross, 6., 0.5), machine(12.35, 0., Act::Cross, 7., 0.3), machine(6.75, 0., Act::Spring, 1., 0.)],
    gaps: &[(19.86, 10.)],
    bridges: &[(0.12, 0.66, 11.), (19.78, 20.15, 6.)],
    surf: &[(6., 10., 2)],
    boxes: &[(165., Lineup::Right), (363., Lineup::Split), (597., Lineup::Right), (776., Lineup::Sweep), (1008., Lineup::Left), (1360., Lineup::Split)],
    pads: &[(165., -0.47), (490., 0.55), (690., -0.42), (869., 0.51), (1008., 0.46), (1276., -0.51)],
    halls: &[Hall { from: 752., to: 902., shape: Room::Vault, skin: Lining::Blocks(0.9, 0.62), hull: Hull::Works, high: 12., grow: [8., 3.], dim: 0.6, cols: [0xDCE6EA, 0x2A3A5E, 0x2C3350], light: [0.8, 0.92, 1.], trims: &[Trim::Strips(0xFF4A8C), Trim::Model("vending", false, 1.)] }],
    ..BASE
};

fn metro(x: &mut Ctx) {
    station(x);
    conduit(x, 2.05, 7, [0xFFC238, 0xFF487C]);
    x.town(&["shop0", "shop1", "shop2"], (0., 20.), 2, 2.4, 1.15);
    x.tunnel(&["frame"], (8.1, 9.9), 10., 1., Some([0.55, 0.75, 1.]));
    x.over("frame", 0.6, 1.);
    x.over("frame", 14.2, 1.);
    x.street("lamp", (0., 20.), 25., Some(([0.6, 0.6, 1.], 1_500_000.)));
    x.row(&["holotree", "vending", "holotree"], (0.1, 19.9), 17., 0., 0.7, 1.);
    billboards(x, 9);
    x.traffic("flyer0", 7, 17., 15., 12., 1.2);
    x.traffic("flyer1", 7, -15., -15., 15., 1.2);
    // The city behind, street after street
    let (lo, hi) = x.t.bounds();
    let mut stood: Vec<Vec3> = vec![];
    for _ in 0..1100 {
        let p = Vec3::new(x.rng.range(lo.x - 240., hi.x + 240.), 0., x.rng.range(lo.y - 240., hi.y + 240.));
        if stood.iter().any(|q| q.distance(p) < 30.) || !x.fits(p, 15., 40.) {
            continue;
        }
        stood.push(p);
        let k = x.rng.index(3);
        let d = x.t.nearest(p.x, p.z).0;
        let sunk = x.rng.range(20., 50.) * smooth(200., 40., d);
        let q = turned(x.rng.index(4) as f32 * PI / 2.);
        x.place(["tower0", "tower1", "tower2"][k], at(p - Vec3::Y * sunk).with_rotation(q));
    }
}

/// The underground: a platform with a train pulling through, signs, benches and a departure board.
fn station(x: &mut Ctx) {
    let sh = Shell::new(x.t, 0);
    let mid = (sh.h.from + sh.h.to) / 2.;
    let far = if sh.aside(mid, 1.) > sh.aside(mid, -1.) { 1. } else { -1. };
    let (mut m, mut g) = (Mb::new(), Mb::new());
    let (a, b) = (sh.h.from + 14., sh.h.to - 14.);
    let n = 60;
    for i in 0..n {
        // Tracks against the wall, and a yellow line along the platform
        let s = [i, i + 1].map(|i| mix(a, b, i as f32 / n as f32));
        let room = sh.aside(s[0], far).min(sh.aside(s[1], far));
        if room < 7. {
            continue;
        }
        let p = |s: f32, d: f32, y: f32| sh.by(s, far, d, y);
        let q = sh.facing(s[0], far);
        m.cube(p((s[0] + s[1]) / 2., 1.9, 0.5), Vec3::new((s[1] - s[0]) * 0.52, 0.5, 1.2), q, hex(0xC9D3DA));
        g.tube(&[p(s[0], 2.95, 1.03), p(s[1], 2.95, 1.03)], &[0.07], [2.6, 1.7, 0.2, 1.], 5);
        for d in [4.9, 6.5] {
            m.tube(&[p(s[0], d, 0.25), p(s[1], d, 0.25)], &[0.09], hex(0x8A93A2), 5);
        }
    }
    for (k, s) in sh.along(15.).into_iter().enumerate() {
        // Roundels on the near wall
        let q = sh.facing(s, -far);
        let out = q * Vec3::NEG_Z;
        let c = sh.p(s, -far * 0.97, 4.6) + out * 0.2;
        g.torus(c, q * Quat::from_rotation_x(PI / 2.), 1.15, Vec2::new(0.24, 0.1), 0.5, [2.6, 0.35, 0.9, 1.], (28, 6));
        m.cube(c + out * 0.12, Vec3::new(1.75, 0.34, 0.1), q, hex(0x1A2350));
        g.cube(c + out * 0.23, Vec3::new(1.3, 0.09, 0.02), q, [2., 2.2, 2.6, 1.]);
        // Benches beneath them
        if sh.aside(s, -far) > 3.4 {
            m.cube(sh.by(s, -far, sh.aside(s, -far) - 1.1, 0.75), Vec3::new(1.7, 0.1, 0.4), q, hex(0xFFC238));
            for d in [-1.3, 1.3] {
                m.cube(sh.by(s + d, -far, sh.aside(s, -far) - 1.1, 0.4), Vec3::new(0.08, 0.35, 0.34), q, hex(0x2A3A5E));
            }
        }
        // A departure board over the road
        if k % 3 == 1 {
            let f = x.t.frame(s);
            let q = turned(yaw_of(-f.tan));
            let c = sh.p(s, 0., sh.tall(s) - 4.);
            m.cube(c, Vec3::new(4.4, 1.05, 0.2), q, hex(0x10142A));
            for d in [-3.4, 3.4] {
                m.cyl(c + f.right * d, c + f.right * d + Vec3::Y * 4., 0.07, hex(0x2A3A5E), 6);
            }
            for row in 0..3 {
                let y = 0.6 - 0.6 * row as f32;
                let r = |i: i32| hash2(k as i32 * 3 + row, i);
                g.cube(c - f.tan * 0.22 + Vec3::Y * y - f.right * (2. - r(1)), Vec3::new(1.1 + r(1), 0.13, 0.02), q, [3., 1.7, 0.3, 1.]);
                g.cube(c - f.tan * 0.22 + Vec3::Y * y + f.right * 3.2, Vec3::new(0.5, 0.13, 0.02), q, [0.4, 2.8, 1.2, 1.]);
            }
        }
    }
    x.solid(m, 0.3, 0.2);
    x.glow(g);
    // Four cars, each following the curve by itself
    for k in 0..4 {
        let (mut c, mut l) = (Mb::new(), Mb::new());
        c.sq(Vec3::Y * 2., Vec3::new(1.2, 1.55, 4.3), (0.3, 0.25), Quat::IDENTITY, hex(0xE9EEF4), 24);
        c.sq(Vec3::Y * 1.15, Vec3::new(1.23, 0.34, 4.32), (0.3, 0.25), Quat::IDENTITY, hex(0xFF3A7A), 24);
        for side in [-1., 1.] {
            for w in 0..4 {
                l.cube(Vec3::new(side * 1.2, 2.45, -2.9 + 1.95 * w as f32), Vec3::new(0.05, 0.5, 0.72), Quat::IDENTITY, [2.2, 2., 1.5, 1.]);
            }
        }
        for e in [-1., 1.] {
            l.cube(Vec3::new(0., 2.4, e * 4.28), Vec3::new(0.8, 0.45, 0.05), Quat::IDENTITY, [1.6, 1.9, 2.3, 1.]);
        }
        // Cars trail each other by a fixed distance at mid-run
        let m = Motion::Shuttle { from: a + 5. + 9.2 * k as f32, to: b - 5. - 9.2 * (3 - k) as f32, side: far, off: 5.7, y: 0.25, phase: 0., rate: 0.24 };
        x.solid(c, 0.25, 0.3).insert(m.clone());
        x.glow(l).insert(m);
    }
}
