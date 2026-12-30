//! The road itself, and everything on and along it that a track's definition asks for.
use crate::{ctx::*, geom::*, land::*, look::*, materials::*, models::GLOW, track::*, util::*, world::*};
use bevy::{light::NotShadowCaster, prelude::*};
use std::f32::consts::{PI, TAU};

/// Turn a quad to face the right way on the left-hand side.
fn flip(q: &mut [Vec3; 4], yes: bool) {
    if yes {
        q.swap(0, 1);
        q.swap(2, 3);
    }
}
fn lit(c: [f32; 3]) -> Col {
    [c[0], c[1], c[2], 1.]
}

/// The driving surface. Vertex colours choose between the look's surfaces.
pub fn road(x: &mut Ctx) {
    let t = x.t;
    let skin = x.way.clone();
    for (a, b) in chunks(t.n) {
        // Split roads change surface across their width
        let w = if (a..=b).any(|i| t.tidal(i as f32 * t.ds).is_some()) { 37 } else { 13 };
        let across = |f: &Frame, j: usize| ((j as f32 / (w - 1) as f32 * 2. - 1.) * f.hw, 0.);
        let m = sweep(t, a, b, across, w, |s, _, q, _| [q.0, s], |s, j| {
            let u = j as f32 / (w - 1) as f32;
            let c = t.paving(s, (u * 2. - 1.) * t.frame(s).hw);
            [c[0], c[1], c[2], u]
        });
        x.pave(m, &skin);
    }
}

pub fn pads(x: &mut Ctx) {
    let t = x.t;
    // Boost pads: chevrons that bloom
    let glow = x.std(StandardMaterial { unlit: true, depth_bias: 60., ..default() });
    let base = x.std(StandardMaterial { base_color: Color::srgb(0.05, 0.06, 0.1), perceptual_roughness: 0.3, depth_bias: 30., ..default() });
    for &(ps, pd) in &t.pads {
        let p = |s: f32, d: f32, y: f32| t.point(ps + s, pd + d) + Vec3::Y * y;
        let mut b = Mb::new();
        for k in 0..4 {
            let s = k as f32 * 1.25;
            b.quad([p(s, -1.9, 0.02), p(s, 1.9, 0.02), p(s + 1.25, 1.9, 0.02), p(s + 1.25, -1.9, 0.02)], [[0.; 2]; 4], [1.; 4]);
        }
        x.put(b.mesh(), &base).insert(NotShadowCaster);
        let mut g = Mb::new();
        for k in 0..3 {
            let s = 0.35 + k as f32 * 1.4;
            let c = [7. + k as f32 * 2., 2.2 + k as f32, 0.15, 1.];
            for d in [-1f32, 1.] {
                let mut q = [p(s, d * 1.6, 0.05), p(s + 1.1, 0., 0.05), p(s + 1.8, 0., 0.05), p(s + 0.7, d * 1.6, 0.05)];
                if d > 0. {
                    q.swap(0, 1);
                    q.swap(2, 3);
                }
                g.quad(q, [[0.; 2]; 4], c);
            }
        }
        x.put(g.mesh(), &glow).insert(NotShadowCaster);
    }
}

