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
    kerb: Kerb::Stripes(0xFF5FA0, 0xFFF9F4),
    rail: Rail::Pipes(0xE8283A, 0xFFF9F4, 0xFFF1D8),
    deck: 0x7A4630,
    liquid: Some(Liquid { kind: Fluid::Goo, deep: 0xD8468E, shallow: 0xFF9CCB }),
    dust: [0.95, 0.75, 0.82],
    ..look::BASE
};

pub const SUGAR: TrackDef = TrackDef {
    name: "Sugar Rush Valley",
    blurb: "Bounce on the jellies and glide over a river of syrup",
    widths: &[(2., 4., 10.6), (6., 8., 8.), (11.3, 13., 10.8)],
    path: Path::Corners(1.075, &[
        (175., 0., 61., 7.),
        (247., 96., 47., 14.),
        (87., 158., 35., 24.),
        (148., 278., 40., 35.),
        (-5., 341., 51., 35.),
        (-96., 174., 46., 16.),
        (-216., 216., 42., 12.),
        (-255., 124., 42., 8.),
        (-144., 0., 61., 7.),
    ]),
    land: Land::Hills(20., 60.),
    look: &LOOK,
    place: sugar,
    tune: Tune { bpm: 152., root: 65., chords: [0., 9., 5., 7., 0., 9., 2., 7.], seed: 127, kick: FOUR, bass: OFFBEAT, busy: true, lead: Lead::Chip, perc: Perc::Shaker, hook: &[(0, 7), (2, 4), (4, 7), (6, 9), (8, 8), (12, 6), (16, 7), (18, 5), (20, 4), (22, 5), (24, 6)], comp: Comp::Stab, beat: Drums::Clap, low: Bassist::Slap, solo: Lead::MusicBox, ..BASE_TUNE },
    width: 9.,
    ramps: &[kicker(6.5, 0.4)],
    blocks: &[(4.6, 0.)],
    movers: &[(2.4, 0.8, 1.), (2.7, 0.8, 1.3), (12.5, 0.8, 1.1), (16.5, 0.8, 1.2)],
    machines: &[machine(13.92, -0.45, Act::Spring, 1., 0.), machine(14.5, 0.45, Act::Spring, 1., 0.), machine(15.17, -0.45, Act::Spring, 1., 0.), machine(0.45, 0.5, Act::Stomp(3.), 4., 0.), machine(0.45, -0.5, Act::Stomp(3.), 4., 0.5)],
    glides: &[(9.71, 11.16)],
    hoops: &[(10.126, 0.6, 0.4), (10.378, 0.3, 2.0), (10.681, -0.4, 2.0), (10.933, -0.7, 0.4)],
    arches: &[1.5, 5.5, 13.5, 16.5],
    surf: &[(5.8, 9.5, 1), (17.5, 0.95, 2)],
    paved: &[(17.4, 0.9)],
    tide: (3.2, 3.2),
    shortcut: Some((558., Route::Vault, Entry::Soft, "lolly1")),
    boxes: &[(124., Lineup::Right), (302., Lineup::Split), (435., Lineup::Left), (808., Lineup::Right), (1014., Lineup::Sweep), (1290., Lineup::Split)],
    pads: &[(124., -0.46), (302., 0.), (664., 0.48), (701., 0.26), (924., -0.41), (1202., 0.54)],
    zones: &[zone(18.2, 18.55, (-1., -0.35), Does::Bog(0.6)), zone(18.2, 18.55, (0.35, 1.), Does::Bog(0.6))],
    halls: &[Hall { from: 240., to: 352., shape: Room::Vault, skin: Lining::Layers, hull: Hull::Cake, high: 13., grow: [6., 5.], dim: 0.5, cols: [0xE8A860, 0xFF6FA8, 0xFF9CC4], light: [1., 0.75, 0.6], trims: &[Trim::Drips(0xFF5C9E), Trim::Model("cane", false, 0.9), Trim::Model("cupcake0", false, 0.6)] }],
    ..BASE
};

fn sugar(x: &mut Ctx) {
    patisserie(x);
    sails(x, 2.4, 5, [0xFF4697, 0x53D9DB, 0xFFC641]);
    x.arches("arch", 0.92);
    x.landmarks(&["cake", "cupcake0", "cone"], true, 2.2);
    x.landmarks(&["cake", "cone", "cupcake1", "cupcake0"], false, 2.6);
    x.town(&["ginger"], (17.2, 0.9), 2, 8., 1.25);
    x.street("cane", (17., 1.), 17., None);
    x.strings((17.3, 0.8), 34., &[0xFF5FA0, 0xFFFFFF, 0x3FC8F0, 0xFFD23F], 0.);
    x.row(&["lolly0", "lolly1", "lolly2"], (2., 17.), 15., 0., 1.4, 1.);
    sweets(x);
}

