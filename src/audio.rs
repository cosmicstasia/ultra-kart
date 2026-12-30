//! Music, tunes and engines are synthesised at startup. Knocks, splashes, crowds and weather are
//! public domain recordings, prepared by `art/sounds.py`.
use crate::{kart::*, manner::*, race::*, tracks::{ARENAS, TRACKS}, util::*};
use bevy::{audio::Volume, prelude::*};
use std::{
    f32::consts::TAU,
    sync::{Arc, Mutex},
};

const SR: f32 = 44100.;

#[derive(Clone, Copy, PartialEq, Eq, Debug)]
pub enum Sfx {
    Beep,
    Go,
    Boost,
    Hop,
    Tier,
    Bump,
    Hit,
    Boom,
    Pickup,
    Ready,
    Shoot,
    Splat,
    Shield,
    Clink,
    Pulse,
    Overdrive,
    Trick,
    Lap,
    Win,
    Lose,
    Fall,
    Move,
    Select,
    Phantom,
    Wind,
    Swarm,
    Warn,
    Slam,
    Steam,
    Zap,
    Boing,
    Crash,
    Splash,
    Rocket,
    Cheer,
    Coin,
    Strike,
    Bass,
    Dive,
    Pop,
    /// A racer, by number, making themselves heard.
    Say(usize, Say),
}
const ALL: [Sfx; 40] = {
    use Sfx::*;
    [
        Beep, Go, Boost, Hop, Tier, Bump, Hit, Boom, Pickup, Ready, Shoot, Splat, Shield, Clink, Pulse, Overdrive, Trick, Lap,
        Win, Lose, Fall, Move, Select, Phantom, Wind, Swarm, Warn, Slam, Steam, Zap, Boing, Crash,
        Splash, Rocket, Cheer, Coin, Strike, Bass, Dive, Pop,
    ]
};

macro_rules! sounds {
    ($($n:literal)*) => {{
        const S: &[&[u8]] = &[$(include_bytes!(concat!("../assets/sounds/", $n, ".ogg"))),*];
        S
    }};
}
/// Recordings to choose from, for sounds that have any.
fn recorded(s: Sfx) -> &'static [&'static [u8]] {
    match s {
        Sfx::Boom => sounds!("boom0" "boom1"),
        Sfx::Bump => sounds!("bump0" "bump1" "bump2"),
        Sfx::Crash => sounds!("crash0" "crash1"),
        Sfx::Splat => sounds!("splat0" "splat1" "splat2"),
        Sfx::Splash => sounds!("splash0" "splash1" "splash2"),
        Sfx::Slam => sounds!("slam0" "slam1"),
        Sfx::Steam => sounds!("steam0" "steam1"),
        Sfx::Zap => sounds!("zap0"),
        Sfx::Rocket => sounds!("rocket0" "rocket1" "rocket2" "rocket3"),
        Sfx::Cheer => sounds!("cheer0"),
        _ => &[],
    }
}
/// What a place sounds like, under everything else.
#[derive(Clone, Copy, PartialEq, Debug)]
pub enum Air {
    Waves,
    Birds,
    Crickets,
    Wind,
    Rain,
    Stream,
    Bubbles,
    Lava,
    Works,
    Hum,
}
const AIRS: &[&[u8]] = sounds!("waves" "birds" "crickets" "wind" "rain" "stream" "bubbles" "lava" "works" "hum");
const CROWD: &[u8] = include_bytes!("../assets/sounds/crowd.ogg");

#[derive(Resource, Default)]
pub struct SfxQueue(Vec<(Sfx, f32, f32)>);
impl SfxQueue {
    pub fn play(&mut self, s: Sfx, v: f32) {
        self.pitched(s, v, 1.);
    }
    pub fn pitched(&mut self, s: Sfx, v: f32, pitch: f32) {
        if v < 0.02 {
            return;
        }
        // Merge duplicates in a frame rather than stacking them
        match self.0.iter_mut().find(|q| q.0 == s) {
            Some(q) => q.1 = q.1.max(v),
            None => self.0.push((s, v, pitch)),
        }
    }
}
/// Where the players are, since each hears what happens near them.
pub struct Ears(Vec<Vec3>);
impl Ears {
    pub fn new(at: impl Iterator<Item = Vec3>) -> Self {
        Self(at.collect())
    }
    /// Distance to the closest player.
    pub fn near(&self, p: Vec3) -> f32 {
        self.0.iter().map(|e| e.distance(p)).fold(1e9, f32::min)
    }
    pub fn volume(&self, p: Vec3) -> f32 {
        (1. - self.near(p) / 55.).clamp(0., 1.).powi(2)
    }
}

fn wav(left: &[f32], right: Option<&[f32]>) -> AudioSource {
    let ch = if right.is_some() { 2u16 } else { 1 };
    let bytes = left.len() as u32 * 2 * ch as u32;
    let mut b = Vec::with_capacity(44 + bytes as usize);
    b.extend(b"RIFF");
    b.extend((36 + bytes).to_le_bytes());
    b.extend(b"WAVEfmt ");
    b.extend(16u32.to_le_bytes());
    b.extend(1u16.to_le_bytes());
    b.extend(ch.to_le_bytes());
    b.extend((SR as u32).to_le_bytes());
    b.extend((SR as u32 * 2 * ch as u32).to_le_bytes());
    b.extend((2 * ch).to_le_bytes());
    b.extend(16u16.to_le_bytes());
    b.extend(b"data");
    b.extend(bytes.to_le_bytes());
    let q = |v: f32| ((v.tanh() * 32000.) as i16).to_le_bytes();
    for i in 0..left.len() {
        b.extend(q(left[i]));
        if let Some(r) = right {
            b.extend(q(r[i]));
        }
    }
    AudioSource { bytes: b.into() }
}

fn tone(len: f32, mut f: impl FnMut(f32, &mut Rng) -> f32) -> Vec<f32> {
    let mut r = Rng::new(9);
    let n = (len * SR) as usize;
    (0..n)
        .map(|i| {
            let fade = ((n - i) as f32 / 300.).min(1.) * (i as f32 / 40.).min(1.);
            f(i as f32 / SR, &mut r) * fade
        })
        .collect()
}
fn sin(p: f32) -> f32 {
    (p * TAU).sin()
}
fn saw(p: f32) -> f32 {
    2. * (p - p.floor()) - 1.
}
fn sq(p: f32) -> f32 {
    if p - p.floor() < 0.5 { 1. } else { -1. }
}
fn note(n: f32) -> f32 {
    440. * ((n - 69.) / 12.).exp2()
}
/// Notes played one after another.
fn jingle(notes: &[f32], step: f32, tail: f32) -> Vec<f32> {
    tone(notes.len() as f32 * step + tail, |t, _| {
        notes
            .iter()
            .enumerate()
            .map(|(i, n)| {
                let u = t - i as f32 * step;
                if u < 0. { 0. } else { (soft_sq(u * note(*n), note(*n) / SR) * 0.10 + sin(u * note(*n)) * 0.22 + sin(u * note(*n + 12.)) * 0.08) * (-u * 6.).exp() }
            })
            .sum()
    })
}

