//! Track centrelines, and the queries that physics, AI and scenery share.
use crate::util::*;
use bevy::prelude::*;

/// Something rolling from side to side: place, reach across the road, and speed.
pub type Mover = (f32, f32, f32);

/// A stretch of road that does something to whoever is on it: from, to, and which part across.
#[derive(Clone, Copy)]
pub struct Zone {
    pub from: f32,
    pub to: f32,
    /// Fractions of the local half-width, even after resolving distances.
    pub lat: (f32, f32),
    pub does: Does,
}
#[derive(Clone, Copy, PartialEq, Debug)]
pub enum Does {
    /// Carries karts along at this many metres a second, or against them if negative.
    Belt(f32),
    /// Gusts from the left (positive) or right, in metres a second of push.
    Wind(f32),
    /// Drags top speed down to this share, unless boosting.
    Bog(f32),
}

#[derive(Clone, Copy, PartialEq, Debug)]
pub enum Act {
    /// A block that slams down and blocks the way until it lifts. Half-width in metres.
    Stomp(f32),
    /// A jet that throws karts into the air, tricks and all.
    Vent,
    /// A jet that spins them out.
    Flame,
    /// Strikes from above after a warning on the road.
    Bolt,
    /// Always ready to bounce.
    Spring,
    /// Something long that crosses the road from left to right.
    Cross,
}
/// How far a stomping block lifts.
pub const STOMP_UP: f32 = 7.5;
/// How a machine stands at one moment.
#[derive(Clone, Copy, Default, Debug)]
pub struct Beat {
    /// 0 at rest to 1 fully down, blowing or striking.
    pub on: f32,
    /// Building up to it, 0..1.
    pub warn: f32,
    /// Dangerous to touch.
    pub live: bool,
    /// Metres across the road, for what crosses it.
    pub lat: f32,
}
pub const VENT_R: f32 = 2.3;
pub const SPRING_R: f32 = 2.2;
/// Half the length of what crosses, and half its width along the road.
pub const CROSS: (f32, f32) = (9., 1.7);

pub struct TrackDef {
    pub name: &'static str,
    pub blurb: &'static str,
    /// The course modelled for it in Blender. See `course`.
    pub course: &'static str,
    /// Whether a crowd cheers at the line.
    pub crowd: bool,
    /// How it looks, and what is built beside it.
    pub look: &'static crate::look::Look,
    pub place: fn(&mut crate::ctx::Ctx),
    pub tune: crate::audio::Tune,
    /// Share of normal gravity.
    pub gravity: f32,
    /// Hazard mesh and scale, independent of other courses using the same pack.
    pub mover_model: (&'static str, f32),
    /// Level of the look's liquid at low and high tide.
    pub tide: (f32, f32),
    /// An open floor for battles instead of a road.
    pub arena: Option<&'static crate::arena::ArenaDef>,
}
/// What a track has unless it says otherwise.
pub const BASE: TrackDef = TrackDef {
    name: "",
    blurb: "",
    course: "",
    crowd: true,
    look: &crate::look::BASE,
    place: |_| {},
    tune: crate::audio::BASE_TUNE,
    gravity: 1.,
    mover_model: ("mover", 1.),
    tide: (0., 0.),
    arena: None,
};

pub use crate::tracks::TRACKS;

pub const DS: f32 = 1.5;

#[derive(Clone, Copy)]
pub struct Ramp {
    pub s: f32,
    pub lat: f32,
    pub half: f32,
    pub len: f32,
    pub h: f32,
}

#[derive(Resource, Clone)]
pub struct Track {
    pub index: usize,
    pub arena: Option<crate::arena::Arena>,
    pub shoulder: f32,
    pub n: usize,
    pub ds: f32,
    pub len: f32,
    pub pos: Vec<Vec3>,
    /// Horizontal unit tangent.
    pub tan: Vec<Vec3>,
    pub hw: Vec<f32>,
    /// Height gained per metre towards the right-hand side.
    pub bank: Vec<f32>,
    /// Positive curves right.
    pub curv: Vec<f32>,
    pub rail: Vec<bool>,
    /// Ideal lateral offset.
    pub line: Vec<f32>,
    pub ramps: Vec<Ramp>,
    /// s, lateral metres
    pub pads: Vec<(f32, f32)>,
    pub boxes: Vec<(f32, f32)>,
    /// s, lateral metres, and metres above the road
    pub coins: Vec<(f32, f32, f32)>,
    /// s, lateral metres
    pub blocks: Vec<(f32, f32)>,
    /// s, reach in metres, rate
    pub movers: Vec<Mover>,
    pub machines: Vec<Machine>,
    /// From and to in metres, lateral bounds as fractions of the current half-width.
    pub zones: Vec<Zone>,
    /// Magnetic lanes: from and to.
    pub hovers: Vec<(f32, f32)>,
    pub gap: Vec<bool>,
    /// Where each flight starts, and its length in metres.
    pub glides: Vec<(f32, f32)>,
    /// s, lateral metres, and metres above the usual line
    pub hoops: Vec<(f32, f32, f32)>,
    pub ice: Vec<bool>,
    /// How loose the road is: 0 for asphalt, 1 for sand or snow.
    pub loose: Vec<f32>,
    /// Depth below the deck, or 0 on solid ground.
    pub bridge: Vec<f32>,
    pub gravity: f32,
    pub course: Option<std::sync::Arc<crate::course::Course>>,
}
#[derive(Clone, Copy)]
pub struct Machine {
    pub s: f32,
    /// Lateral metres.
    pub d: f32,
    pub act: Act,
    pub every: f32,
    pub phase: f32,
}
/// Size of a road block and of a rolling hazard.
pub const BLOCK_R: f32 = 2.3;
pub const MOVER_R: f32 = 1.3;
/// Radius of a boost hoop.
pub const HOOP_R: f32 = 3.1;

#[derive(Clone, Copy)]
pub struct Frame {
    pub pos: Vec3,
    pub tan: Vec3,
    pub right: Vec3,
    pub hw: f32,
    pub bank: f32,
    pub curv: f32,
    pub grade: f32,
    pub rail: bool,
    pub line: f32,
    pub bridge: f32,
}

impl Frame {
    /// Height of the banked deck under this lane. Clamp at the edge so
    /// driving off the low side cannot lower the fall threshold indefinitely.
    pub fn deck(&self, d: f32) -> f32 {
        self.pos.y + self.bank * d.clamp(-self.hw, self.hw)
    }
}

/// Wind strength over time, -0.3 to 1: a swell with a lull to it.
pub fn gust(clock: f32) -> f32 {
    (0.35 + 0.65 * (clock * 1.05).sin()).max(-0.3)
}

fn right_of(t: Vec3) -> Vec3 {
    Vec3::new(-t.z, 0., t.x)
}

/// Metres behind the line and to the right, shared by the paint and the karts.
pub fn grid_slot(slot: usize) -> (f32, f32) {
    (7. + slot as f32 * 4.2, if slot % 2 == 0 { -3.2 } else { 3.2 })
}

impl Track {
    pub fn new(index: usize) -> Self {
        let d = crate::tracks::def(index);
        if let Some(a) = d.arena {
            return Self::open(index, a);
        }
        Self::modelled(index, d.course)
    }

