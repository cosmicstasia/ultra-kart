//! Cameras, graphics quality, and keeping the frame rate up.
use crate::{kart::*, pad::*, race::*, rays::Rays, track::*, ui::MenuSel, ui::Page, util::*, world};
use bevy::{
    anti_alias::{contrast_adaptive_sharpening::ContrastAdaptiveSharpening, fxaa::Fxaa, smaa::Smaa},
    camera::{ClearColorConfig, RenderTarget, visibility::RenderLayers},
    core_pipeline::tonemapping::Tonemapping,
    light::DirectionalLightShadowMap,
    post_process::bloom::{Bloom, BloomCompositeMode, BloomPrefilter},
    prelude::*,
    render::{render_resource::{TextureFormat, TextureUsages}, view::ColorGrading},
};

/// The camera following one player.
#[derive(Component)]
pub struct Eye(pub usize);
/// What only one player's camera sees.
pub fn layer(player: usize) -> usize {
    player + 1
}
/// Where a player's picture goes: left, top, width and height as fractions of the screen.
pub fn region(i: usize, n: usize, stacked: bool) -> [f32; 4] {
    match (n, stacked) {
        (1, _) => [0., 0., 1., 1.],
        (2, true) => [0., 0.5 * i as f32, 1., 0.5],
        (2, false) => [0.5 * i as f32, 0., 0.5, 1.],
        _ => [0.5 * (i % 2) as f32, 0.5 * (i / 2) as f32, 0.5, 0.5],
    }
}
/// How many pictures the screen is shared between right now.
fn views(screen: &Screen, set: &Settings, sel: &MenuSel) -> usize {
    if *screen == Screen::Race || (*screen == Screen::Menu && sel.configuring()) { set.humans } else { 1 }
}

/// Shows the 3D pictures and the interface when there are several, or one smaller than the screen.
#[derive(Component)]
pub struct Presenter;
#[derive(Component)]
pub struct Backdrop(usize);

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
    c.spawn((eye(0), out.clone(), IsDefaultUiCamera, bevy::camera::ShadowLodOrigin));
    let ui = c.spawn((Presenter, Camera2d, Camera { order: 10, is_active: false, ..default() }, Msaa::Off, out)).id();
    for i in 0..MAX_PLAYERS {
        c.spawn((
            Backdrop(i),
            UiTargetCamera(ui),
            GlobalZIndex(-100),
            Visibility::Hidden,
            ImageNode::default(),
            Node { position_type: PositionType::Absolute, ..default() },
        ));
    }
}
fn eye(i: usize) -> impl Bundle {
    (Eye(i), Camera3d { depth_texture_usages: (TextureUsages::RENDER_ATTACHMENT | TextureUsages::TEXTURE_BINDING).into(), ..default() }, Camera { order: i as isize, ..default() }, Msaa::Off, Tonemapping::TonyMcMapface, RenderLayers::from_layers(&[0, layer(i)]))
}

/// Where finished frames go: the window, or an image when running headless.
#[derive(Resource)]
pub struct Output(RenderTarget);

