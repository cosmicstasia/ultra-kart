//! Coral Coast: a harbour town, a lighthouse headland, sea caves, and sand that the tide takes back.
use super::*;

/// Parts of the lap, as fractions of it.
const CAVE: (f32, f32) = (0.405, 0.487);
const REEF: (f32, f32) = (0.575, 0.695);
const BEACH: (f32, f32) = (0.825, 0.93);

pub const LOOK: Look = Look {
    packs: &["coast"],
    air: &[(Air::Waves, 0.7), (Air::Birds, 0.25)],
    land: [skin(SAND, 0xEBCD90, 0xDDB678, 5.), skin(GRASS, 0x79BF45, 0x3F9A3E, 4.), skin(ROCK, 0xD0BA9A, 0xA39A88, 11.), skin(STONE, 0xA9A196, 0x8E8A88, 4.).joint(1.)],
    grow: (2.65, 4.35, 1.),
    way: [skin(ASPHALT, 0x666B78, 0x585C6A, 3.), skin(PLANKS, 0xC79A68, 0xAE8258, 3.4), skin(STONE, 0x9C9890, 0x86868C, 4.).joint(1.), skin(SAND, 0xEBCD90, 0xDDB678, 5.)],
    blow: 0.92,
    liquid: Some(Liquid { kind: Fluid::Water, deep: 0x0B4F80, shallow: 0x35D0C2 }),
    dust: [0.75, 0.66, 0.45],
    roll: Roll::Scuttle,
    ..look::BASE
};

pub const CORAL: TrackDef = TrackDef {
    name: "Coral Coast",
    blurb: "Race the tide, which swallows the low road lap by lap",
    shoulder: 5.,
    land: Land::Coast { cliffs: 6. },
    look: &LOOK,
    place: build,
    path: Path::Points(1.18, &[
        (-62., 2., 4., 9.5, true),
        (0., 0., 4., 10.6, true),
        (66., 0., 4.2, 11.1, true),
        (122., -8., 5., 9.7, true),
        (165., -43., 8., 9., true),
        (161., -91., 13., 8.5, true),
        (138., -123., 17., 8.5, true),
        (150., -167., 21., 8.5, true),
        (134., -212., 23., 8.5, true),
        (94., -217., 22., 8.5, true),
        (70., -181., 19., 8., true),
        (76., -142., 16., 8., true),
        (62., -104., 12.5, 8., true),
        (24., -84., 9.5, 8., true),
        (-14., -94., 5.5, 10., true),
        (-34., -130., 2.8, 12., true),
        (-42., -172., 2.6, 15., true),
        (-66., -212., 2.6, 15., true),
        (-108., -226., 2.7, 12.5, true),
        (-150., -206., 3.6, 9., true),
        (-168., -166., 4., 9., true),
        (-152., -128., 3.6, 10., true),
        (-160., -86., 3.2, 15., true),
        (-168., -42., 3.2, 15., true),
        (-156., -2., 3.4, 11.5, true),
        (-116., 10., 3.8, 9.5, true),
    ]),
    ramps: &[
        RampDef { at: 0.492, lat: 0., half: FULL, len: 11., h: 2.5 },
        RampDef { at: 0.762, lat: -0.45, half: 3., len: 9., h: 1.8 },
        // One on each side of the split
        RampDef { at: 0.872, lat: -0.5, half: 3.4, len: 9., h: 1.7 },
        RampDef { at: 0.868, lat: 0.62, half: 3.2, len: 10., h: 2.3 },
    ],
    blocks: &[(0.105, 0.)],
    movers: &[(0.255, 0.7, 0.8), (0.43, 0.7, 0.9), (0.455, 0.7, 1.15), (0.735, 0.75, 1.)],
    glides: &[(0.492, 0.573)],
    hoops: &[(0.516, -0.5, 0.), (0.531, 0.6, 1.8), (0.549, -0.1, -1.2)],
    bridges: &[(0.4915, 0.5745, 18.)],
    tidal: &[
        Tidal { from: 0.575, to: 0.695, kind: Low::Sides, drop: 1.95 },
        Tidal { from: 0.825, to: 0.93, kind: Low::Right, drop: 2.72 },
    ],
    surf: &[(0.947, 0.143, 2)],
    paved: &[(0.947, 0.143)],
    tide: (-0.35, 1.75),
    tune: Tune { root: 60., chords: [0., 5., 7., 5., 9., 5., 2., 7.], seed: 21, kick: &[0, 6, 8, 14], bass: &[0, 3, 6, 8, 11, 14], lead: Lead::Bells, perc: Perc::Shaker, hook: &[(0, 4), (3, 5), (6, 4), (8, 2), (11, 4), (14, 5), (16, 7), (22, 6), (24, 4)], comp: Comp::Strum, beat: Drums::Clave, low: Bassist::Slap, solo: Lead::Flute, busy: true, ..BASE_TUNE },
    boxes: &[(95., Lineup::Split), (321., Lineup::Right), (757., Lineup::Left), (954., Lineup::Sweep), (1180., Lineup::Right), (1361., Lineup::Left)],
    pads: &[(95., 0.), (294., -0.45), (683., 0.), (868., 0.7), (919., 0.69), (934., 0.), (1212., 0.58), (1291., 0.58), (1361., 0.51)],
    ..BASE
};

