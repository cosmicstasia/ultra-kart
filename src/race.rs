//! Race flow: settings, starting grid, input, ranking and the chase camera.
use crate::{ai, audio::*, fx, items::*, kart::*, materials::*, racers::RACERS, track::*, util::*, visual, world};
use bevy::{
    anti_alias::{fxaa::Fxaa, smaa::Smaa},
    input::gamepad::{GamepadRumbleIntensity, GamepadRumbleRequest},
    light::DirectionalLightShadowMap,
    pbr::ScreenSpaceAmbientOcclusion,
    post_process::bloom::Bloom,
    prelude::*,
    render::view::ColorGrading,
};

#[derive(States, Default, Clone, Copy, PartialEq, Eq, Hash, Debug)]
pub enum Screen {
    /// Assets are generated here, before anything is shown.
    #[default]
    Boot,
    Menu,
    Race,
    Results,
}

#[derive(Component)]
pub struct Player;

#[derive(Resource, Clone)]
pub struct Settings {
    pub racer: usize,
    pub track: usize,
    pub difficulty: usize,
    pub laps: usize,
    pub quality: usize,
    pub music: usize,
    pub best: [f32; 3],
}
pub const DIFFICULTY: [(&str, f32); 3] = [("Chill", 0.90), ("Spicy", 0.965), ("Ultra", 1.015)];
pub const QUALITY: [&str; 3] = ["Battery Saver", "Steam Deck", "High"];

impl Default for Settings {
    fn default() -> Self {
        Self { racer: 0, track: 0, difficulty: 1, laps: 3, quality: 1, music: 7, best: [0.; 3] }
    }
}
impl Settings {
    fn path() -> Option<std::path::PathBuf> {
        let base = std::env::var_os("XDG_DATA_HOME")
            .map(std::path::PathBuf::from)
            .or_else(|| Some(std::path::PathBuf::from(std::env::var_os("HOME")?).join(".local/share")))?;
        Some(base.join("ultra-kart/save.txt"))
    }
    pub fn load() -> Self {
        let mut s = Self::default();
        let Some(txt) = Self::path().and_then(|p| std::fs::read_to_string(p).ok()) else { return s };
        for l in txt.lines() {
            let Some((k, v)) = l.split_once('=') else { continue };
            let n = v.parse::<f32>().unwrap_or(0.).max(0.);
            let i = n as usize;
            match k {
                "racer" => s.racer = i.min(RACERS.len() - 1),
                "track" => s.track = i.min(TRACKS.len() - 1),
                "difficulty" => s.difficulty = i.min(2),
                "laps" => s.laps = i.clamp(1, 9),
                "quality" => s.quality = i.min(2),
                "music" => s.music = i.min(10),
                "best0" => s.best[0] = n,
                "best1" => s.best[1] = n,
                "best2" => s.best[2] = n,
                _ => {}
            }
        }
        s
    }
    pub fn save(&self) {
        let Some(p) = Self::path() else { return };
        let _ = p.parent().map(std::fs::create_dir_all);
        let b = self.best;
        let txt = format!(
            "racer={}\ntrack={}\ndifficulty={}\nlaps={}\nquality={}\nmusic={}\nbest0={}\nbest1={}\nbest2={}\n",
            self.racer, self.track, self.difficulty, self.laps, self.quality, self.music, b[0], b[1], b[2]
        );
        if let Err(e) = std::fs::write(&p, txt) {
            warn!("could not save settings to {}: {e}", p.display());
        }
    }
}

