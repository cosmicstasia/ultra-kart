//! Title screen, HUD, pause menu and results. Laid out for 1280x800 and scaled from there.
use crate::{audio::*, items::Item, kart::*, materials::texture, race::*, racers::*, track::*, util::*};
use bevy::prelude::*;

#[derive(Resource)]
pub struct UiArt {
    font: Handle<Font>,
    icons: Vec<Handle<Image>>,
}

#[derive(Component)]
pub struct ScreenRoot;
#[derive(Component, Clone, Copy, PartialEq)]
pub enum Txt {
    Pos,
    Suffix,
    Lap,
    Time,
    Speed,
    Center,
    Sub,
    ItemName,
    RowVal(usize),
    Blurb,
    PauseRow(usize),
    ItemN,
}
#[derive(Component)]
pub struct Row(usize);
#[derive(Component)]
pub struct Stat(usize);
#[derive(Component)]
pub struct ItemIcon;
#[derive(Component)]
pub struct ItemFrame;
#[derive(Component)]
pub struct Blip(usize);
#[derive(Component)]
pub struct PauseRoot;
#[derive(Component)]
pub struct MapBox;

#[derive(Resource, Default)]
pub struct MenuSel {
    row: usize,
    pause: usize,
}

const INK: Color = Color::srgb(0.055, 0.065, 0.12);
const PANEL: Color = Color::srgba(0.055, 0.065, 0.12, 0.84);
const HOT: Color = Color::srgb(1., 0.76, 0.1);
const SOFT: Color = Color::srgb(0.72, 0.78, 0.9);
const ROWS: [&str; 7] = ["RACER", "TRACK", "RIVALS", "LAPS", "GRAPHICS", "MUSIC", "START RACE"];
const MAP: f32 = 170.;

pub fn setup(mut c: Commands, mut fonts: ResMut<Assets<Font>>, mut im: ResMut<Assets<Image>>) {
    let font = fonts.add(Font::from_bytes(include_bytes!("fonts/LilitaOne-Regular.ttf").to_vec()));
    let icons = Item::ALL.iter().map(|i| im.add(icon(*i))).collect();
    c.insert_resource(UiArt { font, icons });
    c.init_resource::<MenuSel>();
}

pub fn scale(mut s: ResMut<UiScale>, cam: Query<&Camera>) {
    if let Some(v) = cam.iter().next().and_then(|c| c.physical_target_size()) {
        let k = (v.x as f32 / 1280.).min(v.y as f32 / 800.).max(0.3);
        // UiScale multiplies the window's own scale factor, so undo that part
        let f = cam.iter().next().and_then(|c| c.target_scaling_factor()).unwrap_or(1.);
        if (s.0 - k / f).abs() > 0.001 {
            s.0 = k / f;
        }
    }
}

