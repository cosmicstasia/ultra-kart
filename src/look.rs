//! How a place looks, as plain data: sky, light, surfaces, trim, liquid and weather.
//! A new look starts from `BASE` and changes what it needs to.
use crate::{audio::Air, materials::*, util::hex};
use bevy::prelude::*;

/// One surface: which texture, a colour, the colour it drifts towards, and metres per repeat.
#[derive(Clone, Copy)]
pub struct Skin {
    pub tex: usize,
    pub a: u32,
    pub b: u32,
    pub size: f32,
    /// Shines out of its cracks (positive) or its raised parts (negative), in colour `b`.
    pub glow: f32,
    /// How dark the joints between its stones are.
    pub joint: f32,
}
pub const fn skin(tex: usize, a: u32, b: u32, size: f32) -> Skin {
    Skin { tex, a, b, size, glow: 0., joint: 0. }
}
impl Skin {
    pub const fn glow(self, glow: f32) -> Self {
        Self { glow, ..self }
    }
    pub const fn joint(self, joint: f32) -> Self {
        Self { joint, ..self }
    }
}

/// Lines on the road, from side lines to a dashed middle.
#[derive(Clone, Copy, PartialEq)]
pub enum Paint {
    None,
    Lines(u32, u32),
    /// Two dashed lanes that light up, this brightly.
    Lanes(u32, f32),
}
#[derive(Clone, Copy, PartialEq)]
pub enum Kerb {
    None,
    Stripes(u32, u32),
    /// Lit strips, left and right.
    Glow([f32; 3], [f32; 3]),
}
#[derive(Clone, Copy, PartialEq)]
pub enum Rail {
    /// Two planks: colours in turn, posts, and what lies on top.
    Boards(u32, u32, u32, u32),
    /// A low wall, and its top.
    Wall(u32, u32, u32),
    /// Lit tubes, left and right, on posts.
    Tubes([f32; 3], [f32; 3], u32),
    /// Fat round bars in two colours, on posts.
    Pipes(u32, u32, u32),
    /// Posts with sagging rope.
    Rope(u32, u32),
}
#[derive(Clone, Copy, PartialEq)]
pub enum Fluid {
    Water,
    Lava,
    Cloud,
    /// Thick and glossy.
    Goo,
}
#[derive(Clone, Copy)]
pub struct Liquid {
    pub kind: Fluid,
    pub deep: u32,
    pub shallow: u32,
}
/// Whatever drifts through the air.
#[derive(Clone, Copy)]
pub struct Weather {
    /// Flecks a second.
    pub rate: f32,
    /// Metres a second.
    pub vel: Vec3,
    /// How much each goes its own way.
    pub stir: f32,
    pub size: f32,
    pub col: [f32; 4],
    pub life: f32,
    /// Shines, rather than covering what is behind it.
    pub lit: bool,
    pub streak: f32,
}
pub const CALM: Weather = Weather { rate: 0., vel: Vec3::ZERO, stir: 1., size: 0.05, col: [1.; 4], life: 2.4, lit: false, streak: 0. };
pub const SNOWFALL: Weather = Weather { rate: 130., vel: Vec3::new(1.5, -2.6, 0.), stir: 1.2, size: 0.055, col: [1., 1., 1., 0.85], life: 2.2, ..CALM };
pub const RAIN: Weather = Weather { rate: 210., vel: Vec3::new(1.5, -24., 1.), stir: 0.4, size: 0.02, col: [0.65, 0.78, 0.95, 0.4], life: 0.7, streak: 0.035, ..CALM };
pub const DRIFT: Weather = Weather { rate: 14., stir: 1.4, size: 0.06, col: [0.85, 0.6, 0.35, 0.35], ..CALM };
pub const FIREFLIES: Weather = Weather { rate: 26., stir: 0.8, size: 0.06, col: [1.8, 2., 0.5, 0.7], lit: true, ..CALM };
pub const EMBERS: Weather = Weather { rate: 60., vel: Vec3::new(0.6, 1.6, 0.), stir: 1.2, size: 0.06, col: [4.5, 1.3, 0.2, 0.9], lit: true, ..CALM };
pub const PETALS: Weather = Weather { rate: 60., vel: Vec3::new(1.6, -1.1, 0.5), stir: 1.3, size: 0.075, col: [1., 0.62, 0.74, 0.95], life: 3.2, ..CALM };
pub const BUBBLES: Weather = Weather { rate: 34., vel: Vec3::new(0., 1.5, 0.), stir: 0.5, size: 0.07, col: [0.7, 0.95, 1., 0.45], life: 3., ..CALM };

/// How rolling hazards move.
#[derive(Clone, Copy, PartialEq)]
pub enum Roll {
    Ball,
    Hover,
    /// Sideways, facing the karts.
    Scuttle,
    /// Walks or drives the way it faces.
    Roam,
}

