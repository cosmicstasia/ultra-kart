//! Ultra Kart: an original arcade kart racer.
mod ai;
mod arena;
mod audio;
mod battle;
mod blast;
mod course;
mod ctx;
mod fx;
mod geom;
mod items;
mod kart;
mod land;
mod look;
mod manner;
mod materials;
mod models;
mod pad;
mod places;
mod race;
mod racers;
mod rays;
mod road;
mod shots;
mod track;
mod tracks;
mod trial;
mod ui;
mod unlocks;
mod update;
#[cfg(test)]
mod tune;
mod util;
mod view;
mod visual;
mod world;

use bevy::{
    asset::RenderAssetUsages,
    image::{CompressedImageFormats, ImageSampler, ImageType},
    prelude::*,
    window::{MonitorSelection, PresentMode, WindowMode, WindowResolution},
};
use race::Screen;

/// Shown in task bars. Wayland has no way to set one, so this only shows under X11.
fn window_icon(_main_thread: bevy::ecs::system::NonSendMarker) {
    let icon = include_bytes!("../assets/icon.png");
    let icon = Image::from_buffer(icon, ImageType::Extension("png"), CompressedImageFormats::NONE, true, ImageSampler::Default, RenderAssetUsages::MAIN_WORLD).expect("built-in picture");
    let (w, h) = (icon.width(), icon.height());
    let Some(Ok(icon)) = icon.data.map(|d| winit::window::Icon::from_rgba(d, w, h)) else { return };
    bevy::winit::WINIT_WINDOWS.with_borrow(|all| all.windows.values().for_each(|w| w.set_window_icon(Some(icon.clone()))));
}

fn main() {
    if std::env::args().nth(1).is_some_and(|a| a == "--version") {
        println!("ultra-kart {}", update::VERSION);
        return;
    }
    let shots = shots::Plan::from_args();
    let mut app = App::new();
    // Steam sets this on the Deck itself
    let deck = std::env::var_os("SteamDeck").is_some() || std::env::args().any(|a| a == "--fullscreen");
    if let Some(p) = &shots {
        shots::headless(&mut app, p);
    } else {
        app.add_plugins(DefaultPlugins.set(audio::log()).set(WindowPlugin {
            primary_window: Some(Window {
                title: "Ultra Kart".into(),
                name: Some("ultra-kart".into()),
                resolution: WindowResolution::new(1280, 800),
                present_mode: PresentMode::AutoVsync,
                mode: if deck { WindowMode::BorderlessFullscreen(MonitorSelection::Current) } else { WindowMode::Windowed },
                ..default()
            }),
            ..default()
        }));
        app.add_systems(Startup, window_icon);
    }
    let updates = shots.as_ref().map_or_else(update::Updates::new, |p| p.updates());
    let settings = shots.as_ref().map_or_else(race::Settings::load, |p| p.settings.clone());
    let first = shots.as_ref().map_or(settings.track, |p| p.place());
    let wanted = settings.quality == 3;
    app.add_plugins((materials::plugin, rays::RaysPlugin { wanted }))
        .init_state::<Screen>()
        .insert_resource(ClearColor(Color::BLACK))
        .insert_resource(GlobalAmbientLight::NONE)
        .insert_resource(settings)
        .insert_resource(updates.clone())
        .init_resource::<race::Race>()
        .insert_resource(race::Loaded { now: None, want: first })
        .init_resource::<race::Restart>()
        .init_resource::<pad::Controls>()
        .init_resource::<pad::Device>()
        .init_resource::<view::Rigs>()
        .init_resource::<race::Cup>()
        .init_resource::<battle::Battle>()
        .init_resource::<unlocks::Fresh>()
        .insert_resource(trial::Trial::load(trial::folder().filter(|_| shots.as_ref().is_none_or(|s| s.ghosts()))))
        .init_resource::<audio::SfxQueue>()
        .add_systems(
            Startup,
            (
                (view::setup, materials::setup, items::setup_art, blast::setup, fx::setup, visual::setup, ui::setup, audio::setup),
                blast::warm,
                |mut n: ResMut<NextState<Screen>>| n.set(Screen::Menu),
            )
                .chain(),
        )
        .add_systems(OnEnter(Screen::Menu), (race::begin, unlocks::award, ui::clear, ui::enter_menu).chain())
        .add_systems(OnExit(Screen::Menu), ui::clear)
        .add_systems(OnEnter(Screen::Race), (race::begin, race::arrive, ui::clear, ui::hud).chain())
        .add_systems(OnEnter(Screen::Results), (unlocks::award, ui::results).chain())
        .add_systems(OnEnter(Screen::Podium), (unlocks::award, race::podium, ui::podium).chain())
        .add_systems(
            Update,
            (
                shots::drive.run_if(resource_exists::<shots::Plan>),
                (pad::connections, pad::read).chain(),
                (ui::menu, (ui::menu_show, ui::scroll, ui::locks, ui::news)).chain().run_if(in_state(Screen::Menu)),
                ui::pause.run_if(in_state(Screen::Race)),
                ui::results_update.run_if(in_state(Screen::Results)),
                (ui::podium_update, race::confetti).run_if(in_state(Screen::Podium)),
                ui::launch,
                (race::load_track, race::spawn_karts, battle::tie).chain(),
                (race::simulate.run_if(not(battle::on)), battle::simulate.run_if(battle::on), trial::run, items::fire, (items::powers, items::wings, blast::animate).chain(), items::shots, battle::score.run_if(battle::on), items::tally, items::boxes, items::coins, (fx::emit, fx::machines).chain(), race::feedback)
                    .chain()
                    .run_if(in_state(Screen::Race).or_else(in_state(Screen::Results)).and_then(not_paused)),
                race::finish.run_if(in_state(Screen::Race)),
                (visual::animate, battle::float, visual::digits).chain(),
                (view::camera, shots::look.run_if(resource_exists::<shots::Plan>)).chain(),
                (fx::weather, fx::draw).chain(),
                (view::apply_look, view::indoors, view::resolution),
                ((ui::hud_update, ui::tour).run_if(in_state(Screen::Race)), ui::scale, ui::hints, ui::overlay),
                (audio::music, audio::loops, audio::airs, audio::play),
                (world::animate, world::detail, world::tide),
                (fullscreen, trial::dropped, update::watch),
            )
                .chain()
                .run_if(not(in_state(Screen::Boot))),
        );
    app.run();
    updates.finish();
}