    /// An arena, laid out as a straight road wide enough to hold all of it. The lowest floor is the road.
    fn open(index: usize, def: &'static crate::arena::ArenaDef) -> Self {
        // Long enough that nobody is ever near the ends, which meet
        let len = def.half.1 * 8.;
        let n = (len / DS).round() as usize;
        let ds = len / n as f32;
        let s = |z: f32| len / 2. - z;
        Self {
            index,
            arena: Some(crate::arena::Arena::new(def)),
            shoulder: 0.,
            n,
            ds,
            len,
            pos: (0..n).map(|i| Vec3::new(0., 0., len / 2. - i as f32 * ds)).collect(),
            tan: vec![Vec3::NEG_Z; n],
            hw: vec![def.half.0; n],
            bank: vec![0.; n],
            curv: vec![0.; n],
            rail: vec![false; n],
            line: vec![0.; n],
            ramps: vec![],
            pads: def.pads.iter().map(|p| (s(p.1), p.0)).collect(),
            boxes: def.boxes.iter().map(|b| (s(b.2), b.0)).collect(),
            coins: vec![],
            blocks: vec![],
            movers: vec![],
            machines: def.springs.iter().map(|p| Machine { s: s(p.1), d: p.0, act: Act::Spring, every: 1., phase: 0. }).collect(),
            zones: vec![],
            hovers: vec![],
            gap: vec![false; n],
            glides: vec![],
            hoops: vec![],
            ice: vec![false; n],
            loose: vec![0.; n],
            bridge: vec![0.; n],
            gravity: 1.,
            course: None,
        }
    }
    /// Height of whatever a kart at `p` is over. Roads ignore how high it is.
    pub fn floor(&self, p: Vec3, s: f32, d: f32) -> Option<f32> {
        if let Some(c) = &self.course {
            return c.floor(p).map(|f| f.y + self.ramp_height(s, d));
        }
        self.arena.as_ref().map(|a| a.floor(p)).or_else(|| self.ground(s, d))
    }
    /// Which way is up for a kart at `p`.
    pub fn up(&self, p: Vec3, s: f32, d: f32) -> Vec3 {
        if let Some(c) = &self.course {
            let f = self.frame(s);
            let ramp = (self.ramp_height(s + 0.4, d) - self.ramp_height(s, d)).max(0.) / 0.4;
            return c.floor(p).map_or(Vec3::Y, |g| (g.n / g.n.y.max(0.2) - f.tan * ramp).normalize());
        }
        self.arena.as_ref().map_or_else(|| self.normal(s, d), |a| a.normal(p))
    }

