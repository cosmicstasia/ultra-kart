//! Places the road runs through the inside of: castles, caves, a frozen lake, a cake. Each is a
//! continuous shell round the road, with a skin, ribs and lamps within, its own bulk outside, and
//! a grand way in at either end.
use crate::{ctx::*, geom::*, track::*, util::*, world::*};
use bevy::{light::NotShadowCaster, prelude::*};
use std::f32::consts::{PI, TAU};

#[derive(Clone, Copy, PartialEq)]
pub enum Room {
    /// Straight walls under a half-round ceiling.
    Vault,
    /// The same, rising to a point.
    Gothic,
    /// Flat ceiling with rounded corners.
    Flat,
    /// Uneven rock.
    Cave,
    /// Walls that step inwards to a narrow slot.
    Corbel,
}
#[derive(Clone, Copy, PartialEq)]
pub enum Lining {
    /// Courses of stone or brick: block length and height in metres.
    Blocks(f32, f32),
    /// Boards along the road.
    Planks,
    /// The inside of a hollow trunk: long ridges of wood.
    Bark,
    /// Smooth faceted rock or ice.
    Rough,
    /// Bands of coloured rock, in the hall's three colours.
    Strata,
    /// Metal plates with bright seams.
    Panels,
    /// Thick layers of sponge and cream.
    Layers,
    /// Clear panes between the ribs, so that whatever is outside shows.
    Glass,
    /// Ice walls under the clear bottom of a frozen lake.
    Lake,
}
#[derive(Clone, Copy, PartialEq)]
pub enum Hull {
    /// Battlements over a slate roof, and round towers at the gates.
    Castle,
    /// Gabled roof with deep eaves.
    Gable,
    /// A hill of rock or ice.
    Mound,
    /// Stepped sides rising to a flat top.
    Pyramid,
    /// Flat roof with tanks and chimneys.
    Works,
    /// A fallen tree, with roots at the ends and moss on top.
    Trunk,
    /// Sponge and cream under dripping icing, with cherries.
    Cake,
    /// Nothing but the frame.
    Bare,
}
#[derive(Clone, Copy, PartialEq)]
pub enum Trim {
    Torches,
    Banners(u32),
    /// Tall lit windows.
    Windows(u32),
    /// Clusters growing from floor and ceiling.
    Crystals(u32),
    /// Teeth of ice, stone or icing along the ceiling.
    Drips(u32),
    Lanterns(u32),
    /// Turning wheels on the walls.
    Gears(u32),
    Pipes(u32),
    /// Lit strips along the walls.
    Strips(u32),
    /// Round shafts of light through the roof.
    Stars(u32),
    Chandeliers,
    /// Shoals in the water outside, over the roof and past the sides.
    Fish(u32),
    /// A model from the track's packs, over the road or (false) along the walls, and its scale.
    Model(&'static str, bool, f32),
}
#[derive(Clone, Copy)]
pub struct Hall {
    pub from: f32,
    pub to: f32,
    pub shape: Room,
    pub skin: Lining,
    pub hull: Hull,
    /// Metres from the road to the crown, at the gates.
    pub high: f32,
    /// How much further each side stands back, and the crown rises, once inside.
    pub grow: [f32; 2],
    /// How much daylight is left inside.
    pub dim: f32,
    /// Walls, ribs, and the outside.
    pub cols: [u32; 3],
    pub light: [f32; 3],
    pub trims: &'static [Trim],
}

/// Barrier to wall. Leaves room for corner boards and whatever stands along the sides.
const ASIDE: f32 = 2.6;
const COLS: usize = 36;

/// A hall as built, for hanging things in.
pub struct Shell<'a> {
    t: &'a Track,
    pub h: Hall,
    seed: f32,
    /// Extra width inside, and clear ground beyond that: left and right, row by row.
    more: Vec<[f32; 2]>,
    past: Vec<[f32; 2]>,
}
const ROW: f32 = 1.5;
impl<'a> Shell<'a> {
    pub fn new(t: &'a Track, index: usize) -> Self {
        let h = t.def().halls[index];
        let rows = ((h.to - h.from) / ROW).round() as usize;
        let mut sh = Shell { t, h, seed: (t.index * 17 + index * 5) as f32, more: vec![], past: vec![] };
        let most = match h.hull {
            Hull::Mound => 16.,
            Hull::Pyramid => 20.,
            Hull::Trunk => 4.,
            _ => 2.,
        };
        // Clear ground on each side. The narrowest nearby, so that the sides do not zigzag.
        let raw = par(rows + 1, |i| [-1f32, 1.].map(|side| sh.free(sh.s(i, rows), side, h.grow[0] + most)));
        let near = |i: usize| i.saturating_sub(5)..=(i + 5).min(rows);
        let low: Vec<[f32; 2]> = (0..=rows).map(|i| [0, 1].map(|k| raw[near(i)].iter().map(|r| r[k]).fold(f32::MAX, f32::min))).collect();
        let free: Vec<[f32; 2]> = (0..=rows).map(|i| [0, 1].map(|k| low[near(i)].iter().map(|r| r[k]).sum::<f32>() / near(i).count() as f32)).collect();
        sh.more = (0..=rows).map(|i| free[i].map(|f| (h.grow[0] * sh.deep(sh.s(i, rows))).min(f - 2.6).max(0.))).collect();
        sh.past = (0..=rows).map(|i| [0, 1].map(|k| (free[i][k] - sh.more[i][k]).clamp(1.8, most))).collect();
        sh
    }
    fn s(&self, i: usize, rows: usize) -> f32 {
        self.h.from + (self.h.to - self.h.from) * i as f32 / rows as f32
    }
    /// 0 at the gates, 1 in the chamber between them.
    pub fn deep(&self, s: f32) -> f32 {
        // Buildings open out at once, caves little by little
        let run = if matches!(self.h.hull, Hull::Mound | Hull::Pyramid | Hull::Trunk) { 34. } else { 13. };
        smooth(0., run, (s - self.h.from).min(self.h.to - s))
    }
    fn row(v: &[[f32; 2]], at: f32, side: f32) -> f32 {
        let x = (at * (v.len() - 1) as f32).clamp(0., (v.len() - 1) as f32);
        let k = (side > 0.) as usize;
        mix(v[x as usize][k], v[(x as usize + 1).min(v.len() - 1)][k], x.fract())
    }
    fn part(&self, s: f32) -> f32 {
        (s - self.h.from) / (self.h.to - self.h.from)
    }
    /// How far the wall stands from the barrier.
    pub fn aside(&self, s: f32, side: f32) -> f32 {
        ASIDE + if self.more.is_empty() { 0. } else { Self::row(&self.more, self.part(s), side) }
    }
    /// From the middle of the road to the wall.
    pub fn wide(&self, s: f32, side: f32) -> f32 {
        self.t.frame(s).hw + self.t.shoulder + self.aside(s, side)
    }
    pub fn tall(&self, s: f32) -> f32 {
        self.h.high + self.h.grow[1] * self.deep(s)
    }
    /// A place in the hall: fraction of the way across (-1..1), and metres up from the deck.
    pub fn p(&self, s: f32, x: f32, y: f32) -> Vec3 {
        let f = self.t.frame(s);
        let lat = x * self.wide(s, x);
        f.pos + f.right * lat + Vec3::Y * (y + f.bank * lat.clamp(-f.hw, f.hw))
    }
    /// A place `off` metres behind the barrier.
    pub fn by(&self, s: f32, side: f32, off: f32, y: f32) -> Vec3 {
        let w = self.wide(s, side);
        self.p(s, side * (w - self.aside(s, side) + off) / w, y)
    }
    /// Turned to face the road from that side.
    pub fn facing(&self, s: f32, side: f32) -> Quat {
        turned(yaw_of(self.t.frame(s).right * -side))
    }
    /// Stand a model between barrier and wall, facing the road, if it fits there.
    pub fn stand(&self, x: &mut Ctx, name: &str, s: f32, side: f32, scale: f32) -> bool {
        let r = x.shapes[name].foot * scale;
        let room = self.aside(s, side);
        if room < r * 2. + 0.4 {
            return false;
        }
        // Nearer the wall than the road
        let p = self.by(s, side, (room - r - 0.3).min(room * 0.5 + r), 0.12);
        x.place(name, at(p).with_rotation(self.facing(s, side)).with_scale(Vec3::splat(scale)));
        true
    }
    /// Evenly spaced places `step` metres apart, clear of the gates.
    pub fn along(&self, step: f32) -> Vec<f32> {
        let (a, b) = (self.h.from + 7., self.h.to - 7.);
        let n = ((b - a) / step).floor().max(1.) as usize;
        (0..n).map(|k| a + (b - a) * (k as f32 + 0.5) / n as f32).collect()
    }
    /// The inside, from the left foot over the top to the right foot.
    pub fn inner(&self, s: f32, u: f32) -> (f32, f32) {
        let h = self.tall(s);
        let foot = h * 0.42;
        let side = (u * 2. - 1.).signum();
        let v = 1. - (u * 2. - 1.).abs(); // 0 at a foot, 1 at the crown
        const WALL: f32 = 0.34;
        let arch = ((v - WALL) / (1. - WALL)).max(0.);
        let up = (v / WALL).min(1.);
        let (x, y) = match self.h.shape {
            _ if v < WALL && self.h.shape != Room::Cave && self.h.shape != Room::Corbel => (1., foot * up),
            Room::Vault => ((arch * PI / 2.).cos(), foot + (h - foot) * (arch * PI / 2.).sin()),
            Room::Gothic => {
                // Two arcs that meet in a point
                let a = arch * PI / 3.;
                (2. * a.cos() - 1., foot + (h - foot) * a.sin() / (PI / 3.).sin())
            }
            Room::Flat => {
                let e = |v: f32| v.abs().powf(0.42);
                (e((arch * PI / 2.).cos()), foot + (h - foot) * e((arch * PI / 2.).sin()))
            }
            Room::Corbel => {
                let step = (v * 9.).floor() / 9.;
                let within = ((v * 9.).fract() * 2.).min(1.);
                (1. - 0.72 * ((step + (((v * 9.).fract() * 2. - 1.).max(0.)) / 9.) * 1.06).min(1.).powf(1.25), h * (step + within / 9.).min(1.))
            }
            Room::Cave => {
                let a = v * PI / 2.;
                let bulge = 0.9 + 0.2 * noise(s * 0.11 + self.seed, u * 7., 0);
                // Buttresses of rock reach into the room, though never as far as the road
                let w = self.wide(s, side);
                let reach = 0.75 * (self.aside(s, side) - ASIDE) / w * smooth(0.45, 0.75, noise(s * 0.085 + self.seed, 3. + side, 0));
                (a.cos().max(0.).powf(0.62) * (0.985 + 0.12 * (bulge - 0.9) - reach), h * a.sin().powf(0.8) * bulge)
            }
        };
        (side * x, y)
    }
    /// Metres past the wall at a gate before another road or a flight is in the way.
    fn free(&self, s: f32, side: f32, most: f32) -> f32 {
        let mut far = 1.8;
        while far < most {
            let lat = self.wide(s, side) + far + 1.;
            let p = self.t.point(s, side * lat);
            let (d, k) = self.t.nearest(p.x, p.z);
            // On the inside of a bend, stop short of where the sides would cross
            if d < self.t.hw[k] + self.t.shoulder + 1.6 || d < lat - 1.5 || self.t.aloft(p.x, p.z).is_some_and(|a| a.0 < 1.) {
                break;
            }
            far += 1.;
        }
        far
    }
    /// The outside, matching `inner` point for point: metres beyond the wall line, and height.
    fn outer(&self, s: f32, u: f32) -> (f32, f32) {
        let h = self.tall(s);
        let side = (u * 2. - 1.).signum();
        let v = 1. - (u * 2. - 1.).abs();
        let w = self.wide(s, side);
        let room = Self::row(&self.past, self.part(s), side);
        // Rises from each gate towards the middle
        let ends = ((s - self.h.from).min(self.h.to - s) / 26.).clamp(0., 1.);
        let swell = (ends * PI / 2.).sin();
        let (x, y) = match self.h.hull {
            Hull::Castle => match v {
                v if v < 0.5 => (w + 2., -3. + (h + 5.5) * v / 0.5),
                v if v < 0.56 => (w + 2. - (v - 0.5) / 0.06 * 2.2, h + 2.5),
                v if v < 0.6 => (w - 0.2, h + 2.5 - (v - 0.56) / 0.04 * 1.6),
                v => ((w - 0.2) * (1. - (v - 0.6) / 0.4), h + 0.9 + 6.6 * (v - 0.6) / 0.4),
            },
            Hull::Gable => match v {
                v if v < 0.42 => (w + 1.2, -3. + (h * 0.72 + 3.) * v / 0.42),
                v if v < 0.48 => (w + 1.2 + (v - 0.42) / 0.06 * 1.6, h * 0.72 - (v - 0.42) / 0.06 * 0.5),
                v => ((w + 2.8) * (1. - (v - 0.48) / 0.52), h * 0.72 - 0.5 + (h * 0.28 + 5.) * (v - 0.48) / 0.52),
            },
            Hull::Mound => {
                let a = v * PI / 2.;
                let n = fbm(s * 0.05 + self.seed, u * 5., 3, 0) - 0.5;
                let peak = h + 2.6 + swell * (room * 0.7).min(9.) + n * 5. * swell;
                ((w + 1.6 + (room - 1.6) * (0.35 + 0.65 * swell)) * a.cos().max(0.).powf(0.8), -4. + (peak + 4.) * a.sin().powf(0.9))
            }
            Hull::Pyramid => {
                let peak = h + 2. + swell * 10.;
                let q = v * 8.;
                let step = q.floor() / 8.;
                let (rise, tread) = ((q.fract() * 2.).min(1.) / 8., (q.fract() * 2. - 1.).max(0.) / 8.);
                ((w + 1.6 + (room - 1.6) * swell) * (1. - (step + tread).min(1.) * 0.78), -3. + (peak + 3.) * (step + rise).min(1.))
            }
            Hull::Trunk => {
                let a = v * PI / 2.;
                let bark = 0.55 * noise(u * 44., s * 0.03, 0) + 0.7 * noise(s * 0.05, u * 6., 0);
                ((w + 1.5 + bark) * a.cos().max(0.).powf(0.7), -3. + (h + 5.4 + bark) * a.sin().powf(0.85))
            }
            Hull::Cake => match v {
                v if v < 0.5 => (w + 1.4, -3. + (h + 4.4) * v / 0.5),
                v if v < 0.56 => (w + 1.4 - 1.2 * (1. - ((v - 0.5) / 0.06 * PI / 2.).cos()), h + 1.4 + 0.9 * ((v - 0.5) / 0.06 * PI / 2.).sin()),
                v => ((w + 0.2) * (1. - (v - 0.56) / 0.44), h + 2.3),
            },
            Hull::Works | Hull::Bare => match v {
                v if v < 0.5 => (w + 1.4, -3. + (h + 4.6) * v / 0.5),
                v => ((w + 1.4) * (1. - (v - 0.5) / 0.5), h + 1.6),
            },
        };
        (side * x, y)
    }
    fn out(&self, s: f32, u: f32) -> Vec3 {
        let (d, y) = self.outer(s, u);
        let f = self.t.frame(s);
        f.pos + f.right * d + Vec3::Y * y
    }
}