#[derive(Resource)]
pub struct Race {
    /// Seconds since the start; negative during the countdown.
    pub clock: f32,
    pub paused: bool,
    pub rng: Rng,
    pub done_t: Option<f32>,
    pub new_best: bool,
    pub wrong_way: f32,
    pub lap_flash: f32,
    pub lap_start: f32,
    pub last_lap: f32,
    gas_at: Option<f32>,
    beeped: i32,
    shake: f32,
    pub autopilot: bool,
}
impl Default for Race {
    fn default() -> Self {
        Self {
            clock: -4.2,
            paused: false,
            rng: Rng::new(std::time::SystemTime::now().duration_since(std::time::UNIX_EPOCH).map_or(1, |d| d.subsec_nanos())),
            done_t: None,
            new_best: false,
            wrong_way: 0.,
            lap_flash: 0.,
            lap_start: 0.,
            last_lap: 0.,
            gas_at: None,
            beeped: 4,
            shake: 0.,
            autopilot: false,
        }
    }
}

/// Which world is currently built.
#[derive(Resource, Default)]
pub struct Loaded(pub Option<usize>);

#[allow(clippy::too_many_arguments)]
pub fn load_track(
    mut c: Commands,
    set: Res<Settings>,
    mut loaded: ResMut<Loaded>,
    old: Query<Entity, With<world::WorldPart>>,
    mut meshes: ResMut<Assets<Mesh>>,
    mut mats: ResMut<Assets<StandardMaterial>>,
    mut images: ResMut<Assets<Image>>,
    mut skies: ResMut<Assets<SkyMaterial>>,
    mut waters: ResMut<Assets<WaterMaterial>>,
    mut sway: ResMut<Assets<SwayMaterial>>,
    art: Res<ItemArt>,
) {
    if loaded.0 == Some(set.track) {
        return;
    }
    for e in &old {
        c.entity(e).despawn();
    }
    let t0 = std::time::Instant::now();
    let track = Track::new(set.track);
    let mood = world::build(&mut c, &mut meshes, &mut mats, &mut images, &mut skies, &mut waters, &mut sway, &track);
    spawn_boxes(&mut c, &art, &track);
    info!("built {} in {:.0} ms", track.def().name, t0.elapsed().as_secs_f32() * 1000.);
    c.insert_resource(track);
    c.insert_resource(mood);
    loaded.0 = Some(set.track);
}

/// Put the right karts on the road for the current screen.
#[allow(clippy::too_many_arguments)]
pub fn spawn_karts(
    mut c: Commands,
    screen: Res<State<Screen>>,
    set: Res<Settings>,
    track: Res<Track>,
    art: Res<visual::KartArt>,
    old: Query<Entity, Or<(With<Kart>, With<RacePart>)>>,
    mut parts: ResMut<fx::Particles>,
    mut fxm: ResMut<fx::FxMeshes>,
    mut last: Local<Option<(Screen, usize, usize)>>,
    mut restart: ResMut<Restart>,
) {
    let key = (*screen.get(), set.racer, set.track);
    if *screen.get() == Screen::Results || (*last == Some(key) && !restart.0) {
        return;
    }
    restart.0 = false;
    *last = Some(key);
    for e in &old {
        c.entity(e).despawn();
    }
    fx::reset(&mut parts, &mut fxm);
    let racing = *screen.get() == Screen::Race;
    let mut order: Vec<usize> = (0..RACERS.len()).filter(|r| *r != set.racer).collect();
    let mut rng = Rng::new(std::time::Instant::now().elapsed().subsec_nanos() ^ (set.racer as u32 + 3));
    for i in (1..order.len()).rev() {
        order.swap(i, rng.index(i + 1));
    }
    // The player starts mid-pack
    order.insert(5, set.racer);
    for (slot, r) in order.into_iter().enumerate() {
        let me = r == set.racer;
        if !racing && !me {
            continue;
        }
        let mut k = Kart::new(r, &track, slot);
        if !racing {
            k.s = track.len - 9.;
            k.lat = 0.;
            k.pos = track.point(k.s, 0.);
        }
        let e = c
            .spawn((Transform::from_translation(k.pos), Visibility::Inherited, k, ai::Brain::new(r as u32 + slot as u32 * 9)))
            .id();
        if me {
            c.entity(e).insert(Player);
        }
        visual::dress(&mut c, &art, r, e);
    }
}

#[derive(Resource, Default)]
pub struct Restart(pub bool);

