//! Pick-ups, projectiles and traps.
use crate::{audio::*, fx::*, geom::*, kart::*, race::*, track::*, util::*, world::WorldPart};
use bevy::{light::NotShadowCaster, prelude::*};

#[derive(Clone, Copy, PartialEq, Eq, Debug)]
pub enum Item {
    Turbo,
    TripleTurbo,
    Disc,
    Seeker,
    Goo,
    Shield,
    Pulse,
    Overdrive,
}
use Item::*;

impl Item {
    pub const ALL: [Item; 8] = [Turbo, TripleTurbo, Disc, Seeker, Goo, Shield, Pulse, Overdrive];
    pub fn name(self) -> &'static str {
        match self {
            Turbo => "Turbo Cell",
            TripleTurbo => "Triple Turbo",
            Disc => "Bolt Disc",
            Seeker => "Seeker",
            Goo => "Goo Trap",
            Shield => "Bubble Shield",
            Pulse => "EMP Pulse",
            Overdrive => "Overdrive",
        }
    }
}

/// Leaders get defence, backmarkers get speed.
pub fn roll(rank: usize, field: usize, r: f32) -> Item {
    let t = (rank.max(1) - 1) as f32 / (field.max(2) - 1) as f32;
    let front = [18., 0., 22., 4., 34., 22., 0., 0.];
    let mid = [20., 14., 18., 24., 8., 10., 5., 1.];
    let back = [8., 34., 2., 16., 0., 3., 17., 20.];
    let w: [f32; 8] = std::array::from_fn(|i| {
        if t < 0.5 { mix(front[i], mid[i], t * 2.) } else { mix(mid[i], back[i], t * 2. - 1.) }
    });
    let mut x = r * w.iter().sum::<f32>();
    for (i, w) in w.iter().enumerate() {
        x -= w;
        if x < 0. {
            return Item::ALL[i];
        }
    }
    Turbo
}

#[derive(Component)]
pub struct ItemBox {
    pub s: f32,
    pub d: f32,
    pub off: f32,
}
#[derive(Component)]
pub struct Shot {
    kind: Item,
    owner: Entity,
    target: Option<Entity>,
    s: f32,
    d: f32,
    vel: Vec3,
    life: f32,
    age: f32,
}
#[derive(Component)]
pub struct GooPool {
    pub s: f32,
    pub d: f32,
    owner: Entity,
    age: f32,
}
/// Removed when a race is torn down.
#[derive(Component)]
pub struct RacePart;

#[derive(Resource)]
pub struct ItemArt {
    crystal: Handle<Mesh>,
    core: Handle<Mesh>,
    disc: Handle<Mesh>,
    seeker: Handle<Mesh>,
    goo: Handle<Mesh>,
    glass: Handle<StandardMaterial>,
    glow: Handle<StandardMaterial>,
    slime: Handle<StandardMaterial>,
}

