//! Development harness: plays the game with no window and saves screenshots.
//!
//! `ultra-kart --shots OUT_DIR --at 0.5,6,12 [--menu] [--track N] [--racer N] [--build 0,0,0,0,0,0,0,0,0,0,0,0]
//! [--quality N] [--class N] [--res N] [--laps N] [--labels N] [--give ITEM] [--rival-give ITEM] [--keys TIME:KEY,...] [--moments NAME,...] [--burst N]
//! [--inputs TIME:PLAYER:BUTTON,...] [--players N] [--side] [--assist] [--short] [--live] [--watch] [--hz 20..60] [--clean] [--zoom N] [--size WxH] [--trial MEDAL]
//! [--mirror] [--arena N] [--minutes 0..2] [--update getting|ready|stuck|real] [--eyes X,Y,Z,X,Y,Z;...]`
use crate::{blast::Shape, kart::TIERS, race::*, racers::*, track::TRACKS, update::{self, Updates}};
use bevy::{
    app::ScheduleRunnerPlugin,
    prelude::*,
    render::{
        render_resource::{PipelineCache, TextureFormat, TextureUsages},
        view::screenshot::{Screenshot, save_to_disk},
    },
    time::TimeUpdateStrategy,
    window::ExitCondition,
    winit::WinitPlugin,
};
use std::time::{Duration, Instant};

#[derive(Resource, Clone)]
pub struct Plan {
    pub settings: Settings,
    pub target: Option<Handle<Image>>,
    dir: String,
    at: Vec<f32>,
    menu: bool,
    give: Option<usize>,
    rival_give: Option<usize>,
    /// Also capture the first frame of each named moment.
    moments: Vec<String>,
    /// How many more pictures to take after each moment, twenty a second, and those still to come.
    burst: u32,
    reel: Option<(String, u32)>,
    hz: u32,
    frame: u32,
    warm: u32,
    tail: u32,
    t0: Option<Instant>,
    tally: [u32; 5],
    /// Scripted key presses, as `time:Key`.
    keys: Vec<(f32, KeyCode)>,
    /// Real time and real controls, for trying out a controller.
    live: bool,
    /// Real time, but with the computer driving, to record how it sounds.
    watch: bool,
    /// Leave the interface out of the picture.
    clean: bool,
    /// Go straight to the prize-giving of this cup.
    podium: Option<usize>,
    /// Watch the look round the track before the race.
    tour: bool,
    /// Whole-run GPU milliseconds: total and samples.
    gpu: (f64, u32),
    /// One lap a race, to get through a cup quickly.
    short: bool,
    /// A time trial, against the ghost of this medal.
    trial: Option<usize>,
    /// A battle in this arena.
    arena: Option<usize>,
    update: Option<String>,
    /// Look from one place at another instead of following a kart: one pair for each picture.
    pub eyes: Vec<[f32; 6]>,
    /// Draw this many times larger, to find what each pixel costs.
    zoom: u32,
    /// Shape of the picture in pixels.
    size: UVec2,
}

