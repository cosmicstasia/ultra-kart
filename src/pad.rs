//! Keyboards and controllers: who holds which, what the buttons are called, and what they are asking for.
use crate::{kart::Input, race::MAX_PLAYERS};
use bevy::{input::gamepad::GamepadConnectionEvent, prelude::*};

/// How buttons are named and drawn on screen.
#[derive(Clone, Copy, PartialEq, Eq, Debug, Default)]
pub enum Style {
    #[default]
    Keys,
    Xbox,
    PlayStation,
    Deck,
}
pub const STYLES: [&str; 5] = ["Auto", "Keyboard", "Xbox", "PlayStation", "Steam Deck"];

/// What a button does, so prompts can name it for any device.
#[derive(Clone, Copy, PartialEq, Eq, Debug)]
pub enum Btn {
    Ok,
    Back,
    Alt,
    Alt2,
    Nav,
    Turn,
    Gas,
    Brake,
    Drift,
    Item,
    Look,
    Pause,
}
impl Btn {
    pub fn label(self, s: Style) -> &'static str {
        let row = match self {
            Btn::Ok => ["ENTER", "A", "CROSS", "A"],
            Btn::Back => ["ESC", "B", "CIRCLE", "B"],
            Btn::Alt => ["F", "X", "SQUARE", "X"],
            Btn::Alt2 => ["R", "Y", "TRIANGLE", "Y"],
            Btn::Nav => ["ARROWS", "D-PAD", "D-PAD", "D-PAD"],
            Btn::Turn => ["Z  C", "RS", "R", "RS"],
            Btn::Gas => ["W", "RT", "R2", "R2"],
            Btn::Brake => ["S", "LT", "L2", "L2"],
            Btn::Drift => ["SPACE", "RB", "R1", "R1"],
            Btn::Item => ["E", "LB", "L1", "L1"],
            Btn::Look => ["Q", "Y", "TRIANGLE", "Y"],
            Btn::Pause => ["ESC", "MENU", "OPTIONS", "MENU"],
        };
        row[s as usize]
    }
}

/// Sony's vendor id, and its two PS5 pads.
const SONY: u16 = 0x054C;
const DUALSENSE: [u16; 2] = [0x0CE6, 0x0DF2];
/// The virtual pad that Steam Input puts in front of real ones.
const STEAM: (u16, u16) = (0x28DE, 0x11FF);

fn style_of(name: &str, vendor: Option<u16>, on_deck: bool) -> Style {
    let n = name.to_lowercase();
    let sony = ["dualsense", "dualshock", "playstation", "sony", "ps5", "ps4"].iter().any(|w| n.contains(w));
    if vendor == Some(SONY) || sony || n == "wireless controller" {
        Style::PlayStation
    } else if on_deck || n.contains("steam deck") {
        Style::Deck
    } else {
        Style::Xbox
    }
}
fn title(name: &str, g: &Gamepad, style: Style) -> String {
    match style {
        Style::PlayStation if g.product_id() == Some(DUALSENSE[1]) => "DualSense Edge".into(),
        Style::PlayStation if g.product_id() == Some(DUALSENSE[0]) || name.to_lowercase().contains("dualsense") => "DualSense".into(),
        Style::PlayStation => "PlayStation controller".into(),
        Style::Deck => "Steam Deck controls".into(),
        _ => "Controller".into(),
    }
}
/// Steam lists real pads it has taken over, as `0x054c/0x0ce6,...`.
fn taken_over(list: &str, vendor: Option<u16>, product: Option<u16>) -> bool {
    let (Some(v), Some(p)) = (vendor, product) else { return false };
    list.to_lowercase().split(',').any(|e| e.trim() == format!("0x{v:04x}/0x{p:04x}"))
}

/// What one split-screen player is holding.
#[derive(Clone, Copy, PartialEq, Eq, Debug)]
pub enum Source {
    /// WASD, Space, E and Q.
    KeysLeft,
    /// Arrows, right Shift, Enter and right Ctrl.
    KeysRight,
    Pad(Entity),
}

