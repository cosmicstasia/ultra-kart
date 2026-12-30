//! Arcade kart physics. No engine systems here, so it can be simulated in tests.
use crate::{items::Item, racers::*, track::*, util::*};
use bevy::prelude::*;

pub const BASE_SPEED: f32 = 29.;
pub const MAX_COINS: u8 = 10;
/// How many coins a knock costs.
const SPILL: u8 = 3;
const GRAVITY: f32 = 27.;
const RADIUS: f32 = 1.15;

#[derive(Clone, Copy, Default, Debug)]
pub struct Input {
    pub gas: f32,
    pub brake: f32,
    /// -1 left .. 1 right
    pub steer: f32,
    pub drift: bool,
    pub drift_pressed: bool,
    /// Pressed this frame, and still down.
    pub item: bool,
    pub item_held: bool,
    pub look_back: bool,
    /// Where to throw: 1 ahead, -1 behind, 0 wherever the item usually goes.
    pub aim: i8,
    /// In the air: 1 pulls up, -1 dives.
    pub lift: f32,
}

/// Things that happened this step, for sound, particles and rumble.
#[derive(Clone, Copy, Default, Debug)]
pub struct Events {
    pub hop: bool,
    /// A trailed item or sound wave intercepted a hit.
    pub block: bool,
    pub boost: bool,
    pub tier_up: bool,
    pub bump: f32,
    pub land: f32,
    pub trick: bool,
    pub hit: bool,
    pub shield_pop: bool,
    pub fell: bool,
    /// A slide took hold.
    pub slide: bool,
    /// Let go of a charged drift lined up with the road.
    pub clean: bool,
    /// Linked this drift to the last one.
    pub linked: bool,
    /// The wing opened.
    pub wing: bool,
    /// Flew through a hoop.
    pub hoop: bool,
    /// Thrown into the air by a vent or spring.
    pub launch: bool,
    /// Flattened by something heavy.
    pub squash: bool,
    /// Picked up a coin.
    pub coin: bool,
    /// Dropped this many coins on the road.
    pub spill: u8,
    /// The tow behind another kart paid out.
    pub draft: bool,
    pub surge: bool,
}

#[derive(Component, Clone)]
pub struct Kart {
    pub racer: usize,
    pub build: Build,
    pub stats: Stats,
    /// Grid slot, 0..8. Also picks the livery.
    pub slot: usize,
    pub input: Input,
    pub ev: Events,
    pub pos: Vec3,
    pub yaw: f32,
    /// Direction of travel; lags behind `yaw` when sliding.
    pub travel: f32,
    pub speed: f32,
    pub vy: f32,
    pub grounded: bool,
    /// Magnetic suspension, from ordinary tires to fully deployed coils.
    pub hover: f32,
    link_cooldown: f32,
    pub air: f32,
    pub s: f32,
    pub lat: f32,
    /// Total distance raced. Negative on the starting grid.
    pub progress: f32,
    pub steer: f32,
    pub drift_dir: f32,
    pub drift_charge: f32,
    drift_window: f32,
    /// Seconds in the current slide.
    pub drift_t: f32,
    /// Angle between where the kart points and where it is going, positive when sliding right.
    /// How far into a spin turn, 0 to 1.
    pub pivot: f32,
    pub slip: f32,
    /// Hugging the inside edge of a bend, which charges faster.
    pub apex: bool,
    /// Drifts linked in a row, and how long is left to link another.
    pub chain: u8,
    pub chain_t: f32,
    /// Helps hold the slide to the shape of the road.
    pub assist: bool,
    pub hop: f32,
    pub boost_t: f32,
    pub spin_t: f32,
    pub shield_t: f32,
    pub over_t: f32,
    pub slow_t: f32,
    pub safe_t: f32,
    pub respawn_t: f32,
    trick: bool,
    from_ramp: bool,
    pub trick_spin: f32,
    /// Flying on the wing.
    pub glide: bool,
    /// Smoothed nose-up or nose-down in flight, -1..1.
    pub lift: f32,
    pub knock: Vec3,
    pub offroad: bool,
    /// Depth of water at the wheels.
    pub wade: f32,
    pub item: Option<Item>,
    pub item_n: u8,
    /// A second item waiting behind the first.
    pub spare: Option<Item>,
    /// Dragging the item in hand behind the kart, as a guard.
    pub trail: bool,
    /// Untouchable and see-through.
    pub ghost_t: f32,
    /// Orbiting blades: time left and how many.
    pub blades_t: f32,
    pub blades: u8,
    /// Being reeled in towards the kart in this slot.
    pub tow: Option<usize>,
    pub tow_t: f32,
    /// Since an item was last thrown, for the driver's arm.
    pub throw_t: f32,
    pub roulette: f32,
    /// Handicap applied to the AI for difficulty and catch-up.
    pub pace: f32,
    pub finish: Option<f32>,
    pub rank: usize,
    /// Race time, which the track's machines keep to.
    pub clock: f32,
    /// Flattened for this long.
    pub squash_t: f32,
    /// Each coin in hand adds a little top speed.
    pub coins: u8,
    /// How far a tow behind another kart has built up, 0 to 1.
    pub draft: f32,
    /// How fast time runs for karts in this speed class. Everything a kart does scales with it, so
    /// every jump and bend that works in one class works in all.
    pub rush: f32,
    /// Since landing a blow on someone, for the driver to enjoy.
    pub gloat_t: f32,
    /// Something is coming, and is this many metres off.
    pub menace: Option<f32>,
    /// Real seconds left to intercept a locked Crown Comet.
    pub lock_on: Option<f32>,
}

/// Charge needed for each spark colour, and the boost each one is worth.
pub const TIERS: [f32; 3] = [0.8, 1.9, 3.2];
const TIER_BOOST: [f32; 4] = [0., 0.75, 1.35, 2.1];
/// How much of a difference in top speed reaches the road. Any more, and the fastest kart always wins.
const STRETCH: f32 = 0.5;
/// How far acceleration lengthens the boost out of a drift, which is where nimble karts earn their keep.
const KICK: f32 = 0.6;
/// What tread is worth on a road of sand, snow or dirt.
const LOOSE: f32 = 0.035;
pub const MAX_CHAIN: u8 = 5;