impl Plan {
    /// Whether saved ghosts are wanted. Set XDG_DATA_HOME to use some other than your own.
    pub fn ghosts(&self) -> bool {
        self.trial.is_some()
    }
    /// A version said to be on its way, in place or out of reach: `--update getting`, `ready` or `stuck`.
    /// With `real` the game looks for one as it would when played.
    pub fn updates(&self) -> Updates {
        let v = || "9.9.9".to_string();
        match self.update.as_deref() {
            Some("getting") => Updates::posed(update::State::Getting(v(), 42)),
            Some("ready") => Updates::posed(update::State::Ready(v())),
            Some("stuck") => Updates::posed(update::State::Stuck(v())),
            Some("real") => Updates::new(),
            _ => default(),
        }
    }
    /// Width and height of the pictures.
    pub fn pixels(&self) -> UVec2 {
        self.size * self.zoom
    }
    /// What to build first.
    pub fn place(&self) -> usize {
        self.arena.map_or(self.settings.track, |a| TRACKS.len() + a)
    }
    pub fn from_args() -> Option<Self> {
        let a: Vec<String> = std::env::args().collect();
        let get = |k: &str| a.iter().position(|x| x == k).and_then(|i| a.get(i + 1)).cloned();
        let num = |k: &str, d: usize| get(k).and_then(|v| v.parse().ok()).unwrap_or(d);
        let dir = get("--shots")?;
        let mut s = Settings {
            track: num("--track", 0).min(TRACKS.len() - 1),
            racers: { let r = num("--racer", 0); std::array::from_fn(|i| (r + i * 3) % CAST) },
            humans: num("--players", 1).clamp(1, 4),
            unsaved: true,
            won: (1u32 << num("--won", 0).min(crate::unlocks::COUNT)) - 1,
            stacked: !a.iter().any(|x| x == "--side"),
            assist: a.iter().any(|x| x == "--assist"),
            quality: num("--quality", 1).min(3),
            res: num("--res", 1).min(crate::view::STEPS.len()),
            laps: num("--laps", 3),
            mirror: a.iter().any(|a| a == "--mirror"),
            minutes: num("--minutes", 1).min(crate::battle::LONG.len() - 1),
            class: num("--class", 2).min(CLASS.len() - 1),
            labels: num("--labels", 0).min(4),
            ..default()
        };
        if let Some(b) = get("--build").and_then(|b| Build::parse(&b)) {
            s.builds[s.racers[0]] = b;
        }
        let mut at: Vec<f32> = get("--at").unwrap_or("1".into()).split(',').filter_map(|v| v.parse().ok()).collect();
        at.sort_by(f32::total_cmp);
        Some(Self {
            settings: s,
            target: None,
            dir,
            at,
            menu: a.iter().any(|x| x == "--menu"),
            rival_give: get("--rival-give").and_then(|v| v.parse().ok()),
            give: get("--give").and_then(|v| v.parse().ok()),
            moments: get("--moments").map(|m| m.split(',').map(String::from).collect()).unwrap_or_default(),
            burst: num("--burst", 0) as u32,
            reel: None,
            hz: num("--hz", 60).clamp(20, 60) as u32,
            frame: 0,
            warm: 90,
            tail: 0,
            t0: None,
            tally: [0; 5],
            live: a.iter().any(|x| x == "--live" || x == "--watch"),
            watch: a.iter().any(|x| x == "--watch"),
            tour: a.iter().any(|x| x == "--tour"),
            podium: get("--podium").and_then(|v| v.parse().ok()),
            clean: a.iter().any(|x| x == "--clean"),
            gpu: (0., 0),
            short: a.iter().any(|x| x == "--short"),
            trial: get("--trial").and_then(|v| v.parse().ok()),
            update: get("--update"),
            arena: get("--arena").and_then(|v| v.parse().ok()),
            eyes: get("--eyes").map(|v| v.split(';').filter_map(|e| e.split(',').filter_map(|v| v.parse().ok()).collect::<Vec<f32>>().try_into().ok()).collect()).unwrap_or_default(),
            zoom: num("--zoom", 1).clamp(1, 6) as u32,
            size: get("--size").and_then(|v| v.split_once('x').and_then(|(w, h)| Some(UVec2::new(w.parse().ok()?, h.parse().ok()?)))).unwrap_or(UVec2::new(1280, 800)),
            keys: get("--keys")
                .map(|k| {
                    k.split(',')
                        .filter_map(|e| {
                            let (t, k) = e.split_once(':')?;
                            let key = match k {
                                "Up" => KeyCode::ArrowUp,
                                "Down" => KeyCode::ArrowDown,
                                "Left" => KeyCode::ArrowLeft,
                                "Right" => KeyCode::ArrowRight,
                                "Esc" => KeyCode::Escape,
                                "F" => KeyCode::KeyF,
                                "R" => KeyCode::KeyR,
                                "C" => KeyCode::KeyC,
                                "Space" => KeyCode::Space,
                                "W" => KeyCode::KeyW,
                                "A" => KeyCode::KeyA,
                                "S" => KeyCode::KeyS,
                                "D" => KeyCode::KeyD,
                                "E" => KeyCode::KeyE,
                                "Back" => KeyCode::Backspace,
                                _ => KeyCode::Enter,
                            };
                            Some((t.parse().ok()?, key))
                        })
                        .collect()
                })
                .unwrap_or_default(),
        })
    }
}