/// The controls in use right now.
#[derive(Resource, Default)]
pub struct Device {
    pub active: Option<Entity>,
    pub style: Style,
    idle: f32,
    /// A message to show, and for how much longer.
    pub toast: Option<(String, f32)>,
    /// A pad in use went away this frame.
    pub lost: bool,
    /// Split screen: what each player holds. Empty when playing alone, when anything will do.
    pub seats: Vec<Source>,
    /// Devices that pressed OK or BACK this frame, for joining and leaving.
    pub pressed_ok: Vec<Source>,
    pub pressed_back: Vec<Source>,
}
impl Device {
    /// The pad to shake for a player.
    pub fn pad_of(&self, player: usize) -> Option<Entity> {
        match self.seats.get(player) {
            Some(Source::Pad(e)) => Some(*e),
            Some(_) => None,
            None if player == 0 => self.active,
            None => None,
        }
    }
}

/// Menu buttons pressed this frame.
#[derive(Default, Clone, Copy)]
pub struct Menu {
    pub menu: IVec2,
    pub ok: bool,
    pub back: bool,
    pub alt: bool,
    pub alt2: bool,
    pub pause: bool,
    /// Right stick, for turning the kart in the garage.
    pub turn: f32,
}

/// Everything asked for this frame. Menu buttons from any player count; `each` tells them apart.
#[derive(Resource, Default, Clone)]
pub struct Controls {
    pub kart: [Input; MAX_PLAYERS],
    pub each: [Menu; MAX_PLAYERS],
    all: Menu,
    held: [(IVec2, f32); MAX_PLAYERS + 1],
}
impl std::ops::Deref for Controls {
    type Target = Menu;
    fn deref(&self) -> &Menu {
        &self.all
    }
}

/// One device's raw state. `menu` holds the direction being pressed, before repeats.
#[derive(Default, Clone, Copy)]
struct Raw {
    kart: Input,
    m: Menu,
}
impl Raw {
    fn and(mut self, o: Raw) -> Raw {
        let (i, j) = (&mut self.kart, o.kart);
        i.gas = i.gas.max(j.gas);
        i.brake = i.brake.max(j.brake);
        i.steer = (i.steer + j.steer).clamp(-1., 1.);
        i.drift |= j.drift;
        i.drift_pressed |= j.drift_pressed;
        i.item |= j.item;
        i.item_held |= j.item_held;
        i.look_back |= j.look_back;
        i.aim = if i.aim == 0 { j.aim } else { i.aim };
        let (m, n) = (&mut self.m, o.m);
        m.menu = (m.menu + n.menu).signum();
        m.ok |= n.ok;
        m.back |= n.back;
        m.alt |= n.alt;
        m.alt2 |= n.alt2;
        m.pause |= n.pause;
        m.turn = (m.turn + n.turn).clamp(-1., 1.);
        self
    }
}

fn stick(x: f32) -> f32 {
    // Dead zone, then a gentle curve for fine corrections
    ((x.abs() - 0.1) / 0.85).clamp(0., 1.).powf(1.35) * x.signum()
}
fn busy(p: &Gamepad) -> bool {
    use GamepadAxis::*;
    p.get_pressed().next().is_some() || [LeftStickX, LeftStickY, RightStickX].iter().any(|a| p.get(*a).unwrap_or(0.).abs() > 0.4)
}

