//! The tools that track builders use. Places along the lap (`at`) are written as in the track's
//! definition, sides are -1 for left and 1 for right, and `off` is metres past the barrier.
//! Whatever is placed keeps clear of the road, of flights and of what already stands there.
use crate::{geom::*, look::*, materials::*, models::*, track::*, util::*, world::*};
use bevy::{light::NotShadowCaster, platform::collections::HashMap, prelude::*};
use std::f32::consts::{PI, TAU};

pub struct Shape {
    pub near: Handle<Mesh>,
    pub far: Handle<Mesh>,
    pub radius: f32,
    /// How wide it stands on the ground, and how far it overhangs.
    pub foot: f32,
    pub crown: f32,
    pub high: f32,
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
    /// Taken ground: place and radius.
    pub keep: Vec<(Vec3, f32)>,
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
    /// Shafts and pools of light, which add to what is behind. Alpha is strength.
    pub fn beam(&mut self, mut m: Mb) {
        m.uv.fill([1., HAZE]);
        for c in &mut m.col {
            *c = [c[0] * c[3], c[1] * c[3], c[2] * c[3], 1.];
        }
        let h = self.meshes.add(m.packed());
        self.c.spawn((WorldPart, Mesh3d(h), MeshMaterial3d(self.kit.haze.clone()), Transform::IDENTITY, NotShadowCaster));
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
        self.t.frac(at) * self.t.len
    }
    /// High water, or far below everything if there is none.
    pub fn level(&self) -> f32 {
        if self.look.liquid.is_some() { self.t.def().tide.1 } else { -1e4 }
    }
    pub fn free(&self, p: Vec3, r: f32) -> bool {
        self.keep.iter().all(|k| (k.0 - p).with_y(0.).length() > k.1 + r)
    }
    /// Whether something this wide and high fits here without touching the road or a flight.
    pub fn fits(&self, p: Vec3, r: f32, high: f32) -> bool {
        let (d, k) = self.t.nearest(p.x, p.z);
        // Rafts and rooftops far under a deck may pass beneath it
        let under = p.y + high < self.t.pos[k].y - 7.;
        (under || d > self.t.hw[k] + self.t.shoulder + r + 0.2) && self.t.aloft(p.x, p.z).is_none_or(|a| a.0 > r || p.y + high < a.1 - 4.) && self.free(p, r * 0.8)
    }
    /// Turn a model's front (-Z) towards the nearest bit of road.
    pub fn facing(&self, p: Vec3) -> Quat {
        let i = self.t.nearest(p.x, p.z).1;
        turned(yaw_of(self.t.pos[i] - p))
    }
    /// A spot beside the road, facing it.
    pub fn beside(&self, at: f32, side: f32, off: f32) -> Transform {
        let f = self.t.frame(self.s(at));
        let p = f.pos + f.right * side * (f.hw + self.t.shoulder + off);
        let q = Vec3::new(p.x, self.t.terrain(p.x, p.z), p.z);
        Transform::from_translation(q).with_rotation(turned(yaw_of(f.right * -side)))
    }
    /// Open ground away from the road, roomiest first: centre and free radius.
    pub fn clearings(&self, n: usize, inside: bool) -> Vec<(Vec3, f32)> {
        let (lo, hi) = self.t.bounds();
        let pad = if inside { 0. } else { 90. };
        let (nx, nz) = (((hi.x - lo.x + 2. * pad) / 9.) as usize, ((hi.y - lo.y + 2. * pad) / 9.) as usize);
        let mut all: Vec<(Vec3, f32)> = par(nx * nz, |i| {
            let (x, z) = (lo.x - pad + (i % nx) as f32 * 9., lo.y - pad + (i / nx) as f32 * 9.);
            let (d, k) = self.t.nearest(x, z);
            let mut free = d - self.t.hw[k] - self.t.shoulder - 3.;
            if let Some(a) = self.t.aloft(x, z) {
                free = free.min(a.0);
            }
            let p = Vec3::new(x, 0., z);
            for k in &self.keep {
                free = free.min(p.distance(k.0.with_y(0.)) - k.1);
            }
            (p, if self.t.inside(x, z) == inside && free < 75. { free } else { -1. })
        });
        all.retain(|c| c.1 > 9.);
        all.sort_by(|a, b| b.1.total_cmp(&a.1));
        let mut out: Vec<(Vec3, f32)> = vec![];
        for (c, r) in all {
            if out.len() < n && out.iter().all(|o| o.0.with_y(0.).distance(c) > o.1 + r * 0.5) {
                out.push((c.with_y(self.t.terrain(c.x, c.z)), r));
            }
        }
        out
    }
    /// Random spots beside the road, `near..far` metres past the barrier.
    pub fn spots(&mut self, n: usize, near: f32, far: f32, ok: impl Fn(Vec3) -> bool) -> Vec<Vec3> {
        let mut out: Vec<Vec3> = vec![];
        for _ in 0..n * 6 {
            if out.len() >= n {
                break;
            }
            let i = self.rng.index(self.t.n);
            let side = if self.rng.f() < 0.5 { -1. } else { 1. };
            let off = near + (far - near) * self.rng.f().powf(1.5);
            let f = self.t.frame(i as f32 * self.t.ds);
            let p = f.pos + f.right * side * (f.hw + self.t.shoulder + off);
            let (d, k) = self.t.nearest(p.x, p.z);
            if d < self.t.hw[k] + self.t.shoulder + near * 0.9 {
                continue;
            }
            let q = Vec3::new(p.x, self.t.terrain(p.x, p.z), p.z);
            // Nothing tall where karts fly
            if self.t.aloft(p.x, p.z).is_some_and(|a| a.0 < 3. && q.y > a.1 - 12.) {
                continue;
            }
            if ok(q) {
                out.push(q);
            }
        }
        out
    }
}