/// Kerbs, the start line, boost pads, ramps and ice.
pub fn features(x: &mut Ctx) {
    let t = x.t;
    // Doubled rings keep the stripes crisp
    let stripe = |s: f32| ((s / 3.).floor() as i64).rem_euclid(2) == 0;
    for side in if x.look.kerb == Kerb::None { vec![] } else { vec![-1f32, 1.] } {
        for (a, b) in chunks(t.n) {
            let mut m = Mb::new();
            for i in a..b {
                let s = i as f32 * t.ds;
                // Sand needs no kerb
                if t.gap[i] || t.low(s, side * t.hw[i]) > 0.3 {
                    continue;
                }
                let pt = |s: f32, d: f32, y: f32| t.point(s, side * (t.frame(s).hw + d)) + Vec3::Y * y;
                let (c, prof): (Col, &[(f32, f32)]) = match x.look.kerb {
                    Kerb::Glow(l, r) => (lit(if side < 0. { l } else { r }), &[(-0.35, 0.02), (0.0, 0.06), (0.05, -0.5)]),
                    Kerb::Stripes(p, q) => (hex(if stripe(s) { p } else { q }), &[(-0.55, 0.015), (-0.3, 0.07), (0.25, 0.07), (0.45, -0.05)]),
                    Kerb::None => continue,
                };
                let e = s + t.ds;
                for w in prof.windows(2) {
                    let mut q = [pt(s, w[0].0, w[0].1), pt(s, w[1].0, w[1].1), pt(e, w[1].0, w[1].1), pt(e, w[0].0, w[0].1)];
                    flip(&mut q, side < 0.);
                    m.quad(q, [[0.; 2]; 4], c);
                }
            }
            if m.len() == 0 {
                continue;
            }
            if let Kerb::Glow(..) = x.look.kerb {
                x.glow(m);
            } else {
                x.solid(m, 0.6, 0.).insert(NotShadowCaster);
            }
        }
    }

    // Start line
    let mut m = Mb::new();
    let f = t.frame(0.);
    for r in 0..3 {
        for k in 0..16 {
            let w = f.hw * 2. / 16.;
            let (d, s) = (-f.hw + k as f32 * w, r as f32 * 0.9 + 1.);
            let c = if (r + k) % 2 == 0 { hex(0xF6F6F6) } else { hex(0x121214) };
            let p = |s: f32, d: f32| t.point(s, d) + Vec3::Y * 0.018;
            m.quad([p(s, d), p(s, d + w), p(s + 0.9, d + w), p(s + 0.9, d)], [[0.; 2]; 4], c);
        }
    }
    for slot in 0..crate::race::FIELD {
        let (back, lat) = grid_slot(slot);
        let mut paint = |a: f32, b: f32, l: f32, r: f32, c: Col| {
            let p = |s, d| t.point(t.len - back + s, lat + d) + Vec3::Y * 0.024;
            m.quad([p(a,l), p(a,r), p(b,r), p(b,l)], [[0.; 2]; 4], c);
        };
        let white = hex(0xFFFBEA);
        paint(1.56, 1.78, -1.65, 1.65, white);
        for d in [-1.55, 1.55] {
            paint(0.45, 1.56, d - 0.1, d + 0.1, white);
            paint(-1.6, -0.6, d - 0.1, d + 0.1, white);
        }
        paint(1.26, 1.47, -0.8, 0.8, hex(0xFFAE17));
    }
    let line = x.std(StandardMaterial { perceptual_roughness: 0.6, depth_bias: 40., ..default() });
    x.put(m.mesh(), &line).insert(NotShadowCaster);
    pads(x);
    // Jump ramps. Those that lead to a flight are blue, with a lit arch to aim for
    for r in &t.ramps {
        let flying = t.glides.iter().any(|g| t.delta(r.s, g.0).abs() < r.len + 3.);
        let mut m = Mb::new();
        const N: usize = 10;
        let top = |k: usize, d: f32| {
            let s = r.s + r.len * (k as f32 / N as f32).min(0.999);
            t.point(s, r.lat + d) + Vec3::Y * (t.ramp_height(s, r.lat) + 0.03)
        };
        for k in 0..N {
            let c = match (k % 2 == 0, flying) {
                (true, true) => hex(0x1FB6FF),
                (false, true) => hex(0xF4F8FF),
                (true, _) => hex(0xFFC21A),
                _ => hex(0x22242C),
            };
            let w = r.half;
            m.quad([top(k, -w), top(k, w), top(k + 1, w), top(k + 1, -w)], [[0.; 2]; 4], c);
            let dn = Vec3::Y * 3.;
            m.quad([top(k, w), top(k, w) - dn, top(k + 1, w) - dn, top(k + 1, w)], [[0.; 2]; 4], hex(0x3A3D49));
            m.quad([top(k + 1, -w), top(k + 1, -w) - dn, top(k, -w) - dn, top(k, -w)], [[0.; 2]; 4], hex(0x3A3D49));
        }
        let (a, b, dn) = (top(N, -r.half), top(N, r.half), Vec3::Y * 2.6);
        m.quad([b, b - dn, a - dn, a], [[0.; 2]; 4], hex(0x2A2C35));
        x.solid(m, 0.55, 0.1);
    }

    // Sheet ice: a glassy skin over the road
    if t.ice.iter().any(|i| *i) {
        let nm = x.images.add(normal_map(256, 1.6, grain(9., 4)));
        let tex = x.images.add(texture(256, 256, true, |px, py| {
            let (u, v) = (px as f32 / 256., py as f32 / 256.);
            let crack = (fbm(u * 6., v * 6., 4, 6) * 2. - 1.).abs();
            let k = smooth(0.05, 0.0, crack) * 0.35 + 0.18 * fbm(u * 12., v * 12., 3, 12);
            [0.42 + k, 0.72 + k * 0.7, 0.92 + k * 0.4, 1.]
        }));
        let ice = StandardMaterial {
            base_color_texture: Some(tex),
            normal_map_texture: Some(nm),
            perceptual_roughness: 0.07,
            reflectance: 0.75,
            depth_bias: 20.,
            ..default()
        };
        let mut sheets = vec![];
        for (a, b) in chunks(t.n) {
            let mut m = Mb::new();
            for i in (a..b).filter(|i| t.ice[*i]) {
                let (s, e) = (i as f32 * t.ds, (i + 1) as f32 * t.ds);
                // Ragged edges
                let w = |i: usize, side: f32| side * t.hw[i % t.n] * (0.80 + 0.16 * noise(i as f32 * 0.35, side * 9., 0));
                for (k0, k1) in [(-1f32, -0.5f32), (-0.5, 0.), (0., 0.5), (0.5, 1.)] {
                    let p = |s: f32, i: usize, k: f32| {
                        let d = if k < 0. { -k * w(i, -1.) } else { k * w(i, 1.) };
                        (t.point(s, d) + Vec3::Y * 0.022, [d / 6., s / 6.])
                    };
                    let q = [p(s, i, k0), p(s, i, k1), p(e, i + 1, k1), p(e, i + 1, k0)];
                    m.quad(q.map(|v| v.0), q.map(|v| v.1), [1.; 4]);
                }
            }
            if m.len() > 0 {
                let h = x.meshes.add(m.packed_nm());
                sheets.push(x.c.spawn((WorldPart, Mesh3d(h), Transform::IDENTITY, NotShadowCaster)).id());
            }
        }
        x.c.queue(move |w: &mut World| {
            let Some(mut all) = w.get_resource_mut::<Assets<IceMaterial>>() else { return };
            let ice = all.add(IceMaterial { base: ice, extension: default() });
            for e in sheets {
                if let Ok(mut e) = w.get_entity_mut(e) {
                    e.insert(MeshMaterial3d(ice.clone()));
                }
            }
        });
    }
    hover_lanes(x);
    belts(x);
    flights(x);
    decks(x);
    wall(x);
    if let Some(cut) = t.cut { fork(x, cut); }
}

