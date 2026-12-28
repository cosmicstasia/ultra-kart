//! Track centrelines, and the queries that physics, AI and scenery share.
use crate::util::*;
use bevy::prelude::*;

#[derive(Clone, Copy, PartialEq, Eq, Debug)]
pub enum Theme {
    Coast,
    Canyon,
    Neon,
    Frost,
    Jungle,
}

/// Control point: x, z, height, half-width, has guard rail.
type Cp = (f32, f32, f32, f32, bool);

/// Fractions (`at`) are 0..1 around the lap; `lat` is -1..1 across the road.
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

/// Something rolling from side to side: place, reach across the road, and speed.
type Mover = (f32, f32, f32);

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

pub struct TrackDef {
    pub name: &'static str,
    pub blurb: &'static str,
    pub theme: Theme,
    pub scale: f32,
    pub shoulder: f32,
    pub cps: &'static [Cp],
    pub ramps: &'static [RampDef],
    pub pads: &'static [(f32, f32)],
    pub boxes: &'static [f32],
    /// Solid ornaments standing in the road.
    pub blocks: &'static [(f32, f32)],
    pub movers: &'static [Mover],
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
    /// Set-piece arches over the road.
    pub arches: &'static [f32],
    pub tidal: &'static [Tidal],
    /// Sea level at low and high tide.
    pub tide: (f32, f32),
}

