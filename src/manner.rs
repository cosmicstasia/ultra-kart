//! What sets each racer apart once they are moving: how they celebrate, sulk and take a knock, and how they sound.
use crate::{racers::CAST, util::*};
use bevy::prelude::*;
use std::f32::consts::TAU;

/// Ways to celebrate.
#[derive(Clone, Copy, PartialEq, Debug)]
pub enum Party {
    /// Claws overhead, snipping.
    Snip,
    /// Wings out, beating.
    Flap,
    /// Both arms up, bouncing in the seat.
    Bounce,
    /// Claws out, head thrown back.
    Roar,
    /// Pointing at the crowd, one hand then the other.
    Point,
    /// One arm circling high, the other on the hip.
    Twirl,
    /// One bicep, then the other.
    Flex,
    /// Big strokes of an unseen brush.
    Paint,
    /// One huge slow wave.
    Wave,
    /// A hand to the head and one under the arm.
    Scratch,
    /// Hand to brow, then flung out.
    Salute,
    /// Right angles, a tick at a time.
    Robot,
    /// Arms rippling like weed.
    Noodle,
    /// Up from below, fingers spread.
    Splash,
    /// Arms for jaws.
    Chomp,
    /// Fists drumming on the dashboard, head tossing.
    Drum,
}
/// Ways to lose.
#[derive(Clone, Copy, PartialEq, Debug)]
pub enum Sulk {
    Slump,
    /// Head shaking slowly.
    No,
    /// Hands over the eyes.
    Hide,
    /// Shaking with rage at the wheel.
    Fume,
    /// Palms up.
    Shrug,
    /// Winds down like a toy.
    Stall,
    /// Arms folded, nose in the air.
    Huff,
}
/// What a knock does to them, besides the obvious.
#[derive(Clone, Copy, PartialEq, Debug)]
pub enum Daze {
    Flinch,
    /// Gills or ears stand right out, quivering.
    Flare,
    /// Every eye goes its own way.
    Eyes,
    /// The head goes round and round.
    Whirl,
}

pub struct Voice {
    /// Hertz, at rest.
    pitch: f32,
    /// Formants relative to a person's. Smaller heads ring higher.
    head: f32,
    rough: f32,
    breath: f32,
    /// Ring modulation, in hertz.
    ring: f32,
    /// How far the pitch wobbles, in semitones, and how fast.
    wobble: (f32, f32),
    /// Syllables in a laugh.
    chatter: usize,
    /// Vowels they open and close on.
    vowels: (usize, usize),
}
pub struct Manner {
    pub party: Party,
    /// Beats a second.
    pub beat: f32,
    pub sulk: Sulk,
    pub daze: Daze,
    /// How far they throw themselves into bends.
    pub lean: f32,
    /// How much they care who is alongside.
    pub nosy: f32,
    voice: Voice,
}
const A: usize = 0;
const E: usize = 1;
const I: usize = 2;
const O: usize = 3;
const U: usize = 4;
const VOWELS: [[f32; 3]; 5] = [[800., 1200., 2600.], [500., 1850., 2600.], [310., 2250., 3000.], [480., 860., 2500.], [320., 760., 2300.]];

