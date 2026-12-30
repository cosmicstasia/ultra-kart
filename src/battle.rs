//! Balloon battles: hits pop balloons, and whoever has the most points when time runs out wins.
use crate::{arena::*, audio::*, fx::Particles, geom::*, items::{Item, ItemBox, RacePart, Trap}, kart::*, materials::Kit, pad::*, race::*, track::*, util::*};
use bevy::prelude::*;

/// Balloons to start with, and the most anyone can hold.
pub const BALLOONS: u8 = 3;
pub const MOST: u8 = 5;
/// Minutes to choose from.
pub const LONG: [f32; 3] = [2., 3., 5.];
/// Top speed next to a race. There are walls everywhere.
const PACE: f32 = 0.88;
/// Seconds of tumbling before someone with no balloons left is taken away.
const DOWN: f32 = 1.1;

#[derive(Clone, Copy, Default, Debug, PartialEq)]
pub struct Side {
    pub points: u32,
    pub balloons: u8,
    /// Rivals sent off, and times sent off.
    pub knocks: u32,
    pub falls: u32,
    /// Out of the arena in this many seconds, for want of balloons.
    down: Option<f32>,
    /// Since the score last went up, for the display.
    pub fresh: f32,
}

#[derive(Resource)]
pub struct Battle {
    pub on: bool,
    pub arena: usize,
    /// By grid slot.
    pub sides: [Side; FIELD],
    /// Seconds to go.
    pub left: f32,
    pub over: bool,
    ticks: i32,
}
impl Default for Battle {
    fn default() -> Self {
        Self { on: false, arena: 0, sides: [Side { balloons: BALLOONS, fresh: 9., ..default() }; FIELD], left: 180., over: false, ticks: 11 }
    }
}
impl Battle {
    pub fn begin(&mut self, minutes: f32) {
        *self = Self { on: true, arena: self.arena, left: minutes * 60., ..default() };
    }
    /// Someone lost a balloon to `by`, or to nobody in particular. Returns whether it was their last.
    fn pop(&mut self, by: Option<usize>, on: usize) -> Option<bool> {
        let s = &mut self.sides[on];
        if self.over || s.balloons == 0 {
            return None;
        }
        s.balloons -= 1;
        let last = s.balloons == 0;
        if last {
            s.down = Some(DOWN);
            s.falls += 1;
            // It costs a point as well, though never one that is not there
            s.points = s.points.saturating_sub(1);
        }
        if let Some(by) = by.filter(|b| *b != on) {
            let s = &mut self.sides[by];
            s.points += 1 + last as u32;
            s.knocks += last as u32;
            s.fresh = 0.;
        }
        Some(last)
    }
    /// The same, but the balloon changes hands.
    fn steal(&mut self, by: usize, on: usize) -> Option<bool> {
        let last = self.pop(Some(by), on)?;
        let s = &mut self.sides[by];
        s.balloons = (s.balloons + 1).min(MOST);
        Some(last)
    }
    /// Slots from first to last. Balloons in hand and rivals sent off decide a tie.
    pub fn order(&self) -> [usize; FIELD] {
        let mut v = std::array::from_fn(|i| i);
        v.sort_by_key(|i| {
            let s = &self.sides[*i];
            (std::cmp::Reverse((s.points, s.balloons, s.knocks)), s.falls, *i)
        });
        v
    }
}
pub fn on(b: Res<Battle>) -> bool {
    b.on
}

/// What a crystal gives here. Those behind do a little better, and there are no coins to be had.
pub fn roll(rank: usize, field: usize, r: f32) -> Item {
    let t = (rank.max(1) - 1) as f32 / (field.max(2) - 1) as f32;
    let front = [10., 3., 20., 10., 12., 9., 2., 0., 9., 9., 9., 4., 3., 4., 0., 0., 7.];
    let back = [6., 8., 13., 15., 5., 6., 7., 7., 9., 11., 5., 5., 9., 7., 0., 4., 5.];
    let w: [f32; Item::ALL.len()] = std::array::from_fn(|i| mix(front[i], back[i], t));
    let mut x = r * w.iter().sum::<f32>();
    for (i, w) in w.iter().enumerate() {
        x -= w;
        if x < 0. {
            return Item::ALL[i];
        }
    }
    Item::Disc
}

