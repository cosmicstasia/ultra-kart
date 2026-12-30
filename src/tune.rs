//! Whole races between computer drivers, without a picture, for tuning. `scripts/tune-vms.sh` runs
//! thousands of these in small virtual machines and `scripts/tune.py` sums them up.
//!
//! Everything here is seeded, so the same races can be run again after a change and compared.
use crate::{ai, audio::SfxQueue, fx::Particles, items, items::Item, kart::*, materials::*, pad::Controls, race::*, racers::*, track::*, trial::{Pick, Tape, Trial}, util::*};
use bevy::prelude::*;

const DT: f32 = 1. / 60.;
/// How long after using an item its worth is measured.
const LATER: usize = 60 * 8;

/// What the field drives.
#[derive(Clone, Copy, PartialEq)]
pub enum Garage {
    /// Everyone in the kart they come with, as in the game.
    Stock,
    /// Parts picked at random, and drivers of every skill without a handicap.
    Mixed,
    /// The same, with stats that no parts add up to, to find what each one is worth.
    Loose,
    /// The same, with parts that all pull towards one stat.
    Stacked,
}

/// The build with the most of one stat, whoever is driving.
fn stacked(stat: usize) -> Build {
    let mut b = Build([0; 12]);
    for (slot, parts) in [(BODY, &BODIES[..]), (TIRES, &WHEEL_SETS[..]), (WING, &WINGS[..])] {
        let of = |p: &Part| [p.d.speed, p.d.accel, p.d.handling, p.d.weight, p.d.offroad][stat];
        b.0[slot] = (0..parts.len()).max_by(|x, y| of(&parts[*x]).total_cmp(&of(&parts[*y]))).unwrap() as u8;
    }
    b
}

pub struct Heat {
    pub garage: Garage,
    pub track: usize,
    pub class: usize,
    pub difficulty: usize,
    /// How sharp the driver standing in for the player is, as `ai::Brain` counts it.
    pub skill: f32,
    pub seed: u32,
}

#[derive(Default, Clone, Copy)]
struct Tally {
    hits: u32,
    /// Hits by someone's item, as opposed to by the track.
    struck: u32,
    falls: u32,
    bumps: u32,
    blocks: u32,
    boosts: u32,
    drafts: u32,
    /// Seconds spent spinning, slowed, flattened or falling.
    lost: f32,
    /// Most hits taken in any twelve seconds.
    pile: u32,
    slow: f32,
    air: f32,
}

#[derive(Resource, Default)]
struct Blows(Vec<(usize, usize, Item)>);
/// What everyone held before the item systems ran.
#[derive(Resource, Default)]
struct Hands(Vec<(usize, Option<Item>, u8)>);

fn hands(mut h: ResMut<Hands>, q: Query<&Kart>) {
    h.0.clear();
    h.0.extend(q.iter().map(|k| (k.slot, k.item, k.item_n)));
}
fn used(h: Res<Hands>, mut log: ResMut<Used>, q: Query<&Kart>) {
    // A phantom lifts things from others, which is not using them
    let theft = q.iter().any(|k| k.ghost_t > 5.99);
    for k in &q {
        let Some(&(_, Some(it), n)) = h.0.iter().find(|x| x.0 == k.slot) else { continue };
        let gone = k.item != Some(it) || k.item_n < n;
        if gone && (!theft || k.input.item || it.trails() && !k.input.item_held) {
            log.0.push((k.slot, it));
        }
    }
}
#[derive(Resource, Default)]
struct Used(Vec<(usize, Item)>);

fn blows(race: Res<Race>, mut b: ResMut<Blows>) {
    b.0.extend(race.blows.iter().copied());
}