fn build(x: &mut Ctx) {
    sails(x, 0.148, 4, [0x08BACA, 0xFF674C, 0xFFCD3E]);
    town(x);
    headland(x);
    x.tunnel(&["cave0", "cave1", "cave0", "cave2", "cave2", "cave2", "cave0", "cave1"], CAVE, 9., 1., Some([1., 0.45, 0.14]));
    lanterns(x);
    reef(x);
    beach(x);
    wild(x);
}

/// Along the walls of the caves, except where they open on the cove.
fn lanterns(x: &mut Ctx) {
    let (a, b) = (CAVE.0 * x.t.len, CAVE.1 * x.t.len);
    let n = ((b - a) / 18.) as usize;
    for k in 0..n {
        let s = a + (k as f32 + 0.5) * (b - a) / n as f32;
        let f = x.t.frame(s);
        for side in [-1f32, 1.] {
            let p = x.t.point(s, side * (f.hw + x.t.shoulder - 0.4)) + Vec3::Y * 2.6;
            x.place("lantern", at(p).with_rotation(turned(yaw_of(f.right * -side))));
        }
    }
}

fn at_(p: Vec3, side: f32) -> Transform {
    at(p).with_rotation(turned(if side > 0. { 0. } else { PI }))
}

fn town(x: &mut Ctx) {
    let t = x.t;
    let names = ["shop0", "house0", "shop1", "house1", "shop2", "house2"];
    // Two rows climbing the hill
    for row in 0..3 {
        let mut s = (0.947 - 1.) * t.len + row as f32 * 6.;
        let mut k = row * 2;
        while s < 0.15 * t.len {
            let at = (s / t.len).rem_euclid(1.);
            let off = [8.5, 24., 41.][row] + x.rng.range(0., 1.6);
            let mut tr = x.beside(at, -1., off);
            // Leave room for the grandstand
            let stand = row == 0 && (12. ..38.).contains(&s);
            let (d, _) = t.nearest(tr.translation.x, tr.translation.z);
            if !stand && d > 19. {
                tr.scale = Vec3::splat(1.15 + 0.12 * x.rng.f());
                tr.translation.y -= 0.3;
                x.keep.push((tr.translation, 8.));
                x.place(names[k % 6], tr);
            }
            k += 1;
            s += 11.5 + x.rng.range(0., 2.5);
        }
    }
    x.strings((0.952, 0.138), 0.031 * t.len, &[0xFF5A4E, 0xFFFFFF, 0x20A7C9, 0xFFC93A, 0x46B96B], 0.);
    // The quay: lamps, stalls, stacks of cargo, and jetties with boats alongside
    for k in 0..12 {
        let at = (0.956 + k as f32 * 0.0155).fract();
        let tr = x.beside(at, 1., 0.9);
        x.place("lamp", tr);
        let s = at * t.len;
        if (26. ..74.).contains(&s) || at > 0.97 && s < t.len - 40. {
            continue;
        }
        let mut tr = x.beside(at + 0.007, 1., 3.2);
        tr.translation.y = t.pos[t.at(s)].y;
        if at < 0.12 || at > 0.95 {
            x.place(["stall0", "crates", "stall1", "nets"][k % 4], tr);
        }
    }
    for (k, spot) in [0.962f32, 0.99, 0.03, 0.062, 0.095, 0.124].into_iter().enumerate() {
        let f = t.frame(spot * t.len);
        let edge = f.hw + t.shoulder + 6.;
        let q = Quat::from_rotation_y(yaw_of(f.right));
        for n in 0..3 {
            let p = (f.pos + f.right * (edge + n as f32 * 7.8)).with_y(2.75);
            x.place("jetty", at_(p, 1.).with_rotation(q));
        }
        for side in [-1f32, 1.] {
            let p = (f.pos + f.right * (edge + 6. + x.rng.range(0., 9.)) + f.tan * side * 4.6).with_y(0.);
            let yaw = yaw_of(f.right) + x.rng.range(-0.1, 0.1) + if side > 0. { PI } else { 0. };
            let e = x.place(["trawler", "rowboat", "boat"][(k * 2 + (side > 0.) as usize) % 3], at(p));
            x.c.entity(e).insert(Motion::Float { base: p, yaw, rate: 0.9 });
            x.keep.push((p, 6.));
        }
    }
    // Gulls wheel over the harbour
    for k in 0..9 {
        let f = t.frame(k as f32 * 31. - 60.);
        let c = f.pos + f.right * x.rng.range(4., 34.) + Vec3::Y * x.rng.range(11., 22.);
        let e = x.place("gull", at(c));
        x.c.entity(e).insert((Motion::Circle { c, r: x.rng.range(7., 16.), phase: x.rng.range(0., TAU), rate: x.rng.range(0.35, 0.6) }, NotShadowCaster));
    }
}