const fn v(pitch: f32, head: f32, rough: f32, breath: f32, ring: f32, wobble: (f32, f32), chatter: usize, vowels: (usize, usize)) -> Voice {
    Voice { pitch, head, rough, breath, ring, wobble, chatter, vowels }
}
const fn m(party: Party, beat: f32, sulk: Sulk, daze: Daze, lean: f32, nosy: f32, voice: Voice) -> Manner {
    Manner { party, beat, sulk, daze, lean, nosy, voice }
}
/// In the order of `RACERS`.
pub static MANNERS: [Manner; CAST] = [
    m(Party::Snip, 2.2, Sulk::Fume, Daze::Flinch, 1.25, 1.0, v(330., 1.15, 0.15, 0.05, 0., (0.2, 6.), 3, (E, A))),
    m(Party::Flap, 2.6, Sulk::Shrug, Daze::Flinch, 0.8, 0.6, v(215., 0.95, 0.35, 0.05, 0., (0.2, 5.), 2, (O, A))),
    m(Party::Bounce, 2.4, Sulk::Hide, Daze::Flinch, 1.0, 1.4, v(520., 1.35, 0., 0.08, 0., (0.3, 7.), 4, (I, E))),
    m(Party::Roar, 1.5, Sulk::Huff, Daze::Flinch, 1.2, 1.0, v(190., 0.9, 0.55, 0.12, 0., (0.2, 5.), 2, (O, A))),
    m(Party::Point, 1.6, Sulk::No, Daze::Flinch, 1.3, 0.7, v(262., 1.05, 0.2, 0.04, 0., (0.1, 5.), 2, (A, I))),
    m(Party::Twirl, 1.3, Sulk::Huff, Daze::Flare, 0.9, 1.2, v(430., 1.2, 0., 0.06, 0., (0.5, 6.), 3, (A, E))),
    m(Party::Flex, 0.9, Sulk::Slump, Daze::Flinch, 0.6, 0.4, v(112., 0.76, 0.6, 0.1, 0., (0.2, 4.), 1, (U, O))),
    m(Party::Paint, 1.1, Sulk::Hide, Daze::Flinch, 1.1, 0.9, v(292., 1.05, 0.25, 0.1, 0., (0.2, 6.), 2, (A, O))),
    m(Party::Wave, 1.2, Sulk::No, Daze::Flinch, 0.8, 0.8, v(240., 0.98, 0.05, 0.05, 0., (0.2, 5.), 2, (U, I))),
    m(Party::Scratch, 2.8, Sulk::Fume, Daze::Flare, 1.1, 1.5, v(355., 1.1, 0.2, 0.12, 0., (0.2, 6.), 4, (U, A))),
    m(Party::Salute, 0.7, Sulk::Slump, Daze::Flinch, 1.4, 1.2, v(470., 1.25, 0.1, 0.1, 0., (0.2, 7.), 2, (A, U))),
    m(Party::Robot, 2.0, Sulk::Stall, Daze::Whirl, 0.4, 0.5, v(220., 1.0, 0., 0., 74., (0., 1.), 3, (I, O))),
    m(Party::Noodle, 1.0, Sulk::Shrug, Daze::Eyes, 1.0, 1.6, v(395., 1.2, 0., 0.03, 128., (1.6, 9.), 3, (O, I))),
    m(Party::Splash, 1.4, Sulk::Hide, Daze::Flare, 0.9, 1.1, v(565., 1.4, 0., 0.1, 0., (0.9, 15.), 3, (U, I))),
    m(Party::Chomp, 2.0, Sulk::Slump, Daze::Flinch, 1.3, 1.3, v(150., 0.82, 0.4, 0.1, 0., (0.1, 4.), 2, (A, O))),
    m(Party::Drum, 2.2, Sulk::Fume, Daze::Flinch, 0.7, 0.5, v(132., 0.8, 0.5, 0.14, 0., (0.2, 5.), 1, (O, A))),
];

/// Where the arms, body and head are.
#[derive(Clone, Copy, Debug, Default)]
pub struct Pose {
    /// Left and right.
    pub hand: [Vec3; 2],
    pub elbow: [Vec3; 2],
    /// Lean of the body, to the side and forwards.
    pub lean: Vec2,
    /// Turn, nod back, and tilt of the head.
    pub head: Vec3,
    /// Up out of the seat.
    pub hop: f32,
}

