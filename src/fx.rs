//! Particles and skid marks, each drawn as one dynamic mesh.
use crate::{audio::*, blast::{Blast, Hold, Shape}, geom::*, kart::*, look::Fluid, materials::dot_image, race::*, track::*, util::*, view::{Eye, layer}};
use bevy::{camera::visibility::{NoFrustumCulling, RenderLayers}, light::NotShadowCaster, prelude::*};

#[derive(Clone)]
pub struct P {
    pub pos: Vec3,
    pub vel: Vec3,
    pub size: f32,
    pub grow: f32,
    pub col: [f32; 4],
    pub life: f32,
    pub max: f32,
    pub drag: f32,
    pub grav: f32,
    pub add: bool,
    /// Stretch along velocity, for sparks.
    pub streak: f32,
}

#[derive(Resource)]
pub struct Particles {
    v: Vec<P>,
    /// Bigger shapes waiting to be set off.
    pub blasts: Vec<Blast>,
    pub rng: Rng,
}
impl Default for Particles {
    fn default() -> Self {
        Self { v: vec![], blasts: vec![], rng: Rng::new(5) }
    }
}
impl Particles {
    pub fn add(&mut self, p: P) {
        if self.v.len() < 1800 {
            self.v.push(p);
        }
    }
    pub fn clear(&mut self) {
        self.v.clear();
        self.blasts.clear();
    }
    pub fn burst(&mut self, pos: Vec3, n: usize, c: [f32; 3], speed: f32, size: f32, life: f32) {
        for _ in 0..n {
            let vel = (self.rng.dir() + Vec3::Y * 0.5) * speed * self.rng.range(0.3, 1.);
            let life = life * self.rng.range(0.6, 1.2);
            self.add(P { pos, vel, size, grow: -0.7, col: [c[0], c[1], c[2], 1.], life, max: life, drag: 2.5, grav: 9., add: true, streak: 0.03 });
        }
    }
    pub fn trail(&mut self, pos: Vec3, c: [f32; 3], size: f32, life: f32) {
        self.add(P { pos, vel: Vec3::ZERO, size, grow: -0.8, col: [c[0], c[1], c[2], 0.8], life, max: life, drag: 0., grav: 0., add: true, streak: 0. });
    }
    pub fn smoke(&mut self, pos: Vec3, vel: Vec3, c: [f32; 3], a: f32, size: f32, life: f32) {
        self.add(P { pos, vel, size, grow: 2.2, col: [c[0], c[1], c[2], a], life, max: life, drag: 2., grav: -1.2, add: false, streak: 0. });
    }
    /// A fireball in the colour of whatever went off. Quickly gone, as somebody is likely to be driving through it.
    pub fn explode(&mut self, p: Vec3, c: [f32; 3]) {
        let ball = Blast { shape: Shape::Burst, hold: Hold::At(p + Vec3::Y * 0.3), size: (0.5, 1.75), grow: 0.22, life: 0.42, age: 0., col: c, hot: [5.5, 4.4, 2.2] };
        self.blasts.push(ball);
        self.blasts.push(Blast { shape: Shape::Ring, hold: Hold::At(p - Vec3::Y * 0.4), size: (0.8, 4.4), grow: 0.3, life: 0.36, ..ball });
        for _ in 0..26 {
            let vel = (self.rng.dir() + Vec3::Y * 0.5) * self.rng.range(6., 15.);
            let life = self.rng.range(0.25, 0.55);
            self.add(P { pos: p, vel, size: 0.10, grow: -0.6, col: [c[0], c[1], c[2], 1.], life, max: life, drag: 2.2, grav: 14., add: true, streak: 0.045 });
        }
        for _ in 0..6 {
            let d = self.rng.dir() * 3.6 + Vec3::Y * 2.;
            self.smoke(p + d * 0.15, d, [0.42, 0.40, 0.42], 0.34, 0.34, 0.75);
        }
    }
    /// Goo flung over ground that faces `up`.
    pub fn splat(&mut self, p: Vec3, up: Vec3, size: f32) {
        self.blasts.push(Blast { shape: Shape::Splat, hold: Hold::Lie(p, up), size: (size * 0.35, size), grow: 0.16, life: 1.3, age: 0., col: [0.13, 0.62, 0.04], hot: [0.8, 1.25, 0.6] });
        for i in 0..24 {
            let vel = (self.rng.dir().with_y(0.) * 1.3 + up * self.rng.range(0.7, 1.6)) * self.rng.range(2.5, 5.5);
            let life = self.rng.range(0.4, 0.8);
            let col = if i % 4 == 0 { [0.5, 1.1, 0.3, 1.] } else { [0.14, 0.66, 0.05, 1.] };
            self.add(P { pos: p + up * 0.25, vel, size: 0.07 + 0.09 * (i % 3) as f32 * 0.5, grow: -0.2, col, life, max: life, drag: 0.5, grav: 17., add: false, streak: 0.022 });
        }
    }
    /// What a whirlwind standing at `p` picks up: `size` is how wide it is, and `vel` where it is going.
    pub fn whirl(&mut self, p: Vec3, vel: Vec3, size: f32, dt: f32) {
        for i in 0..6 {
            if self.rng.f() > 60. * dt {
                continue;
            }
            let (s, c) = (self.rng.f() * std::f32::consts::TAU).sin_cos();
            let (out, h) = (Vec3::new(c, 0., s), self.rng.f());
            let round = out.cross(Vec3::Y);
            if i < 2 {
                // Dust off the ground
                let v = vel * 0.55 + round * 7. + out * 2.5 + Vec3::Y * 1.6;
                self.smoke(p + out * size * 0.7 + Vec3::Y * 0.15, v, [0.80, 0.76, 0.69], 0.42, 0.34, 0.6);
            } else {
                // Leaves and grit going round and up, wider as it rises
                let col = [[0.30, 0.42, 0.12, 1.], [0.46, 0.30, 0.13, 1.], [0.85, 0.82, 0.74, 1.]][(h * 2.99) as usize];
                let v = vel * 0.9 + round * (8. + 5. * h) + Vec3::Y * 4.;
                let (life, grit) = (self.rng.range(0.25, 0.5), 0.05 + 0.05 * self.rng.f());
                self.add(P { pos: p + out * size * (0.45 + 0.6 * h) + Vec3::Y * h * size * 2., vel: v, size: grit, grow: 0., col, life, max: life, drag: 0.4, grav: 0., add: false, streak: 0.014 });
            }
        }
    }
    /// A bright, solid line for this frame only, which lasts `dt`.
    pub fn line(&mut self, a: Vec3, b: Vec3, c: [f32; 3], size: f32, dt: f32) {
        let d = (b - a) * 0.5;
        // Stretched to length by its streak, so it hardly moves
        self.add(P { pos: a + d, vel: d * 1e-3, size, grow: 0., col: [c[0], c[1], c[2], 1.], life: dt * 1.5, max: dt * 0.55, drag: 0., grav: 0., add: false, streak: 1e3 });
    }
    /// Dust driven out along the ground on every side.
    pub fn kick_up(&mut self, p: Vec3, n: usize, speed: f32) {
        for i in 0..n {
            let (s, c) = ((i as f32 + self.rng.f()) / n as f32 * std::f32::consts::TAU).sin_cos();
            let out = Vec3::new(c, 0., s);
            let v = out * speed * self.rng.range(0.7, 1.1) + Vec3::Y * 1.2;
            self.smoke(p + out * 1.2 + Vec3::Y * 0.2, v, [0.8, 0.77, 0.72], 0.32, 0.42, 0.7);
        }
    }
    /// A Comet's feathers, tumbling down.
    pub fn plumes(&mut self, p: Vec3, n: usize) {
        for i in 0..n {
            let vel = (self.rng.dir() + Vec3::Y * 0.7) * self.rng.range(5., 13.);
            let life = self.rng.range(0.7, 1.4);
            let col = if i % 3 == 0 { [1.4, 0.75, 0.1, 1.] } else { [0.45, 0.14, 0.85, 1.] };
            self.add(P { pos: p, vel, size: 0.13, grow: -0.3, col, life, max: life, drag: 2.6, grav: 5., add: false, streak: 0.035 });
        }
    }
    /// A hoop bursting outwards, seen by someone flying through it along `dir`.
    pub fn halo(&mut self, p: Vec3, dir: Vec3, c: [f32; 3]) {
        let r = dir.with_y(0.).normalize_or(Vec3::Z).cross(Vec3::Y);
        for k in 0..44 {
            let (s, u) = (k as f32 / 44. * std::f32::consts::TAU).sin_cos();
            let out = r * u + Vec3::Y * s;
            self.add(P { pos: p + out * HOOP_R, vel: out * 9. + dir * 20., size: 0.13, grow: -0.1, col: [c[0], c[1], c[2], 1.], life: 0.45, max: 0.45, drag: 1.5, grav: 0., add: true, streak: 0.05 });
        }
    }
    pub fn ring(&mut self, p: Vec3, c: [f32; 3]) {
        for k in 0..48 {
            let a = k as f32 / 48. * std::f32::consts::TAU;
            self.add(P { pos: p, vel: Vec3::new(a.cos(), 0., a.sin()) * 26., size: 0.4, grow: 0.5, col: [c[0], c[1], c[2], 1.], life: 0.7, max: 0.7, drag: 1.2, grav: 0., add: true, streak: 0.04 });
        }
    }
}

