//! The cast, and everything a kart can be built from. Parts at the end of each list have to be won: see `unlocks`.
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
/// What a point of each stat is worth, in percent of a race, averaged over every course. Measured by racing
/// karts with stats at random: `KARTS=loose scripts/tune-vms.sh NAME`. Measure again after changing what a stat does.
const RATE: Stats = Stats { speed: 45., accel: 4., handling: 6.5, weight: 1.3, offroad: 2.2 };
/// A part, by what it adds and takes away. Top speed pays for the rest, so no part is better than another:
/// each has courses and drivers it suits.
const fn trade(accel: f32, handling: f32, weight: f32, offroad: f32) -> Stats {
    let cost = RATE.accel * accel + RATE.handling * handling + RATE.weight * weight + RATE.offroad * offroad;
    Stats { speed: -cost / RATE.speed, accel, handling, weight, offroad }
}
/// A racer, on the same terms.
const fn cast(accel: f32, handling: f32, weight: f32, offroad: f32) -> Stats {
    let d = trade(accel - 1.03, handling - 1.01, weight - 1., offroad - 0.57);
    Stats { speed: 1. + d.speed, accel, handling, weight, offroad }
}

impl Stats {
    /// How well the kart copes with loose ground: below 0 for slicks, up to 1.
    pub fn tread(&self) -> f32 {
        ((self.offroad - 0.55) / 0.4).clamp(-0.5, 1.)
    }
    /// How much less a heavy kart is bothered by a blow or the wind, about 1. Light ones are above it.
    pub fn toss(&self) -> f32 {
        1.27 - 0.27 * self.weight.min(2.5)
    }
}

pub struct Racer {
    /// Name of the model pack in `assets/models`.
    pub id: &'static str,
    pub name: &'static str,
    pub blurb: &'static str,
    pub stats: Stats,
    pub build: Build,
}

/// One choice per entry of `SLOTS`. Everything before PAINT changes the model, the rest only its colours.
#[derive(Clone, Copy, PartialEq, Eq, Debug)]
pub struct Build(pub [u8; 12]);
pub const BODY: usize = 0;
pub const TIRES: usize = 1;
pub const WING: usize = 2;
pub const GLIDER: usize = 3;
pub const TOPPER: usize = 4;
pub const NUMBER: usize = 5;
pub const GLOW: usize = 6;
pub const PAINT: usize = 7;
pub const TRIM: usize = 8;
pub const RIMS: usize = 9;
pub const FINISH: usize = 10;
pub const PATTERN: usize = 11;

pub struct Part {
    pub name: &'static str,
    /// Model in the kart pack, or empty for nothing at all.
    pub model: &'static str,
    pub blurb: &'static str,
    /// Added to the racer's own stats.
    pub d: Stats,
}
const fn part(name: &'static str, model: &'static str, blurb: &'static str, d: Stats) -> Part {
    Part { name, model, blurb, d }
}

