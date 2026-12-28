//! Coral Coast: a harbour town, a lighthouse headland, sea caves, and sand that the tide takes back.
use crate::{geom::*, materials::*, track::*, util::*, world::*};
use bevy::{light::NotShadowCaster, prelude::*};
use std::f32::consts::{PI, TAU};

/// Parts of the lap, as fractions of it.
const CAVE: (f32, f32) = (0.405, 0.487);
const REEF: (f32, f32) = (0.575, 0.695);
const BEACH: (f32, f32) = (0.825, 0.93);

/// How much this is the harbour, 0..1.
fn harbour(at: f32) -> f32 {
    smooth(0.944, 0.95, at).max(smooth(0.146, 0.14, at))
}

/// What the road is made of: asphalt, planks, stone. Whatever is left over is sand.
fn paving(t: &Track, s: f32, d: f32) -> [f32; 3] {
    let at = s.rem_euclid(t.len) / t.len;
    let stone = harbour(at);
    let mut w = [1. - stone, 0., stone];
    if let Some((z, k)) = t.tidal(s) {
        let k = smooth(0.25, 0.45, k);
        let to = match z.kind {
            Low::Sides => [0., 0., smooth(8.6, 5.6, d.abs())],
            Low::Right => [0., smooth(WALL_AT + 1., WALL_AT - 0.5, d), 0.],
        };
        w = std::array::from_fn(|i| mix(w[i], to[i], k));
    }
    w
}

fn look(tints: [(u32, u32, f32, f32); 4], road: bool) -> GroundLook {
    let c = |h: u32, a: f32| {
        let c = hex(h);
        Vec4::new(c[0], c[1], c[2], a)
    };
    GroundLook {
        tint: tints.map(|t| c(t.0, t.2)),
        tint2: tints.map(|t| c(t.1, t.3)),
        tide: Vec4::new(0., 1., road as i32 as f32, 0.),
        area: Vec4::ZERO,
    }
}

pub fn build(x: &mut Ctx) {
    let t = x.t;
    // The map of heights and shade is filled in once everything is standing
    let area = x.images.reserve_handle();
    let (lo, hi) = t.bounds();
    let (mid, size) = ((lo + hi) / 2., (hi - lo).max_element() + 380.);
    let corner = mid - size / 2.;
    let place = Vec4::new(corner.x, corner.y, 1. / size, 0.);
    let sand = (0xEBCD90, 0xDDB678, SAND, 5.);
    let mut skin = |mut l: GroundLook| {
        l.area = place;
        let base = StandardMaterial { perceptual_roughness: 0.9, ..default() };
        let [colours, bumps] = x.kit.surfaces.clone();
        x.grounds.add(GroundMaterial { base, extension: Ground { colours, bumps, area: area.clone(), look: l } })
    };
    let land = skin(look([sand, (0x79BF45, 0x3F9A3E, GRASS, 4.), (0xD0BA9A, 0xA39A88, ROCK, 11.), (0xA9A196, 0x8E8A88, STONE, 4.)], false));
    let way = skin(look([(0x666B78, 0x585C6A, ASPHALT, 3.), (0xC79A68, 0xAE8258, PLANKS, 3.4), (0x9C9890, 0x86868C, STONE, 4.), sand], true));

    road(x, &way);
    let verge = move |s: f32, off: f32| {
        let n = fbm(s * 0.09, off * 0.3, 3, 0);
        let at = s.rem_euclid(t.len) / t.len;
        let f = t.frame(s);
        let low = t.low(s, off.signum() * f.hw) > 0.4;
        let town = harbour(at);
        let dune = if low { 1. } else { smooth(5.5, 3.2, f.pos.y) * (0.55 + 0.45 * smooth(0.3, 0.6, n)) };
        let grass = (1. - dune) * smooth(0.28, 0.5, n + 0.05 * off.abs());
        [(1. - grass) * (1. - town), grass * (1. - town), 0., town]
    };
    let ground = move |p: Vec3, n: Vec3| {
        let v = fbm(p.x * 0.03, p.z * 0.03, 4, 0);
        let rock = smooth(0.87, 0.72, n.y).max(smooth(-2., -6., p.y) * 0.4 * v);
        let grass = smooth(2.3, 4., p.y + (v - 0.5) * 2.6);
        let (d, i) = t.nearest(p.x, p.z);
        // The town's paving runs up between the houses
        let town = harbour(i as f32 / t.n as f32) * smooth(34., 24., d + 8. * (v - 0.5));
        let soft = (1. - rock) * (1. - town);
        [(1. - grass) * soft, grass * soft, rock, (1. - rock) * town]
    };
    land_with(x, 7., verge, ground, 190., Some(land.clone()));

    x.stone = Some(land.clone());
    let sea = sea(x, &area, place, mid, size);
    x.c.insert_resource(Shoreline { ground: vec![land, way], sea });

    let mut keep: Vec<(Vec3, f32)> = vec![];
    town(x, &mut keep);
    headland(x, &mut keep);
    caves(x);
    reef(x, &mut keep);
    beach(x, &mut keep);
    wild(x, keep);

    let map = survey(x, corner, size);
    let _ = x.images.insert(&area, map);
}