pub fn begin(mut race: ResMut<Race>, mut restart: ResMut<Restart>, mut cam: ResMut<CamRig>) {
    let auto = race.autopilot;
    *race = Race { autopilot: auto, ..default() };
    restart.0 = true;
    cam.snap = true;
}

/// Combined keyboard and gamepad controls.
#[derive(Resource, Default, Clone, Copy)]
pub struct Controls {
    pub kart: Input,
    pub menu: IVec2,
    pub ok: bool,
    pub back: bool,
    pub pause: bool,
    held: IVec2,
    repeat: f32,
}

pub fn read_input(keys: Res<ButtonInput<KeyCode>>, pads: Query<&Gamepad>, time: Res<Time<Real>>, mut out: ResMut<Controls>) {
    use KeyCode::*;
    let k = |c: &[KeyCode]| keys.any_pressed(c.iter().copied());
    let kj = |c: &[KeyCode]| keys.any_just_pressed(c.iter().copied());
    let f = |b: bool| b as i32 as f32;
    let mut i = Input {
        gas: f(k(&[KeyW, ArrowUp])),
        brake: f(k(&[KeyS, ArrowDown])),
        steer: f(k(&[KeyD, ArrowRight])) - f(k(&[KeyA, ArrowLeft])),
        drift: k(&[Space, ShiftLeft]),
        drift_pressed: kj(&[Space, ShiftLeft]),
        item: kj(&[KeyE, Enter, ShiftRight]),
        look_back: k(&[KeyQ]),
    };
    let mut nav = IVec2::new(
        k(&[KeyD, ArrowRight]) as i32 - k(&[KeyA, ArrowLeft]) as i32,
        k(&[KeyS, ArrowDown]) as i32 - k(&[KeyW, ArrowUp]) as i32,
    );
    let mut ok = kj(&[Enter, Space]);
    let mut back = kj(&[Backspace, Escape]);
    let mut pause = kj(&[Escape, KeyP]);
    for p in &pads {
        use GamepadButton::*;
        i.gas = i.gas.max(p.get(RightTrigger2).unwrap_or(0.)).max(f(p.pressed(South)));
        i.brake = i.brake.max(p.get(LeftTrigger2).unwrap_or(0.)).max(f(p.pressed(East)));
        let x = p.get(GamepadAxis::LeftStickX).unwrap_or(0.);
        let y = p.get(GamepadAxis::LeftStickY).unwrap_or(0.);
        // Dead zone, then a gentle curve for fine corrections
        let m = ((x.abs() - 0.1) / 0.85).clamp(0., 1.).powf(1.35) * x.signum();
        let d = f(p.pressed(DPadRight)) - f(p.pressed(DPadLeft));
        i.steer = (i.steer + m + d).clamp(-1., 1.);
        i.drift |= p.pressed(RightTrigger);
        i.drift_pressed |= p.just_pressed(RightTrigger);
        i.item |= p.just_pressed(LeftTrigger) || p.just_pressed(West);
        i.look_back |= p.pressed(North);
        nav.x += (x > 0.55 || p.pressed(DPadRight)) as i32 - (x < -0.55 || p.pressed(DPadLeft)) as i32;
        nav.y += (y < -0.55 || p.pressed(DPadDown)) as i32 - (y > 0.55 || p.pressed(DPadUp)) as i32;
        ok |= p.just_pressed(South);
        back |= p.just_pressed(East);
        pause |= p.just_pressed(Start);
    }
    // Menu navigation repeats while held
    let nav = nav.signum();
    out.menu = IVec2::ZERO;
    if nav != out.held {
        out.menu = nav;
        out.repeat = 0.42;
    } else if nav != IVec2::ZERO {
        out.repeat -= time.delta_secs();
        if out.repeat < 0. {
            out.repeat = 0.13;
            out.menu = nav;
        }
    }
    out.held = nav;
    (out.kart, out.ok, out.back, out.pause) = (i, ok, back, pause);
}