fn synth(s: Sfx) -> Vec<f32> {
    let mut lp = 0.;
    let mut ph = 0.;
    match s {
        Sfx::Say(r, say) => speak(r, say, SR),
        Sfx::Beep => tone(0.25, |t, _| (sq(t * 440.) * 0.18 + sin(t * 440.) * 0.3) * (-t * 7.).exp()),
        Sfx::Go => tone(0.8, |t, _| (sq(t * 880.) * 0.14 + sin(t * 880.) * 0.3 + sin(t * 1318.5) * 0.18) * (-t * 3.5).exp()),
        Sfx::Boost => tone(0.7, |t, r| {
            let c = 0.05 + 0.45 * (-t * 4.).exp();
            lp += (r.range(-1., 1.) - lp) * c;
            ph += (90. + 260. * (-t * 5.).exp()) / SR;
            (lp * 0.8 + saw(ph) * 0.16) * (-t * 4.).exp()
        }),
        Sfx::Hop => tone(0.13, |t, _| sin(t * (240. + 1500. * t)) * 0.4 * (-t * 14.).exp()),
        Sfx::Tier => tone(0.22, |t, _| (sin(t * 1320.) + sin(t * 1980.) * 0.6) * 0.2 * (-t * 14.).exp()),
        Sfx::Hit => tone(0.8, |t, r| {
            ph += (700. - 620. * t + 90. * sin(t * 18.)) / SR;
            sq(ph) * 0.16 * (-t * 3.).exp() + r.range(-1., 1.) * 0.35 * (-t * 16.).exp()
        }),
        Sfx::Pickup => tone(1.25, |t, _| {
            let k = (t * 15.).floor();
            let n = [72., 76., 79., 84., 81., 77.][k as usize % 6];
            (soft_sq(t * note(n), note(n) / SR) * 0.13 + sin(t * note(n)) * 0.12) * (-(t * 15.).fract() * 2.5).exp()
        }),
        Sfx::Ready => jingle(&[79., 84., 91.], 0.06, 0.3),
        Sfx::Shoot => tone(0.4, |t, r| {
            ph += (1500. * (-t * 9.).exp() + 160.) / SR;
            saw(ph) * 0.24 * (-t * 7.).exp() + r.range(-1., 1.) * 0.12 * (-t * 25.).exp()
        }),
        Sfx::Shield => tone(0.7, |t, _| (sin(t * (520. + 320. * t)) + sin(t * (780. + 480. * t)) * 0.6) * 0.22 * (-t * 4.).exp()),
        Sfx::Clink => tone(0.4, |t, _| (sin(t * 2093.) + sin(t * 3217.) * 0.6 + sin(t * 4470.) * 0.3) * 0.2 * (-t * 13.).exp()),
        Sfx::Pulse => tone(1.1, |t, _| {
            ph += (1100. * (-t * 3.5).exp() + 45.) / SR;
            (sin(ph) * 0.5 + sq(ph * 0.5) * 0.16) * (0.6 + 0.4 * sin(t * 24.)) * (-t * 2.4).exp()
        }),
        Sfx::Overdrive => jingle(&[64., 68., 71., 76., 80., 83., 88.], 0.055, 0.5),
        Sfx::Trick => jingle(&[84., 88., 95.], 0.045, 0.25),
        Sfx::Lap => jingle(&[76., 76., 83.], 0.1, 0.4),
        Sfx::Win => jingle(&[72., 76., 79., 84., 79., 84., 88.], 0.13, 0.9),
        Sfx::Lose => jingle(&[67., 66., 65., 60.], 0.2, 0.8),
        Sfx::Fall => tone(0.9, |t, _| {
            ph += (900. * (-t * 2.4).exp() + 80.) / SR;
            sin(ph) * 0.35 * (1. - t / 0.9)
        }),
        Sfx::Move => tone(0.07, |t, _| sin(t * 900.) * 0.25 * (-t * 40.).exp()),
        Sfx::Select => jingle(&[79., 86.], 0.06, 0.2),
        Sfx::Phantom => tone(1.1, |t, _| {
            let wob = 1. + 0.05 * sin(t * 6.);
            (sin(t * 330. * wob) + sin(t * 392. * wob) * 0.7 + sin(t * 495. * wob) * 0.5) * 0.32 * (t * 5.).min(1.) * (-t * 2.2).exp()
        }),
        Sfx::Wind => tone(1.2, |t, r| {
            lp += (r.range(-1., 1.) - lp) * (0.05 + 0.05 * sin(t * 3.));
            lp * 1.7 * (t * 4.).min(1.) * (-t * 1.6).exp()
        }),
        Sfx::Swarm => tone(0.9, |t, _| {
            let f = 420. + 90. * sin(t * 13.) + 160. * t;
            ph += f / SR;
            (saw(ph) * 0.5 + saw(ph * 1.5) * 0.3) * 0.5 * (0.6 + 0.4 * sin(t * 31.)) * (-t * 2.6).exp()
        }),
        Sfx::Boing => tone(0.45, |t, _| sin(t * (190. + 70. * sin(t * 9.) + 330. * t)) * 0.45 * (-t * 7.).exp()),
        // A bent, double-reed blast with a short sub-bass kick.
        Sfx::Bass => tone(0.7, |t, r| {
            ph += (164. + 34. * (-t * 16.).exp() - 26. * t + 2. * sin(t * 12.)) / SR;
            let reed = (sin(ph) + 0.6 * sin(1.51 * ph) + 0.34 * sin(3. * ph)).tanh();
            let air = r.range(-1., 1.) * (-t * 22.).exp();
            (reed + 0.35 * sin(ph * 0.5) + 0.27 * air) * 0.51 * (t * 110.).min(1.) * (-t * 4.).exp()
        }),
        Sfx::Dive => tone(1.15, |t, _| {
            ph += (1140. - t * 660.) / SR;
            let pulse = (t * (3. + 2. * t)).fract();
            (sin(ph) + 0.28 * sin(2. * ph)) * 0.23 * smooth(0., 0.06, pulse) * smooth(0.7, 0.3, pulse)
        }),
        // Taut rubber letting go: a crack, then a puff of air
        Sfx::Pop => tone(0.3, |t, r| {
            let crack = r.range(-1., 1.) * (-t * 160.).exp() + sin(t * (900. - 2600. * t)) * (-t * 70.).exp();
            let puff = r.range(-1., 1.) * (-t * 26.).exp() * 0.22;
            (crack * 1.1 + puff).tanh() * 0.8
        }),
        Sfx::Warn => tone(0.34, |t, _| (sq(t * 990.) * 0.12 + sin(t * 990.) * 0.25) * if (t * 9.).fract() < 0.55 { 1. } else { 0. }),
        // Two coins struck together, the second a little after
        Sfx::Coin => tone(0.42, |t, _| {
            let ping = |t: f32, f: f32| if t < 0. { 0. } else { (sin(t * f) + sin(t * f * 2.41) * 0.45 * (-t * 14.).exp() + sin(t * f * 3.93) * 0.2 * (-t * 30.).exp()) * (-t * 11.).exp() };
            (ping(t, 1865.) * 0.6 + ping(t - 0.045, 2489.)) * 0.17
        }),
        // A thump and a bright run up: got them
        Sfx::Strike => {
            let run = jingle(&[76., 83., 88., 95.], 0.05, 0.35);
            let mut i = 0;
            tone(0.55, |t, _| {
                let x = run.get(i).copied().unwrap_or(0.);
                i += 1;
                x + sin(t * (70. + 160. * (-t * 30.).exp())) * 0.5 * (-t * 16.).exp()
            })
        }
        // The rest are recordings
        _ => vec![],
    }
}

fn engine() -> Vec<f32> {
    // Whole number of cycles, so the loop is seamless
    let f = 80.;
    let n = (SR / f * 40.).round() as usize;
    let mut r = Rng::new(3);
    let jitter: Vec<f32> = (0..80).map(|_| r.range(0.8, 1.1)).collect();
    let mut lp = 0.;
    let mut out = vec![0.; n];
    for pass in 0..2 {
        for (i, o) in out.iter_mut().enumerate() {
            let p = i as f32 / n as f32 * 40.;
            let fire = (p * 2.).fract();
            let k = jitter[(p * 2.) as usize % 80];
            let x = (1. - fire).powi(3) * k * 1.5 - 0.5 + 0.35 * saw(p) + 0.2 * sin(p * 0.5);
            lp += (x - lp) * 0.13;
            if pass == 1 {
                *o = lp * 0.55;
            }
        }
    }
    out
}
/// Air rushing past in flight: soft noise that swells and falls.
fn rush() -> Vec<f32> {
    let n = SR as usize * 2;
    let mut r = Rng::new(9);
    let (mut a, mut b, mut c) = (0., 0., 0.);
    let raw: Vec<f32> = (0..n + 4000)
        .map(|i| {
            let x = r.range(-1., 1.);
            let gust = 0.5 + 0.5 * sin(i as f32 / n as f32 * 3.);
            a += (x - a) * (0.05 + 0.06 * gust);
            b += (a - b) * 0.3;
            c += (b - c) * 0.006;
            (b - c) * (1.5 + 0.6 * gust)
        })
        .collect();
    (0..n).map(|i| if i < 4000 { mix(raw[n + i], raw[i], i as f32 / 4000.) } else { raw[i] }).collect()
}