    /// Lay out the coins: strings, rows, slants and risky edges in turn, wherever the road is clear.
    pub fn mint(&self) -> Vec<(f32, f32, f32)> {
        let mut out: Vec<(f32, f32, f32)> = vec![];
        let free = |s: f32, d: f32, out: &[(f32, f32, f32)]| {
            let apart = |o: f32, r: f32| self.delta(o, s).abs() > r;
            let i = self.at(s);
            (0..8).all(|k| !self.gap[(i + self.n + k - 4) % self.n])
                && d.abs() < self.frame(s).hw - 1.2
                && apart(0., 12.)
                && self.boxes.iter().all(|b| apart(b.0, 6.) || (b.1 - d).abs() > 2.)
                && self.blocks.iter().all(|b| apart(b.0, 8.) || (d - b.1).abs() > BLOCK_R + 2.)
                && self.machines.iter().all(|m| apart(m.s, 6.) || (d - m.d).abs() > Self::reach(m) + 1.)
                && self.pads.iter().all(|p| apart(p.0 + 2., 5.) || (d - p.1).abs() > 2.6)
                && out.iter().all(|c| apart(c.0, 1.5) || (c.1 - d).abs() > 1.5)
        };
        // Trace the approach to the widest outside boosts.
        for &(s, d) in &self.pads {
            let f = self.frame(s);
            if d.abs() < f.hw * 0.5 || d * f.curv >= 0. { continue; }
            for k in 0..3 {
                let q = s - 15. + k as f32 * 5.;
                let lat = d * (0.74 + 0.13 * k as f32);
                if free(q, lat, &out) {
                    out.push((q, lat, self.ramp_height(q, lat)));
                }
            }
        }
        let groups = (self.len / 93.).round();
        for g in 0..groups as usize {
            let s0 = (g as f32 + 0.5) / groups * self.len;
            let f = self.frame(s0);
            let side = if g % 2 == 0 { 1. } else { -1. };
            let edge = f.hw - 1.6;
            let kind = (g * 7 + self.index * 3) % 5;
            for n in 0..if kind == 1 { 3 } else { 4 } {
                let u = n as f32;
                let (s, d) = match kind {
                    // Across the road
                    1 => (s0, (u - 1.) * 2.6 + f.line * 0.5),
                    // From one side to the other
                    2 => (s0 + u * 4.4, side * mix(-0.55, 0.55, u / 3.) * f.hw),
                    // Along the very edge
                    3 => (s0 + u * 4., side * edge),
                    // On the way through the bend
                    _ => (s0 + u * 4.4, self.frame(s0 + u * 4.4).line + if kind == 0 { 0. } else { side * 2.2 }),
                };
                let s = s.rem_euclid(self.len);
                if free(s, d, &out) {
                    out.push((s, d, self.ramp_height(s, d)));
                }
            }
        }
        // Strings of them to swoop through in flight, from one hoop towards the next
        for w in self.hoops.windows(2) {
            let run = self.delta(w[0].0, w[1].0);
            if !(18. ..120.).contains(&run) {
                continue;
            }
            for u in [0.35, 0.5, 0.65] {
                let s = (w[0].0 + run * u).rem_euclid(self.len);
                if self.boxes.iter().all(|b| self.delta(b.0, s).abs() > 6.) {
                    out.push((s, mix(w[0].1, w[1].1, u), self.cruise(s) + mix(w[0].2, w[1].2, u)));
                }
            }
        }
        out
    }