/// Split induction gates. The three lit fins point up at entry and down
/// at the exit, so the change is readable without relying on colour.
fn hover_lanes(x: &mut Ctx) {
    let t = x.t;
    let ice = [0.08, 3.6, 5.4, 1.];
    let amber = [5., 1.65, 0.18, 1.];
    for &(start, end, _) in t.def().hover {
        let (mut steel, mut light) = (Mb::new(), Mb::new());
        for side in [-1., 1.] {
            for (s, dir, col) in [(start, 1., ice), (end, -1., amber)] {
                let edge = t.frame(s).hw + t.shoulder;
                let at = |inset: f32, y: f32, z: f32| {
                    t.point(s, side * (edge - inset)) + Vec3::Y * y + t.frame(s).tan * z
                };
                let shell = [at(-0.7, -1., 0.), at(-0.7, 4., 0.), at(1.2, 6.4, 0.), at(4.8, 7.1, 0.)];
                steel.tube(&shell, &[0.49, 0.56, 0.52, 0.2], hex(0x233150), 8);
                light.tube(&shell.map(|p| p - t.frame(s).tan * 0.43), &[0.13, 0.19, 0.19, 0.09], col, 8);
                for j in 0..3 {
                    let y = 2.35 + j as f32 * 0.9;
                    light.tube(&[at(0.35, y, -0.65), at(1.15, y + dir * 0.45, -0.65), at(1.95, y, -0.65)], &[0.09, 0.16, 0.09], col, 6);
                }
                for z in [-0.5, 0.5] {
                    light.tube(&[at(0., 0.04, z), at(edge, 0.04, z)], &[0.074], col, 6);
                }
            }
            // Follow the actual width and crossfall, leaving the racing line clear.
            let p = |s: f32, inset: f32| t.point(s, side * (t.frame(s).hw - inset)) + Vec3::Y * 0.055;
            let mut s = start;
            while s < end {
                let col = if s < end - 28. { ice } else { amber };
                let e = (s + 7.).min(end);
                light.tube(&[p(s, 0.7), p(mix(s, e, 0.5), 0.7), p(e, 0.7)], &[0.066], col, 6);
                if s + 2. < end {
                    light.tube(&[p(s, 1.48), p(s + 2., 0.73)], &[0.12, 0.05], col, 6);
                }
                s += 9.;
            }
        }
        x.solid(steel, 0.28, 0.42);
        x.glow(light);
    }
}

/// Moving belts, wind socks and bogs.
fn belts(x: &mut Ctx) {
    let t = x.t;
    for (k, z) in t.zones.iter().enumerate() {
        let len = t.delta(z.from, z.to);
        match z.does {
            Does::Belt(v) => {
                // A dark strip with chevrons that travel its way
                let mut m = Mb::new();
                let n = (len / 2.).ceil() as usize;
                let (a, b) = z.lat;
                let stripe = 0.14 / t.frame(z.from).hw;
                let p = |s: f32, d: f32, y: f32| t.point(s, d * t.frame(s).hw) + Vec3::Y * y;
                for i in 0..n {
                    let (s, e) = (z.from + len * i as f32 / n as f32, z.from + len * (i + 1) as f32 / n as f32);
                    m.quad([p(s, a, 0.02), p(s, b, 0.02), p(e, b, 0.02), p(e, a, 0.02)], [[0.; 2]; 4], hex(if i % 2 == 0 { 0x23262F } else { 0x2B2F3A }));
                    for d in [a, b] {
                        m.quad([p(s, d - stripe, 0.035), p(s, d + stripe, 0.035), p(e, d + stripe, 0.035), p(e, d - stripe, 0.035)], [[0.; 2]; 4], hex(if i % 2 == 0 { 0xFFC21A } else { 0x1B1C22 }));
                    }
                }
                x.solid(m, 0.5, 0.2).insert(NotShadowCaster);
                let c = if v > 0. { [0.25, 4.2, 1.5, 1.] } else { [5., 0.7, 0.25, 1.] };
                let (mid, w) = ((a + b) / 2., (b - a) / 2. * 0.72);
                let count = (len / 5.) as usize;
                for i in 0..count {
                    let mut g = Mb::new();
                    for side in [-1f32, 1.] {
                        let tip = v.signum() * 0.9;
                        let mut q = [Vec3::new(side * w, 0., 0.45 * tip), Vec3::new(0., 0., -0.55 * tip), Vec3::new(0., 0., -0.55 * tip - 0.5), Vec3::new(side * w, 0., 0.45 * tip - 0.5)];
                        if (q[1] - q[0]).cross(q[3] - q[0]).y < 0. {
                            q.reverse();
                        }
                        g.quad(q, [[0.; 2]; 4], c);
                    }
                    x.glow(g).insert(Motion::Along { from: z.from, len, lat: mid, phase: len * i as f32 / count as f32, rate: v });
                }
            }
            Does::Wind(_) => {
                let n = (len / 26.).ceil() as usize;
                for i in 0..=n {
                    let s = z.from + len * i as f32 / n as f32;
                    let f = t.frame(s);
                    let side = if (i + k) % 2 == 0 { 1. } else { -1. };
                    let p = t.point(s, side * (f.hw + t.shoulder + 0.8));
                    x.place("mast", at(p - Vec3::Y * 0.5));
                    x.moving("windsock", at(p + Vec3::Y * 6.2), Motion::Sock { zone: k, s });
                }
            }
            Does::Bog(_) => {
                // Ragged puddles of something sticky
                let mut m = Mb::new();
                let n = (len / 1.5).ceil() as usize;
                let c = hex(x.look.liquid.map_or(0x4A3420, |l| if l.kind == Fluid::Water { 0x4A3420 } else { l.deep }));
                let (mid, w) = ((z.lat.0 + z.lat.1) / 2., (z.lat.1 - z.lat.0) / 2.);
                let edge = |i: usize, o: f32| w * (0.72 + 0.5 * noise(i as f32 * 0.4, o, 0)) * (smooth(0., 5., i as f32) * smooth(0., 5., (n - i) as f32)).max(0.02);
                for i in 0..n {
                    let (s, e) = (z.from + len * i as f32 / n as f32, z.from + len * (i + 1) as f32 / n as f32);
                    let p = |s: f32, d: f32| t.point(s, (mid + d) * t.frame(s).hw) + Vec3::Y * 0.03;
                    m.quad([p(s, -edge(i, 3.)), p(s, edge(i, 8.)), p(e, edge(i + 1, 8.)), p(e, -edge(i + 1, 3.))], [[0.; 2]; 4], c);
                }
                x.solid(m, 0.12, 0.).insert(NotShadowCaster);
            }
        }
    }
}

