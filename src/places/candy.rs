//! Everything looks edible: a valley of sweets, and a bakery after closing time.
use super::*;

pub const LOOK: Look = Look {
    packs: &["candy"],
    air: &[(Air::Birds, 0.4)],
    top: (0x58A8F0, 1.),
    horizon: (0xFFD0E6, 1.1),
    below: (0xE88AB8, 0.7),
    cloud: (0xFFE4F2, 1.7),
    cover: 0.55,
    fog: 0xFBCFE4,
    fog_sun: (0xFFF0E0, 0.4),
    fog_far: 900.,
    saturation: 1.14,
    land: [skin(SAND, 0xF6D8A8, 0xEEC48E, 6.), skin(SNOW, 0xFFA8CE, 0xFFD2E4, 7.), skin(CONCRETE, 0x7A4630, 0x5E3424, 9.), skin(TILES, 0xFFF0F6, 0xF6C4DA, 4.).joint(0.6)],
    grow: (0.6, 2.2, 0.92),
    strata: 0.,
    way: [skin(CONCRETE, 0x7E4A34, 0x6A3C2A, 5.), skin(TILES, 0xF7E0B8, 0xE6BE88, 3.5).joint(1.), skin(TILES, 0xFFB0D0, 0xFFE6F0, 4.).joint(0.6), skin(SAND, 0xF6D8A8, 0xEEC48E, 5.)],
    blow: 0.5,
    gloss: (0.55, 0.),
    paint: Paint::Lines(0xFFF6EA, 0xFF9CC6),
    liquid: Some(Liquid { kind: Fluid::Goo, deep: 0xD8468E, shallow: 0xFF9CCB }),
    dust: [0.95, 0.75, 0.82],
    ..look::BASE
};

const VALLEY: Look = Look {
    env: 2000.,
    fill: (0xFFE0EC, 0.6),
    fog_far: 2000.,
    land: [skin(CONCRETE, 0xF2C988, 0xE8B870, 4.), skin(SNOW, 0x9CE8C4, 0xC8F6DC, 7.), skin(CONCRETE, 0x7A4630, 0x5E3424, 9.), skin(SNOW, 0xFF9CC8, 0xFFC2DC, 7.)],
    top: (0x2E8CE8, 1.),
    horizon: (0xCFEBFF, 1.05),
    cloud: (0xFFF4FA, 1.7),
    cover: 0.45,
    below: (0x9CD8C8, 0.8),
    fog: 0xD6EEFA,
    saturation: 1.2,
    paint: Paint::None,
    ..LOOK
};

pub const SUGAR: TrackDef = TrackDef {
    name: "Sugar Rush Valley",
    blurb: "Bounce on the jellies and glide over a river of syrup",
    course: "sugar",
    look: &VALLEY,
    place: sugar,
    tune: Tune { bpm: 152., root: 65., chords: [0., 9., 5., 7., 0., 9., 2., 7.], seed: 127, kick: FOUR, bass: OFFBEAT, busy: true, lead: Lead::Chip, perc: Perc::Shaker, hook: &[(0, 7), (2, 4), (4, 7), (6, 9), (8, 8), (12, 6), (16, 7), (18, 5), (20, 4), (22, 5), (24, 6)], comp: Comp::Stab, beat: Drums::Clap, low: Bassist::Slap, solo: Lead::MusicBox, ..BASE_TUNE },
    ..BASE
};

fn sugar(x: &mut Ctx) {
    x.balloons(8);
    // Hundreds and thousands
    let min = x.level() + 0.5;
    crate::land::tufts(x, 200, 14., min, |m, p, r| {
        let c = hex([0xFF4F7B, 0xFFD23F, 0x3FC8F0, 0x7BE06A, 0xB07CFF, 0xFFFFFF][r.index(6)]);
        let a = r.range(0., TAU);
        let d = Vec3::new(a.cos(), r.range(-0.2, 0.6), a.sin()) * 0.17;
        m.tube(&[p + Vec3::Y * 0.1 - d, p + Vec3::Y * 0.1 + d], &[0.065], c, 6);
    });
}

