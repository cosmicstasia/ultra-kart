//! Ultra Kart: an original arcade kart racer.
mod ai;
mod audio;
mod fx;
mod geom;
mod items;
mod kart;
mod materials;
mod race;
mod racers;
mod shots;
mod track;
mod ui;
mod util;
mod visual;
mod world;

use bevy::{
    core_pipeline::tonemapping::Tonemapping,
    prelude::*,
    window::{MonitorSelection, PresentMode, WindowMode, WindowResolution},
};
use race::Screen;

fn main() {
    let shots = shots::Plan::from_args();
    let mut app = App::new();
    // Steam sets this on the Deck itself
    let deck = std::env::var_os("SteamDeck").is_some() || std::env::args().any(|a| a == "--fullscreen");
    if let Some(p) = &shots {
        shots::headless(&mut app, p);
    } else {
        app.add_plugins(DefaultPlugins.set(WindowPlugin {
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
    }
    let settings = shots.as_ref().map_or_else(race::Settings::load, |p| p.settings.clone());
    app.add_plugins(materials::plugin)
        .init_state::<Screen>()
        .insert_resource(ClearColor(Color::BLACK))
        .insert_resource(GlobalAmbientLight::NONE)
        .insert_resource(settings)
        .init_resource::<race::Race>()
        .init_resource::<race::Loaded>()
        .init_resource::<race::Restart>()
        .init_resource::<race::Controls>()
        .init_resource::<race::CamRig>()
        .init_resource::<audio::SfxQueue>()
        .add_systems(
            Startup,
            (
                (camera, items::setup_art, fx::setup, visual::setup, ui::setup, audio::setup),
                |mut n: ResMut<NextState<Screen>>| n.set(Screen::Menu),
            )
                .chain(),
        )
        .add_systems(OnEnter(Screen::Menu), (race::begin, ui::clear, ui::menu).chain())
        .add_systems(OnExit(Screen::Menu), ui::clear)
        .add_systems(OnEnter(Screen::Race), (race::begin, ui::hud).chain())
        .add_systems(OnEnter(Screen::Results), ui::results)
        .add_systems(
            Update,
            (
                shots::drive.run_if(resource_exists::<shots::Plan>),
                race::read_input,
                ui::menu_update.run_if(in_state(Screen::Menu)),
                ui::pause.run_if(in_state(Screen::Race)),
                ui::results_update.run_if(in_state(Screen::Results)),
                race::load_track,
                race::spawn_karts,
                (race::simulate, items::fire, items::shots, items::boxes, fx::emit, race::feedback)
                    .chain()
                    .run_if(not(in_state(Screen::Menu)).and_then(not_paused)),
                race::finish.run_if(in_state(Screen::Race)),
                visual::animate,
                race::camera,
                fx::draw,
                race::apply_look,
                (ui::hud_update.run_if(in_state(Screen::Race)), ui::scale),
                (audio::music, audio::loops, audio::play),
                world::animate,
                fullscreen,
            )
                .chain()
                .run_if(not(in_state(Screen::Boot))),
        );
    app.run();
}

fn not_paused(r: Res<race::Race>) -> bool {
    !r.paused
}

fn camera(mut c: Commands, plan: Option<Res<shots::Plan>>) {
    let mut e = c.spawn((Camera3d::default(), Msaa::Off, Tonemapping::TonyMcMapface, IsDefaultUiCamera));
    if let Some(t) = plan.and_then(|p| p.target.clone()) {
        e.insert(bevy::camera::RenderTarget::Image(t.into()));
    }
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