/// Item icons, painted from distance fields.
fn icon(it: Item) -> Image {
    const N: usize = 128;
    let seg = |p: Vec2, a: Vec2, b: Vec2| {
        let h = ((p - a).dot(b - a) / (b - a).length_squared()).clamp(0., 1.);
        p.distance(a + (b - a) * h)
    };
    texture(N, N, true, |x, y| {
        let p = Vec2::new(x as f32 + 0.5, y as f32 + 0.5) / N as f32 * 2. - 1.;
        let mut o = [0f32; 4];
        let mut put = |d: f32, c: u32, shade: f32| {
            let a = smooth(0.016, -0.016, d);
            let c = Color::srgb_u8((c >> 16) as u8, (c >> 8) as u8, c as u8).to_srgba();
            for (k, v) in [c.red, c.green, c.blue].into_iter().enumerate() {
                o[k] = o[k] * (1. - a) + (v * shade).min(1.) * a;
            }
            o[3] = o[3].max(a);
        };
        let lit = 1.12 - 0.3 * (p.y + 0.5);
        let bolt = |p: Vec2| {
            let a = seg(p, Vec2::new(0.14, -0.5), Vec2::new(-0.18, 0.04));
            let b = seg(p, Vec2::new(-0.18, 0.04), Vec2::new(0.18, -0.04));
            let c = seg(p, Vec2::new(0.18, -0.04), Vec2::new(-0.14, 0.5));
            a.min(b).min(c)
        };
        match it {
            Item::Turbo | Item::TripleTurbo => {
                let list: &[(f32, f32, f32)] =
                    if it == Item::Turbo { &[(0., 0., 1.)] } else { &[(-0.42, 0.24, 0.62), (0.42, 0.24, 0.62), (0., -0.24, 0.72)] };
                for &(cx, cy, k) in list {
                    let q = (p - Vec2::new(cx, cy)) / k;
                    // Battery-like cell with a bolt
                    let r = (q.abs() - Vec2::new(0.3, 0.5)).max(Vec2::ZERO).length() - 0.16;
                    put((r - 0.08) * k, 0x12141F, 1.);
                    put((seg(q, Vec2::new(-0.14, -0.72), Vec2::new(0.14, -0.72)) - 0.07) * k, 0xDDE3EE, 1.);
                    put(r * k, 0xFF7A1A, lit);
                    put((bolt(q) - 0.10) * k, 0xFFF2B0, 1.);
                }
            }
            Item::Disc => {
                put(p.length() - 0.84, 0x12141F, 1.);
                put(p.length() - 0.76, 0x19B5E8, lit);
                put(p.length() - 0.52, 0x0B3B5C, 1.);
                put(p.length() - 0.42, 0xBDF3FF, lit);
                put(bolt(p * 1.5) / 1.5 - 0.06, 0x0B3B5C, 1.);
            }
            Item::Seeker => {
                let q = Vec2::new(p.x * 0.78 - p.y * 0.62, p.x * 0.62 + p.y * 0.78);
                let body = seg(q, Vec2::new(0., -0.38), Vec2::new(0., 0.36)) - 0.24;
                let fins = seg(q, Vec2::new(-0.44, 0.52), Vec2::new(0.44, 0.52)) - 0.14;
                put(body.min(fins) - 0.08, 0x12141F, 1.);
                put(fins, 0xFFC7E6, lit);
                put(body, 0xF0308F, lit);
                put(q.distance(Vec2::new(0., -0.3)) - 0.13, 0xFFFFFF, 1.);
                put(q.distance(Vec2::new(0., -0.3)) - 0.07, 0x12141F, 1.);
            }
            Item::Goo => {
                let a = p.y.atan2(p.x);
                let r = p.length() - 0.62 - 0.1 * (a * 5. + 0.6).sin() - 0.05 * (a * 3.).cos();
                put(r - 0.07, 0x12141F, 1.);
                put(r, 0x62D936, lit);
                put(p.distance(Vec2::new(-0.2, -0.24)) - 0.15, 0xC9FF9C, 1.);
                put(p.distance(Vec2::new(0.26, 0.1)) - 0.1, 0xA2F06C, 1.);
                put(p.distance(Vec2::new(-0.1, 0.32)) - 0.08, 0xA2F06C, 1.);
            }
            Item::Shield => {
                put(p.length() - 0.84, 0x12141F, 1.);
                put(p.length() - 0.76, 0x9BE8FF, lit);
                put(p.length() - 0.62, 0x3A9FE0, 1.25 - 0.4 * (p.y + 0.5));
                let g = seg(p, Vec2::new(-0.36, -0.2), Vec2::new(-0.14, -0.42)) - 0.08;
                put(g, 0xFFFFFF, 1.);
            }
            Item::Pulse => {
                put(p.length() - 0.84, 0x12141F, 1.);
                for (r, c) in [(0.76, 0x5A2BD6), (0.58, 0x8E5CFF), (0.40, 0x5A2BD6), (0.24, 0xE7D9FF)] {
                    let a = p.y.atan2(p.x);
                    put(p.length() - r - 0.03 * (a * 8.).sin(), c, lit);
                }
            }
            Item::Overdrive => {
                let a = p.y.atan2(p.x);
                let r = p.length() - 0.62 - 0.14 * (a * 10.).cos();
                put(r - 0.08, 0x12141F, 1.);
                let c = Color::hsl(a.to_degrees() + 180., 0.95, 0.56).to_srgba();
                let c = ((c.red * 255.) as u32) << 16 | ((c.green * 255.) as u32) << 8 | (c.blue * 255.) as u32;
                put(r, c, 1.);
                put(p.length() - 0.42, 0x12141F, 1.);
                put(bolt(p * 1.35) / 1.35 - 0.08, 0xFFE45C, 1.);
            }
        }
        // Colours were mixed in sRGB; the helper stores them as given
        o
    })
}