pub fn setup_art(mut c: Commands, mut me: ResMut<Assets<Mesh>>, mut ma: ResMut<Assets<StandardMaterial>>) {
    let mut crystal = Mb::new();
    for k in 0..6 {
        // Faceted double pyramid
        let p = |k: i32| {
            let a = k as f32 / 6. * std::f32::consts::TAU;
            Vec3::new(a.cos() * 0.72, 0., a.sin() * 0.72)
        };
        let (a, b, t, u) = (p(k), p(k + 1), Vec3::Y * 0.95, Vec3::Y * -0.95);
        crystal.quad([b, a, t, t], [[0.; 2]; 4], [1.; 4]);
        crystal.quad([a, b, u, u], [[0.; 2]; 4], [1.; 4]);
    }
    let mut core = Mb::new();
    core.sq(Vec3::ZERO, Vec3::splat(0.24), (1.6, 1.6), Quat::IDENTITY, [5., 3.4, 0.7, 1.], 16);
    core.torus(Vec3::ZERO, Quat::from_rotation_x(0.5), 0.42, Vec2::splat(0.03), 1., [0.3, 3.4, 5., 1.], (28, 6));
    let mut disc = Mb::new();
    disc.torus(Vec3::ZERO, Quat::IDENTITY, 0.48, Vec2::new(0.13, 0.09), 1., [0.3, 3., 5., 1.], (30, 8));
    disc.sq(Vec3::ZERO, Vec3::new(0.35, 0.1, 0.35), (1., 1.), Quat::IDENTITY, [1.6, 1.8, 2., 1.], 16);
    for k in 0..4 {
        let q = Quat::from_rotation_y(k as f32 * 1.5708);
        disc.cube(q * Vec3::X * 0.62, Vec3::new(0.14, 0.03, 0.06), q, [4., 5., 6., 1.]);
    }
    let mut seeker = Mb::new();
    seeker.tube(
        &[Vec3::Z * 0.55, Vec3::Z * 0.35, Vec3::Z * -0.2, Vec3::Z * -0.7],
        &[0.1, 0.2, 0.2, 0.004],
        [2.6, 0.25, 1.5, 1.],
        14,
    );
    for k in 0..3 {
        let q = Quat::from_rotation_z(k as f32 * 2.094);
        seeker.cube(q * Vec3::Y * 0.27 + Vec3::Z * 0.35, Vec3::new(0.03, 0.17, 0.17), q, [5., 1.6, 3.6, 1.]);
    }
    let mut goo = Mb::new();
    goo.sq(Vec3::ZERO, Vec3::new(1.15, 0.2, 1.15), (1., 1.), Quat::IDENTITY, hex(0x67E03A), 26);
    goo.deform(0, |p| {
        let a = p.z.atan2(p.x);
        let k = 1. + 0.16 * (a * 5.).sin() + 0.1 * (a * 3. + 1.).cos();
        Vec3::new(p.x * k, p.y, p.z * k)
    });
    for (x, z, r) in [(0.3, 0.2, 0.22), (-0.45, 0.1, 0.16), (0.05, -0.5, 0.19)] {
        goo.ball(Vec3::new(x, 0.13, z), r, hex(0xA6F45E));
    }
    c.insert_resource(ItemArt {
        crystal: me.add(crystal.mesh()),
        core: me.add(core.mesh()),
        disc: me.add(disc.mesh()),
        seeker: me.add(seeker.mesh()),
        goo: me.add(goo.mesh()),
        glass: ma.add(StandardMaterial {
            base_color: Color::srgba(0.45, 0.8, 1., 0.32),
            emissive: LinearRgba::rgb(0.05, 0.35, 0.55),
            perceptual_roughness: 0.05,
            reflectance: 0.9,
            alpha_mode: AlphaMode::Blend,
            double_sided: true,
            cull_mode: None,
            ..default()
        }),
        glow: ma.add(StandardMaterial { unlit: true, ..default() }),
        slime: ma.add(StandardMaterial {
            perceptual_roughness: 0.08,
            emissive: LinearRgba::rgb(0.03, 0.16, 0.01),
            ..default()
        }),
    });
}

pub fn spawn_boxes(c: &mut Commands, art: &ItemArt, t: &Track) {
    for &s in &t.boxes {
        let hw = t.frame(s).hw;
        for k in 0..5 {
            let d = (k as f32 - 2.) * (hw * 0.38);
            c.spawn((
                WorldPart,
                ItemBox { s, d, off: 0. },
                Mesh3d(art.crystal.clone()),
                MeshMaterial3d(art.glass.clone()),
                Transform::from_translation(t.point(s, d) + Vec3::Y * 1.25),
                NotShadowCaster,
                children![(Mesh3d(art.core.clone()), MeshMaterial3d(art.glow.clone()), NotShadowCaster)],
            ));
        }
    }
}

pub fn boxes(
    time: Res<Time>,
    t: Res<Track>,
    mut fx: ResMut<Particles>,
    mut sfx: ResMut<SfxQueue>,
    mut q: Query<(&mut ItemBox, &mut Transform, &mut Visibility)>,
    mut karts: Query<(&mut Kart, Has<Player>)>,
) {
    let (dt, now) = (time.delta_secs(), time.elapsed_secs());
    for (mut b, mut tr, mut vis) in &mut q {
        b.off -= dt;
        *vis = if b.off > 0. { Visibility::Hidden } else { Visibility::Inherited };
        tr.rotation = Quat::from_rotation_y(now * 1.6 + b.d) * Quat::from_rotation_z(0.16);
        let grow = smooth(0., -0.35, b.off);
        tr.scale = Vec3::splat(grow.max(0.01));
        let base = t.point(b.s, b.d) + Vec3::Y * (1.25 + 0.14 * (now * 2.2 + b.d).sin());
        tr.translation = base;
        if b.off > 0. {
            continue;
        }
        for (mut k, me) in &mut karts {
            if k.pos.distance_squared(base - Vec3::Y * 0.6) < 2.9 {
                b.off = 3.5;
                fx.burst(base, 16, [0.4, 2., 3.4], 7., 0.22, 0.5);
                if k.item.is_none() && k.roulette <= 0. {
                    k.roulette = 1.3;
                    if me {
                        sfx.play(Sfx::Pickup, 0.7);
                    }
                }
                break;
            }
        }
    }
}

