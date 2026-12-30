//! Luminous tread sleeves. Generate the seamless, mipmapped textures
//! once and instance the selected one on all four wheels.
use crate::{geom::Mb, materials::texture, racers::WHEEL_SETS, util::*};
use bevy::prelude::*;
use std::f32::consts::TAU;

pub struct Sleeve {
    pub mesh: Handle<Mesh>,
    pub material: Handle<StandardMaterial>,
    pub strip: Handle<Image>,
}

struct Pattern {
    primary: u32,
    accent: u32,
    width: f32,
    repeat: usize,
    ink: fn(f32, f32, usize) -> u32,
}

// One tile along the tread, with x and y running from -1 to +1.
// 0 leaves a dark channel, 1 is the live winding and 2 the highlight.
fn pattern(model: &str) -> Pattern {
    let make = |primary, accent, width, repeat, ink: fn(f32, f32, usize) -> u32| Pattern { primary, accent, width, repeat, ink };
    match model {
        "wheel.street" => make(0x17D9FF, 0xABFEFF, 0.36, 8, |x, y, _| {
            if y.abs() > 0.65 { 1 } else if x.abs() < 0.57 && y.abs() < 0.22 { 2 } else { 0 }
        }),
        "wheel.mudder" => make(0x99FF16, 0xFFE836, 0.48, 9, |x, y, _| {
            if (x + 0.86 * y.abs() - 0.39).abs() < 0.48 { if y.abs() < 0.22 { 2 } else { 1 } } else { 0 }
        }),
        "wheel.turbine" => make(0x5168FF, 0x28F7FF, 0.35, 10, |x, y, _| {
            let u = (x + 0.82 * y + 0.28 * y * y).rem_euclid(2.);
            if u < 0.23 { 2 } else if u < 1.02 - 0.35 * y { 1 } else { 0 }
        }),
        "wheel.halo" => make(0xE059FF, 0xFFEFFF, 0.32, 6, |x, y, _| {
            let d = x.hypot(y);
            if d < 0.2 { 2 } else if (d - 0.78).abs() < 0.19 { 1 } else { 0 }
        }),
        "wheel.whitewall" => make(0xFFF6C9, 0xFF3936, 0.34, 6, |_, y, _| {
            if y.abs() < 0.44 { 1 } else if y.abs() > 0.72 { 2 } else { 0 }
        }),
        "wheel.wire" => make(0x0AE6BE, 0xD3FFFF, 0.29, 8, |x, y, _| {
            if (x - y).abs() < 0.23 { 2 } else if (x + y).abs() < 0.23 { 1 } else { 0 }
        }),
        "wheel.cog" => make(0xFF690A, 0xFFDA48, 0.4, 10, |x, y, _| {
            if (y - x.signum() * 0.58).abs() < 0.31 || x.abs() < 0.24 { 1 } else if y.abs() < 0.2 { 2 } else { 0 }
        }),
        "wheel.donut" => make(0xFF3A9F, 0xFFF182, 0.3, 10, |x, y, i| {
            let u = y + if i % 2 == 0 { x } else { -x };
            if u.abs() < 0.26 && x.abs() < 0.53 { 2 } else if y < 0.57 + 0.26 * (x * TAU).cos() { 1 } else { 0 }
        }),
        "wheel.slick" => make(0xFFCB08, 0xFF5526, 0.44, 12, |_, y, i| {
            if y.abs() > 0.73 { 2 } else if (y > 0.) == (i % 2 == 0) { 1 } else { 0 }
        }),
        "wheel.disc" => make(0xCF4FFF, 0x1DE8FF, 0.29, 4, |x, y, _| {
            let r = (x * TAU * 0.5).sin();
            if (y - r * 0.62).abs() < 0.24 { 1 } else if (y + r * 0.62).abs() < 0.24 { 2 } else { 0 }
        }),
        "wheel.daisy" => make(0xFFEC9D, 0xFF672E, 0.32, 6, |x, y, _| {
            let r = x.hypot(y);
            if r < 0.32 { 2 } else if r < 0.65 + 0.27 * (5. * y.atan2(x)).cos() { 1 } else { 0 }
        }),
        "wheel.scoop" => make(0x0098FF, 0x68FFB4, 0.43, 6, |x, y, _| {
            let w = y + 0.54 * (x * TAU * 0.5).sin();
            if w.abs() < 0.27 { 2 } else if w > 0.46 { 1 } else { 0 }
        }),
        "wheel.gem" => make(0x2FE0FF, 0xFF6FC4, 0.34, 8, |x, y, i| {
            let d = x.abs() * 1.1 + y.abs();
            if d < 0.42 { 2 - (i % 2) as u32 } else if (d - 0.78).abs() < 0.17 { 1 + (i % 2) as u32 } else { 0 }
        }),
        "wheel.pinwheel" => make(0xFF5A3C, 0xFFF0B8, 0.32, 7, |x, y, _| {
            let turn = (y.atan2(x) / TAU + 0.16 * x.hypot(y)).rem_euclid(1.) * 6.;
            if x.hypot(y) > 0.97 { 0 } else { 1 + turn as u32 % 2 }
        }),
        _ => panic!("missing hover texture for {model}"),
    }
}