fn skid() -> Vec<f32> {
    let n = SR as usize;
    let mut r = Rng::new(4);
    let (mut a, mut b) = (0., 0.);
    let raw: Vec<f32> = (0..n + 4000)
        .map(|i| {
            let x = r.range(-1., 1.);
            a += (x - a) * 0.24;
            b += (a - b) * 0.07;
            let t = i as f32 / SR;
            (a - b) * 0.6 + sin(t * 760. + 0.3 * sin(t * 9.)) * 0.05
        })
        .collect();
    // Cross-fade the end into the start
    (0..n).map(|i| if i < 4000 { mix(raw[n + i], raw[i], i as f32 / 4000.) } else { raw[i] }).collect()
}

/// The voice that carries the melody.
#[derive(Clone, Copy, PartialEq)]
pub enum Lead {
    Pulse,
    Twang,
    Saws,
    Bells,
    Flute,
    Organ,
    MusicBox,
    Koto,
    Brass,
    Chip,
}
/// Extra percussion.
#[derive(Clone, Copy, PartialEq)]
pub enum Perc {
    None,
    Sleigh,
    Hands,
    Clank,
    Shaker,
    Wood,
}
/// How the drummer plays.
#[derive(Clone, Copy, PartialEq)]
pub enum Drums {
    /// Snare on two and four.
    Pop,
    /// One heavy snare a bar.
    Half,
    /// Ghost notes between the beats.
    Break,
    /// Brushes that never stop.
    Train,
    /// A rim on the clave, and no snare.
    Clave,
    /// Rolls and accents.
    March,
    /// Claps.
    Clap,
}
/// Who fills in the chords.
#[derive(Clone, Copy, PartialEq)]
pub enum Comp {
    Arp,
    Strum,
    Stab,
    /// Short chords between the beats.
    Skank,
    /// Plucked strings, one note at a time.
    Pluck,
    /// Strings that shiver.
    Bows,
}
#[derive(Clone, Copy, PartialEq)]
pub enum Bassist {
    Synth,
    Sub,
    Slap,
    Upright,
}
/// Notes of the scale, in semitones.
pub type Mode = &'static [f32];
pub const MAJOR: Mode = &[0., 2., 4., 5., 7., 9., 11.];
pub const MINOR: Mode = &[0., 2., 3., 5., 7., 8., 10.];
pub const DORIAN: Mode = &[0., 2., 3., 5., 7., 9., 10.];
pub const MIXO: Mode = &[0., 2., 4., 5., 7., 9., 10.];
pub const LYDIAN: Mode = &[0., 2., 4., 6., 7., 9., 11.];
/// With the raised seventh of ghost trains and organs.
pub const HARMONIC: Mode = &[0., 2., 3., 5., 7., 8., 11.];
pub const DUNES: Mode = &[0., 1., 4., 5., 7., 8., 10.];
pub const SAKURA: Mode = &[0., 2., 3., 7., 8.];
pub const BLUES: Mode = &[0., 3., 5., 6., 7., 10.];
pub const PENTA: Mode = &[0., 2., 4., 7., 9.];

/// One track's music: its key, tempo and chords, who plays, and the tune itself.
#[derive(Clone, Copy)]
pub struct Tune {
    pub bpm: f32,
    pub root: f32,
    pub minor: bool,
    pub mode: Mode,
    /// Semitones above the root, one for each bar.
    pub chords: [f32; 8],
    /// Two bars that people should come away humming: which of the 32 steps, and which note of the scale.
    pub hook: &'static [(u8, i8)],
    pub seed: u32,
    /// Which of the sixteen steps of a bar are played.
    pub kick: &'static [usize],
    pub bass: &'static [usize],
    /// Chords filled in from the very start.
    pub busy: bool,
    /// How late the notes between the beats come, as a share of a step.
    pub swing: f32,
    pub lead: Lead,
    /// Who takes the solo.
    pub solo: Lead,
    pub perc: Perc,
    pub beat: Drums,
    pub comp: Comp,
    pub low: Bassist,
}
pub const BASE_TUNE: Tune = Tune {
    bpm: 146.,
    root: 60.,
    minor: false,
    mode: MAJOR,
    chords: [0., 7., 9., 5., 0., 7., 5., 7.],
    hook: &[(0, 4), (4, 7), (8, 6), (12, 4), (16, 5), (22, 4), (24, 2)],
    seed: 21,
    kick: &[0, 7, 8],
    bass: &[0, 2, 4, 6, 8, 10, 12, 14],
    busy: false,
    swing: 0.,
    lead: Lead::Pulse,
    solo: Lead::Saws,
    perc: Perc::None,
    beat: Drums::Pop,
    comp: Comp::Arp,
    low: Bassist::Synth,
};
/// The song of the game itself, played in the menus and at prize-givings.
pub const THEME: Tune = Tune {
    bpm: 158.,
    root: 62.,
    chords: [0., 5., 9., 7., 0., 5., 2., 7.],
    hook: &[(0, 4), (3, 4), (6, 5), (8, 7), (14, 6), (16, 7), (19, 5), (22, 4), (24, 2), (28, 3), (30, 4)],
    seed: 311,
    kick: &[0, 6, 8, 11],
    bass: &[0, 3, 6, 8, 11, 14],
    busy: true,
    lead: Lead::Brass,
    solo: Lead::Chip,
    perc: Perc::Shaker,
    comp: Comp::Strum,
    low: Bassist::Slap,
    ..BASE_TUNE
};
pub const FOUR: &[usize] = &[0, 4, 8, 12];
pub const OFFBEAT: &[usize] = &[1, 2, 3, 5, 6, 7, 9, 10, 11, 13, 14, 15];

/// Takes the corner off a jump in a wave, so high notes do not buzz. `d` is cycles per sample.
fn blep(p: f32, d: f32) -> f32 {
    let p = p - p.floor();
    if p < d {
        let t = p / d;
        t + t - t * t - 1.
    } else if p > 1. - d {
        let t = (p - 1.) / d;
        t * t + t + t + 1.
    } else {
        0.
    }
}
fn soft_saw(p: f32, d: f32) -> f32 {
    saw(p) - blep(p, d)
}
fn soft_sq(p: f32, d: f32) -> f32 {
    sq(p) + blep(p, d) - blep(p + 0.5, d)
}

/// A small room, run round the loop so its tail carries over the join.
fn room(send: &[f32], l: &mut [f32], r: &mut [f32]) {
    let n = send.len();
    for (out, wide) in [(l, 0usize), (r, 23)] {
        let mut combs = [1557, 1617, 1491, 1422, 1277, 1356].map(|k| (vec![0f32; k + wide], 0usize, 0f32));
        let mut passes = [556, 441, 341].map(|k| (vec![0f32; k + wide], 0usize));
        let lead_in = (SR as usize * 2).min(n);
        for i in 0..lead_in + n {
            let k = (n - lead_in + i) % n;
            let x = send[k] * 0.09;
            let mut y = 0.;
            for (b, at, dull) in &mut combs {
                let v = b[*at];
                *dull += (v - *dull) * 0.62;
                b[*at] = x + *dull * 0.83;
                *at = if *at + 1 == b.len() { 0 } else { *at + 1 };
                y += v;
            }
            for (b, at) in &mut passes {
                let v = b[*at];
                b[*at] = y + v * 0.5;
                y = v - y * 0.5;
                *at = if *at + 1 == b.len() { 0 } else { *at + 1 };
            }
            if i >= lead_in {
                out[k] += y;
            }
        }
    }
}