/// Where someone is `t` seconds into a celebration.
pub fn party(m: &Manner, t: f32) -> Pose {
    let u = t * m.beat;
    let (w, half) = ((u * TAU).sin(), (u * TAU * 0.5).sin());
    // Out and back with a rest at each end, for moves that should hit a pose
    let hold = (half * 3.).clamp(-1., 1.);
    let mut p = Pose { elbow: [Vec3::new(-1., -0.3, 0.3), Vec3::new(1., -0.3, 0.3)], ..default() };
    let mut both = |f: &dyn Fn(f32) -> (Vec3, Vec3)| {
        for (i, s) in [-1f32, 1.].into_iter().enumerate() {
            let (h, e) = f(s);
            p.hand[i] = Vec3::new(h.x * s, h.y, h.z);
            p.elbow[i] = Vec3::new(e.x * s, e.y, e.z);
        }
    };
    let out = Vec3::new(1., -0.3, 0.3);
    match m.party {
        Party::Snip => {
            both(&|s| (Vec3::new(0.52 + 0.08 * w, 1.36 + 0.07 * half * s, -0.05), out));
            p.lean.x = 0.16 * half;
        }
        Party::Flap => {
            both(&|_| (Vec3::new(0.66 - 0.08 * w.abs(), 1.02 + 0.26 * w, 0.02), Vec3::new(0.3, 1., 0.2)));
            p.hop = 0.05 * (-w).max(0.);
        }
        Party::Bounce => {
            both(&|_| (Vec3::new(0.46, 1.38 + 0.1 * w.abs(), -0.05), out));
            p.hop = 0.11 * w.abs();
            p.head.z = 0.14 * half;
        }
        Party::Roar => {
            let r = smooth(-0.3, 0.6, half);
            both(&|_| (Vec3::new(0.40 + 0.16 * r, 1.02 + 0.22 * r, -0.28 + 0.12 * r + 0.012 * (t * 47.).sin() * r), out));
            p.head = Vec3::new(0.1 * (t * 31.).sin() * r, 0.42 * r - 0.1, 0.);
            p.lean.y = 0.14 * r - 0.06;
        }
        Party::Point => {
            both(&|s| if hold * s > 0. { (Vec3::new(0.42, 1.22, -0.42), Vec3::new(1., -0.5, 0.)) } else { (Vec3::new(0.34, 0.80, 0.02), Vec3::new(1., 0.2, 0.6)) });
            p.head = Vec3::new(-0.3 * hold, 0.06, 0.1 * hold);
            p.lean.x = -0.1 * hold;
        }
        Party::Twirl => {
            let (s, c) = (u * TAU).sin_cos();
            p.hand = [Vec3::new(-0.32, 0.74, 0.06), Vec3::new(0.46 + 0.12 * c, 1.44, 0.12 * s)];
            p.elbow = [Vec3::new(-1., 0.1, 0.1), Vec3::new(1., -0.3, 0.2)];
            p.lean.x = -0.08 + 0.07 * c;
            p.head = Vec3::new(0.35 * s, 0.1, -0.12);
        }
        Party::Flex => {
            both(&|s| if hold * s > 0. { (Vec3::new(0.50, 1.30, 0.02), Vec3::new(1., -0.9, 0.)) } else { (Vec3::new(0.36, 0.76, 0.0), Vec3::new(1., 0.2, 0.1)) });
            p.head = Vec3::new(-0.45 * hold, 0.12, 0.);
            p.lean.x = 0.13 * hold;
        }
        Party::Paint => {
            let (s, c) = (u * TAU).sin_cos();
            p.hand = [Vec3::new(-0.34, 0.84, -0.12), Vec3::new(0.38 + 0.30 * s, 1.24 + 0.2 * s * c * 2., -0.34)];
            p.head = Vec3::new(-0.3 * s, 0.1, 0.08 * c);
            p.lean.x = 0.1 * s;
        }
        Party::Wave => {
            p.hand = [Vec3::new(-0.34, 0.78, 0.), Vec3::new(0.52 + 0.17 * w, 1.42 - 0.05 * w.abs(), -0.02)];
            p.lean.x = -0.1 * w;
            p.head.z = 0.12 * w;
        }
        Party::Scratch => {
            let q = 0.05 * w;
            p.hand = [Vec3::new(-0.36, 1.36 + q, 0.02), Vec3::new(0.30, 0.80 + q, -0.08)];
            p.elbow = [Vec3::new(-1., 0.2, 0.1), Vec3::new(1., 0.6, 0.1)];
            p.hop = 0.05 * (u * 0.5 * TAU).sin().abs();
            p.lean.x = 0.1 * (u * 0.25 * TAU).sin();
            p.head.z = 0.15 * (u * 0.25 * TAU).sin();
        }
        Party::Salute => {
            // Up smartly, held, then away
            let k = u.rem_euclid(1.);
            let (up, off) = (smooth(0., 0.14, k), smooth(0.52, 0.64, k));
            let rest = Vec3::new(0.34, 0.78, -0.05);
            p.hand = [Vec3::new(-0.34, 0.76, 0.02), rest.lerp(Vec3::new(0.34, 1.22, -0.22), up).lerp(Vec3::new(0.70, 1.30, -0.26), off).lerp(rest, smooth(0.86, 1., k))];
            p.elbow = [Vec3::new(-1., 0.1, 0.1), Vec3::new(1., 0.1, 0.)];
            p.head = Vec3::new(-0.12 * off, 0.1, 0.14 * off);
        }
        Party::Robot => {
            let k = u.floor() as i32;
            // Snaps to each pose with a shudder
            let shake = 0.02 * (-u.fract() * 9.).exp() * (t * 60.).sin();
            both(&|s| if (k + (s > 0.) as i32) % 2 == 0 { (Vec3::new(0.46, 1.26 + shake, -0.04), Vec3::new(1., -1., 0.)) } else { (Vec3::new(0.46, 0.66 + shake, -0.10), Vec3::new(1., 1., 0.)) });
            p.head.x = [0., 0.6, 0., -0.6][k.rem_euclid(4) as usize];
        }
        Party::Noodle => {
            both(&|s| (Vec3::new(0.58 + 0.06 * (u * TAU).cos(), 1.10 + 0.27 * (u * TAU + s * 1.4).sin(), 0.06 * (u * TAU * 2.).sin()), Vec3::new(0.4, (u * TAU + s * 1.4 + 1.6).sin(), 0.3)));
            p.lean.x = 0.17 * w;
            p.head.z = -0.2 * w;
        }
        Party::Splash => {
            let r = smooth(-0.5, 0.35, w);
            both(&|_| (Vec3::new(0.24 + 0.32 * r, 0.80 + 0.58 * r + 0.02 * (t * 38.).sin() * r, -0.20 + 0.14 * r), out));
            p.hop = 0.07 * r;
            p.head.y = 0.2 * r;
        }
        Party::Chomp => {
            let r = smooth(-0.5, 0.4, w);
            both(&|_| (Vec3::new(0.09 + 0.47 * r, 0.90 + 0.12 * r, -0.46 + 0.14 * r), Vec3::new(1., 0.1, 0.)));
            p.head.y = 0.32 * r;
            p.lean.y = -0.08 + 0.1 * r;
        }
        Party::Drum => {
            both(&|s| (Vec3::new(0.26, 0.86 + 0.26 * (w * s).max(0.), -0.28), out));
            p.head = Vec3::new(0.12 * half, 0.30 * half, 0.);
            p.lean.y = 0.08 * half;
            p.hop = 0.03 * w.abs();
        }
    }
    p
}