pub static BODIES: [Part; 18] = [
    part("Dart", "body.dart", "A nimble open-wheeler. Good at everything", trade(0., 0., 0., 0.)),
    part("Brute", "body.brute", "Heavy muscle. Fast once it gets going", trade(-0.15, -0.02, 0.4, 0.02)),
    part("Comet", "body.comet", "Built for the long straights", trade(-0.1, -0.045, -0.05, -0.03)),
    part("Bubble", "body.bubble", "A cheerful roadster that leaps off the line", trade(0.16, 0., -0.1, 0.)),
    part("Hopper", "body.hopper", "A dune buggy. Roads are only a suggestion", trade(0.03, 0., 0.05, 0.1)),
    part("Hauler", "body.hauler", "A pickup with somewhere to put the trophies", trade(-0.09, -0.015, 0.45, 0.05)),
    part("Teapot", "body.teapot", "A classic of computer graphics. Short and stout", trade(0.07, 0.01, 0.12, 0.)),
    part("Mainframe", "body.mainframe", "Beige box, warm heart, loud fans", trade(-0.08, 0.02, 0.3, 0.)),
    part("Vintage", "body.vintage", "A grand old racer with leather straps", trade(-0.08, 0.02, -0.04, 0.)),
    part("Wedge", "body.wedge", "All corners, and quick out of them", trade(0.04, 0.045, 0., -0.04)),
    part("Banana", "body.banana", "Slippery, in a good way", trade(0.05, 0.05, -0.2, -0.01)),
    part("Saucer", "body.saucer", "Came in peace. Stayed for the racing", trade(-0.02, 0.07, -0.15, 0.01)),
    part("Tub", "body.tub", "Good clean fun", trade(0.11, -0.02, 0.06, 0.02)),
    part("Rocket", "body.rocket", "Pointy end first", trade(-0.17, 0., 0., -0.03)),
    part("Loco", "body.loco", "Gathers steam, then stops for nobody", trade(-0.16, -0.035, 0.55, 0.03)),
    part("Tractor", "body.tractor", "Goes anywhere, and in no hurry about it", trade(0.04, -0.03, 0.25, 0.13)),
    part("Rover", "body.rover", "Left on the Moon with the keys in", trade(-0.05, 0.03, 0.15, 0.09)),
    part("Swan", "body.swan", "On loan from the boating lake", trade(0.10, 0.03, -0.06, 0.01)),
];
pub static WHEEL_SETS: [Part; 14] = [
    part("Street", "wheel.street", "Dependable grip on asphalt", trade(0., 0., 0., 0.)),
    part("Mudder", "wheel.mudder", "Chunky tread that shrugs off sand and snow", trade(0., -0.01, 0.1, 0.16)),
    part("Turbine", "wheel.turbine", "Slippery rims for more top speed", trade(-0.08, -0.02, 0., -0.03)),
    part("Halo", "wheel.halo", "Feather-light, and quick to turn", trade(0.02, 0.05, -0.12, -0.02)),
    part("Whitewall", "wheel.whitewall", "For cruising the boulevard, briskly", trade(-0.02, -0.01, 0.1, 0.)),
    part("Wire", "wheel.wire", "Laced spokes that weigh next to nothing", trade(0.02, 0.02, -0.12, -0.01)),
    part("Cog", "wheel.cog", "Machined from one very large gear", trade(-0.07, 0.01, 0.2, 0.02)),
    part("Doughnut", "wheel.donut", "Please do not eat the tires", trade(0.09, 0., 0.02, 0.03)),
    part("Slick", "wheel.slick", "No tread, no grip off the road, no regrets", trade(-0.02, 0.02, 0., -0.12)),
    part("Disc", "wheel.disc", "Digitally remastered", trade(-0.03, -0.015, -0.06, -0.04)),
    part("Daisy", "wheel.daisy", "Flower power", trade(0.04, 0.02, -0.04, 0.04)),
    part("Scoop", "wheel.scoop", "Paddles for the deep stuff", trade(0.05, -0.02, 0.05, 0.18)),
    part("Gem", "wheel.gem", "Insured for more than the kart", trade(-0.04, 0.03, 0.12, -0.03)),
    part("Pinwheel", "wheel.pinwheel", "Faster when it is windy", trade(0.06, 0.01, -0.1, -0.01)),
];
pub static WINGS: [Part; 14] = [
    part("None", "", "Nothing to hold you back", trade(0.03, -0.01, -0.06, 0.)),
    part("Blade", "wing.blade", "Holds the corners", trade(-0.02, 0.035, 0., 0.)),
    part("Fins", "wing.fins", "Cuts through the air", trade(-0.05, -0.01, 0., -0.01)),
    part("Jet Pod", "wing.jet", "Extra shove out of bends", trade(0.09, -0.015, 0.05, 0.)),
    part("Lucky Duck", "wing.duck", "Quack", trade(0.02, 0.01, -0.04, 0.03)),
    part("GT", "wing.gt", "One tall plank on swan necks", trade(0., 0.045, 0.05, -0.01)),
    part("Biplane", "wing.biplane", "Twice the wing, half the sense", trade(0.045, 0.025, -0.03, 0.)),
    part("Propeller", "wing.prop", "Contact!", trade(0.04, -0.035, 0., 0.)),
    part("Boombox", "wing.boombox", "Louder is faster", trade(0., -0.01, 0.22, 0.)),
    part("Bat", "wing.bat", "Only comes out at night, and on Sundays", trade(-0.045, 0.015, -0.04, 0.)),
    part("Surfboard", "wing.surf", "For after the race", trade(0., 0., 0.02, 0.05)),
    part("Dish", "wing.dish", "Five hundred channels, all of them racing", trade(0.05, 0., 0., 0.02)),
    part("Phoenix", "wing.phoenix", "Rises from last place", trade(0.06, 0.015, -0.05, -0.01)),
    part("Trophy", "wing.trophy", "So that everyone behind can read it", trade(-0.03, 0.02, 0.16, 0.)),
];
/// Gliders all fly the same, so nobody has to give up a favourite.
pub const GLIDERS: [(&str, &str, &str); 7] = [
    ("Delta", "glider", "The one that came with the kart"),
    ("Parasol", "glider.parasol", "Also keeps the rain off"),
    ("Bat Wing", "glider.bat", "Leathery, and a bit dramatic"),
    ("Paper Plane", "glider.paper", "Folded in double maths"),
    ("Biplane", "glider.biplane", "Wood, wire and optimism"),
    ("Butterfly", "glider.butterfly", "The same on both sides, like any good mirror"),
    ("Balloons", "glider.balloons", "Enough of them, and anything flies"),
];
/// What waves about on top of the aerial.
pub const TOPPERS: [(&str, &str); 16] = [
    ("None", ""), ("Checkered Flag", "top.flag"), ("Pennant", "top.pennant"), ("Tennis Ball", "top.ball"), ("Star", "top.star"), ("Heart", "top.heart"),
    ("Bolt", "top.bolt"), ("Crown", "top.crown"), ("Duck", "top.duck"), ("Gear", "top.gear"), ("Cherry", "top.cherry"), ("Ghost", "top.ghost"),
    ("Disco Ball", "top.disco"), ("Pineapple", "top.pineapple"), ("Planet", "top.planet"), ("Medal", "top.medal"),
];
/// Saved builds and `RACERS` refer to these by place, so add new ones at the end.
pub const COLOURS: [(&str, u32); 36] = [
    ("Flame", 0xF2541B), ("Fern", 0x2FB344), ("Azure", 0x1697C9), ("Royal", 0x7A3FD0), ("Crimson", 0xC22A2A), ("Navy", 0x1E3FA8),
    ("Magenta", 0xE5348B), ("Sunflower", 0xF7B500), ("Teal", 0x16B3A6), ("Graphite", 0x3C4454), ("Ocean", 0x0E6FB8), ("Bubblegum", 0xF06A9B),
    ("Cream", 0xFFE9C9), ("Lemon", 0xFFD23F), ("Orange", 0xFF8A1F), ("Gold", 0xE0A526), ("Charcoal", 0x23262F), ("Ice", 0x9FE8FF),
    ("Mint", 0x54F0C4), ("White", 0xF4F6FA), ("Blush", 0xFFB3CF), ("Coral", 0xFF5A36), ("Lime", 0xB9F04A), ("Black", 0x0E0F14),
    ("Lavender", 0xB9A2F5), ("Sky", 0x6CC4FF), ("Cobalt", 0x2456F0), ("Racing Green", 0x0F4D33), ("Olive", 0x7C8B2E), ("Mustard", 0xC98F12),
    ("Copper", 0xB9653A), ("Chocolate", 0x5B3420), ("Sand", 0xD9BE8C), ("Burgundy", 0x6E1430), ("Plum", 0x4B1F63), ("Silver", 0xB6BEC9),
];
pub const FINISHES: [&str; 18] = [
    "Gloss", "Metallic", "Matte", "Chrome", "Pearl", "Glitter", "Satin", "Candy", "Carbon", "Brushed", "Chameleon", "Neon",
    "Frost", "Lava", "Galaxy", "Aurora", "Hologram", "Solid Gold",
];
pub const PATTERNS: [&str; 24] = [
    "Plain", "Stripes", "Flames", "Checkers", "Two-tone", "Lightning", "Polka dots", "Fade", "Camo", "Tiger", "Honeycomb", "Circuit board",
    "Stars", "Hearts", "Waves", "Halftone", "Pixels", "Scales", "Bricks", "Plaid", "Sunburst", "Dazzle", "Comets", "Web",
];
const N: u8 = COLOURS.len() as u8;
pub const SLOTS: [(&str, u8); 12] = [
    ("BODY", BODIES.len() as u8), ("TIRES", WHEEL_SETS.len() as u8), ("WING", WINGS.len() as u8), ("GLIDER", GLIDERS.len() as u8),
    ("ANTENNA", TOPPERS.len() as u8), ("NUMBER", 100), ("UNDERGLOW", N + 1), ("PAINT", N), ("TRIM", N), ("RIMS", N + 1),
    ("FINISH", FINISHES.len() as u8), ("PATTERN", PATTERNS.len() as u8),
];

