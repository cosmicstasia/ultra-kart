//! The cast, and everything a kart can be built from.
use crate::util::*;
use bevy::prelude::*;

#[derive(Clone, Copy, Debug, PartialEq)]
pub struct Stats {
    pub speed: f32,
    pub accel: f32,
    pub handling: f32,
    pub weight: f32,
    /// How much speed survives leaving the road.
    pub offroad: f32,
}
const fn st(speed: f32, accel: f32, handling: f32, weight: f32, offroad: f32) -> Stats {
    Stats { speed, accel, handling, weight, offroad }
}

pub struct Racer {
    /// Name of the model pack in `assets/models`.
    pub id: &'static str,
    pub name: &'static str,
    pub blurb: &'static str,
    pub stats: Stats,
    pub build: Build,
}

/// One choice per entry of `SLOTS`.
#[derive(Clone, Copy, PartialEq, Eq, Debug)]
pub struct Build(pub [u8; 7]);
pub const BODY: usize = 0;
pub const TYRES: usize = 1;
pub const WING: usize = 2;
pub const PAINT: usize = 3;
pub const TRIM: usize = 4;
pub const FINISH: usize = 5;
pub const PATTERN: usize = 6;

pub struct Part {
    pub name: &'static str,
    pub model: &'static str,
    pub blurb: &'static str,
    /// Added to the racer's own stats.
    pub d: Stats,
}
const fn part(name: &'static str, model: &'static str, blurb: &'static str, d: Stats) -> Part {
    Part { name, model, blurb, d }
}

pub static BODIES: [Part; 4] = [
    part("Dart", "body.dart", "A nimble open-wheeler. Good at everything", st(0., 0., 0.01, 0., 0.)),
    part("Brute", "body.brute", "Heavy muscle. Fast once it gets going", st(0.012, -0.09, -0.02, 0.3, 0.04)),
    part("Comet", "body.comet", "Built for the long straights", st(0.018, -0.04, -0.025, -0.05, -0.02)),
    part("Bubble", "body.bubble", "A cheerful roadster that leaps off the line", st(-0.012, 0.11, 0.015, -0.1, 0.)),
];
pub static WHEEL_SETS: [Part; 4] = [
    part("Street", "wheel.street", "Dependable grip on tarmac", st(0., 0., 0., 0., 0.)),
    part("Mudder", "wheel.mudder", "Chunky tread that shrugs off sand and snow", st(-0.012, 0.04, -0.01, 0.1, 0.16)),
    part("Turbine", "wheel.turbine", "Slippery rims for more top speed", st(0.012, -0.05, -0.01, 0., -0.03)),
    part("Halo", "wheel.halo", "Feather-light, and quick to turn", st(-0.006, 0.03, 0.03, -0.12, -0.02)),
];
pub static WINGS: [Part; 4] = [
    part("Blade", "wing.blade", "Holds the corners", st(-0.003, 0., 0.018, 0., 0.)),
    part("Fins", "wing.fins", "Cuts through the air", st(0.007, -0.02, 0., 0., 0.)),
    part("Jet Pod", "wing.jet", "Extra shove out of bends", st(0., 0.05, -0.01, 0.05, 0.)),
    part("Lucky Duck", "wing.duck", "Quack", st(0., 0.02, 0.006, -0.03, 0.02)),
];
pub const COLOURS: [(&str, u32); 24] = [
    ("Flame", 0xF2541B), ("Fern", 0x2FB344), ("Azure", 0x1697C9), ("Royal", 0x7A3FD0), ("Crimson", 0xC22A2A), ("Navy", 0x1E3FA8),
    ("Magenta", 0xE5348B), ("Sunflower", 0xF7B500), ("Teal", 0x16B3A6), ("Graphite", 0x3C4454), ("Ocean", 0x0E6FB8), ("Bubblegum", 0xF06A9B),
    ("Cream", 0xFFE9C9), ("Lemon", 0xFFD23F), ("Orange", 0xFF8A1F), ("Gold", 0xE0A526), ("Charcoal", 0x23262F), ("Ice", 0x9FE8FF),
    ("Mint", 0x54F0C4), ("White", 0xF4F6FA), ("Blush", 0xFFB3CF), ("Coral", 0xFF5A36), ("Lime", 0xB9F04A), ("Black", 0x0E0F14),
];
pub const FINISHES: [&str; 6] = ["Gloss", "Metallic", "Matte", "Chrome", "Pearl", "Glitter"];
pub const PATTERNS: [&str; 7] = ["Plain", "Stripes", "Flames", "Chequers", "Two-tone", "Lightning", "Polka dots"];
pub const SLOTS: [(&str, u8); 7] = [
    ("BODY", 4), ("TYRES", 4), ("WING", 4), ("PAINT", 24), ("TRIM", 24), ("FINISH", 6), ("PATTERN", 7),
];