/// Where someone is `t` seconds into a disappointment.
pub fn sulk(m: &Manner, t: f32) -> Pose {
    let low = |x: f32, y: f32, z: f32| [Vec3::new(-x, y, z), Vec3::new(x, y, z)];
    let out = [Vec3::new(-0.8, -1., 0.2), Vec3::new(0.8, -1., 0.2)];
    let sigh = (t * 1.9).sin();
    let slump = Pose { hand: low(0.12, 0.8, -0.18), elbow: out, lean: Vec2::new(0., -0.2 + 0.02 * sigh), head: Vec3::new(0., -0.35 + 0.03 * sigh, 0.), hop: 0. };
    match m.sulk {
        Sulk::Slump => slump,
        Sulk::No => Pose { lean: Vec2::new(0., -0.12), head: Vec3::new(0.42 * (t * 3.4).sin(), -0.2, 0.), ..slump },
        Sulk::Hide => Pose { hand: low(0.17, 1.25, -0.36), elbow: [Vec3::new(-1., -0.4, 0.), Vec3::new(1., -0.4, 0.)], lean: Vec2::new(0.04 * (t * 1.3).sin(), -0.1), head: Vec3::new(0.1 * (t * 1.3).sin(), -0.22, 0.), hop: 0. },
        Sulk::Fume => {
            let k = (-(t * 0.9).fract() * 5.).exp();
            Pose { hand: low(0.17, 0.78 + 0.16 * k, -0.26), elbow: [Vec3::new(-1., 0.2, 0.2), Vec3::new(1., 0.2, 0.2)], lean: Vec2::new(0.012 * (t * 61.).sin(), -0.1), head: Vec3::new(0.05 * (t * 53.).sin(), -0.1 - 0.12 * k, 0.), hop: 0. }
        }
        Sulk::Shrug => {
            let k = smooth(-0.2, 0.5, (t * 1.7).sin());
            Pose { hand: [Vec3::new(-0.36 - 0.12 * k, 0.82 + 0.16 * k, -0.14), Vec3::new(0.36 + 0.12 * k, 0.82 + 0.16 * k, -0.14)], elbow: out, lean: Vec2::new(0., -0.05), head: Vec3::new(0., -0.12, 0.2 * k), hop: 0.02 * k }
        }
        Sulk::Stall => {
            // Down a notch at a time, with a last twitch now and then
            let k = ((t * 2.2).floor() / 5.).min(1.);
            let twitch = if t > 3. { 0.09 * (-(t * 0.6).fract() * 14.).exp() } else { 0. };
            Pose { hand: low(0.30, 0.78 - 0.20 * k, -0.14), elbow: out, lean: Vec2::new(0.1 * k, -0.24 * k), head: Vec3::new(0.16 * k + twitch, -0.45 * k + twitch, 0.18 * k), hop: 0. }
        }
        Sulk::Huff => Pose { hand: [Vec3::new(0.12, 0.84, -0.18), Vec3::new(-0.12, 0.79, -0.22)], elbow: [Vec3::new(-1., -0.5, -0.2), Vec3::new(1., -0.5, -0.2)], lean: Vec2::new(0.05, 0.06), head: Vec3::new(0.55, 0.22 + 0.04 * sigh, 0.), hop: 0. },
    }
}

