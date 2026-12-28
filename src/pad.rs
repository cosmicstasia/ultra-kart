//! Keyboards and controllers: which one is in charge, what its buttons are called, and what it is asking for.
use crate::kart::Input;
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

/// The controls in use right now.
#[derive(Resource, Default)]
pub struct Device {
    pub active: Option<Entity>,
    pub style: Style,
    idle: f32,
    /// A message to show, and for how much longer.
    pub toast: Option<(String, f32)>,
    /// The pad in use went away this frame.
    pub lost: bool,
}

/// Combined keyboard and gamepad controls.
#[derive(Resource, Default, Clone, Copy)]
pub struct Controls {
    pub kart: Input,
    pub menu: IVec2,
    pub ok: bool,
    pub back: bool,
    pub alt: bool,
    pub alt2: bool,
    pub pause: bool,
    /// Right stick, for turning the kart in the garage.
    pub turn: f32,
    held: IVec2,
    repeat: f32,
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
        } else if dev.active == Some(e.gamepad) {
            info!("controller disconnected");
            dev.active = None;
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

pub fn read(
    keys: Res<ButtonInput<KeyCode>>,
    pads: Query<(Entity, &Name, &Gamepad)>,
    time: Res<Time<Real>>,
    set: Res<crate::race::Settings>,
    mut dev: ResMut<Device>,
    mut out: ResMut<Controls>,
    mut ignore: Local<Option<String>>,
) {
    use KeyCode::*;
    let k = |c: &[KeyCode]| keys.any_pressed(c.iter().copied());
    let kj = |c: &[KeyCode]| keys.any_just_pressed(c.iter().copied());
    let f = |b: bool| b as i32 as f32;
    let mut i = Input {
        gas: f(k(&[KeyW, ArrowUp])),
        brake: f(k(&[KeyS, ArrowDown])),
        steer: f(k(&[KeyD, ArrowRight])) - f(k(&[KeyA, ArrowLeft])),
        drift: k(&[Space, ShiftLeft]),
        drift_pressed: kj(&[Space, ShiftLeft]),
        item: kj(&[KeyE, Enter, ShiftRight]),
        look_back: k(&[KeyQ]),
    };
    let mut nav = IVec2::new(
        k(&[KeyD, ArrowRight]) as i32 - k(&[KeyA, ArrowLeft]) as i32,
        k(&[KeyS, ArrowDown]) as i32 - k(&[KeyW, ArrowUp]) as i32,
    );
    let mut ok = kj(&[Enter, Space]);
    let mut back = kj(&[Backspace, Escape]);
    let mut pause = kj(&[Escape, KeyP]);
    let (mut alt, mut alt2) = (kj(&[KeyF]), kj(&[KeyR]));
    let mut turn = f(k(&[KeyC])) - f(k(&[KeyZ]));

    // Only one pad drives at a time. Behind Steam Input the same press can arrive twice: once from
    // the real pad and once from Steam's virtual one, so those Steam has taken over are left out.
    let ignore = ignore.get_or_insert_with(|| std::env::var("SDL_GAMECONTROLLER_IGNORE_DEVICES").unwrap_or_default());
    let virt = |g: &Gamepad| (g.vendor_id(), g.product_id()) == (Some(STEAM.0), Some(STEAM.1));
    let steam = pads.iter().any(|p| virt(p.2));
    let usable = |g: &Gamepad| !steam || virt(g) || !taken_over(ignore, g.vendor_id(), g.product_id());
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
    if let Some((_, name, p)) = dev.active.and_then(|a| pads.get(a).ok()) {
        use GamepadButton::*;
        i.gas = i.gas.max(p.get(RightTrigger2).unwrap_or(0.)).max(f(p.pressed(South)));
        i.brake = i.brake.max(p.get(LeftTrigger2).unwrap_or(0.)).max(f(p.pressed(East)));
        let x = p.get(GamepadAxis::LeftStickX).unwrap_or(0.);
        let y = p.get(GamepadAxis::LeftStickY).unwrap_or(0.);
        i.steer = (i.steer + stick(x) + f(p.pressed(DPadRight)) - f(p.pressed(DPadLeft))).clamp(-1., 1.);
        i.drift |= p.pressed(RightTrigger);
        i.drift_pressed |= p.just_pressed(RightTrigger);
        i.item |= p.just_pressed(LeftTrigger) || p.just_pressed(West);
        i.look_back |= p.pressed(North);
        nav.x += (x > 0.55 || p.pressed(DPadRight)) as i32 - (x < -0.55 || p.pressed(DPadLeft)) as i32;
        nav.y += (y < -0.55 || p.pressed(DPadDown)) as i32 - (y > 0.55 || p.pressed(DPadUp)) as i32;
        ok |= p.just_pressed(South);
        back |= p.just_pressed(East);
        alt |= p.just_pressed(West);
        alt2 |= p.just_pressed(North);
        pause |= p.just_pressed(Start);
        turn += stick(p.get(GamepadAxis::RightStickX).unwrap_or(0.));
        if dev.idle == 0. || dev.is_changed() {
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
    }
    if keys.get_just_pressed().next().is_some() && dev.style != Style::Keys {
        dev.style = Style::Keys;
    }
    let forced = [Style::Keys, Style::Xbox, Style::PlayStation, Style::Deck];
    if set.labels > 0 && dev.style != forced[set.labels - 1] {
        dev.style = forced[set.labels - 1];
    }
    // Menu navigation repeats while held
    let nav = nav.signum();
    let (held, mut repeat) = (out.held, out.repeat);
    let mut step = IVec2::ZERO;
    if nav != held {
        step = nav;
        repeat = 0.42;
    } else if nav != IVec2::ZERO {
        repeat -= time.delta_secs();
        if repeat < 0. {
            repeat = 0.13;
            step = nav;
        }
    }
    *out = Controls { kart: i, menu: step, ok, back, alt, alt2, pause, turn: turn.clamp(-1., 1.), held: nav, repeat };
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
    fn steam_input_does_not_double_presses() {
        let list = "0x045e/0x028e,0x054C/0x0CE6";
        assert!(taken_over(list, Some(0x054C), Some(0x0CE6)));
        assert!(!taken_over(list, Some(0x054C), Some(0x0DF2)));
        assert!(!taken_over("", Some(0x054C), Some(0x0CE6)));
    }
}