/// Someone else in the arena, as a fighter sees them.
#[derive(Clone, Copy)]
pub struct Foe {
    pub slot: usize,
    pub pos: Vec3,
    pub vel: Vec3,
    pub points: u32,
    pub balloons: u8,
    /// Nothing can be done to them right now.
    pub safe: bool,
}
impl Foe {
    pub fn of(k: &Kart, s: &Side) -> Self {
        Self {
            slot: k.slot,
            pos: k.pos,
            vel: heading(k.travel) * k.speed,
            points: s.points,
            balloons: s.balloons,
            safe: k.safe_t > 0.4 || k.ghost_t > 0. || k.respawn_t > 0. || k.over_t > 0. || s.balloons == 0,
        }
    }
}
/// Whoever is best placed to be thrown at from `k`: close, in front and in plain sight.
pub fn mark<'a>(a: &Arena, k: &Kart, foes: &'a [Foe], reach: f32, wide: f32) -> Option<&'a Foe> {
    let f = heading(k.yaw);
    let worth = |o: &Foe| {
        let to = o.pos - k.pos;
        to.length() * (1. + 1.4 * (1. - to.normalize_or(f).dot(f)))
    };
    foes.iter()
        .filter(|o| o.slot != k.slot && o.balloons > 0 && {
            let to = o.pos - k.pos;
            to.length() < reach && to.normalize_or(f).dot(f) > wide && a.sees(k.pos, o.pos)
        })
        .min_by(|x, y| worth(x).total_cmp(&worth(y)))
}

/// A computer driver out for balloons.
#[derive(Component)]
pub struct Fighter {
    rng: Rng,
    level: f32,
    bold: f32,
    way: Vec<Vec3>,
    think: f32,
    foe: Option<usize>,
    item_t: f32,
    aim: i8,
    drifting: bool,
    stuck: f32,
    reverse: f32,
    side: f32,
    /// Which way round a spin turn is going, if there is one.
    pivot: f32,
    /// The crystal being fetched.
    fetch: Option<Vec3>,
}
impl Fighter {
    pub fn new(seed: u32, level: f32) -> Self {
        let mut rng = Rng::new(seed + 31);
        Self { level, bold: rng.f(), way: vec![], think: rng.range(0., 0.4), foe: None, item_t: 1., aim: 0, drifting: false, stuck: 0., reverse: 0., side: 1., pivot: 0., fetch: None, rng }
    }

    /// Where to go: a crystal if short of something to throw, or else after somebody.
    fn plan(&mut self, k: &Kart, a: &Arena, foes: &[Foe], loot: &[Vec3]) {
        self.think = self.rng.range(0.3, 0.6);
        let far = |p: Vec3| p.xz().distance(k.pos.xz()) + (p.y - k.pos.y).abs() * 2.5;
        let hands = k.roulette <= 0. && (k.item.is_none() || k.spare.is_none());
        let armed = k.item.is_some() || k.boosting();
        // The gentler ones often drive about rather than chase
        let idle = self.rng.f() > mix(0.45, 1., self.level);
        let foe = foes.iter().filter(|o| o.slot != k.slot && !o.safe).min_by(|x, y| {
            let worth = |o: &Foe| far(o.pos) - 5. * o.points.min(6) as f32 * self.level - if o.balloons == 1 { 8. } else { 0. } - if self.foe == Some(o.slot) { 10. } else { 0. };
            worth(x).total_cmp(&worth(y))
        });
        self.foe = foe.map(|o| o.slot);
        // Somebody nearer will get there first
        let crowd = |p: Vec3| foes.iter().filter(|o| o.slot != k.slot && o.pos.distance(p) < far(p) * 0.7).count() as f32 * 9.;
        let toll = |p: Vec3| far(p) + crowd(p) - if self.fetch == Some(p) { 12. } else { 0. };
        let crystal = loot.iter().min_by(|x, y| toll(**x).total_cmp(&toll(**y))).copied();
        let hunt = foe.filter(|_| !idle).map(|o| (far(o.pos), o.pos + o.vel * (far(o.pos) / 45.).min(0.8)));
        let (goal, fetch) = match (crystal, hunt) {
            (Some(c), Some((d, _))) if hands && (!armed || far(c) < d * 0.6) => (c, crystal),
            (Some(c), None) => (c, crystal),
            (_, Some((_, p))) => (p, None),
            _ => (Vec3::ZERO, None),
        };
        self.fetch = fetch;
        self.way = a.route(k.pos, goal.with_y(goal.y.max(0.))).0;
    }

