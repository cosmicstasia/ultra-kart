//! High snow: pines, a ski village, and ice wherever it hurts.
use super::*;

pub const LOOK: Look = Look {
    packs: &["frost"],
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
    path: Path::Points(1.22, &[
        (0., 0., 12., 8.5, true),
        (80., 0., 12., 8.5, true),
        (150., 12., 14., 8., true),
        (196., 58., 18., 8., true),
        (192., 118., 23., 8., true),
        (145., 152., 28., 8., true),
        (92., 132., 33., 8., true),
        (45., 98., 37., 8., true),
        (-8., 108., 39., 8.5, true),
        (-42., 150., 37., 8.5, true),
        (-90., 188., 30., 8.5, true),
        (-150., 172., 26., 8., true),
        (-178., 118., 21., 8., true),
        (-146., 68., 18., 8., true),
        (-160., 14., 15., 8., true),
        (-128., -30., 13., 8., true),
        (-68., -22., 12., 8.5, true),
    ]),
    ramps: &[
        RampDef { at: 0.455, lat: 0., half: FULL, len: 11., h: 2.6 },
        RampDef { at: 0.93, lat: 0.45, half: 3., len: 9., h: 1.8 },
    ],
    pads: &[(0.06, 0.35), (0.2, -0.3), (0.435, 0.), (0.645, 0.35), (0.86, -0.35)],
    boxes: &[0.1, 0.33, 0.512, 0.79],
    blocks: &[(0.14, 0.), (0.69, 0.)],
    movers: &[(0.26, 0.8, 0.9), (0.28, 0.8, 1.2), (0.83, 0.75, 1.0)],
    glides: &[(0.455, 0.566)],
    hoops: &[(0.484, -0.8, 0.5), (0.498, 0.8, 2.), (0.529, -0.6, -1.), (0.545, 0.5, 0.)],
    ice: &[(0.355, 0.42), (0.585, 0.64), (0.735, 0.775)],
    bridges: &[(0.445, 0.568, 24.)],
    arches: &[0.38, 0.66, 0.75],
    ..BASE
};

fn frostfall(x: &mut Ctx) {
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