fn txt(a: &UiArt, s: impl Into<String>, size: f32, col: Color) -> impl Bundle {
    (
        Text::new(s),
        TextFont { font: a.font.clone().into(), font_size: FontSize::Px(size), ..default() },
        TextColor(col),
        TextShadow { offset: Vec2::new(size * 0.03 + 1., size * 0.045 + 1.), color: Color::srgba(0.02, 0.02, 0.06, 0.75) },
    )
}
fn abs() -> Node {
    Node { position_type: PositionType::Absolute, ..default() }
}

pub fn clear(mut c: Commands, q: Query<Entity, With<ScreenRoot>>) {
    for e in &q {
        c.entity(e).despawn();
    }
}

fn root() -> impl Bundle {
    (ScreenRoot, Node { width: percent(100), height: percent(100), ..abs() })
}

pub fn menu(mut c: Commands, a: Res<UiArt>, mut sel: ResMut<MenuSel>) {
    sel.row = 6;
    c.spawn(root()).with_children(|p| {
        // Backing wash so text reads over any scenery
        p.spawn((
            Node { width: px(640), height: percent(100), ..abs() },
            BackgroundGradient::from(LinearGradient::to_right(vec![
                ColorStop::new(Color::srgba(0.04, 0.05, 0.11, 0.93), percent(0)),
                ColorStop::new(Color::srgba(0.04, 0.05, 0.11, 0.80), percent(62)),
                ColorStop::new(Color::srgba(0.04, 0.05, 0.11, 0.0), percent(100)),
            ])),
        ));
        p.spawn(Node { flex_direction: FlexDirection::Column, left: px(56), top: px(34), width: px(480), ..abs() }).with_children(|p| {
            p.spawn((txt(&a, "ULTRA", 104., Color::WHITE), Node { margin: UiRect::bottom(px(-34)), ..default() }));
            p.spawn((txt(&a, "KART", 104., HOT), Node { margin: UiRect::new(px(86), px(0), px(0), px(12)), ..default() }));
            for (i, name) in ROWS.iter().enumerate() {
                let start = i == 6;
                p.spawn((
                    Row(i),
                    Node {
                        height: px(if start { 66. } else { 50. }),
                        margin: UiRect::bottom(px(if i == 5 { 14. } else { 6. })),
                        padding: UiRect::horizontal(px(18)),
                        align_items: AlignItems::Center,
                        justify_content: if start { JustifyContent::Center } else { JustifyContent::SpaceBetween },
                        border_radius: BorderRadius::all(px(12)),
                        ..default()
                    },
                    BackgroundColor(Color::NONE),
                ))
                .with_children(|p| {
                    p.spawn(txt(&a, *name, if start { 38. } else { 24. }, if start { Color::WHITE } else { SOFT }));
                    if !start {
                        p.spawn((Txt::RowVal(i), txt(&a, "", 28., Color::WHITE)));
                    }
                });
            }
        });
        // Racer stats, bottom right
        p.spawn((
            Node {
                right: px(44),
                bottom: px(66),
                width: px(380),
                padding: UiRect::all(px(20)),
                flex_direction: FlexDirection::Column,
                row_gap: px(9),
                border_radius: BorderRadius::all(px(18)),
                ..abs()
            },
            BackgroundColor(PANEL),
        ))
        .with_children(|p| {
            p.spawn((Txt::Blurb, txt(&a, "", 22., HOT)));
            for (i, n) in ["SPEED", "ACCEL", "HANDLING", "WEIGHT"].iter().enumerate() {
                p.spawn(Node { align_items: AlignItems::Center, justify_content: JustifyContent::SpaceBetween, ..default() }).with_children(|p| {
                    p.spawn(txt(&a, *n, 20., SOFT));
                    p.spawn((
                        Node { width: px(210), height: px(14), border_radius: BorderRadius::all(px(7)), ..default() },
                        BackgroundColor(Color::srgba(1., 1., 1., 0.14)),
                    ))
                    .with_children(|p| {
                        p.spawn((Stat(i), Node { width: percent(50), height: percent(100), border_radius: BorderRadius::all(px(7)), ..default() }, BackgroundColor(HOT)));
                    });
                });
            }
        });
        p.spawn((txt(&a, "D-PAD / ARROWS  choose        A / ENTER  start", 20., SOFT), Node { bottom: px(22), right: px(48), ..abs() }));
    });
}