pub fn shade(c: Col, k: f32) -> Col {
    [c[0] * k, c[1] * k, c[2] * k, c[3]]
}

pub fn build(x: &mut Ctx) {
    for i in 0..x.t.def().halls.len() {
        hall(x, i);
    }
}

fn hall(x: &mut Ctx, index: usize) {
    let t = x.t;
    let sh = Shell::new(t, index);
    let h = sh.h;
    let long = h.to - h.from;
    let rows = sh.more.len() - 1;
    let [wall, rib, outside] = h.cols.map(hex);

    // Scenery keeps off, inside and out
    for i in (0..=rows).step_by(3) {
        let s = sh.s(i, rows);
        let f = t.frame(s);
        x.keep.push((f.pos, sh.wide(s, -1.).min(sh.wide(s, 1.))));
        for (k, side) in [-1., 1.].into_iter().enumerate() {
            let (w, r) = (sh.wide(s, side), sh.past[i][k]);
            x.keep.push((f.pos + f.right * side * (w - 4.), 4.));
            x.keep.push((f.pos + f.right * side * (w + r * 0.5), r * 0.6 + 1.5));
        }
        x.shade.push((f.pos, 13. + h.grow[0] * 0.5, 0.42));
    }

    skin(x, &sh, rows, wall);
    ribs(x, &sh, rib);
    floor(x, &sh, rows, wall);
    if h.hull != Hull::Bare {
        hull(x, &sh, rows, outside, rib);
    }
    for (s, dir) in [(h.from, -1.), (h.to, 1.)] {
        gate(x, &sh, s, dir, outside, rib);
    }
    for trim in h.trims {
        dress(x, &sh, *trim, rib);
    }
    let n = (long / 26.).ceil() as usize;
    for k in 0..n {
        let s = h.from + long * (k as f32 + 0.5) / n as f32;
        let tall = sh.tall(s);
        x.lamp(sh.p(s, 0., tall * 0.6), h.light, 2_600_000. * (tall / 13.).powi(2), 34. + h.grow[0]);
    }
}

