//! Every track, and the cups they are raced in.
use crate::{places::*, track::TrackDef};

/// Saved times count along this list, so new tracks go at the end.
pub static TRACKS: [TrackDef; 5] = [coast::CORAL, canyon::EMBER, neon::SKYWAY, frost::FROSTFALL, jungle::TANGLEWOOD];
