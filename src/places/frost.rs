//! High snow: pines, a ski village, and ice wherever it hurts.
use super::*;

pub const LOOK: Look = Look {
    packs: &["frost"],
    air: &[(Air::Wind, 0.6)],
    top: (0x2A66C0, 0.9),
    horizon: (0xD6E9FA, 1.),
    below: (0xAFC4DA, 0.7),
    sun: Vec3::new(0.55, 0.36, -0.55),
    disc: 0.9991,
    sun_col: (0xFFE9C4, 1.),
    cloud: (0xFFFFFF, 1.5),
    cover: 0.42,
    light: (8200., 0xFFEBD2),
    fog: 0xC9DFF3,
    fog_sun: (0xFFF3DC, 0.5),
    fog_far: 760.,
    env: 1000.,
    exposure: 0.,
    bloom: 0.12,
    land: [skin(SNOW, 0xE6EEFA, 0xDCE8F8, 6.), skin(SNOW, 0xF4F8FF, 0xE8F0FC, 9.), skin(ROCK, 0x7C879E, 0x5E6880, 12.), skin(STONE, 0xB8C2D4, 0x9CA8BE, 4.).joint(0.7)],
    way: [skin(ASPHALT, 0x707A8C, 0x606A7E, 3.), skin(PLANKS, 0x9A7450, 0x7C5A3C, 3.4), skin(STONE, 0xA8B2C6, 0x8C98AE, 4.).joint(0.8), skin(SNOW, 0xEEF4FE, 0xE2ECFA, 6.)],
    blow: 1.,
    kerb: Kerb::Stripes(0x2B78D0, 0xF2F6FC),
    rail: Rail::Boards(0x8A5A38, 0x74492C, 0x4E3220, 0xF4F8FF),
    deck: 0x8793A8,
    weather: SNOWFALL,
    dust: [0.88, 0.92, 1.],
    ..look::BASE
};

pub const FROSTFALL: TrackDef = TrackDef {
    name: "Frostfall Peak",
    blurb: "Climb through the pines, then glide off the summit",
    shoulder: 4.5,
    land: Land::Ridges(88.),
    look: &LOOK,
    place: frostfall,
    tune: Tune { bpm: 138., root: 62., chords: [0., 5., 9., 7., 0., 5., 2., 7.], seed: 33, kick: &[0, 8, 11], lead: Lead::Bells, perc: Perc::Sleigh, mode: LYDIAN, hook: &[(0, 4), (4, 8), (8, 7), (12, 6), (16, 4), (20, 6), (24, 3)], comp: Comp::Bows, low: Bassist::Upright, solo: Lead::Flute, ..BASE_TUNE },
    path: Path::Points(1.31, &[
        (0., 0., 12., 8.5, true),
        (80., 0., 12., 9.6, true),
        (165., 10., 16., 9.6, true),
        (204., 57., 24., 8.7, true),
        (176., 116., 32., 8., true),
        (128., 152., 43., 8., true),
        (76., 132., 52., 8., true),
        (34., 97., 58., 8., true),
        (-19., 113., 60., 8.5, true),
        (-48., 166., 54., 8.5, true),
        (-94., 204., 43., 8.5, true),
        (-155., 173., 31., 8., true),
        (-186., 118., 24., 8., true),
        (-146., 68., 21., 8., true),
        (-165., 12., 17., 9.3, true),
        (-128., -30., 13., 9.6, true),
        (-68., -22., 12., 8.5, true),
    ]),
    ramps: &[
        RampDef { at: 0.455, lat: 0., half: FULL, len: 11., h: 2.6 },
        RampDef { at: 0.93, lat: 0.45, half: 3., len: 9., h: 1.8 },
    ],
    blocks: &[(0.14, 0.), (0.69, 0.)],
    movers: &[(0.26, 0.8, 0.9), (0.28, 0.8, 1.2), (0.83, 0.75, 1.0)],
    glides: &[(0.455, 0.547)],
    hoops: &[(0.484, -0.8, 0.5), (0.498, 0.8, 2.), (0.529, -0.6, -1.), (0.536, 0.5, 0.)],
    ice: &[(0.355, 0.42), (0.585, 0.64), (0.735, 0.775)],
    bridges: &[(0.445, 0.55, 24.)],
    arches: &[0.38, 0.66, 0.75],
    shortcut: Some((1108., Route::Vault, Entry::Needle, "pine0")),
    boxes: &[(117., Lineup::Split), (320., Lineup::Left), (533., Lineup::Right), (720., Lineup::Left), (955., Lineup::Sweep), (1284., Lineup::Right)],
    pads: &[(117., 0.), (320., 0.52), (475., -0.41), (638., 0.), (901., 0.53), (1284., -0.46)],
    ..BASE
};

