//! Race flow: settings, starting grid, ranking and finishing.
use crate::{ai, audio::*, fx, items::*, kart::*, materials::*, pad::*, racers::*, track::*, util::*, view::CamRig, visual, world};
use bevy::{
    input::gamepad::{GamepadRumbleIntensity, GamepadRumbleRequest},
    prelude::*,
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
    /// Each racer keeps their own kart.
    pub builds: [Build; CAST],
    pub track: usize,
    pub difficulty: usize,
    pub laps: usize,
    pub quality: usize,
    /// 0 adapts to the machine; otherwise a fixed entry of `view::STEPS`.
    pub res: usize,
    pub music: usize,
    /// Button names: 0 follows the device in use.
    pub labels: usize,
    pub rumble: bool,
    pub fps: bool,
    pub best: [f32; TRACKS.len()],
}
pub const DIFFICULTY: [(&str, f32); 3] = [("Chill", 0.90), ("Spicy", 0.965), ("Ultra", 1.015)];
pub const QUALITY: [&str; 3] = ["Battery Saver", "Steam Deck", "High"];
pub const FIELD: usize = 8;

impl Default for Settings {
    fn default() -> Self {
        Self {
            racer: 0,
            builds: std::array::from_fn(|i| RACERS[i].build),
            track: 0,
            difficulty: 1,
            laps: 3,
            quality: 1,
            res: 0,
            music: 7,
            labels: 0,
            rumble: true,
            fps: false,
            best: [0.; TRACKS.len()],
        }
    }
}
impl Settings {
    pub fn build(&self) -> Build {
        self.builds[self.racer]
    }
    fn path() -> Option<std::path::PathBuf> {
        let base = std::env::var_os("XDG_DATA_HOME")
            .map(std::path::PathBuf::from)
            .or_else(|| Some(std::path::PathBuf::from(std::env::var_os("HOME")?).join(".local/share")))?;
        Some(base.join("ultra-kart/save.txt"))
    }
    pub fn load() -> Self {
        Self::path().and_then(|p| std::fs::read_to_string(p).ok()).map_or_else(Self::default, |t| Self::parse(&t))
    }
    fn parse(txt: &str) -> Self {
        let mut s = Self::default();
        for l in txt.lines() {
            let Some((k, v)) = l.split_once('=') else { continue };
            if let Some(id) = k.strip_prefix("build.") {
                if let (Some(i), Some(b)) = (RACERS.iter().position(|r| r.id == id), Build::parse(v)) {
                    s.builds[i] = b;
                }
                continue;
            }
            let n = v.parse::<f32>().ok().filter(|n| n.is_finite()).unwrap_or(0.).max(0.);
            let i = n as usize;
            if let Some(t) = k.strip_prefix("best").and_then(|t| t.parse::<usize>().ok()) {
                if let Some(b) = s.best.get_mut(t) {
                    *b = n;
                }
                continue;
            }
            match k {
                "racer" => s.racer = i.min(CAST - 1),
                "track" => s.track = i.min(TRACKS.len() - 1),
                "difficulty" => s.difficulty = i.min(2),
                "laps" => s.laps = i.clamp(1, 9),
                "quality" => s.quality = i.min(2),
                "res" => s.res = i.min(crate::view::STEPS.len()),
                "music" => s.music = i.min(10),
                "labels" => s.labels = i.min(STYLES.len() - 1),
                "rumble" => s.rumble = i > 0,
                "fps" => s.fps = i > 0,
                _ => {}
            }
        }
        s
    }
    fn text(&self) -> String {
        let mut o = format!(
            "racer={}\ntrack={}\ndifficulty={}\nlaps={}\nquality={}\nres={}\nmusic={}\nlabels={}\nrumble={}\nfps={}\n",
            self.racer, self.track, self.difficulty, self.laps, self.quality, self.res, self.music, self.labels, self.rumble as u8, self.fps as u8
        );
        for (i, b) in self.best.iter().enumerate() {
            o += &format!("best{i}={b}\n");
        }
        for (r, b) in RACERS.iter().zip(&self.builds) {
            o += &format!("build.{}={}\n", r.id, b.0.map(|v| v.to_string()).join(","));
        }
        o
    }
    pub fn save(&self) {
        let Some(p) = Self::path() else { return };
        let _ = p.parent().map(std::fs::create_dir_all);
        // Written beside the old file first, so a crash cannot leave half a save
        let tmp = p.with_extension("tmp");
        if let Err(e) = std::fs::write(&tmp, self.text()).and_then(|_| std::fs::rename(&tmp, &p)) {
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
    pub shake: f32,
    /// What is about to hit the player, and how far off it is.
    pub threat: Option<(Item, f32)>,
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
            threat: None,
            autopilot: false,
        }
    }
}

/// Which world is built, and which should be.
#[derive(Resource, Default)]
pub struct Loaded {
    pub now: Option<usize>,
    pub want: usize,
}