fn world(track: usize) -> World {
    use bevy::ecs::system::RunSystemOnce;
    let mut w = World::new();
    // The renderer asks for this in the game
    w.register_required_components::<Mesh3d, Visibility>();
    w.init_resource::<Assets<Mesh>>();
    w.init_resource::<Assets<StandardMaterial>>();
    w.init_resource::<Assets<ModelMaterial>>();
    w.init_resource::<Assets<crate::blast::Glow>>();
    w.init_resource::<Particles>();
    w.init_resource::<SfxQueue>();
    w.init_resource::<Time>();
    w.init_resource::<Controls>();
    w.init_resource::<Blows>();
    w.init_resource::<Hands>();
    w.init_resource::<Used>();
    w.init_resource::<crate::trial::Trial>();
    w.init_resource::<crate::battle::Battle>();
    w.run_system_once(crate::materials::setup).unwrap();
    w.run_system_once(items::setup_art).unwrap();
    w.run_system_once(crate::blast::setup).unwrap();
    w.insert_resource(Track::new(track));
    w.run_system_once(|mut c: Commands, art: Res<items::ItemArt>, kit: Res<Kit>, t: Res<Track>| {
        items::spawn_boxes(&mut c, &art, &kit, &t);
        items::spawn_coins(&mut c, &art, &kit, &t);
    })
    .unwrap();
    w
}

