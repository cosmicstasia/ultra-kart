//! Cameras, graphics quality, and keeping the frame rate up.
use crate::{kart::*, pad::*, race::*, track::*, ui::MenuSel, ui::Page, util::*, world};
use bevy::{
    anti_alias::{fxaa::Fxaa, smaa::Smaa},
    camera::RenderTarget,
    core_pipeline::tonemapping::Tonemapping,
    light::DirectionalLightShadowMap,
    post_process::bloom::Bloom,
    prelude::*,
    render::{render_resource::TextureFormat, view::ColorGrading},
};

/// Shows the 3D picture and the interface when the picture is smaller than the screen.
#[derive(Component)]
pub struct Presenter;
#[derive(Component)]
pub struct Backdrop;

pub const STEPS: [f32; 5] = [1., 0.85, 0.75, 0.65, 0.55];

/// Finds the largest picture the machine can draw at full speed.
///
/// With vertical sync on there is no telling how much time is to spare, so it drops when frames run
/// late and later tries a step back up, waiting longer each time that fails.
#[derive(Debug, Clone)]
pub struct Governor {
    pub step: usize,
    sum: f32,
    n: u32,
    since: f32,
    wait: f32,
    /// Frame time before the last drop, to see whether it helped.
    before: Option<f32>,
    hold: f32,
    raised: bool,
}
impl Default for Governor {
    fn default() -> Self {
        Self { step: 0, sum: 0., n: 0, since: 0., wait: 8., before: None, hold: 0., raised: false }
    }
}
impl Governor {
    const LATE: f32 = 1. / 57.;
    pub fn tick(&mut self, dt: f32) {
        // Loading and window switches are not slow drawing
        if dt > 0.12 {
            (self.sum, self.n) = (0., 0);
            return;
        }
        self.sum += dt;
        self.n += 1;
        self.since += dt;
        self.hold -= dt;
        if self.sum < 0.8 || self.n < 12 {
            return;
        }
        let avg = self.sum / self.n as f32;
        (self.sum, self.n) = (0., 0);
        if let Some(b) = self.before.take()
            && avg > Self::LATE
            && avg > b * 0.95
        {
            // A smaller picture made no difference: a frame cap, or the processor, sets the pace
            self.step -= 1;
            self.since = 0.;
            self.hold = 60.;
            return;
        }
        if avg > Self::LATE && self.hold <= 0. && self.step + 1 < STEPS.len() {
            if self.raised && self.since < 6. {
                self.wait = (self.wait * 2.).min(120.);
            }
            self.raised = false;
            self.before = Some(avg);
            self.step += 1;
            self.since = 0.;
        } else if avg <= Self::LATE && self.step > 0 && self.since > self.wait {
            self.step -= 1;
            self.since = 0.;
            self.raised = true;
        }
    }
}

pub fn setup(mut c: Commands, plan: Option<Res<crate::shots::Plan>>) {
    let out = plan.and_then(|p| p.target.clone()).map_or_else(RenderTarget::default, |t| RenderTarget::Image(t.into()));
    c.insert_resource(Output(out.clone()));
    c.spawn((Camera3d::default(), Msaa::Off, Tonemapping::TonyMcMapface, out.clone(), IsDefaultUiCamera, bevy::camera::ShadowLodOrigin));
    let ui = c.spawn((Presenter, Camera2d, Camera { order: 1, is_active: false, ..default() }, Msaa::Off, out)).id();
    c.spawn((
        Backdrop,
        UiTargetCamera(ui),
        GlobalZIndex(-100),
        Visibility::Hidden,
        ImageNode::default(),
        Node { position_type: PositionType::Absolute, width: percent(100), height: percent(100), ..default() },
    ));
}

/// Where finished frames go: the window, or an image when running headless.
#[derive(Resource)]
pub struct Output(RenderTarget);