/// The wall between the two halves of a split road.
fn wall(x: &mut Ctx) {
    let t = x.t;
    let (mut m, mut stone) = (Mb::new(), Mb::new());
    let caps = match x.look.kerb {
        Kerb::Stripes(a, b) => [hex(a), hex(b)],
        _ => [hex(0xF4F6FA), hex(x.look.deck)],
    };
    for i in 0..t.n {
        let (s, e) = (i as f32 * t.ds, (i + 1) as f32 * t.ds);
        let (Some(w0), Some(w1), Some((z, _))) = (t.wall(s), t.wall(e), t.tidal(s)) else { continue };
        let foot = -z.drop - 0.7;
        let top = |s: f32, d: f32, y: f32| {
            let f = t.frame(s);
            f.pos + f.right * (WALL_AT + d) + Vec3::Y * y
        };
        let cap = caps[i / 4 % 2];
        let (h, c) = (0.62, 0.8);
        // Left face, right face down to the lower road
        stone.quad([top(s, -w0 * c, -0.2), top(s, -w0 * c, h), top(e, -w1 * c, h), top(e, -w1 * c, -0.2)], [[0.; 2]; 4], [0., 0., 1., 0.]);
        stone.quad([top(s, w0 * c, h), top(s, w0 * c, foot), top(e, w1 * c, foot), top(e, w1 * c, h)], [[0.; 2]; 4], [0.35, 0., 0.65, 0.]);
        // A painted band, so the wall reads as a wall at speed
        m.quad([top(s, w0 * c + 0.03, -0.35), top(s, w0 * c + 0.03, -0.75), top(e, w1 * c + 0.03, -0.75), top(e, w1 * c + 0.03, -0.35)], [[0.; 2]; 4], cap);
        m.quad([top(s, -w0, h), top(s, -w0, h + 0.2), top(e, -w1, h + 0.2), top(e, -w1, h)], [[0.; 2]; 4], cap);
        m.quad([top(s, w0, h + 0.2), top(s, w0, h), top(e, w1, h), top(e, w1, h + 0.2)], [[0.; 2]; 4], cap);
        m.quad([top(s, -w0, h + 0.2), top(s, w0, h + 0.2), top(e, w1, h + 0.2), top(e, -w1, h + 0.2)], [[0.; 2]; 4], cap);
    }
    if m.len() > 0 {
        x.solid(m, 0.7, 0.);
        let skin = x.land.clone();
        x.pave(stone, &skin);
    }
}

/// Boost hoops in the air, an arch over each glider ramp, and lights to land by.
fn flights(x: &mut Ctx) {
    let t = x.t;
    const TURN: f32 = PI / 2.;
    for (i, h) in t.hoops.iter().enumerate() {
        let f = t.frame(h.0);
        let mut m = Mb::new();
        m.torus(Vec3::ZERO, Quat::from_rotation_x(TURN), HOOP_R, Vec2::splat(0.2), 1., [6., 3.1, 0.3, 1.], (48, 10));
        m.torus(Vec3::ZERO, Quat::from_rotation_x(TURN), HOOP_R - 0.34, Vec2::splat(0.06), 1., [6., 5., 2.4, 1.], (48, 6));
        // Beads that show it turning
        for k in 0..8 {
            let a = k as f32 / 8. * TAU;
            m.cube(Vec3::new(a.cos(), a.sin(), 0.) * (HOOP_R + 0.3), Vec3::splat(0.17), Quat::from_rotation_z(a), [1.2, 4.5, 6.5, 1.]);
        }
        m.uv.fill([1. / 12., GLOW]);
        let mesh = x.meshes.add(m.packed());
        let look = Quat::from_rotation_y(yaw_of(f.tan));
        x.c.spawn((WorldPart, Mesh3d(mesh), MeshMaterial3d(x.kit.solid.clone()), at(t.hoop(h)).with_rotation(look), Motion::Spin { axis: Vec3::Z, rate: if i % 2 == 0 { 0.9 } else { -0.9 } }, NotShadowCaster));
    }
    for &(a, l) in &t.glides {
        let (mut solid, mut lit) = (Mb::new(), Mb::new());
        let r = t.ramps.iter().find(|r| t.delta(r.s, a).abs() < r.len + 3.).unwrap();
        // The launch arch: two leaning masts and a pair of wings between them
        let f = t.frame(r.s + 1.);
        let w = f.hw + t.shoulder + 0.6;
        let p = |d: f32, y: f32| t.point(r.s + 1., d) + Vec3::Y * y;
        for s in [-1f32, 1.] {
            solid.tube(&[p(s * w, -2.), p(s * w, 3.5), p(s * w * 0.93, 7.4)], &[0.34, 0.27, 0.2], hex(0xF4F8FF), 12);
            solid.tube(&[p(s * w * 0.93, 7.4), p(s * w * 0.5, 9.3), p(0., 8.3)], &[0.2, 0.26, 0.2], hex(0x1FB6FF), 12);
            for k in 0..3 {
                let y = 6.9 - 0.95 * k as f32;
                lit.tube(&[p(s * w * (0.86 - 0.05 * k as f32), y + 0.35), p(s * w * 0.48, y + 1.5 - 0.1 * k as f32), p(s * 0.5, y + 0.75)], &[0.05, 0.13, 0.05], [0.4, 3.2 - 0.6 * k as f32, 6.5, 1.], 8);
            }
        }
        // Rows of lamps where the road comes back
        for k in 0..6 {
            for s in [-1f32, 1.] {
                let at = a + l + 1. + k as f32 * 4.5;
                let q = t.point(at, s * (t.frame(at).hw - 0.8)) + Vec3::Y * 0.09;
                lit.cube(q, Vec3::new(0.35, 0.05, 0.35), Quat::IDENTITY, [0.3, 5., 2.2, 1.]);
            }
        }
        x.solid(solid, 0.35, 0.2);
        x.glow(lit);
    }
}

