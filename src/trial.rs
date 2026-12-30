//! Time trials: one kart, three boosts, and the ghosts of earlier runs to chase.
//!
//! A ghost is a recording of where a kart was, not of what its driver pressed, so it plays back the same on
//! any machine and after any change to how karts drive. Files come from other people, so nothing in one is trusted.
use crate::{items::Item, kart::*, materials::*, pad::Device, race::*, racers::*, track::*, util::*};
use bevy::{platform::collections::HashMap, prelude::*, window::FileDragAndDrop};
use std::path::{Path, PathBuf};

pub const LAPS: usize = 3;
/// Recorded this many times a second.
const RATE: f32 = 15.;
/// Steps to a metre, and to a radian.
const FINE: f32 = 64.;
const TURN: f32 = 256.;
/// Nobody takes ten minutes, and nobody gets to fill the disk.
const LONGEST: usize = RATE as usize * 600;
/// Further than any kart goes between two samples: it was set back on the road.
const JUMP: f32 = 8.;
const MAGIC: &[u8; 4] = b"UKG1";
/// Runs by the computer, made by `tune::record_medals`: bronze, silver and gold for each track and class.
static PACK: &[u8] = include_bytes!("../assets/ghosts/medals.bin");
pub const MEDALS: [(&str, u32); 3] = [("Bronze", 0xE08A4B), ("Silver", 0xD5DEEC), ("Gold", 0xFFC928)];

const GLIDE: u16 = 1;
const GROUND: u16 = 2;
const BOOST: u16 = 4;
const SPIN: u16 = 8;
const TRICK: u16 = 16;
const LEFT: u16 = 32;
const RIGHT: u16 = 64;

/// A moment of a run: place and heading in whole steps, then steering and flags.
#[derive(Clone, Copy, PartialEq, Debug, Default)]
struct Snap {
    at: [i32; 4],
    state: u16,
}
impl Snap {
    fn pos(&self) -> Vec3 {
        Vec3::new(self.at[0] as f32, self.at[1] as f32, self.at[2] as f32) / FINE
    }
    fn is(&self, flag: u16) -> bool {
        self.state & flag != 0
    }
    fn steer(&self) -> f32 {
        ((self.state >> 8) as f32 - 8.) / 7.
    }
}

/// A finished run.
#[derive(Clone, Debug, PartialEq)]
pub struct Tape {
    pub track: usize,
    /// An entry of `race::BOOKS`: the speed class, and whether it was mirrored.
    pub class: usize,
    pub racer: usize,
    pub build: Build,
    /// The clock at the end of each lap, in thousandths.
    pub laps: [u32; LAPS],
    /// Length of the track it was driven on, to tell when the track has changed since.
    len: f32,
    snaps: Vec<Snap>,
}

fn write(out: &mut Vec<u8>, v: i32) {
    let mut v = ((v << 1) ^ (v >> 31)) as u32;
    while v > 127 {
        out.push(v as u8 | 128);
        v >>= 7;
    }
    out.push(v as u8);
}
struct Reader<'a>(&'a [u8]);
impl<'a> Reader<'a> {
    fn take(&mut self, n: usize) -> Option<&'a [u8]> {
        let (a, b) = self.0.split_at_checked(n)?;
        self.0 = b;
        Some(a)
    }
    fn byte(&mut self) -> Option<u8> {
        Some(self.take(1)?[0])
    }
    fn u32(&mut self) -> Option<u32> {
        Some(u32::from_le_bytes(self.take(4)?.try_into().ok()?))
    }
    fn int(&mut self) -> Option<i32> {
        let mut v = 0u32;
        for i in 0..5 {
            let b = self.byte()?;
            v |= ((b & 127) as u32) << (7 * i);
            if b < 128 {
                return Some((v >> 1) as i32 ^ -((v & 1) as i32));
            }
        }
        None
    }
}
fn sum(b: &[u8]) -> u32 {
    b.iter().fold(0x811c_9dc5, |h, b| (h ^ *b as u32).wrapping_mul(0x0100_0193))
}