#[allow(clippy::too_many_arguments, clippy::type_complexity)]
pub fn resolution(
    mut c: Commands,
    out: Res<Output>,
    set: Res<Settings>,
    race: Res<Race>,
    time: Res<Time<Real>>,
    screen: Res<State<Screen>>,
    headless: Option<Res<crate::shots::Plan>>,
    windows: Query<&Window>,
    mut images: ResMut<Assets<Image>>,
    cam: Query<Entity, With<Camera3d>>,
    mut ui: Query<(Entity, &mut Camera), With<Presenter>>,
    mut back: Query<(&mut ImageNode, &mut Visibility), With<Backdrop>>,
    mut gov: Local<Governor>,
    mut now: Local<Option<UVec2>>,
) {
    if set.res == 0 && *screen.get() == Screen::Race && !race.paused && headless.is_none() {
        gov.tick(time.delta_secs());
    }
    let k = if set.res == 0 { STEPS[gov.step] } else { STEPS[set.res - 1] };
    let full = windows.iter().next().map_or(UVec2::new(1280, 800), |w| w.physical_size());
    let want = (k < 1. && full.min_element() > 0).then(|| (full.as_vec2() * k).as_uvec2().max(UVec2::splat(64)));
    if *now == want {
        return;
    }
    *now = want;
    let (Ok(cam), Ok((ui, mut uc)), Ok((mut im, mut vis))) = (cam.single(), ui.single_mut(), back.single_mut()) else { return };
    match want {
        Some(s) => {
            let h = images.add(Image::new_target_texture(s.x, s.y, TextureFormat::Rgba8UnormSrgb, None));
            im.image = h.clone();
            c.entity(cam).insert(RenderTarget::Image(h.into())).remove::<IsDefaultUiCamera>();
            c.entity(ui).insert(IsDefaultUiCamera);
        }
        None => {
            im.image = default();
            c.entity(cam).insert((out.0.clone(), IsDefaultUiCamera));
            c.entity(ui).remove::<IsDefaultUiCamera>();
        }
    }
    uc.is_active = want.is_some();
    *vis = if want.is_some() { Visibility::Inherited } else { Visibility::Hidden };
    info!("drawing at {:.0}%", k * 100.);
}

#[derive(Resource)]
pub struct CamRig {
    pub snap: bool,
    yaw: f32,
    pos: Vec3,
    look_y: f32,
    fov: f32,
    t: f32,
    /// Showroom: angle around the kart, and how the shot is framed.
    turn: f32,
    frame: Vec4,
}
impl Default for CamRig {
    fn default() -> Self {
        Self { snap: true, yaw: 0., pos: Vec3::ZERO, look_y: 0., fov: 1.1, t: 0., turn: 2.6, frame: Vec4::new(5.4, 1.5, 1.45, 0.12) }
    }
}