pub fn trail(model: &str) -> [f32; 3] {
    let [r, g, b, _] = hex(pattern(model).primary);
    [r * 3.4, g * 3.4, b * 3.4]
}

impl Pattern {
    fn pixel(&self, u: f32, v: f32) -> [f32; 4] {
        let t = u * self.repeat as f32;
        let (x, y) = (2. * t.fract() - 1., 2. * v - 1.);
        let code = (self.ink)(x, y, t as usize);
        let c = match code {
            1 => self.primary,
            2 => self.accent,
            _ => 0x10142A,
        };
        hex(c)
    }

    fn mesh(&self) -> Mesh {
        let mut m = Mb::new();
        // Chamfered edges clear the Mudder lugs and Scoop paddles. The
        // middle remains open so the chosen hub and rim paint are visible.
        let w = self.width;
        let profile = [(-w, 0.99, 0.), (-0.82 * w, 1.09, 0.05), (0.82 * w, 1.09, 0.95), (w, 0.99, 1.)];
        for i in 0..40 {
            let (a, b) = (i as f32 / 40., (i + 1) as f32 / 40.);
            for pair in profile.windows(2) {
                let (l, r) = (pair[0], pair[1]);
                let at = |u: f32, (x, radius, _): (f32, f32, f32)| {
                    let (s, c) = (TAU * u).sin_cos();
                    Vec3::new(x, c * radius, s * radius)
                };
                m.quad([at(a, l), at(b, l), at(b, r), at(a, r)], [[a, l.2], [b, l.2], [b, r.2], [a, r.2]], [1.; 4]);
            }
        }
        m.mesh()
    }
}

pub fn load(me: &mut Assets<Mesh>, ma: &mut Assets<StandardMaterial>, im: &mut Assets<Image>) -> Vec<Sleeve> {
    WHEEL_SETS.iter().map(|part| {
        let p = pattern(part.model);
        let strip = im.add(texture(512, 64, false, |x, y| p.pixel((x as f32 + 0.5) / 512., (y as f32 + 0.5) / 64.)));
        let material = ma.add(StandardMaterial {
            base_color: Color::BLACK,
            emissive: LinearRgba::rgb(3.3, 3.3, 3.3),
            emissive_texture: Some(strip.clone()),
            perceptual_roughness: 0.4,
            ..default()
        });
        Sleeve { mesh: me.add(p.mesh()), material, strip }
    }).collect()
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn each_tire_has_its_own_luminous_tread() {
        let mut designs = std::collections::HashSet::new();
        for wheel in &WHEEL_SETS {
            let p = pattern(wheel.model);
            let ink: Vec<_> = (0..2048).map(|i| {
                let t = (i % 128) as f32 / 128. * p.repeat as f32;
                (p.ink)(2. * t.fract() - 1., (i / 128) as f32 / 8. - 1., t as usize)
            }).collect();
            assert!(ink.contains(&1) && ink.contains(&2) && designs.insert(ink), "{}", wheel.name);
        }
    }
}