const SKIDS: usize = 900;
#[derive(Resource)]
pub struct FxMeshes {
    /// Glowing and smoky particles, turned to face each player's camera.
    eyes: Vec<[Handle<Mesh>; 2]>,
    skid: Handle<Mesh>,
    quads: Vec<[Vec3; 4]>,
    alpha: Vec<f32>,
    head: usize,
    last: Vec<Option<[Vec3; 4]>>,
    /// Skid marks need redrawing, and time since they last were.
    dirty: bool,
    stale: f32,
    empty: [[bool; 2]; MAX_PLAYERS],
}

pub fn setup(mut c: Commands, mut me: ResMut<Assets<Mesh>>, mut ma: ResMut<Assets<StandardMaterial>>, mut im: ResMut<Assets<Image>>) {
    let dot = im.add(dot_image());
    let mut mk = |tex: Option<Handle<Image>>, mode, bias, eye: Option<usize>| {
        let mut b = Mb::new();
        b.quad([Vec3::ZERO; 4], [[0.; 2]; 4], [0.; 4]);
        let m = me.add(b.mesh());
        let mat = ma.add(StandardMaterial {
            base_color_texture: tex,
            unlit: true,
            alpha_mode: mode,
            cull_mode: None,
            depth_bias: bias,
            fog_enabled: false,
            ..default()
        });
        let mut e = c.spawn((Mesh3d(m.clone()), MeshMaterial3d(mat), Transform::IDENTITY, NoFrustumCulling, NotShadowCaster));
        if let Some(i) = eye {
            e.insert(RenderLayers::layer(layer(i)));
        }
        m
    };
    let r = FxMeshes {
        eyes: (0..MAX_PLAYERS).map(|i| [mk(Some(dot.clone()), AlphaMode::Add, 5., Some(i)), mk(Some(dot.clone()), AlphaMode::Blend, 0., Some(i))]).collect(),
        skid: mk(None, AlphaMode::Blend, 50., None),
        quads: vec![[Vec3::ZERO; 4]; SKIDS],
        alpha: vec![0.; SKIDS],
        head: 0,
        last: vec![None; 8],
        dirty: true,
        stale: 0.,
        empty: default(),
    };
    c.insert_resource(r);
    c.init_resource::<Particles>();
}