/// The walls and ceiling, as seen from the road.
fn skin(x: &mut Ctx, sh: &Shell, rows: usize, wall: Col) {
    let h = sh.h;
    let long = h.to - h.from;
    // Everything is drawn from the inside: along the road, then across from left to right
    let patch = |m: &mut Mb, s: [f32; 2], u: [f32; 2], lift: f32, c: Col| {
        let p = |s: f32, u: f32| {
            let (a, y) = sh.inner(s, u);
            let k = lift / sh.wide(s, a);
            sh.p(s, a * (1. - k), y - lift * (y / sh.tall(s)).powi(2))
        };
        m.quad([p(s[0], u[0]), p(s[1], u[0]), p(s[1], u[1]), p(s[0], u[1])], [[0.; 2]; 4], c);
    };
    let (mut m, mut glow, mut glass) = (Mb::new(), Mb::new(), Mb::new());
    for part in 0..rows.div_ceil(24) {
        let (from, to) = (part * 24, ((part + 1) * 24).min(rows));
        for i in from..to {
            let s = [h.from + long * i as f32 / rows as f32, h.from + long * (i + 1) as f32 / rows as f32];
            let high = sh.tall(s[0]);
            for j in 0..COLS {
                let u = [j as f32 / COLS as f32, (j + 1) as f32 / COLS as f32];
                let y = sh.inner(s[0], (u[0] + u[1]) / 2.).1;
                // Darker towards the roof and in the angle with the floor
                let dim = 1.06 - 0.36 * (y / high).powi(2) - 0.22 * smooth(1.6, 0., y);
                let r = hash2(i as i32 + 7, j as i32 + t_seed(sh));
                match h.skin {
                    Lining::Blocks(..) => patch(&mut m, s, u, 0., shade(wall, 0.42 * dim)),
                    Lining::Planks => {
                        patch(&mut m, s, u, 0., shade(wall, 0.3));
                        let board = hash2(j as i32 * 3 + 1, i as i32 / 4 + (j % 3) as i32);
                        patch(&mut m, s, u, 0.05 * (j % 2) as f32, shade(wall, dim * (0.68 + 0.5 * board)));
                    }
                    Lining::Lake if y > high * 0.72 => {
                        patch(&mut glass, s, u, 0., mix_col(wall, [1.; 4], 0.5 * r));
                        // White cracks wander through the ice
                        if noise(s[0] * 0.4, u[0] * 40., 0) > 0.6 && r > 0.35 {
                            patch(&mut glow, [s[0], s[0] + 0.12], u, 0.05, [1.5, 2.1, 2.4, 1.]);
                            patch(&mut glow, s, [u[0], u[0] + 0.0022], 0.05, [1.5, 2.1, 2.4, 1.]);
                        }
                    }
                    Lining::Bark => {
                        // Grain that runs the length of the trunk, with a ridge every so often
                        let grain = noise(u[0] * 90., s[0] * 0.035, 0);
                        let ridge = noise(u[0] * 34. + 0.02 * s[0], 9., 0);
                        patch(&mut m, s, u, 0., shade(wall, 0.25));
                        patch(&mut m, s, u, 0.1 + 0.55 * ridge, shade(wall, dim * (0.45 + 0.75 * grain + 0.1 * r)));
                    }
                    Lining::Strata => {
                        let wave = y + 1.4 * noise(s[0] * 0.05, 2. + u[0], 0) + 0.3 * r;
                        let cols = [h.cols[0], h.cols[1], h.cols[0], h.cols[2]].map(hex);
                        let band = (wave / 1.7) as usize;
                        patch(&mut m, s, u, 0., shade(cols[band % 4], dim * (0.66 + 0.2 * r + 0.3 * hash2(band as i32, 4))));
                    }
                    Lining::Rough | Lining::Lake => {
                        let n = noise(s[0] * 0.23, u[0] * 11. + sh.seed, 0);
                        patch(&mut m, s, u, 0., shade(wall, dim * (0.62 + 0.5 * n + 0.22 * r)));
                    }
                    Lining::Panels => {
                        let plate = hash2(i as i32 / 4, j as i32 / 4 + 3);
                        patch(&mut m, s, u, 0., shade(wall, dim * (0.72 + 0.4 * plate)));
                        if j % 4 == 0 && i % 4 != 0 && (4..COLS - 3).contains(&j) && plate > 0.55 {
                            patch(&mut glow, s, [u[0], u[0] + 0.12 / COLS as f32], 0.06, light(h.light, 2.4));
                        }
                    }
                    Lining::Layers => {
                        let band = (y / high * 7.) as usize;
                        patch(&mut m, s, u, 0., shade(wall, 0.4 * dim));
                        let c = if band % 2 == 1 { hex(0xFFF6E8) } else { wall };
                        patch(&mut m, s, u, if band % 2 == 1 { 0.22 } else { 0. }, shade(c, dim * (0.9 + 0.16 * r)));
                    }
                    Lining::Glass => {
                        if y < 1.3 {
                            patch(&mut m, s, u, 0., shade(wall, dim));
                        } else {
                            patch(&mut glass, s, u, 0., wall);
                        }
                    }
                }
            }
        }
        // Stones stand a little proud of dark joints
        if let Lining::Blocks(l, tall) = h.skin {
            let mid = (h.from + h.to) / 2.;
            let around = sh.tall(mid) * 2. + (sh.wide(mid, -1.) + sh.wide(mid, 1.)) * 0.7;
            let courses = (around / tall) as usize;
            let (a, b) = (h.from + long * from as f32 / rows as f32, h.from + long * to as f32 / rows as f32);
            let n = ((b - a) / l).round().max(1.) as usize;
            let l = (b - a) / n as f32;
            for j in 0..courses {
                let u = [(j as f32 + 0.04) / courses as f32, (j as f32 + 0.96) / courses as f32];
                let y = sh.inner(a, (u[0] + u[1]) / 2.).1;
                let dim = 1.08 - 0.36 * (y / sh.tall(a)).powi(2) - 0.2 * smooth(1.6, 0., y);
                for i in 0..n {
                    let off = if j % 2 == 0 { 0. } else { 0.5 };
                    let s = [a + l * (i as f32 + off + 0.02), a + l * (i as f32 + off + 0.98)].map(|s| s.min(b));
                    if s[1] - s[0] < 0.1 {
                        continue;
                    }
                    let r = hash2((part * 99 + i) as i32, j as i32 + t_seed(sh));
                    patch(&mut m, s, u, 0.06 + 0.07 * r, shade(wall, dim * (0.78 + 0.42 * r)));
                }
            }
        }
        if m.len() > 0 {
            let (rough, metal) = match h.skin {
                Lining::Panels => (0.42, 0.5),
                Lining::Rough | Lining::Lake if wall[2] > wall[0] * 1.6 => (0.24, 0.),
                Lining::Planks => (0.7, 0.),
                _ => (0.86, 0.),
            };
            x.solid(std::mem::take(&mut m), rough, metal);
        }
        if glow.len() > 0 {
            x.glow(std::mem::take(&mut glow));
        }
        if glass.len() > 0 {
            let mut g = std::mem::take(&mut glass);
            g.finish(0.08, 0.);
            let mesh = x.meshes.add(g.packed());
            x.c.spawn((WorldPart, Mesh3d(mesh), MeshMaterial3d(x.kit.ghost.clone()), Transform::IDENTITY, NotShadowCaster));
        }
    }
}
fn t_seed(sh: &Shell) -> i32 {
    sh.seed as i32
}
fn light(c: [f32; 3], k: f32) -> Col {
    [c[0] * k, c[1] * k, c[2] * k, 1.]
}