fn headland(x: &mut Ctx) {
    let t = x.t;
    // Inside the hairpin
    let c = (t.pos[t.at(0.31 * t.len)] + t.pos[t.at(0.41 * t.len)]) / 2.;
    let p = c.with_y(t.terrain(c.x, c.z) - 0.5);
    let q = x.facing(p);
    x.place("lighthouse", at(p).with_rotation(q).with_scale(Vec3::splat(1.9)));
    x.keep.push((p, 9.));
    for (at, side, name) in [(0.215, -1., "house1"), (0.232, -1., "house2"), (0.268, 1., "house0")] {
        let mut tr = x.beside(at, side, 9.);
        if tr.translation.y < 3. || t.nearest(tr.translation.x, tr.translation.z).0 < 19. {
            continue;
        }
        tr.scale = Vec3::splat(1.2);
        x.keep.push((tr.translation, 8.));
        x.place(name, tr);
    }
    // The big wheel stands in the widest open ground inland
    if let Some(&(p, r)) = x.clearings(1, true).first() {
        let k = (r / 9.).clamp(1., 2.4);
        let q = x.facing(p);
        x.place("ferris", at(p).with_rotation(q).with_scale(Vec3::splat(k)));
        let e = x.place("ferris.rotor", at(p + Vec3::Y * 12.5 * k).with_rotation(q).with_scale(Vec3::splat(k)));
        x.c.entity(e).insert(Motion::Spin { axis: Vec3::Z, rate: 0.16 });
        x.keep.push((p, 14. * k));
    }
}

