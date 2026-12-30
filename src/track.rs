//! Track centrelines, and the queries that physics, AI and scenery share.
use crate::util::*;
use bevy::prelude::*;

/// Control point: x, z, height, half-width, has guard rail.
pub type Cp = (f32, f32, f32, f32, bool);

/// A corner on the map: x, z, how wide it is rounded in metres, and height.
pub type Corner = (f32, f32, f32, f32);

/// One piece of a lap, once its corners are rounded.
#[derive(Clone, Copy, Debug)]
enum Seg {
    /// Straight on: metres, and the height it ends at.
    S(f32, f32),
    /// A bend: radius, radians (right is positive), and the height it ends at.
    C(f32, f32, f32),
}

/// The line a track follows.
#[derive(Clone, Copy)]
pub enum Path {
    /// Control points to curve through, and a scale for x and z.
    Points(f32, &'static [Cp]),
    /// Corners joined by straights, and a scale for x and z. The lap starts halfway between the last
    /// corner and the first. An `at` then counts pieces: 0 is the run to the first corner, 1 that
    /// corner, 2 the next straight, so 4.5 is halfway from the second corner to the third.
    Corners(f32, &'static [Corner]),
}

/// Places (`at`) are 0..1 around the lap, or count segments on a `Path::Corners`;
/// `lat` is -1..1 across the road.
#[derive(Clone, Copy)]
pub struct RampDef {
    pub at: f32,
    pub lat: f32,
    /// Half-width in metres. FULL spans the whole road.
    pub half: f32,
    pub len: f32,
    pub h: f32,
}
pub const FULL: f32 = 99.;
/// The usual ramps: into a flight, over a gap, and a small one to one side for tricks.
pub const fn launch(at: f32) -> RampDef {
    RampDef { at, lat: 0., half: FULL, len: 11., h: 2.6 }
}
pub const fn jump(at: f32) -> RampDef {
    RampDef { at, lat: 0., half: FULL, len: 10., h: 2.2 }
}
pub const fn kicker(at: f32, lat: f32) -> RampDef {
    RampDef { at, lat, half: 3., len: 9., h: 1.8 }
}

/// Something rolling from side to side: place, reach across the road, and speed.
pub type Mover = (f32, f32, f32);

/// A stretch whose lower ground the tide covers.
#[derive(Clone, Copy)]
pub struct Tidal {
    pub from: f32,
    pub to: f32,
    pub kind: Low,
    /// How far the low ground sits beneath the road.
    pub drop: f32,
}
#[derive(Clone, Copy, PartialEq)]
pub enum Low {
    /// Split by a wall: high on the left, low on the right.
    Right,
    /// A raised causeway with low ground on both sides.
    Sides,
}
/// Half the thickness of the wall in a split road, and where it stands.
pub const WALL: f32 = 1.1;
pub const WALL_AT: f32 = 0.8;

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
pub const fn zone(from: f32, to: f32, lat: (f32, f32), does: Does) -> Zone {
    Zone { from, to, lat, does }
}

/// Something that acts on a beat, so it can be learned.
#[derive(Clone, Copy)]
pub struct MachineDef {
    pub at: f32,
    pub lat: f32,
    pub act: Act,
    /// Seconds between turns, and how far through one it starts, 0..1.
    pub every: f32,
    pub phase: f32,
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
pub const fn machine(at: f32, lat: f32, act: Act, every: f32, phase: f32) -> MachineDef {
    MachineDef { at, lat, act, every, phase }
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

/// The lie of the land beside the road.
#[derive(Clone, Copy, PartialEq)]
pub enum Land {
    /// Hills inland, falling to a sea outside the lap. `cliffs` is the road height where they start.
    Coast { cliffs: f32 },
    /// Stepped mesas this high.
    Mesas(f32),
    /// Ridged peaks this high.
    Ridges(f32),
    /// Hummocks around pools at this level, with hills on the horizon.
    Pools(f32),
    /// Soft hills: height inside the lap, and outside it.
    Hills(f32, f32),
    /// Long dunes this high.
    Dunes(f32),
    /// Every road on its own islands, above a sea bed this deep.
    Islands(f32),
    /// Craters, with a rim of mountains this high.
    Craters(f32),
    /// Jagged walls close to the road, this high.
    Gorge(f32),
    /// Level ground, as in a town or hall.
    Flat,
    /// Nothing at all below.
    Void,
}

pub struct TrackDef {
    pub name: &'static str,
    pub blurb: &'static str,
    pub path: Path,
    pub land: Land,
    /// How it looks, and what is built beside it.
    pub look: &'static crate::look::Look,
    pub place: fn(&mut crate::ctx::Ctx),
    pub tune: crate::audio::Tune,
    /// Half-width of a `Path::Corners`, and stretches that differ: from, to, half-width.
    pub width: f32,
    pub widths: &'static [(f32, f32, f32)],
    /// Apex distance in metres, reward, entry challenge and divider model.
    pub shortcut: Option<(f32, Route, Entry, &'static str)>,
    /// Magnetic lanes in metres from the grid, with signed rise per lateral metre.
    pub hover: &'static [(f32, f32, f32)],
    /// Stretches without a guard rail.
    pub open: &'static [(f32, f32)],
    pub shoulder: f32,
    /// How hard bends are banked.
    pub steep: f32,
    /// Share of normal gravity.
    pub gravity: f32,
    pub ramps: &'static [RampDef],
    /// Metres from the start, then fraction of local half-width or box formation.
    pub pads: &'static [(f32, f32)],
    pub boxes: &'static [(f32, Lineup)],
    /// Solid ornaments standing in the road.
    pub blocks: &'static [(f32, f32)],
    pub movers: &'static [Mover],
    /// Hazard mesh and scale, independent of other courses using the same pack.
    pub mover_model: (&'static str, f32),
    pub machines: &'static [MachineDef],
    pub zones: &'static [Zone],
    /// Missing road: where, and how many metres.
    pub gaps: &'static [(f32, f32)],
    /// Flights: the glider ramp they leave from, and where the road picks up again.
    pub glides: &'static [(f32, f32)],
    /// Boost hoops hung along a flight: where, how far across, and metres above the usual line.
    pub hoops: &'static [(f32, f32, f32)],
    /// Slippery stretches, from and to.
    pub ice: &'static [(f32, f32)],
    /// Raised decks: from, to, and the drop beneath in metres.
    pub bridges: &'static [(f32, f32, f32)],
    /// Places the road runs through the inside of, in metres from the start.
    pub halls: &'static [crate::halls::Hall],
    /// Set-piece arches over the road.
    pub arches: &'static [f32],
    /// Stretches of road laid with the look's second (1) or third (2) surface, and paved stretches with towns beside them.
    pub surf: &'static [(f32, f32, u8)],
    pub paved: &'static [(f32, f32)],
    pub tidal: &'static [Tidal],
    /// Level of the look's liquid at low and high tide.
    pub tide: (f32, f32),
    /// An open floor for battles instead of a road.
    pub arena: Option<&'static crate::arena::ArenaDef>,
}
/// What a track has unless it says otherwise.
pub const BASE: TrackDef = TrackDef {
    name: "",
    blurb: "",
    path: Path::Corners(1., &[]),
    land: Land::Flat,
    look: &crate::look::BASE,
    place: |_| {},
    tune: crate::audio::BASE_TUNE,
    width: 8.5,
    widths: &[],
    shortcut: None,
    hover: &[],
    open: &[],
    shoulder: 4.,
    steep: 5.,
    gravity: 1.,
    ramps: &[],
    pads: &[],
    boxes: &[],
    blocks: &[],
    movers: &[],
    mover_model: ("mover", 1.),
    machines: &[],
    zones: &[],
    gaps: &[],
    glides: &[],
    hoops: &[],
    ice: &[],
    bridges: &[],
    halls: &[],
    arches: &[],
    surf: &[],
    paved: &[],
    tidal: &[],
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

#[derive(Clone, Copy, Debug, PartialEq)]
pub enum Route {
    Cache,
    Dash,
    Vault,
}

/// Longitudinal offsets in metres and lateral positions in road half-widths.
/// A split leaves the centre free for a pad. The half-rows leave a whole lane.
#[derive(Clone, Copy, Debug)]
pub enum Lineup { Left, Right, Split, Sweep }

impl Lineup {
    fn slots(self) -> &'static [(f32, f32)] {
        match self {
            Self::Left => &[(-3., -0.76), (0., -0.41), (3., -0.06)],
            Self::Right => &[(-3., 0.76), (0., 0.41), (3., 0.06)],
            Self::Split => &[(-3., -0.76), (-3., 0.76), (2., -0.41), (2., 0.41)],
            Self::Sweep => &[(-6., -0.72), (-2., -0.24), (2., 0.24), (6., 0.72)],
        }
    }
}

#[derive(Clone, Copy, Debug, PartialEq)]
pub enum Entry { Needle, Soft, Gust }

/// The narrow path follows the inside radius of a bend. Both paths use the
/// same progress samples, so there is no checkpoint skip when they rejoin.
#[derive(Clone, Copy, Debug)]
pub struct Cut {
    pub route: Route,
    pub entry: Entry,
    pub ornament: &'static str,
    pub s: f32,
    pub side: f32,
}
impl Cut {
    pub fn center(self) -> f32 { self.side * 8.8 }
    pub fn divider(self) -> f32 { self.side * 4.8 }
    pub fn half(self, s: f32) -> f32 {
        let dist = (s - self.s).abs();
        let pinch = if self.entry == Entry::Needle { 1.18 * smooth(14., 4., dist) } else { 0. };
        (0.94 + pinch) * smooth(19., 14., dist)
    }
}

#[derive(Resource, Clone)]
pub struct Track {
    pub index: usize,
    pub arena: Option<crate::arena::Arena>,
    pub cut: Option<Cut>,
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
    pub tidal: Vec<Tidal>,
    /// From and to in metres, and which surface.
    pub surf: Vec<(f32, f32, u8)>,
    pub paved: Vec<(f32, f32)>,
    pub gravity: f32,
    /// Where each segment of a `Path::Corners` starts, as a fraction of the lap.
    pub starts: Vec<f32>,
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

fn blur(v: &[f32], r: usize) -> Vec<f32> {
    let n = v.len();
    (0..n)
        .map(|i| (0..=2 * r).map(|k| v[(i + n + k - r) % n]).sum::<f32>() / (2 * r + 1) as f32)
        .collect()
}

/// Whether fraction `x` lies in a stretch, which may run over the finish line.
fn within(x: f32, a: f32, b: f32) -> bool {
    if a <= b { (a..b).contains(&x) } else { x >= a || x < b }
}

/// Points along a line, closely spaced: place, half-width and rail.
struct Line {
    pts: Vec<(Vec4, bool)>,
    /// Where each segment starts, as a fraction of the lap.
    starts: Vec<f32>,
}

/// Catmull-Rom through control points.
fn curve(scale: f32, cps: &[Cp]) -> Line {
    let m = cps.len();
    let p = |i: usize| {
        let c = cps[i % m];
        Vec4::new(c.0 * scale, c.2, c.1 * scale, c.3)
    };
    let mut pts = vec![];
    for i in 0..m {
        let (a, b, c, e) = (p(i + m - 1), p(i), p(i + 1), p(i + 2));
        for k in 0..64 {
            let t = k as f32 / 64.;
            let v = 0.5 * (2. * b + (c - a) * t + (2. * a - 5. * b + 4. * c - e) * t * t + (3. * b - a - 3. * c + e) * t * t * t);
            pts.push((v, cps[i].4));
        }
    }
    Line { pts, starts: vec![] }
}

/// The straights and bends between corners.
fn round_off(scale: f32, corners: &[Corner]) -> Vec<Seg> {
    let n = corners.len();
    let p = |i: usize| Vec2::new(corners[i % n].0, corners[i % n].1) * scale;
    // How far each bend turns, and how much of the straights it uses up
    let bend: Vec<(f32, f32)> = (0..n)
        .map(|i| {
            let a = (p(i) - p(i + n - 1)).angle_to(p(i + 1) - p(i));
            (a, corners[i].2 * (a.abs() / 2.).tan())
        })
        .collect();
    let first = p(n - 1).distance(p(0)) / 2.;
    let mut out = vec![];
    for i in 0..n {
        let run = if i == 0 { first } else { p(i - 1).distance(p(i)) - bend[i - 1].1 };
        out.push(Seg::S((run - bend[i].1).max(6.), corners[i].3));
        out.push(Seg::C(corners[i].2, bend[i].0, corners[i].3));
    }
    out.push(Seg::S((first - bend[n - 1].1).max(6.), (corners[n - 1].3 + corners[0].3) / 2.));
    out
}

/// Follow straights and bends, easing in and out and stretching the straights until the ends meet.
fn turns(segs: &[Seg], d: &TrackDef) -> Line {
    let turn: f32 = segs.iter().map(|s| if let Seg::C(_, a, _) = s { *a } else { 0. }).sum();
    let mut lens: Vec<f32> = segs.iter().map(|s| match *s { Seg::S(l, _) => l, Seg::C(r, a, _) => r * a.abs() }).collect();
    let mut starts = vec![];
    let mut line: Vec<Vec2> = vec![];
    for round in 0..12 {
        let total: f32 = lens.iter().sum();
        let n = total.round().max(8.) as usize;
        let step = total / n as f32;
        // Heading at every metre, eased in and out of the bends
        let mut head = Vec::with_capacity(n);
        let (mut k, mut from, mut base) = (0, 0., 0.);
        starts = vec![0.];
        for i in 0..n {
            let s = (i as f32 + 0.5) * step;
            while k + 1 < segs.len() && s > from + lens[k] {
                from += lens[k];
                starts.push(from / total);
                if let Seg::C(_, a, _) = segs[k] {
                    base += a;
                }
                k += 1;
            }
            head.push(base + if let Seg::C(_, a, _) = segs[k] { a * (s - from) / lens[k] } else { 0. });
        }
        const EASE: usize = 9;
        let soft: Vec<f32> = (0..n)
            .map(|i| {
                (0..=2 * EASE)
                    .map(|j| {
                        let q = i as isize + j as isize - EASE as isize;
                        head[q.rem_euclid(n as isize) as usize] + turn * q.div_euclid(n as isize) as f32
                    })
                    .sum::<f32>()
                    / (2 * EASE + 1) as f32
            })
            .collect();
        let mut p = Vec2::ZERO;
        line = soft
            .iter()
            .map(|h| {
                let q = p;
                p += Vec2::from_angle(*h) * step;
                q
            })
            .collect();
        if round == 11 || p.length() < 0.05 {
            // Share out whatever is left
            for (i, q) in line.iter_mut().enumerate() {
                *q -= p * i as f32 / n as f32;
            }
            break;
        }
        // The smallest stretch of the straights, in proportion to their length, that closes the gap
        let mut heading = 0f32;
        let mut dirs = vec![];
        for s in segs {
            dirs.push(if let Seg::S(..) = s { Vec2::from_angle(heading) } else { Vec2::ZERO });
            if let Seg::C(_, a, _) = s {
                heading += a;
            }
        }
        let m = dirs.iter().zip(&lens).fold(Mat2::ZERO, |m, (d, l)| m + Mat2::from_cols(*d * d.x, *d * d.y) * *l);
        let k = m.inverse() * -p;
        for (l, d) in lens.iter_mut().zip(&dirs) {
            if *d != Vec2::ZERO {
                *l = (*l * (1. + d.dot(k)).max(0.3)).max(6.);
            }
        }
    }
    starts.resize(segs.len(), 1.);
    let n = line.len();
    let at = |a: f32| place(&starts, a);
    // Heights are given at the end of each segment
    let ends: Vec<f32> = segs.iter().map(|s| match *s { Seg::S(_, y) => y, Seg::C(_, _, y) => y }).collect();
    let high: Vec<f32> = (0..n)
        .map(|i| {
            let x = i as f32 / n as f32;
            let k = starts.iter().rposition(|a| *a <= x).unwrap();
            let to = starts.get(k + 1).copied().unwrap_or(1.);
            mix(ends[(k + ends.len() - 1) % ends.len()], ends[k], (x - starts[k]) / (to - starts[k]).max(1e-5))
        })
        .collect();
    let high = blur(&blur(&high, 10), 7);
    let wide: Vec<f32> = (0..n)
        .map(|i| d.widths.iter().find(|w| within(i as f32 / n as f32, at(w.0), at(w.1))).map_or(d.width, |w| w.2))
        .collect();
    let wide = blur(&blur(&wide, 15), 9);
    // Keep the runway and touchdown at their authored clearance. Ease the
    // passing lanes back in only once the kart is clear of the jump.
    let runways = d.glides.iter().map(|&(a, b)| (at(a), at(b)))
        .chain(d.gaps.iter().map(|&(a, metres)| (at(a), at(a) + (metres + 12.) / n as f32)))
        .collect::<Vec<_>>();
    let pts = (0..n)
        .map(|i| {
            let u = i as f32 / n as f32;
            let clearance = runways.iter().map(|&(a, b)| (a - u).max(u - b) * n as f32).fold(f32::INFINITY, f32::min);
            let width = mix(d.width, wide[i], smooth(12., 44., clearance));
            let open = d.open.iter().any(|o| within(i as f32 / n as f32, at(o.0), at(o.1)));
            (Vec4::new(line[i].x, high[i], line[i].y, width), !open)
        })
        .collect();
    Line { pts, starts }
}

/// Turn an `at` that counts segments into a fraction of the lap.
fn place(starts: &[f32], at: f32) -> f32 {
    if starts.is_empty() {
        return at;
    }
    let k = (at.max(0.) as usize).min(starts.len() - 1);
    mix(starts[k], starts.get(k + 1).copied().unwrap_or(1.), at - k as f32).rem_euclid(1.)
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
        let Line { pts: mut dense, starts } = match d.path {
            Path::Points(k, cps) => curve(k, cps),
            Path::Corners(k, c) => turns(&round_off(k, c), d),
        };
        dense.push(dense[0]);
        let mut cum = vec![0.];
        for w in dense.windows(2) {
            cum.push(cum.last().unwrap() + (w[1].0.xyz() - w[0].0.xyz()).with_y(0.).length());
        }
        let len = *cum.last().unwrap();
        let n = (len / DS).round() as usize;
        let ds = len / n as f32;
        let (mut pos, mut hw, mut rail) = (vec![], vec![], vec![]);
        let mut j = 0;
        for i in 0..n {
            let s = i as f32 * ds;
            while cum[j + 1] < s {
                j += 1;
            }
            let v = dense[j].0.lerp(dense[j + 1].0, (s - cum[j]) / (cum[j + 1] - cum[j]).max(1e-6));
            pos.push(v.xyz());
            hw.push(v.w);
            rail.push(dense[j].1);
        }
        let ys = blur(&pos.iter().map(|p| p.y).collect::<Vec<_>>(), 6);
        for (p, y) in pos.iter_mut().zip(ys) {
            p.y = y;
        }
        let tan: Vec<Vec3> =
            (0..n).map(|i| (pos[(i + 1) % n] - pos[(i + n - 1) % n]).with_y(0.).normalize()).collect();
        let curv: Vec<f32> = blur(
            &(0..n)
                .map(|i| (tan[(i + 1) % n] - tan[(i + n - 1) % n]).dot(right_of(tan[i])) / (2. * ds))
                .collect::<Vec<_>>(),
            4,
        );
        // From here on, places are fractions of the lap
        let w = |a: f32| place(&starts, a);
        let tidal: Vec<Tidal> = d.tidal.iter().map(|t| Tidal { from: w(t.from), to: w(t.to), ..*t }).collect();
        // Split and tidal stretches lie flat, so the water meets them evenly
        let flat = |i: usize| tidal.iter().any(|w| (w.from - 0.02..w.to + 0.02).contains(&(i as f32 / n as f32)));
        let mut bank = blur(&(0..n).map(|i| if flat(i) { 0. } else { (-curv[i] * d.steep).clamp(-0.26, 0.26) }).collect::<Vec<_>>(), 6);
        let line = blur(
            &(0..n).map(|i| if flat(i) { 0. } else { (curv[i] * 40.).clamp(-1., 1.) * hw[i] * 0.55 }).collect::<Vec<_>>(),
            10,
        );
        let at = |f: f32| (f * n as f32) as usize % n;
        // Flights and gaps bring their own ramps unless they are given one
        let mut ramps: Vec<RampDef> = d.ramps.iter().map(|r| RampDef { at: w(r.at), ..*r }).collect();
        let near = |ramps: &[RampDef], f: f32| ramps.iter().any(|r| (r.at - f).abs() * len < 16. && r.half > 50.);
        let flights: Vec<(f32, f32)> = d.glides.iter().map(|g| (w(g.0), w(g.1))).collect();
        for g in &flights {
            if !near(&ramps, g.0) {
                ramps.push(launch(g.0));
            }
        }
        // Fade out crossfall at touchdown. Otherwise the raised edge of a banked
        // landing can protrude above the lowest dive path on the outside.
        for &(_, end) in &flights {
            for (i, slope) in bank.iter_mut().enumerate() {
                *slope *= smooth(4., 32., (i as f32 * ds - end * len).abs());
            }
        }
        // The entire deck (including the kerbs and collision surface) rolls
        // gradually after the entry gate and levels out before the exit.
        for &(start, end, slope) in d.hover {
            for (i, b) in bank.iter_mut().enumerate() {
                let s = i as f32 * ds;
                *b = mix(*b, slope, smooth(0., 68., (s - start).min(end - s)));
            }
        }
        let gaps: Vec<(f32, f32)> = d.gaps.iter().map(|g| (w(g.0), g.1)).collect();
        for g in &gaps {
            if !near(&ramps, g.0) {
                ramps.push(jump(g.0));
            }
        }
        let end = |r: &RampDef| r.at + (r.len + 0.6) / len;
        let last = |a: f32| ramps.iter().filter(|r| r.half > 50.).map(end).min_by(|x, y| (x - a).abs().total_cmp(&(y - a).abs())).unwrap();
        let glides: Vec<(f32, f32)> = flights.iter().map(|&(a, b)| (last(a), b)).collect();
        let spans = |v: &[(f32, f32)]| -> Vec<bool> { (0..n).map(|i| v.iter().any(|r| within(i as f32 / n as f32, r.0, r.1))).collect() };
        // A gap opens where its ramp ends
        let gap = spans(&gaps.iter().map(|&(f, m)| (last(f), last(f) + m / len)).chain(glides.iter().copied()).collect::<Vec<_>>());
        let bridges: Vec<(f32, f32, f32)> = d.bridges.iter().map(|b| (w(b.0), w(b.1), b.2)).collect();
        let hoops = if d.hoops.is_empty() {
            glides.iter().flat_map(|&(a, b)| [(0.27, -0.7, 0.4), (0.44, 0.75, 1.8), (0.62, -0.5, -1.), (0.79, 0.3, 0.)].map(|h| (mix(a, b, h.0), h.1, h.2))).collect()
        } else {
            d.hoops.iter().map(|h| (w(h.0), h.1, h.2)).collect::<Vec<_>>()
        };
        let machines: Vec<Machine> = d.machines.iter().map(|m| Machine { s: w(m.at) * len, d: m.lat * hw[at(w(m.at))], act: m.act, every: m.every, phase: m.phase }).collect();
        let blocks: Vec<(f32, f32)> = d.blocks.iter().map(|&(f, l)| (w(f) * len, l * hw[at(w(f))])).collect();
        let movers: Vec<Mover> = d.movers.iter().map(|&(f, a, r)| (w(f) * len, a * hw[at(w(f))], r)).collect();
        let pads = d.pads.iter().map(|&(s, lat)| (s, lat * hw[at(s / len)])).collect();
        let mut t = Self {
            index,
            arena: None,
            cut: None,
            coins: vec![],
            shoulder: d.shoulder,
            n,
            ds,
            len,
            ramps: ramps
                .iter()
                .map(|r| Ramp { s: r.at * len, lat: r.lat * hw[at(r.at)], half: r.half.min(hw[at(r.at)] + d.shoulder), len: r.len, h: r.h })
                .collect(),
            pads,
            boxes: vec![],
            blocks,
            movers,
            machines,
            zones: d.zones.iter().map(|z| Zone { from: w(z.from) * len, to: w(z.to) * len, ..*z }).collect(),
            gap,
            hoops: hoops.iter().map(|&(f, l, y)| (f * len, l * hw[at(f)], y)).collect(),
            glides: glides.iter().map(|&(a, b)| (a * len, (b - a) * len)).collect(),
            loose: vec![],
            ice: spans(&d.ice.iter().map(|r| (w(r.0), w(r.1))).collect::<Vec<_>>()),
            bridge: (0..n)
                .map(|i| {
                    let x = i as f32 / n as f32;
                    let under = flights.iter().find(|g| within(x, g.0 - 0.0005, g.1 + 0.0015)).map_or(0., |_| 24.);
                    bridges.iter().find(|b| within(x, b.0, b.1)).map_or(under, |b| b.2)
                })
                .collect(),
            surf: d.surf.iter().map(|z| (w(z.0) * len, w(z.1) * len, z.2)).collect(),
            paved: d.paved.iter().map(|z| (w(z.0) * len, if z.1 - z.0 == 1. { w(z.0) + 1. } else { w(z.1) } * len)).collect(),
            gravity: d.gravity,
            tidal,
            starts,
            pos,
            tan,
            hw,
            bank,
            curv,
            rail,
            line,
        };
        t.loose = (0..t.n).map(|i| {
            use crate::materials::*;
            let w = t.paving(i as f32 * t.ds, 0.);
            let soft = |n: usize| match d.look.way[n].tex {
                SAND | SNOW => 1.,
                DIRT | LEAVES => 0.9,
                MOSS | GRASS => 0.7,
                _ => 0.,
            };
            w[0] * soft(0) + w[1] * soft(1) + w[2] * soft(2)
        }).collect();
        t.build_cut();
        for &(s, lineup) in d.boxes {
            for &(ahead, lat) in lineup.slots() {
                let q = s + ahead;
                t.boxes.push((q, lat * t.frame(q).hw));
            }
        }
        t.coins = t.mint();
        t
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
            cut: None,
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
            gap: vec![false; n],
            glides: vec![],
            hoops: vec![],
            ice: vec![false; n],
            loose: vec![0.; n],
            bridge: vec![0.; n],
            tidal: vec![],
            surf: vec![],
            paved: vec![],
            gravity: 1.,
            starts: vec![0.],
        }
    }
    /// Height of whatever a kart at `p` is over. Roads ignore how high it is.
    pub fn floor(&self, p: Vec3, s: f32, d: f32) -> Option<f32> {
        self.arena.as_ref().map(|a| a.floor(p)).or_else(|| self.ground(s, d))
    }
    /// Which way is up for a kart at `p`.
    pub fn up(&self, p: Vec3, s: f32, d: f32) -> Vec3 {
        self.arena.as_ref().map_or_else(|| self.normal(s, d), |a| a.normal(p))
    }

    fn build_cut(&mut self) {
        let Some((s, route, entry, ornament)) = self.def().shortcut else { return };
        let cut = Cut { s, side: self.frame(s).curv.signum(), route, entry, ornament };
        self.cut = Some(cut);
        let side = cut.side;
        let lane = if side > 0. { (0.48, 1.) } else { (-1., -0.48) };
        match entry {
            Entry::Soft => self.zones.push(zone(s - 20., s + 4., lane, Does::Bog(0.47))),
            Entry::Gust => self.zones.push(zone(s - 24., s + 15., lane, Does::Wind(-side * 9.))),
            Entry::Needle => {}
        }
        match route {
            Route::Dash => self.pads.push((s + 8., cut.center())),
            Route::Vault => self.ramps.push(Ramp { s: s + 5., lat: cut.center(), half: 2.4, len: 9., h: 1.45 }),
            Route::Cache => {}
        }
        for i in 0..self.n {
            let distance = (i as f32 * self.ds - cut.s).abs();
            let a = smooth(55., 20., distance);
            self.hw[i] = mix(self.hw[i], 12., a);
        }
    }

    /// Lay out the coins: strings, rows, slants and risky edges in turn, wherever the road is clear.
    fn mint(&self) -> Vec<(f32, f32, f32)> {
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
                // Nothing under water, or inside the wall of a split
                && self.low(s, d) < 0.3
                && self.divider(s).is_none_or(|(at, w)| (d - at).abs() > w + 1.6)
                && out.iter().all(|c| apart(c.0, 1.5) || (c.1 - d).abs() > 1.5)
        };
        if let Some(cut) = self.cut {
            let n = if cut.route == Route::Cache { 7 } else { 3 };
            for j in 0..n {
                let s = cut.s - 16. + 5. * j as f32;
                if free(s, cut.center(), &out) {
                    out.push((s, cut.center(), 0.));
                }
            }
        }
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
    /// The lap fraction of an `at`, which may count segments.
    pub fn frac(&self, at: f32) -> f32 {
        place(&self.starts, at)
    }
    /// How an `at` would be written for this fraction of the lap.
    pub fn to_at(&self, frac: f32) -> f32 {
        let x = frac.rem_euclid(1.);
        let Some(k) = self.starts.iter().rposition(|a| *a <= x) else { return x };
        let end = self.starts.get(k + 1).copied().unwrap_or(1.);
        k as f32 + (x - self.starts[k]) / (end - self.starts[k]).max(1e-5)
    }
    /// 1 within a stretch given in metres, easing to 0 across its ends.
    fn span(&self, s: f32, a: f32, b: f32) -> f32 {
        if b - a >= self.len - 0.1 {
            return 1.;
        }
        let (l, x) = ((b - a).rem_euclid(self.len), (s - a).rem_euclid(self.len));
        smooth(-4., 4., if x < l { x.min(l - x) } else { -(x - l).min(self.len - x) })
    }
    /// How paved the ground beside the road is.
    pub fn paved(&self, s: f32) -> f32 {
        self.paved.iter().fold(0., |k, z| k.max(self.span(s, z.0, z.1)))
    }
    /// What the road is made of: shares of the look's first three surfaces. The rest is the fourth.
    pub fn paving(&self, s: f32, d: f32) -> [f32; 3] {
        let mut w = [1., 0., 0.];
        let mut lay = |k: f32, to: [f32; 3]| w = std::array::from_fn(|i| mix(w[i], to[i], k));
        for z in &self.surf {
            lay(self.span(s, z.0, z.1), if z.2 == 1 { [0., 1., 0.] } else { [0., 0., 1.] });
        }
        if let Some((z, k)) = self.tidal(s) {
            let k = smooth(0.25, 0.45, k);
            lay(k, match z.kind {
                Low::Sides => [0., 0., smooth(8.6, 5.6, d.abs())],
                Low::Right => [0., smooth(WALL_AT + 1., WALL_AT - 0.5, d), 0.],
            });
        }
        if let Some(cut) = self.cut {
            let lane = smooth(4.3, 6.1, cut.side * d) * smooth(31., 16., (cut.s - s).abs());
            lay(lane, if cut.route == Route::Dash { [0., 1., 0.] } else { [0., 0., 1.] });
        }
        w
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
    /// Under a roof, or within `edge` metres of one.
    pub fn indoors(&self, s: f32, edge: f32) -> bool {
        let s = s.rem_euclid(self.len);
        self.def().halls.iter().any(|h| (h.from - edge..h.to + edge).contains(&s))
    }
    /// How far flyers must climb above their usual height to clear the roofs of halls.
    pub fn over_roofs(&self, s: f32) -> f32 {
        let s = s.rem_euclid(self.len);
        self.def().halls.iter().map(|h| (h.high + h.grow[1] + 10.) * smooth(70., 14., (h.from - s).max(s - h.to))).fold(0., f32::max)
    }
    /// How much daylight reaches this far along: less and less behind the gates of a hall.
    pub fn daylight(&self, s: f32) -> f32 {
        let s = s.rem_euclid(self.len);
        let h = self.def().halls.iter().find(|h| (h.from..h.to).contains(&s));
        h.map_or(1., |h| mix(1., h.dim, smooth(0., 16., (s - h.from).min(h.to - s))))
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
        f.hw + self.shoulder + self.flight(s).map_or(0., |(done, left)| 13. * smooth(0., 35., done) * smooth(4., 50., left))
    }
    /// Metres from a spot on the map to the nearest air that karts fly through,
    /// negative within it, and the height of the road's line there.
    pub fn aloft(&self, x: f32, z: f32) -> Option<(f32, f32)> {
        if self.glides.is_empty() {
            return None;
        }
        let (d, i) = self.nearest_of(x, z, |i| self.flight(i as f32 * self.ds).is_some());
        Some((d - self.airspace(i as f32 * self.ds), self.pos[i].y))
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
    /// The tidal stretch around `s`, and how fully it has opened out there, 0..1.
    pub fn tidal(&self, s: f32) -> Option<(&Tidal, f32)> {
        self.tidal.iter().find_map(|w| {
            let (a, b) = (self.delta(w.from * self.len, s), self.delta(s, w.to * self.len));
            (a > 0. && b > 0.).then(|| (w, smooth(0., 26., a) * smooth(0., 26., b)))
        })
    }
    /// How far below the road plane the surface lies.
    pub fn low(&self, s: f32, d: f32) -> f32 {
        self.tidal(s).map_or(0., |(w, k)| {
            w.drop * k * match w.kind {
                Low::Right => smooth(WALL_AT - WALL, WALL_AT + WALL, d),
                Low::Sides => smooth(4.4, 9.4, d.abs()),
            }
        })
    }
    /// Half the thickness of the dividing wall here, if there is one.
    pub fn wall(&self, s: f32) -> Option<f32> {
        self.tidal(s).filter(|w| w.0.kind == Low::Right && w.1 > 0.6).map(|w| WALL * smooth(0.6, 0.8, w.1))
    }
    pub fn divider(&self, s: f32) -> Option<(f32, f32)> {
        if let Some(cut) = self.cut.filter(|c| c.half(s) > 0.) {
            return Some((cut.divider(), cut.half(s)));
        }
        self.wall(s).map(|w| (WALL_AT, w))
    }
    /// Sea level once the leader has covered `laps` of `total`.
    pub fn sea(&self, laps: f32, total: f32) -> f32 {
        let (low, high) = self.def().tide;
        // Low for the first third, then two surges
        let x = laps / total.max(1.) * 3.;
        low + (high - low) * (0.52 * smooth(1., 1.3, x) + 0.48 * smooth(2., 2.3, x))
    }
    /// Whether the low road at `s` is too deep to be worth it.
    pub fn flooded(&self, s: f32, tide: f32) -> bool {
        self.tides() && self.tidal(s).is_some_and(|(w, _)| tide - (self.frame(s).pos.y - w.drop) > 0.35)
    }
    /// Which side of a split to take, and other lateral limits, with the sea at `tide`.
    pub fn dry(&self, s: f32, lat: f32, tide: f32) -> (f32, f32) {
        let hw = self.frame(s).hw;
        let Some((w, k)) = self.tidal(s).filter(|w| w.1 > 0.02) else { return (-hw, hw) };
        let depth = if self.tides() { tide - (self.frame(s).pos.y - w.drop) } else { -9. };
        match w.kind {
            Low::Sides if depth > 0.35 => (-4., 4.),
            Low::Right if k > 0.6 && lat > WALL_AT => (WALL_AT + WALL + 1.2, hw),
            Low::Right if k > 0.6 || depth > 0.35 => (-hw, WALL_AT - WALL - 1.2),
            _ => (-hw, hw),
        }
    }
    /// Wheels unfold over the first and last 16 metres, even in reverse.
    pub fn hover(&self, s: f32) -> f32 {
        self.def().hover.iter().find_map(|&(a, b, _)| {
            (a..=b).contains(&s).then(|| smooth(0., 16., (s - a).min(b - s)))
        }).unwrap_or(0.)
    }
    /// Drivable surface height, or None over open air.
    pub fn ground(&self, s: f32, d: f32) -> Option<f32> {
        let f = self.frame(s);
        if d.abs() > f.hw + self.shoulder + 0.6 || self.gap[self.at(s)] {
            return None;
        }
        Some(f.pos.y + d * f.bank - self.low(s, d) + self.ramp_height(s, d))
    }
    pub fn point(&self, s: f32, d: f32) -> Vec3 {
        let f = self.frame(s);
        f.pos + f.right * d + Vec3::Y * (d * f.bank - self.low(s, d))
    }
    pub fn normal(&self, s: f32, d: f32) -> Vec3 {
        let f = self.frame(s);
        let g = f.grade + (self.ramp_height(s + 0.4, d) - self.ramp_height(s, d)).max(0.) / 0.4;
        let (mut g, mut bank) = (g, f.bank);
        if self.tidal(s).is_some() {
            g -= self.low(s + 0.5, d) - self.low(s - 0.5, d);
            bank -= self.low(s, d + 0.5) - self.low(s, d - 0.5);
            // The dividing wall itself is never driven on.
            bank = bank.clamp(-0.6, 0.6);
        } else if self.hover(s) > 0. {
            // A changing crossfall pitches the outer lanes in opposite directions.
            g += d * (self.frame(s + 0.5).bank - self.frame(s - 0.5).bank);
            g /= (1. - d * f.curv).max(0.5);
        }
        (f.right + Vec3::Y * bank).cross(f.tan + Vec3::Y * g).normalize()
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
    pub fn inside(&self, x: f32, z: f32) -> bool {
        if let Some(a) = &self.arena {
            return x.abs() < a.def.half.0 && z.abs() < a.def.half.1;
        }
        let mut r = false;
        for i in 0..self.n {
            let (a, b) = (self.pos[i], self.pos[(i + 1) % self.n]);
            if (a.z > z) != (b.z > z) && x < (b.x - a.x) * (z - a.z) / (b.z - a.z) + a.x {
                r = !r;
            }
        }
        r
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
        // Raised decks do not pull the ground up with them
        let (dist, i) = self.nearest_of(x, z, |i| self.bridge[i] == 0.);
        let road = self.pos[i].y;
        let lat = (Vec3::new(x, 0., z) - self.pos[i]).dot(right_of(self.tan[i]));
        let edge = self.hw[i] + self.shoulder;
        let flat = lat.clamp(-edge, edge);
        let base = road + flat * self.bank[i] - self.low(i as f32 * self.ds, flat);
        let f = |k: f32, o: f32| fbm(x * k + o, z * k - o, 4, 0);
        let inside = self.inside(x, z);
        let out = (dist - edge).max(0.);
        let mut natural = match self.def().land {
            Land::Void => return -60.,
            Land::Coast { cliffs } => {
                // Crags crowd the high road; the low road runs between dunes and shallows
                let high = smooth(cliffs, cliffs * 2., road);
                if inside {
                    let hills = smooth(edge + 6., 80., dist) * (3. + 30. * f(0.014, 40.));
                    let crag = high * smooth(2., 11., out) * (5. + 9. * f(0.035, 13.));
                    base + hills + crag + 1.2 * f(0.06, 3.) * smooth(0., 9., out)
                } else {
                    // Cliffs drop sheer from the headland; beaches shelve gently
                    // A harbour has a quay wall, with deep water right up to it
                    let quay = self.paved(i as f32 * self.ds);
                    let shore = mix(mix(30. + 34. * f(0.02, 9.), 9. + 7. * f(0.05, 9.), high), 12., quay);
                    let island = smooth(0.62, 0.8, fbm(x * 0.006 + 5., z * 0.006, 3, 0)) * 60. * smooth(95., 175., out);
                    let lip = high * smooth(1., 4., out) * smooth(9., 5., out) * 2.5 * f(0.09, 4.);
                    mix(base, -8., smooth(mix(mix(3., 5., high), 9., quay), shore, out)) + island + lip + (f(0.08, 1.) - 0.5) * 1.1
                }
            }
            Land::Mesas(step) => {
                let raw = f(0.0125, 20.) * 1.5 - 0.42 + if inside { 0. } else { smooth(60., 150., dist) * 0.35 };
                let lv = raw.max(0.) * 5.;
                let terr = lv.floor() + smooth(0.62, 0.95, lv.fract());
                let rise = smooth(edge + 5., edge + 22., dist);
                base + rise * terr * step + 2.2 * (f(0.05, 7.) - 0.4) * smooth(edge, edge + 10., dist)
            }
            Land::Ridges(high) => {
                // Ridged peaks that grow with distance from the road
                let ridge = 1. - (f(0.011, 31.) * 2. - 1.).abs();
                let far = if inside { 0.45 } else { 1. };
                base + smooth(edge + 4., 130., dist) * far * ridge * ridge * high + (f(0.05, 12.) - 0.45) * 5. * smooth(edge, edge + 12., dist)
            }
            Land::Pools(level) => {
                // Low hummocks around still pools, with hills on the horizon
                let bowl = smooth(edge + 6., edge + 26., dist) * smooth(0.42, 0.6, f(0.016, 3.));
                mix(base + 3.5 * (f(0.045, 5.) - 0.4), level, bowl) + smooth(70., 190., dist) * (if inside { 6. } else { 60. }) * f(0.012, 60.)
            }
            Land::Hills(near, far) => {
                let roll = smooth(edge + 3., 70., dist) * f(0.013, 40.);
                base + roll * near + smooth(80., 200., dist) * (if inside { 0. } else { far * f(0.009, 70.) }) + 1.4 * (f(0.06, 3.) - 0.4) * smooth(0., 9., out)
            }
            Land::Dunes(high) => {
                // Crests with a gentle side and a steep one
                let q = x * 0.021 + z * 0.009 + 2.2 * fbm(x * 0.008, z * 0.008, 3, 0);
                let u = q.rem_euclid(1.);
                let crest = if u < 0.74 { smooth(0., 1., u / 0.74) } else { smooth(1., 0., (u - 0.74) / 0.26) };
                base + smooth(edge + 3., 60., dist) * crest * high * (0.4 + f(0.012, 8.)) + smooth(120., 230., dist) * 26. * f(0.01, 2.)
            }
            Land::Islands(bed) => {
                let shore = 5. + 20. * f(0.028, 9.);
                let isle = smooth(0.60, 0.74, fbm(x * 0.012 + 5., z * 0.012, 3, 0)) * smooth(26., 60., out) * (bed.abs() + 16.);
                mix(base + 2.5 * f(0.05, 3.) * smooth(0., 6., out), bed, smooth(2., shore, out)) + isle
            }
            Land::Craters(rim) => {
                // One bowl to each cell of a jittered grid
                let mut pit = 0f32;
                for (size, deep) in [(46f32, 7f32), (19., 2.6)] {
                    let (cx, cz) = ((x / size).floor(), (z / size).floor());
                    for (dx, dz) in (-1..=1).flat_map(|a| (-1..=1).map(move |b| (a as f32, b as f32))) {
                        let (gx, gz) = (cx + dx, cz + dz);
                        let h = |k: i32| hash2(gx as i32 * 7 + k, gz as i32 * 13 + k * 3);
                        let c = Vec2::new((gx + 0.2 + 0.6 * h(1)) * size, (gz + 0.2 + 0.6 * h(2)) * size);
                        let r = size * (0.16 + 0.26 * h(3));
                        let q = Vec2::new(x, z).distance(c) / r;
                        pit += deep * (0.35 * smooth(1.6, 1., q) * smooth(0.6, 1., q) - smooth(1., 0.25, q)) * r / size * 2.4;
                    }
                }
                base + pit * smooth(edge + 2., edge + 16., dist) + smooth(70., 210., dist) * (if inside { 0.15 } else { 1. }) * rim * f(0.012, 20.)
            }
            Land::Gorge(high) => {
                let wall = smooth(edge + 2.5 + 5. * f(0.05, 1.), edge + 15. + 8. * f(0.03, 6.), dist);
                base + wall * high * (0.35 + 1.1 * f(0.03, 11.)) + smooth(40., 150., dist) * high * f(0.012, 33.) + 1.2 * f(0.09, 2.) * smooth(0., 5., out)
            }
            Land::Flat => base + 0.4 * (f(0.05, 3.) - 0.5) * smooth(0., 9., out) + smooth(170., 260., dist) * (if inside { 0. } else { 8. }),
        };
        if self.bridge.iter().any(|b| *b > 0.) {
            // Carve the ravine that a deck crosses
            let (bd, k) = self.nearest_of(x, z, |i| self.bridge[i] > 0.);
            let n = self.n;
            let along = (1..12).take_while(|j| self.bridge[(k + j) % n] > 0. && self.bridge[(k + n - j) % n] > 0.).count() as f32;
            let floor = self.pos[k].y - self.bridge[k] + 1.6 * f(0.09, 2.);
            let t = smooth(58., 16., bd) * smooth(0., 6., along) * smooth(edge + 2., edge + 9., dist);
            natural = mix(natural, natural.min(floor), t);
        }
        // Halls stand on level ground, whatever hill they are cut into
        if !self.def().halls.is_empty() && self.indoors(i as f32 * self.ds, 3.) {
            natural = natural.min(base - 0.35 + 2.2 * smooth(13., 24., out) * (out - 13.).max(0.));
        }
        // Tuck beneath the verge strip, which provides the visible surface there.
        let t = smooth(edge + 0.5, edge + 5., dist);
        mix(base - 1.6, natural, t)
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn tracks_are_sane() {
        for i in 0..TRACKS.len() {
            let t = Track::new(i);
            assert!((900. ..1700.).contains(&t.len), "{} {}", t.def().name, t.len);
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
    fn hover_lanes_roll_smoothly_on_solid_road() {
        for (i, def) in TRACKS.iter().enumerate().filter(|(_, d)| !d.hover.is_empty()) {
            let t = Track::new(i);
            for &(a, b, bank) in def.hover {
                let mid = (a + b) / 2.;
                assert!(a > 60. && b < t.len && b - a > 140.);
                assert_eq!([t.hover(a), t.hover(mid), t.hover(b)], [0., 1., 0.]);
                assert!((t.frame(mid).bank - bank).abs() < 0.001);
                for m in a as usize..=b as usize {
                    let s = m as f32;
                    let f = t.frame(s);
                    assert!((f.bank - t.frame(s - 1.).bank).abs() < 0.04, "{} at {s}", def.name);
                    assert!(t.flight(s).is_none() && t.tidal(s).is_none());
                    for d in [-f.hw, 0., f.hw] {
                        assert!(t.ground(s, d).is_some_and(|h| (h - t.point(s, d).y).abs() < 0.001));
                    }
                }
            }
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
                if t.hover(s) > 0. {
                    let across = t.point(s, d + 1.) - t.point(s, d);
                    assert!(up.y > 0.65 && up.dot(across).abs() < 0.001);
                } else {
                    assert!(up.y > 0.8);
                }
            }
        }
    }

    #[test]
    fn the_tide_takes_the_low_road() {
        let t = Track::new(0);
        assert!(t.sea(0.9, 3.) < t.sea(1.6, 3.) && t.sea(1.6, 3.) < t.sea(2.6, 3.));
        for w in &t.tidal {
            let s = (w.from + w.to) / 2. * t.len;
            let hw = t.frame(s).hw;
            let (low, high) = (t.ground(s, hw - 2.).unwrap(), t.ground(s, if w.kind == Low::Right { -5. } else { 0. }).unwrap());
            assert!(t.sea(0., 3.) < low, "dry at first");
            assert!((0.05..0.5).contains(&(t.sea(1.5, 3.) - low)), "a splash in the middle: {}", t.sea(1.5, 3.) - low);
            assert!(t.sea(2.5, 3.) - low > 0.8 && t.sea(2.5, 3.) < high - 0.2, "deep at the end, with a way past");
        }
        // Nothing else gets wet
        for i in 0..t.n {
            let s = i as f32 * t.ds;
            if t.tidal(s).is_none() {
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
    fn inside_routes_save_distance() {
        for i in 0..TRACKS.len() {
            let t = Track::new(i);
            let Some(cut) = t.cut else { continue };
            let path = |d: f32| {
                let p = |j: i32| t.point(cut.s + j as f32, d * smooth(46., 19., j.abs() as f32));
                (-46..46).map(|j| p(j).distance(p(j+1))).sum::<f32>()
            };
            let ramp = t.ramps.iter().find(|r| (r.s - cut.s).abs() < 20.);
            assert_eq!(ramp.is_some(), cut.route == Route::Vault);
            if cut.route == Route::Dash {
                assert!(t.pads.contains(&(cut.s + 8., cut.center())));
            }
            if cut.route == Route::Cache {
                for j in 0..7 {
                    let s = cut.s - 16. + 5. * j as f32;
                    assert!(t.coins.contains(&(s, cut.center(), 0.)), "{} missing coin {j}", t.def().name);
                }
            }
            let saved = path(0.) - path(cut.center());
            assert!(saved > 2., "{}: {saved}", t.def().name);
            for j in -19..=19 {
                let s = cut.s + j as f32;
                assert!(t.ground(s, cut.center()).is_some() && t.tidal(s).is_none(), "{}", t.def().name);
                assert!(t.frame(s).hw >= cut.center().abs() + 2.5);
                assert!(t.blocks.iter().all(|b| (s-b.0).abs() > 4.));
            }
            println!("{} {:.1} {:?} saves {:.2}", t.def().name, cut.s, cut.side, saved);
        }
    }

    #[test]
    fn passing_lanes_have_smooth_edges_and_room_for_the_grid() {
        for i in 0..TRACKS.len() {
            let t = Track::new(i);
            let name = t.def().name;
            for j in 0..t.n {
                let change = (t.hw[j] - t.hw[(j + 1) % t.n]).abs() / t.ds;
                assert!(change < 0.25, "{name} abrupt edge at {j}: {change}");
            }
            for slot in 0..crate::race::FIELD {
                let (back, lat) = grid_slot(slot);
                assert!(t.frame(-back).hw > lat.abs() + 1.65 && !t.gap[t.at(-back)], "{name}");
            }
            for &(s, d) in &t.pads {
                for j in 0..=5 {
                    let q = s + j as f32;
                    assert!(!t.gap[t.at(q)] && t.frame(q).hw >= d.abs() + 1.9, "{name} pad at {s}");
                    assert!(t.divider(q).is_none_or(|(at, w)| (at-d).abs() > w+1.9), "{name} pad in divider {s}");
                }
            }
        }
    }

    #[test]
    fn authored_pickups_are_reachable() {
        let mut bad = vec![];
        for i in 0..TRACKS.len() {
            let t = Track::new(i);
            assert!(t.def().boxes.len() >= 4 && t.pads.len() >= 4);
            for &(s, d, _) in &t.hoops {
                assert!(t.flight(s).is_some() && d.abs() + HOOP_R <= t.airspace(s), "{} hoop at {s}", t.def().name);
            }
            for &(s,d) in &t.boxes {
                if s >= t.len || (t.gap[t.at(s)] && t.flight(s).is_none())
                    || t.ramp_height(s,d) > 0. || t.divider(s).is_some_and(|(a,w)| (d-a).abs()<w+1.5)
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
        v.extend(t.cut.iter().map(|c| (c.s, false, "fork".into())));
        v.extend(t.def().hover.iter().map(|h| (h.0, false, "hover".into())));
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
            assert!((24..75).contains(&t.coins.len()), "{} has {} coins", TRACKS[i].name, t.coins.len());
            for &(s, d, up) in &t.coins {
                assert!(t.flight(s).is_some() || t.ground(s, d).is_some_and(|g| (g - t.point(s, d).y - up).abs() < 0.3), "{} coin at {s} {d}", TRACKS[i].name);
            }
        }
    }
}