/// Run one race to the end, printing a line for the race, each kart, and each use of an item.
pub fn heat(h: &Heat) -> String {
    use std::fmt::Write;
    let mut out = String::new();
    let mut w = world(h.track);
    let set = Settings { track: h.track, class: h.class, difficulty: h.difficulty, laps: 3, ..default() };
    let mut rng = Rng::new(h.seed * 977 + h.track as u32 * 31 + 5);
    // The same grid as `race::spawn_karts`: a shuffled field, with the player sixth
    let mut order: Vec<usize> = (0..CAST).collect();
    for i in (1..CAST).rev() {
        order.swap(i, rng.index(i + 1));
    }
    order.truncate(FIELD);
    let me = 5;
    let mut rides = [(Build([0; 12]), RACERS[0].stats, 0.); FIELD];
    for (slot, r) in order.iter().enumerate() {
        let t = w.resource::<Track>();
        let build = match h.garage {
            Garage::Stock | Garage::Loose => RACERS[*r].build,
            Garage::Mixed => Build::random(&mut rng),
            // Five specialists and three karts from the crowd
            Garage::Stacked => if slot < 5 { stacked((slot + h.seed as usize) % 5) } else { Build::random(&mut rng) },
        };
        let mut k = Kart::new(*r, build, t, slot);
        if h.garage == Garage::Loose {
            let mut any = |a: f32, b: f32| rng.range(a, b);
            k.stats = Stats { speed: any(0.96, 1.06), accel: any(0.72, 1.32), handling: any(0.92, 1.10), weight: any(0.5, 1.9), offroad: any(0.47, 0.85) };
        }
        k.rush = CLASS[h.class].1;
        let level = if h.garage != Garage::Stock { WITS[rng.index(WITS.len())] } else if slot == me { h.skill } else { WITS[h.difficulty] };
        rides[slot] = (build, k.stats, level);
        let brain = ai::Brain::new(h.seed * 131 + *r as u32 + slot as u32 * 9, level);
        let mut e = w.spawn((k, brain, Transform::default(), Visibility::Inherited));
        // Those with a player at the wheel are neither helped along nor held back
        if slot == me || h.garage != Garage::Stock {
            e.insert(Player(0));
        }
    }
    w.insert_resource(set);
    let mut race = Race::default();
    (race.clock, race.autopilot) = (-0.5, true);
    race.rng = Rng::new(h.seed * 7919 + h.track as u32);
    w.insert_resource(race);
    w.resource_mut::<Time>().advance_by(std::time::Duration::from_secs_f32(DT));

    let mut run = Schedule::default();
    run.set_executor(bevy::ecs::schedule::SingleThreadedExecutor::new());
    run.add_systems((simulate, hands, items::fire, used, items::powers, crate::blast::animate, items::shots, blows, items::tally, items::boxes, items::coins).chain());
    let mut karts = w.query::<&Kart>();
    let len = w.resource::<Track>().len;
    let goal = len * 3.;

    let mut tally = [Tally::default(); FIELD];
    let mut recent: [Vec<usize>; FIELD] = default();
    let mut uses: Vec<(usize, usize, Item, usize, f32)> = vec![];
    let mut history: Vec<[f32; FIELD]> = vec![];
    let mut ranks: Vec<[u8; FIELD]> = vec![];
    let (mut leader, mut leads, mut late_leads, mut passes) = (FIELD, 0, 0, 0);
    let mut last_ranks = [0usize; FIELD];
    // How long each kart has been going nowhere for no good reason
    let mut stuck = [0f32; FIELD];
    let mut spots: Vec<(char, i32)> = vec![];
    let mut landed = [0u32; Item::ALL.len()];
    let mut front = 0.;
    for tick in 0.. {
        run.run(&mut w);
        w.resource_mut::<Time>().advance_by(std::time::Duration::from_secs_f32(DT));
        w.resource_mut::<Particles>().clear();
        w.insert_resource(SfxQueue::default());
        let clock = w.resource::<Race>().clock;
        let hit_by = std::mem::take(&mut w.resource_mut::<Blows>().0);
        let gone = std::mem::take(&mut w.resource_mut::<Used>().0);
        let (mut prog, mut rank) = ([0f32; FIELD], [0u8; FIELD]);
        let mut home = 0;
        for k in karts.iter(&w) {
            prog[k.slot] = k.progress;
            rank[k.slot] = k.rank as u8;
            front = k.progress.max(front);
            home += k.finish.is_some() as usize;
            if k.finish.is_some() {
                continue;
            }
            let t = &mut tally[k.slot];
            let e = k.ev;
            t.falls += e.fell as u32;
            t.bumps += (e.bump > 9.) as u32;
            t.blocks += (e.block || e.shield_pop) as u32;
            t.boosts += e.boost as u32;
            t.drafts += e.draft as u32;
            t.lost += (k.spin_t > 0. || k.squash_t > 0. || k.respawn_t > 0. || k.slow_t > 0.) as u8 as f32 * DT;
            t.slow += (k.offroad && k.grounded) as u8 as f32 * DT;
            t.air += (!k.grounded) as u8 as f32 * DT;
            let still = k.speed.abs() < 4. && k.spin_t <= 0. && k.squash_t <= 0. && k.respawn_t <= 0. && clock > 2.;
            let was = stuck[k.slot];
            stuck[k.slot] = if still { was + DT } else { 0. };
            let wedged = was < 1. && stuck[k.slot] >= 1.;
            for (on, c) in [(e.hit, 'h'), (e.fell, 'f'), (e.bump > 12., 'b'), (wedged, 'w')] {
                if on {
                    spots.push((c, k.s as i32 / 10 * 10));
                }
            }
            if e.hit {
                t.hits += 1;
                let r = &mut recent[k.slot];
                r.push(tick);
                t.pile = t.pile.max(r.iter().filter(|x| **x + 720 > tick).count() as u32);
            }
            // Places swapped for longer than a moment
            if tick % 60 == 0 && clock > 3. {
                passes += (last_ranks[k.slot] > k.rank) as u32;
                last_ranks[k.slot] = k.rank;
                if k.rank == 1 && leader != k.slot {
                    leads += (leader < FIELD) as u32;
                    late_leads += (leader < FIELD && k.progress > len * 2.) as u32;
                    leader = k.slot;
                }
            }
        }
        for (by, on, it) in hit_by {
            landed[it as usize] += 1;
            if by != on && !matches!(it, Item::Pulse | Item::Hook) {
                tally[on].struck += 1;
            }
        }
        for (slot, it) in gone {
            uses.push((tick, slot, it, rank[slot] as usize, clock));
        }
        history.push(prog);
        ranks.push(rank);
        if home == FIELD || clock > 420. {
            break;
        }
    }
    let end = |slot: usize| history.iter().position(|p| p[slot] >= goal).unwrap_or(history.len() - 1);
    let mut order: Vec<_> = karts.iter(&w).map(|k| (k.rank, k.slot, k.racer, k.finish.unwrap_or(999.), k.coins)).collect();
    order.sort_by_key(|o| o.0);
    let t0 = order[0].3;
    writeln!(
        out,
        "R {} {} {} {} {} time={t0:.2} second={:.2} fourth={:.2} last={:.2} me={} leads={leads} late={late_leads} passes={passes}",
        h.track, h.class, h.difficulty, h.skill, h.seed, order[1].3 - t0, order[3].3 - t0, order[7].3 - t0, order.iter().find(|o| o.1 == me).unwrap().0
    )
    .unwrap();
    for (rank, slot, racer, time, coins) in &order {
        let t = tally[*slot];
        let (b, s, level) = &rides[*slot];
        writeln!(
            out,
            "K {} {} {} {} {} racer={racer} grid={} rank={rank} time={time:.2} hits={} struck={} falls={} bumps={} blocks={} boosts={} drafts={} lost={:.1} pile={} off={:.1} air={:.1} coins={coins} level={level} body={} tires={} wing={} speed={:.4} accel={:.3} handling={:.4} weight={:.3} offroad={:.3}",
            h.track, h.class, h.difficulty, h.skill, h.seed, slot + 1, t.hits, t.struck, t.falls, t.bumps, t.blocks, t.boosts, t.drafts, t.lost, t.pile, t.slow, t.air,
            b.0[BODY], b.0[TIRES], b.0[WING], s.speed, s.accel, s.handling, s.weight, s.offroad
        )
        .unwrap();
    }
    // Ground made up on the rest of the field, in metres
    let gain = |tick: usize, slot: usize| {
        let (a, b) = (&history[tick], history.get(tick + LATER)?);
        if history[tick + LATER].iter().any(|p| *p >= goal) || end(slot) < tick + LATER {
            return None;
        }
        let rest = |p: &[f32; FIELD]| (p.iter().sum::<f32>() - p[slot]) / 7.;
        Some((b[slot] - a[slot]) - (rest(b) - rest(a)))
    };
    for (tick, slot, it, rank, _) in &uses {
        if let Some(g) = gain(*tick, *slot) {
            writeln!(out, "U {} {rank} {g:.1}", *it as usize).unwrap();
        }
    }
    for tick in (300..history.len()).step_by(300) {
        for slot in 0..FIELD {
            if let Some(g) = gain(tick, slot) {
                writeln!(out, "B {} {g:.1}", ranks[tick][slot]).unwrap();
            }
        }
    }
    writeln!(out, "L {}", landed.map(|n| n.to_string()).join(" ")).unwrap();
    for (c, s) in spots {
        writeln!(out, "S {} {c} {s}", h.track).unwrap();
    }
    out
}