/// Things a racer has a noise for.
#[derive(Clone, Copy, PartialEq, Eq, Debug)]
pub enum Say {
    /// Enjoying themselves.
    Glee,
    Ouch,
    /// Landed a blow on somebody.
    Taunt,
    Win,
    Lose,
}
pub const SAYS: [Say; 5] = [Say::Glee, Say::Ouch, Say::Taunt, Say::Win, Say::Lose];

/// Part of a call: when, how long, semitones from and to, vowels from and to, and how loud.
type Syllable = (f32, f32, f32, f32, usize, usize, f32);

fn words(v: &Voice, say: Say) -> Vec<Syllable> {
    let (a, b) = v.vowels;
    // Big creatures take their time
    let slow = (260. / v.pitch).powf(0.35);
    let n = v.chatter;
    match say {
        Say::Glee => vec![(0., 0.10 * slow, 0., 3., b, a, 0.7), (0.11 * slow, 0.34 * slow, 3., 9., a, b, 1.)],
        Say::Ouch => vec![(0., 0.11 * slow, 10., 7., A, a, 1.), (0.10 * slow, 0.26 * slow, 6., -5., a, O, 0.8)],
        Say::Taunt => (0..=n).map(|i| {
            let f = i as f32;
            (f * 0.125 * slow, 0.095 * slow, 5. - f, 2. - f, if i % 2 == 0 { a } else { b }, b, 1. - 0.08 * f)
        }).collect(),
        Say::Win => {
            let mut w: Vec<Syllable> = (0..n).map(|i| (i as f32 * 0.14 * slow, 0.11 * slow, 2. * i as f32, 2. * i as f32 + 2., a, b, 0.8)).collect();
            w.push((n as f32 * 0.14 * slow, 0.6 * slow, 5., 11., a, b, 1.));
            w
        }
        Say::Lose => vec![(0., 0.24 * slow, 2., 0., b, a, 0.9), (0.27 * slow, 0.62 * slow, -1., -8., a, U, 0.8)],
    }
}