impl Tape {
    pub fn time(&self) -> f32 {
        self.laps[LAPS - 1] as f32 / 1000.
    }
    pub fn lap(&self, i: usize) -> f32 {
        (self.laps[i] - if i > 0 { self.laps[i - 1] } else { 0 }) as f32 / 1000.
    }
    pub fn kart(&self) -> String {
        kart_name(&self.build)
    }
    pub fn bytes(&self) -> Vec<u8> {
        let mut o = MAGIC.to_vec();
        let id = RACERS[self.racer].id;
        o.extend([self.track as u8, self.class as u8, id.len() as u8]);
        o.extend(id.bytes());
        o.extend(self.build.0);
        self.laps.iter().for_each(|l| o.extend(l.to_le_bytes()));
        o.extend(self.len.to_le_bytes());
        o.extend((self.snaps.len() as u32).to_le_bytes());
        // Karts mostly carry on as they were, so what is left after guessing that fits in a byte
        let mut old = [Snap::default(); 2];
        for s in &self.snaps {
            for i in 0..4 {
                write(&mut o, s.at[i].wrapping_sub(old[0].at[i].wrapping_mul(2).wrapping_sub(old[1].at[i])));
            }
            write(&mut o, (s.state ^ old[0].state) as i32);
            old = [*s, old[0]];
        }
        let h = sum(&o);
        o.extend(h.to_le_bytes());
        o
    }
    /// Everything but the run itself, which is left in the reader with its length.
    fn head(r: &mut Reader) -> Option<(Self, usize)> {
        (r.take(4)? == MAGIC).then_some(())?;
        let (track, class, n) = (r.byte()? as usize, r.byte()? as usize, r.byte()? as usize);
        let id = r.take(n)?;
        let racer = RACERS.iter().position(|x| x.id.as_bytes() == id)?;
        let build = Build(r.take(12)?.try_into().ok()?);
        let laps = [r.u32()?, r.u32()?, r.u32()?];
        let len = f32::from_bits(r.u32()?);
        let n = r.u32()? as usize;
        let sound = track < TRACKS.len()
            && class < BOOKS
            && build.0.iter().zip(SLOTS).all(|(a, s)| *a < s.1)
            && laps[0] > 0
            && laps[0] < laps[1]
            && laps[1] < laps[2]
            && len.is_finite()
            && (2..=LONGEST + 2).contains(&n)
            // There must be a recording for all of the time it claims
            && (n as f32 / RATE - laps[2] as f32 / 1000.).abs() < 1.;
        sound.then_some((Self { track, class, racer, build, laps, len, snaps: vec![] }, n))
    }
    pub fn parse(b: &[u8]) -> Option<Self> {
        let (b, h) = b.split_at_checked(b.len().checked_sub(4)?)?;
        (sum(b).to_le_bytes() == *h).then_some(())?;
        let mut r = Reader(b);
        let (mut t, n) = Self::head(&mut r)?;
        t.snaps.reserve(n);
        let mut old = [Snap::default(); 2];
        for _ in 0..n {
            let mut s = Snap::default();
            for i in 0..4 {
                s.at[i] = r.int()?.wrapping_add(old[0].at[i].wrapping_mul(2).wrapping_sub(old[1].at[i]));
            }
            s.state = old[0].state ^ r.int()? as u16;
            // Within eight kilometres, or it is nonsense
            if s.at.iter().any(|v| v.unsigned_abs() > 1 << 19) {
                return None;
            }
            t.snaps.push(s);
            old = [s, old[0]];
        }
        r.0.is_empty().then_some(t)
    }
    fn read(p: &Path) -> Option<Self> {
        // Real ones are about ten kilobytes
        let small = std::fs::metadata(p).ok().filter(|m| m.is_file() && m.len() < 1 << 20).is_some();
        small.then(|| std::fs::read(p).ok()).flatten().and_then(|b| Self::parse(&b))
    }
    /// Whether it ends within a car's length of where the track's three laps do.
    #[cfg(test)]
    pub fn whole(&self, t: &Track) -> bool {
        self.fits(t) && (along(self, t).last().unwrap() - LAPS as f32 * t.len).abs() < 6.
    }
    fn fits(&self, t: &Track) -> bool {
        self.track == t.index && (self.len - t.len).abs() < 0.5
    }
}
pub fn kart_name(b: &Build) -> String {
    let wing = if b.0[WING] == 0 { "no wing".into() } else { format!("{} wing", b.wing().name) };
    format!("{}, {} tires, {wing}", b.body().name, b.wheels().name)
}

