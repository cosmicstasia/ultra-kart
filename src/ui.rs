//! Menus, HUD, pause sheet and results. Laid out for 1280x800 and scaled from there.
mod setup;
use crate::{audio::*, battle::{self, Battle}, items::Item, kart::*, manner::Say, materials::texture, pad::*, race::*, racers::*, rays::Rays, track::*, tracks::{ARENAS, CUPS, def, slot}, trial::{self, MEDALS, Trial}, unlocks::{Fresh, Prize}, update::{State, Updates, VERSION}, util::*, view::{SCENES, STEPS, region}};
use bevy::{
    asset::RenderAssetUsages,
    image::{CompressedImageFormats, ImageSampler, ImageType},
    prelude::*,
};

#[derive(Resource)]
pub struct UiArt {
    font: Handle<Font>,
    display: Handle<Font>,
    places: Vec<Handle<Image>>,
    icons: Vec<Handle<Image>>,
    faces: Vec<Handle<Image>>,
    views: Vec<Handle<Image>>,
    logo: Handle<Image>,
    cups: Vec<Handle<Image>>,
    coin: Handle<Image>,
    burst: Handle<Image>,
    balloon: Handle<Image>,
    /// Cross, circle, square, triangle.
    shapes: Vec<Handle<Image>>,
}

/// Everything belonging to the current screen.
#[derive(Component)]
pub struct ScreenRoot;
#[derive(Component, Clone, Copy, PartialEq)]
pub enum Txt {
    // Garage
    How,
    Tally,
    // Race
    Lap,
    Time,
    Speed,
    Center,
    Sub,
    ItemN,
    Coins,
    /// Points in a battle: a player's own, and those of the kart in a grid slot.
    Points,
    Score(usize),
    Strike,
    /// A lap of a time trial, a ghost's time, and how far behind the ghost this is.
    Split(usize),
    Gap,
    PauseHead,
    PauseRow(usize),
    // Menus
    RowVal(usize),
    Name,
    Blurb,
    Best,
    /// Who is on a racer's card.
    Tag(usize),
    /// A place on the joining page, and what they are holding.
    Seat(usize),
    Held(usize),
    Trophy(usize),
    /// The time a medal takes, and what the ghost drives.
    Goal(usize),
    Ghost,
    /// The name of a race in the cup being looked at.
    Stop(usize),
    /// How a new version of the game is coming along.
    News,
    // Always there
    Toast,
    Fps,
    /// Says that the tracks are mirrored.
    Mirror,
}
/// A line or cell that can be selected.
/// Which player a piece of the race display belongs to.
#[derive(Component)]
pub struct Of(usize);
#[derive(Component)]
pub struct Row(usize);
#[derive(Component)]
pub struct Cell(usize);
/// A picture of a race in the cup being looked at.
#[derive(Component)]
pub struct View(usize);
/// A picture of a track, turned over when tracks are mirrored.
#[derive(Component)]
pub struct Flips;
/// The medal won on a track, on its picture.
#[derive(Component)]
pub struct Won(usize);
#[derive(Component)]
pub struct Swatch(usize);
#[derive(Component)]
pub struct Palette;
/// What a locked part takes to win, and how far along that is.
#[derive(Component)]
pub struct Prized;
#[derive(Component)]
pub struct Headway;
/// The moving part of the garage's scroll bar.
#[derive(Component)]
pub struct Thumb;
/// Rows of the garage on view at once.
const SHOWN: usize = 7;
#[derive(Component)]
pub struct Chip(usize);
#[derive(Component)]
pub struct Stat(usize);
/// 0 is the item in hand, 1 the one behind it, 2 the warning.
#[derive(Component)]
pub struct ItemIcon(usize);
#[derive(Component)]
pub struct ItemFrame(usize);
/// The kart in this grid slot, on the little map.
#[derive(Component)]
pub struct Blip(usize);
/// The same, in the running order down the side.
#[derive(Component)]
pub struct Rank(usize);
/// Parts of the race display that move.
#[derive(Component, Clone, Copy, PartialEq)]
pub enum Dial {
    Place,
    /// How fast the kart is going, and what is feeding it.
    Speed,
    /// A light for each colour of drift.
    Spark(usize),
    /// A coin that jumps when one is picked up.
    Coin,
    /// One of the balloons a player may have.
    Balloon(usize),
    /// The news that an item landed: the card, a burst behind, the victim and what hit them.
    Card,
    Burst,
    Victim,
    Weapon,
}
/// Shown while racing, and while looking round the track.
#[derive(Component)]
pub struct RaceView(bool);
/// Darkens the cuts between views.
#[derive(Component)]
pub struct Curtain;
#[derive(Component)]
pub struct PauseRoot;
#[derive(Component)]
pub struct ToastBox;

