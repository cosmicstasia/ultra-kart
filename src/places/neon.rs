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
    blurb: "Midnight in the clouds, and a flight between the towers",
    shoulder: 0.,
    steep: 9.,
    land: Land::Void,
    look: &LOOK,
    place: skyway,
    tune: Tune { bpm: 154., root: 54., minor: true, chords: [0., 8., 3., 10., 0., 8., 5., 7.], seed: 90, kick: FOUR, bass: OFFBEAT, busy: true, lead: Lead::Saws, mode: MINOR, hook: &[(0, 7), (6, 6), (12, 4), (16, 5), (22, 4), (28, 2)], comp: Comp::Arp, beat: Drums::Clap, solo: Lead::Chip, ..BASE_TUNE },
    path: Path::Points(1.35, &[
        (0., 0., 20., 9., true),
        (90., 0., 20., 9., true),
        (160., 20., 22., 9., true),
        (190., 80., 26., 8.5, true),
        (150., 130., 30., 8.5, true),
        (82., 122., 33., 8.5, false),
        (32., 72., 36., 8.5, false),
        (8., 0., 38., 8., true),
        (-10., -70., 36., 8., true),
        (-60., -112., 32., 8.5, true),
        (-130., -102., 30., 8.5, true),
        (-168., -46., 26., 8.5, true),
        (-142., 8., 22., 8.5, false),
        (-75., 6., 20., 9., true),
    ]),
    ramps: &[
        RampDef { at: 0.40, lat: 0., half: FULL, len: 10., h: 2.2 },
        RampDef { at: 0.495, lat: 0., half: FULL, len: 11., h: 2.6 },
        RampDef { at: 0.92, lat: 0.45, half: 3., len: 9., h: 1.8 },
    ],
    pads: &[(0.07, 0.4), (0.24, -0.45), (0.385, 0.), (0.48, 0.), (0.88, -0.4)],
    boxes: &[0.12, 0.34, 0.552, 0.85],
    blocks: &[(0.17, 0.), (0.66, 0.)],
    movers: &[(0.29, 0.75, 0.8), (0.72, 0.75, 1.0), (0.74, 0.75, 1.3)],
    gaps: &[(0.4075, 12.)],
    glides: &[(0.495, 0.605)],
    hoops: &[(0.522, 0.9, 1.5), (0.538, -0.9, -1.), (0.566, 0.7, 2.), (0.582, -0.4, -1.)],
    ..BASE
};

fn skyway(x: &mut Ctx) {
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
        m.torus(f.pos + Vec3::Y * 1.5, q, f.hw + x.t.shoulder + 2.6, Vec2::splat(0.16), 1., c, (56, 8));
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
    path: Path::Corners(1.12, &[
        (210., 0., 27., 12.),
        (210., 112., 25., 8.),
        (62., 112., 27., 1.),
        (62., -108., 27., 1.),
        (-48., -108., 25., 3.),
        (-48., -198., 25., 6.),
        (-150., -198., 25., 8.),
        (-150., -102., 25., 8.),
        (-240., -102., 25., 10.),
        (-240., 0., 27., 12.),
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
    movers: &[(2.5, 0.8, 1.1), (10.5, 0.8, 1.2), (14.5, 0.75, 1.3)],
    machines: &[machine(4.4, 0., Act::Cross, 6., 0.), machine(8.5, 0., Act::Cross, 6., 0.5), machine(12.35, 0., Act::Cross, 7., 0.3), machine(6.75, 0., Act::Spring, 1., 0.)],
    gaps: &[(16.45, 10.)],
    bridges: &[(0.12, 0.66, 11.), (16.3, 16.85, 6.)],
    surf: &[(6., 10., 2)],
    ..BASE
};

fn metro(x: &mut Ctx) {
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
