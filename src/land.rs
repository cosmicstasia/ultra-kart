//! The ground beside the road, whatever fills its hollows, and small plants.
use crate::{ctx::*, geom::*, look::*, materials::*, track::*, util::*, world::*};
use bevy::{light::NotShadowCaster, prelude::*};
use std::f32::consts::TAU;

/// Cross-section point: lateral offset, height above the road plane.
pub type Prof = (f32, f32);

/// Sweep a cross-section along samples a..=b. Colour gets (s, column).
pub fn sweep(t: &Track, a: usize, b: usize, prof: impl Fn(&Frame, usize) -> Prof, cols: usize, uv: impl Fn(f32, usize, Prof, &Frame) -> [f32; 2], col: impl Fn(f32, usize) -> Col) -> Mb {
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

/// The square that the map of heights and shade covers: corner, and size.
pub fn area(t: &Track) -> (Vec2, f32) {
    let (lo, hi) = t.bounds();
    let size = (hi - lo).max_element() + 380.;
    ((lo + hi) / 2. - size / 2., size)
}

/// Verge strips plus the heightfield beyond them, with vertex colours that choose between the
/// look's four surfaces: soil, growth, rock, paving.
pub fn land(x: &mut Ctx) {
    let t = x.t;
    if t.def().land == Land::Void && t.shoulder == 0. {
        return;
    }
    let look = x.look;
    // Heights count from low water
    let level = if look.liquid.is_some() { t.def().tide.0 } else { -1000. };
    let (g0, g1, cover) = look.grow;
    let patch = move |v: f32| if cover >= 1. { 1. } else { smooth(1. - cover - 0.15, 1. - cover + 0.15, smooth(0.28, 0.72, v)) };
    let verge = move |s: f32, off: f32| {
        let n = fbm(s * 0.09, off * 0.3, 3, 0);
        let f = t.frame(s);
        let paved = t.paved(s);
        let low = t.low(s, off.signum() * f.hw) > 0.4;
        let high = if low { 0. } else { smooth(g0 + 1.2, g1 + 1.4, f.pos.y - level).max((g0 < 0.) as i32 as f32) };
        let grass = high * smooth(0.28, 0.5, n + 0.05 * off.abs()) * patch(fbm(s * 0.05, off * 0.1, 3, 0)).max(0.15 * cover);
        [(1. - grass) * (1. - paved), grass * (1. - paved), 0., paved]
    };
    let skin = x.land.clone();
    let sh = t.shoulder;
    for side in [-1f32, 1.] {
        for (a, b) in chunks(t.n) {
            let off = [-0.2, sh * 0.35, sh * 0.7, sh, sh + 1.4, sh + 3.8];
            let y = [-0.02, 0.02, 0.0, 0.0, -0.25, -1.9];
            let hang = t.def().land == Land::Void;
            let m = sweep(
                t,
                a,
                b,
                |f, j| {
                    let k = if side > 0. { j } else { 5 - j };
                    if (f.bridge > 0. || hang) && k > 3 {
                        // No embankment on a bridge
                        return (side * (f.hw + sh + 0.3), -0.05);
                    }
                    (side * (f.hw + off[k]), y[k])
                },
                6,
                |s, _, q, _| [q.0, s],
                |s, j| verge(s, side * off[if side > 0. { j } else { 5 - j }]),
            );
            x.pave(m, &skin);
        }
    }
    if t.def().land != Land::Void {
        field(x);
    }
}

/// The heightfield beyond the road, with vertex colours that choose between the look's surfaces.
pub fn field(x: &mut Ctx) {
    let t = x.t;
    let look = x.look;
    // Heights count from low water
    let level = if look.liquid.is_some() { t.def().tide.0 } else { -1000. };
    let (g0, g1, cover) = look.grow;
    let patch = move |v: f32| if cover >= 1. { 1. } else { smooth(1. - cover - 0.15, 1. - cover + 0.15, smooth(0.28, 0.72, v)) };
    let ground = move |p: Vec3, n: Vec3| {
        let v = fbm(p.x * 0.03, p.z * 0.03, 4, 0);
        let h = p.y - level;
        let rock = smooth(0.87, 0.72, n.y).max(smooth(-2., -6., h) * 0.4 * v);
        let grass = smooth(g0, g1, h + (v - 0.5) * 2.6) * patch(fbm(p.x * 0.045 + 7., p.z * 0.045, 4, 0));
        let (d, i) = t.nearest(p.x, p.z);
        // Paving runs up between the houses
        let paved = t.paved(i as f32 * t.ds) * smooth(34., 24., d + 8. * (v - 0.5));
        let soft = (1. - rock) * (1. - paved);
        [(1. - grass) * soft, grass * soft, rock, (1. - rock) * paved]
    };
    let skin = x.land.clone();
    let (lo, hi) = t.bounds();
    let margin = if look.liquid.is_some() { 190. } else { 230. };
    let (lo, hi) = (lo - margin, hi + margin);
    const CELL: f32 = 3.;
    let (nx, nz) = (((hi.x - lo.x) / CELL) as usize + 1, ((hi.y - lo.y) / CELL) as usize + 1);
    let hs = par(nx * nz, |i| t.terrain(lo.x + (i % nx) as f32 * CELL, lo.y + (i / nx) as f32 * CELL));
    let h = |i: usize, j: usize| hs[j.min(nz - 1) * nx + i.min(nx - 1)];
    const T: usize = 32;
    let tiles: Vec<(usize, usize)> = (0..nz - 1).step_by(T).flat_map(|j| (0..nx - 1).step_by(T).map(move |i| (i, j))).collect();
    let built = par(tiles.len(), |k| {
        let (bi, bj) = tiles[k];
        let (ei, ej) = ((bi + T).min(nx - 1), (bj + T).min(nz - 1));
        let mut m = Mb::new();
        for j in bj..=ej {
            for i in bi..=ei {
                let p = Vec3::new(lo.x + i as f32 * CELL, h(i, j), lo.y + j as f32 * CELL);
                let n = Vec3::new(h(i.saturating_sub(1), j) - h(i + 1, j), 2. * CELL, h(i, j.saturating_sub(1)) - h(i, j + 1));
                m.vert(p, n, [0.; 2], ground(p, n.normalize()));
            }
        }
        let w = (ei - bi + 1) as u32;
        for j in 0..(ej - bj) as u32 {
            for i in 0..w - 1 {
                let k = j * w + i;
                m.idx.extend([k, k + w, k + 1, k + 1, k + w, k + w + 1]);
            }
        }
        m.packed()
    });
    for m in built {
        let h = x.meshes.add(m);
        x.c.spawn((WorldPart, Mesh3d(h), MeshMaterial3d(skin.clone()), Transform::IDENTITY));
    }
}

/// Height of the land and how open it is to the sky, for the ground and sea shaders.
pub fn survey(x: &Ctx) -> Image {
    const N: usize = 640;
    let t = x.t;
    let (corner, size) = area(t);
    let step = size / N as f32;
    let mut v = par(N * N, |i| {
        let p = corner + (Vec2::new((i % N) as f32, (i / N) as f32) + 0.5) * step;
        let (d, k) = t.nearest(p.x, p.y);
        let y = if d < t.hw[k] + t.shoulder && !t.gap[k] && t.bridge[k] == 0. && t.def().land != Land::Void {
            let (s, lat) = t.locate(Vec3::new(p.x, 0., p.y), k as f32 * t.ds);
            // Water comes right up to the sea wall, whose foot is finer than this map
            let foot = WALL_AT + WALL + 2. * step;
            t.point(s, if t.wall(s).is_some() && lat > -2. * step { lat.max(foot) } else { lat }).y
        } else {
            t.terrain(p.x, p.y)
        };
        [y, 1.]
    });
    for &(at, r, k) in &x.shade {
        let c = (at.xz() - corner) / step - 0.5;
        let reach = r * 1.35 / step + 1.;
        for j in (c.y - reach).max(0.) as usize..=((c.y + reach).min(N as f32 - 1.) as usize) {
            for i in (c.x - reach).max(0.) as usize..=((c.x + reach).min(N as f32 - 1.) as usize) {
                let d = Vec2::new(i as f32, j as f32).distance(c) * step;
                let o = 1. - k * smooth(r * 1.35 + step * 0.5, r * 0.45, d);
                let q = &mut v[j * N + i][1];
                *q = (*q * o).max(0.12);
            }
        }
    }
    area_map(N, &v)
}

/// The sheet of water, lava, cloud or goo. It lies at height 0 and is raised by the tide.
pub fn sea(x: &mut Ctx, seas: &mut Assets<SeaMaterial>, l: &Liquid, map: &Handle<Image>) -> Entity {
    let nm = x.images.add(normal_map(512, 7., |u, v| 0.6 * fbm(u * 8., v * 8., 4, 8) + 0.4 * (1. - (fbm(u * 6. + 0.3, v * 6., 3, 6) * 2. - 1.).abs())));
    let (corner, size) = area(x.t);
    let mid = corner + size / 2.;
    let c = |h: u32| Vec4::from_array(hex(h));
    let mat = seas.add(SeaMaterial {
        base: StandardMaterial { base_color: Color::WHITE, perceptual_roughness: 0.1, reflectance: 0.5, alpha_mode: if l.kind == Fluid::Water || l.kind == Fluid::Cloud { AlphaMode::Blend } else { AlphaMode::Opaque }, ..default() },
        extension: Sea { normals: nm, area: map.clone(), look: SeaLook { deep: c(l.deep).with_w(l.kind as i32 as f32), reef: c(l.shallow), area: Vec4::new(corner.x, corner.y, 1. / size, 0.) } },
    });
    // The shader does the work, so a coarse sheet will do. It is split up so unseen parts are skipped.
    let id = x.c.spawn((WorldPart, Transform::IDENTITY, Visibility::default())).id();
    let mut kids = vec![];
    const N: i32 = 6;
    for j in 0..N {
        for i in 0..N {
            let edge = |k: i32| if k == 0 { -1700. } else if k == N { 1700. } else { size * (k as f32 / N as f32 - 0.5) };
            let (a, b) = (Vec2::new(edge(i), edge(j)), Vec2::new(edge(i + 1), edge(j + 1)));
            let mut m = Mb::new();
            let p = |x: f32, z: f32| Vec3::new(mid.x + x, 0., mid.y + z);
            m.quad([p(a.x, b.y), p(b.x, b.y), p(b.x, a.y), p(a.x, a.y)], [[0.; 2]; 4], [1.; 4]);
            kids.push(x.meshes.add(m.packed()));
        }
    }
    x.c.entity(id).with_children(|p| {
        for h in kids {
            p.spawn((Mesh3d(h), MeshMaterial3d(mat.clone()), NotShadowCaster));
        }
    });
    id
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
            if f.bridge > 0. || t.paved(s) > 0.5 || t.indoors(s, 3.) {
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
            x.c.spawn((WorldPart, Mesh3d(h.clone()), MeshMaterial3d(x.kit.leafy.clone()), Transform::from_translation(mid), NotShadowCaster, Lod::until(h, 95.)));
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