pub static TRACKS: [TrackDef; 5] = [
    TrackDef {
        name: "Coral Coast",
        blurb: "Race the tide, which swallows the low road lap by lap",
        theme: Theme::Coast,
        scale: 1.3,
        shoulder: 5.,
        cps: &[
            (-62., 2., 4., 9.5, true),
            (0., 0., 4., 9.5, true),
            (66., 0., 4.2, 9.5, true),
            (122., -8., 5., 9., true),
            (160., -42., 7.5, 9., true),
            (164., -88., 10.5, 8.5, true),
            (138., -120., 13., 8.5, true),
            (150., -160., 15.5, 8.5, true),
            (134., -200., 17., 8.5, true),
            (96., -208., 17., 8.5, true),
            (72., -180., 15.5, 8., true),
            (76., -142., 14., 8., true),
            (62., -104., 12.5, 8., true),
            (24., -84., 9.5, 8., true),
            (-14., -94., 5.5, 10., true),
            (-34., -130., 2.8, 12., true),
            (-42., -172., 2.6, 15., true),
            (-66., -212., 2.6, 15., true),
            (-108., -226., 2.7, 12.5, true),
            (-150., -206., 3.6, 9., true),
            (-168., -166., 4., 9., true),
            (-152., -128., 3.6, 10., true),
            (-160., -86., 3.2, 15., true),
            (-168., -42., 3.2, 15., true),
            (-156., -2., 3.4, 11.5, true),
            (-116., 10., 3.8, 9.5, true),
        ],
        ramps: &[
            RampDef { at: 0.492, lat: 0., half: FULL, len: 11., h: 2.5 },
            RampDef { at: 0.762, lat: -0.45, half: 3., len: 9., h: 1.8 },
            // One on each side of the split
            RampDef { at: 0.872, lat: -0.5, half: 3.4, len: 9., h: 1.7 },
            RampDef { at: 0.868, lat: 0.62, half: 3.2, len: 10., h: 2.3 },
        ],
        pads: &[(0.085, 0.45), (0.2, -0.4), (0.478, 0.), (0.605, 0.72), (0.645, 0.72), (0.622, 0.), (0.85, 0.55), (0.895, 0.6), (0.975, -0.4)],
        boxes: &[0.13, 0.325, 0.525, 0.665, 0.84],
        blocks: &[(0.105, 0.)],
        movers: &[(0.255, 0.7, 0.8), (0.43, 0.7, 0.9), (0.455, 0.7, 1.15), (0.735, 0.75, 1.)],
        gaps: &[],
        glides: &[(0.492, 0.573)],
        hoops: &[(0.516, -0.5, 0.), (0.531, 0.6, 1.8), (0.549, -0.1, -1.2)],
        ice: &[],
        bridges: &[(0.4915, 0.5745, 18.)],
        arches: &[],
        tidal: &[
            Tidal { from: 0.575, to: 0.695, kind: Low::Sides, drop: 1.95 },
            Tidal { from: 0.825, to: 0.93, kind: Low::Right, drop: 2.72 },
        ],
        tide: (-0.35, 1.75),
    },
    TrackDef {
        name: "Ember Canyon",
        blurb: "Slide between red mesas, then soar across the canyon",
        theme: Theme::Canyon,
        scale: 1.25,
        shoulder: 4.,
        cps: &[
            (0., 0., 8., 8.5, true),
            (80., 5., 8., 8.5, true),
            (145., 30., 10., 8., true),
            (172., 82., 14., 8., true),
            (135., 126., 18., 8., true),
            (75., 120., 20., 7.5, true),
            (25., 90., 17., 7.5, true),
            (-28., 90., 14., 8., true),
            (-50., 135., 10., 8., true),
            (-22., 185., 8., 8., true),
            (-55., 228., 8., 8., true),
            (-122., 225., 10., 8., true),
            (-152., 172., 14., 7.5, true),
            (-122., 116., 16., 7.5, true),
            (-150., 62., 12., 8., true),
            (-132., 12., 9., 8., true),
            (-70., -6., 8., 8.5, true),
        ],
        ramps: &[
            RampDef { at: 0.318, lat: 0., half: FULL, len: 11., h: 2.6 },
            RampDef { at: 0.945, lat: -0.45, half: 3., len: 9., h: 1.8 },
        ],
        pads: &[(0.05, -0.4), (0.27, 0.35), (0.305, 0.), (0.65, 0.4), (0.8, -0.3)],
        boxes: &[0.1, 0.366, 0.55, 0.77],
        blocks: &[(0.17, 0.), (0.615, 0.1)],
        movers: &[(0.29, 0.8, 1.0), (0.87, 0.8, 0.9), (0.89, 0.8, 1.2)],
        gaps: &[],
        glides: &[(0.318, 0.414)],
        hoops: &[(0.343, 0.8, 1.), (0.379, -0.9, 0.), (0.394, 0.2, -1.)],
        ice: &[],
        bridges: &[(0.3175, 0.4155, 27.)],
        arches: &[0.2, 0.5, 0.71],
        tidal: &[],
        tide: (0., 0.),
    },
    TrackDef {
        name: "Neon Skyway",
        blurb: "Midnight in the clouds, and a flight between the towers",
        theme: Theme::Neon,
        scale: 1.35,
        shoulder: 0.,
        cps: &[
            (0., 0., 20., 9., true),
            (90., 0., 20., 9., true),
            (160., 20., 22., 9., true),
            (190., 80., 26., 8.5, true),
            (150., 130., 30., 8.5, true),
            (82., 122., 33., 8.5, false),
            (32., 72., 36., 8.5, false),
            (8., 0., 38., 8., true),
            (-10., -70., 36., 8., true),
            (-60., -112., 32., 8.5, true),
            (-130., -102., 30., 8.5, true),
            (-168., -46., 26., 8.5, true),
            (-142., 8., 22., 8.5, false),
            (-75., 6., 20., 9., true),
        ],
        ramps: &[
            RampDef { at: 0.40, lat: 0., half: FULL, len: 10., h: 2.2 },
            RampDef { at: 0.495, lat: 0., half: FULL, len: 11., h: 2.6 },
            RampDef { at: 0.92, lat: 0.45, half: 3., len: 9., h: 1.8 },
        ],
        pads: &[(0.07, 0.4), (0.24, -0.45), (0.385, 0.), (0.48, 0.), (0.88, -0.4)],
        boxes: &[0.12, 0.34, 0.552, 0.85],
        blocks: &[(0.17, 0.), (0.66, 0.)],
        movers: &[(0.29, 0.75, 0.8), (0.72, 0.75, 1.0), (0.74, 0.75, 1.3)],
        gaps: &[(0.4075, 12.)],
        glides: &[(0.495, 0.605)],
        hoops: &[(0.522, 0.9, 1.5), (0.538, -0.9, -1.), (0.566, 0.7, 2.), (0.582, -0.4, -1.)],
        ice: &[],
        bridges: &[],
        arches: &[],
        tidal: &[],
        tide: (0., 0.),
    },
    TrackDef {
        name: "Frostfall Peak",
        blurb: "Climb through the pines, then glide off the summit",
        theme: Theme::Frost,
        scale: 1.22,
        shoulder: 4.5,
        cps: &[
            (0., 0., 12., 8.5, true),
            (80., 0., 12., 8.5, true),
            (150., 12., 14., 8., true),
            (196., 58., 18., 8., true),
            (192., 118., 23., 8., true),
            (145., 152., 28., 8., true),
            (92., 132., 33., 8., true),
            (45., 98., 37., 8., true),
            (-8., 108., 39., 8.5, true),
            (-42., 150., 37., 8.5, true),
            (-90., 188., 30., 8.5, true),
            (-150., 172., 26., 8., true),
            (-178., 118., 21., 8., true),
            (-146., 68., 18., 8., true),
            (-160., 14., 15., 8., true),
            (-128., -30., 13., 8., true),
            (-68., -22., 12., 8.5, true),
        ],
        ramps: &[
            RampDef { at: 0.455, lat: 0., half: FULL, len: 11., h: 2.6 },
            RampDef { at: 0.93, lat: 0.45, half: 3., len: 9., h: 1.8 },
        ],
        pads: &[(0.06, 0.35), (0.2, -0.3), (0.435, 0.), (0.645, 0.35), (0.86, -0.35)],
        boxes: &[0.1, 0.33, 0.512, 0.79],
        blocks: &[(0.14, 0.), (0.69, 0.)],
        movers: &[(0.26, 0.8, 0.9), (0.28, 0.8, 1.2), (0.83, 0.75, 1.0)],
        gaps: &[],
        glides: &[(0.455, 0.566)],
        hoops: &[(0.484, -0.8, 0.5), (0.498, 0.8, 2.), (0.529, -0.6, -1.), (0.545, 0.5, 0.)],
        ice: &[(0.355, 0.42), (0.585, 0.64), (0.735, 0.775)],
        bridges: &[(0.445, 0.568, 24.)],
        arches: &[0.38, 0.66, 0.75],
        tidal: &[],
        tide: (0., 0.),
    },
    TrackDef {
        name: "Tanglewood Temple",
        blurb: "Leap the broken bridge and dodge the guardians' marbles",
        theme: Theme::Jungle,
        scale: 1.25,
        shoulder: 4.,
        cps: &[
            (0., 0., 8., 8.5, true),
            (80., 0., 8., 8.5, true),
            (145., -14., 8., 8., true),
            (185., -60., 10., 8., true),
            (172., -115., 13., 8., true),
            (115., -138., 16., 8., true),
            (62., -112., 19., 8., true),
            (40., -58., 21., 8., true),
            (36., 0., 22., 8., true),
            (30., 60., 22., 8., true),
            (-12., 104., 20., 8., true),
            (-70., 112., 16., 8., true),
            (-122., 80., 12., 8., true),
            (-150., 28., 9., 8., true),
            (-128., -28., 8., 8., true),
            (-72., -20., 8., 8.5, true),
        ],
        ramps: &[
            RampDef { at: 0.66, lat: 0., half: FULL, len: 10., h: 2.2 },
            RampDef { at: 0.205, lat: -0.4, half: 3.2, len: 9., h: 1.8 },
        ],
        pads: &[(0.055, 0.), (0.18, -0.4), (0.42, 0.), (0.64, 0.), (0.88, 0.35)],
        boxes: &[0.11, 0.32, 0.56, 0.8],
        blocks: &[(0.15, 0.), (0.37, 0.), (0.75, 0.)],
        movers: &[(0.26, 0.8, 1.0), (0.28, 0.8, 1.3), (0.845, 0.8, 1.1)],
        gaps: &[(0.6675, 13.)],
        glides: &[],
        hoops: &[],
        ice: &[],
        bridges: &[(0.425, 0.545, 14.), (0.65, 0.7, 16.)],
        arches: &[0.08, 0.35, 0.6, 0.82],
        tidal: &[],
        tide: (0., 0.),
    },
];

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
    pub theme: Theme,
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
    pub boxes: Vec<f32>,
    /// s, lateral metres
    pub blocks: Vec<(f32, f32)>,
    /// s, reach in metres, rate
    pub movers: Vec<Mover>,
    pub gap: Vec<bool>,
    /// Where each flight starts, and its length in metres.
    pub glides: Vec<(f32, f32)>,
    /// s, lateral metres, and metres above the usual line
    pub hoops: Vec<(f32, f32, f32)>,
    pub ice: Vec<bool>,
    /// Depth below the deck, or 0 on solid ground.
    pub bridge: Vec<f32>,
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

