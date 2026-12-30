//! One file for each kind of place. Each holds its look, its tracks and what stands beside them.
//! See `docs/tracks.md` for how to add another.
pub(crate) use crate::look;
pub use crate::track::BASE;
pub use crate::{audio::*, ctx::*, geom::*, halls::*, look::*, materials::*, track::*, util::*, world::*};
pub use bevy::{light::NotShadowCaster, prelude::*};
pub use std::f32::consts::{PI, TAU};

pub mod candy;
pub mod canyon;
pub mod castle;
pub mod circuit;
pub mod coast;
pub mod desert;
pub mod foundry;
pub mod frost;
pub mod haunted;
pub mod jungle;
pub mod meadow;
pub mod neon;
pub mod sakura;
pub mod sky;
pub mod space;
pub mod sunken;
pub mod volcano;

/// A run of overlapping sun sails. Alternate the high corner so the shadows
/// zigzag across the racing line. Each sheet hangs from four posts.
fn sails(x: &mut Ctx, start: f32, count: usize, palette: [u32; 3]) {
    let t = x.t;
    let mut cloth = Mb::new();
    let mut poles = Mb::new();
    for k in 0..count {
        let s = x.s(start) + k as f32 * 13.;
        if t.indoors(s, 32.) {
            continue;
        }
        let f = t.frame(s);
        let handed = if k % 2 == 0 { 1. } else { -1. };
        let corner = |side: f32, end: f32| {
            let at = s + 4.8 * end;
            let w = t.frame(at).hw + t.shoulder + 0.55;
            let foot = t.point(at, side * w);
            (foot, foot + Vec3::Y * (10.5 + side * handed * end * 1.65))
        };
        for side in [-1., 1.] {
            for end in [-1., 1.] {
                let (a, b) = corner(side, end);
                poles.tube(&[a - Vec3::Y, b], &[0.16, 0.08], hex(0x644536), 8);
                poles.sq(b, Vec3::splat(0.17), (1., 1.), Quat::IDENTITY, hex(0xFFBF43), 8);
            }
        }
        let point = |i: usize, j: usize| {
            let u = i as f32 / 16.;
            let v = j as f32 / 8.;
            let edge = |side| corner(side, -1.).1.lerp(corner(side, 1.).1, v);
            edge(-1.).lerp(edge(1.), u) - Vec3::Y * (u * PI).sin() * 1.8
                + f.tan * (1. - 2. * v) * (u * PI).sin() * 1.3
                + f.right * (1. - 2. * u) * (v * PI).sin() * 1.2
        };
        for i in 0..16 {
            for j in 0..8 {
                let c = if j == 0 || j == 7 || i == 0 || i == 15 {
                    0xFFF3C9
                } else {
                    palette[k % 3]
                };
                cloth.quad([point(i, j), point(i + 1, j), point(i + 1, j + 1), point(i, j + 1)], [[0.; 2]; 4], hex(c));
            }
        }
        x.shade.push((f.pos, 9., 0.24));
    }
    x.cloth(cloth);
    x.solid(poles, 0.6, 0.12);
}

/// A ribbed light tunnel. The rails on the inside of each rib follow the
/// bank, with a gap at the crown which opens towards the exit.
fn conduit(x: &mut Ctx, start: f32, count: usize, colors: [u32; 2]) {
    let mut shell = Mb::new();
    let mut light = Mb::new();
    for k in 0..count {
        let s = x.s(start) + k as f32 * 8.;
        if x.t.indoors(s, 5.) {
            continue;
        }
        let f = x.t.frame(s);
        let u = k as f32 / count.saturating_sub(1).max(1) as f32;
        for side in [-1., 1.] {
            let w = side * (f.hw + x.t.shoulder + 0.85);
            let p = |a: f32, inset: f32| {
                let d = (w - side * inset) * a.cos();
                x.t.point(s, d) + Vec3::Y * (1. + (12. - inset) * a.sin()) + f.tan * (a.sin() * 2.5)
            };
            let rib = |inset| {
                (0..=16)
                    .map(|i| p(-0.14 + (1.68 - u.powi(3) * 0.85) * i as f32 / 16., inset))
                    .collect::<Vec<_>>()
            };
            shell.tube(&rib(0.), &[0.54], hex(0x25314B), 8);
            let color = scale_col(hex(colors[k % 2]), 4.);
            light.tube(&rib(0.51), &[0.14], color, 6);
            for a in [0.12, 0.58] {
                shell.tube(&[p(a - 0.035, 0.), p(a + 0.035, 0.)], &[0.72], hex(0xB2BED1), 8);
            }
        }
        x.shade.push((f.pos, 8., 0.16));
    }
    x.solid(shell, 0.32, 0.52);
    x.glow(light);
}