    pub fn drive(&mut self, k: &Kart, a: &Arena, foes: &[Foe], loot: &[Vec3], traps: &[Vec3], dt: f32) -> Input {
        let mut i = Input { gas: 1., ..default() };
        self.think -= dt;
        // What has been passed is done with
        if let Some(n) = (0..self.way.len()).min_by(|x, y| self.way[*x].distance_squared(k.pos).total_cmp(&self.way[*y].distance_squared(k.pos))) {
            self.way.drain(..n);
        }
        if self.think <= 0. && k.grounded || self.way.is_empty() {
            self.plan(k, a, foes, loot);
        }
        let aim = a.ahead(k.pos, &self.way).unwrap_or(Vec3::ZERO);
        let mut to = (aim - k.pos).with_y(0.);
        // Round whatever is lying about
        let f = heading(k.travel);
        for t in traps {
            let gap = *t - k.pos;
            let along = gap.dot(f);
            if (1. ..15.).contains(&along) && gap.y.abs() < 2. {
                let off = gap.dot(f.cross(Vec3::Y));
                if off.abs() < 2.6 {
                    to -= f.cross(Vec3::Y) * if off >= 0. { 1. } else { -1. } * (2.6 - off.abs()) * 1.6 * self.level.max(0.3);
                }
            }
        }
        let facing = k.yaw + wrap_angle(k.travel - k.yaw) * 0.5;
        let err = wrap_angle(facing - yaw_of(to));
        i.steer = (err * 2.8).clamp(-1., 1.);
        // Slow enough for the next corner, and for this one
        let d = to.length();
        let next = self.way.iter().find(|p| p.xz().distance(aim.xz()) > 7. && p.xz().distance(k.pos.xz()) > d).map_or(0., |p| wrap_angle(yaw_of(to) - yaw_of((*p - aim).with_y(0.))).abs());
        let corner = mix(28., 12.5, (next / 1.7).min(1.));
        let allow = (corner * corner + 2. * 20. * (d - 3.).max(0.)).sqrt();
        let here = mix(30., 9., ((err.abs() - 0.35) / 1.3).clamp(0., 1.));
        if k.speed > allow.min(here) {
            i.gas = 0.;
            i.brake = if k.speed > allow.min(here) + 3. { 1. } else { 0. };
        }
        // What lies inside the turning circle has to be turned to on the spot
        let tight = k.speed.max(4.) / 1.5 * 2. * err.abs().min(1.57).sin();
        if self.pivot == 0. && !self.drifting && k.grounded && k.speed < 17. && (err.abs() > 1.7 || err.abs() > 0.8 && d < tight + 1.) {
            self.pivot = err.signum();
        } else if err * self.pivot < 0.3 && err.abs() < 2.2 || self.drifting {
            self.pivot = 0.;
        }
        if self.pivot != 0. {
            (i.gas, i.brake, i.steer) = (1., 1., self.pivot);
        }
        // Round long bends sideways
        if !self.drifting && self.pivot == 0. && k.grounded && k.speed > 15. && (0.55..1.5).contains(&err.abs()) && d > 9. {
            self.drifting = true;
            i.drift_pressed = true;
        } else if self.drifting && k.hop <= 0. && (k.drift_dir == 0. || err * k.drift_dir < 0.05 || k.speed < 12.) {
            self.drifting = false;
        }
        i.drift = self.drifting;
        if self.drifting && k.drift_dir != 0. {
            i.gas = 1.;
            i.brake = 0.;
        }
        if !k.grounded && k.air > 0.12 && k.air < 0.12 + dt * 1.5 && self.rng.f() < 0.6 {
            i.drift_pressed = true;
        }
        // Back out of corners
        self.stuck = if k.speed.abs() < 2.5 && k.spin_t <= 0. && k.respawn_t <= 0. { self.stuck + dt } else { (self.stuck - dt * 2.).max(0.) };
        if self.stuck > 0.7 {
            (self.stuck, self.reverse, self.side) = (0., self.rng.range(0.5, 1.), if err > 0. { 1. } else { -1. });
        }
        if self.reverse > 0. {
            self.reverse -= dt;
            (i.gas, i.brake, i.drift, self.drifting) = (0., 1., false, false);
            i.steer = -self.side;
            if self.reverse <= 0. {
                self.think = 0.;
            }
        }
        (i.item, i.item_held) = self.trigger(k, a, foes, err, dt);
        i.aim = self.aim;
        i
    }