pub fn connections(mut ev: MessageReader<GamepadConnectionEvent>, mut dev: ResMut<Device>, pads: Query<(&Name, &Gamepad)>, time: Res<Time<Real>>) {
    if dev.lost {
        dev.lost = false;
    }
    for e in ev.read() {
        if e.connected() {
            let Ok((n, g)) = pads.get(e.gamepad) else { continue };
            info!("controller connected: {n} {:04x?}:{:04x?}", g.vendor_id(), g.product_id());
            let deck = std::env::var_os("SteamDeck").is_some();
            // The Deck's own controls are always there, so stay quiet about them at start-up
            if time.elapsed_secs() > 3. || !deck {
                dev.toast = Some((format!("{} connected", title(n, g, style_of(n, g.vendor_id(), deck))), 3.));
            }
            // A pad is a better guess than the keyboard until something is pressed
            if dev.active.is_none() {
                dev.active = Some(e.gamepad);
            }
            // Hand it to whoever lost theirs, unless it is somebody's already
            if !dev.seats.contains(&Source::Pad(e.gamepad))
                && let Some(s) = dev.seats.iter_mut().find(|s| matches!(s, Source::Pad(p) if pads.get(*p).is_err()))
            {
                *s = Source::Pad(e.gamepad);
            }
        } else if dev.active == Some(e.gamepad) || dev.seats.contains(&Source::Pad(e.gamepad)) {
            info!("controller disconnected");
            if dev.active == Some(e.gamepad) {
                dev.active = None;
            }
            dev.lost = true;
            dev.toast = Some(("Controller disconnected".into(), 4.));
        }
    }
    let dt = time.delta_secs();
    if let Some((_, t)) = &mut dev.toast {
        *t -= dt;
        if *t <= 0. {
            dev.toast = None;
        }
    }
}

fn read_keys(keys: &ButtonInput<KeyCode>, left: bool, right: bool) -> Raw {
    use KeyCode::*;
    // Alone at the keyboard, either half works
    let both = left && right;
    let pick = |l: &[KeyCode], r: &[KeyCode], alone: &[KeyCode]| {
        let mut v = vec![];
        if left {
            v.extend_from_slice(l);
        }
        if right {
            v.extend_from_slice(r);
        }
        if both {
            v.extend_from_slice(alone);
        }
        v
    };
    let k = |l: &[KeyCode], r: &[KeyCode], a: &[KeyCode]| keys.any_pressed(pick(l, r, a));
    let kj = |l: &[KeyCode], r: &[KeyCode], a: &[KeyCode]| keys.any_just_pressed(pick(l, r, a));
    let f = |b: bool| b as i32 as f32;
    let (up, down) = (k(&[KeyW], &[ArrowUp], &[]), k(&[KeyS], &[ArrowDown], &[]));
    let (l, r) = (k(&[KeyA], &[ArrowLeft], &[]), k(&[KeyD], &[ArrowRight], &[]));
    // Enter throws items on its own half, but Shift drifts there when the keyboard is shared
    let (drift_r, item_r): (&[KeyCode], &[KeyCode]) = if both { (&[], &[Enter, ShiftRight]) } else { (&[ShiftRight], &[Enter]) };
    let drift_l: &[KeyCode] = &[Space, ShiftLeft];
    Raw {
        kart: Input {
            gas: f(up),
            brake: f(down),
            steer: f(r) - f(l),
            drift: k(drift_l, drift_r, &[]),
            drift_pressed: kj(drift_l, drift_r, &[]),
            item: kj(&[KeyE], item_r, &[]),
            item_held: k(&[KeyE], item_r, &[]),
            look_back: k(&[KeyQ], &[ControlRight], &[]),
            // There is no spare key for aiming, so looking back flips the throw
            aim: 0,
            // Forward is held all race long on a keyboard, so drift dives instead
            lift: f(down) - f(!down && k(drift_l, drift_r, &[])),
        },
        m: Menu {
            menu: IVec2::new(r as i32 - l as i32, down as i32 - up as i32),
            ok: kj(&[Space], &[Enter], &[]),
            back: kj(&[Escape, KeyX], &[Backspace], &[]),
            alt: kj(&[KeyF], &[Slash], &[]),
            alt2: kj(&[KeyR], &[Period], &[]),
            pause: kj(&[Escape, KeyP], &[], &[]),
            turn: f(k(&[KeyC], &[], &[])) - f(k(&[KeyZ], &[], &[])),
        },
    }
}

/// Stick up and down in flight, with plenty of slack so that steering alone never climbs or dives.
fn air(y: f32) -> f32 {
    y.signum() * ((y.abs() - 0.4) / 0.5).clamp(0., 1.)
}