/// A racer's voice: a buzzing throat behind three resonances, which is most of what a mouth is.
pub fn speak(racer: usize, say: Say, rate: f32) -> Vec<f32> {
    let v = &MANNERS[racer].voice;
    let words = words(v, say);
    let end = words.iter().map(|w| w.0 + w.1).fold(0., f32::max) + 0.05;
    let mut rng = Rng::new(racer as u32 * 31 + say as u32 + 1);
    let mut out = vec![0f32; (end * rate) as usize];
    for &(at, len, from, to, one, two, loud) in &words {
        let (mut phase, mut low, mut drift) = (0f32, 0f32, 0f32);
        let mut mem = [[0f32; 2]; 3];
        // The resonances ring on a little after the breath stops
        let n = ((len + 0.045) * rate) as usize;
        for i in 0..n {
            let t = i as f32 / rate;
            let u = (t / len).min(1.);
            drift += (rng.range(-1., 1.) - drift) * 0.004;
            let semi = mix(from, to, smooth(0., 1., u)) + v.wobble.0 * (t * v.wobble.1 * TAU).sin() + drift * v.rough * 9.;
            phase += v.pitch * (semi / 12.).exp2() / rate;
            let f = phase.fract();
            // Opens slowly and shuts sharply
            let throat = if f < 0.6 { (f / 0.6 * std::f32::consts::PI).sin().powi(2) } else { 0. } - 0.3;
            // Every other pulse is weak in a growl
            let growl = 1. - v.rough * 0.7 * (phase.floor() as i64 % 2) as f32;
            let breath = rng.range(-1., 1.) * v.breath * if say == Say::Ouch { 2. } else { 1. };
            let gate = smooth(0., 0.012, t) * smooth(len, len * 0.7, t);
            let raw = (throat * growl + breath) * gate;
            // Lift the top, as lips do
            let src = raw - low * 0.92;
            low = raw;
            let mut s = 0.;
            for (j, m) in mem.iter_mut().enumerate() {
                let hz = (mix(VOWELS[one][j], VOWELS[two][j], smooth(0.1, 0.9, u)) * v.head).min(rate * 0.4);
                let wide = [90., 120., 190.][j] * v.head;
                let r = (-std::f32::consts::PI * wide / rate).exp();
                let y = src * (1. - r) + 2. * r * (TAU * hz / rate).cos() * m[0] - r * r * m[1];
                *m = [y, m[0]];
                s += y * [1., 0.75, 0.45][j];
            }
            if v.ring > 0. {
                s *= 0.45 + 0.55 * (t * v.ring * TAU).sin();
            }
            if let Some(o) = out.get_mut((at * rate) as usize + i) {
                *o += s * loud;
            }
        }
    }
    // Everyone is as loud as everyone else
    let tail = (0.01 * rate) as usize;
    let len = out.len();
    let power = (out.iter().map(|s| s * s).sum::<f32>() / len as f32).sqrt().max(1e-6);
    let peak = out.iter().fold(0f32, |a, s| a.max(s.abs())).max(1e-6);
    let gain = (0.17 / power).min(0.95 / peak);
    for (i, s) in out.iter_mut().enumerate() {
        *s *= gain * ((len - i) as f32 / tail as f32).min(1.);
    }
    out
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn nobody_celebrates_like_anybody_else() {
        for (i, a) in MANNERS.iter().enumerate() {
            assert!(MANNERS[..i].iter().all(|b| b.party != a.party), "{:?} twice", a.party);
        }
    }
    #[test]
    fn poses_keep_hands_within_reach() {
        for m in &MANNERS {
            for t in 0..600 {
                let t = t as f32 * 0.02;
                for p in [party(m, t), sulk(m, t)] {
                    for h in p.hand {
                        assert!(h.is_finite() && h.x.abs() < 0.8 && (0.5..1.6).contains(&h.y) && h.z.abs() < 0.7, "{:?} {:?}: {h}", m.party, m.sulk);
                    }
                    assert!(p.lean.length() < 0.35 && p.head.length() < 0.8 && (0. ..0.2).contains(&p.hop), "{:?} {p:?}", m.party);
                }
            }
        }
    }
    #[test]
    fn voices_are_short_clean_and_equally_loud() {
        const RATE: f32 = 44100.;
        for r in 0..CAST {
            for say in SAYS {
                let w = speak(r, say, RATE);
                let len = w.len() as f32 / RATE;
                let power = (w.iter().map(|s| s * s).sum::<f32>() / w.len() as f32).sqrt();
                let peak = w.iter().fold(0f32, |a, s| a.max(s.abs()));
                assert!(w.iter().all(|s| s.is_finite()) && peak <= 0.951, "{r} {say:?} peak {peak}");
                assert!((0.2..1.6).contains(&len), "{r} {say:?} lasts {len}");
                assert!((0.09..0.18).contains(&power), "{r} {say:?} power {power}");
                assert!(w[0].abs() < 0.02 && w[w.len() - 1].abs() < 0.02, "{r} {say:?} clicks");
            }
        }
    }
}