/// Button prompts, redrawn whenever the controls change hands.
#[derive(Component)]
pub struct Hints(Vec<(Btn, &'static str)>, f32);
#[derive(Component)]
pub struct PadHints;
/// The card about a new version, and the part of it that offers a restart.
#[derive(Component)]
pub struct News;
#[derive(Component)]
pub struct Offer;

#[derive(Clone, Copy, PartialEq, Eq, Debug, Default)]
pub enum Page {
    #[default]
    Title,
    Join,
    Racer,
    Setup,
    Garage,
    Cup,
    Track,
    Arena,
    Options,
    Credits,
}

#[derive(Resource, Default)]
pub struct MenuSel {
    pub page: Page,
    built: Option<Page>,
    row: usize,
    pause: usize,
    /// The player whose racer is in the showroom and garage.
    pub focus: usize,
    /// First row of the garage on view.
    top: usize,
    ready: [bool; MAX_PLAYERS],
    parts: [usize; MAX_PLAYERS],
    /// Choosing a cup rather than one race.
    grand_prix: bool,
    /// Choosing where to race ghosts.
    trial: bool,
    /// Choosing where to have a battle.
    battle: bool,
    cup: usize,
    /// Each player's kart as it was before they came to a part they have yet to win.
    safe: [Option<Build>; MAX_PLAYERS],
    /// Which sheet of the results is up: this race, or the cup so far.
    sheet: usize,
    /// When the page was put up.
    since: f32,
    /// Frames since the race was asked for, while the loading card is up.
    start: Option<u32>,
}

impl MenuSel {
    /// Try the next choice for a part. Ones that have yet to be won can be looked at, but not kept.
    fn swap(&mut self, set: &mut Settings, player: usize, part: usize, by: i32) {
        let r = set.racers[player];
        if set.wants(&set.builds[r]).is_none() {
            self.safe[player] = Some(set.builds[r]);
        }
        set.builds[r].cycle(part, by);
    }
    /// Put back the last kart that was all the player's own.
    fn settle(&mut self, set: &mut Settings, player: usize) {
        let r = set.racers[player];
        if set.wants(&set.builds[r]).is_some() {
            set.builds[r] = self.safe[player].unwrap_or(RACERS[r].build);
        }
    }
    /// Whether the loading card is up.
    pub fn leaving(&self) -> bool {
        self.start.is_some()
    }
}

const INK: Color = Color::srgb(0.055, 0.065, 0.12);
const PANEL: Color = Color::srgba(0.055, 0.065, 0.12, 0.84);
const HOT: Color = Color::srgb(1., 0.76, 0.1);
const SOFT: Color = Color::srgb(0.72, 0.78, 0.9);
const FAINT: Color = Color::srgba(1., 1., 1., 0.07);
const TITLE: [&str; 8] = ["GRAND PRIX", "SINGLE RACE", "TIME TRIAL", "BATTLE", "SPLIT SCREEN", "GARAGE", "OPTIONS", "QUIT"];
/// Player colours, as used on cards and name tags.
const PLAYER: [u32; MAX_PLAYERS] = [0xFFC21A, 0x3FC1FF, 0xFF5FA2, 0x6BE36B];
/// Racer cards per row.
const COLS: usize = 4;
const OPTIONS: [&str; 11] = ["GRAPHICS", "RESOLUTION", "MUSIC", "RACER VOICES", "BUTTON LABELS", "RUMBLE", "DRIFT ASSIST", "TWO-PLAYER SPLIT", "FRAME RATE", "UPDATES", "CREDITS"];
const RULES: [&str; 3] = ["CLASS", "RIVALS", "LAPS"];
const TRIAL_RULES: [&str; 2] = ["CLASS", "GHOST"];
const BATTLE_RULES: [&str; 2] = ["TIME", "RIVALS"];
const STATS: [&str; 5] = ["SPEED", "ACCEL", "HANDLING", "WEIGHT", "OFF-ROAD"];
const MAP: f32 = 170.;

macro_rules! png {
    ($dir:literal, $($n:literal)*) => { [$(include_bytes!(concat!("../assets/", $dir, "/", $n, ".png")).as_slice()),*] };
}

pub fn setup(mut c: Commands, mut fonts: ResMut<Assets<Font>>, mut im: ResMut<Assets<Image>>) {
    let font = fonts.add(Font::from_bytes(include_bytes!("fonts/BarlowSemiCondensed-Bold.ttf").to_vec()));
    let display = fonts.add(Font::from_bytes(include_bytes!("fonts/BarlowSemiCondensed-ExtraBoldItalic.ttf").to_vec()));
    let places: [&[u8]; FIELD] = png!("places", "1" "2" "3" "4" "5" "6" "7" "8");
    // In the order of Item::ALL, RACERS, TRACKS then ARENAS, and CUPS
    let icons = png!("icons", "turbo" "triple" "disc" "seeker" "goo" "shield" "pulse" "overdrive" "blades" "hook" "decoy" "phantom" "swarm" "twister" "coin" "comet" "bass");
    let faces = png!("portraits", "ferris" "tux" "gopher" "konqi" "zero" "godette" "gnu" "wilber" "duke" "suzanne" "fennick" "cog" "zib" "lottie" "finley" "trixie");
    let views = png!("tracks", "0" "1" "2" "3" "4" "5" "6" "7" "8" "9" "10" "11" "12" "13" "14" "15" "16" "17" "18" "19" "20" "21" "22" "23" "24" "25" "26" "27" "28" "29" "30" "31" "32");
    let cups = png!("cups", "kernel" "compiler" "terminal" "daemon" "patch" "socket" "cluster" "root");
    let all: Vec<&[u8]> = icons.into_iter().chain(faces).chain(views).chain(cups).chain(places).chain([include_bytes!("../assets/icons/onecoin.png").as_slice(), include_bytes!("../assets/logo.png").as_slice()]).collect();
    let mut all = par(all.len(), |i| {
        Image::from_buffer(all[i], ImageType::Extension("png"), CompressedImageFormats::NONE, true, ImageSampler::linear(), RenderAssetUsages::RENDER_WORLD)
            .expect("built-in picture")
    })
    .into_iter()
    .map(|i| im.add(i))
    .collect::<Vec<_>>();
    let logo = all.pop().expect("the logo is last");
    let coin = all.pop().expect("and the coin before it");
    let burst = im.add(burst());
    let balloon = im.add(balloon());
    let places = all.split_off(all.len() - FIELD);
    let cups = all.split_off(icons.len() + faces.len() + views.len());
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
    c.insert_resource(UiArt { font, display, places, icons: all, faces, views, logo, cups, coin, burst, balloon, shapes });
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

/// A comic-book burst with a soft edge, pale in the middle.
fn burst() -> Image {
    const N: usize = 256;
    texture(N, N, true, |x, y| {
        let p = Vec2::new(x as f32 + 0.5, y as f32 + 0.5) / N as f32 * 2. - 1.;
        let a = p.to_angle() / std::f32::consts::TAU * 13.;
        let spike = (a - a.floor() - 0.5).abs() * 2.;
        let long = 0.9 + 0.08 * (a.floor() * 2.4).sin();
        let edge = mix(0.60, long, spike);
        let (r, d) = (p.length(), 0.03);
        let (ink, fill, core) = (smooth(edge, edge - d, r), smooth(edge - 0.07, edge - 0.07 - d, r), smooth(edge - 0.10, 0.1, r));
        [mix(0.05, 1., fill), mix(0.05, mix(0.45, 0.95, core), fill), mix(0.1, mix(0.05, 0.6, core), fill), ink]
    })
}

/// A white balloon to be tinted, with its knot and a glint.
fn balloon() -> Image {
    const N: usize = 96;
    texture(N, N, true, |x, y| {
        let p = Vec2::new(x as f32 + 0.5, y as f32 + 0.5) / N as f32 * 2. - 1.;
        // Narrower towards the knot
        let q = Vec2::new(p.x / (0.66 - 0.16 * smooth(-0.1, 0.75, p.y)), (p.y + 0.12) / 0.8);
        let body = q.length();
        let knot = (p.x.abs() - 0.04 - (p.y - 0.68) * 0.55).max((p.y - 0.79).abs() - 0.11);
        let d = ((body - 1.) * 0.6).min(knot);
        let glint = smooth(0.2, 0.12, (p - Vec2::new(-0.24, -0.46)).length());
        let v = mix(0.8, 1., smooth(1., 0.2, body));
        let edge = smooth(-0.02, -0.09, d);
        let v = mix(0.12, mix(v * 0.86, 1., glint), edge);
        [v, v, v, smooth(0.02, -0.02, d)]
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
    text(if size >= 36. { &a.display } else { &a.font }, s, size, col)
}
fn abs() -> Node {
    Node { position_type: PositionType::Absolute, ..default() }
}
fn root() -> impl Bundle {
    (ScreenRoot, Node { width: percent(100), height: percent(100), ..abs() })
}

pub fn clear(mut c: Commands, q: Query<Entity, With<ScreenRoot>>) {
    for e in &q {
        c.entity(e).try_despawn();
    }
}

/// Fill in button prompts, and refill them when the player picks up something else.
pub fn hints(mut c: Commands, dev: Res<Device>, a: Res<UiArt>, q: Query<(Entity, Ref<Hints>, Has<PadHints>)>, mut last: Local<Style>) {
    let swapped = *last != dev.style;
    *last = dev.style;
    for (e, h, pad) in &q {
        if !swapped && !h.is_added() {
            continue;
        }
        let size = h.1;
        c.entity(e).despawn_related::<Children>().with_children(|p| {
            for (b, what) in &h.0 {
                p.spawn(Node { align_items: AlignItems::Center, column_gap: px(size * 0.4), ..default() }).with_children(|p| {
                    let face = [Btn::Ok, Btn::Back, Btn::Alt, Btn::Alt2].iter().position(|x| x == b).or((*b == Btn::Look).then_some(3));
                    let side = px(size * 1.5);
                    let style = if pad && dev.style == Style::Keys { Style::Xbox } else { dev.style };
                    match (style, face) {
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

/// A closed padlock.
fn padlock(p: &mut ChildSpawnerCommands, size: f32, col: Color) {
    p.spawn(Node { width: px(size * 0.8), height: px(size), flex_direction: FlexDirection::Column, align_items: AlignItems::Center, flex_shrink: 0., ..default() }).with_children(|p| {
        let r = size * 0.27;
        p.spawn((
            Node { width: px(r * 2.), height: px(size * 0.48), border: UiRect { left: px(size * 0.1), right: px(size * 0.1), top: px(size * 0.1), bottom: px(0) }, border_radius: BorderRadius::top(px(r)), ..default() },
            BorderColor::all(col),
        ));
        p.spawn((
            Node { width: px(size * 0.8), height: px(size * 0.54), margin: UiRect::top(px(-size * 0.02)), justify_content: JustifyContent::Center, align_items: AlignItems::Center, border_radius: BorderRadius::all(px(size * 0.12)), ..default() },
            BackgroundColor(col),
        ))
        .with_child((Node { width: px(size * 0.12), height: px(size * 0.22), border_radius: BorderRadius::MAX, ..default() }, BackgroundColor(INK)));
    });
}
/// What was just won, down the right of the screen.
fn winnings(p: &mut ChildSpawnerCommands, a: &UiArt, won: &[&Prize]) {
    if won.is_empty() {
        return;
    }
    p.spawn((Node { right: px(44), top: px(48), width: px(400), padding: UiRect::axes(px(24), px(18)), flex_direction: FlexDirection::Column, row_gap: px(8), border_radius: BorderRadius::all(px(22)), ..abs() }, BackgroundColor(PANEL))).with_children(|p| {
        p.spawn(txt(a, if won.len() > 1 { "NEW PARTS!" } else { "NEW PART!" }, 44., HOT));
        for w in won {
            p.spawn((Node { padding: UiRect::axes(px(16), px(9)), border_radius: BorderRadius::all(px(12)), ..default() }, BackgroundColor(FAINT))).with_child(txt(a, w.name(), 28., Color::WHITE));
        }
    });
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
    line(p, a, i, name, chip, 52.);
}
fn line(p: &mut ChildSpawnerCommands, a: &UiArt, i: usize, name: &str, chip: bool, high: f32) {
    p.spawn((
        Row(i),
        Node {
            height: px(high),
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
fn build_page(c: &mut Commands, a: &UiArt, sel: &MenuSel, set: &Settings, dev: &Device, karts: &crate::visual::KartArt, trial: &Trial) {
    let page = sel.page;
    c.spawn(root()).with_children(|p| {
        let column = |top: f32, w: f32| Node { flex_direction: FlexDirection::Column, left: px(52), top: px(top), width: px(w), ..abs() };
        let head = |p: &mut ChildSpawnerCommands, s: &str| {
            p.spawn((txt(a, s, 54., Color::WHITE), Node { left: px(52), top: px(36), ..abs() }));
        };
        match page {
            Page::Title => {
                wash(p, 620.);
                p.spawn((ImageNode::new(a.logo.clone()), Node { left: px(8), top: px(18), width: px(500), height: px(280), ..abs() }));
                p.spawn(column(312., 420.)).with_children(|p| {
                    for (i, n) in TITLE.iter().enumerate() {
                        p.spawn((
                            Row(i),
                            Node {
                                height: px(48),
                                margin: UiRect::bottom(px(6)),
                                padding: UiRect::horizontal(px(24)),
                                align_items: AlignItems::Center,
                                border_radius: BorderRadius::all(px(16)),
                                ..default()
                            },
                            BackgroundColor(FAINT),
                        ))
                        .with_children(|p| {
                            p.spawn((txt(a, *n, 29., Color::WHITE), Node { flex_grow: 1., ..default() }));
                            p.spawn((Txt::RowVal(i), txt(a, "", 24., HOT)));
                        });
                    }
                });
                p.spawn((
                    News,
                    Visibility::Hidden,
                    Node { right: px(44), top: px(36), padding: UiRect::axes(px(22), px(14)), flex_direction: FlexDirection::Column, row_gap: px(8), max_width: px(440), border_radius: BorderRadius::all(px(18)), ..abs() },
                    BackgroundColor(PANEL),
                ))
                .with_children(|p| {
                    p.spawn((Txt::News, txt(a, "", 24., Color::WHITE)));
                    p.spawn((Offer, Hints(vec![(Btn::Alt, "Restart to update")], 20.), Node::default()));
                });
                hint_bar(p, vec![(Btn::Nav, "Choose"), (Btn::Ok, "Select")]);
            }
            Page::Join => {
                p.spawn((Node { width: percent(100), height: percent(100), ..abs() }, BackgroundColor(Color::srgba(0.04, 0.05, 0.11, 0.8))));
                head(p, "WHO IS PLAYING?");
                p.spawn(Node { left: px(52), top: px(150), column_gap: px(20), ..abs() }).with_children(|p| {
                    for i in 0..MAX_PLAYERS {
                        p.spawn((
                            Cell(i),
                            Node { width: px(279), height: px(360), border: UiRect::all(px(4)), flex_direction: FlexDirection::Column, align_items: AlignItems::Center, justify_content: JustifyContent::Center, row_gap: px(14), border_radius: BorderRadius::all(px(22)), ..default() },
                            BackgroundColor(PANEL),
                            BorderColor::all(Color::NONE),
                        ))
                        .with_children(|p| {
                            p.spawn((Txt::Seat(i), txt(a, "", 72., rgb(PLAYER[i]))));
                            p.spawn((Txt::Held(i), txt(a, "", 24., Color::WHITE), TextLayout::justify(Justify::Center), Node { max_width: px(240), ..default() }));
                        });
                    }
                });
                p.spawn((Txt::Blurb, txt(a, "", 26., SOFT), Node { left: px(56), top: px(545), width: px(1150), ..abs() }));
                hint_bar(p, vec![(Btn::Ok, "Join, then start"), (Btn::Back, "Leave")]);
            }
            Page::Racer => {
                wash(p, 860.);
                head(p, "PICK YOUR RACER");
                let rows = CAST.div_ceil(COLS) as f32;
                let high = ((586. - 10. * (rows - 1.)) / rows).min(174.);
                p.spawn(Node { left: px(52), top: px(112), width: px(580), flex_wrap: FlexWrap::Wrap, column_gap: px(12), row_gap: px(10), ..abs() }).with_children(|p| {
                    for (i, r) in RACERS.iter().enumerate() {
                        let col = rgb(COLOURS[r.build.0[PAINT] as usize].1).to_srgba();
                        p.spawn((
                            Cell(i),
                            Node { width: px(134), height: px(high), border: UiRect::all(px(4)), flex_direction: FlexDirection::Column, align_items: AlignItems::Center, justify_content: JustifyContent::Center, border_radius: BorderRadius::all(px(18)), ..default() },
                            BackgroundColor(Color::srgba(col.red * 0.75, col.green * 0.75, col.blue * 0.75, 0.55)),
                            BorderColor::all(Color::NONE),
                        ))
                        .with_children(|p| {
                            p.spawn((ImageNode::new(a.faces[i].clone()), Node { width: px(high - 42.), height: px(high - 42.), ..default() }));
                            p.spawn(txt(a, r.name, 21., Color::WHITE));
                            p.spawn((Txt::Tag(i), txt(a, "", 22., HOT), Node { left: px(6), top: px(2), ..abs() }));
                        });
                    }
                });
                stat_panel(p, a);
                hint_bar(p, vec![(Btn::Ok, "Choose racer"), (Btn::Back, "Back")]);
            }
            Page::Setup => setup::show(p, a, sel, set, dev, karts, trial),
            Page::Cup => {
                p.spawn((Node { width: percent(100), height: percent(100), ..abs() }, BackgroundColor(Color::srgba(0.04, 0.05, 0.11, 0.72))));
                head(p, "PICK A CUP");
                p.spawn((Txt::Mirror, txt(a, "", 40., HOT), Node { right: px(52), top: px(46), ..abs() }));
                p.spawn(Node { left: px(52), top: px(122), width: px(1180), flex_wrap: FlexWrap::Wrap, column_gap: px(12), row_gap: px(12), ..abs() }).with_children(|p| {
                    for (i, cup) in CUPS.iter().enumerate() {
                        p.spawn((
                            Cell(i),
                            Node { width: px(285), height: px(112), padding: UiRect::axes(px(8), px(4)), column_gap: px(8), border: UiRect::all(px(4)), align_items: AlignItems::Center, border_radius: BorderRadius::all(px(20)), ..default() },
                            BackgroundColor(PANEL),
                            BorderColor::all(Color::NONE),
                        ))
                        .with_children(|p| {
                            p.spawn((ImageNode::new(a.cups[i].clone()), Node { width: px(96), height: px(96), ..default() }));
                            p.spawn(Node { flex_direction: FlexDirection::Column, ..default() }).with_children(|p| {
                                p.spawn(txt(a, cup.name, 25., Color::WHITE));
                                p.spawn((Txt::Trophy(i), txt(a, "", 19., SOFT)));
                            });
                        });
                    }
                });
                // The four races of the cup being looked at
                p.spawn(Node { left: px(52), top: px(372), column_gap: px(12), ..abs() }).with_children(|p| {
                    for i in 0..4 {
                        p.spawn(Node { width: px(285), flex_direction: FlexDirection::Column, row_gap: px(4), ..default() }).with_children(|p| {
                            p.spawn((View(i), Flips, ImageNode::default(), Node { width: px(285), height: px(181), border_radius: BorderRadius::all(px(14)), ..default() }));
                            p.spawn((Txt::Stop(i), txt(a, "", 22., Color::WHITE)));
                        });
                    }
                });
                p.spawn(Node { flex_direction: FlexDirection::Row, column_gap: px(16), ..column(620., 780.) }).with_children(|p| {
                    for (i, n) in RULES[..2].iter().enumerate() {
                        p.spawn(Node { width: px(382), flex_direction: FlexDirection::Column, ..default() }).with_children(|p| row(p, a, i + 1, n, false));
                    }
                });
                hint_bar(p, vec![(Btn::Nav, "Choose"), (Btn::Alt, "Mirror"), (Btn::Ok, "Start"), (Btn::Back, "Back")]);
            }
            Page::Garage => {
                wash(p, 760.);
                head(p, "GARAGE");
                p.spawn(column(118., 480.)).with_children(|p| {
                    for (i, (n, _)) in SLOTS.iter().enumerate() {
                        row(p, a, i, n, [PAINT, TRIM, RIMS, GLOW].contains(&i));
                    }
                    p.spawn((Txt::Best, txt(a, "", 22., SOFT), Node { margin: UiRect::new(px(4), px(0), px(12), px(0)), ..default() }));
                });
                // How far down the list this is
                p.spawn((Node { left: px(36), top: px(118), width: px(6), height: px(59. * SHOWN as f32 - 7.), border_radius: BorderRadius::MAX, ..abs() }, BackgroundColor(FAINT)))
                    .with_child((Thumb, Node { width: percent(100), height: percent(100. * SHOWN as f32 / SLOTS.len() as f32), border_radius: BorderRadius::MAX, ..abs() }, BackgroundColor(HOT)));
                p.spawn((Palette, Visibility::Hidden, Node { left: px(52), top: px(542), width: px(480), flex_wrap: FlexWrap::Wrap, column_gap: px(6), row_gap: px(8), ..abs() })).with_children(|p| {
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
                p.spawn((
                    Prized,
                    Visibility::Hidden,
                    Node { left: px(52), top: px(596), width: px(480), padding: UiRect::axes(px(20), px(16)), column_gap: px(18), align_items: AlignItems::Center, border_radius: BorderRadius::all(px(18)), ..abs() },
                    BackgroundColor(PANEL),
                ))
                .with_children(|p| {
                    padlock(p, 40., HOT);
                    p.spawn(Node { flex_direction: FlexDirection::Column, flex_grow: 1., row_gap: px(8), ..default() }).with_children(|p| {
                        p.spawn((Txt::How, txt(a, "", 26., Color::WHITE)));
                        p.spawn((Node { height: px(10), border_radius: BorderRadius::MAX, overflow: Overflow::clip(), ..default() }, BackgroundColor(Color::srgba(1., 1., 1., 0.14))))
                            .with_child((Headway, Node { height: percent(100), width: percent(0), border_radius: BorderRadius::MAX, ..default() }, BackgroundColor(HOT)));
                    });
                    p.spawn((Txt::Tally, txt(a, "", 26., SOFT)));
                });
                hint_bar(p, vec![(Btn::Alt, "Random"), (Btn::Alt2, "Reset"), (Btn::Turn, "Turn"), (Btn::Back, "Done")]);
            }
            Page::Track => {
                p.spawn((Node { width: percent(100), height: percent(100), ..abs() }, BackgroundColor(Color::srgba(0.04, 0.05, 0.11, 0.72))));
                head(p, if sel.trial { "TIME TRIAL" } else { "PICK A TRACK" });
                p.spawn((Txt::Mirror, txt(a, "", 40., HOT), Node { right: px(52), top: px(30), ..abs() }));
                // A column for each cup
                p.spawn(Node { left: px(44), top: px(96), column_gap: px(8), ..abs() }).with_children(|p| {
                    for (n, cup) in CUPS.iter().enumerate() {
                        p.spawn(Node { flex_direction: FlexDirection::Column, align_items: AlignItems::Center, row_gap: px(6), ..default() }).with_children(|p| {
                            p.spawn((ImageNode::new(a.cups[n].clone()), Node { width: px(58), height: px(58), margin: UiRect::bottom(px(-4)), ..default() }));
                            for t in cup.tracks {
                                p.spawn((
                                    Cell(t),
                                    Node { width: px(142), height: px(93), border: UiRect::all(px(4)), border_radius: BorderRadius::all(px(14)), overflow: Overflow::clip(), ..default() },
                                    BackgroundColor(INK),
                                    BorderColor::all(Color::NONE),
                                ))
                                .with_children(|p| {
                                    p.spawn((Flips, ImageNode::new(a.views[t].clone()), Node { width: percent(100), height: percent(100), border_radius: BorderRadius::all(px(10)), ..default() }));
                                    if sel.trial {
                                        p.spawn((Won(t), Visibility::Hidden, Node { right: px(5), top: px(5), position_type: PositionType::Absolute, ..medal_node(24.) }, medal_look(0)));
                                    }
                                });
                            }
                        });
                    }
                });
                p.spawn(column(552., 660.)).with_children(|p| {
                    p.spawn((Txt::Name, txt(a, "", 50., HOT)));
                    p.spawn((Txt::Blurb, txt(a, "", 23., Color::WHITE)));
                    p.spawn((Txt::Best, txt(a, "", 21., SOFT), Node { margin: UiRect::top(px(4)), ..default() }));
                    if sel.trial {
                        p.spawn(Node { margin: UiRect::top(px(9)), column_gap: px(30), ..default() }).with_children(|p| {
                            for i in 0..3 {
                                p.spawn(Node { align_items: AlignItems::Center, column_gap: px(9), ..default() }).with_children(|p| {
                                    p.spawn((medal_node(24.), medal_look(i)));
                                    p.spawn((Txt::Goal(i), txt(a, "", 24., Color::WHITE)));
                                });
                            }
                        });
                    }
                });
                p.spawn(Node { left: px(748), ..column(553., 480.) }).with_children(|p| {
                    for (i, n) in if sel.trial { &TRIAL_RULES[..] } else { &RULES[..] }.iter().enumerate() {
                        row(p, a, i + 1, n, false);
                    }
                    if sel.trial {
                        p.spawn((Txt::Ghost, txt(a, "", 20., SOFT), Node { margin: UiRect::left(px(6)), ..default() }));
                    }
                });
                hint_bar(p, vec![(Btn::Nav, "Choose"), (Btn::Alt, "Mirror"), (Btn::Ok, if sel.trial { "Start" } else { "Start race" }), (Btn::Back, "Back")]);
            }
            Page::Arena => {
                p.spawn((Node { width: percent(100), height: percent(100), ..abs() }, BackgroundColor(Color::srgba(0.04, 0.05, 0.11, 0.72))));
                head(p, "BATTLE");
                p.spawn((ImageNode::new(a.views[TRACKS.len()].clone()), Node { left: px(52), top: px(120), width: px(704), height: px(440), border: UiRect::all(px(4)), border_radius: BorderRadius::all(px(26)), ..abs() }, BorderColor::all(HOT)));
                p.spawn(column(578., 704.)).with_children(|p| {
                    p.spawn(txt(a, ARENAS[0].name, 50., HOT));
                    p.spawn(txt(a, ARENAS[0].blurb, 23., Color::WHITE));
                });
                p.spawn(Node { left: px(792), ..column(120., 436.) }).with_children(|p| {
                    for (i, n) in BATTLE_RULES.iter().enumerate() {
                        row(p, a, i, n, false);
                    }
                });
                hint_bar(p, vec![(Btn::Nav, "Choose"), (Btn::Ok, "Start"), (Btn::Back, "Back")]);
            }
            Page::Credits => {
                p.spawn((Node { width: percent(100), height: percent(100), ..abs() }, BackgroundColor(Color::srgba(0.04, 0.05, 0.11, 0.88))));
                head(p, "THE MASCOTS");
                p.spawn(column(116., 1176.)).with_children(|p| {
                    for (who, project, by) in CREDITS {
                        let i = RACERS.iter().position(|r| r.name == who).unwrap_or(0);
                        p.spawn(Node { height: px(48), align_items: AlignItems::Center, column_gap: px(16), ..default() }).with_children(|p| {
                            p.spawn((ImageNode::new(a.faces[i].clone()), Node { width: px(46), height: px(46), ..default() }));
                            p.spawn((txt(a, who, 24., HOT), Node { width: px(120), ..default() }));
                            p.spawn((txt(a, project, 22., Color::WHITE), Node { width: px(120), ..default() }));
                            p.spawn(txt(a, by, 21., SOFT));
                        });
                    }
                    p.spawn((txt(a, "Remodelled in 3D for this game. Their projects do not sponsor or endorse it. Ultra Kart is free software under the GNU GPL, version 3 or later. Fonts by the Barlow and Lilita One projects, SIL Open Font License.", 19., SOFT), Node { margin: UiRect::top(px(12)), max_width: px(1140), ..default() }));
                });
                hint_bar(p, vec![(Btn::Back, "Back")]);
            }
            Page::Options => {
                wash(p, 860.);
                head(p, "OPTIONS");
                p.spawn(column(116., 580.)).with_children(|p| {
                    for (i, n) in OPTIONS.iter().enumerate() {
                        line(p, a, i, n, false, 47.);
                    }
                    p.spawn((Txt::Blurb, txt(a, "", 22., SOFT), Node { margin: UiRect::new(px(4), px(0), px(14), px(0)), ..default() }));
                });
                hint_bar(p, vec![(Btn::Nav, "Change"), (Btn::Back, "Done")]);
            }
        }
    });
}

/// The card shown while a track is being built.
fn loading(c: &mut Commands, a: &UiArt, track: usize, cup: &Cup, flip: bool) {
    c.spawn((
        ScreenRoot,
        GlobalZIndex(50),
        Node { width: percent(100), height: percent(100), flex_direction: FlexDirection::Column, align_items: AlignItems::Center, justify_content: JustifyContent::Center, row_gap: px(16), ..abs() },
        BackgroundColor(INK),
    ))
    .with_children(|p| {
        p.spawn((ImageNode { flip_x: flip, ..ImageNode::new(a.views[track].clone()) }, Node { width: px(550), height: px(350), border_radius: BorderRadius::all(px(26)), ..default() }));
        p.spawn(txt(a, def(track).name, 64., HOT));
        let line = cup.id.map_or("Warming up the tires...".into(), |i| format!("{}   Race {} of 4", CUPS[i].name, cup.round + 1));
        p.spawn(txt(a, line, 26., SOFT));
    });
}

pub fn enter_menu(mut sel: ResMut<MenuSel>, mut trial: ResMut<Trial>, mut battle: ResMut<Battle>, mut fresh: ResMut<Fresh>, mut dev: ResMut<Device>) {
    // Won before there were prizes, or with nowhere else to say so
    let won = std::mem::take(&mut fresh.0);
    match won[..] {
        [] => {}
        [p] => dev.toast = Some((format!("New in the garage: {}", p.name()), 5.)),
        _ => dev.toast = Some((format!("{} new parts in the garage", won.len()), 5.)),
    }
    trial.on = false;
    battle.on = false;
    sel.built = None;
    sel.start = None;
    // Leaving a race leads back to choosing the next one
    if !matches!(sel.page, Page::Track | Page::Cup | Page::Arena | Page::Setup) {
        sel.page = Page::Title;
        sel.row = 0;
    }
}

/// Put up the loading card, build the track behind it, then go racing.
pub fn launch(
    mut c: Commands,
    a: Res<UiArt>,
    set: Res<Settings>,
    (cup, battle): (Res<Cup>, Res<Battle>),
    mut sel: ResMut<MenuSel>,
    mut loaded: ResMut<Loaded>,
    mut next: ResMut<NextState<Screen>>,
) {
    let Some(n) = sel.start else { return };
    sel.start = Some(n + 1);
    let place = if battle.on { TRACKS.len() + battle.arena } else { set.track };
    match n + 1 {
        1 => loading(&mut c, &a, place, &cup, set.mirror && !battle.on),
        // By now the card is on screen
        4 => loaded.want = place,
        n if n > 4 && loaded.now == Some(place) => {
            sel.start = None;
            next.set(Screen::Race);
        }
        _ => {}
    }
}

#[allow(clippy::too_many_arguments, clippy::type_complexity)]
pub fn menu(
    mut c: Commands,
    a: Res<UiArt>,
    ctl: Res<Controls>,
    time: Res<Time<Real>>,
    mut dev: ResMut<Device>,
    mut cup: ResMut<Cup>,
    mut race: ResMut<Race>,
    mut sel: ResMut<MenuSel>,
    mut set: ResMut<Settings>,
    mut sfx: ResMut<SfxQueue>,
    mut quit: MessageWriter<AppExit>,
    roots: Query<Entity, With<ScreenRoot>>,
    karts: Res<crate::visual::KartArt>,
    (mut trial, mut battle, updates): (ResMut<Trial>, ResMut<Battle>, Res<Updates>),
) {
    if sel.start.is_some() {
        return;
    }
    let (x, y) = (ctl.menu.x, ctl.menu.y);
    let cyc = |v: usize, by: i32, n: usize| (v as i32 + by).rem_euclid(n as i32) as usize;
    let mut go = None;
    let old = (sel.row, set.racers, set.track, sel.cup);
    if ctl.alt && matches!(sel.page, Page::Cup | Page::Track) {
        set.mirror ^= true;
        sfx.play(Sfx::Pickup, 0.6);
    }
    match sel.page {
        Page::Title => {
            sel.row = cyc(sel.row, y, TITLE.len());
            if ctl.alt && matches!(updates.state(), State::Ready(_)) {
                set.save();
                updates.restart();
                quit.write(AppExit::Success);
            } else if ctl.ok {
                sel.focus = 0;
                match sel.row {
                    n @ (0..=3) => {
                        (sel.grand_prix, sel.trial, sel.battle) = (n == 0, n == 2, n == 3);
                        if sel.trial {
                            // One at a time, with any controller
                            set.humans = 1;
                            dev.seats.clear();
                            trial.find_friends();
                        }
                        go = Some(Page::Racer);
                    }
                    4 => {
                        (sel.grand_prix, sel.trial, sel.battle) = (false, false, false);
                        // Whoever opened the page is in already
                        let first = dev.pressed_ok.first().copied();
                        dev.seats = first.into_iter().collect();
                        set.humans = 1;
                        go = Some(Page::Join);
                    }
                    5 => {
                        go = Some(Page::Garage);
                    }
                    6 => go = Some(Page::Options),
                    _ => {
                        set.save();
                        quit.write(AppExit::Success);
                    }
                }
            }
        }
        Page::Join => {
            for s in dev.pressed_ok.clone() {
                if dev.seats.contains(&s) {
                    if dev.seats.len() > 1 {
                        go = Some(Page::Title);
                    }
                } else if dev.seats.len() < MAX_PLAYERS {
                    dev.seats.push(s);
                    sfx.play(Sfx::Ready, 0.7);
                }
            }
            for s in dev.pressed_back.clone() {
                if dev.seats.len() < 2 || dev.seats.first() == Some(&s) {
                    dev.seats.clear();
                    go = Some(Page::Title);
                } else {
                    dev.seats.retain(|x| *x != s);
                }
            }
            set.humans = dev.seats.len().max(1);
            if go.is_some() {
                // Two people cannot share a racer
                for i in 1..MAX_PLAYERS {
                    while set.racers[..i].contains(&set.racers[i]) {
                        set.racers[i] = (set.racers[i] + 1) % CAST;
                    }
                }
            }
        }
        Page::Racer => {
            let n = set.humans;
            for p in 0..n {
                let m = ctl.each[p];
                if !sel.ready[p] && m.menu != IVec2::ZERO {
                    let r = set.racers[p];
                    let rows = CAST / COLS;
                    set.racers[p] = cyc(r / COLS, m.menu.y, rows) * COLS + cyc(r % COLS, m.menu.x, COLS);
                    sel.focus = p;
                }
                if m.ok && !sel.ready[p] {
                    let taken = (0..n).any(|q| q != p && sel.ready[q] && set.racers[q] == set.racers[p]);
                    if taken {
                        sfx.play(Sfx::Clink, 0.7);
                    } else {
                        sel.ready[p] = true;
                        sfx.play(Sfx::Ready, 0.7);
                        if set.voices {
                            sfx.play(Sfx::Say(set.racers[p], Say::Glee), 0.8);
                        }
                    }
                } else if m.back {
                    if sel.ready[p] {
                        sel.ready[p] = false;
                    } else {
                        go = Some(Page::Title);
                    }
                }
            }
            if sel.ready[..n].iter().all(|r| *r) {
                go = Some(Page::Setup);
            }
        }
        Page::Setup => go = sel.configure(&mut set, &ctl, &mut race, &mut sfx),
        Page::Garage => {
            let who = sel.focus;
            if y != 0 || ctl.back {
                sel.settle(&mut set, who);
            }
            sel.row = cyc(sel.row, y, SLOTS.len());
            sel.top = sel.top.clamp((sel.row + 1).saturating_sub(SHOWN), sel.row);
            let by = if x != 0 { x } else { ctl.ok as i32 };
            let (r, row) = (set.racers[sel.focus], sel.row);
            if by != 0 {
                sel.swap(&mut set, who, row, by);
                sfx.play(Sfx::Tier, 0.35);
            } else if ctl.alt {
                set.builds[r] = set.random_build(&mut race.rng);
                sfx.play(Sfx::Pickup, 0.6);
            } else if ctl.alt2 {
                set.builds[r] = RACERS[r].build;
                sfx.play(Sfx::Shoot, 0.4);
            } else if ctl.back {
                go = Some(Page::Title);
            }
        }
        Page::Cup => {
            // Two rows of cups, then the class and the rivals
            if sel.row == 0 && (0..2).contains(&(sel.cup as i32 / 4 + y)) {
                sel.cup = (sel.cup as i32 + y * 4) as usize;
            } else {
                sel.row = cyc(sel.row, y, 3);
            }
            if x != 0 {
                if sel.row == 0 {
                    sel.cup = cyc(sel.cup, x, CUPS.len());
                } else {
                    match sel.row {
                        1 => set.class = cyc(set.class, x, CLASS.len()),
                        _ => set.difficulty = cyc(set.difficulty, x, DIFFICULTY.len()),
                    }
                    sfx.play(Sfx::Move, 0.8);
                }
            }
            if ctl.ok {
                sfx.play(Sfx::Select, 0.8);
                *cup = Cup::start(sel.cup);
                set.track = cup.track().unwrap_or(0);
                set.laps = 3;
                set.save();
                sel.start = Some(0);
                return;
            } else if ctl.back {
                go = Some(Page::Setup);
            }
        }
        Page::Track => {
            // Across the cups, and down through the races of one
            let (id, round) = slot(set.track);
            if sel.row == 0 && (0..4).contains(&(round as i32 + y)) {
                set.track = CUPS[id].tracks[(round as i32 + y) as usize];
            } else {
                sel.row = cyc(sel.row, y, 1 + if sel.trial { TRIAL_RULES.len() } else { RULES.len() });
            }
            if x != 0 {
                match sel.row {
                    0 => set.track = CUPS[cyc(id, x, CUPS.len())].tracks[round],
                    1 => set.class = cyc(set.class, x, CLASS.len()),
                    2 if sel.trial => trial.cycle(set.track, set.book(), x),
                    2 => set.difficulty = cyc(set.difficulty, x, DIFFICULTY.len()),
                    _ => set.laps = (set.laps as i32 + x).clamp(1, 9) as usize,
                }
                sfx.play(Sfx::Move, 0.8);
            }
            if ctl.ok {
                sfx.play(Sfx::Select, 0.8);
                *cup = Cup::default();
                trial.on = sel.trial;
                if trial.on {
                    set.laps = trial::LAPS;
                }
                set.save();
                sel.start = Some(0);
                return;
            } else if ctl.back {
                go = Some(Page::Setup);
            }
        }
        Page::Arena => {
            sel.row = cyc(sel.row, y, BATTLE_RULES.len());
            if x != 0 {
                match sel.row {
                    0 => set.minutes = cyc(set.minutes, x, battle::LONG.len()),
                    _ => set.difficulty = cyc(set.difficulty, x, DIFFICULTY.len()),
                }
                sfx.play(Sfx::Move, 0.8);
            }
            if ctl.ok {
                sfx.play(Sfx::Select, 0.8);
                *cup = Cup::default();
                battle.on = true;
                set.save();
                sel.start = Some(0);
                return;
            } else if ctl.back {
                go = Some(Page::Setup);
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
                    3 => set.voices ^= true,
                    4 => set.labels = cyc(set.labels, by, STYLES.len()),
                    5 => set.rumble ^= true,
                    6 => set.assist ^= true,
                    7 => set.stacked ^= true,
                    8 => set.fps ^= true,
                    9 => set.updates ^= updates.able(),
                    _ => go = Some(Page::Credits),
                }
                sfx.play(Sfx::Move, 0.8);
            }
            if ctl.back {
                go = Some(Page::Title);
            }
        }
        Page::Credits => {
            if ctl.back || ctl.ok {
                go = Some(Page::Options);
            }
        }
    }
    if old != (sel.row, set.racers, set.track, sel.cup) {
        sfx.play(Sfx::Move, 0.6);
    }
    if let Some(p) = go {
        sfx.play(if ctl.back { Sfx::Move } else { Sfx::Select }, 0.7);
        set.save();
        let was = std::mem::replace(&mut sel.page, p);
        sel.row = match (was, p) {
            (Page::Racer, Page::Title) => if sel.battle { 3 } else if sel.trial { 2 } else { !sel.grand_prix as usize },
            (Page::Garage, Page::Title) => 5,
            (Page::Options, Page::Title) => 6,
            _ => 0,
        };
        if matches!(p, Page::Racer | Page::Setup) {
            sel.ready = default();
            sel.focus = 0;
            sel.parts = default();
        }
    }
    if sel.built != Some(sel.page) && time.elapsed_secs() > 0. {
        sel.built = Some(sel.page);
        sel.since = time.elapsed_secs();
        for e in &roots {
            c.entity(e).despawn();
        }
        build_page(&mut c, &a, &sel, &set, &dev, &karts, &trial);
    }
}

fn set_text(t: &mut Mut<Text>, v: impl AsRef<str> + Into<String>) {
    if t.0 != v.as_ref() {
        t.0 = v.into();
    }
}

/// Show only the garage rows near the chosen one.
pub fn scroll(sel: Res<MenuSel>, mut rows: Query<(&Row, &mut Node), Without<Thumb>>, mut thumb: Query<&mut Node, With<Thumb>>) {
    if sel.page != Page::Garage {
        return;
    }
    for (r, mut n) in &mut rows {
        let want = if (sel.top..sel.top + SHOWN).contains(&r.0) { Display::Flex } else { Display::None };
        if n.display != want {
            n.display = want;
        }
    }
    for mut n in &mut thumb {
        let want = percent(100. * sel.top as f32 / SLOTS.len() as f32);
        if n.top != want {
            n.top = want;
        }
    }
}

/// Say what wins the part on show in the garage, if it has yet to be won.
#[allow(clippy::type_complexity)]
pub fn locks(sel: Res<MenuSel>, set: Res<Settings>, trial: Res<Trial>, mut card: Query<&mut Visibility, With<Prized>>, mut bar: Query<&mut Node, With<Headway>>, mut texts: Query<(&Txt, &mut Text, &mut TextColor)>) {
    if sel.page != Page::Garage {
        return;
    }
    let b = set.build(sel.focus);
    let prize = set.locked(sel.row, b.0[sel.row]);
    for mut v in &mut card {
        put(&mut v, if prize.is_some() { Visibility::Inherited } else { Visibility::Hidden });
    }
    let done = prize.map(|p| p.progress(&set, &trial));
    for mut n in &mut bar {
        let want = percent(done.map_or(0., |(have, need)| 100. * have as f32 / need as f32));
        if n.width != want {
            n.width = want;
        }
    }
    for (t, mut s, mut col) in &mut texts {
        match t {
            Txt::RowVal(i) => put(&mut col, TextColor(if *i == sel.row && prize.is_some() { SOFT } else { Color::WHITE })),
            Txt::How => set_text(&mut s, prize.map_or(String::new(), |p| p.how())),
            Txt::Tally => set_text(&mut s, done.filter(|d| d.1 > 1).map_or(String::new(), |(have, need)| format!("{have}/{need}"))),
            _ => {}
        }
    }
}

/// Bring the menu's words, bars and highlights up to date.
#[allow(clippy::too_many_arguments, clippy::type_complexity)]
pub fn menu_show(
    time: Res<Time<Real>>,
    set: Res<Settings>,
    sel: Res<MenuSel>,
    dev: Res<Device>,
    mut rows: Query<(&Row, &mut BackgroundColor)>,
    mut cells: Query<(&Cell, &mut BorderColor, &mut UiTransform), (Without<Swatch>, Without<Flips>)>,
    mut chips: Query<(&Chip, &mut BackgroundColor), Without<Row>>,
    mut swatches: Query<(&Swatch, &mut BorderColor), Without<Cell>>,
    mut palette: Query<&mut Visibility, With<Palette>>,
    mut texts: Query<(&Txt, &mut Text)>,
    mut stats_q: Query<(&Stat, &mut Node)>,
    mut shown: Query<(&View, &mut ImageNode)>,
    rays: Res<Rays>,
    (a, trial, updates, mut flips): (Res<UiArt>, Res<Trial>, Res<Updates>, Query<&mut UiTransform, With<Flips>>),
    mut won: Query<(&Won, &mut Visibility, &mut BackgroundColor, &mut BorderColor), (Without<Palette>, Without<Row>, Without<Chip>, Without<Cell>, Without<Swatch>)>,
) {
    for (t, mut vis, mut bg, mut edge) in &mut won {
        let n = trial.medals(t.0, set.book());
        put(&mut vis, if n > 0 { Visibility::Inherited } else { Visibility::Hidden });
        let look = medal_look(n.max(1) - 1);
        put(&mut bg, look.0);
        put(&mut edge, look.1);
    }
    let side = if set.mirror { -1. } else { 1. };
    for mut t in &mut flips {
        // New pages come up the right way round, and pictures turn over like cards
        let now = t.scale.x;
        let next = if (now - side).abs() < 0.01 || time.elapsed_secs() - sel.since < 0.1 { side } else { damp(now, side, 14., time.delta_secs().min(0.05)) };
        put(&mut t, UiTransform::from_scale(Vec2::new(next, 1.)));
    }
    let (at, class) = (set.track, set.book());
    for (v, mut im) in &mut shown {
        let want = &a.views[CUPS[sel.cup].tracks[v.0]];
        if im.image != *want {
            im.image = want.clone();
        }
    }
    let traced = match *rays {
        Rays::On => "Real reflections in water, ice and polished roads",
        Rays::Unable => "This graphics card cannot trace rays, so this looks the same as High",
        Rays::Off => "Real reflections. Restart the game to switch them on",
    };
    let about = match updates.state() {
        _ if !updates.able() => format!("This is version {VERSION}. The AppImage from GitHub keeps itself up to date"),
        State::Getting(v, p) => format!("This is version {VERSION}. Version {v} is {p}% downloaded"),
        State::Ready(v) => format!("This is version {VERSION}. Version {v} starts next time you play"),
        State::Stuck(v) => format!("This is version {VERSION}. Version {v} is out, but this folder is read-only"),
        State::Idle if !set.updates => format!("This is version {VERSION}. It will not look for new ones"),
        State::Idle => format!("This is version {VERSION}. New ones download while you play"),
    };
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
    let people = &set.racers[..set.humans];
    for (i, mut b, mut t) in &mut cells {
        let on = match page {
            Page::Racer => people.iter().position(|r| *r == i.0),
            Page::Join => (i.0 < dev.seats.len()).then_some(i.0),
            Page::Cup => (i.0 == sel.cup).then_some(0),
            _ => (i.0 == set.track).then_some(0),
        };
        put(&mut b, BorderColor::all(on.map_or(Color::srgba(1., 1., 1., 0.12), |p| rgb(PLAYER[p]))));
        let grow = match page {
            Page::Cup | Page::Join => 1.,
            _ => 1.05 + 0.012 * pulse,
        };
        put(&mut t, UiTransform::from_scale(Vec2::splat(if on.is_some() { grow } else { 1. })));
    }
    let b = set.build(sel.focus);
    for (i, mut c) in &mut chips {
        put(&mut c, BackgroundColor(b.colour(i.0).map_or(Color::NONE, rgb)));
    }
    let colour = page == Page::Garage && [PAINT, TRIM, RIMS, GLOW].contains(&row);
    for mut v in &mut palette {
        put(&mut v, if colour { Visibility::Inherited } else { Visibility::Hidden });
    }
    for (i, mut c) in &mut swatches {
        put(&mut c, BorderColor::all(if colour && b.swatch(row) == Some(i.0) { Color::WHITE } else { Color::NONE }));
    }
    let who = set.racers[sel.focus];
    let r = &RACERS[who];
    for (t, mut s) in &mut texts {
        match (t, page) {
            (Txt::RowVal(i), _) => {
                if page == Page::Title {
                    set_text(&mut s, if *i == 4 && set.humans > 1 { format!("{} PLAYERS", set.humans) } else { String::new() });
                    continue;
                }
                let v = match (page, i) {
                    (Page::Cup | Page::Track, 1) => CLASS[set.class].0.into(),
                    (Page::Track, 2) if sel.trial => trial.describe(at, class).0,
                    (Page::Cup | Page::Track, 2) => DIFFICULTY[set.difficulty].0.into(),
                    (Page::Arena, 0) => format!("{:.0} minutes", battle::LONG[set.minutes]),
                    (Page::Arena, _) => DIFFICULTY[set.difficulty].0.into(),
                    (Page::Garage, i) => b.describe(*i).0,
                    (Page::Track, _) => set.laps.to_string(),
                    (_, 0) => QUALITY[set.quality].into(),
                    (_, 1) => if set.res == 0 { "Automatic".into() } else { format!("{:.0}%", STEPS[set.res - 1] * 100.) },
                    (_, 2) => if set.music == 0 { "Off".into() } else { format!("{}0%", set.music) },
                    (_, 3) => if set.voices { "On" } else { "Off" }.into(),
                    (_, 4) => STYLES[set.labels].into(),
                    (_, 5) => if set.rumble { "On" } else { "Off" }.into(),
                    (_, 6) => if set.assist { "On" } else { "Off" }.into(),
                    (_, 7) => if set.stacked { "Stacked" } else { "Side by side" }.into(),
                    (_, 8) => if set.fps { "Shown" } else { "Hidden" }.into(),
                    (_, 9) => if !updates.able() { "AppImage only" } else if set.updates { "Automatic" } else { "Off" }.into(),
                    _ => "Open".into(),
                };
                set_text(&mut s, if *i == row { format!("<  {v}  >") } else { v });
            }
            (Txt::Tag(i), _) => {
                let v = people.iter().enumerate().filter(|p| *p.1 == *i && set.humans > 1);
                let v: Vec<String> = v.map(|(p, _)| format!("P{}{}", p + 1, if sel.ready[p] { " OK" } else { "" })).collect();
                set_text(&mut s, v.join(" "));
            }
            (Txt::Seat(i), _) => set_text(&mut s, if *i < dev.seats.len() { format!("P{}", i + 1) } else { "+".into() }),
            (Txt::Held(i), _) => set_text(
                &mut s,
                match dev.seats.get(*i) {
                    Some(Source::KeysLeft) => "Keyboard, left side\nWASD, Space, E",
                    Some(Source::KeysRight) => "Keyboard, right side\nArrows, Shift, Enter",
                    Some(Source::Pad(_)) => "Controller",
                    None => "Press a button to join",
                },
            ),
            (Txt::Mirror, _) => set_text(&mut s, if set.mirror { "MIRRORED" } else { "" }),
            (Txt::Stop(i), _) => set_text(&mut s, TRACKS[CUPS[sel.cup].tracks[*i]].name),
            (Txt::Trophy(i), _) => {
                let p = set.trophies[*i][set.book()] as usize;
                set_text(&mut s, if p == 0 { "Not won yet".into() } else { format!("Best: {p}{}", ordinal(p)) });
            }
            (Txt::Blurb, Page::Join) => set_text(
                &mut s,
                if dev.seats.len() < 2 { "On a controller press the bottom button. On the keyboard, Space joins on the left side and Enter on the right." } else { "Everyone here? Any player can press the same button again to carry on." },
            ),
            (Txt::Name, Page::Setup) => set_text(&mut s, b.body().name),
            (Txt::Blurb, Page::Setup) => set_text(&mut s, if sel.parts[0] == TIRES {
                b.wheels().blurb.to_owned()
            } else {
                format!("{} tires    /    {} wing", b.wheels().name, b.wing().name)
            }),
            (Txt::Name, Page::Track) => set_text(&mut s, TRACKS[set.track].name),
            (Txt::Name, _) => set_text(&mut s, r.name),
            (Txt::Blurb, Page::Track) => set_text(&mut s, TRACKS[set.track].blurb),
            (Txt::Blurb, Page::Options) => set_text(
                &mut s,
                match row {
                    0 => ["Longest battery life: no glow, short shadows", "Made for 60 frames a second on Steam Deck", "Sharper shadows and more detail, for a gaming PC", traced][set.quality],
                    1 => if set.res == 0 { "Draws a smaller picture only when frames run late" } else { "Lower is faster" },
                    6 => "Steers drifts along with the road, for newer players",
                    4 => if set.labels == 0 { "Follows whatever you last touched" } else { "Always shows these button names" },
                    9 => &about,
                    _ => "",
                },
            ),
            (Txt::Blurb, _) => set_text(&mut s, r.blurb),
            (Txt::Goal(m), _) => set_text(&mut s, trial::goal(at, class, *m).map_or(String::new(), clock)),
            (Txt::Ghost, _) => set_text(&mut s, trial.describe(at, class).1),
            (Txt::Best, Page::Track) if sel.trial => set_text(&mut s, trial.best(at, class).map_or("No time set yet".into(), |t| format!("Your best  {}   {} in {}", clock(t.time()), RACERS[t.racer].name, t.kart()))),
            (Txt::Best, Page::Garage) => set_text(&mut s, b.describe(row).1),
            (Txt::Best, _) => {
                let b = set.best[set.track][set.book()];
                set_text(&mut s, if b > 0. { format!("Best average lap  {}", clock(b)) } else { "No best time yet".into() });
            }
            _ => {}
        }
    }
    let v = bars(&stats(who, &b));
    for (i, mut n) in &mut stats_q {
        // Slide to the new value
        let now = if let Val::Percent(p) = n.width { p } else { 50. };
        let want = v[i.0] * 100.;
        if (now - want).abs() > 0.05 {
            n.width = percent(damp(now, want, 14., time.delta_secs().min(0.1)));
        }
    }
}

/// Word of a new version, on the title page.
#[allow(clippy::type_complexity)]
pub fn news(u: Res<Updates>, mut parts: Query<(&mut Visibility, &mut Node, Has<Offer>), Or<(With<News>, With<Offer>)>>, mut texts: Query<(&Txt, &mut Text)>) {
    let (say, offer) = match u.state() {
        State::Idle => (None, false),
        State::Getting(v, p) => (Some(format!("Downloading version {v}   {p}%")), false),
        State::Ready(v) => (Some(format!("Version {v} is ready")), true),
        State::Stuck(v) => (Some(format!("Version {v} is out. Move the game to a folder of your own and it will update itself.")), false),
    };
    for (mut vis, mut n, is_offer) in &mut parts {
        if is_offer {
            let want = if offer { Display::Flex } else { Display::None };
            if n.display != want {
                n.display = want;
            }
        } else {
            put(&mut vis, if say.is_some() { Visibility::Inherited } else { Visibility::Hidden });
        }
    }
    for (t, mut s) in &mut texts {
        if let (Txt::News, Some(say)) = (t, &say) {
            set_text(&mut s, say.as_str());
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

fn item_slot(p: &mut ChildSpawnerCommands, a: &UiArt, who: usize, i: usize, node: Node, size: f32) {
    p.spawn((
        ItemFrame(i),
        Of(who),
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
        p.spawn((ItemIcon(i), Of(who), ImageNode::new(a.icons[0].clone()), Node { width: px(size * 0.86), height: px(size * 0.86), ..default() }, Visibility::Hidden));
        if i == 0 {
            p.spawn((Txt::ItemN, Of(who), txt(a, "", size * 0.3, Color::WHITE), Node { right: px(size * 0.05), bottom: px(size * -0.035), ..abs() }));
        }
    });
}

/// A dark lozenge that words sit on.
fn pill(k: f32, node: Node) -> impl Bundle {
    (
        Node { padding: UiRect::axes(px(16. * k), px(4. * k)), column_gap: px(8. * k), border: UiRect::all(px((2.5 * k).max(1.5))), align_items: AlignItems::Center, border_radius: BorderRadius::MAX, ..node },
        BackgroundColor(Color::srgba(0.05, 0.06, 0.13, 0.72)),
        BorderColor::all(Color::srgba(1., 1., 1., 0.2)),
    )
}
/// Height of each line of the running order.
const LINE: f32 = 45.;

/// One player's display, `k` times the full size.
fn view_hud(p: &mut ChildSpawnerCommands, a: &UiArt, who: usize, k: f32, map: &Handle<Image>, alone: bool, trial: Option<&Trial>, fight: bool) {
    let z = |v: f32| px(v * k);
    let of = || Of(who);
    // Item in hand, with the next one tucked behind
    p.spawn(Node { left: z(28.), top: z(22.), flex_direction: FlexDirection::Column, align_items: AlignItems::Center, ..abs() }).with_children(|p| {
        item_slot(p, a, who, 1, Node { left: z(92.), top: z(48.), ..abs() }, 68. * k);
        item_slot(p, a, who, 0, default(), 116. * k);
    });
    if let Some(t) = trial {
        // Whoever there is to beat, then the laps as they are done
        p.spawn(Node { left: z(28.), top: z(156.), flex_direction: FlexDirection::Column, align_items: AlignItems::FlexStart, row_gap: z(7.), ..abs() }).with_children(|p| {
            for (racer, who, time) in t.rivals() {
                p.spawn(pill(k, Node { padding: UiRect::new(z(5.), z(16.), z(3.), z(3.)), ..default() })).with_children(|p| {
                    p.spawn((ImageNode::new(a.faces[racer].clone()), Node { width: z(34.), height: z(34.), ..default() }));
                    p.spawn(txt(a, format!("{}  {}", trial::title(who), clock(time)), 21. * k, rgb(trial::colour(who))));
                });
            }
            for i in 0..trial::LAPS {
                p.spawn((Txt::Split(i), of(), txt(a, "", 23. * k, Color::WHITE), Node { margin: UiRect::left(z(12.)), ..default() }));
            }
        });
    } else if alone {
        // The running order, where there is room for it
        p.spawn(Node { left: z(30.), top: z(206.), ..abs() }).with_children(|p| {
            for i in 0..FIELD {
                p.spawn((ImageNode::new(a.places[i].clone()), Node { width: z(38.), height: z(28.), left: z(-15.), top: z(i as f32 * LINE + 6.), ..abs() }));
            }
            for slot in 0..FIELD {
                p.spawn((
                    Rank(slot),
                    of(),
                    ImageNode::default(),
                    Node { left: z(25.), width: z(40.), height: z(40.), border: UiRect::all(z(2.5)), border_radius: BorderRadius::MAX, ..abs() },
                    BackgroundColor(Color::srgba(0.05, 0.06, 0.13, 0.6)),
                    BorderColor::all(Color::NONE),
                ))
                .with_children(|p| {
                    if fight {
                        p.spawn((Txt::Score(slot), of(), txt(a, "0", 27. * k, Color::WHITE), Node { left: z(47.), top: z(-1.), ..abs() }));
                    }
                });
            }
        });
    }
    // Purse, lap and speed
    p.spawn(Node { left: z(28.), bottom: z(24.), flex_direction: FlexDirection::Column, row_gap: z(8.), ..abs() }).with_children(|p| {
        p.spawn(Node { column_gap: z(10.), ..default() }).with_children(|p| {
            if fight {
                // Balloons in hand, and what they have been worth
                p.spawn(pill(k, Node { height: z(56.), column_gap: z(2.), ..default() })).with_children(|p| {
                    for i in 0..battle::MOST as usize {
                        p.spawn((Dial::Balloon(i), of(), ImageNode::new(a.balloon.clone()).with_color(rgb(PLAYER[who])), Node { width: z(37.), height: z(41.), ..default() }));
                    }
                });
                p.spawn(pill(k, Node { height: z(56.), ..default() })).with_children(|p| {
                    p.spawn((Txt::Points, of(), txt(a, "0", 38. * k, Color::WHITE)));
                    p.spawn(txt(a, "PTS", 20. * k, SOFT));
                });
                return;
            }
            p.spawn(pill(k, Node { width: z(112.), ..default() })).with_children(|p| {
                p.spawn((Dial::Coin, of(), ImageNode::new(a.coin.clone()), Node { width: z(38.), height: z(38.), margin: UiRect::left(z(-8.)), ..default() }));
                p.spawn((Txt::Coins, of(), txt(a, "0", 34. * k, Color::WHITE)));
            });
            p.spawn(pill(k, default())).with_children(|p| {
                p.spawn(txt(a, "LAP", 20. * k, SOFT));
                p.spawn((Txt::Lap, of(), txt(a, "", 34. * k, Color::WHITE)));
            });
        });
        p.spawn(pill(k, Node { width: z(280.), height: z(36.), ..default() })).with_children(|p| {
            p.spawn((Node { width: z(104.), height: z(10.), overflow: Overflow::clip(), border_radius: BorderRadius::MAX, ..default() }, BackgroundColor(Color::srgba(1., 1., 1., 0.16))))
                .with_child((Dial::Speed, of(), Node { width: percent(0), height: percent(100), border_radius: BorderRadius::MAX, ..default() }, BackgroundColor(Color::WHITE)));
            for i in 0..3 {
                p.spawn((Dial::Spark(i), of(), Node { width: z(11.), height: z(11.), border_radius: BorderRadius::MAX, ..default() }, BackgroundColor(FAINT)));
            }
            p.spawn((Txt::Speed, of(), txt(a, "", 20. * k, SOFT), TextLayout::no_wrap()));
        });
    });
    // Something is coming up from behind
    p.spawn(Node { width: percent(100), bottom: z(26.), justify_content: JustifyContent::Center, ..abs() }).with_children(|p| {
        item_slot(p, a, who, 2, default(), 84. * k);
    });
    if trial.is_none() {
        // One sprite keeps the numeral and suffix aligned during overtakes.
        p.spawn((
            Dial::Place, of(), ImageNode::new(a.places[FIELD - 1].clone()),
            Node { right: z(22.), bottom: z(16.), width: z(190.), height: z(140.), ..abs() },
        ));
    }
    // Clock, over the map
    p.spawn(Node { right: z(28.), top: z(24.), flex_direction: FlexDirection::Column, align_items: AlignItems::FlexEnd, row_gap: z(8.), ..abs() }).with_children(|p| {
        p.spawn(Node { column_gap: z(10.), align_items: AlignItems::Center, ..default() }).with_children(|p| {
            if !alone {
                p.spawn((Node { padding: UiRect::axes(z(14.), z(4.)), border_radius: BorderRadius::MAX, ..default() }, BackgroundColor(rgb(PLAYER[who])))).with_child((
                    Text::new(format!("P{}", who + 1)),
                    TextFont { font: a.font.clone().into(), font_size: FontSize::Px(28. * k), ..default() },
                    TextColor(INK),
                ));
            }
            p.spawn(pill(k, Node { width: z(136.), justify_content: JustifyContent::Center, ..default() })).with_children(|p| {
                p.spawn((Txt::Time, of(), txt(a, "", 28. * k, Color::WHITE)));
            });
        });
        if trial.is_some_and(|t| t.rivals().next().is_some()) {
            p.spawn(pill(k, Node { width: z(136.), height: z(42.), justify_content: JustifyContent::Center, ..default() })).with_child((Txt::Gap, of(), txt(a, "", 27. * k, Color::WHITE)));
        }
        p.spawn((ImageNode::new(map.clone()), Node { width: z(MAP), height: z(MAP), ..default() })).with_children(|p| {
            for slot in 0..FIELD {
                p.spawn((
                    Blip(slot),
                    of(),
                    ImageNode::default(),
                    Node { border: UiRect::all(px(2)), border_radius: BorderRadius::MAX, ..abs() },
                    BackgroundColor(Color::WHITE),
                    BorderColor::all(INK),
                ));
            }
        });
    });
    // Got them!
    p.spawn(Node { width: percent(100), top: z(38.), justify_content: JustifyContent::Center, ..abs() }).with_children(|p| {
        p.spawn((Dial::Card, of(), Visibility::Hidden, Node { width: z(300.), height: z(150.), flex_direction: FlexDirection::Column, align_items: AlignItems::Center, ..default() })).with_children(|p| {
            let spot = |l: f32, t: f32, s: f32| Node { left: z(l), top: z(t), width: z(s), height: z(s), ..abs() };
            p.spawn((Dial::Burst, of(), ImageNode::new(a.burst.clone()), spot(72., -22., 156.)));
            p.spawn((Dial::Victim, of(), ImageNode::default(), spot(102., 6., 96.)));
            p.spawn((Dial::Weapon, of(), ImageNode::default(), spot(48., 38., 64.)));
            p.spawn((Txt::Strike, of(), txt(a, "", 38. * k, Color::WHITE), Node { top: z(106.), ..abs() }));
        });
    });
    // Announcements
    p.spawn(Node { width: percent(100), top: percent(18), flex_direction: FlexDirection::Column, align_items: AlignItems::Center, ..abs() }).with_children(|p| {
        p.spawn((Txt::Center, of(), txt(a, "", 130. * k, Color::WHITE)));
        p.spawn((Txt::Sub, of(), txt(a, "", 34. * k, HOT)));
    });
}

/// What stands at one spot of an arena, seen from above: the higher, the paler.
fn plan(a: &crate::arena::Arena, p: Vec2, px: f32) -> [f32; 4] {
    use crate::arena::Stuff;
    let half = Vec2::new(a.def.half.0, a.def.half.1);
    let out = (p.abs() - half - 1.5).max_element();
    let hi = |p: Vec2| a.def.solids.iter().filter(|s| s.covers(p) && s.stuff != Stuff::Unseen).map(|s| (s.top_at(p), s.stuff == Stuff::Hedge)).fold((0f32, false), |m, s| if s.0 > m.0 { s } else { m });
    let (y, hedge) = hi(p);
    let c = if hedge { [0.25, 0.62, 0.3] } else if y > 9. { [0.5, 0.42, 0.36] } else { std::array::from_fn(|i| mix([0.17, 0.2, 0.33][i], [1., 0.95, 0.84][i], smooth(0., 7., y))) };
    // Ink where there is a drop
    let ledge = [Vec2::X, Vec2::NEG_X, Vec2::Y, Vec2::NEG_Y].into_iter().any(|d| hi(p + d * px * 1.6).0 < y - 1.);
    let c = if ledge { c.map(|v| v * 0.45) } else { c };
    [c[0], c[1], c[2], smooth(px, 0., out) * 0.92]
}

pub fn hud(mut c: Commands, a: Res<UiArt>, (mut trial, battle): (ResMut<Trial>, Res<Battle>), t: Res<Track>, set: Res<Settings>, cup: Res<Cup>, mut im: ResMut<Assets<Image>>) {
    let (mid, k) = map_view(&t);
    let n = 340usize;
    let pts: Vec<Vec2> = t.pos.iter().step_by(2).map(|p| ((p.xz() - mid) * k + MAP / 2.) * 2.).collect();
    let start = pts[0];
    let turn = set.mirror && !battle.on;
    let map = im.add(texture(n, n, true, |x, y| {
        let x = if turn { n - 1 - x } else { x };
        let p = Vec2::new(x as f32, y as f32);
        if let Some(a) = &t.arena {
            return plan(a, (p / 2. - MAP / 2.) / k + mid, 1. / (2. * k));
        }
        let d = pts.iter().map(|q| q.distance_squared(p)).fold(f32::MAX, f32::min).sqrt();
        let line = smooth(6.5, 5., d);
        let edge = smooth(10.5, 9., d);
        let s = smooth(9., 7.5, p.distance(start));
        [mix(0.05 + line * 0.9, 1., s), mix(0.06 + line * 0.9, 0.75, s), mix(0.12 + line * 0.86, 0.1, s), edge]
    }));
    let n = set.humans;
    // The ghosts are about to line up, and the display wants to know who they are
    if trial.on {
        trial.arm(&t, set.book());
    }
    let trial = Some(&*trial).filter(|t| t.on);
    c.spawn((root(), DespawnOnExit(Screen::Race))).with_children(|p| {
        for who in 0..n {
            let [x, y, w, h] = region(who, n, set.stacked);
            let node = Node { left: percent(x * 100.), top: percent(y * 100.), width: percent(w * 100.), height: percent(h * 100.), overflow: Overflow::clip(), ..abs() };
            p.spawn((node, RaceView(true))).with_children(|p| view_hud(p, &a, who, [1., 1., 0.7, 0.6, 0.6][n], &map, n == 1, trial, battle.on));
        }
        if n > 1 {
            // Lines between the pictures
            let bar = |p: &mut ChildSpawnerCommands, node: Node| {
                p.spawn((node, BackgroundColor(INK)));
            };
            if n > 2 || set.stacked {
                bar(p, Node { width: percent(100), height: px(6), top: percent(50), margin: UiRect::top(px(-3)), ..abs() });
            }
            if n > 2 || !set.stacked {
                bar(p, Node { height: percent(100), width: px(6), left: percent(50), margin: UiRect::left(px(-3)), ..abs() });
            }
        }
        if n == 3 {
            p.spawn((Node { left: percent(50), top: percent(50), width: percent(50), height: percent(50), align_items: AlignItems::Center, justify_content: JustifyContent::Center, ..abs() }, BackgroundColor(INK)))
                .with_child((ImageNode::new(map.clone()), Node { width: px(300), height: px(300), ..default() }));
        }
        // Title card, while the camera looks round the track
        p.spawn((Curtain, Node { width: percent(100), height: percent(100), ..abs() }, BackgroundColor(Color::NONE)));
        p.spawn((
            RaceView(false),
            Node { width: percent(100), height: px(300), bottom: px(0), padding: UiRect::axes(px(56), px(36)), flex_direction: FlexDirection::Column, justify_content: JustifyContent::End, ..abs() },
            BackgroundGradient::from(LinearGradient::to_top(vec![ColorStop::new(Color::srgba(0.03, 0.04, 0.09, 0.9), percent(0)), ColorStop::new(Color::srgba(0.03, 0.04, 0.09, 0.), percent(100))])),
        ))
        .with_children(|p| {
            p.spawn(Node { align_items: AlignItems::Center, column_gap: px(22), ..default() }).with_children(|p| {
                let (id, round) = slot(t.index);
                let badge = if battle.on { ImageNode::new(a.balloon.clone()).with_color(rgb(0xF2433A)) } else { ImageNode::new(a.cups[id].clone()) };
                p.spawn((badge, Node { width: px(120), height: px(120), ..default() }));
                p.spawn(Node { flex_direction: FlexDirection::Column, ..default() }).with_children(|p| {
                    let line = if battle.on { format!("Battle   {:.0} minutes", battle::LONG[set.minutes]) } else if trial.is_some() { format!("Time Trial   {}", book_name(set.book())) } else { format!("{}   Race {}", CUPS[id].name, if cup.id.is_some() { cup.round } else { round } + 1) + if set.mirror { "   Mirrored" } else { "" } };
                    p.spawn(txt(&a, line, 26., SOFT));
                    p.spawn(txt(&a, t.def().name, 66., HOT));
                    p.spawn(txt(&a, t.def().blurb, 25., Color::WHITE));
                });
            });
            p.spawn((Hints(vec![(Btn::Ok, "Skip")], 20.), Node { bottom: px(20), right: px(44), ..abs() }));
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
                    // Now, so that the sheet is taken down below
                    race.paused = false;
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

/// Swap between the title card and the race display.
pub fn tour(race: Res<Race>, mut parts: Query<(&RaceView, &mut Visibility)>, mut curtain: Single<&mut BackgroundColor, With<Curtain>>) {
    let on = race.touring();
    for (r, mut v) in &mut parts {
        put(&mut v, if r.0 != on { Visibility::Inherited } else { Visibility::Hidden });
    }
    let one = TOUR / SCENES as f32;
    let since = race.clock - (READY - TOUR);
    let cut = (since / one).round() * one;
    let dark = if since < TOUR + 0.4 { 1. - ((since - cut).abs() / 0.22).min(1.) } else { 0. };
    put(&mut curtain, BackgroundColor(Color::srgba(0.02, 0.02, 0.05, dark)));
}

/// Text costs the most here, so each line changes only when what it says does.
#[allow(clippy::too_many_arguments, clippy::type_complexity)]
pub fn hud_update(
    race: Res<Race>,
    set: Res<Settings>,
    t: Res<Track>,
    (a, trial, battle): (Res<UiArt>, Res<Trial>, Res<Battle>),
    time: Res<Time>,
    karts: Query<(&Kart, Option<&Player>)>,
    mut texts: Query<(&Txt, &Of, &mut Text, &mut TextColor, &mut UiTransform), Without<Blip>>,
    mut icons: Query<(&ItemIcon, &Of, &mut ImageNode, &mut Visibility)>,
    mut frames: Query<(&ItemFrame, &Of, &mut BorderColor, &mut Visibility, &mut UiTransform), (Without<ItemIcon>, Without<Txt>, Without<Blip>)>,
    mut blips: Query<(&Blip, &Of, &mut UiTransform, &mut BackgroundColor, &mut Node, &mut ZIndex, &mut ImageNode), (Without<Txt>, Without<ItemIcon>)>,
    (mut ranks, mut dials): (
        Query<(&Rank, &Of, &mut UiTransform, &mut BorderColor, &mut ImageNode, &mut ZIndex), (Without<Txt>, Without<Blip>, Without<ItemIcon>, Without<ItemFrame>)>,
        Query<(&Dial, &Of, &mut UiTransform, &mut Visibility, &mut Node, Option<&mut ImageNode>, Option<&mut BackgroundColor>), (Without<Txt>, Without<Blip>, Without<Rank>, Without<ItemIcon>, Without<ItemFrame>)>,
    ),
    mut tick: Local<f32>,
) {
    let who = |p: usize| karts.iter().find(|k| k.1.is_some_and(|x| x.0 == p)).map(|k| k.0);
    let mine: [Option<&Kart>; MAX_PLAYERS] = std::array::from_fn(who);
    let z: f32 = [1., 1., 0.7, 0.6, 0.6][set.humans];
    *tick += time.delta_secs();
    let slow = *tick > 0.1;
    if slow {
        *tick = 0.;
    }
    for (id, of, mut s, mut col, mut tr) in &mut texts {
        let Some(k) = mine[of.0] else { continue };
        let me = &race.me[of.0];
        let lap = ((k.progress / t.len).floor() as i32 + 1).clamp(1, set.laps as i32);
        let rolling = k.roulette > 0.;
        match id {
            Txt::Coins => {
                if s.0.parse() != Ok(k.coins) {
                    set_text(&mut s, k.coins.to_string());
                }
                put(&mut col, TextColor(if k.coins >= MAX_COINS { HOT } else { Color::WHITE }));
            }
            Txt::Points => {
                let b = &battle.sides[k.slot];
                set_text(&mut s, b.points.to_string());
                let hop = (1. - b.fresh / 0.35).clamp(0., 1.);
                put(&mut col, TextColor(if hop > 0. { HOT } else { Color::WHITE }));
                put(&mut tr, UiTransform::from_scale(Vec2::splat(1. + 0.5 * hop)));
            }
            Txt::Score(i) => {
                let b = &battle.sides[*i];
                set_text(&mut s, b.points.to_string());
                put(&mut col, TextColor(if b.fresh < 0.6 { HOT } else if b.balloons == 0 { SOFT.with_alpha(0.5) } else { Color::WHITE }));
            }
            Txt::Strike => {
                let Some(hit) = me.strike else { continue };
                // The badge shows who; several at once are counted
                set_text(&mut s, if hit.n > 1 { format!("x{}", hit.n) } else { String::new() });
                put(&mut tr, UiTransform::from_scale(Vec2::splat(smooth(0.12, 0.24, hit.t) * (1. + 0.4 * smooth(0.45, 0.2, hit.t)))));
            }
            Txt::Lap if slow => set_text(&mut s, format!("{lap}/{}", set.laps)),
            Txt::Time if battle.on => {
                let left = battle.left.ceil() as u32;
                set_text(&mut s, format!("{}:{:02}", left / 60, left % 60));
                let last = battle.left < 30. && !battle.over;
                put(&mut col, TextColor(if last { Color::srgb(1., 0.42, 0.3) } else { Color::WHITE }));
                put(&mut tr, UiTransform::from_scale(Vec2::splat(if last { 1. + 0.16 * battle.left.fract() } else { 1. })));
            }
            Txt::Time if slow => {
                let v = match k.finish {
                    Some(f) => clock(f),
                    None => format!("{}:{:04.1}", (race.clock.max(0.) / 60.) as u32, race.clock.max(0.) % 60.),
                };
                set_text(&mut s, v);
            }
            Txt::Split(i) if slow => set_text(&mut s, trial.splits.get(*i).map_or(String::new(), |at| format!("{}   {}", i + 1, clock(at - if *i > 0 { trial.splits[i - 1] } else { 0. })))),
            Txt::Gap if slow => {
                set_text(&mut s, trial.gap.map_or("-".into(), |g| format!("{g:+.2}")));
                put(&mut col, TextColor(trial.gap.map_or(SOFT, gap_col)));
            }
            Txt::Speed if slow => set_text(&mut s, format!("{:.0} km/h", k.speed.abs() * k.rush * 4.)),
            Txt::ItemN => set_text(&mut s, if k.item_n > 1 && !rolling { ["x2", "x3"][(k.item_n as usize - 2).min(1)] } else { "" }),
            Txt::Center => {
                let c = race.clock;
                let beat = if c < 0. { -c - (-c).floor() } else { 1. - c };
                let (v, size, colour) = if battle.over {
                    ("TIME'S UP!", 0.92, HOT)
                } else if battle.on && c > 1. && battle.left <= 5. {
                    let i = battle.left.ceil().clamp(1., 5.) as usize;
                    (["1", "2", "3", "4", "5"][i - 1], 0.6 + 0.3 * battle.left.fract(), Color::srgba(1., 0.6, 0.3, 0.85))
                } else if battle.on && (29. ..30.4).contains(&battle.left) {
                    ("30 SECONDS", 0.6, Color::WHITE)
                } else if k.finish.is_some() {
                    ("FINISH!", 0.92, HOT)
                } else if me.wrong_way > 0.8 {
                    ("WRONG WAY", 0.65, Color::srgb(1., 0.3, 0.25))
                } else if (-3. ..0.).contains(&c) {
                    let i = ((-c) as usize).min(2);
                    (["1", "2", "3"][i], 0.92 + 0.4 * beat, [HOT, Color::srgb(1., 0.55, 0.12), Color::srgb(1., 0.32, 0.2)][i])
                } else if (0. ..0.9).contains(&c) {
                    ("GO!", 1.15, Color::srgb(0.45, 1., 0.45))
                } else if me.lap_flash > 0. {
                    (if lap as usize == set.laps { "FINAL LAP" } else { ["LAP 2", "LAP 3", "LAP 4", "LAP 5", "LAP 6", "LAP 7", "LAP 8"][(lap as usize).clamp(2, 8) - 2] }, 0.65, Color::WHITE)
                } else {
                    ("", 1., Color::WHITE)
                };
                set_text(&mut s, v);
                put(&mut col, TextColor(colour));
                put(&mut tr, UiTransform::from_scale(Vec2::splat(size)));
            }
            Txt::Sub => {
                if k.finish.is_none() && me.lap_flash > 0. && me.wrong_way <= 0.8 {
                    set_text(&mut s, clock(me.last_lap));
                } else {
                    set_text(&mut s, "");
                }
            }
            _ => {}
        }
    }
    let spin = |o: usize| Item::ALL[((time.elapsed_secs() * 14.) as usize + o) % Item::ALL.len()];
    let shown = |p: usize| {
        let Some(k) = mine[p] else { return [None; 3] };
        let (rolling, holding) = (k.roulette > 0., k.item.is_some());
        [
            if rolling && !holding { Some(spin(0)) } else { k.item },
            if rolling && holding { Some(spin(3)) } else { k.spare },
            k.lock_on.map(|_| Item::Comet).or_else(|| race.me[p].threat.map(|t| t.0)),
        ]
    };
    for (i, of, mut im, mut vis) in &mut icons {
        let shown = shown(of.0);
        put(&mut vis, if shown[i.0].is_some() { Visibility::Inherited } else { Visibility::Hidden });
        if let Some(it) = shown[i.0] {
            let h = &a.icons[it as usize];
            if im.image != *h {
                im.image = h.clone();
            }
        }
    }
    for (i, of, mut b, mut vis, mut tr) in &mut frames {
        let (threat, holding, guard) = (race.me[of.0].threat, mine[of.0].is_some_and(|k| k.item.is_some()), mine[of.0].is_some_and(|k| k.trail));
        let threat = mine[of.0].and_then(|k| k.lock_on).map(|left| (Item::Comet, left * 48.)).or(threat);
        match i.0 {
            0 => put(&mut b, BorderColor::all(if guard { Color::srgb(0.35, 0.9, 1.) } else if holding { HOT } else { Color::srgba(1., 1., 1., 0.5) })),
            1 => put(&mut vis, if shown(of.0)[1].is_some() { Visibility::Inherited } else { Visibility::Hidden }),
            _ => {
                put(&mut vis, if threat.is_some() { Visibility::Inherited } else { Visibility::Hidden });
                if let Some((_, gap)) = threat {
                    // Beats faster as it closes in
                    let near = 1. - (gap / 60.).clamp(0., 1.);
                    let beat = 0.5 + 0.5 * (time.elapsed_secs() * (9. + 16. * near)).sin();
                    put(&mut b, BorderColor::all(Color::srgb(1., 0.15 + 0.35 * beat, 0.12)));
                    put(&mut tr, UiTransform::from_scale(Vec2::splat(0.85 + 0.35 * near + 0.1 * beat)));
                }
            }
        }
    }
    for (d, of, mut tr, mut vis, mut node, im, bg) in &mut dials {
        let Some(k) = mine[of.0] else { continue };
        let me = &race.me[of.0];
        match *d {
            Dial::Place => {
                let badge = &a.places[k.rank.clamp(1, FIELD) - 1];
                if let Some(mut im) = im && im.image != *badge {
                    im.image = badge.clone();
                }
                let age = me.place_t;
                let kick = if age < 0.8 && race.clock > 0.5 {
                    (-age * 7.).exp() * (age * 24.).cos()
                } else { 0. };
                put(&mut tr, UiTransform {
                    translation: Val2::percent(-4. * kick, -7. * kick),
                    scale: Vec2::splat(1. + 0.18 * kick),
                    rotation: Rot2::radians(-0.09 * kick),
                });
            }
            Dial::Speed => {
                let want = percent(((k.speed / BASE_SPEED).clamp(0., 1.35) / 1.35 * 100. / 2.).round() * 2.);
                if node.width != want {
                    node.width = want;
                }
                let c = if k.boosting() { Color::srgb(1., 0.55, 0.12) } else if k.draft > 0.05 { Color::srgb(0.45, 0.9, 1.) } else { Color::WHITE };
                if let Some(mut bg) = bg {
                    put(&mut bg, BackgroundColor(c));
                }
            }
            Dial::Spark(i) => {
                let lit = k.drift_dir != 0. && k.tier() > i;
                let c = [Color::srgb(0.2, 1., 0.75), Color::srgb(1., 0.66, 0.12), Color::srgb(1., 0.3, 0.85)][i];
                if let Some(mut bg) = bg {
                    put(&mut bg, BackgroundColor(if lit { c } else { Color::srgba(1., 1., 1., 0.16) }));
                }
                put(&mut tr, UiTransform::from_scale(Vec2::splat(if lit { 1.35 } else { 1. })));
            }
            Dial::Balloon(i) => {
                // Spare hooks show only up to the number everyone starts with
                let have = battle.sides[k.slot].balloons as usize;
                let show = if i < have.max(battle::BALLOONS as usize) { Display::Flex } else { Display::None };
                if node.display != show {
                    node.display = show;
                }
                if let Some(mut im) = im {
                    let c = if i < have { rgb(PLAYER[of.0]) } else { Color::srgba(1., 1., 1., 0.13) };
                    if im.color != c {
                        im.color = c;
                    }
                }
                let sway = if i < have { ((time.elapsed_secs() * 2.2 + i as f32 * 1.1).sin() * 20.).round() / 20. * 0.12 } else { 0. };
                put(&mut tr, UiTransform { rotation: Rot2::radians(sway), scale: Vec2::splat(if i < have { 1. } else { 0.8 }), ..default() });
            }
            Dial::Coin => {
                let (u, on) = (me.coin_t / 0.32, me.coin_t < 0.32 && k.coins > 0);
                let hop = if on { (u * std::f32::consts::PI).sin() } else { 0. };
                put(&mut tr, UiTransform { translation: Val2::percent(0., -34. * hop), scale: Vec2::new(if on { (u * std::f32::consts::TAU).cos().abs().max(0.15) } else { 1. }, 1. + 0.12 * hop), ..default() });
            }
            part => {
                let Some(hit) = me.strike else {
                    if part == Dial::Card {
                        put(&mut vis, Visibility::Hidden);
                    }
                    continue;
                };
                let (u, end) = (hit.t, smooth(STRIKE - 0.25, STRIKE, hit.t));
                // The item flies in, and the victim reels when it lands
                const LANDS: f32 = 0.16;
                let since = (u - LANDS).max(0.);
                let face = |im: Option<Mut<ImageNode>>, h: &Handle<Image>| {
                    if let Some(mut im) = im && im.image != *h {
                        im.image = h.clone();
                    }
                };
                match part {
                    Dial::Card => {
                        put(&mut vis, Visibility::Inherited);
                        put(&mut tr, UiTransform { translation: Val2::percent(0., -160. * end), scale: Vec2::splat(smooth(0., 0.1, u) * (1. - 0.3 * end)), ..default() });
                    }
                    Dial::Burst => put(&mut tr, UiTransform { scale: Vec2::splat(smooth(0., 0.09, since) * (0.92 + 0.5 * (-since * 9.).exp())), rotation: Rot2::radians(u * 0.7), ..default() }),
                    Dial::Victim => {
                        face(im, &a.faces[hit.racer]);
                        let shock = (-since * 2.6).exp() * (since > 0.) as i32 as f32;
                        // Round once from the blow, then a dazed wobble
                        let turn = if since > 0. { -std::f32::consts::TAU * smooth(0., 0.5, since) + 0.22 * shock * (since * 24.).sin() } else { 0. };
                        put(&mut tr, UiTransform { translation: Val2::percent(16. * shock * (since * 31.).sin(), -16. * smooth(0., 0.14, since) * smooth(0.42, 0.16, since)), scale: Vec2::splat(1. + 0.25 * shock), rotation: Rot2::radians(turn) });
                    }
                    _ => {
                        face(im, &a.icons[hit.item as usize]);
                        let fly = smooth(0., LANDS, u);
                        let back = smooth(0., 0.2, since);
                        put(&mut tr, UiTransform { translation: Val2::percent(mix(-420., 26., fly) - 40. * back, mix(120., -20., fly) + 26. * back), scale: Vec2::splat(mix(1.7, 1.1, fly) - 0.1 * back), rotation: Rot2::radians(mix(-5., 0.2, fly)) });
                    }
                }
            }
        }
    }
    for (i, of, mut tr, mut edge, mut im, mut over) in &mut ranks {
        let Some((o, me)) = karts.iter().find(|k| k.0.slot == i.0) else { continue };
        let h = &a.faces[o.racer];
        if im.image != *h {
            im.image = h.clone();
        }
        let mine = me.is_some_and(|p| p.0 == of.0);
        put(&mut edge, BorderColor::all(if o.spin_t > 0. { Color::srgb(1., 0.3, 0.2) } else if mine { HOT } else { Color::srgba(1., 1., 1., 0.22) }));
        // Slides past the others to its new line
        let want = (o.rank as f32 - 1.) * LINE;
        let now = if let Val::Px(y) = tr.translation.y { y } else { want };
        let next = if (now - want).abs() < 0.3 { want } else { damp(now, want, 11., time.delta_secs()) };
        let wob = if o.spin_t > 0. { Rot2::radians(0.4 * (time.elapsed_secs() * 22.).sin()) } else { Rot2::IDENTITY };
        put(&mut tr, UiTransform { translation: Val2::px(if mine { 7. } else { 0. }, next), scale: Vec2::splat(if mine { 1.16 } else { 1. }), rotation: wob });
        put(&mut over, ZIndex(mine as i32));
    }
    let (mid, sc) = map_view(&t);
    for (b, of, mut tr, mut bg, mut node, mut over, mut im) in &mut blips {
        let Some((o, me)) = karts.iter().find(|k| k.0.slot == b.0) else {
            if node.display != Display::None {
                node.display = Display::None;
            }
            continue;
        };
        let size = z.max(0.75) * if me.is_some_and(|p| p.0 == of.0) { 32. } else if me.is_some() { 27. } else { 21. };
        let face = &a.faces[o.racer];
        if im.image != *face {
            im.image = face.clone();
        }
        if node.width != px(size) {
            (node.width, node.height, node.left, node.top) = (px(size), px(size), px(-size / 2.), px(-size / 2.));
            over.0 = size as i32;
        }
        // Friends show in their player colour
        put(&mut bg, BackgroundColor(rgb(me.filter(|_| set.humans > 1).map_or(o.build.paint(), |p| PLAYER[p.0]))));
        let mut p = (o.pos.xz() - mid) * sc;
        if set.mirror && !battle.on {
            p.x = -p.x;
        }
        let p = (p + MAP / 2.) * z * 2.;
        // Half-pixel steps are plenty for a dot
        let p = p.round() / 2.;
        put(&mut tr, UiTransform::from_translation(Val2::px(p.x, p.y)));
    }
}

/// A round badge the colour of medal `m`.
fn medal_node(size: f32) -> Node {
    Node { width: px(size), height: px(size), border: UiRect::all(px(size * 0.13)), border_radius: BorderRadius::MAX, ..default() }
}
fn medal_look(m: usize) -> (BackgroundColor, BorderColor) {
    let c = rgb(MEDALS[m].1);
    (BackgroundColor(c), BorderColor::all(c.mix(&INK, 0.45)))
}
/// Green when ahead, red when behind.
fn gap_col(g: f32) -> Color {
    if g <= 0. { Color::srgb(0.45, 1., 0.5) } else { Color::srgb(1., 0.5, 0.42) }
}

/// How a time trial went, and what there is still to beat.
fn trial_sheet(c: &mut Commands, a: &UiArt, trial: &Trial, set: &Settings, t: &Track, won: &[&Prize]) {
    c.spawn((root(), DespawnOnExit(Screen::Results))).with_children(|p| {
        winnings(p, a, won);
        p.spawn((
            Node { left: px(60), top: px(48), width: px(590), padding: UiRect::all(px(28)), flex_direction: FlexDirection::Column, row_gap: px(8), border_radius: BorderRadius::all(px(26)), ..abs() },
            BackgroundColor(PANEL),
        ))
        .with_children(|p| {
            let o = trial.outcome.as_ref();
            let head = match o {
                Some(o) if o.fresh > 0 => (["BRONZE!", "SILVER!", "GOLD!"][o.medals - 1], rgb(MEDALS[o.medals - 1].1)),
                Some(o) if o.record => ("NEW BEST!", HOT),
                _ => ("FINISHED", Color::WHITE),
            };
            p.spawn(txt(a, head.0, 60., head.1));
            p.spawn(txt(a, format!("{}   {}", t.def().name, book_name(set.book())), 24., SOFT));
            let Some(o) = o else { return };
            let total: f32 = o.laps.iter().sum();
            let line = || Node { align_items: AlignItems::Center, column_gap: px(16), ..default() };
            p.spawn(line()).with_children(|p| {
                p.spawn(txt(a, clock(total), 76., Color::WHITE));
                if let Some(b) = o.before {
                    p.spawn(txt(a, format!("{:+.2}", total - b), 34., gap_col(total - b)));
                }
            });
            let quick = o.laps.iter().copied().fold(f32::MAX, f32::min);
            p.spawn(Node { column_gap: px(12), margin: UiRect::bottom(px(8)), ..default() }).with_children(|p| {
                for (i, l) in o.laps.iter().enumerate() {
                    p.spawn((Node { padding: UiRect::axes(px(16), px(8)), column_gap: px(12), border_radius: BorderRadius::all(px(12)), ..default() }, BackgroundColor(FAINT))).with_children(|p| {
                        p.spawn(txt(a, format!("{}", i + 1), 24., SOFT));
                        p.spawn(txt(a, clock(*l), 24., if *l == quick { HOT } else { Color::WHITE }));
                    });
                }
            });
            // What it is worth, and what the rest take
            for m in (0..3).rev() {
                let Some(g) = trial::goal(t.index, set.book(), m) else { continue };
                let got = o.medals.max(trial.medals(t.index, set.book())) > m;
                p.spawn((Node { height: px(50), padding: UiRect::horizontal(px(16)), border_radius: BorderRadius::all(px(12)), ..line() }, BackgroundColor(if got { rgb(MEDALS[m].1).with_alpha(0.22) } else { FAINT }))).with_children(|p| {
                    let (bg, edge) = medal_look(m);
                    p.spawn((medal_node(30.), if got { bg } else { BackgroundColor(Color::NONE) }, edge));
                    p.spawn((txt(a, MEDALS[m].0, 27., if got { Color::WHITE } else { SOFT }), Node { flex_grow: 1., ..default() }));
                    p.spawn(txt(a, format!("{:+.2}", total - g), 24., gap_col(total - g)));
                    p.spawn(txt(a, clock(g), 27., Color::WHITE));
                });
            }
            let who = set.racers[0];
            p.spawn(Node { margin: UiRect::top(px(8)), ..line() }).with_children(|p| {
                p.spawn((ImageNode::new(a.faces[who].clone()), Node { width: px(50), height: px(50), ..default() }));
                p.spawn(txt(a, trial::kart_name(&set.build(0)), 23., SOFT));
            });
        });
        hint_bar(p, vec![(Btn::Ok, "Try again"), (Btn::Alt, "Change kart"), (Btn::Back, "Menu")]);
    });
}

/// How a battle went.
fn battle_sheet(c: &mut Commands, a: &UiArt, battle: &Battle, set: &Settings, t: &Track, q: &Query<(&Kart, Option<&Player>)>) {
    let order = battle.order();
    let me = order.iter().position(|s| q.iter().any(|k| k.0.slot == *s && k.1.is_some())).map_or(FIELD, |i| i + 1);
    c.spawn((root(), DespawnOnExit(Screen::Results))).with_children(|p| {
        p.spawn((
            Node { left: px(60), top: px(34), width: px(590), padding: UiRect::all(px(24)), flex_direction: FlexDirection::Column, row_gap: px(6), border_radius: BorderRadius::all(px(26)), ..abs() },
            BackgroundColor(PANEL),
        ))
        .with_children(|p| {
            let head = match me {
                1 if set.humans > 1 => "WHAT A BATTLE!",
                1 => "YOU WIN!",
                2 | 3 => "ON THE PODIUM!",
                _ => "BATTLE OVER",
            };
            p.spawn(txt(a, head, 60., place_col(me)));
            p.spawn(Node { align_items: AlignItems::End, padding: UiRect::right(px(16)), ..default() }).with_children(|p| {
                p.spawn((txt(a, t.def().name, 24., SOFT), Node { flex_grow: 1., ..default() }));
                p.spawn((txt(a, "KNOCKOUTS", 18., SOFT), Node { width: px(100), justify_content: JustifyContent::FlexEnd, ..default() }));
                p.spawn((txt(a, "POINTS", 18., SOFT), TextLayout::justify(Justify::Right), Node { width: px(74), margin: UiRect::left(px(14)), ..default() }));
            });
            for (i, slot) in order.iter().enumerate() {
                let Some((k, mine)) = q.iter().find(|k| k.0.slot == *slot) else { continue };
                let s = &battle.sides[*slot];
                p.spawn((
                    Node { height: px(56), padding: UiRect::horizontal(px(16)), align_items: AlignItems::Center, column_gap: px(14), border_radius: BorderRadius::all(px(12)), ..default() },
                    BackgroundColor(mine.map_or(FAINT, |p| rgb(PLAYER[p.0]).with_alpha(0.34))),
                ))
                .with_children(|p| {
                    p.spawn((ImageNode::new(a.places[i].clone()), Node { width: px(65), height: px(48), ..default() }));
                    p.spawn((ImageNode::new(a.faces[k.racer].clone()), Node { width: px(50), height: px(50), ..default() }));
                    p.spawn((txt(a, RACERS[k.racer].name, 28., Color::WHITE), Node { flex_grow: 1., ..default() }));
                    if let Some(pl) = mine.filter(|_| set.humans > 1) {
                        p.spawn(txt(a, format!("P{}", pl.0 + 1), 26., rgb(PLAYER[pl.0])));
                    }
                    p.spawn((txt(a, s.knocks.to_string(), 26., SOFT), TextLayout::justify(Justify::Right), Node { width: px(50), ..default() }));
                    p.spawn((txt(a, s.points.to_string(), 34., Color::WHITE), TextLayout::justify(Justify::Right), Node { width: px(74), ..default() }));
                });
            }
        });
        hint_bar(p, vec![(Btn::Ok, "Battle again"), (Btn::Back, "Menu")]);
    });
}

/// The finishing order, or how the cup stands.
fn sheet(c: &mut Commands, a: &UiArt, race: &Race, set: &Settings, t: &Track, cup: &Cup, n: usize, q: &Query<(&Kart, Option<&Player>)>) {
    let mut list: Vec<_> = q.iter().collect();
    list.sort_by_key(|k| k.0.rank);
    let overall = n == 1;
    if overall {
        let s = cup.standings();
        list.sort_by_key(|k| s.iter().position(|r| *r == k.0.racer));
    }
    let me = list.iter().position(|k| k.1.is_some()).map_or(8, |i| i + 1);
    let leader = list.first().and_then(|k| k.0.finish).unwrap_or(race.clock);
    c.spawn((root(), DespawnOnExit(Screen::Results))).with_children(|p| {
        p.spawn((
            Node { left: px(60), top: px(34), width: px(590), padding: UiRect::all(px(24)), flex_direction: FlexDirection::Column, row_gap: px(6), border_radius: BorderRadius::all(px(26)), ..abs() },
            BackgroundColor(PANEL),
        ))
        .with_children(|p| {
            let head = match (overall, me) {
                (true, _) => "STANDINGS",
                (_, 1) if set.humans > 1 => "WHAT A RACE!",
                (_, 1) => "YOU WIN!",
                (_, 2 | 3) => "ON THE PODIUM!",
                _ => "RACE OVER",
            };
            p.spawn(txt(a, head, 60., if overall { HOT } else { place_col(me) }));
            let line = cup.id.map_or(t.def().name.into(), |i| format!("{}   Race {} of 4", CUPS[i].name, cup.round + 1));
            p.spawn(txt(a, line, 24., SOFT));
            for (i, (k, mine)) in list.iter().enumerate() {
                let place = i + 1;
                p.spawn((
                    Node { height: px(54), padding: UiRect::horizontal(px(16)), align_items: AlignItems::Center, column_gap: px(14), border_radius: BorderRadius::all(px(12)), ..default() },
                    BackgroundColor(mine.map_or(FAINT, |p| rgb(PLAYER[p.0]).with_alpha(0.34))),
                ))
                .with_children(|p| {
                    p.spawn((ImageNode::new(a.places[i].clone()), Node { width: px(65), height: px(48), ..default() }));
                    p.spawn((ImageNode::new(a.faces[k.racer].clone()), Node { width: px(50), height: px(50), ..default() }));
                    p.spawn((txt(a, RACERS[k.racer].name, 28., Color::WHITE), Node { flex_grow: 1., ..default() }));
                    if let Some(pl) = mine.filter(|_| set.humans > 1) {
                        p.spawn(txt(a, format!("P{}", pl.0 + 1), 26., rgb(PLAYER[pl.0])));
                    }
                    if overall {
                        p.spawn(txt(a, format!("+{}", cup.gained[k.racer]), 24., SOFT));
                        p.spawn((txt(a, cup.points[k.racer].to_string(), 32., Color::WHITE), Node { width: px(58), justify_content: JustifyContent::FlexEnd, ..default() }));
                    } else {
                        let time = match k.finish {
                            Some(f) if place == 1 => clock(f),
                            Some(f) => format!("+{:.2}", f - leader),
                            None => "still racing".into(),
                        };
                        p.spawn(txt(a, time, 24., SOFT));
                    }
                });
            }
            let b = set.best[t.index][set.book()];
            if b > 0. && !overall {
                let s = if race.new_best { format!("New best average lap!  {}", clock(b)) } else { format!("Best average lap  {}", clock(b)) };
                p.spawn(txt(a, s, 24., if race.new_best { HOT } else { SOFT }));
            }
        });
        let next = match (cup.id, overall) {
            (None, _) => "Race again",
            (_, false) => "Standings",
            _ if cup.last() => "Prize giving",
            _ => "Next race",
        };
        hint_bar(p, vec![(Btn::Ok, next), (Btn::Back, "Menu")]);
    });
}

#[allow(clippy::too_many_arguments)]
pub fn results(mut c: Commands, (trial, battle, mut fresh): (Res<Trial>, Res<Battle>, ResMut<Fresh>), a: Res<UiArt>, race: Res<Race>, set: Res<Settings>, t: Res<Track>, cup: Res<Cup>, mut sel: ResMut<MenuSel>, q: Query<(&Kart, Option<&Player>)>) {
    sel.sheet = 0;
    if trial.on {
        return trial_sheet(&mut c, &a, &trial, &set, &t, &std::mem::take(&mut fresh.0));
    }
    if battle.on {
        return battle_sheet(&mut c, &a, &battle, &set, &t, &q);
    }
    sheet(&mut c, &a, &race, &set, &t, &cup, 0, &q);
}

#[allow(clippy::too_many_arguments)]
pub fn results_update(
    mut c: Commands,
    a: Res<UiArt>,
    ctl: Res<Controls>,
    race: Res<Race>,
    t: Res<Track>,
    mut cup: ResMut<Cup>,
    mut set: ResMut<Settings>,
    mut sel: ResMut<MenuSel>,
    mut next: ResMut<NextState<Screen>>,
    mut sfx: ResMut<SfxQueue>,
    q: Query<(&Kart, Option<&Player>)>,
    roots: Query<Entity, With<ScreenRoot>>,
    mut trial: ResMut<Trial>,
) {
    if sel.start.is_some() {
        return;
    }
    if trial.on && ctl.alt {
        // Straight to the workbench, and back to the same track after
        sfx.play(Sfx::Select, 0.8);
        (sel.page, sel.ready, sel.focus) = (Page::Setup, default(), 0);
        next.set(Screen::Menu);
        return;
    }
    if ctl.ok {
        sfx.play(Sfx::Select, 0.8);
        if cup.id.is_none() {
            trial.again = trial.on;
            next.set(Screen::Race);
        } else if sel.sheet == 0 {
            sel.sheet = 1;
            for e in &roots {
                c.entity(e).despawn();
            }
            sheet(&mut c, &a, &race, &set, &t, &cup, 1, &q);
        } else if cup.last() {
            next.set(Screen::Podium);
        } else {
            cup.round += 1;
            set.track = cup.track().unwrap_or(0);
            sel.start = Some(0);
        }
    } else if ctl.back {
        sfx.play(Sfx::Move, 0.8);
        next.set(Screen::Menu);
    }
}

/// Prize giving: names on screen, with the karts themselves placed by `race::podium`.
pub fn podium(mut c: Commands, a: Res<UiArt>, cup: Res<Cup>, set: Res<Settings>, mut fresh: ResMut<Fresh>) {
    let won = std::mem::take(&mut fresh.0);
    let top = cup.standings();
    let name = cup.id.map_or("", |i| CUPS[i].name);
    let best = top.iter().position(|r| set.player_of(*r).is_some()).map_or(8, |i| i + 1);
    c.spawn((root(), DespawnOnExit(Screen::Podium))).with_children(|p| {
        winnings(p, &a, &won);
        p.spawn(Node { left: px(56), top: px(40), flex_direction: FlexDirection::Column, ..abs() }).with_children(|p| {
            p.spawn(txt(&a, name, 34., Color::WHITE));
            let head = match best {
                1 => "GOLD!",
                2 => "SILVER!",
                3 => "BRONZE!",
                _ => "NEXT TIME!",
            };
            p.spawn(txt(&a, head, 96., place_col(best)));
        });
        p.spawn(Node { width: percent(100), bottom: px(30), justify_content: JustifyContent::Center, column_gap: px(18), ..abs() }).with_children(|p| {
            for i in [1usize, 0, 2] {
                let Some(r) = top.get(i) else { continue };
                p.spawn((Node { width: px(236), padding: UiRect::all(px(12)), flex_direction: FlexDirection::Column, align_items: AlignItems::Center, border_radius: BorderRadius::all(px(16)), ..default() }, BackgroundColor(PANEL))).with_children(|p| {
                    p.spawn(Node { align_items: AlignItems::Center, column_gap: px(6.), ..default() }).with_children(|p| {
                        p.spawn((ImageNode::new(a.places[i].clone()), Node { width: px(65), height: px(48), ..default() }));
                        p.spawn(txt(&a, RACERS[*r].name, 28., place_col(i + 1)));
                    });
                    p.spawn(txt(&a, format!("{} points", cup.points[*r]), 22., SOFT));
                });
            }
        });
        hint_bar(p, vec![(Btn::Ok, "Done")]);
    });
}

pub fn podium_update(ctl: Res<Controls>, mut cup: ResMut<Cup>, mut next: ResMut<NextState<Screen>>, mut sfx: ResMut<SfxQueue>) {
    if ctl.ok || ctl.back {
        sfx.play(Sfx::Select, 0.8);
        *cup = Cup::default();
        next.set(Screen::Menu);
    }
}