impl Kart {
    pub fn new(racer: usize, build: Build, track: &Track, slot: usize) -> Self {
        let (back, lat) = grid_slot(slot);
        let s = track.len - back;
        let pos = track.point(s, lat);
        let yaw = yaw_of(track.frame(s).tan);
        Self {
            racer,
            build,
            stats: stats(racer, &build),
            slot,
            input: default(),
            ev: default(),
            pos,
            yaw,
            travel: yaw,
            speed: 0.,
            vy: 0.,
            grounded: true,
            hover: 0.,
            link_cooldown: 0.,
            air: 0.,
            s,
            lat,
            progress: -back,
            steer: 0.,
            drift_dir: 0.,
            drift_charge: 0.,
            drift_window: 0.,
            drift_t: 0.,
            slip: 0.,
            pivot: 0.,
            apex: false,
            chain: 0,
            chain_t: 0.,
            assist: false,
            hop: 0.,
            boost_t: 0.,
            spin_t: 0.,
            shield_t: 0.,
            over_t: 0.,
            slow_t: 0.,
            safe_t: 0.,
            respawn_t: 0.,
            trick: false,
            from_ramp: false,
            trick_spin: 0.,
            glide: false,
            lift: 0.,
            knock: Vec3::ZERO,
            offroad: false,
            wade: 0.,
            item: None,
            item_n: 0,
            spare: None,
            trail: false,
            ghost_t: 0.,
            blades_t: 0.,
            blades: 0,
            tow: None,
            tow_t: 0.,
            throw_t: 9.,
            roulette: 0.,
            pace: 1.,
            finish: None,
            rank: slot + 1,
            clock: 0.,
            squash_t: 0.,
            coins: 0,
            draft: 0.,
            rush: 1.,
            gloat_t: 9.,
            menace: None,
            lock_on: None,
        }
    }

    pub fn tier(&self) -> usize {
        TIERS.iter().filter(|t| self.drift_charge >= **t).count()
    }
    /// Lose the slide and everything built up in it.
    pub fn spoil(&mut self) {
        self.drift_dir = 0.;
        self.drift_charge = 0.;
        self.drift_t = 0.;
        self.chain = 0;
        self.chain_t = 0.;
        self.apex = false;
    }
    pub fn boost(&mut self, t: f32) {
        self.boost_t = self.boost_t.max(t);
        self.ev.boost = true;
    }
    pub fn touch_pads(&mut self, t: &Track) {
        if self.grounded && (t.arena.is_none() || self.pos.y < 1.) && self.boost_t < 0.8 && t.pads.iter().any(|&(s, d)| {
            (0. ..5.).contains(&t.delta(s, self.s)) && (self.lat - d).abs() < 2.4
        }) {
            self.boost(1.1);
        }
    }

    pub fn boosting(&self) -> bool {
        self.boost_t > 0. || self.over_t > 0.
    }
    /// Where a trailed item hangs.
    pub fn guard_point(&self) -> Vec3 {
        self.pos - heading(self.yaw) * 1.75 + Vec3::Y * 0.45
    }
    /// Spend the trailed item on something arriving at `p` from behind.
    pub fn guard(&mut self, p: Vec3) -> bool {
        let to = p - self.pos;
        let behind = to.with_y(0.).normalize_or(Vec3::ZERO).dot(heading(self.yaw)) < -0.35;
        if !self.trail || !behind || (p.distance_squared(self.guard_point()) > 3.4 && to.length_squared() > 5.) {
            return false;
        }
        self.take_item();
        self.ev.block = true;
        true
    }
    /// Use up what is in hand, and bring the spare forward.
    pub fn take_item(&mut self) -> Option<Item> {
        let it = self.item;
        self.trail = false;
        self.item_n = self.item_n.saturating_sub(1);
        if self.item_n == 0 {
            self.item = self.spare.take();
            self.item_n = self.item.map_or(0, Item::uses);
        }
        it
    }
    /// Tilt of the wing and kart in a turn, for the camera and the model.
    pub fn banking(&self) -> f32 {
        if self.glide { self.steer * 0.5 } else { 0. }
    }
    /// Whatever the track's machines are doing to a kart here.
    fn machines(&mut self, track: &Track) {
        for m in &track.machines {
            let x = track.delta(m.s, self.s);
            if x.abs() > 9. || self.ghost_t > 0. || self.respawn_t > 0. {
                continue;
            }
            let b = track.beat(m, self.clock);
            let floor = track.point(m.s, m.d).y;
            let (off, up) = (self.lat - b.lat, self.pos.y - floor);
            let near = x.hypot(off) < Track::reach(m) + 0.5 && up < 1.2;
            match m.act {
                Act::Stomp(w) => {
                    const DEEP: f32 = 2.;
                    let (ox, oy) = (DEEP + RADIUS - x.abs(), w + RADIUS * 0.8 - off.abs());
                    if b.on < 0.6 || ox <= 0. || oy <= 0. || up > 3. {
                        continue;
                    }
                    if b.live && off.abs() < w && x.abs() < DEEP {
                        if self.hit() {
                            self.squash_t = 1.6;
                            self.ev.squash = true;
                        }
                        self.speed = 0.;
                    }
                    // Down, it is as good as a wall
                    let f = track.frame(m.s);
                    let n = if ox < oy { f.tan * x.signum() } else { f.right * off.signum() };
                    self.pos += n * ox.min(oy);
                    (self.s, self.lat) = track.locate(self.pos, self.s);
                    let into = -(heading(self.travel) * self.speed + self.knock).dot(n);
                    if into > 0. {
                        self.ev.bump = self.ev.bump.max(into);
                        self.speed *= 1. - (into / 40.).min(0.6) * self.stats.toss();
                        self.knock = n * (into * 0.55).min(11.);
                        self.spoil();
                    }
                }
                Act::Vent if b.live && near && self.vy < 6. => self.throw(13.),
                Act::Spring if near && self.vy <= 1. => {
                    // In an arena, up to the next floor
                    self.throw(if track.arena.is_some() { 19.2 } else { 11.5 });
                    self.boost(0.45);
                }
                Act::Flame | Act::Bolt if b.live && x.hypot(off) < Track::reach(m) + 0.3 && up < 3.2 => {
                    self.hit();
                }
                Act::Cross if b.live && x.abs() < CROSS.1 + 0.7 && off.abs() < CROSS.0 && up < 2.6 => {
                    if self.hit() {
                        self.knock = track.frame(m.s).right * 13.;
                    }
                }
                _ => {}
            }
        }
    }
    /// Slide along, or bounce off, the walls of an arena.
    fn walls(&mut self, a: &crate::arena::Arena) {
        let Some(out) = a.push(self.pos, RADIUS) else { return };
        // Coming down beside a ledge, ease away from it rather than jump
        self.pos += out.clamp_length_max(0.4);
        let n = out.normalize();
        let v = heading(self.travel) * self.speed + self.knock;
        let into = -v.dot(n);
        if into <= 0. {
            return;
        }
        self.ev.bump = self.ev.bump.max(into);
        let along = v + n * into;
        let loss = 1. - (into / 34.).min(0.55) * self.stats.toss();
        if along.length() > 4. && self.speed > 0. && into < along.length() * 1.8 {
            let turn = wrap_angle(yaw_of(along) - self.yaw);
            if turn.abs() < 1.6 {
                self.yaw += turn * 0.2;
            }
            self.travel = yaw_of(along);
            self.speed = along.length() * loss;
        } else {
            self.speed *= -0.25;
        }
        self.knock = n * (into * 0.4).min(7.);
        if into > 11. {
            self.spoil();
        }
    }
    /// Straight up, with time for a trick.
    fn throw(&mut self, v: f32) {
        self.vy = v;
        self.pos.y += 0.35;
        self.air = 0.;
        self.grounded = false;
        self.from_ramp = true;
        self.ev.launch = true;
    }
    /// Returns true if the hit landed.
    pub fn hit(&mut self) -> bool {
        if self.over_t > 0. || self.ghost_t > 0. || self.safe_t > 0. || self.spin_t > 0. || self.respawn_t > 0. {
            return false;
        }
        if self.shield_t > 0. {
            self.shield_t = 0.;
            self.safe_t = 0.6;
            self.ev.shield_pop = true;
            return false;
        }
        // Heavy karts shrug it off sooner, and hang on to more of their pace
        let toss = self.stats.toss();
        self.spin_t = 1.15 * toss;
        self.safe_t = 2.6;
        self.speed *= 0.25 / toss;
        self.boost_t = 0.;
        self.spoil();
        self.tow = None;
        self.trail = false;
        self.ev.hit = true;
        self.ev.spill = self.drop_coins();
        true
    }
    fn drop_coins(&mut self) -> u8 {
        let n = self.coins.min(SPILL);
        self.coins -= n;
        n
    }
    /// Pocket a coin, for a nudge of speed now and a higher top speed for as long as it is kept.
    pub fn collect(&mut self) {
        self.coins = (self.coins + 1).min(MAX_COINS);
        self.speed += 1.1;
        self.ev.coin = true;
    }
    /// Sitting in the hole another kart leaves in the air builds up a tow. `on` is whether there is one ahead.
    pub fn slipstream(&mut self, on: bool, dt: f32) {
        let on = on && self.grounded && self.drift_dir == 0. && !self.offroad && self.speed > 18. && !self.boosting();
        self.draft = (self.draft + if on { dt / 1.5 } else { -dt * 1.4 }).clamp(0., 1.);
        if self.draft >= 1. {
            self.draft = 0.;
            self.boost(1.1);
            self.ev.draft = true;
        }
    }

