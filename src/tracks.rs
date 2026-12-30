//! Every track, and the cups they are raced in.
use crate::{places::*, track::TrackDef};

/// Saved times count along this list, so new tracks go at the end.
pub static TRACKS: [TrackDef; 32] = [
    coral::CORAL,
    canyon::EMBER,
    neon::SKYWAY,
    frost::FROSTFALL,
    jungle::TANGLEWOOD,
    coast::MARINA,
    canyon::GULCH,
    neon::METRO,
    frost::FLOE,
    jungle::SWAMP,
    foundry::FOUNDRY,
    foundry::GEARSPIRE,
    sunken::SUNKEN,
    sunken::ABYSS,
    haunted::CARNIVAL,
    haunted::WRAITH,
    volcano::CALDERA,
    volcano::RIFT_TRACK,
    meadow::WINDMILL,
    meadow::HARVEST,
    candy::SUGAR,
    candy::BAKERY,
    space::MOON,
    space::STATION,
    sakura::BLOSSOM,
    sakura::LANTERN,
    desert::PHARAOH,
    desert::OASIS,
    sky::CLOUDTOP,
    sky::THUNDER,
    circuit::MOTHERBOARD,
    circuit::MAINFRAME,
];

/// Where battles are held. They count on from the end of `TRACKS`.
pub static ARENAS: [TrackDef; 1] = [castle::COURTYARD];

/// A track, or beyond the last of those, an arena.
pub fn def(index: usize) -> &'static TrackDef {
    TRACKS.get(index).unwrap_or_else(|| &ARENAS[index - TRACKS.len()])
}

pub struct CupDef {
    pub name: &'static str,
    pub tracks: [usize; 4],
}
/// Which cup a track is in, and which race of it.
pub fn slot(track: usize) -> (usize, usize) {
    CUPS.iter().enumerate().find_map(|(i, c)| Some((i, c.tracks.iter().position(|t| *t == track)?))).unwrap_or_default()
}

/// From gentle to fierce. Between them the cups race every track once.
pub const CUPS: [CupDef; 8] = [
    CupDef { name: "Kernel Cup", tracks: [18, 0, 20, 1] },
    CupDef { name: "Compiler Cup", tracks: [24, 5, 10, 4] },
    CupDef { name: "Terminal Cup", tracks: [8, 6, 14, 28] },
    CupDef { name: "Daemon Cup", tracks: [12, 26, 7, 3] },
    CupDef { name: "Patch Cup", tracks: [19, 27, 22, 16] },
    CupDef { name: "Socket Cup", tracks: [21, 9, 25, 11] },
    CupDef { name: "Cluster Cup", tracks: [15, 13, 30, 29] },
    CupDef { name: "Root Cup", tracks: [17, 23, 2, 31] },
];