/// Undersides, end caps and piers for roads held up in the air.
fn decks(x: &mut Ctx) {
    let t = x.t;
    let void = t.def().land == Land::Void;
    let bare = t.shoulder == 0.;
    let (c, thick) = (hex(x.look.deck), if void { 1. } else { 1.5 });
    let up = |i: usize| void || t.bridge[i % t.n] > 0.;
    let edge = |f: &Frame| f.hw + t.shoulder + if bare { 0.05 } else { 0.35 };
    let ring = |f: &Frame, j: usize| {
        let (e, top) = (edge(f), if bare { -0.5 } else { -0.05 });
        [(e, top), (e, -thick), (e * 0.7, -thick - 0.6), (-e * 0.7, -thick - 0.6), (-e, -thick), (-e, top)][j]
    };
    for (a, b) in chunks(t.n) {
        if !(a..b).any(up) {
            continue;
        }
        let mut m = sweep(t, a, b, ring, 6, |_, _, _, _| [0.; 2], |_, j| if j == 0 || j == 5 { c } else { scale_col(c, 0.7) });
        // Keep only the raised part
        let rows: Vec<bool> = (a..b).map(up).collect();
        let idx = std::mem::take(&mut m.idx);
        m.idx = idx.chunks(3).filter(|t| rows.get(t[0] as usize / 6).copied().unwrap_or(false)).flatten().copied().collect();
        if m.idx.is_empty() {
            continue;
        }
        x.solid(m, if void { 0.45 } else { 0.9 }, if void { 0.3 } else { 0. });
    }
    // Broken ends either side of a gap
    let mut m = Mb::new();
    for i in 0..t.n {
        let next = (i + 1) % t.n;
        if t.gap[i] == t.gap[next] {
            continue;
        }
        let f = t.frame(next as f32 * t.ds);
        let e = edge(&f);
        let p = |d: f32, y: f32| t.point(next as f32 * t.ds, d) + Vec3::Y * y;
        let mut q = [p(-e, -thick - 0.6), p(e, -thick - 0.6), p(e, 0.), p(-e, 0.)];
        if t.gap[next] {
            q.swap(0, 1);
            q.swap(2, 3);
        }
        m.quad(q, [[0.; 2]; 4], c);
        if !void {
            // Snapped beams
            for k in 0..7 {
                let d = (k as f32 / 6. - 0.5) * 2. * (e - 0.6);
                let out = f.tan * if t.gap[next] { 1. } else { -1. } * x.rng.range(0.3, 1.6);
                m.tube(&[p(d, -0.7), p(d, -0.8 - 0.2 * out.length()) + out], &[0.24, 0.14], scale_col(c, 0.8), 6);
            }
        }
    }
    if m.len() > 0 {
        x.solid(m, 0.9, 0.);
    }
    if void {
        return;
    }
    // Piers down to the ground, staying clear of any road below
    let mut m = Mb::new();
    for i in (0..t.n).step_by(9) {
        if t.bridge[i] == 0. || t.gap[i] {
            continue;
        }
        let f = t.frame(i as f32 * t.ds);
        for side in [-1f32, 1.] {
            let top = t.point(i as f32 * t.ds, side * (edge(&f) - 1.2)) - Vec3::Y * thick;
            let below = (0..t.n).any(|k| t.bridge[k] == 0. && (t.pos[k] - top).with_y(0.).length() < t.hw[k] + t.shoulder + 1.5);
            if below {
                continue;
            }
            let g = t.terrain(top.x, top.z) - 2.;
            m.tube(&[top.with_y(g), top.with_y(mix(g, top.y, 0.5)), top], &[1.25, 0.95, 1.05], c, 10);
        }
    }
    if m.len() > 0 {
        x.solid(m, 0.9, 0.);
    }
}