/// Loudness as people hear it, in LUFS: a lift for the highs and a cut for the lows, then the average power.
fn loudness(l: &[f32], r: &[f32]) -> f32 {
    let power = |x: &[f32]| {
        let (mut a, mut b) = ([0f64; 4], [0f64; 4]);
        let run = |s: &mut [f64; 4], x: f64, k: [f64; 5]| {
            let y = k[0] * x + k[1] * s[0] + k[2] * s[1] - k[3] * s[2] - k[4] * s[3];
            *s = [x, s[0], y, s[2]];
            y
        };
        x.iter()
            .map(|v| {
                let y = run(&mut a, *v as f64, [1.53512486, -2.69169619, 1.19839281, -1.69065929, 0.73248077]);
                run(&mut b, y, [1., -2., 1., -1.99004745, 0.99007225]).powi(2)
            })
            .sum::<f64>()
            / x.len() as f64
    };
    (-0.691 + 10. * (power(l) + power(r)).max(1e-9).log10()) as f32
}
const LOUD: f32 = -15.;

/// Eight bars of melody, as semitones above the root for each step: a two-bar idea, an answer, the idea again
/// going somewhere new, and a close that comes to rest. Beats land on notes of the chord.
/// The idea is the `hook`, or made up on the spot without one.
fn phrase(rng: &mut Rng, hook: &[(u8, i8)], busy: f32, start: i32, scale: Mode, tones: &dyn Fn(usize) -> [f32; 3]) -> Vec<Option<f32>> {
    let n = scale.len() as i32;
    let top = n + n / 2 + 2;
    let mut deg = start;
    let idea: Vec<Option<i32>> = (0..32)
        .map(|i| {
            if !hook.is_empty() {
                return hook.iter().find(|h| h.0 as i32 == i).map(|h| h.1 as i32);
            }
            // Room to breathe at the end of the idea
            let odds = if i == 0 { 1. } else if i >= 28 { 0.08 } else if i % 4 == 0 { 0.7 } else if i % 2 == 0 { busy } else { busy * 0.16 };
            (rng.f() < odds).then(|| {
                if i > 0 {
                    // Mostly steps, now and then a leap that turns back
                    let step: i32 = [-1, -1, 1, 1, 1, -2, 2, 0][rng.index(8)];
                    deg = (deg + if deg > top - 3 { -step.abs() } else if deg < 2 { step.abs() } else { step }).clamp(0, top);
                }
                deg
            })
        })
        .collect();
    let close = [(0, 0), (6, 1), (8, -1), (12, 1), (16, 0)];
    let last = idea.iter().flatten().last().copied().unwrap_or(start);
    let shift = if rng.f() < 0.5 { -1 } else { 1 };
    (0..128usize)
        .map(|i| {
            let (part, at) = (i / 32, i % 32);
            let deg = match part {
                0 => idea[at],
                1 => idea[at].map(|d| d + shift),
                2 => idea[at].map(|d| if at < 16 { d } else { d + 2 }),
                _ => close.iter().find(|c| c.0 == at).map(|c| (last + 1 - at as i32 / 5).max(1) + c.1),
            }?
            .clamp(-2, top);
            let n = scale[deg.rem_euclid(n) as usize] + 12. * deg.div_euclid(n) as f32;
            let tones = tones(i / 16);
            if part == 3 && at == 16 {
                return Some(tones[0] + if tones[0] < 4. { 12. } else { 0. });
            }
            Some(if at % 8 == 0 {
                let all = [-12., 0., 12., 24.].into_iter().flat_map(|o| tones.map(|t| t + o));
                all.filter(|t| (-1. ..20.).contains(t)).min_by(|a, b| (a - n).abs().total_cmp(&(b - n).abs())).unwrap_or(n)
            } else {
                n
            })
        })
        .collect()
}

