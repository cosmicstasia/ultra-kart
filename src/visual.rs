//! Kart models and their animation.
use crate::{geom::Mb, kart::*, racers::*, track::*, util::*};
use bevy::{light::NotShadowCaster, prelude::*};

#[derive(Component)]
pub struct KartVis {
    up: Vec3,
    body: Entity,
    head: Entity,
    wheels: [Entity; 4],
    shield: Entity,
    aura: Entity,
    roll: f32,
    pitch: f32,
    slide: f32,
    squash: f32,
    spin: f32,
}

#[derive(Resource)]
pub struct KartArt {
    racers: Vec<RacerArt>,
    paint: Handle<StandardMaterial>,
    matte: Handle<StandardMaterial>,
    metal: Handle<StandardMaterial>,
    glow: Handle<StandardMaterial>,
    skin: Handle<StandardMaterial>,
    bubble: Handle<StandardMaterial>,
    pub aura: Handle<StandardMaterial>,
    ball: Handle<Mesh>,
}
struct RacerArt {
    paint: Handle<Mesh>,
    matte: Handle<Mesh>,
    metal: Handle<Mesh>,
    glow: Handle<Mesh>,
    body: Handle<Mesh>,
    head: Handle<Mesh>,
    tyre: Handle<Mesh>,
    rim: Handle<Mesh>,
}

pub fn setup(mut c: Commands, mut me: ResMut<Assets<Mesh>>, mut ma: ResMut<Assets<StandardMaterial>>) {
    let racers = RACERS
        .iter()
        .map(|r| {
            let p = kart_parts(r);
            let (b, h) = driver(r);
            let (t, w) = wheel(r.accent);
            let mut a = |m: Mb| me.add(m.mesh());
            RacerArt {
                paint: a(p.paint),
                matte: a(p.matte),
                metal: a(p.metal),
                glow: a(p.glow),
                body: a(b),
                head: a(h),
                tyre: a(t),
                rim: a(w),
            }
        })
        .collect();
    c.insert_resource(KartArt {
        racers,
        paint: ma.add(StandardMaterial {
            // Not `clearcoat`: with ambient occlusion on, it loses the base colour
            perceptual_roughness: 0.2,
            reflectance: 0.62,
            ..default()
        }),
        matte: ma.add(StandardMaterial { perceptual_roughness: 0.75, ..default() }),
        metal: ma.add(StandardMaterial { perceptual_roughness: 0.22, metallic: 0.95, ..default() }),
        glow: ma.add(StandardMaterial { unlit: true, ..default() }),
        skin: ma.add(StandardMaterial { perceptual_roughness: 0.6, reflectance: 0.35, ..default() }),
        bubble: ma.add(StandardMaterial {
            base_color: Color::srgba(0.5, 0.85, 1., 0.24),
            emissive: LinearRgba::rgb(0.03, 0.3, 0.5),
            perceptual_roughness: 0.03,
            reflectance: 1.,
            alpha_mode: AlphaMode::Blend,
            ..default()
        }),
        aura: ma.add(StandardMaterial { base_color: Color::srgba(1., 0.8, 0.2, 0.3), unlit: true, alpha_mode: AlphaMode::Add, ..default() }),
        ball: me.add(Sphere::new(1.).mesh().uv(32, 18)),
    });
}

/// Attach the model for `racer` under `root`.
pub fn dress(c: &mut Commands, art: &KartArt, racer: usize, root: Entity) {
    let a = &art.racers[racer];
    let part = |m: &Handle<Mesh>, h: &Handle<StandardMaterial>| (Mesh3d(m.clone()), MeshMaterial3d(h.clone()));
    let head = c.spawn((part(&a.head, &art.skin), Transform::from_xyz(0., 1.0, 0.14))).id();
    let body = c
        .spawn((
            Transform::IDENTITY,
            Visibility::Inherited,
            children![
                part(&a.paint, &art.paint),
                part(&a.matte, &art.matte),
                part(&a.metal, &art.metal),
                (part(&a.glow, &art.glow), NotShadowCaster),
                part(&a.body, &art.skin),
            ],
        ))
        .add_child(head)
        .id();
    let wheels = WHEELS.map(|(x, z, r)| {
        c.spawn((
            Transform::from_xyz(x, r, z).with_scale(Vec3::splat(r)),
            Visibility::Inherited,
            children![part(&a.tyre, &art.matte), part(&a.rim, &art.metal)],
        ))
        .id()
    });
    let mut bubble = |m: &Handle<StandardMaterial>, s: f32| {
        c.spawn((
            Mesh3d(art.ball.clone()),
            MeshMaterial3d(m.clone()),
            Transform::from_xyz(0., 0.75, 0.05).with_scale(Vec3::splat(s)),
            Visibility::Hidden,
            NotShadowCaster,
        ))
        .id()
    };
    let (shield, aura) = (bubble(&art.bubble, 1.75), bubble(&art.aura, 1.6));
    c.entity(body).add_children(&wheels).add_children(&[shield, aura]);
    c.entity(root).add_child(body).insert(KartVis {
        up: Vec3::Y,
        body,
        head,
        wheels,
        shield,
        aura,
        roll: 0.,
        pitch: 0.,
        slide: 0.,
        squash: 0.,
        spin: 0.,
    });
}

