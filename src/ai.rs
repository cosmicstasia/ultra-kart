//! Computer drivers. They press the same buttons the player does.
//!
//! Each frame a driver weighs up a dozen lines through the next stretch of road and takes the best:
//! close to the racing line, clear of hazards and slower karts, and through whatever is worth having.
use crate::{items::Item, kart::*, track::*, util::*};
use bevy::prelude::*;

#[derive(Component)]
pub struct Brain {
    rng: Rng,
    /// From 0, a Sunday driver, to 1, who misses very little.
    level: f32,
    /// How ready they are to lean on others, and how much they care for coins.
    bold: f32,
    greed: f32,
    /// How this driver's own pace compares with the others'.
    pub knack: f32,
    lane: f32,
    lane_t: f32,
    /// Where across the road they are heading.
    want: f32,
    item_t: f32,
    /// Where the item about to be thrown should go.
    pub aim: i8,
    drifting: bool,
    /// How long a slide has been kept up after its bend.
    late: f32,
    stuck: f32,
}

impl Brain {
    pub fn new(seed: u32, level: f32) -> Self {
        let mut rng = Rng::new(seed + 7);
        Self {
            level,
            bold: rng.f(),
            greed: rng.range(0.6, 1.3),
            knack: rng.range(-1., 1.),
            lane: rng.range(-2., 2.),
            lane_t: rng.range(1., 4.),
            want: 0.,
            item_t: 2.,
            aim: 0,
            drifting: false,
            late: 0.,
            stuck: 0.,
            rng,
        }
    }
}

/// Another kart, as seen by a driver.
#[derive(Clone, Copy)]
pub struct Rival {
    pub slot: usize,
    pub s: f32,
    pub lat: f32,
    pub speed: f32,
}

/// What a driver knows about.
#[derive(Default)]
pub struct Sight<'a> {
    /// s, lateral and radius of things to dodge.
    pub hazards: Vec<(f32, f32, f32)>,
    /// s, lateral and worth of things to aim for.
    pub goodies: &'a [(f32, f32, f32)],
    pub rivals: &'a [Rival],
    pub tide: f32,
}

/// Everything worth steering around ahead of `k`: s, lateral and radius. `loose` is goo and the like.
pub fn hazards(t: &Track, k: &Kart, clock: f32, loose: &[(f32, f32)]) -> Vec<(f32, f32, f32)> {
    let mut out: Vec<_> = t.blocks.iter().map(|b| (b.0, b.1, BLOCK_R)).collect();
    let pace = k.speed.max(10.) * k.rush;
    for (i, m) in t.movers.iter().enumerate() {
        let ahead = t.delta(k.s, m.0);
        if (0. ..40.).contains(&ahead) {
            // Aim for where it will be on arrival
            let p = t.mover(i, clock + ahead / pace);
            out.push((p.0, p.1, MOVER_R));
        }
    }
    for m in &t.machines {
        let ahead = t.delta(k.s, m.s);
        if !(-1. ..52.).contains(&ahead) || m.act == Act::Vent || m.act == Act::Spring {
            continue;
        }
        let then = clock + ahead.max(0.) / pace;
        // Allow for being a little early or late
        let risky = [-0.45f32, 0., 0.35].map(|d| t.beat(m, then + d)).into_iter().find(|b| b.live || (b.on > 0.3 && m.act != Act::Cross));
        if let Some(b) = risky {
            out.push((m.s, b.lat, Track::reach(m) + 0.4));
        }
    }
    out.extend(loose.iter().map(|g| (g.0, g.1, 0.8)));
    out
}