/// Inside the cake: a chocolate fountain, a row of ovens, and birthday candles stuck in the layers.
fn patisserie(x: &mut Ctx) {
    let sh = Shell::new(x.t, 0);
    let mid = (sh.h.from + sh.h.to) / 2.;
    let far = if sh.aside(mid, 1.) > sh.aside(mid, -1.) { 1. } else { -1. };
    let choc = hex(0x4A2010);
    let (mut m, mut g) = (Mb::new(), Mb::new());
    for d in [-26., 26.] {
        // Tier over tier, each with a curtain running off it
        let s = mid + d;
        let r = (sh.aside(s, far) * 0.42).min(3.);
        let c = sh.by(s, far, sh.aside(s, far) * 0.5, 0.);
        m.cyl(c, c + Vec3::Y * 0.7, r, hex(0xFFE3F0), 28);
        m.cyl(c + Vec3::Y * 0.5, c + Vec3::Y * 0.78, r * 0.9, choc, 28);
        m.cyl(c, c + Vec3::Y * 6.6, 0.3, hex(0xFFE3F0), 12);
        for (k, y) in [(0.8, 2.4), (0.55, 4.2), (0.3, 5.8)] {
            m.sq(c + Vec3::Y * y, Vec3::new(r * k, 0.34, r * k), (0.8, 1.), Quat::IDENTITY, choc, 28);
            let pts: Vec<Vec3> = [0., 0.2, 0.7, 1.].iter().map(|v| c + Vec3::Y * (y - v * 1.6)).collect();
            m.tube(&pts, &[r * k * 0.9, r * k, r * k * 1.02, r * k * 0.98], shade(choc, 1.25), 28);
        }
        m.sq(c + Vec3::Y * 6.7, Vec3::splat(0.55), (1., 1.), Quat::IDENTITY, hex(0xE8203C), 16);
    }
    for (k, s) in sh.along(9.).into_iter().enumerate() {
        for side in [-1., 1.] {
            // Candles leaning in from the wall
            let (y, c) = (sh.tall(s) * 0.44, [hex(0x53D9DB), hex(0xFFC641), hex(0xFF6FB4)][k % 3]);
            let root = sh.p(s, side * 0.97, y);
            let tip = root - x.t.frame(s).right * side * 1.3 + Vec3::Y * 1.8;
            m.tube(&[root, tip], &[0.2], c, 12);
            for v in [0.2, 0.5, 0.8] {
                m.sq(root.lerp(tip, v), Vec3::new(0.24, 0.1, 0.24), (1., 1.), Quat::IDENTITY, hex(0xFFFFFF), 12);
            }
            g.sq(tip + Vec3::Y * 0.4, Vec3::new(0.17, 0.42, 0.17), (1., 1.), Quat::IDENTITY, [5., 2.8, 0.7, 1.], 10);
        }
        // Hundreds and thousands on the ceiling
        for n in 0..14 {
            let r = |i: i32| hash2(k as i32 * 17 + n, i);
            let (a, y) = sh.inner(s, 0.3 + 0.4 * r(1));
            let p = sh.p(s + 9. * (r(2) - 0.5), a * 0.96, y - 0.3);
            let d = Vec3::new(r(3) - 0.5, 0., r(4) - 0.5).normalize_or(Vec3::X) * 0.45;
            m.cyl(p - d, p + d, 0.13, [hex(0xFF4697), hex(0x53D9DB), hex(0xFFC641), hex(0x8AE05A)][n as usize % 4], 8);
        }
    }
    x.solid(m, 0.22, 0.);
    x.glow(g);
    for s in [mid - 10., mid + 10.] {
        sh.stand(x, "oven", s, far, 0.72);
    }
    for (k, s) in sh.along(15.).into_iter().enumerate() {
        sh.stand(x, ["mug", "gumdrops", "cookies"][k % 3], s, -far, [0.8, 1.3, 1.5][k % 3]);
    }
}

