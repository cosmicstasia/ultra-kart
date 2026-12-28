//! Turns a track into a place: road, terrain, set-pieces, sky and lights.
use crate::{geom::*, items, materials::*, models::*, race::*, track::*, util::*};
use bevy::{
    camera::visibility::NoFrustumCulling,
    light::{CascadeShadowConfigBuilder, NotShadowCaster},
    platform::collections::HashMap,
    prelude::*,
};
use std::f32::consts::{PI, TAU};

/// Everything belonging to the loaded track; despawned when switching.
#[derive(Component)]
pub struct WorldPart;
#[derive(Component)]
pub struct Sun;
#[derive(Component)]
pub struct SkyDome;

/// Scenery that moves.
#[derive(Component)]
pub enum Motion {
    Bob { base: Vec3, amp: f32, rate: f32, spin: f32 },
    Spin { axis: Vec3, rate: f32 },
    /// Round a circle, facing forwards.
    Circle { c: Vec3, r: f32, phase: f32, rate: f32 },
    /// Along the road overhead, at `lat` and `y` from the centreline.
    Fly { s: f32, rate: f32, lat: f32, y: f32 },
    /// To and fro on a cable.
    Cable { a: Vec3, b: Vec3, phase: f32, rate: f32 },
    /// The track's rolling hazard number `i`.
    Hazard { i: usize, kind: Roll },
    /// Bobbing on the sea, whatever the tide.
    Float { base: Vec3, yaw: f32, rate: f32 },
    /// Leaping out of the water and back, every `every` seconds.
    Leap { from: Vec3, to: Vec3, high: f32, every: f32, phase: f32 },
}
#[derive(Clone, Copy, PartialEq)]
pub enum Roll {
    Ball,
    Hover,
    Scuttle,
}

/// What the tide moves.
#[derive(Resource)]
pub struct Shoreline {
    pub ground: Vec<Handle<GroundMaterial>>,
    pub sea: Entity,
}

/// Swaps scenery to a simpler mesh with distance, and hides it further out.
#[derive(Component)]
pub struct Lod {
    near: Handle<Mesh>,
    far: Handle<Mesh>,
    swap: f32,
    hide: f32,
    state: u8,
}

/// Camera-side look of a theme.
#[derive(Resource, Clone)]
pub struct Mood {
    pub fog: Color,
    pub fog_sun: Color,
    pub fog_far: f32,
    pub env: (Handle<Image>, Handle<Image>),
    pub env_intensity: f32,
    pub saturation: f32,
    pub exposure: f32,
    pub bloom: f32,
}

pub fn v4(h: u32, k: f32) -> Vec4 {
    let c = hex(h);
    Vec4::new(c[0] * k, c[1] * k, c[2] * k, 1.)
}

fn sky_of(theme: Theme) -> Sky {
    match theme {
        Theme::Coast => Sky {
            top: v4(0x1263C9, 0.95),
            horizon: v4(0xA9DDF5, 1.0),
            ground: v4(0x4E8FA3, 0.6),
            sun: Vec3::new(0.52, 0.62, 0.42).normalize().extend(0.9993),
            sun_color: v4(0xFFF1D0, 1.),
            cloud: v4(0xFFFFFF, 1.7).with_w(0.46),
            extra: Vec4::ZERO,
        },
        Theme::Canyon => Sky {
            top: v4(0x3566B8, 0.85),
            horizon: v4(0xFFC08A, 1.05),
            ground: v4(0x7A3B22, 0.5),
            sun: Vec3::new(-0.72, 0.27, 0.42).normalize().extend(0.9988),
            sun_color: v4(0xFFC47E, 1.3),
            cloud: v4(0xFFD9C2, 1.35).with_w(0.46),
            extra: Vec4::ZERO,
        },
        Theme::Neon => Sky {
            top: v4(0x05061A, 1.),
            horizon: v4(0x3A1766, 0.75),
            ground: v4(0x0B1030, 0.8),
            sun: Vec3::new(0.35, 0.5, -0.75).normalize().extend(0.9982),
            sun_color: v4(0xBFD4FF, 0.55),
            cloud: v4(0x35265E, 0.6).with_w(0.36),
            extra: Vec4::new(2.2, 0.55, 0., 0.),
        },
        Theme::Frost => Sky {
            top: v4(0x2A66C0, 0.9),
            horizon: v4(0xD6E9FA, 1.0),
            ground: v4(0xAFC4DA, 0.7),
            sun: Vec3::new(0.55, 0.36, -0.55).normalize().extend(0.9991),
            sun_color: v4(0xFFE9C4, 1.),
            cloud: v4(0xFFFFFF, 1.5).with_w(0.42),
            extra: Vec4::ZERO,
        },
        Theme::Jungle => Sky {
            top: v4(0x2E8CC4, 0.85),
            horizon: v4(0xE3EFC4, 1.0),
            ground: v4(0x4C6B3A, 0.55),
            sun: Vec3::new(-0.42, 0.66, -0.36).normalize().extend(0.9991),
            sun_color: v4(0xFFEFB8, 1.1),
            cloud: v4(0xFFFDF0, 1.5).with_w(0.5),
            extra: Vec4::ZERO,
        },
    }
}

/// Coast models whose colours are weights for the ground textures.
const ROCKY: [&str; 3] = ["arch", "stack", "rock"];

pub struct Shape {
    near: Handle<Mesh>,
    far: Handle<Mesh>,
    radius: f32,
    /// How wide it stands on the ground, and how far it overhangs.
    foot: f32,
    crown: f32,
}
pub struct Ctx<'a, 'w, 's> {
    pub c: &'a mut Commands<'w, 's>,
    pub meshes: &'a mut Assets<Mesh>,
    pub mats: &'a mut Assets<StandardMaterial>,
    pub images: &'a mut Assets<Image>,
    pub kit: &'a Kit,
    pub shapes: HashMap<String, Shape>,
    /// What bare rock is drawn with, where a track has textured ground.
    pub stone: Option<Handle<GroundMaterial>>,
    pub t: &'a Track,
    pub rng: Rng,
    pub grounds: &'a mut Assets<GroundMaterial>,
    pub seas: &'a mut Assets<SeaMaterial>,
    /// Where things keep daylight off the ground: place, radius, strength.
    pub shade: Vec<(Vec3, f32, f32)>,
}