/// How bad an idea it is to be at `c` across the road in `look` metres.
#[allow(clippy::too_many_arguments)]
fn cost(b: &Brain, k: &Kart, t: &Track, see: &Sight, look: f32, line: f32, span: (f32, f32), straight: bool, c: f32) -> f32 {
    let home = (line + b.lane).clamp((span.0 + 0.8).min(span.1), (span.1 - 0.8).max(span.0));
    // Leaving a little at the edges saves a brush with the rail
    let brink = smooth(1.6, 0., (c - span.0).min(span.1 - c));
    let mut sum = ((c - home) * 0.16).powi(2) + (c - b.want).abs() * 0.13 + 0.5 * brink;
    // The way there, straight across and then along
    let path = |ahead: f32| mix(k.lat, c, (ahead / look).clamp(0., 1.));
    for h in &see.hazards {
        let ahead = t.delta(k.s, h.0);
        if !(-1. ..if h.2 > 2. { 52. } else { 36. }).contains(&ahead) {
            continue;
        }
        let gap = (path(ahead) - h.1).abs() - h.2 - 2.;
        // Further off, what counts is where the line ends up
        let then = (c - h.1).abs() - h.2 - 2.;
        let gap = if ahead > look * 0.6 { then } else { gap.min(then + 1.) };
        sum += if gap < 0. { 8. - gap * 3. } else { 0.7 * (-gap * 1.6).exp() };
    }
    for g in see.goodies {
        let ahead = t.delta(k.s, g.0);
        if (3. ..36.).contains(&ahead) {
            let miss = (path(ahead) - g.1).abs();
            sum -= g.2 * (1. - miss / 1.5).max(0.) * smooth(42., 20., ahead);
        }
    }
    for r in see.rivals.iter().filter(|r| r.slot != k.slot) {
        let ahead = t.delta(k.s, r.s);
        let miss = (path(ahead.max(0.)) - r.lat).abs();
        if (1.5..18.).contains(&ahead) {
            let near = smooth(18., 5., ahead);
            if straight && ahead > 4. && k.boost_t <= 0. && k.speed < r.speed + 2.5 {
                // Tuck in behind until the tow pays out
                sum -= 0.55 * b.level * (1. - miss / 1.4).max(0.);
            } else if k.speed > r.speed + 0.4 || ahead < 4. {
                sum += 1.6 * near * (1. - miss / 2.6).max(0.);
            }
        } else if ahead.abs() <= 1.5 {
            // Alongside: give room, unless they fancy a shove
            sum += (1.3 - 1.5 * b.bold) * (1. - (c - r.lat).abs() / 2.6).max(0.);
        }
    }
    sum
}