/// A small step sequencer.
pub fn compose(tune: &Tune) -> (Vec<f32>, Vec<f32>) {
    let Tune { bpm, chords, seed, mode, .. } = *tune;
    let step = 60. / bpm / 4.;
    let bars = 48usize;
    let sps = (step * SR) as usize;
    let n = sps * 16 * bars;
    let (mut l, mut r, mut send) = (vec![0f32; n], vec![0f32; n], vec![0f32; n]);
    let mut rng = Rng::new(seed);
    // `wet` is how much goes to the room
    let mut add = |at: usize, len: f32, pan: f32, vol: f32, wet: f32, f: &mut dyn FnMut(f32) -> f32| {
        let m = (len * SR) as usize;
        for i in 0..m {
            let k = (at + i) % n;
            let v = f(i as f32 / SR) * vol * ((m - i) as f32 / 200.).min(1.) * (i as f32 / 60.).min(1.);
            l[k] += v * (1. - pan).min(1.);
            r[k] += v * (1. + pan).min(1.);
            send[k] += v * wet;
        }
    };
    // Whichever third belongs to the key
    let third = |chord: f32| {
        let has = |iv: f32| mode.contains(&((chord + iv) % 12.));
        if has(4.) && !(has(3.) && tune.minor) { 4. } else if has(3.) || tune.minor { 3. } else { 4. }
    };
    let tones = |bar: usize| {
        let c = chords[bar % 8];
        [0., third(c), 7.].map(|t| (c + t).rem_euclid(12.))
    };
    let mid = mode.len() as i32 / 2 + 1;
    let ma = phrase(&mut rng, tune.hook, 0.42, mid, mode, &tones);
    let mb = phrase(&mut rng, &[], 0.45, mid + 3, mode, &tones);
    let mc = phrase(&mut rng, &[], 0.85, mid + 1, mode, &tones);
    let mut noise = Rng::new(77);
    // High tunes come down an octave rather than turn shrill
    let lift = if tune.root > 63. { 0. } else { 12. };
    for bar in 0..bars {
        // Tune, tune again with more going on, a quiet middle that builds, a solo, then the tune and the
        // middle at full tilt and a tone higher
        let section = bar / 8;
        let quiet = section == 2 && bar % 8 < 4;
        let root = tune.root + if section >= 4 { 2. } else { 0. };
        let turn = bar % 8 == 7;
        let chord = chords[bar % 8];
        let low = if chord > 7. { 12. } else { 0. };
        let third = third(chord);
        // Held notes and bass duck under the kick
        let kicks: Vec<f32> = tune.kick.iter().filter(|s| !quiet || **s == 0).map(|s| *s as f32 * step).collect();
        let duck = |t: f32| 1. - 0.5 * kicks.iter().filter(|k| t >= **k).map(|k| (-(t - k) * 11.).exp()).fold(0f32, f32::max);
        for s in 0..16 {
            let late = if s % 2 == 1 { tune.swing } else { 0. };
            let at = (bar * 16 + s) * sps + (late * sps as f32) as usize;
            let now = (s as f32 + late) * step;
            // Drums
            if tune.kick.contains(&s) && (!quiet || s == 0) {
                let mut ph = 0.;
                add(at, 0.24, 0., 0.62, 0., &mut |t| {
                    ph += (48. + 130. * (-t * 32.).exp()) / SR;
                    sin(ph) * (-t * 12.).exp() + 0.12 * sin(t * 1900.) * (-t * 260.).exp()
                });
            }
            // Snare, or whatever stands in for it
            let hit = match tune.beat {
                Drums::Pop | Drums::Clap => (s % 8 == 4) as i32 as f32,
                Drums::Half => (s == 8) as i32 as f32 * 1.2,
                Drums::Break => [0., 0., 0., 0., 1., 0., 0., 0.3, 0., 0.35, 0., 0., 1., 0., 0., 0.4][s],
                Drums::Train => [0.3, 0.12, 0.2, 0.12, 0.85, 0.12, 0.2, 0.2][s % 8],
                Drums::March => [0.6, 0., 0.25, 0.25, 0.9, 0., 0.3, 0., 0.6, 0.3, 0.3, 0.3, 0.9, 0., 0.45, 0.45][s],
                Drums::Clave => 0.,
            };
            if hit > 0. && !quiet {
                let mut lp = 0.;
                match tune.beat {
                    Drums::Clap => add(at, 0.22, 0.05, 0.42, 0.5, &mut |t| {
                        // A few hands, not quite together
                        let burst = [0., 0.011, 0.023].into_iter().filter(|d| t >= *d).map(|d| (-(t - d) * 90.).exp()).sum::<f32>() * 0.6 + (-t * 20.).exp() * 0.5;
                        lp += (noise.range(-1., 1.) - lp) * 0.45;
                        lp * burst
                    }),
                    _ => add(at, 0.24, 0., 0.3 * hit, 0.3, &mut |t| {
                        lp += (noise.range(-1., 1.) - lp) * if tune.beat == Drums::Train { 0.75 } else { 0.5 };
                        lp * (-t * if hit < 0.5 { 34. } else { 18. }).exp() + (sin(t * 190.) + sin(t * 287.) * 0.4) * 0.5 * (-t * 26.).exp()
                    }),
                }
            }
            if tune.beat == Drums::Clave && [0, 3, 6, 10, 12].contains(&((s + 8 * (bar % 2)) % 16)) && !quiet {
                add(at, 0.1, 0.2, 0.22, 0.45, &mut |t| (sin(t * 1720.) + sin(t * 2550.) * 0.5) * (-t * 75.).exp());
            }
            // Fills: toms down the kit, or a snare roll that swells into the last chorus
            if turn && s >= 10 {
                if section == 2 || section == 5 {
                    let mut lp = 0.;
                    add(at, 0.12, 0., 0.05 + 0.04 * (s - 9) as f32, 0.3, &mut |t| {
                        lp += (noise.range(-1., 1.) - lp) * 0.5;
                        (lp + sin(t * 200.) * 0.4) * (-t * 30.).exp()
                    });
                } else if s != 11 {
                    let f = 230. - 22. * (s - 10) as f32;
                    add(at, 0.28, -0.6 + 0.24 * (s - 10) as f32, 0.3, 0.3, &mut |t| sin(t * f * (1. + 0.12 * (-t * 30.).exp())) * (-t * 13.).exp());
                }
            }
            if s == 0 && bar % 8 == 0 {
                let (mut last, mut soft) = (0., 0.);
                add(at, 1.7, 0.2, 0.13, 0.4, &mut |t| {
                    let x = noise.range(-1., 1.);
                    soft += (x - last - soft) * 0.7;
                    last = x;
                    soft * (-t * 2.7).exp()
                });
            }
            if s % 2 == 0 || section > 0 && !quiet && tune.beat != Drums::Half {
                let open = s % 4 == 2;
                let hit = if open { 0.105 } else if s % 2 == 0 { 0.075 } else { 0.04 } * noise.range(0.85, 1.1);
                let (mut last, mut soft) = (0., 0.);
                add(at, if open { 0.12 } else { 0.06 }, 0.25, hit, 0.05, &mut |t| {
                    let x = noise.range(-1., 1.);
                    soft += (x - last - soft) * 0.75;
                    last = x;
                    soft * (-t * if open { 30. } else { 75. }).exp()
                });
            }
            match tune.perc {
                Perc::Sleigh if s % 2 == 0 => add(at, 0.12, -0.4, 0.04, 0.3, &mut |t| (sin(t * 5400.) + sin(t * 7130.) + sin(t * 8890.) * 0.6) * (-t * 34.).exp()),
                Perc::Hands if [0, 3, 6, 7, 10, 12, 13].contains(&s) => {
                    let f = if s % 3 == 0 { 210. } else { 320. };
                    add(at, 0.18, if s % 2 == 0 { -0.45 } else { 0.45 }, 0.2, 0.25, &mut |t| sin(t * f * (1. + 0.5 * (-t * 40.).exp())) * (-t * 22.).exp())
                }
                Perc::Clank if [2, 6, 7, 12].contains(&s) => {
                    let f = if s == 7 { 830. } else { 610. };
                    add(at, 0.25, 0.4, 0.06, 0.5, &mut |t| (sin(t * f) + sin(t * f * 2.76) * 0.7 + sin(t * f * 5.4) * 0.3) * (-t * 17.).exp())
                }
                Perc::Shaker => {
                    let v = if s % 4 == 2 { 0.08 } else { 0.04 };
                    add(at, 0.06, -0.35, v, 0.1, &mut |t| noise.range(-1., 1.) * (t * 90.).min(1.) * (-t * 48.).exp())
                }
                Perc::Wood if [0, 3, 6, 10, 12].contains(&s) => add(at, 0.09, -0.3, 0.13, 0.3, &mut |t| sin(t * if s == 0 { 760. } else { 1020. }) * (-t * 60.).exp()),
                _ => {}
            }
            // Bass
            if tune.bass.contains(&s) && (!quiet || s % 8 == 0) {
                let up = if s % 4 == 2 { 12. } else if s == 14 { 7. } else { 0. };
                let f = note(root - 24. + chord + up - low);
                let d = f / SR;
                let len = if quiet { step * 7. } else { step * if tune.low == Bassist::Upright { 2.6 } else { 1.7 } };
                let fade = if quiet { 1.6 } else { 4.5 };
                let mut lp = 0.;
                add(at, len, 0., 0.32, 0., &mut |t| {
                    let p = t * f;
                    let w = match tune.low {
                        Bassist::Synth => {
                            lp += (soft_saw(p, d) + 0.6 * soft_sq(p * 0.5, d) - lp) * (0.04 + 0.15 * (-t * 12.).exp());
                            lp + sin(p) * 0.35
                        }
                        Bassist::Sub => {
                            lp += (soft_sq(p, d) - lp) * 0.03;
                            sin(p) * 0.95 + lp * 0.5
                        }
                        Bassist::Slap => {
                            lp += (soft_saw(p, d) - lp) * (0.05 + 0.6 * (-t * 26.).exp());
                            lp * 1.1 + sin(p) * 0.35 + sin(t * 2300.) * 0.12 * (-t * 160.).exp()
                        }
                        Bassist::Upright => (sin(p) + sin(p * 2.) * 0.4 * (-t * 7.).exp() + sin(p * 3.) * 0.2 * (-t * 14.).exp()) * 0.95 + noise.range(-0.2, 0.2) * (-t * 110.).exp(),
                    };
                    w * (-t * fade).exp() * duck(now + t)
                });
            }
            // Chords, each band in its own way
            if section != 0 || tune.busy {
                let ivs = [0., third, 7., 12.];
                let up = root + lift + chord - low;
                match tune.comp {
                    Comp::Arp => {
                        let a = [0., third, 7., 12., 7., third, 12., 7.][s % 8];
                        let f = note(up + a);
                        let d = f / SR;
                        let mut lp = 0.;
                        add(at, step * 2.2, if s % 2 == 0 { -0.55 } else { 0.55 }, if s % 4 == 0 { 0.062 } else { 0.045 }, 0.5, &mut |t| {
                            lp += (soft_sq(t * f, d) * 0.7 + soft_saw(t * f * 1.005, d) - lp) * (0.16 + 0.4 * (-t * 25.).exp());
                            lp * (-t * 12.).exp()
                        });
                    }
                    Comp::Strum if [0, 3, 4, 6, 7, 10, 12, 14].contains(&s) => {
                        let down = s % 4 == 0;
                        for (k, iv) in ivs.into_iter().enumerate() {
                            let f = note(up - 12. + iv);
                            let d = f / SR;
                            let mut lp = 0.;
                            let late = if down { k } else { 3 - k } * 260;
                            add(at + late, step * if down { 2.4 } else { 1.3 }, 0.45 - 0.1 * k as f32, if down { 0.085 } else { 0.06 }, 0.35, &mut |t| {
                                lp += (soft_saw(t * f, d) + 0.4 * soft_sq(t * f * 1.003, d) - lp) * (0.12 + 0.5 * (-t * 30.).exp());
                                lp * (-t * 8.).exp()
                            });
                        }
                    }
                    Comp::Stab if [2, 5, 8, 11, 14].contains(&s) => {
                        for (k, iv) in ivs.into_iter().enumerate() {
                            let f = note(up + iv);
                            let d = f / SR;
                            let mut lp = 0.;
                            add(at, step * 1.5, -0.4 + 0.25 * k as f32, 0.05, 0.5, &mut |t| {
                                lp += (soft_saw(t * f, d) + soft_saw(t * f * 1.006, d) - lp) * (0.1 + 0.45 * (-t * 16.).exp());
                                lp * (t * 160.).min(1.) * (-t * 9.).exp()
                            });
                        }
                    }
                    Comp::Skank if s % 4 == 2 => {
                        for (k, iv) in ivs.into_iter().enumerate() {
                            let f = note(up + iv);
                            add(at, step * 1.1, 0.35 - 0.2 * k as f32, 0.055, 0.35, &mut |t| (sin(t * f) + sin(t * f * 2.) * 0.6 + sin(t * f * 3.) * 0.4) * (t * 200.).min(1.) * (-t * 11.).exp());
                        }
                    }
                    Comp::Pluck if s % 2 == 0 => {
                        let a = [0., 7., 12., third + 12., 7., 12., third, 7.][s / 2];
                        let f = note(up + a);
                        add(at, 0.32, if s % 4 == 0 { -0.5 } else { 0.5 }, 0.12, 0.6, &mut |t| (sin(t * f) + sin(t * f * 2.) * 0.5 * (-t * 12.).exp() + sin(t * f * 3.01) * 0.3 * (-t * 22.).exp()) * (-t * 11.).exp());
                    }
                    Comp::Bows if s % 2 == 0 => {
                        for (k, iv) in ivs.into_iter().enumerate() {
                            let f = note(up + iv);
                            let d = f / SR;
                            let mut lp = 0.;
                            add(at, step * 2., -0.6 + 0.4 * k as f32, 0.034, 0.6, &mut |t| {
                                lp += (soft_saw(t * f, d) + soft_saw(t * f * 0.995, d) - lp) * 0.22;
                                lp * (t * 60.).min(1.) * (-t * 7.).exp()
                            });
                        }
                    }
                    _ => {}
                }
            }
        }
        // Pad, opening up through the quiet part
        for (k, iv) in [0., third, 7., 12.].into_iter().enumerate() {
            let f = note(root + chord + iv - low);
            let d = f / SR;
            let mut lp = 0.;
            let len = step * 16.;
            let open = if quiet { 0.07 + 0.03 * (bar % 8) as f32 } else { 0.08 };
            add(bar * 16 * sps, len, [-0.5, 0.1, 0.5, -0.15][k], if quiet { 0.085 } else { 0.055 }, 0.5, &mut |t| {
                lp += (soft_saw(t * f * 0.997, d) + soft_saw(t * f * 1.004, d) - lp) * open;
                lp * (t * 6.).min(1.) * ((len - t) * 6.).min(1.) * duck(t)
            });
        }
        // Lead
        let m = [&ma, &ma, &mb, &mc, &ma, &mb][section];
        let lead = if section == 3 { tune.solo } else { tune.lead };
        for s in 0..16 {
            let i = (bar % 8) * 16 + s;
            let Some(tone) = m[i] else { continue };
            let hold = (1..8).find(|h| i + h >= 128 || m[i + h].is_some()).unwrap_or(8);
            let at = (bar * 16 + s) * sps + if s % 2 == 1 { (tune.swing * sps as f32) as usize } else { 0 };
            let len = step * hold as f32 * 0.95 + 0.08;
            // Beats are played a little harder
            let hard = if s % 4 == 0 { 1.1 } else { 0.92 };
            // The last time round, a second voice sings the chord note below
            let below = tones(bar).into_iter().flat_map(|t| [t - 12., t, t + 12.]).filter(|t| *t < tone - 2.).fold(-12f32, f32::max);
            let voices = [(tone, 0.125, 0.08), (below, 0.06, -0.35)];
            for (tone, vol, pan) in voices.into_iter().take(1 + (section >= 4 || section == 1 && bar % 8 >= 4) as usize) {
                let f = note(root + lift + tone);
                let d = f / SR;
                for (late, v, side) in [(0usize, 1., pan), (3, 0.22, -0.6), (6, 0.1, 0.6)] {
                    let mut lp = 0.;
                    add(at + late * sps, len, side, vol * v * hard, 0.55, &mut |t| {
                        // Vibrato comes in on long notes
                        let p = t * f + 0.0011 * f / 5.5 * (1. - (t * 5.5 * TAU).cos()) * (t * 2.5 - 0.3).clamp(0., 1.);
                        let w = match lead {
                            Lead::Pulse => soft_sq(p, d) * 0.5 + sin(p) * 0.65,
                            Lead::Bells => (sin(p * 2.) * 0.5 + sin(p * 5.4) * 0.22 * (-t * 9.).exp() + sin(p) * 0.6) * (0.3 + 0.7 * (-t * 5.).exp()),
                            Lead::Flute => sin(p) * 0.85 + sin(p * 2.) * 0.2 + sin(p * 3.) * 0.07 + noise.range(-0.12, 0.12) * (-t * 22.).exp(),
                            Lead::Twang => (soft_saw(p, d) * 0.6 + sin(p * 2.) * 0.3) * (0.45 + 0.55 * (-t * 7.).exp()),
                            Lead::Saws => (soft_saw(p, d) + soft_saw(p * 1.007, d) + soft_saw(p * 0.994, d)) * 0.42,
                            Lead::Organ => (sin(p) + sin(p * 2.) * 0.6 + sin(p * 3.) * 0.35 + sin(p * 4.) * 0.2) * 0.55,
                            Lead::MusicBox => (sin(p * 2.) * 0.8 + sin(p) * 0.4 + sin(p * 4.) * 0.3 * (-t * 6.).exp() + sin(p * 11.) * 0.07 * (-t * 25.).exp()) * (-t * 3.5).exp() * 1.3,
                            Lead::Koto => (soft_saw(p, d) * 0.35 + sin(p) * 0.6 + sin(p * 3.) * 0.3 * (-t * 14.).exp()) * (0.12 + 0.88 * (-t * 7.).exp()) * 1.3,
                            Lead::Brass => (soft_saw(p, d) * 0.7 + sin(p) * 0.4) * (t * 18.).min(1.),
                            Lead::Chip => (soft_sq(p, d) * 0.55 + soft_sq(p * 2., d * 2.) * 0.14) * (0.5 + 0.5 * (-t * 9.).exp()),
                        };
                        // Notes start bright and mellow as they hold
                        lp += (w - lp) * (0.3 + 0.45 * (-t * 8.).exp());
                        lp * (0.55 + 0.45 * (-t * 4.).exp())
                    });
                }
            }
        }
    }
    room(&send, &mut l, &mut r);
    // Every song equally loud
    let gain = 10f32.powf((LOUD - loudness(&l, &r)) / 20.);
    l.iter_mut().chain(&mut r).for_each(|v| *v *= gain);
    (l, r)
}