    /// Whether the item button goes down, and whether it stays down.
    fn trigger(&mut self, k: &Kart, a: &Arena, foes: &[Foe], err: f32, dt: f32) -> (bool, bool) {
        self.item_t -= dt;
        if k.item.is_none() && k.blades == 0 || k.spin_t > 0. || k.respawn_t > 0. {
            self.item_t = self.rng.range(mix(1.6, 0.2, self.level), mix(4.5, 0.6, self.level));
            return (false, false);
        }
        let item = k.item.unwrap_or(Item::Disc);
        let danger = k.menace.is_some_and(|g| g < 20.) || k.lock_on.is_some_and(|l| l < 0.5);
        let quick = self.rng.f() < dt * (1.5 + 7. * self.level);
        if danger && quick && matches!(item, Item::Shield | Item::Blades | Item::Phantom | Item::Overdrive | Item::Bass) && k.item.is_some() {
            return (true, false);
        }
        if self.item_t > 0. {
            return (false, k.trail);
        }
        let f = heading(k.yaw);
        let near = |reach: f32| foes.iter().any(|o| o.slot != k.slot && !o.safe && o.pos.distance(k.pos) < reach);
        let ahead = mark(a, k, foes, 34., 0.9).filter(|o| !o.safe).map(|o| {
            // Allow for how far they will have got
            let to = o.pos + o.vel * (o.pos.distance(k.pos) / 45.) - k.pos;
            (to.length(), wrap_angle(k.yaw - yaw_of(to)).abs())
        });
        let behind = foes.iter().any(|o| {
            let to = o.pos - k.pos;
            o.slot != k.slot && !o.safe && to.length() < 15. && to.normalize_or(f).dot(f) < -0.93 && to.y.abs() < 1.5
        });
        let true_ = ahead.is_some_and(|(d, w)| w < mix(0.2, 0.07, self.level) + 1.2 / d.max(4.));
        let late = self.item_t < -7.;
        self.aim = match item {
            Item::Disc if !true_ && behind => -1,
            Item::Goo | Item::Decoy if ahead.is_some_and(|(d, w)| (9. ..24.).contains(&d) && w < 0.15) => 1,
            _ => 0,
        };
        let go = match item {
            Item::Turbo | Item::TripleTurbo => k.boost_t <= 0.1 && err.abs() < 0.2 && (ahead.is_some_and(|(d, w)| d < 17. && w < 0.22) || late),
            Item::Disc => true_ || self.aim < 0,
            Item::Seeker => mark(a, k, foes, 48., 0.2).is_some_and(|o| !o.safe),
            Item::Swarm => mark(a, k, foes, 50., -0.4).is_some_and(|o| !o.safe),
            Item::Goo | Item::Decoy => self.aim > 0 || behind || self.item_t < -4.5,
            Item::Shield | Item::Blades => near(9.) || self.item_t < -5.,
            Item::Pulse => near(17.),
            Item::Bass => near(7.5),
            Item::Hook => ahead.is_some_and(|(d, _)| d > 7.),
            Item::Twister => near(24.),
            Item::Overdrive => near(22.),
            Item::Phantom => near(14.) || late,
            Item::Comet => k.rank > 1,
            Item::Coins => true,
        };
        if go && quick || self.item_t < -12. && !matches!(item, Item::Comet) {
            self.item_t = self.rng.range(0.5, 1.6) * if self.bold > 0.6 { 0.6 } else { 1. } * mix(2.6, 1., self.level);
            return (!k.trail, false);
        }
        let guard = item.trails() && k.item.is_some() && self.level > 0.3;
        (guard && !k.trail, guard)
    }
}

