//! Race flow: settings, starting grid, ranking and finishing.
use crate::{ai, audio::*, fx, items::*, kart::*, manner::*, materials::*, pad::*, racers::*, track::*, tracks::CUPS, battle::{self, Battle, Fighter}, trial::{self, Shade, Trial}, util::*, view::Rigs, visual, world};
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
    /// Prize giving at the end of a cup.
    Podium,
}

/// A kart driven by a person, numbered from 0.
#[derive(Component)]
pub struct Player(pub usize);
pub const MAX_PLAYERS: usize = 4;

#[derive(Resource, Clone)]
pub struct Settings {
    /// Who each player has picked.
    pub racers: [usize; MAX_PLAYERS],
    /// How many are playing. Not saved.
    pub humans: usize,
    /// Best place in each cup in each speed class, 0 for none.
    pub trophies: [[u8; BOOKS]; CUPS.len()],
    /// Prizes won: a bit for each of `unlocks::PRIZES`.
    pub won: u32,
    /// Never written to disk.
    pub unsaved: bool,
    /// Help hold drifts to the road.
    pub assist: bool,
    /// Two players: one above the other rather than side by side.
    pub stacked: bool,
    /// Each racer keeps their own kart.
    pub builds: [Build; CAST],
    pub track: usize,
    pub difficulty: usize,
    /// Speed class, an entry of `CLASS`.
    pub class: usize,
    /// Left for right: the same tracks, seen in a mirror.
    pub mirror: bool,
    pub laps: usize,
    /// How long battles last, an entry of `battle::LONG`.
    pub minutes: usize,
    pub quality: usize,
    /// 0 adapts to the machine; otherwise a fixed entry of `view::STEPS`.
    pub res: usize,
    pub music: usize,
    /// Button names: 0 follows the device in use.
    pub labels: usize,
    pub rumble: bool,
    /// Whether racers make themselves heard.
    pub voices: bool,
    pub fps: bool,
    /// Whether new versions are fetched, by copies of the game that can.
    pub updates: bool,
    /// Best average lap of each track in each class.
    pub best: [[f32; BOOKS]; TRACKS.len()],
}
/// Speed classes, and how fast they run next to 150cc.
pub const CLASS: [(&str, f32); 4] = [("50cc", 0.8), ("100cc", 0.9), ("150cc", 1.), ("200cc", 1.22)];
/// Records are kept apart for each class, and again for each class with the tracks mirrored.
pub const BOOKS: usize = CLASS.len() * 2;
pub fn book_name(book: usize) -> String {
    let (c, m) = (CLASS[book % CLASS.len()].0, book >= CLASS.len());
    if m { format!("{c} Mirror") } else { c.into() }
}
/// What everyone raced in before there were classes.
const OLD_CLASS: usize = 2;
pub const DIFFICULTY: [(&str, f32); 3] = [("Chill", 0.935), ("Spicy", 0.965), ("Ultra", 0.985)];
/// How sharp the rivals are at each difficulty.
pub const WITS: [f32; 3] = [0.15, 0.6, 1.];
pub const QUALITY: [&str; 4] = ["Battery Saver", "Steam Deck", "High", "Ray Traced"];
pub const FIELD: usize = 8;