/// Arches every dozen metres.
fn ribs(x: &mut Ctx, sh: &Shell, c: Col) {
    let h = sh.h;
    if matches!(h.shape, Room::Cave | Room::Corbel) || h.skin == Lining::Bark {
        return;
    }
    let n = ((h.to - h.from) / 12.).round().max(1.) as usize;
    let mut m = Mb::new();
    for k in 0..=n {
        let s = (h.from + (h.to - h.from) * k as f32 / n as f32).clamp(h.from + 0.4, h.to - 0.4);
        let pts: Vec<Vec3> = (0..=32).map(|i| {
            let (a, y) = sh.inner(s, i as f32 / 32.);
            sh.p(s, a * 0.985, y - 0.12)
        }).collect();
        m.tube(&pts, &[0.42], c, 8);
        for side in [-1., 1.] {
            let q = turned(yaw_of(sh.t.frame(s).tan));
            m.cube(sh.p(s, side * 0.975, 0.5), Vec3::new(0.62, 0.7, 0.62), q, shade(c, 0.85));
            m.cube(sh.p(s, side * 0.98, sh.tall(s) * 0.42), Vec3::new(0.6, 0.24, 0.6), q, shade(c, 1.1));
        }
    }
    x.solid(m, 0.6, if h.skin == Lining::Panels { 0.6 } else { 0. });
}

/// The strip between barrier and wall.
fn floor(x: &mut Ctx, sh: &Shell, rows: usize, c: Col) {
    let h = sh.h;
    let mut m = Mb::new();
    for i in 0..rows {
        let s = [0, 1].map(|k| h.from + (h.to - h.from) * (i + k) as f32 / rows as f32);
        for side in [-1f32, 1.] {
            // Slabs a couple of metres across
            let n = (sh.aside(s[0], side) / 2.2).ceil() as usize;
            for j in 0..n {
                let p = |s: f32, j: usize| sh.by(s, side, 0.3 + (sh.aside(s, side) + 0.2) * j as f32 / n as f32, 0.14);
                let mut q = [p(s[0], j), p(s[0], j + 1), p(s[1], j + 1), p(s[1], j)];
                if side < 0. {
                    q.reverse();
                }
                m.quad(q, [[0.; 2]; 4], shade(c, 0.46 + 0.14 * ((i / 2 + j) % 2) as f32 + 0.06 * hash2(i as i32, j as i32)));
            }
        }
    }
    x.solid(m, 0.85, 0.);
}

fn hull(x: &mut Ctx, sh: &Shell, rows: usize, c: Col, trim: Col) {
    let h = sh.h;
    let long = h.to - h.from;
    let s = |i: usize| h.from + long * i as f32 / rows as f32;
    let roof = match h.hull {
        Hull::Castle => 0.6,
        Hull::Gable => 0.48,
        _ => 2.,
    };
    for part in 0..rows.div_ceil(32) {
        let mut m = Mb::new();
        for i in part * 32..((part + 1) * 32).min(rows) {
            for j in 0..COLS {
                let u = [j, j + 1].map(|j| j as f32 / COLS as f32);
                let v = 1. - (u[0] + u[1] - 1.).abs();
                // The lake lies open to the sky
                if h.skin == Lining::Lake && v > 0.5 {
                    continue;
                }
                let r = hash2(i as i32 / 2 + (j % 2) as i32, j as i32);
                let mut k = 0.84 + 0.26 * r;
                let mut col = c;
                if v > roof {
                    col = trim;
                    k *= 0.72;
                } else if h.hull == Hull::Mound && sh.out(s(i), u[0]).y - sh.t.frame(s(i)).pos.y > sh.tall(s(i)) + 2. {
                    // Snow, moss or ash settles on top
                    col = mix_col(c, trim, 0.45);
                }
                if h.hull == Hull::Trunk {
                    // Long plates of bark, and moss where the rain lies
                    let grain = hash2(j as i32, (i as i32 / 6) + (j % 3) as i32);
                    col = if v > 0.62 + 0.2 * grain { hex(0x4F8A3A) } else { c };
                    k = 0.62 + 0.55 * grain;
                } else if h.hull == Hull::Cake {
                    let y = sh.outer(s(i), (u[0] + u[1]) / 2.).1;
                    col = if v > 0.49 { trim } else if (y / 2.6).rem_euclid(2.) > 1.35 { hex(0xFFF6E8) } else { hex(0xE8A860) };
                    k = 0.95 + 0.08 * r;
                }
                let q = [sh.out(s(i), u[0]), sh.out(s(i), u[1]), sh.out(s(i + 1), u[1]), sh.out(s(i + 1), u[0])];
                m.quad(q, [[0.; 2]; 4], shade(col, k));
            }
            if h.hull == Hull::Castle && i % 2 == 0 {
                for u in [0.262, 0.738] {
                    let q = turned(yaw_of(sh.t.frame(s(i)).tan));
                    m.cube(sh.out(s(i), u) + Vec3::Y * 0.55, Vec3::new(0.5, 0.75, 0.72), q, shade(c, 1.08));
                }
            }
        }
        x.solid(m, 0.88, 0.);
    }
    if h.hull == Hull::Cake {
        // Icing runs down the sides, and cherries sit in cream along the top
        let mut m = Mb::new();
        for k in 0..(long / 1.7) as i32 {
            let at = h.from + (k as f32 + 0.5) * 1.7;
            for side in [-1f32, 1.] {
                let r = hash2(k, side as i32 + 4);
                let u = |v: f32| 0.5 + side * (0.5 - v / 2.);
                let top = sh.out(at, u(0.52));
                let far = sh.t.frame(at).right * side * 0.12;
                let drop = 1.2 + 3.6 * r;
                m.tube(&[top, top + far * 3. - Vec3::Y * 0.8, top + far * 3. - Vec3::Y * drop], &[0.75, 0.62, 0.42], trim, 9);
                m.sq(top + far * 3. - Vec3::Y * drop, Vec3::new(0.52, 0.66, 0.52), (1., 1.), Quat::IDENTITY, trim, 10);
                if k % 5 == 2 {
                    let p = sh.out(at, u(0.7));
                    m.sq(p + Vec3::Y * 0.6, Vec3::new(1.9, 1.1, 1.9), (0.9, 1.), Quat::IDENTITY, hex(0xFFF6E8), 16);
                    m.sq(p + Vec3::Y * 2.3, Vec3::splat(1.15), (1., 1.), Quat::IDENTITY, hex(0xE01838), 18);
                    m.tube(&[p + Vec3::Y * 3.3, p + Vec3::new(0.2, 4.4, 0.2), p + Vec3::new(0.8, 5.2, 0.5)], &[0.09], hex(0x5A8A2A), 6);
                }
            }
        }
        x.solid(m, 0.25, 0.);
    }
    if h.hull == Hull::Trunk {
        // Stumps of the boughs it lost
        let mut m = Mb::new();
        for (k, at) in sh.along(19.).into_iter().enumerate() {
            let side = if k % 2 == 0 { -1. } else { 1. };
            let p = sh.out(at, 0.5 + side * 0.2);
            let f = sh.t.frame(at);
            let d = (Vec3::Y + f.right * side * 0.7 + f.tan * 0.5).normalize();
            m.tube(&[p - d * 1.5, p + d * 2.4, p + d * 5.2], &[2.1, 1.35, 1.15], c, 11);
            m.cyl(p + d * 5.1, p + d * 5.3, 0.95, hex(0xD8A468), 12);
            m.cyl(p + d * 5.2, p + d * 5.36, 0.5, hex(0xB07A44), 12);
        }
        x.solid(m, 0.9, 0.);
    }
    if h.hull == Hull::Works {
        let mut m = Mb::new();
        let n = (long / 22.) as usize;
        for k in 0..n {
            let at = h.from + long * (k as f32 + 0.5) / n as f32;
            let side = if k % 2 == 0 { -1. } else { 1. };
            let p = sh.p(at, side * 0.6, sh.tall(at) + 1.4);
            m.tube(&[p, p + Vec3::Y * 9., p + Vec3::Y * 9.6], &[1.5, 1.15, 1.4], trim, 16);
            let q = turned(yaw_of(sh.t.frame(at).tan));
            m.cube(sh.p(at, -side * 0.45, sh.tall(at) + 2.6), Vec3::new(3.4, 1.3, 2.4), q, shade(c, 1.15));
        }
        x.solid(m, 0.6, 0.2);
    }
}

