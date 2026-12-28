//! The original cast, their stats, and their procedurally sculpted models.
use crate::{geom::*, util::*};
use bevy::prelude::*;
use std::f32::consts::PI;

pub struct Stats {
    pub speed: f32,
    pub accel: f32,
    pub handling: f32,
    pub weight: f32,
}

#[derive(Clone, Copy, PartialEq)]
pub enum Kind {
    Fox,
    Frog,
    Robot,
    Cat,
    Bear,
    Penguin,
    Alien,
    Bunny,
}

pub struct Racer {
    pub name: &'static str,
    pub blurb: &'static str,
    pub kind: Kind,
    pub paint: u32,
    pub accent: u32,
    pub fur: u32,
    pub stats: Stats,
}

const fn st(speed: f32, accel: f32, handling: f32, weight: f32) -> Stats {
    Stats { speed, accel, handling, weight }
}

pub static RACERS: [Racer; 8] = [
    Racer { name: "Fennick", blurb: "Quick wits, quicker corners", kind: Kind::Fox, paint: 0xF2541B, accent: 0xFFE9C9, fur: 0xE8762C, stats: st(1.0, 1.0, 1.0, 1.0) },
    Racer { name: "Moss", blurb: "Never met a puddle he couldn't jump in", kind: Kind::Frog, paint: 0x2FB344, accent: 0xFFD23F, fur: 0x5CC94B, stats: st(0.985, 1.12, 1.03, 0.85) },
    Racer { name: "Cog", blurb: "Built from three toasters and a dream", kind: Kind::Robot, paint: 0x1697C9, accent: 0xFF8A1F, fur: 0xAEBBC6, stats: st(1.015, 0.92, 0.98, 1.25) },
    Racer { name: "Duchess", blurb: "Will not be overtaken by commoners", kind: Kind::Cat, paint: 0x7A3FD0, accent: 0xF7C948, fur: 0x4A4560, stats: st(1.005, 0.97, 1.03, 0.9) },
    Racer { name: "Boulder", blurb: "Slow to start, impossible to stop", kind: Kind::Bear, paint: 0xC22A2A, accent: 0x2B2F3A, fur: 0x7B4E2E, stats: st(1.03, 0.82, 0.95, 1.5) },
    Racer { name: "Waddle", blurb: "Surprisingly slippery", kind: Kind::Penguin, paint: 0x1E3FA8, accent: 0x9FE8FF, fur: 0x25304A, stats: st(0.99, 1.08, 1.01, 0.95) },
    Racer { name: "Zib", blurb: "Three eyes on the prize", kind: Kind::Alien, paint: 0xE5348B, accent: 0x54F0C4, fur: 0x63D6A8, stats: st(0.98, 1.16, 1.05, 0.75) },
    Racer { name: "Clover", blurb: "All gas, no carrots", kind: Kind::Bunny, paint: 0xF7B500, accent: 0xFFFFFF, fur: 0xF3EBDD, stats: st(0.99, 1.1, 1.04, 0.8) },
];

/// Meshes grouped by finish. All face -Z with wheels touching y = 0.
pub struct KartParts {
    pub paint: Mb,
    pub matte: Mb,
    pub metal: Mb,
    pub glow: Mb,
}

pub const WHEELS: [(f32, f32, f32); 4] = [(-0.72, -0.78, 0.3), (0.72, -0.78, 0.3), (-0.76, 0.72, 0.36), (0.76, 0.72, 0.36)];

