//! Courses modelled whole in Blender by `art/course.py`: the road line, ground to drive on,
//! walls, scenery and what stands in it. Karts drive on the model itself, not on a strip along the line.
use crate::{geom::Mb, materials::*, track::*, util::*};
use bevy::prelude::*;
use std::{
    collections::HashMap,
    sync::{Arc, Mutex},
};

macro_rules! files {
    ($($name:literal)*) => { &[$(($name, include_bytes!(concat!("../assets/courses/", $name, ".ukc")))),*] };
}
static FILES: &[(&str, &[u8])] = files!["coral" "windmill" "sugar" "ember" "blossom" "marina" "tangle" "clockwork" "floe" "gulch" "carnival" "cloudtop" "atlantis" "pharaoh" "metro" "frostfall" "harvest" "bazaar" "tranquility" "cinder" "bakery" "firefly" "lantern" "gearspire" "wraithmoor" "abyss" "motherboard" "thunderhead" "rift" "orbit" "skyway" "mainframe"];

pub const RAIL: u32 = 1;
pub const GAP: u32 = 2;
pub const DECK: u32 = 4;
pub const INDOOR: u32 = 8;

/// One sample of the road line.
#[derive(Clone, Copy)]
pub struct Sample {
    pub pos: Vec3,
    pub hw: f32,
    pub bank: f32,
    pub curv: f32,
    pub line: f32,
    pub day: f32,
    pub flags: u32,
}
pub struct Mark {
    pub kind: String,
    pub s: f32,
    pub d: f32,
    pub v: [f32; 5],
}
#[derive(Clone, Copy)]
struct Wall {
    a: Vec2,
    b: Vec2,
    low: f32,
    high: f32,
}
struct Tri {
    p: [Vec3; 3],
    n: [Vec3; 3],
    kind: u32,
}
pub struct Prop {
    pub name: String,
    pub at: Transform,
    pub motion: u32,
    pub args: [f32; 4],
}
/// A square of the map, and what lies in it.
struct Grid {
    lo: Vec2,
    nx: usize,
    nz: usize,
    cells: Vec<Vec<u32>>,
}
const CELL: f32 = 4.;
impl Grid {
    fn new(lo: Vec2, hi: Vec2) -> Self {
        let n = ((hi - lo) / CELL).ceil() + 1.;
        let (nx, nz) = (n.x as usize, n.y as usize);
        Self { lo, nx, nz, cells: vec![vec![]; nx * nz] }
    }
    fn add(&mut self, id: u32, lo: Vec2, hi: Vec2) {
        let (a, b) = ((lo - self.lo) / CELL, (hi - self.lo) / CELL);
        for j in a.y.max(0.) as usize..=(b.y.max(0.) as usize).min(self.nz - 1) {
            for i in a.x.max(0.) as usize..=(b.x.max(0.) as usize).min(self.nx - 1) {
                self.cells[j * self.nx + i].push(id);
            }
        }
    }
    fn at(&self, p: Vec2) -> &[u32] {
        let q = (p - self.lo) / CELL;
        if q.x < 0. || q.y < 0. || q.x as usize >= self.nx || q.y as usize >= self.nz {
            return &[];
        }
        &self.cells[q.y as usize * self.nx + q.x as usize]
    }
}

pub struct Course {
    pub ds: f32,
    pub line: Vec<Sample>,
    pub marks: Vec<Mark>,
    walls: Vec<Wall>,
    wall_at: Grid,
    tris: Vec<Tri>,
    tri_at: Grid,
    pub props: Vec<Prop>,
    /// What kind of surface each mesh has, and the mesh.
    pub meshes: Vec<(u32, Mb)>,
    /// How much of each of the look's four surfaces lies along the middle of the road.
    paving: Vec<[f32; 4]>,
    /// Height of the land and how open it is to the sky, over the modelled part of the map.
    map: Vec<[f32; 2]>,
    size: (usize, usize),
    corner: Vec2,
    step: f32,
}

/// What lies underfoot.
#[derive(Clone, Copy)]
pub struct Floor {
    pub y: f32,
    pub n: Vec3,
    /// 0 for road, 1 for soft ground.
    pub kind: u32,
}

/// How far up a wheel can step, and how far below a ledge counts as ground.
const STEP: f32 = 1.1;