impl Default for Settings {
    fn default() -> Self {
        Self {
            racers: [0, 1, 2, 3],
            humans: 1,
            trophies: default(),
            won: 0,
            unsaved: false,
            assist: false,
            stacked: true,
            builds: std::array::from_fn(|i| RACERS[i].build),
            track: 0,
            difficulty: 1,
            class: OLD_CLASS,
            mirror: false,
            laps: 3,
            minutes: 1,
            quality: 1,
            res: 0,
            music: 7,
            labels: 0,
            rumble: true,
            voices: true,
            fps: false,
            updates: true,
            best: default(),
        }
    }
}
impl Settings {
    /// Which set of records counts now: `CLASS`, then the same mirrored.
    pub fn book(&self) -> usize {
        self.class + if self.mirror { CLASS.len() } else { 0 }
    }
    /// Whether races are seen in a mirror right now. Everything but the picture and the steering stays as it was,
    /// so tracks, rivals and ghosts are the same both ways round.
    pub fn flipped(&self, screen: &Screen, battle: &Battle) -> bool {
        self.mirror && !battle.on && matches!(screen, Screen::Race | Screen::Results)
    }
    pub fn build(&self, player: usize) -> Build {
        self.builds[self.racers[player]]
    }
    pub fn player_of(&self, racer: usize) -> Option<usize> {
        self.racers[..self.humans].iter().position(|r| *r == racer)
    }
    pub fn path() -> Option<std::path::PathBuf> {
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
        // How long each track was when its records were set
        let mut roads = [0.; TRACKS.len()];
        for l in txt.lines() {
            let Some((k, v)) = l.split_once('=') else { continue };
            if let Some(id) = k.strip_prefix("build.") {
                if let (Some(i), Some(b)) = (RACERS.iter().position(|r| r.id == id), Build::parse(v)) {
                    s.builds[i] = b;
                }
                continue;
            }
            // By name, since the cast can change between versions
            if let Some(p) = k.strip_prefix("racer") {
                let p = p.parse::<usize>().map_or(0, |p| p.saturating_sub(1));
                if let (Some(s), Some(i)) = (s.racers.get_mut(p), RACERS.iter().position(|r| r.id == v)) {
                    *s = i;
                }
                continue;
            }
            if k == "prizes" {
                s.read_won(v);
                continue;
            }
            let n = v.parse::<f32>().ok().filter(|n| n.is_finite()).unwrap_or(0.).max(0.);
            let i = n as usize;
            let pair = |k: &str| k.split_once('.').and_then(|(a, b)| Some((a.parse::<usize>().ok()?, b.parse::<usize>().ok()?)));
            if let Some((c, d)) = k.strip_prefix("won").and_then(pair) {
                if let Some(t) = s.trophies.get_mut(c).and_then(|c| c.get_mut(d)) {
                    *t = i.min(FIELD) as u8;
                }
                continue;
            }
            if let Some((t, c)) = k.strip_prefix("lap").and_then(pair) {
                if let Some(b) = s.best.get_mut(t).and_then(|b| b.get_mut(c)) {
                    *b = n;
                }
                continue;
            }
            // Saves from before there were classes: the best of the three difficulties counts
            if let Some((c, d)) = k.strip_prefix("cup").and_then(|k| k.split_once('.')) {
                if let (Ok(c), Ok(_)) = (c.parse::<usize>(), d.parse::<usize>())
                    && let Some(t) = s.trophies.get_mut(c).map(|c| &mut c[OLD_CLASS])
                    && i > 0
                    && (*t == 0 || i < *t as usize)
                {
                    *t = i.min(FIELD) as u8;
                }
                continue;
            }
            if let Some(t) = k.strip_prefix("road").and_then(|t| t.parse::<usize>().ok()) {
                if let Some(r) = roads.get_mut(t) {
                    *r = n;
                }
                continue;
            }
            match k {
                "assist" => s.assist = i > 0,
                "stacked" => s.stacked = i > 0,
                "track" => s.track = i.min(TRACKS.len() - 1),
                "difficulty" => s.difficulty = i.min(DIFFICULTY.len() - 1),
                "class" => s.class = i.min(CLASS.len() - 1),
                "mirror" => s.mirror = i > 0,
                "laps" => s.laps = i.clamp(1, 9),
                "minutes" => s.minutes = i.min(battle::LONG.len() - 1),
                "quality" => s.quality = i.min(3),
                "res" => s.res = i.min(crate::view::STEPS.len()),
                "music" => s.music = i.min(10),
                "labels" => s.labels = i.min(STYLES.len() - 1),
                "rumble" => s.rumble = i > 0,
                "voices" => s.voices = i > 0,
                "fps" => s.fps = i > 0,
                "updates" => s.updates = i > 0,
                _ => {}
            }
        }
        // A record set before the track was rebuilt means nothing on the new road
        for (i, b) in s.best.iter_mut().enumerate() {
            if !trial::same_road(i, roads[i]) {
                *b = default();
            }
        }
        s.tidy();
        s
    }
    fn text(&self) -> String {
        let mut o = format!(
            "racer={}\nracer2={}\nracer3={}\nracer4={}\nassist={}\nstacked={}\ntrack={}\ndifficulty={}\nclass={}\nmirror={}\nlaps={}\nminutes={}\nquality={}\nres={}\nmusic={}\nlabels={}\nrumble={}\nvoices={}\nfps={}\nupdates={}\n",
            RACERS[self.racers[0]].id, RACERS[self.racers[1]].id, RACERS[self.racers[2]].id, RACERS[self.racers[3]].id, self.assist as u8, self.stacked as u8, self.track, self.difficulty, self.class, self.mirror as u8, self.laps, self.minutes, self.quality, self.res, self.music, self.labels, self.rumble as u8, self.voices as u8, self.fps as u8, self.updates as u8
        );
        for (i, b) in self.best.iter().enumerate() {
            o += &format!("road{i}={}\n", trial::road(i));
            for (c, b) in b.iter().enumerate() {
                o += &format!("lap{i}.{c}={b}\n");
            }
        }
        for (c, t) in self.trophies.iter().enumerate() {
            for (d, p) in t.iter().enumerate() {
                o += &format!("won{c}.{d}={p}\n");
            }
        }
        o += &format!("prizes={}\n", self.won_text());
        for (r, b) in RACERS.iter().zip(&self.builds) {
            o += &format!("build.{}={}\n", r.id, b.0.map(|v| v.to_string()).join(","));
        }
        o
    }
    pub fn save(&self) {
        let Some(p) = Self::path().filter(|_| !self.unsaved) else { return };
        let _ = p.parent().map(std::fs::create_dir_all);
        // Written beside the old file first, so a crash cannot leave half a save
        let tmp = p.with_extension("tmp");
        if let Err(e) = std::fs::write(&tmp, self.text()).and_then(|_| std::fs::rename(&tmp, &p)) {
            warn!("could not save settings to {}: {e}", p.display());
        }
    }
}

/// A cup: four races, one after another.
pub const POINTS: [u32; FIELD] = [12, 10, 8, 6, 4, 3, 2, 1];

/// The Grand Prix under way.
#[derive(Resource, Default)]
pub struct Cup {
    pub id: Option<usize>,
    pub round: usize,
    /// By racer.
    pub points: [u32; CAST],
    pub gained: [u32; CAST],
    /// Racers in starting order for the next race. Empty before the first.
    pub grid: Vec<usize>,
}
impl Cup {
    pub fn start(id: usize) -> Self {
        Self { id: Some(id), ..default() }
    }
    pub fn track(&self) -> Option<usize> {
        self.id.map(|i| CUPS[i].tracks[self.round.min(3)])
    }
    pub fn last(&self) -> bool {
        self.round >= 3
    }
    /// Score a finished race, given racers from first to last.
    pub fn score(&mut self, order: &[usize]) {
        self.gained = [0; CAST];
        for (r, p) in order.iter().zip(POINTS) {
            self.gained[*r] = p;
            self.points[*r] += p;
        }
        self.grid = order.to_vec();
    }
    /// Racers by points. Ties go to whoever did better in the latest race.
    pub fn standings(&self) -> Vec<usize> {
        let mut v = self.grid.clone();
        v.sort_by_key(|r| std::cmp::Reverse(self.points[*r]));
        v
    }
}

/// Word that a player's item has landed on someone.
#[derive(Clone, Copy, Debug)]
pub struct Strike {
    /// The racer it hit, and what hit them.
    pub racer: usize,
    pub item: Item,
    /// Hits in quick succession.
    pub n: u8,
    pub t: f32,
}
/// How long the news stays up.
pub const STRIKE: f32 = 1.9;