const NIGHT: Look = Look {
    air: &[(Air::Works, 0.3)],
    top: (0x1B1030, 1.),
    horizon: (0x7A3E2E, 0.8),
    below: (0x3A1E18, 0.8),
    sun: Vec3::new(-0.3, 0.75, 0.45),
    disc: 0.9975,
    sun_col: (0xFFE2B0, 0.7),
    cloud: (0x4E2E3E, 0.6),
    cover: 0.3,
    stars: 0.8,
    light: (6200., 0xFFD6A6),
    fog: 0x5E3328,
    fog_sun: (0xFFB870, 0.25),
    fog_far: 700.,
    env: 3600.,
    exposure: 0.25,
    bloom: 0.2,
    land: [skin(PLANKS, 0xC08A58, 0xA06E44, 5.), skin(PLANKS, 0xC08A58, 0xA06E44, 5.), skin(PLANKS, 0x9A6A42, 0x7E5434, 5.), skin(TILES, 0xF3EDE2, 0xDCCFBE, 4.).joint(1.)],
    grow: (-50., -49., 0.4),
    way: [skin(TILES, 0xF6EEE2, 0xE6D6C2, 3.6).joint(1.), skin(METAL, 0xAEB6C2, 0x8E97A6, 3.), skin(PLANKS, 0xD0A070, 0xB48456, 3.4), skin(SAND, 0xFFF6E8, 0xF6E8D2, 5.)],
    blow: 0.9,
    gloss: (0.4, 0.),
    paint: Paint::None,
    liquid: None,
    weather: Weather { rate: 24., vel: Vec3::new(0.3, -0.3, 0.), stir: 0.9, size: 0.05, col: [1., 0.95, 0.88, 0.6], life: 3., ..CALM },
    ..LOOK
};

const WORKTOP: Look = Look {
    sun: Vec3::new(0.4, 0.8, -0.34),
    top: (0x101C4E, 1.),
    horizon: (0x4E5AA8, 0.85),
    below: (0x2A2A50, 0.8),
    cloud: (0x5A5E9E, 0.7),
    light: (7200., 0xFFE6C4),
    fog: 0x5A5488,
    fog_far: 1500.,
    env: 4600.,
    fill: (0xFFDCC0, 0.5),
    exposure: 0.3,
    land: [skin(TILES, 0xF0E4CC, 0xE0D4BC, 6.), skin(TILES, 0x8A8E88, 0x7A7E7C, 6.), skin(TILES, 0xF0E4CC, 0xE0D4BC, 6.), skin(TILES, 0xF0E4CC, 0xE0D4BC, 6.)],
    way: [skin(WAFER, 0xF6DCA4, 0xE8C484, 4.), skin(PLANKS, 0xC08850, 0xA4703E, 4.6), skin(BRICK, 0xC07A58, 0x9A5842, 4.).joint(0.6), skin(SNOW, 0xFFF4DE, 0xF4DEB8, 5.)],
    paint: Paint::None,
    ..NIGHT
};

pub const BAKERY: TrackDef = TrackDef {
    name: "Midnight Bakery",
    blurb: "Small enough to race through a loaf, and out by the mousehole",
    course: "bakery",
    look: &WORKTOP,
    tune: Tune { bpm: 134., root: 60., chords: [0., 4., 5., 7., 0., 9., 5., 7.], seed: 131, kick: &[0, 8, 11], bass: &[0, 6, 8, 14], lead: Lead::MusicBox, perc: Perc::Wood, hook: &[(0, 0), (3, 2), (4, 4), (7, 2), (8, 5), (11, 4), (16, 3), (19, 5), (20, 7), (24, 6)], comp: Comp::Pluck, beat: Drums::Train, low: Bassist::Upright, solo: Lead::Organ, swing: 0.33, busy: true, ..BASE_TUNE },
    ..BASE
};