fn frostfall(x: &mut Ctx) {
    x.strings((0.055, 0.116), 18., &[0xE92F48, 0xFFF0C4, 0x1785D6], 0.);
    let t = x.t;
    // A frozen tarn in the hollow
    if let Some(&(p, r)) = x.clearings(1, true).first() {
        tarn(x, p, r);
    }
    ski_lift(x);
    x.tunnel(&["arch"], (0.655, 0.668), 11., 1.02, None);
    x.over("arch", 0.38, 1.02);
    x.over("arch", 0.75, 1.02);
    // Village by the start, lamps along its street
    x.row(&["cabin"], (0.91, 0.12), 26., 0., 7., 1.15);
    for k in 0..26 {
        let s = (-0.09 + 0.012 * (k / 2) as f32) * t.len;
        let f = t.frame(s);
        let p = t.point(s, if k % 2 == 0 { 1. } else { -1. } * (f.hw + t.shoulder + 1.2));
        x.place("lamppost", at(p - Vec3::Y * 0.4));
    }
    for k in 0..8 {
        x.prop("snowman", 0.02 + 0.123 * k as f32, if k % 2 == 0 { 1. } else { -1. }, 2., 1.1, 0.);
    }
    woods(x, 430);
}

/// Smooth ice in a hollow.
fn tarn(x: &mut Ctx, p: Vec3, r: f32) {
    let low = p.y + 1.2;
    let mut m = Mb::new();
    let c0 = m.vert(p.with_y(low), Vec3::Y, [0.; 2], hex(0x8FC9EC));
    let n = 40u32;
    for k in 0..n {
        let a = k as f32 / n as f32 * TAU;
        let q = r * (0.62 + 0.18 * noise(a.cos() * 2. + 5., a.sin() * 2. + 5., 0));
        m.vert(Vec3::new(p.x + a.cos() * q, low, p.z + a.sin() * q), Vec3::Y, [0.; 2], hex(0xCBE8FA));
    }
    for k in 0..n {
        m.idx.extend([c0, c0 + 1 + (k + 1) % n, c0 + 1 + k]);
    }
    x.solid(m, 0.08, 0.);
    x.keep.push((p, r * 0.7));
}

/// Gondolas from one corner of the map to the other.
fn ski_lift(x: &mut Ctx) {
    let t = x.t;
    let (lo, hi) = t.bounds();
    let (a, b) = (Vec2::new(lo.x + 20., hi.y + 25.), Vec2::new(hi.x - 10., lo.y - 25.));
    let n = 9;
    let tops: Vec<Vec3> = (0..=n)
        .map(|k| {
            let q = a.lerp(b, k as f32 / n as f32);
            // Nudge pylons out of the road
            let side = (b - a).perp().normalize();
            let q = (0..20).map(|j| q + side * j as f32 * 3. * if j % 2 == 0 { 1. } else { -1. }).find(|q| {
                let (d, i) = t.nearest(q.x, q.y);
                d > t.hw[i] + t.shoulder + 3. && t.aloft(q.x, q.y).is_none_or(|a| a.0 > 4.)
            });
            let q = q.unwrap_or(a);
            Vec3::new(q.x, t.terrain(q.x, q.y).max(t.pos[t.nearest(q.x, q.y).1].y) + 16., q.y)
        })
        .collect();
    let mut cable = Mb::new();
    for (k, p) in tops.iter().enumerate() {
        let dir = if k + 1 < tops.len() { tops[k + 1] - *p } else { *p - tops[k - 1] };
        let q = turned(yaw_of(dir));
        x.place("pylon", at(*p - Vec3::Y * 12.2).with_rotation(q));
        x.keep.push((*p, 3.));
        if k + 1 == tops.len() {
            continue;
        }
        let q2 = turned(yaw_of(if k + 2 < tops.len() { tops[k + 2] - tops[k + 1] } else { dir }));
        for s in [-3f32, 3.] {
            let (u, v) = (*p + q * Vec3::X * s, tops[k + 1] + q2 * Vec3::X * s);
            cable.tube(&[u, v], &[0.05], hex(0x20242C), 5);
            let (a, b) = if s > 0. { (u, v) } else { (v, u) };
            x.moving(if s > 0. { "gondola0" } else { "gondola1" }, at(u), Motion::Cable { a: a - Vec3::Y * 3.4, b: b - Vec3::Y * 3.4, phase: 0.3 * k as f32, rate: 5. / u.distance(v) });
        }
    }
    x.solid(cable, 0.5, 0.5).insert(NotShadowCaster);
}

