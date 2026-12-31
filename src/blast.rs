//! The big, short-lived shapes that items throw out: shock walls, rings, domes, fireballs, lightning, splats and the
//! target under a victim.
use crate::{fx::Particles, geom::Mb, items::{ItemArt, RacePart}, kart::Kart, materials::Kit, track::Track, util::*, visual::KartArt};
use bevy::{
    ecs::system::SystemParam,
    camera::visibility::NoFrustumCulling,
    light::NotShadowCaster,
    mesh::MeshVertexBufferLayoutRef,
    pbr::{MaterialPipeline, MaterialPipelineKey},
    prelude::*,
    render::render_resource::*,
    shader::ShaderRef,
};
use std::f32::consts::TAU;

#[derive(ShaderType, Clone, Copy)]
pub struct GlowLook {
    /// Colour and strength.
    col: Vec4,
    /// Colour where it is hottest.
    hot: Vec4,
    /// Progress, shape, seconds, size.
    how: Vec4,
}
#[derive(Asset, TypePath, AsBindGroup, Clone)]
pub struct Glow {
    #[uniform(0)]
    look: GlowLook,
}
impl Material for Glow {
    fn fragment_shader() -> ShaderRef {
        "embedded://ultra_kart/shaders/blast.wesl".into()
    }
    fn alpha_mode(&self) -> AlphaMode {
        AlphaMode::Premultiplied
    }
    fn enable_prepass() -> bool {
        false
    }
    fn enable_shadows() -> bool {
        false
    }
    fn specialize(_: &MaterialPipeline, d: &mut RenderPipelineDescriptor, _: &MeshVertexBufferLayoutRef, _: MaterialPipelineKey<Self>) -> Result<(), SpecializedMeshPipelineError> {
        // Seen from inside as well
        d.primitive.cull_mode = None;
        Ok(())
    }
}

#[derive(Clone, Copy, PartialEq)]
pub enum Shape {
    /// Bars of sound in a circle, standing on the ground.
    Wall,
    /// A ring racing over the ground.
    Ring,
    Dome,
    /// Marks a victim, and how far the blast will reach.
    Target,
    /// A ball of fire that burns away in holes.
    Burst,
    /// Lightning crawling around a stricken kart.
    Cage,
    /// A strike from the sky. Its size is its height.
    Bolt,
    /// Goo flung flat on the ground.
    Splat,
}
/// Where one stays.
#[derive(Clone, Copy)]
pub enum Hold {
    At(Vec3),
    /// On ground that faces this way.
    Lie(Vec3, Vec3),
    /// Along with the kart in this grid slot.
    On(usize),
    /// The same, for as long as this thing is after them.
    Hunted(usize, Entity),
}
#[derive(Component, Clone, Copy)]
pub struct Blast {
    pub shape: Shape,
    pub hold: Hold,
    /// Radius to begin and end with, in metres.
    pub size: (f32, f32),
    /// Seconds to reach full size, and to be gone.
    pub grow: f32,
    pub life: f32,
    /// Begins below zero to come in late.
    pub age: f32,
    pub col: [f32; 3],
    pub hot: [f32; 3],
}

#[derive(Resource)]
pub struct Shapes {
    flat: Handle<Mesh>,
    wall: Handle<Mesh>,
    dome: Handle<Mesh>,
    bolt: Handle<Mesh>,
}
pub fn setup(mut c: Commands, mut me: ResMut<Assets<Mesh>>) {
    let mut flat = Mb::new();
    flat.quad([Vec3::new(-1., 0., -1.), Vec3::new(-1., 0., 1.), Vec3::new(1., 0., 1.), Vec3::new(1., 0., -1.)], [[0., 0.], [0., 1.], [1., 1.], [1., 0.]], [1.; 4]);
    const N: u32 = 144;
    let mut wall = Mb::new();
    for i in 0..=N {
        let u = i as f32 / N as f32;
        let (s, k) = (u * TAU).sin_cos();
        for y in [0., 1.] {
            // Leaning out a little at the top
            let r = 1. + 0.05 * y;
            wall.vert(Vec3::new(k * r, y, s * r), Vec3::new(k, 0., s), [u, y], [1.; 4]);
        }
        if i < N {
            let a = i * 2;
            wall.idx.extend([a, a + 1, a + 2, a + 2, a + 1, a + 3]);
        }
    }
    let mut dome = Mb::new();
    dome.sq(Vec3::ZERO, Vec3::ONE, (1., 1.), Quat::IDENTITY, [1.; 4], 48);
    // Crossed, so that it is never seen edge on
    let mut bolt = Mb::new();
    for x in [Vec3::X, Vec3::Z] {
        bolt.quad([-x, x, x + Vec3::Y, Vec3::Y - x], [[0., 0.], [1., 0.], [1., 1.], [0., 1.]], [1.; 4]);
    }
    c.insert_resource(Shapes { flat: me.add(flat.mesh()), wall: me.add(wall.mesh()), dome: me.add(dome.mesh()), bolt: me.add(bolt.mesh()) });
}