pub fn reset(p: &mut Particles, m: &mut FxMeshes) {
    p.clear();
    m.alpha.fill(0.);
    m.last.fill(None);
    m.dirty = true;
}

/// Spark colours for drift charge tiers.
pub const TIER_COL: [[f32; 3]; 4] = [[1.4, 1.3, 1.1], [0.2, 3.8, 2.6], [5., 2.6, 0.3], [5., 0.5, 3.6]];

/// Per-kart effects: dust, sparks, flames, skid marks.
pub fn emit(time: Res<Time>, t: Res<Track>, mut fx: ResMut<Particles>, mut m: ResMut<FxMeshes>, q: Query<&Kart, Without<crate::trial::Shade>>) {
    let dt = time.delta_secs();
    if dt <= 0. {
        return;
    }
    let dust = t.def().look.dust;
    for k in &q {
        let (f, up) = (heading(k.yaw), t.up(k.pos, k.s, k.lat));
        let r = f.cross(Vec3::Y);
        let tilt = Quat::from_rotation_arc(Vec3::Y, up);
        let base = k.pos + up * (0.52 * k.hover);
        let wheel = |s: f32| base + tilt * (-f * 0.75 + r * s * (0.8 + 0.24 * k.hover)) + up * (0.06 + 0.2 * k.hover);
        let v = heading(k.travel) * k.speed;
        let chance = |fx: &mut Particles, per_sec: f32| fx.rng.f() < per_sec * dt;
        if k.respawn_t > 0. {
            m.last[k.slot] = None;
            continue;
        }
        if k.grounded && k.wade > 0.03 && k.speed > 4. {
            // Water thrown up from the front wheels, and a wake behind
            let hard = (k.speed / 25.).min(1.2);
            for s in [-1f32, 1.] {
                for _ in 0..5 {
                    if chance(&mut fx, 58. * hard) {
                        let j = fx.rng.dir();
                        let life = fx.rng.range(0.3, 0.65);
                        let at = k.pos + Vec3::Y * (k.wade + 0.05) + f * fx.rng.range(-0.6, 1.) + r * s * 0.95;
                        let size = fx.rng.range(0.05, 0.15);
                        fx.add(P { pos: at, vel: v * 0.45 + r * s * (3.5 * hard) + Vec3::Y * (1.8 + 3.2 * hard) + j, size, grow: 0.1, col: [0.92, 1.05, 1.1, 1.], life, max: life, drag: 0.8, grav: 13., add: false, streak: 0.03 });
                    }
                }
                if chance(&mut fx, 30. * hard) {
                    fx.add(P { pos: k.pos + Vec3::Y * (k.wade + 0.04) - f * 0.9 + r * s * 0.7, vel: v * 0.08 + r * s * 1.6, size: 0.2, grow: 0.9, col: [0.95, 1., 1.02, 0.3], life: 0.5, max: 0.5, drag: 1.5, grav: 0., add: false, streak: 0. });
                }
            }
        }
        if k.glide {
            // Ribbons of air off the wing tips
            let tilt = Quat::from_axis_angle(f, -k.banking());
            for s in [-1f32, 1.] {
                if chance(&mut fx, 70.) {
                    let c = if k.lift < -0.4 || k.boosting() { [2.4, 1.7, 0.5, 0.7] } else { [0.8, 1., 1.15, 0.45] };
                    fx.add(P { pos: k.pos + tilt * (r * s * 2.2 + Vec3::Y * 2.5) + f * 0.1, vel: (v + Vec3::Y * k.vy) * 0.03, size: 0.045, grow: -0.05, col: c, life: 0.6, max: 0.6, drag: 0., grav: 0., add: true, streak: 1. });
                }
            }
        }
        if k.hover > 0.2 && k.speed > 3. {
            let lamp = crate::visual::hover_trail(k.build.wheels().model);
            for side in [-1., 1.] {
                fx.trail(wheel(side), lamp, 0.14 * k.hover, 0.18);
            }
        }
        if k.ev.surge {
            fx.halo(base + up * 0.45, f, [0.2, 4.8, 6.]);
            fx.burst(base, 24, [0.15, 3.6, 5.], 7., 0.16, 0.38);
        }
        let sliding = k.grounded && ((k.drift_dir != 0. || k.spin_t > 0.3) && k.speed > 5. || k.pivot > 0.5);
        if sliding {
            let tier = k.tier();
            let angle = (k.slip.abs() / 0.45).min(1.);
            let c = TIER_COL[tier];
            // Smoke pours off harder the further round the kart is, stained by the charge
            let haze = [0.78, 0.78, 0.82].map(|v: f32| v);
            let haze: [f32; 3] = std::array::from_fn(|i| if tier > 0 { mix(haze[i], (c[i] / 5.).min(1.), 0.3) } else { haze[i] });
            for s in [-1f32, 1.] {
                if k.hover < 0.3 && chance(&mut fx, if k.pivot > 0.5 { 9. } else { 20. + 46. * angle }) {
                    let j = fx.rng.dir();
                    fx.smoke(wheel(s), v * 0.3 - r * k.drift_dir * 2.4 + j * 0.9 + Vec3::Y * 0.9, haze, 0.14 + 0.16 * angle, 0.32 + 0.16 * angle, 0.7);
                }
            }
            if k.drift_dir != 0. {
                // The inside wheel digs in, so it throws the most
                for s in [-1f32, 1.] {
                    let inside = s == k.drift_dir;
                    let n = (30. + tier as f32 * 50.) * (0.6 + 0.7 * angle) * if inside { 1.4 } else { 0.7 };
                    for _ in 0..3 {
                        if chance(&mut fx, n / 2.) {
                            let j = fx.rng.dir();
                            let life = fx.rng.range(0.16, 0.42);
                            fx.add(P {
                                pos: wheel(s),
                                vel: v * 0.55 - f * 4. - r * k.drift_dir * 5. + j * 2.8 + Vec3::Y * 2.8,
                                size: 0.10 + 0.03 * tier as f32,
                                grow: -0.6,
                                col: [c[0], c[1], c[2], 1.],
                                life,
                                max: life,
                                drag: 1.,
                                grav: 15.,
                                add: true,
                                streak: 0.024,
                            });
                        }
                    }
                    if tier > 0 {
                        // Swells just before the next colour
                        let next = TIERS.get(tier).map_or(1., |n| smooth(n - 0.5, *n, k.drift_charge));
                        let beat = 1. + 0.25 * next * (time.elapsed_secs() * 40.).sin();
                        let c = c.map(|v| v * 0.5);
                        fx.trail(wheel(s) + Vec3::Y * 0.1, c, (0.32 + 0.07 * tier as f32) * beat, 0.07);
                    }
                }
                // White-hot grit off the kerb while hugging the inside
                if k.apex && chance(&mut fx, 70.) {
                    let j = fx.rng.dir();
                    let p = k.pos + r * k.drift_dir * 0.95 + up * 0.08;
                    fx.add(P { pos: p, vel: v * 0.7 + j * 2.4 + Vec3::Y * 2., size: 0.07, grow: -0.5, col: [6., 5.4, 4.2, 1.], life: 0.24, max: 0.24, drag: 1., grav: 14., add: true, streak: 0.03 });
                }
            }
        }
        if k.ev.tier_up {
            let c = TIER_COL[k.tier()];
            for s in [-1f32, 1.] {
                fx.burst(wheel(s) + Vec3::Y * 0.1, 10, c, 6., 0.13, 0.3);
            }
        }
        if k.ev.clean {
            fx.burst(k.pos - f * 1.2 + Vec3::Y * 0.4, 26, [2.4, 4.6, 5.], 10., 0.16, 0.45);
        }
        if k.offroad && k.grounded && k.speed > 6. && chance(&mut fx, 50.) {
            let s = if fx.rng.f() < 0.5 { -1. } else { 1. };
            let j = fx.rng.dir();
            fx.smoke(wheel(s), v * 0.3 + j + Vec3::Y * 1.6, dust, 0.4, 0.4, 0.75);
        }
        // A little rises off a loose road
        let loose = t.loose[t.at(k.s)];
        if loose > 0.5 && !k.offroad && k.grounded && k.hover < 0.3 && k.speed > 12. && chance(&mut fx, 26.) {
            let s = if fx.rng.f() < 0.5 { -1. } else { 1. };
            let j = fx.rng.dir();
            fx.smoke(wheel(s), v * 0.25 + j * 0.6 + Vec3::Y * 0.8, dust, 0.34, 0.4, 0.7);
        }
        if k.boosting() {
            for s in [-1f32, 1.] {
                let p = base + tilt * (-f * 1.3 + r * s * 0.34) + up * 0.66;
                for _ in 0..2 {
                    if chance(&mut fx, 60.) {
                        let j = fx.rng.dir();
                        let back = fx.rng.f();
                        fx.add(P { pos: p + v * dt * back, vel: v * 0.62 + j * 0.8, size: 0.26, grow: -0.4, col: [5., 1.7, 0.3, 0.9], life: 0.22, max: 0.22, drag: 1., grav: 0., add: true, streak: 0. });
                    }
                }
            }
        }
        if k.over_t > 0. && chance(&mut fx, 60.) {
            let h = LinearRgba::from(Color::hsl(fx.rng.range(0., 360.), 1., 0.6));
            let j = fx.rng.dir();
            fx.add(P { pos: k.pos + Vec3::Y * 0.7 + j * 0.9, vel: v * 0.7 + j * 2., size: 0.2, grow: -0.5, col: [h.red * 4., h.green * 4., h.blue * 4., 1.], life: 0.5, max: 0.5, drag: 1., grav: -2., add: true, streak: 0. });
        }
        if k.ghost_t > 0. && chance(&mut fx, 30.) {
            let j = fx.rng.dir();
            fx.trail(k.pos + Vec3::Y * 0.7 + j, [0.9, 1.6, 2.4], 0.3, 0.4);
        }
        if k.tow.is_some() && chance(&mut fx, 40.) {
            let j = fx.rng.dir();
            fx.add(P { pos: k.pos + Vec3::Y * 0.8 + j * 1.6, vel: v * 0.2, size: 0.05, grow: 0., col: [1.4, 1.4, 1.2, 0.6], life: 0.25, max: 0.25, drag: 0., grav: 0., add: true, streak: 0.05 });
        }
        if k.slow_t > 0. && chance(&mut fx, 30.) {
            let j = fx.rng.dir();
            fx.trail(k.pos + Vec3::Y * 0.7 + j * 0.9, [1.8, 0.6, 5.], 0.2, 0.18);
        }
        if k.ev.boost {
            fx.burst(k.pos - f * 1.2 + Vec3::Y * 0.5, 20, [5., 2.4, 0.4], 8., 0.2, 0.4);
        }
        if k.ev.trick {
            let c = hex(k.build.trim());
            fx.burst(k.pos + Vec3::Y * 0.6, 26, [c[0] * 4., c[1] * 4., c[2] * 4.], 8., 0.2, 0.5);
        }
        if k.ev.shield_pop {
            fx.blasts.push(Blast { shape: Shape::Dome, hold: Hold::On(k.slot), size: (1.6, 3.6), grow: 0.25, life: 0.36, age: 0., col: [0.5, 2.4, 4.], hot: [4., 5., 5.5] });
            fx.burst(k.pos + Vec3::Y * 0.7, 40, [0.6, 2.6, 4.], 9., 0.2, 0.5);
        }
        if k.spin_t > 0. {
            // Seeing stars
            for i in 0..4 {
                let a = time.elapsed_secs() * 7. + i as f32 * 1.571;
                let at = k.pos + Vec3::new(a.cos() * 0.62, 1.95 + 0.12 * (a * 2.).sin(), a.sin() * 0.62);
                fx.trail(at, [4.6, 3.6, 0.6], 0.15, 0.09);
            }
        }
        if k.draft > 0.15 {
            // Air rushing round a kart in tow, more of it as the boost comes near
            for _ in 0..3 {
                if chance(&mut fx, 34. * k.draft) {
                    let a = fx.rng.range(-0.4, 3.5);
                    let out = r * a.cos() * 1.35 + Vec3::Y * (0.4 + a.sin() * 1.1);
                    fx.add(P { pos: k.pos + f * 2.2 + out, vel: v * 0.35, size: 0.035, grow: 0., col: [1.1, 1.5, 1.8, 0.35 + 0.4 * k.draft], life: 0.28, max: 0.28, drag: 0., grav: 0., add: true, streak: 0.09 });
                }
            }
        }
        if k.ev.draft {
            fx.halo(k.pos + Vec3::Y * 0.6, f, [0.8, 2.6, 3.6]);
        }
        if k.ev.hit {
            fx.burst(k.pos + Vec3::Y * 0.7, 24, [5., 4., 0.8], 9., 0.24, 0.6);
        }
        if k.ev.bump > 5. {
            let side = k.lat.signum();
            fx.burst(k.pos + t.frame(k.s).right * side * 0.9 + Vec3::Y * 0.5, 10, [5., 3.4, 1.2], 7., 0.12, 0.35);
        }
        if k.ev.land > 5. {
            for _ in 0..10 {
                let j = fx.rng.dir().with_y(0.15) * 4.;
                fx.smoke(k.pos + Vec3::Y * 0.1, v * 0.4 + j, dust, 0.35, 0.45, 0.6);
            }
        }
        // Skid marks: a strip per rear wheel
        let mark = |s: f32| {
            let c = k.pos - f * 0.72 + r * s * 0.76 + up * 0.03;
            [c - r * 0.14, c + r * 0.14]
        };
        let (a, b) = (mark(-1.), mark(1.));
        let now = [a[0], a[1], b[0], b[1]];
        if sliding && !k.offroad && k.hover < 0.15 {
            match m.last[k.slot] {
                Some(l) if l[0].distance_squared(now[0]) < 0.36 => {}
                Some(l) if l[0].distance_squared(now[0]) < 9. => {
                    for w in [0, 2] {
                        let h = m.head;
                        m.quads[h] = [l[w], l[w + 1], now[w + 1], now[w]];
                        m.alpha[h] = 1.;
                        m.head = (h + 1) % SKIDS;
                        m.dirty = true;
                    }
                    m.last[k.slot] = Some(now);
                }
                _ => m.last[k.slot] = Some(now),
            }
        } else {
            m.last[k.slot] = None;
        }
    }
}

