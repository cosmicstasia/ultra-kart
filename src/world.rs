//! Turns a track into a place: road, terrain, scenery, sky and lights.
use crate::{geom::*, materials::*, track::*, util::*};
use bevy::{
    camera::visibility::NoFrustumCulling,
    light::{CascadeShadowConfigBuilder, NotShadowCaster},
    prelude::*,
};
use std::f32::consts::{PI, TAU};

/// Everything belonging to the loaded track; despawned when switching.
#[derive(Component)]
pub struct WorldPart;
#[derive(Component)]
pub struct Sun;
#[derive(Component)]
pub struct Bob {
    pub base: Vec3,
    pub amp: f32,
    pub rate: f32,
    pub spin: f32,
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

fn v4(h: u32, k: f32) -> Vec4 {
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
    }
}

struct Ctx<'a, 'w, 's> {
    c: &'a mut Commands<'w, 's>,
    meshes: &'a mut Assets<Mesh>,
    mats: &'a mut Assets<StandardMaterial>,
    images: &'a mut Assets<Image>,
    sway: &'a mut Assets<SwayMaterial>,
    t: &'a Track,
    rng: Rng,
}

impl Ctx<'_, '_, '_> {
    fn std(&mut self, m: StandardMaterial) -> Handle<StandardMaterial> {
        self.mats.add(m)
    }
    fn put(&mut self, m: Mesh, mat: &Handle<StandardMaterial>) -> EntityCommands<'_> {
        let h = self.meshes.add(m);
        self.c.spawn((WorldPart, Mesh3d(h), MeshMaterial3d(mat.clone()), Transform::IDENTITY))
    }
    fn scatter(&mut self, m: Mesh, mat: &Handle<StandardMaterial>, at: &[Transform], shadow: bool) {
        let h = self.meshes.add(m);
        for t in at {
            let mut e = self.c.spawn((WorldPart, Mesh3d(h.clone()), MeshMaterial3d(mat.clone()), *t));
            if !shadow {
                e.insert(NotShadowCaster);
            }
        }
    }
    /// Random spots beside the road, `near..far` metres past the barrier.
    fn spots(&mut self, n: usize, near: f32, far: f32, ok: impl Fn(Vec3) -> bool) -> Vec<Vec3> {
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
            if ok(q) {
                out.push(q);
            }
        }
        out
    }
    fn trs(&mut self, p: Vec3, s0: f32, s1: f32) -> Transform {
        let yaw = self.rng.range(0., TAU);
        let s = self.rng.range(s0, s1);
        Transform::from_translation(p).with_rotation(Quat::from_rotation_y(yaw)).with_scale(Vec3::splat(s))
    }
}

/// Cross-section point: lateral offset, height above the road plane.
type Prof = (f32, f32);

/// Sweep a cross-section along samples a..=b. Colour gets (s, column).
fn sweep(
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
            let y = q.0.clamp(-edge, edge) * f.bank + q.1;
            let p = f.pos + f.right * q.0 + Vec3::Y * y;
            m.vert(p, Vec3::Y, uv(s, j, q, &f), col(s, j));
        }
    }
    for i in 0..(b - a) as u32 {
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
fn chunks(n: usize) -> impl Iterator<Item = (usize, usize)> {
    (0..n.div_ceil(CHUNK)).map(move |k| (k * CHUNK, ((k + 1) * CHUNK).min(n)))
}

pub fn build(
    c: &mut Commands,
    meshes: &mut Assets<Mesh>,
    mats: &mut Assets<StandardMaterial>,
    images: &mut Assets<Image>,
    skies: &mut Assets<SkyMaterial>,
    waters: &mut Assets<WaterMaterial>,
    sway: &mut Assets<SwayMaterial>,
    track: &Track,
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
    };
    c.spawn((
        WorldPart,
        Sun,
        DirectionalLight {
            color: Color::srgb_u8((col >> 16) as u8, (col >> 8) as u8, col as u8),
            illuminance: lux,
            shadow_maps_enabled: true,
            ..default()
        },
        CascadeShadowConfigBuilder {
            num_cascades: 3,
            maximum_distance: 150.,
            first_cascade_far_bound: 16.,
            ..default()
        }
        .build(),
        Transform::default().looking_to(-sky.sun.xyz(), Vec3::Y),
    ));

    let mut x = Ctx { c, meshes, mats, images, sway, t: track, rng: Rng::new(track.index as u32 + 11) };
    road(&mut x);
    furniture(&mut x);
    match track.theme {
        Theme::Coast => coast(&mut x, waters),
        Theme::Canyon => canyon(&mut x),
        Theme::Neon => neon(&mut x),
    }
    match track.theme {
        Theme::Coast => Mood {
            fog: Color::srgb(0.66, 0.86, 0.96),
            fog_sun: Color::srgba(1., 0.95, 0.8, 0.35),
            fog_far: 1100.,
            env,
            env_intensity: 1100.,
            saturation: 1.12,
            exposure: 0.15,
            bloom: 0.1,
        },
        Theme::Canyon => Mood {
            fog: Color::srgb(0.92, 0.70, 0.56),
            fog_sun: Color::srgba(1., 0.72, 0.38, 0.6),
            fog_far: 850.,
            env,
            env_intensity: 1300.,
            saturation: 1.06,
            exposure: 0.1,
            bloom: 0.13,
        },
        Theme::Neon => Mood {
            fog: Color::srgb(0.17, 0.09, 0.33),
            fog_sun: Color::NONE,
            fog_far: 700.,
            env,
            env_intensity: 5200.,
            saturation: 1.1,
            exposure: 0.2,
            bloom: 0.24,
        },
    }
}