#[allow(clippy::too_many_arguments, clippy::type_complexity)]
pub fn resolution(
    mut c: Commands,
    out: Res<Output>,
    sel: Res<MenuSel>,
    (set, battle): (Res<Settings>, Res<crate::battle::Battle>),
    race: Res<Race>,
    time: Res<Time<Real>>,
    screen: Res<State<Screen>>,
    headless: Option<Res<crate::shots::Plan>>,
    windows: Query<&Window>,
    mut images: ResMut<Assets<Image>>,
    cams: Query<(Entity, &Eye)>,
    mut ui: Query<(Entity, &mut Camera), With<Presenter>>,
    mut back: Query<(&Backdrop, &mut ImageNode, &mut Node, &mut Visibility)>,
    mut gov: Local<Governor>,
    mut now: Local<Option<(UVec2, usize, bool, bool)>>,
) {
    if set.res == 0 && *screen.get() == Screen::Race && !race.paused && headless.is_none() {
        gov.tick(time.delta_secs());
    }
    let k = if set.res == 0 { STEPS[gov.step] } else { STEPS[set.res - 1] };
    let full = headless.as_ref().map(|p| p.pixels()).or_else(|| windows.iter().next().map(|w| w.physical_size())).unwrap_or(UVec2::new(1280, 800));
    let n = views(screen.get(), &set, &sel);
    let stacked = set.stacked || (*screen.get() == Screen::Menu && sel.configuring());
    // A mirrored race is drawn as ever, and the picture turned over
    let flip = set.flipped(screen.get(), &battle);
    let want = ((k < 1. || n > 1 || flip) && full.min_element() > 0).then(|| ((full.as_vec2() * k).as_uvec2(), n, stacked, flip));
    if *now == want {
        return;
    }
    *now = want;
    let Ok((ui, mut uc)) = ui.single_mut() else { return };
    let mut ids: Vec<(usize, Entity)> = cams.iter().map(|(e, i)| (i.0, e)).collect();
    ids.sort_unstable();
    while ids.len() > n {
        if let Some((_, e)) = ids.pop() {
            c.entity(e).despawn();
        }
    }
    while ids.len() < n {
        let i = ids.len();
        ids.push((i, c.spawn(eye(i)).id()));
    }
    for (b, mut im, mut node, mut vis) in &mut back {
        let i = b.0;
        let (Some((size, ..)), Some((_, cam))) = (want, ids.get(i)) else {
            im.image = default();
            *vis = Visibility::Hidden;
            continue;
        };
        let [x, y, w, h] = region(i, n, stacked);
        let s = (size.as_vec2() * Vec2::new(w, h)).as_uvec2().max(UVec2::splat(64));
        let p = images.add(Image::new_target_texture(s.x, s.y, TextureFormat::Rgba8UnormSrgb, None));
        im.image = p.clone();
        im.flip_x = flip;
        (node.left, node.top, node.width, node.height) = (percent(x * 100.), percent(y * 100.), percent(w * 100.), percent(h * 100.));
        *vis = Visibility::Inherited;
        c.entity(*cam).insert(RenderTarget::Image(p.into())).remove::<IsDefaultUiCamera>();
    }
    if want.is_some() {
        c.entity(ui).insert(IsDefaultUiCamera);
    } else {
        c.entity(ids[0].1).insert((out.0.clone(), IsDefaultUiCamera));
        c.entity(ui).remove::<IsDefaultUiCamera>();
    }
    uc.is_active = want.is_some();
    uc.clear_color = ClearColorConfig::Custom(Color::BLACK);
    info!("drawing {n} at {:.0}%", k * 100.);
}

/// One rig per player.
#[derive(Resource, Default)]
pub struct Rigs(pub [CamRig; MAX_PLAYERS]);

pub struct CamRig {
    pub snap: bool,
    yaw: f32,
    pos: Vec3,
    look_y: f32,
    fov: f32,
    t: f32,
    /// How far back walls let the camera hang, 0 to 1.
    room: f32,
    /// The slope the view leans with.
    slope: Spring,
    /// How far the camera has risen to clear the ground and see over a crest.
    over: Spring,
    /// Leaning into a slide: sideways shift and tilt.
    lean: f32,
    /// How settled the view is into flight, 0 to 1.
    air: f32,
    /// Showroom: angle around the kart, and how the shot is framed.
    turn: f32,
    frame: Vec4,
}
impl Default for CamRig {
    fn default() -> Self {
        Self { snap: true, yaw: 0., pos: Vec3::ZERO, look_y: 0., fov: 1.1, t: 0., room: 1., slope: default(), over: default(), lean: 0., air: 0., turn: 2.6, frame: Vec4::new(5.4, 1.5, 1.45, 0.12) }
    }
}

/// A value that eases towards a goal without ever changing speed abruptly.
#[derive(Default, Clone, Copy)]
struct Spring {
    at: f32,
    v: f32,
}
impl Spring {
    fn to(&mut self, goal: f32, rate: f32, dt: f32) -> f32 {
        let a = self.at - goal;
        let b = self.v + rate * a;
        let e = (-rate * dt).exp();
        (self.at, self.v) = (goal + (a + b * dt) * e, (self.v - rate * b * dt) * e);
        self.at
    }
}

/// One frame of the view from behind a kart.
struct Chase {
    eye: Vec3,
    target: Vec3,
    fov: f32,
    tilt: f32,
}

