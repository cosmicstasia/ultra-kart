//! Battle arenas: open floors on several levels, walls, and the way round them.
//!
//! An arena is also a `Track`: one very wide, straight road along -Z, so that everything that thinks in
//! metres along and across still works. What stands in it, and how high the floor is, comes from here.
use crate::util::*;
use bevy::prelude::*;
use std::{cmp::Reverse, collections::BinaryHeap};

/// How an arena is drawn and what it is made of, for those who build it.
#[derive(Clone, Copy, PartialEq, Debug)]
pub enum Stuff {
    /// Dressed stone, with paving on top.
    Stone,
    /// A deck with room to drive beneath.
    Deck,
    /// A clipped hedge.
    Hedge,
    /// Drawn some other way, such as with a model.
    Unseen,
}
#[derive(Clone, Copy, Debug)]
pub enum Shape {
    /// West, north, east and south edges.
    Box([f32; 4]),
    /// Centre and radius.
    Round(f32, f32, f32),
}
#[derive(Clone, Copy, Debug)]
pub struct Solid {
    pub shape: Shape,
    pub low: f32,
    /// Height at the west and east edge, or at the north and south one.
    pub top: (f32, f32),
    pub along_x: bool,
    pub stuff: Stuff,
}
pub const fn block(edges: [f32; 4], top: f32) -> Solid {
    Solid { shape: Shape::Box(edges), low: -1., top: (top, top), along_x: true, stuff: Stuff::Stone }
}
/// A deck this high, with the underside given.
pub const fn deck(edges: [f32; 4], low: f32, top: f32) -> Solid {
    Solid { low, stuff: Stuff::Deck, ..block(edges, top) }
}
/// Rises or falls from west to east.
pub const fn ramp_x(edges: [f32; 4], west: f32, east: f32) -> Solid {
    Solid { top: (west, east), ..block(edges, 0.) }
}
pub const fn round(x: f32, z: f32, r: f32, top: f32) -> Solid {
    Solid { shape: Shape::Round(x, z, r), ..block([0.; 4], top) }
}
impl Solid {
    pub const fn of(self, stuff: Stuff) -> Self {
        Self { stuff, ..self }
    }
    /// The nearest spot to `p` within the outline.
    fn nearest(&self, p: Vec2) -> Vec2 {
        match self.shape {
            Shape::Box([w, n, e, s]) => p.clamp(Vec2::new(w, n), Vec2::new(e, s)),
            Shape::Round(x, z, r) => {
                let c = Vec2::new(x, z);
                c + (p - c).clamp_length_max(r)
            }
        }
    }
    pub fn covers(&self, p: Vec2) -> bool {
        match self.shape {
            Shape::Box([w, n, e, s]) => p.x >= w && p.x <= e && p.y >= n && p.y <= s,
            Shape::Round(x, z, r) => p.distance_squared(Vec2::new(x, z)) <= r * r,
        }
    }
    /// Height gained per metre, eastwards and southwards.
    fn slope(&self) -> Vec2 {
        match self.shape {
            Shape::Box([w, n, e, s]) if self.along_x => Vec2::new((self.top.1 - self.top.0) / (e - w), 0. * (s - n)),
            Shape::Box([_, n, _, s]) => Vec2::new(0., (self.top.1 - self.top.0) / (s - n)),
            Shape::Round(..) => Vec2::ZERO,
        }
    }
    /// Height of the top at a spot within the outline.
    pub fn top_at(&self, p: Vec2) -> f32 {
        match self.shape {
            Shape::Box([w, n, ..]) => self.top.0 + (p - Vec2::new(w, n)).dot(self.slope()),
            Shape::Round(..) => self.top.0,
        }
    }
}

/// What a designer writes down.
pub struct ArenaDef {
    /// Half the size, east to west and north to south, inside the outer walls.
    pub half: (f32, f32),
    pub solids: &'static [Solid],
    /// Places for item crystals: x, height of the floor, z.
    pub boxes: &'static [(f32, f32, f32)],
    pub spawns: &'static [(f32, f32, f32)],
    /// Springs on the lowest floor, strong enough to reach the next: x, z.
    pub springs: &'static [(f32, f32)],
    /// Boost pads on the lowest floor, running north to south: x, z of the southern end.
    pub pads: &'static [(f32, f32)],
    /// The look round before a battle: where the camera starts and stops, and what it looks at.
    pub scenes: [[(f32, f32, f32); 4]; crate::view::SCENES],
}

/// Karts drive up anything lower than this without noticing.
pub const STEP: f32 = 0.65;
/// How tall a kart and its driver are.
const HEAD: f32 = 1.7;
const CELL: f32 = 2.;

