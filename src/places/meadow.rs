//! Farm country: mills, barns and animals, in summer and at harvest time.
use super::*;

pub const LOOK: Look = Look {
    packs: &["coast", "meadow"],
    air: &[(Air::Birds, 0.6)],
    land: [skin(DIRT, 0xA87E4E, 0x8E6A40, 5.), skin(GRASS, 0x86C948, 0x55A83E, 4.), skin(ROCK, 0xC9BBA0, 0xA09884, 11.), skin(STONE, 0xB8AE9C, 0x9A948A, 4.).joint(1.)],
    grow: (-50., -49., 0.95),
    way: [skin(ASPHALT, 0x74736F, 0x65645F, 3.), skin(PLANKS, 0xB98A58, 0x9A7048, 3.4), skin(DIRT, 0xB88C5A, 0x9E754A, 5.), skin(DIRT, 0xA87E4E, 0x8E6A40, 5.)],
    rail: Rail::Boards(0xFBF7EE, 0xFBF7EE, 0xEDE6D8, 0xFBF7EE),
    kerb: Kerb::Stripes(0x3FA052, 0xF7F4EC),
    cover: 0.5,
    roll: Roll::Roam,
    ..look::BASE
};

pub const WINDMILL: TrackDef = TrackDef {
    name: "Windmill Meadows",
    blurb: "Wide, sunny lanes, a covered bridge, and cows with right of way",
    widths: &[(2.1, 2.9, 8.5), (4., 6.4, 11.), (9.5, 11.5, 10.8)],
    path: Path::Corners(1.1, &[
        (122., 0., 78., 6.),
        (262., 92., 41., 8.),
        (167., 228., 57., 14.),
        (13., 153., 38., 21.),
        (-141., 270., 52., 10.),
        (-243., 142., 60., 7.),
        (-152., 0., 72., 6.),
    ]),
    land: Land::Hills(15., 58.),
    look: &LOOK,
    place: windmill,
    tune: Tune { bpm: 138., root: 62., chords: [0., 5., 7., 0., 9., 5., 7., 7.], seed: 101, kick: &[0, 8], bass: &[0, 4, 8, 12], lead: Lead::Flute, perc: Perc::Wood, mode: PENTA, hook: &[(0, 2), (2, 3), (4, 5), (8, 4), (12, 3), (16, 5), (18, 6), (20, 7), (24, 5)], comp: Comp::Strum, beat: Drums::Pop, low: Bassist::Upright, solo: Lead::Twang, swing: 0.25, busy: true, ..BASE_TUNE },
    width: 9.5,
    ramps: &[kicker(6.5, 0.45), kicker(10.55, -0.45)],
    blocks: &[(8.5, 0.)],
    mover_model: ("cow", 0.78),
    movers: &[(4.35, 0.75, 0.5), (4.65, 0.75, 0.6), (12.6, 0.7, 0.7), (14.15, 0.75, 0.6), (14.4, 0.75, 0.5)],
    bridges: &[(2.2, 2.85, 9.)],
    arches: &[0.6, 7.5],
    surf: &[(2.15, 2.9, 1), (9.5, 11.5, 2)],
    shortcut: Some((651., Route::Cache, Entry::Needle, "sunflower")),
    boxes: &[(99., Lineup::Split), (258., Lineup::Left), (506., Lineup::Right), (875., Lineup::Sweep), (1075., Lineup::Left)],
    pads: &[(99., 0.), (258., 0.48), (546., -0.47), (813., 0.55), (1075., 0.48), (1208., -0.55)],
    ..BASE
};

fn windmill(x: &mut Ctx) {
    sails(x, 0.72, 4, [0xED493D, 0xFFD548, 0x1EBE98]);
    farm_signs(x);
    x.tunnel(&["bridge"], (2.28, 2.78), 10., 1., None);
    mills(x, true, 2, 1.5);
    mills(x, false, 5, 1.7);
    x.prop("barn", 0.35, 1., 8., 1.2, 0.);
    x.town(&["cottage", "cottage"], (13.2, 0.8), 1, 9., 1.15);
    farm(x);
    x.wild(&["sunflower"], 260, (2., 14.), (0.8, 1.25));
    x.wild(&["appletree", "tree"], 170, (7., 90.), (0.9, 1.6));
    x.wild(&["bush"], 140, (1.6, 40.), (0.7, 1.4));
    x.wild(&["rock0", "rock1"], 50, (2., 60.), (0.4, 1.6));
    x.balloons(9);
    x.grass(480, 16., 0.46, (0x3F8A2C, 0xB4E05C), &[0xFFFFFF, 0xFFD23F, 0xFF6F91, 0xB98CFF]);
}