/// Courses are big, so each is read once. A development build notices when Blender has written a new one.
pub fn get(name: &'static str) -> Arc<Course> {
    static READ: Mutex<Vec<(&str, u64, Arc<Course>)>> = Mutex::new(vec![]);
    let now = stamp(name);
    let mut read = READ.lock().unwrap();
    if let Some(c) = read.iter().find(|c| c.0 == name && c.1 == now) {
        return c.2.clone();
    }
    let c = Arc::new(if now > 0 {
        parse(&std::fs::read(path(name)).expect("course file"))
    } else {
        parse(FILES.iter().find(|f| f.0 == name).expect("unknown course").1)
    });
    read.retain(|c| c.0 != name);
    read.push((name, now, c.clone()));
    c
}
fn path(name: &str) -> String {
    format!(concat!(env!("CARGO_MANIFEST_DIR"), "/assets/courses/{}.ukc"), name)
}
/// When the file on disk was written, or 0 where the one built in is used.
pub fn stamp(name: &str) -> u64 {
    if !cfg!(debug_assertions) {
        return 0;
    }
    let t = std::fs::metadata(path(name)).and_then(|m| m.modified());
    t.ok().and_then(|t| t.duration_since(std::time::UNIX_EPOCH).ok()).map_or(0, |t| t.as_millis() as u64)
}

struct Reader<'a>(&'a [u8]);
impl<'a> Reader<'a> {
    fn take(&mut self, n: usize) -> &'a [u8] {
        let (a, b) = self.0.split_at(n);
        self.0 = b;
        a
    }
    fn u(&mut self) -> u32 {
        u32::from_le_bytes(self.take(4).try_into().unwrap())
    }
    fn f(&mut self) -> f32 {
        f32::from_bits(self.u())
    }
    fn v(&mut self) -> Vec3 {
        Vec3::new(self.f(), self.f(), self.f())
    }
    /// Whole numbers, each stored as its difference from the last: all the low bytes, then the middle and high ones.
    fn deltas(&mut self, n: usize) -> Vec<i32> {
        let (a, b, c) = (self.take(n), self.take(n), self.take(n));
        let mut last = 0;
        (0..n)
            .map(|i| {
                let z = a[i] as u32 | (b[i] as u32) << 8 | (c[i] as u32) << 16;
                last += (z >> 1) as i32 ^ -((z & 1) as i32);
                last
            })
            .collect()
    }
    /// A mesh as `pack_mesh` in `art/course.py` writes it.
    fn mesh(&mut self) -> (u32, Mb) {
        let (kind, nv, ni) = (self.u(), self.u() as usize, self.u() as usize);
        let mut m = Mb::default();
        let v: [Vec<i32>; 7] = std::array::from_fn(|_| self.deltas(nv));
        let c: [&[u8]; 4] = std::array::from_fn(|_| self.take(nv));
        for i in 0..nv {
            m.pos.push([0, 1, 2].map(|k| v[k][i] as f32 / 512.));
            m.uv.push([3, 4].map(|k| v[k][i] as f32 / 512.));
            // Normals are folded onto a square
            let (x, y) = (v[5][i] as f32 / 2047., v[6][i] as f32 / 2047.);
            let z = 1. - x.abs() - y.abs();
            let t = (-z).max(0.);
            m.nor.push(Vec3::new(x - t.copysign(x), y - t.copysign(y), z).normalize_or(Vec3::Y).to_array());
            m.col.push([0, 1, 2, 3].map(|k| (c[k][i] as f32 + 0.25) / 255.));
        }
        // Corners count back from the newest vertex so far
        let mut top = 0;
        let (a, b, d) = (self.take(ni), self.take(ni), self.take(ni));
        m.idx = (0..ni)
            .map(|i| {
                let back = a[i] as u32 | (b[i] as u32) << 8 | (d[i] as u32) << 16;
                let at = top - back;
                top += (back == 0) as u32;
                at
            })
            .collect();
        (kind, m)
    }
    fn name(&mut self) -> String {
        let n = self.take(1)[0] as usize;
        String::from_utf8_lossy(self.take(n)).into_owned()
    }
}