pub fn draw(
    time: Res<Time>,
    mut fx: ResMut<Particles>,
    mut m: ResMut<FxMeshes>,
    mut meshes: ResMut<Assets<Mesh>>,
    cams: Query<(&Eye, &Transform)>,
) {
    let dt = time.delta_secs();
    fx.v.retain_mut(|p| {
        p.life -= dt;
        p.vel *= (-p.drag * dt).exp();
        p.vel.y -= p.grav * dt;
        p.pos += p.vel * dt;
        p.life > 0.
    });
    for (Eye(n), cam) in &cams {
        let n = *n;
        let (right, up, eye) = (*cam.right(), *cam.up(), cam.translation);
        // Several small pictures do not need every spark
        let far = if cams.iter().len() > 1 { 60. } else { 1e9 };
        let (mut a, mut b) = (Mb::new(), Mb::new());
        for p in &fx.v {
            if p.pos.distance_squared(eye) > far * far {
                continue;
            }
            let age = 1. - p.life / p.max;
            let s = (p.size * (1. + p.grow * age)).max(0.01);
            let mut c = p.col;
            let fade = (1. - age) * smooth(0., 0.08, age + 0.04) * smooth(0.8, 2.5, p.pos.distance(eye) - s * 0.7);
            c[3] *= fade;
            let (x, y) = if p.streak > 0. {
                let view = (p.pos - eye).normalize_or(Vec3::Z);
                let l = p.vel * p.streak;
                let l = l - view * l.dot(view);
                let d = l.normalize_or(up);
                (d * (s + l.length()), view.cross(d) * s)
            } else {
                (right * s, up * s)
            };
            let o = if p.add { &mut a } else { &mut b };
            // Pull smoke towards the eye so the road does not slice through it
            let q = if p.add { p.pos } else { p.pos + (eye - p.pos).normalize_or(up) * s * 1.5 };
            o.quad([q - x - y, q + x - y, q + x + y, q - x + y], [[0., 1.], [1., 1.], [1., 0.], [0., 0.]], c);
        }
        for (i, (h, mut mb)) in m.eyes[n].clone().into_iter().zip([a, b]).enumerate() {
            let empty = mb.len() == 0;
            if empty && m.empty[n][i] {
                continue;
            }
            m.empty[n][i] = empty;
            if empty {
                mb.quad([Vec3::ZERO; 4], [[0.; 2]; 4], [0.; 4]);
            }
            let _ = meshes.insert(&h, mb.mesh());
        }
    }
    // Skid marks fade slowly, so a few redraws a second are plenty
    m.stale += dt;
    if m.dirty || m.stale > 0.25 {
        let fade = m.stale * 0.09;
        let mut sk = Mb::new();
        for i in 0..SKIDS {
            if m.alpha[i] > 0.02 {
                m.alpha[i] -= fade;
                sk.quad(m.quads[i], [[0.; 2]; 4], [0.012, 0.012, 0.016, (m.alpha[i] * 1.2).min(0.42)]);
                m.dirty = true;
            }
        }
        if m.dirty {
            if sk.len() == 0 {
                sk.quad([Vec3::ZERO; 4], [[0.; 2]; 4], [0.; 4]);
            }
            let _ = meshes.insert(&m.skid, sk.mesh());
        }
        m.dirty = false;
        m.stale = 0.;
    }
}