/// Arranging things.
impl Ctx<'_, '_, '_> {
    /// One thing beside the road, if there is room for it. Turned by `yaw` from facing the road.
    pub fn prop(&mut self, name: &str, at: f32, side: f32, off: f32, scale: f32, yaw: f32) -> Option<Entity> {
        let s = self.shapes.get(name).unwrap_or_else(|| panic!("no scenery called {name}"));
        let (r, high) = (s.foot * scale, s.high * scale);
        let mut tr = self.beside(at, side, off + r);
        let road = self.t.frame(self.s(at)).pos.y;
        if tr.translation.y < self.level() + 0.2 || tr.translation.y < road - 9. || !self.fits(tr.translation, r, high) {
            return None;
        }
        tr.scale = Vec3::splat(scale);
        tr.translation.y -= 0.06 * r.min(5.);
        tr.rotation *= turned(yaw);
        self.keep.push((tr.translation, r));
        Some(self.place(name, tr))
    }
    /// Things in turn along a stretch, on one side or (0) both, every `step` metres.
    pub fn row(&mut self, names: &[&str], (a, b): (f32, f32), step: f32, side: f32, off: f32, scale: f32) {
        let a = self.s(a);
        let len = (self.s(b) - a).rem_euclid(self.t.len);
        let n = (len / step).max(1.) as usize;
        let mut k = 0;
        for i in 0..=n {
            let at = self.t.to_at((a + len * i as f32 / n as f32) / self.t.len);
            for s in if side == 0. { vec![-1., 1.] } else { vec![side] } {
                let size = scale * self.rng.range(0.95, 1.08);
                self.prop(names[k % names.len()], at, s, off, size, 0.);
                k += 1;
            }
        }
    }
    /// Lamps along both sides, and light from every other pair.
    pub fn street(&mut self, name: &str, (a, b): (f32, f32), step: f32, light: Option<([f32; 3], f32)>) {
        let a = self.s(a);
        let len = (self.s(b) - a).rem_euclid(self.t.len);
        let n = (len / step).max(1.) as usize;
        for i in 0..n {
            let s = a + len * (i as f32 + 0.5) / n as f32;
            if self.t.flight(s).is_some() {
                continue;
            }
            let f = self.t.frame(s);
            for side in [-1f32, 1.] {
                let p = self.t.point(s, side * (f.hw + self.t.shoulder + 1.1));
                // On a deck they stand on its edge
                self.place(name, at(p - Vec3::Y * 0.1).with_rotation(turned(yaw_of(f.right * -side))));
            }
            if let Some((c, lumens)) = light
                && i % 2 == 0
            {
                self.lamp(f.pos + Vec3::Y * 6., c, lumens, 34.);
            }
        }
    }
    /// Buildings in rows along both sides of a stretch, nearest first.
    pub fn town(&mut self, names: &[&str], stretch: (f32, f32), rows: usize, off: f32, scale: f32) {
        let wide = names.iter().map(|n| self.shapes[*n].foot).fold(0., f32::max) * scale;
        for r in 0..rows {
            let k = r * 2 % names.len();
            let turn: Vec<&str> = names[k..].iter().chain(&names[..k]).copied().collect();
            self.row(&turn, stretch, wide * 1.75, 0., off + r as f32 * wide * 2.3, scale);
        }
    }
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
    /// Something that spans the road, stretched to its width. Models are built for a half-width of 13.
    pub fn over(&mut self, name: &str, at_: f32, tall: f32) {
        let s = self.s(at_);
        if self.t.indoors(s, 7.) {
            return;
        }
        let f = self.t.frame(s);
        let w = (f.hw + self.t.shoulder + 0.7) / 13.;
        // The span is measured on the deck. Roll about local Z, then
        // compensate for foreshortening so both feet still meet the rails.
        let bank = if self.t.hover(s) > 0. { f.bank } else { 0. };
        let q = turned(yaw_of(f.tan)) * Quat::from_rotation_z(bank.atan());
        self.place(name, at(f.pos).with_rotation(q).with_scale(Vec3::new(w * bank.hypot(1.), tall, w.max(1.))));
        self.keep.push((f.pos + f.right * 14. * w, 3.));
        self.keep.push((f.pos - f.right * 14. * w, 3.));
    }
    /// The same at every place in the track's list of arches.
    pub fn arches(&mut self, name: &str, tall: f32) {
        for a in self.t.def().arches {
            self.over(name, *a, tall);
        }
    }
    /// A run of pieces close together, every `step` metres, with lamps inside.
    pub fn tunnel(&mut self, names: &[&str], (a, b): (f32, f32), step: f32, tall: f32, light: Option<[f32; 3]>) {
        let a = self.s(a);
        let len = (self.s(b) - a).rem_euclid(self.t.len);
        let n = ((len / step) as usize).max(1);
        for k in 0..=n {
            let s = a + len * k as f32 / n as f32;
            self.over(names[k % names.len()], self.t.to_at(s / self.t.len), tall * (1. + 0.06 * (k as f32 * 2.4).sin()));
            let p = self.t.frame(s).pos;
            self.shade.push((p, 15., 0.3));
        }
        if let Some(c) = light {
            let m = (len / 34.).max(1.) as usize;
            for k in 0..m {
                let s = a + len * (k as f32 + 0.5) / m as f32;
                if self.t.indoors(s, 7.) {
                    continue;
                }
                let p = self.t.frame(s).pos;
                self.lamp(p + Vec3::Y * 5.4, c, 3_200_000., 34.);
            }
        }
    }
    /// The biggest open spaces, filled with landmarks scaled to fit up to `most`.
    pub fn landmarks(&mut self, names: &[&str], inside: bool, most: f32) -> Vec<(Vec3, f32)> {
        let mut out = vec![];
        for name in names {
            let Some(&(p, r)) = self.clearings(1, inside).first() else { continue };
            let foot = self.shapes[*name].foot;
            let k = (r / foot).min(most);
            if k < 0.45 {
                continue;
            }
            let p = p.with_y(p.y.max(self.level() - 0.6) - 0.3);
            let q = self.facing(p);
            self.place(name, at(p).with_rotation(q).with_scale(Vec3::splat(k)));
            self.keep.push((p, foot * k + 1.));
            out.push((p, k));
        }
        out
    }
    /// `n` copies picked from `names`, scattered beside the road on dry ground.
    pub fn scatter(&mut self, names: &[&str], n: usize, (near, far): (f32, f32), (s0, s1): (f32, f32), ok: impl Fn(Vec3) -> bool) {
        for p in self.spots(n, near, far, ok) {
            let k = self.rng.index(names.len());
            let (yaw, s) = (self.rng.range(0., TAU), self.rng.range(s0, s1));
            self.place(names[k], at(p).with_rotation(turned(yaw)).with_scale(Vec3::splat(s)));
        }
    }
    pub fn wild(&mut self, names: &[&str], n: usize, reach: (f32, f32), size: (f32, f32)) {
        let (keep, level) = (self.keep.clone(), self.level() + 0.5);
        self.scatter(names, n, reach, size, |p| p.y > level && keep.iter().all(|k| (k.0 - p).with_y(0.).length() > k.1));
    }
    /// Far-off things on the skyline, all round the lap.
    pub fn skyline(&mut self, names: &[&str], n: usize, (near, far): (f32, f32), (s0, s1): (f32, f32), sink: f32) {
        let (lo, hi) = self.t.bounds();
        let (mid, half) = ((lo + hi) / 2., (hi - lo) / 2.);
        for k in 0..n {
            let a = (k as f32 + self.rng.range(-0.3, 0.3)) / n as f32 * TAU;
            let r = self.rng.range(near, far);
            let p = mid + Vec2::new(a.cos(), a.sin()) * (half + r);
            let s = self.rng.range(s0, s1);
            let y = if self.t.def().land == Land::Void { self.t.pos[0].y } else { self.t.terrain(p.x, p.y).max(self.level()) };
            let p = Vec3::new(p.x, y - sink * s, p.y);
            let q = turned(yaw_of(Vec3::new(mid.x, 0., mid.y) - p.with_y(0.)));
            self.place(names[k % names.len()], at(p).with_rotation(q).with_scale(Vec3::splat(s)));
        }
    }
    /// Things hanging in the air around the road, `low..high` metres from its height.
    pub fn hang(&mut self, names: &[&str], n: usize, (near, far): (f32, f32), (low, high): (f32, f32), (s0, s1): (f32, f32)) {
        for k in 0..n {
            let s = self.rng.range(0., self.t.len);
            let f = self.t.frame(s);
            let side = if self.rng.f() < 0.5 { -1. } else { 1. };
            let size = self.rng.range(s0, s1);
            let name = names[k % names.len()];
            let r = self.shapes[name].crown * size;
            let p = f.pos + f.right * side * (f.hw + self.t.shoulder + r + self.rng.range(near, far)) + Vec3::Y * self.rng.range(low, high);
            let (d, i) = self.t.nearest(p.x, p.z);
            if d < self.t.hw[i] + self.t.shoulder + r + near * 0.7 || self.t.aloft(p.x, p.z).is_some_and(|a| a.0 < r + 2.) || !self.free(p, r) || p.y < self.t.terrain(p.x, p.z) + 1. {
                continue;
            }
            self.keep.push((p, r));
            let e = self.moving(name, at(p).with_scale(Vec3::splat(size)), Motion::Bob { base: p, amp: 0.4 + 0.25 * r.min(4.), rate: 0.3 + 0.3 / (1. + r), spin: if r < 3. { 0.4 } else { 0.03 } });
            if r < 1.5 {
                self.c.entity(e).insert(NotShadowCaster);
            }
        }
    }
    /// Things that bob on the water beside the road.
    pub fn afloat(&mut self, names: &[&str], n: usize, (near, far): (f32, f32), (s0, s1): (f32, f32)) {
        let low = self.t.def().tide.0;
        let keep = self.keep.clone();
        let spots = self.spots(n, near, far, |p| p.y < low - 0.8 && keep.iter().all(|k| (k.0 - p).with_y(0.).length() > k.1));
        for (k, p) in spots.into_iter().enumerate() {
            let (size, yaw) = (self.rng.range(s0, s1), self.rng.range(0., TAU));
            let name = names[k % names.len()];
            let foot = self.shapes[name].crown * size;
            if !self.fits(p, foot, 1.) {
                continue;
            }
            self.keep.push((p, foot));
            self.moving(name, at(p).with_scale(Vec3::splat(size)), Motion::Float { base: p.with_y(0.), yaw, rate: 0.9 });
        }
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
    /// Traffic that follows the road overhead.
    pub fn traffic(&mut self, name: &str, n: usize, rate: f32, lat: f32, y: f32, scale: f32) {
        for k in 0..n {
            self.moving(name, Transform::from_scale(Vec3::splat(scale)), Motion::Fly { s: k as f32 * self.t.len / n as f32, rate, lat, y });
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
    /// Lines strung across the road, with flags or (lit) lanterns.
    pub fn strings(&mut self, (a, b): (f32, f32), step: f32, cols: &[u32], lit: f32) {
        let a = self.s(a);
        let len = (self.s(b) - a).rem_euclid(self.t.len);
        for k in 0..=(len / step) as usize {
            self.string(a + k as f32 * step, cols, lit);
        }
    }
    fn string(&mut self, s: f32, cols: &[u32], lit: f32) {
        let t = self.t;
        if t.flight(s).is_some() || t.indoors(s, 5.) {
            return;
        }
        let f = t.frame(s);
        let w = f.hw + t.shoulder + 0.4;
        let (a, b) = (t.point(s, -w) + Vec3::Y * 6.6, t.point(s, w) + Vec3::Y * 6.6);
        let p = |u: f32| a.lerp(b, u) - Vec3::Y * 1.5 * (1. - (u * 2. - 1.).powi(2));
        let mut m = Mb::new();
        m.tube(&(0..=16).map(|i| p(i as f32 / 16.)).collect::<Vec<_>>(), &[0.025], hex(0xF6F1E4), 4);
        if lit > 0. {
            let mut g = Mb::new();
            for i in 0..11 {
                let c = scale_col(hex(cols[i % cols.len()]), lit);
                let q = p((i as f32 + 0.5) / 11.) - Vec3::Y * 0.32;
                g.sq(q, Vec3::new(0.24, 0.30, 0.24), (1., 1.), Quat::IDENTITY, c, 10);
                m.cyl(q + Vec3::Y * 0.27, q + Vec3::Y * 0.36, 0.1, hex(0x2A2020), 6);
            }
            self.glow(g);
        } else {
            for i in 0..26 {
                let u = (i as f32 + 0.5) / 26.;
                let (l, r) = (p(u - 0.013), p(u + 0.013));
                let tip = (l + r) / 2. - Vec3::Y * 0.62;
                let mut c = hex(cols[i % cols.len()]);
                let k = m.vert(l, f.tan, [0.; 2], c);
                m.vert(r, f.tan, [0.; 2], c);
                c[3] = 0.9;
                m.vert(tip, f.tan, [0.; 2], c);
                m.idx.extend([k, k + 1, k + 2]);
            }
        }
        self.cloth(m);
        for (p, side) in [(a, -1.), (b, 1.)] {
            self.place("mast", at(p - Vec3::Y * 6.9).with_rotation(turned(if side > 0. { 0. } else { PI })));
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