const LEAFY: [&str; 10] = ["palm", "tree", "bush", "fern", "banana", "jungletree", "lotus", "pine", "deadtree", "kelp"];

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
    pub fn pave(&mut self, m: Mb, g: &Handle<GroundMaterial>) {
        let h = self.meshes.add(m.packed());
        self.c.spawn((WorldPart, Mesh3d(h), MeshMaterial3d(g.clone()), Transform::IDENTITY));
    }
    pub fn glow(&mut self, mut m: Mb) {
        m.uv.fill([1. / 12., GLOW]);
        let h = self.meshes.add(m.packed());
        self.c.spawn((WorldPart, Mesh3d(h), MeshMaterial3d(self.kit.solid.clone()), Transform::IDENTITY, NotShadowCaster));
    }
    /// Place a Blender model.
    pub fn place(&mut self, name: &str, tr: Transform) -> Entity {
        let s = self.shapes.get(name).unwrap_or_else(|| panic!("no scenery called {name}"));
        let r = s.radius * tr.scale.max_element();
        let k = tr.scale.x.max(tr.scale.z);
        self.shade.push((tr.translation, s.foot * k + 0.5, 0.75));
        if s.crown > s.foot * 1.5 {
            self.shade.push((tr.translation, s.crown * k, 0.35));
        }
        let mat = if LEAFY.iter().any(|l| name.starts_with(l)) { &self.kit.leafy } else { &self.kit.solid };
        let mut e = self.c.spawn((
            WorldPart,
            Mesh3d(s.near.clone()),
            tr,
            Lod { near: s.near.clone(), far: s.far.clone(), swap: (r * 7.).clamp(24., 170.), hide: (r * 75.).max(110.), state: 0 },
        ));
        match &self.stone {
            Some(stone) if ROCKY.iter().any(|l| name.starts_with(l)) => e.insert(MeshMaterial3d(stone.clone())),
            _ => e.insert(MeshMaterial3d(mat.clone())),
        };
        if r < 0.9 {
            e.insert(NotShadowCaster);
        }
        e.id()
    }
    /// `n` copies picked from `names`, scattered beside the road.
    pub fn scatter(&mut self, names: &[&str], n: usize, (near, far): (f32, f32), (s0, s1): (f32, f32), ok: impl Fn(Vec3) -> bool) {
        for p in self.spots(n, near, far, ok) {
            let k = self.rng.index(names.len());
            let (yaw, s) = (self.rng.range(0., TAU), self.rng.range(s0, s1));
            self.place(names[k], Transform::from_translation(p).with_rotation(Quat::from_rotation_y(yaw)).with_scale(Vec3::splat(s)));
        }
    }
    /// Turn a model's front (-Z) towards the nearest bit of road.
    pub fn facing(&self, p: Vec3) -> Quat {
        let i = self.t.nearest(p.x, p.z).1;
        Quat::from_rotation_y(yaw_of(self.t.pos[i] - p))
    }
    /// A spot `off` metres past the barrier at fraction `at` of the lap, facing the road.
    pub fn beside(&self, at: f32, side: f32, off: f32) -> Transform {
        let f = self.t.frame(at * self.t.len);
        let p = f.pos + f.right * side * (f.hw + self.t.shoulder + off);
        let q = Vec3::new(p.x, self.t.terrain(p.x, p.z), p.z);
        Transform::from_translation(q).with_rotation(Quat::from_rotation_y(yaw_of(f.right * -side)))
    }
    /// Open ground away from the road, roomiest first: centre and free radius.
    pub fn clearings(&self, n: usize, inside: bool) -> Vec<(Vec3, f32)> {
        let (lo, hi) = self.t.bounds();
        let pad = if inside { 0. } else { 90. };
        let (nx, nz) = (((hi.x - lo.x + 2. * pad) / 9.) as usize, ((hi.y - lo.y + 2. * pad) / 9.) as usize);
        let mut all: Vec<(Vec3, f32)> = par(nx * nz, |i| {
            let (x, z) = (lo.x - pad + (i % nx) as f32 * 9., lo.y - pad + (i / nx) as f32 * 9.);
            let (d, k) = self.t.nearest(x, z);
            let free = d - self.t.hw[k] - self.t.shoulder - 3.;
            (Vec3::new(x, 0., z), if self.t.inside(x, z) == inside && free < 75. { free } else { -1. })
        });
        all.retain(|c| c.1 > 9.);
        all.sort_by(|a, b| b.1.total_cmp(&a.1));
        let mut out: Vec<(Vec3, f32)> = vec![];
        for (c, r) in all {
            if out.len() < n && out.iter().all(|o| o.0.distance(c) > o.1 + r * 0.5) {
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

/// Cross-section point: lateral offset, height above the road plane.
pub type Prof = (f32, f32);

/// Sweep a cross-section along samples a..=b. Colour gets (s, column).
pub fn sweep(
    t: &Track,
    a: usize,
    b: usize,
    prof: impl Fn(&Frame, usize) -> Prof,
    cols: usize,
    uv: impl Fn(f32, usize, Prof, &Frame) -> [f32; 2],
    col: impl Fn(f32, usize) -> Col,
) -> Mb {
    let mut m = Mb::new();
    for i in a..=b {
        let s = i as f32 * t.ds;
        let f = t.frame(s);
        for j in 0..cols {
            let q = prof(&f, j);
            let edge = f.hw + t.shoulder;
            let on = q.0.clamp(-edge, edge);
            let y = on * f.bank - t.low(s, on) + q.1;
            let p = f.pos + f.right * q.0 + Vec3::Y * y;
            m.vert(p, Vec3::Y, uv(s, j, q, &f), col(s, j));
        }
    }
    for i in 0..(b - a) as u32 {
        // Leave out missing road
        if t.gap[a + i as usize] {
            continue;
        }
        for j in 0..cols as u32 - 1 {
            let k = i * cols as u32 + j;
            let n = k + cols as u32;
            m.idx.extend([k, k + 1, n, k + 1, n + 1, n]);
        }
    }
    m.smooth_normals(0);
    m
}

const CHUNK: usize = 60;
pub fn chunks(n: usize) -> impl Iterator<Item = (usize, usize)> {
    (0..n.div_ceil(CHUNK)).map(move |k| (k * CHUNK, ((k + 1) * CHUNK).min(n)))
}

const THEMES: [(Theme, &str); 5] =
    [(Theme::Coast, "coast"), (Theme::Canyon, "canyon"), (Theme::Neon, "neon"), (Theme::Frost, "frost"), (Theme::Jungle, "jungle")];

#[allow(clippy::too_many_arguments)]
pub fn build(
    c: &mut Commands,
    meshes: &mut Assets<Mesh>,
    mats: &mut Assets<StandardMaterial>,
    images: &mut Assets<Image>,
    skies: &mut Assets<SkyMaterial>,
    waters: &mut Assets<WaterMaterial>,
    kit: &Kit,
    art: &items::ItemArt,
    track: &Track,
    grounds: &mut Assets<GroundMaterial>,
    seas: &mut Assets<SeaMaterial>,
) -> Mood {
    let sky = sky_of(track.theme);
    let (diffuse, specular) = environment(&sky);
    let env = (images.add(diffuse), images.add(specular));
    // Sky dome
    c.spawn((
        WorldPart,
        SkyDome,
        Mesh3d(meshes.add(Mesh::from(Sphere::new(1800.)).with_inverted_winding().unwrap())),
        MeshMaterial3d(skies.add(SkyMaterial { sky })),
        NotShadowCaster,
        NoFrustumCulling,
    ));
    let (lux, col) = match track.theme {
        Theme::Coast => (11500., 0xFFF3DC),
        Theme::Canyon => (11500., 0xFFC892),
        Theme::Neon => (4200., 0xB4C4FF),
        Theme::Frost => (8200., 0xFFEBD2),
        Theme::Jungle => (11000., 0xFFF0C8),
    };
    c.spawn((
        WorldPart,
        Sun,
        DirectionalLight { color: crate::racers::rgb(col), illuminance: lux, shadow_maps_enabled: true, ..default() },
        CascadeShadowConfigBuilder::default().build(),
        Transform::default().looking_to(-sky.sun.xyz(), Vec3::Y),
    ));

    let pack = Pack::load(&["common", THEMES.iter().find(|t| t.0 == track.theme).unwrap().1]);
    let shapes = pack
        .iter()
        .filter(|(n, _)| !n.ends_with(".far"))
        .map(|(n, (m, _))| {
            let radius = m.pos.iter().map(|p| Vec3::from(*p).length()).fold(0., f32::max);
            let pack_up = |m: &Mb| {
                let mut m = m.clone();
                if track.theme == Theme::Coast && ROCKY.iter().any(|l| n.starts_with(l)) {
                    m.col.iter_mut().for_each(|c| c[3] = 0.);
                }
                m.packed()
            };
            let near = meshes.add(pack_up(m));
            let far = format!("{n}.far");
            let far = if pack.has(&far) { meshes.add(pack_up(&pack.get(&far).0)) } else { near.clone() };
            let wide = |low: f32| m.pos.iter().filter(|p| p[1] < low).map(|p| p[0].hypot(p[2])).fold(0., f32::max);
            (n.clone(), Shape { near, far, radius, foot: wide(1.), crown: wide(1e9) })
        })
        .collect();
    items::spawn_boxes(c, art, kit, track);
    let mut x = Ctx { c, meshes, mats, images, kit, shapes, t: track, rng: Rng::new(track.index as u32 + 11), grounds, seas, shade: vec![], stone: None };
    if track.theme != Theme::Coast {
        road(&mut x);
    }
    features(&mut x);
    furniture(&mut x);
    match track.theme {
        Theme::Coast => crate::coast::build(&mut x),
        Theme::Canyon => canyon(&mut x),
        Theme::Neon => neon(&mut x),
        Theme::Frost => frost(&mut x, waters),
        Theme::Jungle => jungle(&mut x, waters),
    }
    let c = |h: u32| crate::racers::rgb(h);
    let mood = |fog: Color, fog_sun: Color, fog_far: f32, env_intensity: f32, saturation: f32, exposure: f32, bloom: f32| Mood {
        fog,
        fog_sun,
        fog_far,
        env,
        env_intensity,
        saturation,
        exposure,
        bloom,
    };
    match track.theme {
        Theme::Coast => mood(c(0xA8DBF5), Color::srgba(1., 0.95, 0.8, 0.35), 1100., 1100., 1.12, 0.15, 0.1),
        Theme::Canyon => mood(c(0xEBB38F), Color::srgba(1., 0.72, 0.38, 0.6), 850., 1300., 1.06, 0.1, 0.13),
        Theme::Neon => mood(c(0x2B1754), Color::NONE, 700., 5200., 1.1, 0.2, 0.24),
        Theme::Frost => mood(c(0xC9DFF3), Color::srgba(1., 0.9, 0.72, 0.5), 760., 1000., 1.12, 0., 0.12),
        Theme::Jungle => mood(c(0xBFD6A4), Color::srgba(1., 0.95, 0.65, 0.55), 520., 1150., 1.12, 0.12, 0.13),
    }
}

fn road_texture(theme: Theme) -> Image {
    // Spans the full road width across and 16 m along.
    texture(1024, 1024, true, move |px, py| {
        let (u, v) = (px as f32 / 1024., py as f32 / 1024.);
        let g = fbm(u * 170., v * 170., 2, 170);
        let big = fbm(u * 6., v * 6., 3, 6);
        let speck = hash2(px as i32, py as i32);
        let m = (u - 0.5).abs() * 2.;
        let wear = smooth(0.25, 0.05, ((m - 0.42).abs() - 0.02).abs());
        let mut c = match theme {
            Theme::Coast => Vec3::splat(0.27 + 0.09 * g + 0.07 * speck + 0.07 * (big - 0.5)) * Vec3::new(1., 1.01, 1.06),
            Theme::Canyon => Vec3::splat(0.31 + 0.09 * g + 0.07 * speck + 0.08 * (big - 0.5)) * Vec3::new(1.06, 0.96, 0.92),
            Theme::Neon => Vec3::splat(0.20 + 0.03 * g + 0.02 * speck) * Vec3::new(0.95, 0.95, 1.35),
            Theme::Frost => Vec3::splat(0.30 + 0.08 * g + 0.06 * speck) * Vec3::new(0.94, 1., 1.12),
            Theme::Jungle => Vec3::splat(0.36 + 0.10 * g + 0.05 * speck) * Vec3::new(1.03, 1., 0.86),
        };
        c *= 1. - 0.13 * wear * (0.5 + big);
        let line = |x: f32, w: f32| smooth(w, w - 0.004, (u - x).abs());
        let chip = smooth(0.25, 0.42, g + big * 0.3);
        match theme {
            Theme::Neon => {
                // Deck panels with bright lane guides
                let near = |x: f32| x.fract().min(1. - x.fract());
                let seam = near(v * 4.).min(near(u * 6.) * 1.5);
                c *= 1. - 0.45 * smooth(0.02, 0.008, seam);
                let dash = if (v * 4. + 0.25).fract() < 0.5 { 1. } else { 0. };
                c = c.lerp(Vec3::new(0.75, 0.85, 1.), (line(1. / 3., 0.007) + line(2. / 3., 0.007)) * dash);
            }
            Theme::Jungle => {
                // Worn flagstones with moss between them
                let row = (v * 16.).floor();
                let (sx, sy) = ((u * 7. + hash2(row as i32, 5) * 0.8).fract(), (v * 16.).fract());
                let edge = sx.min(1. - sx).min(sy.min(1. - sy) * 1.1) + 0.05 * (g - 0.5);
                c *= 0.86 + 0.26 * hash2((u * 7. + hash2(row as i32, 5) * 0.8).floor() as i32, row as i32);
                c = c.lerp(Vec3::new(0.20, 0.30, 0.12), smooth(0.085, 0.03, edge) * 0.8);
                c = c.lerp(Vec3::new(0.30, 0.42, 0.16), smooth(0.55, 0.75, big + 0.25 * m) * 0.7);
            }
            Theme::Frost => {
                let white = Vec3::new(0.93, 0.95, 1.);
                c = c.lerp(Vec3::new(0.95, 0.72, 0.2), line(0.5, 0.009) * if (v * 2.).fract() < 0.5 { chip } else { 0. });
                // Snow drifts in from the sides, with two swept wheel tracks
                let drift = smooth(0.42, 0.62, big * 0.62 + 0.45 * m * m + 0.14 * g) * (1. - 0.55 * wear);
                c = c.lerp(white, drift * 0.92);
            }
            _ => {
                let white = Vec3::new(0.93, 0.92, 0.88);
                c = c.lerp(white, (line(0.045, 0.011) + line(0.955, 0.011)).min(1.) * chip);
                let dash = if (v * 2.).fract() < 0.5 { 1. } else { 0. };
                c = c.lerp(Vec3::new(0.98, 0.80, 0.25), line(0.5, 0.009) * dash * chip);
            }
        }
        [c.x, c.y, c.z, 1.]
    })
}

fn road(x: &mut Ctx) {
    let t = x.t;
    let neon = t.theme == Theme::Neon;
    let tex = x.images.add(road_texture(t.theme));
    let nm = x.images.add(normal_map(512, if neon { 0.05 } else { 0.7 }, grain(150., 2)));
    let mat = x.std(StandardMaterial {
        base_color_texture: Some(tex),
        normal_map_texture: Some(nm.clone()),
        perceptual_roughness: if neon { 0.22 } else { 0.82 },
        metallic: if neon { 0.35 } else { 0. },
        reflectance: if neon { 0.6 } else { 0.35 },
        ..default()
    });
    const W: usize = 11;
    let across = |f: &Frame, j: usize| ((j as f32 / (W - 1) as f32 * 2. - 1.) * f.hw, 0.);
    let (col, seams) = ([1.; 4], (t.len / 16.).round() / t.len);
    for (a, b) in chunks(t.n) {
        let m = sweep(t, a, b, across, W, |s, j, _, _| [j as f32 / (W - 1) as f32, s * seams], |_, _| col);
        x.put(m.packed_nm(), &mat);
    }

}

/// Kerbs, the start line, boost pads, ramps and ice.
fn features(x: &mut Ctx) {
    let t = x.t;
    let neon = t.theme == Theme::Neon;
    // Kerbs, or glowing edge strips at night. Doubled rings keep the stripes crisp.
    let stripe = |s: f32| ((s / 3.).floor() as i64).rem_euclid(2) == 0;
    let (ca, cb) = match t.theme {
        Theme::Coast => (hex(0xE23B2E), hex(0xF7F4EC)),
        Theme::Canyon => (hex(0xF0A020), hex(0x2B2522)),
        Theme::Neon => ([0.1, 3.2, 5., 1.], [0.1, 3.2, 5., 1.]),
        Theme::Frost => (hex(0x2B78D0), hex(0xF2F6FC)),
        Theme::Jungle => (hex(0x8E8B74), hex(0x6F7259)),
    };
    for side in [-1f32, 1.] {
        let glow = if side < 0. { ca } else if neon { [5., 0.35, 3.4, 1.] } else { ca };
        for (a, b) in chunks(t.n) {
            let mut m = Mb::new();
            for i in a..b {
                if t.gap[i] {
                    continue;
                }
                let s = i as f32 * t.ds;
                // Sand needs no kerb
                if t.low(s, side * t.hw[i]) > 0.3 {
                    continue;
                }
                let c = if stripe(s) { glow } else if neon { glow } else { cb };
                let pt = |s: f32, d: f32, y: f32| {
                    let f = t.frame(s);
                    t.point(s, side * (f.hw + d)) + Vec3::Y * y
                };
                let e = s + t.ds;
                let prof: &[(f32, f32)] =
                    if neon { &[(-0.35, 0.02), (0.0, 0.06), (0.05, -0.5)] } else { &[(-0.55, 0.015), (-0.3, 0.07), (0.25, 0.07), (0.45, -0.05)] };
                for w in prof.windows(2) {
                    let mut q = [pt(s, w[0].0, w[0].1), pt(s, w[1].0, w[1].1), pt(e, w[1].0, w[1].1), pt(e, w[0].0, w[0].1)];
                    if side < 0. {
                        q.swap(0, 1);
                        q.swap(2, 3);
                    }
                    m.quad(q, [[0.; 2]; 4], c);
                }
            }
            if neon {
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
    let line = x.std(StandardMaterial { perceptual_roughness: 0.6, depth_bias: 40., ..default() });
    x.put(m.mesh(), &line).insert(NotShadowCaster);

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
        x.solid(m, 0.55, if neon { 0.4 } else { 0. });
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
        let ice = x.std(StandardMaterial {
            base_color_texture: Some(tex),
            normal_map_texture: Some(nm),
            perceptual_roughness: 0.07,
            reflectance: 0.75,
            depth_bias: 20.,
            ..default()
        });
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
                x.put(m.packed_nm(), &ice).insert(NotShadowCaster);
            }
        }
    }
    flights(x);
    decks(x);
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
                let q = t.point(a + l + 1. + k as f32 * 4.5, s * (f.hw - 0.5)) + Vec3::Y * 0.06;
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
    let neon = t.theme == Theme::Neon;
    let (c, thick) = match t.theme {
        Theme::Neon => (hex(0x2B3054), 1.),
        Theme::Frost => (hex(0x8793A8), 1.5),
        _ => (hex(0x7E7B66), 1.5),
    };
    let up = |i: usize| neon || t.bridge[i % t.n] > 0.;
    let edge = |f: &Frame| f.hw + t.shoulder + if neon { 0.05 } else { 0.35 };
    let ring = |f: &Frame, j: usize| {
        let (e, top) = (edge(f), if neon { -0.5 } else { -0.05 });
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
        x.solid(m, if neon { 0.4 } else { 0.9 }, if neon { 0.5 } else { 0. });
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
        if !neon {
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
    if neon {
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



fn furniture(x: &mut Ctx) {
    let t = x.t;
    // Barriers
    for side in [-1f32, 1.] {
        for (a, b) in chunks(t.n) {
            let (mut m, mut g) = (Mb::new(), Mb::new());
            for i in a..b {
                if !t.rail[i] || t.gap[i] {
                    continue;
                }
                let s = i as f32 * t.ds;
                let p = |s: f32, off: f32, y: f32| {
                    let f = t.frame(s);
                    t.point(s, side * (f.hw + t.shoulder + off)) + Vec3::Y * y
                };
                let e = s + t.ds;
                match t.theme {
                    Theme::Neon => {
                        let c = if side < 0. { [0.15, 1.6, 2.6, 1.] } else { [2.6, 0.2, 1.8, 1.] };
                        g.tube(&[p(s, 0.1, 0.95), p(e, 0.1, 0.95)], &[0.06], c, 6);
                        if i % 3 == 0 {
                            m.tube(&[p(s, 0.15, -0.2), p(s, 0.1, 0.95)], &[0.07], hex(0x2B2F45), 6);
                        }
                    }
                    _ => {
                        let (c0, c1, post) = match t.theme {
                            Theme::Coast => (0xF5F2E8, 0x1E9BC4, 0xE9E4D6),
                            Theme::Canyon => (0x9A5B33, 0x7E4727, 0x5E3620),
                            Theme::Frost => (0x8A5A38, 0x74492C, 0x4E3220),
                            _ => (0x8F8C76, 0x7C7B64, 0x9C9880),
                        };
                        let c = hex(if (i / 3) % 2 == 0 { c0 } else { c1 });
                        let planks: &[(f32, f32)] = if t.theme == Theme::Jungle { &[(-0.1, 0.85)] } else { &[(0.30, 0.58), (0.72, 1.0)] };
                        let w = if t.theme == Theme::Jungle { 0.4 } else { 0.12 };
                        for &(lo, hi) in planks {
                            // Plank: two faces and a top
                            for (o, f) in [(0., side), (w, -side)] {
                                let mut q = [p(s, o, lo), p(e, o, lo), p(e, o, hi), p(s, o, hi)];
                                if f < 0. {
                                    q.swap(0, 1);
                                    q.swap(2, 3);
                                }
                                m.quad(q, [[0.; 2]; 4], c);
                            }
                            let mut q = [p(s, 0., hi), p(s, w, hi), p(e, w, hi), p(e, 0., hi)];
                            if side < 0. {
                                q.swap(0, 1);
                                q.swap(2, 3);
                            }
                            // Snow settles on top, moss on stone
                            let top = match t.theme {
                                Theme::Frost => hex(0xF4F8FF),
                                Theme::Jungle => hex(0x6F8F42),
                                _ => c,
                            };
                            m.quad(q, [[0.; 2]; 4], top);
                        }
                        if i % 3 == 0 {
                            m.tube(&[p(s, 0.2, -0.8), p(s, 0.2, 1.14)], &[0.11, 0.09], hex(post), 8);
                        }
                    }
                }
            }
            if m.len() > 0 {
                x.solid(m, 0.55, 0.);
            }
            if g.len() > 0 {
                x.glow(g);
            }
        }
    }

    // Start gantry
    let f = t.frame(1.);
    let w = f.hw + t.shoulder + 1.;
    let rot = Quat::from_rotation_y(yaw_of(f.tan));
    x.place("gantry", Transform::from_translation(f.pos).with_rotation(rot).with_scale(Vec3::new(w / 10., 1., 1.)));

    // Ornaments standing in the road, and hazards rolling across it
    for &(s, d) in &t.blocks {
        let q = Quat::from_rotation_y(yaw_of(t.frame(s).tan));
        x.place("block", Transform::from_translation(t.point(s, d)).with_rotation(q));
    }
    for i in 0..t.movers.len() {
        let neon = t.theme == Theme::Neon;
        let e = x.place("mover", Transform::from_scale(Vec3::splat(if neon || t.theme == Theme::Coast { 1. } else { MOVER_R })));
        x.c.entity(e).insert(Motion::Hazard { i, kind: if neon { Roll::Hover } else if t.theme == Theme::Coast { Roll::Scuttle } else { Roll::Ball } });
    }

    // Chevron boards on the outside of the sharpest bends
    let mut m = Mb::new();
    let mut g = Mb::new();
    let mut last = -100f32;
    for i in 0..t.n {
        let s = i as f32 * t.ds;
        if t.curv[i].abs() < 0.021 || s - last < 8. || !t.rail[i] || t.bridge[i] > 0. {
            continue;
        }
        last = s;
        let f = t.frame(s);
        let side = -t.curv[i].signum();
        let p = t.point(s, side * (f.hw + t.shoulder + 0.9));
        let q = Quat::from_rotation_y(yaw_of(f.tan) + side * -0.9);
        m.cyl(p - Vec3::Y, p + Vec3::Y * 1.5, 0.07, hex(0x8A8F9C), 8);
        m.cube(p + Vec3::Y * 1.95, Vec3::new(0.95, 0.6, 0.05), q, hex(0x15171F));
        let (tip, c) = (-side, if t.theme == Theme::Neon { [6., 4., 0.3, 1.] } else { [1.6, 1.05, 0.05, 1.] });
        for k in [-0.4f32, 0.25] {
            let at = |a: f32, b: f32| p + Vec3::Y * (1.95 + b) + q * Vec3::new((a + k) * tip, 0., 0.075);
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
    if t.theme != Theme::Neon {
        for (ss, side) in [(-24f32, 1f32), (24., -1.), (50., 1.)] {
            let f = t.frame(ss);
            let o = f.pos + f.right * side * (f.hw + t.shoulder + 2.2);
            // Seats climb towards the model's +X
            let yaw = yaw_of(f.tan) + if side > 0. { 0. } else { PI };
            x.place("stand", Transform::from_translation(o).with_rotation(Quat::from_rotation_y(yaw)));
        }
    }
}

/// Verge strips plus the heightfield beyond them.
fn land(x: &mut Ctx, tex_scale: f32, verge: impl Fn(f32, f32) -> Col, ground: impl Fn(Vec3, Vec3) -> Col + Sync, margin: f32) {
    land_with(x, tex_scale, verge, ground, margin, None);
}

/// The same, with the vertex colours choosing between the surfaces of `skin`.
pub fn land_with(x: &mut Ctx, tex_scale: f32, verge: impl Fn(f32, f32) -> Col, ground: impl Fn(Vec3, Vec3) -> Col + Sync, margin: f32, skin: Option<Handle<GroundMaterial>>) {
    let t = x.t;
    let det = x.images.add(texture(512, 512, true, |px, py| {
        let (u, v) = (px as f32 / 512., py as f32 / 512.);
        let g = 0.62 + 0.42 * (fbm(u * 24., v * 24., 5, 24) - 0.5) + 0.32 * (fbm(u * 5., v * 5., 3, 5) - 0.5) + 0.16 * hash2(px as i32, py as i32);
        [g, g, g, 1.]
    }));
    let nm = x.images.add(normal_map(512, 4., grain(24., 5)));
    let mat = x.std(StandardMaterial {
        base_color_texture: Some(det),
        normal_map_texture: Some(nm),
        perceptual_roughness: 0.94,
        reflectance: 0.2,
        ..default()
    });
    for side in [-1f32, 1.] {
        for (a, b) in chunks(t.n) {
            let sh = t.shoulder;
            let off = [-0.2, sh * 0.35, sh * 0.7, sh, sh + 1.4, sh + 3.8];
            let y = [-0.02, 0.02, 0.0, 0.0, -0.25, -1.9];
            let m = sweep(
                t,
                a,
                b,
                |f, j| {
                    let k = if side > 0. { j } else { 5 - j };
                    if f.bridge > 0. && k > 3 {
                        // No embankment on a bridge
                        return (side * (f.hw + sh + 0.3), -0.05);
                    }
                    (side * (f.hw + off[k]), y[k])
                },
                6,
                |s, _, q, _| [q.0 / tex_scale, s * (t.len / tex_scale).round() / t.len],
                |s, j| verge(s, side * off[if side > 0. { j } else { 5 - j }]),
            );
            match &skin {
                Some(g) => x.pave(m, g),
                None => {
                    x.put(m.packed_nm(), &mat);
                }
            }
        }
    }
    let (lo, hi) = t.bounds();
    let (lo, hi) = (lo - margin, hi + margin);
    let cell = if skin.is_some() { 3. } else { 4. };
    let (nx, nz) = (((hi.x - lo.x) / cell) as usize + 1, ((hi.y - lo.y) / cell) as usize + 1);
    let hs = par(nx * nz, |i| t.terrain(lo.x + (i % nx) as f32 * cell, lo.y + (i / nx) as f32 * cell));
    let h = |i: usize, j: usize| hs[j.min(nz - 1) * nx + i.min(nx - 1)];
    const T: usize = 32;
    let tiles: Vec<(usize, usize)> = (0..nz - 1).step_by(T).flat_map(|j| (0..nx - 1).step_by(T).map(move |i| (i, j))).collect();
    let built = par(tiles.len(), |k| {
        let (bi, bj) = tiles[k];
        let (ei, ej) = ((bi + T).min(nx - 1), (bj + T).min(nz - 1));
        let mut m = Mb::new();
        for j in bj..=ej {
            for i in bi..=ei {
                let p = Vec3::new(lo.x + i as f32 * cell, h(i, j), lo.y + j as f32 * cell);
                let n = Vec3::new(h(i.saturating_sub(1), j) - h(i + 1, j), 2. * cell, h(i, j.saturating_sub(1)) - h(i, j + 1));
                m.vert(p, n, [p.x / tex_scale, p.z / tex_scale], ground(p, n.normalize()));
            }
        }
        let w = (ei - bi + 1) as u32;
        for j in 0..(ej - bj) as u32 {
            for i in 0..w - 1 {
                let k = j * w + i;
                m.idx.extend([k, k + w, k + 1, k + 1, k + w, k + w + 1]);
            }
        }
        if skin.is_some() { m.packed() } else { m.packed_nm() }
    });
    for m in built {
        match &skin {
            Some(g) => {
                let h = x.meshes.add(m);
                x.c.spawn((WorldPart, Mesh3d(h), MeshMaterial3d(g.clone()), Transform::IDENTITY));
            }
            None => {
                x.put(m, &mat);
            }
        }
    }
}

/// Merge small plants into swaying chunks. Placed on the verge and just past the barrier.
pub fn tufts(x: &mut Ctx, per_chunk: usize, reach: f32, min_y: f32, make: impl Fn(&mut Mb, Vec3, &mut Rng)) {
    let t = x.t;
    for (a, b) in (0..t.n.div_ceil(30)).map(|k| (k * 30, ((k + 1) * 30).min(t.n))) {
        let mut m = Mb::new();
        for _ in 0..per_chunk {
            let s = x.rng.range(a as f32, b as f32) * t.ds;
            let f = t.frame(s);
            let side = if x.rng.f() < 0.5 { -1. } else { 1. };
            if f.bridge > 0. {
                continue;
            }
            let past = x.rng.f() < 0.6;
            let off = if past { t.shoulder + 0.5 + reach * x.rng.f().powi(2) } else { t.shoulder * x.rng.range(0.35, 0.98) };
            let d = side * (f.hw + off);
            let mut p = t.point(s, d);
            if past {
                let (nd, i) = t.nearest(p.x, p.z);
                if nd < t.hw[i] + t.shoulder {
                    continue;
                }
                let over = (nd - t.hw[i] - t.shoulder).max(0.);
                let strip = p.y - 0.02 - if over < 1.4 { over * 0.18 } else { 0.25 + (over - 1.4) * 0.69 };
                p.y = t.terrain(p.x, p.z).max(if over < 3.8 { strip } else { -99. });
            }
            if p.y > min_y {
                make(&mut m, p, &mut x.rng);
            }
        }
        if m.len() > 0 {
            // Fold the strip around its middle, so it can be hidden by distance
            let mid = t.pos[(a + b) / 2];
            for p in &mut m.pos {
                *p = (Vec3::from(*p) - mid).to_array();
            }
            m.finish(0.9, 0.);
            let h = x.meshes.add(m.packed());
            let lod = Lod { near: h.clone(), far: h.clone(), swap: 1e9, hide: 95., state: 0 };
            x.c.spawn((WorldPart, Mesh3d(h), MeshMaterial3d(x.kit.leafy.clone()), Transform::from_translation(mid), NotShadowCaster, lod));
        }
    }
}

pub fn blades(m: &mut Mb, p: Vec3, r: &mut Rng, n: usize, h: f32, lo: Col, hi: Col) {
    for _ in 0..n {
        let (a, l, hh) = (r.range(0., TAU), r.range(0.02, 0.24), h * r.range(0.6, 1.2));
        let o = p + Vec3::new(a.cos(), 0., a.sin()) * l;
        let side = Vec3::new(-a.sin(), 0., a.cos()) * 0.035;
        let lean = Vec3::new(a.cos(), 0., a.sin()) * hh * 0.35;
        let i0 = m.vert(o - side, Vec3::Y, [0.; 2], lo);
        m.vert(o + side, Vec3::Y, [0.; 2], lo);
        let mut c = mix_col(lo, hi, r.range(0.6, 1.));
        c[3] = 1. - 0.12 * hh;
        m.vert(o + lean + Vec3::Y * hh, Vec3::Y, [0.; 2], c);
        m.idx.extend([i0, i0 + 1, i0 + 2]);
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

pub fn balloons(x: &mut Ctx, n: usize) {
    let (lo, hi) = x.t.bounds();
    for k in 0..n {
        let (a, b) = [(0xE94F37, 0xFFF3D6), (0x2B9EB3, 0xFCAB10), (0x8E3FD0, 0xF7C948), (0x44AF69, 0xF8F8F2)][k % 4];
        let p = Vec3::new(x.rng.range(lo.x, hi.x), x.rng.range(55., 100.), x.rng.range(lo.y, hi.y));
        x.solid(balloon(a, b), 0.7, 0.).insert((
            Transform::from_translation(p).with_scale(Vec3::splat(1.5)),
            Motion::Bob { base: p, amp: 3., rate: 0.25 + 0.1 * k as f32, spin: 0.08 },
            NotShadowCaster,
        ));
    }
}

/// A sheet of water at `level`. Shallow parts lighten towards `reef`.
fn water(x: &mut Ctx, waters: &mut Assets<WaterMaterial>, level: f32, deep: Vec3, reef: Vec3, sea: bool) -> (Vec2, f32) {
    let t = x.t;
    let nm = x.images.add(normal_map(512, 7., |u, v| {
        0.6 * fbm(u * 8., v * 8., 4, 8) + 0.4 * (1. - (fbm(u * 6. + 0.3, v * 6., 3, 6) * 2. - 1.).abs())
    }));
    let mat = waters.add(WaterMaterial {
        base: StandardMaterial { base_color: Color::WHITE, perceptual_roughness: 0.1, reflectance: 0.5, alpha_mode: AlphaMode::Blend, ..default() },
        extension: Water { normals: nm, deep: deep.extend(1.), reef: reef.extend(1.) },
    });
    let (lo, hi) = t.bounds();
    let (cx, half) = ((lo + hi) / 2., ((hi - lo) / 2. + 188.).max_element());
    const N: usize = 180;
    // Fine near the road, stretching out to the horizon at the rim
    let axis = |k: usize| {
        let u = k as f32 / N as f32 * 2. - 1.;
        if !sea {
            u * half
        } else if u.abs() < 0.9 {
            u / 0.9 * half
        } else {
            u.signum() * (half + ((u.abs() - 0.9) / 0.1).powi(2) * 1500.)
        }
    };
    let w = N + 1;
    let depth = par(w * w, |k| {
        let (a, b) = (axis(k % w), axis(k / w));
        if a.abs() < half && b.abs() < half { level - t.terrain(cx.x + a, cx.y + b) } else { 7. }
    });
    let mut m = Mb::new();
    for (k, d) in depth.iter().enumerate() {
        m.vert(Vec3::new(cx.x + axis(k % w), level, cx.y + axis(k / w)), Vec3::Y, [0.; 2], [1., 1., 1., smooth(if sea { 6.5 } else { 3. }, 0., *d)]);
    }
    for j in 0..N {
        for i in 0..N {
            let k = j * w + i;
            // Skip squares buried under the land
            if [k, k + 1, k + w, k + w + 1].iter().all(|v| depth[*v] < -0.6) {
                continue;
            }
            m.idx.extend([k, k + w, k + 1, k + 1, k + w, k + w + 1].map(|v| v as u32));
        }
    }
    let h = x.meshes.add(m.packed());
    x.c.spawn((WorldPart, Mesh3d(h), MeshMaterial3d(mat), Transform::IDENTITY, NotShadowCaster));
    (cx, half)
}

pub fn at(p: Vec3) -> Transform {
    Transform::from_translation(p)
}

fn canyon(x: &mut Ctx) {
    let t = x.t;
    let (d1, d2) = (hex(0xC98D58), hex(0xE6BC87));
    let verge = move |s: f32, off: f32| mix_col(d1, d2, fbm(s * 0.08, off * 0.4, 3, 0));
    let bands = [0xA8492C, 0xD98B5A, 0x8C3B2A, 0xE8B98C, 0xBF5F36, 0xF2D0A6].map(hex);
    let ground = move |p: Vec3, n: Vec3| {
        let w = p.y * 0.32 + fbm(p.x * 0.03, p.z * 0.03, 3, 0) * 2.2 + 40.;
        let i = w.floor() as usize;
        let band = mix_col(bands[i % 6], bands[(i + 1) % 6], smooth(0.7, 1., w.fract()));
        let flat = mix_col(d1, d2, fbm(p.x * 0.05, p.z * 0.05, 4, 0));
        mix_col(band, flat, smooth(0.80, 0.95, n.y))
    };
    land(x, 9., verge, ground, 230.);
    for &a in t.def().arches {
        let f = t.frame(a * t.len);
        x.place("arch", at(f.pos).with_rotation(Quat::from_rotation_y(yaw_of(f.tan))).with_scale(Vec3::splat(1.05)));
    }
    let mut keep: Vec<(Vec3, f32)> = vec![];
    // An ore train circling the middle of the canyon on its trestle
    if let Some(&(p, r)) = x.clearings(1, true).first() {
        let r = r - 5.;
        let n = (TAU * r / 7.7).floor().max(8.);
        let deck = p.y + 12.;
        for k in 0..n as usize {
            let a = k as f32 / n * TAU;
            let q = Vec3::new(p.x + a.cos() * r, deck, p.z + a.sin() * r);
            x.place("trestle", at(q).with_rotation(Quat::from_rotation_y(-a)));
        }
        for k in 0..5 {
            let e = x.place(if k == 0 { "train" } else { "wagon" }, at(p));
            x.c.entity(e).insert(Motion::Circle { c: p.with_y(deck), r, phase: -(k as f32 * 6.6 + if k > 0 { 0.8 } else { 0. }) / r, rate: 8. / r });
        }
        keep.push((p, r + 5.));
        x.place("mine", at(p).with_rotation(Quat::from_rotation_y(0.7)).with_scale(Vec3::splat(1.3)));
    }
    for (k, p) in x.spots(9, 9., 42., |_| true).into_iter().enumerate() {
        if !keep.iter().all(|o| (o.0 - p).with_y(0.).length() > o.1 + 6.) {
            continue;
        }
        let q = x.facing(p);
        keep.push((p, 6.));
        if k % 3 == 2 {
            x.place("mine", at(p).with_rotation(q));
        } else {
            x.place("windmill", at(p).with_rotation(q).with_scale(Vec3::splat(1.2)));
            let e = x.place("windmill.rotor", at(p + q * Vec3::new(0., 12.36, -0.72)).with_rotation(q).with_scale(Vec3::splat(1.2)));
            x.c.entity(e).insert(Motion::Spin { axis: Vec3::Z, rate: 1.1 + 0.2 * k as f32 });
        }
    }
    let free = move |p: Vec3| keep.iter().all(|k| (k.0 - p).with_y(0.).length() > k.1);
    x.scatter(&["cactus0", "cactus1", "cactus2"], 140, (1.8, 45.), (0.7, 1.35), &free);
    x.scatter(&["rock0", "rock1", "rock2"], 200, (1.7, 60.), (0.4, 3.), &free);
    x.scatter(&["hoodoo0", "hoodoo1"], 46, (7., 60.), (0.7, 1.5), &free);
    x.scatter(&["deadtree"], 30, (2.4, 40.), (0.9, 1.5), &free);
    balloons(x, 8);
    let (lo, hi) = (hex(0x8A6A35), hex(0xE2C36F));
    tufts(x, 150, 16., -99., move |m, p, r| blades(m, p, r, 11, 0.5, lo, hi));
}

fn neon(x: &mut Ctx) {
    let t = x.t;
    let (lo, hi) = t.bounds();
    let mut placed: Vec<Vec2> = vec![];
    for _ in 0..1400 {
        let p = Vec2::new(x.rng.range(lo.x - 260., hi.x + 260.), x.rng.range(lo.y - 260., hi.y + 260.));
        let (d, i) = t.nearest(p.x, p.y);
        if d < 34. || placed.iter().any(|q| q.distance(p) < 32.) {
            continue;
        }
        placed.push(p);
        // Rooftops stay low near the road, tall in the distance
        let top = t.pos[i].y + x.rng.range(-26., 6.) + smooth(35., 150., d) * x.rng.range(0., 85.);
        // Fliers skim the rooftops, but never meet one
        let top = t.aloft(p.x, p.y).filter(|a| a.0 < 16.).map_or(top, |a| top.min(a.1 - 3.));
        let k = x.rng.index(3);
        let h = [80.5, 67., 63.2][k];
        let w = x.rng.range(0.85, 1.35);
        let yaw = x.rng.index(4) as f32 * PI / 2.;
        x.place(["tower0", "tower1", "tower2"][k], Transform { translation: Vec3::new(p.x, top - h * w, p.y), rotation: Quat::from_rotation_y(yaw), scale: Vec3::splat(w) });
    }
    // Hologram billboards on the outside of the bends
    for k in 0..11 {
        let a = (k as f32 + 0.35) / 11.;
        let f = t.frame(a * t.len);
        let side = if f.curv > 0. { -1. } else { 1. };
        let p = f.pos + f.right * side * (f.hw + 7.5) + Vec3::Y * 4.6;
        if t.nearest(p.x, p.z).0 < 14. || t.flight(a * t.len).is_some() {
            continue;
        }
        let look = -f.right * side * 0.75 - f.tan * 0.65;
        x.place(["billboard0", "billboard1", "billboard2"][k % 3], at(p).with_rotation(Quat::from_rotation_y(yaw_of(look))));
    }
    // Flying traffic in two lanes, and an airship over it all
    for k in 0..16 {
        let up = k % 2 == 0;
        let e = x.place(if up { "flyer0" } else { "flyer1" }, Transform::from_scale(Vec3::splat(1.25)));
        x.c.entity(e).insert(Motion::Fly { s: k as f32 * t.len / 16., rate: if up { 19. } else { -15. }, lat: if up { 15. } else { -16. }, y: if up { 9. } else { 5. } });
    }
    let mid = (lo + hi) / 2.;
    let e = x.place("airship", Transform::from_scale(Vec3::splat(2.2)));
    x.c.entity(e).insert(Motion::Circle { c: Vec3::new(mid.x, 78., mid.y), r: 115., phase: 0., rate: 0.05 });

    // Hoops over the road
    for k in 0..12 {
        let s = (k as f32 + 0.5) / 12. * t.len;
        if t.flight(s).is_some() {
            continue;
        }
        let f = t.frame(s);
        let mut m = Mb::new();
        let c = [[0.2, 2.6, 4.5, 1.], [4.5, 0.4, 3., 1.], [2., 0.7, 5., 1.]][k % 3];
        let q = Quat::from_rotation_y(yaw_of(f.tan)) * Quat::from_rotation_x(PI / 2.);
        m.torus(f.pos + Vec3::Y * 1.5, q, f.hw + 2.6, Vec2::splat(0.16), 1., c, (56, 8));
        x.glow(m);
        // The ring lights the tarmac beneath it
        let lc = Color::linear_rgb(c[0] / 5., c[1] / 5., c[2] / 5.);
        x.c.spawn((
            WorldPart,
            PointLight { color: lc, intensity: 1_100_000., range: 34., radius: 0.5, shadow_maps_enabled: false, ..default() },
            at(f.pos + Vec3::Y * 7.),
        ));
    }
    // Drifting crystal shards for depth
    for _ in 0..60 {
        let s = x.rng.range(0., t.len);
        let f = t.frame(s);
        let side = if x.rng.f() < 0.5 { -1. } else { 1. };
        let p = f.pos + f.right * side * (f.hw + x.rng.range(6., 26.)) + Vec3::Y * x.rng.range(-6., 14.);
        if t.nearest(p.x, p.z).0 < 14. || t.flight(s).is_some() {
            continue;
        }
        let sc = x.rng.range(0.4, 1.3);
        let e = x.place("shard", at(p).with_scale(Vec3::splat(sc)));
        x.c.entity(e).insert((Motion::Bob { base: p, amp: 1.2, rate: 0.7 + sc * 0.3, spin: 0.5 }, NotShadowCaster));
    }
}

fn frost(x: &mut Ctx, waters: &mut Assets<WaterMaterial>) {
    let t = x.t;
    let (s1, s2) = (hex(0xE9F1FC), hex(0xFFFFFF));
    let verge = move |s: f32, off: f32| mix_col(hex(0xDCE8F7), s2, fbm(s * 0.09, off * 0.4, 3, 0));
    let ground = move |p: Vec3, n: Vec3| {
        let v = fbm(p.x * 0.04, p.z * 0.04, 4, 0);
        let rock = mix_col(hex(0x5B6478), hex(0x8D97AB), fbm(p.x * 0.09, p.y * 0.25, 3, 0));
        let c = mix_col(s1, s2, v);
        mix_col(c, rock, smooth(0.80, 0.66, n.y + 0.12 * (v - 0.5)))
    };
    land(x, 8., verge, ground, 230.);
    // A frozen tarn in the hollow
    let low = x.clearings(1, true).first().map_or(0., |c| c.0.y + 1.2);
    let mut keep: Vec<(Vec3, f32)> = vec![];
    if let Some(&(p, r)) = x.clearings(1, true).first() {
        let mut m = Mb::new();
        let c0 = m.vert(p.with_y(low), Vec3::Y, [0.; 2], hex(0x8FC9EC));
        let n = 40u32;
        for k in 0..n {
            let a = k as f32 / n as f32 * TAU;
            let q = r * (0.62 + 0.18 * noise(a.cos() * 2. + 5., a.sin() * 2. + 5., 0));
            m.vert(Vec3::new(p.x + a.cos() * q, low, p.z + a.sin() * q), Vec3::Y, [0.; 2], hex(0xCBE8FA));
        }
        for k in 0..n {
            m.idx.extend([c0, c0 + 1 + (k + 1) % n, c0 + 1 + k]);
        }
        x.solid(m, 0.08, 0.);
        keep.push((p, r * 0.7));
    }
    let _ = waters;

    // Ski lift across the map
    let (lo, hi) = t.bounds();
    let (a, b) = (Vec2::new(lo.x + 20., hi.y + 25.), Vec2::new(hi.x - 10., lo.y - 25.));
    let n = 9;
    let tops: Vec<Vec3> = (0..=n)
        .map(|k| {
            let q = a.lerp(b, k as f32 / n as f32);
            // Nudge pylons out of the road
            let side = (b - a).perp().normalize();
            let q = (0..20).map(|j| q + side * j as f32 * 3. * if j % 2 == 0 { 1. } else { -1. }).find(|q| {
                let (d, i) = t.nearest(q.x, q.y);
                d > t.hw[i] + t.shoulder + 3. && t.aloft(q.x, q.y).is_none_or(|a| a.0 > 4.)
            });
            let q = q.unwrap_or(a);
            Vec3::new(q.x, t.terrain(q.x, q.y).max(t.pos[t.nearest(q.x, q.y).1].y) + 16., q.y)
        })
        .collect();
    let mut cable = Mb::new();
    for (k, p) in tops.iter().enumerate() {
        let dir = if k + 1 < tops.len() { tops[k + 1] - *p } else { *p - tops[k - 1] };
        let q = Quat::from_rotation_y(yaw_of(dir));
        x.place("pylon", at(*p - Vec3::Y * 12.2).with_rotation(q));
        keep.push((*p, 3.));
        if k + 1 == tops.len() {
            continue;
        }
        let q2 = Quat::from_rotation_y(yaw_of(if k + 2 < tops.len() { tops[k + 2] - tops[k + 1] } else { dir }));
        for s in [-3f32, 3.] {
            let (u, v) = (*p + q * Vec3::X * s, tops[k + 1] + q2 * Vec3::X * s);
            cable.tube(&[u, v], &[0.05], hex(0x20242C), 5);
            let e = x.place(if s > 0. { "gondola0" } else { "gondola1" }, at(u));
            let (u, v) = if s > 0. { (u, v) } else { (v, u) };
            x.c.entity(e).insert(Motion::Cable { a: u - Vec3::Y * 3.4, b: v - Vec3::Y * 3.4, phase: 0.3 * k as f32, rate: 5. / u.distance(v) });
        }
    }
    x.solid(cable, 0.5, 0.5).insert(NotShadowCaster);

    for &a in t.def().arches {
        let f = t.frame(a * t.len);
        x.place("arch", at(f.pos).with_rotation(Quat::from_rotation_y(yaw_of(f.tan))).with_scale(Vec3::splat(1.02)));
    }
    // Village by the start, lamps along its street
    for k in 0..11 {
        let (a, side) = ([0.045, 0.07, 0.095, 0.93, 0.955][k % 5] + if k > 7 { 0.2 } else { 0. }, if k % 2 == 0 { 1. } else { -1. });
        let mut tr = x.beside(a, side, 11. + 4. * (k % 2) as f32);
        if t.nearest(tr.translation.x, tr.translation.z).0 < 19. || keep.iter().any(|o| (o.0 - tr.translation).with_y(0.).length() < o.1 + 7.) {
            continue;
        }
        tr.scale = Vec3::splat(1.15);
        keep.push((tr.translation, 8.));
        x.place("cabin", tr);
    }
    for k in 0..26 {
        let a = -0.09 + 0.012 * (k / 2) as f32;
        let tr = x.beside(a.rem_euclid(1.), if k % 2 == 0 { 1. } else { -1. }, 1.2);
        let i = t.at(a * t.len);
        x.place("lamppost", at(tr.translation.with_y(t.pos[i].y - 0.4)));
    }
    for k in 0..8 {
        let mut tr = x.beside(0.02 + 0.123 * k as f32, if k % 2 == 0 { 1. } else { -1. }, 3.);
        tr.translation.y = tr.translation.y.max(t.pos[t.at((0.02 + 0.123 * k as f32) * t.len)].y - 1.5);
        x.place("snowman", tr);
    }
    let free = move |p: Vec3| keep.iter().all(|k| (k.0 - p).with_y(0.).length() > k.1);
    x.scatter(&["pine0", "pine1", "pine2"], 430, (2.6, 95.), (0.85, 1.7), &free);
    x.scatter(&["rock0", "rock1", "rock2"], 120, (1.8, 70.), (0.6, 3.2), &free);
    x.scatter(&["crystal0", "crystal1"], 70, (1.6, 30.), (0.8, 2.6), &free);
    tufts(x, 60, 12., -99., move |m, p, r| {
        if r.f() < 0.5 {
            blades(m, p, r, 7, 0.4, hex(0x9A8E6A), hex(0xE6DDB8));
        } else {
            let s = r.range(0.15, 0.5);
            m.sq(p, Vec3::new(s * 1.5, s * 0.5, s * 1.3), (1., 1.), Quat::IDENTITY, hex(0xFAFCFF), 9);
        }
    });
}

fn jungle(x: &mut Ctx, waters: &mut Assets<WaterMaterial>) {
    let t = x.t;
    let (g1, g2) = (hex(0x3F7D2B), hex(0x7DB544));
    let mud = hex(0x7A5B36);
    let verge = move |s: f32, off: f32| {
        let n = fbm(s * 0.1, off * 0.3, 3, 0);
        mix_col(mud, mix_col(g1, g2, n), smooth(0.3, 0.5, n + 0.04 * off))
    };
    let ground = move |p: Vec3, n: Vec3| {
        let v = fbm(p.x * 0.035, p.z * 0.035, 4, 0);
        let rock = mix_col(hex(0x5F5E4C), hex(0x8D8A70), fbm(p.x * 0.1, p.y * 0.3, 3, 0));
        let c = mix_col(mix_col(mud, mix_col(g1, g2, v), smooth(3., 4.6, p.y + v)), rock, smooth(0.80, 0.66, n.y));
        scale_col(c, mix(1., 0.4, smooth(3.4, 0.5, p.y)))
    };
    land(x, 7., verge, ground, 190.);
    water(x, waters, 3., Vec3::new(0.01, 0.10, 0.075), Vec3::new(0.06, 0.34, 0.20), false);

    let mut keep: Vec<(Vec3, f32)> = vec![];
    for (k, (p, r)) in x.clearings(3, true).into_iter().enumerate() {
        let s = (r / 17.).clamp(0.55, 1.5);
        if k > 0 && r < 13. {
            continue;
        }
        let q = x.facing(p);
        x.place("pyramid", at(p.with_y(p.y.max(3.2))).with_rotation(q).with_scale(Vec3::splat(s)));
        keep.push((p, 17. * s));
    }
    if let Some(&(p, _)) = x.clearings(1, false).first() {
        let q = x.facing(p);
        x.place("pyramid", at(p.with_y(p.y.max(3.))).with_rotation(q).with_scale(Vec3::splat(1.9)));
        keep.push((p, 34.));
    }
    for &a in t.def().arches {
        let f = t.frame(a * t.len);
        x.place("arch", at(f.pos).with_rotation(Quat::from_rotation_y(yaw_of(f.tan))));
        // An avenue of columns and torches leads up to each arch
        for k in 0..5 {
            for side in [-1f32, 1.] {
                let s = a * t.len - 10. - 8. * k as f32;
                let f = t.frame(s);
                if f.bridge > 0. {
                    continue;
                }
                let p = t.point(s, side * (f.hw + t.shoulder + 1.7)) - Vec3::Y * 0.5;
                let broken = x.rng.f() < 0.3;
                x.place(if k % 2 == 1 { "torch" } else if broken { "pillar1" } else { "pillar0" }, at(p).with_rotation(x.facing(p)));
            }
        }
    }
    for k in 0..7 {
        let mut tr = x.beside(0.05 + 0.137 * k as f32, if k % 2 == 0 { -1. } else { 1. }, 5.);
        let i = t.at((0.05 + 0.137 * k as f32) * t.len);
        if t.bridge[i] > 0. || t.nearest(tr.translation.x, tr.translation.z).0 < 15. {
            continue;
        }
        tr.translation.y = tr.translation.y.max(t.pos[i].y - 1.2);
        keep.push((tr.translation, 4.));
        x.place("guardian", tr);
    }
    let free = move |p: Vec3| keep.iter().all(|k| (k.0 - p).with_y(0.).length() > k.1);
    let dry = |p: Vec3| p.y > 3.4 && free(p);
    x.scatter(&["jungletree0", "jungletree1"], 260, (5., 95.), (0.8, 1.7), &dry);
    x.scatter(&["fern0", "fern1"], 300, (1.7, 26.), (0.8, 1.9), &dry);
    x.scatter(&["banana"], 120, (2.6, 40.), (0.9, 1.7), &dry);
    x.scatter(&["rock0", "rock1", "rock2"], 90, (1.8, 60.), (0.5, 2.6), &free);
    for p in x.spots(70, 6., 60., |p| p.y < 2.7) {
        let e = x.place("lotus", at(p.with_y(3.02)));
        x.c.entity(e).insert(Motion::Bob { base: p.with_y(3.02), amp: 0.03, rate: 0.8, spin: 0.06 });
    }
    let (lo, hi) = (hex(0x2C5E20), hex(0x9CCB4E));
    tufts(x, 330, 13., 3.3, move |m, p, r| {
        if r.f() < 0.06 {
            blades(m, p, r, 4, 0.5, lo, hi);
            let c = hex([0xFF7A3D, 0xF24FA0, 0xFFE14A][r.index(3)]);
            m.sq(p + Vec3::Y * 0.5, Vec3::new(0.12, 0.07, 0.12), (1., 1.), Quat::IDENTITY, c, 8);
        } else {
            blades(m, p, r, 8, 0.55, lo, hi);
        }
    });
}

pub fn animate(time: Res<Time>, t: Res<Track>, race: Res<Race>, mut q: Query<(&Motion, &mut Transform, &ViewVisibility)>, mut hidden: Local<u32>) {
    let (now, dt) = (time.elapsed_secs(), time.delta_secs());
    // Off-screen scenery only needs an occasional nudge to stay on course
    *hidden = (*hidden + 1) % 12;
    for (m, mut tr, seen) in &mut q {
        if !seen.get() && *hidden != 0 && !matches!(m, Motion::Hazard { .. }) {
            continue;
        }
        match *m {
            Motion::Bob { base, amp, rate, spin } => {
                tr.translation = base + Vec3::Y * (now * rate + base.x).sin() * amp;
                if spin != 0. {
                    tr.rotation = Quat::from_rotation_y(now * spin + base.z);
                }
            }
            Motion::Spin { axis, rate } => tr.rotate_local(Quat::from_axis_angle(axis, rate * dt)),
            Motion::Circle { c, r, phase, rate } => {
                let a = phase + now * rate;
                tr.translation = c + Vec3::new(a.cos(), 0., a.sin()) * r;
                tr.rotation = Quat::from_rotation_y(yaw_of(Vec3::new(-a.sin(), 0., a.cos())));
            }
            Motion::Fly { s, rate, lat, y } => {
                let f = t.frame(s + now * rate);
                tr.translation = f.pos + f.right * lat + Vec3::Y * (y + 2.2 * t.cruise(s + now * rate) + (now * 0.8 + s).sin() * 0.8);
                let to = f.tan * rate.signum() + Vec3::Y * f.grade * rate.signum();
                tr.rotation = Transform::IDENTITY.looking_to(to, Vec3::Y).rotation * Quat::from_rotation_z(-f.curv * 14. * rate.signum());
            }
            Motion::Cable { a, b, phase, rate } => {
                tr.translation = a.lerp(b, (now * rate + phase).fract());
                tr.rotation = Quat::from_rotation_y(yaw_of(b - a)) * Quat::from_rotation_z((now * 0.9 + phase * 9.).sin() * 0.05);
            }
            Motion::Hazard { i, kind } => {
                let (s, d) = t.mover(i, race.clock);
                let f = t.frame(s);
                let up = match kind {
                    Roll::Ball => MOVER_R,
                    Roll::Hover => 1.1 + 0.15 * (now * 3.).sin(),
                    Roll::Scuttle => 0.1 * (now * 22.).sin().abs(),
                };
                tr.translation = t.point(s, d) + Vec3::Y * up;
                tr.rotation = match kind {
                    Roll::Hover => Quat::from_rotation_y(now * 1.4),
                    // Roll about the direction of the road
                    Roll::Ball => Quat::from_axis_angle(f.tan, d / MOVER_R) * Quat::from_rotation_y(0.4),
                    // Sideways, facing the oncoming karts
                    Roll::Scuttle => Quat::from_rotation_y(yaw_of(-f.tan)) * Quat::from_rotation_z(0.09 * (now * 22.).sin()),
                };
            }
            Motion::Float { base, yaw, rate } => {
                let a = now * rate + base.x;
                tr.translation = base.with_y(base.y + race.tide + 0.14 * a.sin());
                tr.rotation = Quat::from_rotation_y(yaw) * Quat::from_euler(EulerRot::XYZ, 0.045 * (a * 0.8).sin(), 0., 0.06 * (a * 0.63 + 1.).cos());
            }
            Motion::Leap { from, to, high, every, phase } => {
                let u = ((now + phase) / every).fract() * every / 1.5;
                let k = u.min(1.);
                let y = race.tide - 1.2 + high * 4. * k * (1. - k);
                tr.translation = from.lerp(to, k).with_y(if u > 1. { -20. } else { y });
                let climb = high * 4. * (1. - 2. * k);
                tr.look_to((to - from).with_y(0.) + Vec3::Y * climb, Vec3::Y);
            }
        }
    }
}

/// Pick detail levels, a slice of the scenery each frame.
pub fn detail(
    set: Res<Settings>,
    cams: Query<&Transform, (With<Camera3d>, Without<Lod>)>,
    mut q: Query<(&mut Lod, &Transform, &mut Mesh3d, &mut Visibility)>,
    mut tick: Local<usize>,
    t: Res<Track>,
) {
    let eyes: Vec<Vec3> = cams.iter().map(|c| c.translation).collect();
    let k = [0.7, 1., 1.7][set.quality] * [1., 1., 0.75, 0.6, 0.6][eyes.len().min(4)];
    *tick = (*tick + 1) % 8;
    let all = t.is_changed();
    for (n, (mut l, tr, mut mesh, mut vis)) in q.iter_mut().enumerate() {
        if !all && n % 8 != *tick {
            continue;
        }
        let d = eyes.iter().map(|e| tr.translation.distance(*e)).fold(1e9, f32::min);
        let ease = |on: bool| if on { 0.94 } else { 1. };
        let s = if d > l.hide * k * ease(l.state == 2) { 2 } else { (d > l.swap * k * ease(l.state >= 1)) as u8 };
        if s != l.state {
            l.state = s;
            *vis = if s == 2 { Visibility::Hidden } else { Visibility::Inherited };
            let want = if s == 0 { &l.near } else { &l.far };
            if mesh.0 != *want {
                mesh.0 = want.clone();
            }
        }
    }
}

/// Raise and lower the sea, and soak the sand beneath it.
pub fn tide(race: Res<Race>, shore: Option<Res<Shoreline>>, mut q: Query<&mut Transform>, mut mats: ResMut<Assets<GroundMaterial>>, mut last: Local<f32>) {
    let Some(sh) = shore else { return };
    let Ok(mut sea) = q.get_mut(sh.sea) else { return };
    if (race.tide - *last).abs() < 1e-3 && !sh.is_added() && !sh.is_changed() {
        return;
    }
    *last = race.tide;
    sea.translation.y = race.tide;
    for h in &sh.ground {
        if let Some(mut m) = mats.get_mut(h) {
            m.extension.look.tide.x = race.tide;
        }
    }
}