/// Decide what every kart wants to do, then simulate.
#[allow(clippy::too_many_arguments)]
pub fn simulate(
    time: Res<Time>,
    t: Res<Track>,
    set: Res<Settings>,
    ctl: Res<Controls>,
    mut race: ResMut<Race>,
    mut sfx: ResMut<SfxQueue>,
    mut q: Query<(Entity, &mut Kart, &mut ai::Brain, Has<Player>)>,
    goo: Query<&GooPool>,
    boxes: Query<&ItemBox>,
) {
    let dt = time.delta_secs().min(0.05);
    if dt <= 0. {
        return;
    }
    let before = race.clock;
    race.clock += dt;
    // Countdown beeps at 3, 2, 1, then GO
    let n = (-race.clock).ceil() as i32;
    if n < race.beeped && n <= 3 && n >= 0 {
        race.beeped = n;
        sfx.play(if n == 0 { Sfx::Go } else { Sfx::Beep }, 0.9);
    }
    let go = before < 0. && race.clock >= 0.;

    let hazards: Vec<_> = goo.iter().map(|g| (g.s, g.d)).collect();
    let crystals: Vec<_> = boxes.iter().filter(|b| b.off <= 0.).map(|b| (b.s, b.d)).collect();
    let pads: Vec<_> = t.pads.iter().map(|p| (p.0 + 2., p.1)).collect();
    let field: Vec<(usize, f32)> = q.iter().map(|k| (k.1.rank, k.1.progress)).collect();
    let mine = q.iter().find(|k| k.3).map_or(0., |k| k.1.progress);
    let gap = |rank: usize, p: f32| field.iter().find(|f| f.0 == rank).map_or(999., |f| (f.1 - p).abs());

    for (_, mut k, mut b, me) in &mut q {
        k.ev = default();
        if race.clock < 0. {
            if me {
                k.input = ctl.kart;
                if k.input.gas > 0.5 {
                    let now = race.clock;
                    race.gas_at.get_or_insert(now);
                } else {
                    race.gas_at = None;
                }
            }
            continue;
        }
        let k = &mut *k;
        if me && k.finish.is_none() && !race.autopilot {
            k.input = ctl.kart;
        } else {
            let good = if k.item.is_none() && k.roulette <= 0. { &crystals } else { &pads };
            k.input = ai::drive(&mut b, k, &t, &hazards, good, dt);
            if k.finish.is_none() {
                k.input.item = ai::use_item(&mut b, k, &t, gap(k.rank.saturating_sub(1), k.progress), gap(k.rank + 1, k.progress), dt);
            }
            // Keep the pack around the player without obvious cheating
            let lead = ((k.progress - mine) / 130.).clamp(-1., 1.);
            let own = 1. - 0.004 * (k.racer as f32 - 3.5).abs();
            k.pace = if me { 1. } else { DIFFICULTY[set.difficulty].1 * own - 0.055 * lead };
        }
        if go {
            if me {
                if race.gas_at.is_some_and(|a| (-1.15..=-0.15).contains(&a)) {
                    k.boost(1.4);
                }
            } else if race.rng.f() < 0.2 + 0.2 * set.difficulty as f32 {
                k.boost(0.8);
            }
        }
        let n = (dt / (1. / 120.)).ceil() as u32;
        for _ in 0..n {
            k.step(&t, dt / n as f32);
            k.input.drift_pressed = false;
        }
        // Boost pads
        for p in &t.pads {
            let x = t.delta(p.0, k.s);
            if (0. ..5.).contains(&x) && (k.lat - p.1).abs() < 2.4 && k.grounded && k.boost_t < 0.8 {
                k.boost(1.1);
            }
        }
        if me && k.finish.is_none() {
            let lap = |p: f32| (p / t.len).floor();
            let old = k.progress - k.speed * dt;
            if lap(k.progress) > lap(old) && lap(k.progress) >= 1. && k.speed > 0. && race.clock - race.lap_start > 10. {
                race.last_lap = race.clock - race.lap_start;
                race.lap_start = race.clock;
                race.lap_flash = 2.6;
                sfx.play(Sfx::Lap, 0.8);
            }
            let wrong = heading(k.travel).dot(t.frame(k.s).tan) < -0.3 && k.speed > 5.;
            race.wrong_way = if wrong { race.wrong_way + dt } else { 0. };
        }
    }
    race.lap_flash -= dt;

    let mut pairs = q.iter_combinations_mut();
    while let Some([(_, mut a, ..), (_, mut b, ..)]) = pairs.fetch_next() {
        collide(&mut a, &mut b);
    }

    // Finishing and ranking
    let goal = set.laps as f32 * t.len;
    for (_, mut k, _, me) in &mut q {
        if k.finish.is_none() && k.progress >= goal {
            k.finish = Some(race.clock);
            if me {
                race.done_t = Some(0.);
                race.new_best = false;
            }
        }
    }
    let mut order: Vec<(Entity, f32)> = q
        .iter()
        .map(|(e, k, ..)| (e, k.finish.map_or(k.progress, |f| 1e7 - f * 100.)))
        .collect();
    order.sort_by(|a, b| b.1.total_cmp(&a.1));
    for (i, (e, _)) in order.iter().enumerate() {
        if let Ok((_, mut k, ..)) = q.get_mut(*e) {
            k.rank = i + 1;
        }
    }
}