/// Put everyone in their corners.
pub fn line_up(k: &mut Kart, t: &Track) {
    let Some(a) = &t.arena else { return };
    k.pos = Vec3::from(a.def.spawns[k.slot % a.def.spawns.len()]);
    k.yaw = Arena::facing(k.pos);
    k.travel = k.yaw;
    k.progress = 0.;
    // Always at the usual speed, whatever was raced last
    k.rush = CLASS[2].1;
    (k.s, k.lat) = t.locate(k.pos, 0.);
}

/// Whether `a` is ramming `b` hard enough to shake a balloon loose.
fn rams(a: &Kart, b: &Kart) -> bool {
    let to = (b.pos - a.pos).with_y(0.).normalize_or_zero();
    let pace = |k: &Kart| heading(k.travel).dot(to) * k.speed;
    a.boost_t > 0. && a.spin_t <= 0. && a.ghost_t <= 0. && pace(a) > 13. && pace(a) > pace(b) + 5. && b.safe_t <= 0. && b.spin_t <= 0. && b.ghost_t <= 0. && b.over_t <= 0.
}

/// What running into the kart in slot `by` did to `k`, beyond a shove.
fn clash(k: &mut Kart, by: usize, ram: bool, was_hit: bool) -> Option<(usize, usize, Item)> {
    if k.ev.hit && !was_hit {
        return Some((by, k.slot, Item::Overdrive));
    }
    if !ram {
        return None;
    }
    if k.shield_t > 0. {
        (k.shield_t, k.safe_t, k.ev.shield_pop) = (0., 0.8, true);
        return None;
    }
    k.safe_t = 1.5;
    Some((by, k.slot, Item::Turbo))
}

/// Decide what everyone wants to do, then simulate.
#[allow(clippy::too_many_arguments, clippy::type_complexity)]
pub fn simulate(
    time: Res<Time>,
    t: Res<Track>,
    set: Res<Settings>,
    ctl: Res<Controls>,
    mut race: ResMut<Race>,
    mut sfx: ResMut<SfxQueue>,
    mut battle: ResMut<Battle>,
    mut fx: ResMut<Particles>,
    mut q: Query<(&mut Kart, &mut Fighter, Option<&Player>)>,
    traps: Query<(&Trap, &Transform)>,
    boxes: Query<&ItemBox>,
) {
    let Some((dt, before, go)) = race.tick(&time, &ctl, &mut sfx) else { return };
    let Some(a) = &t.arena else { return };
    if race.clock > 0. && !battle.over {
        battle.left -= dt;
        let n = battle.left.ceil() as i32;
        if n < battle.ticks && n > 0 {
            battle.ticks = n;
            sfx.play(Sfx::Beep, 0.7);
        }
        if battle.left <= 0. {
            battle.left = 0.;
            battle.over = true;
            race.done_t = Some(0.);
            sfx.play(Sfx::Go, 0.9);
        }
    }
    let foes: Vec<Foe> = q.iter().map(|k| Foe::of(k.0, &battle.sides[k.0.slot])).collect();
    let loot: Vec<Vec3> = boxes.iter().filter(|b| b.off <= 0.4).map(|b| t.point(b.s, b.d) + Vec3::Y * b.up).collect();
    let mines: Vec<Vec3> = traps.iter().map(|t| t.1.translation).collect();
    for (mut k, mut f, me) in &mut q {
        k.ev = default();
        let me = me.map(|p| p.0);
        if race.clock < 0. {
            if let Some(p) = me {
                race.revs(p, &mut k, &ctl);
            }
            continue;
        }
        let k = &mut *k;
        k.input = match me {
            _ if battle.over => {
                k.finish = k.finish.or(Some(race.clock));
                Input { brake: (k.speed > 1.) as i32 as f32, ..default() }
            }
            Some(p) if !race.autopilot => ctl.kart[p],
            _ => f.drive(k, a, &foes, &loot, &mines, dt),
        };
        k.pace = PACE * if me.is_some() { 1. } else { mix(0.93, 0.99, set.difficulty as f32 / 2.) };
        if go {
            race.start_boost(me, k, set.difficulty);
        }
        k.clock = before.max(0.);
        k.wade = 0.;
        k.progress = 0.;
        let n = (dt / (1. / 120.)).ceil() as u32;
        for _ in 0..n {
            k.step(&t, dt * k.rush / n as f32);
            k.input.drift_pressed = false;
        }
        k.touch_pads(&t);
    }
    race.wane(dt);
    let mut pairs = q.iter_combinations_mut();
    while let Some([(mut a, ..), (mut b, ..)]) = pairs.fetch_next() {
        let (a, b) = (&mut *a, &mut *b);
        let was = [a.ev.hit, b.ev.hit];
        let touching = a.pos.with_y(0.).distance(b.pos.with_y(0.)) < 2.1 && (a.pos.y - b.pos.y).abs() < 1.4 && a.respawn_t <= 0. && b.respawn_t <= 0.;
        let ram = [touching && rams(b, a), touching && rams(a, b)];
        collide(a, b);
        let (i, j) = (a.slot, b.slot);
        race.blows.extend(clash(a, j, ram[0], was[0]).into_iter().chain(clash(b, i, ram[1], was[1])));
    }

    // Those with nothing left are whisked away, and come back somewhere quiet
    let spots: Vec<(usize, Vec3)> = q.iter().map(|k| (k.0.slot, k.0.pos)).collect();
    for (mut k, mut f, _) in &mut q {
        let s = &mut battle.sides[k.slot];
        s.fresh += dt;
        let Some(d) = &mut s.down else { continue };
        *d -= dt;
        if *d <= 0. {
            fx.burst(k.pos + Vec3::Y * 0.8, 40, [2.4, 2.2, 1.6], 8., 0.3, 0.6);
            (s.down, s.balloons) = (None, BALLOONS);
            let others: Vec<Vec3> = spots.iter().filter(|o| o.0 != k.slot).map(|o| o.1).collect();
            k.pos = a.quietest(&others);
            k.yaw = Arena::facing(k.pos);
            (k.respawn_t, k.spin_t, k.boost_t, k.tow) = (1.2, 0., 0., None);
            (k.item, k.spare, k.item_n, k.blades) = (None, None, 0, 0);
            k.spoil();
            f.way.clear();
        }
    }
}