/// Windmills with their sails going round, in the widest open ground.
fn mills(x: &mut Ctx, inside: bool, n: usize, size: f32) {
    for k in 0..n {
        let Some(&(p, r)) = x.clearings(1, inside).first() else { return };
        let k_ = (r / 6.).min(size);
        let q = x.facing(p);
        x.keep.push((p, 8.5 * k_));
        x.turning("mill", at(p - Vec3::Y * 0.3).with_rotation(q).with_scale(Vec3::splat(k_)), Vec3::new(0., 11., -3.1), 0.5 + 0.13 * k as f32);
    }
}

fn farm(x: &mut Ctx) {
    for (k, name) in ["hay", "well", "hay", "scarecrow", "barn", "hay", "scarecrow", "hay", "cottage", "scarecrow", "barn", "hay"].into_iter().enumerate() {
        let side = if k % 2 == 0 { 1. } else { -1. };
        x.prop(name, x.t.to_at((k as f32 + 0.5) / 12.), side, 4., 1.1, 0.);
    }
    let spots = x.spots(56, 5., 50., |_| true);
    for (k, p) in spots.into_iter().enumerate() {
        if x.free(p, 1.5) && x.fits(p, 1.5, 3.) {
            let q = turned(x.rng.range(0., TAU));
            x.keep.push((p, 1.6));
            // Chewing, now and then looking about
            x.moving(if k % 3 == 0 { "cow" } else { "sheep" }, at(p - Vec3::Y * 0.05), Motion::Swing { rest: q, axis: Vec3::Y, reach: 0.35, rate: 0.35, phase: k as f32 });
        }
    }
}

const AUTUMN: Look = Look {
    top: (0x2A6CC8, 0.95),
    horizon: (0xCFE2F0, 1.),
    sun: Vec3::new(-0.75, 0.32, 0.35),
    disc: 0.9988,
    sun_col: (0xFFD08A, 1.25),
    cloud: (0xFFF2E6, 1.6),
    light: (10800., 0xFFE0B8),
    fog: 0xCADAE4,
    fog_sun: (0xFFDFA6, 0.55),
    fog_far: 800.,
    saturation: 1.08,
    land: [skin(DIRT, 0x9A6E42, 0x7E5836, 5.), skin(GRASS, 0xC8B04A, 0x8E9A3A, 4.), skin(ROCK, 0xB8A68C, 0x90846E, 11.), skin(STONE, 0xB8AE9C, 0x9A948A, 4.).joint(1.)],
    way: [skin(DIRT, 0x9A7C5E, 0x7E6650, 5.), skin(PLANKS, 0xA87848, 0x8A6040, 3.4), skin(ASPHALT, 0x74706A, 0x65605A, 3.), skin(LEAVES, 0xD9A050, 0xB06A34, 4.)],
    paint: Paint::None,
    kerb: Kerb::Stripes(0xC8642E, 0xF3E2C0),
    rail: Rail::Rope(0x8A5A36, 0xE0C48A),
    weather: Weather { rate: 34., vel: Vec3::new(1.4, -0.9, 0.4), stir: 1.6, size: 0.09, col: [0.9, 0.42, 0.1, 0.95], life: 3.4, ..CALM },
    ..LOOK
};

