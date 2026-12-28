//! Pick-ups, projectiles and traps.
use crate::{audio::*, fx::*, kart::*, materials::*, models::Pack, race::*, track::*, util::*, world::WorldPart};
use bevy::{light::NotShadowCaster, platform::collections::HashMap, prelude::*};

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
    Blades,
    Hook,
    Decoy,
    Phantom,
    Swarm,
    Twister,
    Coins,
}
use Item::*;

impl Item {
    pub const ALL: [Item; 15] =
        [Turbo, TripleTurbo, Disc, Seeker, Goo, Shield, Pulse, Overdrive, Blades, Hook, Decoy, Phantom, Swarm, Twister, Coins];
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
            Blades => "Orbit Blades",
            Hook => "Grapple Hook",
            Decoy => "Decoy Crystal",
            Phantom => "Phantom",
            Swarm => "Firefly Swarm",
            Twister => "Pocket Twister",
            Coins => "Coin Stash",
        }
    }
    /// Can be held behind the kart to block what comes from there.
    pub fn trails(self) -> bool {
        matches!(self, Disc | Seeker | Goo | Decoy)
    }
    /// Which way it goes when thrown: 1 ahead, -1 behind.
    pub fn throw_dir(self, input: &Input) -> f32 {
        let usual = if matches!(self, Goo | Decoy) { -1. } else { 1. };
        match input.aim {
            0 if input.look_back => -usual,
            0 => usual,
            a => a as f32,
        }
    }
    pub fn uses(self) -> u8 {
        if self == TripleTurbo { 3 } else { 1 }
    }
}