/// How a battle between computer drivers went.
#[derive(Default, Clone, PartialEq, Debug)]
struct Bout {
    /// Points, knockouts and times knocked out, by grid slot.
    sides: [(u32, u32, u32); FIELD],
    /// Seconds spent going nowhere, backing up, and on the upper level.
    still: [f32; FIELD],
    back: [f32; FIELD],
    high: [f32; FIELD],
    /// Uses and hits of each item. Rams count as hits with a turbo.
    used: [u32; Item::ALL.len()],
    landed: [u32; Item::ALL.len()],
    /// Where karts stood still.
    spots: Vec<(i32, i32, i32)>,
    leads: u32,
    builds: [usize; FIELD],
}
fn bout(arena: usize, difficulty: usize, minutes: f32, mixed: bool, seed: u32) -> Bout {
    use crate::battle::{self, *};
    let mut w = world(TRACKS.len() + arena);
    let mut out = Bout::default();
    let mut rng = Rng::new(seed * 977 + 5);
    let mut order: Vec<usize> = (0..CAST).collect();
    for i in (1..CAST).rev() {
        order.swap(i, rng.index(i + 1));
    }
    for (slot, r) in order.into_iter().take(FIELD).enumerate() {
        let t = w.resource::<Track>();
        let mut k = Kart::new(r, if mixed { Build::random(&mut rng) } else { RACERS[r].build }, t, slot);
        out.builds[slot] = r;
        line_up(&mut k, t);
        w.spawn((k, Fighter::new(seed * 131 + slot as u32 * 9, WITS[difficulty]), Transform::default(), Visibility::Inherited));
    }
    w.insert_resource(Settings { difficulty, ..default() });
    let mut race = Race::default();
    (race.clock, race.autopilot, race.rng) = (-0.5, true, Rng::new(seed * 7919));
    w.insert_resource(race);
    w.resource_mut::<Battle>().begin(minutes);
    w.resource_mut::<Time>().advance_by(std::time::Duration::from_secs_f32(DT));
    let mut run = Schedule::default();
    run.set_executor(bevy::ecs::schedule::SingleThreadedExecutor::new());
    run.add_systems((battle::simulate, hands, items::fire, used, items::powers, crate::blast::animate, items::shots, battle::score, blows, items::tally, items::boxes).chain());
    let mut karts = w.query::<&Kart>();
    let mut leader = FIELD;
    while !w.resource::<Battle>().over {
        run.run(&mut w);
        w.resource_mut::<Time>().advance_by(std::time::Duration::from_secs_f32(DT));
        w.resource_mut::<Particles>().clear();
        w.insert_resource(SfxQueue::default());
        for (_, _, it) in std::mem::take(&mut w.resource_mut::<Blows>().0) {
            out.landed[it as usize] += 1;
        }
        for (_, it) in std::mem::take(&mut w.resource_mut::<Used>().0) {
            out.used[it as usize] += 1;
        }
        if w.resource::<Race>().clock < 1. {
            continue;
        }
        for k in karts.iter(&w) {
            assert!(k.pos.is_finite() && k.pos.y > -1. && k.pos.x.abs() < 60. && k.pos.z.abs() < 60., "slot {} is at {}", k.slot, k.pos);
            if k.rank == 1 && k.slot != leader {
                leader = k.slot;
                out.leads += 1;
            }
            out.high[k.slot] += (k.pos.y > 4.) as u8 as f32 * DT;
            if k.spin_t > 0. || k.respawn_t > 0. || k.squash_t > 0. {
                continue;
            }
            out.back[k.slot] += (k.speed < -1.) as u8 as f32 * DT;
            if k.speed.abs() < 2.5 && k.pivot < 0.1 {
                out.still[k.slot] += DT;
                out.spots.push(((k.pos.x / 4.).round() as i32 * 4, k.pos.y.round() as i32, (k.pos.z / 4.).round() as i32 * 4));
            }
        }
    }
    let b = w.resource::<Battle>();
    out.sides = b.sides.map(|s| (s.points, s.knocks, s.falls));
    out
}