fn not_paused(r: Res<race::Race>) -> bool {
    !r.paused
}

fn fullscreen(keys: Res<ButtonInput<KeyCode>>, mut w: Query<&mut Window>) {
    if keys.just_pressed(KeyCode::F11) {
        for mut w in &mut w {
            w.mode = match w.mode {
                WindowMode::Windowed => WindowMode::BorderlessFullscreen(MonitorSelection::Current),
                _ => WindowMode::Windowed,
            };
        }
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    /// The engine only rejects clashing queries once a system first runs, so try them all here.
    #[test]
    fn systems_do_not_clash() {
        fn init<M>(s: impl IntoSystem<(), (), M>) {
            IntoSystem::into_system(s).initialize(&mut World::new());
        }
        macro_rules! all { ($($s:path),* $(,)?) => { [$((stringify!($s), std::panic::catch_unwind(|| init($s)).is_ok())),*] }; }
        let done = all![
            shots::drive, pad::connections, pad::read, ui::menu, ui::menu_show, ui::scroll, ui::locks, unlocks::award, ui::pause, ui::results_update, ui::results, ui::hud,
            ui::hud_update, ui::tour, ui::launch, ui::podium, ui::podium_update, race::podium, race::confetti, ui::scale, ui::hints, ui::overlay, ui::enter_menu, race::begin, race::load_track, race::spawn_karts,
            visual::digits, race::simulate, battle::simulate, battle::score, battle::tie, battle::float, trial::run, trial::dropped, race::feedback, race::finish, items::fire, items::powers, items::wings, blast::warm, blast::animate, items::shots, items::tally, items::boxes, items::coins, fx::emit, fx::machines, fx::weather, fx::draw,
            visual::animate, view::camera, view::apply_look, view::indoors, view::resolution, world::animate, world::detail, audio::music,
            audio::loops, audio::airs, audio::play, fullscreen, update::watch, ui::news,
        ];
        let bad: Vec<_> = done.iter().filter(|d| !d.1).map(|d| d.0).collect();
        assert!(bad.is_empty(), "{bad:?}");
    }
}