/// The face at one end, closing the space between inside and outside, and what frames it.
fn gate(x: &mut Ctx, sh: &Shell, s: f32, dir: f32, c: Col, trim: Col) {
    let h = sh.h;
    let f = sh.t.frame(s);
    let q = turned(yaw_of(f.tan * dir));
    let mut m = Mb::new();
    if h.hull != Hull::Bare {
        const RINGS: usize = 5;
        for j in 0..COLS {
            let p = |j: usize, k: usize| {
                let u = j as f32 / COLS as f32;
                let (a, y) = sh.inner(s, u);
                sh.p(s, a, y).lerp(sh.out(s, u), k as f32 / RINGS as f32)
            };
            for k in 0..RINGS {
                let mut q = [p(j, k), p(j + 1, k), p(j + 1, k + 1), p(j, k + 1)];
                if dir < 0. {
                    q.reverse();
                }
                let col = match h.hull {
                    // Growth rings
                    Hull::Trunk => [hex(0xE0AE70), hex(0xC48A4C), hex(0xE0AE70), hex(0xB87C42), c][k],
                    Hull::Cake => [hex(0xFFF6E8), hex(0xE8A860), hex(0xFFF6E8), hex(0xE8A860), trim][k],
                    _ => shade(c, 0.8 + 0.3 * hash2(j as i32 / 2 * 5 + k as i32, k as i32)),
                };
                m.quad(q, [[0.; 2]; 4], col);
            }
        }
    }
    // A heavy moulding round the opening, in two steps
    for (r, out, k) in [(0.75, 0.3, 1.), (0.42, 1., 1.25)] {
        let pts: Vec<Vec3> = (0..=40).map(|i| {
            let (a, y) = sh.inner(s, i as f32 / 40.);
            let w = 1. + (out - 0.3) / sh.wide(s, 1.);
            sh.p(s, a * w, y * (1. + (out - 0.3) / h.high) - if i == 0 || i == 40 { 1. } else { 0. }) + f.tan * dir * 0.35
        }).collect();
        m.tube(&pts, &[r], shade(trim, k), 10);
    }
    let w = sh.wide(s, 1.);
    let foot = |side: f32, off: f32| f.pos + f.right * side * (w + off) - Vec3::Y * 3.;
    match h.hull {
        Hull::Castle => {
            for side in [-1., 1.] {
                // Round towers with a flared top and a pointed roof
                let p = foot(side, 1.4) + f.tan * dir * 0.4;
                let top = h.high + 8.;
                m.tube(&[p, p + Vec3::Y * top, p + Vec3::Y * (top + 0.8), p + Vec3::Y * (top + 2.6)], &[2.5, 2.3, 3., 3.], c, 20);
                m.tube(&[p + Vec3::Y * (top + 2.6), p + Vec3::Y * (top + 10.)], &[3.5, 0.04], shade(trim, 0.8), 20);
                for k in 0..10 {
                    let a = TAU * k as f32 / 10.;
                    m.cube(p + Vec3::new(a.cos() * 2.9, top + 2.9, a.sin() * 2.9), Vec3::new(0.42, 0.5, 0.42), turned(-a), shade(c, 1.1));
                }
            }
        }
        Hull::Gable => {
            // Barge boards along the slope, crossed at the ridge
            for side in [-1., 1.] {
                let ridge = sh.out(s, 0.5) + f.tan * dir * 0.5;
                let eave = sh.out(s, 0.5 + side * 0.26) + f.tan * dir * 0.5;
                m.tube(&[eave, ridge + (ridge - eave).normalize() * 1.6], &[0.34], trim, 6);
                m.cube(foot(side, 0.7) + Vec3::Y * (h.high * 0.36 + 3.) + f.tan * dir * 0.3, Vec3::new(0.55, h.high * 0.36, 0.55), q, trim);
            }
        }
        Hull::Mound if h.skin == Lining::Rough => {
            // The geode's crystals burst out round its mouth
            for k in 0..15 {
                let (a, y) = sh.inner(s, (k as f32 + 0.5) / 15.);
                let p = sh.p(s, a * (1. + 1.2 / w), y * (1. + 0.9 / h.high));
                let away = (p - f.pos - Vec3::Y * h.high * 0.35).normalize();
                cluster(&mut m, p, away + f.tan * dir * 0.45, 4. + 4.5 * hash2(k, 31), shade(trim, 1.5), k + 200);
            }
        }
        Hull::Trunk => {
            // Roots splay from the foot, and a torn edge stands up all round
            for k in 0..14 {
                let (a, y) = sh.inner(s, (k as f32 + 0.5) / 14.);
                let r = hash2(k, sh.seed as i32);
                let p = sh.p(s, a * (1. + 1.7 / w), y * (1. + 1.5 / h.high));
                let away = (p - f.pos - Vec3::Y * h.high * 0.3).normalize();
                let tip = p + away * (1.6 + 2.6 * r) + f.tan * dir * (1.2 + 1.6 * r);
                m.tube(&[p - f.tan * dir * 1.4, p + away * 0.7 + f.tan * dir * 0.3, tip], &[0.95, 0.7, 0.05], shade(c, 0.8 + 0.4 * r), 7);
            }
            for side in [-1., 1.] {
                for k in 0..3 {
                    let p = foot(side, 0.8 + k as f32 * 0.8) + Vec3::Y * (4.6 - k as f32);
                    let out = f.right * side * (4. + 2. * k as f32) + f.tan * dir * (1. - k as f32);
                    m.tube(&[p, p + out * 0.45 - Vec3::Y * 0.5, p + out - Vec3::Y * 3.4], &[1.1, 0.8, 0.25], shade(c, 0.95), 8);
                }
            }
        }
        Hull::Cake => {
            // Piped rosettes round the way in, and a sugar star over it
            for k in 0..19 {
                let (a, y) = sh.inner(s, (k as f32 + 0.5) / 19.);
                let p = sh.p(s, a * (1. + 0.7 / w), y * (1. + 0.6 / h.high)) + f.tan * dir * 0.7;
                m.sq(p, Vec3::splat(0.82), (1., 1.), q, if k % 2 == 0 { hex(0xFFF6E8) } else { trim }, 12);
                m.sq(p + f.tan * dir * 0.7, Vec3::splat(0.36), (1., 1.), q, hex(0xFFFFFF), 8);
            }
        }
        Hull::Mound => {
            for k in 0..12 {
                // Boulders or blocks of ice round the mouth
                let u = (k as f32 + 0.5) / 12.;
                let (a, y) = sh.inner(s, u);
                let r = 1.5 + 1.5 * hash2(k, sh.seed as i32);
                let p = sh.p(s, a * (1. + (r + 0.9) / w), y * (1. + (r + 0.7) / h.high)) + f.tan * dir * 0.3;
                m.sq(p, Vec3::new(r, r * 0.85, r * 0.9), (0.45, 0.5), q * Quat::from_euler(EulerRot::XYZ, k as f32, k as f32 * 2.1, 0.4), shade(c, 0.85 + 0.3 * hash2(k, 5)), 8);
            }
        }
        Hull::Pyramid => {
            for side in [-1., 1.] {
                m.tube(&[foot(side, 1.2), foot(side, 1.2) + Vec3::Y * (h.high + 7.)], &[1.6, 1.0], trim, 4);
                m.sq(foot(side, 1.2) + Vec3::Y * (h.high + 7.4), Vec3::splat(1.1), (1., 1.), q, hex(0xFFCB4A), 14);
            }
            let p = f.pos + Vec3::Y * (h.high + 2.4) + f.tan * dir * 0.6;
            m.sq(p, Vec3::new(4.6, 1.3, 0.5), (0.4, 1.), q, hex(0xFFCB4A), 20);
            m.sq(p + f.tan * dir * 0.3, Vec3::splat(0.95), (1., 1.), q, hex(0x1FA7B8), 16);
        }
        Hull::Works | Hull::Bare => {
            let bar = h.high + 1.1;
            m.cube(f.pos + Vec3::Y * bar + f.tan * dir * 0.4, Vec3::new(w + 1.8, 0.8, 0.7), q, trim);
            for side in [-1., 1.] {
                m.cube(foot(side, 0.9) + Vec3::Y * (bar / 2. + 1.5) + f.tan * dir * 0.4, Vec3::new(0.9, bar / 2. + 1.5, 0.7), q, trim);
            }
        }
    }
    x.solid(m, 0.7, if matches!(h.hull, Hull::Works | Hull::Bare) { 0.45 } else { 0. });
}