pub fn menu_update(
    mut c: Commands,
    ctl: Res<Controls>,
    mut sel: ResMut<MenuSel>,
    mut set: ResMut<Settings>,
    mut next: ResMut<NextState<Screen>>,
    mut sfx: ResMut<SfxQueue>,
    mut rows: Query<(&Row, &mut BackgroundColor)>,
    mut texts: Query<(&Txt, &mut Text)>,
    mut stats: Query<(&Stat, &mut Node)>,
    mut quit: MessageWriter<AppExit>,
    time: Res<Time<Real>>,
) {
    let _ = &mut c;
    if ctl.menu.y != 0 {
        sel.row = (sel.row as i32 + ctl.menu.y).rem_euclid(ROWS.len() as i32) as usize;
        sfx.play(Sfx::Move, 0.6);
    }
    let x = ctl.menu.x;
    if x != 0 && sel.row < 6 {
        let cyc = |v: usize, n: usize| (v as i32 + x).rem_euclid(n as i32) as usize;
        match sel.row {
            0 => set.racer = cyc(set.racer, RACERS.len()),
            1 => set.track = cyc(set.track, TRACKS.len()),
            2 => set.difficulty = cyc(set.difficulty, 3),
            3 => set.laps = (set.laps as i32 + x).clamp(1, 9) as usize,
            4 => set.quality = cyc(set.quality, 3),
            _ => set.music = (set.music as i32 + x).clamp(0, 10) as usize,
        }
        sfx.play(Sfx::Move, 0.8);
    }
    if ctl.ok {
        if sel.row == 6 {
            sfx.play(Sfx::Select, 0.8);
            set.save();
            next.set(Screen::Race);
        } else {
            sel.row = 6;
            sfx.play(Sfx::Move, 0.6);
        }
    } else if ctl.pause && ctl.back {
        // Escape on the title screen leaves the game
        set.save();
        quit.write(AppExit::Success);
    }
    let pulse = 0.5 + 0.5 * (time.elapsed_secs() * 4.).sin();
    for (r, mut bg) in &mut rows {
        bg.0 = match (r.0 == sel.row, r.0 == 6) {
            (true, true) => Color::srgb(0.95, 0.30 + 0.07 * pulse, 0.12),
            (true, false) => Color::srgba(1., 0.76, 0.1, 0.30 + 0.08 * pulse),
            (false, true) => Color::srgba(0.95, 0.33, 0.12, 0.5),
            _ => Color::srgba(1., 1., 1., 0.06),
        };
    }
    let r = &RACERS[set.racer];
    for (t, mut s) in &mut texts {
        let v = match t {
            Txt::RowVal(i) => {
                let v = match i {
                    0 => r.name.to_string(),
                    1 => TRACKS[set.track].name.to_string(),
                    2 => DIFFICULTY[set.difficulty].0.to_string(),
                    3 => set.laps.to_string(),
                    4 => QUALITY[set.quality].to_string(),
                    _ => if set.music == 0 { "Off".into() } else { format!("{}0%", set.music) },
                };
                if *i == sel.row { format!("<  {v}  >") } else { v }
            }
            Txt::Blurb if sel.row == 1 => {
                let b = set.best[set.track];
                if b > 0. { format!("{}\nBest average lap  {}", TRACKS[set.track].blurb, clock(b)) } else { TRACKS[set.track].blurb.into() }
            }
            Txt::Blurb => format!("{}: {}", r.name, r.blurb),
            _ => continue,
        };
        if s.0 != v {
            s.0 = v;
        }
    }
    for (s, mut n) in &mut stats {
        let t = &r.stats;
        let v = match s.0 {
            0 => smooth_lin(0.97, 1.035, t.speed),
            1 => smooth_lin(0.75, 1.18, t.accel),
            2 => smooth_lin(0.92, 1.06, t.handling),
            _ => smooth_lin(0.6, 1.5, t.weight),
        };
        n.width = percent(18. + 82. * v);
    }
}
fn smooth_lin(a: f32, b: f32, x: f32) -> f32 {
    ((x - a) / (b - a)).clamp(0., 1.)
}