impl Build {
    pub fn body(&self) -> &'static Part {
        &BODIES[self.0[BODY] as usize]
    }
    pub fn wheels(&self) -> &'static Part {
        &WHEEL_SETS[self.0[TYRES] as usize]
    }
    pub fn wing(&self) -> &'static Part {
        &WINGS[self.0[WING] as usize]
    }
    pub fn paint(&self) -> u32 {
        COLOURS[self.0[PAINT] as usize].1
    }
    pub fn trim(&self) -> u32 {
        COLOURS[self.0[TRIM] as usize].1
    }
    /// Label and description of the current choice in a slot.
    pub fn describe(&self, slot: usize) -> (&'static str, &'static str) {
        let v = self.0[slot] as usize;
        match slot {
            BODY => (self.body().name, self.body().blurb),
            TYRES => (self.wheels().name, self.wheels().blurb),
            WING => (self.wing().name, self.wing().blurb),
            FINISH => (FINISHES[v], ""),
            PATTERN => (PATTERNS[v], ""),
            _ => (COLOURS[v].0, ""),
        }
    }
    pub fn cycle(&mut self, slot: usize, by: i32) {
        self.0[slot] = (self.0[slot] as i32 + by).rem_euclid(SLOTS[slot].1 as i32) as u8;
    }
    pub fn random(r: &mut Rng) -> Self {
        Self(std::array::from_fn(|i| r.index(SLOTS[i].1 as usize) as u8))
    }
    pub fn parse(s: &str) -> Option<Self> {
        let v: Vec<u8> = s.split(',').map_while(|x| x.trim().parse().ok()).collect();
        let v: [u8; 7] = v.try_into().ok()?;
        v.iter().zip(SLOTS).all(|(a, s)| *a < s.1).then_some(Self(v))
    }
}

/// Racer and parts combined.
pub fn stats(racer: usize, b: &Build) -> Stats {
    let mut s = RACERS[racer].stats;
    for p in [b.body(), b.wheels(), b.wing()] {
        s.speed += p.d.speed;
        s.accel += p.d.accel;
        s.handling += p.d.handling;
        s.weight += p.d.weight;
        s.offroad += p.d.offroad;
    }
    s.weight = s.weight.max(0.4);
    s
}

