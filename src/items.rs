//! Pick-ups, projectiles and traps.
use crate::{audio::*, battle::{self, Battle}, blast::*, fx::*, kart::*, materials::*, models::Pack, race::*, track::*, util::*, world::WorldPart};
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
    Comet,
    Bass,
}
use Item::*;

impl Item {
    pub const ALL: [Item; 17] =
        [Turbo, TripleTurbo, Disc, Seeker, Goo, Shield, Pulse, Overdrive, Blades, Hook, Decoy, Phantom, Swarm, Twister, Coins, Comet, Bass];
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
    let front = [14., 0., 18., 3., 22., 18., 0., 0., 9., 0., 16., 0., 0., 0., 12., 0., 12.];
    let mid = [14., 12., 13., 15., 6., 8., 4., 1., 9., 9., 5., 5., 5., 7., 5., 3., 7.];
    let back = [5., 24., 1., 9., 0., 2., 12., 16., 3., 8., 0., 9., 12., 7., 0., 10., 3.];
    let mut w: [f32; Item::ALL.len()] =
        std::array::from_fn(|i| if t < 0.5 { mix(front[i], mid[i], t * 2.) } else { mix(mid[i], back[i], t * 2. - 1.) });
    if rank <= field / 2 || rank == 1 { w[Comet as usize] = 0.; }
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
    /// Height above the road, or above the lowest floor.
    pub up: f32,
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
    /// The way to the target through an arena, and when to look again.
    way: (Vec<Vec3>, f32),
    /// Whoever it is after has been warned.
    marked: bool,
}
#[derive(Component)]
pub struct Trap {
    pub s: f32,
    pub d: f32,
    kind: Item,
    owner: usize,
    age: f32,
    /// Since it was last shaken.
    jolt: f32,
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
    /// One of each look that a track may not have in sight, to be drawn before it is needed.
    pub fn warm(&self, c: &mut Commands, kit: &Kit) -> [Entity; 2] {
        [("comet.body", &kit.solid), ("twister", &kit.gust)].map(|(n, m)| c.spawn((self.get(n), MeshMaterial3d(m.clone()))).id())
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
    for (i, &(s, d)) in t.boxes.iter().enumerate() {
        let up = t.arena.as_ref().map_or_else(|| t.cruise(s), |a| a.def.boxes[i].1);
        c.spawn((
            WorldPart,
            ItemBox { s, d, up, off: 0. },
            art.get("box"),
            MeshMaterial3d(kit.solid.clone()),
            Transform::from_translation(t.point(s, d) + Vec3::Y * (1.25 + up)),
            NotShadowCaster,
            children![(art.get("box.shell"), MeshMaterial3d(art.glass.clone()), NotShadowCaster)],
        ));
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
    mut karts: Query<(&mut Kart, Has<Player>), Without<crate::trial::Shade>>,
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
    trial: Res<crate::trial::Trial>,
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
        // None in a time trial
        if trial.on {
            b.off = 1.;
        }
        if b.off > -1. {
            b.off -= dt;
        }
        put(&mut vis, if b.off > 0. { Visibility::Hidden } else { Visibility::Inherited });
        if b.off > 0. {
            continue;
        }
        let base = t.point(b.s, b.d) + Vec3::Y * (1.25 + b.up);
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
    (comets, battle): (Query<&Hunter>, Res<Battle>),
    mut blasts: Blasts,
    mut karts: Query<(&mut Kart, Has<Player>)>,
) {
    let dt = time.delta_secs();
    let field = karts.iter().count();
    race.comet_cooldown = (race.comet_cooldown - dt).max(0.);
    let mut airborne = !comets.is_empty();
    // slot, rank, place on the road
    let order: Vec<(usize, usize, f32)> = karts.iter().map(|(k, _)| (k.slot, k.rank, k.progress)).collect();
    let ahead = |rank: usize, by: usize| order.iter().find(|o| o.1 + by == rank).copied();
    let ears = Ears::new(karts.iter().filter(|k| k.1).map(|k| k.0.pos));
    let mut pulses: Vec<(usize, Vec3, usize)> = vec![];
    let mut thieves: Vec<usize> = vec![];
    // In an arena there is no order on the road, so throws go by who can be seen
    let foes: Vec<battle::Foe> = if t.arena.is_some() { karts.iter().map(|(k, _)| battle::Foe::of(k, &battle.sides[k.slot])).collect() } else { vec![] };
    let fling = if t.arena.is_some() { 33. } else { 42. };
    for (mut k, me) in &mut karts {
        if k.roulette > 0. {
            k.roulette -= dt;
            if k.roulette <= 0. {
                let mut it = if t.arena.is_some() { battle::roll(k.rank, field, race.rng.f()) } else { roll(k.rank, field, race.rng.f()) };
                if it == Comet {
                    if race.comet_cooldown > 0. || airborne {
                        it = TripleTurbo;
                    } else {
                        race.comet_cooldown = 18.;
                    }
                }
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
                Shot { kind: Disc, owner: k.slot, target: None, s, d, vel: dir * (k.speed.max(0.) * 0.3 + fling), life: 7., age: 0., way: default(), marked: false },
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
        let prey = match &t.arena {
            Some(a) => battle::mark(a, &k, &foes, 45., 0.75).map(|o| (o.slot, 0, 0.)),
            None => ahead(k.rank, 1).filter(|o| o.2 - k.progress < 75.),
        };
        if it == Hook && prey.is_none() {
            continue;
        }
        if it == Comet && (airborne || k.rank == 1 || k.finish.is_some()) {
            continue;
        }
        k.take_item();
        let vol = ears.volume(k.pos);
        let f = heading(k.yaw);
        let slot = k.slot;
        k.throw_t = 0.;
        let shot = |kind, target, s, d, vel, life| Shot { kind, owner: slot, target, s, d, vel, life, age: 0., way: default(), marked: false };
        match it {
            Comet => {
                airborne = true;
                c.spawn((
                    RacePart, Hunter { owner: slot, progress: k.progress, lock: None, from: k.pos + Vec3::Y * 1.8, age: 0., open: 0. },
                    art.get("comet.body"), MeshMaterial3d(kit.solid.clone()),
                    Transform::from_translation(k.pos + Vec3::Y * 1.8).with_scale(Vec3::splat(0.05)),
                    children![
                        (Wing(-1.), art.get("comet.left"), MeshMaterial3d(kit.solid.clone()), Transform::from_translation(SHOULDER * Vec3::new(-1., 1., 1.))),
                        (Wing(1.), art.get("comet.right"), MeshMaterial3d(kit.solid.clone()), Transform::from_translation(SHOULDER)),
                    ],
                ));
                blasts.add(Blast { shape: Shape::Ring, hold: Hold::On(slot), size: (0.6, 4.5), grow: 0.35, life: 0.4, age: 0., col: VIOLET, hot: GOLD });
                sfx.play(Sfx::Shoot, vol);
                fx.burst(k.pos + Vec3::Y * 1.7, 18, ION, 6., 0.2, 0.32);
            }
            Bass => {
                c.spawn((RacePart, Wave { owner: slot, age: 0., hit: [false; FIELD] },
                    art.get("bass"), MeshMaterial3d(kit.solid.clone()), Transform::from_translation(k.pos)));
                sfx.play(Sfx::Bass, vol);
                // Three beats of the horn. The first is the one that counts, and reaches as far as it looks
                for i in 0..3 {
                    let beat = Blast { shape: Shape::Wall, hold: Hold::On(slot), size: (3., 10.), grow: 0.26, life: 0.46, age: -BEAT * i as f32, col: if i % 2 == 0 { ION } else { GOLD }, hot: [5., 5., 4.4] };
                    blasts.add(beat);
                    blasts.add(Blast { shape: Shape::Ring, size: (2., 10.4), ..beat });
                }
                blasts.add(Blast { shape: Shape::Dome, hold: Hold::On(slot), size: (1.5, 9.4), grow: 0.26, life: 0.4, age: 0., col: ION, hot: [3., 5., 5.] });
                fx.kick_up(k.pos, 26, 15.);
            }
            Turbo | TripleTurbo => {
                k.boost(1.3);
                k.throw_t = 9.;
            }
            Shield => {
                k.shield_t = 9.;
                blasts.add(Blast { shape: Shape::Dome, hold: Hold::On(slot), size: (0.5, 2.3), grow: 0.2, life: 0.34, age: 0., col: [0.4, 2.2, 3.6], hot: [3., 5., 5.5] });
                sfx.play(Sfx::Shield, vol);
            }
            Overdrive => {
                k.over_t = 5.;
                k.ev.boost = true;
                sfx.play(Sfx::Overdrive, vol);
            }
            Phantom => {
                k.ghost_t = 6.;
                // Drawn in on itself as it fades from sight
                blasts.add(Blast { shape: Shape::Dome, hold: Hold::On(slot), size: (4.2, 1.2), grow: 0.42, life: 0.42, age: 0., col: [0.7, 1.7, 3.], hot: [3., 4., 5.] });
                k.safe_t = 0.;
                thieves.push(slot);
                sfx.play(Sfx::Phantom, vol);
            }
            Coins => {
                for _ in 0..3 {
                    k.collect();
                }
                k.boost(0.7);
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
                k.tow_t = if t.arena.is_some() { 2. } else { 3.2 };
                c.spawn((RacePart, Tether { slot, blade: None }, art.get("hook"), MeshMaterial3d(kit.solid.clone()), Transform::from_translation(k.pos)));
                sfx.play(Sfx::Shoot, vol);
            }
            // Lobbed ahead, to land and lie in wait
            Goo | Decoy if it.throw_dir(&k.input) > 0. => {
                let p = k.pos + f * 1.4 + Vec3::Y * 1.3;
                c.spawn((
                    RacePart,
                    Shot { kind: it, owner: slot, target: None, s: k.s, d: k.lat, vel: heading(k.travel) * (k.speed.max(0.) + 17.) + Vec3::Y * (8.5 + k.vy.clamp(-4., 4.)), life: 4., age: 0., way: default(), marked: false },
                    art.get(if it == Goo { "goo" } else { "decoy" }),
                    MeshMaterial3d(kit.solid.clone()),
                    Transform::from_translation(p).with_scale(Vec3::splat(0.6)),
                    NotShadowCaster,
                ));
                sfx.play(Sfx::Shoot, vol * 0.8);
            }
            Goo | Decoy => {
                let mut p = k.pos - f * 2.6;
                let (s, d) = t.locate(p, k.s);
                let up = Quat::from_rotation_arc(Vec3::Y, t.up(p, s, d));
                p = match &t.arena {
                    Some(a) => {
                        p += a.push(p, 1.2).unwrap_or_default();
                        p.with_y(a.floor(p))
                    }
                    None => t.point(s, d),
                };
                c.spawn((
                    RacePart,
                    Trap { s, d, kind: it, owner: slot, age: 0., jolt: 0. },
                    art.get(if it == Goo { "goo" } else { "decoy" }),
                    MeshMaterial3d(kit.solid.clone()),
                    // Dropped in flight, it hangs where it was let go
                    Transform::from_translation(if k.glide { k.guard_point() } else { p + Vec3::Y * if it == Goo { 0. } else { 1.25 } }).with_rotation(up),
                    NotShadowCaster,
                ));
                sfx.play(Sfx::Splat, vol);
            }
            Disc | Seeker | Twister => {
                let dir = if it == Disc { f * it.throw_dir(&k.input) } else { f };
                let p = k.pos + dir * 2.2;
                let (s, d) = t.locate(p, k.s);
                let target = match &t.arena {
                    // The likeliest in view, or else whoever is nearest
                    Some(a) => battle::mark(a, &k, &foes, 70., -0.2).or_else(|| nearest(&foes, slot, k.pos, 0)).map(|o| o.slot),
                    None => ahead(k.rank, 1).map(|o| o.0),
                }
                .filter(|_| it == Seeker);
                let (mesh, life) = match it {
                    Disc => ("disc", 7.),
                    Seeker => ("seeker", 7.),
                    _ => ("twister", 9.),
                };
                c.spawn((
                    RacePart,
                    shot(it, target, s, d, dir * (k.speed.max(0.) * 0.3 + fling), life),
                    art.get(mesh),
                    MeshMaterial3d(if it == Twister { kit.gust.clone() } else { kit.solid.clone() }),
                    Transform::from_translation(p + Vec3::Y * 0.6),
                ));
                sfx.play(if it == Twister { Sfx::Wind } else { Sfx::Shoot }, vol);
            }
            Swarm => {
                for i in 0..3 {
                    let side = i as f32 - 1.;
                    let p = k.pos + f * 1.8 + f.cross(Vec3::Y) * side * 1.2;
                    let (s, d) = t.locate(p, k.s);
                    let target = if t.arena.is_some() { nearest(&foes, slot, k.pos, i).map(|o| o.slot) } else { ahead(k.rank, i + 1).map(|o| o.0) };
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
        let thief = karts.iter().find(|k| k.0.slot == slot).map_or(Vec3::ZERO, |(k, _)| k.pos + heading(k.travel) * k.speed * 0.5);
        for (mut k, _) in &mut karts {
            if k.slot == victim {
                k.trail = false;
                loot = k.item.take();
                k.item = k.spare.take();
                k.item_n = k.item.map_or(0, Item::uses);
                blasts.add(Blast { shape: Shape::Dome, hold: Hold::On(victim), size: (0.6, 2.4), grow: 0.25, life: 0.4, age: 0., col: [1.6, 1., 3.4], hot: [3., 4., 5.] });
                // Whisked off to whoever took it
                let from = k.pos + Vec3::Y;
                let way = (thief + Vec3::Y - from).clamp_length_max(60.);
                for i in 0..20 {
                    let j = fx.rng.dir();
                    let life = 0.5 + 0.015 * i as f32;
                    fx.add(P { pos: from + j * 0.5, vel: way / 0.5 + j * 1.5, size: 0.16, grow: -0.4, col: [1.5, 1.8, 4., 1.], life, max: life, drag: 0., grav: 0., add: true, streak: 0.02 });
                }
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
        // Out from whoever set it off. In an arena the ring stops where the pulse does
        let open = t.arena.is_some();
        let hold = if open { Hold::At(from) } else { Hold::On(by) };
        let wave = Blast { shape: Shape::Dome, hold, size: (1., if open { PULSE * 0.7 } else { 9. }), grow: 0.4, life: 0.5, age: 0., col: SHOCK, hot: SPARK };
        blasts.add(wave);
        blasts.add(Blast { shape: Shape::Ring, size: (1., PULSE), life: 0.6, ..wave });
        blasts.add(Blast { shape: Shape::Cage, hold: Hold::On(by), size: (0.6, 2.8), grow: 0.25, life: 0.3, ..wave });
        // Then down on everyone it reaches, the nearest first
        let mut strike = |k: &Kart, held: f32| {
            let late = -(k.pos.distance(from) / 260.).min(0.3);
            let bolt = Blast { shape: Shape::Bolt, hold: Hold::On(k.slot), size: (15., 15.), grow: 0.1, life: 0.34, age: late, col: SHOCK, hot: SPARK };
            blasts.add(bolt);
            blasts.add(Blast { shape: Shape::Ring, size: (0.6, 4.6), grow: 0.3, life: 0.36, ..bolt });
            if held > 0. {
                blasts.add(Blast { shape: Shape::Cage, size: (2.2, 1.65), grow: 0.15, life: held, age: 0., ..bolt });
            }
        };
        for (mut k, _) in &mut karts {
            if t.arena.is_some() {
                // Everyone within the ring
                if k.slot != by && k.pos.distance(from) < PULSE && k.hit() {
                    race.blows.push((by, k.slot, Pulse));
                    strike(&k, 1.2);
                }
                continue;
            }
            if k.rank < rank && k.over_t <= 0. && k.ghost_t <= 0. && k.respawn_t <= 0. {
                if k.shield_t > 0. {
                    k.shield_t = 0.;
                    k.ev.shield_pop = true;
                    strike(&k, 0.);
                } else {
                    race.blows.push((by, k.slot, Pulse));
                    k.slow_t = 2.6;
                    k.spoil();
                    k.boost_t = 0.;
                    k.tow = None;
                    strike(&k, 2.6);
                }
            }
        }
    }
}

/// How far a pulse reaches in an arena.
const PULSE: f32 = 20.;
const SHOCK: [f32; 3] = [1.7, 0.6, 5.];
const SPARK: [f32; 3] = [3.4, 4.6, 6.];
/// What a shot leaves behind it, and goes up in.
const fn tint(it: Item) -> [f32; 3] {
    match it {
        Disc => [0.3, 2.2, 3.8],
        Seeker => [4.4, 0.5, 2.6],
        Swarm => [3.8, 3., 0.4],
        Decoy => [4.4, 0.6, 1.],
        Goo => [0.35, 1.5, 0.15],
        _ => [5., 2., 0.4],
    }
}
impl Trap {
    /// Goo lands flat, springs back up and never quite stops wobbling.
    fn jelly(&self, now: f32) -> Vec3 {
        let q = 0.42 * (-self.jolt * 4.2).exp() * (self.jolt * 21.).cos() + 0.035 * (now * 3.3 + self.s).sin();
        Vec3::new(1. + 0.45 * q, 1. - 1.35 * q, 1. + 0.45 * q) * smooth(-0.06, 0.12, self.age)
    }
}
/// The `n`th nearest foe who still has a balloon.
fn nearest(foes: &[battle::Foe], me: usize, p: Vec3, n: usize) -> Option<&battle::Foe> {
    let mut v: Vec<_> = foes.iter().filter(|o| o.slot != me && o.balloons > 0).collect();
    v.sort_by(|a, b| a.pos.distance_squared(p).total_cmp(&b.pos.distance_squared(p)));
    v.get(n).copied()
}

/// Fire and smoke behind a rocket, or a firefly's glimmer, unbroken however fast it goes.
fn plume(fx: &mut Particles, kind: Item, old: Vec3, p: Vec3, tr: &Transform) {
    let c = tint(kind);
    if kind != Seeker {
        fx.trail(old, c.map(|v| v * 0.8), 0.15, 0.35);
        return;
    }
    let tail = tr.rotation * Vec3::Z * 0.55;
    let n = ((p - old).length() / 0.24).ceil().clamp(1., 12.) as i32;
    for i in 0..n {
        let q = old.lerp(p, (i + 1) as f32 / n as f32) + tail;
        fx.trail(q, [2.6, 1.7, 0.8], 0.20, 0.07);
        fx.trail(q, c.map(|v| v * 0.36), 0.26, 0.30);
        if i % 3 == 0 {
            let j = fx.rng.dir() * 0.7;
            fx.smoke(q, j, [0.80, 0.72, 0.80], 0.20, 0.16, 0.6);
        }
    }
}
impl Shot {
    /// A whirlwind spins up with a lurch, and leans about on its foot as it goes.
    fn sway(&self, tr: &mut Transform, size: f32) {
        let a = self.age;
        let lean = Quat::from_rotation_z(0.15 * (a * 2.7).sin() + 0.04 * (a * 9.1).sin()) * Quat::from_rotation_x(0.13 * (a * 3.4 + 1.).cos());
        tr.rotation = lean * Quat::from_rotation_y(-a * 13.);
        let up = smooth(0., 0.45, a) * smooth(0., 0.6, self.life) * (1. + 0.3 * (-a * 3.2).exp() * (a * 15.).sin());
        // Thin as it rises out of the ground, and always squeezing in and out
        let wide = up * (0.7 + 0.3 * smooth(0.1, 0.6, a)) * (1. + 0.07 * (a * 8.3).sin());
        tr.scale = (Vec3::new(wide, up * (1. - 0.06 * (a * 8.3).sin()), wide) * size).max(Vec3::splat(0.02));
    }
    /// One step through an arena. Returns where it is now, and whether it struck a wall.
    fn roam(&mut self, a: &crate::arena::Arena, goal: Option<Vec3>, p: Vec3, dt: f32) -> (Vec3, bool) {
        let skim = if self.kind == Twister { 0. } else if self.kind == Swarm { 1. } else { 0.6 };
        let foot = p - Vec3::Y * skim;
        let mut struck = false;
        if let Some(g) = goal.filter(|_| matches!(self.kind, Seeker | Swarm)) {
            // Straight at them if they are in sight, and round the houses if not
            self.way.1 -= dt;
            if self.way.1 <= 0. {
                self.way = (if a.sees(foot, g) { vec![] } else { a.route(foot, g).0 }, 0.22);
            }
            while self.way.0.len() > 1 && self.way.0[0].distance(foot) < 3.5 {
                self.way.0.remove(0);
            }
            let to = self.way.0.first().copied().unwrap_or(g) - foot;
            let v = if self.kind == Seeker { 34. } else { 31. };
            // It cannot turn on the spot, so there is a chance to dodge
            let turn = 1. - (-(if to.length() < 12. { 5. } else { 9. }) * dt).exp();
            self.vel = self.vel.lerp(to.normalize_or(Vec3::Y) * v, turn);
        }
        if self.kind == Twister {
            let dir = self.vel.with_y(0.).normalize_or(Vec3::Z);
            self.vel = Quat::from_rotation_y((self.age * 1.3).sin() * 1.1 * dt) * dir * 15.;
        }
        let mut q = p + self.vel.with_y(if goal.is_some() { self.vel.y } else { 0. }) * dt;
        let low = q - Vec3::Y * skim;
        if let Some((at, vel)) = a.bounce(low, self.vel, 0.45) {
            struck = self.vel.dot(vel) < 0. || self.vel.distance(vel) > 8.;
            q = at + Vec3::Y * skim;
            self.vel = vel;
        }
        // Hug the floor, and sail off ledges
        let g = a.floor(q - Vec3::Y * skim) + skim;
        q.y = if q.y > g + 1. { (q.y - 15. * dt).max(g) } else if goal.is_some() && !matches!(self.kind, Disc | Twister) { q.y.max(g - 0.2) } else { damp(q.y, g, 16., dt).max(g - 0.3) };
        (q, struck)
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
        if let Some(a) = t.arena.as_ref().filter(|_| !matches!(s.kind, Goo | Decoy)) {
            let goal = s.target.and_then(|g| place.get(&g).copied()).map(|g| g.1);
            let struck;
            (p, struck) = s.roam(a, goal, p, dt);
            if struck {
                // Each knock takes something out of it
                s.life -= 0.8;
                fx.burst(p, 8, [0.5, 2.4, 4.], 5., 0.14, 0.35);
                sfx.play(Sfx::Clink, ears.volume(p) * 0.6);
                dead |= s.kind == Seeker && s.age > 0.4;
            }
            match s.kind {
                Twister => {
                    s.sway(&mut tr, 1.35);
                    fx.whirl(p, (p - old) / dt.max(1e-4), 1.35, dt);
                }
                Disc => {
                    tr.rotation = Quat::from_rotation_y(s.age * 22.);
                    fx.trail(old, [0.3, 1.8, 3.], 0.22, 0.25);
                }
                kind => {
                    if s.vel.length() > 1. {
                        tr.look_to(s.vel, if s.vel.with_y(0.).length() < 0.5 { Vec3::X } else { Vec3::Y });
                    }
                    if kind == Seeker {
                        tr.rotate_local_z(s.age * 9.);
                    }
                    plume(&mut fx, kind, old, p, &tr);
                }
            }
        } else {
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
                plume(&mut fx, s.kind, old, p, &tr);
            }
            Twister => {
                let ns = s.s + 25. * dt;
                let f = t.frame(ns);
                s.d = (f.line * 0.6 + (s.age * 2.1).sin() * f.hw * 0.62).clamp(-f.hw, f.hw);
                p = t.point(ns, s.d) + Vec3::Y * t.cruise(ns);
                s.sway(&mut tr, 1.55);
                fx.whirl(p, (p - old) / dt.max(1e-4), 1.55, dt);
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
        }
        if let Some(a) = t.arena.as_ref().filter(|_| matches!(s.kind, Goo | Decoy))
            && let Some((at, vel)) = a.bounce(p, s.vel, 0.6)
        {
            (p, s.vel) = (at, Vec3::new(vel.x * 0.5, vel.y, vel.z * 0.5));
        }
        (s.s, s.d) = t.locate(p, s.s);
        if matches!(s.kind, Goo | Decoy) && s.vel.y < 0. && t.floor(p, s.s, s.d).is_some_and(|g| p.y < g + 0.15) {
            let up = if s.kind == Goo { 0. } else { 1.25 };
            tr.translation = t.arena.as_ref().map_or_else(|| t.point(s.s, s.d), |a| p.with_y(a.floor(p))) + Vec3::Y * up;
            tr.rotation = Quat::from_rotation_arc(Vec3::Y, t.up(p, s.s, s.d));
            tr.scale = Vec3::ONE;
            if s.kind == Goo {
                fx.splat(tr.translation, tr.rotation * Vec3::Y, 1.9);
            } else {
                fx.burst(tr.translation + Vec3::Y * 0.2, 16, [4., 0.6, 1.2], 5., 0.22, 0.45);
            }
            sfx.play(Sfx::Splat, ears.volume(p));
            c.entity(e).remove::<Shot>().insert(Trap { s: s.s, d: s.d, kind: s.kind, owner: s.owner, age: 0.3, jolt: 0. });
            continue;
        }
        if s.kind == Disc && t.arena.is_none() {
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
                Some(g) => p.y = damp(p.y, g + 0.6, 14., dt).max(g + 0.3),
                None => match t.flight(s.s) {
                    Some(_) => p.y = damp(p.y, f.pos.y + t.cruise(s.s) + 0.6, 1.2, dt),
                    None => p.y -= 6. * dt,
                },
            }
            dead |= p.y < f.deck(s.d) - 6. || t.blocks.iter().any(|b| t.point(b.0, b.1).with_y(p.y).distance_squared(p) < BLOCK_R * BLOCK_R);
        }
        tr.translation = p;
        // A Seeker marks its victim once it is on their tail
        if s.kind == Seeker && !s.marked && let Some((slot, at)) = s.target.and_then(|g| Some((g, place.get(&g)?))) {
            let gap = if t.arena.is_some() { at.1.distance(p) } else { t.delta(s.s, at.0) };
            if (0. ..55.).contains(&gap) {
                s.marked = true;
                fx.blasts.push(Blast { shape: Shape::Target, hold: Hold::Hunted(slot, e), size: (3.6, 2.), grow: 1.3, life: 8., age: 0., col: tint(Seeker), hot: [6., 4.6, 4.] });
            }
        }
        // Tell players what is coming
        for &(p1, mine, at) in &people {
            let threat = &mut threats[p1];
            if s.owner != mine && (s.target == Some(mine) || s.kind == Disc) {
                let gap = if t.arena.is_some() { at.distance(p) } else { place.get(&mine).map_or(999., |m| t.delta(s.s, m.0)) };
                let coming = s.kind != Disc || s.vel.dot(at - p) > 0.;
                if coming && (0. ..if s.kind == Disc { 26. } else { 60. }).contains(&gap) && threat.is_none_or(|t| gap < t.1) {
                    *threat = Some((s.kind, gap));
                }
            }
        }
        // Computer drivers look over their shoulders as well
        for (slot, (ps, pp)) in &place {
            if *slot != s.owner && (s.target == Some(*slot) || (s.kind == Disc && s.vel.dot(*pp - p) > 0.)) {
                let gap = if t.arena.is_some() { pp.distance(p) } else { t.delta(s.s, *ps) };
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
                    fx.kick_up(p, 18, 10.);
                    fx.blasts.push(Blast { shape: Shape::Ring, hold: Hold::At(p), size: (1., 5.), grow: 0.35, life: 0.45, age: 0., col: [1.1, 1.3, 1.5], hot: [2.4, 2.6, 2.8] });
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
                fx.explode(p, tint(s.kind));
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
        g.jolt += dt;
        if g.kind == Decoy {
            tr.scale = Vec3::splat(smooth(0., 0.25, g.age).max(0.05)) * (1. + 0.03 * (g.age * 5.).sin());
            tr.rotation = Quat::from_rotation_y(now * 1.6 + g.d);
        } else {
            // Quivers when somebody tears past
            if g.jolt > 0.5 && karts.iter().any(|(k, _)| k.speed > 8. && k.pos.distance_squared(tr.translation) < 14.) {
                g.jolt = 0.12;
            }
            tr.scale = g.jelly(now).max(Vec3::splat(0.05));
            if ears.near(tr.translation) < 45. && fx.rng.f() < 5. * dt {
                let at = tr.rotation * (fx.rng.dir().with_y(0.) * 0.6);
                fx.add(P { pos: tr.translation + at + Vec3::Y * 0.35, vel: Vec3::Y * 0.7, size: 0.07, grow: 0.9, col: [0.5, 1.05, 0.3, 0.8], life: 0.6, max: 0.6, drag: 0., grav: 0., add: false, streak: 0. });
            }
        }
        for (mut k, _) in &mut karts {
            let d = k.pos.with_y(tr.translation.y).distance_squared(tr.translation);
            if (k.slot == g.owner && g.age < 0.8) || (k.pos.y - tr.translation.y).abs() > 1.6 || k.respawn_t > 0. || k.ghost_t > 0. || d > 2.6 {
                continue;
            }
            if k.hit() {
                race.blows.push((g.owner, k.slot, g.kind));
            }
            if g.kind == Goo {
                fx.splat(tr.translation, tr.rotation * Vec3::Y, 3.1);
            } else {
                fx.explode(tr.translation, tint(g.kind));
            }
            sfx.play(if g.kind == Goo { Sfx::Splat } else { Sfx::Boom }, ears.volume(k.pos));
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
            if h.kind == Goo {
                fx.splat(at - Vec3::Y * 0.4, Vec3::Y, 2.4);
            } else {
                fx.explode(at, tint(h.kind));
            }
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
            const REEL: f32 = 0.25;
            let u = smooth(0., REEL, k.throw_t);
            // Thrown high, and never quite straight, or it would be hidden behind whoever threw it
            let from = from + Vec3::Y * 0.7;
            let span = from.distance(to);
            let bow = Vec3::Y * (0.8 + span * 0.08).min(2.6) * (1. + 0.8 * smooth(REEL * 2., REEL * 0.6, k.throw_t));
            let side = (to - from).cross(Vec3::Y).normalize_or_zero();
            let ring = (-(k.throw_t - REEL).max(0.) * 5.).exp() * 0.32;
            let along = |v: f32| {
                let hump = 4. * v * (1. - v);
                from.lerp(to, v) + bow * hump + side * ring * hump.sqrt() * (v * 19. - now * 34.).sin()
            };
            tr.translation = along(u);
            tr.look_to(along(u + 0.02) - along(u - 0.02), Vec3::Y);
            if u < 1. {
                tr.rotate_local_z(k.throw_t * 26.);
            }
            tr.scale = Vec3::splat(1.6);
            // Beads of light run back along it as it is reeled in
            const LINKS: usize = 28;
            for j in 0..LINKS {
                let v = j as f32 / LINKS as f32;
                let bead = (((v * span * 0.22 + now * 2.6).fract() - 0.5).abs() * 2.).powi(6);
                let c = GOLD.map(|c| c * (0.42 + 0.9 * bead));
                fx.line(along(v * u), along((j + 1) as f32 / LINKS as f32 * u), c, 0.07 + 0.06 * bead, time.delta_secs());
            }
            if k.throw_t >= REEL && k.throw_t - time.delta_secs() < REEL {
                let snap = Blast { shape: Shape::Dome, hold: Hold::On(k.tow.unwrap_or(0)), size: (0.6, 2.3), grow: 0.2, life: 0.32, age: 0., col: GOLD, hot: [6., 5., 3.] };
                fx.blasts.push(snap);
                fx.blasts.push(Blast { shape: Shape::Ring, size: (0.6, 3.2), ..snap });
                fx.burst(to, 18, GOLD, 8., 0.12, 0.35);
            }
        }
    }
    let mut dragged = vec![];
    for (mut k, _) in &mut karts {
        let Some(g) = k.tow else { continue };
        let Some(goal) = place.get(&g) else { continue };
        let (gap, open) = if t.arena.is_some() { (goal.1.distance(k.pos), true) } else { (t.delta(k.s, goal.0), false) };
        if k.tow_t <= 0. || gap < 4.5 {
            k.tow = None;
            // A balloon has to be snatched from close by
            if gap < if open { 5.5 } else { 30. } {
                k.boost(0.9);
                dragged.push(g);
                race.blows.push((k.slot, g, Hook));
            }
        } else if open {
            // Swing round and be hauled straight at them
            let to = yaw_of((goal.1 - k.pos).with_y(0.));
            k.yaw += wrap_angle(to - k.yaw) * (6. * dt).min(1.);
            k.travel += wrap_angle(to - k.travel) * (8. * dt).min(1.);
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

const ION: [f32; 3] = [0.12, 3.8, 3.2];
const LOCK: f32 = 1.18;
/// How far off a Comet's blast is felt.
const REACH: f32 = 5.5;

#[derive(Component)]
pub struct Hunter {
    owner: usize,
    // Unwrapped distance, so a racer a lap down can still attack the leader.
    progress: f32,
    lock: Option<(usize, f32)>,
    /// Where it was let go, and how long ago.
    from: Vec3,
    age: f32,
    /// How far its wings are spread: 0 folded back, 1 wide, more than that thrown up.
    open: f32,
}
/// One of a Comet's wings: -1 left, 1 right.
#[derive(Component)]
pub struct Wing(f32);
/// Where the right wing joins on.
const SHOULDER: Vec3 = Vec3::new(0.40, 0.05, -0.05);
/// Time between beats of a Bass Blast, and how long its horn stays out.
const BEAT: f32 = 0.15;
const HONK: f32 = 0.85;
const GOLD: [f32; 3] = [5., 2.3, 0.3];
const VIOLET: [f32; 3] = [2.4, 0.5, 4.6];

#[derive(Component)]
pub struct Wave {
    owner: usize,
    age: f32,
    hit: [bool; FIELD],
}

impl Wave {
    fn radius(age: f32) -> f32 {
        3. + 7. * smooth(0., 0.22, age)
    }
    fn contains(age: f32, center: Vec3, p: Vec3) -> bool {
        let r = Self::radius(age);
        center.distance_squared(p) <= r * r
    }
}

/// Resolve interceptions before ordinary shots move or touch a kart.
#[allow(clippy::too_many_arguments, clippy::type_complexity)]
pub fn powers(
    mut c: Commands,
    time: Res<Time>,
    t: Res<Track>,
    mut race: ResMut<Race>,
    mut fx: ResMut<Particles>,
    mut sfx: ResMut<SfxQueue>,
    mut waves: Query<(Entity, &mut Wave, &mut Transform), Without<Hunter>>,
    mut hunters: Query<(Entity, &mut Hunter, &mut Transform)>,
    mut blasts: Blasts,
    loose: Query<(Entity, &Transform), (Or<(With<Shot>, With<Trap>)>, Without<Wave>, Without<Hunter>)>,
    mut karts: Query<(&mut Kart, Option<&Player>)>,
) {
    let dt = time.delta_secs().min(0.05);
    let ears = Ears::new(karts.iter().filter(|k| k.1.is_some()).map(|k| k.0.pos));
    let mut fields = vec![];
    for (mut k, _) in &mut karts {
        k.lock_on = None;
    }
    for (e, mut wave, mut tr) in &mut waves {
        wave.age += dt;
        let Some((driver, _)) = karts.iter().find(|k| k.0.slot == wave.owner) else {
            c.entity(e).despawn();
            continue;
        };
        let center = driver.pos + Vec3::Y;
        let face = heading(driver.yaw);
        // Springs out over the driver, blares round in a circle with a squash for each beat, and drops back in
        let a = wave.age;
        let out = smooth(0., 0.07, a) * (1. + 0.35 * (-a * 9.).exp() * (a * 38.).sin());
        let away = smooth(HONK - 0.16, HONK, a);
        let since = if a < BEAT * 3. { a % BEAT } else { a - BEAT * 2. };
        let blare = (-since * 13.).exp();
        tr.translation = center + Vec3::Y * (1.75 + 0.25 * blare - 1.1 * away) - face * 0.1;
        tr.rotation = Quat::from_rotation_y(driver.yaw + 0.5 + 7.6 * (1. - (1. - (a / 0.7).min(1.)).powi(2)))
            * Quat::from_rotation_x(0.28 + 0.22 * blare)
            * Quat::from_rotation_z(0.10 * (a * 70.).sin() * blare);
        tr.scale = Vec3::new(1. + 0.42 * blare, 1. + 0.42 * blare, 1. - 0.30 * blare) * (1.15 * out * (1. - away)).max(0.01);
        if a >= HONK {
            c.entity(e).despawn();
            continue;
        }
        if wave.age > 0.32 { continue; }
        fields.push((center, wave.age, wave.owner));
        for (obj, at) in &loose {
            if Wave::contains(wave.age, center, at.translation) {
                fx.burst(at.translation, 12, ION, 8., 0.16, 0.42);
                c.entity(obj).try_despawn();
            }
        }
        for (mut k, _) in &mut karts {
            if k.slot == wave.owner || wave.hit[k.slot] || !Wave::contains(wave.age, center, k.pos + Vec3::Y) { continue; }
            wave.hit[k.slot] = true;
            if k.hit() {
                let away = (k.pos - center).with_y(0.).normalize_or_zero();
                k.knock += away * 12.;
                race.blows.push((wave.owner, k.slot, Bass));
            }
        }
    }

    for (e, mut hunter, mut tr) in &mut hunters {
        let old = tr.translation;
        let goal = karts.iter().find(|(k, _)| match hunter.lock {
            Some((slot, _)) => k.slot == slot,
            None => k.rank == 1,
        });
        let Some((goal, player)) = goal.filter(|(k, _)| k.finish.is_none() && k.slot != hunter.owner) else {
            fx.burst(old, 18, ION, 6., 0.2, 0.35);
            c.entity(e).despawn();
            continue;
        };
        let gap = if t.arena.is_some() { goal.pos.xz().distance(old.xz()) } else { goal.progress - hunter.progress };
        if hunter.lock.is_none() && gap <= 8. {
            hunter.lock = Some((goal.slot, LOCK));
            // The dashes are where the blast will reach
            blasts.add(Blast { shape: Shape::Target, hold: Hold::On(goal.slot), size: (REACH * 1.5, REACH / 0.955), grow: LOCK, life: LOCK, age: 0., col: [4.6, 0.35, 0.5], hot: [6., 4., 1.] });
            sfx.play(Sfx::Dive, if player.is_some() { 0.8 } else { ears.volume(goal.pos) * 0.65 });
        }
        let mut impact = false;
        hunter.age += dt;
        // Leaves along with the kart that let it go, not from where that was
        if hunter.age < 0.3 && let Some((k, _)) = karts.iter().find(|k| k.0.slot == hunter.owner) {
            hunter.from = k.pos + Vec3::Y * 1.8 + heading(k.travel) * 9. * hunter.age;
        }
        // Grows as it leaves, and its wings snap open
        tr.scale = Vec3::splat(1.15 * smooth(0., 0.22, hunter.age).max(0.05));
        hunter.open = smooth(0.18, 0.34, hunter.age);
        if let Some((slot, left)) = hunter.lock {
            let left = left - dt;
            hunter.lock = Some((slot, left));
            let u = 1. - left / LOCK;
            // Once round overhead, then it rears up with its wings thrown high, folds them and drops like a stone
            let rear = smooth(0.52, 0.70, u) * (1. - smooth(0.72, 0.84, u));
            let dive = ((u - 0.74) / 0.26).clamp(0., 1.).powi(2);
            let angle = smooth(0., 0.74, u) * std::f32::consts::TAU;
            hunter.open = 1. + 0.9 * rear - 1.9 * smooth(0.73, 0.80, u);
            let f = t.frame(goal.s);
            let orbit = f.right * angle.sin() * 3.1 + f.tan * (4. - 2.6 * angle.cos() + 0.8 * rear) + Vec3::Y * (3.1 + 1.1 * rear);
            let target = goal.pos + Vec3::Y * 0.65;
            tr.translation = old.lerp(target + orbit * (1. - dive), smooth(0., 0.24, u));
            // Watches its victim all the way round, and nose up as it rears
            let aim = target - tr.translation + f.tan * 0.6 + Vec3::Y * 6. * rear;
            tr.look_to(aim, Vec3::Y);
            tr.rotate_local_z(0.55 * angle.cos() * (1. - rear) + std::f32::consts::TAU * dive);
            tr.scale = Vec3::splat(1.15 + 0.25 * rear) * Vec3::new(1. - 0.2 * dive, 1. - 0.2 * dive, 1. + 0.5 * dive);
            impact = left <= 0.;
        } else if t.arena.is_some() {
            // Over the walls and down
            let to = goal.pos + Vec3::Y * 9. - old;
            tr.translation = old + to.clamp_length_max(44. * goal.rush * dt);
            tr.look_to(to.normalize_or(Vec3::Z), if to.with_y(0.).length() < 0.5 { Vec3::X } else { Vec3::Y });
        } else {
            let speed = (78. + gap * 0.6).min(320.);
            hunter.progress += (speed * goal.rush * dt).min(gap);
            let s = goal.s - (goal.progress - hunter.progress);
            let f = t.frame(s);
            // Climbs out of the kart in a corkscrew, then weaves along the road, leaning into the bends
            let weave = (hunter.age * 4.2).sin();
            let path = t.point(s, f.line) + f.right * weave * 0.7 + Vec3::Y * (t.cruise(s) + 3.2 + 0.25 * (hunter.age * 6.1).sin());
            let up = hunter.from + Vec3::Y * 2.6 * smooth(0., 0.3, hunter.age);
            tr.translation = up.lerp(path, smooth(0.14, 0.5, hunter.age).powi(2));
            tr.look_to(f.tan + Vec3::Y * 0.9 * smooth(0.45, 0.1, hunter.age), Vec3::Y);
            tr.rotate_local_z((-f.curv * 11. - 0.35 * (hunter.age * 4.2).cos()).clamp(-1.1, 1.1) + std::f32::consts::TAU * smooth(0.05, 0.55, hunter.age));
        }
        let p = tr.translation;
        // Unbroken ribbons off the wing tips and a plume behind, however fast it goes
        let steps = ((p - old).length() / 0.22).ceil().clamp(1., 18.) as i32;
        for i in 0..steps {
            let q = old.lerp(p, (i + 1) as f32 / steps as f32);
            for side in [-1., 1.] {
                fx.trail(q + tr.rotation * Vec3::new(side * (0.5 + 0.95 * hunter.open.min(1.)), 0.25, 0.3), ION.map(|v| v * 0.4), 0.12, 0.24);
            }
            // Gold where it burns, violet as it cools
            fx.trail(q + tr.rotation * Vec3::Z * 0.75, GOLD.map(|v| v * 0.3), 0.30, 0.09);
            fx.trail(q + tr.rotation * Vec3::Z * 0.75, VIOLET.map(|v| v * 0.3), 0.36, 0.24);
        }
        if let Some(&(_, _, owner)) = fields.iter().find(|&&(center, age, _)| Wave::contains(age, center, p)) {
            if let Some((mut k, _)) = karts.iter_mut().find(|k| k.0.slot == owner) {
                k.ev.block = true;
            }
            fx.burst(p, 44, ION, 11., 0.26, 0.55);
            blasts.add(Blast { shape: Shape::Dome, hold: Hold::At(p), size: (0.4, 2.6), grow: 0.2, life: 0.35, age: 0., col: ION, hot: GOLD });
            fx.plumes(p, 16);
            sfx.play(Sfx::Clink, ears.volume(p));
            c.entity(e).despawn();
        } else if impact {
            fx.explode(p, GOLD);
            fx.burst(p, 48, [3.6, 0.5, 4.], 16., 0.2, 0.4);
            fx.plumes(p, 22);
            let ground = goal.pos;
            fx.kick_up(ground, 22, 12.);
            let boom = Blast { shape: Shape::Dome, hold: Hold::At(ground), size: (0.8, REACH), grow: 0.24, life: 0.46, age: 0., col: VIOLET, hot: [6., 4.4, 2.] };
            blasts.add(boom);
            blasts.add(Blast { size: (0.4, REACH * 0.62), life: 0.3, col: GOLD, ..boom });
            blasts.add(Blast { shape: Shape::Ring, size: (0.8, REACH * 1.7), grow: 0.42, life: 0.55, col: GOLD, ..boom });
            blasts.add(Blast { shape: Shape::Ring, size: (0.8, REACH * 1.25), grow: 0.42, life: 0.55, age: -0.09, col: VIOLET, ..boom });
            for (k, me) in &karts {
                if let Some(me) = me {
                    let near = 0.7 * smooth(26., 4., k.pos.distance(p));
                    race.me[me.0].shake = race.me[me.0].shake.max(near);
                }
            }
            sfx.play(Sfx::Boom, ears.volume(p));
            for (mut k, _) in &mut karts {
                if k.finish.is_none() && k.pos.distance_squared(p) < REACH * REACH && k.hit() {
                    race.blows.push((hunter.owner, k.slot, Comet));
                    if !k.glide {
                        k.vy = 7.;
                        k.grounded = false;
                        k.pos.y += 0.2;
                    }
                }
            }
            c.entity(e).despawn();
        } else if let Some((slot, left)) = hunter.lock {
            if let Some((mut k, _)) = karts.iter_mut().find(|k| k.0.slot == slot) {
                k.lock_on = Some(left);
            }
        }
    }
}

/// Beat a Comet's wings, throw them up and fold them.
pub fn wings(hunters: Query<&Hunter>, mut q: Query<(&Wing, &ChildOf, &mut Transform)>) {
    for (Wing(side), of, mut tr) in &mut q {
        let Ok(h) = hunters.get(of.parent()) else { continue };
        let folded = 1. - h.open.clamp(0., 1.);
        let thrown = (h.open - 1.).max(0.);
        // Slow strokes: up briskly, and down with a snap
        let beat = (h.age * 15. + 0.6 * (h.age * 15.).sin()).sin() * 0.42 * (1. - folded) * (1. - thrown);
        tr.rotation = Quat::from_rotation_y(-side * 1.15 * folded) * Quat::from_rotation_z(side * (beat + 0.75 * thrown - 0.25 * folded));
        tr.scale = Vec3::splat(1.2 - 0.35 * folded);
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    // Step the real item systems with stationary karts so the timing of a
    // counter, a lead change and a projectile crossing the wave is repeatable.
    fn duel() -> (World, Entity, Entity) {
        use bevy::ecs::system::RunSystemOnce;
        let mut w = World::new();
        w.init_resource::<Assets<Mesh>>();
        w.init_resource::<Assets<StandardMaterial>>();
        w.init_resource::<Assets<ModelMaterial>>();
        w.init_resource::<Particles>();
        w.init_resource::<SfxQueue>();
        w.init_resource::<Time>();
        w.resource_mut::<Time>().advance_by(std::time::Duration::from_secs_f32(1. / 60.));
        w.init_resource::<Race>();
        w.init_resource::<Battle>();
        w.resource_mut::<Race>().clock = 5.;
        w.run_system_once(crate::materials::setup).unwrap();
        w.init_resource::<Assets<Glow>>();
        w.run_system_once(setup_art).unwrap();
        w.run_system_once(crate::blast::setup).unwrap();
        let t = Track::new(0);
        let kart = |slot| Kart::new(slot, crate::racers::RACERS[slot].build, &t, slot);
        let mut first = kart(0);
        first.rank = 1;
        first.coins = 6;
        let mut last = kart(1);
        last.rank = 2;
        last.progress -= t.len;
        last.item = Some(Comet);
        last.item_n = 1;
        last.input.item = true;
        last.pos -= t.frame(last.s).tan * 20.;
        w.insert_resource(t);
        let a = w.spawn((first, Player(0))).id();
        let b = w.spawn(last).id();
        w.run_system_once(fire).unwrap();
        w.get_mut::<Kart>(b).unwrap().input.item = false;
        (w, a, b)
    }

    #[test]
    fn a_pulse_cages_whoever_it_slows() {
        use bevy::ecs::system::RunSystemOnce;
        for shield in [0., 5.] {
            let (mut w, a, b) = duel();
            w.get_mut::<Kart>(a).unwrap().shield_t = shield;
            let mut k = w.get_mut::<Kart>(b).unwrap();
            (k.item, k.item_n, k.input.item) = (Some(Pulse), 1, true);
            w.run_system_once(fire).unwrap();
            let slow = w.get::<Kart>(a).unwrap().slow_t;
            let held: Vec<f32> = w.query::<&Blast>().iter(&w).filter(|b| b.shape == Shape::Cage && matches!(b.hold, Hold::On(0))).map(|b| b.life).collect();
            // The cage is there for as long as they are slow, and not at all if a shield took it
            assert_eq!(held, if shield > 0. { vec![] } else { vec![slow] });
            assert_eq!(slow > 0., shield <= 0.);
        }
    }

    #[test]
    fn comet_catches_a_lap_and_commits_before_impact() {
        use bevy::ecs::system::RunSystemOnce;
        let (mut w, a, b) = duel();
        for _ in 0..700 {
            w.run_system_once(powers).unwrap();
            if w.get::<Kart>(a).unwrap().lock_on.is_some() { break; }
        }
        assert!(w.get::<Kart>(a).unwrap().lock_on.unwrap() > 1.);
        w.get_mut::<Kart>(a).unwrap().rank = 2;
        w.get_mut::<Kart>(b).unwrap().rank = 1;
        for _ in 0..75 { w.run_system_once(powers).unwrap(); }
        assert_eq!(w.resource::<Race>().blows, [(1,0,Comet)]);
        assert_eq!(w.get::<Kart>(a).unwrap().coins, 3);
        assert_eq!(w.query::<&Hunter>().iter(&w).count(), 0);
    }

    #[test]
    fn bass_intercepts_and_clears_only_nearby_objects() {
        use bevy::ecs::system::RunSystemOnce;
        let (mut w, a, _) = duel();
        w.query::<&mut Hunter>().single_mut(&mut w).unwrap().progress = -10.;
        for _ in 0..40 { w.run_system_once(powers).unwrap(); }
        let pos = w.get::<Kart>(a).unwrap().pos;
        let trap = || Trap { kind: Goo, owner: 1, s: 0., d: 0., age: 1., jolt: 0. };
        let near = w.spawn((trap(), Transform::from_translation(pos + Vec3::X * 7.))).id();
        let far = w.spawn((trap(), Transform::from_translation(pos + Vec3::X * 12.))).id();
        let disc = Shot { kind: Disc, owner: 1, target: None, s: 0., d: 0., vel: Vec3::ZERO, age: 1., life: 1., way: default(), marked: false };
        let shot = w.spawn((disc, Transform::from_translation(pos + Vec3::Y))).id();
        {
            let mut k = w.get_mut::<Kart>(a).unwrap();
            assert!(k.lock_on.is_some());
            k.item = Some(Bass);
            k.item_n = 1;
            k.input.item = true;
        }
        w.run_system_once(fire).unwrap();
        for _ in 0..45 { w.run_system_once(powers).unwrap(); }
        let k = w.get::<Kart>(a).unwrap();
        assert!(k.ev.block && k.lock_on.is_none() && k.coins == 6 && k.item.is_none());
        assert!(w.get::<Trap>(near).is_none() && w.get::<Trap>(far).is_some());
        assert!(w.get::<Shot>(shot).is_none());
        assert!(w.resource::<Race>().blows.is_empty());
    }

    #[test]
    fn bass_spends_one_shield_and_never_hits_its_owner() {
        use bevy::ecs::system::RunSystemOnce;
        let (mut w, a, b) = duel();
        let pos = w.get::<Kart>(a).unwrap().pos;
        {
            let mut k = w.get_mut::<Kart>(b).unwrap();
            k.pos = pos + Vec3::X * 5.;
            k.shield_t = 5.;
        }
        w.spawn((Wave { owner: 0, age: 0., hit: [false; FIELD] }, Transform::default()));
        for _ in 0..22 { w.run_system_once(powers).unwrap(); }
        let victim = w.get::<Kart>(b).unwrap();
        assert!(victim.ev.shield_pop && !victim.ev.hit);
        assert!(!w.get::<Kart>(a).unwrap().ev.hit);
    }

    #[test]
    fn odds_favour_the_back() {
        let mut r = Rng::new(3);
        let mut n = [[0; 2]; Item::ALL.len()];
        for _ in 0..40_000 {
            let f = r.f();
            n[roll(1, 8, f) as usize][0] += 1;
            n[roll(8, 8, f) as usize][1] += 1;
        }
        let of = |i: Item| n[i as usize];
        for rank in 1..=4 {
            assert!((0..1000).all(|i| roll(rank, 8, i as f32 / 1000.) != Comet));
        }
        assert!(of(Comet)[0] == 0 && of(Comet)[1] > 1000);
        assert!(of(Bass)[0] > of(Bass)[1] && of(Bass)[1] > 0);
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
