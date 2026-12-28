//! Menus, HUD, pause sheet and results. Laid out for 1280x800 and scaled from there.
use crate::{audio::*, items::Item, kart::*, materials::texture, pad::*, race::*, racers::*, track::*, util::*, view::STEPS};
use bevy::{
    asset::RenderAssetUsages,
    image::{CompressedImageFormats, ImageSampler, ImageType},
    prelude::*,
};

#[derive(Resource)]
pub struct UiArt {
    font: Handle<Font>,
    icons: Vec<Handle<Image>>,
    faces: Vec<Handle<Image>>,
    views: Vec<Handle<Image>>,
    /// Cross, circle, square, triangle.
    shapes: Vec<Handle<Image>>,
}

/// Everything belonging to the current screen.
#[derive(Component)]
pub struct ScreenRoot;
#[derive(Component, Clone, Copy, PartialEq)]
pub enum Txt {
    // Race
    Pos,
    Suffix,
    Lap,
    Time,
    Speed,
    Center,
    Sub,
    ItemName,
    ItemN,
    PauseHead,
    PauseRow(usize),
    // Menus
    RowVal(usize),
    Name,
    Blurb,
    Best,
    // Always there
    Toast,
    Fps,
}
/// A line or cell that can be selected.
#[derive(Component)]
pub struct Row(usize);
#[derive(Component)]
pub struct Cell(usize);
#[derive(Component)]
pub struct Swatch(usize);
#[derive(Component)]
pub struct Palette;
#[derive(Component)]
pub struct Chip(usize);
#[derive(Component)]
pub struct Stat(usize);
/// 0 is the item in hand, 1 the one behind it, 2 the warning.
#[derive(Component)]
pub struct ItemIcon(usize);
#[derive(Component)]
pub struct ItemFrame(usize);
#[derive(Component)]
pub struct Blip(usize);
#[derive(Component)]
pub struct PauseRoot;
#[derive(Component)]
pub struct ToastBox;