fn read_pad(p: &Gamepad) -> Raw {
    use GamepadButton::*;
    let f = |b: bool| b as i32 as f32;
    let x = p.get(GamepadAxis::LeftStickX).unwrap_or(0.);
    let y = p.get(GamepadAxis::LeftStickY).unwrap_or(0.);
    Raw {
        kart: Input {
            gas: p.get(RightTrigger2).unwrap_or(0.).max(f(p.pressed(South))),
            brake: p.get(LeftTrigger2).unwrap_or(0.).max(f(p.pressed(East))),
            steer: (stick(x) + f(p.pressed(DPadRight)) - f(p.pressed(DPadLeft))).clamp(-1., 1.),
            drift: p.pressed(RightTrigger),
            drift_pressed: p.just_pressed(RightTrigger),
            item: p.just_pressed(LeftTrigger) || p.just_pressed(West),
            item_held: p.pressed(LeftTrigger) || p.pressed(West),
            look_back: p.pressed(North),
            aim: if y > 0.55 || p.pressed(DPadUp) { 1 } else if y < -0.55 || p.pressed(DPadDown) { -1 } else { 0 },
            lift: (air(-y) + f(p.pressed(DPadDown)) - f(p.pressed(DPadUp))).clamp(-1., 1.),
        },
        m: Menu {
            menu: IVec2::new(
                (x > 0.55 || p.pressed(DPadRight)) as i32 - (x < -0.55 || p.pressed(DPadLeft)) as i32,
                (y < -0.55 || p.pressed(DPadDown)) as i32 - (y > 0.55 || p.pressed(DPadUp)) as i32,
            ),
            ok: p.just_pressed(South),
            back: p.just_pressed(East),
            alt: p.just_pressed(West),
            alt2: p.just_pressed(North),
            pause: p.just_pressed(Start),
            turn: stick(p.get(GamepadAxis::RightStickX).unwrap_or(0.)),
        },
    }
}

pub fn read(
    keys: Res<ButtonInput<KeyCode>>,
    pads: Query<(Entity, &Name, &Gamepad)>,
    time: Res<Time<Real>>,
    set: Res<crate::race::Settings>,
    mut dev: ResMut<Device>,
    mut out: ResMut<Controls>,
    mut ignore: Local<Option<String>>,
) {
    // Behind Steam Input the same press can arrive twice: once from the real pad and once from
    // Steam's virtual one, so those Steam has taken over are left out.
    let ignore = ignore.get_or_insert_with(|| std::env::var("SDL_GAMECONTROLLER_IGNORE_DEVICES").unwrap_or_default());
    let virt = |g: &Gamepad| (g.vendor_id(), g.product_id()) == (Some(STEAM.0), Some(STEAM.1));
    let steam = pads.iter().any(|p| virt(p.2));
    let usable = |g: &Gamepad| !steam || virt(g) || !taken_over(ignore, g.vendor_id(), g.product_id());
    // Playing alone, the pad last touched is the one that drives
    dev.idle += time.delta_secs();
    if dev.active.is_none_or(|a| pads.get(a).map_or(true, |p| !usable(p.2))) {
        dev.active = None;
        dev.idle = 9.;
    }
    if dev.active.and_then(|a| pads.get(a).ok()).is_some_and(|p| busy(p.2)) {
        dev.idle = 0.;
    } else if dev.idle > 0.6
        && let Some(p) = pads.iter().find(|p| usable(p.2) && busy(p.2))
    {
        dev.active = Some(p.0);
        dev.idle = 0.;
    }
    if let Some((_, name, p)) = dev.active.and_then(|a| pads.get(a).ok())
        && (dev.idle == 0. || dev.is_changed())
    {
        let deck = std::env::var_os("SteamDeck").is_some();
        let mut s = style_of(name, p.vendor_id(), deck);
        // Steam's virtual pad says nothing about the one in your hands, but that is still listed
        if virt(p) && pads.iter().any(|q| style_of(q.1, q.2.vendor_id(), false) == Style::PlayStation) {
            s = Style::PlayStation;
        }
        if keys.get_pressed().next().is_none() && dev.style != s {
            dev.style = s;
        }
    }
    if keys.get_just_pressed().next().is_some() && dev.style != Style::Keys {
        dev.style = Style::Keys;
    }
    let forced = [Style::Keys, Style::Xbox, Style::PlayStation, Style::Deck];
    if set.labels > 0 && dev.style != forced[set.labels - 1] {
        dev.style = forced[set.labels - 1];
    }

    let get = |s: Source| match s {
        Source::KeysLeft => read_keys(&keys, true, false),
        Source::KeysRight => read_keys(&keys, false, true),
        Source::Pad(e) => pads.get(e).map(|p| read_pad(p.2)).unwrap_or_default(),
    };
    let every = [Source::KeysLeft, Source::KeysRight].into_iter().chain(pads.iter().filter(|p| usable(p.2)).map(|p| Source::Pad(p.0)));
    let (mut oks, mut backs) = (vec![], vec![]);
    for s in every {
        let r = get(s);
        if r.m.ok {
            oks.push(s);
        }
        if r.m.back {
            backs.push(s);
        }
    }
    if !oks.is_empty() || !dev.pressed_ok.is_empty() {
        dev.pressed_ok = oks;
    }
    if !backs.is_empty() || !dev.pressed_back.is_empty() {
        dev.pressed_back = backs;
    }

    let mut raw = [Raw::default(); MAX_PLAYERS];
    if dev.seats.len() < 2 {
        raw[0] = read_keys(&keys, true, true);
        if let Some((_, _, p)) = dev.active.and_then(|a| pads.get(a).ok()) {
            raw[0] = raw[0].and(read_pad(p));
        }
    } else {
        for (i, s) in dev.seats.iter().enumerate() {
            raw[i] = get(*s);
        }
    }
    let all = raw.iter().fold(Raw::default(), |a, r| a.and(*r)).m;
    // Menu navigation repeats while held
    let dt = time.delta_secs();
    let held = &mut out.held;
    let mut nav = |i: usize, mut m: Menu| {
        let (was, wait) = &mut held[i];
        let now = m.menu;
        m.menu = IVec2::ZERO;
        if now != *was {
            (m.menu, *wait) = (now, 0.42);
        } else if now != IVec2::ZERO {
            *wait -= dt;
            if *wait < 0. {
                (m.menu, *wait) = (now, 0.13);
            }
        }
        *was = now;
        m
    };
    let each = std::array::from_fn(|i| nav(i, raw[i].m));
    let all = nav(MAX_PLAYERS, all);
    (out.kart, out.each, out.all) = (raw.map(|r| r.kart), each, all);
}