/// Work out who popped whom, and who is ahead.
pub fn score(mut race: ResMut<Race>, mut battle: ResMut<Battle>, mut fx: ResMut<Particles>, mut sfx: ResMut<SfxQueue>, mut q: Query<(&mut Kart, Option<&Player>)>) {
    let ears = Ears::new(q.iter().filter(|k| k.1.is_some()).map(|k| k.0.pos));
    let taken = |i: Item| matches!(i, Item::Turbo | Item::Hook);
    let mut lost = vec![];
    for (k, _) in &q {
        let mut thieves = race.blows.iter().filter(|b| b.1 == k.slot && taken(b.2));
        if let Some(b) = thieves.next() {
            lost.push((k.slot, battle.steal(b.0, b.1)));
        } else if k.ev.hit {
            let by = race.blows.iter().find(|b| b.1 == k.slot && b.0 != k.slot).map(|b| b.0);
            lost.push((k.slot, battle.pop(by, k.slot)));
        }
    }
    // Hits that took nothing are not news
    race.blows.retain(|b| lost.iter().any(|l| l.0 == b.1 && l.1.is_some()));
    let order = battle.order();
    for (mut k, me) in &mut q {
        let rank = order.iter().position(|o| *o == k.slot).map_or(FIELD, |i| i + 1);
        if k.rank != rank {
            k.rank = rank;
            if let Some(p) = me {
                race.me[p.0].place_t = 0.;
            }
        }
        if let Some((_, Some(last))) = lost.iter().find(|l| l.0 == k.slot) {
            let at = k.pos + Vec3::Y * 2.;
            let c = colour(&k, me);
            fx.burst(at, 26, [c[0] * 3. + 0.3, c[1] * 3. + 0.3, c[2] * 3. + 0.3], 9., 0.24, 0.5);
            sfx.pitched(Sfx::Pop, ears.volume(k.pos), if *last { 0.7 } else { 1. });
            if *last {
                // No second helping while they tumble
                k.safe_t = DOWN + 1.;
                k.spin_t = k.spin_t.max(DOWN);
            }
        }
    }
}