/// Finish roulettes, and fire items for karts that pressed the button.
pub fn fire(
    mut c: Commands,
    time: Res<Time>,
    t: Res<Track>,
    art: Res<ItemArt>,
    mut race: ResMut<Race>,
    mut fx: ResMut<Particles>,
    mut sfx: ResMut<SfxQueue>,
    mut karts: Query<(Entity, &mut Kart, Has<Player>)>,
) {
    let dt = time.delta_secs();
    let field = karts.iter().count();
    let order: Vec<(Entity, usize)> = karts.iter().map(|(e, k, _)| (e, k.rank)).collect();
    let listener = karts.iter().find(|k| k.2).map(|k| k.1.pos).unwrap_or_default();
    let mut pulses: Vec<(usize, Vec3)> = vec![];
    for (e, mut k, me) in &mut karts {
        if k.roulette > 0. {
            k.roulette -= dt;
            if k.roulette <= 0. {
                let it = roll(k.rank, field, race.rng.f());
                k.item = Some(it);
                k.item_n = if it == TripleTurbo { 3 } else { 1 };
                if me {
                    sfx.play(Sfx::Ready, 0.7);
                }
            }
            continue;
        }
        let Some(it) = k.item.filter(|_| k.input.item && k.spin_t <= 0. && k.respawn_t <= 0. && race.clock > 0.) else {
            continue;
        };
        k.item_n -= 1;
        if k.item_n == 0 {
            k.item = None;
        }
        let vol = falloff(k.pos, listener);
        let f = heading(k.yaw);
        match it {
            Turbo | TripleTurbo => k.boost(1.3),
            Shield => {
                k.shield_t = 9.;
                sfx.play(Sfx::Shield, vol);
            }
            Overdrive => {
                k.over_t = 6.5;
                k.ev.boost = true;
                sfx.play(Sfx::Overdrive, vol);
            }
            Pulse => {
                pulses.push((k.rank, k.pos));
                sfx.play(Sfx::Pulse, 0.8);
            }
            Goo => {
                let p = k.pos - f * 2.4;
                let (s, d) = t.locate(p, k.s);
                c.spawn((
                    RacePart,
                    GooPool { s, d, owner: e, age: 0. },
                    Mesh3d(art.goo.clone()),
                    MeshMaterial3d(art.slime.clone()),
                    Transform::from_translation(t.point(s, d))
                        .with_rotation(Quat::from_rotation_arc(Vec3::Y, t.normal(s, d))),
                ));
                sfx.play(Sfx::Splat, vol);
            }
            Disc | Seeker => {
                let back = it == Disc && k.input.look_back;
                let dir = if back { -f } else { f };
                let p = k.pos + dir * 2.2;
                let (s, d) = t.locate(p, k.s);
                let target = (it == Seeker)
                    .then(|| order.iter().find(|o| o.1 + 1 == k.rank).map(|o| o.0))
                    .flatten();
                c.spawn((
                    RacePart,
                    Shot { kind: it, owner: e, target, s, d, vel: dir * (k.speed.max(0.) * 0.3 + 42.), life: 7., age: 0. },
                    Mesh3d(if it == Disc { art.disc.clone() } else { art.seeker.clone() }),
                    MeshMaterial3d(art.glow.clone()),
                    Transform::from_translation(p + Vec3::Y * 0.6),
                    NotShadowCaster,
                ));
                sfx.play(Sfx::Shoot, vol);
            }
        }
    }
    for (rank, from) in pulses {
        fx.ring(from + Vec3::Y, [2.2, 0.7, 5.]);
        for (_, mut k, _) in &mut karts {
            if k.rank < rank && k.over_t <= 0. && k.respawn_t <= 0. {
                if k.shield_t > 0. {
                    k.shield_t = 0.;
                    k.ev.shield_pop = true;
                } else {
                    k.slow_t = 3.6;
                    k.drift_dir = 0.;
                    k.drift_charge = 0.;
                    k.boost_t = 0.;
                    fx.ring(k.pos + Vec3::Y * 0.6, [2.2, 0.7, 5.]);
                }
            }
        }
    }
}