    pub fn def(&self) -> &'static TrackDef {
        crate::tracks::def(self.index)
    }
    /// Whether the liquid rises and falls.
    pub fn tides(&self) -> bool {
        self.def().tide.0 != self.def().tide.1
    }
    /// The effect of the road itself at a spot: metres a second along, sideways push, and share of top speed.
    pub fn zone(&self, s: f32, lat: f32, clock: f32) -> (f32, f32, f32) {
        let (mut along, mut side, mut top) = (0., 0., 1f32);
        for z in &self.zones {
            let (a, b) = (self.delta(z.from, s), self.delta(s, z.to));
            if a < 0. || b < 0. {
                continue;
            }
            let width = self.frame(s).hw;
            let on = lat > z.lat.0 * width && lat < z.lat.1 * width;
            match z.does {
                Does::Belt(v) if on => along += v,
                Does::Bog(k) if on => top = top.min(k),
                Does::Wind(v) if on => side += v * gust(clock) * smooth(0., 12., a) * smooth(0., 12., b),
                _ => {}
            }
        }
        (along, side, top)
    }
    /// How machine `i` stands at `clock`.
    pub fn beat(&self, m: &Machine, clock: f32) -> Beat {
        let u = (clock / m.every + m.phase).rem_euclid(1.);
        // Seconds from the start of the cycle
        let t = u * m.every;
        let left = m.every - t;
        match m.act {
            Act::Stomp(_) => {
                // Raised for the first half, a rattle, then down with a bang
                let hold = m.every * 0.55;
                let on = smooth(hold, hold + 0.16, t) * smooth(0., 0.7, left);
                Beat { on, warn: smooth(hold - 0.7, hold, t) * (t < hold) as i32 as f32, live: t > hold && t < hold + 0.2, lat: m.d }
            }
            Act::Vent | Act::Flame => {
                let hold = m.every * 0.58;
                let on = smooth(hold, hold + 0.12, t) * smooth(0., 0.25, left);
                Beat { on, warn: smooth(hold - 0.9, hold, t) * (t < hold) as i32 as f32, live: on > 0.5, lat: m.d }
            }
            Act::Bolt => {
                let hold = m.every - 0.35;
                Beat { on: (t > hold) as i32 as f32 * smooth(0., 0.35, left), warn: smooth(hold - 1.4, hold, t) * (t < hold) as i32 as f32, live: t > hold && t < hold + 0.12, lat: m.d }
            }
            Act::Spring => Beat { on: 0., warn: 0., live: true, lat: m.d },
            Act::Cross => {
                // Crosses in the second half, at a steady 26 metres a second
                let run = t - m.every + 5.;
                let lat = (run - 2.5) * 26.;
                Beat { on: (run > 0.) as i32 as f32, warn: smooth(-1.6, 0., run) * (lat < 20.) as i32 as f32, live: run > 0., lat }
            }
        }
    }
    /// Lateral radius of a machine's reach.
    pub fn reach(m: &Machine) -> f32 {
        match m.act {
            Act::Stomp(w) => w,
            Act::Spring => SPRING_R,
            Act::Cross => CROSS.0,
            _ => VENT_R,
        }
    }
    /// Signed distance along the lap from `a` to `b`, taking the short way round.
    pub fn delta(&self, a: f32, b: f32) -> f32 {
        (b - a + self.len / 2.).rem_euclid(self.len) - self.len / 2.
    }
    pub fn frame(&self, s: f32) -> Frame {
        let x = s.rem_euclid(self.len) / self.ds;
        let i = x as usize % self.n;
        let (j, t) = ((i + 1) % self.n, x.fract());
        let tan = self.tan[i].lerp(self.tan[j], t).normalize();
        Frame {
            pos: self.pos[i].lerp(self.pos[j], t),
            tan,
            right: right_of(tan),
            hw: mix(self.hw[i], self.hw[j], t),
            bank: mix(self.bank[i], self.bank[j], t),
            curv: mix(self.curv[i], self.curv[j], t),
            grade: (self.pos[j].y - self.pos[i].y) / self.ds,
            rail: self.rail[i],
            line: mix(self.line[i], self.line[j], t),
            bridge: self.bridge[i],
        }
    }
    /// Slope of the hill around `s`, over a stretch long enough to change smoothly along the road.
    /// The faster the going, the further ahead it looks, so that a view easing towards it is not late.
    pub fn slope(&self, s: f32, speed: f32) -> f32 {
        let (a, b) = (s - 7. + 0.27 * speed, s + 7. + 0.27 * speed);
        (self.frame(b).pos.y - self.frame(a).pos.y) / (b - a)
    }
    /// Index of the sample at or before `s`.
    pub fn at(&self, s: f32) -> usize {
        (s.rem_euclid(self.len) / self.ds) as usize % self.n
    }
    /// If the road is missing at `s`, where it picks up again.
    pub fn past_gap(&self, s: f32) -> Option<f32> {
        let i = self.at(s);
        self.gap[i].then(|| {
            // Aim inside the first intact sample so rounding cannot put a rescue back in the gap.
            let end = (i..i + self.n).find(|k| !self.gap[k % self.n]).unwrap();
            (end as f32 + 0.5) * self.ds
        })
    }
    /// How far into a flight `s` is, and how far there is to go.
    pub fn flight(&self, s: f32) -> Option<(f32, f32)> {
        self.glides.iter().find_map(|&(a, l)| {
            let x = (s - a + 6.).rem_euclid(self.len) - 6.;
            (x < l).then_some((x, l - x))
        })
    }
    /// Under a roof.
    pub fn indoors(&self, s: f32) -> bool {
        self.course.as_ref().is_some_and(|c| c.line[self.at(s)].flags & crate::course::INDOOR != 0)
    }
    /// How much daylight reaches this far along: less and less behind the gates of a hall.
    pub fn daylight(&self, s: f32) -> f32 {
        self.course.as_ref().map_or(1., |c| c.line[self.at(s)].day)
    }
    /// Height above the road's line that a kart settles at in flight, hands off.
    pub fn cruise(&self, s: f32) -> f32 {
        self.flight(s).map_or(0., |(done, left)| mix(1., 2.4 + 5.2 * smooth(0., 40., done), smooth(0., 55., left)) * smooth(-6., 0., done))
    }
    pub fn hoop(&self, h: &(f32, f32, f32)) -> Vec3 {
        self.point(h.0, h.1) + Vec3::Y * (self.cruise(h.0) + 0.6 + h.2)
    }
    /// Half the width of open air to steer in.
    pub fn airspace(&self, s: f32) -> f32 {
        let f = self.frame(s);
        // There is only the road's own width to come down on
        f.hw + 0.2 + self.flight(s).map_or(0., |(done, left)| 13. * smooth(0., 35., done) * smooth(24., 70., left))
    }
    /// Where hazard `i` is at time `t`: s and lateral metres.
    pub fn mover(&self, i: usize, t: f32) -> (f32, f32) {
        let (s, a, r) = self.movers[i];
        (s, a * (t * r + i as f32 * 2.1).sin())
    }
    /// Track coordinates (s, lateral) near a known `hint`. Searching locally keeps
    /// karts on the right deck where the track crosses over itself.
    pub fn locate(&self, p: Vec3, hint: f32) -> (f32, f32) {
        if self.arena.is_some() {
            return (self.len / 2. - p.z, p.x);
        }
        let h = (hint.rem_euclid(self.len) / self.ds) as usize;
        let i = (0..25)
            .map(|k| (h + self.n + k - 12) % self.n)
            .min_by(|a, b| {
                let d = |i: usize| (self.pos[i] - p).with_y(0.).length_squared();
                d(*a).total_cmp(&d(*b))
            })
            .unwrap();
        let mut s = i as f32 * self.ds;
        for _ in 0..2 {
            let f = self.frame(s);
            // Stay in range on the inside of tight bends, where frames converge.
            s += (p - f.pos).dot(f.tan).clamp(-self.ds, self.ds);
        }
        let f = self.frame(s);
        (s.rem_euclid(self.len), (p - f.pos).dot(f.right))
    }
    /// Whether `s` is on a ramp that leads over a gap.
    pub fn runway(&self, s: f32) -> bool {
        self.ramps.iter().any(|r| (0. ..r.len).contains(&self.delta(r.s, s)) && self.gap[self.at(r.s + r.len + 3.)] && self.flight(r.s + r.len + 3.).is_none())
    }
    pub fn ramp_height(&self, s: f32, d: f32) -> f32 {
        for r in &self.ramps {
            let x = self.delta(r.s, s);
            if (0. ..r.len).contains(&x) && (d - r.lat).abs() < r.half {
                let t = x / r.len;
                return r.h * t * t * (1.5 - 0.5 * t);
            }
        }
        0.
    }
    /// Sea level once the leader has covered `laps` of `total`.
    pub fn sea(&self, laps: f32, total: f32) -> f32 {
        let (low, high) = self.def().tide;
        // Low for the first third, then two surges
        let x = laps / total.max(1.) * 3.;
        low + (high - low) * (0.52 * smooth(1., 1.3, x) + 0.48 * smooth(2., 2.3, x))
    }
    /// The part of a modelled road that a driver at `lat` can keep to at `s`.
    fn lanes(&self, c: &crate::course::Course, s: f32, lat: f32, tide: f32, hw: f32) -> (f32, f32) {
        let mut span = (-hw, hw);
        for m in c.marks("island") {
            let r = m.v[0] + 1.6;
            if self.delta(s, m.s).abs() < r + 3. {
                // Nobody squeezes past on the narrow side unless they are there already
                let tight = hw - m.d.abs() - r < 2.4 && (lat - m.d) * m.d.signum() < r;
                let left = if tight { m.d > 0. } else { lat < m.d };
                span = if left { (-hw, m.d - r) } else { (m.d + r, hw) };
            }
        }
        // Something long down the middle, with a way past on each side
        for m in c.marks("split") {
            if self.delta(m.s, s) > -14. && self.delta(s, m.v[0]) > -2. {
                let r = m.v[1] + 1.6;
                span = if lat < m.d { (-hw, m.d - r) } else { (m.d + r, hw) };
            }
        }
        // Low ground on the left, which the sea may cover
        for m in c.marks("low") {
            let (a, b) = (self.delta(m.s, s), self.delta(s, m.v[0]));
            if a > -8. && b > 0. {
                let deep = tide - self.ground(s, m.d - 4.).unwrap_or(9.);
                if deep > 0.3 {
                    span.0 = m.d + 1.9;
                } else if a > 8. && lat < m.d {
                    span.1 = m.d - 1.2;
                }
            }
        }
        span
    }
    /// Which side of a split to take, and other lateral limits, with the sea at `tide`.
    pub fn dry(&self, s: f32, lat: f32, tide: f32) -> (f32, f32) {
        let hw = self.frame(s).hw;
        if let Some(c) = &self.course {
            return self.lanes(c, s, lat, tide, hw);
        }
        (-hw, hw)
    }
    /// Wheels unfold over the first and last 16 metres, even in reverse.
    pub fn hover(&self, s: f32) -> f32 {
        self.hovers.iter().find_map(|&(a, b)| {
            (a..=b).contains(&s).then(|| smooth(0., 16., (s - a).min(b - s)))
        }).unwrap_or(0.)
    }
    /// Drivable surface height, or None over open air.
    pub fn ground(&self, s: f32, d: f32) -> Option<f32> {
        let f = self.frame(s);
        if self.course.is_some() {
            return self.bed(&f, s, d).map(|g| g.y + self.ramp_height(s, d));
        }
        if d.abs() > f.hw + self.shoulder + 0.6 || self.gap[self.at(s)] {
            return None;
        }
        Some(f.pos.y + d * f.bank + self.ramp_height(s, d))
    }
    /// The modelled ground at a spot on the road.
    fn bed(&self, f: &Frame, s: f32, d: f32) -> Option<crate::course::Floor> {
        let c = self.course.as_ref()?;
        if self.gap[self.at(s)] {
            return None;
        }
        let p = f.pos + f.right * d;
        c.floor(p.with_y(f.deck(d) + 3.)).filter(|g| g.y > f.deck(d) - 6.)
    }
    pub fn point(&self, s: f32, d: f32) -> Vec3 {
        let f = self.frame(s);
        if let Some(g) = self.bed(&f, s, d) {
            return (f.pos + f.right * d).with_y(g.y);
        }
        f.pos + f.right * d + Vec3::Y * (d * f.bank)
    }
    pub fn normal(&self, s: f32, d: f32) -> Vec3 {
        let f = self.frame(s);
        if let Some(c) = &self.course {
            return self.up(c.floor(f.pos.with_y(f.deck(d) + 3.) + f.right * d).map_or(f.pos, |g| (f.pos + f.right * d).with_y(g.y)), s, d);
        }
        let g = f.grade + (self.ramp_height(s + 0.4, d) - self.ramp_height(s, d)).max(0.) / 0.4;
        (f.right + Vec3::Y * f.bank).cross(f.tan + Vec3::Y * g).normalize()
    }
    /// Distance to the nearest centreline sample, and its index.
    pub fn nearest(&self, x: f32, z: f32) -> (f32, usize) {
        if let Some(a) = &self.arena {
            // As far past the half-width as it is past the walls
            let (hx, hz) = a.def.half;
            return ((x.abs() - hx).max(z.abs() - hz) + hx, self.at(self.len / 2. - z.clamp(-hz * 3.9, hz * 3.9)));
        }
        self.nearest_of(x, z, |_| true)
    }
    fn nearest_of(&self, x: f32, z: f32, ok: impl Fn(usize) -> bool) -> (f32, usize) {
        let (mut best, mut bi) = (f32::MAX, 0);
        // Coarse pass, then refine around the winner
        const STEP: usize = 8;
        let d = |i: usize| (self.pos[i].x - x).powi(2) + (self.pos[i].z - z).powi(2);
        for i in (0..self.n).step_by(STEP) {
            if d(i) < best && ok(i) {
                (best, bi) = (d(i), i);
            }
        }
        let slack = (best.sqrt() + STEP as f32 * self.ds).powi(2);
        for c in (0..self.n).step_by(STEP) {
            if d(c) < slack {
                for k in c + self.n - STEP..c + self.n + STEP {
                    let i = k % self.n;
                    if d(i) < best && ok(i) {
                        (best, bi) = (d(i), i);
                    }
                }
            }
        }
        (best.sqrt(), bi)
    }
    pub fn bounds(&self) -> (Vec2, Vec2) {
        if let Some(a) = &self.arena {
            return (-Vec2::from(a.def.half), Vec2::from(a.def.half));
        }
        self.pos.iter().fold((Vec2::MAX, Vec2::MIN), |(a, b), p| (a.min(p.xz()), b.max(p.xz())))
    }