/// Barriers, the gantry, ornaments, hazards, machines, signs and stands.
pub fn furniture(x: &mut Ctx) {
    let t = x.t;
    for side in [-1f32, 1.] {
        for (a, b) in chunks(t.n) {
            let (mut m, mut g) = (Mb::new(), Mb::new());
            for i in a..b {
                if !t.rail[i] || t.gap[i] {
                    continue;
                }
                let s = i as f32 * t.ds;
                let e = s + t.ds;
                let p = |s: f32, off: f32, y: f32| t.point(s, side * (t.frame(s).hw + t.shoulder + off)) + Vec3::Y * y;
                // A bar with two faces and a top
                let bar = |m: &mut Mb, w: f32, lo: f32, hi: f32, c: Col, top: Col| {
                    for (o, f) in [(0., side), (w, -side)] {
                        let mut q = [p(s, o, lo), p(e, o, lo), p(e, o, hi), p(s, o, hi)];
                        flip(&mut q, f < 0.);
                        m.quad(q, [[0.; 2]; 4], c);
                    }
                    let mut q = [p(s, 0., hi), p(s, w, hi), p(e, w, hi), p(e, 0., hi)];
                    flip(&mut q, side < 0.);
                    m.quad(q, [[0.; 2]; 4], top);
                };
                let turn = i / 3 % 2 == 0;
                match x.look.rail {
                    Rail::Tubes(l, r, post) => {
                        g.tube(&[p(s, 0.1, 0.95), p(e, 0.1, 0.95)], &[0.06], lit(if side < 0. { l } else { r }), 6);
                        if i % 3 == 0 {
                            m.tube(&[p(s, 0.15, -0.2), p(s, 0.1, 0.95)], &[0.07], hex(post), 6);
                        }
                    }
                    Rail::Pipes(c0, c1, post) => {
                        for y in [0.42, 0.95] {
                            m.tube(&[p(s, 0.12, y), p(e, 0.12, y)], &[0.13], hex(if i % 2 == 0 { c0 } else { c1 }), 8);
                        }
                        if i % 4 == 0 {
                            m.tube(&[p(s, 0.15, -0.6), p(s, 0.12, 1.02)], &[0.12, 0.1], hex(post), 8);
                            m.sq(p(s, 0.12, 1.12), Vec3::splat(0.2), (1., 1.), Quat::IDENTITY, hex(post), 10);
                        }
                    }
                    Rail::Rope(post, rope) => {
                        let k = (i % 3) as f32;
                        let sag = |k: f32| 0.95 - 0.26 * (1. - (k / 1.5 - 1.).powi(2));
                        m.tube(&[p(s, 0.1, sag(k)), p(e, 0.1, sag(k + 1.))], &[0.055], hex(rope), 6);
                        if i % 3 == 0 {
                            m.tube(&[p(s, 0.1, -0.6), p(s, 0.1, 1.12)], &[0.13, 0.11], hex(post), 8);
                        }
                    }
                    Rail::Wall(c0, c1, top) => {
                        bar(&mut m, 0.42, -0.1, 0.82, hex(if turn { c0 } else { c1 }), hex(top));
                        if i % 6 == 0 {
                            m.cube(p(s, 0.21, 0.5), Vec3::new(0.32, 0.6, 0.32), turned(yaw_of(t.frame(s).tan)), hex(top));
                        }
                    }
                    Rail::Boards(c0, c1, post, top) => {
                        let c = hex(if turn { c0 } else { c1 });
                        // Boards show their own colour on top unless something lies on them
                        let top = if top == c0 { c } else { hex(top) };
                        bar(&mut m, 0.12, 0.30, 0.58, c, top);
                        bar(&mut m, 0.12, 0.72, 1.0, c, top);
                        if i % 3 == 0 {
                            m.tube(&[p(s, 0.2, -0.8), p(s, 0.2, 1.14)], &[0.11, 0.09], hex(post), 8);
                        }
                    }
                }
            }
            if m.len() > 0 {
                x.solid(m, 0.5, 0.);
            }
            if g.len() > 0 {
                x.glow(g);
            }
        }
    }

    festival(x);

    // Start gantry
    let f = t.frame(1.);
    let w = f.hw + t.shoulder + 1.;
    x.place("gantry", at(f.pos).with_rotation(turned(yaw_of(f.tan))).with_scale(Vec3::new(w / 10., 1., 1.)));

    // Ornaments standing in the road, and hazards rolling across it
    for &(s, d) in &t.blocks {
        let tilt = Quat::from_rotation_arc(Vec3::Y, t.normal(s, d));
        x.place("block", at(t.point(s, d)).with_rotation(tilt * turned(yaw_of(t.frame(s).tan))));
    }
    for i in 0..t.movers.len() {
        let size = if x.look.roll == Roll::Ball { MOVER_R } else { 1. };
        let (model, scale) = t.def().mover_model;
        x.moving(model, Transform::from_scale(Vec3::splat(size * scale)), Motion::Hazard { i, kind: x.look.roll });
    }
    for i in 0..t.machines.len() {
        machine(x, i);
    }

    let dark = x.look.stars > 0.;
    // Chevron boards on the outside of the sharpest bends
    let mut m = Mb::new();
    let mut g = Mb::new();
    let mut last = -100f32;
    for i in 0..t.n {
        let s = i as f32 * t.ds;
        // Read the bend before reaching it. Space boards farther apart on sweepers.
        let bend = t.frame(s + 11.).curv;
        if bend.abs() < 0.014 || s - last < (0.32 / bend.abs()).clamp(9., 18.)
            || !t.rail[i] || t.gap[i] || t.bridge[i] > 0. || t.tidal(s).is_some() {
            continue;
        }
        last = s;
        let f = t.frame(s);
        let side = -bend.signum();
        let p = t.point(s, side * (f.hw + t.shoulder + 0.9));
        let q = Quat::from_rotation_y(yaw_of(f.tan) + side * -0.9);
        m.cyl(p - Vec3::Y, p + Vec3::Y * 1.5, 0.07, hex(0x8A8F9C), 8);
        let center = p + Vec3::Y * 1.95;
        m.cube(center, Vec3::new(1.05, 0.69, 0.06), q, hex(0xFFE8A0));
        m.cube(center + q * Vec3::Z * 0.04, Vec3::new(0.98, 0.62, 0.03), q, hex(0x11192D));
        let (tip, c) = (-side, if dark { [6., 4., 0.3, 1.] } else { [1.6, 1.05, 0.05, 1.] });
        for k in [-0.4f32, 0.25] {
            let at = |a: f32, b: f32| p + Vec3::Y * (1.95 + b) + q * Vec3::new((a + k) * tip, 0., 0.09);
            for d in [-1f32, 1.] {
                let mut r = [at(-0.2, d * 0.42), at(0.15, 0.), at(0.42, 0.), at(0.07, d * 0.42)];
                // Wind whichever way faces the oncoming driver
                if (r[1] - r[0]).cross(r[3] - r[0]).dot(q * Vec3::Z) < 0. {
                    r.reverse();
                }
                g.quad(r, [[0.; 2]; 4], c);
            }
        }
    }
    if m.len() > 0 {
        x.solid(m, 0.45, 0.);
        x.glow(g);
    }

    // Grandstands by the start
    if t.def().land != Land::Void {
        for (ss, side) in [(-24f32, 1f32), (24., -1.), (50., 1.)] {
            let f = t.frame(ss);
            let o = f.pos + f.right * side * (f.hw + t.shoulder + 2.2);
            // Seats climb towards the model's +X
            let yaw = yaw_of(f.tan) + if side > 0. { 0. } else { PI };
            x.place("stand", Transform::from_translation(o).with_rotation(Quat::from_rotation_y(yaw)));
        }
    }
}