#[allow(clippy::too_many_arguments)]
pub fn load_track(
    mut c: Commands,
    mut loaded: ResMut<Loaded>,
    old: Query<Entity, With<world::WorldPart>>,
    mut meshes: ResMut<Assets<Mesh>>,
    mut mats: ResMut<Assets<StandardMaterial>>,
    mut images: ResMut<Assets<Image>>,
    mut skies: ResMut<Assets<SkyMaterial>>,
    mut waters: ResMut<Assets<WaterMaterial>>,
    art: Res<ItemArt>,
    kit: Res<Kit>,
) {
    if loaded.now == Some(loaded.want) {
        return;
    }
    for e in &old {
        c.entity(e).despawn();
    }
    let t0 = std::time::Instant::now();
    let track = Track::new(loaded.want);
    let mood = world::build(&mut c, &mut meshes, &mut mats, &mut images, &mut skies, &mut waters, &kit, &art, &track);
    info!("built {} in {:.0} ms", track.def().name, t0.elapsed().as_secs_f32() * 1000.);
    c.insert_resource(track);
    c.insert_resource(mood);
    loaded.now = Some(loaded.want);
}

/// Put the right karts on the road for the current screen.
#[allow(clippy::too_many_arguments, clippy::type_complexity)]
pub fn spawn_karts(
    mut c: Commands,
    screen: Res<State<Screen>>,
    set: Res<Settings>,
    loaded: Res<Loaded>,
    track: Res<Track>,
    art: Res<visual::KartArt>,
    kit: Res<Kit>,
    mut mats: ResMut<Assets<ModelMaterial>>,
    old: Query<Entity, Or<(With<Kart>, With<RacePart>)>>,
    mut mine: Query<&mut Kart, With<Player>>,
    mut parts: ResMut<fx::Particles>,
    mut fxm: ResMut<fx::FxMeshes>,
    mut race: ResMut<Race>,
    mut last: Local<Option<(Screen, usize, Option<usize>, Build)>>,
    mut restart: ResMut<Restart>,
) {
    let build = set.build();
    let key = (*screen.get(), set.racer, loaded.now, build);
    if *screen.get() == Screen::Results || (*last == Some(key) && !restart.0) {
        return;
    }
    let racing = *screen.get() == Screen::Race;
    // A fresh coat of paint needs no new parts
    if let Some(l) = *last
        && !restart.0
        && (l.0, l.1, l.2) == (key.0, key.1, key.2)
        && l.3.0[..PAINT] == build.0[..PAINT]
        && let Ok(mut k) = mine.single_mut()
    {
        k.build = build;
        visual::paint(&kit, &mut mats, &k);
        *last = Some(key);
        return;
    }
    restart.0 = false;
    *last = Some(key);
    for e in &old {
        c.entity(e).despawn();
    }
    fx::reset(&mut parts, &mut fxm);
    let mut order: Vec<usize> = (0..CAST).filter(|r| *r != set.racer).collect();
    for i in (1..order.len()).rev() {
        order.swap(i, race.rng.index(i + 1));
    }
    order.truncate(FIELD - 1);
    // The player starts mid-pack
    order.insert(5, set.racer);
    for (slot, r) in order.into_iter().enumerate() {
        let me = r == set.racer;
        if !racing && !me {
            continue;
        }
        let mut k = Kart::new(r, if me { build } else { RACERS[r].build }, &track, slot);
        if !racing {
            k.s = track.len - 9.;
            k.lat = 0.;
            k.pos = track.point(k.s, 0.);
        }
        let e = c.spawn((Transform::from_translation(k.pos), Visibility::Inherited, ai::Brain::new(r as u32 + slot as u32 * 9))).id();
        if me {
            c.entity(e).insert(Player);
        }
        visual::dress(&mut c, &art, &kit, &mut mats, &k, e);
        c.entity(e).insert(k);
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
    goo: Query<&Trap>,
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

    let loose: Vec<_> = goo.iter().map(|g| (g.s, g.d)).collect();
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
            let good = if (k.item.is_none() || k.spare.is_none()) && k.roulette <= 0. { &crystals } else { &pads };
            let hazards = ai::hazards(&t, k, race.clock, &loose);
            k.input = ai::drive(&mut b, k, &t, &hazards, good, dt);
            if k.finish.is_none() {
                k.input.item = ai::use_item(&mut b, k, &t, gap(k.rank.saturating_sub(1), k.progress), gap(k.rank + 1, k.progress), dt);
            }
            // Keep the pack around the player without obvious cheating
            let lead = ((k.progress - mine) / 130.).clamp(-1., 1.);
            let own = 1. - 0.004 * (k.slot as f32 - 3.5).abs();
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
    dev: Res<Device>,
    set: Res<Settings>,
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
            if let Some(p) = dev.active.filter(|_| me && set.rumble) {
                rumble.write(GamepadRumbleRequest::Add {
                    gamepad: p,
                    duration: std::time::Duration::from_millis(ms),
                    intensity: GamepadRumbleIntensity { strong_motor: s, weak_motor: s * 0.7 },
                });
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

#[cfg(test)]
mod tests {
    use super::*;
    #[test]
    fn saves_round_trip_and_survive_nonsense() {
        let mut s = Settings { racer: 7, track: 4, res: 2, labels: 3, rumble: false, ..default() };
        s.best[4] = 61.25;
        s.builds[7] = Build([3, 2, 1, 23, 9, 4, 6]);
        let r = Settings::parse(&s.text());
        assert_eq!(r.text(), s.text());
        // Files from version 0.1, and damaged ones
        let r = Settings::parse("racer=99\ntrack=2\nbest1=40.5\nbest77=1\nbuild.fennick=9,9\nbuild.nobody=1\nlaps=NaN\nres=80\n=\n");
        assert_eq!((r.racer, r.track, r.best[1], r.laps), (CAST - 1, 2, 40.5, 1));
        assert_eq!(r.builds[0], RACERS[0].build);
    }
}