/// One of the balloons tied to a kart.
#[derive(Component)]
pub struct Balloon {
    slot: usize,
    i: u8,
    lean: Vec3,
    pace: Vec3,
    last: Vec3,
    size: f32,
}
/// Players are known by the colours of their cards, and the rest by their paint.
const CARDS: [u32; MAX_PLAYERS] = [0xFFC21A, 0x3FC1FF, 0xFF5FA2, 0x6BE36B];
fn colour(k: &Kart, me: Option<&Player>) -> [f32; 4] {
    hex(me.map_or(k.build.paint(), |p| CARDS[p.0]))
}
const STRING: f32 = 0.95;
fn balloon(c: [f32; 4]) -> Mesh {
    let mut m = Mb::new();
    let mid = STRING + 0.31;
    m.sq(Vec3::Y * mid, Vec3::new(0.255, 0.31, 0.255), (1., 1.), Quat::IDENTITY, c, 20);
    m.deform(0, |p| {
        // Drawn in towards the knot
        let k = smooth(mid + 0.07, STRING, p.y) * 0.42;
        Vec3::new(p.x * (1. - k), p.y, p.z * (1. - k))
    });
    m.cyl(Vec3::Y * (STRING - 0.06), Vec3::Y * (STRING + 0.03), 0.06, scale_col(c, 0.7), 8);
    m.finish(0.16, 0.);
    let mut s = Mb::new();
    s.tube(&(0..=6).map(|i| Vec3::new(0.03 * (i as f32 * 1.7).sin(), i as f32 / 6. * (STRING - 0.05), 0.)).collect::<Vec<_>>(), &[0.012], hex(0xF4F0E6), 4);
    s.finish(0.8, 0.);
    m.add(&s, &Transform::IDENTITY);
    m.packed()
}

/// Tie balloons to every kart that has just arrived.
pub fn tie(mut c: Commands, mut meshes: ResMut<Assets<Mesh>>, kit: Res<Kit>, battle: Res<Battle>, screen: Res<State<Screen>>, q: Query<(&Kart, Option<&Player>), Added<Kart>>) {
    if !battle.on || *screen.get() != Screen::Race {
        return;
    }
    for (k, me) in &q {
        let h = meshes.add(balloon(colour(k, me)));
        for i in 0..MOST {
            c.spawn((
                RacePart,
                Balloon { slot: k.slot, i, lean: Vec3::ZERO, pace: Vec3::ZERO, last: k.pos, size: 0. },
                Mesh3d(h.clone()),
                MeshMaterial3d(kit.solid.clone()),
                Transform::from_translation(k.pos).with_scale(Vec3::splat(0.01)),
            ));
        }
    }
}

/// They sway behind, and swell up as they are won.
pub fn float(time: Res<Time>, battle: Res<Battle>, karts: Query<&Kart>, mut q: Query<(&mut Balloon, &mut Transform, &mut Visibility)>) {
    let (dt, now) = (time.delta_secs().min(0.05), time.elapsed_secs());
    if dt <= 0. {
        return;
    }
    for (mut b, mut tr, mut vis) in &mut q {
        let Some(k) = karts.iter().find(|k| k.slot == b.slot) else {
            put(&mut vis, Visibility::Hidden);
            continue;
        };
        let have = battle.sides[k.slot].balloons;
        let on = b.i < have;
        b.size = if on { damp(b.size, 1., 7., dt) } else { 0. };
        put(&mut vis, if on { Visibility::Inherited } else { Visibility::Hidden });
        let turn = Quat::from_rotation_y(k.yaw);
        // Fanned out from the tail
        let fan = (b.i as f32 - (have.max(1) - 1) as f32 / 2.) * 0.74;
        let knot = k.pos + turn * Vec3::new(fan * 0.45, 0.8, 1.1);
        let vel = (knot - b.last) / dt;
        b.last = knot;
        let vel = if vel.length() > 70. { Vec3::ZERO } else { vel };
        let rest = turn * Vec3::new(fan * 1.15, 0., 0.3) - vel * 0.022 + Vec3::new((now * 1.9 + b.i as f32 * 2.).sin(), 0., (now * 1.6 + b.i as f32).cos()) * 0.07;
        let pull = (rest - b.lean) * 70. - b.pace * 7.;
        b.pace += pull * dt;
        let step = b.pace * dt;
        b.lean = (b.lean + step).clamp_length_max(1.6);
        tr.translation = knot;
        tr.rotation = Quat::from_rotation_arc(Vec3::Y, (Vec3::Y + b.lean).normalize());
        tr.scale = Vec3::splat(b.size.max(0.01));
    }
}