/// One for each track, then the menus', then one for each arena.
const SONGS: usize = TRACKS.len() + 1 + ARENAS.len();
fn song(i: usize) -> &'static Tune {
    TRACKS.get(i).or_else(|| ARENAS.get(i.wrapping_sub(TRACKS.len() + 1))).map_or(&THEME, |t| &t.tune)
}

#[derive(Resource)]
pub struct Bank {
    /// One or more versions of each.
    sfx: Vec<Vec<Handle<AudioSource>>>,
    /// Every racer in turn, saying everything they have to say.
    voices: Vec<Handle<AudioSource>>,
    airs: Vec<Handle<AudioSource>>,
    air: Option<&'static [(Air, f32)]>,
    rng: Rng,
    pending: Arc<Mutex<Vec<(usize, AudioSource)>>>,
    /// Songs are written the first time they are wanted.
    asked: [bool; SONGS],
    music: [Option<Handle<AudioSource>>; SONGS],
    playing: Option<usize>,
}
#[derive(Component)]
pub struct Music;
/// Background sound of the place, at this volume.
#[derive(Component)]
pub struct AirLoop(f32);
/// People in the stands by the start.
#[derive(Component)]
pub struct Crowd;
#[derive(Component)]
pub struct EngineLoop(usize);
#[derive(Component)]
pub struct SkidLoop(usize);
#[derive(Component)]
pub struct RushLoop(usize);