/// Light falling from `top` to `foot`: bright down the middle, gone at the edges and by the floor.
pub fn shaft(m: &mut Mb, top: Vec3, foot: Vec3, r: (f32, f32), c: Col) {
    let d = (foot - top).normalize();
    let (e, g) = (d.any_orthonormal_vector(), d.cross(d.any_orthonormal_vector()));
    for i in 0..4 {
        let a = PI * i as f32 / 4.;
        let out = e * a.cos() + g * a.sin();
        let base = m.len() as u32;
        const V: usize = 6;
        const U: usize = 8;
        for j in 0..=V {
            let v = j as f32 / V as f32;
            let p = top.lerp(foot, v);
            for k in 0..=U {
                let u = k as f32 / U as f32 * 2. - 1.;
                let s = (1. - u * u).powi(2) * (1. - v).powf(0.7) * smooth(0., 0.06, v + 0.03);
                m.vert(p + out * u * mix(r.0, r.1, v), g, [0.; 2], [c[0], c[1], c[2], c[3] * s]);
            }
        }
        for j in 0..V as u32 {
            for k in 0..U as u32 {
                let q = base + j * (U as u32 + 1) + k;
                m.idx.extend([q, q + 1, q + U as u32 + 1, q + 1, q + U as u32 + 2, q + U as u32 + 1]);
            }
        }
    }
}
/// A soft pool of light on the road.
pub fn pool(m: &mut Mb, t: &Track, (s, u): (f32, f32), (long, wide): (f32, f32), c: Col) {
    let base = m.len() as u32;
    const N: usize = 8;
    for j in 0..=N {
        for i in 0..=N {
            let (a, b) = (i as f32 / N as f32 * 2. - 1., j as f32 / N as f32 * 2. - 1.);
            let k = ((1. - a * a) * (1. - b * b)).max(0.);
            m.vert(t.point(s + b * long, u + a * wide) + Vec3::Y * 0.06, Vec3::Y, [0.; 2], [c[0], c[1], c[2], c[3] * k]);
        }
    }
    for j in 0..N as u32 {
        for i in 0..N as u32 {
            let q = base + j * (N as u32 + 1) + i;
            m.idx.extend([q, q + 1, q + N as u32 + 1, q + 1, q + N as u32 + 2, q + N as u32 + 1]);
        }
    }
}

/// A cut stone with a point: every face catches the light differently.
pub fn gem(m: &mut Mb, root: Vec3, tip: Vec3, fat: f32, c: Col) {
    let d = tip.normalize_or(Vec3::Y);
    let e = d.any_orthonormal_vector();
    let g = d.cross(e);
    let ring = |i: usize, r: f32, v: f32| {
        let a = TAU * (i % 6) as f32 / 6.;
        root + tip * v + (e * a.cos() + g * a.sin()) * r
    };
    for i in 0..6 {
        let k = [1.25, 0.8, 0.5, 0.62, 0.95, 1.5][i];
        m.quad([ring(i, fat * 0.72, 0.), ring(i + 1, fat * 0.72, 0.), ring(i + 1, fat, 0.7), ring(i, fat, 0.7)], [[0.; 2]; 4], shade(c, k));
        let top = root + tip;
        m.quad([ring(i, fat, 0.7), ring(i + 1, fat, 0.7), top, top], [[0.; 2]; 4], shade(c, k * 1.35));
    }
}
/// A bunch of them, `big` metres high, leaning outwards from `up`.
pub fn cluster(m: &mut Mb, p: Vec3, up: Vec3, big: f32, c: Col, seed: i32) {
    let e = up.normalize().any_orthonormal_vector();
    let g = up.normalize().cross(e);
    for n in 0..7 {
        let r = |k: i32| hash2(seed * 13 + n, k);
        let a = TAU * (n as f32 / 6. + 0.1 * r(1));
        let out = if n == 0 { 0. } else { 0.55 + 0.35 * r(2) };
        let tall = big * if n == 0 { 1. } else { 0.35 + 0.4 * r(3) };
        let lean = (up.normalize() + (e * a.cos() + g * a.sin()) * out).normalize();
        gem(m, p - up.normalize() * 0.3 + (e * a.cos() + g * a.sin()) * out * big * 0.12, lean * tall, big * 0.09 * (0.8 + 0.6 * r(4)), shade(c, 0.75 + 0.5 * r(5)));
    }
}

