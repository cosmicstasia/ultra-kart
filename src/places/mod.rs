//! One file for each kind of place. Each holds its look, its tracks and what stands beside them.
//! See `docs/tracks.md` for how to add another.
pub use crate::{audio::*, ctx::*, geom::*, look::*, materials::*, track::*, util::*, world::*};
pub(crate) use crate::look;
pub use crate::track::BASE;
pub use bevy::{light::NotShadowCaster, prelude::*};
pub use std::f32::consts::{PI, TAU};

pub mod canyon;
pub mod coast;
pub mod frost;
pub mod jungle;
pub mod neon;