fn woods(x: &mut Ctx, pines: usize) {
    x.wild(&["pine0", "pine1", "pine2"], pines, (2.6, 95.), (0.85, 1.7));
    x.wild(&["rock0", "rock1", "rock2"], 120, (1.8, 70.), (0.6, 3.2));
    x.wild(&["crystal0", "crystal1"], 70, (1.6, 30.), (0.8, 2.6));
    let min = x.level() + 0.8;
    crate::land::tufts(x, 60, 12., min, |m, p, r| {
        if r.f() < 0.5 {
            crate::land::blades(m, p, r, 7, 0.4, hex(0x9A8E6A), hex(0xE6DDB8));
        } else {
            let s = r.range(0.15, 0.5);
            m.sq(p, Vec3::new(s * 1.5, s * 0.5, s * 1.3), (1., 1.), Quat::IDENTITY, hex(0xFAFCFF), 9);
        }
    });
}

const FLOE_LOOK: Look = Look {
    packs: &["frost", "polar"],
    air: &[(Air::Wind, 0.5), (Air::Waves, 0.4)],
    top: (0x12306E, 0.95),
    horizon: (0x8ED0E8, 0.95),
    below: (0x3E7EA8, 0.7),
    sun: Vec3::new(-0.6, 0.24, 0.55),
    sun_col: (0xFFD8B0, 1.2),
    cloud: (0xE8D8F4, 1.1),
    cover: 0.34,
    stars: 0.6,
    aurora: 0.9,
    light: (7600., 0xFFE4D2),
    fog: 0x9FCBE4,
    fog_far: 900.,
    env: 1400.,
    exposure: 0.05,
    grow: (0.4, 1.4, 0.9),
    way: [skin(SNOW, 0xDCE8F6, 0xC4D8EE, 5.), skin(SLATE, 0x9FD0F0, 0xC8E8FA, 5.), skin(PLANKS, 0x9A7450, 0x7C5A3C, 3.4), skin(SNOW, 0xF2F6FF, 0xE2ECFA, 6.)],
    gloss: (0.6, 0.),
    paint: Paint::None,
    rail: Rail::Rope(0xE8432F, 0xF4F8FF),
    liquid: Some(Liquid { kind: Fluid::Water, deep: 0x0A3E6E, shallow: 0x58C0E0 }),
    weather: Weather { rate: 45., ..SNOWFALL },
    roll: Roll::Roam,
    ..LOOK
};