    pub fn step(&mut self, track: &Track, dt: f32) {
        let st = self.stats;
        let mut inp = self.input;
        for t in [
            &mut self.link_cooldown,
            &mut self.boost_t,
            &mut self.spin_t,
            &mut self.shield_t,
            &mut self.over_t,
            &mut self.slow_t,
            &mut self.safe_t,
            &mut self.trick_spin,
            &mut self.ghost_t,
            &mut self.blades_t,
            &mut self.tow_t,
            &mut self.squash_t,
        ] {
            *t = (*t - dt).max(0.);
        }
        self.throw_t += dt;
        // The celebration waits for the throwing arm, and for a trick or a spin to finish
        if self.gloat_t > 0. || self.throw_t > 0.4 && self.trick_spin <= 0. && self.spin_t <= 0. {
            self.gloat_t += dt;
        }
        self.clock += dt;
        self.hop = (self.hop - dt * 4.).max(0.);
        if self.blades_t <= 0. {
            self.blades = 0;
        }

        if self.respawn_t > 0. {
            self.hover = 0.;
            self.respawn_t -= dt;
            if let Some(a) = &track.arena {
                // Lowered into the arena wherever the battle has put it
                self.pos.y = a.floor(self.pos) + self.respawn_t.max(0.) * 1.6;
                self.speed = 0.;
                self.vy = 0.;
                self.knock = Vec3::ZERO;
                self.travel = self.yaw;
                self.grounded = true;
                (self.s, self.lat) = track.locate(self.pos, self.s);
                if self.respawn_t <= 0. {
                    self.pos.y = a.floor(self.pos);
                    self.safe_t = 1.8;
                }
                return;
            }
            let f = track.frame(self.s);
            self.lat = 0.;
            self.yaw = yaw_of(f.tan);
            self.travel = self.yaw;
            self.pos = f.pos + Vec3::Y * (self.respawn_t.max(0.) * 2.5);
            self.speed = 0.;
            self.vy = 0.;
            self.glide = false;
            self.grounded = true;
            if self.respawn_t <= 0. {
                self.safe_t = 1.5;
            }
            return;
        }
        if self.spin_t > 0. {
            inp = Input::default();
        }

        // --- Speed ---
        if !self.grounded {
            self.pivot = 0.;
        }
        let mut top = BASE_SPEED * mix(1., st.speed, STRETCH) * self.pace * (1. + 0.006 * self.coins as f32);
        if self.offroad && !self.boosting() && self.grounded {
            top *= st.offroad.min(0.92);
        }
        // Spray slows a kart a little, deep water a lot
        let wet = if self.over_t > 0. || !self.grounded { 0. } else { self.wade };
        // Loose ground is what chunky tires are for
        let tread = st.tread();
        top *= 1. - (0.06 * smooth(0.05, 0.3, wet) + 0.42 * smooth(0.35, 0.95, wet)) * (1. - 0.8 * tread);
        if self.slow_t > 0. {
            top *= 0.62;
        }
        let (carry, blow, bog) = if self.over_t > 0. { (0., 0., 1.) } else { track.zone(self.s, self.lat, self.clock) };
        if self.grounded && !self.offroad {
            top *= 1. + LOOSE * track.loose[track.at(self.s)] * (tread - 0.05) * (1. - self.hover.min(1.));
        }
        if self.grounded && !self.boosting() {
            top *= mix(bog, 1., tread);
        }
        if self.over_t > 0. {
            top *= 1.22;
        }
        if self.boost_t > 0. {
            top *= 1.32;
            self.speed = damp(self.speed, top, 5., dt);
        }
        if self.tow.is_some() {
            top *= 1.31;
            self.speed = damp(self.speed, top, 4., dt);
        }
        self.lift = damp(self.lift, if self.glide { inp.lift } else { 0. }, 5., dt);
        if self.glide {
            // The air carries the kart along; height trades against pace
            top *= 0.98 + if self.lift < 0. { -0.17 * self.lift } else { -0.13 * self.lift };
            self.speed = damp(self.speed, top, if self.spin_t > 0. { 0.4 } else { 1.5 }, dt);
        }
        let gas = if self.boost_t > 0. { 1. } else { inp.gas };
        if self.grounded {
            if gas > 0.05 && self.speed < top {
                let x = (self.speed / top).max(0.);
                self.speed = (self.speed + 19. * st.accel * gas * (1.05 - x.powf(1.6)) * dt).min(top);
            }
            if self.speed > top {
                // The heavier the kart, the longer it carries what a boost gave it
                self.speed = damp(self.speed, top, if self.offroad || wet > 0.35 { 3. } else { 1.6 * st.toss().powf(0.6) }, dt);
            }
            // Gas and brake together, with the wheel over, spin the kart round on the spot
            self.pivot = damp(self.pivot, (inp.gas > 0.6 && inp.brake > 0.6 && inp.steer.abs() > 0.3 && self.boost_t <= 0. && self.drift_dir == 0. && self.speed > -3.) as i32 as f32, 14., dt);
            if self.pivot > 0.5 {
                self.speed = if self.speed > 6. { self.speed - 38. * dt } else { damp(self.speed, 3.2, 8., dt) };
            } else if inp.brake > 0.05 && gas < 0.9 {
                if self.speed > 0.5 {
                    self.speed = (self.speed - 38. * inp.brake * dt).max(0.);
                } else {
                    self.speed = (self.speed - 14. * inp.brake * dt).max(-9.);
                }
            } else if gas < 0.05 {
                self.speed = damp(self.speed, 0., 0.7, dt);
            }
            let f = track.frame(self.s);
            let rise = match &track.arena {
                Some(a) => -heading(self.travel).dot(a.normal(self.pos)),
                None => f.grade * heading(self.travel).dot(f.tan),
            };
            self.speed -= rise * 7. * dt;
        }

        // --- Steering and drifting ---
        self.steer = damp(self.steer, inp.steer, 11., dt);
        if inp.drift_pressed {
            if self.grounded {
                self.hop = 1.;
                self.ev.hop = true;
                self.drift_window = 0.4;
            } else if self.from_ramp && !self.trick {
                self.trick = true;
                self.trick_spin = 0.55;
                self.ev.trick = true;
            }
        }
        self.drift_window -= dt;
        self.chain_t = (self.chain_t - dt).max(0.);
        if self.chain_t <= 0. && self.drift_dir == 0. {
            self.chain = 0;
        }
        let road = track.frame(self.s);
        if self.drift_dir == 0.
            && inp.drift
            && (self.drift_window > 0. || self.assist)
            && inp.steer.abs() > 0.25
            && self.speed > 12.
            && self.grounded
            && self.hop < 0.35
        {
            self.drift_dir = inp.steer.signum();
            self.drift_t = 0.;
            self.ev.slide = true;
            // Swinging straight from one drift into the next starts it part charged
            self.ev.linked = self.chain_t > 0. && self.chain > 0;
            self.drift_charge = if self.ev.linked { 0.22 * self.chain as f32 } else { 0. };
        }
        if self.drift_dir != 0. {
            let before = self.tier();
            self.drift_t += dt;
            if self.speed < 9. {
                self.spoil();
            } else if !inp.drift {
                let mut t = TIER_BOOST[before] * mix(1., st.accel, KICK);
                let chain = self.chain;
                self.spoil();
                if t > 0. {
                    // Straightening up along the road carries more speed out of the bend
                    let out = wrap_angle(self.yaw - yaw_of(track.frame(self.s + self.speed * 0.25).tan));
                    if out.abs() < 0.3 && !self.offroad && track.arena.is_none() {
                        t *= 1.35;
                        self.ev.clean = true;
                    }
                    self.chain = (chain + 1).min(MAX_CHAIN);
                    self.chain_t = 1.3;
                    self.boost(t);
                }
            } else if self.grounded {
                let inward = (self.steer * self.drift_dir).clamp(-1., 1.);
                let room = road.hw - self.lat * self.drift_dir;
                self.apex = !self.offroad && room < 2.6 && road.curv * self.drift_dir > 0.006;
                // The harder the slide is held, the faster it charges. Running wide barely does.
                let angle = (self.slip * self.drift_dir / 0.4).clamp(0., 1.);
                let hold = 0.38 + 0.75 * angle + 0.3 * inward.max(0.);
                let gain = if self.offroad { hold * tread.max(0.) } else { hold * if self.apex { 1.45 } else { 1. } };
                self.drift_charge += dt * gain * mix(1., st.handling, 1.1) * (1. + 0.18 * self.hover);
                self.ev.tier_up |= self.tier() > before;
            }
        }
        let rate = if self.drift_dir != 0. {
            // Steering in tightens the arc, steering out opens it until the kart runs almost straight
            let inward = self.steer * self.drift_dir;
            let bite = if inward > 0. { mix(0.8, 1.85, inward) } else { mix(0.8, 0.12, -inward) };
            let mut rate = self.drift_dir * bite * st.handling;
            if self.assist && track.arena.is_none() {
                let off = wrap_angle(self.travel - yaw_of(road.tan));
                let want = road.curv * self.speed + off * 1.4 - (self.lat / road.hw) * 0.5;
                rate = mix(rate, want.clamp(-2.2, 2.2), 0.5);
            }
            rate * smooth(-0.12, 0.16, self.drift_t)
        } else {
            let bite = (self.speed.abs() / 9.).min(1.) * mix(1.75, 1.15, (self.speed / 32.).clamp(0., 1.));
            let rate = self.steer * bite * st.handling * if self.speed < 0. { -1. } else { 1. };
            mix(rate, self.steer * 3.7 * st.handling, self.pivot * smooth(15., 8., self.speed))
        };
        self.yaw -= rate * dt * if self.grounded { 1. } else if self.glide { 0.72 } else { 0.45 };
        let grip = match (self.grounded, self.spin_t > 0., self.drift_dir != 0.) {
            (false, ..) => if self.glide { 3.2 } else { 1.2 },
            (_, true, _) => 1.5,
            (_, _, true) => 3.6,
            _ => {
                if self.offroad {
                    5. + 4. * tread
                } else if track.ice[track.at(self.s)] && !self.boosting() {
                    2.6 + 5. * tread
                } else {
                    11.
                }
            }
        };
        let slip = wrap_angle(self.yaw - self.travel);
        self.travel += slip * (1. - (-grip * dt).exp());
        self.slip = -wrap_angle(self.yaw - self.travel);

        // --- Move ---
        self.pos += (heading(self.travel) * self.speed + self.knock) * dt;
        // Belts carry karts along, and wind pushes hardest on those in the air
        self.pos += (road.tan * if self.grounded { carry } else { 0. } + road.right * blow * st.toss() * if self.grounded { 1. } else { 1.5 }) * dt;
        self.knock *= (-5. * dt).exp();
        let (s, d) = track.locate(self.pos, self.s);
        let was = self.s;
        self.progress += track.delta(self.s, s);
        (self.s, self.lat) = (s, d);
        self.hover = track.hover(s);
        let f = track.frame(s);
        let limit = f.hw + track.shoulder - RADIUS;
        if self.glide {
            // Crosswinds keep fliers over the way ahead
            let over = self.lat.abs() - (track.airspace(s) - RADIUS);
            if over > 0. {
                let push = -self.lat.signum() * over * (4. * dt).min(1.);
                self.pos += f.right * push;
                self.lat += push;
                self.travel += wrap_angle(yaw_of(f.tan) - self.travel) * (2.2 * dt).min(1.);
                self.yaw += wrap_angle(yaw_of(f.tan) - self.yaw) * (1.6 * dt).min(1.);
            }
            for h in &track.hoops {
                let (a, b) = (track.delta(was, h.0), track.delta(self.s, h.0));
                let c = track.hoop(h);
                if a > 0. && b <= 0. && a < 9. && (self.pos + Vec3::Y * 0.6 - c).with_y(0.).length().hypot(self.pos.y + 0.6 - c.y) < HOOP_R + 0.5 {
                    self.boost(0.9);
                    self.ev.hoop = true;
                }
            }
        }
        let deck = f.deck(self.lat);
        if f.rail && !track.gap[track.at(s)] && self.lat.abs() > limit && self.pos.y > deck - 3. {
            let side = self.lat.signum();
            self.pos -= f.right * (self.lat - side * limit);
            self.lat = side * limit;
            let v = heading(self.travel) * self.speed + self.knock;
            let into = v.dot(f.right) * side;
            if into > 0. {
                self.ev.bump = self.ev.bump.max(into);
                // Slide along the rail, losing pace for how squarely it was struck.
                let along = v.dot(f.tan);
                let loss = 1. - (into / 34.).min(0.55) * st.toss();
                if along.abs() > 2. && self.speed > 0. {
                    let turn = wrap_angle(yaw_of(f.tan * along.signum()) - self.yaw);
                    if turn.abs() < 1.6 {
                        self.yaw += turn * 0.35;
                    }
                    self.travel = yaw_of(f.tan * along.signum());
                    self.speed = along.abs() * loss;
                } else {
                    self.speed *= -0.25;
                }
                self.knock = -f.right * side * (into * 0.45).min(7.);
                if into > 9. {
                    self.spoil();
                }
            }
        }
        // The wall down the middle of a split road
        if let Some((at, half)) = track.divider(self.s).filter(|_| self.ghost_t <= 0.) {
            let off = self.lat - at;
            let room = half + RADIUS;
            if off.abs() < room {
                let side = if off < 0. { -1. } else { 1. };
                let push = side * room - off;
                self.pos += f.right * push;
                self.lat += push;
                let into = -(heading(self.travel) * self.speed + self.knock).dot(f.right) * side;
                if into > 0. {
                    self.ev.bump = self.ev.bump.max(into);
                    self.speed *= 1. - (into / 40.).min(0.5) * st.toss();
                    let turn = wrap_angle(yaw_of(f.tan) - self.travel);
                    if turn.abs() < 1.5 {
                        self.travel += turn;
                        self.yaw += turn * 0.35;
                    }
                    self.knock = f.right * side * (into * 0.4).min(6.);
                    if into > 9. {
                        self.spoil();
                    }
                }
            }
        }
        // Road blocks shove karts aside
        for &(bs, bd) in &track.blocks {
            let x = track.delta(bs, self.s);
            if x.abs() > 4. || self.ghost_t > 0. || self.pos.y > deck + 3.5 {
                continue;
            }
            let c = track.point(bs, bd);
            let away = (self.pos - c).with_y(0.);
            let l = away.length().max(1e-3);
            if l < BLOCK_R + 0.8 {
                let n = away / l;
                self.pos += n * (BLOCK_R + 0.8 - l);
                let into = -(heading(self.travel) * self.speed + self.knock).dot(n);
                if into > 0. {
                    self.ev.bump = self.ev.bump.max(into);
                    self.speed *= 1. - (into / 40.).min(0.6) * self.stats.toss();
                    self.knock = n * (into * 0.55).min(11.);
                    self.spoil();
                }
            }
        }
        if let Some(a) = &track.arena {
            self.walls(a);
            (self.s, self.lat) = track.locate(self.pos, self.s);
        }
        self.machines(track);
        self.offroad = self.lat.abs() > f.hw + 0.5;

        // --- Vertical ---
        let ground = track.floor(self.pos, self.s, self.lat).filter(|g| self.pos.y > g - 2.);
        match ground {
            Some(g) if self.grounded && self.pos.y - g < 0.3 + self.hover * 0.65 => {
                let climb = (g - self.pos.y) / dt;
                self.vy = damp(self.vy, climb.clamp(-14., 14.), 30., dt);
                self.pos.y = g;
                self.air = 0.;
                // Any ledge will do for a trick in an arena
                self.from_ramp = track.arena.is_some() && g > 1. || track.ramp_height(self.s, self.lat) > 0.6;
            }
            g => {
                self.grounded = false;
                self.air += dt;
                let flight = track.flight(self.s);
                if !self.glide && self.air > 0.1 && flight.is_some_and(|x| x.1 > 12.) {
                    self.glide = true;
                    self.ev.wing = true;
                    // A slide held off the edge pays out now
                    let t = TIER_BOOST[self.tier()] * mix(1., st.accel, KICK);
                    self.spoil();
                    if t > 0. {
                        self.boost(t);
                    }
                }
                if self.glide {
                    let want = match flight {
                        // Tumbling: the wing only slows the drop
                        _ if self.spin_t > 0. => -6.,
                        Some((done, left)) => {
                            let reach = 4.4 * smooth(4., 35., done) * smooth(10., 55., left);
                            let goal = f.pos.y + track.cruise(self.s) + self.lift * reach;
                            (f.grade * self.speed + (goal - self.pos.y) * 1.9).clamp(-15., 9.)
                        }
                        None => -7.,
                    };
                    self.vy = damp(self.vy, want, 4., dt);
                } else {
                    self.vy -= GRAVITY * track.gravity * dt;
                }
                self.pos.y += self.vy * dt;
                if self.vy > 0. && track.arena.as_ref().and_then(|a| a.ceiling(self.pos)).is_some_and(|c| self.pos.y > c - 1.6) {
                    self.vy = 0.;
                }
                if let Some(g) = g
                    && self.pos.y <= g
                {
                    self.pos.y = g;
                    self.grounded = true;
                    self.glide = false;
                    if self.air > 0.25 {
                        self.ev.land = -self.vy;
                    }
                    self.vy = 0.;
                    if self.trick {
                        self.boost(1.);
                    }
                    self.trick = false;
                    self.from_ramp = false;
                }
            }
        }
        if self.pos.y < deck - 9. {
            // Set down on the far side of whatever was missed
            let mut skipped = 0.;
            if let Some(e) = track.past_gap(self.s) {
                skipped = (track.delta(self.s, e) - 14.).max(0.);
                self.progress += track.delta(self.s, e + 3.);
                self.s = (e + 3.).rem_euclid(track.len);
            }
            // Falling out of a flight must not be quicker than flying it
            self.respawn_t = 1.1 + skipped / 27.;
            self.tow = None;
            self.glide = false;
            self.ev.fell = true;
            self.drop_coins();
            self.draft = 0.;
            self.spoil();
            self.boost_t = 0.;
            self.knock = Vec3::ZERO;
        }
    }
}