impl CamRig {
    /// Follow a kart from behind.
    fn chase(&mut self, k: &Kart, t: &Track, clock: f32, dt: f32) -> Chase {
        let fresh = std::mem::take(&mut self.snap);
        if fresh {
            self.yaw = k.yaw;
            self.pos = k.pos;
            self.look_y = k.pos.y;
            self.over = default();
        }
        // In a slide, look where the kart is going rather than where it points
        let sliding = k.drift_dir != 0.;
        let want = k.yaw + wrap_angle(k.travel - k.yaw) * if sliding { 0.62 } else { 0.45 };
        let want = if k.spin_t > 0. { self.yaw } else { want };
        self.yaw += wrap_angle(want - self.yaw) * (1. - (-7.5 * dt).exp());
        // Ease vertical movement so kerbs and hops do not jolt the view
        self.look_y = damp(self.look_y, k.pos.y + k.hover * 0.52, if k.grounded { 12. } else { 7. }, dt);
        self.pos = k.pos.with_y(self.look_y);
        let back = if k.input.look_back && k.finish.is_none() { -1. } else { 1. };
        let f = heading(self.yaw) * back;
        let road = t.frame(k.s);
        // Lean with the hill as a whole. The road's own samples each have their own slope, and following
        // those would jolt the view many times a second.
        let hill = if t.arena.is_some() {
            let n = t.up(k.pos, k.s, k.lat);
            if k.grounded { -n.dot(f) / n.y.max(0.3) } else { 0. }
        } else {
            t.slope(k.s, k.speed.max(0.) * back) * f.dot(road.tan)
        };
        if fresh {
            self.slope = Spring { at: hill, v: 0. };
        }
        let grade = self.slope.to(hill, 6.5, dt) + k.hover * road.bank * f.dot(road.right);
        let rush = if k.boosting() { 1. } else { 0. };
        let fast = (k.speed / BASE_SPEED).clamp(0., 1.2);
        // Lean in and swing wide as a slide builds, so the way out of the bend stays in view
        let held = if sliding { k.drift_dir * (0.45 + 0.55 * (k.slip.abs() / 0.45).min(1.)) } else { 0. };
        self.lean = damp(self.lean, held, if sliding { 3.5 } else { 6. }, dt);
        self.air = damp(self.air, k.glide as i32 as f32, 2.6, dt);
        // Roll around the driver's line, not the camera lens. Retain
        // enough horizon to judge steep banks on a small screen.
        let roll = k.hover * road.bank.atan() * 0.67 * f.dot(road.tan);
        let up = Quat::from_axis_angle(-f, roll) * Vec3::Y;
        let tilt = self.lean * -0.045 - k.banking() * 0.22 * self.air + roll;
        let wide = self.lean * 0.55;
        // Hang back in flight, so the wing does not hide what is ahead
        let dist = 4.9 + 0.7 * fast + 0.5 * rush + 2.4 * self.air;
        let mut eye = self.pos - f * dist + up * (2.25 + 1.5 * self.air) - Vec3::Y * grade * dist * 0.75;
        // Rise to clear the ground, and to keep the kart in sight as it drops away over a crest
        let (s, d) = t.locate(eye, k.s);
        let under = t.floor(eye, s, d);
        let mut need = under.map_or(0., |g| g + 1.1 - eye.y).max(0.);
        if t.course.is_some() {
            let low = k.pos.y + 0.6;
            for u in [0.25, 0.45, 0.65, 0.82] {
                let p = eye.lerp(k.pos, u).with_y(eye.y.max(k.pos.y) + 0.5);
                let (s, d) = t.locate(p, k.s);
                need = need.max(t.floor(p, s, d).map_or(0., |g| (g + 0.3 - low * u) / (1. - u) - eye.y));
            }
        }
        let need = need.min(6.);
        eye.y += self.over.to(need, if need > self.over.at { 9. } else { 3.5 }, dt).max(0.);
        // However sudden the rise, never below ground
        if let Some(g) = under {
            eye.y = eye.y.max(g + 0.45);
        }
        let across = f.cross(Vec3::Y);
        eye -= across * wide * back;
        let mut target = self.pos + f * 5. + across * wide * 1.5 * back + up * 0.95 + Vec3::Y * grade * 4.;
        if clock < -3.0 {
            // Swoop in from beside the grid
            let u = smooth(-4.2, -3.0, clock);
            eye = eye.lerp(k.pos + f.cross(Vec3::Y) * -7. + Vec3::Y * 4. + f * 5., 1. - u);
            target = target.lerp(k.pos, 1. - u);
        }
        if let Some(a) = &t.arena {
            // In at once when a wall comes between, and gently back out
            let head = k.pos + Vec3::Y * 1.45;
            let u = a.sight(head, eye);
            self.room = if u < self.room { u } else { damp(self.room, u, 3.5, dt) };
            eye = a.lens(head, head.lerp(eye, self.room));
        }
        Chase { eye, target, fov: 1.08 + 0.12 * fast + 0.08 * self.air + 0.2 * rush + 0.05 * self.lean.abs(), tilt }
    }
}

