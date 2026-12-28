//! Track centrelines, and the queries that physics, AI and scenery share.
use crate::util::*;
use bevy::prelude::*;

#[derive(Clone, Copy, PartialEq, Eq, Debug)]
pub enum Theme {
    Coast,
    Canyon,
    Neon,
}

/// Control point: x, z, height, half-width, has guard rail.
type Cp = (f32, f32, f32, f32, bool);

/// Fractions (`at`) are 0..1 around the lap; `lat` is -1..1 across the road.
#[derive(Clone, Copy)]
pub struct RampDef {
    pub at: f32,
    pub lat: f32,
    pub half: f32,
    pub len: f32,
    pub h: f32,
}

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
}

pub static TRACKS: [TrackDef; 3] = [
    TrackDef {
        name: "Coral Coast",
        blurb: "Sun, sand and sweeping cliffside bends",
        theme: Theme::Coast,
        scale: 1.25,
        shoulder: 5.,
        cps: &[
            (-60., 0., 4., 8.5, true),
            (0., 0., 4., 8.5, true),
            (70., 0., 4., 8.5, true),
            (140., -8., 5., 8., true),
            (190., -45., 7., 8., true),
            (195., -100., 10., 8., true),
            (155., -135., 13., 7.5, true),
            (100., -125., 14., 7.5, true),
            (60., -95., 13., 7.5, true),
            (15., -90., 11., 8., true),
            (-20., -125., 9., 8., true),
            (-25., -180., 8., 8., true),
            (-65., -215., 7., 8., true),
            (-125., -205., 5., 8., true),
            (-150., -160., 4., 8., true),
            (-130., -110., 4., 8., true),
            (-152., -62., 4., 8.5, true),
            (-122., -14., 4., 8.5, true),
        ],
        ramps: &[
            RampDef { at: 0.63, lat: 0.45, half: 3.2, len: 9., h: 1.9 },
            RampDef { at: 0.115, lat: -0.5, half: 3., len: 9., h: 1.7 },
        ],
        pads: &[(0.09, 0.4), (0.44, -0.4), (0.565, 0.), (0.9, 0.5)],
        boxes: &[0.14, 0.4, 0.6, 0.83],
    },
    TrackDef {
        name: "Ember Canyon",
        blurb: "Sunset slides between towering red mesas",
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
            (25., 90., 18., 7.5, true),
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
            RampDef { at: 0.40, lat: 0., half: 4.5, len: 10., h: 2.2 },
            RampDef { at: 0.945, lat: -0.45, half: 3., len: 9., h: 1.8 },
        ],
        pads: &[(0.05, -0.4), (0.27, 0.35), (0.385, 0.), (0.65, 0.4), (0.8, -0.3)],
        boxes: &[0.1, 0.33, 0.55, 0.77],
    },
    TrackDef {
        name: "Neon Skyway",
        blurb: "Midnight in the clouds. Mind the gaps in the rail",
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
            (-10., -70., 37., 8., true),
            (-60., -112., 34., 8.5, true),
            (-130., -102., 30., 8.5, true),
            (-168., -46., 26., 8.5, true),
            (-142., 8., 22., 8.5, false),
            (-75., 6., 20., 9., true),
        ],
        ramps: &[
            RampDef { at: 0.40, lat: 0., half: 4., len: 10., h: 2.2 },
            RampDef { at: 0.92, lat: 0.45, half: 3., len: 9., h: 1.8 },
        ],
        pads: &[(0.07, 0.4), (0.24, -0.45), (0.385, 0.), (0.53, 0.), (0.545, 0.), (0.88, -0.4)],
        boxes: &[0.12, 0.34, 0.6, 0.85],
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
}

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
        let bank = blur(&curv.iter().map(|c| (-c * steep).clamp(-0.26, 0.26)).collect::<Vec<_>>(), 6);
        let line = blur(
            &(0..n).map(|i| (curv[i] * 40.).clamp(-1., 1.) * hw[i] * 0.55).collect::<Vec<_>>(),
            10,
        );
        let at = |f: f32| (f * n as f32) as usize % n;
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
                .map(|r| Ramp { s: r.at * len, lat: r.lat * hw[at(r.at)], half: r.half, len: r.len, h: r.h })
                .collect(),
            pads: d.pads.iter().map(|&(f, l)| (f * len, l * hw[at(f)])).collect(),
            boxes: d.boxes.iter().map(|f| f * len).collect(),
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
        }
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
    /// Drivable surface height, or None over open air.
    pub fn ground(&self, s: f32, d: f32) -> Option<f32> {
        let f = self.frame(s);
        if d.abs() > f.hw + self.shoulder + 0.6 {
            return None;
        }
        Some(f.pos.y + d * f.bank + self.ramp_height(s, d))
    }
    pub fn point(&self, s: f32, d: f32) -> Vec3 {
        let f = self.frame(s);
        f.pos + f.right * d + Vec3::Y * d * f.bank
    }
    pub fn normal(&self, s: f32, d: f32) -> Vec3 {
        let f = self.frame(s);
        let g = f.grade + (self.ramp_height(s + 0.4, d) - self.ramp_height(s, d)).max(0.) / 0.4;
        (f.right + Vec3::Y * f.bank).cross(f.tan + Vec3::Y * g).normalize()
    }
    /// Distance to the nearest centreline sample, and its index.
    pub fn nearest(&self, x: f32, z: f32) -> (f32, usize) {
        let (mut best, mut bi) = (f32::MAX, 0);
        for (i, p) in self.pos.iter().enumerate() {
            let d = (p.x - x).powi(2) + (p.z - z).powi(2);
            if d < best {
                (best, bi) = (d, i);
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
        let (dist, i) = self.nearest(x, z);
        let road = self.pos[i].y;
        let lat = (Vec3::new(x, 0., z) - self.pos[i]).dot(right_of(self.tan[i]));
        let edge = self.hw[i] + self.shoulder;
        let base = road + lat.clamp(-edge, edge) * self.bank[i];
        let f = |k: f32, o: f32| fbm(x * k + o, z * k - o, 4, 0);
        let natural = match self.theme {
            Theme::Coast => {
                if self.inside(x, z) {
                    base + smooth(edge + 4., 90., dist) * (4. + 26. * f(0.014, 40.)) + 1.5 * f(0.06, 3.)
                } else {
                    let out = dist - edge;
                    let shore = 26. + 34. * f(0.02, 9.);
                    let island = smooth(0.62, 0.8, fbm(x * 0.006 + 5., z * 0.006, 3, 0)) * 60. * smooth(90., 170., out);
                    mix(base, -7., smooth(3., shore, out)) + island + (f(0.08, 1.) - 0.5) * 1.2
                }
            }
            Theme::Canyon => {
                let raw = f(0.0125, 20.) * 1.5 - 0.42 + if self.inside(x, z) { 0. } else { smooth(60., 150., dist) * 0.35 };
                let lv = raw.max(0.) * 5.;
                let terr = lv.floor() + smooth(0.62, 0.95, lv.fract());
                let rise = smooth(edge + 5., edge + 22., dist);
                base + rise * terr * 13. + 2.2 * (f(0.05, 7.) - 0.4) * smooth(edge, edge + 10., dist)
            }
            Theme::Neon => -60.,
        };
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
}