pub fn animate(
    time: Res<Time>,
    t: Res<Track>,
    art: Res<KartArt>,
    mut mats: ResMut<Assets<StandardMaterial>>,
    mut q: Query<(&Kart, &mut KartVis, &mut Transform)>,
    mut parts: Query<(&mut Transform, &mut Visibility), Without<KartVis>>,
) {
    let (dt, now) = (time.delta_secs(), time.elapsed_secs());
    if dt <= 0. {
        return;
    }
    let mut any_aura = false;
    for (k, mut v, mut tr) in &mut q {
        let up = if k.grounded { t.normal(k.s, k.lat) } else { Vec3::Y };
        v.up = v.up.lerp(up, 1. - (-(if k.grounded { 16. } else { 1.5 }) * dt).exp()).normalize_or(Vec3::Y);
        tr.translation = k.pos;
        tr.rotation = Quat::from_rotation_arc(Vec3::Y, v.up) * Quat::from_rotation_y(k.yaw);

        // Body language
        let lean = -k.steer * (k.speed / 30.).clamp(0., 1.) * 0.07;
        v.roll = damp(v.roll, if k.drift_dir != 0. { -k.drift_dir * 0.13 } else { lean }, 9., dt);
        v.slide = damp(v.slide, -k.drift_dir * 0.34, 8., dt);
        let pitch = if !k.grounded { (k.vy * 0.022).clamp(-0.3, 0.3) } else if k.boost_t > 0. { 0.07 } else { -0.02 * k.input.brake };
        v.pitch = damp(v.pitch, pitch, 9., dt);
        v.squash = damp(v.squash, 0., 10., dt).max(if k.ev.land > 3. { (k.ev.land * 0.025).min(0.3) } else { 0. });
        let mut rot = Quat::from_rotation_y(v.slide) * Quat::from_rotation_x(v.pitch) * Quat::from_rotation_z(v.roll);
        if k.spin_t > 0. {
            rot *= Quat::from_rotation_y(k.spin_t * 15.);
        }
        if k.trick_spin > 0. {
            let u = 1. - k.trick_spin / 0.55;
            rot *= Quat::from_rotation_y(smooth(0., 1., u) * std::f32::consts::TAU);
        }
        let hop = (k.hop * std::f32::consts::PI).sin().max(0.) * 0.3;
        let jig = ((now * 47. + k.racer as f32).sin() * 0.006) * (0.4 + k.input.gas);
        if let Ok((mut b, _)) = parts.get_mut(v.body) {
            b.rotation = rot;
            b.translation = Vec3::Y * (hop + jig + if k.slow_t > 0. { (now * 60.).sin() * 0.02 } else { 0. });
            let shrink = if k.slow_t > 0. { 0.86 } else { 1. };
            b.scale = b.scale.lerp(Vec3::new(1. + v.squash * 0.5, 1. - v.squash, 1. + v.squash * 0.5) * shrink, (dt * 14.).min(1.));
        }
        if let Ok((mut h, _)) = parts.get_mut(v.head) {
            let look = -k.steer * 0.45 - v.slide * 0.9;
            h.rotation = h.rotation.slerp(
                Quat::from_rotation_y(look) * Quat::from_rotation_z(k.steer * -0.12) * Quat::from_rotation_x(v.pitch * -0.6),
                (dt * 9.).min(1.),
            );
        }
        v.spin -= k.speed * dt;
        for (i, w) in v.wheels.iter().enumerate() {
            if let Ok((mut w, _)) = parts.get_mut(*w) {
                let r = WHEELS[i].2;
                let steer = if i < 2 { -k.steer * 0.42 - v.slide * 0.8 } else { 0. };
                w.rotation = Quat::from_rotation_y(steer) * Quat::from_rotation_x((v.spin / r).rem_euclid(std::f32::consts::TAU));
                w.translation.y = r - if k.grounded { 0. } else { 0.06 };
            }
        }
        for (e, on, r) in [(v.shield, k.shield_t, 1.75), (v.aura, k.over_t, 1.55)] {
            if let Ok((mut b, mut vis)) = parts.get_mut(e) {
                *vis = if on > 1.5 || (on * 8.).fract() > 0.4 && on > 0. { Visibility::Inherited } else { Visibility::Hidden };
                b.scale = Vec3::splat(r + 0.05 * (now * 6.).sin());
            }
        }
        any_aura |= k.over_t > 0.;
    }
    if any_aura && let Some(mut m) = mats.get_mut(&art.aura) {
        m.base_color = Color::hsla((now * 400.) % 360., 1., 0.55, 0.10);
    }
}
