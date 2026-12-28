//! Small maths helpers: random numbers, noise, smoothing.
use bevy::prelude::*;

#[derive(Clone, Resource)]
pub struct Rng(pub u32);

impl Rng {
    pub fn new(seed: u32) -> Self {
        Self(seed.wrapping_mul(0x9E37_79B9) | 1)
    }
    pub fn u32(&mut self) -> u32 {
        self.0 ^= self.0 << 13;
        self.0 ^= self.0 >> 17;
        self.0 ^= self.0 << 5;
        self.0
    }
    pub fn f(&mut self) -> f32 {
        (self.u32() >> 8) as f32 / (1u32 << 24) as f32
    }
    pub fn range(&mut self, a: f32, b: f32) -> f32 {
        a + (b - a) * self.f()
    }
    pub fn index(&mut self, n: usize) -> usize {
        (self.u32() >> 4) as usize % n.max(1)
    }
    pub fn dir(&mut self) -> Vec3 {
        Vec3::new(self.range(-1., 1.), self.range(-1., 1.), self.range(-1., 1.)).normalize_or(Vec3::Y)
    }
}

pub fn hash2(x: i32, y: i32) -> f32 {
    let mut h = (x as u32).wrapping_mul(374_761_393) ^ (y as u32).wrapping_mul(668_265_263);
    h = (h ^ (h >> 13)).wrapping_mul(1_274_126_177);
    ((h ^ (h >> 16)) & 0xFF_FFFF) as f32 / 16_777_215.0
}

/// Value noise in 0..1. `period` > 0 makes it tile.
pub fn noise(x: f32, y: f32, period: i32) -> f32 {
    let (xi, yi) = (x.floor(), y.floor());
    let (fx, fy) = (x - xi, y - yi);
    let (u, v) = (fx * fx * (3. - 2. * fx), fy * fy * (3. - 2. * fy));
    let w = |a: i32| if period > 0 { a.rem_euclid(period) } else { a };
    let (x0, y0, x1, y1) = (w(xi as i32), w(yi as i32), w(xi as i32 + 1), w(yi as i32 + 1));
    let a = hash2(x0, y0) * (1. - u) + hash2(x1, y0) * u;
    let b = hash2(x0, y1) * (1. - u) + hash2(x1, y1) * u;
    a * (1. - v) + b * v
}

pub fn fbm(x: f32, y: f32, octaves: u32, period: i32) -> f32 {
    let (mut s, mut a, mut f, mut n) = (0., 0.5, 1., 0.);
    for o in 0..octaves {
        s += a * noise(x * f + o as f32 * 17., y * f + o as f32 * 31., period * f as i32);
        n += a;
        a *= 0.5;
        f *= 2.;
    }
    s / n
}

pub fn smooth(a: f32, b: f32, x: f32) -> f32 {
    let t = ((x - a) / (b - a)).clamp(0., 1.);
    t * t * (3. - 2. * t)
}
pub fn mix(a: f32, b: f32, t: f32) -> f32 {
    a + (b - a) * t
}
/// Frame-rate independent exponential smoothing.
pub fn damp(a: f32, b: f32, rate: f32, dt: f32) -> f32 {
    b + (a - b) * (-rate * dt).exp()
}
pub fn wrap_angle(a: f32) -> f32 {
    use std::f32::consts::{PI, TAU};
    (a + PI).rem_euclid(TAU) - PI
}
/// Heading 0 faces -Z, positive turns left (matches Bevy's Y rotation).
pub fn heading(yaw: f32) -> Vec3 {
    Vec3::new(-yaw.sin(), 0., -yaw.cos())
}
pub fn yaw_of(d: Vec3) -> f32 {
    (-d.x).atan2(-d.z)
}

/// sRGB hex to linear RGBA, as mesh vertex colours expect.
pub fn hex(h: u32) -> [f32; 4] {
    let l = Color::srgb_u8((h >> 16) as u8, (h >> 8) as u8, h as u8).to_linear();
    [l.red, l.green, l.blue, 1.]
}
pub fn scale_col(c: [f32; 4], k: f32) -> [f32; 4] {
    [c[0] * k, c[1] * k, c[2] * k, c[3]]
}
pub fn mix_col(a: [f32; 4], b: [f32; 4], t: f32) -> [f32; 4] {
    std::array::from_fn(|i| mix(a[i], b[i], t))
}

/// Compute `f(0..n)` across all cores, in order.
pub fn par<T: Send>(n: usize, f: impl Fn(usize) -> T + Sync) -> Vec<T> {
    let cores = std::thread::available_parallelism().map_or(1, |c| c.get());
    let size = n.div_ceil(cores).max(1);
    if n < 8 || cores == 1 {
        return (0..n).map(f).collect();
    }
    let f = &f;
    std::thread::scope(|s| {
        let jobs: Vec<_> = (0..n.div_ceil(size))
            .map(|k| s.spawn(move || (k * size..((k + 1) * size).min(n)).map(f).collect::<Vec<T>>()))
            .collect();
        jobs.into_iter().flat_map(|j| j.join().unwrap()).collect()
    })
}
/// Assign only when different, so change detection stays quiet.
pub fn put<T: PartialEq>(a: &mut Mut<T>, v: T)
where
    T: 'static,
{
    if **a != v {
        **a = v;
    }
}
