//! Computer drivers. They press the same buttons the player does.
use crate::{items::Item, kart::*, track::*, util::*};
use bevy::prelude::*;

#[derive(Component)]
pub struct Brain {
    rng: Rng,
    lane: f32,
    lane_t: f32,
    item_t: f32,
    /// Where the item about to be thrown should go.
    pub aim: i8,
    drifting: bool,
    stuck: f32,
}

impl Brain {
    pub fn new(seed: u32) -> Self {
        let mut rng = Rng::new(seed + 7);
        Self { lane: rng.range(-2.5, 2.5), lane_t: rng.range(1., 4.), item_t: 2., aim: 0, drifting: false, stuck: 0., rng }
    }
}

/// Everything worth steering around ahead of `k`: s, lateral and radius. `loose` is goo and the like.
pub fn hazards(t: &Track, k: &Kart, clock: f32, loose: &[(f32, f32)]) -> Vec<(f32, f32, f32)> {
    let mut out: Vec<_> = t.blocks.iter().map(|b| (b.0, b.1, BLOCK_R)).collect();
    for (i, m) in t.movers.iter().enumerate() {
        let ahead = t.delta(k.s, m.0);
        if (0. ..40.).contains(&ahead) {
            // Aim for where it will be on arrival
            let p = t.mover(i, clock + ahead / k.speed.max(10.));
            out.push((p.0, p.1, MOVER_R));
        }
    }
    for m in &t.machines {
        let ahead = t.delta(k.s, m.s);
        if !(-1. ..34.).contains(&ahead) || m.act == Act::Vent || m.act == Act::Spring {
            continue;
        }
        let then = clock + ahead.max(0.) / k.speed.max(10.);
        // Allow for being a little early or late
        let risky = [-0.45f32, 0., 0.35].map(|d| t.beat(m, then + d)).into_iter().find(|b| b.live || (b.on > 0.3 && m.act != Act::Cross));
        if let Some(b) = risky {
            out.push((m.s, b.lat, Track::reach(m) + 0.4));
        }
    }
    out.extend(loose.iter().map(|g| (g.0, g.1, 0.8)));
    out
}

/// `hazards` are (s, lateral, radius) of things to dodge; `goodies` are things worth aiming at.
pub fn drive(b: &mut Brain, k: &Kart, t: &Track, hazards: &[(f32, f32, f32)], goodies: &[(f32, f32)], tide: f32, dt: f32) -> Input {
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
        let clear = h.2 + 2.2;
        if (0. ..if h.2 > 2. { 42. } else { 26. }).contains(&ahead) && ((h.1 - k.lat).abs() < clear || (h.1 - want).abs() < clear) {
            let side = if k.lat >= h.1 { 1. } else { -1. };
            let dodge = h.1 + side * clear;
            want = if dodge.abs() > room { h.1 - side * clear } else { dodge };
        }
    }
    // Keep to one side of a split, and out of deep water
    let mut span = (-room, room);
    for ahead in [look, 34., 56.] {
        // Still time to leave a side that is under water
        let lat = if t.wall(k.s).is_none() && t.flooded(k.s + ahead, tide) { 0. } else { k.lat };
        let (a, z) = t.dry(k.s + ahead, lat, tide);
        if a > -t.frame(k.s + ahead).hw || z < t.frame(k.s + ahead).hw {
            span = (span.0.max(a), span.1.min(z));
        }
    }
    let here = t.dry(k.s, k.lat, tide);
    if t.wall(k.s).is_some() {
        span = (here.0.max(-room), here.1.min(room));
    }
    if span.0 > span.1 {
        span = (span.1, span.1);
    }
    let aim = t.point(k.s + look, want.clamp(span.0, span.1));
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
    } else if b.drifting {
        let waiting = k.drift_dir == 0. && k.hop > 0.;
        let over = after * k.drift_dir < 0.006
            // Holding on for the next spark tier is fine unless the kart is cutting in too hard
            || err * k.drift_dir < -0.42;
        if !waiting && (k.drift_dir == 0. || over) {
            b.drifting = false;
        }
    }
    if k.glide {
        // Line up with the next hoop, or drift at its own height
        let next = t.hoops.iter().filter(|h| (3. ..75.).contains(&t.delta(k.s, h.0))).min_by(|a, c| t.delta(k.s, a.0).total_cmp(&t.delta(k.s, c.0)));
        let (lat, up) = next.map_or((b.lane, b.lane * 0.3), |h| (h.1 + b.lane * 0.5, h.2));
        let left = t.flight(k.s).map_or(0., |f| f.1);
        let lat = if left < 45. { lat.clamp(-room, room) * 0.7 } else { lat };
        let err = wrap_angle(facing - yaw_of(t.point(k.s + look * 1.3, lat) - k.pos));
        i.steer = (err * 2.6).clamp(-1., 1.);
        i.lift = (up / 4.4).clamp(-1., 1.);
        b.drifting = false;
    }
    i.drift = b.drifting;
    // Show off over jumps.
    if !k.grounded && k.air > 0.12 && k.air < 0.12 + dt * 1.5 && b.rng.f() < 0.5 {
        i.drift_pressed = true;
    }

    // Ease off when pointing badly wrong, and back out if wedged.
    if err.abs() > 0.8 && k.speed > 14. && !k.glide {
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

/// Whether the item button goes down, and whether it stays down.
/// `ahead`/`behind` are gaps in metres to neighbours.
pub fn use_item(b: &mut Brain, k: &Kart, t: &Track, ahead: f32, behind: f32, dt: f32) -> (bool, bool) {
    let Some(item) = k.item.filter(|_| k.roulette <= 0.) else {
        b.item_t = b.rng.range(0.8, 3.5);
        return (false, false);
    };
    b.item_t -= dt;
    if b.item_t > 0. || k.spin_t > 0. || !k.grounded {
        return (false, k.trail);
    }
    let straight = t.frame(k.s + 15.).curv.abs() < 0.012;
    // Discs go back at a close pursuer when there is nobody to hit ahead, and traps go over the
    // bonnet at someone just in front
    b.aim = match item {
        Item::Disc if ahead > 35. && behind < 16. => -1,
        Item::Goo | Item::Decoy if (9. ..30.).contains(&ahead) && behind > 14. => 1,
        _ => 0,
    };
    let go = match item {
        Item::Turbo | Item::TripleTurbo => straight && k.boost_t <= 0.,
        Item::Disc => straight && (ahead < 35. || b.aim < 0) && b.item_t < -1.5,
        Item::Seeker | Item::Swarm => ahead < 90.,
        // Worth more as a guard, until someone is close enough to drive into it
        Item::Goo | Item::Decoy => (behind < 14. || b.aim > 0) && b.item_t < -2.5,
        Item::Shield | Item::Blades => behind < 30. || ahead < 12. || b.item_t < -6.,
        Item::Pulse => k.rank > 2,
        Item::Hook => straight && (8. ..60.).contains(&ahead),
        Item::Twister => ahead < 60.,
        Item::Phantom | Item::Overdrive => true,
    };
    if go || b.item_t < -14. {
        b.item_t = b.rng.range(1., 2.5);
        // Things that can be trailed go when the button comes up
        return (!k.trail, false);
    }
    (item.trails() && !k.trail, item.trails())
}