/// How the race is going for one player.
#[derive(Clone, Copy, Default)]
pub struct Mine {
    pub wrong_way: f32,
    pub hovered: bool,
    pub lap_flash: f32,
    pub lap_start: f32,
    pub last_lap: f32,
    gas_at: Option<f32>,
    pub shake: f32,
    /// What is about to hit them, and how far off it is.
    pub threat: Option<(Item, f32)>,
    pub strike: Option<Strike>,
    /// Since the last coin, and since the place last changed.
    pub coin_t: f32,
    pub place_t: f32,
    place: usize,
    buzz: f32,
}
impl Mine {
    pub fn strike(&mut self, racer: usize, item: Item) {
        let n = self.strike.map_or(0, |s| s.n) + 1;
        self.strike = Some(Strike { racer, item, n, t: 0. });
    }
}

#[derive(Resource)]
pub struct Race {
    pub me: [Mine; MAX_PLAYERS],
    /// Since the first player finished.
    waiting: f32,
    over: bool,
    /// Seconds since the start; negative during the countdown.
    pub clock: f32,
    pub paused: bool,
    /// Sea level now, and which surge has been called out.
    pub tide: f32,
    surge: u8,
    pub rng: Rng,
    pub done_t: Option<f32>,
    pub new_best: bool,
    beeped: i32,
    pub autopilot: bool,
    /// Items that landed this frame: thrower and victim by grid slot.
    pub comet_cooldown: f32,
    pub blows: Vec<(usize, usize, Item)>,
}
/// The clock when karts are on the grid, and how long the look round the track before that lasts.
pub const READY: f32 = -4.2;
pub const TOUR: f32 = 9.;