pub fn kart_parts(r: &Racer) -> KartParts {
    let (mut p, mut m, mut c, mut g) = (Mb::new(), Mb::new(), Mb::new(), Mb::new());
    let (paint, acc) = (hex(r.paint), hex(r.accent));
    let (dark, rub) = (hex(0x1B1D24), hex(0x2A2C33));
    let v = Vec3::new;
    let id = Quat::IDENTITY;

    // Floor pan and tub
    m.sq(v(0., 0.24, 0.), v(0.56, 0.1, 1.05), (0.4, 0.4), id, dark, 24);
    let s = p.len();
    p.sq(v(0., 0.42, -0.62), v(0.46, 0.2, 0.74), (0.75, 0.6), id, paint, 32);
    p.deform(s, |q| {
        // Taper into a pointed, dropped nose
        let t = smooth(-0.35, -1.36, q.z);
        v(q.x * (1. - 0.52 * t), q.y - 0.13 * t, q.z)
    });
    p.tint(s, |q, _, col| if q.x.abs() < 0.11 && q.y > 0.35 { acc } else { col });
    // Side pods, flared out to the rear
    for x in [-1f32, 1.] {
        let s = p.len();
        p.sq(v(0.55 * x, 0.4, 0.12), v(0.2, 0.17, 0.62), (0.55, 0.5), id, paint, 24);
        p.deform(s, |q| v(q.x + x * 0.08 * smooth(-0.3, 0.6, q.z), q.y + 0.05 * smooth(0., 0.7, q.z), q.z));
        p.tint(s, |q, _, col| if (q.y - 0.42).abs() < 0.045 { acc } else { col });
        m.sq(v(0.57 * x, 0.42, -0.47), v(0.13, 0.1, 0.05), (0.4, 0.4), id, dark, 14);
        // Suspension
        c.cyl(v(0.2 * x, 0.32, -0.78), v(0.66 * x, 0.3, -0.78), 0.035, hex(0xC8CDD6), 8);
        c.cyl(v(0.2 * x, 0.34, 0.72), v(0.68 * x, 0.36, 0.72), 0.045, hex(0xC8CDD6), 8);
        // Exhausts
        c.tube(
            &[v(0.24 * x, 0.5, 0.8), v(0.3 * x, 0.52, 1.02), v(0.34 * x, 0.62, 1.2)],
            &[0.06, 0.07, 0.095],
            hex(0xD9DEE6),
            12,
        );
        m.cyl(v(0.34 * x, 0.6, 1.17), v(0.342 * x, 0.627, 1.212), 0.075, hex(0x08080A), 12);
        // Lights
        g.sq(v(0.24 * x, 0.42, -1.17), v(0.08, 0.05, 0.05), (0.8, 0.8), id, [9., 8.4, 6.6, 1.], 12);
        g.sq(v(0.52 * x, 0.46, 0.75), v(0.09, 0.045, 0.03), (0.5, 0.5), id, [7., 0.25, 0.15, 1.], 12);
        // Spoiler struts
        c.cyl(v(0.36 * x, 0.55, 0.86), v(0.42 * x, 0.96, 1.02), 0.025, hex(0x9AA2AE), 8);
        p.sq(v(0.68 * x, 1.0, 1.04), v(0.025, 0.15, 0.2), (0.35, 0.35), id, acc, 14);
    }
    p.sq(v(0., 0.98, 1.04), v(0.68, 0.028, 0.17), (0.5, 0.3), Quat::from_rotation_x(-0.16), paint, 20);
    // Front wing
    p.sq(v(0., 0.2, -1.28), v(0.58, 0.03, 0.14), (0.5, 0.35), Quat::from_rotation_x(0.1), acc, 20);
    // Engine
    m.sq(v(0., 0.5, 0.72), v(0.3, 0.2, 0.24), (0.35, 0.35), id, rub, 18);
    for k in 0..4 {
        c.cube(v(0., 0.7, 0.58 + k as f32 * 0.085), v(0.2, 0.05, 0.018), id, hex(0xB4BBC6));
    }
    // Seat, steering column and wheel
    m.sq(v(0., 0.66, 0.42), v(0.32, 0.34, 0.09), (0.45, 0.45), Quat::from_rotation_x(0.2), dark, 18);
    m.cyl(v(0., 0.5, -0.45), v(0., 0.74, -0.22), 0.03, dark, 8);
    m.torus(v(0., 0.75, -0.21), Quat::from_rotation_x(0.85), 0.16, Vec2::splat(0.028), 1., rub, (20, 8));
    // Bumpers
    m.tube(&[v(-0.5, 0.26, 1.08), v(-0.3, 0.26, 1.16), v(0.3, 0.26, 1.16), v(0.5, 0.26, 1.08)], &[0.055], rub, 10);
    KartParts { paint: p, matte: m, metal: c, glow: g }
}