    /// Scenery ground height. Under the road corridor it sinks out of sight.
    pub fn terrain(&self, x: f32, z: f32) -> f32 {
        if self.arena.is_some() {
            // The castle stands on a hill, with others beyond
            let (d, i) = self.nearest(x, z);
            let out = d - self.hw[i];
            let far = fbm(x * 0.008 + 40., z * 0.008 - 40., 4, 0);
            return -1.4 - 15. * smooth(4., 60., out) + 6. * (fbm(x * 0.03, z * 0.03, 3, 0) - 0.5) * smooth(8., 40., out) + 95. * far * smooth(90., 260., out);
        }
        if let Some(c) = &self.course {
            return c.land(x, z).map_or(-8., |l| l[0]);
        }
        -8.
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn tracks_are_sane() {
        for i in 0..TRACKS.len() {
            let t = Track::new(i);
            assert!((900. ..1800.).contains(&t.len), "{} {}", t.def().name, t.len);
            let tight = t.curv.iter().fold(0f32, |a, c| a.max(c.abs()));
            assert!(tight < 1. / (t.hw[0] + t.shoulder + 1.), "{} min radius {}", t.def().name, 1. / tight);
            // Separate parts of the track may only come close if well apart vertically.
            for a in 0..t.n {
                for b in (a + 30)..t.n {
                    if t.delta(a as f32 * t.ds, b as f32 * t.ds).abs() < 45. {
                        continue;
                    }
                    let gap = (t.pos[a] - t.pos[b]).with_y(0.).length();
                    let need = t.hw[a] + t.hw[b] + 2. * t.shoulder + 3.;
                    assert!(
                        gap > need || (t.pos[a].y - t.pos[b].y).abs() > 9.,
                        "{} {a} {b} gap {gap}",
                        t.def().name
                    );
                }
            }
        }
    }

    #[test]
    fn features_leave_room_to_race() {
        let mut bad = vec![];
        for i in 0..TRACKS.len() {
            let t = Track::new(i);
            let name = t.def().name;
            for (s, d) in &t.blocks {
                if t.frame(*s).hw - d.abs() - BLOCK_R <= 2.5 {
                    bad.push(format!("{name}: no way past the block at {s}"));
                }
                if let Some(r) = t.ramps.iter().find(|r| t.delta(r.s, *s).abs() <= 30.) {
                    bad.push(format!("{name}: the block at {s} is too near the ramp at {}", r.s));
                }
            }
            for g in (0..t.n).filter(|g| t.gap[*g] && !t.gap[g - 1]) {
                let s = (g as f32 + 0.1) * t.ds;
                let r = t.ramps.iter().find(|r| (0. ..4.).contains(&t.delta(r.s + r.len, s)));
                assert!(r.is_some_and(|r| r.half >= t.frame(s).hw + t.shoulder - 0.3), "{name}: gap at {s} has no full-width ramp");
                assert!(!t.gap[t.at(t.past_gap(s).unwrap())]);
            }
        }
        assert!(bad.is_empty(), "{bad:#?}");
    }

    #[test]
    fn nearest_matches_brute_force() {
        let t = Track::new(4);
        let mut r = Rng::new(8);
        for _ in 0..3000 {
            let (x, z) = (r.range(-400., 400.), r.range(-400., 400.));
            let slow = t.pos.iter().map(|p| Vec2::new(p.x - x, p.z - z).length()).fold(f32::MAX, f32::min);
            assert!((t.nearest(x, z).0 - slow).abs() < 1e-3);
        }
    }

    #[test]
    fn locate_round_trips() {
        for i in 0..TRACKS.len() {
            let t = Track::new(i);
            for k in 0..400 {
                let s = t.len * k as f32 / 400.;
                let d = ((k % 13) as f32 - 6.) * 0.9;
                let (s2, d2) = t.locate(t.point(s, d), s + 5.);
                assert!(t.delta(s, s2).abs() < 0.4 && (d - d2).abs() < 0.2, "{i} {s} {d} -> {s2} {d2}");
                let up = t.normal(s, d);
                // Banks may be steep, but never walls
                assert!(up.y > 0.6, "{i} {s} {d}: {up}");
            }
        }
    }

    #[test]
    fn the_tide_takes_the_low_road() {
        let t = Track::new(0);
        assert!(t.sea(0.9, 3.) < t.sea(1.6, 3.) && t.sea(1.6, 3.) < t.sea(2.6, 3.));
        for m in t.course.iter().flat_map(|c| c.marks("low")) {
            let s = m.s + t.delta(m.s, m.v[0]) / 2.;
            let (low, high) = (t.ground(s, m.d - 4.).unwrap(), t.ground(s, m.d + 4.).unwrap());
            assert!(t.sea(0., 3.) < low, "dry at first");
            assert!((-1. ..0.5).contains(&(t.sea(1.5, 3.) - low)), "at the edge in the middle: {}", t.sea(1.5, 3.) - low);
            assert!(t.sea(2.5, 3.) - low > 0.3 && t.sea(2.5, 3.) < high - 0.2, "deep at the end, with a way past: {low} {high}");
        }
        // Nothing else gets wet
        for i in 0..t.n {
            let s = i as f32 * t.ds;
            let low = t.course.as_ref().is_some_and(|c| c.marks("low").any(|m| t.delta(m.s, s) > -24. && t.delta(s, m.v[0]) > -24.));
            if !low {
                for d in [-1., 0., 1.] {
                    let Some(y) = t.ground(s, d * (t.hw[i] + t.shoulder)) else { continue };
                    assert!(y > t.sea(3., 3.) + 0.1, "{} floods: {y}", i as f32 / t.n as f32);
                }
            }
        }
    }

    #[test]
    fn nothing_solid_stands_in_the_way_of_a_flight() {
        for i in 0..TRACKS.len() {
            let t = Track::new(i);
            for &(a, l) in &t.glides {
                let mut worst = (f32::MAX, 0., 0.);
                for k in 0..(l / 2.) as usize {
                    let s = a + 2. * k as f32;
                    let w = t.airspace(s);
                    for j in -8..=8 {
                        let d = w * j as f32 / 8.;
                        let p = t.point(s, d);
                        // The lowest that a diving kart gets
                        let low = t.pos[t.at(s)].y + (t.cruise(s) - 4.4 * smooth(4., 35., s - a) * smooth(10., 55., a + l - s)).max(0.);
                        let room = low - t.terrain(p.x, p.z);
                        if room < worst.0 {
                            worst = (room, (s - a) / l, d);
                        }
                    }
                }
                println!("{:14} least room {:.1} m at {:.2} of the flight, {:.1} m across", t.def().name, worst.0, worst.1, worst.2);
                assert!(worst.0 > 0.5, "{}", t.def().name);
            }
        }
    }

    #[test]
    fn passing_lanes_have_smooth_edges_and_room_for_the_grid() {
        for i in 0..TRACKS.len() {
            let t = Track::new(i);
            let name = t.def().name;
            for j in 0..t.n {
                let change = (t.hw[j] - t.hw[(j + 1) % t.n]).abs() / t.ds;
                assert!(change < 0.3, "{name} abrupt edge at {j}: {change}");
            }
            for slot in 0..crate::race::FIELD {
                let (back, lat) = grid_slot(slot);
                assert!(t.frame(-back).hw > lat.abs() + 1.65 && !t.gap[t.at(-back)], "{name}");
            }
            for &(s, d) in &t.pads {
                for j in 0..=5 {
                    let q = s + j as f32;
                    assert!(!t.gap[t.at(q)] && t.frame(q).hw >= d.abs() + 1.9, "{name} pad at {s}");
                }
            }
        }
    }

    #[test]
    fn authored_pickups_are_reachable() {
        let mut bad = vec![];
        for i in 0..TRACKS.len() {
            let t = Track::new(i);
            assert!(t.boxes.len() >= 16 && t.pads.len() >= 4);
            for &(s, d, _) in &t.hoops {
                assert!(t.flight(s).is_some() && d.abs() + HOOP_R <= t.airspace(s), "{} hoop at {s}", t.def().name);
            }
            for &(s,d) in &t.boxes {
                if s >= t.len || (t.gap[t.at(s)] && t.flight(s).is_none())
                    || t.ramp_height(s,d) > 0.
                    || t.pads.iter().any(|p| (p.0+2.5-s).abs()<5. && (p.1-d).abs()<2.95)
                    || t.blocks.iter().any(|p| (p.0-s).abs()<8.)
                    || t.machines.iter().any(|m| (m.s-s).abs()<9.)
                    || t.movers.iter().any(|p| (p.0-s).abs()<9.) {
                    bad.push(format!("{} at {s}m, lateral {d}",t.def().name));
                }
            }
        }
        assert!(bad.is_empty(), "{bad:#?}");
    }

    /// Everything on a lap that asks something of the driver, in order. The flag marks what can hurt.
    fn beats(t: &Track) -> Vec<(f32, bool, String)> {
        let mut v: Vec<(f32, bool, String)> = vec![];
        v.extend(t.blocks.iter().map(|b| (b.0, true, "block".into())));
        v.extend(t.movers.iter().map(|m| (m.0, true, "mover".into())));
        v.extend(t.machines.iter().map(|m| (m.s, m.act != Act::Spring, format!("{:?}", m.act))));
        v.extend(t.zones.iter().map(|z| (z.from, matches!(z.does, Does::Wind(_)), format!("{:?}", z.does))));
        v.extend(t.ramps.iter().map(|r| (r.s, false, "ramp".into())));
        v.extend(t.hoops.iter().map(|h| (h.0, false, "hoop".into())));
        v.extend(t.hovers.iter().map(|h| (h.0, false, "hover".into())));
        for i in 0..t.n {
            let was = (i + t.n - 1) % t.n;
            let s = i as f32 * t.ds;
            if t.gap[i] && !t.gap[was] && t.flight(s).is_none() { v.push((s, true, "gap".into())); }
            if t.ice[i] && !t.ice[was] { v.push((s, true, "ice".into())); }
            if t.curv[i].abs() > 0.018 && t.curv[was].abs() <= 0.018 { v.push((s, false, "bend".into())); }
        }
        v.sort_by(|a, b| a.0.total_cmp(&b.0));
        v
    }

    /// The run home always has something left to decide, clear of the starting
    /// grid, and nothing solid hides just past a tight corner.
    #[test]
    fn laps_are_paced() {
        let mut bad = vec![];
        for i in 0..TRACKS.len() {
            let t = Track::new(i);
            let name = t.def().name;
            let v = beats(&t);
            println!("{name} {:.0} m: {}", t.len, v.iter().map(|b| format!("{:.0} {}{}", b.0, b.2, if b.1 { "!" } else { "" })).collect::<Vec<_>>().join(", "));
            let rest = t.len - v.last().unwrap().0;
            if rest > 150. {
                bad.push(format!("{name}: nothing happens in the last {rest:.0} m"));
            }
            let grid = t.len - grid_slot(crate::race::FIELD - 1).0 - 4.;
            for b in v.iter().filter(|b| b.1) {
                if b.0 > grid {
                    bad.push(format!("{name}: {} at {:.0} m stands on the grid", b.2, b.0));
                }
                // How far the road turns in the last second or so before it
                let turn = (0..30).map(|j| t.curv[t.at(b.0 - j as f32 * t.ds)] * t.ds).sum::<f32>().to_degrees();
                let solid = b.2 == "block" || b.2 == "mover" || b.2.starts_with("Stomp") || b.2 == "Flame";
                if solid && turn.abs() > 50. {
                    bad.push(format!("{name}: {} at {:.0} m hides behind a {turn:.0} degree bend", b.2, b.0));
                }
            }
        }
        assert!(bad.is_empty(), "{bad:#?}");
    }

    #[test]
    fn coins_lie_within_reach() {
        for i in 0..TRACKS.len() {
            let t = Track::new(i);
            println!("{:14} {} coins over {:.0} m", TRACKS[i].name, t.coins.len(), t.len);
            assert!((24..90).contains(&t.coins.len()), "{} has {} coins", TRACKS[i].name, t.coins.len());
            for &(s, d, up) in &t.coins {
                assert!(t.flight(s).is_some() || t.ground(s, d).is_some_and(|g| (g - t.point(s, d).y - up).abs() < 0.5), "{} coin at {s} {d}", TRACKS[i].name);
            }
        }
    }
}