/// Button prompts, redrawn whenever the controls change hands.
#[derive(Component)]
pub struct Hints(Vec<(Btn, &'static str)>, f32);

#[derive(Clone, Copy, PartialEq, Eq, Debug, Default)]
pub enum Page {
    #[default]
    Title,
    Racer,
    Garage,
    Track,
    Options,
}

#[derive(Resource, Default)]
pub struct MenuSel {
    pub page: Page,
    built: Option<Page>,
    /// Where BACK leads from the garage.
    from: Page,
    row: usize,
    pause: usize,
    /// Frames since the race was asked for, while the loading card is up.
    start: Option<u32>,
}

const INK: Color = Color::srgb(0.055, 0.065, 0.12);
const PANEL: Color = Color::srgba(0.055, 0.065, 0.12, 0.84);
const HOT: Color = Color::srgb(1., 0.76, 0.1);
const SOFT: Color = Color::srgb(0.72, 0.78, 0.9);
const FAINT: Color = Color::srgba(1., 1., 1., 0.07);
const TITLE: [&str; 4] = ["RACE", "GARAGE", "OPTIONS", "QUIT"];
const OPTIONS: [&str; 6] = ["GRAPHICS", "RESOLUTION", "MUSIC", "BUTTON LABELS", "RUMBLE", "FRAME RATE"];
const RULES: [&str; 2] = ["RIVALS", "LAPS"];
const STATS: [&str; 5] = ["SPEED", "ACCEL", "HANDLING", "WEIGHT", "OFF-ROAD"];
const MAP: f32 = 170.;

macro_rules! png {
    ($dir:literal, $($n:literal)*) => { [$(include_bytes!(concat!("../assets/", $dir, "/", $n, ".png")).as_slice()),*] };
}

pub fn setup(mut c: Commands, mut fonts: ResMut<Assets<Font>>, mut im: ResMut<Assets<Image>>) {
    let font = fonts.add(Font::from_bytes(include_bytes!("fonts/LilitaOne-Regular.ttf").to_vec()));
    // In the order of Item::ALL, RACERS and TRACKS
    let icons = png!("icons", "turbo" "triple" "disc" "seeker" "goo" "shield" "pulse" "overdrive" "blades" "hook" "decoy" "phantom" "swarm" "twister");
    let faces = png!("portraits", "fennick" "moss" "cog" "duchess" "boulder" "waddle" "zib" "clover" "lottie" "rascal" "finley" "trixie");
    let views = png!("tracks", "0" "1" "2" "3" "4");
    let all: Vec<&[u8]> = icons.into_iter().chain(faces).chain(views).collect();
    let mut all = par(all.len(), |i| {
        Image::from_buffer(all[i], ImageType::Extension("png"), CompressedImageFormats::NONE, true, ImageSampler::linear(), RenderAssetUsages::RENDER_WORLD)
            .expect("built-in picture")
    })
    .into_iter()
    .map(|i| im.add(i))
    .collect::<Vec<_>>();
    let views = all.split_off(icons.len() + faces.len());
    let faces = all.split_off(icons.len());
    let shapes = (0..4).map(|i| im.add(shape(i))).collect();
    c.spawn((Node { width: percent(100), top: px(14), justify_content: JustifyContent::Center, ..abs() }, GlobalZIndex(90))).with_children(|p| {
        p.spawn((
            ToastBox,
            Visibility::Hidden,
            Node { padding: UiRect::axes(px(26), px(12)), border_radius: BorderRadius::MAX, ..default() },
            BackgroundColor(INK),
        ))
        .with_children(|p| {
            p.spawn((Txt::Toast, text(&font, "", 26., Color::WHITE)));
        });
    });
    c.spawn((Txt::Fps, text(&font, "", 20., Color::WHITE), Node { left: px(8), top: px(2), ..abs() }, GlobalZIndex(91)));
    c.insert_resource(UiArt { font, icons: all, faces, views, shapes });
    c.init_resource::<MenuSel>();
}

pub fn scale(mut s: ResMut<UiScale>, w: Query<&Window>) {
    let Some(w) = w.iter().next() else { return };
    let v = w.physical_size().as_vec2();
    let k = (v.x / 1280.).min(v.y / 800.).max(0.3);
    // UiScale multiplies the window's own scale factor, so undo that part
    let want = k / w.scale_factor();
    if (s.0 - want).abs() > 0.001 {
        s.0 = want;
    }
}

/// PlayStation face buttons, painted from distance fields.
fn shape(i: usize) -> Image {
    const N: usize = 96;
    let seg = |p: Vec2, a: Vec2, b: Vec2| {
        let h = ((p - a).dot(b - a) / (b - a).length_squared()).clamp(0., 1.);
        p.distance(a + (b - a) * h)
    };
    let col = [0x8FB4F2, 0xFF7B86, 0xE79BD8, 0x58DDB4][i];
    let col = rgb(col).to_srgba();
    texture(N, N, true, move |x, y| {
        let p = Vec2::new(x as f32 + 0.5, y as f32 + 0.5) / N as f32 * 2. - 1.;
        let v = Vec2::new;
        let d = match i {
            0 => seg(p, v(-0.33, -0.33), v(0.33, 0.33)).min(seg(p, v(-0.33, 0.33), v(0.33, -0.33))),
            1 => (p.length() - 0.42).abs(),
            2 => {
                let q = p.abs() - 0.36;
                (q.max(Vec2::ZERO).length() + q.max_element().min(0.)).abs()
            }
            _ => {
                let (a, b, c) = (v(0., -0.47), v(0.45, 0.31), v(-0.45, 0.31));
                seg(p, a, b).min(seg(p, b, c)).min(seg(p, c, a))
            }
        };
        let ink = smooth(0.105, 0.065, d);
        let disc = smooth(0.98, 0.94, p.length());
        [mix(0.10, col.red, ink), mix(0.11, col.green, ink), mix(0.17, col.blue, ink), disc]
    })
}

fn text(f: &Handle<Font>, s: impl Into<String>, size: f32, col: Color) -> impl Bundle {
    (
        Text::new(s),
        TextFont { font: f.clone().into(), font_size: FontSize::Px(size), ..default() },
        TextColor(col),
        TextShadow { offset: Vec2::new(size * 0.03 + 1., size * 0.045 + 1.), color: Color::srgba(0.02, 0.02, 0.06, 0.75) },
    )
}
fn txt(a: &UiArt, s: impl Into<String>, size: f32, col: Color) -> impl Bundle {
    text(&a.font, s, size, col)
}
fn abs() -> Node {
    Node { position_type: PositionType::Absolute, ..default() }
}
fn root() -> impl Bundle {
    (ScreenRoot, Node { width: percent(100), height: percent(100), ..abs() })
}

pub fn clear(mut c: Commands, q: Query<Entity, With<ScreenRoot>>) {
    for e in &q {
        c.entity(e).despawn();
    }
}

/// Fill in button prompts, and refill them when the player picks up something else.
pub fn hints(mut c: Commands, dev: Res<Device>, a: Res<UiArt>, q: Query<(Entity, Ref<Hints>)>, mut last: Local<Style>) {
    let swapped = *last != dev.style;
    *last = dev.style;
    for (e, h) in &q {
        if !swapped && !h.is_added() {
            continue;
        }
        let size = h.1;
        c.entity(e).despawn_related::<Children>().with_children(|p| {
            for (b, what) in &h.0 {
                p.spawn(Node { align_items: AlignItems::Center, column_gap: px(size * 0.4), ..default() }).with_children(|p| {
                    let face = [Btn::Ok, Btn::Back, Btn::Alt, Btn::Alt2].iter().position(|x| x == b).or((*b == Btn::Look).then_some(3));
                    let side = px(size * 1.5);
                    match (dev.style, face) {
                        (Style::PlayStation, Some(i)) => {
                            p.spawn((ImageNode::new(a.shapes[i].clone()), Node { width: side, height: side, ..default() }));
                        }
                        (s, face) => {
                            let round = face.is_some() && s != Style::Keys;
                            let col = match (s, face) {
                                (Style::Xbox, Some(i)) => rgb([0x3FA535, 0xD23B34, 0x2B6CC4, 0xE0A21A][i]),
                                _ => Color::srgb(0.10, 0.11, 0.17),
                            };
                            p.spawn((
                                Node {
                                    min_width: side,
                                    height: side,
                                    padding: UiRect::horizontal(px(if round { 0. } else { size * 0.4 })),
                                    border: UiRect::all(px(2)),
                                    justify_content: JustifyContent::Center,
                                    align_items: AlignItems::Center,
                                    border_radius: BorderRadius::all(px(if round { size } else { size * 0.35 })),
                                    ..default()
                                },
                                BackgroundColor(col),
                                BorderColor::all(Color::srgba(1., 1., 1., 0.35)),
                            ))
                            .with_child(txt(&a, b.label(s), size * 0.85, Color::WHITE));
                        }
                    }
                    p.spawn(txt(&a, *what, size, Color::WHITE));
                });
            }
        });
    }
}
fn hint_bar(p: &mut ChildSpawnerCommands, items: Vec<(Btn, &'static str)>) {
    p.spawn((Hints(items, 20.), Node { bottom: px(20), right: px(44), column_gap: px(26), ..abs() }));
}

/// Dark edge so text reads over any scenery.
fn wash(p: &mut ChildSpawnerCommands, width: f32) {
    let c = |a| Color::srgba(0.04, 0.05, 0.11, a);
    p.spawn((
        Node { width: px(width), height: percent(100), ..abs() },
        BackgroundGradient::from(LinearGradient::to_right(vec![
            ColorStop::new(c(0.93), percent(0)),
            ColorStop::new(c(0.82), percent(66)),
            ColorStop::new(c(0.), percent(100)),
        ])),
    ));
}
fn row(p: &mut ChildSpawnerCommands, a: &UiArt, i: usize, name: &str, chip: bool) {
    p.spawn((
        Row(i),
        Node {
            height: px(52),
            margin: UiRect::bottom(px(7)),
            padding: UiRect::horizontal(px(18)),
            align_items: AlignItems::Center,
            column_gap: px(12),
            border_radius: BorderRadius::all(px(12)),
            ..default()
        },
        BackgroundColor(FAINT),
    ))
    .with_children(|p| {
        p.spawn((txt(a, name, 24., SOFT), Node { flex_grow: 1., ..default() }));
        if chip {
            p.spawn((Chip(i), Node { width: px(28), height: px(28), border: UiRect::all(px(3)), border_radius: BorderRadius::MAX, ..default() }, BorderColor::all(Color::WHITE), BackgroundColor(Color::NONE)));
        }
        p.spawn((Txt::RowVal(i), txt(a, "", 27., Color::WHITE)));
    });
}
fn stat_panel(p: &mut ChildSpawnerCommands, a: &UiArt) {
    p.spawn((
        Node { right: px(44), bottom: px(72), width: px(420), padding: UiRect::all(px(18)), flex_direction: FlexDirection::Column, row_gap: px(6), border_radius: BorderRadius::all(px(18)), ..abs() },
        BackgroundColor(PANEL),
    ))
    .with_children(|p| {
        p.spawn((Txt::Name, txt(a, "", 46., HOT), Node { margin: UiRect::vertical(px(-6)), ..default() }));
        p.spawn((Txt::Blurb, txt(a, "", 20., Color::WHITE), Node { margin: UiRect::bottom(px(4)), ..default() }));
        for (i, n) in STATS.iter().enumerate() {
            p.spawn(Node { align_items: AlignItems::Center, justify_content: JustifyContent::SpaceBetween, ..default() }).with_children(|p| {
                p.spawn(txt(a, *n, 20., SOFT));
                p.spawn((Node { width: px(220), height: px(14), overflow: Overflow::clip(), border_radius: BorderRadius::all(px(7)), ..default() }, BackgroundColor(Color::srgba(1., 1., 1., 0.14))))
                    .with_children(|p| {
                        p.spawn((Stat(i), Node { width: percent(50), height: percent(100), border_radius: BorderRadius::all(px(7)), ..default() }, BackgroundColor(HOT)));
                    });
            });
        }
    });
}
fn build_page(c: &mut Commands, a: &UiArt, page: Page) {
    c.spawn(root()).with_children(|p| {
        let column = |top: f32, w: f32| Node { flex_direction: FlexDirection::Column, left: px(52), top: px(top), width: px(w), ..abs() };
        let head = |p: &mut ChildSpawnerCommands, s: &str| {
            p.spawn((txt(a, s, 54., Color::WHITE), Node { left: px(52), top: px(36), ..abs() }));
        };
        match page {
            Page::Title => {
                wash(p, 620.);
                p.spawn(column(60., 420.)).with_children(|p| {
                    p.spawn((txt(a, "ULTRA", 124., Color::WHITE), Node { margin: UiRect::bottom(px(-40)), ..default() }));
                    p.spawn((txt(a, "KART", 124., HOT), Node { margin: UiRect::new(px(96), px(0), px(0), px(46)), ..default() }));
                    for (i, n) in TITLE.iter().enumerate() {
                        p.spawn((
                            Row(i),
                            Node {
                                height: px(66),
                                margin: UiRect::bottom(px(10)),
                                padding: UiRect::horizontal(px(24)),
                                align_items: AlignItems::Center,
                                border_radius: BorderRadius::all(px(16)),
                                ..default()
                            },
                            BackgroundColor(FAINT),
                        ))
                        .with_child(txt(a, *n, 36., Color::WHITE));
                    }
                });
                hint_bar(p, vec![(Btn::Nav, "Choose"), (Btn::Ok, "Select")]);
            }
            Page::Racer => {
                wash(p, 860.);
                head(p, "PICK YOUR RACER");
                p.spawn(Node { left: px(52), top: px(124), width: px(580), flex_wrap: FlexWrap::Wrap, column_gap: px(12), row_gap: px(12), ..abs() }).with_children(|p| {
                    for (i, r) in RACERS.iter().enumerate() {
                        let col = rgb(COLOURS[r.build.0[PAINT] as usize].1).to_srgba();
                        p.spawn((
                            Cell(i),
                            Node { width: px(134), height: px(174), border: UiRect::all(px(4)), flex_direction: FlexDirection::Column, align_items: AlignItems::Center, border_radius: BorderRadius::all(px(18)), ..default() },
                            BackgroundColor(Color::srgba(col.red * 0.75, col.green * 0.75, col.blue * 0.75, 0.55)),
                            BorderColor::all(Color::NONE),
                        ))
                        .with_children(|p| {
                            p.spawn((ImageNode::new(a.faces[i].clone()), Node { width: px(126), height: px(126), ..default() }));
                            p.spawn(txt(a, r.name, 22., Color::WHITE));
                        });
                    }
                });
                stat_panel(p, a);
                hint_bar(p, vec![(Btn::Ok, "Next"), (Btn::Alt, "Customise kart"), (Btn::Back, "Back")]);
            }
            Page::Garage => {
                wash(p, 760.);
                head(p, "GARAGE");
                p.spawn(column(118., 480.)).with_children(|p| {
                    for (i, (n, _)) in SLOTS.iter().enumerate() {
                        row(p, a, i, n, i == PAINT || i == TRIM);
                    }
                    p.spawn((Txt::Best, txt(a, "", 22., SOFT), Node { margin: UiRect::new(px(4), px(0), px(12), px(0)), ..default() }));
                });
                p.spawn((Palette, Visibility::Hidden, Node { left: px(52), top: px(560), width: px(480), flex_wrap: FlexWrap::Wrap, column_gap: px(6), row_gap: px(8), ..abs() })).with_children(|p| {
                    for (i, (_, h)) in COLOURS.iter().enumerate() {
                        p.spawn((
                            Swatch(i),
                            Node { width: px(34), height: px(34), border: UiRect::all(px(3)), border_radius: BorderRadius::all(px(10)), ..default() },
                            BackgroundColor(rgb(*h)),
                            BorderColor::all(Color::NONE),
                        ));
                    }
                });
                stat_panel(p, a);
                hint_bar(p, vec![(Btn::Alt, "Random"), (Btn::Alt2, "Reset"), (Btn::Turn, "Turn"), (Btn::Back, "Done")]);
            }
            Page::Track => {
                p.spawn((Node { width: percent(100), height: percent(100), ..abs() }, BackgroundColor(Color::srgba(0.04, 0.05, 0.11, 0.72))));
                head(p, "PICK A TRACK");
                p.spawn(Node { left: px(52), top: px(140), column_gap: px(14), ..abs() }).with_children(|p| {
                    for (i, v) in a.views.iter().enumerate() {
                        p.spawn((
                            Cell(i),
                            Node { width: px(224), height: px(146), border: UiRect::all(px(4)), border_radius: BorderRadius::all(px(18)), ..default() },
                            BackgroundColor(INK),
                            BorderColor::all(Color::NONE),
                        ))
                        .with_child((ImageNode::new(v.clone()), Node { width: percent(100), height: percent(100), border_radius: BorderRadius::all(px(14)), ..default() }));
                    }
                });
                p.spawn(column(330., 1176.)).with_children(|p| {
                    p.spawn((Txt::Name, txt(a, "", 68., HOT)));
                    p.spawn((Txt::Blurb, txt(a, "", 27., Color::WHITE)));
                    p.spawn((Txt::Best, txt(a, "", 24., SOFT), Node { margin: UiRect::top(px(8)), ..default() }));
                });
                p.spawn(column(556., 480.)).with_children(|p| {
                    for (i, n) in RULES.iter().enumerate() {
                        row(p, a, i + 1, n, false);
                    }
                });
                hint_bar(p, vec![(Btn::Nav, "Choose"), (Btn::Ok, "Start race"), (Btn::Back, "Back")]);
            }
            Page::Options => {
                wash(p, 860.);
                head(p, "OPTIONS");
                p.spawn(column(124., 580.)).with_children(|p| {
                    for (i, n) in OPTIONS.iter().enumerate() {
                        row(p, a, i, n, false);
                    }
                    p.spawn((Txt::Blurb, txt(a, "", 22., SOFT), Node { margin: UiRect::new(px(4), px(0), px(14), px(0)), ..default() }));
                });
                hint_bar(p, vec![(Btn::Nav, "Change"), (Btn::Back, "Done")]);
            }
        }
    });
}

/// The card shown while a track is being built.
fn loading(c: &mut Commands, a: &UiArt, track: usize) {
    c.spawn((
        ScreenRoot,
        GlobalZIndex(50),
        Node { width: percent(100), height: percent(100), flex_direction: FlexDirection::Column, align_items: AlignItems::Center, justify_content: JustifyContent::Center, row_gap: px(16), ..abs() },
        BackgroundColor(INK),
    ))
    .with_children(|p| {
        p.spawn((ImageNode::new(a.views[track].clone()), Node { width: px(550), height: px(350), border_radius: BorderRadius::all(px(26)), ..default() }));
        p.spawn(txt(a, TRACKS[track].name, 64., HOT));
        p.spawn(txt(a, "Warming up the tyres...", 26., SOFT));
    });
}

pub fn enter_menu(mut sel: ResMut<MenuSel>) {
    sel.built = None;
    sel.start = None;
    // Leaving a race leads back to choosing the next one
    if sel.page != Page::Track {
        sel.page = Page::Title;
        sel.row = 0;
    }
}

#[allow(clippy::too_many_arguments, clippy::type_complexity)]
pub fn menu(
    mut c: Commands,
    a: Res<UiArt>,
    ctl: Res<Controls>,
    time: Res<Time<Real>>,
    mut loaded: ResMut<Loaded>,
    mut race: ResMut<Race>,
    mut sel: ResMut<MenuSel>,
    mut set: ResMut<Settings>,
    mut next: ResMut<NextState<Screen>>,
    mut sfx: ResMut<SfxQueue>,
    mut quit: MessageWriter<AppExit>,
    roots: Query<Entity, With<ScreenRoot>>,
) {
    if let Some(n) = &mut sel.start {
        *n += 1;
        match *n {
            1 => loading(&mut c, &a, set.track),
            // By now the card is on screen
            4 => loaded.want = set.track,
            _ if *n > 4 && loaded.now == Some(set.track) => next.set(Screen::Race),
            _ => {}
        }
        return;
    }
    let (x, y) = (ctl.menu.x, ctl.menu.y);
    let cyc = |v: usize, by: i32, n: usize| (v as i32 + by).rem_euclid(n as i32) as usize;
    let mut go = None;
    let old = (sel.row, set.racer, set.track);
    match sel.page {
        Page::Title => {
            sel.row = cyc(sel.row, y, TITLE.len());
            if ctl.ok {
                match sel.row {
                    0 => go = Some(Page::Racer),
                    1 => {
                        sel.from = Page::Title;
                        go = Some(Page::Garage);
                    }
                    2 => go = Some(Page::Options),
                    _ => {
                        set.save();
                        quit.write(AppExit::Success);
                    }
                }
            }
        }
        Page::Racer => {
            if x != 0 {
                set.racer = set.racer / 4 * 4 + cyc(set.racer % 4, x, 4);
            }
            if y != 0 {
                set.racer = cyc(set.racer / 4, y, 3) * 4 + set.racer % 4;
            }
            if ctl.ok {
                go = Some(Page::Track);
            } else if ctl.alt {
                sel.from = Page::Racer;
                go = Some(Page::Garage);
            } else if ctl.back {
                go = Some(Page::Title);
            }
        }
        Page::Garage => {
            sel.row = cyc(sel.row, y, SLOTS.len());
            let by = if x != 0 { x } else { ctl.ok as i32 };
            let (r, row) = (set.racer, sel.row);
            if by != 0 {
                set.builds[r].cycle(row, by);
                sfx.play(Sfx::Tier, 0.35);
            } else if ctl.alt {
                set.builds[r] = Build::random(&mut race.rng);
                sfx.play(Sfx::Pickup, 0.6);
            } else if ctl.alt2 {
                set.builds[r] = RACERS[r].build;
                sfx.play(Sfx::Shoot, 0.4);
            } else if ctl.back {
                go = Some(sel.from);
            }
        }
        Page::Track => {
            sel.row = cyc(sel.row, y, 1 + RULES.len());
            if x != 0 {
                match sel.row {
                    0 => set.track = cyc(set.track, x, TRACKS.len()),
                    1 => set.difficulty = cyc(set.difficulty, x, DIFFICULTY.len()),
                    _ => set.laps = (set.laps as i32 + x).clamp(1, 9) as usize,
                }
                sfx.play(Sfx::Move, 0.8);
            }
            if ctl.ok {
                sfx.play(Sfx::Select, 0.8);
                set.save();
                sel.start = Some(0);
                return;
            } else if ctl.back {
                go = Some(Page::Racer);
            }
        }
        Page::Options => {
            sel.row = cyc(sel.row, y, OPTIONS.len());
            let by = if x != 0 { x } else { ctl.ok as i32 };
            if by != 0 {
                match sel.row {
                    0 => set.quality = cyc(set.quality, by, QUALITY.len()),
                    1 => set.res = cyc(set.res, by, STEPS.len() + 1),
                    2 => set.music = (set.music as i32 + by).clamp(0, 10) as usize,
                    3 => set.labels = cyc(set.labels, by, STYLES.len()),
                    4 => set.rumble ^= true,
                    _ => set.fps ^= true,
                }
                sfx.play(Sfx::Move, 0.8);
            }
            if ctl.back {
                go = Some(Page::Title);
            }
        }
    }
    if old != (sel.row, set.racer, set.track) {
        sfx.play(Sfx::Move, 0.6);
    }
    if let Some(p) = go {
        sfx.play(if ctl.back { Sfx::Move } else { Sfx::Select }, 0.7);
        set.save();
        let was = std::mem::replace(&mut sel.page, p);
        sel.row = match (was, p) {
            (Page::Garage, Page::Title) => 1,
            (Page::Options, Page::Title) => 2,
            _ => 0,
        };
    }
    if sel.built != Some(sel.page) && time.elapsed_secs() > 0. {
        sel.built = Some(sel.page);
        for e in &roots {
            c.entity(e).despawn();
        }
        build_page(&mut c, &a, sel.page);
    }
}

fn set_text(t: &mut Mut<Text>, v: impl AsRef<str> + Into<String>) {
    if t.0 != v.as_ref() {
        t.0 = v.into();
    }
}

/// Bring the menu's words, bars and highlights up to date.
#[allow(clippy::too_many_arguments, clippy::type_complexity)]
pub fn menu_show(
    time: Res<Time<Real>>,
    set: Res<Settings>,
    sel: Res<MenuSel>,
    mut rows: Query<(&Row, &mut BackgroundColor)>,
    mut cells: Query<(&Cell, &mut BorderColor, &mut UiTransform), Without<Swatch>>,
    mut chips: Query<(&Chip, &mut BackgroundColor), Without<Row>>,
    mut swatches: Query<(&Swatch, &mut BorderColor), Without<Cell>>,
    mut palette: Query<&mut Visibility, With<Palette>>,
    mut texts: Query<(&Txt, &mut Text)>,
    mut stats_q: Query<(&Stat, &mut Node)>,
) {
    let (page, row) = (sel.page, sel.row);
    let pulse = 0.5 + 0.5 * (time.elapsed_secs() * 4.).sin();
    for (r, mut bg) in &mut rows {
        let c = match (r.0 == row, page == Page::Title) {
            (true, true) => Color::srgb(0.95, 0.30 + 0.07 * pulse, 0.12),
            (true, false) => Color::srgba(1., 0.76, 0.1, 0.30 + 0.08 * pulse),
            _ => FAINT,
        };
        put(&mut bg, BackgroundColor(c));
    }
    let picked = if page == Page::Racer { set.racer } else { set.track };
    for (i, mut b, mut t) in &mut cells {
        let on = i.0 == picked;
        put(&mut b, BorderColor::all(if on { HOT } else { Color::srgba(1., 1., 1., 0.12) }));
        put(&mut t, UiTransform::from_scale(Vec2::splat(if on { 1.05 + 0.012 * pulse } else { 1. })));
    }
    let b = set.build();
    for (i, mut c) in &mut chips {
        put(&mut c, BackgroundColor(rgb(COLOURS[b.0[i.0] as usize].1)));
    }
    let colour = page == Page::Garage && (row == PAINT || row == TRIM);
    for mut v in &mut palette {
        put(&mut v, if colour { Visibility::Inherited } else { Visibility::Hidden });
    }
    for (i, mut c) in &mut swatches {
        put(&mut c, BorderColor::all(if colour && b.0[row] as usize == i.0 { Color::WHITE } else { Color::NONE }));
    }
    let r = &RACERS[set.racer];
    for (t, mut s) in &mut texts {
        match (t, page) {
            (Txt::RowVal(i), _) => {
                let v = match (page, i) {
                    (Page::Garage, i) => b.describe(*i).0.to_string(),
                    (Page::Track, 1) => DIFFICULTY[set.difficulty].0.into(),
                    (Page::Track, _) => set.laps.to_string(),
                    (_, 0) => QUALITY[set.quality].into(),
                    (_, 1) => if set.res == 0 { "Automatic".into() } else { format!("{:.0}%", STEPS[set.res - 1] * 100.) },
                    (_, 2) => if set.music == 0 { "Off".into() } else { format!("{}0%", set.music) },
                    (_, 3) => STYLES[set.labels].into(),
                    (_, 4) => if set.rumble { "On" } else { "Off" }.into(),
                    _ => if set.fps { "Shown" } else { "Hidden" }.into(),
                };
                set_text(&mut s, if *i == row { format!("<  {v}  >") } else { v });
            }
            (Txt::Name, Page::Track) => set_text(&mut s, TRACKS[set.track].name),
            (Txt::Name, _) => set_text(&mut s, r.name),
            (Txt::Blurb, Page::Track) => set_text(&mut s, TRACKS[set.track].blurb),
            (Txt::Blurb, Page::Options) => set_text(
                &mut s,
                match row {
                    0 => ["Longest battery life: no glow, short shadows", "Made for 60 frames a second on Steam Deck", "Sharper shadows and more detail, for a gaming PC"][set.quality],
                    1 => if set.res == 0 { "Draws a smaller picture only when frames run late" } else { "Lower is faster" },
                    3 => if set.labels == 0 { "Follows whatever you last touched" } else { "Always shows these button names" },
                    _ => "",
                },
            ),
            (Txt::Blurb, _) => set_text(&mut s, r.blurb),
            (Txt::Best, Page::Garage) => set_text(&mut s, if colour { "" } else { b.describe(row).1 }),
            (Txt::Best, _) => {
                let b = set.best[set.track];
                set_text(&mut s, if b > 0. { format!("Best average lap  {}", clock(b)) } else { "No best time yet".into() });
            }
            _ => {}
        }
    }
    let v = bars(&stats(set.racer, &b));
    for (i, mut n) in &mut stats_q {
        // Slide to the new value
        let now = if let Val::Percent(p) = n.width { p } else { 50. };
        let want = v[i.0] * 100.;
        if (now - want).abs() > 0.05 {
            n.width = percent(damp(now, want, 14., time.delta_secs().min(0.1)));
        }
    }
}

/// Messages and the frame rate, which can appear on any screen.
pub fn overlay(
    dev: Res<Device>,
    set: Res<Settings>,
    time: Res<Time<Real>>,
    mut bx: Query<&mut Visibility, With<ToastBox>>,
    mut texts: Query<(&Txt, &mut Text)>,
    mut acc: Local<(f32, u32)>,
) {
    let on = dev.toast.is_some();
    for mut v in &mut bx {
        put(&mut v, if on { Visibility::Inherited } else { Visibility::Hidden });
    }
    acc.0 += time.delta_secs();
    acc.1 += 1;
    let due = acc.0 > 0.5;
    if !on && !due {
        return;
    }
    for (t, mut s) in &mut texts {
        match t {
            Txt::Toast => {
                if let Some((m, _)) = &dev.toast {
                    set_text(&mut s, m.as_str());
                }
            }
            Txt::Fps if due => set_text(&mut s, if set.fps { format!("{:.0} FPS", acc.1 as f32 / acc.0) } else { String::new() }),
            _ => {}
        }
    }
    if due {
        *acc = (0., 0);
    }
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

fn item_slot(p: &mut ChildSpawnerCommands, a: &UiArt, i: usize, node: Node, size: f32) {
    p.spawn((
        ItemFrame(i),
        Node {
            width: px(size),
            height: px(size),
            border: UiRect::all(px(size * 0.045)),
            align_items: AlignItems::Center,
            justify_content: JustifyContent::Center,
            border_radius: BorderRadius::all(px(size * 0.25)),
            ..node
        },
        BackgroundColor(Color::srgba(0.05, 0.06, 0.12, 0.6)),
        BorderColor::all(Color::srgba(1., 1., 1., 0.5)),
    ))
    .with_children(|p| {
        p.spawn((ItemIcon(i), ImageNode::new(a.icons[0].clone()), Node { width: px(size * 0.86), height: px(size * 0.86), ..default() }, Visibility::Hidden));
        if i == 0 {
            p.spawn((Txt::ItemN, txt(a, "", 34., Color::WHITE), Node { right: px(6), bottom: px(-4), ..abs() }));
        }
    });
}

pub fn hud(mut c: Commands, a: Res<UiArt>, t: Res<Track>, mut im: ResMut<Assets<Image>>) {
    let (mid, k) = map_view(&t);
    let n = 340usize;
    let pts: Vec<Vec2> = t.pos.iter().step_by(2).map(|p| ((p.xz() - mid) * k + MAP / 2.) * 2.).collect();
    let start = pts[0];
    let map = im.add(texture(n, n, true, |x, y| {
        let p = Vec2::new(x as f32, y as f32);
        let d = pts.iter().map(|q| q.distance_squared(p)).fold(f32::MAX, f32::min).sqrt();
        let line = smooth(6.5, 5., d);
        let edge = smooth(10.5, 9., d);
        let s = smooth(9., 7.5, p.distance(start));
        [mix(0.05 + line * 0.9, 1., s), mix(0.06 + line * 0.9, 0.75, s), mix(0.12 + line * 0.86, 0.1, s), edge]
    }));
    c.spawn((root(), DespawnOnExit(Screen::Race))).with_children(|p| {
        // Lap and time
        p.spawn((
            Node { left: px(28), top: px(26), width: px(170), padding: UiRect::axes(px(20), px(10)), flex_direction: FlexDirection::Column, border_radius: BorderRadius::all(px(16)), ..abs() },
            BackgroundColor(Color::srgba(0.05, 0.06, 0.12, 0.6)),
        ))
        .with_children(|p| {
            p.spawn((Txt::Lap, txt(&a, "", 34., Color::WHITE)));
            p.spawn((Txt::Time, txt(&a, "", 26., SOFT)));
        });
        // Item in hand, with the next one tucked behind
        p.spawn(Node { left: percent(50), margin: UiRect::left(px(-150)), width: px(300), top: px(18), flex_direction: FlexDirection::Column, align_items: AlignItems::Center, ..abs() }).with_children(|p| {
            item_slot(p, &a, 1, Node { right: px(26), top: px(30), ..abs() }, 66.);
            item_slot(p, &a, 0, default(), 112.);
            p.spawn((Txt::ItemName, txt(&a, "", 22., Color::WHITE)));
        });
        // Something is coming up from behind
        p.spawn(Node { width: percent(100), bottom: px(26), justify_content: JustifyContent::Center, ..abs() }).with_children(|p| {
            item_slot(p, &a, 2, default(), 84.);
        });
        // Place
        p.spawn(Node { right: px(34), bottom: px(14), align_items: AlignItems::FlexEnd, ..abs() }).with_children(|p| {
            p.spawn((Txt::Pos, txt(&a, "", 150., Color::WHITE)));
            p.spawn((Txt::Suffix, txt(&a, "", 58., Color::WHITE), Node { margin: UiRect::bottom(px(22)), ..default() }));
        });
        p.spawn((Txt::Speed, txt(&a, "", 28., SOFT), Node { right: px(40), top: px(26), ..abs() }));
        // Minimap
        p.spawn((ImageNode::new(map), Node { left: px(24), bottom: px(20), width: px(MAP), height: px(MAP), ..abs() })).with_children(|p| {
            for slot in 0..FIELD {
                let size = if slot == 5 { 21. } else { 13. };
                p.spawn((
                    Blip(slot),
                    Node { left: px(-size / 2.), top: px(-size / 2.), width: px(size), height: px(size), border: UiRect::all(px(2)), border_radius: BorderRadius::MAX, ..abs() },
                    ZIndex((slot == 5) as i32),
                    BackgroundColor(Color::WHITE),
                    BorderColor::all(INK),
                ));
            }
        });
        // Announcements
        p.spawn(Node { width: percent(100), top: percent(18), flex_direction: FlexDirection::Column, align_items: AlignItems::Center, ..abs() }).with_children(|p| {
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
                Node { width: px(620), padding: UiRect::all(px(28)), row_gap: px(12), flex_direction: FlexDirection::Column, align_items: AlignItems::Center, border_radius: BorderRadius::all(px(26)), ..default() },
                BackgroundColor(INK),
            ))
            .with_children(|p| {
                p.spawn((Txt::PauseHead, txt(&a, "PAUSED", 56., HOT)));
                for (i, n) in ["Resume", "Restart", "Quit to menu"].iter().enumerate() {
                    p.spawn((Txt::PauseRow(i), txt(&a, *n, 36., Color::WHITE)));
                }
                p.spawn((
                    Hints(vec![(Btn::Gas, "Go"), (Btn::Brake, "Brake"), (Btn::Drift, "Drift, trick"), (Btn::Item, "Item"), (Btn::Look, "Look back"), (Btn::Pause, "Pause")], 18.),
                    Node { margin: UiRect::top(px(14)), flex_wrap: FlexWrap::Wrap, justify_content: JustifyContent::Center, column_gap: px(24), row_gap: px(10), ..default() },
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

#[allow(clippy::too_many_arguments)]
pub fn pause(
    mut c: Commands,
    ctl: Res<Controls>,
    dev: Res<Device>,
    mut race: ResMut<Race>,
    mut sel: ResMut<MenuSel>,
    mut time: ResMut<Time<Virtual>>,
    mut sfx: ResMut<SfxQueue>,
    mut next: ResMut<NextState<Screen>>,
    mut root: Query<&mut Visibility, With<PauseRoot>>,
    mut rows: Query<(&Txt, &mut TextColor, &mut Text)>,
) {
    let was = race.paused;
    if !race.paused {
        let lost = dev.lost;
        if (ctl.pause || lost) && race.done_t.is_none() {
            race.paused = true;
            sel.pause = 0;
            time.pause();
            sfx.play(Sfx::Move, 0.8);
            for (t, _, mut s) in &mut rows {
                if *t == Txt::PauseHead {
                    set_text(&mut s, if lost { "CONTROLLER LOST" } else { "PAUSED" });
                }
            }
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
                    c.run_system_cached(begin);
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
    if !was && !race.paused {
        return;
    }
    for mut v in &mut root {
        put(&mut v, if race.paused { Visibility::Inherited } else { Visibility::Hidden });
    }
    for (t, mut col, _) in &mut rows {
        if let Txt::PauseRow(i) = t {
            put(&mut col, TextColor(if *i == sel.pause { HOT } else { Color::WHITE }));
        }
    }
}

/// Text costs the most here, so each line changes only when what it says does.
#[allow(clippy::too_many_arguments, clippy::type_complexity)]
pub fn hud_update(
    race: Res<Race>,
    set: Res<Settings>,
    t: Res<Track>,
    a: Res<UiArt>,
    time: Res<Time>,
    karts: Query<(&Kart, Has<Player>)>,
    mut texts: Query<(&Txt, &mut Text, &mut TextColor, &mut UiTransform), Without<Blip>>,
    mut icons: Query<(&ItemIcon, &mut ImageNode, &mut Visibility)>,
    mut frames: Query<(&ItemFrame, &mut BorderColor, &mut Visibility, &mut UiTransform), (Without<ItemIcon>, Without<Txt>, Without<Blip>)>,
    mut blips: Query<(&Blip, &mut UiTransform, &mut BackgroundColor), Without<Txt>>,
    mut tick: Local<f32>,
) {
    let Some((k, _)) = karts.iter().find(|k| k.1) else { return };
    let lap = ((k.progress / t.len).floor() as i32 + 1).clamp(1, set.laps as i32);
    let rolling = k.roulette > 0.;
    *tick += time.delta_secs();
    let slow = *tick > 0.1;
    if slow {
        *tick = 0.;
    }
    for (id, mut s, mut col, mut tr) in &mut texts {
        match id {
            Txt::Pos => {
                if s.0.parse() != Ok(k.rank) {
                    set_text(&mut s, k.rank.to_string());
                    col.0 = place_col(k.rank);
                }
            }
            Txt::Suffix => {
                set_text(&mut s, ordinal(k.rank));
                put(&mut col, TextColor(place_col(k.rank)));
            }
            Txt::Lap if slow => set_text(&mut s, format!("LAP {lap}/{}", set.laps)),
            Txt::Time if slow => {
                let v = match k.finish {
                    Some(f) => clock(f),
                    None => format!("{}:{:04.1}", (race.clock.max(0.) / 60.) as u32, race.clock.max(0.) % 60.),
                };
                set_text(&mut s, v);
            }
            Txt::Speed if slow => set_text(&mut s, format!("{:.0} km/h", k.speed.abs() * 4.)),
            Txt::ItemName => set_text(&mut s, if rolling { "" } else { k.item.map_or("", |i| i.name()) }),
            Txt::ItemN => set_text(&mut s, if k.item_n > 1 && !rolling { ["x2", "x3"][(k.item_n as usize - 2).min(1)] } else { "" }),
            Txt::Center => {
                let c = race.clock;
                let beat = if c < 0. { -c - (-c).floor() } else { 1. - c };
                let (v, size, colour) = if k.finish.is_some() {
                    ("FINISH!", 0.92, HOT)
                } else if race.wrong_way > 0.8 {
                    ("WRONG WAY", 0.65, Color::srgb(1., 0.3, 0.25))
                } else if (-3. ..0.).contains(&c) {
                    let i = ((-c) as usize).min(2);
                    (["1", "2", "3"][i], 0.92 + 0.4 * beat, [HOT, Color::srgb(1., 0.55, 0.12), Color::srgb(1., 0.32, 0.2)][i])
                } else if (0. ..0.9).contains(&c) {
                    ("GO!", 1.15, Color::srgb(0.45, 1., 0.45))
                } else if race.lap_flash > 0. {
                    (if lap as usize == set.laps { "FINAL LAP" } else { ["LAP 2", "LAP 3", "LAP 4", "LAP 5", "LAP 6", "LAP 7", "LAP 8"][(lap as usize).clamp(2, 8) - 2] }, 0.65, Color::WHITE)
                } else {
                    ("", 1., Color::WHITE)
                };
                set_text(&mut s, v);
                put(&mut col, TextColor(colour));
                put(&mut tr, UiTransform::from_scale(Vec2::splat(size)));
            }
            Txt::Sub => {
                if k.finish.is_none() && race.lap_flash > 0. && race.wrong_way <= 0.8 {
                    set_text(&mut s, clock(race.last_lap));
                } else {
                    set_text(&mut s, if race.clock < -3. { t.def().name } else { "" });
                }
            }
            _ => {}
        }
    }
    let spin = |o: usize| Item::ALL[((time.elapsed_secs() * 14.) as usize + o) % Item::ALL.len()];
    let holding = k.item.is_some();
    let shown = [
        if rolling && !holding { Some(spin(0)) } else { k.item },
        if rolling && holding { Some(spin(3)) } else { k.spare },
        race.threat.map(|t| t.0),
    ];
    for (i, mut im, mut vis) in &mut icons {
        put(&mut vis, if shown[i.0].is_some() { Visibility::Inherited } else { Visibility::Hidden });
        if let Some(it) = shown[i.0] {
            let h = &a.icons[it as usize];
            if im.image != *h {
                im.image = h.clone();
            }
        }
    }
    for (i, mut b, mut vis, mut tr) in &mut frames {
        match i.0 {
            0 => put(&mut b, BorderColor::all(if holding { HOT } else { Color::srgba(1., 1., 1., 0.5) })),
            1 => put(&mut vis, if shown[1].is_some() { Visibility::Inherited } else { Visibility::Hidden }),
            _ => {
                put(&mut vis, if race.threat.is_some() { Visibility::Inherited } else { Visibility::Hidden });
                if let Some((_, gap)) = race.threat {
                    // Beats faster as it closes in
                    let near = 1. - (gap / 60.).clamp(0., 1.);
                    let beat = 0.5 + 0.5 * (time.elapsed_secs() * (9. + 16. * near)).sin();
                    put(&mut b, BorderColor::all(Color::srgb(1., 0.15 + 0.35 * beat, 0.12)));
                    put(&mut tr, UiTransform::from_scale(Vec2::splat(0.85 + 0.35 * near + 0.1 * beat)));
                }
            }
        }
    }
    let (mid, sc) = map_view(&t);
    for (b, mut tr, mut bg) in &mut blips {
        let Some((o, _)) = karts.iter().find(|k| k.0.slot == b.0) else { continue };
        put(&mut bg, BackgroundColor(rgb(o.build.paint())));
        let p = ((o.pos.xz() - mid) * sc + MAP / 2.) * 2.;
        // Half-pixel steps are plenty for a dot
        let p = p.round() / 2.;
        put(&mut tr, UiTransform::from_translation(Val2::px(p.x, p.y)));
    }
}

pub fn results(mut c: Commands, a: Res<UiArt>, race: Res<Race>, set: Res<Settings>, t: Res<Track>, q: Query<(&Kart, Has<Player>)>) {
    let mut list: Vec<_> = q.iter().collect();
    list.sort_by_key(|k| k.0.rank);
    let me = list.iter().find(|k| k.1).map_or(8, |k| k.0.rank);
    let leader = list.first().and_then(|k| k.0.finish).unwrap_or(race.clock);
    c.spawn((root(), DespawnOnExit(Screen::Results))).with_children(|p| {
        p.spawn((
            Node { left: px(60), top: px(38), width: px(560), padding: UiRect::all(px(26)), flex_direction: FlexDirection::Column, row_gap: px(6), border_radius: BorderRadius::all(px(26)), ..abs() },
            BackgroundColor(PANEL),
        ))
        .with_children(|p| {
            let head = match me {
                1 => "YOU WIN!",
                2 | 3 => "ON THE PODIUM!",
                _ => "RACE OVER",
            };
            p.spawn(txt(&a, head, 60., place_col(me)));
            p.spawn(txt(&a, t.def().name, 24., SOFT));
            for (k, mine) in &list {
                p.spawn((
                    Node { height: px(54), padding: UiRect::horizontal(px(16)), align_items: AlignItems::Center, column_gap: px(14), border_radius: BorderRadius::all(px(12)), ..default() },
                    BackgroundColor(if *mine { Color::srgba(1., 0.76, 0.1, 0.34) } else { FAINT }),
                ))
                .with_children(|p| {
                    p.spawn((txt(&a, k.rank.to_string(), 30., place_col(k.rank)), Node { width: px(26), ..default() }));
                    p.spawn((ImageNode::new(a.faces[k.racer].clone()), Node { width: px(50), height: px(50), ..default() }));
                    p.spawn((txt(&a, RACERS[k.racer].name, 28., Color::WHITE), Node { flex_grow: 1., ..default() }));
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
        hint_bar(p, vec![(Btn::Ok, "Race again"), (Btn::Back, "Menu")]);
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