/// All that is needed to set one off.
#[derive(SystemParam)]
pub struct Blasts<'w, 's> {
    c: Commands<'w, 's>,
    shapes: Res<'w, Shapes>,
    mats: ResMut<'w, Assets<Glow>>,
}
impl Shapes {
    fn mesh(&self, s: Shape) -> &Handle<Mesh> {
        match s {
            Shape::Wall => &self.wall,
            Shape::Dome | Shape::Burst | Shape::Cage => &self.dome,
            Shape::Bolt => &self.bolt,
            Shape::Ring | Shape::Target | Shape::Splat => &self.flat,
        }
    }
}
impl Blasts<'_, '_> {
    pub fn add(&mut self, b: Blast) {
        let mesh = self.shapes.mesh(b.shape);
        let look = GlowLook { col: Vec4::ZERO, hot: Vec3::from(b.hot).extend(1.), how: Vec4::ZERO };
        self.c.spawn((RacePart, b, Mesh3d(mesh.clone()), MeshMaterial3d(self.mats.add(Glow { look })), Transform::from_scale(Vec3::ZERO), Visibility::Hidden, NotShadowCaster));
    }
}

/// Everything that may first be seen in the middle of a race, kept out of sight from the beginning. Shaders are built
/// when they are first asked for, and until then whatever wants them is not there at all: a phantom had no kart.
pub fn warm(mut blasts: Blasts, kit: Res<Kit>, karts: Res<KartArt>, items: Res<ItemArt>) {
    let look = GlowLook { col: Vec4::ZERO, hot: Vec4::ZERO, how: Vec4::ZERO };
    let glow = blasts.mats.add(Glow { look });
    let c = &mut blasts.c;
    let mut all = karts.warm(c, &kit);
    all.extend(items.warm(c, &kit));
    all.push(c.spawn((Mesh3d(blasts.shapes.dome.clone()), MeshMaterial3d(glow), NotShadowCaster)).id());
    for e in all {
        // Too small to see, wherever the camera is
        c.entity(e).insert((NoFrustumCulling, Transform::from_xyz(0., -500., 0.).with_scale(Vec3::splat(1e-4))));
    }
}

/// Grow them, keep them with whoever they belong to, and let them fade.
pub fn animate(
    mut blasts: Blasts,
    time: Res<Time>,
    t: Res<Track>,
    mut fx: ResMut<Particles>,
    karts: Query<&Kart>,
    mut q: Query<(Entity, &mut Blast, &mut Transform, &mut Visibility, &MeshMaterial3d<Glow>)>,
) {
    let dt = time.delta_secs();
    for b in fx.blasts.drain(..) {
        blasts.add(b);
    }
    for (e, mut b, mut tr, mut vis, mat) in &mut q {
        b.age += dt;
        if b.age < 0. {
            continue;
        }
        let mut at = Vec3::ZERO;
        let mut up = Vec3::Y;
        match b.hold {
            Hold::At(p) => at = p,
            Hold::Lie(p, n) => (at, up) = (p, n),
            Hold::Hunted(_, by) if blasts.c.get_entity(by).is_err() => b.life = b.life.min(b.age + 0.12),
            Hold::On(_) | Hold::Hunted(..) => {}
        }
        if let Hold::On(slot) | Hold::Hunted(slot, _) = b.hold {
            match karts.iter().find(|k| k.slot == slot) {
                Some(k) => {
                    at = k.pos;
                    if k.grounded {
                        up = t.up(k.pos, k.s, k.lat);
                    }
                    // Whatever was coming has been stopped, or has landed
                    let over = match b.shape {
                        Shape::Target => matches!(b.hold, Hold::On(_)) && k.lock_on.is_none(),
                        Shape::Cage => k.slow_t <= 0. && k.spin_t <= 0.,
                        _ => false,
                    };
                    if over && b.age > 0.1 {
                        b.life = b.life.min(b.age + 0.12);
                    }
                }
                None => b.life = 0.,
            }
        }
        if b.age >= b.life {
            blasts.c.entity(e).despawn();
            continue;
        }
        let u = b.age / b.life;
        // Fast out of the middle, and slowing
        let r = mix(b.size.0, b.size.1, 1. - (1. - (b.age / b.grow).min(1.)).powi(3));
        let (scale, lift, fade) = match b.shape {
            Shape::Wall => (Vec3::new(r, 1.9 * (1. - u).powf(0.6), r), 0.05, 1. - smooth(0.35, 1., u)),
            Shape::Ring => (Vec3::new(r, 1., r), 0.22, 1. - smooth(0.3, 1., u)),
            Shape::Dome => (Vec3::splat(r), 0.4, 1. - smooth(0.15, 1., u)),
            Shape::Target => (Vec3::new(r, 1., r), 0.24, smooth(0., 0.12, b.age) * smooth(b.life, b.life - 0.12, b.age)),
            Shape::Burst => (Vec3::splat(r), 0., 1.),
            Shape::Cage => (Vec3::splat(r * (1. + 0.04 * (b.age * 41.).sin())), 0.65, smooth(0., 0.06, b.age) * smooth(b.life, b.life - 0.3, b.age)),
            Shape::Bolt => (Vec3::new(1.5, r, 1.5), 0., 1. - smooth(0.45, 1., u)),
            Shape::Splat => (Vec3::new(r, 1., r), 0.18, 1. - smooth(0.6, 1., u)),
        };
        *tr = Transform { translation: at + up * lift, rotation: Quat::from_rotation_arc(Vec3::Y, up), scale };
        *vis = Visibility::Inherited;
        if let Some(mut m) = blasts.mats.get_mut(&mat.0) {
            m.look.col = Vec3::from(b.col).extend(fade);
            // The target closes in over the whole of its time, even when that is cut short
            m.look.how = Vec4::new(if b.shape == Shape::Target { (b.age / b.grow).min(1.) } else { u }, b.shape as u32 as f32, b.age, r.max(0.1));
        }
    }
}