fn parse(raw: &[u8]) -> Course {
    let mut data = vec![];
    let mut from = ruzstd::decoding::StreamingDecoder::new(raw).expect("corrupt course");
    std::io::Read::read_to_end(&mut from, &mut data).expect("corrupt course");
    let mut r = Reader(&data);
    assert_eq!(r.take(4), b"UKC2");
    let (n, ds) = (r.u(), r.f());
    let line: Vec<Sample> = (0..n)
        .map(|_| {
            let (pos, hw) = (r.v(), r.f());
            // How far the walls are on either side, which their own list already says
            (r.f(), r.f());
            Sample { pos, hw, bank: r.f(), curv: r.f(), line: r.f(), day: r.f(), flags: r.f() as u32 }
        })
        .collect();
    let marks = (0..r.u()).map(|_| Mark { kind: r.name(), s: r.f(), d: r.f(), v: std::array::from_fn(|_| r.f()) }).collect();
    let walls: Vec<Wall> = (0..r.u()).map(|_| Wall { a: Vec2::new(r.f(), r.f()), b: Vec2::new(r.f(), r.f()), low: r.f(), high: r.f() }).collect();
    let (lo, hi) = line.iter().fold((Vec2::MAX, Vec2::MIN), |(a, b), p| (a.min(p.pos.xz()), b.max(p.pos.xz())));
    let (lo, hi) = (lo - 40., hi + 40.);
    let (mut wall_at, mut tri_at) = (Grid::new(lo, hi), Grid::new(lo, hi));
    for (i, w) in walls.iter().enumerate() {
        // Walls reach a kart's width into the squares beside them
        wall_at.add(i as u32, w.a.min(w.b) - 1.6, w.a.max(w.b) + 1.6);
    }
    let mut tris = vec![];
    for _ in 0..r.u() {
        let (kind, m) = r.mesh();
        for i in m.idx.chunks_exact(3) {
            let i = [i[0] as usize, i[1] as usize, i[2] as usize];
            let t = Tri { p: i.map(|i| m.pos[i].into()), n: i.map(|i| m.nor[i].into()), kind };
            let q = t.p.map(|p| p.xz());
            tri_at.add(tris.len() as u32, q[0].min(q[1]).min(q[2]), q[0].max(q[1]).max(q[2]));
            tris.push(t);
        }
    }
    let size = (r.u() as usize, r.u() as usize);
    let (corner, step) = (Vec2::new(r.f(), r.f()), r.f());
    let cells = size.0 * size.1;
    let (high, light) = (r.deltas(cells), r.take(cells));
    // Each height says how much it differs from the one before it
    let map = high.iter().zip(light).map(|(y, l)| [*y as f32 / 512., *l as f32 / 255.]).collect();
    let linear: Vec<f32> = (0..256).map(|i| hex(i)[2]).collect();
    let meshes: Vec<(u32, Mb)> = (0..r.u())
        .map(|_| {
            let (kind, mut m) = r.mesh();
            if kind >= 2 {
                for c in &mut m.col {
                    *c = [linear[(c[0] * 255.) as usize], linear[(c[1] * 255.) as usize], linear[(c[2] * 255.) as usize], c[3]];
                }
            }
            (kind, m)
        })
        .collect();
    let props = (0..r.u())
        .map(|_| {
            let name = r.name();
            let (p, e, s) = (r.v(), r.v(), r.v());
            let at = Transform::from_translation(p).with_rotation(Quat::from_euler(EulerRot::YXZ, e.x, e.y, e.z)).with_scale(s);
            Prop { name, at, motion: r.u(), args: std::array::from_fn(|_| r.f()) }
        })
        .collect();
    let paving = paving(&line, meshes.iter().filter(|m| m.0 == 1).map(|m| &m.1));
    Course { ds, paving, line, marks, walls, wall_at, tris, tri_at, props, meshes, map, size, corner, step }
}

