//! Arcade kart physics. No engine systems here, so it can be simulated in tests.
use crate::{items::Item, racers::*, track::*, util::*};
use bevy::prelude::*;

pub const BASE_SPEED: f32 = 29.;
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
    pub item: bool,
    pub look_back: bool,
}

/// Things that happened this step, for sound, particles and rumble.
#[derive(Clone, Copy, Default, Debug)]
pub struct Events {
    pub hop: bool,
    pub boost: bool,
    pub tier_up: bool,
    pub bump: f32,
    pub land: f32,
    pub trick: bool,
    pub hit: bool,
    pub shield_pop: bool,
    pub fell: bool,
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
    pub air: f32,
    pub s: f32,
    pub lat: f32,
    /// Total distance raced. Negative on the starting grid.
    pub progress: f32,
    pub steer: f32,
    pub drift_dir: f32,
    pub drift_charge: f32,
    drift_window: f32,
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
    pub knock: Vec3,
    pub offroad: bool,
    pub item: Option<Item>,
    pub item_n: u8,
    /// A second item waiting behind the first.
    pub spare: Option<Item>,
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
}

pub const TIERS: [f32; 3] = [0.75, 1.7, 2.9];

impl Kart {
    pub fn new(racer: usize, build: Build, track: &Track, slot: usize) -> Self {
        let back = 7. + slot as f32 * 4.2;
        let lat = if slot % 2 == 0 { -3.2 } else { 3.2 };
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
            air: 0.,
            s,
            lat,
            progress: -back,
            steer: 0.,
            drift_dir: 0.,
            drift_charge: 0.,
            drift_window: 0.,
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
            knock: Vec3::ZERO,
            offroad: false,
            item: None,
            item_n: 0,
            spare: None,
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
        }
    }

    pub fn tier(&self) -> usize {
        TIERS.iter().filter(|t| self.drift_charge >= **t).count()
    }
    pub fn boost(&mut self, t: f32) {
        self.boost_t = self.boost_t.max(t);
        self.ev.boost = true;
    }
    pub fn boosting(&self) -> bool {
        self.boost_t > 0. || self.over_t > 0.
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
        self.spin_t = 1.15;
        self.safe_t = 2.6;
        self.speed *= 0.25;
        self.boost_t = 0.;
        self.drift_dir = 0.;
        self.drift_charge = 0.;
        self.tow = None;
        self.ev.hit = true;
        true
    }

    pub fn step(&mut self, track: &Track, dt: f32) {
        let st = self.stats;
        let mut inp = self.input;
        for t in [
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
        ] {
            *t = (*t - dt).max(0.);
        }
        self.throw_t += dt;
        self.hop = (self.hop - dt * 4.).max(0.);
        if self.blades_t <= 0. {
            self.blades = 0;
        }

        if self.respawn_t > 0. {
            self.respawn_t -= dt;
            let f = track.frame(self.s);
            self.lat = 0.;
            self.yaw = yaw_of(f.tan);
            self.travel = self.yaw;
            self.pos = f.pos + Vec3::Y * (self.respawn_t.max(0.) * 2.5);
            self.speed = 0.;
            self.vy = 0.;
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
        let mut top = BASE_SPEED * st.speed * self.pace;
        if self.offroad && !self.boosting() && self.grounded {
            top *= st.offroad;
        }
        if self.slow_t > 0. {
            top *= 0.62;
        }
        if self.over_t > 0. {
            top *= 1.22;
        }
        if self.boost_t > 0. {
            top *= 1.32;
            self.speed = damp(self.speed, top, 5., dt);
        }
        if self.tow.is_some() {
            top *= 1.42;
            self.speed = damp(self.speed, top, 4., dt);
        }
        let gas = if self.boost_t > 0. { 1. } else { inp.gas };
        if self.grounded {
            if gas > 0.05 && self.speed < top {
                let x = (self.speed / top).max(0.);
                self.speed = (self.speed + 19. * st.accel * gas * (1.05 - x.powf(1.6)) * dt).min(top);
            }
            if self.speed > top {
                self.speed = damp(self.speed, top, if self.offroad { 3. } else { 1.6 }, dt);
            }
            if inp.brake > 0.05 && gas < 0.9 {
                if self.speed > 0.5 {
                    self.speed = (self.speed - 38. * inp.brake * dt).max(0.);
                } else {
                    self.speed = (self.speed - 14. * inp.brake * dt).max(-9.);
                }
            } else if gas < 0.05 {
                self.speed = damp(self.speed, 0., 0.7, dt);
            }
            let f = track.frame(self.s);
            let along = heading(self.travel).dot(f.tan);
            self.speed -= f.grade * along * 7. * dt;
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
        if self.drift_dir == 0.
            && inp.drift
            && self.drift_window > 0.
            && inp.steer.abs() > 0.25
            && self.speed > 12.
            && self.grounded
        {
            self.drift_dir = inp.steer.signum();
            self.drift_charge = 0.;
        }
        if self.drift_dir != 0. {
            let before = self.tier();
            if self.speed < 9. {
                self.drift_dir = 0.;
                self.drift_charge = 0.;
            } else if !inp.drift {
                let t = [0., 0.75, 1.35, 2.1][before];
                self.drift_dir = 0.;
                self.drift_charge = 0.;
                if t > 0. {
                    self.boost(t);
                }
            } else if self.grounded {
                let inward = self.steer * self.drift_dir;
                self.drift_charge += dt * (0.8 + 0.45 * inward.max(-0.6)) * st.handling;
                self.ev.tier_up |= self.tier() > before;
            }
        }
        let rate = if self.drift_dir != 0. {
            self.drift_dir * (1.02 + 0.78 * self.steer * self.drift_dir) * st.handling
        } else {
            let bite = (self.speed.abs() / 9.).min(1.) * mix(1.75, 1.15, (self.speed / 32.).clamp(0., 1.));
            self.steer * bite * st.handling * if self.speed < 0. { -1. } else { 1. }
        };
        self.yaw -= rate * dt * if self.grounded { 1. } else { 0.45 };
        let grip = match (self.grounded, self.spin_t > 0., self.drift_dir != 0.) {
            (false, ..) => 1.2,
            (_, true, _) => 1.5,
            (_, _, true) => 4.2,
            _ => {
                if self.offroad {
                    5.
                } else if track.ice[track.at(self.s)] && !self.boosting() {
                    2.6
                } else {
                    11.
                }
            }
        };
        let slip = wrap_angle(self.yaw - self.travel);
        self.travel += slip * (1. - (-grip * dt).exp());

        // --- Move ---
        self.pos += (heading(self.travel) * self.speed + self.knock) * dt;
        self.knock *= (-5. * dt).exp();
        let (s, d) = track.locate(self.pos, self.s);
        self.progress += track.delta(self.s, s);
        (self.s, self.lat) = (s, d);
        let f = track.frame(s);
        let limit = f.hw + track.shoulder - RADIUS;
        if f.rail && self.lat.abs() > limit && self.pos.y > f.pos.y - 3. {
            let side = self.lat.signum();
            self.pos -= f.right * (self.lat - side * limit);
            self.lat = side * limit;
            let v = heading(self.travel) * self.speed + self.knock;
            let into = v.dot(f.right) * side;
            if into > 0. {
                self.ev.bump = self.ev.bump.max(into);
                // Slide along the rail, losing pace for how squarely it was struck.
                let along = v.dot(f.tan);
                let loss = 1. - (into / 34.).min(0.55);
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
                    self.drift_dir = 0.;
                    self.drift_charge = 0.;
                }
            }
        }
        // Road blocks shove karts aside
        for &(bs, bd) in &track.blocks {
            let x = track.delta(bs, self.s);
            if x.abs() > 4. || self.ghost_t > 0. || self.pos.y > f.pos.y + 3.5 {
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
                    self.speed *= 1. - (into / 40.).min(0.6);
                    self.knock = n * (into * 0.55).min(11.);
                    self.drift_dir = 0.;
                    self.drift_charge = 0.;
                }
            }
        }
        self.offroad = self.lat.abs() > f.hw + 0.5;

        // --- Vertical ---
        let ground = track.ground(self.s, self.lat).filter(|g| self.pos.y > g - 2.);
        match ground {
            Some(g) if self.grounded && self.pos.y - g < 0.3 => {
                let climb = (g - self.pos.y) / dt;
                self.vy = damp(self.vy, climb.clamp(-14., 14.), 30., dt);
                self.pos.y = g;
                self.air = 0.;
                self.from_ramp = track.ramp_height(self.s, self.lat) > 0.6;
            }
            g => {
                self.grounded = false;
                self.air += dt;
                self.vy -= GRAVITY * dt;
                self.pos.y += self.vy * dt;
                if let Some(g) = g
                    && self.pos.y <= g
                {
                    self.pos.y = g;
                    self.grounded = true;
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
        if self.pos.y < f.pos.y - 9. {
            // Set down on the far side of whatever was missed
            if let Some(e) = track.past_gap(self.s) {
                self.progress += track.delta(self.s, e + 3.);
                self.s = (e + 3.).rem_euclid(track.len);
            }
            self.tow = None;
            self.respawn_t = 1.1;
            self.ev.fell = true;
            self.drift_dir = 0.;
            self.drift_charge = 0.;
            self.boost_t = 0.;
            self.knock = Vec3::ZERO;
        }
    }
}

/// Push overlapping karts apart, heavier ones moving less.
pub fn collide(a: &mut Kart, b: &mut Kart) {
    let d = b.pos - a.pos;
    if d.y.abs() > 1.6 || a.respawn_t > 0. || b.respawn_t > 0. || a.ghost_t > 0. || b.ghost_t > 0. {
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
    use crate::{ai, track::TRACKS};

    /// A lone AI kart must lap every track quickly and without getting stuck.
    #[test]
    fn ai_laps_every_track() {
        std::thread::scope(|s| (0..TRACKS.len()).for_each(|i| drop(s.spawn(move || laps(i)))));
    }
    fn laps(i: usize) {
        {
            let t = Track::new(i);
            for racer in 0..RACERS.len() {
                let mut k = Kart::new(racer, RACERS[racer].build, &t, racer % 8);
                let mut brain = ai::Brain::new(racer as u32);
                let (mut time, mut falls, mut bumps, mut drifts, mut tiers) = (0., 0, 0, 0, 0);
                while k.progress < 2. * t.len {
                    k.ev = default();
                    let was = k.drift_dir;
                    k.input = ai::drive(&mut brain, &k, &t, &ai::hazards(&t, &k, time, &[]), &[], 1. / 60.);
                    k.step(&t, 1. / 120.);
                    falls += k.ev.fell as i32;
                    k.input.drift_pressed = false;
                    k.step(&t, 1. / 120.);
                    falls += k.ev.fell as i32;
                    bumps += (k.ev.bump > 9.) as i32;
                    drifts += (was == 0. && k.drift_dir != 0.) as i32;
                    tiers += k.ev.tier_up as i32;
                    time += 1. / 60.;
                    assert!(time < 160., "{} {} stuck at s={} lat={}", t.def().name, racer, k.s, k.lat);
                }
                println!("{:14} racer {racer} lap {:.1}s falls {falls} bumps {bumps} drifts {drifts} tiers {tiers}", t.def().name, time / 2.);
                assert!(falls <= 1 && tiers > 0 && bumps < 9);
            }
        }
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
            for _ in 0..1600 {
                k.ev = default();
                k.step(&t, 1. / 120.);
                fell |= k.ev.fell;
            }
            assert!(fell && k.progress > start + 20. && k.grounded, "{}", t.def().name);
        }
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
