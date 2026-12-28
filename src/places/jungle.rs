//! Deep green: a temple that swallowed a road, and a swamp that glows.
use super::*;

pub const LOOK: Look = Look {
    packs: &["jungle"],
    top: (0x2E8CC4, 0.85),
    horizon: (0xE3EFC4, 1.),
    below: (0x4C6B3A, 0.55),
    sun: Vec3::new(-0.42, 0.66, -0.36),
    disc: 0.9991,
    sun_col: (0xFFEFB8, 1.1),
    cloud: (0xFFFDF0, 1.5),
    cover: 0.5,
    light: (11000., 0xFFF0C8),
    fog: 0xBFD6A4,
    fog_sun: (0xFFF8D3, 0.55),
    fog_far: 520.,
    env: 1150.,
    exposure: 0.12,
    bloom: 0.13,
    land: [skin(LEAVES, 0x9A7A50, 0x7C6440, 5.), skin(GRASS, 0x5FA038, 0x3C8030, 4.), skin(ROCK, 0x8D8A70, 0x6C6B56, 11.), skin(MOSS, 0xA8A488, 0x868468, 4.)],
    grow: (0.5, 1.9, 0.85),
    way: [skin(MOSS, 0xB4AE92, 0x97937A, 5.), skin(PLANKS, 0xA88460, 0x86664A, 3.4), skin(DIRT, 0x9A7A50, 0x7C6040, 5.), skin(GRASS, 0x5FA038, 0x3C8030, 4.)],
    blow: 0.75,
    paint: Paint::None,
    kerb: Kerb::Stripes(0xA09C84, 0x6F7259),
    rail: Rail::Wall(0x8F8C76, 0x7C7B64, 0x6F8F42),
    liquid: Some(Liquid { kind: Fluid::Water, deep: 0x0C3A2C, shallow: 0x3F9A6A }),
    weather: FIREFLIES,
    dust: [0.34, 0.25, 0.13],
    ..look::BASE
};

pub const TANGLEWOOD: TrackDef = TrackDef {
    name: "Tanglewood Temple",
    blurb: "Leap the broken bridge and dodge the guardians' marbles",
    shoulder: 4.,
    land: Land::Pools(1.2),
    look: &LOOK,
    place: tanglewood,
    path: Path::Points(1.25, &[
        (0., 0., 8., 8.5, true),
        (80., 0., 8., 8.5, true),
        (145., -14., 8., 8., true),
        (185., -60., 10., 8., true),
        (172., -115., 13., 8., true),
        (115., -138., 16., 8., true),
        (62., -112., 19., 8., true),
        (40., -58., 21., 8., true),
        (36., 0., 22., 8., true),
        (30., 60., 22., 8., true),
        (-12., 104., 20., 8., true),
        (-70., 112., 16., 8., true),
        (-122., 80., 12., 8., true),
        (-150., 28., 9., 8., true),
        (-128., -28., 8., 8., true),
        (-72., -20., 8., 8.5, true),
    ]),
    ramps: &[
        RampDef { at: 0.66, lat: 0., half: FULL, len: 10., h: 2.2 },
        RampDef { at: 0.205, lat: -0.4, half: 3.2, len: 9., h: 1.8 },
    ],
    pads: &[(0.055, 0.), (0.18, -0.4), (0.42, 0.), (0.64, 0.), (0.88, 0.35)],
    boxes: &[0.11, 0.32, 0.56, 0.8],
    blocks: &[(0.15, 0.), (0.37, 0.), (0.75, 0.)],
    movers: &[(0.26, 0.8, 1.0), (0.28, 0.8, 1.3), (0.845, 0.8, 1.1)],
    gaps: &[(0.6675, 13.)],
    bridges: &[(0.425, 0.545, 14.), (0.65, 0.7, 16.)],
    arches: &[0.08, 0.35, 0.6, 0.82],
    tide: (3., 3.),
    ..BASE
};

fn tanglewood(x: &mut Ctx) {
    let t = x.t;
    x.landmarks(&["pyramid", "pyramid", "pyramid"], true, 1.5);
    x.landmarks(&["pyramid"], false, 1.9);
    x.arches("arch", 1.);
    for a in t.def().arches {
        // An avenue of columns and torches leads up to each arch
        for k in 0..5 {
            for side in [-1f32, 1.] {
                let s = a * t.len - 10. - 8. * k as f32;
                let f = t.frame(s);
                if f.bridge > 0. {
                    continue;
                }
                let p = t.point(s, side * (f.hw + t.shoulder + 1.7)) - Vec3::Y * 0.5;
                let broken = x.rng.f() < 0.3;
                x.place(if k % 2 == 1 { "torch" } else if broken { "pillar1" } else { "pillar0" }, at(p).with_rotation(x.facing(p)));
            }
        }
    }
    for k in 0..7 {
        x.prop("guardian", 0.05 + 0.137 * k as f32, if k % 2 == 0 { -1. } else { 1. }, 2.5, 1.1, 0.);
    }
    undergrowth(x);
}

fn undergrowth(x: &mut Ctx) {
    x.wild(&["jungletree0", "jungletree1"], 260, (5., 95.), (0.8, 1.7));
    x.wild(&["fern0", "fern1"], 300, (1.7, 26.), (0.8, 1.9));
    x.wild(&["banana"], 120, (2.6, 40.), (0.9, 1.7));
    x.wild(&["rock0", "rock1", "rock2"], 90, (1.8, 60.), (0.5, 2.6));
    let level = x.level();
    for p in x.spots(70, 6., 60., |p| p.y < level - 0.3) {
        let p = p.with_y(level + 0.02);
        x.moving("lotus", at(p), Motion::Bob { base: p, amp: 0.03, rate: 0.8, spin: 0.06 });
    }
    x.grass(330, 13., 0.55, (0x2C5E20, 0x9CCB4E), &[0xFF7A3D, 0xF24FA0, 0xFFE14A]);
}