pub const FLOE: TrackDef = TrackDef {
    name: "Penguin Floe",
    blurb: "Hop between the floes and dodge the locals on their bellies",
    widths: &[(2., 4., 10.5), (5., 6., 7.9), (9.2, 11., 10.8)],
    path: Path::Corners(1.08, &[
        (-182., -10., 49., 4.),
        (-279., 68., 44., 5.),
        (-120., 149., 34., 8.),
        (-164., 282., 46., 10.),
        (-18., 332., 58., 16.),
        (27., 157., 34., 6.),
        (194., 256., 42., 6.),
        (257., 137., 50., 4.),
        (112., 68., 31., 4.),
        (165., -10., 33., 4.),
    ]),
    land: Land::Islands(-7.),
    look: &FLOE_LOOK,
    place: floe,
    tune: Tune { bpm: 142., root: 64., chords: [0., 5., 0., 7., 9., 5., 2., 7.], seed: 111, kick: &[0, 8, 11], bass: &[0, 4, 8, 12], lead: Lead::Bells, perc: Perc::Sleigh, mode: PENTA, hook: &[(0, 3), (2, 4), (4, 5), (8, 3), (10, 2), (12, 3), (16, 5), (18, 6), (20, 5), (24, 3), (26, 2)], comp: Comp::Pluck, beat: Drums::Pop, low: Bassist::Slap, solo: Lead::Chip, swing: 0.3, busy: true, ..BASE_TUNE },
    width: 9.,
    ramps: &[kicker(6.5, 0.4)],
    blocks: &[(14.5, 0.)],
    movers: &[(2.4, 0.8, 0.9), (2.7, 0.8, 1.2), (10.4, 0.8, 1.), (20.6, 0.75, 1.1)],
    machines: &[machine(12.17, 0., Act::Vent, 4., 0.), machine(10.7, -0.45, Act::Vent, 4., 0.5)],
    gaps: &[(4.4, 11.), (12.6, 11.)],
    glides: &[(8.12, 9.25)],
    hoops: &[(8.586, -0.6, 0.2), (9.094, -0.25, -0.5)],
    ice: &[(5.1, 5.9), (13., 14.), (16.2, 16.8), (20.12, 20.5)],
    bridges: &[(4.25, 4.8, 9.), (12.5, 12.95, 9.)],
    arches: &[1.5, 7.5, 15.5],
    surf: &[(5., 6., 1), (12.9, 14.1, 1), (16.1, 16.9, 1)],
    tide: (0., 0.),
    shortcut: Some((895., Route::Vault, Entry::Needle, "penguin0")),
    boxes: &[(136., Lineup::Split), (320., Lineup::Right), (685., Lineup::Left), (1120., Lineup::Right), (1301., Lineup::Sweep)],
    pads: &[(136., 0.), (352., 0.25), (594., 0.52), (753., -0.39), (1120., -0.5), (1496., 0.45)],
    halls: &[Hall { from: 1183., to: 1338., shape: Room::Cave, skin: Lining::Lake, hull: Hull::Mound, high: 13.5, grow: [8., 7.], dim: 0.6, cols: [0x5FB4E8, 0xE8F8FF, 0xBFE4F7], light: [0.45, 0.85, 1.], trims: &[Trim::Crystals(0x7FE0FF), Trim::Fish(0x1E4A78), Trim::Model("penguin0", false, 1.)] }],
    ..BASE
};

fn floe(x: &mut Ctx) {
    under_ice(x);
    x.tunnel(&["arch"], (15.96, 16.82), 13., 1.18, Some([0.34, 0.8, 1.]));
    x.arches("arch", 1.);
    let level = x.level();
    // Bergs and drifting ice all round
    for (k, p) in x.spots(120, 10., 130., |p| p.y < level - 3.).into_iter().enumerate() {
        let size = x.rng.range(0.7, 2.2);
        if !x.fits(p, 5. * size, 9. * size) {
            continue;
        }
        x.keep.push((p, 5. * size));
        let q = turned(x.rng.range(0., TAU));
        x.place(if k % 2 == 0 { "berg0" } else { "berg1" }, at(p.with_y(level - 0.5)).with_rotation(q).with_scale(Vec3::splat(size)));
    }
    x.afloat(&["floe"], 150, (3., 80.), (0.8, 2.2));
    x.leapers("tail", 1, 2.5, 1., 34., 1.);
    x.row(&["igloo"], (19.2, 0.9), 26., 0., 4., 1.3);
    x.row(&["sign"], (0.1, 19.9), 95., 1., 0.8, 1.);
    x.row(&["penguin0", "penguin1", "penguin1"], (0., 20.), 9., 0., 1.6, 1.);
    x.wild(&["penguin0", "penguin1"], 110, (2., 26.), (0.8, 1.2));
    x.wild(&["crystal0", "crystal1"], 60, (2., 30.), (0.8, 2.4));
    woods(x, 40);
}