#[allow(clippy::too_many_arguments)]
pub fn camera(
    time: Res<Time>,
    screen: Res<State<Screen>>,
    t: Res<Track>,
    ctl: Res<Controls>,
    sel: Res<MenuSel>,
    mut race: ResMut<Race>,
    mut rig: ResMut<CamRig>,
    q: Query<&Kart, With<Player>>,
    mut cam: Query<(&mut Transform, &mut Projection), With<Camera3d>>,
    mut dome: Query<&mut Transform, (With<world::SkyDome>, Without<Camera3d>)>,
) {
    let dt = time.delta_secs();
    let (Ok(k), Ok((mut tr, mut proj))) = (q.single(), cam.single_mut()) else { return };
    rig.t += dt;
    let intro = race.clock < -3.0;
    let (eye, target, fov) = if *screen.get() == Screen::Menu {
        // Showroom: distance, height, sideways shift, look height
        let want = match sel.page {
            Page::Title => Vec4::new(5.4, 1.5, 1.45, 0.12),
            Page::Racer => Vec4::new(5.5, 1.5, 1.65, -0.35),
            Page::Garage => Vec4::new(5.2, 1.5, 1.4, -0.35),
            Page::Track => Vec4::new(8.5, 3.4, 0., -0.4),
            Page::Options => Vec4::new(6.4, 2., 2.2, 0.3),
        };
        let first = rig.fov == 1.1;
        rig.frame = if first { want } else { rig.frame + (want - rig.frame) * (1. - (-6. * dt).exp()) };
        let idle = if sel.page == Page::Garage { 0.35 } else { 0.12 };
        rig.turn += (ctl.turn * 2.8 + if ctl.turn == 0. { (rig.t * 0.22).cos() * idle } else { 0. }) * dt;
        let v = rig.frame;
        let f = t.frame(k.s);
        let dir = Quat::from_rotation_y(k.yaw + rig.turn) * Vec3::Z;
        let eye = k.pos + dir * v.x + Vec3::Y * v.y;
        let side = (k.pos - eye).cross(Vec3::Y).normalize();
        rig.snap = true;
        (eye.with_y(eye.y.max(f.pos.y + 0.9)), k.pos + Vec3::Y * v.w - side * v.z, 0.85)
    } else if *screen.get() == Screen::Results || race.done_t.is_some() {
        // Victory orbit
        let a = rig.t * 0.35;
        let eye = k.pos + Vec3::new(a.sin() * 5.4, 2.1, a.cos() * 5.4);
        let g = t.ground(k.s, k.lat).unwrap_or(k.pos.y);
        rig.snap = true;
        // Results sit on the left, so frame the winner on the right
        let side = (k.pos - eye).cross(Vec3::Y).normalize();
        let shift = if *screen.get() == Screen::Results { 1.7 } else { 0. };
        (eye.with_y(eye.y.max(g + 1.2)), k.pos + Vec3::Y * 0.8 - side * shift, 0.95)
    } else {
        if rig.snap {
            rig.yaw = k.yaw;
            rig.pos = k.pos;
            rig.look_y = k.pos.y;
            rig.snap = false;
        }
        let want = k.yaw + wrap_angle(k.travel - k.yaw) * 0.45;
        let want = if k.spin_t > 0. { rig.yaw } else { want };
        rig.yaw += wrap_angle(want - rig.yaw) * (1. - (-7.5 * dt).exp());
        // Ease vertical movement so kerbs and hops do not jolt the view
        rig.look_y = damp(rig.look_y, k.pos.y, if k.grounded { 12. } else { 7. }, dt);
        rig.pos = k.pos.with_y(rig.look_y);
        let back = if k.input.look_back && k.finish.is_none() { -1. } else { 1. };
        let f = heading(rig.yaw) * back;
        let grade = t.frame(k.s).grade * heading(k.yaw).dot(t.frame(k.s).tan) * back;
        let rush = if k.boosting() { 1. } else { 0. };
        let fast = (k.speed / BASE_SPEED).clamp(0., 1.2);
        let dist = 4.9 + 0.7 * fast + 0.5 * rush;
        let mut eye = rig.pos - f * dist + Vec3::Y * (2.25 - grade * dist * 0.75);
        let (s, d) = t.locate(eye, k.s);
        if let Some(g) = t.ground(s, d) {
            eye.y = eye.y.max(g + 1.1);
        }
        let mut target = rig.pos + f * 5. + Vec3::Y * (0.95 + grade * 4.);
        if intro {
            // Swoop in from beside the grid
            let u = smooth(-4.2, -3.0, race.clock);
            eye = eye.lerp(k.pos + t.frame(k.s).right * -7. + Vec3::Y * 4. + f * 5., 1. - u);
            target = target.lerp(k.pos, 1. - u);
        }
        let sh = race.shake;
        eye += Vec3::new((rig.t * 61.).sin(), (rig.t * 73.).cos(), (rig.t * 53.).sin()) * sh * 0.35;
        (eye, target, 1.08 + 0.12 * fast + 0.2 * rush)
    };
    race.shake = damp(race.shake, 0., 6., dt);
    rig.fov = if rig.snap { fov } else { damp(rig.fov, fov, 5., dt) };
    *tr = Transform::from_translation(eye).looking_at(target, Vec3::Y);
    if let Projection::Perspective(p) = &mut *proj {
        p.fov = rig.fov;
        p.far = 4200.;
    }
    for mut d in &mut dome {
        d.translation = eye;
    }
}