fn right_of(t: Vec3) -> Vec3 {
    Vec3::new(-t.z, 0., t.x)
}

fn blur(v: &[f32], r: usize) -> Vec<f32> {
    let n = v.len();
    (0..n)
        .map(|i| (0..=2 * r).map(|k| v[(i + n + k - r) % n]).sum::<f32>() / (2 * r + 1) as f32)
        .collect()
}

impl Track {
    pub fn new(index: usize) -> Self {
        let d = &TRACKS[index];
        let m = d.cps.len();
        let p = |i: usize| {
            let c = d.cps[i % m];
            Vec4::new(c.0 * d.scale, c.2, c.1 * d.scale, c.3)
        };
        // Dense Catmull-Rom, then resample evenly.
        let mut dense: Vec<(Vec4, bool)> = vec![];
        for i in 0..m {
            let (a, b, c, e) = (p(i + m - 1), p(i), p(i + 1), p(i + 2));
            for k in 0..64 {
                let t = k as f32 / 64.;
                let v = 0.5
                    * (2. * b + (c - a) * t + (2. * a - 5. * b + 4. * c - e) * t * t + (3. * b - a - 3. * c + e) * t * t * t);
                dense.push((v, d.cps[i].4));
            }
        }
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
        let steep = if d.theme == Theme::Neon { 9. } else { 5. };
        // Tidal stretches lie flat, so the water meets them evenly
        let flat = |i: usize| d.tidal.iter().any(|w| (w.from - 0.02..w.to + 0.02).contains(&(i as f32 / n as f32)));
        let bank = blur(&(0..n).map(|i| if flat(i) { 0. } else { (-curv[i] * steep).clamp(-0.26, 0.26) }).collect::<Vec<_>>(), 6);
        let line = blur(
            &(0..n).map(|i| if flat(i) { 0. } else { (curv[i] * 40.).clamp(-1., 1.) * hw[i] * 0.55 }).collect::<Vec<_>>(),
            10,
        );
        let at = |f: f32| (f * n as f32) as usize % n;
        let ends = |a: f32| d.ramps.iter().find(|r| r.at == a).map(|r| a + (r.len + 0.6) / len).expect("a flight needs a ramp");
        let glides: Vec<(f32, f32)> = d.glides.iter().map(|&(a, b)| (ends(a), b)).collect();
        let spans = |v: &[(f32, f32)]| -> Vec<bool> { (0..n).map(|i| v.iter().any(|r| (r.0..r.1).contains(&(i as f32 / n as f32)))).collect() };
        Self {
            index,
            theme: d.theme,
            shoulder: d.shoulder,
            n,
            ds,
            len,
            ramps: d
                .ramps
                .iter()
                .map(|r| Ramp { s: r.at * len, lat: r.lat * hw[at(r.at)], half: r.half.min(hw[at(r.at)] + d.shoulder), len: r.len, h: r.h })
                .collect(),
            pads: d.pads.iter().map(|&(f, l)| (f * len, l * hw[at(f)])).collect(),
            boxes: d.boxes.iter().map(|f| f * len).collect(),
            blocks: d.blocks.iter().map(|&(f, l)| (f * len, l * hw[at(f)])).collect(),
            movers: d.movers.iter().map(|&(f, a, r)| (f * len, a * hw[at(f)], r)).collect(),
            // A gap opens where its ramp ends
            gap: spans(
                &d.gaps
                    .iter()
                    .map(|&(f, m)| {
                        let end = |r: &RampDef| r.at + (r.len + 0.6) / len;
                        let f = d.ramps.iter().map(end).min_by(|a, b| (a - f).abs().total_cmp(&(b - f).abs())).unwrap_or(f);
                        (f, f + m / len)
                    })
                    .chain(glides.iter().copied())
                    .collect::<Vec<_>>(),
            ),
            hoops: d.hoops.iter().map(|&(f, l, y)| (f * len, l * hw[at(f)], y)).collect(),
            glides: glides.iter().map(|&(a, b)| (a * len, (b - a) * len)).collect(),
            ice: spans(d.ice),
            bridge: (0..n)
                .map(|i| d.bridges.iter().find(|b| (b.0..b.1).contains(&(i as f32 / n as f32))).map_or(0., |b| b.2))
                .collect(),
            pos,
            tan,
            hw,
            bank,
            curv,
            rail,
            line,
        }
    }

