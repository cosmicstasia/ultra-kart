//! One file for each kind of place. Each holds its look, its tracks and what stands beside them.
//! See `docs/tracks.md` for how to add another.
pub(crate) use crate::look;
pub use crate::track::BASE;
pub use crate::{audio::*, ctx::*, geom::*, look::*, materials::*, track::*, util::*, world::*};
pub use bevy::{light::NotShadowCaster, prelude::*};
pub use std::f32::consts::{PI, TAU};

pub mod candy;
pub mod canyon;
pub mod castle;
pub mod circuit;
pub mod coast;
pub mod coral;
pub mod desert;
pub mod foundry;
pub mod frost;
pub mod haunted;
pub mod jungle;
pub mod meadow;
pub mod neon;
pub mod sakura;
pub mod sky;
pub mod space;
pub mod sunken;
pub mod volcano;