pub const HARVEST: TrackDef = TrackDef {
    name: "Harvest Hollow",
    blurb: "Runaway tractors, muddy fields, and a leap over the mill stream",
    widths: &[(2., 3.5, 7.6), (6., 8.4, 10.), (12.35, 14., 10.5)],
    path: Path::Corners(1.04, &[
        (183., 0., 47., 7.),
        (153., 109., 34., 8.),
        (8., 123., 29., 12.),
        (60., 223., 30., 19.),
        (207., 202., 33., 25.),
        (126., 320., 51., 23.),
        (-35., 332., 51., 16.),
        (-65., 166., 30., 9.),
        (-183., 215., 33., 8.),
        (-228., 99., 51., 7.),
        (-161., 0., 44., 7.),
    ]),
    land: Land::Hills(13., 46.),
    look: &AUTUMN,
    place: harvest,
    tune: Tune { bpm: 128., root: 57., chords: [0., 5., 0., 7., 9., 5., 7., 0.], seed: 113, kick: &[0, 6, 8], bass: &[0, 3, 8, 11], lead: Lead::Twang, perc: Perc::Hands, mode: MIXO, hook: &[(0, 4), (3, 4), (4, 5), (8, 4), (11, 2), (12, 0), (16, 3), (19, 3), (20, 4), (24, 2)], comp: Comp::Skank, beat: Drums::Train, low: Bassist::Upright, solo: Lead::Organ, swing: 0.33, busy: true, ..BASE_TUNE },
    width: 8.5,
    ramps: &[kicker(18.5, -0.4), kicker(22.2, -0.4)],
    blocks: &[(4.5, 0.), (16.5, 0.1)],
    movers: &[(10.4, 0.8, 0.8), (12.58, 0.8, 0.9), (12.84, 0.8, 1.1), (22.55, 0.8, 1.)],
    zones: &[zone(8.15, 8.85, (-0.2, 1.), Does::Bog(0.62)), zone(14.2, 14.85, (-1., 0.15), Does::Bog(0.62))],
    gaps: &[(12.05, 11.)],
    bridges: &[(11.9, 12.32, 8.), (18.1, 18.42, 7.)],
    arches: &[0.6, 6.5, 13.6],
    surf: &[(2., 3.5, 1), (17.5, 19.5, 2)],
    shortcut: Some((470., Route::Vault, Entry::Soft, "hay")),
    boxes: &[(159., Lineup::Left), (280., Lineup::Split), (611., Lineup::Sweep), (887., Lineup::Right), (1147., Lineup::Split), (1369., Lineup::Left)],
    pads: &[(159., 0.54), (405., -0.47), (719., 0.), (887., -0.49), (1051., 0.46), (1369., 0.48)],
    ..BASE
};

fn harvest(x: &mut Ctx) {
    x.strings((2.05, 3.42), 16., &[0xFFAB30, 0xFFE896, 0xE46435], 2.1);
    farm_signs(x);
    x.tunnel(&["bridge"], (18.1, 18.42), 10., 1., None);
    mills(x, true, 1, 1.5);
    mills(x, false, 3, 1.7);
    x.row(&["barn"], (20., 22.4), 60., 1., 8., 1.1);
    farm(x);
    // Tall crops wall in the lanes
    x.row(&["sunflower"], (2.2, 8.), 2.6, 0., 0.9, 1.25);
    x.row(&["sunflower"], (13.6, 16.), 2.6, 0., 0.9, 1.25);
    x.row(&["hay"], (0.1, 22.9), 46., 0., 2.5, 1.);
    x.wild(&["appletree"], 160, (6., 90.), (0.9, 1.5));
    x.wild(&["rock0", "rock1"], 60, (2., 60.), (0.4, 1.6));
    x.balloons(4);
    x.grass(420, 15., 0.62, (0x9A6A28, 0xF0C860), &[0xD8481E, 0xF7A928]);
}

fn farm_signs(x: &mut Ctx) {
    // The decorated face of the wooden board is on its local -Z side.
    for &a in x.t.def().arches {
        let f = x.t.frame(x.s(a));
        let w = (f.hw + x.t.shoulder + 0.7) / 13.;
        x.place("arch", at(f.pos).with_rotation(turned(yaw_of(-f.tan))).with_scale(Vec3::new(w, 1., w.max(1.))));
        for side in [-1., 1.] {
            x.keep.push((f.pos + f.right * side * 14. * w, 3.));
        }
    }
}