/// Wheel centred at the origin, axle along X. Radius 1, scaled per axle.
pub fn wheel(accent: u32) -> (Mb, Mb) {
    let (mut tyre, mut rim) = (Mb::new(), Mb::new());
    let rot = Quat::from_rotation_z(PI / 2.);
    tyre.torus(Vec3::ZERO, rot, 0.72, Vec2::new(0.28, 0.42), 0.5, hex(0x17181C), (32, 14));
    for i in 0..20 {
        let a = i as f32 / 20. * PI * 2.;
        let q = Quat::from_rotation_x(a);
        tyre.cube(q * Vec3::Y * 0.995, Vec3::new(0.3, 0.02, 0.05), q, hex(0x0D0D10));
    }
    for x in [-1f32, 1.] {
        rim.torus(Vec3::X * 0.34 * x, rot, 0.5, Vec2::splat(0.055), 1., hex(0xDDE2EA), (28, 8));
        rim.sq(Vec3::X * 0.36 * x, Vec3::new(0.07, 0.15, 0.15), (0.8, 0.8), Quat::IDENTITY, hex(accent), 14);
        for i in 0..5 {
            let q = Quat::from_rotation_x(i as f32 / 5. * PI * 2.);
            rim.sq(Vec3::X * 0.32 * x + q * Vec3::Y * 0.29, Vec3::new(0.035, 0.22, 0.07), (0.5, 0.5), q, hex(0xC9CFD9), 10);
        }
    }
    (tyre, rim)
}

