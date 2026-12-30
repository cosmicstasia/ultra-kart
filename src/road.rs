//! The road itself, and everything on and along it that a track's definition asks for.
use crate::{ctx::*, geom::*, land::*, look::*, materials::*, models::GLOW, track::*, util::*, world::*};
use bevy::{light::NotShadowCaster, prelude::*};
use std::f32::consts::{PI, TAU};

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
            // In strips, as the road may be dished
            for j in 0..6 {
                let (l, r) = (-1.9 + j as f32 * 3.8 / 6., -1.9 + (j + 1) as f32 * 3.8 / 6.);
                b.quad([p(s, l, 0.02), p(s, r, 0.02), p(s + 1.25, r, 0.02), p(s + 1.25, l, 0.02)], [[0.; 2]; 4], [1.; 4]);
            }
        }
        x.put(b.mesh(), &base).insert(NotShadowCaster);
        let mut g = Mb::new();
        for k in 0..3 {
            let s = 0.35 + k as f32 * 1.4;
            let c = [7. + k as f32 * 2., 2.2 + k as f32, 0.15, 1.];
            for d in [-1f32, 1.] {
                for (u, v) in [(1., 0.5), (0.5, 0.)] {
                    let mut q = [p(s + 1.1 * (1. - u), d * 1.6 * u, 0.05), p(s + 1.1 * (1. - v), d * 1.6 * v, 0.05), p(s + 0.7 + 1.1 * (1. - v), d * 1.6 * v, 0.05), p(s + 0.7 + 1.1 * (1. - u), d * 1.6 * u, 0.05)];
                    if d > 0. {
                        q.swap(0, 1);
                        q.swap(2, 3);
                    }
                    g.quad(q, [[0.; 2]; 4], c);
                }
            }
        }
        x.put(g.mesh(), &glow).insert(NotShadowCaster);
    }
}

/// The start line, boost pads, ramps and ice.
pub fn features(x: &mut Ctx) {
    let t = x.t;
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
        let side = hex(0xA9743F);
        const N: usize = 10;
        let top = |k: usize, d: f32| {
            let s = r.s + r.len * (k as f32 / N as f32).min(0.999);
            t.point(s, r.lat + d) + Vec3::Y * (t.ramp_height(s, r.lat) + 0.03)
        };
        // Only just into the road, as there may be nothing under it
        let foot = |k: usize, d: f32| t.point(r.s + r.len * (k as f32 / N as f32).min(0.999), r.lat + d) - Vec3::Y * 0.4;
        for k in 0..N {
            let c = hex(match (k % 2 == 0, flying) {
                (true, true) => 0x1FB6FF,
                (false, true) => 0xF4F8FF,
                (true, false) => 0xE8503A,
                (false, false) => 0xFFF3DC,
            });
            let w = r.half;
            m.quad([top(k, -w), top(k, w), top(k + 1, w), top(k + 1, -w)], [[0.; 2]; 4], c);
            m.quad([top(k, w), foot(k, w), foot(k + 1, w), top(k + 1, w)], [[0.; 2]; 4], side);
            m.quad([top(k + 1, -w), foot(k + 1, -w), foot(k, -w), top(k, -w)], [[0.; 2]; 4], side);
        }
        let w = r.half;
        m.quad([top(N, w), foot(N, w), foot(N, -w), top(N, -w)], [[0.; 2]; 4], side);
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
}

/// Split induction gates. The three lit fins point up at entry and down
/// at the exit, so the change is readable without relying on colour.
fn hover_lanes(x: &mut Ctx) {
    let t = x.t;
    let ice = [0.08, 3.6, 5.4, 1.];
    let amber = [5., 1.65, 0.18, 1.];
    for &(start, end) in &t.hovers {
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
            Does::Bog(_) if x.look.packs.contains(&"desert") => {
                // Quicksand: rings that wind in to the middle
                let mut m = Mb::new();
                let (mid, w) = ((z.lat.0 + z.lat.1) / 2., (z.lat.1 - z.lat.0) / 2.);
                const RINGS: usize = 14;
                const SIDES: usize = 44;
                let p = |r: usize, k: usize| {
                    let (u, a) = (r as f32 / RINGS as f32, (k % SIDES) as f32 / SIDES as f32 * TAU);
                    let u = u * (0.94 + 0.12 * noise((k % SIDES) as f32 * 0.4, 5., 0) * u);
                    let s = z.from + len * (0.5 + 0.5 * u * a.cos());
                    t.point(s, (mid + w * u * a.sin()) * t.frame(s).hw) + Vec3::Y * (0.03 + 0.05 * (1. - u))
                };
                for r in 0..RINGS {
                    for k in 0..SIDES {
                        // Two arms of darker sand that turn as they go out
                        let turn = (k as f32 / SIDES as f32 * 2. + r as f32 * 0.21).fract();
                        let dark = smooth(0.25, 0.5, (turn - 0.5).abs()) * 0.55 + 0.45 * (1. - r as f32 / RINGS as f32);
                        let c = mix_col(hex(0xD8AC6C), hex(0x8E6236), dark);
                        m.quad([p(r, k), p(r, k + 1), p(r + 1, k + 1), p(r + 1, k)], [[0.; 2]; 4], c);
                    }
                }
                x.solid(m, 0.95, 0.).insert(NotShadowCaster);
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

/// The gantry, ornaments, hazards and machines.
pub fn furniture(x: &mut Ctx) {
    let t = x.t;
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