pub fn finish(
    time: Res<Time>,
    mut race: ResMut<Race>,
    mut set: ResMut<Settings>,
    mut sfx: ResMut<SfxQueue>,
    mut next: ResMut<NextState<Screen>>,
    q: Query<&Kart, With<Player>>,
) {
    let Some(d) = race.done_t else { return };
    if d == 0. {
        let k = q.single().ok();
        let won = k.is_some_and(|k| k.rank <= 3);
        sfx.play(if won { Sfx::Win } else { Sfx::Lose }, 0.9);
        // Best times are per lap, so races of any length compare
        let avg = k.and_then(|k| k.finish).unwrap_or(0.) / set.laps as f32;
        let i = set.track;
        if avg > 5. && !race.autopilot && (set.best[i] <= 0. || avg < set.best[i]) {
            set.best[i] = avg;
            race.new_best = true;
            set.save();
        }
    }
    race.done_t = Some(d + time.delta_secs().max(1e-4));
    if d > 2.4 {
        next.set(Screen::Results);
        race.done_t = None;
    }
}

/// Sounds and rumble from kart events.
pub fn feedback(
    q: Query<(&Kart, Has<Player>)>,
    mut race: ResMut<Race>,
    mut sfx: ResMut<SfxQueue>,
    pads: Query<Entity, With<Gamepad>>,
    mut rumble: MessageWriter<GamepadRumbleRequest>,
) {
    let ear = q.iter().find(|k| k.1).map(|k| k.0.pos).unwrap_or_default();
    for (k, me) in &q {
        let v = if me { 1. } else { falloff(k.pos, ear) * 0.6 };
        let e = &k.ev;
        if v < 0.03 {
            continue;
        }
        let mut hum = |s: f32, ms: u64| {
            if me {
                for p in &pads {
                    rumble.write(GamepadRumbleRequest::Add {
                        gamepad: p,
                        duration: std::time::Duration::from_millis(ms),
                        intensity: GamepadRumbleIntensity { strong_motor: s, weak_motor: s * 0.7 },
                    });
                }
            }
        };
        if e.boost {
            sfx.play(Sfx::Boost, v * 0.8);
            hum(0.45, 240);
        }
        if e.hop && me {
            sfx.play(Sfx::Hop, 0.4);
        }
        if e.tier_up && me {
            sfx.play(Sfx::Tier, 0.5);
            hum(0.2, 70);
        }
        if e.bump > 2.5 {
            sfx.play(Sfx::Bump, v * (e.bump / 14.).min(1.));
            hum((e.bump / 20.).min(0.7), 130);
            if me {
                race.shake = race.shake.max((e.bump / 26.).min(0.5));
            }
        }
        if e.land > 5. {
            sfx.play(Sfx::Bump, v * 0.45);
            hum(0.3, 90);
        }
        if e.trick {
            sfx.play(Sfx::Trick, v * 0.7);
        }
        if e.hit {
            sfx.play(Sfx::Hit, v);
            hum(1., 420);
            if me {
                race.shake = 0.8;
            }
        }
        if e.shield_pop {
            sfx.play(Sfx::Clink, v);
        }
        if e.fell {
            sfx.play(Sfx::Fall, v);
        }
    }
}