/// Driver: body is fixed in the seat, head pivots separately (origin at the neck).
pub fn driver(r: &Racer) -> (Mb, Mb) {
    let (mut b, mut h) = (Mb::new(), Mb::new());
    let v = Vec3::new;
    let id = Quat::IDENTITY;
    let fur = hex(r.fur);
    let (white, black) = (hex(0xFBFBFB), hex(0x101014));
    let cream = hex(0xFFF3E0);
    let suit = mix_col(hex(r.paint), hex(0x20222B), 0.25);
    let acc = hex(r.accent);

    let wide = if r.kind == Kind::Bear { 1.22 } else { 1. };
    b.sq(v(0., 0.72, 0.18), v(0.25 * wide, 0.3, 0.2), (0.85, 0.9), id, suit, 20);
    b.sq(v(0., 0.72, 0.03), v(0.11, 0.17, 0.07), (0.8, 0.8), id, acc, 14);
    for x in [-1f32, 1.] {
        b.tube(
            &[v(0.22 * x * wide, 0.88, 0.14), v(0.33 * x * wide, 0.76, -0.02), v(0.15 * x, 0.79, -0.19)],
            &[0.085, 0.075, 0.065],
            suit,
            12,
        );
        b.ball(v(0.15 * x, 0.79, -0.21), 0.09, if r.kind == Kind::Robot { hex(0x3B4350) } else { white });
    }
    // Scarf
    b.torus(v(0., 0.98, 0.15), id, 0.15, v(0.07, 0.06, 0.).xy(), 1., acc, (18, 8));

    let eyes = |h: &mut Mb, x: f32, y: f32, z: f32, r: f32, iris: u32| {
        for s in [-1f32, 1.] {
            let q = Quat::from_rotation_y(-s * 0.22);
            h.sq(v(x * s, y, z), v(r, r * 1.25, r * 0.55), (1., 1.), q, white, 16);
            h.sq(v(x * s * 0.95, y, z - r * 0.36), v(r * 0.62, r * 0.82, r * 0.34), (1., 1.), q, hex(iris), 14);
            h.sq(v(x * s * 0.94, y, z - r * 0.52), v(r * 0.38, r * 0.55, r * 0.26), (1., 1.), q, black, 12);
            h.ball(v(x * s * 0.94 + r * 0.18, y + r * 0.35, z - r * 0.74), r * 0.15, white);
        }
    };
    let head = |h: &mut Mb, r: Vec3, c| {
        h.sq(v(0., 0.33, 0.), r, (0.92, 0.92), id, c, 28);
    };
    match r.kind {
        Kind::Fox => {
            head(&mut h, v(0.36, 0.32, 0.32), fur);
            let s = h.len();
            h.sq(v(0., 0.24, -0.3), v(0.17, 0.12, 0.26), (0.9, 0.9), id, cream, 18);
            h.deform(s, |q| v(q.x * (1. - 0.55 * smooth(-0.25, -0.55, q.z)), q.y, q.z));
            h.ball(v(0., 0.27, -0.55), 0.055, black);
            for x in [-1f32, 1.] {
                h.sq(v(0.23 * x, 0.2, -0.14), v(0.17, 0.14, 0.17), (1., 1.), id, cream, 14);
                h.cone(v(0.22 * x, 0.52, 0.02), v(0.32 * x, 0.94, 0.04), 0.14, fur);
                h.cone(v(0.225 * x, 0.54, -0.045), v(0.31 * x, 0.86, 0.0), 0.085, hex(0x3A2119));
            }
            eyes(&mut h, 0.15, 0.4, -0.27, 0.085, 0x3FA34D);
            b.tube(&[v(0., 0.6, 0.5), v(0.15, 0.7, 0.8), v(0.2, 0.98, 0.98), v(0.16, 1.2, 1.02)], &[0.07, 0.15, 0.15, 0.03], fur, 12);
            b.ball(v(0.17, 1.17, 1.02), 0.085, cream);
        }
        Kind::Frog => {
            head(&mut h, v(0.42, 0.27, 0.35), fur);
            h.sq(v(0., 0.22, -0.06), v(0.4, 0.15, 0.32), (0.9, 0.9), id, hex(0xD9F2A5), 20);
            for x in [-1f32, 1.] {
                h.ball(v(0.22 * x, 0.58, -0.06), 0.16, fur);
                h.ball(v(0.07 * x, 0.36, -0.345), 0.018, hex(0x2A6B2A));
            }
            eyes(&mut h, 0.22, 0.6, -0.15, 0.105, 0xE8A317);
            h.tube(&[v(-0.24, 0.23, -0.3), v(0., 0.18, -0.385), v(0.24, 0.23, -0.3)], &[0.014], hex(0x2A6B2A), 6);
        }
        Kind::Robot => {
            h.sq(v(0., 0.33, 0.), v(0.36, 0.29, 0.31), (0.3, 0.3), id, fur, 28);
            h.sq(v(0., 0.35, -0.26), v(0.29, 0.18, 0.08), (0.3, 0.3), id, black, 20);
            for x in [-1f32, 1.] {
                h.sq(v(0.13 * x, 0.37, -0.33), v(0.065, 0.085, 0.03), (0.6, 0.6), id, [0.2, 5., 7., 1.], 12);
                h.cyl(v(0.34 * x, 0.35, 0.), v(0.44 * x, 0.35, 0.), 0.1, acc, 14);
            }
            h.cyl(v(0., 0.6, 0.), v(0., 0.82, 0.), 0.02, hex(0x6A7480), 8);
            h.ball(v(0., 0.86, 0.), 0.065, [8., 1.8, 0.2, 1.]);
            for k in -2..=2 {
                h.cube(v(k as f32 * 0.06, 0.12, -0.3), v(0.012, 0.03, 0.015), id, hex(0x4A5460));
            }
        }
        Kind::Cat => {
            head(&mut h, v(0.37, 0.31, 0.32), fur);
            for x in [-1f32, 1.] {
                h.ball(v(0.075 * x, 0.23, -0.3), 0.095, hex(0xE9E3F2));
                h.cone(v(0.22 * x, 0.5, 0.02), v(0.29 * x, 0.82, 0.02), 0.15, fur);
                h.cone(v(0.225 * x, 0.52, -0.045), v(0.285 * x, 0.75, -0.02), 0.09, hex(0xE88BA8));
                for k in 0..3 {
                    let y = 0.27 - k as f32 * 0.05;
                    h.cyl(v(0.12 * x, 0.23, -0.34), v(0.42 * x, y, -0.3), 0.006, white, 5);
                }
            }
            h.ball(v(0., 0.29, -0.38), 0.035, hex(0xE88BA8));
            eyes(&mut h, 0.155, 0.4, -0.275, 0.09, 0xF2C230);
            // Tiny crown
            h.torus(v(0., 0.65, 0.), id, 0.12, Vec2::splat(0.03), 1., acc, (18, 8));
            for k in 0..5 {
                let a = k as f32 / 5. * PI * 2.;
                let o = v(a.cos() * 0.12, 0.66, a.sin() * 0.12);
                h.cone(o, o + v(0., 0.13, 0.), 0.035, acc);
            }
            b.tube(&[v(0., 0.6, 0.5), v(-0.12, 0.8, 0.75), v(-0.05, 1.1, 0.85), v(-0.18, 1.3, 0.9)], &[0.05, 0.05, 0.045, 0.02], fur, 10);
        }
        Kind::Bear => {
            head(&mut h, v(0.42, 0.37, 0.37), fur);
            h.sq(v(0., 0.24, -0.3), v(0.18, 0.14, 0.17), (1., 1.), id, hex(0xD9B38A), 18);
            h.sq(v(0., 0.3, -0.45), v(0.07, 0.05, 0.05), (1., 1.), id, black, 12);
            for x in [-1f32, 1.] {
                h.ball(v(0.31 * x, 0.63, 0.02), 0.135, fur);
                h.ball(v(0.31 * x, 0.63, -0.07), 0.085, hex(0xD9B38A));
                h.sq(v(0.15 * x, 0.55, -0.31), v(0.09, 0.022, 0.03), (0.8, 0.8), Quat::from_rotation_z(-0.3 * x), hex(0x3A2415), 10);
            }
            eyes(&mut h, 0.15, 0.43, -0.32, 0.072, 0x4A2C17);
        }
        Kind::Penguin => {
            head(&mut h, v(0.36, 0.34, 0.33), fur);
            for x in [-1f32, 1.] {
                h.ball(v(0.12 * x, 0.32, -0.12), 0.235, white);
            }
            h.sq(v(0., 0.3, -0.36), v(0.11, 0.055, 0.16), (0.9, 0.9), id, hex(0xFF9E1B), 16);
            eyes(&mut h, 0.125, 0.42, -0.3, 0.075, 0x274A8A);
            // Aviator goggles pushed up
            h.torus(v(0., 0.54, 0.), Quat::from_rotation_x(-0.25), 0.3, Vec2::splat(0.03), 1., hex(0x5B3A22), (24, 8));
            for x in [-1f32, 1.] {
                h.sq(v(0.12 * x, 0.6, -0.27), v(0.1, 0.08, 0.05), (0.9, 0.9), Quat::from_rotation_x(0.5), hex(0x9FE8FF), 14);
            }
        }
        Kind::Alien => {
            let s = h.len();
            head(&mut h, v(0.38, 0.38, 0.33), fur);
            h.deform(s, |q| v(q.x * (0.72 + 0.42 * smooth(0.05, 0.6, q.y)), q.y, q.z));
            for (x, y, r) in [(-0.21, 0.4, 0.09), (0., 0.5, 0.1), (0.21, 0.4, 0.09)] {
                h.ball(v(x, y, -0.27), r, white);
                h.ball(v(x * 0.97, y, -0.31), r * 0.68, hex(0x7A1FB0));
                h.ball(v(x * 0.96, y, -0.335), r * 0.45, black);
            }
            for x in [-1f32, 1.] {
                h.tube(&[v(0.13 * x, 0.66, 0.), v(0.2 * x, 0.85, 0.), v(0.3 * x, 0.93, -0.03)], &[0.022], fur, 8);
                h.ball(v(0.31 * x, 0.94, -0.03), 0.06, [4., 0.6, 3., 1.]);
            }
            h.tube(&[v(-0.1, 0.2, -0.28), v(0., 0.165, -0.31), v(0.1, 0.2, -0.28)], &[0.014], hex(0x1E6B52), 6);
        }
        Kind::Bunny => {
            head(&mut h, v(0.35, 0.31, 0.31), fur);
            for x in [-1f32, 1.] {
                h.ball(v(0.07 * x, 0.23, -0.28), 0.09, white);
                h.cube(v(0.022 * x, 0.145, -0.33), v(0.02, 0.04, 0.01), id, white);
                let lean = Quat::from_rotation_z(-0.16 * x) * Quat::from_rotation_x(0.2);
                h.sq(v(0.16 * x, 0.88, 0.07), v(0.085, 0.36, 0.05), (1., 1.), lean, fur, 16);
                h.sq(v(0.157 * x, 0.87, 0.035), v(0.05, 0.28, 0.03), (1., 1.), lean, hex(0xF2A0B5), 14);
            }
            h.sq(v(0., 0.29, -0.355), v(0.04, 0.028, 0.03), (1., 1.), id, hex(0xF27C9B), 10);
            eyes(&mut h, 0.15, 0.39, -0.265, 0.085, 0x3C74D9);
        }
    }
    (b, h)
}