pub fn headless(app: &mut App, plan: &Plan) {
    // Menu tests can supply independent presses for seats without physical
    // gamepads. A shared menu action still comes from the keyboard script.
    let mut args = std::env::args();
    if let Some(inputs) = args.find(|s| s == "--inputs").and_then(|_| args.next()) {
        let mut events = inputs.split(',').map(|e| {
            let mut fields = e.split(':');
            let t = fields.next().unwrap().parse::<f32>().expect("button time");
            let p = fields.next().unwrap().parse::<usize>().expect("player number");
            assert!((1..=plan.settings.humans).contains(&p));
            (t, p - 1, fields.next().expect("button name").to_string())
        }).collect::<Vec<_>>();
        events.sort_by(|a, b| b.0.total_cmp(&a.0));
        let script = move |plan: Res<Plan>, mut ctl: ResMut<crate::pad::Controls>| {
            if plan.frame <= 4 { return; }
            let t = (plan.frame - 4) as f32 / plan.hz as f32;
            while events.last().is_some_and(|e| e.0 <= t) {
                let (_, player, key) = events.pop().unwrap();
                let m = &mut ctl.each[player];
                match key.as_str() {
                    "Ready" => m.ok = true,
                    "Back" => m.back = true,
                    "Up" => m.menu.y = -1,
                    "Down" => m.menu.y = 1,
                    "Left" => m.menu.x = -1,
                    "Right" => m.menu.x = 1,
                    _ => panic!("unknown menu button {key}"),
                }
            }
        };
        app.add_systems(Update, script.after(crate::pad::read).before(crate::ui::menu).run_if(in_state(Screen::Menu)));
    }
    app.add_plugins(
        DefaultPlugins
            .set(crate::audio::log())
            .set(WindowPlugin { primary_window: None, exit_condition: ExitCondition::DontExit, ..default() })
            .disable::<WinitPlugin>(),
    )
    .add_plugins(ScheduleRunnerPlugin::run_loop(Duration::ZERO))
    .add_plugins(bevy::render::diagnostic::RenderDiagnosticsPlugin)
    .insert_resource(TimeUpdateStrategy::ManualDuration(Duration::from_secs_f64(1. / plan.hz as f64)));
    let mut img = Image::new_target_texture(plan.pixels().x, plan.pixels().y, TextureFormat::Rgba8UnormSrgb, None);
    img.texture_descriptor.usage |= TextureUsages::COPY_SRC;
    let h = app.world_mut().resource_mut::<Assets<Image>>().add(img);
    app.insert_resource(Plan { target: Some(h), ..plan.clone() });
    let _ = std::fs::create_dir_all(&plan.dir);
    // Shaders asked for during a race leave a gap until they are built
    app.sub_app_mut(bevy::render::RenderApp).add_systems(bevy::render::Render, |cache: Res<PipelineCache>, mut last: Local<(usize, usize)>, mut frame: Local<u32>| {
        *frame += 1;
        let now = (cache.pipelines().count(), cache.waiting_pipelines().count());
        if now != *last {
            info!("shot shaders {} with {} waiting at render frame {}", now.0, now.1, *frame);
            *last = now;
        }
    });
}