#[derive(Resource)]
pub struct CamRig {
    pub snap: bool,
    yaw: f32,
    pos: Vec3,
    look_y: f32,
    fov: f32,
    t: f32,
}
impl Default for CamRig {
    fn default() -> Self {
        Self { snap: true, yaw: 0., pos: Vec3::ZERO, look_y: 0., fov: 1.1, t: 0. }
    }
}

pub fn camera(
    time: Res<Time>,
    screen: Res<State<Screen>>,
    t: Res<Track>,
    mut race: ResMut<Race>,
    mut rig: ResMut<CamRig>,
    q: Query<&Kart, With<Player>>,
    mut cam: Query<(&mut Transform, &mut Projection), With<Camera3d>>,
    mut dome: Query<&mut Transform, (With<world::SkyDome>, Without<Camera3d>)>,
) {
    let dt = time.delta_secs();
    let (Ok(k), Ok((mut tr, mut proj))) = (q.single(), cam.single_mut()) else { return };
    rig.t += dt;
    let intro = race.clock < -3.0;
    let (eye, target, fov) = if *screen.get() == Screen::Menu {
        // Showroom: a slow sweep around the parked kart, which sits right of centre
        let f = t.frame(k.s);
        let a = 2.55 + (rig.t * 0.22).sin() * 0.45;
        let dir = Quat::from_rotation_y(k.yaw + a) * Vec3::Z;
        let eye = k.pos + dir * 5.4 + Vec3::Y * 1.5;
        let side = (k.pos - eye).cross(Vec3::Y).normalize();
        rig.snap = true;
        (eye.with_y(eye.y.max(f.pos.y + 0.9)), k.pos + Vec3::Y * 0.12 - side * 1.45, 0.85)
    } else if *screen.get() == Screen::Results || race.done_t.is_some() {
        // Victory orbit
        let a = rig.t * 0.35;
        let eye = k.pos + Vec3::new(a.sin() * 5.4, 2.1, a.cos() * 5.4);
        let g = t.ground(k.s, k.lat).unwrap_or(k.pos.y);
        rig.snap = true;
        // Results sit on the left, so frame the winner on the right
        let side = (k.pos - eye).cross(Vec3::Y).normalize();
        let shift = if *screen.get() == Screen::Results { 1.7 } else { 0. };
        (eye.with_y(eye.y.max(g + 1.2)), k.pos + Vec3::Y * 0.8 - side * shift, 0.95)
    } else {
        if rig.snap {
            rig.yaw = k.yaw;
            rig.pos = k.pos;
            rig.look_y = k.pos.y;
            rig.snap = false;
        }
        let want = k.yaw + wrap_angle(k.travel - k.yaw) * 0.45;
        let want = if k.spin_t > 0. { rig.yaw } else { want };
        rig.yaw += wrap_angle(want - rig.yaw) * (1. - (-7.5 * dt).exp());
        // Ease vertical movement so kerbs and hops do not jolt the view
        rig.look_y = damp(rig.look_y, k.pos.y, if k.grounded { 12. } else { 7. }, dt);
        rig.pos = k.pos.with_y(rig.look_y);
        let back = if k.input.look_back && k.finish.is_none() { -1. } else { 1. };
        let f = heading(rig.yaw) * back;
        let grade = t.frame(k.s).grade * heading(k.yaw).dot(t.frame(k.s).tan) * back;
        let rush = if k.boosting() { 1. } else { 0. };
        let fast = (k.speed / BASE_SPEED).clamp(0., 1.2);
        let dist = 4.9 + 0.7 * fast + 0.5 * rush;
        let mut eye = rig.pos - f * dist + Vec3::Y * (2.25 - grade * dist * 0.75);
        let (s, d) = t.locate(eye, k.s);
        if let Some(g) = t.ground(s, d) {
            eye.y = eye.y.max(g + 1.1);
        }
        let mut target = rig.pos + f * 5. + Vec3::Y * (0.95 + grade * 4.);
        if intro {
            // Swoop in from beside the grid
            let u = smooth(-4.2, -3.0, race.clock);
            eye = eye.lerp(k.pos + t.frame(k.s).right * -7. + Vec3::Y * 4. + f * 5., 1. - u);
            target = target.lerp(k.pos, 1. - u);
        }
        let sh = race.shake;
        eye += Vec3::new((rig.t * 61.).sin(), (rig.t * 73.).cos(), (rig.t * 53.).sin()) * sh * 0.35;
        (eye, target, 1.08 + 0.12 * fast + 0.2 * rush)
    };
    race.shake = damp(race.shake, 0., 6., dt);
    rig.fov = if rig.snap { fov } else { damp(rig.fov, fov, 5., dt) };
    *tr = Transform::from_translation(eye).looking_at(target, Vec3::Y);
    if let Projection::Perspective(p) = &mut *proj {
        p.fov = rig.fov;
        p.far = 4200.;
    }
    for mut d in &mut dome {
        d.translation = eye;
    }
}