pub fn clock(t: f32) -> String {
    let t = t.max(0.);
    format!("{}:{:05.2}", (t / 60.) as u32, t % 60.)
}

/// Track outline for the minimap, plus the world-to-map transform.
fn map_view(t: &Track) -> (Vec2, f32) {
    let (lo, hi) = t.bounds();
    ((lo + hi) / 2., (MAP - 34.) / (hi - lo).max_element())
}

pub fn hud(mut c: Commands, a: Res<UiArt>, t: Res<Track>, mut im: ResMut<Assets<Image>>, q: Query<&Kart>) {
    let (mid, k) = map_view(&t);
    let n = 340usize;
    let pts: Vec<Vec2> = t.pos.iter().step_by(2).map(|p| ((p.xz() - mid) * k + MAP / 2.) * 2.).collect();
    let start = pts[0];
    let map = im.add(texture(n, n, true, |x, y| {
        let p = Vec2::new(x as f32, y as f32);
        let d = pts.iter().map(|q| q.distance(p)).fold(f32::MAX, f32::min);
        let line = smooth(6.5, 5., d);
        let edge = smooth(10.5, 9., d);
        let s = smooth(9., 7.5, p.distance(start));
        [mix(0.05 + line * 0.9, 1., s), mix(0.06 + line * 0.9, 0.75, s), mix(0.12 + line * 0.86, 0.1, s), edge]
    }));
    c.spawn((root(), DespawnOnExit(Screen::Race))).with_children(|p| {
        // Lap and time
        p.spawn((
            Node { left: px(28), top: px(22), padding: UiRect::axes(px(20), px(10)), flex_direction: FlexDirection::Column, border_radius: BorderRadius::all(px(16)), ..abs() },
            BackgroundColor(Color::srgba(0.05, 0.06, 0.12, 0.6)),
        ))
        .with_children(|p| {
            p.spawn((Txt::Lap, txt(&a, "", 34., Color::WHITE)));
            p.spawn((Txt::Time, txt(&a, "", 26., SOFT)));
        });
        // Item slot
        p.spawn(Node { width: percent(100), top: px(18), justify_content: JustifyContent::Center, ..abs() }).with_children(|p| {
            p.spawn(Node { flex_direction: FlexDirection::Column, align_items: AlignItems::Center, ..default() }).with_children(|p| {
                p.spawn((
                    ItemFrame,
                    Node {
                        width: px(112),
                        height: px(112),
                        border: UiRect::all(px(5)),
                        align_items: AlignItems::Center,
                        justify_content: JustifyContent::Center,
                        border_radius: BorderRadius::all(px(28)),
                        ..default()
                    },
                    BackgroundColor(Color::srgba(0.05, 0.06, 0.12, 0.6)),
                    BorderColor::all(Color::srgba(1., 1., 1., 0.55)),
                ))
                .with_children(|p| {
                    p.spawn((ItemIcon, ImageNode::new(a.icons[0].clone()), Node { width: px(88), height: px(88), ..default() }, Visibility::Hidden));
                    p.spawn((Txt::ItemN, txt(&a, "", 34., Color::WHITE), Node { right: px(6), bottom: px(-4), ..abs() }));
                });
                p.spawn((Txt::ItemName, txt(&a, "", 22., Color::WHITE)));
            });
        });
        // Place
        p.spawn(Node { right: px(34), bottom: px(14), align_items: AlignItems::FlexEnd, ..abs() }).with_children(|p| {
            p.spawn((Txt::Pos, txt(&a, "", 150., Color::WHITE)));
            p.spawn((Txt::Suffix, txt(&a, "", 58., Color::WHITE), Node { margin: UiRect::bottom(px(22)), ..default() }));
        });
        p.spawn((Txt::Speed, txt(&a, "", 28., SOFT), Node { right: px(40), top: px(26), ..abs() }));
        // Minimap
        p.spawn((MapBox, ImageNode::new(map), Node { left: px(24), bottom: px(20), width: px(MAP), height: px(MAP), ..abs() })).with_children(|p| {
            let mut racers: Vec<usize> = q.iter().map(|k| k.racer).collect();
            racers.sort();
            racers.dedup();
            if racers.len() < RACERS.len() {
                racers = (0..RACERS.len()).collect();
            }
            for r in racers {
                let h = RACERS[r].paint;
                p.spawn((
                    Blip(r),
                    Node { width: px(13), height: px(13), border: UiRect::all(px(2)), border_radius: BorderRadius::MAX, ..abs() },
                    BackgroundColor(Color::srgb_u8((h >> 16) as u8, (h >> 8) as u8, h as u8)),
                    BorderColor::all(INK),
                ));
            }
        });
        // Announcements
        p.spawn(Node {
            width: percent(100),
            top: percent(17),
            flex_direction: FlexDirection::Column,
            align_items: AlignItems::Center,
            ..abs()
        })
        .with_children(|p| {
            p.spawn((Txt::Center, txt(&a, "", 130., Color::WHITE)));
            p.spawn((Txt::Sub, txt(&a, "", 34., HOT)));
        });
        // Pause sheet
        p.spawn((
            PauseRoot,
            Visibility::Hidden,
            GlobalZIndex(5),
            Node { width: percent(100), height: percent(100), align_items: AlignItems::Center, justify_content: JustifyContent::Center, ..abs() },
            BackgroundColor(Color::srgba(0.02, 0.03, 0.08, 0.62)),
        ))
        .with_children(|p| {
            p.spawn((
                Node {
                    width: px(440),
                    padding: UiRect::all(px(28)),
                    row_gap: px(12),
                    flex_direction: FlexDirection::Column,
                    align_items: AlignItems::Center,
                    border_radius: BorderRadius::all(px(26)),
                    ..default()
                },
                BackgroundColor(INK),
            ))
            .with_children(|p| {
                p.spawn(txt(&a, "PAUSED", 60., HOT));
                for (i, n) in ["Resume", "Restart", "Quit to title"].iter().enumerate() {
                    p.spawn((Txt::PauseRow(i), txt(&a, *n, 36., Color::WHITE)));
                }
                p.spawn((
                    txt(&a, "RT gas   LT brake   RB drift   LB item   Y look back\nW/S gas, brake   Space drift   E item   Q look back", 17., SOFT),
                    Node { margin: UiRect::top(px(14)), ..default() },
                    TextLayout { justify: Justify::Center, ..default() },
                ));
            });
        });
    });
}