#[test]
fn battles_are_lively_and_repeat_exactly() {
    let runs = par(6, |i| bout(0, i % 3, 2., i > 2, 11 + i as u32));
    assert_eq!(runs[1], bout(0, 1, 2., false, 12));
    for r in &runs {
        let points: u32 = r.sides.iter().map(|s| s.0).sum();
        assert!(points > 14, "hardly a fight: {r:?}");
        // Nobody spends a battle nosing into a wall
        for (still, back) in r.still.iter().zip(r.back) {
            assert!(still + back < 26., "stuck for {still:.0} s, and backing up for {back:.0} s");
        }
    }
}

/// `cargo test battle_report -- --ignored --nocapture`
#[test]
#[ignore = "a report to read"]
fn battle_report() {
    for difficulty in 0..3 {
        let n = 24;
        let runs = par(n, |i| bout(0, difficulty, 3., i % 2 == 1, 100 + i as u32));
        let all = (n * FIELD) as f32;
        let sum = |f: &dyn Fn(&Bout) -> f32| runs.iter().map(f).sum::<f32>();
        println!("== {} over {n} battles of 3 minutes", DIFFICULTY[difficulty].0);
        println!("each kart: {:.1} points, {:.1} knocked out, still {:.1} s, backing up {:.1} s, upstairs {:.0} s", sum(&|r| r.sides.iter().map(|s| s.0 as f32).sum()) / all, sum(&|r| r.sides.iter().map(|s| s.2 as f32).sum()) / all, sum(&|r| r.still.iter().sum()) / all, sum(&|r| r.back.iter().sum()) / all, sum(&|r| r.high.iter().sum()) / all);
        let mut tops: Vec<Vec<u32>> = runs.iter().map(|r| r.sides.iter().map(|s| s.0).collect()).collect();
        tops.iter_mut().for_each(|t| t.sort_by(|a, b| b.cmp(a)));
        println!("place by place: {:?}, {:.1} changes of lead", (0..FIELD).map(|i| (tops.iter().map(|t| t[i]).sum::<u32>() as f32 / n as f32 * 10.).round() / 10.).collect::<Vec<_>>(), sum(&|r| r.leads as f32) / n as f32);
        println!("points by start: {:?}", (0..FIELD).map(|i| (runs.iter().map(|r| r.sides[i].0).sum::<u32>() as f32 / n as f32 * 10.).round() / 10.).collect::<Vec<_>>());
        for it in Item::ALL {
            let (u, l) = runs.iter().fold((0, 0), |a, r| (a.0 + r.used[it as usize], a.1 + r.landed[it as usize]));
            println!("   {:14} used {u:5}  landed {l:5}  {:.2}", format!("{it:?}"), l as f32 / u.max(1) as f32);
        }
        let mut at: std::collections::HashMap<(i32, i32, i32), u32> = default();
        runs.iter().flat_map(|r| &r.spots).for_each(|s| *at.entry(*s).or_default() += 1);
        let mut at: Vec<_> = at.into_iter().collect();
        at.sort_by_key(|a| std::cmp::Reverse(a.1));
        println!("stuck at (seconds): {:?}", at.iter().take(14).map(|(p, n)| (*p, n / 60)).collect::<Vec<_>>());
    }
}