/// Leaders get defence, backmarkers get speed.
pub fn roll(rank: usize, field: usize, r: f32) -> Item {
    let t = (rank.max(1) - 1) as f32 / (field.max(2) - 1) as f32;
    let front = [14., 0., 18., 3., 22., 18., 0., 0., 9., 0., 16., 0., 0., 0., 12.];
    let mid = [14., 12., 13., 15., 6., 8., 4., 1., 9., 9., 5., 5., 5., 7., 5.];
    let back = [5., 24., 1., 9., 0., 2., 12., 16., 3., 8., 0., 9., 12., 7., 0.];
    let w: [f32; 15] =
        std::array::from_fn(|i| if t < 0.5 { mix(front[i], mid[i], t * 2.) } else { mix(mid[i], back[i], t * 2. - 1.) });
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
/// A coin on the road, or one knocked out of a kart: those fly, settle and fade.
#[derive(Component)]
pub struct Coin {
    pub s: f32,
    pub d: f32,
    /// Seconds until it is back.
    pub off: f32,
    loose: Option<(Vec3, f32)>,
}
/// Karts are referred to by grid slot.
#[derive(Component)]
pub struct Shot {
    kind: Item,
    owner: usize,
    target: Option<usize>,
    s: f32,
    d: f32,
    vel: Vec3,
    life: f32,
    age: f32,
}
#[derive(Component)]
pub struct Trap {
    pub s: f32,
    pub d: f32,
    kind: Item,
    owner: usize,
    age: f32,
}
/// Visuals that follow a kart: an orbiting blade, or a grapple hook.
#[derive(Component)]
pub struct Tether {
    slot: usize,
    blade: Option<u8>,
}
/// The item a kart is dragging along as a guard.
#[derive(Component)]
pub struct Held {
    slot: usize,
    kind: Item,
}
/// Removed when a race is torn down.
#[derive(Component)]
pub struct RacePart;

#[derive(Resource)]
pub struct ItemArt {
    m: HashMap<String, Handle<Mesh>>,
    glass: Handle<StandardMaterial>,
}
impl ItemArt {
    fn get(&self, n: &str) -> Mesh3d {
        Mesh3d(self.m[n].clone())
    }
}

pub fn setup_art(mut c: Commands, mut me: ResMut<Assets<Mesh>>, mut ma: ResMut<Assets<StandardMaterial>>) {
    let p = Pack::load(&["items"]);
    let mut m: HashMap<String, Handle<Mesh>> = p.iter().map(|(k, v)| (k.clone(), me.add(v.0.clone().packed()))).collect();
    let mut crystal = p.get("box.frame").0.clone();
    crystal.add(&p.get("box.core").0, &Transform::from_scale(Vec3::splat(1.3)));
    m.insert("box".into(), me.add(crystal.packed()));
    c.insert_resource(ItemArt {
        m,
        glass: ma.add(StandardMaterial {
            base_color: Color::srgba(0.45, 0.8, 1., 0.26),
            emissive: LinearRgba::rgb(0.04, 0.3, 0.5),
            perceptual_roughness: 0.05,
            reflectance: 0.9,
            alpha_mode: AlphaMode::Blend,
            ..default()
        }),
    });
}

pub fn spawn_boxes(c: &mut Commands, art: &ItemArt, kit: &Kit, t: &Track) {
    for &s in &t.boxes {
        let hw = t.frame(s).hw;
        for k in 0..5 {
            let d = (k as f32 - 2.) * (hw * 0.38);
            c.spawn((
                WorldPart,
                ItemBox { s, d, off: 0. },
                art.get("box"),
                MeshMaterial3d(kit.solid.clone()),
                Transform::from_translation(t.point(s, d) + Vec3::Y * (1.25 + t.cruise(s))),
                NotShadowCaster,
                children![(art.get("box.shell"), MeshMaterial3d(art.glass.clone()), NotShadowCaster)],
            ));
        }
    }
}

pub fn spawn_coins(c: &mut Commands, art: &ItemArt, kit: &Kit, t: &Track) {
    for &(s, d, up) in &t.coins {
        c.spawn((
            WorldPart,
            Coin { s, d, off: 0., loose: None },
            art.get("coin"),
            MeshMaterial3d(kit.solid.clone()),
            Transform::from_translation(t.point(s, d) + Vec3::Y * (up + 0.75)),
            NotShadowCaster,
        ));
    }
}

/// Turn the coins, let karts pick them up, and scatter those knocked loose.
#[allow(clippy::too_many_arguments)]
pub fn coins(
    mut c: Commands,
    time: Res<Time>,
    t: Res<Track>,
    art: Res<ItemArt>,
    kit: Res<Kit>,
    race: Res<Race>,
    mut fx: ResMut<Particles>,
    cams: Query<&Transform, With<crate::view::Eye>>,
    mut q: Query<(Entity, &mut Coin, &mut Transform, &mut Visibility), Without<crate::view::Eye>>,
    mut karts: Query<(&mut Kart, Has<Player>)>,
) {
    let (dt, now) = (time.delta_secs(), time.elapsed_secs());
    for (k, _) in &karts {
        for i in 0..k.ev.spill {
            // Out to both sides and forwards, where they can be caught again
            let side = (i as f32 - 1.) * 4.2 + fx.rng.range(-0.8, 0.8);
            let f = heading(k.travel);
            let vel = f * (k.speed * 0.5 + 9.) + f.cross(Vec3::Y) * side + Vec3::Y * fx.rng.range(6., 8.);
            c.spawn((
                RacePart,
                Coin { s: k.s, d: k.lat, off: 0., loose: Some((vel, 0.)) },
                art.get("coin"),
                MeshMaterial3d(kit.solid.clone()),
                Transform::from_translation(k.pos + Vec3::Y * 1.1),
                NotShadowCaster,
            ));
        }
    }
    let eyes = Ears::new(karts.iter().filter(|k| k.1).map(|k| k.0.pos));
    for (e, mut coin, mut tr, mut vis) in &mut q {
        // All back for a new race
        coin.off = if race.clock < 0. { 0. } else { (coin.off - dt).max(0.) };
        let gone = coin.off > 0.;
        if let Some((mut v, mut age)) = coin.loose {
            age += dt;
            v.y -= 24. * dt;
            tr.translation += v * dt;
            let (s, d) = t.locate(tr.translation, coin.s);
            (coin.s, coin.d) = (s, d);
            match t.ground(s, d) {
                Some(g) if tr.translation.y < g + 0.75 => {
                    tr.translation.y = g + 0.75;
                    v = Vec3::new(v.x * 0.55, if v.y < -4. { -v.y * 0.45 } else { 0. }, v.z * 0.55);
                }
                _ => {}
            }
            coin.loose = Some((v, age));
            if age > 7. || tr.translation.y < t.frame(s).pos.y - 12. {
                c.entity(e).try_despawn();
                continue;
            }
            // Blinks before it goes
            put(&mut vis, if age > 5. && (age * 8.).fract() < 0.4 { Visibility::Hidden } else { Visibility::Inherited });
            tr.rotation = Quat::from_rotation_y(now * 6.);
        } else {
            // Nobody wants one across the lens
            let close = cams.iter().any(|c| c.translation.distance_squared(tr.translation) < 20.);
            put(&mut vis, if gone || close { Visibility::Hidden } else { Visibility::Inherited });
            if gone {
                continue;
            }
            if eyes.near(tr.translation) < 140. {
                // A wave runs along each string of them
                tr.rotation = Quat::from_rotation_y(now * 3.4 - coin.s * 0.35);
                tr.scale = Vec3::splat(tr.scale.x.max(0.02).lerp(0.8, (dt * 8.).min(1.)));
            }
        }
        let fresh = coin.loose.is_some_and(|l| l.1 < 0.45);
        for (mut k, _) in &mut karts {
            if fresh || k.spin_t > 0. || k.respawn_t > 0. || k.finish.is_some() || (k.pos + Vec3::Y * 0.7).distance_squared(tr.translation) > 2.6 {
                continue;
            }
            k.collect();
            fx.burst(tr.translation, 9, [4.4, 3., 0.5], 5., 0.13, 0.35);
            if coin.loose.is_some() {
                c.entity(e).try_despawn();
            } else {
                coin.off = 11.;
                tr.scale = Vec3::splat(0.02);
                put(&mut vis, Visibility::Hidden);
            }
            break;
        }
    }
}

/// Tell those whose items landed.
pub fn tally(mut race: ResMut<Race>, mut karts: Query<(&mut Kart, Option<&Player>)>) {
    for (by, on, item) in std::mem::take(&mut race.blows) {
        let Some(victim) = karts.iter().find(|k| k.0.slot == on && by != on).map(|k| k.0.racer) else { continue };
        if let Some((mut k, me)) = karts.iter_mut().find(|k| k.0.slot == by) {
            k.gloat_t = 0.;
            if let Some(p) = me {
                race.me[p.0].strike(victim, item);
            }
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
    let eyes = Ears::new(karts.iter().filter(|k| k.1).map(|k| k.0.pos));
    for (mut b, mut tr, mut vis) in &mut q {
        if b.off > -1. {
            b.off -= dt;
        }
        put(&mut vis, if b.off > 0. { Visibility::Hidden } else { Visibility::Inherited });
        if b.off > 0. {
            continue;
        }
        let base = t.point(b.s, b.d) + Vec3::Y * (1.25 + t.cruise(b.s));
        // Only those near the player are worth spinning
        if eyes.near(base) < 150. {
            tr.rotation = Quat::from_rotation_y(now * 1.6 + b.d);
            tr.scale = Vec3::splat(smooth(0., -0.35, b.off).max(0.01) * 0.92);
            tr.translation = base + Vec3::Y * 0.14 * (now * 2.2 + b.d).sin();
        }
        for (mut k, me) in &mut karts {
            if k.pos.distance_squared(base - Vec3::Y * 0.6) < 2.9 {
                b.off = 3.5;
                fx.burst(base, 16, [0.4, 2., 3.4], 7., 0.22, 0.5);
                if (k.item.is_none() || k.spare.is_none()) && k.roulette <= 0. {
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
#[allow(clippy::too_many_arguments)]
pub fn fire(
    mut c: Commands,
    time: Res<Time>,
    t: Res<Track>,
    art: Res<ItemArt>,
    kit: Res<Kit>,
    mut race: ResMut<Race>,
    mut fx: ResMut<Particles>,
    mut sfx: ResMut<SfxQueue>,
    mut karts: Query<(&mut Kart, Has<Player>)>,
) {
    let dt = time.delta_secs();
    let field = karts.iter().count();
    // slot, rank, place on the road
    let order: Vec<(usize, usize, f32)> = karts.iter().map(|(k, _)| (k.slot, k.rank, k.progress)).collect();
    let ahead = |rank: usize, by: usize| order.iter().find(|o| o.1 + by == rank).copied();
    let ears = Ears::new(karts.iter().filter(|k| k.1).map(|k| k.0.pos));
    let mut pulses: Vec<(usize, Vec3, usize)> = vec![];
    let mut thieves: Vec<usize> = vec![];
    for (mut k, me) in &mut karts {
        if k.roulette > 0. {
            k.roulette -= dt;
            if k.roulette <= 0. {
                let it = roll(k.rank, field, race.rng.f());
                if k.item.is_none() {
                    k.item = Some(it);
                    k.item_n = it.uses();
                } else {
                    k.spare = Some(it);
                }
                if me {
                    sfx.play(Sfx::Ready, 0.7);
                }
            }
        }
        let able = race.clock > 0. && k.spin_t <= 0. && k.respawn_t <= 0.;
        // Empty-handed, the button flings an orbiting blade instead
        if able && k.item.is_none() && k.blades > 0 && k.input.item {
            k.blades -= 1;
            k.throw_t = 0.;
            let dir = heading(k.yaw) * Disc.throw_dir(&k.input);
            let p = k.pos + dir * 2.2;
            let (s, d) = t.locate(p, k.s);
            c.spawn((
                RacePart,
                Shot { kind: Disc, owner: k.slot, target: None, s, d, vel: dir * (k.speed.max(0.) * 0.3 + 42.), life: 7., age: 0. },
                art.get("disc"),
                MeshMaterial3d(kit.solid.clone()),
                Transform::from_translation(p + Vec3::Y * 0.6),
            ));
            sfx.play(Sfx::Shoot, ears.volume(k.pos));
            continue;
        }
        let Some(it) = k.item.filter(|_| able) else {
            k.trail = false;
            continue;
        };
        // Things that can be trailed come out on the press and go on the release
        if k.trail && it.trails() {
            if k.input.item_held {
                continue;
            }
        } else if !k.input.item {
            k.trail = false;
            continue;
        } else if it.trails() {
            k.trail = true;
            k.throw_t = 0.;
            let mesh = ["goo", "decoy", "disc", "seeker"][match it { Goo => 0, Decoy => 1, Disc => 2, _ => 3 }];
            c.spawn((RacePart, Held { slot: k.slot, kind: it }, art.get(mesh), MeshMaterial3d(kit.solid.clone()), Transform::from_translation(k.guard_point()).with_scale(Vec3::splat(0.05))));
            continue;
        }
        // Nobody in range: keep the hook rather than waste it
        let prey = ahead(k.rank, 1).filter(|o| o.2 - k.progress < 75.);
        if it == Hook && prey.is_none() {
            continue;
        }
        k.take_item();
        let vol = ears.volume(k.pos);
        let f = heading(k.yaw);
        let slot = k.slot;
        k.throw_t = 0.;
        let shot = |kind, target, s, d, vel, life| Shot { kind, owner: slot, target, s, d, vel, life, age: 0. };
        match it {
            Turbo | TripleTurbo => {
                k.boost(1.3);
                k.throw_t = 9.;
            }
            Shield => {
                k.shield_t = 9.;
                sfx.play(Sfx::Shield, vol);
            }
            Overdrive => {
                k.over_t = 6.5;
                k.ev.boost = true;
                sfx.play(Sfx::Overdrive, vol);
            }
            Phantom => {
                k.ghost_t = 6.;
                k.safe_t = 0.;
                thieves.push(slot);
                sfx.play(Sfx::Phantom, vol);
            }
            Coins => {
                for _ in 0..3 {
                    k.collect();
                }
                fx.burst(k.pos + Vec3::Y * 1.3, 26, [4.4, 3., 0.5], 7., 0.16, 0.5);
            }
            Pulse => {
                pulses.push((k.rank, k.pos, slot));
                sfx.play(Sfx::Pulse, 0.8);
            }
            Blades => {
                k.blades_t = 12.;
                k.blades = 3;
                for i in 0..3 {
                    c.spawn((RacePart, Tether { slot, blade: Some(i) }, art.get("disc"), MeshMaterial3d(kit.solid.clone()), Transform::from_translation(k.pos)));
                }
                sfx.play(Sfx::Shield, vol);
            }
            Hook => {
                k.tow = prey.map(|p| p.0);
                k.tow_t = 3.2;
                c.spawn((RacePart, Tether { slot, blade: None }, art.get("hook"), MeshMaterial3d(kit.solid.clone()), Transform::from_translation(k.pos)));
                sfx.play(Sfx::Shoot, vol);
            }
            // Lobbed ahead, to land and lie in wait
            Goo | Decoy if it.throw_dir(&k.input) > 0. => {
                let p = k.pos + f * 1.4 + Vec3::Y * 1.3;
                c.spawn((
                    RacePart,
                    Shot { kind: it, owner: slot, target: None, s: k.s, d: k.lat, vel: heading(k.travel) * (k.speed.max(0.) + 17.) + Vec3::Y * (8.5 + k.vy.clamp(-4., 4.)), life: 4., age: 0. },
                    art.get(if it == Goo { "goo" } else { "decoy" }),
                    MeshMaterial3d(kit.solid.clone()),
                    Transform::from_translation(p).with_scale(Vec3::splat(0.6)),
                    NotShadowCaster,
                ));
                sfx.play(Sfx::Shoot, vol * 0.8);
            }
            Goo | Decoy => {
                let (s, d) = t.locate(k.pos - f * 2.6, k.s);
                let up = Quat::from_rotation_arc(Vec3::Y, t.normal(s, d));
                c.spawn((
                    RacePart,
                    Trap { s, d, kind: it, owner: slot, age: 0. },
                    art.get(if it == Goo { "goo" } else { "decoy" }),
                    MeshMaterial3d(kit.solid.clone()),
                    // Dropped in flight, it hangs where it was let go
                    Transform::from_translation(if k.glide { k.guard_point() } else { t.point(s, d) + Vec3::Y * if it == Goo { 0. } else { 1.25 } }).with_rotation(up),
                    NotShadowCaster,
                ));
                sfx.play(Sfx::Splat, vol);
            }
            Disc | Seeker | Twister => {
                let dir = if it == Disc { f * it.throw_dir(&k.input) } else { f };
                let p = k.pos + dir * 2.2;
                let (s, d) = t.locate(p, k.s);
                let target = ahead(k.rank, 1).filter(|_| it == Seeker).map(|o| o.0);
                let (mesh, life) = match it {
                    Disc => ("disc", 7.),
                    Seeker => ("seeker", 7.),
                    _ => ("twister", 9.),
                };
                c.spawn((
                    RacePart,
                    shot(it, target, s, d, dir * (k.speed.max(0.) * 0.3 + 42.), life),
                    art.get(mesh),
                    MeshMaterial3d(if it == Twister { kit.leafy.clone() } else { kit.solid.clone() }),
                    Transform::from_translation(p + Vec3::Y * 0.6),
                ));
                sfx.play(if it == Twister { Sfx::Wind } else { Sfx::Shoot }, vol);
            }
            Swarm => {
                for i in 0..3 {
                    let side = i as f32 - 1.;
                    let p = k.pos + f * 1.8 + f.cross(Vec3::Y) * side * 1.2;
                    let (s, d) = t.locate(p, k.s);
                    let target = ahead(k.rank, i + 1).map(|o| o.0);
                    c.spawn((
                        RacePart,
                        shot(Swarm, target, s, d, f * 40., 6. + i as f32 * 0.3),
                        art.get("firefly"),
                        MeshMaterial3d(kit.solid.clone()),
                        Transform::from_translation(p + Vec3::Y * 1.2),
                        NotShadowCaster,
                    ));
                }
                sfx.play(Sfx::Swarm, vol);
            }
        }
    }
    for slot in thieves {
        let mut full: Vec<usize> = karts.iter().filter(|(k, _)| k.item.is_some() && k.slot != slot).map(|(k, _)| k.slot).collect();
        if full.is_empty() {
            continue;
        }
        let victim = full.swap_remove(race.rng.index(full.len()));
        let mut loot = None;
        for (mut k, _) in &mut karts {
            if k.slot == victim {
                k.trail = false;
                loot = k.item.take();
                k.item = k.spare.take();
                k.item_n = k.item.map_or(0, Item::uses);
                fx.ring(k.pos + Vec3::Y * 0.7, [1.6, 1., 3.4]);
            }
        }
        for (mut k, _) in &mut karts {
            if k.slot == slot {
                if k.item.is_none() {
                    k.item = loot;
                    k.item_n = loot.map_or(0, Item::uses);
                } else {
                    k.spare = loot;
                }
            }
        }
    }
    for (rank, from, by) in pulses {
        fx.ring(from + Vec3::Y, [2.2, 0.7, 5.]);
        for (mut k, _) in &mut karts {
            if k.rank < rank && k.over_t <= 0. && k.ghost_t <= 0. && k.respawn_t <= 0. {
                if k.shield_t > 0. {
                    k.shield_t = 0.;
                    k.ev.shield_pop = true;
                } else {
                    race.blows.push((by, k.slot, Pulse));
                    k.slow_t = 3.6;
                    k.spoil();
                    k.boost_t = 0.;
                    k.tow = None;
                    fx.ring(k.pos + Vec3::Y * 0.6, [2.2, 0.7, 5.]);
                }
            }
        }
    }
}

#[allow(clippy::too_many_arguments)]
pub fn shots(
    mut c: Commands,
    time: Res<Time>,
    t: Res<Track>,
    mut race: ResMut<Race>,
    mut fx: ResMut<Particles>,
    mut sfx: ResMut<SfxQueue>,
    mut q: Query<(Entity, &mut Shot, &mut Transform), (Without<Trap>, Without<Tether>, Without<Held>)>,
    mut traps: Query<(Entity, &mut Trap, &mut Transform), (Without<Tether>, Without<Held>)>,
    mut tethers: Query<(Entity, &Tether, &mut Transform), Without<Held>>,
    mut held: Query<(Entity, &Held, &mut Transform)>,
    mut karts: Query<(&mut Kart, Option<&Player>)>,
) {
    // Faster classes throw faster too, or shots would never catch anyone
    let rush = karts.iter().next().map_or(1., |k| k.0.rush);
    let (dt, now) = (time.delta_secs() * rush, time.elapsed_secs());
    let mut menace = [None::<f32>; FIELD];
    let people: Vec<(usize, usize, Vec3)> = karts.iter().filter_map(|k| Some((k.1?.0, k.0.slot, k.0.pos))).collect();
    let ears = Ears::new(people.iter().map(|p| p.2));
    let place: HashMap<usize, (f32, Vec3)> = karts.iter().map(|(k, _)| (k.slot, (k.s, k.pos))).collect();
    let mut threats = [None::<(Item, f32)>; MAX_PLAYERS];

    for (e, mut s, mut tr) in &mut q {
        s.life -= dt;
        s.age += dt;
        let old = tr.translation;
        let mut p = old;
        let (mut dead, mut blocked) = (s.life <= 0., false);
        match s.kind {
            Seeker | Swarm => {
                // Follow the road, then dive at the target when close
                let v = if s.kind == Seeker { 47. } else { 44. };
                let goal = s.target.and_then(|g| place.get(&g).copied());
                let wob = if s.kind == Swarm { Vec3::new((s.age * 9.).sin(), (s.age * 13.).cos() * 0.6, (s.age * 7. + s.life).sin()) * 2.6 } else { Vec3::ZERO };
                if let Some(g) = goal.filter(|g| (0. ..18.).contains(&t.delta(s.s, g.0))) {
                    p += ((g.1 + Vec3::Y * 0.5 - p).normalize_or(Vec3::Y) * v + wob) * dt;
                } else {
                    let ns = s.s + v * dt;
                    let f = t.frame(ns + 8.);
                    let nd = damp(s.d, f.line * 0.8, 3., dt);
                    p = t.point(ns, nd) + Vec3::Y * (0.8 + t.cruise(ns)) + wob * 0.12;
                }
                let vel = (p - old) / dt.max(1e-4);
                if vel.length() > 1. {
                    tr.look_to(vel, Vec3::Y);
                    if s.kind == Seeker {
                        tr.rotate_local_z(s.age * 9.);
                    }
                }
                fx.trail(old, if s.kind == Seeker { [3., 0.4, 2.2] } else { [2.6, 2.4, 0.4] }, if s.kind == Seeker { 0.26 } else { 0.15 }, 0.35);
            }
            Twister => {
                let ns = s.s + 25. * dt;
                let f = t.frame(ns);
                s.d = (f.line * 0.6 + (s.age * 2.1).sin() * f.hw * 0.62).clamp(-f.hw, f.hw);
                p = t.point(ns, s.d) + Vec3::Y * t.cruise(ns);
                tr.rotation = Quat::from_rotation_y(-s.age * 11.);
                tr.scale = Vec3::splat(1.55 * smooth(0., 0.6, s.age) * smooth(0., 0.6, s.life)).max(Vec3::splat(0.02));
                let j = fx.rng.dir();
                fx.smoke(p + j.with_y(0.1) * 1.2, j.cross(Vec3::Y) * 5. + Vec3::Y * 3., [0.6, 0.62, 0.66], 0.25, 0.5, 0.6);
            }
            Goo | Decoy => {
                s.vel.y -= 24. * dt;
                p += s.vel * dt;
                // Keep it on the road, so that it lands where it can be hit
                let lim = t.frame(s.s).hw - 0.8;
                if s.d.abs() > lim {
                    p -= t.frame(s.s).right * (s.d - s.d.signum() * lim);
                }
                tr.rotation = Quat::from_rotation_y(s.age * 9.) * Quat::from_rotation_x((s.age * 7.).sin() * 0.5);
                tr.scale = Vec3::splat(mix(0.6, 1., smooth(0., 0.5, s.age)));
                fx.trail(old, if s.kind == Goo { [0.3, 1.5, 0.15] } else { [2.6, 0.7, 0.3] }, 0.16, 0.3);
            }
            _ => {
                p += s.vel * dt;
                tr.rotation = Quat::from_rotation_y(s.age * 22.);
                fx.trail(old, [0.3, 1.8, 3.], 0.22, 0.25);
            }
        }
        (s.s, s.d) = t.locate(p, s.s);
        if matches!(s.kind, Goo | Decoy) && s.vel.y < 0. && t.ground(s.s, s.d).is_some_and(|g| p.y < g + 0.15) {
            let up = if s.kind == Goo { 0. } else { 1.25 };
            tr.translation = t.point(s.s, s.d) + Vec3::Y * up;
            tr.rotation = Quat::from_rotation_arc(Vec3::Y, t.normal(s.s, s.d));
            tr.scale = Vec3::ONE;
            fx.burst(tr.translation + Vec3::Y * 0.2, 16, if s.kind == Goo { [0.35, 1.3, 0.15] } else { [4., 0.6, 1.2] }, 5., 0.22, 0.45);
            sfx.play(Sfx::Splat, ears.volume(p));
            c.entity(e).remove::<Shot>().insert(Trap { s: s.s, d: s.d, kind: s.kind, owner: s.owner, age: 0.3 });
            continue;
        }
        if s.kind == Disc {
            let f = t.frame(s.s);
            let lim = f.hw + t.shoulder - 0.5;
            if s.d.abs() > lim && f.rail && t.flight(s.s).is_none() {
                let side = s.d.signum();
                let into = s.vel.dot(f.right) * side;
                if into > 0. {
                    s.vel -= f.right * side * into * 2.;
                    p -= f.right * (s.d - side * lim);
                    fx.burst(p, 8, [0.5, 2.4, 4.], 5., 0.14, 0.35);
                    sfx.play(Sfx::Clink, ears.volume(p) * 0.6);
                }
            }
            match t.ground(s.s, s.d) {
                Some(g) => p.y = damp(p.y, g + 0.6, 14., dt),
                None => match t.flight(s.s) {
                    Some(_) => p.y = damp(p.y, f.pos.y + t.cruise(s.s) + 0.6, 1.2, dt),
                    None => p.y -= 6. * dt,
                },
            }
            dead |= p.y < f.pos.y - 6. || t.blocks.iter().any(|b| t.point(b.0, b.1).with_y(p.y).distance_squared(p) < BLOCK_R * BLOCK_R);
        }
        tr.translation = p;
        // Tell players what is coming
        for &(p1, mine, at) in &people {
            let threat = &mut threats[p1];
            if s.owner != mine && (s.target == Some(mine) || s.kind == Disc) {
                let gap = place.get(&mine).map_or(999., |m| t.delta(s.s, m.0));
                let coming = s.kind != Disc || s.vel.dot(at - p) > 0.;
                if coming && (0. ..if s.kind == Disc { 26. } else { 60. }).contains(&gap) && threat.is_none_or(|t| gap < t.1) {
                    *threat = Some((s.kind, gap));
                }
            }
        }
        // Computer drivers look over their shoulders as well
        for (slot, (ps, pp)) in &place {
            if *slot != s.owner && (s.target == Some(*slot) || (s.kind == Disc && s.vel.dot(*pp - p) > 0.)) {
                let gap = t.delta(s.s, *ps);
                if (0. ..45.).contains(&gap) && menace[*slot].is_none_or(|m| gap < m) {
                    menace[*slot] = Some(gap);
                }
            }
        }
        for (mut k, _) in &mut karts {
            if (k.slot == s.owner && (s.age < 0.5 || s.kind != Disc)) || dead || k.respawn_t > 0. {
                continue;
            }
            let near = (k.pos + Vec3::Y * 0.5).distance_squared(p);
            if s.kind == Twister {
                if near < 5. && k.hit() {
                    race.blows.push((s.owner, k.slot, Twister));
                    k.vy = if k.glide { 4. } else { 11. };
                    k.grounded = false;
                    k.pos.y += 0.35;
                }
            } else if k.blades > 0 && near < 7. {
                k.blades -= 1;
                dead = true;
            } else if k.slot != s.owner && k.guard(p) {
                (dead, blocked) = (true, true);
            } else if near < 2.4 && k.ghost_t <= 0. {
                if k.hit() {
                    race.blows.push((s.owner, k.slot, s.kind));
                }
                if s.kind == Swarm {
                    k.spin_t = k.spin_t.min(0.7);
                }
                dead = true;
            }
        }
        for (ge, g, gt) in &traps {
            if !dead && s.kind != Twister && g.age > 0.3 && gt.translation.distance_squared(p) < 1.7 {
                c.entity(ge).try_despawn();
                dead = true;
            }
        }
        if dead {
            if s.kind != Twister && !blocked {
                fx.explode(p);
                sfx.play(Sfx::Boom, ears.volume(p));
            }
            c.entity(e).despawn();
        }
    }
    for (m, t) in race.me.iter_mut().zip(threats) {
        if m.threat.is_none() && t.is_some() {
            sfx.play(Sfx::Warn, 0.7);
        }
        m.threat = t;
    }
    for (mut k, _) in &mut karts {
        k.menace = menace[k.slot];
    }

    for (e, mut g, mut tr) in &mut traps {
        g.age += dt;
        tr.scale = Vec3::splat(smooth(0., 0.25, g.age).max(0.05)) * (1. + 0.03 * (g.age * 5.).sin());
        if g.kind == Decoy {
            tr.rotation = Quat::from_rotation_y(now * 1.6 + g.d);
        }
        for (mut k, _) in &mut karts {
            let d = k.pos.with_y(tr.translation.y).distance_squared(tr.translation);
            if (k.slot == g.owner && g.age < 0.8) || (k.pos.y - tr.translation.y).abs() > 1.6 || k.respawn_t > 0. || k.ghost_t > 0. || d > 2.6 {
                continue;
            }
            if k.hit() {
                race.blows.push((g.owner, k.slot, g.kind));
            }
            let (c0, s0) = if g.kind == Goo { ([0.35, 1.3, 0.15], Sfx::Splat) } else { ([4., 0.6, 1.2], Sfx::Boom) };
            fx.burst(tr.translation + Vec3::Y * 0.3, 26, c0, 7., 0.3, 0.6);
            sfx.play(s0, ears.volume(k.pos));
            c.entity(e).try_despawn();
            break;
        }
        if g.age > 60. {
            c.entity(e).try_despawn();
        }
    }

    // Trailed items swing out behind, and spin anyone who drives into them
    for (e, h, mut tr) in &mut held {
        let Some((k, _)) = karts.iter().find(|k| k.0.slot == h.slot && k.0.trail && k.0.item == Some(h.kind)) else {
            c.entity(e).try_despawn();
            continue;
        };
        let (goal, yaw) = (k.guard_point() + Vec3::Y * if h.kind == Decoy { 0.35 } else if h.kind == Goo { -0.25 } else { 0.05 }, k.yaw);
        // Lag a touch sideways, so it feels towed
        let lag = 1. - (-26. * dt).exp();
        let gap = goal - tr.translation;
        tr.translation = if gap.length() > 3. { goal } else { goal - gap.clamp_length_max(0.45) * (1. - lag) };
        tr.rotation = Quat::from_rotation_y(if h.kind == Seeker { yaw } else { now * if h.kind == Disc { 16. } else { 1.8 } });
        tr.scale = tr.scale.lerp(Vec3::splat(match h.kind { Decoy => 0.62, Goo => 0.6, _ => 0.95 }), 1. - (-14. * dt).exp());
        let at = tr.translation;
        let mut spent = false;
        for (mut o, _) in &mut karts {
            if o.slot != h.slot && o.pos.distance_squared(at - Vec3::Y * 0.45) < 1.7 && o.hit() {
                race.blows.push((h.slot, o.slot, h.kind));
                spent = true;
            }
        }
        if spent && let Some((mut k, _)) = karts.iter_mut().find(|k| k.0.slot == h.slot) {
            k.take_item();
            fx.explode(at);
            sfx.play(Sfx::Boom, ears.volume(at));
        }
    }

    // Orbiting blades and grapple lines
    for (e, th, mut tr) in &mut tethers {
        let Some((k, _)) = karts.iter().find(|k| k.0.slot == th.slot) else { continue };
        let from = k.pos + Vec3::Y * 0.6;
        if let Some(i) = th.blade {
            if i >= k.blades {
                fx.burst(tr.translation, 10, [0.5, 2.4, 4.], 5., 0.14, 0.35);
                c.entity(e).try_despawn();
                continue;
            }
            let a = now * 5.2 + i as f32 * 2.094;
            tr.translation = from + Vec3::new(a.cos(), 0., a.sin()) * 2.05;
            tr.rotation = Quat::from_rotation_y(now * 20.);
            let (at, slot) = (tr.translation, th.slot);
            let mut spent = false;
            for (mut o, _) in &mut karts {
                if o.slot != slot && o.pos.distance_squared(at) < 2.2 && o.hit() {
                    race.blows.push((slot, o.slot, Blades));
                    spent = true;
                }
            }
            if spent && let Some((mut k, _)) = karts.iter_mut().find(|k| k.0.slot == slot) {
                k.blades = k.blades.saturating_sub(1);
            }
        } else {
            let Some(goal) = k.tow.and_then(|g| place.get(&g)) else {
                c.entity(e).try_despawn();
                continue;
            };
            let to = goal.1 + Vec3::Y * 0.6;
            let u = smooth(0., 0.25, k.throw_t);
            tr.translation = from.lerp(to, u);
            tr.look_to(to - from, Vec3::Y);
            for j in 0..12 {
                fx.trail(from.lerp(tr.translation, j as f32 / 12.), [2.6, 1.6, 0.4], 0.09, dt * 2.);
            }
        }
    }
    let mut dragged = vec![];
    for (mut k, _) in &mut karts {
        let Some(g) = k.tow else { continue };
        let Some(goal) = place.get(&g) else { continue };
        let gap = t.delta(k.s, goal.0);
        if k.tow_t <= 0. || gap < 4.5 {
            k.tow = None;
            if gap < 30. {
                k.boost(0.9);
                dragged.push(g);
                race.blows.push((k.slot, g, Hook));
            }
        } else if gap < 40. {
            // Drift across towards the target's line
            let r = t.frame(k.s).right;
            let side = (goal.1 - k.pos).dot(r).clamp(-3., 3.);
            k.pos += r * side * dt * 1.2;
        }
    }
    for (mut k, _) in &mut karts {
        if dragged.contains(&k.slot) && k.ghost_t <= 0. && k.over_t <= 0. {
            k.slow_t = k.slow_t.max(1.);
        }
    }

    // Rolling hazards
    for i in 0..t.movers.len() {
        let (s, d) = t.mover(i, race.clock);
        let p = t.point(s, d) + Vec3::Y * MOVER_R;
        for (mut k, _) in &mut karts {
            if (k.pos + Vec3::Y * 0.6).distance_squared(p) < (MOVER_R + 0.8).powi(2) && k.respawn_t <= 0. && k.ghost_t <= 0. {
                let away = (k.pos - p).with_y(0.).normalize_or(Vec3::X);
                if k.hit() {
                    k.knock += away * 9.;
                    fx.burst(p, 18, [2., 1.8, 1.4], 7., 0.2, 0.5);
                    sfx.play(Sfx::Boom, ears.volume(p) * 0.7);
                }
            }
        }
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    #[test]
    fn odds_favour_the_back() {
        let mut r = Rng::new(3);
        let mut n = [[0; 2]; 15];
        for _ in 0..40_000 {
            let f = r.f();
            n[roll(1, 8, f) as usize][0] += 1;
            n[roll(8, 8, f) as usize][1] += 1;
        }
        let of = |i: Item| n[i as usize];
        assert!(of(Overdrive)[0] == 0 && of(Overdrive)[1] > 3000, "Overdrive only for the back");
        assert!(of(Goo)[0] > 6000 && of(Goo)[1] == 0, "Goo is a leader's item");
        assert!(of(Swarm)[0] == 0 && of(Decoy)[1] == 0 && of(Coins)[1] == 0);
        assert!(Item::ALL.iter().enumerate().all(|(i, x)| *x as usize == i));
    }

    #[test]
    fn throws_go_where_they_are_aimed() {
        let i = |aim, look_back| Input { aim, look_back, ..default() };
        assert!(Disc.throw_dir(&i(0, false)) > 0. && Disc.throw_dir(&i(-1, false)) < 0. && Disc.throw_dir(&i(0, true)) < 0.);
        assert!(Goo.throw_dir(&i(0, false)) < 0. && Goo.throw_dir(&i(1, false)) > 0. && Goo.throw_dir(&i(0, true)) > 0.);
        assert!(Disc.throw_dir(&i(1, true)) > 0., "the stick has the last word");
    }

    #[test]
    fn trailed_items_block_from_behind_only() {
        let t = Track::new(0);
        let kart = || {
            let mut k = Kart::new(0, crate::racers::RACERS[0].build, &t, 0);
            (k.item, k.item_n, k.spare, k.trail) = (Some(Goo), 1, Some(TripleTurbo), true);
            k
        };
        let f = heading(kart().yaw);
        let mut k = kart();
        let up = Vec3::Y * 0.5;
        assert!(!k.guard(k.pos + f * 1.5 + up), "the front is open");
        assert!(!k.guard(k.pos - f * 6. + up), "not there yet");
        assert!(k.guard(k.pos - f * 2.2 + up) && k.ev.block);
        assert!(k.item == Some(TripleTurbo) && k.item_n == 3 && !k.trail, "the spare moves up");
        assert!(!k.guard(k.pos - f * 2.2 + up), "one item, one block");
        let mut k = kart();
        assert!(k.hit() && !k.trail && k.item == Some(Goo), "a hit from the side loses the grip, not the item");
    }
}