/// Apply theme mood and graphics quality to the camera.
pub fn apply_look(
    mut c: Commands,
    mood: Option<Res<world::Mood>>,
    set: Res<Settings>,
    cam: Query<Entity, With<Camera3d>>,
    mut sun: Query<&mut bevy::light::CascadeShadowConfig, With<world::Sun>>,
    mut last: Local<Option<(usize, usize)>>,
    mut map: ResMut<DirectionalLightShadowMap>,
) {
    let (Some(m), Ok(e)) = (mood, cam.single()) else { return };
    let key = (set.quality, set.track);
    if *last == Some(key) && !m.is_changed() {
        return;
    }
    *last = Some(key);
    let mut grade = ColorGrading::default();
    grade.global.exposure = m.exposure;
    grade.global.post_saturation = m.saturation;
    let mut cam = c.entity(e);
    cam.insert((
        DistanceFog {
            color: m.fog,
            directional_light_color: m.fog_sun,
            directional_light_exponent: 14.,
            falloff: FogFalloff::from_visibility_squared(m.fog_far),
        },
        bevy::light::EnvironmentMapLight {
            diffuse_map: m.env.0.clone(),
            specular_map: m.env.1.clone(),
            intensity: m.env_intensity,
            ..default()
        },
        grade,
    ));
    cam.remove::<(Fxaa, Smaa, ScreenSpaceAmbientOcclusion, Bloom)>();
    let bloom = Bloom { intensity: m.bloom, max_mip_dimension: if set.quality == 2 { 512 } else { 256 }, ..Bloom::NATURAL };
    let (size, casc, dist) = match set.quality {
        0 => {
            cam.insert(Fxaa::default());
            (1024, 2, 70.)
        }
        1 => {
            cam.insert((Smaa::default(), bloom));
            (2048, 3, 130.)
        }
        _ => {
            cam.insert((Smaa { preset: bevy::anti_alias::smaa::SmaaPreset::Ultra }, bloom, ScreenSpaceAmbientOcclusion::default()));
            (4096, 4, 200.)
        }
    };
    map.size = size;
    for mut s in &mut sun {
        *s = bevy::light::CascadeShadowConfigBuilder {
            num_cascades: casc,
            maximum_distance: dist,
            first_cascade_far_bound: 15.,
            ..default()
        }
        .build();
    }
}