/// Views in the look round the track.
pub const SCENES: usize = 4;

/// The camera's place and aim, `u` of the way through the look round the track.
/// It visits the first arch, the flight, a machine and the grid, whatever the track has of those.
fn tour(t: &Track, u: f32, shift: usize) -> (Vec3, Vec3) {
    let at = (u * SCENES as f32).clamp(0., SCENES as f32 - 0.001);
    let (scene, v) = ((at as usize + shift) % SCENES, at.fract());
    // Gently in and out, never stopping
    let v = v + (v * std::f32::consts::TAU).sin() * -0.05;
    if let Some(a) = &t.arena {
        let [p, q, l, m] = a.def.scenes[scene].map(Vec3::from);
        return (p.lerp(q, v), l.lerp(m, v));
    }
    let look = |s: f32, d: f32, up: f32| t.point(s, d) + Vec3::Y * up;
    let sweep = |s: f32, from: Vec3, to: Vec3, ahead: f32, up: f32| {
        let p = from.lerp(to, v);
        (look(s + p.x, p.y, p.z), look(s + p.x + ahead, p.y * 0.2, up))
    };
    let hw = |s: f32| t.frame(s).hw;
    match scene {
        0 => {
            let s = t.len * 0.12 - 62.;
            let w = hw(s) * 0.7;
            sweep(s, Vec3::new(0., -w, 7.5), Vec3::new(34., w * 0.6, 4.), 46., 5.)
        }
        1 => {
            let s = t.glides.first().map_or(t.len * 0.5, |g| g.0) - 34.;
            let up = if t.glides.is_empty() { 6.5 } else { 13. };
            sweep(s, Vec3::new(0., hw(s) * 0.4, 5.), Vec3::new(38., 0., up), 60., 3.)
        }
        2 => {
            let s = t.machines.first().map_or(t.len * 0.75, |m| m.s) - 48.;
            let w = hw(s) * 0.8;
            sweep(s, Vec3::new(0., w, 3.), Vec3::new(26., -w * 0.5, 5.5), 34., 2.5)
        }
        // Back over the grid to the racers' faces
        _ => {
            let p = Vec3::new(30., 7., 5.2).lerp(Vec3::new(9., -3., 2.2), v);
            (look(p.x, p.y, p.z), look(p.x - 26., 0., 1.4))
        }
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
    mut rigs: ResMut<Rigs>,
    (set, battle): (Res<Settings>, Res<crate::battle::Battle>),
    q: Query<(&Kart, &Player)>,
    mut cams: Query<(&Eye, &mut Transform, &mut Projection), With<Camera3d>>,
    mut dome: Query<&mut Transform, (With<world::SkyDome>, Without<Camera3d>)>,
) {
    let dt = time.delta_secs();
    let n = cams.iter().len();
    let mut mean = Vec3::ZERO;
    for (Eye(i), mut tr, mut proj) in &mut cams {
        let i = *i;
        // Results show whoever came home first
        let best = q.iter().min_by_key(|k| k.0.rank).map(|k| k.0);
        let k = if *screen.get() == Screen::Results { best } else { q.iter().find(|k| k.1.0 == i).map(|k| k.0) };
        let Some(k) = k else { continue };
        let rig = &mut rigs.0[i];
        let mut tilt = 0.;
        rig.t += dt;
        let (eye, target, fov) = if *screen.get() == Screen::Race && race.touring() {
            rig.snap = true;
            // Split screens each start on a different view
            let (eye, target) = tour(&t, (race.clock - READY) / TOUR + 1., i);
            (eye, target, 0.92)
        } else if *screen.get() == Screen::Menu {
            // Showroom: distance, height, sideways shift, look height
            let want = match sel.page {
                Page::Title => Vec4::new(5.4, 1.5, 1.45, 0.12),
                Page::Racer => Vec4::new(5.5, 1.5, 1.65, -0.35),
                // Back and up, to fit an open glider in
                Page::Setup | Page::Garage if sel.shows(i, crate::racers::GLIDER) => Vec4::new(8.6, 2.0, 2.3, 0.15),
                Page::Setup | Page::Garage if sel.shows(i, crate::racers::TIRES) => Vec4::new(5.4, 2.15, 1.40, 0.05),
                Page::Setup | Page::Garage => Vec4::new(5.2, 1.5, 1.4, -0.35),
                Page::Track | Page::Arena | Page::Cup | Page::Join => Vec4::new(8.5, 3.4, 0., -0.4),
                Page::Options | Page::Credits => Vec4::new(6.4, 2., 2.2, 0.3),
            };
            let want = if sel.configuring() && set.humans > 1 {
                // The upper and lower half in two-player have the same height
                // as a four-player tile but twice its horizontal field.
                let glider = sel.shows(i, crate::racers::GLIDER);
                let wheels = sel.shows(i, crate::racers::TIRES);
                let shift = if set.humans == 2 { 1. } else { 1.65 };
                Vec4::new(if glider { 9.4 } else { 5.6 }, if wheels { 2.55 } else { 1.8 },
                    shift * if glider { 1.58 } else { 1. }, if wheels { 1.15 } else { 0.68 })
            } else { want };
            let first = rig.fov == 1.1;
            rig.frame = if first { want } else { rig.frame + (want - rig.frame) * (1. - (-6. * dt).exp()) };
            let idle = if matches!(sel.page, Page::Garage | Page::Setup) { 0.35 } else { 0.12 };
            let turn = if sel.configuring() { ctl.each[i].turn } else { ctl.turn };
            rig.turn += (turn * 2.8 + if turn == 0. { (rig.t * 0.22).cos() * idle } else { 0. }) * dt;
            let v = rig.frame;
            let f = t.frame(k.s);
            let dir = Quat::from_rotation_y(k.yaw + rig.turn) * Vec3::Z;
            let eye = k.pos + dir * v.x + Vec3::Y * v.y;
            let side = (k.pos - eye).cross(Vec3::Y).normalize();
            rig.snap = true;
            (eye.with_y(eye.y.max(f.pos.y + 0.9)), k.pos + Vec3::Y * v.w - side * v.z, 0.85)
        } else if *screen.get() == Screen::Podium {
            let f = t.frame(PODIUM);
            let a = (rig.t * 0.25).sin() * 0.35;
            let look = f.pos + Vec3::Y * 1.75;
            let dir = Quat::from_rotation_y(a) * -f.tan;
            rig.snap = true;
            (look + dir * 9.4 + Vec3::Y * 1.0, look - Vec3::Y * 0.45, 0.85)
        } else if *screen.get() == Screen::Results || k.finish.is_some() {
            // Victory orbit
            let a = rig.t * 0.35;
            let eye = k.pos + Vec3::new(a.sin() * 5.4, 2.1, a.cos() * 5.4);
            let g = t.floor(k.pos, k.s, k.lat).unwrap_or(k.pos.y);
            rig.snap = true;
            // Results sit on the left, so frame the winner on the right
            let side = (k.pos - eye).cross(Vec3::Y).normalize();
            let shift = if *screen.get() == Screen::Results { 1.7 } else { 0. };
            let shift = if set.flipped(screen.get(), &battle) { -shift } else { shift };
            let mut eye = eye.with_y(eye.y.max(g + 1.2));
            if let Some(a) = &t.arena {
                eye = a.lens(k.pos + Vec3::Y * 1.3, eye);
            }
            (eye, k.pos + Vec3::Y * 0.8 - side * shift, 0.95)
        } else {
            let shot = rig.chase(k, &t, race.clock, dt);
            tilt = shot.tilt;
            let sh = race.me[i].shake;
            let jolt = Vec3::new((rig.t * 61.).sin(), (rig.t * 73.).cos(), (rig.t * 53.).sin()) * sh * 0.35;
            (shot.eye + jolt, shot.target, shot.fov)
        };
        race.me[i].shake = damp(race.me[i].shake, 0., 6., dt);
        rig.fov = if rig.snap { fov } else { damp(rig.fov, fov, 5., dt) };
        *tr = Transform::from_translation(eye).looking_at(target, Vec3::Y);
        tr.rotate_local_z(tilt);
        mean += eye / n as f32;
        if let Projection::Perspective(p) = &mut *proj {
            // Wide, shallow pictures would otherwise show too much to the sides, and tall ones too little
            let [_, _, w, h] = region(i, n, set.stacked);
            p.fov = rig.fov * if *screen.get() == Screen::Race && n == 2 { if h < w { 0.8 } else { 1.12 } } else { 1. };
            p.far = 4200.;
        }
    }
    for mut d in &mut dome {
        d.translation = mean;
    }
}

/// Apply theme mood and graphics quality to the camera.
pub fn apply_look(
    mut c: Commands,
    mood: Option<Res<world::Mood>>,
    set: Res<Settings>,
    cams: Query<(Entity, Ref<Eye>)>,
    mut sun: Query<&mut bevy::light::CascadeShadowConfig, With<world::Sun>>,
    mut last: Local<Option<(usize, usize)>>,
    mut map: ResMut<DirectionalLightShadowMap>,
    rays: Res<Rays>,
) {
    let Some(m) = mood else { return };
    let n = cams.iter().len();
    if *last == Some((set.quality, n)) && !m.is_changed() && !cams.iter().any(|c| c.1.is_added()) {
        return;
    }
    *last = Some((set.quality, n));
    let mut grade = ColorGrading::default();
    grade.global.exposure = m.exposure;
    grade.global.post_saturation = m.saturation;
    let mut shadow = (1024, 2, 60.);
    for (e, _) in &cams {
        let mut cam = c.entity(e);
        cam.insert((
            DistanceFog {
                color: m.fog,
                directional_light_color: m.fog_sun,
                // The ground's shader reads 15 as a sign that rays are traced
                directional_light_exponent: if *rays == Rays::On && set.quality == 3 { 15. } else { 14. },
                falloff: FogFalloff::from_visibility_squared(m.fog_far),
            },
            bevy::light::EnvironmentMapLight {
                diffuse_map: m.env.0.clone(),
                specular_map: m.env.1.clone(),
                intensity: m.env_intensity,
                ..default()
            },
            grade.clone(),
            // The sky and materials leave tone mapping to the end of the frame
            bevy::camera::Hdr,
        ));
        cam.remove::<(Fxaa, Smaa, Bloom)>();
        // Only what shines spills over. Blending in a blurred copy of everything would veil the whole picture
        let bloom = Bloom {
            intensity: m.bloom * 0.6,
            low_frequency_boost: 0.35,
            prefilter: BloomPrefilter { threshold: 1.1, threshold_softness: 0.4 },
            composite_mode: BloomCompositeMode::Additive,
            max_mip_dimension: if set.quality >= 2 { 512 } else { 256 },
            ..Bloom::NATURAL
        };
        // Win back what smoothing the edges and drawing a smaller picture take away
        cam.insert(ContrastAdaptiveSharpening { enabled: true, sharpening_strength: 0.4, denoise: false });
        shadow = match set.quality {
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
    }
    let (size, mut casc, mut dist) = shadow;
    // Every picture draws its own shadows
    if n > 1 {
        (casc, dist) = (2, 55.);
    }
    if map.size != size {
        map.size = size;
    }
    for mut s in &mut sun {
        *s = bevy::light::CascadeShadowConfigBuilder { num_cascades: casc, maximum_distance: dist, first_cascade_far_bound: 15., ..default() }.build();
    }
}

/// Eyes adjust on the way in and out of a hall, where little of the sky is seen.
pub fn indoors(mood: Option<Res<world::Mood>>, t: Res<Track>, mut cams: Query<(&Transform, &mut bevy::light::EnvironmentMapLight), With<Eye>>) {
    let Some(m) = mood else { return };
    if t.course.is_none() {
        return;
    }
    for (tr, mut env) in &mut cams {
        let p = tr.translation;
        let want = m.env_intensity * t.daylight(t.nearest(p.x, p.z).1 as f32 * t.ds);
        if (env.intensity - want).abs() > 0.001 {
            env.intensity = want;
        }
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
    /// How the view moves over a lap of each track: height of the kart in the picture, pitch, and the eye's own height.
    #[derive(Default, Clone, Copy, Debug)]
    struct Wobble { nod: f32, bob: f32, kick: f32, high: f32, low: f32 }
    fn film(i: usize, racer: usize) -> Wobble {
        use crate::{ai, racers::RACERS};
        let t = Track::new(i);
        let mut k = Kart::new(racer, RACERS[racer].build, &t, racer % 8);
        let mut brain = ai::Brain::new(racer as u32, 0.8);
        let mut rig = CamRig::default();
        let (mut pitch, mut seat, mut skip) = (vec![], vec![], 0);
        let mut time = 0.;
        while k.progress < t.len && time < 170. {
            k.ev = default();
            let see = ai::Sight { hazards: ai::hazards(&t, &k, time, &[]), tide: -99., ..default() };
            k.input = ai::drive(&mut brain, &k, &t, &see, 1. / 60.);
            k.clock = time;
            k.step(&t, 1. / 120.);
            k.input.drift_pressed = false;
            k.step(&t, 1. / 120.);
            k.touch_pads(&t);
            time += 1. / 60.;
            let c = rig.chase(&k, &t, time, 1. / 60.);
            let look = (c.target - c.eye).normalize();
            let to = k.pos + Vec3::Y * 0.6 - c.eye;
            // Flights, falls and hits are meant to move the view
            skip = if !k.grounded && k.air > 0.3 || k.respawn_t > 0. || k.spin_t > 0. { 45 } else { (skip - 1i32).max(0) };
            let p = look.y.asin().to_degrees();
            pitch.push((p, skip == 0));
            seat.push((to.normalize().y.asin().to_degrees() - p, skip == 0));
        }
        // What is left after taking away the slow part, which is the hill itself
        let shake = |v: &[(f32, bool)]| {
            let r = 12;
            let d: Vec<f32> = (r..v.len() - r).filter(|&i| v[i - r..=i + r].iter().all(|x| x.1)).map(|i| v[i].0 - v[i - r..=i + r].iter().map(|x| x.0).sum::<f32>() / (2 * r + 1) as f32).collect();
            (d.iter().map(|x| x * x).sum::<f32>() / d.len().max(1) as f32).sqrt()
        };
        let kick = pitch.windows(3).filter(|w| w.iter().all(|x| x.1)).map(|w| (w[2].0 - 2. * w[1].0 + w[0].0).abs()).fold(0., f32::max);
        let on = || seat.iter().filter(|s| s.1).map(|s| s.0);
        Wobble { nod: shake(&pitch), bob: shake(&seat), kick, high: on().fold(-90., f32::max), low: on().fold(90., f32::min) }
    }
    #[test]
    fn the_view_is_steady_over_hills() {
        let all: Vec<Wobble> = std::thread::scope(|s| {
            let runs: Vec<_> = (0..crate::tracks::TRACKS.len()).map(|i| s.spawn(move || film(i, 0))).collect();
            runs.into_iter().map(|r| r.join().unwrap()).collect()
        });
        for (i, w) in all.iter().enumerate() {
            let name = crate::tracks::def(i).name;
            println!("{name:22} nod {:.3} bob {:.3} kick {:.2} kart {:.1}..{:.1}", w.nod, w.bob, w.kick, w.low, w.high);
            // Following each sample of the road gave up to 0.78 and 6.8 here
            assert!(w.nod < 0.25 && w.bob < 0.7, "{name}: the view shakes {w:?}");
            assert!(w.kick < 0.6, "{name}: the view jolts {w:?}");
            assert!(w.low > -20. && w.high < 10., "{name}: the kart leaves the middle of the picture {w:?}");
        }
    }
}