pub fn ordinal(n: usize) -> &'static str {
    match n {
        1 => "st",
        2 => "nd",
        3 => "rd",
        _ => "th",
    }
}
fn place_col(n: usize) -> Color {
    match n {
        1 => Color::srgb(1., 0.80, 0.15),
        2 => Color::srgb(0.86, 0.90, 0.97),
        3 => Color::srgb(0.95, 0.60, 0.33),
        _ => Color::srgb(0.62, 0.80, 1.),
    }
}

pub fn pause(
    ctl: Res<Controls>,
    mut race: ResMut<Race>,
    mut sel: ResMut<MenuSel>,
    mut time: ResMut<Time<Virtual>>,
    mut sfx: ResMut<SfxQueue>,
    mut next: ResMut<NextState<Screen>>,
    mut root: Query<&mut Visibility, With<PauseRoot>>,
    mut rows: Query<(&Txt, &mut TextColor)>,
    mut commands: Commands,
) {
    if !race.paused {
        if ctl.pause && race.done_t.is_none() {
            race.paused = true;
            sel.pause = 0;
            time.pause();
            sfx.play(Sfx::Move, 0.8);
        }
    } else {
        if ctl.menu.y != 0 {
            sel.pause = (sel.pause as i32 + ctl.menu.y).rem_euclid(3) as usize;
            sfx.play(Sfx::Move, 0.6);
        }
        let mut resume = ctl.pause || ctl.back;
        if ctl.ok {
            sfx.play(Sfx::Select, 0.8);
            match sel.pause {
                0 => resume = true,
                1 => {
                    time.unpause();
                    commands.run_system_cached(begin);
                }
                _ => {
                    time.unpause();
                    race.paused = false;
                    next.set(Screen::Menu);
                }
            }
        }
        if resume {
            race.paused = false;
            time.unpause();
        }
    }
    for mut v in &mut root {
        *v = if race.paused { Visibility::Inherited } else { Visibility::Hidden };
    }
    for (t, mut col) in &mut rows {
        if let Txt::PauseRow(i) = t {
            col.0 = if *i == sel.pause { HOT } else { Color::WHITE };
        }
    }
}