impl Build {
    pub fn body(&self) -> &'static Part {
        &BODIES[self.0[BODY] as usize]
    }
    pub fn wheels(&self) -> &'static Part {
        &WHEEL_SETS[self.0[TIRES] as usize]
    }
    pub fn wing(&self) -> &'static Part {
        &WINGS[self.0[WING] as usize]
    }
    /// x, z and radius of each wheel. The front pair comes first.
    pub fn axles(&self) -> [(f32, f32, f32); 4] {
        let [(x, z, r), (u, w, q)] = match self.body().model {
            "body.hopper" => [(0.74, -0.78, 0.36), (0.80, 0.72, 0.42)],
            "body.tractor" => [(0.70, -0.78, 0.29), (0.76, 0.74, 0.50)],
            _ => [(0.72, -0.78, 0.30), (0.76, 0.72, 0.36)],
        };
        [(-x, z, r), (x, z, r), (-u, w, q), (u, w, q)]
    }
    /// The colour chosen in a slot. None where the slot has no colours, or where nothing is chosen.
    pub fn colour(&self, slot: usize) -> Option<u32> {
        self.swatch(slot).map(|i| COLOURS[i].1)
    }
    pub fn paint(&self) -> u32 {
        COLOURS[self.0[PAINT] as usize].1
    }
    pub fn trim(&self) -> u32 {
        COLOURS[self.0[TRIM] as usize].1
    }
    /// Which of `COLOURS` a slot is set to.
    pub fn swatch(&self, slot: usize) -> Option<usize> {
        let v = self.0[slot] as usize;
        match slot {
            PAINT | TRIM => Some(v),
            // These two start with a choice that is not a colour
            RIMS | GLOW => v.checked_sub(1),
            _ => None,
        }
    }
    /// Label and description of the current choice in a slot.
    pub fn describe(&self, slot: usize) -> (String, &'static str) {
        let v = self.0[slot] as usize;
        let (name, about) = match slot {
            BODY => (self.body().name, self.body().blurb),
            TIRES => (self.wheels().name, self.wheels().blurb),
            WING => (self.wing().name, self.wing().blurb),
            GLIDER => (GLIDERS[v].0, GLIDERS[v].2),
            TOPPER => (TOPPERS[v].0, "For the end of your antenna"),
            NUMBER if v > 0 => return (v.to_string(), "Hold left or right to run through them"),
            NUMBER => ("None", "Pick a race number for the bodywork"),
            FINISH => (FINISHES[v], "How the paint and trim catch the light"),
            PATTERN => (PATTERNS[v], "Drawn over the paint in the trim color"),
            _ => match self.swatch(slot) {
                Some(c) => (COLOURS[c].0, ""),
                None if slot == RIMS => ("Chrome", ""),
                None => ("Off", ""),
            },
        };
        (name.to_string(), about)
    }
    pub fn cycle(&mut self, slot: usize, by: i32) {
        self.0[slot] = (self.0[slot] as i32 + by).rem_euclid(SLOTS[slot].1 as i32) as u8;
    }
    pub fn random(r: &mut Rng) -> Self {
        Self(std::array::from_fn(|i| r.index(SLOTS[i].1 as usize) as u8))
    }
    pub fn parse(s: &str) -> Option<Self> {
        let v: Vec<u8> = s.split(',').map_while(|x| x.trim().parse().ok()).collect();
        let v = match v[..] {
            // Saves from before version 0.4 had fewer slots, and no way to go without a wing
            [body, tires, wing, paint, trim, finish, pattern] => [body, tires, wing.saturating_add(1), 0, 0, 0, 0, paint, trim, 0, finish, pattern],
            _ => v.try_into().ok()?,
        };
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

const fn r(id: &'static str, name: &'static str, blurb: &'static str, stats: Stats, build: [u8; 12]) -> Racer {
    Racer { id, name, blurb, stats, build: Build(build) }
}
pub const CAST: usize = 16;
pub static RACERS: [Racer; CAST] = [
    r("ferris", "Ferris", "Fast, fearless and memory safe", cast(1., 1.02, 1.05, 0.57), [0, 2, 1, 0, 2, 42, 0, 9, 14, 0, 0, 1]),
    r("tux", "Tux", "Runs on fish and uptime", cast(1.06, 1., 1.05, 0.58), [7, 9, 8, 4, 9, 91, 18, 16, 7, 0, 0, 4]),
    r("gopher", "Gopher", "Never panics, only recovers", cast(1.14, 1.03, 0.82, 0.58), [3, 10, 4, 1, 8, 9, 18, 2, 11, 20, 4, 6]),
    r("konqi", "Konqi", "Has a setting for every corner", cast(0.98, 1.02, 0.95, 0.56), [9, 2, 2, 2, 1, 33, 15, 4, 19, 16, 7, 2]),
    r("zero", "Zero", "No hidden control flow, no hidden brakes", cast(0.96, 1., 1., 0.57), [13, 4, 0, 3, 6, 7, 0, 14, 16, 0, 1, 5]),
    r("godette", "Godette", "Every lap is a scene", cast(1.12, 1.05, 0.75, 0.55), [2, 3, 2, 0, 4, 14, 3, 2, 8, 0, 4, 1]),
    r("gnu", "Gnu", "Free as in freewheeling", cast(0.84, 0.96, 1.5, 0.6), [14, 0, 0, 4, 0, 83, 0, 4, 15, 16, 2, 0]),
    r("wilber", "Wilber", "Paints the town, then laps it", cast(1.02, 1.01, 0.98, 0.57), [6, 5, 0, 1, 5, 95, 0, 3, 22, 0, 5, 6]),
    r("duke", "Duke", "Write once, race anywhere", cast(0.95, 0.98, 1.2, 0.56), [8, 5, 0, 4, 2, 96, 0, 0, 2, 0, 0, 3]),
    r("suzanne", "Suzanne", "Fully subdivided, never outmodelled", cast(1.09, 1.04, 0.85, 0.58), [10, 7, 4, 1, 10, 2, 0, 13, 31, 0, 0, 0]),
    r("fennick", "Fennick", "Quick wits, quicker corners", cast(1.04, 1.03, 1., 0.56), [4, 1, 3, 2, 3, 64, 0, 0, 12, 17, 0, 9]),
    r("cog", "Cog", "Built from three toasters and a dream", cast(0.92, 0.98, 1.25, 0.55), [5, 6, 8, 0, 9, 10, 0, 2, 14, 31, 9, 0]),
    r("zib", "Zib", "Three eyes on the prize", cast(1.11, 1.075, 0.72, 0.55), [11, 3, 11, 3, 11, 51, 19, 6, 18, 0, 10, 12]),
    r("lottie", "Lottie", "Regrows her confidence after every crash", cast(1.17, 1., 0.8, 0.58), [12, 10, 4, 1, 8, 20, 21, 8, 20, 0, 4, 14]),
    r("finley", "Finley", "Smells victory from a mile away", cast(0.93, 0.99, 1.1, 0.53), [1, 8, 10, 3, 1, 77, 18, 10, 19, 0, 1, 17]),
    r("trixie", "Trixie", "Three horns, zero brakes", cast(0.96, 0.99, 1.4, 0.6), [15, 11, 0, 4, 7, 66, 0, 11, 22, 23, 0, 8]),
];
/// Credit owed for the mascots: name, project, artist and licence.
pub const CREDITS: [(&str, &str, &str); 10] = [
    ("Ferris", "Rust", "Karen Rustad Tolva, public domain"),
    ("Tux", "Linux", "Larry Ewing and The GIMP, redrawn by Garrett LeSage, CC0"),
    ("Gopher", "Go", "Renee French, CC BY 4.0"),
    ("Konqi", "KDE", "Stefan Spatz and Tyson Tan, CC BY-SA 4.0"),
    ("Zero", "Zig", "Zig Software Foundation, CC BY 4.0"),
    ("Godette", "Godot", "Godot Engine contributors, CC BY 4.0"),
    ("Gnu", "GNU", "Etienne Suvasa and Aurelio Heckert, free licenses"),
    ("Wilber", "GIMP", "Tuomas Kuosmanen and the GIMP team, CC BY-SA 4.0"),
    ("Duke", "Java", "Joe Palrang, New BSD license"),
    ("Suzanne", "Blender", "Willem-Paul van Overbruggen, GPL"),
];

/// How full each stat bar is, 0..1: speed, acceleration, handling, weight, off-road.
pub fn bars(s: &Stats) -> [f32; 5] {
    let f = |a: f32, b: f32, x: f32| ((x - a) / (b - a)).clamp(0.04, 1.);
    [f(0.945, 1.065, s.speed), f(0.55, 1.45, s.accel), f(0.87, 1.2, s.handling), f(0.4, 2.4, s.weight), f(0.38, 0.92, s.offroad)]
}

pub fn rgb(h: u32) -> Color {
    Color::srgb_u8((h >> 16) as u8, (h >> 8) as u8, h as u8)
}

#[cfg(test)]
mod tests {
    use super::*;
    #[test]
    fn every_part_is_a_trade() {
        let of = |d: &Stats| [d.speed, d.accel, d.handling, d.weight, d.offroad];
        for parts in [&BODIES[..], &WHEEL_SETS[..], &WINGS[..]] {
            for (i, a) in parts.iter().enumerate() {
                for b in &parts[..i] {
                    let gaps: Vec<f32> = of(&a.d).iter().zip(of(&b.d)).map(|(x, y)| x - y).collect();
                    assert!(gaps.iter().any(|g| *g > 1e-4) && gaps.iter().any(|g| *g < -1e-4), "{} or {} is simply better", a.name, b.name);
                }
            }
        }
        // Room on every bar for whatever anyone can build
        for r in 0..CAST {
            for n in 0..18 * 14 * 14 {
                let mut b = Build([0; 12]);
                (b.0[BODY], b.0[TIRES], b.0[WING]) = ((n / 196) as u8, (n / 14 % 14) as u8, (n % 14) as u8);
                let full = bars(&stats(r, &b)).iter().filter(|x| **x >= 1.).count();
                assert!(full <= 1, "{} in {:?} fills {full} bars", RACERS[r].name, stats(r, &b));
            }
        }
    }
    #[test]
    fn builds_survive_saving_and_stay_balanced() {
        let mut r = Rng::new(4);
        for i in 0..4000 {
            let b = Build::random(&mut r);
            let txt = b.0.map(|v| v.to_string()).join(",");
            assert_eq!(Build::parse(&txt), Some(b));
            let s = stats(i % CAST, &b);
            assert!((0.94..1.07).contains(&s.speed) && (0.5..1.55).contains(&s.accel) && s.weight >= 0.4 && s.offroad < 0.97, "{s:?}");
        }
        assert_eq!(Build::parse("99,0,0,0,0,0,0"), None);
        // A save from before there were gliders to choose keeps its parts and colours
        let old = Build::parse("3,2,1,23,9,4,6").unwrap();
        assert_eq!((old.body().name, old.wheels().name, old.wing().name), ("Bubble", "Turbine", "Fins"));
        assert_eq!((old.0[PAINT], old.0[TRIM], FINISHES[old.0[FINISH] as usize], PATTERNS[old.0[PATTERN] as usize]), (23, 9, "Pearl", "Polka dots"));
        assert_eq!(Build::parse("1,2"), None);
        // Everyone starts in a different kart
        assert!((0..CAST as u8).all(|b| RACERS.iter().any(|r| r.build.0[BODY] == b)));
    }
}