/// Where each of the built-in runs is, and how long it took: by track, class and medal.
fn medals() -> &'static HashMap<(usize, usize, usize), (&'static [u8], f32)> {
    static ALL: std::sync::OnceLock<HashMap<(usize, usize, usize), (&'static [u8], f32)>> = std::sync::OnceLock::new();
    ALL.get_or_init(|| {
        let (mut r, mut all) = (Reader(PACK), HashMap::default());
        while let Some(b) = r.u32().and_then(|n| r.take(n as usize)) {
            if let Some((t, _)) = Tape::head(&mut Reader(b)) {
                let m = (0..3).find(|m| !all.contains_key(&(t.track, t.class, *m))).unwrap_or(2);
                all.insert((t.track, t.class, m), (b, t.time()));
            }
        }
        all
    })
}
/// How long a lap of a track is, going by the runs that come with the game.
pub fn road(track: usize) -> f32 {
    medals().get(&(track, 0, 0)).and_then(|m| Tape::head(&mut Reader(m.0))).map_or(0., |t| t.0.len)
}
/// Whether something recorded when a lap was `len` long still counts.
pub fn same_road(track: usize, len: f32) -> bool {
    (road(track) - len).abs() < 0.5
}
pub fn goal(track: usize, class: usize, medal: usize) -> Option<f32> {
    // A mirror changes nothing about how fast a track is
    medals().get(&(track, class % CLASS.len(), medal)).map(|m| m.1)
}
/// How many medals a time is worth.
pub fn earned(track: usize, class: usize, time: f32) -> usize {
    if time <= 0. { 0 } else { (0..3).filter(|m| goal(track, class, *m).is_some_and(|g| time <= g)).count() }
}

/// Whose ghost to race.
#[derive(Clone, PartialEq, Default, Debug)]
pub enum Pick {
    /// Your best, and the next medal you have yet to win.
    #[default]
    Auto,
    Mine,
    Medal(usize),
    Friend(String),
    Nobody,
}

/// A ghost on the road.
struct Rival {
    who: Pick,
    tape: Tape,
    /// How far round it was at each sample, never going back.
    along: Vec<f32>,
}

pub struct Outcome {
    pub laps: [f32; LAPS],
    /// The time to beat until now.
    pub before: Option<f32>,
    pub record: bool,
    pub medals: usize,
    /// How many of those are new.
    pub fresh: usize,
}

#[derive(Resource, Default)]
pub struct Trial {
    /// Whether this race is a time trial.
    pub on: bool,
    pub pick: Pick,
    /// Straight back to the grid, without a look round the track.
    pub again: bool,
    /// Where ghosts are kept.
    dir: Option<PathBuf>,
    mine: HashMap<(usize, usize), Tape>,
    friends: Vec<(String, Tape)>,
    rivals: Vec<Rival>,
    snaps: Vec<Snap>,
    /// The clock at the end of each lap so far.
    pub splits: Vec<f32>,
    /// The frame before: clock, place, heading and distance.
    was: Option<(f32, Vec3, f32, f32)>,
    /// Seconds behind the ghost being measured against.
    pub gap: Option<f32>,
    pub outcome: Option<Outcome>,
    /// The run just finished, if it was all recorded.
    pub last: Option<Tape>,
}

/// The kart of ghost number `0`.
#[derive(Component)]
pub struct Shade(pub usize);
/// At most this many at once.
pub const SHADES: usize = 2;

pub fn folder() -> Option<PathBuf> {
    Some(Settings::path()?.parent()?.join("ghosts"))
}
/// What a player's own best is saved as, such as `coral-coast-150cc`.
fn stem(track: usize, class: usize) -> String {
    let name: String = TRACKS[track].name.chars().filter(|c| *c != '\'').map(|c| if c.is_ascii_alphanumeric() { c.to_ascii_lowercase() } else { '-' }).collect();
    format!("{name}-{}", book_name(class).to_lowercase().replace(' ', "-"))
}

impl Trial {
    pub fn load(dir: Option<PathBuf>) -> Self {
        let mut t = Self { dir, ..default() };
        let Some(dir) = t.dir.clone().filter(|d| d.is_dir()) else { return t };
        for track in 0..TRACKS.len() {
            for class in 0..BOOKS {
                let tape = Tape::read(&dir.join(stem(track, class) + ".ukg"));
                if let Some(tape) = tape.filter(|x| (x.track, x.class) == (track, class) && same_road(track, x.len)) {
                    t.mine.insert((track, class), tape);
                }
            }
        }
        t.find_friends();
        t
    }
    /// Look again for ghosts from other people.
    pub fn find_friends(&mut self) {
        self.friends.clear();
        let Some(all) = self.dir.as_ref().and_then(|d| std::fs::read_dir(d.join("friends")).ok()) else { return };
        let mut files: Vec<PathBuf> = all.flatten().map(|f| f.path()).filter(|p| p.extension().is_some_and(|e| e == "ukg")).take(500).collect();
        files.sort();
        for p in files {
            let Some(tape) = Tape::read(&p) else {
                warn!("{} is not a ghost", p.display());
                continue;
            };
            if !same_road(tape.track, tape.len) {
                warn!("{} was driven before the track was rebuilt", p.display());
                continue;
            }
            let file = p.file_stem().unwrap_or_default().to_string_lossy();
            // Named after the file, unless that only says what the track is
            let own = file.replace(&stem(tape.track, tape.class), "");
            let own: String = own.trim_matches(|c: char| !c.is_alphanumeric()).chars().filter(|c| !c.is_control()).take(14).collect();
            let name = if own.chars().any(char::is_alphabetic) { own } else { format!("{} {own}", RACERS[tape.racer].name).trim().to_string() };
            let same = self.friends.iter().filter(|f| f.0 == name && (f.1.track, f.1.class) == (tape.track, tape.class)).count();
            self.friends.push((if same > 0 { format!("{name} {}", same + 1) } else { name }, tape));
        }
    }
    pub fn best(&self, track: usize, class: usize) -> Option<&Tape> {
        self.mine.get(&(track, class))
    }
    pub fn medals(&self, track: usize, class: usize) -> usize {
        self.best(track, class).map_or(0, |t| earned(track, class, t.time()))
    }
    /// Medals won on every track and in every class together, and how many of those tracks gave a gold.
    pub fn haul(&self) -> (usize, usize) {
        self.mine.values().map(|t| earned(t.track, t.class, t.time())).fold((0, 0), |a, m| (a.0 + m, a.1 + (m == 3) as usize))
    }
    fn next_medal(&self, track: usize, class: usize) -> Option<usize> {
        Some(self.medals(track, class)).filter(|m| *m < 3 && goal(track, class, *m).is_some())
    }
    /// The ghosts there are to choose from here.
    fn picks(&self, track: usize, class: usize) -> Vec<Pick> {
        let mut v = vec![Pick::Auto];
        v.extend(self.best(track, class).map(|_| Pick::Mine));
        v.extend((0..3).filter(|m| goal(track, class, *m).is_some()).map(Pick::Medal));
        v.extend(self.friends.iter().filter(|f| (f.1.track, f.1.class) == (track, class)).map(|f| Pick::Friend(f.0.clone())));
        v.push(Pick::Nobody);
        v
    }
    pub fn cycle(&mut self, track: usize, class: usize, by: i32) {
        let v = self.picks(track, class);
        let i = v.iter().position(|p| *p == self.pick).unwrap_or(0) as i32;
        self.pick = v[(i + by).rem_euclid(v.len() as i32) as usize].clone();
    }
    /// The ghosts that will be raced here. The first is the one to measure against.
    fn chosen(&self, track: usize, class: usize) -> Vec<Pick> {
        let mine = self.best(track, class).map(|_| Pick::Mine);
        // One picked on another track may have nothing to show on this one
        match &self.pick {
            Pick::Nobody => vec![],
            p if *p != Pick::Auto && self.picks(track, class).contains(p) => vec![p.clone()],
            _ => mine.into_iter().chain(self.next_medal(track, class).map(Pick::Medal)).collect(),
        }
    }
    fn tape(&self, who: &Pick, track: usize, class: usize) -> Option<Tape> {
        match who {
            Pick::Mine => self.best(track, class).cloned(),
            Pick::Medal(m) => Tape::parse(medals().get(&(track, class % CLASS.len(), *m))?.0),
            Pick::Friend(n) => self.friends.iter().find(|f| f.0 == *n && (f.1.track, f.1.class) == (track, class)).map(|f| f.1.clone()),
            _ => None,
        }
    }
    /// Who drove it, and in what, without unpacking the run.
    fn driver(&self, who: &Pick, track: usize, class: usize) -> Option<(usize, Build)> {
        match who {
            Pick::Mine => self.best(track, class).map(|t| (t.racer, t.build)),
            Pick::Medal(m) => Tape::head(&mut Reader(medals().get(&(track, class % CLASS.len(), *m))?.0)).map(|t| (t.0.racer, t.0.build)),
            _ => self.tape(who, track, class).map(|t| (t.racer, t.build)),
        }
    }
    /// The choice of ghost in words, and what the one to beat drives.
    pub fn describe(&self, track: usize, class: usize) -> (String, String) {
        let list = self.chosen(track, class);
        let name = if list.is_empty() { "None".into() } else { list.iter().map(title).collect::<Vec<_>>().join(" + ") };
        let kart = list.last().and_then(|p| self.driver(p, track, class)).map_or(String::new(), |(r, b)| format!("{} in {}", RACERS[r].name, kart_name(&b)));
        (name, kart)
    }
    /// Racer, name and time of each ghost on the road.
    pub fn rivals(&self) -> impl Iterator<Item = (usize, &Pick, f32)> {
        self.rivals.iter().map(|r| (r.tape.racer, &r.who, r.tape.time()))
    }

    /// Get ready for a run, and return who else is on the road.
    pub fn arm(&mut self, t: &Track, class: usize) -> Vec<(usize, Build, u32)> {
        // The road has moved since that was driven
        if self.best(t.index, class).is_some_and(|x| !x.fits(t)) {
            self.mine.remove(&(t.index, class));
        }
        self.rivals = self.chosen(t.index, class).into_iter().filter_map(|w| Some((self.tape(&w, t.index, class)?, w))).filter(|r| r.0.fits(t)).take(SHADES).map(|(tape, who)| Rival { along: along(&tape, t), who, tape }).collect();
        self.snaps.clear();
        self.splits.clear();
        (self.was, self.gap, self.outcome, self.last) = default();
        self.rivals.iter().map(|r| (r.tape.racer, r.tape.build, colour(&r.who))).collect()
    }

    /// Judge the run just finished, and keep it if it is the best yet. `real` is false when the computer drove it.
    pub fn judge(&mut self, real: bool) {
        let Some(tape) = self.last.clone() else { return };
        let at = (tape.track, tape.class);
        let before = self.mine.get(&at).map(Tape::time);
        let had = before.map_or(0, |b| earned(at.0, at.1, b));
        let medals = earned(at.0, at.1, tape.time());
        let record = before.is_none_or(|b| tape.time() < b);
        self.outcome = Some(Outcome { laps: std::array::from_fn(|i| tape.lap(i)), before, record, medals, fresh: medals.saturating_sub(had) });
        if real && record {
            if let Some(p) = self.dir.as_ref().map(|d| d.join(stem(at.0, at.1) + ".ukg")) {
                keep(&p, &tape.bytes());
            }
            self.mine.insert(at, tape);
        }
    }

    /// Take a copy of a ghost someone sent. Returns what to tell the player.
    fn adopt(&mut self, from: &Path) -> String {
        let Some(tape) = Tape::read(from) else { return "That is not an Ultra Kart ghost".into() };
        if !same_road(tape.track, tape.len) {
            return format!("{} has changed since that ghost was driven", TRACKS[tape.track].name);
        }
        let Some(dir) = self.dir.as_ref().map(|d| d.join("friends")) else { return "There is nowhere to save it".into() };
        let name = from.file_stem().unwrap_or_default().to_string_lossy().to_string();
        let to = (1..).map(|n| dir.join(if n > 1 { format!("{name}-{n}.ukg") } else { format!("{name}.ukg") })).find(|p| !p.exists());
        if !to.is_some_and(|p| keep(&p, &tape.bytes())) {
            return "That ghost could not be saved".into();
        }
        self.find_friends();
        format!("New ghost: {} {}", TRACKS[tape.track].name, book_name(tape.class))
    }
}
/// Written beside the old file first, so a crash cannot leave half a ghost.
fn keep(p: &Path, b: &[u8]) -> bool {
    let _ = p.parent().map(std::fs::create_dir_all);
    let tmp = p.with_extension("tmp");
    let done = std::fs::write(&tmp, b).and_then(|_| std::fs::rename(&tmp, p));
    if let Err(e) = &done {
        warn!("could not save {}: {e}", p.display());
    }
    done.is_ok()
}
pub fn title(p: &Pick) -> String {
    match p {
        Pick::Auto => "Automatic".into(),
        Pick::Mine => "Your best".into(),
        Pick::Medal(m) => MEDALS[*m].0.into(),
        Pick::Friend(n) => n.clone(),
        Pick::Nobody => "None".into(),
    }
}
pub fn colour(p: &Pick) -> u32 {
    match p {
        Pick::Medal(m) => MEDALS[*m].1,
        Pick::Friend(_) => 0xFF8FC4,
        _ => 0x7FD4FF,
    }
}

/// Follow a recording round the track.
fn along(tape: &Tape, t: &Track) -> Vec<f32> {
    let back = grid_slot(0).0;
    let (mut s, mut p, mut top) = (t.len - back, -back, -back);
    let mut old: Option<Vec3> = None;
    tape.snaps
        .iter()
        .map(|x| {
            let pos = x.pos();
            let next = if old.is_some_and(|o| o.distance(pos) > JUMP) {
                // Set down past whatever it fell into, further on than `locate` looks
                (0..60)
                    .map(|i| t.locate(pos, s + i as f32 * 12.))
                    .min_by(|a, b| t.point(a.0, a.1).distance(pos).total_cmp(&t.point(b.0, b.1).distance(pos)))
                    .unwrap()
                    .0
            } else {
                t.locate(pos, s).0
            };
            old = Some(pos);
            p += t.delta(s, next);
            s = next;
            top = p.max(top);
            top
        })
        .collect()
}

impl Rival {
    /// When it got as far as `p`.
    fn time_at(&self, p: f32) -> f32 {
        let i = self.along.partition_point(|x| *x < p);
        if i == 0 || i >= self.along.len() {
            return self.tape.time();
        }
        let (a, b) = (self.along[i - 1], self.along[i]);
        ((i as f32 - 1. + (p - a) / (b - a).max(1e-4)) / RATE).min(self.tape.time())
    }
    /// Put its kart where it was at `clock`.
    fn pose(&self, k: &mut Kart, t: &Track, clock: f32, dt: f32) {
        let v = &self.tape.snaps;
        let x = (clock.max(0.) * RATE).min(v.len() as f32 - 1.001);
        let (i, u) = (x as usize, x.fract());
        let (a, b) = (v[i], v[i + 1]);
        let (p, q) = (a.pos(), b.pos());
        let jumped = p.distance(q) > JUMP;
        // A smooth curve through the samples either side
        let near = |j: usize, end: Vec3| Some(v[j].pos()).filter(|x| x.distance(end) < JUMP);
        let before = near(i.saturating_sub(1), p).unwrap_or(p);
        let after = near((i + 2).min(v.len() - 1), q).unwrap_or(q);
        let pos = if jumped { p } else { CubicSegment::catmull(before, p, q, after, u) };
        let vel = if jumped { Vec3::ZERO } else { (q - p) * RATE };
        let flat = vel.with_y(0.);
        k.ev = default();
        k.yaw = (a.at[3] as f32 + if jumped { 0. } else { (b.at[3] - a.at[3]) as f32 * u }) / TURN;
        k.travel = if flat.length() > 3. { yaw_of(flat) } else { k.yaw };
        // Karts think in the speed of 150cc
        k.speed = flat.length() / k.rush * if flat.dot(heading(k.yaw)) < 0. { -1. } else { 1. };
        k.vy = vel.y / k.rush;
        k.slip = -wrap_angle(k.yaw - k.travel);
        k.steer = damp(k.steer, a.steer(), 14., dt);
        let was = k.grounded;
        k.grounded = a.is(GROUND);
        if k.grounded && !was {
            k.ev.land = 6.;
        }
        k.glide = a.is(GLIDE);
        k.drift_dir = if a.is(LEFT) { -1. } else if a.is(RIGHT) { 1. } else { 0. };
        k.boost_t = if a.is(BOOST) { 0.3 } else { 0. };
        for (t, on, full) in [(&mut k.spin_t, a.is(SPIN), 1.15), (&mut k.trick_spin, a.is(TRICK), 0.55)] {
            *t = if !on { 0. } else if *t <= 0. { full } else { (*t - dt * k.rush).max(0.02) };
        }
        k.input = Input { gas: 1., ..default() };
        k.progress = mix(self.along[i], self.along[i + 1], u);
        (k.s, k.lat) = t.locate(pos, k.progress);
        k.hover = t.hover(k.s);
        k.pos = pos;
        // Curves cut corners, so stay on top of the road
        if k.grounded && b.is(GROUND) && !jumped && let Some(g) = t.ground(k.s, k.lat).filter(|g| (g - pos.y).abs() < 0.8) {
            k.pos.y = g;
        }
        k.ghost_t = 9.;
    }
}
struct CubicSegment;
impl CubicSegment {
    fn catmull(a: Vec3, b: Vec3, c: Vec3, d: Vec3, u: f32) -> Vec3 {
        b + (c - a) * 0.5 * u + (a - b * 2.5 + c * 2. - d * 0.5) * u * u + ((b - c) * 1.5 + (d - a) * 0.5) * u * u * u
    }
}

/// Three boosts, and nothing else all race.
pub fn stock(k: &mut Kart) {
    k.item = Some(Item::TripleTurbo);
    k.item_n = Item::TripleTurbo.uses();
}

/// Record the player, time their laps to the thousandth, and move the ghosts.
#[allow(clippy::too_many_arguments)]
pub fn run(
    time: Res<Time>,
    mut race: ResMut<Race>,
    t: Res<Track>,
    set: Res<Settings>,
    kit: Res<Kit>,
    mut trial: ResMut<Trial>,
    mut mats: ResMut<Assets<ModelMaterial>>,
    mut me: Query<&mut Kart, (With<Player>, Without<Shade>)>,
    mut shades: Query<(&mut Kart, &Shade, &mut Visibility)>,
) {
    let dt = time.delta_secs().min(0.05);
    let Ok(mut k) = me.single_mut() else { return };
    if !trial.on || dt <= 0. {
        return;
    }
    let trial = &mut *trial;
    let now = race.clock;
    for (mut g, i, mut vis) in &mut shades {
        let Some(r) = trial.rivals.get(i.0) else { continue };
        r.pose(&mut g, &t, now, dt);
        put(&mut vis, if now < r.tape.time() { Visibility::Inherited } else { Visibility::Hidden });
        // Fades as it comes close, or nobody could see what they were doing
        let clear = smooth(1., 7., g.pos.distance(k.pos));
        let alpha = (mix(0.05, 0.42, clear) * 24.).round() / 24.;
        if let Some(h) = kit.shades.get(i.0)
            && mats.get(h).is_some_and(|m| (m.base.base_color.alpha() - alpha).abs() > 0.01)
            && let Some(mut m) = mats.get_mut(h)
        {
            m.base.base_color.set_alpha(alpha);
        }
    }
    let here = (now, k.pos, k.yaw, k.progress);
    let Some(was) = trial.was.replace(here) else { return };
    if now < 0. || trial.last.is_some() || trial.splits.len() >= LAPS {
        return;
    }
    let part = |at: f32| ((at - was.0) / (now - was.0).max(1e-6)).clamp(0., 1.);
    // Laps end between two frames, and a faster screen should not make for a faster time
    while trial.splits.len() < LAPS && k.progress >= (trial.splits.len() + 1) as f32 * t.len {
        let line = (trial.splits.len() + 1) as f32 * t.len;
        let u = ((line - was.3) / (k.progress - was.3).max(1e-6)).clamp(0., 1.);
        let at = mix(was.0, now, u);
        race.me[0].last_lap = at - trial.splits.last().unwrap_or(&0.);
        trial.splits.push(at);
    }
    let end = trial.splits.get(LAPS - 1).copied();
    if end.is_some() {
        k.finish = end;
    }
    let steer = ((k.steer.clamp(-1., 1.) * 7.).round() + 8.) as u16;
    let flags = [
        (k.glide, GLIDE),
        (k.grounded, GROUND),
        (k.boosting(), BOOST),
        (k.spin_t > 0., SPIN),
        (k.trick_spin > 0., TRICK),
        (k.drift_dir < 0., LEFT),
        (k.drift_dir > 0., RIGHT),
    ];
    let state = steer << 8 | flags.iter().filter(|f| f.0).map(|f| f.1).sum::<u16>();
    while trial.snaps.len() < LONGEST {
        let at = trial.snaps.len() as f32 / RATE;
        // One past the line, to have somewhere to go on to
        if at > now && end.is_none() || end.is_some_and(|e| at > e + 1. / RATE) {
            break;
        }
        let u = part(at);
        let pos = if was.1.distance(k.pos) > JUMP { if u < 1. { was.1 } else { k.pos } } else { was.1.lerp(k.pos, u) };
        let p = (pos * FINE).round();
        trial.snaps.push(Snap { at: [p.x as i32, p.y as i32, p.z as i32, (mix(was.2, k.yaw, u) * TURN).round() as i32], state });
    }
    trial.gap = trial.rivals.first().filter(|_| now > 1. && k.progress > 5.).map(|r| end.map_or_else(|| now - r.time_at(k.progress), |e| e - r.tape.time()));
    if let Some(e) = end.filter(|_| trial.snaps.len() < LONGEST) {
        // Judged by the clock everyone sees
        let laps = std::array::from_fn(|i| (trial.splits[i] * 1000.).round() as u32);
        debug_assert!(e > 0.);
        trial.last = Some(Tape { track: t.index, class: set.book(), racer: k.racer, build: k.build, laps, len: t.len, snaps: std::mem::take(&mut trial.snaps) });
    }
}

/// Ghosts can be dropped on the window.
pub fn dropped(mut ev: MessageReader<FileDragAndDrop>, mut trial: ResMut<Trial>, mut dev: ResMut<Device>) {
    for e in ev.read() {
        if let FileDragAndDrop::DroppedFile { path_buf, .. } = e {
            dev.toast = Some((trial.adopt(path_buf), 4.));
        }
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    fn medal_tape(track: usize, class: usize, medal: usize) -> Option<Tape> {
        Trial::default().tape(&Pick::Medal(medal), track, class)
    }

    #[test]
    fn every_medal_has_a_ghost_that_drives_its_track() {
        assert_eq!(medals().len(), TRACKS.len() * CLASS.len() * 3, "run tune::record_medals");
        let bad: Vec<String> = par(TRACKS.len(), |i| {
            let t = Track::new(i);
            let mut bad = vec![];
            for class in 0..CLASS.len() {
                let g: Vec<f32> = (0..3).map(|m| goal(i, class, m).unwrap()).collect();
                if !(g[0] > g[1] * 1.01 && g[1] > g[2] * 1.01 && g[0] < g[2] * 1.12) {
                    bad.push(format!("{} {class}: medals at {g:?}", t.def().name));
                }
                for m in 0..3 {
                    let tape = medal_tape(i, class, m).unwrap();
                    if !tape.whole(&t) {
                        bad.push(format!("{} {class} {m}: went {:.3} laps", t.def().name, along(&tape, &t).last().unwrap() / t.len));
                    }
                }
            }
            bad
        })
        .into_iter()
        .flatten()
        .collect();
        assert!(bad.is_empty(), "the tracks or karts have changed, so run tune::record_medals:\n{}", bad.join("\n"));
    }

    #[test]
    fn ghosts_survive_saving_and_nonsense_is_turned_away() {
        let t = medal_tape(0, 2, 2).unwrap();
        let b = t.bytes();
        assert_eq!(Tape::parse(&b).as_ref(), Some(&t));
        assert!(Tape::parse(&[]).is_none() && Tape::parse(b"UKG1").is_none());
        for n in (0..b.len()).step_by(97) {
            assert!(Tape::parse(&b[..n]).is_none(), "cut short at {n}");
        }
        // Damaged, but with a checksum to match, as someone up to no good would send
        let mut r = Rng::new(9);
        for _ in 0..3000 {
            let mut x = b[..b.len() - 4].to_vec();
            for _ in 0..1 + r.index(4) {
                let i = if r.f() < 0.5 { r.index(60) } else { r.index(x.len()) };
                x[i] = r.u32() as u8;
            }
            let h = sum(&x);
            x.extend(h.to_le_bytes());
            if let Some(t) = Tape::parse(&x) {
                assert!(t.track < TRACKS.len() && t.racer < CAST && t.snaps.len() >= 2 && t.time().is_finite());
            }
        }
    }

    #[test]
    fn bests_are_saved_and_friends_ghosts_can_be_added() {
        let dir = std::env::temp_dir().join(format!("ultra-kart-ghosts-{}", std::process::id()));
        let mut t = Trial::load(Some(dir.clone()));
        t.last = medal_tape(27, 1, 0);
        t.judge(true);
        // The computer's runs are not kept
        t.last = medal_tape(27, 1, 2);
        t.judge(false);
        let mut t = Trial::load(Some(dir.clone()));
        assert_eq!(t.best(27, 1), medal_tape(27, 1, 0).as_ref());
        assert_eq!((t.medals(27, 1), t.haul()), (1, (1, 0)));
        // One named by the game goes by its driver, and one with a name by that
        let mine = dir.join(stem(27, 1) + ".ukg");
        let named = dir.join("Sam.ukg");
        std::fs::write(&named, medal_tape(27, 1, 2).unwrap().bytes()).unwrap();
        for p in [&mine, &mine, &named] {
            assert!(t.adopt(p).starts_with("New ghost"));
        }
        // Runs from before a track was rebuilt earn nothing and are turned away
        let old = Tape { len: 900., ..medal_tape(27, 1, 2).unwrap() };
        std::fs::write(&named, old.bytes()).unwrap();
        assert!(t.adopt(&named).contains("has changed"));
        let past = dir.join("past");
        assert!(keep(&past.join(stem(27, 1) + ".ukg"), &old.bytes()) && keep(&past.join("friends/Old.ukg"), &old.bytes()));
        let p = Trial::load(Some(past));
        assert!(p.best(27, 1).is_none() && p.haul() == (0, 0) && p.friends.is_empty());
        std::fs::write(&named, b"not a ghost at all").unwrap();
        assert!(t.adopt(&named).starts_with("That is not"));
        let mut names: Vec<_> = t.friends.iter().map(|f| f.0.clone()).collect();
        names.sort();
        let who = RACERS[t.best(27, 1).unwrap().racer].name;
        let mut want = vec![who.to_string(), format!("{who} 2"), "Sam".into()];
        want.sort();
        assert_eq!(names, want);
        t.pick = Pick::Friend("Sam".into());
        assert_eq!(t.chosen(27, 1), [Pick::Friend("Sam".into())]);
        std::fs::remove_dir_all(&dir).unwrap();
    }

    #[test]
    fn times_do_not_depend_on_the_frame_rate() {
        // A line crossed part way through a frame is timed to within a hair at any rate
        let tape = medal_tape(0, 2, 2).unwrap();
        let t = Track::new(0);
        let r = Rival { who: Pick::Mine, along: along(&tape, &t), tape };
        for lap in 1..=2 {
            let at = r.time_at(lap as f32 * t.len);
            assert!((at - r.tape.laps[lap - 1] as f32 / 1000.).abs() < 0.05, "lap {lap} at {at}, not {:?}", r.tape.laps);
        }
    }

    #[test]
    fn a_better_run_is_kept_and_the_next_medal_comes_up() {
        let mut t = Trial::default();
        let run = |t: &mut Trial, m: usize| {
            t.last = medal_tape(3, 2, m);
            t.judge(false);
            let o = t.outcome.take().unwrap();
            let tape = t.last.take().unwrap();
            if o.record {
                t.mine.insert((3, 2), tape);
            }
            (o.record, o.medals, o.fresh)
        };
        assert_eq!(t.next_medal(3, 2), Some(0));
        assert_eq!(run(&mut t, 1), (true, 2, 2));
        assert_eq!(t.next_medal(3, 2), Some(2));
        assert_eq!(run(&mut t, 0), (false, 1, 0));
        assert_eq!(t.chosen(3, 2), [Pick::Mine, Pick::Medal(2)]);
        assert_eq!(run(&mut t, 2), (true, 3, 1));
        assert_eq!(t.next_medal(3, 2), None);
        // Something picked elsewhere falls back to the usual
        t.pick = Pick::Friend("nobody".into());
        assert_eq!(t.chosen(3, 2).len(), 1);
    }
}