#[allow(clippy::too_many_arguments)]
pub fn hud_update(
    race: Res<Race>,
    set: Res<Settings>,
    t: Res<Track>,
    a: Res<UiArt>,
    karts: Query<(&Kart, Has<Player>)>,
    mut texts: Query<(&Txt, &mut Text, &mut TextColor, &mut TextFont)>,
    mut icon: Query<(&mut ImageNode, &mut Visibility), With<ItemIcon>>,
    mut frame: Query<&mut BorderColor, With<ItemFrame>>,
    mut blips: Query<(&Blip, &mut Node, &mut ZIndex)>,
    time: Res<Time>,
) {
    let Some((k, _)) = karts.iter().find(|k| k.1) else { return };
    let lap = ((k.progress / t.len).floor() as i32 + 1).clamp(1, set.laps as i32);
    let now = k.finish.unwrap_or(race.clock);
    let rolling = k.roulette > 0.;
    let shown = if rolling { Some(Item::ALL[(time.elapsed_secs() * 14.) as usize % 8]) } else { k.item };
    for (id, mut s, mut col, mut font) in &mut texts {
        let v = match id {
            Txt::Pos => {
                col.0 = place_col(k.rank);
                k.rank.to_string()
            }
            Txt::Suffix => {
                col.0 = place_col(k.rank);
                ordinal(k.rank).into()
            }
            Txt::Lap => format!("LAP {lap}/{}", set.laps),
            Txt::Time => clock(now),
            Txt::Speed => format!("{:.0} km/h", k.speed.abs() * 4.),
            Txt::ItemName => if rolling { String::new() } else { k.item.map_or(String::new(), |i| i.name().into()) },
            Txt::ItemN => if k.item_n > 1 && !rolling { format!("x{}", k.item_n) } else { String::new() },
            Txt::Center => {
                let c = race.clock;
                let beat = if c < 0. { -c - (-c).floor() } else { 1. - c };
                let mut size = 130.;
                let s = if k.finish.is_some() {
                    size = 120.;
                    col.0 = HOT;
                    "FINISH!".into()
                } else if race.wrong_way > 0.8 {
                    size = 84.;
                    col.0 = Color::srgb(1., 0.3, 0.25);
                    "WRONG WAY".into()
                } else if (-3. ..0.).contains(&c) {
                    size = 120. + 50. * beat;
                    col.0 = [HOT, Color::srgb(1., 0.55, 0.12), Color::srgb(1., 0.32, 0.2)][((-c) as usize).min(2)];
                    format!("{}", (-c).ceil() as i32)
                } else if (0. ..0.9).contains(&c) {
                    size = 150.;
                    col.0 = Color::srgb(0.45, 1., 0.45);
                    "GO!".into()
                } else if race.lap_flash > 0. {
                    size = 84.;
                    col.0 = Color::WHITE;
                    if lap as usize == set.laps { "FINAL LAP".into() } else { format!("LAP {lap}") }
                } else {
                    String::new()
                };
                font.font_size = FontSize::Px(size.round());
                s
            }
            Txt::Sub => {
                if k.finish.is_none() && race.lap_flash > 0. && race.wrong_way <= 0.8 { clock(race.last_lap) }
                else if race.clock < -3. { t.def().name.into() }
                else { String::new() }
            }
            _ => continue,
        };
        if s.0 != v {
            s.0 = v;
        }
    }
    for (mut im, mut vis) in &mut icon {
        *vis = if shown.is_some() { Visibility::Inherited } else { Visibility::Hidden };
        if let Some(i) = shown {
            let h = &a.icons[Item::ALL.iter().position(|x| *x == i).unwrap()];
            if im.image != *h {
                im.image = h.clone();
            }
        }
    }
    for mut b in &mut frame {
        *b = BorderColor::all(if k.item.is_some() { HOT } else { Color::srgba(1., 1., 1., 0.5) });
    }
    let (mid, sc) = map_view(&t);
    for (b, mut n, mut z) in &mut blips {
        let Some((o, me)) = karts.iter().find(|k| k.0.racer == b.0) else { continue };
        let size = if me { 21. } else { 13. };
        let p = (o.pos.xz() - mid) * sc + MAP / 2. - size / 2.;
        (n.left, n.top, n.width, n.height) = (px(p.x), px(p.y), px(size), px(size));
        z.0 = me as i32 * 10 - o.rank as i32;
    }
}