#[derive(Clone, Copy, Debug)]
struct Node {
    p: Vec3,
    /// Neighbours and what it costs to get there.
    out: [(u32, f32); 8],
    n: u8,
}
#[derive(Clone)]
pub struct Arena {
    pub def: &'static ArenaDef,
    nodes: Vec<Node>,
    /// Nodes of each cell of the grid, lowest first.
    cells: Vec<Vec<u32>>,
    size: (usize, usize),
}

impl Arena {
    pub fn new(def: &'static ArenaDef) -> Self {
        let size = ((def.half.0 * 2. / CELL) as usize, (def.half.1 * 2. / CELL) as usize);
        let mut a = Self { def, nodes: vec![], cells: vec![vec![]; size.0 * size.1], size };
        for c in 0..a.cells.len() {
            let p = Vec2::new((c % size.0) as f32 + 0.5, (c / size.0) as f32 + 0.5) * CELL - Vec2::new(def.half.0, def.half.1);
            let mut floors: Vec<f32> = def.solids.iter().filter(|s| s.covers(p)).map(|s| s.top_at(p)).chain([0.]).collect();
            floors.sort_by(f32::total_cmp);
            floors.dedup_by(|a, b| (*a - *b).abs() < 0.3);
            for y in floors {
                let q = Vec3::new(p.x, y, p.y);
                // Tops of walls and trees are nowhere to be
                if y < 9. && !a.buried(q + Vec3::Y * 0.2) && !a.buried(q + Vec3::Y * (HEAD - 0.1)) && a.push(q, 1.5).is_none() {
                    a.cells[c].push(a.nodes.len() as u32);
                    a.nodes.push(Node { p: q, out: [(0, 0.); 8], n: 0 });
                }
            }
        }
        for c in 0..a.cells.len() {
            let (x, z) = ((c % size.0) as i32, (c / size.0) as i32);
            for &i in &a.cells[c] {
                let from = a.nodes[i as usize].p;
                let mut n = 0;
                for (dx, dz) in [(1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (1, -1), (-1, 1), (-1, -1)] {
                    let Some(cell) = a.cell(x + dx, z + dz) else { continue };
                    let far = (dx as f32).hypot(dz as f32) * CELL;
                    // Level with here, or else the floor that a kart would drop to
                    let level = a.cells[cell].iter().find(|j| (a.nodes[**j as usize].p.y - from.y).abs() < far * 0.42);
                    let drop = || a.cells[cell].iter().rev().find(|j| a.nodes[**j as usize].p.y < from.y - 1.);
                    let open = |to: Vec3| a.push(from.midpoint(to).with_y(from.y.max(to.y)), 1.2).is_none();
                    if let Some(&j) = level.or_else(drop).filter(|j| open(a.nodes[**j as usize].p)) {
                        let fall = (from.y - a.nodes[j as usize].p.y).max(0.);
                        a.nodes[i as usize].out[n] = (j, far + if fall > 1. { 6. } else { 0. });
                        n += 1;
                    }
                }
                a.nodes[i as usize].n = n as u8;
            }
        }
        a
    }
    fn cell(&self, x: i32, z: i32) -> Option<usize> {
        (x >= 0 && z >= 0 && x < self.size.0 as i32 && z < self.size.1 as i32).then(|| z as usize * self.size.0 + x as usize)
    }

    /// The solid whose top a kart at `p` stands on or would land on.
    fn under(&self, p: Vec3) -> Option<(&Solid, f32)> {
        self.def.solids.iter().filter(|s| s.covers(p.xz())).map(|s| (s, s.top_at(p.xz()))).filter(|s| s.1 <= p.y + STEP).max_by(|a, b| a.1.total_cmp(&b.1))
    }
    /// Height of the floor beneath `p`.
    pub fn floor(&self, p: Vec3) -> f32 {
        self.under(p).map_or(0., |s| s.1.max(0.))
    }
    pub fn normal(&self, p: Vec3) -> Vec3 {
        let g = self.under(p).filter(|s| s.1 > 0.).map_or(Vec2::ZERO, |s| s.0.slope());
        Vec3::new(-g.x, 1., -g.y).normalize()
    }
    /// The underside of whatever is overhead, if there is anything.
    pub fn ceiling(&self, p: Vec3) -> Option<f32> {
        self.def.solids.iter().filter(|s| s.low > p.y + 0.5 && s.covers(p.xz())).map(|s| s.low).min_by(f32::total_cmp)
    }
    /// How far to move something `r` wide standing at `p` to have it clear of every wall.
    pub fn push(&self, p: Vec3, r: f32) -> Option<Vec3> {
        let mut q = p.xz();
        for s in self.def.solids {
            if s.low > p.y + HEAD {
                continue;
            }
            let n = s.nearest(q);
            if n.distance_squared(q) >= r * r || s.top_at(n) <= p.y + STEP {
                continue;
            }
            let away = q - n;
            let l = away.length();
            if l > 1e-4 {
                q = n + away / l * r;
                continue;
            }
            // Right inside: out by the nearest side
            match s.shape {
                Shape::Box([w, n, e, s]) => {
                    let gaps = [q.x - w, e - q.x, q.y - n, s - q.y];
                    let k = (0..4).min_by(|a, b| gaps[*a].total_cmp(&gaps[*b])).unwrap();
                    q += [Vec2::NEG_X, Vec2::X, Vec2::NEG_Y, Vec2::Y][k] * (gaps[k] + r);
                }
                Shape::Round(x, z, big) => q = Vec2::new(x, z) + (q - Vec2::new(x, z)).normalize_or(Vec2::X) * (big + r),
            }
        }
        let lim = Vec2::new(self.def.half.0, self.def.half.1) - r;
        q = q.clamp(-lim, lim);
        let d = q - p.xz();
        (d.length_squared() > 1e-8).then(|| Vec3::new(d.x, 0., d.y))
    }
    /// Whether a point is inside something solid.
    pub fn buried(&self, p: Vec3) -> bool {
        p.y < 0. || self.def.solids.iter().any(|s| p.y > s.low && s.covers(p.xz()) && p.y < s.top_at(p.xz()))
    }
    /// How far one can see from `a` towards `b`, 0..1.
    pub fn sight(&self, a: Vec3, b: Vec3) -> f32 {
        let n = (a.distance(b) / 0.4).ceil().max(1.) as usize;
        (1..=n).find(|i| self.buried(a.lerp(b, *i as f32 / n as f32))).map_or(1., |i| (i - 1) as f32 / n as f32)
    }
    pub fn sees(&self, a: Vec3, b: Vec3) -> bool {
        self.sight(a + Vec3::Y * 0.8, b + Vec3::Y * 0.8) >= 1.
    }
    /// Whether a kart can drive straight from one place to the other, dropping off ledges if `fall`.
    pub fn drivable(&self, a: Vec3, b: Vec3, fall: bool) -> bool {
        let n = (a.xz().distance(b.xz()) / 1.).ceil().max(1.) as usize;
        let mut y = a.y;
        for i in 1..=n {
            let p = a.lerp(b, i as f32 / n as f32).with_y(y);
            let g = self.floor(p);
            if (g < y - STEP && !fall) || self.push(p, 1.3).is_some() {
                return false;
            }
            y = g;
        }
        (y - b.y).abs() < 1.5
    }
    fn node(&self, p: Vec3) -> Option<u32> {
        let g = ((p.xz() + Vec2::new(self.def.half.0, self.def.half.1)) / CELL).floor().as_ivec2();
        (0..4i32).find_map(|r| {
            let mut best = (f32::MAX, None);
            for (dx, dz) in (-r..=r).flat_map(|x| (-r..=r).map(move |z| (x, z))).filter(|d| d.0.abs().max(d.1.abs()) == r) {
                for &i in self.cell(g.x + dx, g.y + dz).map_or(&[][..], |c| &self.cells[c]) {
                    let q = self.nodes[i as usize].p;
                    let d = q.xz().distance(p.xz()) + (q.y - p.y).abs() * 4.;
                    if d < best.0 && (q.y - p.y).abs() < 2. + r as f32 {
                        best = (d, Some(i));
                    }
                }
            }
            best.1
        })
    }
    /// The way from one place to another by road, and its length. Empty if there is none.
    pub fn route(&self, from: Vec3, to: Vec3) -> (Vec<Vec3>, f32) {
        let (Some(a), Some(b)) = (self.node(from), self.node(to)) else { return (vec![], f32::MAX) };
        let goal = self.nodes[b as usize].p;
        let guess = |i: u32| self.nodes[i as usize].p.xz().distance(goal.xz());
        let mut seen = vec![(f32::MAX, u32::MAX); self.nodes.len()];
        let mut open = BinaryHeap::new();
        let key = |x: f32| (x * 256.) as u32;
        seen[a as usize].0 = 0.;
        open.push(Reverse((key(guess(a)), a)));
        while let Some(Reverse((k, i))) = open.pop() {
            let so_far = seen[i as usize].0;
            if i == b {
                let mut out = vec![to];
                let mut at = i;
                while at != a {
                    out.push(self.nodes[at as usize].p);
                    at = seen[at as usize].1;
                }
                out.reverse();
                return (out, so_far);
            }
            if k > key(so_far + guess(i)) {
                continue;
            }
            let n = &self.nodes[i as usize];
            for &(j, cost) in &n.out[..n.n as usize] {
                let d = so_far + cost;
                if d < seen[j as usize].0 - 1e-3 {
                    seen[j as usize] = (d, i);
                    open.push(Reverse((key(d + guess(j)), j)));
                }
            }
        }
        (vec![], f32::MAX)
    }
    /// Of a route, the furthest place that can be driven at directly.
    pub fn ahead(&self, p: Vec3, way: &[Vec3]) -> Option<Vec3> {
        way.iter().take(16).rev().find(|q| self.drivable(p, **q, q.y < p.y - 1.)).or(way.get(1)).or(way.first()).copied()
    }
    /// Turns something flying along off any wall in its way. Returns its new course.
    pub fn bounce(&self, p: Vec3, vel: Vec3, r: f32) -> Option<(Vec3, Vec3)> {
        // Things that skim the ground ride up slopes, so only what stands well above it counts
        let out = self.push(p, r)?;
        let n = out.normalize_or(Vec3::X);
        let into = -vel.dot(n);
        Some((p + out, if into > 0. { vel + n * into * 2. } else { vel }))
    }
    /// Which spawn place is furthest from everyone in `others`.
    pub fn quietest(&self, others: &[Vec3]) -> Vec3 {
        let room = |p: Vec3| others.iter().map(|o| o.distance(p)).fold(1e9, f32::min);
        self.def.spawns.iter().map(|s| Vec3::from(*s)).max_by(|a, b| room(*a).total_cmp(&room(*b))).unwrap()
    }
    /// Somewhere for a camera that wants to be at `eye` with a clear view of `head`.
    pub fn lens(&self, head: Vec3, eye: Vec3) -> Vec3 {
        let u = self.sight(head, eye);
        let p = if u < 1. { head.lerp(eye, (u - 0.45 / head.distance(eye).max(0.5)).max(0.12)) } else { eye };
        p + self.push(p - Vec3::Y * STEP, 0.35).filter(|d| d.length() < 0.6).unwrap_or_default()
    }
    /// Which way to face from a spawn place: towards the middle.
    pub fn facing(p: Vec3) -> f32 {
        yaw_of(-p.with_y(0.))
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::tracks::ARENAS;
    fn all() -> Vec<Arena> {
        ARENAS.iter().map(|a| Arena::new(a.arena.unwrap())).collect()
    }

    #[test]
    fn everything_can_be_reached_from_everywhere() {
        for a in all() {
            let d = a.def;
            assert!(d.spawns.len() >= 8 && d.boxes.len() >= 12);
            for from in d.spawns {
                assert!(a.push(Vec3::from(*from), 1.6).is_none(), "spawn {from:?} is in a wall");
                assert!((a.floor(Vec3::from(*from)) - from.1).abs() < 0.1, "spawn {from:?} is not on the floor");
                for to in d.boxes.iter().chain(d.spawns) {
                    let (way, len) = a.route((*from).into(), (*to).into());
                    assert!(from == to || !way.is_empty(), "no way from {from:?} to {to:?}");
                    assert!(len < 200., "{from:?} to {to:?} is {len} m");
                }
            }
            for b in d.boxes {
                assert!((a.floor(Vec3::from(*b)) - b.1).abs() < 0.1 && a.push(Vec3::from(*b), 1.2).is_none(), "box {b:?}");
            }
            for &(x, z) in d.springs.iter().chain(d.pads) {
                assert!(a.push(Vec3::new(x, 0., z), 1.5).is_none() && a.floor(Vec3::new(x, 1., z)) == 0., "spring or pad {x} {z}");
            }
        }
    }

    /// Walls that meet must not leave seams to slip through, however fast or odd the approach.
    #[test]
    fn walls_hold() {
        for a in all() {
            let mut r = Rng::new(9);
            for _ in 0..4000 {
                let s = a.def.spawns[r.index(a.def.spawns.len())];
                let mut p = Vec3::from(s);
                let dir = heading(r.range(-3.2, 3.2));
                for _ in 0..300 {
                    p += dir * 0.33;
                    if let Some(d) = a.push(p, 1.15) {
                        p += d;
                    }
                    let g = a.floor(p);
                    p.y = if p.y > g + 0.3 { p.y - 0.12 } else { g };
                    assert!(p.x.abs() < a.def.half.0 && p.z.abs() < a.def.half.1 && !a.buried(p + Vec3::Y * 0.8), "{p} from {s:?}");
                }
            }
        }
    }
}