/// One kind of ornament, all along the hall.
fn dress(x: &mut Ctx, sh: &Shell, trim: Trim, iron: Col) {
    let h = sh.h;
    let long = h.to - h.from;
    let bays = (long / 12.).round().max(1.) as usize;
    let mid = |k: usize| h.from + long * (k as f32 + 0.5) / bays as f32;
    // How far across the wall stands at a height
    let across = |s: f32, y: f32| (0..=60).map(|i| sh.inner(s, 0.5 + i as f32 / 120.)).filter(|p| p.1 >= y).map(|p| p.0).fold(0f32, f32::max);
    let (mut m, mut g) = (Mb::new(), Mb::new());
    let lamp = light(h.light, 5.);
    for k in 0..bays {
        let s = mid(k);
        let f = sh.t.frame(s);
        let high = sh.tall(s);
        for side in [-1f32, 1.] {
            let q = turned(yaw_of(f.right * side)); // local -Z into the wall
            let on = |y: f32, off: f32| sh.p(s, side * (across(s, y) - off / sh.wide(s, side)), y);
            match trim {
                Trim::Torches => {
                    let p = on(3.4, 0.75);
                    m.tube(&[on(2.7, 0.1), on(2.6, 0.7), p], &[0.09], iron, 6);
                    m.tube(&[p, p + Vec3::Y * 0.5], &[0.2, 0.36], shade(iron, 0.7), 10);
                    g.tube(&[p + Vec3::Y * 0.45, p + Vec3::Y * 0.8, p + Vec3::Y * 1.5], &[0.28, 0.34, 0.02], lamp, 8);
                }
                Trim::Banners(c) => {
                    // Between the windows
                    let s = s + 0.5 * long / bays as f32;
                    if s > h.to - 3. {
                        continue;
                    }
                    let on = |y: f32, off: f32| sh.p(s, side * (across(s, y) - off / sh.wide(s, side)), y);
                    let top = high * 0.44;
                    let at = |a: f32, v: f32| {
                        let y = top - v * 4.2 - 0.7 * (1. - a.abs()) * smooth(0.8, 1., v);
                        on(y.max(1.), 0.55 + 0.12 * (v * 7.).sin()) + f.tan * a * 1.25
                    };
                    for j in 0..10 {
                        for i in 0..4 {
                            let (a, v) = (|i: usize| i as f32 / 2. - 1., |j: usize| j as f32 / 10.);
                            let edge = i == 0 || i == 3 || j == 0;
                            let col = if edge { hex(0xFFD76A) } else { hex(c) };
                            let mut r = [at(a(i), v(j)), at(a(i), v(j + 1)), at(a(i + 1), v(j + 1)), at(a(i + 1), v(j))];
                            if side > 0. {
                                r.reverse();
                            }
                            m.quad(r, [[0.; 2]; 4], col);
                        }
                    }
                }
                Trim::Windows(c) => {
                    // A pointed light with stone tracery, in coloured panes
                    let (lo, hi) = (high * 0.17, high * 0.5);
                    let at = |a: f32, v: f32| on(lo + (hi - lo) * v, 0.2) + f.tan * a * 1.7 * (1. - smooth(0.62, 1.02, v).powi(2));
                    for j in 0..9 {
                        for i in 0..4 {
                            let (a, v) = (|i: f32| i / 2. - 1., |j: f32| j / 9.);
                            let tone = [hex(c), hex(0xFFC64A), hex(0x4AB8FF), hex(0xFF5A78)][if (i + j) % 3 == 0 { 1 + (i * 5 + j * 3 + k) % 3 } else { 0 }];
                            let (i, j) = (i as f32, j as f32);
                            let mut r = [at(a(i + 0.05), v(j + 0.05)), at(a(i + 0.05), v(j + 0.95)), at(a(i + 0.95), v(j + 0.95)), at(a(i + 0.95), v(j + 0.05))];
                            if side < 0. {
                                r.reverse();
                            }
                            g.quad(r, [[0.; 2]; 4], scale_col(tone, 2.1));
                        }
                    }
                    for a in [-1.06, 0., 1.06] {
                        m.tube(&(0..=10).map(|j| at(a, j as f32 / 10.)).collect::<Vec<_>>(), &[0.16], iron, 6);
                    }
                    m.tube(&[at(-1.2, 0.), at(1.2, 0.)], &[0.24], iron, 6);
                }
                Trim::Crystals(c) => {
                    let r = |n: i32| hash2(k as i32 * 9 + n, side as i32 * 3 + sh.seed as i32);
                    // Along the foot of the wall, and from above
                    cluster(&mut g, on(0.2, 0.9) + f.tan * (r(1) * 5. - 2.5), Vec3::Y - f.right * side * 0.25, 2.6 + 2.6 * r(2), scale_col(hex(c), 0.8), k as i32 * 2 + (side > 0.) as i32);
                    let u = 0.5 + side * (0.1 + 0.2 * r(70));
                    let (a, y) = sh.inner(s, u);
                    cluster(&mut g, sh.p(s, a, y + 0.3), Vec3::NEG_Y, 2.2 + 2. * r(3), scale_col(hex(c), 0.7), k as i32 * 2 + 50);
                }
                Trim::Drips(c) => {
                    for n in 0..7 {
                        let r = |a: i32| hash2(k as i32 * 13 + n * 3 + a, side as i32 + sh.seed as i32);
                        let at = s + (r(0) - 0.5) * 12.;
                        if !(h.from + 1. ..h.to - 1.).contains(&at) {
                            continue;
                        }
                        let (a, y) = sh.inner(at, 0.5 + side * (0.04 + 0.27 * r(1)));
                        // Well above the driver's line
                        let len = (0.7 + 2.6 * r(2)).min((y - 7.).max(0.5));
                        let p = sh.p(at, a, y + 0.3);
                        let fat = 0.2 + 0.32 * r(3);
                        m.tube(&[p, p - Vec3::Y * len * 0.5, p - Vec3::Y * len], &[fat, fat * 0.55, 0.03], hex(c), 7);
                    }
                }
                Trim::Lanterns(c) => {
                    let p = on(high * 0.42, 1.7);
                    m.tube(&[on(high * 0.42 + 1.2, 0.1), p + Vec3::Y * 1.15, p + Vec3::Y * 0.7], &[0.06], iron, 6);
                    for y in [-0.72, 0.72] {
                        m.cyl(p + Vec3::Y * (y - 0.07), p + Vec3::Y * (y + 0.07), 0.36, iron, 12);
                    }
                    g.sq(p, Vec3::new(0.62, 0.7, 0.62), (0.8, 1.), q, scale_col(hex(c), 3.2), 14);
                }
                Trim::Gears(c) => {
                    let big = if k % 2 == 0 { 2.3 } else { 1.5 };
                    let mut w = Mb::new();
                    // Teeth round a spoked wheel, facing +Z
                    w.torus(Vec3::ZERO, Quat::from_rotation_x(PI / 2.), big * 0.8, Vec2::new(big * 0.17, 0.24), 0.4, hex(c), (28, 8));
                    for n in 0..14 {
                        let a = TAU * n as f32 / 14.;
                        w.cube(Vec3::new(a.cos(), a.sin(), 0.) * big, Vec3::new(big * 0.13, big * 0.1, 0.24), Quat::from_rotation_z(a), hex(c));
                    }
                    for n in 0..5 {
                        let a = TAU * n as f32 / 5.;
                        w.cube(Vec3::new(a.cos(), a.sin(), 0.) * big * 0.42, Vec3::new(big * 0.42, big * 0.07, 0.12), Quat::from_rotation_z(a), shade(hex(c), 0.8));
                    }
                    w.cyl(Vec3::NEG_Z * 0.5, Vec3::Z * 0.5, big * 0.2, shade(hex(c), 0.6), 12);
                    let y = if k % 2 == 0 { 4.4 } else { 5.6 };
                    let tr = at(on(y, 0.7)).with_rotation(q);
                    let rate = if k % 2 == 0 { 0.5 } else { -0.77 } * side;
                    x.solid(w, 0.35, 0.8).insert((tr, Motion::Spin { axis: Vec3::Z, rate }));
                }
                Trim::Pipes(c) => {
                    let (a, b) = (h.from + long * k as f32 / bays as f32, h.from + long * (k + 1) as f32 / bays as f32);
                    for (n, y) in [3., 4.1, high * 0.5].into_iter().enumerate() {
                        let p = |s: f32| sh.p(s, side * (across(s, y) - 0.6 / sh.wide(s, side)), y);
                        let pts: Vec<Vec3> = (0..=8).map(|i| p(a + (b - a) * i as f32 / 8.)).collect();
                        let r = [0.3, 0.2, 0.42][n];
                        m.tube(&pts, &[r], if n == 1 { iron } else { hex(c) }, 10);
                        m.tube(&[p(s - 0.2), p(s + 0.2)], &[r * 1.35], shade(iron, 0.8), 10);
                    }
                }
                Trim::Strips(c) => {
                    let (a, b) = (h.from + long * k as f32 / bays as f32, h.from + long * (k + 1) as f32 / bays as f32);
                    for y in [1.9, high * 0.43] {
                        let pts: Vec<Vec3> = (0..=8).map(|i| {
                            let s = a + (b - a) * i as f32 / 8.;
                            sh.p(s, side * (across(s, y) - 0.25 / sh.wide(s, side)), y)
                        }).collect();
                        g.tube(&pts, &[0.09], scale_col(hex(c), 3.4), 6);
                    }
                }
                Trim::Stars(c) => {
                    for n in 0..6 {
                        let r = |a: i32| hash2(k as i32 * 7 + n * 5 + a, side as i32 + 40);
                        let at = s + (n as f32 - 2.5) * 1.9;
                        let u = 0.5 + side * (0.05 + 0.27 * r(1));
                        let ring = |v: f32| {
                            let (a, y) = sh.inner(at + v.cos() * 0.42, u + v.sin() * 0.011);
                            sh.p(at + v.cos() * 0.42, a * 0.985, y - 0.16)
                        };
                        let c = scale_col(hex(c), 2.6);
                        for i in (0..8).step_by(2) {
                            let e = |i: usize| i as f32 / 8. * TAU;
                            let mut q = [ring(e(0)), ring(e(i)), ring(e(i + 1)), ring(e(i + 2))];
                            q.reverse();
                            g.quad(q, [[0.; 2]; 4], c);
                            q.reverse();
                            g.quad(q, [[0.; 2]; 4], c);
                        }
                    }
                }
                Trim::Fish(c) => {
                    for n in 0..3 {
                        let r = |a: i32| hash2(k as i32 * 11 + n * 5 + a, side as i32 + 9);
                        let big = [0.9, 1.5, 3.4][n as usize] * (0.8 + 0.5 * r(1));
                        let mut b = Mb::new();
                        // Nose towards -Z, like every other model
                        b.tube(&[Vec3::NEG_Z, Vec3::NEG_Z * 0.55, Vec3::Z * 0.2, Vec3::Z * 0.85], &[0.05, 0.3, 0.34, 0.06], hex(c), 10);
                        for up in [-1., 1.] {
                            for f in [1f32, -1.] {
                                let mut t = [Vec3::Z * 0.75, Vec3::new(0., up * 0.42, 1.35), Vec3::Z * 1.1, Vec3::Z * 0.8];
                                if f < 0. {
                                    t.reverse();
                                }
                                b.quad(t, [[0.; 2]; 4], shade(hex(c), 0.8));
                            }
                        }
                        b.finish(0.4, 0.);
                        let mesh = x.meshes.add(b.packed());
                        let base = sh.p(s, side * (0.15 + 0.3 * r(2)), high + 2.2 + big * 0.7 + 2.5 * r(3));
                        let round = 5. + 6. * r(4);
                        let m = Motion::Circle { c: base, r: round, phase: r(5) * TAU, rate: (1.6 + r(6)) / round };
                        x.c.spawn((WorldPart, Mesh3d(mesh), MeshMaterial3d(x.kit.leafy.clone()), at(base).with_scale(Vec3::splat(big)), m, NotShadowCaster));
                    }
                }
                Trim::Chandeliers => {
                    if side > 0. && k % 2 == 0 {
                        let p = sh.p(s, 0., high - 3.6);
                        m.cyl(p, sh.p(s, 0., high), 0.06, iron, 6);
                        m.torus(p, Quat::IDENTITY, 2., Vec2::splat(0.13), 1., iron, (28, 8));
                        for n in 0..8 {
                            let a = TAU * n as f32 / 8.;
                            let e = p + Vec3::new(a.cos(), 0., a.sin()) * 2.;
                            m.tube(&[e, p + Vec3::Y * 1.5], &[0.035], iron, 5);
                            m.cyl(e, e + Vec3::Y * 0.5, 0.11, hex(0xFFF3DA), 8);
                            g.sq(e + Vec3::Y * 0.72, Vec3::new(0.13, 0.26, 0.13), (1., 1.), Quat::IDENTITY, lamp, 8);
                        }
                    }
                }
                Trim::Model(name, over, scale) => {
                    let shape = &x.shapes[name];
                    let (foot, tall) = (shape.crown.max(shape.foot) * scale, shape.high * scale);
                    if over {
                        // One above the road in every third bay, turning on the spot
                        if side > 0. && k % 3 == 1 {
                            let p = sh.p(s, 0., high - 2.6 - tall * 0.5);
                            let tr = at(p).with_rotation(turned(yaw_of(-f.tan))).with_scale(Vec3::splat(scale));
                            x.moving(name, tr, Motion::Bob { base: p, amp: 0.5, rate: 0.7, spin: 0. });
                        }
                    } else if k % 2 == (side > 0.) as usize {
                        // Against the wall, in the strip behind the barrier
                        let p = sh.p(s, side * (1. - (foot.min(1.2) + 0.15) / sh.wide(s, side)), 0.1);
                        x.place(name, at(p).with_rotation(turned(yaw_of(f.right * -side))).with_scale(Vec3::splat(scale)));
                    }
                }
            }
        }
    }
    if m.len() > 0 {
        if matches!(trim, Trim::Banners(_)) { x.cloth(m) } else { drop(x.solid(m, 0.5, 0.15)) }
    }
    if g.len() > 0 {
        x.glow(g);
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    /// Halls stay clear of other roads, flights and each other, and leave karts and the camera room inside.
    #[test]
    fn halls_fit() {
        for i in 0..TRACKS.len() {
            let t = Track::new(i);
            let name = t.def().name;
            for (k, h) in t.def().halls.iter().enumerate() {
                assert!(h.from > 60. && h.to < t.len - 60., "{name}: a hall runs into the start line");
                assert!((70. ..200.).contains(&(h.to - h.from)), "{name}: a hall is {} m long", h.to - h.from);
                assert!(t.def().halls.iter().skip(k + 1).all(|o| o.from > h.to + 40.), "{name}: halls run together");
                let sh = Shell::new(&t, k);
                for n in 0..=(h.to - h.from) as usize {
                    let s = h.from + n as f32;
                    let f = t.frame(s);
                    assert!(!t.gap[(s / t.ds) as usize % t.n], "{name}: the road is missing at {s}, inside a hall");
                    assert!(t.flight(s).is_none(), "{name}: karts fly at {s}, inside a hall");
                    for side in [-1., 1.] {
                        // The outer face of the wall
                        let lat = side * (sh.wide(s, side) + 1.6);
                        let p = t.point(s, lat);
                        let (d, j) = t.nearest(p.x, p.z);
                        assert!(d > t.hw[j] + t.shoulder + 0.4, "{name}: the wall at {s} m stands in the road at {} m", j as f32 * t.ds);
                    }
                    for u in 0..=COLS {
                        let (x, y) = sh.inner(s, u as f32 / COLS as f32);
                        let lat = (x * sh.wide(s, x)).abs();
                        assert!(lat > f.hw + t.shoulder || y > 5., "{name}: the lining at {s} m comes within {y} m of the deck, {lat} m out");
                    }
                }
            }
        }
    }
}