/// What is laid within a couple of metres of each place on the line.
fn paving<'a>(line: &[Sample], roads: impl Iterator<Item = &'a Mb>) -> Vec<[f32; 4]> {
    const REACH: f32 = 2.;
    let cell = |p: Vec3| (p / REACH).floor().as_ivec3();
    let mut near = HashMap::<IVec3, Vec<usize>>::new();
    for (i, l) in line.iter().enumerate() {
        let c = cell(l.pos);
        for k in 0..27 {
            near.entry(c + IVec3::new(k % 3, k / 3 % 3, k / 9) - 1).or_default().push(i);
        }
    }
    let mut out = vec![[0.; 4]; line.len()];
    for m in roads {
        for (p, col) in m.pos.iter().zip(&m.col) {
            let p = Vec3::from(*p);
            for &i in near.get(&cell(p)).into_iter().flatten() {
                if line[i].pos.distance_squared(p) < REACH * REACH {
                    // The last colour is light, and the fourth surface is whatever the others leave
                    for (k, w) in [col[0], col[1], col[2], (1. - col[0] - col[1] - col[2]).max(0.)].into_iter().enumerate() {
                        out[i][k] += w;
                    }
                }
            }
        }
    }
    for w in &mut out {
        let all: f32 = w.iter().sum();
        *w = w.map(|x| x / all.max(1e-6));
    }
    out
}

impl Course {
    pub fn marks<'a>(&'a self, kind: &'a str) -> impl Iterator<Item = &'a Mark> {
        self.marks.iter().filter(move |m| m.kind == kind)
    }
    /// The highest ground at `p` that is not above it by more than a step.
    pub fn floor(&self, p: Vec3) -> Option<Floor> {
        let q = p.xz();
        let mut best: Option<Floor> = None;
        for &i in self.tri_at.at(q) {
            let t = &self.tris[i as usize];
            let [a, b, c] = t.p.map(|p| p.xz());
            let area = (b - a).perp_dot(c - a);
            if area.abs() < 1e-9 {
                continue;
            }
            let (u, v) = ((q - a).perp_dot(c - a) / area, (b - a).perp_dot(q - a) / area);
            const E: f32 = -1e-4;
            if u < E || v < E || u + v > 1. - E {
                continue;
            }
            let y = t.p[0].y + (t.p[1].y - t.p[0].y) * u + (t.p[2].y - t.p[0].y) * v;
            if y < p.y + STEP && best.is_none_or(|f| y > f.y) {
                let n = (t.n[0] * (1. - u - v) + t.n[1] * u + t.n[2] * v).normalize_or(Vec3::Y);
                best = Some(Floor { y, n, kind: t.kind });
            }
        }
        best
    }
    /// How far to move something `r` wide standing at `p` to have it clear of every wall.
    pub fn push(&self, p: Vec3, r: f32) -> Option<Vec3> {
        let start = p.xz();
        let mut q = start;
        for _ in 0..3 {
            let hit = self
                .wall_at
                .at(q)
                .iter()
                .map(|i| &self.walls[*i as usize])
                .filter(|w| p.y < w.high && p.y + 0.8 > w.low)
                .map(|w| {
                    let e = w.b - w.a;
                    let c = w.a + e * ((q - w.a).dot(e) / e.length_squared().max(1e-6)).clamp(0., 1.);
                    (q - c, q.distance_squared(c))
                })
                .min_by(|a, b| a.1.total_cmp(&b.1))
                .filter(|h| h.1 < r * r);
            let Some((away, d2)) = hit else { break };
            let d = d2.sqrt();
            q += away.normalize_or(Vec2::X) * (r - d + 1e-3);
        }
        (q != start).then(|| Vec3::new(q.x - start.x, 0., q.y - start.y))
    }
    /// Height of the land and how open it is to the sky.
    pub fn land(&self, x: f32, z: f32) -> Option<[f32; 2]> {
        let q = (Vec2::new(x, z) - self.corner) / self.step;
        let (i, j) = (q.x.floor(), q.y.floor());
        if i < 0. || j < 0. || i as usize + 1 >= self.size.0 || j as usize + 1 >= self.size.1 {
            return None;
        }
        let (fx, fz, i, j) = (q.x - i, q.y - j, i as usize, j as usize);
        let g = |a: usize, b: usize, k: usize| self.map[(j + b) * self.size.0 + i + a][k];
        Some([0, 1].map(|k| mix(mix(g(0, 0, k), g(1, 0, k), fx), mix(g(0, 1, k), g(1, 1, k), fx), fz)))
    }
}

