//! The tools that track builders use. Places along the lap (`at`) are 0 to 1, sides are -1 for left
//! and 1 for right, and `off` is metres past the barrier.
use crate::{geom::*, look::*, materials::*, models::*, track::*, util::*, world::*};
use bevy::{light::NotShadowCaster, platform::collections::HashMap, prelude::*};
use std::f32::consts::TAU;

pub struct Shape {
    pub near: Handle<Mesh>,
    pub far: Handle<Mesh>,
    pub radius: f32,
    /// How wide it stands on the ground, and how far it overhangs.
    pub foot: f32,
    pub crown: f32,
    pub leafy: bool,
    pub rocky: bool,
}
pub struct Ctx<'a, 'w, 's> {
    pub c: &'a mut Commands<'w, 's>,
    pub meshes: &'a mut Assets<Mesh>,
    pub mats: &'a mut Assets<StandardMaterial>,
    pub images: &'a mut Assets<Image>,
    pub kit: &'a Kit,
    pub shapes: HashMap<String, Shape>,
    pub t: &'a Track,
    pub look: &'static Look,
    pub rng: Rng,
    /// What the land, the road and bare rock are drawn with.
    pub land: Handle<GroundMaterial>,
    pub way: Handle<GroundMaterial>,
    /// Where things keep daylight off the ground: place, radius, strength.
    pub shade: Vec<(Vec3, f32, f32)>,
}

pub fn at(p: Vec3) -> Transform {
    Transform::from_translation(p)
}
pub fn turned(yaw: f32) -> Quat {
    Quat::from_rotation_y(yaw)
}

/// Raw materials.
impl Ctx<'_, '_, '_> {
    pub fn std(&mut self, m: StandardMaterial) -> Handle<StandardMaterial> {
        self.mats.add(m)
    }
    pub fn put(&mut self, m: Mesh, mat: &Handle<StandardMaterial>) -> EntityCommands<'_> {
        let h = self.meshes.add(m);
        self.c.spawn((WorldPart, Mesh3d(h), MeshMaterial3d(mat.clone()), Transform::IDENTITY))
    }
    /// Code-built geometry, sharing the material that every model uses.
    pub fn solid(&mut self, mut m: Mb, rough: f32, metal: f32) -> EntityCommands<'_> {
        m.finish(rough, metal);
        let h = self.meshes.add(m.packed());
        self.c.spawn((WorldPart, Mesh3d(h), MeshMaterial3d(self.kit.solid.clone()), Transform::IDENTITY))
    }
    /// The same, seen from both sides, as for cloth and paper.
    pub fn cloth(&mut self, mut m: Mb) {
        m.finish(0.8, 0.);
        let h = self.meshes.add(m.packed());
        self.c.spawn((WorldPart, Mesh3d(h), MeshMaterial3d(self.kit.leafy.clone()), Transform::IDENTITY));
    }
    pub fn pave(&mut self, m: Mb, g: &Handle<GroundMaterial>) {
        let h = self.meshes.add(m.packed());
        self.c.spawn((WorldPart, Mesh3d(h), MeshMaterial3d(g.clone()), Transform::IDENTITY));
    }
    pub fn glow(&mut self, mut m: Mb) -> EntityCommands<'_> {
        m.uv.fill([1. / 12., GLOW]);
        let h = self.meshes.add(m.packed());
        self.c.spawn((WorldPart, Mesh3d(h), MeshMaterial3d(self.kit.solid.clone()), Transform::IDENTITY, NotShadowCaster))
    }
    /// Falling water and foam.
    pub fn veil(&mut self, mut m: Mb) {
        m.uv.fill([1. / 12., GLOW]);
        let h = self.meshes.add(m.packed());
        self.c.spawn((WorldPart, Mesh3d(h), MeshMaterial3d(self.kit.ghost.clone()), Transform::IDENTITY, NotShadowCaster));
    }
    pub fn lamp(&mut self, p: Vec3, c: [f32; 3], lumens: f32, range: f32) {
        self.c.spawn((WorldPart, PointLight { color: Color::linear_rgb(c[0], c[1], c[2]), intensity: lumens, range, radius: 0.4, shadow_maps_enabled: false, ..default() }, at(p)));
    }
    pub fn has(&self, name: &str) -> bool {
        self.shapes.contains_key(name)
    }
    /// Place a Blender model exactly here.
    pub fn place(&mut self, name: &str, tr: Transform) -> Entity {
        let s = self.shapes.get(name).unwrap_or_else(|| panic!("no scenery called {name}"));
        let r = s.radius * tr.scale.max_element();
        let k = tr.scale.x.max(tr.scale.z);
        self.shade.push((tr.translation, s.foot * k + 0.5, 0.75));
        if s.crown > s.foot * 1.5 {
            self.shade.push((tr.translation, s.crown * k, 0.35));
        }
        let lod = Lod::new(s.near.clone(), s.far.clone(), r);
        let mut e = self.c.spawn((WorldPart, Mesh3d(s.near.clone()), tr, lod));
        match (s.rocky, s.leafy) {
            (true, _) => e.insert(MeshMaterial3d(self.land.clone())),
            (_, true) => e.insert(MeshMaterial3d(self.kit.leafy.clone())),
            _ => e.insert(MeshMaterial3d(self.kit.solid.clone())),
        };
        if r < 0.9 {
            e.insert(NotShadowCaster);
        }
        e.id()
    }
    /// Place a model that moves.
    pub fn moving(&mut self, name: &str, tr: Transform, m: Motion) -> Entity {
        let e = self.place(name, tr);
        // Crabs, trains and the like dissolve when they get in the camera's way
        if matches!(m, Motion::Hazard { .. } | Motion::Machine { .. }) {
            self.c.entity(e).insert(MeshMaterial3d(self.kit.kart.clone()));
        }
        self.c.entity(e).insert(m);
        e
    }
}

