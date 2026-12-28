//! Every sound is synthesised at startup, music included, so nothing is sampled.
use crate::{kart::*, race::*, track::TRACKS, util::*};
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
}
const ALL: [Sfx; 31] = {
    use Sfx::*;
    [
        Beep, Go, Boost, Hop, Tier, Bump, Hit, Boom, Pickup, Ready, Shoot, Splat, Shield, Clink, Pulse, Overdrive, Trick, Lap,
        Win, Lose, Fall, Move, Select, Phantom, Wind, Swarm, Warn, Slam, Steam, Zap, Boing,
    ]
};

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
                if u < 0. { 0. } else { (sq(u * note(*n)) * 0.10 + sin(u * note(*n)) * 0.22 + sin(u * note(*n + 12.)) * 0.08) * (-u * 6.).exp() }
            })
            .sum()
    })
}

fn synth(s: Sfx) -> Vec<f32> {
    let mut lp = 0.;
    let mut ph = 0.;
    match s {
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
        Sfx::Bump => tone(0.25, |t, r| {
            lp += (r.range(-1., 1.) - lp) * 0.16;
            (sin(t * (120. - 180. * t)) * 0.6 + lp * 0.7) * (-t * 19.).exp()
        }),
        Sfx::Hit => tone(0.8, |t, r| {
            ph += (700. - 620. * t + 90. * sin(t * 18.)) / SR;
            sq(ph) * 0.16 * (-t * 3.).exp() + r.range(-1., 1.) * 0.35 * (-t * 16.).exp()
        }),
        Sfx::Boom => tone(0.9, |t, r| {
            lp += (r.range(-1., 1.) - lp) * (0.02 + 0.22 * (-t * 7.).exp());
            (lp * 1.6 + sin(t * (90. - 40. * t)) * 0.5) * (-t * 5.).exp()
        }),
        Sfx::Pickup => tone(1.25, |t, _| {
            let k = (t * 15.).floor();
            let n = [72., 76., 79., 84., 81., 77.][k as usize % 6];
            sq(t * note(n)) * 0.09 * (-(t * 15.).fract() * 2.5).exp()
        }),
        Sfx::Ready => jingle(&[79., 84., 91.], 0.06, 0.3),
        Sfx::Shoot => tone(0.4, |t, r| {
            ph += (1500. * (-t * 9.).exp() + 160.) / SR;
            saw(ph) * 0.24 * (-t * 7.).exp() + r.range(-1., 1.) * 0.12 * (-t * 25.).exp()
        }),
        Sfx::Splat => tone(0.4, |t, r| {
            lp += (r.range(-1., 1.) - lp) * (0.1 + 0.08 * sin(t * 26.));
            (lp * 1.2 + sin(t * (260. - 420. * t)) * 0.3) * (-t * 10.).exp()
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
            (sin(t * 330. * wob) + sin(t * 392. * wob) * 0.7 + sin(t * 495. * wob) * 0.5) * 0.2 * (t * 5.).min(1.) * (-t * 2.2).exp()
        }),
        Sfx::Wind => tone(1.2, |t, r| {
            lp += (r.range(-1., 1.) - lp) * (0.05 + 0.05 * sin(t * 3.));
            lp * 1.7 * (t * 4.).min(1.) * (-t * 1.6).exp()
        }),
        Sfx::Swarm => tone(0.9, |t, _| {
            let f = 420. + 90. * sin(t * 13.) + 160. * t;
            ph += f / SR;
            (saw(ph) * 0.5 + saw(ph * 1.5) * 0.3) * 0.2 * (0.6 + 0.4 * sin(t * 31.)) * (-t * 2.6).exp()
        }),
        Sfx::Slam => tone(0.6, |t, r| {
            lp += (r.range(-1., 1.) - lp) * (0.03 + 0.4 * (-t * 30.).exp());
            (sin(t * (75. - 40. * t)) * 0.8 + lp * 1.1 + sin(t * 410.) * 0.12 * (-t * 25.).exp()) * (-t * 9.).exp()
        }),
        Sfx::Steam => tone(0.9, |t, r| {
            lp += (r.range(-1., 1.) - lp) * 0.55;
            (r.range(-1., 1.) - lp) * 0.32 * (t * 20.).min(1.) * (-t * 3.2).exp() + lp * 0.12 * (-t * 5.).exp()
        }),
        Sfx::Zap => tone(0.9, |t, r| {
            lp += (r.range(-1., 1.) - lp) * (0.05 + 0.75 * (-t * 11.).exp());
            lp * 0.9 * (-t * 4.).exp() + sq(t * (90. + 60. * sin(t * 57.))) * 0.14 * (-t * 15.).exp()
        }),
        Sfx::Boing => tone(0.45, |t, _| sin(t * (190. + 70. * sin(t * 9.) + 330. * t)) * 0.45 * (-t * 7.).exp()),
        Sfx::Warn => tone(0.34, |t, _| (sq(t * 990.) * 0.12 + sin(t * 990.) * 0.25) * if (t * 9.).fract() < 0.55 { 1. } else { 0. }),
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
/// What sets one track's music apart: key, tempo, chords and groove. The rest follows from `seed`.
#[derive(Clone, Copy)]
pub struct Tune {
    pub bpm: f32,
    pub root: f32,
    pub minor: bool,
    /// Semitones above the root, one for each bar.
    pub chords: [f32; 8],
    pub seed: u32,
    /// Which of the sixteen steps of a bar are played.
    pub kick: &'static [usize],
    pub bass: &'static [usize],
    /// Arpeggio from the very start.
    pub busy: bool,
    pub lead: Lead,
    pub perc: Perc,
}
pub const BASE_TUNE: Tune = Tune {
    bpm: 146.,
    root: 60.,
    minor: false,
    chords: [0., 7., 9., 5., 0., 7., 5., 7.],
    seed: 21,
    kick: &[0, 7, 8],
    bass: &[0, 2, 4, 6, 8, 10, 12, 14],
    busy: false,
    lead: Lead::Pulse,
    perc: Perc::None,
};
pub const FOUR: &[usize] = &[0, 4, 8, 12];
pub const OFFBEAT: &[usize] = &[1, 2, 3, 5, 6, 7, 9, 10, 11, 13, 14, 15];

/// A small step sequencer.
pub fn compose(tune: &Tune) -> (Vec<f32>, Vec<f32>) {
    let Tune { bpm, root, minor, chords, seed, .. } = *tune;
    let scale: [f32; 5] = if minor { [0., 3., 5., 7., 10.] } else { [0., 2., 4., 7., 9.] };
    let step = 60. / bpm / 4.;
    let bars = 32usize;
    let sps = (step * SR) as usize;
    let n = sps * 16 * bars;
    let (mut l, mut r) = (vec![0f32; n], vec![0f32; n]);
    let mut rng = Rng::new(seed);
    let mut add = |at: usize, len: f32, pan: f32, vol: f32, f: &mut dyn FnMut(f32) -> f32| {
        let m = (len * SR) as usize;
        for i in 0..m {
            let k = (at + i) % n;
            let v = f(i as f32 / SR) * vol * ((m - i) as f32 / 200.).min(1.) * (i as f32 / 60.).min(1.);
            l[k] += v * (1. - pan).min(1.);
            r[k] += v * (1. + pan).min(1.);
        }
    };
    // Two motifs, reused so there is a tune to remember
    let mut motif = |busy: f32| -> Vec<Option<i32>> {
        let mut p = 5i32;
        (0..32)
            .map(|i| {
                let strong = i % 4 == 0;
                if rng.f() < if strong { 0.85 } else if i % 2 == 0 { busy } else { busy * 0.22 } {
                    p = (p + [-2, -1, -1, 1, 1, 2, 3][rng.index(7)]).clamp(2, 11);
                    Some(p)
                } else {
                    None
                }
            })
            .collect()
    };
    let (ma, mb) = (motif(0.5), motif(0.65));
    let mut noise = Rng::new(77);
    for bar in 0..bars {
        let section = bar / 8; // A, A+, B, A++
        let chord = chords[bar % 8];
        // Third is minor for some degrees so chords stay in key
        let third = if minor {
            if [0., 5., 7.].contains(&chord) { 3. } else { 4. }
        } else if chord == 9. { 3. } else { 4. };
        for s in 0..16 {
            let at = (bar * 16 + s) * sps;
            // Drums
            if tune.kick.contains(&s) {
                let mut ph = 0.;
                add(at, 0.22, 0., 0.62, &mut |t| {
                    ph += (48. + 130. * (-t * 32.).exp()) / SR;
                    sin(ph) * (-t * 13.).exp()
                });
            }
            if s % 8 == 4 || (bar % 8 == 7 && s > 11) {
                let mut lp = 0.;
                add(at, 0.2, 0., 0.3, &mut |t| {
                    lp += (noise.range(-1., 1.) - lp) * 0.6;
                    (lp + sin(t * 190.) * 0.5) * (-t * 20.).exp()
                });
            }
            if s % 2 == 0 || section > 0 {
                let open = s % 4 == 2;
                let mut last = 0.;
                add(at, 0.07, 0.25, if s % 2 == 0 { 0.13 } else { 0.06 }, &mut |t| {
                    let x = noise.range(-1., 1.);
                    let h = x - last;
                    last = x;
                    h * (-t * if open { 28. } else { 75. }).exp()
                });
            }
            match tune.perc {
                Perc::Sleigh if s % 2 == 0 => add(at, 0.12, -0.4, 0.05, &mut |t| (sin(t * 5400.) + sin(t * 7130.) + sin(t * 8890.)) * (-t * 34.).exp()),
                Perc::Hands if [0, 3, 6, 7, 10, 12, 13].contains(&s) => {
                    let f = if s % 3 == 0 { 210. } else { 320. };
                    add(at, 0.18, if s % 2 == 0 { -0.45 } else { 0.45 }, 0.2, &mut |t| sin(t * f * (1. + 0.5 * (-t * 40.).exp())) * (-t * 22.).exp())
                }
                Perc::Clank if [2, 6, 7, 12].contains(&s) => {
                    let f = if s == 7 { 830. } else { 610. };
                    add(at, 0.25, 0.4, 0.07, &mut |t| (sin(t * f) + sin(t * f * 2.76) * 0.8 + sin(t * f * 5.4) * 0.5) * (-t * 17.).exp())
                }
                Perc::Shaker => {
                    let v = if s % 4 == 2 { 0.1 } else { 0.05 };
                    add(at, 0.06, -0.35, v, &mut |t| noise.range(-1., 1.) * (t * 90.).min(1.) * (-t * 48.).exp())
                }
                Perc::Wood if [0, 3, 6, 10, 12].contains(&s) => add(at, 0.09, -0.3, 0.13, &mut |t| sin(t * if s == 0 { 760. } else { 1020. }) * (-t * 60.).exp()),
                _ => {}
            }
            // Bass
            if tune.bass.contains(&s) {
                let up = if s % 4 == 2 { 12. } else if s == 14 { 7. } else { 0. };
                let f = note(root - 24. + chord + up - if chord > 7. { 12. } else { 0. });
                let mut lp = 0.;
                add(at, step * 1.7, 0., 0.3, &mut |t| {
                    lp += (saw(t * f) + 0.6 * sq(t * f * 0.5) - lp) * (0.05 + 0.17 * (-t * 12.).exp());
                    lp * (-t * 4.5).exp()
                });
            }
            // Arpeggio
            if section != 0 || tune.busy {
                let a = [0., third, 7., 12., 7., third, 12., 7.][s % 8];
                let f = note(root + 12. + chord + a - if chord > 7. { 12. } else { 0. });
                add(at, step * 2.2, if s % 2 == 0 { -0.55 } else { 0.55 }, 0.05, &mut |t| {
                    (sq(t * f) * 0.7 + saw(t * f * 1.005)) * (-t * 13.).exp()
                });
            }
        }
        // Pad
        for (k, iv) in [0., third, 7.].into_iter().enumerate() {
            let f = note(root + chord + iv - if chord > 7. { 12. } else { 0. });
            let mut lp = 0.;
            let len = step * 16.;
            add(bar * 16 * sps, len, [-0.5, 0.1, 0.5][k], 0.06, &mut |t| {
                lp += (saw(t * f * 0.997) + saw(t * f * 1.004) - lp) * 0.08;
                lp * (t * 6.).min(1.) * ((len - t) * 6.).min(1.)
            });
        }
        // Lead
        let m = if section == 2 { &mb } else { &ma };
        for s in 0..16 {
            let i = (bar % 2) * 16 + s;
            if let Some(p) = m[i] {
                let mut hold = 1;
                while hold < 6 && i + hold < 32 && m[i + hold].is_none() {
                    hold += 1;
                }
                let deg = p + if bar % 8 >= 6 { 1 } else { 0 };
                let nn = root + 7. + scale[deg as usize % 5] + 12. * (deg / 5) as f32 - 5.;
                let nn = (nn - root).rem_euclid(12.);
                // Snap to the pentatonic of the key
                let near = scale.iter().copied().min_by(|a, b| (a - nn).abs().total_cmp(&(b - nn).abs())).unwrap();
                let f = note(root + 12. + near + 12. * (deg / 5) as f32);
                let at = (bar * 16 + s) * sps;
                let len = step * hold as f32 * 0.95 + 0.05;
                for (d, v, pan) in [(0usize, 0.12, 0.1), (3, 0.04, -0.6), (6, 0.022, 0.6)] {
                    add(at + d * sps, len, pan, v, &mut |t| {
                        let vib = 1. + 0.004 * sin(t * 5.5) * (t * 4.).min(1.);
                        let p = t * f;
                        let w = match tune.lead {
                            Lead::Pulse => sq(p * vib) * 0.55 + sin(p) * 0.6,
                            Lead::Bells => (sin(p * 2.) * 0.6 + sin(p * 5.4) * 0.35 * (-t * 9.).exp() + sin(p) * 0.4) * (0.3 + 0.7 * (-t * 5.).exp()),
                            Lead::Flute => sin(p * vib) * 0.75 + sin(p * 2. * vib) * 0.22 + sin(p * 3.) * 0.08,
                            Lead::Twang => (saw(p * vib) * 0.5 + sin(p * 2.) * 0.4) * (0.45 + 0.55 * (-t * 7.).exp()),
                            Lead::Saws => (saw(p * vib) + saw(p * 1.008)) * 0.5,
                            Lead::Organ => (sin(p) + sin(p * 2.) * 0.6 + sin(p * 3.) * 0.35 + sin(p * 4.) * 0.3 + sin(p * 6.) * 0.15) * 0.5,
                            Lead::MusicBox => (sin(p * 2.) + sin(p * 4.) * 0.4 * (-t * 6.).exp() + sin(p * 11.) * 0.12 * (-t * 25.).exp()) * (-t * 3.5).exp() * 1.3,
                            Lead::Koto => (saw(p) * 0.35 + sin(p) * 0.6 + sin(p * 3.) * 0.3 * (-t * 14.).exp()) * (0.12 + 0.88 * (-t * 8.).exp()) * 1.3,
                            Lead::Brass => (saw(p * vib) * 0.55 + sin(p) * 0.4) * (t * 16.).min(1.),
                            Lead::Chip => (sq(p * vib) * 0.5 + sq(p * 2.) * 0.18) * (0.5 + 0.5 * (-t * 9.).exp()),
                        };
                        w * (0.5 + 0.5 * (-t * 5.).exp())
                    });
                }
            }
        }
    }
    (l, r)
}

#[derive(Resource)]
pub struct Bank {
    sfx: Vec<Handle<AudioSource>>,
    pending: Arc<Mutex<Vec<(usize, AudioSource)>>>,
    /// Songs are written the first time their track is chosen.
    asked: [bool; TRACKS.len()],
    music: [Option<Handle<AudioSource>>; TRACKS.len()],
    playing: Option<usize>,
}
#[derive(Component)]
pub struct Music;
#[derive(Component)]
pub struct EngineLoop(usize);
#[derive(Component)]
pub struct SkidLoop(usize);
#[derive(Component)]
pub struct RushLoop(usize);

pub fn setup(mut c: Commands, mut a: ResMut<Assets<AudioSource>>) {
    let sfx = par(ALL.len(), |i| wav(&synth(ALL[i]), None)).into_iter().map(|w| a.add(w)).collect();
    let mute = PlaybackSettings::LOOP.with_volume(Volume::Linear(0.));
    let (hum, skid) = (a.add(wav(&engine(), None)), a.add(wav(&skid(), None)));
    let air = a.add(wav(&rush(), None));
    for p in 0..MAX_PLAYERS {
        c.spawn((RushLoop(p), AudioPlayer(air.clone()), mute));
        c.spawn((EngineLoop(p), AudioPlayer(hum.clone()), mute));
        c.spawn((SkidLoop(p), AudioPlayer(skid.clone()), mute));
    }
    c.insert_resource(Bank { sfx, pending: default(), asked: default(), music: default(), playing: None });
}

pub fn play(mut c: Commands, bank: Res<Bank>, mut q: ResMut<SfxQueue>) {
    for (s, v, pitch) in q.0.drain(..) {
        let i = ALL.iter().position(|x| *x == s).unwrap();
        c.spawn((AudioPlayer(bank.sfx[i].clone()), PlaybackSettings::DESPAWN.with_volume(Volume::Linear(v * 0.6)).with_speed(pitch)));
    }
}

pub fn music(
    mut c: Commands,
    mut bank: ResMut<Bank>,
    set: Res<Settings>,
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
    let i = set.track;
    // Browsing quickly past tracks should not write a song for each
    *calm = if calm.0 == i { (i, calm.1 + time.delta_secs()) } else { (i, 0.) };
    if !bank.asked[i] && (calm.1 > 0.45 || bank.playing.is_none()) {
        bank.asked[i] = true;
        let p = bank.pending.clone();
        std::thread::spawn(move || {
            let (l, r) = compose(&TRACKS[i].tune);
            let w = wav(&l, Some(&r));
            if let Ok(mut p) = p.lock() {
                p.push((i, w));
            }
        });
    }
    if bank.playing != Some(set.track)
        && let Some(h) = bank.music[set.track].clone()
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
    let last = racing && track.is_some_and(|t| karts.iter().any(|k| k.finish.is_none() && k.progress >= (set.laps - 1) as f32 * t.len));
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
        let slide = k.filter(|k| on && k.grounded && (k.drift_dir != 0. || k.spin_t > 0.2));
        // Tyres cry louder the further round the kart is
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
            let w = synth(s);
            let peak = w.iter().fold(0f32, |a, v| a.max(v.abs()));
            assert!(w.iter().all(|v| v.is_finite()) && peak > 0.03 && peak < 3., "{s:?} {peak}");
        }
        for (i, (l, _)) in par(TRACKS.len().max(32), |i| if i < TRACKS.len() { compose(&TRACKS[i].tune) } else { default() }).into_iter().enumerate().take(TRACKS.len()) {
            let rms = (l.iter().map(|v| v * v).sum::<f32>() / l.len() as f32).sqrt();
            assert!((0.04..0.5).contains(&rms), "track {i} rms {rms}");
        }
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