fn sweets(x: &mut Ctx) {
    x.wild(&["flosstree"], 190, (5., 90.), (0.9, 1.7));
    x.wild(&["lolly0", "lolly1", "lolly2"], 130, (4., 70.), (0.8, 2.));
    x.wild(&["gumdrops", "cookies"], 130, (2., 60.), (0.6, 2.));
    x.wild(&["cupcake0", "cupcake1", "cone"], 60, (8., 80.), (0.8, 1.8));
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
    kerb: Kerb::Stripes(0xD8362E, 0xFFF9F4),
    rail: Rail::Pipes(0xFFF9F4, 0xE8283A, 0xC9A06A),
    liquid: None,
    weather: Weather { rate: 24., vel: Vec3::new(0.3, -0.3, 0.), stir: 0.9, size: 0.05, col: [1., 0.95, 0.88, 0.6], life: 3., ..CALM },
    ..LOOK
};

pub const BAKERY: TrackDef = TrackDef {
    name: "Midnight Bakery",
    blurb: "Ride the oven belts, and mind the rolling pins",
    widths: &[(3., 5., 10.5), (9.8, 11., 7.8), (14.9, 15.9, 10.7)],
    path: Path::Corners(1.02, &[
        (183., 0., 29., 5.),
        (183., 111., 28., 5.),
        (70., 111., 24., 6.),
        (70., 196., 23., 11.),
        (206., 196., 26., 17.),
        (206., 286., 29., 18.),
        (-28., 286., 38., 14.),
        (-86., 183., 39., 10.),
        (-221., 183., 29., 6.),
        (-221., 104., 27., 5.),
        (-126., 104., 22., 5.),
        (-126., 0., 28., 5.),
    ]),
    land: Land::Flat,
    look: &NIGHT,
    place: bakery,
    tune: Tune { bpm: 134., root: 60., chords: [0., 4., 5., 7., 0., 9., 5., 7.], seed: 131, kick: &[0, 8, 11], bass: &[0, 6, 8, 14], lead: Lead::MusicBox, perc: Perc::Wood, hook: &[(0, 0), (3, 2), (4, 4), (7, 2), (8, 5), (11, 4), (16, 3), (19, 5), (20, 7), (24, 6)], comp: Comp::Pluck, beat: Drums::Train, low: Bassist::Upright, solo: Lead::Organ, swing: 0.33, busy: true, ..BASE_TUNE },
    width: 9.,
    shoulder: 3.5,
    ramps: &[kicker(23.4, 0.4)],
    blocks: &[(8.4, -0.1), (24.62, 0.)],
    movers: &[(4.5, 0.75, 1.1), (22.5, 0.75, 1.2)],
    machines: &[machine(12.32, 0., Act::Cross, 7., 0.), machine(12.68, 0., Act::Cross, 7., 0.45), machine(6.5, 0., Act::Vent, 4., 0.), machine(16.45, 0.45, Act::Flame, 3.6, 0.), machine(16.6, -0.45, Act::Flame, 3.6, 0.5)],
    zones: &[zone(10.1, 10.9, (0., 1.), Does::Belt(9.)), zone(10.1, 10.9, (-1., 0.), Does::Belt(-6.)), zone(16.1, 16.9, (-1., 1.), Does::Belt(6.))],
    glides: &[(13.76, 15.27)],
    hoops: &[(14.329, 0.61, 0.0), (14.750, -0.55, 1.7)],
    arches: &[3.5, 9.5, 19.5],
    surf: &[(9.8, 11., 1), (15.9, 17., 1), (19.5, 21.5, 2)],
    paved: &[(0., 1.)],
    shortcut: Some((1266., Route::Dash, Entry::Needle, "cupcake1")),
    boxes: &[(169., Lineup::Left), (265., Lineup::Right), (437., Lineup::Split), (613., Lineup::Sweep), (848., Lineup::Right), (951., Lineup::Left), (1444., Lineup::Right)],
    pads: &[(169., 0.55), (352., -0.55), (561., 0.49), (848., -0.48), (1108., 0.5), (1444., -0.5)],
    ..BASE
};

fn bakery(x: &mut Ctx) {
    x.strings((5.2, 6.9), 16., &[0xFF84BA, 0xFFD768, 0x62E7DF], 3.);
    x.arches("arch", 0.92);
    x.landmarks(&["cake", "mug", "oven"], true, 2.2);
    x.landmarks(&["oven", "mug", "cake", "oven", "mug"], false, 3.4);
    x.row(&["oven", "cookies", "mug", "cupcake0", "cookies", "cupcake1"], (0.1, 23.9), 27., 0., 4., 1.25);
    x.street("cane", (0., 24.), 30., Some(([1., 0.62, 0.3], 2_200_000.)));
    x.skyline(&["oven", "mug", "oven", "cookies"], 18, (70., 150.), (4., 7.), 0.);
    x.wild(&["gumdrops", "cookies", "lolly0", "lolly1"], 150, (5., 70.), (0.8, 2.));
}