/// The seconds a lone kart takes over two laps, for comparing parts.
fn alone(t: &Track, racer: usize, b: Build) -> f32 {
    let mut k = Kart::new(racer, b, t, 0);
    let mut brain = ai::Brain::new(3, 1.);
    let mut time = 0.;
    while k.progress < 2. * t.len && time < 300. {
        k.ev = default();
        let see = ai::Sight { hazards: ai::hazards(t, &k, time, &[]), tide: -99., ..default() };
        k.input = ai::drive(&mut brain, &k, t, &see, DT);
        k.clock = time;
        for _ in 0..2 {
            k.step(t, DT / 2.);
            k.input.drift_pressed = false;
        }
        k.touch_pads(t);
        time += DT;
    }
    time
}

/// The heats of one sweep. Each track meets every difficulty and skill, `rounds` times over.
fn sweep(rounds: u32, garage: Garage) -> Vec<Heat> {
    let mut v = vec![];
    for round in 0..rounds {
        for track in 0..TRACKS.len() {
            for difficulty in 0..3 {
                for skill in WITS {
                    // Mostly at the usual speed, with every fourth heat in another class
                    let n = v.len() as u32;
                    let class = if n % 4 == 3 { [0, 1, 3][(n / 4 % 3) as usize] } else { 2 };
                    v.push(Heat { garage, track, class, difficulty, skill, seed: round * 1000 + n });
                }
            }
        }
    }
    v
}