pub fn drive(
    mut c: Commands,
    mut p: ResMut<Plan>,
    mut race: ResMut<Race>,
    screen: Res<State<Screen>>,
    mut next: ResMut<NextState<Screen>>,
    mut exit: MessageWriter<AppExit>,
    mut input: ResMut<ButtonInput<KeyCode>>,
    mut meter: Local<Option<Screen>>,
    diag: Res<bevy::diagnostic::DiagnosticsStore>,
    mut set: ResMut<Settings>,
    mut karts: Query<(&mut crate::kart::Kart, Has<Player>)>,
    mut roots: Query<&mut Visibility, With<crate::ui::ScreenRoot>>,
    (mut cup, mut trial, mut battle): (ResMut<Cup>, ResMut<crate::trial::Trial>, ResMut<crate::battle::Battle>),
    (track, horns, comets): (Option<Res<crate::track::Track>>, Query<&crate::items::Wave>, Query<&crate::items::Hunter>),
    blasts: Query<(&crate::blast::Blast, &Transform)>,
) {
    race.autopilot = !p.live || p.watch;
    if p.short && set.laps != 1 {
        set.laps = 1;
    }
    if p.live {
        std::thread::sleep(Duration::from_micros(16_000));
    }
    if p.clean {
        for mut v in &mut roots {
            *v = Visibility::Hidden;
        }
    }
    p.frame += 1;
    if p.frame < 4 {
        return;
    }
    if !p.menu && *screen.get() == Screen::Menu {
        if let Some(m) = p.trial {
            trial.on = true;
            trial.pick = if m < 3 { crate::trial::Pick::Medal(m) } else { default() };
        }
        if let Some(a) = p.arena {
            (battle.on, battle.arena) = (true, a);
        }
        next.set(Screen::Race);
        return;
    }
    // Hold the clock while shaders compile
    if p.warm > 0 {
        p.warm -= 1;
        if !p.menu {
            race.clock = if p.tour { READY - TOUR } else { READY + 0.01 };
        }
        p.frame = 4;
        std::thread::sleep(Duration::from_millis(20));
        return;
    }
    let t0 = *p.t0.get_or_insert_with(Instant::now);
    if let Some(id) = p.podium.take_if(|_| *screen.get() == Screen::Race) {
        *cup = Cup::start(id);
        let mut order: Vec<_> = karts.iter().map(|k| (!k.1, k.0.racer)).collect();
        order.sort_unstable();
        cup.score(&order.into_iter().map(|o| o.1).collect::<Vec<_>>());
        let book = set.book();
        set.trophies[id][book] = 1;
        next.set(Screen::Podium);
    }
    let t = (p.frame - 4) as f32 / p.hz as f32;
    input.release_all();
    while p.keys.first().is_some_and(|k| k.0 <= t) {
        let k = p.keys.remove(0).1;
        input.press(k);
        info!("shot key {k:?} at {t:.2} paused={} clock={:.2}", race.paused, race.clock);
    }
    if *meter != Some(*screen.get()) {
        *meter = Some(*screen.get());
        info!("shot screen {:?} at {t:.2} with {} karts", screen.get(), karts.iter().count());
    }
    if p.frame % (3 * p.hz) == 0 {
        for (mut k, me) in &mut karts {
            let grant = if me { p.give } else if k.rank == FIELD { p.rival_give } else { None };
            if let Some(g) = grant.filter(|_| k.item.is_none()) {
                let item = crate::items::Item::ALL[g % crate::items::Item::ALL.len()];
                k.item = Some(item);
                k.item_n = item.uses();
            }
        }
    }
    for (k, _) in &karts {
        let e = k.ev;
        for (n, on) in [e.hit, e.shield_pop, e.boost, e.trick, e.fell].into_iter().enumerate() {
            p.tally[n] += on as u32;
        }
    }
    if let Some((k, _)) = karts.iter().find(|k| k.1) {
        let hit = |m: &str| match m {
            "drift" => k.drift_dir != 0. && k.tier() >= 1 && k.drift_charge > 1.,
            "tier" => k.drift_dir != 0. && k.tier() >= 2 && k.drift_charge > TIERS[1] + 0.2,
            "air" => k.air > 0.25,
            // Just landed an item on someone
            "strike" => race.me[0].strike.is_some_and(|s| s.t > 0.35),
            // Number these for one shot a frame
            _ if m.starts_with("fist") => k.gloat_t > 0. && k.gloat_t < 1.5,
            "purse" => k.coins >= 6,
            "draft" => k.draft > 0.7,
            "hit" => k.spin_t > 0. && k.spin_t < 0.9,
            "slow" => k.slow_t > 0. && k.slow_t < 2.3,
            "trail" => k.trail && k.throw_t > 0.5,
            "block" => k.ev.block,
            "glide" => k.glide && k.air > 1.5,
            "hover" => k.hover > 0.99,
            "surge" => k.ev.surge,
            // Just let go of an item
            "used" => k.throw_t < 0.02,
            // Going off in view ahead
            "burst" | "splat" | "bolt" | "sights" => {
                let want = match m { "burst" => Shape::Burst, "splat" => Shape::Splat, "bolt" => Shape::Bolt, _ => Shape::Target };
                let ahead = crate::util::heading(k.yaw);
                blasts.iter().any(|(b, at)| b.shape == want && (3. ..28.).contains(&(at.translation - k.pos).dot(ahead)))
            }
            "horn" => !horns.is_empty(),
            "comet" => !comets.is_empty(),
            // A Comet has just picked them
            "marked" => k.lock_on.is_some(),
            "lock" => k.lock_on.is_some_and(|left| left < 0.72),
            "wade" => k.wade > 0.18 && k.grounded,
            "float" => k.wade > 0.9,
            "shield" => k.shield_t > 0. && k.shield_t < 8.,
            "over" => k.over_t > 0. && k.over_t < 4.5,
            "squash" => k.squash_t > 0. && k.squash_t < 1.4,
            "fell" => k.respawn_t > 0. && k.respawn_t < 0.8,
            // `m3`: coming up to the fourth machine
            _ => track.as_ref().is_some_and(|t| m.strip_prefix('m').and_then(|n| n.parse::<usize>().ok()).and_then(|n| t.machines.get(n)).is_some_and(|m| (8. ..12.).contains(&t.delta(k.s, m.s)))),
        };
        if let Some(i) = p.moments.iter().position(|m| hit(m)) {
            let m = p.moments.remove(i);
            info!("shot moment {m} at {t:.1}");
            let path = format!("{}/{m}.png", p.dir);
            c.spawn(Screenshot::image(p.target.clone().unwrap())).observe(save_to_disk(path));
            p.reel = Some((m, 0));
        }
    }
    let last = p.burst * 3;
    if let Some((m, n)) = p.reel.take_if(|r| r.1 >= last) {
        info!("shot reel {m} done after {n}");
    }
    let dir = p.dir.clone();
    if let Some((m, n)) = &mut p.reel {
        *n += 1;
        if *n % 3 == 0 {
            let path = format!("{dir}/{m}-{:03}.png", *n / 3);
            c.spawn(Screenshot::image(p.target.clone().unwrap())).observe(save_to_disk(path));
        }
    }
    if p.at.first().is_some_and(|a| *a <= t) {
        let a = p.at.remove(0);
        let path = format!("{}/{:06.2}.png", p.dir, a);
        c.spawn(Screenshot::image(p.target.clone().unwrap())).observe(save_to_disk(path));
        for (k, me) in &karts {
            if me {
                info!("shot {a}: paused={} s={:.0} lat={:.1} v={:.1} rank={} prog={:.0} clock={:.1} item={:?} screen={:?}", race.paused, k.s, k.lat, k.speed, k.rank, k.progress, race.clock, k.item, screen.get());
            }
        }
    }
    if p.frame % 60 == 0 && *screen.get() == Screen::Race {
        let ms: f64 = diag.iter().filter(|d| d.path().as_str().ends_with("elapsed_gpu")).filter_map(|d| d.average()).sum();
        p.gpu = (p.gpu.0 + ms, p.gpu.1 + 1);
    }
    if p.at.is_empty() {
        p.tail += 1;
        if p.tail == 1 {
            info!("{:.0} frames per second over {:.1}s of play", p.frame as f32 / t0.elapsed().as_secs_f32(), t);
        }
        // Real time, so pending screenshots reach the disk
        std::thread::sleep(Duration::from_millis(15));
        if p.tail > 60 {
            let sum: f64 = diag.iter().filter(|d| d.path().as_str().ends_with("elapsed_gpu")).filter_map(|d| d.average()).sum();
            info!("shot tally: hits, shield pops, boosts, tricks, falls = {:?}", p.tally);
            info!("gpu total {sum:.3} ms, whole run {:.3} ms", p.gpu.0 / p.gpu.1.max(1) as f64);
            for d in diag.iter().filter(|d| d.path().as_str().ends_with("elapsed_gpu")) {
                if let Some(v) = d.average().filter(|v| *v > 0.04) {
                    info!("gpu {:>7.3} ms  {}", v, d.path());
                }
            }
            exit.write(AppExit::Success);
        }
    }
}

/// Put the camera where it was asked for.
pub fn look(p: Res<Plan>, mut cam: Query<&mut Transform, With<crate::view::Eye>>, mut all: Local<usize>) {
    *all = (*all).max(p.at.len());
    let Some(e) = p.eyes.get((*all - p.at.len()).min(p.eyes.len().max(1) - 1)) else { return };
    for mut t in &mut cam {
        *t = Transform::from_xyz(e[0], e[1], e[2]).looking_at(Vec3::new(e[3], e[4], e[5]), Vec3::Y);
    }
}