/// Under the frozen lake: a whale going over, holes cut by anglers, and pillars of ice.
fn under_ice(x: &mut Ctx) {
    let sh = Shell::new(x.t, 0);
    let mid = (sh.h.from + sh.h.to) / 2.;
    // Dark from below, and paler underneath
    let mut w = Mb::new();
    let skin = hex(0x24506E);
    w.tube(&[Vec3::NEG_Z * 7., Vec3::NEG_Z * 6., Vec3::NEG_Z * 2.5, Vec3::Z * 2., Vec3::Z * 7., Vec3::Z * 9.5], &[0.5, 1.7, 2.5, 2.2, 0.8, 0.3], skin, 18);
    w.tint(0, |p, _, c| if p.y < -0.6 { mix_col(c, hex(0xCFE6EE), 0.75) } else { c });
    for side in [-1., 1.] {
        w.sq(Vec3::new(side * 1.7, 0.1, 10.4), Vec3::new(2., 0.16, 0.9), (1., 1.), turned(side * -0.45), skin, 14);
        w.sq(Vec3::new(side * 3.2, -0.9, -2.2), Vec3::new(2.1, 0.18, 0.8), (1., 1.), turned(side * -0.5) * Quat::from_rotation_z(side * -0.3), skin, 14);
    }
    let c = sh.p(mid, 0., sh.tall(mid) + 6.) + x.t.frame(mid).right * 24.;
    x.solid(w, 0.4, 0.).insert(Motion::Circle { c, r: 24., phase: 1.2, rate: 0.16 });
    let (mut m, mut g, mut b) = (Mb::new(), Mb::new(), Mb::new());
    for (k, s) in sh.along(26.).into_iter().enumerate() {
        for side in [-1., 1.] {
            // Pillars that never quite melted through
            let room = sh.aside(s, side);
            if room < 5. || (k % 2 == 0) == (side > 0.) {
                continue;
            }
            let p = |y: f32| sh.by(s, side, 2.4, y);
            let high = sh.tall(s) * 0.92;
            let pts: Vec<Vec3> = (0..=8).map(|i| p(high * i as f32 / 8.)).collect();
            m.tube(&pts, &[1.7, 1.15, 0.8, 0.66, 0.62, 0.7, 0.95, 1.5, 2.4], hex(0xBFEAFF), 7);
            cluster(&mut m, sh.by(s + 2.4, side, 1.7, 0.), Vec3::Y, 2.3, hex(0x8FDCFF), k as i32 + 70);
        }
        // Daylight falls through a hole in the ice, and a hook dangles from it
        if k % 2 == 1 {
            let x0 = if k % 4 == 1 { 0.45 } else { -0.45 };
            let top = sh.p(s, x0, sh.tall(s) * 0.93);
            m.torus(top, Quat::IDENTITY, 1.5, Vec2::new(0.3, 0.3), 1., hex(0xF2FBFF), (20, 8));
            let foot = sh.p(s, x0 * 0.8, 0.1);
            shaft(&mut b, top, foot - Vec3::Y * 2., (1.5, 3.4), [0.7, 1.2, 1.5, 0.3]);
            pool(&mut b, x.t, (s, x0 * 0.8 * sh.wide(s, x0)), (4., 4.), [0.6, 1.1, 1.4, 0.5]);
            let hook = top - Vec3::Y * 5.2;
            m.cyl(hook, top + Vec3::Y * 2., 0.025, hex(0xF6F2E8), 5);
            m.tube(&[hook, hook - Vec3::Y * 0.5, hook + Vec3::new(0.25, -0.75, 0.), hook + Vec3::new(0.5, -0.45, 0.)], &[0.05], hex(0xC8D2DA), 6);
            g.sq(hook + Vec3::Y * 0.5, Vec3::splat(0.3), (1., 1.), Quat::IDENTITY, [3., 0.5, 0.3, 1.], 10);
        }
    }
    x.solid(m, 0.16, 0.);
    x.glow(g);
    x.beam(b);
    for s in sh.along(60.) {
        for (name, side, scale) in [("igloo", 1., 1.), ("sign", -1., 1.)] {
            sh.stand(x, name, s, side, scale);
        }
    }
}
