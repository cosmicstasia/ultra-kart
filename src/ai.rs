//! Computer drivers. They press the same buttons the player does.
use crate::{items::Item, kart::*, track::Track, util::*};
use bevy::prelude::*;

#[derive(Component)]
pub struct Brain {
    rng: Rng,
    lane: f32,
    lane_t: f32,
    item_t: f32,
    drifting: bool,
    stuck: f32,
}

impl Brain {
    pub fn new(seed: u32) -> Self {
        let mut rng = Rng::new(seed + 7);
        Self { lane: rng.range(-2.5, 2.5), lane_t: rng.range(1., 4.), item_t: 2., drifting: false, stuck: 0., rng }
    }
}

/// `hazards` are (s, lateral) of things to dodge; `goodies` are things worth aiming at.
pub fn drive(b: &mut Brain, k: &Kart, t: &Track, hazards: &[(f32, f32)], goodies: &[(f32, f32)], dt: f32) -> Input {
    let mut i = Input { gas: 1., ..default() };
    b.lane_t -= dt;
    if b.lane_t < 0. {
        b.lane_t = b.rng.range(2., 5.);
        b.lane = b.rng.range(-3., 3.);
    }
    let look = 7. + k.speed.max(0.) * 0.42;
    let f = t.frame(k.s + look);
    let room = f.hw - 1.8;
    let mut want = (f.line + b.lane).clamp(-room, room);
    if let Some(g) = goodies
        .iter()
        .filter(|g| (4. ..32.).contains(&t.delta(k.s, g.0)))
        .min_by(|x, y| (x.1 - k.lat).abs().total_cmp(&(y.1 - k.lat).abs()))
        && (g.1 - k.lat).abs() < 5.
    {
        want = g.1;
    }
    for h in hazards {
        let ahead = t.delta(k.s, h.0);
        if (0. ..24.).contains(&ahead) && (h.1 - k.lat).abs() < 2.4 {
            let side = if k.lat >= h.1 { 1. } else { -1. };
            let dodge = h.1 + side * 3.2;
            want = if dodge.abs() > room { h.1 - side * 3.2 } else { dodge };
        }
    }
    let aim = t.point(k.s + look, want.clamp(-room, room));
    // Steer from the direction of travel, so slides are corrected for.
    let facing = k.yaw + wrap_angle(k.travel - k.yaw) * 0.5;
    let err = wrap_angle(facing - yaw_of(aim - k.pos));
    i.steer = (err * 3.2).clamp(-1., 1.);

    // Long bends are worth a drift.
    let bend = (0..5).map(|n| t.frame(k.s + 4. + n as f32 * 6.).curv).sum::<f32>() / 5.;
    let after = t.frame(k.s + 14.).curv;
    if !b.drifting && bend.abs() > 0.019 && k.speed > 20. && k.grounded && i.steer * bend.signum() > 0.3 {
        b.drifting = true;
        i.drift_pressed = true;
    } else if b.drifting
        && (k.drift_dir == 0. && k.hop <= 0.
            || after * k.drift_dir < 0.006
            // Holding on for the next spark tier is fine unless the kart is cutting in too hard
            || err * k.drift_dir < -0.42)
    {
        b.drifting = false;
    }
    i.drift = b.drifting;
    // Show off over jumps.
    if !k.grounded && k.air > 0.12 && k.air < 0.12 + dt * 1.5 && b.rng.f() < 0.5 {
        i.drift_pressed = true;
    }

    // Ease off when pointing badly wrong, and back out if wedged.
    if err.abs() > 0.8 && k.speed > 14. {
        i.gas = 0.;
        i.brake = 0.5;
    }
    b.stuck = if k.speed.abs() < 2. && k.spin_t <= 0. && k.respawn_t <= 0. { b.stuck + dt } else { (b.stuck - dt).max(0.) };
    if b.stuck > 1.5 && k.progress > 5. {
        i.gas = 0.;
        i.brake = 1.;
        i.steer = -i.steer;
        if b.stuck > 2.6 {
            b.stuck = 0.;
        }
    }
    i
}

/// Decide whether to fire the held item. `ahead`/`behind` are gaps in metres to neighbours.
pub fn use_item(b: &mut Brain, k: &Kart, t: &Track, ahead: f32, behind: f32, dt: f32) -> bool {
    let Some(item) = k.item.filter(|_| k.roulette <= 0.) else {
        b.item_t = b.rng.range(0.8, 3.5);
        return false;
    };
    b.item_t -= dt;
    if b.item_t > 0. || k.spin_t > 0. || !k.grounded {
        return false;
    }
    let straight = t.frame(k.s + 15.).curv.abs() < 0.012;
    let go = match item {
        Item::Turbo | Item::TripleTurbo => straight && k.boost_t <= 0.,
        Item::Disc => straight && ahead < 35.,
        Item::Seeker => ahead < 90.,
        Item::Goo => behind < 25.,
        Item::Shield => behind < 30. || b.item_t < -6.,
        Item::Pulse => k.rank > 2,
        Item::Overdrive => true,
    };
    if go || b.item_t < -14. {
        b.item_t = b.rng.range(1., 2.5);
        return true;
    }
    false
}
