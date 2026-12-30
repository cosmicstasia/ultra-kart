//! Turns a track into a place, and keeps it moving.
use crate::{ctx::*, items, land, look::*, materials::*, models::*, race::*, road, track::*, util::*};
use bevy::{
    camera::visibility::NoFrustumCulling,
    light::{CascadeShadowConfigBuilder, NotShadowCaster},
    prelude::*,
};

/// Everything belonging to the loaded track; despawned when switching.
#[derive(Component)]
pub struct WorldPart;
#[derive(Component)]
pub struct Sun;
#[derive(Component)]
pub struct SkyDome;

/// Scenery that moves.
#[derive(Component, Clone)]
pub enum Motion {
    Bob { base: Vec3, amp: f32, rate: f32, spin: f32 },
    Spin { axis: Vec3, rate: f32 },
    /// Back and forth like a pendulum, `reach` radians either way.
    Swing { rest: Quat, axis: Vec3, reach: f32, rate: f32, phase: f32 },
    /// Round a circle, facing forwards.
    Circle { c: Vec3, r: f32, phase: f32, rate: f32 },
    /// Along the road overhead, at `lat` and `y` from the centreline.
    Fly { s: f32, rate: f32, lat: f32, y: f32 },
    /// Chevrons on a moving belt.
    Along { from: f32, len: f32, lat: f32, phase: f32, rate: f32 },
    /// The track's rolling hazard number `i`.
    Hazard { i: usize, kind: Roll },
    /// The moving part of machine `i`, and the ring that warns of it.
    Machine { i: usize, home: Vec3 },
    Warn { i: usize },
    /// A windsock that shows how hard its zone blows.
    Sock { zone: usize, s: f32 },
    /// Bobbing on the sea, whatever the tide.
    Float { base: Vec3, yaw: f32, rate: f32 },
    /// Leaping out of the water and back, every `every` seconds.
    Leap { from: Vec3, to: Vec3, high: f32, every: f32, phase: f32 },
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

impl Lod {
    pub fn new(near: Handle<Mesh>, far: Handle<Mesh>, r: f32) -> Self {
        Self { near, far, swap: (r * 7.).clamp(24., 170.), hide: (r * 75.).max(110.), state: 0 }
    }
    /// One mesh, hidden beyond `hide` metres.
    pub fn until(mesh: Handle<Mesh>, hide: f32) -> Self {
        Self { near: mesh.clone(), far: mesh, swap: 1e9, hide, state: 0 }
    }
}

/// Camera-side look of a track.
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

/// Everything that a course modelled in Blender brings with it.
fn modelled(x: &mut Ctx, c: &crate::course::Course) {
    let paint = x.std(StandardMaterial { perceptual_roughness: 0.75, reflectance: 0.3, alpha_mode: AlphaMode::Blend, depth_bias: 25., ..default() });
    // Kinds from 16 up are parts that move, each about its own middle
    let mut parts = vec![];
    for (kind, m) in &c.meshes {
        let h = x.meshes.add(m.clone().packed());
        if *kind >= 16 {
            parts.push((*kind - 16, h));
            continue;
        }
        let mut e = x.c.spawn((WorldPart, Mesh3d(h), Transform::IDENTITY));
        match kind {
            0 => e.insert(MeshMaterial3d(x.land.clone())),
            1 => e.insert(MeshMaterial3d(x.way.clone())),
            3 => e.insert((MeshMaterial3d(paint.clone()), NotShadowCaster)),
            _ => e.insert(MeshMaterial3d(x.kit.solid.clone())),
        };
    }
    for p in &c.props {
        if p.name == "@lamp" {
            x.lamp(p.at.translation, p.at.scale.to_array(), p.args[0], p.args[1]);
            continue;
        }
        let e = if let Some(k) = p.name.strip_prefix("@part") {
            let k: u32 = k.parse().expect("a part has a number");
            let h = parts.iter().find(|q| q.0 == k).expect("no such part").1.clone();
            x.c.spawn((WorldPart, Mesh3d(h), MeshMaterial3d(x.kit.solid.clone()), p.at)).id()
        } else {
            x.place(&p.name, p.at)
        };
        let base = p.at.translation;
        let yaw = p.at.rotation.to_euler(EulerRot::YXZ).0;
        let [a, b, k, d] = p.args;
        match p.motion {
            1 => x.c.entity(e).insert(Motion::Float { base, yaw, rate: a }),
            2 => x.c.entity(e).insert(Motion::Spin { axis: Vec3::Z, rate: a }),
            5 => x.c.entity(e).insert(Motion::Spin { axis: Vec3::Y, rate: a }),
            6 => x.c.entity(e).insert(Motion::Spin { axis: Vec3::X, rate: a }),
            7 => x.c.entity(e).insert(Motion::Swing { rest: p.at.rotation, axis: Vec3::Z, reach: a, rate: b, phase: k }),
            8 => x.c.entity(e).insert(Motion::Swing { rest: p.at.rotation, axis: Vec3::Y, reach: a, rate: b, phase: k }),
            9 => x.c.entity(e).insert(Motion::Bob { base, amp: a, rate: b, spin: 0. }),
            3 => x.c.entity(e).insert((Motion::Circle { c: base, r: a, phase: b, rate: k }, NotShadowCaster)),
            4 => x.c.entity(e).insert((Motion::Leap { from: base, to: base + Vec3::new(a, 0., b), high: k, every: 5.5, phase: d }, NotShadowCaster)),
            _ => continue,
        };
    }
}

/// Models with leaves or cloth are drawn from both sides. So is anything that sways.
const LEAFY: [&str; 6] = ["palm", "tree", "banana", "lotus", "pine", "deadtree"];

#[allow(clippy::too_many_arguments)]
pub fn build(
    c: &mut Commands,
    meshes: &mut Assets<Mesh>,
    mats: &mut Assets<StandardMaterial>,
    images: &mut Assets<Image>,
    skies: &mut Assets<SkyMaterial>,
    kit: &Kit,
    art: &items::ItemArt,
    track: &Track,
    grounds: &mut Assets<GroundMaterial>,
    seas: &mut Assets<SeaMaterial>,
) -> Mood {
    let def = track.def();
    let look = def.look;
    // Pictures and models are unpacked side by side, as they take the longest
    let sky = look.sky();
    let layers = look.stack();
    let packs: Vec<&str> = ["common", "rocks", "machines"].iter().chain(look.packs).copied().collect();
    let ((env, colours), (bumps, pack)) = std::thread::scope(|s| {
        let env = s.spawn(|| environment(&sky, look.fill));
        let colours = s.spawn(|| stack(0, &layers));
        let bumps = s.spawn(|| stack(1, &layers));
        let pack = Pack::load(&packs);
        ((env.join().unwrap(), colours.join().unwrap()), (bumps.join().unwrap(), pack))
    });
    let env = (images.add(env.0), images.add(env.1));
    let (colours, bumps) = (images.add(colours), images.add(bumps));
    c.spawn((
        WorldPart,
        SkyDome,
        Mesh3d(meshes.add(Mesh::from(Sphere::new(1800.)).with_inverted_winding().unwrap())),
        MeshMaterial3d(skies.add(SkyMaterial { sky })),
        NotShadowCaster,
        NoFrustumCulling,
    ));
    c.spawn((
        WorldPart,
        Sun,
        bevy::camera::visibility::RenderLayers::from_layers(&[0, 1, 2, 3, 4]),
        DirectionalLight { color: crate::racers::rgb(look.light.1), illuminance: look.light.0, shadow_maps_enabled: true, ..default() },
        CascadeShadowConfigBuilder::default().build(),
        Transform::default().looking_to(-sky.sun.xyz(), Vec3::Y),
    ));

    let shapes = pack
        .iter()
        .filter(|(n, _)| !n.ends_with(".far"))
        .map(|(n, (m, _))| {
            let radius = m.pos.iter().map(|p| Vec3::from(*p).length()).fold(0., f32::max);
            let rocky = look.rocky.iter().any(|l| n.starts_with(l));
            let leafy = LEAFY.iter().any(|l| n.starts_with(l)) || m.col.iter().any(|c| c[3] < 0.985);
            let mut mesh = |m: &crate::geom::Mb| {
                let mut m = m.clone();
                if rocky {
                    m.col.iter_mut().for_each(|c| c[3] = 0.);
                }
                meshes.add(m.packed())
            };
            let near = mesh(m);
            let far = format!("{n}.far");
            let far = if pack.has(&far) { mesh(&pack.get(&far).0) } else { near.clone() };
            let wide = |low: f32| m.pos.iter().filter(|p| p[1] < low).map(|p| p[0].hypot(p[2])).fold(0., f32::max);
            (n.clone(), Shape { near, far, radius, foot: wide(1.), crown: wide(1e9), leafy, rocky })
        })
        .collect();
    items::spawn_boxes(c, art, kit, track);
    items::spawn_coins(c, art, kit, track);

    // The map of heights and shade is filled in once everything is standing
    let map = images.reserve_handle();
    let (corner, size) = land::area(track);
    let place = Vec4::new(corner.x, corner.y, 1. / size, 0.);
    let mut skin = |road: bool| {
        let base = StandardMaterial { perceptual_roughness: 0.9, ..default() };
        grounds.add(GroundMaterial { base, extension: Ground { colours: colours.clone(), bumps: bumps.clone(), area: map.clone(), look: look.ground(road, place) } })
    };
    let (soil, way) = (skin(false), skin(true));
    let mut x = Ctx { c, meshes, mats, images, kit, shapes, t: track, look, rng: Rng::new(track.index as u32 + 11), land: soil.clone(), way: way.clone(), shade: vec![] };
    if track.arena.is_some() {
        road::pads(&mut x);
        road::springs(&mut x);
        land::field(&mut x);
    } else if let Some(c) = &track.course {
        road::features(&mut x);
        road::furniture(&mut x);
        modelled(&mut x, c);
    }
    match &look.liquid {
        Some(l) => {
            let sea = land::sea(&mut x, seas, l, &map);
            x.c.insert_resource(Shoreline { ground: vec![soil, way], sea });
        }
        None => x.c.remove_resource::<Shoreline>(),
    }
    (def.place)(&mut x);
    let picture = land::survey(&x);
    let _ = x.images.insert(&map, picture);

    let c = |h: u32| crate::racers::rgb(h);
    Mood {
        fog: c(look.fog),
        fog_sun: c(look.fog_sun.0).with_alpha(look.fog_sun.1),
        fog_far: look.fog_far,
        env,
        env_intensity: look.env,
        saturation: look.saturation,
        exposure: look.exposure,
        bloom: look.bloom,
    }
}

pub fn animate(time: Res<Time>, t: Res<Track>, race: Res<Race>, mut q: Query<(&Motion, &mut Transform, &ViewVisibility)>, mut hidden: Local<u32>) {
    let (now, dt) = (time.elapsed_secs(), time.delta_secs());
    // Off-screen scenery only needs an occasional nudge to stay on course
    *hidden = (*hidden + 1) % 12;
    for (m, mut tr, seen) in &mut q {
        if !seen.get() && *hidden != 0 && !matches!(m, Motion::Hazard { .. } | Motion::Machine { .. } | Motion::Warn { .. }) {
            continue;
        }
        match *m {
            Motion::Bob { base, amp, rate, spin } => {
                tr.translation = base + Vec3::Y * (now * rate + base.x + base.z).sin() * amp;
                if spin != 0. {
                    tr.rotation = Quat::from_rotation_y(now * spin + base.z);
                }
            }
            Motion::Spin { axis, rate } => tr.rotate_local(Quat::from_axis_angle(axis, rate * dt)),
            Motion::Swing { rest, axis, reach, rate, phase } => tr.rotation = rest * Quat::from_axis_angle(axis, reach * (now * rate + phase).sin()),
            Motion::Along { from, len, lat, phase, rate } => {
                let s = from + 0.6 + (phase + now * rate).rem_euclid(len) * (1. - 1.2 / len);
                tr.scale.x = t.frame(s).hw;
                let lat = lat * tr.scale.x;
                tr.translation = t.point(s, lat) + Vec3::Y * 0.05;
                tr.rotation = Quat::from_rotation_arc(Vec3::Y, t.normal(s, lat)) * Quat::from_rotation_y(yaw_of(t.frame(s).tan));
            }
            Motion::Machine { i, home } => {
                let k = &t.machines[i];
                let b = t.beat(k, race.clock);
                match k.act {
                    Act::Stomp(_) => {
                        // Lifts away, shivers, then drops
                        let shake = b.warn * 0.07 * (now * 70.).sin();
                        tr.translation = home + Vec3::Y * STOMP_UP * (1. - b.on) + t.frame(k.s).right * shake;
                    }
                    Act::Bolt => {
                        tr.scale = if b.on > 0.05 { Vec3::new(0.6 + b.on, 1., 0.6 + b.on) } else { Vec3::ZERO };
                    }
                    Act::Cross => {
                        let f = t.frame(k.s);
                        tr.translation = if b.on > 0. { home + f.right * b.lat + Vec3::Y * (b.lat.clamp(-f.hw, f.hw) * f.bank) } else { home - Vec3::Y * 90. };
                    }
                    // Springs quiver, inviting a bounce
                    _ => tr.scale = Vec3::new(1., 1. + 0.05 * (now * 5. + home.x).sin(), 1.),
                }
            }
            Motion::Warn { i } => {
                let b = t.beat(&t.machines[i], race.clock);
                let k = b.warn.max((b.on > 0.3) as i32 as f32 * 0.98);
                let blink = if b.warn > 0. { 0.94 + 0.06 * (now * 26.).sin() } else { 1. };
                tr.scale = if k > 0.02 { Vec3::new(k * blink, 1., k * blink) } else { Vec3::ZERO };
            }
            Motion::Sock { zone, s } => {
                let f = t.frame(s);
                let v = if let Does::Wind(v) = t.zones[zone].does { v } else { 1. } * gust(race.clock);
                let droop = 1. - smooth(0., 6., v.abs());
                let flap = 0.09 * (now * 9. + s).sin();
                // The sock points along its own -Z
                tr.rotation = Quat::from_rotation_y(yaw_of(f.right * v.signum()) + flap) * Quat::from_rotation_x(-1.2 * droop + flap);
            }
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
            Motion::Hazard { i, kind } => {
                let (s, d) = t.mover(i, race.clock);
                let f = t.frame(s);
                let up = match kind {
                    Roll::Roam => 0.05 * (now * 9.).sin().abs(),
                    Roll::Ball => MOVER_R,
                    Roll::Hover => 1.1 + 0.15 * (now * 3.).sin(),
                    Roll::Scuttle => 0.1 * (now * 22.).sin().abs(),
                };
                tr.translation = t.point(s, d) + Vec3::Y * up;
                tr.rotation = Quat::from_rotation_arc(Vec3::Y, t.normal(s, d)) * match kind {
                    Roll::Hover => Quat::from_rotation_y(now * 1.4),
                    // Roll about the direction of the road
                    Roll::Ball => Quat::from_axis_angle(f.tan, d / MOVER_R) * Quat::from_rotation_y(0.4),
                    Roll::Roam => {
                        let on = t.mover(i, race.clock + 0.1).1 - d;
                        Quat::from_rotation_y(yaw_of(f.right * on.signum())) * Quat::from_rotation_z(0.08 * (now * 9.).sin())
                    }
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
    let k = [0.7, 1., 1.7, 1.7][set.quality] * [1., 1., 0.75, 0.6, 0.6][eyes.len().min(4)];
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

#[cfg(test)]
mod tests {
    use super::*;
    use bevy::ecs::system::RunSystemOnce;

    /// Every track finds its models, and nothing in its builder fails.
    #[test]
    fn every_world_builds() {
        let mut w = World::new();
        w.init_resource::<Assets<Mesh>>();
        w.init_resource::<Assets<StandardMaterial>>();
        w.init_resource::<Assets<ModelMaterial>>();
        w.init_resource::<Assets<Image>>();
        w.init_resource::<Assets<SkyMaterial>>();
        w.init_resource::<Assets<GroundMaterial>>();
        w.init_resource::<Assets<SeaMaterial>>();
        w.run_system_once(crate::materials::setup).unwrap();
        w.run_system_once(items::setup_art).unwrap();
        let mut bad = vec![];
        for i in 0..crate::tracks::TRACKS.len() + crate::tracks::ARENAS.len() {
            #[allow(clippy::type_complexity)]
            let one = move |mut c: Commands, mut a: ResMut<Assets<Mesh>>, mut b: ResMut<Assets<StandardMaterial>>, mut d: ResMut<Assets<Image>>, mut e: ResMut<Assets<SkyMaterial>>, kit: Res<Kit>, art: Res<items::ItemArt>, mut f: ResMut<Assets<GroundMaterial>>, mut g: ResMut<Assets<SeaMaterial>>| {
                build(&mut c, &mut a, &mut b, &mut d, &mut e, &kit, &art, &Track::new(i), &mut f, &mut g);
            };
            let ok = std::panic::catch_unwind(std::panic::AssertUnwindSafe(|| w.run_system_once(one).unwrap()));
            let parts: Vec<Entity> = w.query_filtered::<Entity, With<WorldPart>>().iter(&w).collect();
            println!("{:20} {} parts", crate::tracks::def(i).name, parts.len());
            if ok.is_err() || parts.len() < 150 {
                bad.push(crate::tracks::def(i).name);
            }
            parts.into_iter().for_each(|e| {
                w.despawn(e);
            });
        }
        assert!(bad.is_empty(), "{bad:?}");
    }
}