    pub fn def(&self) -> &'static TrackDef {
        &TRACKS[self.index]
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
        self.gap[i].then(|| (i..i + self.n).find(|k| !self.gap[k % self.n]).unwrap() as f32 * self.ds)
    }
    /// How far into a flight `s` is, and how far there is to go.
    pub fn flight(&self, s: f32) -> Option<(f32, f32)> {
        self.glides.iter().find_map(|&(a, l)| {
            let x = (s - a + 6.).rem_euclid(self.len) - 6.;
            (x < l).then_some((x, l - x))
        })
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
    pub fn tidal(&self, s: f32) -> Option<(&'static Tidal, f32)> {
        self.def().tidal.iter().find_map(|w| {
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
    /// Sea level once the leader has covered `laps` of `total`.
    pub fn sea(&self, laps: f32, total: f32) -> f32 {
        let (low, high) = self.def().tide;
        // Low for the first third, then two surges
        let x = laps / total.max(1.) * 3.;
        low + (high - low) * (0.52 * smooth(1., 1.3, x) + 0.48 * smooth(2., 2.3, x))
    }
    /// Whether the low road at `s` is too deep to be worth it.
    pub fn flooded(&self, s: f32, tide: f32) -> bool {
        self.tidal(s).is_some_and(|(w, _)| tide - (self.frame(s).pos.y - w.drop) > 0.35)
    }
    /// Which side of a split to take, and other lateral limits, with the sea at `tide`.
    pub fn dry(&self, s: f32, lat: f32, tide: f32) -> (f32, f32) {
        let hw = self.frame(s).hw;
        let Some((w, k)) = self.tidal(s).filter(|w| w.1 > 0.02) else { return (-hw, hw) };
        let depth = tide - (self.frame(s).pos.y - w.drop);
        match w.kind {
            Low::Sides if depth > 0.35 => (-4., 4.),
            Low::Right if k > 0.6 && lat > WALL_AT => (WALL_AT + WALL + 1.2, hw),
            Low::Right if k > 0.6 || depth > 0.35 => (-hw, WALL_AT - WALL - 1.2),
            _ => (-hw, hw),
        }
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
        }
        // The dividing wall itself is never driven on
        let bank = bank.clamp(-0.6, 0.6);
        (f.right + Vec3::Y * bank).cross(f.tan + Vec3::Y * g).normalize()
    }
    /// Distance to the nearest centreline sample, and its index.
    pub fn nearest(&self, x: f32, z: f32) -> (f32, usize) {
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
        self.pos.iter().fold((Vec2::MAX, Vec2::MIN), |(a, b), p| (a.min(p.xz()), b.max(p.xz())))
    }

    /// Scenery ground height. Under the road corridor it sinks out of sight.
    pub fn terrain(&self, x: f32, z: f32) -> f32 {
        // Raised decks do not pull the ground up with them
        let (dist, i) = self.nearest_of(x, z, |i| self.bridge[i] == 0.);
        let road = self.pos[i].y;
        let lat = (Vec3::new(x, 0., z) - self.pos[i]).dot(right_of(self.tan[i]));
        let edge = self.hw[i] + self.shoulder;
        let flat = lat.clamp(-edge, edge);
        let base = road + flat * self.bank[i] - self.low(i as f32 * self.ds, flat);
        let f = |k: f32, o: f32| fbm(x * k + o, z * k - o, 4, 0);
        let mut natural = match self.theme {
            Theme::Coast => {
                let out = (dist - edge).max(0.);
                // Crags crowd the high road; the low road runs between dunes and shallows
                let high = smooth(6., 12., road);
                if self.inside(x, z) {
                    let hills = smooth(edge + 6., 80., dist) * (3. + 30. * f(0.014, 40.));
                    let crag = high * smooth(2., 11., out) * (5. + 9. * f(0.035, 13.));
                    base + hills + crag + 1.2 * f(0.06, 3.) * smooth(0., 9., out)
                } else {
                    // Cliffs drop sheer from the headland; beaches shelve gently
                    let at = i as f32 / self.n as f32;
                    // The harbour has a quay wall, with deep water right up to it
                    let quay = smooth(0.955, 0.965, at).max(smooth(0.15, 0.135, at));
                    let shore = mix(mix(30. + 34. * f(0.02, 9.), 9. + 7. * f(0.05, 9.), high), 12., quay);
                    let island = smooth(0.62, 0.8, fbm(x * 0.006 + 5., z * 0.006, 3, 0)) * 60. * smooth(95., 175., out);
                    let lip = high * smooth(1., 4., out) * smooth(9., 5., out) * 2.5 * f(0.09, 4.);
                    mix(base, -8., smooth(mix(mix(3., 5., high), 9., quay), shore, out)) + island + lip + (f(0.08, 1.) - 0.5) * 1.1
                }
            }
            Theme::Canyon => {
                let raw = f(0.0125, 20.) * 1.5 - 0.42 + if self.inside(x, z) { 0. } else { smooth(60., 150., dist) * 0.35 };
                let lv = raw.max(0.) * 5.;
                let terr = lv.floor() + smooth(0.62, 0.95, lv.fract());
                let rise = smooth(edge + 5., edge + 22., dist);
                base + rise * terr * 13. + 2.2 * (f(0.05, 7.) - 0.4) * smooth(edge, edge + 10., dist)
            }
            Theme::Neon => return -60.,
            Theme::Frost => {
                // Ridged peaks that grow with distance from the road
                let ridge = 1. - (f(0.011, 31.) * 2. - 1.).abs();
                let far = if self.inside(x, z) { 0.45 } else { 1. };
                base + smooth(edge + 4., 130., dist) * far * ridge * ridge * 88. + (f(0.05, 12.) - 0.45) * 5. * smooth(edge, edge + 12., dist)
            }
            Theme::Jungle => {
                // Low hummocks around still pools, with hills on the horizon
                let bowl = smooth(edge + 6., edge + 26., dist) * smooth(0.42, 0.6, f(0.016, 3.));
                mix(base + 3.5 * (f(0.045, 5.) - 0.4), 1.2, bowl)
                    + smooth(70., 190., dist) * (if self.inside(x, z) { 6. } else { 60. }) * f(0.012, 60.)
            }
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
        for i in 0..TRACKS.len() {
            let t = Track::new(i);
            let name = t.def().name;
            for (s, d) in &t.blocks {
                assert!(t.frame(*s).hw - d.abs() - BLOCK_R > 2.5, "{name}: no way past the block at {s}");
            }
            for r in &t.ramps {
                assert!(t.blocks.iter().all(|b| t.delta(r.s, b.0).abs() > 30.), "{name}: block too near a ramp");
            }
            for g in (0..t.n).filter(|g| t.gap[*g] && !t.gap[g - 1]) {
                let s = g as f32 * t.ds;
                let r = t.ramps.iter().find(|r| (0. ..4.).contains(&t.delta(r.s + r.len, s)));
                assert!(r.is_some_and(|r| r.half >= t.frame(s).hw + t.shoulder - 0.3), "{name}: gap at {s} has no full-width ramp");
                assert!(!t.gap[t.at(t.past_gap(s).unwrap())]);
            }
        }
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
                assert!(t.normal(s, d).y > 0.8);
            }
        }
    }

    #[test]
    fn the_tide_takes_the_low_road() {
        let t = Track::new(0);
        assert!(t.sea(0.9, 3.) < t.sea(1.6, 3.) && t.sea(1.6, 3.) < t.sea(2.6, 3.));
        for w in t.def().tidal {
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
}