/// The springs of an arena.
pub fn springs(x: &mut Ctx) {
    (0..x.t.machines.len()).for_each(|i| machine(x, i));
}

/// The moving part of a machine, whatever holds it, and the warning it gives.
fn machine(x: &mut Ctx, i: usize) {
    let t = x.t;
    let k = t.machines[i];
    let f = t.frame(k.s);
    let q = turned(yaw_of(f.tan));
    let p = t.point(k.s, k.d);
    match k.act {
        Act::Stomp(w) => {
            let wide = Vec3::new(w / 3., 1., 1.);
            x.moving("stomp", at(p).with_rotation(q).with_scale(wide), Motion::Machine { i, home: p });
            if x.has("stomp.frame") {
                x.place("stomp.frame", at(f.pos).with_rotation(q).with_scale(Vec3::new((f.hw + t.shoulder + 0.7) / 13., 1., 1.)));
            }
        }
        Act::Vent => drop(x.place("vent", at(p).with_rotation(q))),
        Act::Flame => drop(x.place("flame", at(p).with_rotation(q))),
        Act::Spring => drop(x.moving("spring", at(p).with_rotation(q), Motion::Machine { i, home: p })),
        Act::Cross => drop(x.moving("cross", at(p).with_rotation(turned(yaw_of(f.right))), Motion::Machine { i, home: f.pos })),
        Act::Bolt => {
            // A jagged fork that shows only while it strikes
            let mut m = Mb::new();
            let mut fork = |mut a: Vec3, to: Vec3, r: f32| {
                let n = 9;
                let from = a;
                for j in 1..=n {
                    let mut b = from.lerp(to, j as f32 / n as f32);
                    if j < n {
                        b += Vec3::new(x.rng.range(-1.6, 1.6), 0., x.rng.range(-1.6, 1.6));
                    }
                    m.tube(&[a, b], &[r], [7., 9., 14., 1.], 5);
                    a = b;
                }
            };
            fork(Vec3::new(3., 60., -4.), Vec3::ZERO, 0.22);
            fork(Vec3::new(-6., 34., 2.), Vec3::new(1., 14., 0.), 0.1);
            fork(Vec3::new(8., 30., 3.), Vec3::new(0., 20., 0.), 0.1);
            x.glow(m).insert((at(p), Motion::Machine { i, home: p }));
        }
    }
    // A ring on the road that fills as it is about to happen
    if k.act != Act::Spring {
        let r = if let Act::Stomp(w) = k.act { Vec2::new(w, 2.1) } else if k.act == Act::Cross { Vec2::new(f.hw, 1.5) } else { Vec2::splat(VENT_R) };
        let c = if k.act == Act::Vent { [0.3, 4., 5.5, 1.] } else { [6.5, 1.1, 0.2, 1.] };
        let mut m = Mb::new();
        const N: usize = 40;
        for j in 0..N {
            let ring = |j: usize, k: f32| {
                let a = j as f32 / N as f32 * TAU;
                let e = |v: f32| v.signum() * v.abs().powf(if r.x == r.y { 1. } else { 0.35 });
                Vec3::new(e(a.cos()) * (r.x - k), 0., e(a.sin()) * (r.y - k))
            };
            m.quad([ring(j, 0.), ring(j, 0.32), ring(j + 1, 0.32), ring(j + 1, 0.)], [[0.; 2]; 4], c);
        }
        let o = if k.act == Act::Cross { t.point(k.s, 0.) } else { p };
        let tilt = Quat::from_rotation_arc(Vec3::Y, t.normal(k.s, k.d));
        x.glow(m).insert((at(o + Vec3::Y * 0.06).with_rotation(tilt * q), Motion::Warn { i }));
    }
}

/// Paired sail banners frame the grid. Their broad faces turn towards the
/// approaching driver, with a swallowtail and a checkered band near the tip.
fn festival(x: &mut Ctx) {
    let t = x.t;
    let colors = match x.look.kerb {
        Kerb::Stripes(a, b) => [hex(a), hex(b)],
        Kerb::Glow(a, b) => [lit(a), lit(b)],
        Kerb::None => [hex(0xEE6840), hex(0xFFCF36)],
    };
    let (mut frame, mut cloth) = (Mb::new(), Mb::new());
    for (k, s) in [-60., -48., -36., -12., 12., 36., 60., 72.].into_iter().enumerate() {
        let f = t.frame(s);
        if !f.rail || t.gap[t.at(s)] || t.tidal(s).is_some() {
            continue;
        }
        for side in [-1., 1.] {
            let base = t.point(s, side * (f.hw + t.shoulder + 0.48));
            let h = 5.8 + if k % 2 == 0 { 1. } else { 0. };
            let at = |u: f32, v: f32| {
                let billow = (v * PI).sin();
                base + Vec3::Y * (h - v * 3.95 - 0.48 * u * u - 0.48 * v.powi(8) * (2. * u - 1.).abs())
                    - f.right * side * u * (1.55 + 0.22 * billow)
                    + f.tan * u * (0.45 + 0.42 * (v * TAU).sin())
            };
            frame.cyl(base - Vec3::Y, at(0., 0.), 0.075, hex(0x25344B), 8);
            frame.tube(&[at(0., 0.), at(0.5, 0.), at(1., 0.)], &[0.065], hex(0xE1E6EE), 6);
            for j in 0..12 {
                for i in 0..5 {
                    let p = |i: usize, j: usize| at(i as f32 / 5., j as f32 / 12.);
                    let c = match j {
                        2 | 3 if (i + j) % 2 == 0 => hex(0x172039),
                        2 | 3 | 9 => hex(0xFFF9DF),
                        10 | 11 => colors[1 - k % 2],
                        _ => colors[k % 2],
                    };
                    cloth.quad([p(i,j), p(i+1,j), p(i+1,j+1), p(i,j+1)], [[0.; 2]; 4], c);
                }
            }
        }
    }
    if frame.len() > 0 {
        x.solid(frame, 0.35, 0.45);
        x.cloth(cloth);
    }
}