/// Snowfall, pollen and drifting dust around the camera.
pub fn weather(time: Res<Time>, t: Res<Track>, mut fx: ResMut<Particles>, cams: Query<(&Eye, &Transform)>, mut last: Local<[Vec3; MAX_PLAYERS]>, mut due: Local<[f32; MAX_PLAYERS]>) {
    let dt = time.delta_secs().min(0.05);
    for (Eye(n), cam) in &cams {
        let (last, due) = (&mut last[*n], &mut due[*n]);
        let vel = ((cam.translation - *last) / dt.max(1e-3)).clamp_length_max(45.);
        *last = cam.translation;
        let w = &t.def().look.weather;
        if w.rate == 0. {
            return;
        }
        // Nothing falls through a roof. Things that rise or glow may drift in anywhere
        let near = t.nearest(cam.translation.x, cam.translation.z).1 as f32 * t.ds;
        if w.vel.y < 0. && t.indoors(near) {
            continue;
        }
        *due += w.rate * dt / (cams.iter().len() as f32).sqrt();
        while *due >= 1. {
            *due -= 1.;
            // Ahead of the camera, where it is about to be
            let j = fx.rng.dir() * fx.rng.range(5., 20.);
            let at = cam.translation + *cam.forward() * 11. + vel * 0.5 + j;
            let drift = fx.rng.dir();
            // Whatever falls starts higher, and whatever rises lower
            let pos = at - Vec3::Y * w.vel.y * w.life * 0.5;
            let life = w.life * fx.rng.range(0.7, 1.1);
            fx.add(P { pos, vel: w.vel + drift * w.stir, size: w.size, grow: 0., col: w.col, life, max: life, drag: 0., grav: 0., add: w.lit, streak: w.streak });
        }
    }
}