/// The causeway: rock pools and a wreck, with dolphins out in the cove.
fn reef(x: &mut Ctx) {
    let t = x.t;
    let len = t.len;
    for k in 0..70 {
        let s = (REEF.0 + (REEF.1 - REEF.0) * x.rng.f()) * len;
        let f = t.frame(s);
        let side = if x.rng.f() < 0.5 { -1. } else { 1. };
        let d = side * (f.hw + t.shoulder + 0.8 + 9. * x.rng.f().powi(2));
        let p = f.pos + f.right * d;
        let p = p.with_y(t.terrain(p.x, p.z) - 0.05);
        let q = Quat::from_rotation_y(x.rng.range(0., TAU));
        let name = ["coral0", "coral1", "kelp", "coral2", "starfish", "kelp"][k % 6];
        let k = x.rng.range(0.8, 1.6);
        x.place(name, at(p).with_rotation(q).with_scale(Vec3::splat(k)));
    }
    // Shells and starfish lie on the sand itself, flat enough to drive over
    for k in 0..46 {
        let (z, side) = if k % 2 == 0 { (REEF, if k % 4 == 0 { 1. } else { -1. }) } else { (BEACH, 1.) };
        let s = mix(z.0 + 0.018, z.1 - 0.018, x.rng.f()) * len;
        let d = side * x.rng.range(10., t.frame(s).hw + 3.);
        let q = Quat::from_rotation_y(x.rng.range(0., TAU));
        let size = x.rng.range(0.6, 1.1);
        x.place(["starfish", "shell"][k / 2 % 2], at(t.point(s, d) + Vec3::Y * 0.01).with_rotation(q).with_scale(Vec3::splat(size)));
    }
    let f = t.frame(0.60 * len);
    let wreck = f.pos + f.right * (f.hw + t.shoulder + 26.);
    x.place("wreck", at(wreck.with_y(-1.2)).with_rotation(Quat::from_rotation_y(yaw_of(f.tan) + 0.9) * Quat::from_rotation_z(0.24)).with_scale(Vec3::splat(1.5)));
    x.keep.push((wreck, 14.));
    let mid = t.frame(0.555 * len).pos.lerp(t.frame(0.44 * len).pos, 0.5) + f.tan * 40.;
    for k in 0..5 {
        let a = k as f32 * 1.3;
        let from = mid + Vec3::new(a.cos() * 9., 0., a.sin() * 9. - 20.);
        let e = x.place("dolphin", at(from));
        x.c.entity(e).insert((Motion::Leap { from, to: from + Vec3::new(5., 0., -11.), high: 3.6, every: 5.5, phase: k as f32 * 0.35 }, NotShadowCaster));
    }
    // Buoys mark the channel beside the causeway and the beach
    for k in 0..22 {
        let at_ = if k < 12 { mix(REEF.0, REEF.1, k as f32 / 11.) } else { mix(BEACH.0, BEACH.1, (k - 12) as f32 / 9.) };
        let f = t.frame(at_ * len);
        let p = (f.pos + f.right * (f.hw + t.shoulder + 16. + 6. * (k % 2) as f32)).with_y(0.);
        let e = x.place("buoy", at(p));
        x.c.entity(e).insert(Motion::Float { base: p, yaw: 0., rate: 1.7 });
    }
    // Sea stacks guard the way in
    for (at_, off, k) in [(0.36, 34., 1.5), (0.33, 46., 1.1), (0.24, 40., 1.3), (0.715, 44., 1.4), (0.74, 62., 1.9), (0.2, 62., 1.7)] {
        let f = t.frame(at_ * len);
        let p = f.pos + f.right * (f.hw + off);
        if t.terrain(p.x, p.z) > 0. {
            continue;
        }
        let q = Quat::from_rotation_y(x.rng.range(0., TAU));
        x.place(if k > 1.35 { "stack0" } else { "stack1" }, at(p.with_y(-4.)).with_rotation(q).with_scale(Vec3::splat(k)));
        x.keep.push((p, 9. * k));
    }
}

fn beach(x: &mut Ctx) {
    let t = x.t;
    let len = t.len;
    let (a, b) = (BEACH.0 * len + 24., BEACH.1 * len - 24.);
    let n = ((b - a) / 13.) as usize;
    for k in 0..=n {
        let s = a + (b - a) * k as f32 / n as f32;
        let f = t.frame(s);
        let p = f.pos + f.right * WALL_AT + Vec3::Y * 0.8;
        if k == 0 || k == n {
            x.place("signpost", at(p - Vec3::Y * 0.8).with_rotation(Quat::from_rotation_y(yaw_of(f.tan))));
        } else if k % 2 == 0 {
            x.place("lamp", at(p).with_rotation(Quat::from_rotation_y(yaw_of(f.right))));
        } else {
            let q = Quat::from_rotation_y(x.rng.range(0., TAU));
            x.place(["palm0", "palm2"][k / 2 % 2], at(p).with_rotation(q).with_scale(Vec3::splat(0.85)));
        }
    }
    // Bars and board racks along the boardwalk, with the beach across the road
    for (k, at) in [0.838f32, 0.858, 0.88, 0.902, 0.92].into_iter().enumerate() {
        let mut tr = x.beside(at, -1., 6.);
        tr.scale = Vec3::splat(1.2);
        x.keep.push((tr.translation, 6.));
        x.place(["tikibar", "boards", "shop1", "tikibar", "boards"][k], tr);
    }
    for (at, off, name) in [(0.845, 5., "tower"), (0.9, 5., "tower"), (0.857, 4., "castle"), (0.888, 3.4, "castle"), (0.873, 6., "rowboat"), (0.915, 5., "boards")] {
        let tr = x.beside(at, 1., off);
        x.keep.push((tr.translation, 4.));
        x.place(name, tr);
    }
    // The village chicane between causeway and beach
    for (k, at) in [0.727f32, 0.752, 0.776, 0.8].into_iter().enumerate() {
        for side in [-1f32, 1.] {
            let mut tr = x.beside(at, side, 9.);
            if tr.translation.y < 1.9 || t.nearest(tr.translation.x, tr.translation.z).0 < 19. {
                continue;
            }
            tr.scale = Vec3::splat(1.15);
            x.keep.push((tr.translation, 8.));
            x.place(["house2", "shop0", "house0", "shop2"][(k + (side > 0.) as usize) % 4], tr);
        }
    }
}