pub struct Look {
    /// Model packs, besides the shared ones. Later ones replace models of the same name.
    pub packs: &'static [&'static str],
    // Sky: colour and strength
    pub top: (u32, f32),
    pub horizon: (u32, f32),
    pub below: (u32, f32),
    /// Direction to the sun or moon, and how large it looks (0.999 is small, 0.99 huge).
    pub sun: Vec3,
    pub disc: f32,
    pub sun_col: (u32, f32),
    pub cloud: (u32, f32),
    pub cover: f32,
    pub stars: f32,
    pub aurora: f32,
    /// Light from the sun: lux, colour.
    pub light: (f32, u32),
    pub fog: u32,
    pub fog_sun: (u32, f32),
    pub fog_far: f32,
    pub env: f32,
    pub saturation: f32,
    pub exposure: f32,
    pub bloom: f32,
    /// Soil, growth, rock on the steep parts, and paving.
    pub land: [Skin; 4],
    /// Height above the liquid where growth starts and is full, and how much of the soil it covers.
    pub grow: (f32, f32, f32),
    /// Bands of colour in the rock.
    pub strata: f32,
    /// The usual road, two others that a track may use in places, and what blows in from the sides.
    pub way: [Skin; 4],
    pub blow: f32,
    /// Shine of the road: share of its roughness, and metal.
    pub gloss: (f32, f32),
    pub paint: Paint,
    pub kerb: Kerb,
    pub rail: Rail,
    /// Raised decks.
    pub deck: u32,
    pub liquid: Option<Liquid>,
    pub weather: Weather,
    /// Background sounds, and how loud.
    pub air: &'static [(Air, f32)],
    pub dust: [f32; 3],
    pub roll: Roll,
    /// Models whose colours choose between the ground's surfaces.
    pub rocky: &'static [&'static str],
}

pub const BASE: Look = Look {
    packs: &[],
    top: (0x1263C9, 0.95),
    horizon: (0xA9DDF5, 1.),
    below: (0x4E8FA3, 0.6),
    sun: Vec3::new(0.52, 0.62, 0.42),
    disc: 0.9993,
    sun_col: (0xFFF1D0, 1.),
    cloud: (0xFFFFFF, 1.7),
    cover: 0.46,
    stars: 0.,
    aurora: 0.,
    light: (11500., 0xFFF3DC),
    fog: 0xA8DBF5,
    fog_sun: (0xFFF8E6, 0.35),
    fog_far: 1100.,
    env: 1100.,
    saturation: 1.12,
    exposure: 0.15,
    bloom: 0.1,
    land: [skin(DIRT, 0xB08A5A, 0x9A7548, 5.), skin(GRASS, 0x79BF45, 0x3F9A3E, 4.), skin(ROCK, 0xD0BA9A, 0xA39A88, 11.), skin(STONE, 0xA9A196, 0x8E8A88, 4.).joint(1.)],
    grow: (-50., -49., 1.),
    strata: 0.,
    way: [skin(ASPHALT, 0x666B78, 0x585C6A, 3.), skin(PLANKS, 0xC79A68, 0xAE8258, 3.4), skin(STONE, 0x9C9890, 0x86868C, 4.).joint(1.), skin(DIRT, 0xB08A5A, 0x9A7548, 5.)],
    blow: 0.6,
    gloss: (1., 0.),
    paint: Paint::Lines(0xEFEDE6, 0xF9D35E),
    kerb: Kerb::Stripes(0xE23B2E, 0xF7F4EC),
    rail: Rail::Boards(0xF5F2E8, 0x1E9BC4, 0xE9E4D6, 0xF5F2E8),
    deck: 0x7E7B66,
    liquid: None,
    weather: CALM,
    air: &[(Air::Birds, 0.5)],
    dust: [0.6, 0.5, 0.35],
    roll: Roll::Ball,
    rocky: &["rock", "stack", "crag", "cave"],
};

fn v4((h, k): (u32, f32)) -> Vec4 {
    let c = hex(h);
    Vec4::new(c[0] * k, c[1] * k, c[2] * k, 1.)
}

impl Look {
    pub fn sky(&self) -> Sky {
        Sky {
            top: v4(self.top),
            horizon: v4(self.horizon),
            ground: v4(self.below),
            sun: self.sun.normalize().extend(self.disc),
            sun_color: v4(self.sun_col),
            cloud: v4(self.cloud).with_w(self.cover),
            extra: Vec4::new(self.stars, self.aurora, 0., 0.),
        }
    }
    /// The textures this look needs. Grass and rock come first, as every ground borrows their grain.
    pub fn stack(&self) -> Vec<usize> {
        let mut out = vec![GRASS, ROCK];
        for s in self.land.iter().chain(&self.way) {
            if !out.contains(&s.tex) {
                out.push(s.tex);
            }
        }
        out
    }
    pub fn ground(&self, road: bool, area: Vec4) -> GroundLook {
        let stack = self.stack();
        let skins = if road { &self.way } else { &self.land };
        let layer = |s: &Skin| stack.iter().position(|t| *t == s.tex).unwrap() as f32;
        let (line, dash, lit) = match self.paint {
            Paint::None => (Vec4::ZERO, Vec4::ZERO, 0.),
            Paint::Lines(a, b) => (v4((a, 1.)), v4((b, 1.)), 0.),
            Paint::Lanes(a, k) => (Vec4::ZERO, v4((a, 1.)), k),
        };
        let wet = self.liquid.is_some_and(|l| l.kind == Fluid::Water);
        GroundLook {
            tint: std::array::from_fn(|i| v4((skins[i].a, 1.)).with_w(layer(&skins[i]))),
            tint2: std::array::from_fn(|i| v4((skins[i].b, 1.)).with_w(skins[i].size)),
            glow: Vec4::from_array(std::array::from_fn(|i| skins[i].glow)),
            joint: Vec4::from_array(std::array::from_fn(|i| skins[i].joint)),
            line,
            dash,
            tide: Vec4::new(0., wet as i32 as f32, road as i32 as f32, self.blow),
            area,
            extra: Vec4::new(self.strata, lit, if road { self.gloss.0 } else { 1. }, if road { self.gloss.1 } else { 0. }),
        }
    }
}