pub fn results(mut c: Commands, a: Res<UiArt>, race: Res<Race>, set: Res<Settings>, t: Res<Track>, q: Query<(&Kart, Has<Player>)>) {
    let mut list: Vec<_> = q.iter().collect();
    list.sort_by_key(|k| k.0.rank);
    let me = list.iter().find(|k| k.1).map_or(8, |k| k.0.rank);
    let leader = list.first().and_then(|k| k.0.finish).unwrap_or(race.clock);
    c.spawn((root(), DespawnOnExit(Screen::Results))).with_children(|p| {
        p.spawn((
            Node {
                left: px(60),
                top: px(48),
                width: px(560),
                padding: UiRect::all(px(28)),
                flex_direction: FlexDirection::Column,
                row_gap: px(7),
                border_radius: BorderRadius::all(px(26)),
                ..abs()
            },
            BackgroundColor(PANEL),
        ))
        .with_children(|p| {
            let head = match me {
                1 => "YOU WIN!",
                2 | 3 => "ON THE PODIUM!",
                _ => "RACE OVER",
            };
            p.spawn(txt(&a, head, 62., place_col(me)));
            p.spawn(txt(&a, t.def().name, 24., SOFT));
            for (k, mine) in &list {
                let r = &RACERS[k.racer];
                p.spawn((
                    Node {
                        height: px(47),
                        padding: UiRect::horizontal(px(16)),
                        align_items: AlignItems::Center,
                        column_gap: px(16),
                        border_radius: BorderRadius::all(px(12)),
                        ..default()
                    },
                    BackgroundColor(if *mine { Color::srgba(1., 0.76, 0.1, 0.34) } else { Color::srgba(1., 1., 1., 0.07) }),
                ))
                .with_children(|p| {
                    p.spawn((txt(&a, k.rank.to_string(), 30., place_col(k.rank)), Node { width: px(26), ..default() }));
                    p.spawn((
                        Node { width: px(22), height: px(22), border_radius: BorderRadius::MAX, ..default() },
                        BackgroundColor(Color::srgb_u8((r.paint >> 16) as u8, (r.paint >> 8) as u8, r.paint as u8)),
                    ));
                    p.spawn((txt(&a, r.name, 28., Color::WHITE), Node { flex_grow: 1., ..default() }));
                    let time = match k.finish {
                        Some(f) if k.rank == 1 => clock(f),
                        Some(f) => format!("+{:.2}", f - leader),
                        None => "still racing".into(),
                    };
                    p.spawn(txt(&a, time, 24., SOFT));
                });
            }
            let b = set.best[t.index];
            if b > 0. {
                let s = if race.new_best { format!("New best average lap!  {}", clock(b)) } else { format!("Best average lap  {}", clock(b)) };
                p.spawn(txt(&a, s, 24., if race.new_best { HOT } else { SOFT }));
            }
        });
        p.spawn((txt(&a, "A / ENTER  race again        B / ESC  title", 24., Color::WHITE), Node { right: px(48), bottom: px(28), ..abs() }));
    });
}

pub fn results_update(ctl: Res<Controls>, mut next: ResMut<NextState<Screen>>, mut sfx: ResMut<SfxQueue>) {
    if ctl.ok {
        sfx.play(Sfx::Select, 0.8);
        next.set(Screen::Race);
    } else if ctl.back {
        sfx.play(Sfx::Move, 0.8);
        next.set(Screen::Menu);
    }
}