#[cfg(test)]
mod tests {
    use super::*;
    #[test]
    fn pads_get_the_right_labels() {
        let ps = Style::PlayStation;
        assert_eq!(style_of("Sony Interactive Entertainment DualSense Wireless Controller", Some(SONY), false), ps);
        assert_eq!(style_of("DualSense Wireless Controller", None, true), ps);
        assert_eq!(style_of("PS5 Controller", None, false), ps);
        assert_eq!(style_of("Wireless Controller", None, false), ps);
        assert_eq!(style_of("Microsoft X-Box 360 pad 0", Some(0x28DE), true), Style::Deck);
        assert_eq!(style_of("Xbox Wireless Controller", Some(0x045E), false), Style::Xbox);
        assert_eq!(Btn::Ok.label(ps), "CROSS");
    }
    #[test]
    fn two_people_can_share_a_keyboard() {
        let mut k = ButtonInput::<KeyCode>::default();
        for key in [KeyCode::KeyW, KeyCode::KeyA, KeyCode::ArrowRight, KeyCode::ShiftRight] {
            k.press(key);
        }
        let (l, r, all) = (read_keys(&k, true, false).kart, read_keys(&k, false, true).kart, read_keys(&k, true, true).kart);
        assert_eq!((l.gas, l.steer, l.drift), (1., -1., false));
        assert_eq!((r.gas, r.steer, r.drift, r.item), (0., 1., true, false));
        assert!(all.item && !all.drift && all.steer == 0.);
    }
    #[test]
    fn steam_input_does_not_double_presses() {
        let list = "0x045e/0x028e,0x054C/0x0CE6";
        assert!(taken_over(list, Some(0x054C), Some(0x0CE6)));
        assert!(!taken_over(list, Some(0x054C), Some(0x0DF2)));
        assert!(!taken_over("", Some(0x054C), Some(0x0CE6)));
    }
}