const fn r(id: &'static str, name: &'static str, blurb: &'static str, stats: Stats, build: [u8; 7]) -> Racer {
    Racer { id, name, blurb, stats, build: Build(build) }
}
pub const CAST: usize = 16;
pub static RACERS: [Racer; CAST] = [
    r("ferris", "Ferris", "Fast, fearless and memory safe", st(1.005, 1.0, 1.02, 1.05, 0.57), [0, 0, 0, 9, 14, 0, 1]),
    r("tux", "Tux", "Runs on fish and uptime", st(0.995, 1.06, 1.0, 1.05, 0.58), [3, 3, 2, 16, 7, 0, 4]),
    r("gopher", "Gopher", "Never panics, only recovers", st(0.985, 1.14, 1.03, 0.82, 0.58), [3, 0, 3, 2, 11, 4, 6]),
    r("konqi", "Konqi", "Has a setting for every corner", st(1.005, 0.98, 1.03, 0.95, 0.56), [0, 2, 1, 4, 19, 0, 2]),
    r("zero", "Zero", "No hidden control flow, no hidden brakes", st(1.015, 0.96, 1.0, 1.0, 0.57), [2, 2, 2, 14, 16, 1, 5]),
    r("godette", "Godette", "Every lap is a scene", st(0.985, 1.12, 1.05, 0.75, 0.55), [2, 3, 1, 2, 8, 4, 1]),
    r("gnu", "Gnu", "Free as in freewheeling", st(1.025, 0.84, 0.96, 1.5, 0.60), [1, 1, 1, 4, 15, 2, 0]),
    r("wilber", "Wilber", "Paints the town, then laps it", st(1.0, 1.02, 1.01, 0.98, 0.57), [3, 1, 0, 3, 22, 5, 6]),
    r("duke", "Duke", "Write once, race anywhere", st(1.01, 0.95, 0.98, 1.2, 0.56), [1, 0, 1, 0, 2, 0, 3]),
    r("suzanne", "Suzanne", "Fully subdivided, never outmodelled", st(0.99, 1.1, 1.03, 0.85, 0.58), [0, 1, 3, 14, 5, 1, 4]),
    r("fennick", "Fennick", "Quick wits, quicker corners", st(1.0, 1.0, 1.0, 1.0, 0.56), [0, 0, 0, 0, 12, 0, 1]),
    r("cog", "Cog", "Built from three toasters and a dream", st(1.015, 0.92, 0.98, 1.25, 0.55), [1, 0, 2, 2, 14, 1, 0]),
    r("zib", "Zib", "Three eyes on the prize", st(0.98, 1.16, 1.05, 0.75, 0.55), [2, 3, 1, 6, 18, 4, 5]),
    r("lottie", "Lottie", "Regrows her confidence after every crash", st(0.985, 1.14, 1.02, 0.8, 0.58), [3, 0, 0, 8, 20, 4, 6]),
    r("finley", "Finley", "Smells victory from a mile away", st(1.02, 0.93, 0.99, 1.1, 0.53), [2, 0, 1, 10, 19, 1, 2]),
    r("trixie", "Trixie", "Three horns, zero brakes", st(1.01, 0.9, 0.97, 1.4, 0.60), [1, 1, 3, 11, 22, 0, 2]),
];
/// Credit owed for the mascots: name, project, artist and licence.
pub const CREDITS: [(&str, &str, &str); 10] = [
    ("Ferris", "Rust", "Karen Rustad Tolva, public domain"),
    ("Tux", "Linux", "Larry Ewing and The GIMP, redrawn by Garrett LeSage, CC0"),
    ("Gopher", "Go", "Renee French, CC BY 4.0"),
    ("Konqi", "KDE", "Stefan Spatz and Tyson Tan, CC BY-SA 4.0"),
    ("Zero", "Zig", "Zig Software Foundation, CC BY 4.0"),
    ("Godette", "Godot", "Godot Engine contributors, CC BY 4.0"),
    ("Gnu", "GNU", "Etienne Suvasa and Aurelio Heckert, free licences"),
    ("Wilber", "GIMP", "Tuomas Kuosmanen and the GIMP team, CC BY-SA 4.0"),
    ("Duke", "Java", "Joe Palrang, New BSD licence"),
    ("Suzanne", "Blender", "Willem-Paul van Overbruggen, GPL"),
];

/// x, z and radius of each wheel. The front pair comes first.
pub const WHEELS: [(f32, f32, f32); 4] = [(-0.72, -0.78, 0.3), (0.72, -0.78, 0.3), (-0.76, 0.72, 0.36), (0.76, 0.72, 0.36)];

/// How full each stat bar is, 0..1: speed, acceleration, handling, weight, off-road.
pub fn bars(s: &Stats) -> [f32; 5] {
    let f = |a: f32, b: f32, x: f32| ((x - a) / (b - a)).clamp(0.04, 1.);
    [f(0.95, 1.075, s.speed), f(0.68, 1.36, s.accel), f(0.89, 1.12, s.handling), f(0.45, 1.95, s.weight), f(0.45, 0.82, s.offroad)]
}

pub fn rgb(h: u32) -> Color {
    Color::srgb_u8((h >> 16) as u8, (h >> 8) as u8, h as u8)
}

#[cfg(test)]
mod tests {
    use super::*;
    #[test]
    fn builds_survive_saving_and_stay_balanced() {
        let mut r = Rng::new(4);
        for i in 0..4000 {
            let b = Build::random(&mut r);
            let txt = b.0.map(|v| v.to_string()).join(",");
            assert_eq!(Build::parse(&txt), Some(b));
            let s = stats(i % CAST, &b);
            assert!((0.94..1.09).contains(&s.speed) && (0.6..1.5).contains(&s.accel) && s.weight >= 0.4 && s.offroad < 0.9, "{s:?}");
        }
        assert_eq!(Build::parse("9,0,0,0,0,0,0"), None);
        assert_eq!(Build::parse("1,2"), None);
    }
}