impl Race {
    /// Looking round the track, before the countdown.
    pub fn touring(&self) -> bool {
        self.clock < READY
    }
    /// Move the clock on. Returns the time step, the time before it, and whether this is the start.
    pub fn tick(&mut self, time: &Time, ctl: &Controls, sfx: &mut SfxQueue) -> Option<(f32, f32, bool)> {
        let dt = time.delta_secs().min(0.05);
        if dt <= 0. {
            return None;
        }
        if self.touring() && ctl.ok {
            self.clock = READY;
            sfx.play(Sfx::Select, 0.6);
        }
        let before = self.clock;
        self.clock += dt;
        // Countdown beeps at 3, 2, 1, then GO
        let n = (-self.clock).ceil() as i32;
        if n < self.beeped && n <= 3 && n >= 0 {
            self.beeped = n;
            sfx.play(if n == 0 { Sfx::Go } else { Sfx::Beep }, 0.9);
        }
        Some((dt, before, before < 0. && self.clock >= 0.))
    }
    /// Note when a player on the grid started to press the gas.
    pub fn revs(&mut self, p: usize, k: &mut Kart, ctl: &Controls) {
        k.input = ctl.kart[p];
        self.me[p].gas_at = if k.input.gas > 0.5 { self.me[p].gas_at.or(Some(self.clock)) } else { None };
    }
    /// A boost off the line for good timing, or for a lucky rival.
    pub fn start_boost(&mut self, me: Option<usize>, k: &mut Kart, difficulty: usize) {
        if let Some(p) = me {
            if self.me[p].gas_at.is_some_and(|a| (-1.15..=-0.15).contains(&a)) {
                k.boost(1.4);
            }
        } else if self.rng.f() < 0.2 + 0.2 * difficulty as f32 {
            k.boost(0.8);
        }
    }
    /// Let old news on the players' displays go stale.
    pub fn wane(&mut self, dt: f32) {
        for m in &mut self.me {
            m.lap_flash -= dt;
            m.coin_t += dt;
            m.place_t += dt;
            if let Some(s) = &mut m.strike {
                s.t += dt;
                if s.t > STRIKE {
                    m.strike = None;
                }
            }
        }
    }
}
impl Default for Race {
    fn default() -> Self {
        Self {
            clock: READY,
            paused: false,
            tide: 0.,
            surge: 0,
            rng: Rng::new(std::time::SystemTime::now().duration_since(std::time::UNIX_EPOCH).map_or(1, |d| d.subsec_nanos())),
            done_t: None,
            new_best: false,
            beeped: 4,
            me: default(),
            waiting: 0.,
            over: false,
            autopilot: false,
            comet_cooldown: 0.,
            blows: vec![],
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
    art: Res<ItemArt>,
    kit: Res<Kit>,
    (mut grounds, mut seas): (ResMut<Assets<GroundMaterial>>, ResMut<Assets<SeaMaterial>>),
    mut seen: Local<(u32, u64)>,
) {
    // While developing, a course saved from Blender replaces the one being driven
    if cfg!(debug_assertions) {
        seen.0 += 1;
        if seen.0 % 30 == 0 || loaded.now != Some(loaded.want) {
            let now = crate::course::stamp(crate::tracks::def(loaded.want).course);
            if now != seen.1 {
                (seen.1, loaded.now) = (now, None);
            }
        }
    }
    if loaded.now == Some(loaded.want) {
        return;
    }
    for e in &old {
        c.entity(e).despawn();
    }
    let t0 = std::time::Instant::now();
    let track = Track::new(loaded.want);
    let mood = world::build(&mut c, &mut meshes, &mut mats, &mut images, &mut skies, &kit, &art, &track, &mut grounds, &mut seas);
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
    mut mine: Query<(Entity, &Player, &mut Kart)>,
    (cup, sel, mut trial, battle): (Res<Cup>, Res<crate::ui::MenuSel>, ResMut<Trial>, Res<Battle>),
    mut parts: ResMut<fx::Particles>,
    mut fxm: ResMut<fx::FxMeshes>,
    mut race: ResMut<Race>,
    mut last: Local<Option<(Screen, usize, Option<usize>, Build)>>,
    mut restart: ResMut<Restart>,
) {
    // A private showroom per player. Update only the driver who changed
    // parts, leaving the other previews and their animations untouched.
    if *screen.get() == Screen::Menu && sel.configuring() {
        let entering = last.take().is_some() || restart.0;
        if entering {
            for e in &old {
                c.entity(e).despawn();
            }
            restart.0 = false;
        }
        for p in 0..set.humans {
            let (r, b) = (set.racers[p], set.build(p));
            if !entering && let Some((entity, _, mut k)) = mine.iter_mut().find(|(_, owner, _)| owner.0 == p) {
                if k.racer == r && k.build.0[..PAINT] == b.0[..PAINT] {
                    if k.build != b {
                        k.build = b;
                        visual::paint(&kit, &mut mats, &k);
                    }
                    continue;
                }
                c.entity(entity).despawn();
            }
            let mut k = Kart::new(r, b, &track, p);
            k.s = track.len - 9. - 10. * p as f32;
            k.lat = 0.;
            k.pos = track.point(k.s, 0.);
            k.yaw = yaw_of(track.frame(k.s).tan);
            battle::line_up(&mut k, &track);
            let root = c.spawn((Transform::from_translation(k.pos), Visibility::Inherited, Player(p))).id();
            visual::dress(&mut c, &art, &kit, &mut mats, &k, root);
            c.entity(root).insert(k);
            if set.humans > 1 {
                c.queue(move |world: &mut World| {
                    let mut parts = vec![root];
                    while let Some(e) = parts.pop() {
                        if let Some(children) = world.get::<Children>(e) {
                            parts.extend(children.iter());
                        }
                        world.entity_mut(e).insert(bevy::camera::visibility::RenderLayers::layer(crate::view::layer(p)));
                    }
                });
            }
        }
        return;
    }
    // The regular showroom has one kart: whichever was looked at last
    let who = set.racers[if *screen.get() == Screen::Menu { sel.focus } else { 0 }];
    let build = set.builds[who];
    let key = (*screen.get(), who, loaded.now, build);
    if matches!(screen.get(), Screen::Results | Screen::Podium) || (*last == Some(key) && !restart.0) {
        return;
    }
    let racing = *screen.get() == Screen::Race;
    // A fresh coat of paint needs no new parts
    if let Some(l) = *last
        && !racing
        && !restart.0
        && (l.0, l.1, l.2) == (key.0, key.1, key.2)
        && l.3.0[..PAINT] == build.0[..PAINT]
        && let Ok((_, _, mut k)) = mine.single_mut()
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
    let mut order = cup.grid.clone();
    if order.is_empty() || !racing {
        let humans = &set.racers[..set.humans];
        order = (0..CAST).filter(|r| !humans.contains(r)).collect();
        for i in (1..order.len()).rev() {
            order.swap(i, race.rng.index(i + 1));
        }
        order.truncate(FIELD - humans.len());
        // People start mid-pack
        for r in humans.iter().rev() {
            order.insert(6 - humans.len().min(3), *r);
        }
    }
    if !racing || trial.on {
        order = vec![who];
    }
    for (slot, r) in order.into_iter().enumerate() {
        let me = if racing { set.player_of(r) } else { Some(0) };
        // The spare livery slot belongs to scenery
        let slot = if racing { slot } else { 5 };
        let mut k = Kart::new(r, if me.is_some() { set.builds[r] } else { RACERS[r].build }, &track, slot);
        k.rush = if racing { CLASS[set.class].1 } else { 1. };
        k.assist = me.is_some() && set.assist;
        if racing && trial.on {
            trial::stock(&mut k);
        }
        if !racing {
            k.s = track.len - 9.;
            k.lat = 0.;
            k.pos = track.point(k.s, 0.);
            // Back from a battle, in the arena
            battle::line_up(&mut k, &track);
        }
        let e = c.spawn((Transform::from_translation(k.pos), Visibility::Inherited, ai::Brain::new(r as u32 + slot as u32 * 9, WITS[set.difficulty]))).id();
        if let Some(p) = me {
            c.entity(e).insert(Player(p));
        }
        if racing && battle.on {
            battle::line_up(&mut k, &track);
            c.entity(e).insert(Fighter::new(r as u32 * 5 + race.rng.u32() % 97, WITS[set.difficulty]));
        }
        visual::dress(&mut c, &art, &kit, &mut mats, &k, e);
        c.entity(e).insert(k);
    }
    if racing && trial.on {
        // Ghosts start from the same spot, and are never part of the race
        for (i, (racer, build, tint)) in trial.arm(&track, set.book()).into_iter().enumerate() {
            // Nothing solid about them, so no lights or shadow
            let mut k = Kart::new(racer, build, &track, 0);
            k.build.0[GLOW] = 0;
            (k.slot, k.rank, k.rush, k.ghost_t) = (i + 1, i + 2, CLASS[set.class].1, 9.);
            if let Some(mut m) = mats.get_mut(&kit.shades[i]) {
                m.base.base_color = rgb(tint).with_alpha(0.4);
            }
            let e = c.spawn((Transform::from_translation(k.pos), Visibility::Inherited, Shade(i))).id();
            visual::dress(&mut c, &art, &kit, &mut mats, &k, e);
            c.entity(e).insert(k);
        }
    }
}

#[derive(Resource, Default)]
pub struct Restart(pub bool);

pub fn begin(mut race: ResMut<Race>, mut restart: ResMut<Restart>, mut cam: ResMut<Rigs>, mut battle: ResMut<Battle>, set: Res<Settings>) {
    if battle.on {
        battle.begin(battle::LONG[set.minutes]);
    }
    let auto = race.autopilot;
    *race = Race { autopilot: auto, ..default() };
    restart.0 = true;
    cam.0.iter_mut().for_each(|r| r.snap = true);
}

/// A new race opens with a look round the track; a restart does not.
pub fn arrive(mut race: ResMut<Race>, mut trial: ResMut<Trial>) {
    if !std::mem::take(&mut trial.again) {
        race.clock = READY - TOUR;
    }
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
    mut q: Query<(Entity, &mut Kart, &mut ai::Brain, Option<&Player>)>,
    goo: Query<&Trap>,
    (boxes, trial): (Query<&ItemBox>, Res<Trial>),
    coins: Query<&Coin>,
) {
    let Some((dt, before, go)) = race.tick(&time, &ctl, &mut sfx) else { return };
    // The leader brings the tide in
    let lead = q.iter().map(|k| k.1.progress).fold(0., f32::max) / t.len;
    race.tide = t.sea(lead, set.laps as f32);
    let surge = (lead / set.laps as f32 * 3.).clamp(0., 2.) as u8;
    if t.tides() && surge > race.surge {
        race.surge = surge;
        sfx.play(Sfx::Wind, 0.9);
    }

    let loose: Vec<_> = goo.iter().map(|g| (g.s, g.d)).collect();
    let crystals: Vec<_> = boxes.iter().filter(|b| b.off <= 0. && !trial.on).map(|b| (b.s, b.d)).collect();
    let coins: Vec<_> = coins.iter().filter(|c| c.off <= 0.).map(|c| (c.s, c.d)).collect();
    let pads: Vec<_> = t.pads.iter().map(|p| (p.0 + 2., p.1)).collect();
    let rivals: Vec<_> = q.iter().filter(|k| k.1.respawn_t <= 0. && k.1.ghost_t <= 0.).map(|k| ai::Rival { slot: k.1.slot, s: k.1.s, lat: k.1.lat, speed: k.1.speed }).collect();
    let mut goodies = vec![];
    let field: Vec<(usize, f32)> = q.iter().map(|k| (k.1.rank, k.1.progress)).collect();
    let people: Vec<f32> = q.iter().filter(|k| k.3.is_some()).map(|k| k.1.progress).collect();
    let mine = people.iter().sum::<f32>() / people.len().max(1) as f32;
    let gap = |rank: usize, p: f32| field.iter().find(|f| f.0 == rank).map_or(999., |f| (f.1 - p).abs());

    for (_, mut k, mut b, me) in &mut q {
        k.ev = default();
        let me = me.map(|p| p.0);
        if race.clock < 0. {
            if let Some(p) = me {
                race.revs(p, &mut k, &ctl);
            }
            continue;
        }
        let k = &mut *k;
        let rush = k.rush;
        let tow = rivals.iter().any(|r| r.slot != k.slot && r.speed > 14. && (3. ..13.).contains(&t.delta(k.s, r.s)) && (r.lat - k.lat).abs() < 1.5);
        k.slipstream(tow, dt);
        if let Some(p) = me.filter(|_| k.finish.is_none() && !race.autopilot) {
            k.input = ctl.kart[p];
            if set.mirror {
                k.input.steer = -k.input.steer;
            }
        } else {
            let hazards = ai::hazards(&t, k, race.clock, &loose);
            goodies.clear();
            for (list, worth) in [&crystals, &pads, &coins].into_iter().zip(ai::worth(&b, k)) {
                goodies.extend(list.iter().filter(|g| (0. ..40.).contains(&t.delta(k.s, g.0))).map(|g| (g.0, g.1, worth)));
            }
            let see = ai::Sight { hazards, goodies: &goodies, rivals: &rivals, tide: race.tide };
            k.input = ai::drive(&mut b, k, &t, &see, dt * rush);
            if race.clock > 0. && ai::lost(&mut b, k, dt) {
                k.rescue(1.1);
            }
            if k.finish.is_none() {
                (k.input.item, k.input.item_held) = ai::use_item(&mut b, k, &t, gap(k.rank.saturating_sub(1), k.progress), gap(k.rank + 1, k.progress), k.progress > (set.laps as f32 - 1.) * t.len, dt);
                k.input.aim = b.aim;
            }
            k.pace = if me.is_some() { 1. } else { ai::pace(&b, DIFFICULTY[set.difficulty].1, k.progress - mine) };
        }
        if go {
            race.start_boost(me, k, set.difficulty);
        }
        k.clock = before.max(0.);
        k.wade = if !t.tides() { 0. } else { (race.tide - k.pos.y).max(0.) };
        let n = (dt / (1. / 120.)).ceil() as u32;
        for _ in 0..n {
            k.step(&t, dt * rush / n as f32);
            k.input.drift_pressed = false;
        }
        k.touch_pads(&t);
        if let Some(p) = me.filter(|_| k.finish.is_none()) {
            let lap = |p: f32| (p / t.len).floor();
            let old = k.progress - k.speed * dt * rush;
            let now = race.clock;
            let m = &mut race.me[p];
            if !m.hovered && k.hover > 0.1 {
                m.hovered = true;
                sfx.pitched(Sfx::Wind, 0.45, 1.35);
            }
            if lap(k.progress) > lap(old) && lap(k.progress) >= 1. && k.speed > 0. && now - m.lap_start > 10. {
                m.last_lap = now - m.lap_start;
                m.lap_start = now;
                m.lap_flash = 2.6;
                sfx.play(Sfx::Lap, 0.8);
            }
            let wrong = heading(k.travel).dot(t.frame(k.s).tan) < -0.3 && k.speed > 5.;
            if k.rank != m.place {
                (m.place, m.place_t) = (k.rank, 0.);
            }
            m.wrong_way = if wrong { m.wrong_way + dt } else { 0. };
        }
    }
    race.wane(dt);

    let mut pairs = q.iter_combinations_mut();
    while let Some([(_, mut a, ..), (_, mut b, ..)]) = pairs.fetch_next() {
        collide(&mut a, &mut b);
    }

    // Finishing and ranking
    let goal = set.laps as f32 * t.len;
    let (mut out, mut home) = (0, 0);
    for (_, mut k, _, me) in &mut q {
        if k.finish.is_none() && k.progress >= goal {
            k.finish = Some(race.clock);
        }
        if me.is_some() {
            if k.finish.is_some() { home += 1 } else { out += 1 }
        }
    }
    // Over once everyone playing is home, though nobody has to wait for ever
    if home > 0 && race.done_t.is_none() && !race.over {
        race.waiting += dt;
        if out == 0 || race.waiting > 40. {
            race.over = true;
            race.done_t = Some(0.);
            race.new_best = false;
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
    mut cup: ResMut<Cup>,
    (mut trial, battle): (ResMut<Trial>, Res<Battle>),
    q: Query<(&Kart, Has<Player>)>,
) {
    let Some(d) = race.done_t else { return };
    if trial.on {
        if d == 0. {
            trial.judge(!race.autopilot);
            let good = trial.outcome.as_ref().is_some_and(|o| o.record || o.fresh > 0);
            sfx.play(if good { Sfx::Win } else { Sfx::Lap }, 0.9);
            if good {
                sfx.play(Sfx::Cheer, 0.9);
            }
        }
        race.done_t = Some(d + time.delta_secs().max(1e-4));
        if d > 2.4 {
            next.set(Screen::Results);
            race.done_t = None;
        }
        return;
    }
    if d == 0. {
        let k = q.iter().filter(|k| k.1).map(|k| k.0).min_by_key(|k| k.rank);
        let won = k.is_some_and(|k| k.rank <= 3);
        sfx.play(if won { Sfx::Win } else { Sfx::Lose }, 0.9);
        if won {
            sfx.play(Sfx::Cheer, 0.9);
            sfx.play(Sfx::Rocket, 0.6);
        }
        // Best times are per lap, so races of any length compare
        let avg = k.filter(|_| !battle.on).and_then(|k| k.finish).unwrap_or(0.) / set.laps as f32;
        let i = set.track;
        if avg > 5. && !race.autopilot && (set.best[i][set.book()] <= 0. || avg < set.best[i][set.book()]) {
            let c = set.book();
            set.best[i][c] = avg;
            race.new_best = true;
            set.save();
        }
    }
    race.done_t = Some(d + time.delta_secs().max(1e-4));
    if d > 2.4 {
        let mut order: Vec<_> = q.iter().map(|k| (k.0.rank, k.0.racer)).collect();
        order.sort_unstable();
        let order: Vec<_> = order.into_iter().map(|o| o.1).collect();
        if let Some(id) = cup.id {
            cup.score(&order);
            // The best of those playing takes the trophy
            if cup.last() && let Some(p) = cup.standings().iter().position(|r| set.player_of(*r).is_some()) {
                let (d, p) = (set.book(), p as u8 + 1);
                let t = &mut set.trophies[id][d];
                if !race.autopilot && (*t == 0 || p < *t) {
                    *t = p;
                    set.save();
                }
            }
        }
        next.set(Screen::Results);
        race.done_t = None;
    }
}

/// Where on the track prizes are given, just past the start.
pub const PODIUM: f32 = 16.;
/// Height and sideways place of each step: first, second, third.
const STEPS: [(f32, f32); 3] = [(1.5, 0.), (1., -2.7), (0.65, 2.7)];

/// Stand the winners of a cup on their blocks.
pub fn podium(
    mut c: Commands,
    t: Res<Track>,
    cup: Res<Cup>,
    mut meshes: ResMut<Assets<Mesh>>,
    mut q: Query<(Entity, &mut Kart)>,
    parts: Query<Entity, (With<RacePart>, Without<Kart>)>,
    kit: Res<Kit>,
    set: Res<Settings>,
    mut sfx: ResMut<SfxQueue>,
) {
    for e in &parts {
        c.entity(e).despawn();
    }
    let pack = crate::models::Pack::load(&["cups"]);
    if let Some(id) = cup.id {
        let name = CUPS[id].name.split(' ').next().unwrap_or_default().to_lowercase();
        let prize = pack.get(&format!("cup.{name}")).0.clone();
        let base = t.point(PODIUM, 0.) + Vec3::Y * 3.5;
        c.spawn((RacePart, Mesh3d(meshes.add(prize.packed())), MeshMaterial3d(kit.solid.clone()), Transform::from_translation(base).with_scale(Vec3::splat(0.6)), world::Motion::Bob { base, amp: 0.08, rate: 1.6, spin: 0.9 }));
    }
    let top = cup.standings();
    let s = PODIUM;
    let f = t.frame(s);
    c.spawn((
        RacePart,
        SpotLight { color: Color::srgb(1., 0.95, 0.86), intensity: 2_600_000., range: 40., inner_angle: 0.35, outer_angle: 0.75, shadow_maps_enabled: false, ..default() },
        Transform::from_translation(f.pos - f.tan * 9. + Vec3::Y * 8.).looking_at(f.pos + Vec3::Y * 1.6, Vec3::Y),
    ));
    for (e, mut k) in &mut q {
        let place = top.iter().position(|r| *r == k.racer).unwrap_or(FIELD);
        let Some(&(up, side)) = STEPS.get(place) else {
            c.entity(e).despawn();
            continue;
        };
        let mut n = Kart::new(k.racer, k.build, &t, k.slot);
        (n.s, n.lat) = (s, side);
        n.pos = t.point(s, side) + Vec3::Y * up;
        // Turned a little towards the middle
        n.yaw = yaw_of(-f.tan) + side * 0.09;
        n.travel = n.yaw;
        n.rank = place + 1;
        n.finish = Some(0.);
        n.shield_t = 0.;
        if place == 0 && set.voices {
            sfx.play(Sfx::Say(k.racer, Say::Win), 0.9);
        }
        *k = n;
        c.spawn((
            RacePart,
            Mesh3d(meshes.add(pack.get(&format!("step{place}")).0.clone().packed())),
            MeshMaterial3d(kit.solid.clone()),
            Transform::from_translation(t.point(s, side)).with_rotation(Quat::from_rotation_y(yaw_of(-f.tan))),
        ));
    }
}

/// Paper raining on the winners, and fireworks behind them.
pub fn confetti(t: Res<Track>, time: Res<Time>, mut fx: ResMut<fx::Particles>, mut sfx: ResMut<SfxQueue>, mut due: Local<f32>, mut next: Local<f32>) {
    *next -= time.delta_secs();
    if *next <= 0. {
        *next = fx.rng.range(0.5, 1.5);
        let p = t.point(PODIUM + fx.rng.range(26., 40.), fx.rng.range(-15., 15.)) + Vec3::Y * fx.rng.range(11., 18.);
        let c = hex(COLOURS[fx.rng.index(12)].1);
        fx.burst(p, 90, [c[0] * 6. + 0.4, c[1] * 6. + 0.4, c[2] * 6. + 0.4], 13., 0.3, 1.3);
        fx.burst(p, 24, [6., 5.5, 4.], 6., 0.25, 0.8);
        sfx.play(Sfx::Rocket, 0.5);
    }
    *due += time.delta_secs() * 90.;
    while *due > 1. {
        *due -= 1.;
        let lat = fx.rng.range(-7., 7.);
        let back = fx.rng.range(-5., 6.);
        let pos = t.point(PODIUM + back, lat) + Vec3::Y * fx.rng.range(5., 7.);
        let col = hex(COLOURS[fx.rng.index(12)].1);
        let vel = fx.rng.dir() * 1.4 - Vec3::Y * 1.2;
        fx.add(fx::P { pos, vel, size: 0.07, grow: 0., col: [col[0], col[1], col[2], 1.], life: 4., max: 4., drag: 0.6, grav: 1.1, add: false, streak: 0.03 });
    }
}

/// What a racer last had to say.
#[derive(Default)]
pub struct Talk {
    /// Seconds until they have finished saying it.
    quiet: f32,
    gloat: bool,
    done: bool,
}

/// Sounds and rumble from kart events.
pub fn feedback(
    q: Query<(&Kart, Option<&Player>), Without<Shade>>,
    mut race: ResMut<Race>,
    mut sfx: ResMut<SfxQueue>,
    dev: Res<Device>,
    set: Res<Settings>,
    time: Res<Time>,
    mut rumble: MessageWriter<GamepadRumbleRequest>,
    mut fx: ResMut<fx::Particles>,
    t: Res<Track>,
    mut wet: Local<[bool; FIELD]>,
    mut talk: Local<[Talk; FIELD]>,
) {
    let ears = Ears::new(q.iter().filter(|k| k.1.is_some()).map(|k| k.0.pos));
    // Several players at once should not be several times louder
    let share = 1. / (set.humans as f32).sqrt();
    for (k, me) in &q {
        let me = me.map(|p| p.0);
        let v = if me.is_some() { share } else { ears.volume(k.pos) * 0.6 };
        let e = &k.ev;
        // Said once each time, and not over the top of the last thing
        let was = &mut talk[k.slot];
        was.quiet -= time.delta_secs();
        let gloat = k.gloat_t > 0. && k.gloat_t < 1.;
        let said = if k.finish.is_some() && !was.done {
            Some((if k.rank <= 3 { Say::Win } else { Say::Lose }, 0., 3.))
        } else if e.hit || e.fell {
            Some((Say::Ouch, 0.4, 1.2))
        } else if gloat && !was.gloat {
            Some((Say::Taunt, 0.3, 1.5))
        } else if e.trick || e.hoop || e.surge || (e.clean && k.chain >= 3) {
            // Only now and then, or it wears thin
            Some((Say::Glee, -7., 0.8))
        } else {
            None
        };
        (was.gloat, was.done) = (gloat, k.finish.is_some());
        if let Some((say, over, len)) = said.filter(|s| set.voices && was.quiet <= s.1) {
            was.quiet = len;
            sfx.play(Sfx::Say(k.racer, say), v * if over < 0. { 0.55 } else { 0.8 });
        }
        if v < 0.03 {
            continue;
        }
        let mut hum = |s: f32, ms: u64| {
            if let Some(p) = me.and_then(|p| dev.pad_of(p)).filter(|_| set.rumble) {
                rumble.write(GamepadRumbleRequest::Add {
                    gamepad: p,
                    duration: std::time::Duration::from_millis(ms),
                    intensity: GamepadRumbleIntensity { strong_motor: s, weak_motor: s * 0.7 },
                });
            }
        };
        if e.coin && me.is_some() {
            // A full purse rings highest
            sfx.pitched(Sfx::Coin, 0.55 * v, 1. + 0.018 * k.coins as f32);
            hum(0.1, 40);
        }
        if e.spill > 0 && me.is_some() {
            sfx.pitched(Sfx::Coin, 0.4 * v, 0.6);
        }
        if e.draft && me.is_some() {
            sfx.play(Sfx::Wind, v * 0.6);
        }
        if e.boost {
            sfx.play(Sfx::Boost, v * 0.8);
            hum(0.45, 240);
        }
        if e.hop && me.is_some() {
            sfx.play(Sfx::Hop, 0.4 * v);
        }
        if e.slide && me.is_some() {
            hum(0.3, 60);
        }
        if e.tier_up && me.is_some() {
            // Each colour rings higher than the last
            sfx.pitched(Sfx::Tier, 0.55 * v, [1., 1., 1.25, 1.5][k.tier()]);
            hum(0.18 + 0.12 * k.tier() as f32, 90);
        }
        if e.clean && me.is_some() {
            sfx.pitched(Sfx::Trick, 0.5 * v, 1.2 + 0.08 * k.chain as f32);
        }
        if let Some(p) = me {
            let m = &mut race.me[p];
            if e.coin {
                m.coin_t = 0.;
            }
            if m.strike.is_some_and(|s| s.t < 1e-6) {
                sfx.play(Sfx::Strike, 0.75 * v);
                hum(0.55, 120);
            }
            if e.surge {
                sfx.pitched(Sfx::Tier, 0.6 * v, 1.65);
            }
            // The road tugs at the wheel in a slide, harder the further round it goes
            m.buzz -= time.delta_secs();
            if k.drift_dir != 0. && k.grounded && m.buzz <= 0. {
                m.buzz = 0.09;
                hum(0.05 + 0.16 * (k.slip.abs() / 0.5).min(1.) + if k.apex { 0.08 } else { 0. }, 100);
            }
        }
        if e.wing {
            sfx.play(Sfx::Wind, v * 0.7);
            hum(0.35, 180);
        }
        if e.hoop {
            fx.halo(k.pos + Vec3::Y * 0.8, heading(k.travel), [3.4, 2.2, 0.4]);
            sfx.pitched(Sfx::Trick, v * 0.6, 1.35);
        }
        if e.block {
            fx.burst(k.guard_point(), 22, [0.6, 2.6, 4.], 8., 0.2, 0.45);
            sfx.play(Sfx::Clink, v);
            hum(0.5, 160);
        }
        if e.bump > 2.5 {
            sfx.play(Sfx::Bump, v * (e.bump / 14.).min(1.));
            hum((e.bump / 20.).min(0.7), 130);
            if let Some(p) = me {
                race.me[p].shake = race.me[p].shake.max((e.bump / 26.).min(0.5));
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
            sfx.play(Sfx::Hit, v * 0.7);
            sfx.play(Sfx::Crash, v * 0.9);
            hum(1., 420);
            if let Some(p) = me {
                race.me[p].shake = 0.8;
            }
        }
        if e.shield_pop {
            sfx.play(Sfx::Clink, v);
        }
        // Into the water, by driving or by falling
        let deep = k.wade > 0.2;
        if deep && !wet[k.slot] {
            sfx.play(Sfx::Splash, v * 0.8);
        }
        wet[k.slot] = deep;
        if e.fell {
            sfx.play(Sfx::Fall, v);
            match t.def().look.liquid.map(|l| l.kind) {
                Some(crate::look::Fluid::Lava) => sfx.play(Sfx::Steam, v),
                Some(crate::look::Fluid::Cloud) | None => {}
                _ => sfx.play(Sfx::Splash, v),
            }
        }
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    #[test]
    fn saves_round_trip_and_survive_nonsense() {
        let mut s = Settings { racers: [7, 1, 2, 3], track: 4, res: 2, labels: 3, rumble: false, voices: false, ..default() };
        s.best[4][3] = 61.25;
        s.class = 3;
        s.mirror = true;
        s.trophies[1][2] = 3;
        s.builds[7] = Build([13, 2, 1, 4, 9, 42, 36, 23, 9, 30, 4, 16]);
        let r = Settings::parse(&s.text());
        assert_eq!(r.text(), s.text());
        // Files from version 0.1, and damaged ones
        let r = Settings::parse("racer=99\ntrack=2\nbest1=40.5\nbest77=1\nbuild.fennick=9,9\nbuild.nobody=1\ndifficulty=3\ncup1.0=0\ncup1.1=3\ncup1.2=2\nclass=9\nlaps=NaN\nres=80\n=\n");
        assert_eq!((r.racers[0], r.track, r.laps), (0, 2, 1));
        assert_eq!((r.trophies[1], r.class), ([0, 0, 2, 0, 0, 0, 0, 0], CLASS.len() - 1));
        assert_eq!(r.builds[10], RACERS[10].build);
        assert!(r.difficulty < DIFFICULTY.len());
        // Every track and cup has its own place in the file
        let mut s = Settings::default();
        s.best = std::array::from_fn(|i| std::array::from_fn(|c| 30.5 + i as f32 + 100. * c as f32));
        for (i, c) in s.trophies.iter_mut().enumerate() {
            c.fill(1 + (i % FIELD) as u8);
        }
        let r = Settings::parse(&s.text());
        assert_eq!((r.best, r.trophies), (s.best, s.trophies));
        // Records go when their track has changed, or was never written down, and nothing else does
        let old: String = s.text().lines().filter(|l| !l.starts_with("road3=")).map(|l| if l.starts_with("road5=") { "road5=900\n".into() } else { format!("{l}\n") }).collect();
        let r = Settings::parse(&old);
        for i in 0..TRACKS.len() {
            assert_eq!(r.best[i], if i == 3 || i == 5 { default() } else { s.best[i] });
        }
        assert_eq!(r.trophies, s.trophies);
    }
    #[test]
    fn every_track_is_in_one_cup() {
        let mut all: Vec<usize> = CUPS.iter().flat_map(|c| c.tracks).collect();
        all.sort_unstable();
        assert_eq!(all, (0..TRACKS.len()).collect::<Vec<_>>());
    }
    #[test]
    fn a_cup_adds_up() {
        let mut c = Cup::start(1);
        assert_eq!(c.track(), Some(CUPS[1].tracks[0]));
        let order = [3, 1, 0, 2, 4, 5, 6, 7];
        c.score(&order);
        c.score(&[1, 3, 0, 2, 4, 5, 6, 7]);
        // Level on points: the later win counts
        assert_eq!((c.points[1], c.points[3], c.standings()[0], c.gained[1]), (22, 22, 1, 12));
        assert_eq!(c.grid[0], 1);
        for cup in &CUPS {
            assert!(cup.tracks.iter().all(|t| *t < TRACKS.len()));
        }
    }
}