/// Push overlapping karts apart, heavier ones moving less.
pub fn collide(a: &mut Kart, b: &mut Kart) {
    let d = b.pos - a.pos;
    // On a bank, two neighbours can be nearly two metres apart vertically.
    // Keep the normal height limit between decks and against airborne karts.
    let height = if a.hover > 0.8 && b.hover > 0.8 && a.grounded && b.grounded { 2.25 } else { 1.6 };
    if d.y.abs() > height || a.respawn_t > 0. || b.respawn_t > 0. || a.ghost_t > 0. || b.ghost_t > 0. {
        return;
    }
    let d = d.with_y(0.);
    let l = d.length();
    let min = RADIUS * 1.75;
    if l > min || l < 1e-3 {
        return;
    }
    let n = d / l;
    let (wa, wb) = (a.stats.weight, b.stats.weight);
    let share = wb / (wa + wb);
    a.pos -= n * (min - l) * share;
    b.pos += n * (min - l) * (1. - share);
    if a.over_t > 0. && b.over_t <= 0. {
        b.hit();
    } else if b.over_t > 0. && a.over_t <= 0. {
        a.hit();
    }
    let rel = (heading(a.travel) * a.speed - heading(b.travel) * b.speed + a.knock - b.knock).dot(n);
    // Flux Link rewards a glancing pass, never a ram. Both coils have
    // to recharge before either driver can start another link.
    let ready = |k: &Kart| k.hover > 0.8 && k.link_cooldown <= 0. && k.grounded
        && k.speed > 14. && k.over_t <= 0. && k.spin_t <= 0. && k.squash_t <= 0.
        && !k.offroad && heading(k.travel).dot(n).abs() < 0.68;
    if rel > 0. && ready(a) && ready(b) && heading(a.travel).dot(heading(b.travel)) > 0.6 {
        a.knock -= n * 1.5;
        b.knock += n * 1.5;
        for k in [a, b] {
            k.boost(0.65);
            k.link_cooldown = 1.5;
            k.ev.surge = true;
        }
        return;
    }
    if rel > 0. {
        let k = (rel * 0.7 + 1.5).min(11.);
        a.knock -= n * k * share * 1.4;
        b.knock += n * k * (1. - share) * 1.4;
        a.ev.bump = a.ev.bump.max(k * 0.8);
        b.ev.bump = b.ev.bump.max(k * 0.8);
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::{ai, track::{Does, TRACKS}};

    #[test]
    fn hover_rail_catches_a_kart_on_the_low_side() {
        let t = Track::new(23);
        let s = 275.;
        let f = t.frame(s);
        assert!(f.rail && f.bank < -0.9);
        let mut k = Kart::new(0, RACERS[0].build, &t, 0);
        k.s = s;
        k.lat = f.hw - RADIUS + 0.1;
        k.pos = t.point(s, k.lat);
        k.yaw = yaw_of(f.right);
        k.travel = k.yaw;
        k.speed = 25.;
        k.step(&t, 1. / 120.);
        assert!(k.grounded && k.ev.bump > 0. && k.lat <= t.frame(k.s).hw - RADIUS + 0.01);
    }

    #[test]
    fn flux_link_needs_a_side_pass_and_charged_coils() {
        let t = Track::new(2);
        let mut a = Kart::new(0, RACERS[0].build, &t, 0);
        a.pos = Vec3::ZERO;
        a.speed = 27.;
        a.travel = -0.15;
        a.hover = 1.;
        let mut b = a.clone();
        b.travel = 0.;
        b.pos = Vec3::new(1.8, -1.72, 0.);
        let mut rear = b.clone();
        rear.pos = Vec3::NEG_Z * 1.8;
        rear.speed = 19.;
        collide(&mut a.clone(), &mut rear);
        assert!(!rear.ev.surge);
        for i in 0..3 {
            let mut other = b.clone();
            match i {
                0 => other.hover = 0.,
                1 => other.grounded = false,
                _ => other.travel = std::f32::consts::PI,
            }
            collide(&mut a.clone(), &mut other);
            assert!(!other.ev.surge);
        }
        let fresh = b.clone();
        collide(&mut a, &mut b);
        assert!(a.ev.surge && b.ev.surge && a.boosting() && b.boosting());
        let mut next = fresh;
        a.knock = Vec3::ZERO;
        collide(&mut a, &mut next);
        assert!(!next.ev.surge);
    }

    /// A lone AI kart must lap every track quickly and without getting stuck.
    #[test]
    fn ai_laps_every_track() {
        let times = std::thread::scope(|s| {
            let runs: Vec<_> = (0..TRACKS.len()).map(|i| s.spawn(move || laps(i, 0., 1., 0.8))).collect();
            runs.into_iter().map(|j| j.join().unwrap()).collect::<Vec<_>>()
        });
        for cup in crate::tracks::CUPS {
            let mut medians = cup.tracks.map(|i| times[i]);
            medians.sort_by(f32::total_cmp);
            assert!(medians[3] < medians[0] * 1.13, "{} uneven lap times {medians:?}", cup.name);
        }
    }
    /// With the tide in, they must also find the dry way round.
    #[test]
    fn ai_laps_with_the_tide_in() {
        std::thread::scope(|s| {
            for i in (0..TRACKS.len()).filter(|i| !TRACKS[*i].tidal.is_empty()) {
                for x in [1.5, 2.9] {
                    s.spawn(move || laps(i, x, 1., 0.8));
                }
            }
        });
    }
    /// Hazards keep their own time, so faster and slower classes meet them differently.
    #[test]
    fn ai_laps_in_every_class() {
        std::thread::scope(|s| {
            for i in 0..TRACKS.len() {
                for (rush, level) in [(0.8, 0.2), (0.9, 0.5), (1.22, 1.)] {
                    s.spawn(move || laps(i, 0., rush, level));
                }
            }
        });
    }
    fn laps(i: usize, sea: f32, rush: f32, level: f32) -> f32 {
        let mut times = Vec::new();
        {
            let t = Track::new(i);
            let tide = if sea > 0. { t.sea(sea, 3.) } else { -99. };
            for racer in 0..RACERS.len() {
                let mut k = Kart::new(racer, RACERS[racer].build, &t, racer % 8);
                k.rush = rush;
                let mut brain = ai::Brain::new(racer as u32, level);
                let mut soaked = 0;
                let (mut time, mut falls, mut bumps, mut drifts, mut tiers) = (0., 0, 0, 0, 0);
                while k.progress < 2. * t.len {
                    k.ev = default();
                    let was = k.drift_dir;
                    let see = ai::Sight { hazards: ai::hazards(&t, &k, time, &[]), tide, ..default() };
                    k.input = ai::drive(&mut brain, &k, &t, &see, rush / 60.);
                    k.clock = time;
                    k.wade = (tide - k.pos.y).max(0.);
                    soaked += (k.wade > 0.5) as i32;
                    k.step(&t, rush / 120.);
                    falls += k.ev.fell as i32;
                    k.input.drift_pressed = false;
                    k.step(&t, rush / 120.);
                    falls += k.ev.fell as i32;
                    k.touch_pads(&t);
                    bumps += (k.ev.bump > 9.) as i32;
                    drifts += (was == 0. && k.drift_dir != 0.) as i32;
                    tiers += k.ev.tier_up as i32;
                    time += 1. / 60.;
                    assert!(time < 160. / rush, "{} {} stuck at s={} lat={}", t.def().name, racer, k.s, k.lat);
                }
                times.push(time * 0.5);
                println!("{:14} racer {racer} lap {:.1}s falls {falls} bumps {bumps} drifts {drifts} tiers {tiers} tide {sea} wet {:.1}s", t.def().name, time / 2., soaked as f32 / 60.);
                assert!(soaked < 90, "{racer} spent {soaked} ticks in deep water");
                assert!(falls <= 1 && (tiers > 0 || level < 0.5) && bumps < 9, "{} {racer}: {falls} falls, {tiers} tiers, {bumps} bumps", t.def().name);
            }
        }
        times.sort_by(f32::total_cmp);
        let median = (times[(times.len() - 1) / 2] + times[times.len() / 2]) / 2.;
        println!("median {i} {median:.2}");
        median
    }

    #[test]
    fn reversing_over_the_line_does_not_grant_a_lap() {
        let t = Track::new(0);
        let mut k = Kart::new(0, RACERS[0].build, &t, 0);
        k.input.brake = 1.;
        for _ in 0..600 {
            k.step(&t, 1. / 60.);
        }
        assert!(k.progress < -7.);
    }

    #[test]
    fn a_slow_kart_that_drops_into_a_gap_carries_on_beyond_it() {
        for i in 0..TRACKS.len() {
            let t = Track::new(i);
            let Some(g) = t.gap.iter().position(|g| *g) else { continue };
            let mut k = Kart::new(0, RACERS[0].build, &t, 0);
            k.s = (g - 9) as f32 * t.ds;
            k.lat = 0.;
            k.pos = t.point(k.s, 0.);
            k.yaw = yaw_of(t.frame(k.s).tan);
            k.travel = k.yaw;
            k.input.gas = 0.35;
            k.speed = 4.;
            k.pace = 0.3;
            let (mut fell, start) = (false, k.progress);
            for _ in 0..2400 {
                k.ev = default();
                k.step(&t, 1. / 120.);
                // Over a flight, the wing may carry even a crawling kart across
                fell |= k.ev.fell || k.ev.wing;
                if fell && k.grounded && k.progress > start + 20. {
                    break;
                }
            }
            assert!(fell && k.progress > start + 20. && k.grounded, "{} {fell} {} {} {}", t.def().name, k.progress - start, k.grounded, k.glide);
        }
    }

    /// Fly every flight with fixed controls, optionally hit halfway. Returns
    /// (falls, hoops, seconds in the air, highest point above the road's line).
    fn fly(i: usize, racer: usize, g: (f32, f32), lift: f32, steer: f32, hit: bool) -> (u32, u32, f32, f32) {
        let t = Track::new(i);
        let mut k = Kart::new(0, RACERS[racer].build, &t, 0);
        k.s = g.0 - 40.;
        k.lat = 0.;
        k.pos = t.point(k.s, 0.);
        k.yaw = yaw_of(t.frame(k.s).tan);
        k.travel = k.yaw;
        k.input.gas = 1.;
        k.speed = 24.;
        let (mut falls, mut hoops, mut air, mut top, mut struck) = (0, 0, 0f32, 0f32, false);
        for _ in 0..3600 {
            k.ev = default();
            // Steer along the road, plus a constant pull
            let off = wrap_angle(yaw_of(t.frame(k.s + 8.).tan) - k.yaw);
            k.input.steer = if k.glide { (steer - off * 1.5).clamp(-1., 1.) } else { (-off * 3. - k.lat * 0.15).clamp(-1., 1.) };
            k.input.lift = lift;
            if hit && !struck && t.flight(k.s).is_some_and(|f| f.0 > f.1) {
                struck = true;
                k.hit();
            }
            k.step(&t, 1. / 120.);
            falls += k.ev.fell as u32;
            hoops += k.ev.hoop as u32;
            if k.glide {
                air += 1. / 120.;
                top = top.max(k.pos.y - t.point(k.s, 0.).y);
            }
            if t.delta(g.0 + g.1 + 40., k.s) > 0. && k.grounded && air > 0.5 {
                break;
            }
        }
        assert!(k.grounded && !k.glide, "{} never landed", t.def().name);
        (falls, hoops, air, top)
    }

    #[test]
    fn flights_land_whatever_the_player_does() {
        let mut bad = vec![];
        for i in 0..TRACKS.len() {
            for g in Track::new(i).glides {
                for racer in 0..RACERS.len() {
                    for (lift, steer) in [(0., 0.), (1., 0.), (-1., 0.), (0., 1.), (0., -1.), (1., 1.), (-1., -1.)] {
                        let (falls, hoops, air, top) = fly(i, racer, g, lift, steer, false);
                        if racer == 0 {
                            println!("{:14} lift {lift} steer {steer} falls {falls} hoops {hoops} air {air:.1}s top {top:.1}", TRACKS[i].name);
                        }
                        if falls > 0 || air <= 2. {
                            bad.push(format!("{} racer {racer} lift {lift} steer {steer}: falls {falls} air {air}", TRACKS[i].name));
                        }
                    }
                    // Being hit in the air costs height, and at worst one rescue
                    assert!(fly(i, racer, g, 0., 0., true).0 <= 1);
                }
            }
        }
        assert!(bad.is_empty(), "{bad:#?}");
    }

    #[test]
    fn blocks_are_solid() {
        let t = Track::new(0);
        let (s, d) = t.blocks[0];
        let mut k = Kart::new(0, RACERS[0].build, &t, 0);
        k.s = s - 20.;
        k.lat = d;
        k.pos = t.point(k.s, d);
        k.yaw = yaw_of(t.point(s, d) - k.pos);
        k.travel = k.yaw;
        k.input.gas = 1.;
        k.speed = 28.;
        let mut hit = 0f32;
        for _ in 0..240 {
            k.ev = default();
            k.step(&t, 1. / 120.);
            hit = hit.max(k.ev.bump);
            assert!((k.pos - t.point(s, d)).with_y(0.).length() > BLOCK_R);
        }
        assert!(hit > 10.);
    }

    /// Every machine must do its job to a kart waiting under it, and leave a fair chance to pass.
    #[test]
    fn machines_work_and_can_be_passed() {
        let mut bad = vec![];
        for i in 0..TRACKS.len() {
            let t = Track::new(i);
            for (n, m) in t.machines.iter().enumerate() {
                let who = format!("{} machine {n} {:?}", TRACKS[i].name, m.act);
                let mut k = Kart::new(0, RACERS[0].build, &t, 0);
                let (mut got, mut live, mut ticks) = (false, 0, 0);
                while (ticks as f32) < m.every * 120. {
                    k.clock = ticks as f32 / 120.;
                    if !got {
                        (k.s, k.lat, k.pos, k.speed, k.vy, k.grounded) = (m.s, m.d, t.point(m.s, m.d), 0., 0., true);
                        k.ev = default();
                        k.step(&t, 1. / 120.);
                        got = match m.act {
                            Act::Stomp(_) => k.ev.squash && k.ev.hit,
                            Act::Vent | Act::Spring => k.ev.launch && k.vy > 5.,
                            Act::Flame | Act::Bolt | Act::Cross => k.ev.hit,
                        };
                    }
                    let b = t.beat(m, k.clock);
                    // What has crossed the road is out of the way
                    live += ((b.live || b.on > 0.6) && b.lat.abs() < CROSS.0 + t.hw[t.at(m.s)]) as i32;
                    ticks += 1;
                }
                let share = live as f32 / ticks as f32;
                if !got || (m.act != Act::Spring && share > 0.75) || !t.rail[t.at(m.s)] && matches!(m.act, Act::Cross) {
                    bad.push(format!("{who}: worked {got}, in the way {share:.2}"));
                }
            }
        }
        assert!(bad.is_empty(), "{bad:#?}");
    }

    #[test]
    fn zones_push_and_drag() {
        for i in 0..TRACKS.len() {
            let t = Track::new(i);
            for z in &t.zones {
                let s = z.from + t.delta(z.from, z.to) / 2.;
                let lat = (z.lat.0 + z.lat.1) * t.frame(s).hw / 2.;
                // Wind comes in gusts, so look over a while
                let felt = (0..600).map(|c| t.zone(s, lat, c as f32 / 20.)).fold((0f32, 0f32, 1f32), |a, b| (a.0.max(b.0.abs()), a.1.max(b.1.abs()), a.2.min(b.2)));
                let ok = match z.does {
                    Does::Belt(_) => felt.0 > 1.,
                    Does::Wind(_) => felt.1 > 1.,
                    Does::Bog(k) => felt.2 <= k,
                };
                assert!(ok, "{} {:?} {felt:?}", TRACKS[i].name, z.does);
            }
        }
    }

    #[test]
    fn falling_off_the_skyway_respawns_on_the_road() {
        let t = Track::new(2);
        let gap = (0..t.n).find(|i| !t.rail[*i]).unwrap() + 20;
        let mut k = Kart::new(0, RACERS[0].build, &t, 0);
        k.s = gap as f32 * t.ds;
        k.lat = 0.;
        k.pos = t.point(k.s, 0.);
        // Aim square at the unguarded edge
        k.yaw = yaw_of(t.frame(k.s).right);
        k.travel = k.yaw;
        k.input.gas = 1.;
        let mut fell = false;
        for _ in 0..600 {
            k.ev = default();
            k.step(&t, 1. / 120.);
            fell |= k.ev.fell;
            if fell && k.respawn_t <= 0. {
                break;
            }
        }
        assert!(fell && k.respawn_t <= 0. && k.lat.abs() < 0.5 && k.grounded);
        assert!((k.pos.y - t.ground(k.s, k.lat).unwrap()).abs() < 0.5);
    }

    /// Drift round a made-up bend with a fixed amount of steering and report charge, turn and boost.
    fn slide(steer: f32, secs: f32) -> (Kart, f32) {
        let t = Track::new(0);
        let mut k = Kart::new(0, RACERS[0].build, &t, 0);
        k.speed = 28.;
        k.input = Input { gas: 1., steer: 1., drift: true, drift_pressed: true, ..default() };
        let from = k.yaw;
        let mut turned = 0.;
        for i in 0..(secs * 120.) as i32 {
            k.ev = default();
            let was = k.yaw;
            // Held on the road, since only the slide is of interest
            (k.pos, k.s, k.lat) = (t.point(40., 0.), 40., 0.);
            k.step(&t, 1. / 120.);
            turned -= wrap_angle(k.yaw - was);
            k.input.drift_pressed = false;
            if i > 40 {
                k.input.steer = steer;
            }
        }
        assert!(k.drift_dir == 1. && from.is_finite());
        (k, turned)
    }

    #[test]
    fn steering_shapes_a_drift_and_holding_it_tight_pays() {
        let (tight, a) = slide(1., 2.);
        let (mid, b) = slide(0., 2.);
        let (wide, c) = slide(-1., 2.);
        assert!(a > b * 1.4 && b > c * 1.8, "turned {a} {b} {c}");
        assert!(tight.drift_charge > mid.drift_charge * 1.5 && mid.drift_charge > wide.drift_charge, "{} {} {}", tight.drift_charge, mid.drift_charge, wide.drift_charge);
        assert!(tight.tier() > wide.tier() && tight.tier() >= 2);
    }

    #[test]
    fn clean_exits_and_linked_drifts_are_rewarded() {
        let t = Track::new(0);
        let (mut k, _) = slide(1., 2.);
        let mut messy = k.clone();
        let along = yaw_of(t.frame(47.).tan);
        for (k, off) in [(&mut k, 0.), (&mut messy, 0.9)] {
            (k.yaw, k.travel) = (along + off, along + off);
            k.input.drift = false;
            k.ev = default();
            k.step(&t, 1. / 120.);
        }
        assert!(k.ev.clean && !messy.ev.clean && k.boost_t > messy.boost_t * 1.3 && k.chain == 1);
        k.input = Input { gas: 1., steer: -1., drift: true, drift_pressed: true, ..default() };
        let mut linked = false;
        for _ in 0..60 {
            k.ev = default();
            k.step(&t, 1. / 120.);
            linked |= k.ev.linked;
            k.input.drift_pressed = false;
        }
        assert!(linked && k.drift_dir == -1. && k.drift_charge > 0.2);
        // Too late to link
        k.spoil();
        assert_eq!(k.chain, 0);
    }

    #[test]
    fn coins_add_speed_and_are_knocked_out() {
        let t = Track::new(0);
        let top = |coins| {
            let mut k = Kart::new(0, RACERS[0].build, &t, 0);
            (k.coins, k.input.gas) = (coins, 1.);
            for _ in 0..1200 {
                (k.pos, k.s, k.lat) = (t.point(40., 0.), 40., 0.);
                k.step(&t, 1. / 120.);
            }
            k.speed
        };
        let (none, full) = (top(0), top(MAX_COINS));
        assert!((1.04..1.08).contains(&(full / none)), "{none} {full}");
        let mut k = Kart::new(0, RACERS[0].build, &t, 0);
        (0..14).for_each(|_| k.collect());
        assert_eq!(k.coins, MAX_COINS);
        k.ev = default();
        assert!(k.hit() && k.ev.spill == 3 && k.coins == 7);
        k.shield_t = 5.;
        (k.spin_t, k.safe_t) = (0., 0.);
        assert!(!k.hit() && k.coins == 7, "a shield saves the coins too");
    }

    #[test]
    fn a_tow_builds_up_and_pays_out() {
        let t = Track::new(0);
        let mut k = Kart::new(0, RACERS[0].build, &t, 0);
        k.speed = 26.;
        (0..60).for_each(|_| k.slipstream(true, 1. / 60.));
        assert!(k.draft > 0.6 && k.boost_t == 0.);
        (0..60).for_each(|_| k.slipstream(false, 1. / 60.));
        assert_eq!(k.draft, 0.);
        (0..100).for_each(|_| k.slipstream(true, 1. / 60.));
        assert!(k.ev.draft && k.boost_t > 0.9);
    }

    #[test]
    fn shield_absorbs_one_hit() {
        let t = Track::new(0);
        let mut k = Kart::new(0, RACERS[0].build, &t, 0);
        k.shield_t = 5.;
        assert!(!k.hit() && k.shield_t == 0.);
        k.safe_t = 0.;
        assert!(k.hit());
        assert!(!k.hit(), "no chain hits while spinning");
    }
}