#[derive(Component)]
pub struct SkyDome;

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
        x.put(m.mesh_nm(), &mat);
    }

    // Kerbs, or glowing edge strips at night. Doubled rings keep the stripes crisp.
    let stripe = |s: f32| ((s / 3.).floor() as i64).rem_euclid(2) == 0;
    let (ca, cb) = match t.theme {
        Theme::Coast => (hex(0xE23B2E), hex(0xF7F4EC)),
        Theme::Canyon => (hex(0xF0A020), hex(0x2B2522)),
        Theme::Neon => ([0.1, 3.2, 5., 1.], [0.1, 3.2, 5., 1.]),
    };
    let kerb = if neon {
        x.std(StandardMaterial { unlit: true, base_color: Color::WHITE, ..default() })
    } else {
        x.std(StandardMaterial { perceptual_roughness: 0.6, ..default() })
    };
    for side in [-1f32, 1.] {
        let glow = if side < 0. { ca } else if neon { [5., 0.35, 3.4, 1.] } else { ca };
        for (a, b) in chunks(t.n) {
            let mut m = Mb::new();
            for i in a..b {
                let s = i as f32 * t.ds;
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
            x.put(m.mesh(), &kerb).insert(NotShadowCaster);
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

    // Boost pads: animated-looking chevrons that bloom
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

    // Jump ramps
    let wood = x.std(StandardMaterial { perceptual_roughness: 0.55, metallic: if neon { 0.4 } else { 0. }, ..default() });
    for r in &t.ramps {
        let mut m = Mb::new();
        const N: usize = 10;
        let top = |k: usize, d: f32| {
            let s = r.s + r.len * (k as f32 / N as f32).min(0.999);
            t.point(s, r.lat + d) + Vec3::Y * (t.ramp_height(s, r.lat) + 0.03)
        };
        for k in 0..N {
            let c = if k % 2 == 0 { hex(0xFFC21A) } else { hex(0x22242C) };
            let w = r.half;
            m.quad([top(k, -w), top(k, w), top(k + 1, w), top(k + 1, -w)], [[0.; 2]; 4], c);
            let dn = Vec3::Y * 3.;
            m.quad([top(k, w), top(k, w) - dn, top(k + 1, w) - dn, top(k + 1, w)], [[0.; 2]; 4], hex(0x3A3D49));
            m.quad([top(k + 1, -w), top(k + 1, -w) - dn, top(k, -w) - dn, top(k, -w)], [[0.; 2]; 4], hex(0x3A3D49));
        }
        let (a, b, dn) = (top(N, -r.half), top(N, r.half), Vec3::Y * 2.6);
        m.quad([b, b - dn, a - dn, a], [[0.; 2]; 4], hex(0x2A2C35));
        x.put(m.mesh(), &wood);
    }
}

fn furniture(x: &mut Ctx) {
    let t = x.t;
    let paint = x.std(StandardMaterial { perceptual_roughness: 0.45, ..default() });
    let glow = x.std(StandardMaterial { unlit: true, ..default() });
    // Barriers
    for side in [-1f32, 1.] {
        for (a, b) in chunks(t.n) {
            let (mut m, mut g) = (Mb::new(), Mb::new());
            for i in a..b {
                if !t.rail[i] {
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
                        let coast = t.theme == Theme::Coast;
                        let c = match (coast, (i / 3) % 2 == 0) {
                            (true, true) => hex(0xF5F2E8),
                            (true, false) => hex(0x1E9BC4),
                            (false, true) => hex(0x9A5B33),
                            (false, false) => hex(0x7E4727),
                        };
                        for (lo, hi) in [(0.30, 0.58), (0.72, 1.0)] {
                            // Plank: two faces and a top
                            for (o, f) in [(0., side), (0.12, -side)] {
                                let mut q = [p(s, o, lo), p(e, o, lo), p(e, o, hi), p(s, o, hi)];
                                if f < 0. {
                                    q.swap(0, 1);
                                    q.swap(2, 3);
                                }
                                m.quad(q, [[0.; 2]; 4], c);
                            }
                            let mut q = [p(s, 0., hi), p(s, 0.12, hi), p(e, 0.12, hi), p(e, 0., hi)];
                            if side < 0. {
                                q.swap(0, 1);
                                q.swap(2, 3);
                            }
                            m.quad(q, [[0.; 2]; 4], c);
                        }
                        if i % 3 == 0 {
                            m.tube(&[p(s, 0.2, -0.8), p(s, 0.2, 1.14)], &[0.11, 0.09], if coast { hex(0xE9E4D6) } else { hex(0x5E3620) }, 8);
                        }
                    }
                }
            }
            if m.len() > 0 {
                x.put(m.mesh(), &paint);
            }
            if g.len() > 0 {
                x.put(g.mesh(), &glow).insert(NotShadowCaster);
            }
        }
    }

    // Start gantry
    let f = t.frame(1.);
    let w = f.hw + t.shoulder + 1.;
    let (mut m, mut g) = (Mb::new(), Mb::new());
    let at = |d: f32, y: f32| f.pos + f.right * d + Vec3::Y * y;
    let rot = Quat::from_rotation_y(yaw_of(f.tan));
    let main = match t.theme {
        Theme::Coast => hex(0xF2542D),
        Theme::Canyon => hex(0xE0A030),
        Theme::Neon => hex(0x2A2F55),
    };
    for d in [-1f32, 1.] {
        m.tube(&[at(d * w, -3.), at(d * w, 7.)], &[0.42, 0.34], hex(0xE8EAF0), 16);
        m.sq(at(d * w, 7.2), Vec3::splat(0.6), (1., 1.), rot, main, 18);
    }
    m.sq(at(0., 6.7), Vec3::new(w, 1.05, 0.35), (0.16, 0.16), rot, main, 28);
    for r in 0..2 {
        for k in 0..28 {
            let c = if (r + k) % 2 == 0 { hex(0xF8F8F8) } else { hex(0x111114) };
            let q = w * 0.9 / 14.;
            for z in [-1f32, 1.] {
                m.cube(
                    at(-w * 0.9 + (k as f32 + 0.5) * q, 5.95 + r as f32 * 0.42) + f.tan * 0.36 * z,
                    Vec3::new(q / 2., 0.21, 0.02),
                    rot,
                    c,
                );
            }
        }
    }
    for k in 0..9 {
        let c = [[6., 1.2, 0.3, 1.], [6., 4.5, 0.8, 1.], [0.4, 4., 6., 1.]][k % 3];
        for z in [-1f32, 1.] {
            g.ball(at((k as f32 - 4.) * w * 0.2, 7.25) + f.tan * 0.3 * z, 0.15, c);
        }
    }
    x.put(m.mesh(), &paint);
    x.put(g.mesh(), &glow);

    // Chevron boards on the outside of the sharpest bends
    let mut m = Mb::new();
    let mut g = Mb::new();
    let mut last = -100f32;
    for i in 0..t.n {
        let s = i as f32 * t.ds;
        if t.curv[i].abs() < 0.021 || s - last < 8. || !t.rail[i] {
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
        x.put(m.mesh(), &paint);
        x.put(g.mesh(), &glow).insert(NotShadowCaster);
    }

    // Grandstands by the start, full of blobby spectators
    if t.theme != Theme::Neon {
        let mut m = Mb::new();
        for (ss, side) in [(-22f32, 1f32), (22., -1.), (48., 1.)] {
            let f = t.frame(ss);
            let y = Quat::from_rotation_y(yaw_of(f.tan));
            let o = f.pos + f.right * side * (f.hw + t.shoulder + 3.);
            for r in 0..5 {
                let rf = r as f32;
                let c = o + f.right * side * rf * 1.3 + Vec3::Y * (rf * 0.8 - 1.4);
                m.cube(c, Vec3::new(0.65, 1.8, 11.), y, if r % 2 == 0 { hex(0xD8DCE4) } else { hex(0xB9C0CC) });
                for k in 0..17 {
                    if x.rng.f() < 0.13 {
                        continue;
                    }
                    let p = c + Vec3::Y * 2.05 + f.tan * ((k as f32 - 8.) * 1.25 + x.rng.range(-0.2, 0.2));
                    let col = hex([0xE94F37, 0x3FA7D6, 0xFAC05E, 0x59CD90, 0xEE6FB2, 0xF7F7F7, 0x8E63D2][x.rng.index(7)]);
                    m.sq(p, Vec3::new(0.27, 0.38, 0.27), (1., 1.), Quat::IDENTITY, col, 8);
                    m.sq(p + Vec3::Y * 0.52, Vec3::splat(0.21), (1., 1.), Quat::IDENTITY, hex([0xF2C9A1, 0x9C6B45, 0x6B4630, 0x7CC96B][x.rng.index(4)]), 8);
                }
            }
            for k in [-10.5f32, 0., 10.5] {
                m.cyl(o + f.tan * k + f.right * side * 5.9 - Vec3::Y * 2., o + f.tan * k + f.right * side * 5.9 + Vec3::Y * 7., 0.13, hex(0xE8EAF0), 8);
            }
            m.cube(o + f.right * side * 3.4 + Vec3::Y * 7., Vec3::new(3.8, 0.1, 11.6), y * Quat::from_rotation_z(side * 0.12), main);
        }
        x.put(m.mesh(), &paint);
    }
}

/// Verge strips plus the heightfield beyond them.
fn land(x: &mut Ctx, tex_scale: f32, verge: impl Fn(f32, f32) -> Col, ground: impl Fn(Vec3, Vec3) -> Col, margin: f32) {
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
                    (side * (f.hw + off[k]), y[k])
                },
                6,
                |s, _, q, _| [q.0 / tex_scale, s * (t.len / tex_scale).round() / t.len],
                |s, j| verge(s, off[if side > 0. { j } else { 5 - j }]),
            );
            x.put(m.mesh_nm(), &mat);
        }
    }
    let (lo, hi) = t.bounds();
    let (lo, hi) = (lo - margin, hi + margin);
    const CELL: f32 = 4.;
    let (nx, nz) = (((hi.x - lo.x) / CELL) as usize + 1, ((hi.y - lo.y) / CELL) as usize + 1);
    let hs: Vec<f32> =
        (0..nx * nz).map(|i| t.terrain(lo.x + (i % nx) as f32 * CELL, lo.y + (i / nx) as f32 * CELL)).collect();
    let h = |i: usize, j: usize| hs[j.min(nz - 1) * nx + i.min(nx - 1)];
    const T: usize = 32;
    for bj in (0..nz - 1).step_by(T) {
        for bi in (0..nx - 1).step_by(T) {
            let (ei, ej) = ((bi + T).min(nx - 1), (bj + T).min(nz - 1));
            let mut m = Mb::new();
            for j in bj..=ej {
                for i in bi..=ei {
                    let p = Vec3::new(lo.x + i as f32 * CELL, h(i, j), lo.y + j as f32 * CELL);
                    let n = Vec3::new(h(i.saturating_sub(1), j) - h(i + 1, j), 2. * CELL, h(i, j.saturating_sub(1)) - h(i, j + 1));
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
            x.put(m.mesh_nm(), &mat);
        }
    }
}

/// Merge small plants into swaying chunks. Placed on the verge and just past the barrier.
fn tufts(x: &mut Ctx, per_chunk: usize, reach: f32, min_y: f32, make: impl Fn(&mut Mb, Vec3, &mut Rng)) {
    let t = x.t;
    let mat = x.sway.add(SwayMaterial {
        base: StandardMaterial { perceptual_roughness: 0.9, reflectance: 0.15, double_sided: true, cull_mode: None, ..default() },
        extension: Sway::default(),
    });
    for (a, b) in (0..t.n.div_ceil(30)).map(|k| (k * 30, ((k + 1) * 30).min(t.n))) {
        let mut m = Mb::new();
        for _ in 0..per_chunk {
            let s = x.rng.range(a as f32, b as f32) * t.ds;
            let f = t.frame(s);
            let side = if x.rng.f() < 0.5 { -1. } else { 1. };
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
            let h = x.meshes.add(m.mesh());
            x.c.spawn((WorldPart, Mesh3d(h), MeshMaterial3d(mat.clone()), Transform::IDENTITY, NotShadowCaster));
        }
    }
}

fn blades(m: &mut Mb, p: Vec3, r: &mut Rng, n: usize, h: f32, lo: Col, hi: Col) {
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

fn balloons(x: &mut Ctx, mat: &Handle<StandardMaterial>, n: usize) {
    let (lo, hi) = x.t.bounds();
    for k in 0..n {
        let (a, b) = [(0xE94F37, 0xFFF3D6), (0x2B9EB3, 0xFCAB10), (0x8E3FD0, 0xF7C948), (0x44AF69, 0xF8F8F2)][k % 4];
        let h = x.meshes.add(balloon(a, b).mesh());
        let p = Vec3::new(x.rng.range(lo.x, hi.x), x.rng.range(55., 100.), x.rng.range(lo.y, hi.y));
        x.c.spawn((
            WorldPart,
            Mesh3d(h),
            MeshMaterial3d(mat.clone()),
            Transform::from_translation(p).with_scale(Vec3::splat(1.5)),
            Bob { base: p, amp: 3., rate: 0.25 + 0.1 * k as f32, spin: 0.08 },
            NotShadowCaster,
        ));
    }
}

fn palm(r: &mut Rng) -> (Mb, Mb) {
    let (mut m, mut l) = (Mb::new(), Mb::new());
    let (lean, h) = (r.range(0.8, 2.4), r.range(6.5, 9.));
    let pts: Vec<Vec3> = (0..=9).map(|i| i as f32 / 9.).map(|k| Vec3::new(lean * k * k, h * k, 0.)).collect();
    let rad: Vec<f32> = (0..=9).map(|i| 0.30 - 0.15 * i as f32 / 9. + if i == 0 { 0.12 } else { 0. }).collect();
    m.tube(&pts, &rad, hex(0x9A7650), 10);
    m.tint(0, |p, _, c| scale_col(c, if (p.y * 2.6).fract() < 0.3 { 0.62 } else { 1. }));
    let top = pts[9];
    for k in 0..4 {
        let a = k as f32 * 1.7;
        m.ball(top + Vec3::new(a.cos() * 0.26, -0.28, a.sin() * 0.26), 0.2, hex(0x6B4423));
    }
    for k in 0..11 {
        let a = k as f32 / 11. * TAU + r.range(-0.15, 0.15);
        let (len, up) = (r.range(3.1, 4.), r.range(0.5, 1.5));
        let out = Vec3::new(a.cos(), 0., a.sin());
        let side = Vec3::new(-a.sin(), 0., a.cos());
        let spine = |t: f32| top + out * len * t + Vec3::Y * (up * t * 1.6 - 3.2 * t * t);
        const S: usize = 8;
        let g = mix_col(hex(0x2F8F3A), hex(0x7DBB3C), r.f());
        for i in 0..S {
            let (t0, t1) = (i as f32 / S as f32, (i + 1) as f32 / S as f32);
            let w = |t: f32| 0.62 * (t * PI * 0.94 + 0.12).sin().max(0.03);
            for d in [-1f32, 1.] {
                let v = |t: f32, k: f32| spine(t) + side * d * w(t) * k - Vec3::Y * w(t) * k * 0.5;
                let c0 = scale_col(g, 0.7 + 0.45 * t0);
                let b = l.len() as u32;
                let n = Vec3::Y * 0.8 + side * d * 0.5;
                for (p, t) in [(v(t0, 0.), t0), (v(t0, 1.) + out * 0.12, t0), (v(t1, 0.86) - out * 0.1, t1), (v(t1, 0.), t1)] {
                    let mut c = c0;
                    c[3] = 1. - 0.28 * t;
                    l.vert(p, n, [0.; 2], c);
                }
                l.idx.extend([b, b + 1, b + 2, b, b + 2, b + 3]);
            }
        }
    }
    (m, l)
}

fn coast(x: &mut Ctx, waters: &mut Assets<WaterMaterial>) {
    let t = x.t;
    let sand = hex(0xF0DBA4);
    let (g1, g2) = (hex(0x5FAE3E), hex(0x8CC34B));
    let verge = move |s: f32, off: f32| {
        let n = fbm(s * 0.09, off * 0.3, 3, 0);
        let g = mix_col(g1, g2, n);
        mix_col(sand, g, smooth(0.36, 0.52, n + 0.05 * off - 0.02))
    };
    let ground = move |p: Vec3, n: Vec3| {
        let v = fbm(p.x * 0.03, p.z * 0.03, 4, 0);
        let g = mix_col(g1, g2, v);
        let rock = mix_col(hex(0x8E8272), hex(0xB9AB94), fbm(p.x * 0.1, p.y * 0.3, 3, 0));
        let c = mix_col(sand, g, smooth(1.2, 2.8, p.y + (v - 0.5) * 2.));
        let c = mix_col(c, rock, smooth(0.82, 0.68, n.y));
        scale_col(c, mix(1., 0.45, smooth(0.2, -3., p.y)))
    };
    land(x, 7., verge, ground, 190.);

    // Sea: vertex alpha is shallowness
    let nm = x.images.add(normal_map(512, 7., |u, v| {
        0.6 * fbm(u * 8., v * 8., 4, 8) + 0.4 * (1. - (fbm(u * 6. + 0.3, v * 6., 3, 6) * 2. - 1.).abs())
    }));
    let water = waters.add(WaterMaterial {
        base: StandardMaterial { base_color: Color::WHITE, perceptual_roughness: 0.1, reflectance: 0.5, alpha_mode: AlphaMode::Blend, ..default() },
        extension: Water { normals: nm },
    });
    let (lo, hi) = t.bounds();
    let (cx, half) = ((lo + hi) / 2., ((hi - lo) / 2. + 188.).max_element());
    let mut m = Mb::new();
    const N: usize = 180;
    // Fine near the island, stretching out to the horizon at the rim
    let axis = |k: usize| {
        let u = k as f32 / N as f32 * 2. - 1.;
        if u.abs() < 0.9 { u / 0.9 * half } else { u.signum() * (half + ((u.abs() - 0.9) / 0.1).powi(2) * 1500.) }
    };
    for j in 0..=N {
        for i in 0..=N {
            let p = Vec3::new(cx.x + axis(i), 0., cx.y + axis(j));
            let inside = axis(i).abs() < half && axis(j).abs() < half;
            let depth = if inside { -t.terrain(p.x, p.z) } else { 7. };
            m.vert(p, Vec3::Y, [0.; 2], [1., 1., 1., smooth(6.5, 0., depth)]);
        }
    }
    let w = N as u32 + 1;
    for j in 0..N as u32 {
        for i in 0..N as u32 {
            let k = j * w + i;
            m.idx.extend([k, k + w, k + 1, k + 1, k + w, k + w + 1]);
        }
    }
    let h = x.meshes.add(m.mesh());
    x.c.spawn((WorldPart, Mesh3d(h), MeshMaterial3d(water), Transform::IDENTITY, NotShadowCaster));

    let mat = x.std(StandardMaterial { perceptual_roughness: 0.85, reflectance: 0.25, ..default() });
    let leaf = x.sway.add(SwayMaterial {
        base: StandardMaterial { perceptual_roughness: 0.7, double_sided: true, cull_mode: None, diffuse_transmission: 0.25, ..default() },
        extension: Sway::default(),
    });
    for _ in 0..4 {
        let (tr, lf) = palm(&mut x.rng);
        let (tr, lf) = (x.meshes.add(tr.mesh()), x.meshes.add(lf.mesh()));
        for p in x.spots(48, 2.2, 45., |p| p.y > 0.7 && p.y < 26.) {
            let at = x.trs(p - Vec3::Y * 0.3, 0.8, 1.25);
            x.c.spawn((WorldPart, Mesh3d(tr.clone()), MeshMaterial3d(mat.clone()), at));
            x.c.spawn((WorldPart, Mesh3d(lf.clone()), MeshMaterial3d(leaf.clone()), at));
        }
    }
    // Rounded broadleaf trees on the hills
    let mut tree = Mb::new();
    tree.tube(&[Vec3::ZERO, Vec3::Y * 2.5], &[0.35, 0.22], hex(0x7A5636), 8);
    for (p, r) in [(Vec3::new(0., 4., 0.), 2.), (Vec3::new(1.2, 3.3, 0.5), 1.4), (Vec3::new(-1.1, 3.5, -0.6), 1.5), (Vec3::new(0.2, 3.4, -1.3), 1.3)] {
        tree.rock(p, Vec3::splat(r * 1.15), hex(0x3F9A3C), p.x * 3. + 2.);
    }
    tree.tint(0, |p, n, c| if p.y > 2.2 { mix_col(scale_col(c, 0.6), hex(0x9BD24F), (n.y * 0.5 + 0.5) * smooth(2., 5.5, p.y)) } else { c });
    let at: Vec<_> = x.spots(150, 14., 100., |p| p.y > 6.).into_iter().map(|p| x_tr(&mut Rng::new(p.x.to_bits()), p, 0.8, 1.7)).collect();
    x.scatter(tree.mesh(), &mat, &at, true);

    for k in 0..3 {
        let mut r = Mb::new();
        r.rock(Vec3::Y * 0.4, Vec3::new(1.3, 1., 1.1), hex(0xA79B88), k as f32 * 2.3);
        r.tint(0, |p, n, c| mix_col(scale_col(c, 0.65 + 0.3 * p.y), hex(0x7FAE55), smooth(0.75, 0.95, n.y) * 0.6));
        let at: Vec<_> = x.spots(45, 1.5, 60., |p| p.y > -2.).into_iter().map(|p| x_tr(&mut Rng::new(p.z.to_bits()), p, 0.5, 2.6)).collect();
        x.scatter(r.mesh(), &mat, &at, true);
    }
    // Beach umbrellas and towels
    for col in [0xE94F37u32, 0x2B9EB3, 0xFCAB10] {
        let mut u = Mb::new();
        u.cyl(Vec3::Y * -0.5, Vec3::Y * 2.3, 0.04, hex(0xF2EEE2), 8);
        let s = u.len();
        u.cone(Vec3::Y * 1.9, Vec3::Y * 2.55, 1.5, [1.; 4]);
        u.tint(s, |p, _, _| if ((p.z.atan2(p.x) / TAU * 8.).floor() as i32).rem_euclid(2) == 0 { hex(col) } else { hex(0xFFFAF0) });
        u.cube(Vec3::new(1.5, 0.08, 0.3), Vec3::new(0.45, 0.04, 0.95), Quat::from_rotation_y(0.3), hex(col));
        let at: Vec<_> = x.spots(16, 5., 32., |p| p.y > 0.4 && p.y < 1.8).into_iter().map(|p| Transform::from_translation(p)).collect();
        x.scatter(u.mesh(), &mat, &at, true);
    }
    // Sailboats
    let mut b = Mb::new();
    b.sq(Vec3::Y * 0.4, Vec3::new(1.3, 0.8, 3.6), (0.8, 0.9), Quat::IDENTITY, hex(0xFAFAF5), 20);
    b.tint(0, |p, _, c| if p.y < 0.35 { hex(0xD8432F) } else { c });
    b.cyl(Vec3::Y, Vec3::Y * 9., 0.08, hex(0x8A6A48), 8);
    for (a, c, d, col) in [(0.25f32, 3.2f32, 8.7f32, 0xFFFFFFu32), (-0.3, -2.8, 7.4, 0xFF9F45)] {
        let q = [Vec3::new(0., 1.8, a), Vec3::new(0.5, 1.8, c), Vec3::new(0., d, a)];
        for (o, i, k) in [(q[0], q[1], q[2]), (q[0], q[2], q[1])] {
            b.quad([o, i, k, k], [[0.; 2]; 4], hex(col));
        }
    }
    let boat = x.meshes.add(b.mesh());
    for k in 0..9 {
        let a = k as f32 / 9. * TAU;
        let p = Vec3::new(cx.x + a.cos() * half * 0.98, 0., cx.y + a.sin() * half * 0.98);
        if t.terrain(p.x, p.z) > -4. {
            continue;
        }
        let r = Quat::from_rotation_y(x.rng.range(0., TAU));
        x.c.spawn((WorldPart, Mesh3d(boat.clone()), MeshMaterial3d(mat.clone()), Transform::from_translation(p).with_rotation(r).with_scale(Vec3::splat(1.6)), Bob { base: p, amp: 0.25, rate: 0.9, spin: 0. }));
    }
    balloons(x, &mat, 5);
    let (lo, hi) = (scale_col(g1, 0.55), hex(0xA9D65A));
    tufts(x, 420, 14., 1.6, move |m, p, r| {
        if r.f() < 0.1 {
            blades(m, p, r, 5, 0.4, lo, hi);
            let c = hex([0xFF5D73, 0xFFD23F, 0xFFFFFF, 0xC77DFF][r.index(4)]);
            for k in 0..3 {
                let a = k as f32 * 2.1 + r.f();
                m.sq(p + Vec3::new(a.cos() * 0.16, 0.38 + 0.08 * k as f32, a.sin() * 0.16), Vec3::new(0.09, 0.05, 0.09), (1., 1.), Quat::IDENTITY, c, 8);
            }
        } else {
            blades(m, p, r, 8, 0.42, lo, hi);
        }
    });
}

fn x_tr(r: &mut Rng, p: Vec3, a: f32, b: f32) -> Transform {
    r.u32();
    let s = r.range(a, b);
    Transform::from_translation(p).with_rotation(Quat::from_rotation_y(r.range(0., TAU))).with_scale(Vec3::splat(s))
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
    let mat = x.std(StandardMaterial { perceptual_roughness: 0.9, reflectance: 0.2, ..default() });

    // Saguaros
    for k in 0..3 {
        let mut m = Mb::new();
        let g = hex([0x4F8A4B, 0x5E9A50, 0x47803F][k]);
        let h = 3.4 + k as f32;
        m.tube(&[Vec3::Y * -0.5, Vec3::Y * h * 0.5, Vec3::Y * (h - 0.25), Vec3::Y * (h - 0.05), Vec3::Y * h], &[0.36, 0.42, 0.36, 0.22, 0.03], g, 16);
        for (d, y, l) in [(1f32, 0.42, 1.5), (-1., 0.56, 1.)] {
            let y = y * h;
            m.tube(
                &[Vec3::new(0.2 * d, y, 0.), Vec3::new(0.85 * d, y + 0.05, 0.), Vec3::new(1.05 * d, y + 0.35, 0.), Vec3::new(1.05 * d, y + l, 0.), Vec3::new(1.05 * d, y + l + 0.18, 0.)],
                &[0.22, 0.24, 0.25, 0.22, 0.03],
                g,
                12,
            );
        }
        m.tint(0, |p, n, c| scale_col(c, if ((n.z.atan2(n.x) * 16. / TAU).fract().abs() - 0.5).abs() < 0.22 { 0.7 } else { 1.12 - 0.03 * p.y }));
        m.ball(Vec3::Y * h, 0.14, hex(0xF25C8A));
        let at: Vec<_> = x.spots(50, 1.6, 45., |_| true).into_iter().map(|p| x_tr(&mut Rng::new(p.x.to_bits()), p, 0.7, 1.35)).collect();
        x.scatter(m.mesh(), &mat, &at, true);
    }
    for k in 0..4 {
        let mut r = Mb::new();
        r.rock(Vec3::Y * 0.4, Vec3::new(1.4, 1.1, 1.2), hex(0xC4663A), k as f32 * 1.7);
        r.tint(0, |p, n, c| mix_col(scale_col(c, 0.6 + 0.35 * p.y.max(0.)), hex(0xE9AE7C), smooth(0.6, 0.95, n.y) * 0.6));
        let at: Vec<_> = x.spots(55, 1.4, 60., |_| true).into_iter().map(|p| x_tr(&mut Rng::new(p.z.to_bits()), p, 0.4, 3.)).collect();
        x.scatter(r.mesh(), &mat, &at, true);
    }
    // Natural arches over the road, and hoodoos
    for f0 in [0.2f32, 0.5, 0.71] {
        let s = f0 * t.len;
        let f = t.frame(s);
        let w = f.hw + t.shoulder + 4.;
        let mut m = Mb::new();
        let n = 22;
        let pts: Vec<Vec3> = (0..=n)
            .map(|i| {
                let a = PI * i as f32 / n as f32;
                f.pos + f.right * -a.cos() * w + Vec3::Y * (a.sin().powf(0.7) * 15. - 4.)
            })
            .collect();
        let rad: Vec<f32> = (0..=n).map(|i| 2.4 + 2.2 * (1. - (PI * i as f32 / n as f32).sin()) + 0.8 * noise(i as f32 * 0.8, f0 * 90., 0)).collect();
        m.tube(&pts, &rad, [1.; 4], 18);
        m.deform(0, |p| p + (p - f.pos).normalize() * (fbm(p.x * 0.35 + p.y * 0.3, p.z * 0.35 - p.y * 0.2, 3, 0) - 0.5) * 2.2);
        m.tint(0, |p, _, _| {
            let w = p.y * 0.5 + 40.;
            mix_col(bands[w as usize % 6], bands[(w as usize + 1) % 6], smooth(0.6, 1., w.fract()))
        });
        x.put(m.mesh(), &mat);
    }
    let mut m = Mb::new();
    let pts: Vec<Vec3> = (0..=14).map(|i| Vec3::Y * (i as f32 * 0.9 - 1.)).collect();
    let rad: Vec<f32> = (0..=14).map(|i| if i == 14 { 0.1 } else { 1.7 - i as f32 * 0.07 + 0.55 * noise(i as f32 * 1.3, 4., 0) + if i > 10 { 0.5 } else { 0. } }).collect();
    m.tube(&pts, &rad, [1.; 4], 14);
    m.deform(0, |p| p + Vec3::new(noise(p.y, p.x, 0) - 0.5, 0., noise(p.z, p.y, 0) - 0.5) * 0.7);
    m.tint(0, |p, _, _| bands[((p.y + 3.) * 0.9) as usize % 6]);
    let at: Vec<_> = x.spots(46, 6., 55., |_| true).into_iter().map(|p| x_tr(&mut Rng::new(p.x.to_bits()), p, 0.7, 1.6)).collect();
    x.scatter(m.mesh(), &mat, &at, true);
    balloons(x, &mat, 8);
    let (lo, hi) = (hex(0x8A6A35), hex(0xE2C36F));
    tufts(x, 170, 16., -99., move |m, p, r| blades(m, p, r, 11, 0.5, lo, hi));
}

fn neon(x: &mut Ctx) {
    let t = x.t;
    // Underside and glowing keel
    let hull = x.std(StandardMaterial { perceptual_roughness: 0.4, metallic: 0.5, ..default() });
    let glow = x.std(StandardMaterial { unlit: true, ..default() });
    for (a, b) in chunks(t.n) {
        let m = sweep(
            t,
            a,
            b,
            |f, j| [(f.hw + 0.05, -0.5), (f.hw * 0.75, -1.5), (-f.hw * 0.75, -1.5), (-f.hw - 0.05, -0.5)][j],
            4,
            |_, _, _, _| [0.; 2],
            |_, _| hex(0x2B3054),
        );
        x.put(m.mesh(), &hull);
    }
    // Skyscrapers with lit windows
    let win = texture(256, 512, true, |px, py| {
        let (cx, cy) = (px / 16, py / 16);
        let (fx, fy) = (px % 16, py % 16);
        let on = hash2(cx as i32 + 3, cy as i32 + 7);
        if (3..13).contains(&fx) && (4..12).contains(&fy) && on > 0.52 {
            let k = 0.35 + 0.65 * hash2(cy as i32, cx as i32 + 50);
            if on > 0.86 { [0.35 * k, 0.8 * k, k, 1.] } else if on > 0.8 { [k, 0.35 * k, 0.75 * k, 1.] } else { [k, 0.78 * k, 0.45 * k, 1.] }
        } else {
            [0., 0., 0., 1.]
        }
    });
    let win = x.images.add(win);
    let tower = x.std(StandardMaterial {
        base_color: Color::srgb(0.10, 0.11, 0.2),
        emissive: LinearRgba::rgb(2600., 2600., 2600.) * 0.0011,
        emissive_texture: Some(win),
        perceptual_roughness: 0.3,
        metallic: 0.4,
        uv_transform: bevy::math::Affine2::from_scale(Vec2::splat(1. / 26.)),
        ..default()
    });
    let (lo, hi) = t.bounds();
    let mut placed: Vec<Vec2> = vec![];
    let mut trim = Mb::new();
    let mut towers = Mb::new();
    for _ in 0..1400 {
        let p = Vec2::new(x.rng.range(lo.x - 260., hi.x + 260.), x.rng.range(lo.y - 260., hi.y + 260.));
        let (d, i) = t.nearest(p.x, p.y);
        let w = Vec2::new(x.rng.range(7., 13.), x.rng.range(7., 13.));
        if d < 34. || placed.iter().any(|q| q.distance(p) < 34.) {
            continue;
        }
        placed.push(p);
        // Rooftops stay low near the road, tall in the distance
        let top = t.pos[i].y + x.rng.range(-26., 6.) + smooth(35., 150., d) * x.rng.range(0., 85.);
        let base = -70f32;
        let c = Vec3::new(p.x, (top + base) / 2., p.y);
        towers.cube(c, Vec3::new(w.x, (top - base) / 2., w.y), Quat::IDENTITY, [1.; 4]);
        let col = [[0.2, 3., 5., 1.], [5., 0.4, 3.2, 1.], [4., 2.2, 0.3, 1.], [1.6, 0.6, 5., 1.]][x.rng.index(4)];
        for (a, b) in [((-1., -1.), (1., -1.)), ((1., -1.), (1., 1.)), ((1., 1.), (-1., 1.)), ((-1., 1.), (-1., -1.))] {
            let q = |s: (f32, f32)| Vec3::new(p.x + s.0 * w.x, top + 0.1, p.y + s.1 * w.y);
            trim.cyl(q(a), q(b), 0.22, col, 5);
        }
        if x.rng.f() < 0.35 {
            let h = x.rng.range(6., 18.);
            trim.cyl(Vec3::new(p.x, top, p.y), Vec3::new(p.x, top + h, p.y), 0.12, scale_col(col, 0.5), 5);
            trim.ball(Vec3::new(p.x, top + h, p.y), 0.5, [8., 0.4, 0.3, 1.]);
        }
    }
    x.put(towers.mesh(), &tower).insert(NotShadowCaster);
    x.put(trim.mesh(), &glow).insert(NotShadowCaster);

    // Hoops over the road
    for k in 0..12 {
        let s = (k as f32 + 0.5) / 12. * t.len;
        let f = t.frame(s);
        let mut m = Mb::new();
        let c = [[0.2, 2.6, 4.5, 1.], [4.5, 0.4, 3., 1.], [2., 0.7, 5., 1.]][k % 3];
        let q = Quat::from_rotation_y(yaw_of(f.tan)) * Quat::from_rotation_x(PI / 2.);
        m.torus(f.pos + Vec3::Y * 1.5, q, f.hw + 2.6, Vec2::splat(0.16), 1., c, (56, 8));
        x.put(m.mesh(), &glow).insert(NotShadowCaster);
        // The ring lights the tarmac beneath it
        let lc = Color::linear_rgb(c[0] / 5., c[1] / 5., c[2] / 5.);
        x.c.spawn((
            WorldPart,
            PointLight { color: lc, intensity: 1_100_000., range: 34., radius: 0.5, shadow_maps_enabled: false, ..default() },
            Transform::from_translation(f.pos + Vec3::Y * 7.),
        ));
    }
    // Drifting crystal shards for depth
    let mut m = Mb::new();
    m.tube(&[Vec3::Y * -2., Vec3::Y * 0.4, Vec3::Y * 1.6], &[0.002, 0.8, 0.002], [1.; 4], 6);
    m.tint(0, |p, _, _| mix_col([0.2, 1.4, 2.4, 1.], [2.4, 0.4, 2., 1.], smooth(-2., 1.6, p.y)));
    let h = x.meshes.add(m.mesh());
    for _ in 0..70 {
        let s = x.rng.range(0., t.len);
        let f = t.frame(s);
        let side = if x.rng.f() < 0.5 { -1. } else { 1. };
        let p = f.pos + f.right * side * (f.hw + x.rng.range(6., 26.)) + Vec3::Y * x.rng.range(-6., 14.);
        if t.nearest(p.x, p.z).0 < 14. {
            continue;
        }
        let sc = x.rng.range(0.4, 1.3);
        x.c.spawn((
            WorldPart,
            Mesh3d(h.clone()),
            MeshMaterial3d(glow.clone()),
            Transform::from_translation(p).with_scale(Vec3::splat(sc)),
            Bob { base: p, amp: 1.2, rate: 0.7 + sc * 0.3, spin: 0.5 },
            NotShadowCaster,
        ));
    }
}

pub fn animate(time: Res<Time>, mut q: Query<(&Bob, &mut Transform)>) {
    let t = time.elapsed_secs();
    for (b, mut tr) in &mut q {
        tr.translation = b.base + Vec3::Y * (t * b.rate + b.base.x).sin() * b.amp;
        if b.spin != 0. {
            tr.rotation = Quat::from_rotation_y(t * b.spin + b.base.z);
        }
    }
}