pub fn drive(b: &mut Brain, k: &Kart, t: &Track, see: &Sight, dt: f32) -> Input {
    let mut i = Input { gas: 1., ..default() };
    b.lane_t -= dt;
    if b.lane_t < 0. {
        b.lane_t = b.rng.range(2., 5.);
        // Good drivers keep to the line, and others wander off it
        let stray = mix(3.2, 1.1, b.level);
        b.lane = b.rng.range(-stray, stray);
    }
    let look = 7. + k.speed.max(0.) * 0.42;
    let f = t.frame(k.s + look);
    let room = f.hw - 2.;
    // Keep to one side of a split, and out of deep water
    let mut span = (-room, room);
    let mut wet = false;
    for ahead in [look, 34., 56.] {
        // Still time to leave a side that is under water
        let lat = if t.wall(k.s).is_none() && t.flooded(k.s + ahead, see.tide) { 0. } else { k.lat };
        let (a, z) = t.dry(k.s + ahead, lat, see.tide);
        if a > -t.frame(k.s + ahead).hw || z < t.frame(k.s + ahead).hw {
            span = (span.0.max(a), span.1.min(z));
            wet = true;
        }
    }
    let here = t.dry(k.s, k.lat, see.tide);
    if t.wall(k.s).is_some() {
        span = (here.0.max(-room), here.1.min(room));
    }
    // Choose a fork before the island, then respect the side actually entered.
    if let Some(cut) = t.cut {
        let ahead = cut.s - k.s;
        if (-16. ..19. + look).contains(&ahead) {
            let inside = if ahead <= 20. { k.lat * cut.side > 4.8 }
                else {
                    let ready = match cut.entry {
                        Entry::Soft => k.boosting(),
                        Entry::Gust => gust(k.clock + 1.) < 0.62,
                        Entry::Needle => b.level > 0.45,
                    };
                    ready && b.bold + b.level > 1.1 && k.lat * cut.side > -2.
                };
            let (lo, hi) = if inside { (8.2, 9.8) } else { (-room, 2.2) };
            span = if cut.side > 0. { (lo, hi) } else { (-hi, -lo) };
        }
    }
    if span.0 > span.1 {
        span = (span.1, span.1);
    }
    let straight = f.curv.abs() < 0.012;
    let mut best = (f32::MAX, b.want);
    const LINES: usize = 15;
    for n in 0..LINES {
        let c = mix(span.0, span.1, n as f32 / (LINES - 1) as f32);
        let x = cost(b, k, t, see, look, f.line, span, straight, c);
        if x < best.0 {
            best = (x, c);
        }
    }
    b.want = damp(b.want, best.1, 14., dt);
    // Whatever stands in the way has to be cleared by the time it is reached, not some way beyond it
    let block = if k.glide { None } else {
        see.hazards.iter().map(|h| (t.delta(k.s, h.0), h.1, h.2 + 1.7)).filter(|h| (-1. ..46.).contains(&h.0) && (k.lat - h.1).abs() < h.2).min_by(|a, c| a.0.total_cmp(&c.0))
    };
    let mut short = false;
    let mut near = look;
    if let Some((ahead, lat, reach)) = block {
        near = (ahead - 1.).clamp(7., look);
        // How far across there is to go, and how far there is time for
        let across = reach - (k.lat - lat) * (b.want - lat).signum();
        short = ahead > 0. && across > (ahead - 3.).max(0.) * mix(0.19, 0.24, b.level) && k.speed > 15.;
    }
    let aim = t.point(k.s + near, b.want.clamp(span.0, span.1));
    // Steer from the direction of travel, so slides are corrected for.
    let facing = k.yaw + wrap_angle(k.travel - k.yaw) * 0.5;
    let err = wrap_angle(facing - yaw_of(aim - k.pos));
    i.steer = (err * 3.2).clamp(-1., 1.);

    // Long bends are worth a drift.
    let bend = (0..5).map(|n| t.frame(k.s + 4. + n as f32 * 6.).curv).sum::<f32>() / 5.;
    let after = t.frame(k.s + 14.).curv;
    let slid = block.is_some_and(|h| h.0 < 40. && (b.want - k.lat) * k.drift_dir < 0.)
        // Or into the sea
        || wet && if k.drift_dir > 0. { k.lat > span.1 - 1.5 } else { k.drift_dir < 0. && k.lat < span.0 + 1.5 };
    if !b.drifting && block.is_none_or(|h| h.0 > 30.) && bend.abs() > mix(0.0195, 0.0175, b.level) && k.speed > 20. && k.grounded && i.steer * bend.signum() > 0.3 {
        b.drifting = true;
        b.late = 0.;
        i.drift_pressed = true;
    } else if b.drifting {
        let waiting = k.drift_dir == 0. && k.hop > 0.;
        let turned = err * k.drift_dir < -0.42;
        // Out of the bend, hold on a moment for the next colour or to line up, so the boost counts for more
        let spent = after * k.drift_dir < 0.006;
        b.late = if spent { b.late + dt } else { 0. };
        let off = wrap_angle(k.yaw - yaw_of(t.frame(k.s + k.speed * 0.25).tan));
        let next = TIERS.iter().find(|c| **c > k.drift_charge).is_some_and(|c| c - k.drift_charge < 0.22);
        let wide = (k.lat * k.drift_dir) < -room * 0.7;
        let hold = b.late < 0.35 * b.level && !wide && k.drift_charge > 0.4 && (off.abs() > 0.28 || next);
        if !waiting && (k.drift_dir == 0. || turned || slid || (spent && !hold)) {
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
    if !k.grounded && k.air > 0.12 && k.air < 0.12 + dt * 1.5 && b.rng.f() < mix(0.25, 0.95, b.level) {
        i.drift_pressed = true;
    }

    // Ease off when pointing badly wrong, and back out if wedged.
    if err.abs() > 0.8 && k.speed > 14. && !k.glide {
        i.gas = 0.;
        i.brake = 0.5;
    }
    if short && k.grounded {
        i.gas = 0.;
        i.brake = 0.55;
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
/// `ahead`/`behind` are gaps in metres to neighbours, and `last` is whether this is the final lap.
pub fn use_item(b: &mut Brain, k: &Kart, t: &Track, ahead: f32, behind: f32, last: bool, dt: f32) -> (bool, bool) {
    let Some(item) = k.item.filter(|_| k.roulette <= 0.) else {
        b.item_t = b.rng.range(0.4, mix(3.5, 1.2, b.level));
        return (false, false);
    };
    b.item_t -= dt;
    // Someone who sees it coming keeps the shield, and the guard, for the last moment
    if item == Item::Bass && k.spin_t <= 0. {
        // Wait for the dive. A nervous driver sometimes misses the counter.
        let close = k.lock_on.is_some_and(|left| left < 0.48) || k.menace.is_some_and(|gap| gap < 7.);
        if close && b.rng.f() < dt * (1.5 + b.level * 6.) {
            return (true, false);
        }
    }
    let alarm = k.menace.is_some_and(|g| g < 22.) && b.rng.f() < 0.3 * b.level;
    if alarm && k.spin_t <= 0. && matches!(item, Item::Shield | Item::Blades | Item::Phantom | Item::Overdrive) {
        return (!k.trail, false);
    }
    if b.item_t > 0. || k.spin_t > 0. || !k.grounded {
        return (false, k.trail);
    }
    let straight = t.frame(k.s + 15.).curv.abs() < 0.012;
    let danger = k.menace.is_some();
    // Discs go back at a close pursuer when there is nobody to hit ahead, and traps go over the
    // bonnet at someone just in front
    b.aim = match item {
        Item::Disc if ahead > 35. && behind < 16. => -1,
        Item::Goo | Item::Decoy if (9. ..30.).contains(&ahead) && behind > 14. => 1,
        _ => 0,
    };
    // A leader with a good guard hangs on to it
    let keep = k.rank == 1 && behind < 40. && item.trails() && !last;
    let go = match item {
        Item::Turbo | Item::TripleTurbo => straight && k.boost_t <= 0.,
        Item::Disc => straight && !danger && (ahead < 35. || b.aim < 0) && b.item_t < -1.5,
        Item::Seeker | Item::Swarm => ahead < 90. && !danger,
        // Worth more as a guard, until someone is close enough to drive into it
        Item::Goo | Item::Decoy => (behind < 14. || b.aim > 0) && !danger && b.item_t < if keep { -7. } else { -2.5 },
        Item::Shield | Item::Blades => behind < 14. && k.rank > 1 || ahead < 8. || b.item_t < -9.,
        Item::Comet => k.rank > 1,
        Item::Bass => k.lock_on.is_none() && k.rank != 1 && ahead.min(behind) < 6.,
        Item::Pulse => k.rank > 2,
        Item::Hook => straight && (8. ..60.).contains(&ahead),
        Item::Twister => ahead < 60.,
        Item::Coins => k.coins < MAX_COINS - 1 || k.spare.is_some(),
        Item::Phantom | Item::Overdrive => true,
    };
    if go || (b.item_t < -14. && !matches!(item, Item::Bass | Item::Comet)) {
        b.item_t = b.rng.range(1., 2.5);
        // Things that can be trailed go when the button comes up
        return (!k.trail, false);
    }
    (item.trails() && !k.trail, item.trails())
}

/// What a crystal, a boost pad and a coin are worth going out of the way for.
pub fn worth(b: &Brain, k: &Kart) -> [f32; 3] {
    let hands = (k.item.is_none() || k.spare.is_none()) && k.roulette <= 0.;
    let coin = if k.coins < MAX_COINS { 0.55 * b.greed } else { 0.05 };
    [if hands { if k.item.is_none() { 2.6 } else { 1.4 } } else { 0. }, 2.2, coin]
}

/// The handicap that keeps a race close: `lead` is how far ahead of the players this driver is, in metres.
/// Rivals who get away ease off a little and stragglers find some pace, but nobody is hauled along.
pub fn pace(b: &Brain, base: f32, lead: f32) -> f32 {
    let lead = lead - b.knack * 25.;
    base + 0.012 * b.knack - if lead > 0. { 0.04 * smooth(15., 160., lead) } else { -0.035 * smooth(20., 190., -lead) }
}