/// Steam, fire, dust and sparks from the track's machines, with their sounds.
pub fn machines(time: Res<Time>, t: Res<Track>, race: Res<Race>, mut fx: ResMut<Particles>, mut sfx: ResMut<SfxQueue>, cams: Query<&Transform, With<Eye>>, q: Query<(&Kart, Option<&Player>)>) {
    let dt = time.delta_secs().min(0.05);
    let ears = Ears::new(cams.iter().map(|c| c.translation));
    let fluid = t.def().look.liquid.map(|l| l.kind);
    for m in &t.machines {
        let p = t.point(m.s, m.d);
        if ears.near(p) > 150. {
            continue;
        }
        let (was, b) = (t.beat(m, race.clock - dt), t.beat(m, race.clock));
        let starts = b.live && !was.live;
        let v = ears.volume(p);
        let mut some = |rate: f32| {
            let n = rate * dt;
            n as usize + (fx.rng.f() < n.fract()) as usize
        };
        match m.act {
            Act::Vent | Act::Flame => {
                let fire = m.act == Act::Flame;
                let (n, wisps) = (some(90. * b.on), some(14. * b.warn));
                for _ in 0..n {
                    let side = fx.rng.dir().with_y(0.) * 0.5;
                    let pos = p + side + Vec3::Y * 0.2;
                    let up = fx.rng.range(9., 15.);
                    if fire {
                        fx.add(P { pos, vel: side * 2.5 + Vec3::Y * up, size: 0.5, grow: 0.9, col: [4.5, 1.5, 0.25, 0.75], life: 0.5, max: 0.5, drag: 1.5, grav: 0., add: true, streak: 0. });
                    } else {
                        let c = if fluid == Some(Fluid::Lava) { [0.45, 0.4, 0.4, 0.4] } else { [0.95, 0.97, 1., 0.42] };
                        fx.add(P { pos, vel: side * 3. + Vec3::Y * up, size: 0.45, grow: 2.2, col: c, life: 0.8, max: 0.8, drag: 1.6, grav: 0., add: false, streak: 0. });
                    }
                }
                for _ in 0..wisps {
                    let d = fx.rng.dir() * 0.6;
                    fx.smoke(p + d.with_y(0.1), Vec3::Y * 2. + d, if fire { [0.25, 0.2, 0.18] } else { [0.9, 0.93, 0.96] }, 0.3, 0.3, 0.7);
                }
                if starts {
                    sfx.play(Sfx::Steam, 0.8 * v);
                }
            }
            Act::Stomp(w) if starts => {
                sfx.play(Sfx::Slam, 0.95 * v);
                let f = t.frame(m.s);
                let dust = t.def().look.dust;
                for k in 0..26 {
                    let a = k as f32 / 26. * std::f32::consts::TAU;
                    let out = f.right * a.cos() + f.tan * a.sin();
                    fx.smoke(p + f.right * a.cos() * w + f.tan * a.sin() * 2. + Vec3::Y * 0.2, out * 7. + Vec3::Y, dust, 0.5, 0.45, 0.8);
                }
            }
            Act::Bolt if starts => {
                sfx.play(Sfx::Zap, 1. * v);
                fx.burst(p + Vec3::Y * 0.3, 30, [4., 6., 12.], 14., 0.22, 0.5);
                fx.ring(p + Vec3::Y * 0.3, [1.5, 2.5, 5.]);
            }
            Act::Cross if starts => sfx.play(Sfx::Warn, 0.7 * v),
            _ => {}
        }
    }
    // Wind shows as streaks across the road
    for z in &t.zones {
        let Does::Wind(v) = z.does else { continue };
        let v = v * crate::track::gust(race.clock);
        let len = t.delta(z.from, z.to);
        let n = 0.03 * len * v.abs() * dt * 3.;
        for _ in 0..n as usize + (fx.rng.f() < n.fract()) as usize {
            let s = z.from + len * fx.rng.f();
            let f = t.frame(s);
            let p = t.point(s, -v.signum() * f.hw * fx.rng.range(0., 1.4)) + Vec3::Y * fx.rng.range(0.4, 5.);
            if ears.near(p) < 70. {
                fx.add(P { pos: p, vel: f.right * v.signum() * 26., size: 0.05, grow: 0., col: [0.95, 0.98, 1., 0.35], life: 0.55, max: 0.55, drag: 0., grav: 0., add: false, streak: 0.09 });
            }
        }
    }
    for (k, me) in &q {
        let v = if me.is_some() { 0.9 } else { 0.6 * ears.volume(k.pos) };
        if k.ev.launch {
            sfx.play(Sfx::Boing, v);
            for i in 0..14 {
                let a = i as f32 / 14. * std::f32::consts::TAU;
                fx.smoke(k.pos, Vec3::new(a.cos(), 0.3, a.sin()) * 5., [0.95, 0.97, 1.], 0.4, 0.35, 0.5);
            }
        }
        if k.ev.squash {
            sfx.play(Sfx::Splat, v);
        }
    }
}
