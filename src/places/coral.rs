//! Coral Coast: from the quay up through an old harbour town, over the masts on a viaduct, off the
//! lighthouse rock and through a sea arch, into a cave, and home along a beach the tide comes for.
//! Everything that stands there is modelled in `art/coral.py`.
use super::*;

const LOOK: Look = Look {
    packs: &["coast", "riviera"],
    env: 3000.,
    fill: (0xFFE2C4, 0.75),
    way: [skin(PAVING, 0xEBB184, 0xD6905F, 5.2), skin(PLANKS, 0xD2A674, 0xB98B5E, 3.4), skin(PAVING, 0xFFF0D6, 0xF2DDB8, 4.), skin(SAND, 0xF3D79B, 0xE6C283, 5.)],
    land: [skin(SAND, 0xF3D79B, 0xE6C283, 5.), skin(GRASS, 0x86C948, 0x46A540, 4.), skin(ROCK, 0xE8C9A0, 0xBE9C7C, 9.), skin(STONE, 0xE3C29C, 0xC9A583, 4.).joint(0.9)],
    strata: 0.7,
    paint: Paint::None,
    blow: 0.,
    ..coast::LOOK
};

pub const CORAL: TrackDef = TrackDef {
    name: "Coral Coast",
    blurb: "Race the tide, which swallows the low road lap by lap",
    look: &LOOK,
    course: "coral",
    tide: (-0.35, 2.3),
    tune: Tune { root: 60., chords: [0., 5., 7., 5., 9., 5., 2., 7.], seed: 21, kick: &[0, 6, 8, 14], bass: &[0, 3, 6, 8, 11, 14], lead: Lead::Bells, perc: Perc::Shaker, hook: &[(0, 4), (3, 5), (6, 4), (8, 2), (11, 4), (14, 5), (16, 7), (22, 6), (24, 4)], comp: Comp::Strum, beat: Drums::Clave, low: Bassist::Slap, solo: Lead::Flute, busy: true, ..BASE_TUNE },
    ..BASE
};