fn road(x: &mut Ctx, skin: &Handle<GroundMaterial>) {
    let t = x.t;
    const W: usize = 37;
    let across = |f: &Frame, j: usize| ((j as f32 / (W - 1) as f32 * 2. - 1.) * f.hw, 0.);
    for (a, b) in chunks(t.n) {
        let m = sweep(t, a, b, across, W, |s, _, q, _| [q.0, s], |s, j| {
            let u = j as f32 / (W - 1) as f32;
            let w = paving(t, s, (u * 2. - 1.) * t.frame(s).hw);
            [w[0], w[1], w[2], u]
        });
        x.pave(m, skin);
    }
}

fn sea(x: &mut Ctx, area: &Handle<Image>, place: Vec4, mid: Vec2, size: f32) -> Entity {
    let nm = x.images.add(normal_map(512, 7., |u, v| 0.6 * fbm(u * 8., v * 8., 4, 8) + 0.4 * (1. - (fbm(u * 6. + 0.3, v * 6., 3, 6) * 2. - 1.).abs())));
    let c = |h: u32| {
        let c = hex(h);
        Vec4::new(c[0], c[1], c[2], 1.)
    };
    let mat = x.seas.add(SeaMaterial {
        base: StandardMaterial { base_color: Color::WHITE, perceptual_roughness: 0.1, reflectance: 0.5, alpha_mode: AlphaMode::Blend, ..default() },
        extension: Sea { normals: nm, area: area.clone(), look: SeaLook { deep: c(0x0B4F80), reef: c(0x35D0C2), area: place } },
    });
    // The shader does the work, so a coarse sheet will do. It is split up so unseen parts are skipped.
    let mut whole = x.c.spawn((WorldPart, Transform::IDENTITY, Visibility::default()));
    let id = whole.id();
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
    whole = x.c.entity(id);
    whole.with_children(|p| {
        for h in kids {
            p.spawn((Mesh3d(h), MeshMaterial3d(mat.clone()), NotShadowCaster));
        }
    });
    id
}