/// Trees, rocks and grass over whatever ground is left.
fn wild(x: &mut Ctx) {
    let keep = x.keep.clone();
    let free = move |p: Vec3| keep.iter().all(|k| (k.0 - p).with_y(0.).length() > k.1);
    x.scatter(&["palm0", "palm1", "palm2"], 230, (2.4, 42.), (0.85, 1.35), |p| p.y > 1.9 && p.y < 26. && free(p));
    x.scatter(&["tree"], 170, (9., 100.), (0.9, 1.8), |p| p.y > 5. && free(p));
    x.scatter(&["bush"], 190, (1.4, 26.), (0.7, 1.4), |p| p.y > 2.6 && free(p));
    x.scatter(&["rock0", "rock1", "rock2"], 170, (1.8, 60.), (0.5, 2.8), |p| p.y > -3. && free(p));
    x.scatter(&["umbrella0", "umbrella1", "umbrella2"], 46, (3.5, 24.), (0.9, 1.1), |p| p.y > 1.2 && p.y < 2.9 && free(p));
    x.balloons(5);
    x.grass(480, 14., 0.44, (0x2F7A2C, 0xA6D957), &[0xFF5D73, 0xFFD23F, 0xFFFFFF, 0xC77DFF]);
}

const NIGHT: Look = Look {
    air: &[(Air::Waves, 0.6), (Air::Crickets, 0.4)],
    top: (0x0C1438, 1.),
    horizon: (0x6A4A9A, 0.85),
    below: (0x142244, 0.8),
    sun: Vec3::new(0.5, 0.34, -0.62),
    disc: 0.9965,
    sun_col: (0xFFF2D0, 1.1),
    cloud: (0x4A3E78, 0.7),
    cover: 0.42,
    stars: 1.8,
    light: (5200., 0xC4CCFF),
    fog: 0x3E3A78,
    fog_sun: (0xE0D0FF, 0.2),
    fog_far: 700.,
    env: 4000.,
    exposure: 0.25,
    bloom: 0.24,
    gloss: (0.6, 0.),
    liquid: Some(Liquid { kind: Fluid::Water, deep: 0x0A1E4E, shallow: 0x2E7EA8 }),
    weather: Weather { rate: 12., ..FIREFLIES },
    ..LOOK
};

pub const MARINA: TrackDef = TrackDef {
    name: "Moonlit Marina",
    blurb: "Race round the harbor by lamplight and jump the open drawbridge",
    widths: &[(3., 5., 10.), (7.9, 8.9, 7.6), (11.9, 13.6, 10.4)],
    path: Path::Corners(1.15, &[
        (-210., 0., 49., 4.),
        (-258., 145., 37., 5.),
        (-109., 115., 32., 7.),
        (-60., 288., 45., 14.),
        (140., 221., 52., 12.),
        (68., 100., 29., 6.),
        (211., 83., 34., 5.),
        (208., 0., 36., 4.),
    ]),
    land: Land::Coast { cliffs: 99. },
    look: &NIGHT,
    place: marina,
    tune: Tune { bpm: 124., root: 62., chords: [0., 9., 5., 7., 4., 9., 2., 7.], seed: 107, kick: &[0, 8, 10], bass: &[0, 6, 8, 14], lead: Lead::MusicBox, perc: Perc::Shaker, hook: &[(0, 7), (4, 6), (6, 4), (10, 5), (16, 4), (20, 2), (24, 3), (28, 4)], comp: Comp::Pluck, beat: Drums::Clave, low: Bassist::Upright, solo: Lead::Bells, swing: 0.2, ..BASE_TUNE },
    ramps: &[kicker(6.5, 0.4), kicker(14.5, -0.4), kicker(16.3, 0.45)],
    blocks: &[(4.6, 0.), (12.4, 0.)],
    movers: &[(2.4, 0.8, 0.9), (2.7, 0.8, 1.1), (10.6, 0.8, 1.), (16.65, 0.8, 1.1)],
    machines: &[machine(12.65, 0.45, Act::Spring, 1., 0.)],
    gaps: &[(8.42, 12.)],
    bridges: &[(8.3, 8.8, 10.)],
    arches: &[],
    surf: &[(16., 2.9, 2), (8.25, 8.85, 1), (10., 12., 1)],
    paved: &[(13.6, 3.6)],
    tide: (0.4, 0.4),
    shortcut: Some((1304., Route::Cache, Entry::Needle, "crates")),
    boxes: &[(163., Lineup::Sweep), (412., Lineup::Right), (724., Lineup::Split), (951., Lineup::Left), (1201., Lineup::Right)],
    pads: &[(114., -0.55), (412., -0.45), (574., 0.45), (781., 0.), (951., 0.46), (1410., -0.48)],
    ..BASE
};