#[test]
fn a_heat_finishes_and_repeats_exactly() {
    let h = Heat { garage: Garage::Stock, track: 18, class: 2, difficulty: 1, skill: 0.6, seed: 3 };
    let a = heat(&h);
    assert_eq!(a, heat(&h));
    assert!(a.lines().filter(|l| l.starts_with("U ")).count() > 10, "items go unused: {a}");
    assert_eq!(a.lines().filter(|l| l.starts_with("K ") && !l.contains("time=999")).count(), FIELD, "{a}");
}

/// TUNE is `shard/of/rounds`, with `mixed`, `loose` or `stacked` after it for karts other than the usual, or
/// `parts/shard/of`.
#[test]
#[ignore]
fn tune() {
    let plan = std::env::var("TUNE").unwrap_or("0/64/1".into());
    let f: Vec<&str> = plan.split('/').collect();
    let n = |i: usize| f[i].parse::<usize>().unwrap();
    // The test's own name is still on this line
    println!();
    if f[0] == "parts" {
        for track in (0..TRACKS.len()).filter(|t| t % n(2) == n(1)) {
            let t = Track::new(track);
            let plain = Build([0; 12]);
            for (slot, count) in [(BODY, BODIES.len()), (TIRES, WHEEL_SETS.len()), (WING, WINGS.len())] {
                for part in 0..count {
                    let mut b = plain;
                    b.0[slot] = part as u8;
                    println!("P {track} {slot} {part} {:.2}", alone(&t, 10, b));
                }
            }
            for r in 0..CAST {
                println!("P {track} 9 {r} {:.2}", alone(&t, r, RACERS[r].build));
            }
        }
        return;
    }
    let garage = match f.get(3) {
        Some(&"mixed") => Garage::Mixed,
        Some(&"loose") => Garage::Loose,
        Some(&"stacked") => Garage::Stacked,
        _ => Garage::Stock,
    };
    for (_, h) in sweep(n(2) as u32, garage).iter().enumerate().filter(|h| h.0 % n(1) == n(0)) {
        print!("{}", heat(h));
    }
}

/// One time trial with the computer driving, exactly as the game would record it.
fn solo(track: &Track, class: usize, racer: usize, build: Build, level: f32, seed: u32) -> Option<Tape> {
    let mut w = World::new();
    w.register_required_components::<Mesh3d, Visibility>();
    w.init_resource::<Assets<Mesh>>();
    w.init_resource::<Assets<StandardMaterial>>();
    w.init_resource::<Assets<ModelMaterial>>();
    w.init_resource::<Assets<crate::blast::Glow>>();
    w.init_resource::<Particles>();
    w.init_resource::<SfxQueue>();
    w.init_resource::<Time>();
    w.init_resource::<Controls>();
    w.init_resource::<crate::battle::Battle>();
    use bevy::ecs::system::RunSystemOnce;
    w.run_system_once(crate::materials::setup).unwrap();
    w.run_system_once(items::setup_art).unwrap();
    w.run_system_once(crate::blast::setup).unwrap();
    w.insert_resource(track.clone());
    w.run_system_once(|mut c: Commands, art: Res<items::ItemArt>, kit: Res<Kit>, t: Res<Track>| items::spawn_coins(&mut c, &art, &kit, &t)).unwrap();
    let mut k = Kart::new(racer, build, track, 0);
    k.rush = CLASS[class].1;
    crate::trial::stock(&mut k);
    w.spawn((k, ai::Brain::new(seed, level), Transform::default(), Visibility::Inherited, Player(0)));
    w.insert_resource(Settings { track: track.index, class, laps: 3, ..default() });
    let mut trial = Trial::default();
    (trial.on, trial.pick) = (true, Pick::Nobody);
    trial.arm(track, class);
    w.insert_resource(trial);
    let mut race = Race::default();
    (race.clock, race.autopilot) = (-1.3, true);
    race.rng = Rng::new(seed);
    w.insert_resource(race);
    w.resource_mut::<Time>().advance_by(std::time::Duration::from_secs_f32(DT));
    let mut run = Schedule::default();
    run.set_executor(bevy::ecs::schedule::SingleThreadedExecutor::new());
    run.add_systems((simulate, crate::trial::run, items::fire, items::coins).chain());
    for tick in 0..60 * 240 {
        // The best of them know about the rocket start
        if tick == 20 && level > 0.5 {
            w.resource_mut::<Controls>().kart[0].gas = 1.;
        }
        run.run(&mut w);
        w.resource_mut::<Time>().advance_by(std::time::Duration::from_secs_f32(DT));
        w.resource_mut::<Particles>().clear();
        w.insert_resource(SfxQueue::default());
        if let Some(t) = w.resource_mut::<Trial>().last.take() {
            return Some(t);
        }
    }
    None
}