pub fn setup(mut c: Commands, mut a: ResMut<Assets<AudioSource>>) {
    let ogg = |b: &[u8]| AudioSource { bytes: b.into() };
    let sfx = par(ALL.len(), |i| {
        let r = recorded(ALL[i]);
        if r.is_empty() { vec![wav(&synth(ALL[i]), None)] } else { r.iter().map(|b| ogg(b)).collect() }
    });
    let sfx = sfx.into_iter().map(|v| v.into_iter().map(|w| a.add(w)).collect()).collect();
    let voices = par(MANNERS.len() * SAYS.len(), |i| wav(&synth(Sfx::Say(i / SAYS.len(), SAYS[i % SAYS.len()])), None)).into_iter().map(|w| a.add(w)).collect();
    let airs = AIRS.iter().map(|b| a.add(ogg(b))).collect();
    let mute = PlaybackSettings::LOOP.with_volume(Volume::Linear(0.));
    let (hum, skid) = (a.add(wav(&engine(), None)), a.add(wav(&skid(), None)));
    let air = a.add(wav(&rush(), None));
    for p in 0..MAX_PLAYERS {
        c.spawn((RushLoop(p), AudioPlayer(air.clone()), mute));
        c.spawn((EngineLoop(p), AudioPlayer(hum.clone()), mute));
        c.spawn((SkidLoop(p), AudioPlayer(skid.clone()), mute));
    }
    c.spawn((Crowd, AudioPlayer(a.add(ogg(CROWD))), mute));
    c.insert_resource(Bank { sfx, voices, airs, air: None, rng: Rng::new(5), pending: default(), asked: [false; SONGS], music: [const { None }; SONGS], playing: None });
}

pub fn play(mut c: Commands, mut bank: ResMut<Bank>, mut q: ResMut<SfxQueue>) {
    for (s, v, pitch) in q.0.drain(..) {
        if let Sfx::Say(r, say) = s {
            let i = r * SAYS.len() + SAYS.iter().position(|x| *x == say).unwrap();
            let pitch = pitch * bank.rng.range(0.95, 1.06);
            c.spawn((AudioPlayer(bank.voices[i].clone()), PlaybackSettings::DESPAWN.with_volume(Volume::Linear(v * 0.6)).with_speed(pitch)));
            continue;
        }
        let i = ALL.iter().position(|x| *x == s).unwrap();
        let real = !recorded(s).is_empty();
        let n = bank.sfx[i].len();
        let k = bank.rng.index(n);
        // No two knocks are quite alike
        let pitch = if real { pitch * bank.rng.range(0.93, 1.08) } else { pitch };
        c.spawn((AudioPlayer(bank.sfx[i][k].clone()), PlaybackSettings::DESPAWN.with_volume(Volume::Linear(v * 0.6)).with_speed(pitch)));
    }
}

pub fn music(
    mut c: Commands,
    mut bank: ResMut<Bank>,
    (set, sel, battle): (Res<Settings>, Res<crate::ui::MenuSel>, Res<crate::battle::Battle>),
    mut a: ResMut<Assets<AudioSource>>,
    race: Res<Race>,
    screen: Res<State<Screen>>,
    track: Option<Res<crate::track::Track>>,
    karts: Query<&Kart, With<Player>>,
    old: Query<Entity, With<Music>>,
    mut sink: Query<&mut AudioSink, With<Music>>,
    time: Res<Time<Real>>,
    mut calm: Local<(usize, f32)>,
) {
    let ready: Vec<_> = bank.pending.lock().map(|mut p| p.drain(..).collect()).unwrap_or_default();
    for (i, w) in ready {
        bank.music[i] = Some(a.add(w));
    }
    // The menus and prize-givings have the theme, and a track's own song starts with the look round it
    let i = if matches!(*screen.get(), Screen::Race | Screen::Results) || sel.leaving() { if battle.on { TRACKS.len() + 1 + battle.arena } else { set.track } } else { TRACKS.len() };
    // Browsing quickly past tracks should not write a song for each
    *calm = if calm.0 == i { (i, calm.1 + time.delta_secs()) } else { (i, 0.) };
    if !bank.asked[i] && (calm.1 > 0.45 || bank.playing.is_none()) {
        bank.asked[i] = true;
        let p = bank.pending.clone();
        std::thread::spawn(move || {
            let (l, r) = compose(song(i));
            let w = wav(&l, Some(&r));
            if let Ok(mut p) = p.lock() {
                p.push((i, w));
            }
        });
    }
    if bank.playing != Some(i)
        && let Some(h) = bank.music[i].clone()
    {
        for e in &old {
            c.entity(e).despawn();
        }
        c.spawn((Music, AudioPlayer(h), PlaybackSettings::LOOP.with_volume(Volume::Linear(0.))));
        // The last song is dropped, as each takes a few megabytes
        if let Some(old) = bank.playing.replace(i) {
            bank.music[old] = None;
            bank.asked[old] = false;
        }
    }
    let duck = if race.paused { 0.35 } else if *screen.get() == Screen::Race { 1. } else { 0.7 };
    // The band hurries once a player is on the last lap
    let racing = *screen.get() == Screen::Race && set.laps > 1;
    let last = *screen.get() == Screen::Race && battle.on && battle.left < 30. || racing && !battle.on && track.is_some_and(|t| karts.iter().any(|k| k.finish.is_none() && k.progress >= (set.laps - 1) as f32 * t.len));
    for mut s in &mut sink {
        s.set_speed(if last { 1.1 } else { 1. });
        s.set_volume(Volume::Linear(set.music as f32 / 10. * 0.55 * duck));
    }
}