/// Height of the land and how open it is to the sky, for the ground and sea shaders.
fn survey(x: &Ctx, corner: Vec2, size: f32) -> Image {
    const N: usize = 640;
    let t = x.t;
    let step = size / N as f32;
    let mut v = par(N * N, |i| {
        let p = corner + (Vec2::new((i % N) as f32, (i / N) as f32) + 0.5) * step;
        let (d, k) = t.nearest(p.x, p.y);
        let y = if d < t.hw[k] + t.shoulder && !t.gap[k] {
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

/// Beside the road at fraction `at`: `side` is -1 inland or 1 seaward, `off` metres past the fence.
/// Faces the road.
fn by(x: &Ctx, at: f32, side: f32, off: f32) -> Transform {
    x.beside(at, side, off)
}

/// Strings of flags across the road.
fn bunting(x: &mut Ctx, at: f32) {
    let t = x.t;
    let f = t.frame(at * t.len);
    let w = f.hw + t.shoulder + 0.4;
    let (a, b) = (t.point(at * t.len, -w) + Vec3::Y * 6.6, t.point(at * t.len, w) + Vec3::Y * 6.6);
    let p = |u: f32| a.lerp(b, u) - Vec3::Y * 1.5 * (1. - (u * 2. - 1.).powi(2));
    let mut m = Mb::new();
    m.tube(&(0..=16).map(|i| p(i as f32 / 16.)).collect::<Vec<_>>(), &[0.025], hex(0xF6F1E4), 4);
    let flags = 26;
    for i in 0..flags {
        let u = (i as f32 + 0.5) / flags as f32;
        let (l, r) = (p(u - 0.013), p(u + 0.013));
        let tip = (l + r) / 2. - Vec3::Y * 0.62;
        let mut c = hex([0xFF5A4E, 0xFFFFFF, 0x20A7C9, 0xFFC93A, 0x46B96B][i % 5]);
        let k = m.vert(l, f.tan, [0.; 2], c);
        m.vert(r, f.tan, [0.; 2], c);
        c[3] = 0.9;
        m.vert(tip, f.tan, [0.; 2], c);
        m.idx.extend([k, k + 1, k + 2]);
    }
    m.finish(0.8, 0.);
    let h = x.meshes.add(m.packed());
    x.c.spawn((WorldPart, Mesh3d(h), MeshMaterial3d(x.kit.leafy.clone()), Transform::IDENTITY));
    for (p, side) in [(a, -1.), (b, 1.)] {
        x.place("mast", at_(p - Vec3::Y * 6.9, side));
    }
}
fn at_(p: Vec3, side: f32) -> Transform {
    at(p).with_rotation(Quat::from_rotation_y(if side > 0. { 0. } else { PI }))
}

fn town(x: &mut Ctx, keep: &mut Vec<(Vec3, f32)>) {
    let t = x.t;
    let names = ["shop0", "house0", "shop1", "house1", "shop2", "house2"];
    // Two rows climbing the hill
    for row in 0..3 {
        let mut s = (0.947 - 1.) * t.len + row as f32 * 6.;
        let mut k = row * 2;
        while s < 0.15 * t.len {
            let at = (s / t.len).rem_euclid(1.);
            let off = [8.5, 24., 41.][row] + x.rng.range(0., 1.6);
            let mut tr = by(x, at, -1., off);
            // Leave room for the grandstand
            let stand = row == 0 && (12. ..38.).contains(&s);
            let (d, _) = t.nearest(tr.translation.x, tr.translation.z);
            if !stand && d > 19. {
                tr.scale = Vec3::splat(1.15 + 0.12 * x.rng.f());
                tr.translation.y -= 0.3;
                keep.push((tr.translation, 8.));
                x.place(names[k % 6], tr);
            }
            k += 1;
            s += 11.5 + x.rng.range(0., 2.5);
        }
    }
    for k in 0..7 {
        bunting(x, (0.952 + k as f32 * 0.031).fract());
    }
    // The quay: lamps, stalls, stacks of cargo, and jetties with boats alongside
    for k in 0..12 {
        let at = (0.956 + k as f32 * 0.0155).fract();
        let tr = by(x, at, 1., 0.9);
        x.place("lamp", tr);
        let s = at * t.len;
        if (26. ..74.).contains(&s) || at > 0.97 && s < t.len - 40. {
            continue;
        }
        let mut tr = by(x, at + 0.007, 1., 3.2);
        tr.translation.y = t.pos[t.at(s)].y;
        if at < 0.12 || at > 0.95 {
            x.place(["stall0", "crates", "stall1", "nets"][k % 4], tr);
        }
    }
    for (k, spot) in [0.962f32, 0.99, 0.03, 0.062, 0.095, 0.124].into_iter().enumerate() {
        let f = t.frame(spot * t.len);
        let edge = f.hw + t.shoulder + 6.;
        let q = Quat::from_rotation_y(yaw_of(f.right));
        for n in 0..3 {
            let p = (f.pos + f.right * (edge + n as f32 * 7.8)).with_y(2.75);
            x.place("jetty", at_(p, 1.).with_rotation(q));
        }
        for side in [-1f32, 1.] {
            let p = (f.pos + f.right * (edge + 6. + x.rng.range(0., 9.)) + f.tan * side * 4.6).with_y(0.);
            let yaw = yaw_of(f.right) + x.rng.range(-0.1, 0.1) + if side > 0. { PI } else { 0. };
            let e = x.place(["trawler", "rowboat", "boat"][(k * 2 + (side > 0.) as usize) % 3], at(p));
            x.c.entity(e).insert(Motion::Float { base: p, yaw, rate: 0.9 });
            keep.push((p, 6.));
        }
    }
    // Gulls wheel over the harbour
    for k in 0..9 {
        let f = t.frame(k as f32 * 31. - 60.);
        let c = f.pos + f.right * x.rng.range(4., 34.) + Vec3::Y * x.rng.range(11., 22.);
        let e = x.place("gull", at(c));
        x.c.entity(e).insert((Motion::Circle { c, r: x.rng.range(7., 16.), phase: x.rng.range(0., TAU), rate: x.rng.range(0.35, 0.6) }, NotShadowCaster));
    }
}

fn headland(x: &mut Ctx, keep: &mut Vec<(Vec3, f32)>) {
    let t = x.t;
    // Inside the hairpin
    let c = (t.pos[t.at(0.31 * t.len)] + t.pos[t.at(0.41 * t.len)]) / 2.;
    let p = c.with_y(t.terrain(c.x, c.z) - 0.5);
    let q = x.facing(p);
    x.place("lighthouse", at(p).with_rotation(q).with_scale(Vec3::splat(1.9)));
    keep.push((p, 9.));
    for (at, side, name) in [(0.215, -1., "house1"), (0.232, -1., "house2"), (0.268, 1., "house0")] {
        let mut tr = by(x, at, side, 9.);
        if tr.translation.y < 3. || t.nearest(tr.translation.x, tr.translation.z).0 < 19. {
            continue;
        }
        tr.scale = Vec3::splat(1.2);
        keep.push((tr.translation, 8.));
        x.place(name, tr);
    }
    // The big wheel stands in the widest open ground inland
    if let Some(&(p, r)) = x.clearings(1, true).first() {
        let k = (r / 9.).clamp(1., 2.4);
        let q = x.facing(p);
        x.place("ferris", at(p).with_rotation(q).with_scale(Vec3::splat(k)));
        let e = x.place("ferris.rotor", at(p + Vec3::Y * 12.5 * k).with_rotation(q).with_scale(Vec3::splat(k)));
        x.c.entity(e).insert(Motion::Spin { axis: Vec3::Z, rate: 0.16 });
        keep.push((p, 14. * k));
    }
}

fn caves(x: &mut Ctx) {
    let t = x.t;
    let (a, b) = (CAVE.0 * t.len, CAVE.1 * t.len);
    let n = ((b - a) / 9.) as usize;
    for k in 0..=n {
        let s = a + (b - a) * k as f32 / n as f32;
        let f = t.frame(s);
        let w = (f.hw + t.shoulder + 0.6) / 13.6;
        let q = Quat::from_rotation_y(yaw_of(f.tan));
        // A long window looks out over the cove
        let window = (3..=5).contains(&k);
        let name = if window { "arch2" } else { ["arch0", "arch1"][k % 2] };
        let tall = 1. + 0.12 * (k as f32 * 2.4).sin();
        x.place(name, at(f.pos - Vec3::Y * 0.6).with_rotation(q).with_scale(Vec3::new(w, tall, 1.15)));
        x.place(&name.replace("arch", "vines"), at(f.pos - Vec3::Y * 0.6).with_rotation(q).with_scale(Vec3::new(w, tall, 1.15)));
        x.shade.push((f.pos, 15., if window { 0.15 } else { 0.3 }));
        for side in [-1f32, 1.] {
            if k % 2 == 0 && !(window && side > 0.) {
                let p = t.point(s + 4.5, side * (f.hw + t.shoulder - 0.4)) + Vec3::Y * 2.6;
                x.place("lantern", at(p).with_rotation(Quat::from_rotation_y(yaw_of(f.right * -side))));
            }
        }
    }
    for k in 0..4 {
        let f = t.frame(a + (b - a) * (k as f32 + 0.5) / 4.);
        x.c.spawn((
            WorldPart,
            PointLight { color: Color::srgb(1., 0.72, 0.42), intensity: 3_200_000., range: 34., shadow_maps_enabled: false, ..default() },
            at(f.pos + Vec3::Y * 5.4),
        ));
    }
}

/// The causeway: rock pools and a wreck, with dolphins out in the cove.
fn reef(x: &mut Ctx, keep: &mut Vec<(Vec3, f32)>) {
    let t = x.t;
    let len = t.len;
    for k in 0..70 {
        let s = (REEF.0 + (REEF.1 - REEF.0) * x.rng.f()) * len;
        let f = t.frame(s);
        let side = if x.rng.f() < 0.5 { -1. } else { 1. };
        let d = side * (f.hw + t.shoulder + 0.8 + 9. * x.rng.f().powi(2));
        let p = f.pos + f.right * d;
        let p = p.with_y(t.terrain(p.x, p.z) - 0.05);
        let q = Quat::from_rotation_y(x.rng.range(0., TAU));
        let name = ["coral0", "coral1", "kelp", "coral2", "starfish", "kelp"][k % 6];
        let k = x.rng.range(0.8, 1.6);
        x.place(name, at(p).with_rotation(q).with_scale(Vec3::splat(k)));
    }
    // Shells and starfish lie on the sand itself, flat enough to drive over
    for k in 0..46 {
        let (z, side) = if k % 2 == 0 { (REEF, if k % 4 == 0 { 1. } else { -1. }) } else { (BEACH, 1.) };
        let s = mix(z.0 + 0.018, z.1 - 0.018, x.rng.f()) * len;
        let d = side * x.rng.range(10., t.frame(s).hw + 3.);
        let q = Quat::from_rotation_y(x.rng.range(0., TAU));
        let size = x.rng.range(0.6, 1.1);
        x.place(["starfish", "shell"][k / 2 % 2], at(t.point(s, d) + Vec3::Y * 0.01).with_rotation(q).with_scale(Vec3::splat(size)));
    }
    let f = t.frame(0.60 * len);
    let wreck = f.pos + f.right * (f.hw + t.shoulder + 26.);
    x.place("wreck", at(wreck.with_y(-1.2)).with_rotation(Quat::from_rotation_y(yaw_of(f.tan) + 0.9) * Quat::from_rotation_z(0.24)).with_scale(Vec3::splat(1.5)));
    keep.push((wreck, 14.));
    let mid = t.frame(0.555 * len).pos.lerp(t.frame(0.44 * len).pos, 0.5) + f.tan * 40.;
    for k in 0..5 {
        let a = k as f32 * 1.3;
        let from = mid + Vec3::new(a.cos() * 9., 0., a.sin() * 9. - 20.);
        let e = x.place("dolphin", at(from));
        x.c.entity(e).insert((Motion::Leap { from, to: from + Vec3::new(5., 0., -11.), high: 3.6, every: 5.5, phase: k as f32 * 0.35 }, NotShadowCaster));
    }
    // Buoys mark the channel beside the causeway and the beach
    for k in 0..22 {
        let at_ = if k < 12 { mix(REEF.0, REEF.1, k as f32 / 11.) } else { mix(BEACH.0, BEACH.1, (k - 12) as f32 / 9.) };
        let f = t.frame(at_ * len);
        let p = (f.pos + f.right * (f.hw + t.shoulder + 16. + 6. * (k % 2) as f32)).with_y(0.);
        let e = x.place("buoy", at(p));
        x.c.entity(e).insert(Motion::Float { base: p, yaw: 0., rate: 1.7 });
    }
    // Sea stacks guard the way in
    for (at_, off, k) in [(0.36, 34., 1.5), (0.33, 46., 1.1), (0.24, 40., 1.3), (0.715, 44., 1.4), (0.74, 62., 1.9), (0.2, 62., 1.7)] {
        let f = t.frame(at_ * len);
        let p = f.pos + f.right * (f.hw + off);
        if t.terrain(p.x, p.z) > 0. {
            continue;
        }
        let q = Quat::from_rotation_y(x.rng.range(0., TAU));
        x.place(if k > 1.35 { "stack0" } else { "stack1" }, at(p.with_y(-4.)).with_rotation(q).with_scale(Vec3::splat(k)));
        keep.push((p, 9. * k));
    }
}

fn beach(x: &mut Ctx, keep: &mut Vec<(Vec3, f32)>) {
    let t = x.t;
    let len = t.len;
    // The sea wall between boardwalk and sand
    let (mut m, mut stone) = (Mb::new(), Mb::new());
    for i in 0..t.n {
        let (s, e) = (i as f32 * t.ds, (i + 1) as f32 * t.ds);
        let (Some(w0), Some(w1)) = (t.wall(s), t.wall(e)) else { continue };
        let top = |s: f32, d: f32, y: f32| {
            let f = t.frame(s);
            f.pos + f.right * (WALL_AT + d) + Vec3::Y * y
        };
        let cap = hex(if (i / 4) % 2 == 0 { 0x2AA9C2 } else { 0xFBF7EC });
        let (h, c) = (0.62, 0.8);
        // Left face, cap, right face down to the sand
        stone.quad([top(s, -w0 * c, -0.2), top(s, -w0 * c, h), top(e, -w1 * c, h), top(e, -w1 * c, -0.2)], [[0.; 2]; 4], [0., 0., 1., 0.]);
        stone.quad([top(s, w0 * c, h), top(s, w0 * c, -3.4), top(e, w1 * c, -3.4), top(e, w1 * c, h)], [[0.; 2]; 4], [0.35, 0., 0.65, 0.]);
        // A painted band, so the wall reads as a wall at speed
        m.quad([top(s, w0 * c + 0.03, -0.35), top(s, w0 * c + 0.03, -0.75), top(e, w1 * c + 0.03, -0.75), top(e, w1 * c + 0.03, -0.35)], [[0.; 2]; 4], cap);
        m.quad([top(s, -w0, h), top(s, -w0, h + 0.2), top(e, -w1, h + 0.2), top(e, -w1, h)], [[0.; 2]; 4], cap);
        m.quad([top(s, w0, h + 0.2), top(s, w0, h), top(e, w1, h), top(e, w1, h + 0.2)], [[0.; 2]; 4], cap);
        m.quad([top(s, -w0, h + 0.2), top(s, w0, h + 0.2), top(e, w1, h + 0.2), top(e, -w1, h + 0.2)], [[0.; 2]; 4], cap);
    }
    x.solid(m, 0.7, 0.);
    let skin = x.stone.clone().unwrap();
    x.pave(stone, &skin);
    let (a, b) = (BEACH.0 * len + 24., BEACH.1 * len - 24.);
    let n = ((b - a) / 13.) as usize;
    for k in 0..=n {
        let s = a + (b - a) * k as f32 / n as f32;
        let f = t.frame(s);
        let p = f.pos + f.right * WALL_AT + Vec3::Y * 0.8;
        if k == 0 || k == n {
            x.place("signpost", at(p - Vec3::Y * 0.8).with_rotation(Quat::from_rotation_y(yaw_of(f.tan))));
        } else if k % 2 == 0 {
            x.place("lamp", at(p).with_rotation(Quat::from_rotation_y(yaw_of(f.right))));
        } else {
            let q = Quat::from_rotation_y(x.rng.range(0., TAU));
            x.place(["palm0", "palm2"][k / 2 % 2], at(p).with_rotation(q).with_scale(Vec3::splat(0.85)));
        }
    }
    // Bars and board racks along the boardwalk, with the beach across the road
    for (k, at) in [0.838f32, 0.858, 0.88, 0.902, 0.92].into_iter().enumerate() {
        let mut tr = by(x, at, -1., 6.);
        tr.scale = Vec3::splat(1.2);
        keep.push((tr.translation, 6.));
        x.place(["tikibar", "boards", "shop1", "tikibar", "boards"][k], tr);
    }
    for (at, off, name) in [(0.845, 5., "tower"), (0.9, 5., "tower"), (0.857, 4., "castle"), (0.888, 3.4, "castle"), (0.873, 6., "rowboat"), (0.915, 5., "boards")] {
        let tr = by(x, at, 1., off);
        keep.push((tr.translation, 4.));
        x.place(name, tr);
    }
    // The village chicane between causeway and beach
    for (k, at) in [0.727f32, 0.752, 0.776, 0.8].into_iter().enumerate() {
        for side in [-1f32, 1.] {
            let mut tr = by(x, at, side, 9.);
            if tr.translation.y < 1.9 || t.nearest(tr.translation.x, tr.translation.z).0 < 19. {
                continue;
            }
            tr.scale = Vec3::splat(1.15);
            keep.push((tr.translation, 8.));
            x.place(["house2", "shop0", "house0", "shop2"][(k + (side > 0.) as usize) % 4], tr);
        }
    }
}

/// Trees, rocks and grass over whatever ground is left.
fn wild(x: &mut Ctx, keep: Vec<(Vec3, f32)>) {
    let free = move |p: Vec3| keep.iter().all(|k| (k.0 - p).with_y(0.).length() > k.1);
    x.scatter(&["palm0", "palm1", "palm2"], 230, (2.4, 42.), (0.85, 1.35), |p| p.y > 1.9 && p.y < 26. && free(p));
    x.scatter(&["tree"], 170, (9., 100.), (0.9, 1.8), |p| p.y > 5. && free(p));
    x.scatter(&["bush"], 190, (1.4, 26.), (0.7, 1.4), |p| p.y > 2.6 && free(p));
    x.scatter(&["rock0", "rock1", "rock2"], 170, (1.8, 60.), (0.5, 2.8), |p| p.y > -3. && free(p));
    x.scatter(&["umbrella0", "umbrella1", "umbrella2"], 46, (3.5, 24.), (0.9, 1.1), |p| p.y > 1.2 && p.y < 2.9 && free(p));
    balloons(x, 5);
    let (lo, hi) = (hex(0x2F7A2C), hex(0xA6D957));
    tufts(x, 480, 14., 2.7, move |m, p, r| {
        if r.f() < 0.12 {
            blades(m, p, r, 5, 0.4, lo, hi);
            let c = hex([0xFF5D73, 0xFFD23F, 0xFFFFFF, 0xC77DFF][r.index(4)]);
            for k in 0..3 {
                let a = k as f32 * 2.1 + r.f();
                m.sq(p + Vec3::new(a.cos() * 0.16, 0.38 + 0.08 * k as f32, a.sin() * 0.16), Vec3::new(0.09, 0.05, 0.09), (1., 1.), Quat::IDENTITY, c, 8);
            }
        } else {
            blades(m, p, r, 9, 0.44, lo, hi);
        }
    });
}