/// A split with its own gateway. The two ends of the island taper to a nose,
/// following exactly the same profile as the collision surface.
fn fork(x: &mut Ctx, cut: Cut) {
    let t = x.t;
    let (mut m, mut g) = (Mb::new(), Mb::new());
    let ink = hex(0x1A203B);
    let trim = hex(0xF7F1DF);
    let lamp = match cut.route {
        Route::Cache => [4.2, 2.1, 0.12, 1.],
        Route::Vault => [4.1, 0.38, 1.4, 1.],
        Route::Dash => [0.1, 3.7, 3.4, 1.],
    };
    let at = |u: f32, d: f32, y: f32| t.point(cut.s + u, d) + Vec3::Y * y;
    let wall = |u: f32, side: f32, y| at(u, cut.divider() + side * cut.half(cut.s + u).max(0.04), y);
    for i in -19i32..19 {
        let a = i as f32;
        let b = a + 1.;
        m.quad([wall(a,-1.,0.86), wall(a,1.,0.86), wall(b,1.,0.86), wall(b,-1.,0.86)], [[0.;2];4], ink);
        for side in [-1., 1.] {
            let mut q = [wall(a,side,-0.18), wall(b,side,-0.18), wall(b,side,0.86), wall(a,side,0.86)];
            flip(&mut q, side < 0.);
            m.quad(q, [[0.;2];4], if i.rem_euclid(4) < 2 { trim } else { ink });
            g.cyl(wall(a,side,0.85), wall(b,side,0.85), 0.07, lamp, 6);
        }
    }
    // Small landmarks along the spine of the fork. Scale from the actual
    // model bounds so even the crowns of the trees stay out of the lane.
    let shape = &x.shapes[cut.ornament];
    let scale = (0.91 / shape.crown.max(0.01)).min(2.45 / shape.high.max(0.01));
    for (i, u) in [-10., -5., 0., 5., 10.].into_iter().enumerate() {
        let p = at(u, cut.divider(), 0.84);
        let q = turned(yaw_of(t.frame(cut.s + u).tan) + PI);
        let size = scale * if i % 2 == 0 { 1. } else { 0.73 };
        x.place(cut.ornament, Transform::from_translation(p).with_rotation(q).with_scale(Vec3::splat(size)));
    }
    // The outer foot is beyond the kerb. The inner one sits on the island.
    // Soft trails hide in the scenery. Gusts have windsocks at the entrance.
    let arches: &[f32] = match cut.entry {
        Entry::Soft => &[],
        Entry::Gust => &[14.],
        Entry::Needle => &[-15.],
    };
    for &u in arches {
        let p = |d: f32, y: f32| {
            // Splay the outside foot to the guardrail, clear of the shoulder.
            let extra = smooth(0., 3.4, d) * smooth(4.6, 1.6, y) * t.shoulder;
            at(u, cut.side * (8.55 + d + extra), y)
        };
        let path = |r: f32| match cut.route {
            Route::Cache => vec![p(-r,0.5),p(-r,3.6),p(-2.3,5.25),p(0.,5.85),p(2.3,5.25),p(r,3.6),p(r,-0.3)],
            Route::Dash => vec![p(-r,0.5),p(-r,3.9),p(-2.5,5.1),p(2.5,5.1),p(r,3.9),p(r,-0.3)],
            Route::Vault => (0..=20).map(|i| {
                let a = i as f32 * PI / 20.;
                p(-r * a.cos(), 0.4 + 5.1 * a.sin())
            }).collect(),
        };
        m.tube(&path(3.75), &[0.35], ink, 10);
        g.tube(&path(3.45), &[0.11], lamp, 8);
        for side in [-1., 1.] {
            let post = side * 3.75;
            m.cyl(p(post,-0.2), p(post,1.4), 0.42, ink, 10);
            for h in [1., 1.28] {
                g.cyl(p(post,h), p(post,h+0.13), 0.44, lamp, 10);
            }
        }
        let f = t.frame(cut.s + u);
        let q = Quat::from_rotation_y(yaw_of(f.tan));
        let badge = p(0., if cut.route == Route::Dash { 5.1 } else { 5.5 });
        m.cyl(badge - f.tan * 0.37, badge + f.tan * 0.37, 0.98, ink, 24);
        g.torus(badge - f.tan * 0.38, q * Quat::from_rotation_x(PI/2.), 0.9, Vec2::splat(0.065), 1., lamp, (32,6));
        let mark = |x,y| badge + q * Vec3::new(x,y,0.44);
        match cut.route {
            Route::Cache => {
                g.torus(mark(0.,0.), q * Quat::from_rotation_x(PI/2.), 0.48, Vec2::splat(0.08), 1., lamp, (24,6));
                g.cyl(mark(0.,-0.23),mark(0.,0.23),0.1,lamp,8);
            }
            Route::Vault => {
                g.tube(&[mark(-0.5,0.),mark(0.,0.5),mark(0.5,0.)], &[0.115],lamp,8);
                g.cyl(mark(0.,-0.53),mark(0.,0.48),0.11,lamp,8);
            }
            Route::Dash => {
                g.tube(&[mark(0.3,0.57),mark(-0.28,0.),mark(0.28,0.),mark(-0.3,-0.57)], &[0.12],lamp,8);
            }
        }
    }
    // Lead in diagonally so the fork reads before the divider reaches the camera.
    for i in 0..if cut.entry == Entry::Needle { 4 } else { 0 } {
        let u = -34. + 4. * i as f32;
        let d = cut.side * (5. + i as f32 * 1.18);
        for side in [-1., 1.] {
            g.tube(&[at(u, d + side * 0.86, 0.085), at(u+1.25,d+cut.side*0.42,0.085)], &[0.105], lamp, 6);
        }
    }
    x.solid(m, 0.44, 0.24);
    x.glow(g);
}