pub fn loops(
    screen: Res<State<Screen>>,
    race: Res<Race>,
    time: Res<Time<Real>>,
    q: Query<(&Kart, &Player)>,
    mut e: Query<(&EngineLoop, &mut AudioSink), (Without<SkidLoop>, Without<RushLoop>)>,
    mut s: Query<(&SkidLoop, &mut AudioSink), (Without<EngineLoop>, Without<RushLoop>)>,
    mut w: Query<(&RushLoop, &mut AudioSink), (Without<EngineLoop>, Without<SkidLoop>)>,
    mut blow: Local<[f32; MAX_PLAYERS]>,
    mut rev: Local<[(f32, f32); MAX_PLAYERS]>,
) {
    let dt = time.delta_secs();
    let on = *screen.get() == Screen::Race && !race.paused;
    let share = 1. / (q.iter().count().max(1) as f32).sqrt();
    let who = |p: usize| q.iter().find(|k| k.1.0 == p).map(|k| k.0);
    for (l, mut x) in &mut e {
        let Some(k) = who(l.0) else {
            x.set_volume(Volume::Linear(0.));
            continue;
        };
        let v = (k.speed.abs() / BASE_SPEED).min(1.5);
        let mut want = 0.55 + 1.35 * v + if k.boost_t > 0. { 0.3 } else { 0. } + if k.grounded { 0. } else { 0.2 };
        // Revs climb as a drift charges
        if k.drift_dir != 0. {
            want += 0.12 * (k.drift_charge / TIERS[2]).min(1.);
        }
        if race.clock < 0. {
            want = 0.55 + 0.9 * k.input.gas;
        }
        let r = &mut rev[l.0].0;
        *r = damp(*r, want, 7., dt);
        // Players' engines are tuned a little apart so each can be picked out
        x.set_speed((*r * (1. + 0.06 * l.0 as f32)).max(0.2));
        x.set_volume(Volume::Linear(if on { (0.13 + 0.09 * k.input.gas) * share } else { 0. }));
    }
    for (l, mut x) in &mut s {
        let r = &mut rev[l.0].1;
        let k = who(l.0);
        let slide = k.filter(|k| on && k.grounded && (k.drift_dir != 0. || k.spin_t > 0.2 || k.pivot > 0.5));
        // Tires cry louder the further round the kart is
        *r = damp(*r, slide.map_or(0., |k| 0.07 + 0.16 * (k.slip.abs() / 0.45).min(1.)) * share, 14., dt);
        x.set_volume(Volume::Linear(*r));
        if let Some(k) = k {
            x.set_speed(0.82 + 0.3 * (k.slip.abs() / 0.5).min(1.) + 0.08 * k.tier() as f32);
        }
    }
    for (l, mut x) in &mut w {
        let k = who(l.0).filter(|k| on && k.glide);
        let r = &mut blow[l.0];
        // Diving is loud, climbing is quiet
        *r = damp(*r, k.map_or(0., |k| 0.34 - 0.12 * k.lift) * share, 4., dt);
        x.set_volume(Volume::Linear(*r));
        if let Some(k) = k {
            x.set_speed((0.75 + 0.012 * k.speed - 0.15 * k.lift).clamp(0.6, 1.6));
        }
    }
}

/// Weather, wildlife and the crowd.
pub fn airs(
    mut c: Commands,
    mut bank: ResMut<Bank>,
    race: Res<Race>,
    screen: Res<State<Screen>>,
    track: Option<Res<crate::track::Track>>,
    time: Res<Time<Real>>,
    karts: Query<&Kart, With<Player>>,
    mut old: Query<(Entity, &AirLoop, Option<&mut AudioSink>), Without<Crowd>>,
    mut crowd: Query<&mut AudioSink, With<Crowd>>,
    mut near: Local<f32>,
) {
    let Some(t) = track else { return };
    let want = t.def().look.air;
    if bank.air.is_none_or(|a| !std::ptr::eq(a, want)) {
        bank.air = Some(want);
        for (e, ..) in &old {
            c.entity(e).despawn();
        }
        for (a, v) in want {
            c.spawn((AirLoop(*v), AudioPlayer(bank.airs[*a as usize].clone()), PlaybackSettings::LOOP.with_volume(Volume::Linear(0.))));
        }
        return;
    }
    let racing = *screen.get() == Screen::Race;
    let duck = if race.paused { 0.3 } else if racing { 1. } else { 0.5 };
    for (_, a, s) in &mut old {
        if let Some(mut s) = s {
            s.set_volume(Volume::Linear(a.0 * duck));
        }
    }
    // Loudest passing the stands, and all through the prize giving. The moon draws no crowd.
    let stands = t.def().land != crate::track::Land::Void;
    let loud = match screen.get() {
        Screen::Podium => 0.9,
        Screen::Race if stands => karts.iter().map(|k| (1. - t.delta(10., k.s).abs() / 110.).clamp(0., 1.)).fold(0., f32::max),
        _ => 0.,
    };
    *near = damp(*near, loud * duck, 3., time.delta_secs());
    for mut s in &mut crowd {
        s.set_volume(Volume::Linear(*near * 0.55));
    }
}

/// When a sound device vanishes, the audio library retries flat out and logs every attempt.
/// Its errors are raised on its own thread, so slow that thread down and stay quiet.
struct Calm(std::sync::Mutex<(Option<std::time::Instant>, u32)>);

impl Calm {
    /// Counts an error, and gives how many have come within a second of each other.
    fn count(&self) -> u32 {
        let mut s = self.0.lock().unwrap_or_else(|e| e.into_inner());
        let now = std::time::Instant::now();
        s.1 = if s.0.is_some_and(|t| now.duration_since(t).as_secs_f32() < 1.) { s.1.saturating_add(1) } else { 1 };
        s.0 = Some(now);
        s.1
    }
}

impl<S: bevy::log::tracing::Subscriber> bevy::log::tracing_subscriber::Layer<S> for Calm {
    fn event_enabled(&self, e: &bevy::log::tracing::Event<'_>, _: bevy::log::tracing_subscriber::layer::Context<'_, S>) -> bool {
        if !e.metadata().target().starts_with("rodio") {
            return true;
        }
        let n = self.count();
        if n > 10 {
            std::thread::sleep(std::time::Duration::from_millis(100));
        }
        n <= 3
    }
}

pub fn log() -> bevy::log::LogPlugin {
    bevy::log::LogPlugin { custom_layer: |_| Some(Box::new(Calm(default()))), ..default() }
}

#[cfg(test)]
mod tests {
    use super::*;
    #[test]
    fn audio_is_finite_and_audible() {
        for s in ALL {
            assert!(recorded(s).iter().all(|b| b.starts_with(b"OggS")));
            if !recorded(s).is_empty() {
                continue;
            }
            let w = synth(s);
            let peak = w.iter().fold(0f32, |a, v| a.max(v.abs()));
            assert!(w.iter().all(|v| v.is_finite()) && peak > 0.03 && peak < 3., "{s:?} {peak}");
        }
        for (i, (l, _)) in par(SONGS, |i| compose(song(i))).into_iter().enumerate() {
            let rms = (l.iter().map(|v| v * v).sum::<f32>() / l.len() as f32).sqrt();
            assert!((0.04..0.5).contains(&rms), "track {i} rms {rms}");
            // No clicks where the song loops
            let jump = (l[0] - l[l.len() - 1]).abs();
            assert!(jump < 0.25, "track {i} jumps {jump} at the loop");
        }
    }

    #[test]
    fn audio_recordings_play() {
        use bevy::audio::Decodable;
        let all = ALL.iter().flat_map(|s| recorded(*s)).chain(AIRS).chain([&CROWD]);
        for (i, b) in all.enumerate() {
            let w = AudioSource { bytes: (*b).into() };
            let peak = w.decoder().fold(0f32, |a, v| a.max(v.abs()));
            assert!((0.05..1.2).contains(&peak), "recording {i} peaks at {peak}");
        }
    }

    /// `AUDIO_OUT=dir cargo test --release write_sounds -- --ignored` writes every sound and song there.
    #[test]
    #[ignore]
    fn write_sounds() {
        let Ok(dir) = std::env::var("AUDIO_OUT") else { return };
        let put = |name: String, w: AudioSource| std::fs::write(format!("{dir}/{name}.wav"), &w.bytes).unwrap();
        for s in ALL.into_iter().filter(|s| recorded(*s).is_empty()) {
            put(format!("sfx-{s:?}"), wav(&synth(s), None));
        }
        for (name, w) in [("engine", engine()), ("skid", skid()), ("rush", rush())] {
            put(format!("loop-{name}"), wav(&w, None));
        }
        par(SONGS, |i| {
            let (l, r) = compose(song(i));
            put(format!("song-{i:02}"), wav(&l, Some(&r)));
        });
    }

    /// A flood of device errors must neither fill the log nor spin a core.
    #[test]
    fn audio_error_floods_are_calmed() {
        use bevy::log::{tracing, tracing_subscriber::{self, layer::SubscriberExt}};
        let sub = tracing_subscriber::registry().with(Calm(default()));
        let t = std::time::Instant::now();
        tracing::subscriber::with_default(sub, || {
            for _ in 0..15 {
                tracing::error!(target: "rodio::stream", "lost");
            }
        });
        assert!(t.elapsed().as_millis() >= 450, "retries were not slowed");
        let c = Calm(default());
        assert_eq!((c.count(), c.count()), (1, 2));
    }
}