/// Finding room.
impl Ctx<'_, '_, '_> {
    pub fn s(&self, at: f32) -> f32 {
        at * self.t.len
    }
    /// High water, or far below everything if there is none.
    pub fn level(&self) -> f32 {
        if self.look.liquid.is_some() { self.t.def().tide.1 } else { -1e4 }
    }
}

/// Arranging things.
impl Ctx<'_, '_, '_> {
    /// A model with a part called `NAME.rotor` that turns about `hub`.
    pub fn turning(&mut self, name: &str, tr: Transform, hub: Vec3, rate: f32) {
        self.place(name, tr);
        self.moving(&format!("{name}.rotor"), Transform { translation: tr.transform_point(hub), ..tr }, Motion::Spin { axis: Vec3::Z, rate });
    }
    /// Something enormous far away, seen from everywhere: a compass direction, distance and height.
    pub fn horizon(&mut self, name: &str, toward: f32, far: f32, y: f32, scale: f32) {
        let (lo, hi) = self.t.bounds();
        let mid = (lo + hi) / 2.;
        let p = Vec3::new(mid.x + toward.cos() * far, y, mid.y + toward.sin() * far);
        self.place(name, at(p).with_rotation(turned(yaw_of(Vec3::new(mid.x - p.x, 0., mid.y - p.z)))).with_scale(Vec3::splat(scale)));
    }
    /// Birds and the like, wheeling over a place.
    pub fn flock(&mut self, name: &str, n: usize, centre: Vec3, spread: f32, (r0, r1): (f32, f32), scale: f32) {
        for _ in 0..n {
            let c = centre + Vec3::new(self.rng.range(-spread, spread), self.rng.range(-4., 7.), self.rng.range(-spread, spread));
            let (r, phase, rate) = (self.rng.range(r0, r1), self.rng.range(0., TAU), self.rng.range(4., 7.));
            let e = self.moving(name, at(c).with_scale(Vec3::splat(scale)), Motion::Circle { c, r, phase, rate: rate / r });
            self.c.entity(e).insert(NotShadowCaster);
        }
    }
    /// Fish out of water: they jump beside the road at `at_`.
    pub fn leapers(&mut self, name: &str, n: usize, at_: f32, side: f32, off: f32, scale: f32) {
        let f = self.t.frame(self.s(at_));
        for k in 0..n {
            let a = k as f32 * 1.3;
            let from = f.pos + f.right * side * (f.hw + self.t.shoulder + off) + Vec3::new(a.cos() * 8., 0., a.sin() * 8.);
            let e = self.moving(name, at(from).with_scale(Vec3::splat(scale)), Motion::Leap { from, to: from + f.tan * 11., high: 3.6 * scale, every: 5.5, phase: k as f32 * 0.35 });
            self.c.entity(e).insert(NotShadowCaster);
        }
    }
    /// Hot-air balloons high over the lap.
    pub fn balloons(&mut self, n: usize) {
        let (lo, hi) = self.t.bounds();
        for k in 0..n {
            let (a, b) = [(0xE94F37, 0xFFF3D6), (0x2B9EB3, 0xFCAB10), (0x8E3FD0, 0xF7C948), (0x44AF69, 0xF8F8F2)][k % 4];
            let p = Vec3::new(self.rng.range(lo.x, hi.x), self.rng.range(60., 105.), self.rng.range(lo.y, hi.y));
            self.solid(balloon(a, b), 0.7, 0.).insert((at(p).with_scale(Vec3::splat(1.5)), Motion::Bob { base: p, amp: 3., rate: 0.25 + 0.1 * k as f32, spin: 0.08 }, NotShadowCaster));
        }
    }
    /// Grass, or anything else small and swaying, on the verge and just past the barrier.
    pub fn grass(&mut self, per_chunk: usize, reach: f32, high: f32, (lo, hi): (u32, u32), flowers: &'static [u32]) {
        let (lo, hi) = (hex(lo), hex(hi));
        let min = self.level() + 0.8;
        crate::land::tufts(self, per_chunk, reach, min, move |m, p, r| {
            crate::land::blades(m, p, r, 9, high, lo, hi);
            if !flowers.is_empty() && r.f() < 0.12 {
                let c = hex(flowers[r.index(flowers.len())]);
                for k in 0..3 {
                    let a = k as f32 * 2.1 + r.f();
                    m.sq(p + Vec3::new(a.cos() * 0.16, high * 0.9 + 0.08 * k as f32, a.sin() * 0.16), Vec3::new(0.09, 0.05, 0.09), (1., 1.), Quat::IDENTITY, c, 8);
                }
            }
        });
    }
}

fn balloon(a: u32, b: u32) -> Mb {
    let mut m = Mb::new();
    m.sq(Vec3::Y * 8., Vec3::new(5., 6., 5.), (1., 1.), Quat::IDENTITY, [1.; 4], 32);
    m.deform(0, |p| {
        let k = smooth(6., 1.8, p.y) * 0.55;
        Vec3::new(p.x * (1. - k), p.y, p.z * (1. - k))
    });
    m.tint(0, |p, _, _| if ((p.z.atan2(p.x) / TAU * 12.).floor() as i32).rem_euclid(2) == 0 { hex(a) } else { hex(b) });
    m.cube(Vec3::Y * 0.2, Vec3::new(0.8, 0.6, 0.8), Quat::IDENTITY, hex(0x8A5A32));
    for s in [(-0.7, -0.7), (0.7, -0.7), (0.7, 0.7), (-0.7, 0.7)] {
        m.cyl(Vec3::new(s.0, 0.7, s.1), Vec3::new(s.0 * 1.7, 3., s.1 * 1.7), 0.04, hex(0x4A3828), 5);
    }
    m
}