/// Apply theme mood and graphics quality to the camera.
pub fn apply_look(
    mut c: Commands,
    mood: Option<Res<world::Mood>>,
    set: Res<Settings>,
    cam: Query<Entity, With<Camera3d>>,
    mut sun: Query<&mut bevy::light::CascadeShadowConfig, With<world::Sun>>,
    mut last: Local<Option<usize>>,
    mut map: ResMut<DirectionalLightShadowMap>,
) {
    let (Some(m), Ok(e)) = (mood, cam.single()) else { return };
    if *last == Some(set.quality) && !m.is_changed() {
        return;
    }
    *last = Some(set.quality);
    let mut grade = ColorGrading::default();
    grade.global.exposure = m.exposure;
    grade.global.post_saturation = m.saturation;
    let mut cam = c.entity(e);
    cam.insert((
        DistanceFog {
            color: m.fog,
            directional_light_color: m.fog_sun,
            directional_light_exponent: 14.,
            falloff: FogFalloff::from_visibility_squared(m.fog_far),
        },
        bevy::light::EnvironmentMapLight {
            diffuse_map: m.env.0.clone(),
            specular_map: m.env.1.clone(),
            intensity: m.env_intensity,
            ..default()
        },
        grade,
        // The sky and materials leave tone mapping to the end of the frame
        bevy::camera::Hdr,
    ));
    cam.remove::<(Fxaa, Smaa, Bloom)>();
    let bloom = Bloom { intensity: m.bloom, max_mip_dimension: if set.quality == 2 { 512 } else { 256 }, ..Bloom::NATURAL };
    let (size, casc, dist) = match set.quality {
        0 => {
            cam.insert(Fxaa::default());
            (1024, 2, 60.)
        }
        1 => {
            cam.insert((Smaa::default(), bloom));
            (2048, 3, 120.)
        }
        _ => {
            cam.insert((Smaa { preset: bevy::anti_alias::smaa::SmaaPreset::Ultra }, bloom));
            (4096, 4, 220.)
        }
    };
    if map.size != size {
        map.size = size;
    }
    for mut s in &mut sun {
        *s = bevy::light::CascadeShadowConfigBuilder { num_cascades: casc, maximum_distance: dist, first_cascade_far_bound: 15., ..default() }.build();
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    /// Frame time on a display that waits for `hz`.
    fn run(g: &mut Governor, secs: f32, hz: f32, cost: impl Fn(f32) -> f32) {
        let mut t = 0.;
        while t < secs {
            let dt = cost(STEPS[g.step]).max(1. / hz);
            g.tick(dt);
            t += dt;
        }
    }
    #[test]
    fn resolution_settles_where_frames_are_on_time() {
        let mut g = Governor::default();
        run(&mut g, 60., 60., |_| 0.010);
        assert_eq!(g.step, 0, "fast enough already");
        // Needs about 75% to hit 60
        let heavy = |k: f32| 0.004 + 0.021 * k * k;
        run(&mut g, 300., 60., heavy);
        run(&mut g, 4., 60., heavy);
        assert!(heavy(STEPS[g.step]) < 1. / 55. && g.step > 0, "{g:?}");
        // Then the scene gets easy again
        run(&mut g, 600., 60., |_| 0.010);
        assert_eq!(g.step, 0);
    }
    #[test]
    fn a_frame_cap_does_not_shrink_the_picture() {
        let mut g = Governor::default();
        run(&mut g, 30., 40., |_| 0.008);
        assert_eq!(g.step, 0);
    }
}