pub fn shots(
    mut c: Commands,
    time: Res<Time>,
    t: Res<Track>,
    mut fx: ResMut<Particles>,
    mut sfx: ResMut<SfxQueue>,
    mut q: Query<(Entity, &mut Shot, &mut Transform), Without<GooPool>>,
    mut goo: Query<(Entity, &mut GooPool, &mut Transform), Without<Shot>>,
    mut karts: Query<(Entity, &mut Kart, Has<Player>)>,
) {
    let dt = time.delta_secs();
    let listener = karts.iter().find(|k| k.2).map(|k| k.1.pos).unwrap_or_default();
    for (e, mut s, mut tr) in &mut q {
        s.life -= dt;
        s.age += dt;
        let old = tr.translation;
        let mut p = old;
        let mut dead = s.life <= 0.;
        if s.kind == Seeker {
            // Follow the road, then dive at the target when close
            let v = 47.;
            let goal = s.target.and_then(|g| karts.get(g).ok()).map(|k| (k.1.s, k.1.lat, k.1.pos));
            let near = goal.filter(|g| (0. ..16.).contains(&t.delta(s.s, g.0)));
            if let Some(g) = near {
                let to = g.2 + Vec3::Y * 0.5 - p;
                p += to.normalize_or(Vec3::Y) * v * dt;
            } else {
                let ns = s.s + v * dt;
                let nd = damp(s.d, t.frame(ns + 8.).line * 0.8, 3., dt);
                p = t.point(ns, nd) + Vec3::Y * 0.8;
            }
            let vel = (p - old) / dt.max(1e-4);
            if vel.length() > 1. {
                tr.look_to(vel, Vec3::Y);
                tr.rotate_local_z(s.age * 9.);
            }
            fx.trail(old, [3., 0.4, 2.2], 0.26, 0.35);
        } else {
            p += s.vel * dt;
            tr.rotation = Quat::from_rotation_y(s.age * 22.);
            fx.trail(old, [0.3, 1.8, 3.], 0.22, 0.25);
        }
        (s.s, s.d) = t.locate(p, s.s);
        let f = t.frame(s.s);
        let lim = f.hw + t.shoulder - 0.5;
        if s.kind == Disc {
            if s.d.abs() > lim && f.rail {
                let side = s.d.signum();
                let into = s.vel.dot(f.right) * side;
                if into > 0. {
                    s.vel -= f.right * side * into * 2.;
                    p -= f.right * (s.d - side * lim);
                    fx.burst(p, 8, [0.5, 2.4, 4.], 5., 0.14, 0.35);
                    sfx.play(Sfx::Clink, falloff(p, listener) * 0.6);
                }
            }
            match t.ground(s.s, s.d) {
                Some(g) => p.y = damp(p.y, g + 0.6, 14., dt),
                None => dead = true,
            }
        }
        tr.translation = p;
        for (ke, mut k, _) in &mut karts {
            if (ke == s.owner && s.age < 0.5) || dead || k.respawn_t > 0. {
                continue;
            }
            if (k.pos + Vec3::Y * 0.5).distance_squared(p) < 2.4 {
                k.hit();
                dead = true;
            }
        }
        for (ge, g, gt) in &goo {
            if !dead && g.age > 0.3 && gt.translation.distance_squared(p) < 1.7 {
                c.entity(ge).try_despawn();
                dead = true;
            }
        }
        if dead {
            fx.explode(p);
            sfx.play(Sfx::Boom, falloff(p, listener));
            c.entity(e).despawn();
        }
    }
    for (e, mut g, mut tr) in &mut goo {
        g.age += dt;
        tr.scale = Vec3::splat(smooth(0., 0.25, g.age).max(0.05)) * (1. + 0.03 * (g.age * 5.).sin());
        for (ke, mut k, _) in &mut karts {
            if (ke == g.owner && g.age < 0.8) || k.pos.y - tr.translation.y > 1.1 || k.respawn_t > 0. {
                continue;
            }
            if k.pos.distance_squared(tr.translation) < 2.6 {
                k.hit();
                fx.burst(tr.translation + Vec3::Y * 0.3, 22, [0.35, 1.3, 0.15], 6., 0.3, 0.6);
                sfx.play(Sfx::Splat, falloff(k.pos, listener));
                c.entity(e).try_despawn();
                break;
            }
        }
        if g.age > 60. {
            c.entity(e).try_despawn();
        }
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    #[test]
    fn odds_favour_the_back() {
        let mut r = Rng::new(3);
        let mut n = [[0; 2]; 8];
        for _ in 0..20_000 {
            let f = r.f();
            n[Item::ALL.iter().position(|i| *i == roll(1, 8, f)).unwrap()][0] += 1;
            n[Item::ALL.iter().position(|i| *i == roll(8, 8, f)).unwrap()][1] += 1;
        }
        assert!(n[7][0] == 0 && n[7][1] > 2000, "Overdrive only for the back");
        assert!(n[4][0] > 4000 && n[4][1] == 0, "Goo is a leader's item");
    }
}