impl Track {
    /// A track whose every part comes from a modelled course.
    pub fn modelled(index: usize, name: &'static str) -> Self {
        let c = get(name);
        let d = crate::tracks::def(index);
        let l = &c.line;
        let n = l.len();
        let len = n as f32 * c.ds;
        let tan = (0..n).map(|i| (l[(i + 1) % n].pos - l[(i + n - 1) % n].pos).with_y(0.).normalize()).collect();
        let on = |f: u32| l.iter().map(move |s| s.flags & f != 0);
        let hw = |s: f32| l[(s / c.ds) as usize % n].hw;
        let machine = |kind: &'static str, act: fn(f32) -> Act| c.marks(kind).map(move |m| Machine { s: m.s, d: m.d, act: act(m.v[2]), every: m.v[0], phase: m.v[1] });
        let zones = |kind: &'static str, does: fn(f32) -> Does| c.marks(kind).map(move |m| Zone { from: m.s, to: m.v[0], lat: (m.d, m.v[1]), does: does(m.v[2]) });
        let spans = |kind: &str| -> Vec<bool> {
            let v: Vec<_> = c.marks(kind).map(|m| (m.s, m.v[0])).collect();
            (0..n).map(|i| v.iter().any(|r| (i as f32 * c.ds - r.0).rem_euclid(len) < (r.1 - r.0).rem_euclid(len))).collect()
        };
        let mut ramps: Vec<Ramp> = c.marks("ramp").map(|m| Ramp { s: m.s, lat: m.d, half: m.v[0], len: m.v[1], h: m.v[2] }).collect();
        let glides: Vec<(f32, f32)> = c.marks("glide").map(|m| (m.s + 11.6, (m.v[0] - m.s - 11.6).rem_euclid(len))).collect();
        ramps.extend(c.marks("glide").map(|m| Ramp { s: m.s, lat: 0., half: hw(m.s) + 0.95, len: 11., h: 2.6 }));
        ramps.extend(c.marks("jump").map(|m| Ramp { s: m.s, lat: 0., half: hw(m.s) + 0.95, len: 10., h: 2.2 }));
        let mut t = Self {
            index,
            arena: None,
            shoulder: 1.2,
            n,
            ds: c.ds,
            len,
            pos: l.iter().map(|s| s.pos).collect(),
            tan,
            hw: l.iter().map(|s| s.hw).collect(),
            bank: l.iter().map(|s| s.bank).collect(),
            curv: l.iter().map(|s| s.curv).collect(),
            rail: on(RAIL).collect(),
            line: l.iter().map(|s| s.line).collect(),
            ramps,
            pads: c.marks("pad").map(|m| (m.s, m.d)).collect(),
            boxes: c.marks("box").map(|m| (m.s, m.d)).collect(),
            coins: vec![],
            blocks: c.marks("block").map(|m| (m.s, m.d)).collect(),
            movers: c.marks("mover").map(|m| (m.s, m.d, m.v[0])).collect(),
            machines: machine("stomp", Act::Stomp)
                .chain(machine("vent", |_| Act::Vent))
                .chain(machine("flame", |_| Act::Flame))
                .chain(machine("bolt", |_| Act::Bolt))
                .chain(machine("spring", |_| Act::Spring))
                .chain(machine("cross", |_| Act::Cross))
                .collect(),
            zones: zones("belt", Does::Belt).chain(zones("wind", Does::Wind)).chain(zones("bog", Does::Bog)).collect(),
            hovers: c.marks("hover").map(|m| (m.s, m.v[0])).collect(),
            gap: on(GAP).collect(),
            glides,
            hoops: c.marks("hoop").map(|m| (m.s, m.d, m.v[0])).collect(),
            ice: spans("ice"),
            loose: c
                .paving
                .iter()
                .map(|w| {
                    let soft = |k: usize| match d.look.way[k].tex {
                        SAND | SNOW => 1.,
                        DIRT | LEAVES => 0.9,
                        MOSS | GRASS => 0.7,
                        _ => 0.,
                    };
                    (0..4).map(|k| w[k] * soft(k)).sum()
                })
                .collect(),
            bridge: on(DECK).map(|b| if b { 12. } else { 0. }).collect(),
            gravity: d.gravity,
            course: Some(c.clone()),
        };
        t.coins = if c.marks("coin").next().is_some() { c.marks("coin").map(|m| (m.s, m.d, m.v[0])).collect() } else { t.mint() };
        t
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::track::TRACKS;

    /// Karts drive on their own simple surface, so whatever is drawn has to agree with it: nothing may
    /// cover the road at wheel height.
    #[test]
    fn soft_roads_are_loose() {
        let soft: Vec<_> = (0..crate::tracks::TRACKS.len())
            .map(|i| {
                let t = Track::new(i);
                (t.def().name, t.loose.iter().sum::<f32>() / t.n as f32)
            })
            .collect();
        let of = |name: &str| soft.iter().find(|t| t.0 == name).unwrap().1;
        for name in ["Tanglewood Temple", "Prospector's Gulch", "Harvest Hollow", "Penguin Floe"] {
            assert!(of(name) > 0.45, "{name} {}", of(name));
        }
        for name in ["Neon Skyway", "Midnight Metro", "Motherboard"] {
            assert!(of(name) < 0.02, "{name} {}", of(name));
        }
    }
    #[test]
    fn nothing_hides_the_road() {
        let bad: Vec<Vec<String>> = par(TRACKS.len(), |i| {
            let t = Track::new(i);
            let c = t.course.as_ref().unwrap();
            let (lo, hi) = t.bounds();
            let mut grid = Grid::new(lo - 20., hi + 20.);
            let mut tris: Vec<([Vec3; 3], u32)> = vec![];
            for (kind, m) in c.meshes.iter().filter(|m| m.0 < 16) {
                for k in m.idx.chunks(3) {
                    let p = [k[0], k[1], k[2]].map(|i| Vec3::from(m.pos[i as usize]));
                    let n = (p[1] - p[0]).cross(p[2] - p[0]).normalize_or_zero();
                    let (a, b) = (p[0].min(p[1]).min(p[2]).xz(), p[0].max(p[1]).max(p[2]).xz());
                    if n.y < 0.3 || b.x < lo.x - 20. || a.x > hi.x + 20. || b.y < lo.y - 20. || a.y > hi.y + 20. {
                        continue;
                    }
                    grid.add(tris.len() as u32, a, b);
                    tris.push((p, *kind));
                }
            }
            let mut spots: Vec<(f32, f32, f32, u32)> = vec![];
            // Nor the lip of a ramp that leads over nothing
            for k in (0..t.n).filter(|k| (0..3).all(|j| !t.gap[(k + j) % t.n])) {
                let s = k as f32 * t.ds;
                for j in -4..=4 {
                    let d = t.hw[k] * 0.2 * j as f32;
                    let p = t.point(s, d);
                    // What stands in an island is meant to be there
                    if c.push(p, 1.).is_some() || c.marks("island").any(|m| t.delta(s, m.s).hypot(d - m.d) < m.v[0] + 0.5) || c.marks("split").any(|m| s > m.s - 2. && s < m.v[0] + 2. && (d - m.d).abs() < m.v[1] + 0.5) {
                        continue;
                    }
                    for id in grid.at(p.xz()) {
                        let (v, kind) = &tris[*id as usize];
                        let [a, b, e] = v.map(|v| v.xz());
                        let area = (b - a).perp_dot(e - a);
                        let (u, w) = ((p.xz() - a).perp_dot(e - a) / area, (b - a).perp_dot(p.xz() - a) / area);
                        if u < 0. || w < 0. || u + w > 1. {
                            continue;
                        }
                        let over = v[0].y + (v[1].y - v[0].y) * u + (v[2].y - v[0].y) * w - p.y;
                        if (0.35..2.2).contains(&over) {
                            spots.push((s, d, over, *kind));
                        }
                    }
                }
            }
            // One line for each stretch
            let mut out: Vec<(f32, f32, usize, f32, u32)> = vec![];
            for (s, _, over, kind) in spots {
                match out.iter_mut().find(|o| o.4 == kind && s - o.1 < 6.) {
                    Some(o) => (o.1, o.2, o.3) = (s, o.2 + 1, o.3.max(over)),
                    None => out.push((s, s, 1, over, kind)),
                }
            }
            // The odd corner does no harm
            out.into_iter().filter(|o| o.2 > 2).map(|o| format!("{}: {:.0} to {:.0} m is under something of kind {} up to {:.1} m deep, in {} places", TRACKS[i].name, o.0, o.1, o.4, o.3, o.2)).collect()
        });
        let bad = bad.concat();
        assert!(bad.is_empty(), "{bad:#?}");
    }
}