fn marina(x: &mut Ctx) {
    drawbridge(x);
    sails(x, 11.04, 4, [0x167C93, 0xF87A46, 0x458CCC]);
    let level = x.level();
    x.town(&["shop0", "house0", "shop1", "house1", "shop2", "house2"], (13.8, 3.4), 2, 7., 1.15);
    x.street("lamp", (0., 17.), 24., Some(([1., 0.66, 0.34], 1_900_000.)));
    x.strings((14., 3.), 30., &[0xFFB040, 0xFF6A5A, 0x6AC8FF, 0xFFE08A], 2.8);
    x.row(&["stall0", "crates", "stall1", "nets"], (14.2, 3.), 15., 0., 1.2, 1.);
    x.landmarks(&["lighthouse"], false, 1.6);
    if let Some(&(p, r)) = x.clearings(1, true).first() {
        let k = (r / 9.).clamp(1., 2.);
        let q = x.facing(p);
        x.keep.push((p, 12. * k));
        x.turning("ferris", at(p).with_rotation(q).with_scale(Vec3::splat(k)), Vec3::Y * 12.5, 0.16);
    }
    // Boats all along the front, and a few riding at anchor
    for k in 0..46 {
        let at_ = x.t.to_at((k as f32 + 0.5) / 46.);
        let f = x.t.frame(x.s(at_));
        let p = (f.pos - f.right * (f.hw + x.t.shoulder + 22. + 14. * (k % 3) as f32)).with_y(level);
        if x.t.terrain(p.x, p.z) > level - 1.2 || !x.fits(p, 5., 6.) {
            continue;
        }
        x.keep.push((p, 6.));
        let yaw = yaw_of(f.right) + x.rng.range(-0.4, 0.4);
        x.moving(["trawler", "rowboat", "boat"][k % 3], at(p), Motion::Float { base: p.with_y(0.), yaw, rate: 0.9 });
    }
    x.afloat(&["boat", "buoy", "rowboat", "trawler"], 60, (8., 90.), (0.9, 1.3));
    x.leapers("dolphin", 4, 0.6, -1., 40., 1.);
    wild(x);
}

/// The bascule's lifting frames stand outside the playable deck. The two
/// halves leave the gap and the landing visible between the pulleys.
fn drawbridge(x: &mut Ctx) {
    let (mut steel, mut lights) = (Mb::new(), Mb::new());
    let t = x.t;
    let lip = x.s(8.42) + 10.;
    let blue = hex(0x217DA0);
    let ivory = hex(0xFFEBD2);
    for (s, dir) in [(lip - 7., 1.), (lip + 20., -1.)] {
        let f = t.frame(s);
        let q = turned(yaw_of(f.tan));
        let width = f.hw + t.shoulder + 1.65;
        for side in [-1., 1.] {
            let p = |h, u| t.point(s, side * width) + Vec3::Y * h + f.tan * (dir * u);
            steel.cube(p(4., 0.), Vec3::new(0.83, 9., 1.1), q, blue);
            for j in 0..4 {
                steel.cube(p(2. + 2.7 * j as f32, 0.), Vec3::new(0.91, 0.4, 1.18), q, ivory);
            }
            steel.cyl(p(0., -6.), p(9., 0.), 0.42, blue, 10);
            let hub = p(13.2, 0.);
            steel.cyl(hub - f.right, hub + f.right, 1.5, ivory, 20);
            for edge in [-1., 1.] {
                steel.cyl(hub + f.right * edge, hub + f.right * 1.2 * edge, 0.85, blue, 16);
            }
            for (end, h) in [(-9f32, 0.), (6., 2.)] {
                steel.cyl(p(13.6, end.signum() * 1.15), p(h, end), 0.12, ivory, 8);
            }
            for h in [4., 6., 8.] {
                lights.sq(p(h, -dir * 1.22), Vec3::splat(0.4), (1., 1.), q, [8., 2., 0.22, 1.], 12);
            }
            lights.sq(p(14.95, 0.), Vec3::splat(0.44), (1., 1.), q, [7., 0.1, 0.18, 1.], 10);
        }
    }
    x.solid(steel, 0.32, 0.36);
    x.glow(lights);
}