/// Drive the ghosts that medals are won against, and pack them into `assets/ghosts/medals.bin`:
///   CARGO_PROFILE_DEV_OPT_LEVEL=3 cargo test record_medals -- --ignored --nocapture
/// Gold is the best of many strong runs in karts of all kinds, so what it drives suits the course. Silver and
/// bronze are the runs closest to being a fair step slower. Takes about a minute, and needs doing again
/// after a change to a track or to how karts drive.
#[test]
#[ignore]
fn record_medals() {
    const STRONG: usize = 96;
    const LEVELS: [f32; 5] = [-1.2, -0.6, 0., 0.3, 0.7];
    let path = concat!(env!("CARGO_MANIFEST_DIR"), "/assets/ghosts/medals.bin");
    // ONLY=0,4 records just those tracks and keeps the rest
    let only: Option<Vec<usize>> = std::env::var("ONLY").ok().map(|v| v.split(',').map(|n| n.parse().unwrap()).collect());
    let old = std::fs::read(path).unwrap_or_default();
    let mut left = &old[..];
    let mut out: Vec<u8> = vec![];
    for track in 0..TRACKS.len() {
        let from = left;
        for _ in 0..3 * CLASS.len() {
            if left.len() >= 4 {
                let n = u32::from_le_bytes(left[..4].try_into().unwrap()) as usize;
                left = &left[4 + n..];
            }
        }
        if only.as_ref().is_some_and(|o| !o.contains(&track)) {
            out.extend(&from[..from.len() - left.len()]);
            continue;
        }
        let t = Track::new(track);
        for class in 0..CLASS.len() {
            let mut runs: Vec<(usize, Tape)> = par(STRONG + 80, |i| {
                let mut r = Rng::new((i * 77 + track * 1009 + class * 31 + 3) as u32);
                let (racer, b) = (r.index(CAST), Build::random(&mut r));
                let level = if i < STRONG { 1. } else { LEVELS[i % LEVELS.len()] };
                solo(&t, class, racer, b, level, i as u32).filter(|x| x.whole(&t)).map(|x| (i, x))
            })
            .into_iter()
            .flatten()
            .collect();
            runs.sort_by(|a, b| a.1.time().total_cmp(&b.1.time()));
            let gold = runs.iter().position(|r| r.0 < STRONG).unwrap();
            let gold = runs[gold].1.clone();
            // Different drivers, so that there is someone new to meet at each step
            let mut met = vec![gold.racer];
            let mut near = |k: f32| {
                let want = gold.time() * k;
                let r = runs.iter().filter(|r| !met.contains(&r.1.racer)).min_by(|a, b| (a.1.time() - want).abs().total_cmp(&(b.1.time() - want).abs())).unwrap();
                met.push(r.1.racer);
                r.1.clone()
            };
            let (silver, bronze) = (near(1.03), near(1.07));
            println!("M {track} {class} {:.2} {:.4} {:.4} {}", gold.time(), silver.time() / gold.time(), bronze.time() / gold.time(), gold.kart());
            for x in [bronze, silver, gold] {
                let b = x.bytes();
                out.extend((b.len() as u32).to_le_bytes());
                out.extend(b);
            }
        }
    }
    std::fs::write(path, out).unwrap();
}
