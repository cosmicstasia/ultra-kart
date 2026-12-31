//! Puts karts and drivers together from their parts, and brings them to life.
mod hover;
pub use hover::trail as hover_trail;
use crate::{kart::*, manner::*, materials::*, models::Pack, race::*, racers::*, track::*, util::*};
use bevy::{light::NotShadowCaster, mesh::MeshTag, platform::collections::HashMap, prelude::*};
use std::f32::consts::{PI, TAU};

struct Shape {
    near: Handle<Mesh>,
    far: Option<Handle<Mesh>>,
    pivot: Vec3,
    /// For markers: which way a number put there faces, and how big it is.
    face: (Quat, f32),
}
#[derive(Resource)]
pub struct KartArt {
    shapes: HashMap<String, Shape>,
    /// Figures for race numbers in a mirror.
    turned: [Handle<Mesh>; 10],
    bubble: Handle<StandardMaterial>,
    aura: Handle<StandardMaterial>,
    ball: Handle<Mesh>,
    glass: Handle<StandardMaterial>,
    /// A pool of light for under a kart, and a lamp of each colour to light it with.
    pool: Handle<Mesh>,
    sleeves: Vec<hover::Sleeve>,
    lamps: Vec<Handle<StandardMaterial>>,
}
impl KartArt {
    /// One of each look that a kart only takes on in the middle of a race.
    pub fn warm(&self, c: &mut Commands, kit: &Kit) -> Vec<Entity> {
        let mut all = vec![c.spawn((Mesh3d(self.shapes["steering"].near.clone()), MeshMaterial3d(kit.ghost.clone()), MeshTag::new(0))).id()];
        for m in [&self.bubble, &self.aura] {
            all.push(c.spawn((Mesh3d(self.ball.clone()), MeshMaterial3d(m.clone()), NotShadowCaster)).id());
        }
        if let Some(s) = self.sleeves.first() {
            all.push(c.spawn((Mesh3d(s.mesh.clone()), MeshMaterial3d(s.material.clone()), NotShadowCaster)).id());
        }
        all
    }
}
/// One figure of a race number, which has to read the right way round in a mirror too.
#[derive(Component)]
pub struct Digit {
    plain: Handle<Mesh>,
    turned: Handle<Mesh>,
    /// Where it goes, and which way is across.
    at: Vec3,
    across: Vec3,
}
/// Keep race numbers readable.
pub fn digits(set: Res<Settings>, battle: Res<crate::battle::Battle>, screen: Res<State<Screen>>, mut q: Query<(&Digit, &mut Mesh3d, &mut Transform)>) {
    let flip = set.flipped(&screen, &battle);
    for (d, mut m, mut t) in &mut q {
        let want = if flip { &d.turned } else { &d.plain };
        if m.0 != *want {
            m.0 = want.clone();
            t.translation = d.at + d.across * if flip { -1. } else { 1. };
        }
    }
}
/// The same shape seen in a mirror.
fn mirrored(m: &crate::geom::Mb) -> crate::geom::Mb {
    let mut m = m.clone();
    m.pos.iter_mut().chain(&mut m.nor).for_each(|v| v[0] = -v[0]);
    m.idx.chunks_exact_mut(3).for_each(|t| t.swap(1, 2));
    m
}

impl KartArt {
    pub fn tread(&self, build: Build) -> Handle<Image> {
        self.sleeves[build.0[TIRES] as usize].strip.clone()
    }
}
/// Read a marker triangle: its first corner points along X, and lies a hundredth of the size away.
fn facing(m: &crate::geom::Mb) -> (Quat, f32) {
    let [a, b, c] = match m.idx[..] {
        [a, b, c] => [a, b, c].map(|i| Vec3::from(m.pos[i as usize])),
        _ => return (Quat::IDENTITY, 0.),
    };
    let (x, z) = (a.normalize_or(Vec3::X), -(b - a).cross(c - a).normalize_or(Vec3::Y));
    (Quat::from_mat3(&Mat3::from_cols(x, z.cross(x), z)), a.length() * 100.)
}
fn pool() -> Mesh {
    let (n, mut pos, mut col) = (40u32, vec![[0f32, 0., 0.]], vec![[1f32; 4]]);
    for (r, k) in [(0.55, 0.85), (0.8, 0.3), (1., 0.)] {
        for i in 0..n {
            let a = i as f32 / n as f32 * TAU;
            pos.push([a.cos() * r, 0., a.sin() * r]);
            col.push([k, k, k, 1.]);
        }
    }
    let mut idx = vec![];
    for i in 0..n {
        let j = (i + 1) % n;
        idx.extend([0, 1 + j, 1 + i]);
        for k in [0, n] {
            let (a, b) = (1 + k + i, 1 + k + j);
            idx.extend([a, b, a + n, b, b + n, a + n]);
        }
    }
    Mesh::new(bevy::mesh::PrimitiveTopology::TriangleList, default())
        .with_inserted_attribute(Mesh::ATTRIBUTE_NORMAL, vec![[0f32, 1., 0.]; pos.len()])
        .with_inserted_attribute(Mesh::ATTRIBUTE_POSITION, pos)
        .with_inserted_attribute(Mesh::ATTRIBUTE_COLOR, col)
        .with_inserted_indices(bevy::mesh::Indices::U32(idx))
}

pub fn setup(mut c: Commands, mut me: ResMut<Assets<Mesh>>, mut ma: ResMut<Assets<StandardMaterial>>, mut im: ResMut<Assets<Image>>) {
    let mut names: Vec<&str> = RACERS.iter().map(|r| r.id).collect();
    names.push("karts");
    let p = Pack::load(&names);
    let shapes = p
        .iter()
        .filter(|(k, _)| !k.ends_with(".far"))
        .map(|(k, (m, pivot))| {
            let far = format!("{k}.far");
            let far = p.has(&far).then(|| me.add(p.get(&far).0.clone().packed()));
            (k.clone(), Shape { near: me.add(m.clone().packed()), far, pivot: *pivot, face: facing(m) })
        })
        .collect();
    let turned = std::array::from_fn(|i| me.add(mirrored(&p.get(&format!("digit.{i}")).0).packed()));
    c.insert_resource(KartArt {
        turned,
        sleeves: hover::load(&mut me, &mut ma, &mut im),
        shapes,
        bubble: ma.add(StandardMaterial {
            base_color: Color::srgba(0.5, 0.85, 1., 0.24),
            emissive: LinearRgba::rgb(0.03, 0.3, 0.5),
            perceptual_roughness: 0.03,
            reflectance: 1.,
            alpha_mode: AlphaMode::Blend,
            ..default()
        }),
        aura: ma.add(StandardMaterial { base_color: Color::srgba(1., 0.8, 0.2, 0.3), unlit: true, alpha_mode: AlphaMode::Add, ..default() }),
        glass: ma.add(StandardMaterial { base_color: Color::srgba(0.72, 0.95, 1., 0.03), perceptual_roughness: 0.02, reflectance: 1., alpha_mode: AlphaMode::Blend, ..default() }),
        pool: me.add(pool()),
        lamps: COLOURS.iter().map(|(_, h)| ma.add(StandardMaterial { base_color: rgb(*h), unlit: true, alpha_mode: AlphaMode::Add, depth_bias: 40., cull_mode: None, ..default() })).collect(),
        ball: me.add(Sphere::new(1.).mesh().uv(32, 18)),
    });
}

/// A springy number: where it is and how fast it is moving.
#[derive(Default, Clone, Copy)]
struct Spring {
    x: f32,
    v: f32,
}
impl Spring {
    fn step(&mut self, goal: f32, stiff: f32, damping: f32, dt: f32) {
        self.v += ((goal - self.x) * stiff - self.v * damping) * dt;
        self.x += self.v * dt;
    }
}

/// A dangling part on a spring: angle and speed, about X and Z.
#[derive(Default, Clone, Copy)]
struct Floppy {
    a: Vec2,
    v: Vec2,
}
impl Floppy {
    fn step(&mut self, push: Vec2, stiff: f32, dt: f32) {
        let f = push - self.a * stiff - self.v * stiff.sqrt() * 0.55;
        self.v += f * dt;
        self.a = (self.a + self.v * dt).clamp(Vec2::splat(-0.9), Vec2::splat(0.9));
    }
}

struct Piece {
    e: Entity,
    near: Handle<Mesh>,
    far: Option<Handle<Mesh>>,
}

#[derive(Component)]
pub struct KartVis {
    up: Vec3,
    pieces: Vec<Piece>,
    chassis: Entity,
    body: Entity,
    head: Entity,
    lids: Option<Entity>,
    /// Left and right, with where each rests.
    iris: [Option<(Entity, Vec3)>; 3],
    brows: Option<Entity>,
    jaw: Option<Entity>,
    /// Calm, happy and startled.
    mouths: [Option<Entity>; 3],
    gaze: Vec2,
    brow: f32,
    chat: f32,
    ears: [Option<Entity>; 2],
    tail: Option<Entity>,
    arms: [Entity; 2],
    hands: [Entity; 2],
    wheel: Entity,
    tires: [Entity; 4],
    coils: [Entity; 4],
    shield: Entity,
    aura: Entity,
    glider: Entity,
    topper: Option<Entity>,
    axles: [(f32, f32, f32); 4],
    /// How far the wing has opened, and how fast it is opening.
    open: Vec2,
    is_far: bool,
    is_ghost: bool,
    age: f32,
    /// Seconds since they finished.
    done: f32,
    blink: f32,
    roll: f32,
    bank: f32,
    pitch: f32,
    slide: f32,
    /// Squash and stretch: above 0 the kart is tall and thin, below it is flat and wide.
    bounce: Spring,
    /// Rocking from side to side after a knock, and longer nose to tail with speed.
    rock: Spring,
    long: Spring,
    torso: Entity,
    seat: Vec3,
    /// How far the driver leans to the side and forwards.
    lean: Vec2,
    /// Body height on its springs, and how fast it is moving.
    heave: Vec2,
    spin: f32,
    preview: f32,
    look: f32,
    last_v: Vec3,
    floppy: [Floppy; 3],
    grip: [Vec3; 2],
    /// How high the fist was last frame.
    fist: f32,
    /// How far out of the seat, and how frightened.
    hop: f32,
    fright: f32,
    /// How much each arm has grown, and its upper half stretched.
    grown: [Vec2; 2],
}

const HEAD: Vec3 = Vec3::new(0., 0.955, 0.14);
/// Where drivers bend, and their right shoulder.
const HIP: Vec3 = Vec3::new(0., 0.62, 0.2);
const SHOULDER: Vec3 = Vec3::new(0.2, 0.865, 0.13);
const WHEEL: Vec3 = Vec3::new(0., 0.75, -0.21);
const TILT: f32 = -0.663;

/// How long drivers enjoy landing a blow.
const PUMP: f32 = 1.35;

/// A fist pump `t` seconds in: how far the arm is raised, 0 to 1, and how much it has left the wheel.
/// It winds down, punches up, drops halfway, then punches again and holds.
fn pump(t: f32) -> (f32, f32) {
    let up = smooth(0.13, 0.23, t) - 0.7 * smooth(0.40, 0.53, t) + 0.7 * smooth(0.55, 0.65, t);
    (up, smooth(0., 0.1, t) * smooth(PUMP, PUMP - 0.2, t))
}

/// Put a kart's colours in its slot of the shared material.
pub fn paint(kit: &Kit, mats: &mut Assets<ModelMaterial>, k: &Kart) {
    let b = &k.build;
    let v = |h: u32| Vec4::from_array(hex(h));
    let livery = Livery { paint: v(b.paint()), trim: v(b.trim()), rims: b.colour(RIMS).map_or(Vec4::new(0.85, 0.87, 0.9, 1.), |c| v(c).with_w(0.)), style: Vec4::new(b.0[PATTERN] as f32, b.0[FINISH] as f32, 0., 0.) };
    for h in [&kit.kart, &kit.ghost].into_iter().chain(&kit.shades) {
        if let Some(mut m) = mats.get_mut(h) {
            m.extension.liveries[k.slot] = livery;
        }
    }
}

/// Build the kart model for `k` under `root`, and paint its livery.
pub fn dress(c: &mut Commands, art: &KartArt, kit: &Kit, mats: &mut Assets<ModelMaterial>, k: &Kart, root: Entity) {
    paint(kit, mats, k);
    let b = &k.build;
    let id = RACERS[k.racer].id;
    let mut pieces = vec![];
    let mut put = |c: &mut Commands, name: &str, parent: Entity, at: Transform, shadow: bool| {
        let s = art.shapes.get(name).unwrap_or_else(|| panic!("no kart part {name}"));
        let mut e = c.spawn((Mesh3d(s.near.clone()), MeshMaterial3d(kit.kart.clone()), MeshTag::new(k.slot as u32), at, ChildOf(parent)));
        if !shadow {
            e.insert(NotShadowCaster);
        }
        let e = e.id();
        pieces.push(Piece { e, near: s.near.clone(), far: s.far.clone() });
        e
    };
    let at = |p: Vec3| Transform::from_translation(p);
    let pivot = |n: &str| art.shapes[n].pivot;
    let chassis = c.spawn((Transform::IDENTITY, Visibility::Inherited, ChildOf(root))).id();
    let body = put(c, b.body().model, chassis, default(), true);
    if !b.wing().model.is_empty() {
        put(c, b.wing().model, body, default(), true);
    }
    let own = b.body().model.trim_start_matches("body.");
    // Race number: one digit fills its plate, two share it
    let n = b.0[NUMBER];
    let spot = art.shapes.get(&format!("spot.{own}"));
    if let Some(s) = spot.filter(|_| n > 0) {
        put(c, &format!("plate.{own}"), body, default(), false);
        let (turn, size) = s.face;
        let two = n > 9;
        let k = size * if two { 5.0 } else { 6.2 };
        for (d, x) in [(n / 10, 0.072), (n % 10, if two { -0.072 } else { 0. })] {
            if x <= 0. || two {
                let across = turn * Vec3::X * x * k;
                let e = put(c, &format!("digit.{d}"), body, Transform::from_translation(s.pivot + across).with_rotation(turn).with_scale(Vec3::splat(k)), false);
                c.entity(e).insert(Digit { plain: art.shapes[&format!("digit.{d}")].near.clone(), turned: art.turned[d as usize].clone(), at: s.pivot, across });
            }
        }
    }
    let top = TOPPERS[b.0[TOPPER] as usize].1;
    let topper = (!top.is_empty()).then(|| put(c, top, body, at(pivot(&format!("mast.{own}"))), false));
    if let Some(i) = b.swatch(GLOW) {
        c.spawn((Mesh3d(art.pool.clone()), MeshMaterial3d(art.lamps[i].clone()), Transform::from_xyz(0., 0.05, 0.).with_scale(Vec3::new(1.55, 1., 2.05)), NotShadowCaster, ChildOf(chassis)));
    }
    let torso = format!("{id}.torso");
    let trunk = put(c, &torso, body, at(pivot(&torso)), true);
    let wheel = put(c, "steering", body, at(WHEEL), false);
    let head = put(c, &format!("{id}.head"), body, at(HEAD), true);
    let mut face = |c: &mut Commands, part: &str| {
        let n = format!("{id}.{part}");
        art.shapes.get(&n).map(|s| s.pivot).map(|p| (put(c, &n, head, at(p), false), p))
    };
    let lids = face(c, "lids").map(|f| f.0);
    let iris = [face(c, "iris_l"), face(c, "iris_r"), face(c, "iris_m")];
    let brows = face(c, "brows").map(|f| f.0);
    let jaw = face(c, "jaw").map(|f| f.0);
    let mouths = ["calm", "happy", "ow"].map(|m| face(c, m).map(|f| f.0));
    if let Some(g) = art.shapes.get(&format!("{id}.glass")) {
        c.spawn((Mesh3d(g.near.clone()), MeshMaterial3d(art.glass.clone()), Transform::default(), NotShadowCaster, ChildOf(head)));
    }
    let ears = ["l", "r"].map(|s| {
        let n = format!("{id}.ear_{s}");
        art.shapes.contains_key(&n).then(|| put(c, &n, head, at(pivot(&n)), true))
    });
    let n = format!("{id}.tail");
    let tail = art.shapes.contains_key(&n).then(|| put(c, &n, body, at(pivot(&n)), true));
    let arms = [0, 1].map(|_| put(c, &format!("{id}.arm"), body, default(), false));
    let hands = ["hand_l", "hand"].map(|h| put(c, &format!("{id}.{h}"), body, default(), false));
    let axles = b.axles();
    let tires = axles.map(|(x, z, r)| put(c, b.wheels().model, chassis, Transform::from_xyz(x, r, z).with_scale(Vec3::splat(r)), true));
    let sleeve = &art.sleeves[b.0[TIRES] as usize];
    let coils = tires.map(|tire| c.spawn((
        Mesh3d(sleeve.mesh.clone()), MeshMaterial3d(sleeve.material.clone()),
        Transform::IDENTITY, Visibility::Hidden, NotShadowCaster, ChildOf(tire),
    )).id());
    let glider = put(c, GLIDERS[b.0[GLIDER] as usize].1, chassis, Transform::from_scale(Vec3::splat(0.01)), true);
    c.entity(glider).insert(Visibility::Hidden);
    let mut bubble = |m: &Handle<StandardMaterial>, s: f32| {
        c.spawn((
            Mesh3d(art.ball.clone()),
            MeshMaterial3d(m.clone()),
            Transform::from_xyz(0., 0.75, 0.05).with_scale(Vec3::splat(s)),
            Visibility::Hidden,
            NotShadowCaster,
            ChildOf(chassis),
        ))
        .id()
    };
    let (shield, aura) = (bubble(&art.bubble, 1.75), bubble(&art.aura, 1.6));
    c.entity(root).insert(KartVis {
        up: Vec3::Y,
        pieces,
        chassis,
        body,
        head,
        lids,
        iris,
        brows,
        jaw,
        mouths,
        gaze: Vec2::ZERO,
        brow: 0.,
        chat: 0.,
        ears,
        tail,
        arms,
        hands,
        wheel,
        tires,
        coils,
        shield,
        aura,
        glider,
        topper,
        axles,
        open: Vec2::ZERO,
        is_far: false,
        is_ghost: false,
        age: 0.,
        done: 0.,
        blink: 1. + k.slot as f32 * 0.37,
        roll: 0.,
        bank: 0.,
        pitch: 0.,
        slide: 0.,
        bounce: default(),
        rock: default(),
        long: default(),
        torso: trunk,
        seat: pivot(&torso),
        lean: Vec2::ZERO,
        heave: Vec2::ZERO,
        spin: 0.,
        preview: 0.,
        look: 0.,
        last_v: Vec3::ZERO,
        floppy: default(),
        grip: [WHEEL; 2],
        fist: 0.,
        hop: 0.,
        fright: 0.,
        grown: [Vec2::ONE; 2],
    });
}

/// Which trick this jump is.
fn trick_of(k: &Kart) -> usize {
    (k.progress * 0.1).max(0.) as usize % 5
}

type Parts<'a> = (&'a mut Transform, &'a mut Visibility, Option<&'a mut Mesh3d>, Option<&'a mut MeshMaterial3d<ModelMaterial>>);

#[allow(clippy::too_many_arguments)]
pub fn animate(
    mut c: Commands,
    time: Res<Time>,
    screen: Res<State<Screen>>,
    (set, sel, race): (Res<Settings>, Res<crate::ui::MenuSel>, Res<Race>),
    t: Res<Track>,
    art: Res<KartArt>,
    kit: Res<Kit>,
    mut mats: ResMut<Assets<StandardMaterial>>,
    cams: Query<&Transform, (With<Camera3d>, Without<KartVis>)>,
    mut q: Query<(&Kart, &mut KartVis, &mut Transform, Option<&crate::trial::Shade>)>,
    mut parts: Query<Parts, (Without<KartVis>, Without<Camera3d>)>,
) {
    let (dt, now) = (time.delta_secs().min(0.05), time.elapsed_secs());
    if dt <= 0. {
        return;
    }
    let eyes: Vec<Vec3> = cams.iter().map(|c| c.translation).collect();
    let everyone: Vec<Vec3> = q.iter().map(|k| k.0.pos).collect();
    let reach = [16., 24., 45., 45.][set.quality] * if eyes.len() > 1 { 0.6 } else { 1. };
    let mut any_aura = false;
    for (k, mut v, mut root, shade) in &mut q {
        let v = &mut *v;
        v.age += dt;
        let showing = |slot| *screen.get() == Screen::Menu && sel.shows(k.slot, slot);
        let hover = if *screen.get() == Screen::Menu {
            v.preview = damp(v.preview, if showing(TIRES) { 1. } else { 0. }, 9., dt);
            v.preview
        } else {
            k.hover
        };
        let up = if k.grounded { t.up(k.pos, k.s, k.lat) } else { Vec3::Y };
        v.up = v.up.lerp(up, 1. - (-(if k.grounded { 16. } else { 1.5 }) * dt).exp()).normalize_or(Vec3::Y);
        // Karts float once the water is over their axles
        let float = (k.wade - 0.4).max(0.);
        root.translation = k.pos + Vec3::Y * (float * 0.92 + float.min(0.3) * 0.2 * (v.age * 3.1).sin());
        root.translation += v.up * hover * (0.52 + 0.055 * (now * 5.4 + k.slot as f32).sin());
        root.rotation = Quat::from_rotation_arc(Vec3::Y, v.up) * Quat::from_rotation_y(k.yaw);
        any_aura |= k.over_t > 0.;

        // Swap detail levels, with a margin so parts do not flicker
        let away = eyes.iter().map(|e| k.pos.distance(*e)).fold(1e9, f32::min);
        let far = away > reach * if v.is_far { 0.92 } else { 1.08 };
        if far != v.is_far {
            v.is_far = far;
            for p in &v.pieces {
                if let (Some(f), Ok((.., Some(mut m), _))) = (&p.far, parts.get_mut(p.e)) {
                    m.0 = if far { f.clone() } else { p.near.clone() };
                }
            }
            for e in v.arms.iter().chain(&v.hands).chain([&v.wheel]) {
                if let Ok((_, mut vis, ..)) = parts.get_mut(*e) {
                    *vis = if far && set.quality < 2 { Visibility::Hidden } else { Visibility::Inherited };
                }
            }
        }
        let ghost = k.ghost_t > 0. && (k.ghost_t > 1.2 || (k.ghost_t * 7.).fract() > 0.45);
        if ghost != v.is_ghost {
            v.is_ghost = ghost;
            for p in &v.pieces {
                if let Ok((.., Some(mut m))) = parts.get_mut(p.e) {
                    m.0 = if let Some(s) = shade { c.entity(p.e).insert(NotShadowCaster); kit.shades[s.0].clone() } else if ghost { kit.ghost.clone() } else { kit.kart.clone() };
                }
            }
        }

        // Acceleration as felt by the driver
        let vel = heading(k.travel) * k.speed + Vec3::Y * k.vy + k.knock;
        let felt = Quat::from_rotation_y(-k.yaw) * ((vel - v.last_v) / dt).clamp_length_max(90.);
        v.last_v = vel;

        // Whole-kart motion
        let lean = if k.glide { 0. } else { -k.steer * (k.speed / 30.).clamp(0., 1.) * 0.06 };
        // Fliers bank into their turns, body, wheels and wing together
        v.bank = damp(v.bank, -k.banking(), 6., dt);
        // In a slide the body rolls outwards and the nose points further in the tighter it is held
        let tight = 0.5 + 0.5 * k.steer * k.drift_dir;
        v.roll = damp(v.roll, if k.drift_dir != 0. { -k.drift_dir * (0.08 + 0.09 * tight) } else { lean }, 9., dt);
        v.slide = damp(v.slide, -k.drift_dir * (0.14 + 0.3 * tight), 9., dt);
        let kick = if k.boost_t > 0. && k.grounded { 0.10 } else { 0. };
        let pitch = if k.glide { (k.vy * 0.016).clamp(-0.2, 0.2) + k.lift * 0.22 } else if !k.grounded { (k.vy * 0.022).clamp(-0.3, 0.3) } else { kick + (-felt.z * 0.0016).clamp(-0.05, 0.05) - 0.03 * k.input.brake * (k.speed > 3.) as i32 as f32 };
        v.pitch = damp(v.pitch, pitch, 8., dt);
        // Everything that happens to a kart goes through its springs, so it overshoots and settles
        if k.ev.land > 3. {
            v.bounce.v -= (k.ev.land * 0.32).min(4.4);
        }
        if k.ev.hop {
            v.bounce.v += 2.4;
        }
        if k.ev.launch || k.ev.trick {
            v.bounce.v += 3.4;
        }
        if k.ev.coin {
            v.bounce.v += 1.1;
        }
        if k.ev.boost {
            v.long.v += 3.2;
        }
        if k.ev.hit {
            v.bounce.v -= 3.6;
            v.long.v -= 2.;
        }
        if k.ev.bump > 2. {
            v.rock.v += k.ev.bump.min(16.) * 0.32 * (Quat::from_rotation_y(-k.yaw) * k.knock).x.signum();
            v.bounce.v += k.ev.bump.min(12.) * 0.08;
        }
        v.bounce.step(0., 210., 13., dt);
        v.rock.step(0., 170., 9., dt);
        v.long.step(if k.boosting() { 0.045 } else { 0. }, 150., 12., dt);
        let bounce = v.bounce.x.clamp(-0.26, 0.24);
        let mut rot = Quat::from_rotation_y(v.slide) * Quat::from_rotation_z(v.bank);
        if !k.grounded {
            rot *= Quat::from_rotation_x(v.pitch);
        }
        if k.spin_t > 0. {
            rot *= Quat::from_rotation_y(k.spin_t * 15.);
        }
        if k.trick_spin > 0. {
            let u = smooth(0., 1., 1. - k.trick_spin / 0.55) * TAU;
            // Five different tricks
            let end = (u * 0.5).sin();
            rot *= match trick_of(k) {
                0 => Quat::from_rotation_y(u) * Quat::from_rotation_z(0.35 * end),
                1 => Quat::from_rotation_x(u),
                2 => Quat::from_rotation_z(u),
                3 => Quat::from_rotation_x(-0.75 * end) * Quat::from_rotation_y(0.5 * (u * 2.).sin()),
                _ => Quat::from_rotation_z(0.9 * end) * Quat::from_rotation_y(-u),
            };
        }
        let hop = (k.hop * PI).sin().max(0.) * 0.3;
        if let Ok((mut b, ..)) = parts.get_mut(v.chassis) {
            b.rotation = rot;
            b.translation = Vec3::Y * (hop + if k.trick_spin > 0. { 0.4 * (k.trick_spin / 0.55 * PI).sin() } else { 0. });
            // Flattened karts spread out like a pancake, then pop back up
            let shape = if k.squash_t > 0. { Vec3::new(1.3, 0.22, 1.25) } else { Vec3::splat(if k.slow_t > 0. { 0.84 } else { 1. }) };
            let shape = shape * Vec3::new(1. - bounce * 0.45, 1. + bounce, 1. - bounce * 0.3 + v.long.x.clamp(-0.1, 0.16));
            b.scale = b.scale.lerp(shape, (dt * 26.).min(1.));
        }

        // The wing springs open, and folds away on landing
        let fly = k.glide || showing(GLIDER);
        v.open.y += ((fly as i32 as f32 - v.open.x) * 190. - v.open.y * 15.) * dt;
        v.open.x = (v.open.x + v.open.y * dt).clamp(0., 1.25);
        if let Ok((mut g, mut vis, ..)) = parts.get_mut(v.glider) {
            let o = v.open.x;
            put(&mut vis, if o > 0.03 { Visibility::Inherited } else { Visibility::Hidden });
            // Cloth trembles in the wind, and thrashes when tumbling
            let shiver = (now * 38. + k.slot as f32).sin() * if k.spin_t > 0. { 0.09 } else { 0.008 };
            g.scale = Vec3::new(o.max(0.02), (0.35 + 0.65 * o) * (1. + shiver), 0.5 + 0.5 * o);
            g.translation = Vec3::new(0., -0.9 * (1. - o.min(1.)), 0.5 * (1. - o.min(1.)));
        }

        // Sprung body over planted wheels
        let rough = if k.offroad && k.grounded { (k.speed / 22.).min(1.) } else { 0. };
        let bump = rough * ((now * 31. + k.s).sin() + (now * 47.).sin()) * 7. - if k.ev.land > 3. { k.ev.land * 11. } else { 0. };
        v.heave.y += (bump - v.heave.x * 420. - v.heave.y * 17.) * dt;
        v.heave.x = (v.heave.x + v.heave.y * dt).clamp(-0.09, 0.12);
        let jig = (now * 47. + k.slot as f32).sin() * 0.0035 * (0.5 + k.input.gas);
        let shake = if k.slow_t > 0. { (now * 60.).sin() * 0.018 } else { 0. };
        if let Ok((mut b, ..)) = parts.get_mut(v.body) {
            b.translation = Vec3::Y * (v.heave.x + jig + shake + kick * 0.55);
            b.rotation = Quat::from_rotation_z(v.roll + v.rock.x.clamp(-0.3, 0.3)) * if k.grounded { Quat::from_rotation_x(v.pitch) } else { Quat::IDENTITY };
        }
        // Slow the motor in the field so the tread reads as a pattern at speed.
        v.spin = (v.spin - mix(k.speed, 0.46, hover) * dt).rem_euclid(TAU * 90.);
        for (i, e) in v.tires.iter().enumerate() {
            if let Ok((mut w, ..)) = parts.get_mut(*e) {
                let (x, z, r) = v.axles[i];
                let steer = if i < 2 { -k.steer * 0.42 - v.slide * 0.8 } else { 0. };
                // Hubs face outwards, so the left pair is turned round and rolls backwards
                let flip = if x < 0. { PI } else { 0. };
                let roll = (v.spin / r).rem_euclid(TAU) * if x < 0. { -1. } else { 1. };
                w.rotation = Quat::from_rotation_y(steer + flip)
                    * Quat::from_rotation_z(hover * PI * 0.5)
                    * Quat::from_rotation_x(roll);
                let bob = rough * 0.035 * (now * (37. + i as f32 * 5.) + i as f32 * 2.).sin();
                // A boost lifts the nose, and a hard slide the wheels on the inside
                let inside = if k.drift_dir != 0. && x.signum() == k.drift_dir { 0.05 * tight * (k.slip.abs() / 0.4).min(1.) } else { 0. };
                let lift = if i < 2 && kick > 0. { v.pitch * 1.1 } else { 0. } + if i < 2 { inside } else { inside * 0.4 };
                w.translation = Vec3::new(x + x.signum() * 0.24 * hover, r + bob + lift - if k.grounded { 0. } else { 0.07 }, z);
            }
            if let Ok((_, mut vis, ..)) = parts.get_mut(v.coils[i]) {
                put(&mut vis, if hover > 0.18 && !far { Visibility::Inherited } else { Visibility::Hidden });
            }
        }
        for (e, on, r) in [(v.shield, k.shield_t, 1.75), (v.aura, k.over_t, 1.55)] {
            if let Ok((mut b, mut vis, ..)) = parts.get_mut(e) {
                // Not when a camera is all but inside it
                let on = (on > 1.5 || (on * 8.).fract() > 0.4 && on > 0.) && away > 4.2;
                put(&mut vis, if on { Visibility::Inherited } else { Visibility::Hidden });
                if on {
                    b.scale = Vec3::splat(r + 0.05 * (now * 6.).sin());
                }
            }
        }
        // The rest is too small to see from afar
        if v.is_far && away > reach * 2.2 {
            continue;
        }

        // --- Driver ---
        let menu = *screen.get() == Screen::Menu;
        let won = k.finish.is_some() && k.rank <= 3;
        // On the grid: greet the crowd, then crouch over the wheel as the lights count down
        let grid = !menu && race.clock < 0. && k.finish.is_none();
        let greet = grid && race.clock < READY + 0.6 && (race.clock * 0.45 + k.slot as f32 * 0.37).rem_euclid(1.) < 0.45;
        let ready = if grid { smooth(-3., -0.6, race.clock) } else { 0. };
        let gloat = k.gloat_t > 0. && k.gloat_t < PUMP && k.spin_t <= 0. && k.trick_spin <= 0. && k.finish.is_none();
        let (fist, off) = if gloat { pump(k.gloat_t) } else { (0., 0.) };
        let fist_up = fist * off;
        // Each punch lifts the kart on its springs
        if fist_up > 0.6 && v.fist <= 0.6 {
            v.bounce.v += 1.8;
        }
        v.fist = fist_up;
        let lost = k.finish.is_some() && !won;
        let man = &MANNERS[k.racer];
        v.done = if k.finish.is_some() { v.done + dt } else { 0. };
        // Everyone celebrates, sulks and says hello in their own way
        let hello = menu && (0.3..2.7).contains(&v.age);
        let act = if won {
            Some(party(man, v.done))
        } else if hello {
            Some(party(man, v.age - 0.3))
        } else if lost {
            Some(sulk(man, v.done))
        } else {
            None
        };
        // Glance at whoever is alongside
        let mut glance = 0.;
        for p in &everyone {
            let d = Quat::from_rotation_y(-k.yaw) * (*p - k.pos);
            if d.length_squared() > 1. && d.length_squared() < 22. && d.x.abs() > 0.9 {
                glance = -d.x.signum() * 0.75;
            }
        }
        let look = if k.input.look_back && !menu {
            2.3
        } else if menu {
            0.35 * (now * 0.7).sin() * smooth(1.2, 2.2, v.age)
        } else {
            -k.steer * 0.45 - v.slide * 0.9 + glance * (1. - k.steer.abs()) * ((now * 0.8 + k.slot as f32).sin() > 1. - man.nosy) as i32 as f32
        };
        let look = if greet { 0.7 * (k.lat.signum()) + 0.2 * (now * 1.3).sin() } else { look };
        let look = act.map_or(look, |a| a.head.x);
        // Cog's head comes round with a snap
        v.look = damp(v.look, look, if act.is_some() { 14. } else { 8. }, dt);
        // The whole driver leans: into bends, back under power, forwards for speed and braking
        let sway = if let Some(a) = act { a.lean.x } else if menu { 0.03 * (now * 1.1).sin() } else { 0. };
        let side = (-k.steer * 0.13 - k.drift_dir * 0.13 * tight) * man.lean + sway - v.rock.x * 0.8 + 0.2 * fist_up;
        let fore = (felt.z * 0.005).clamp(-0.16, 0.2) - if k.boosting() { -0.1 } else { 0. } - 0.2 * ready - if k.input.brake > 0.5 && k.speed > 5. { 0.12 } else { 0. } + act.map_or(0., |a| a.lean.y) - if k.glide { k.lift * -0.14 } else { 0. };
        v.lean = v.lean.lerp(Vec2::new(side, fore), 1. - (-9. * dt).exp());
        let twist = if k.input.look_back && !menu { 0.55 } else { v.look * 0.12 };
        let bend = Quat::from_rotation_z(v.lean.x) * Quat::from_rotation_x(v.lean.y) * Quat::from_rotation_y(twist);
        v.hop = damp(v.hop, act.map_or(0., |a| a.hop), 25., dt);
        let hop = v.hop;
        let follow = |p: Vec3| HIP + bend * (p - HIP) + Vec3::Y * (0.06 * fist_up + hop);
        if let Ok((mut tr, ..)) = parts.get_mut(v.torso) {
            // It turns about the hip, wherever its own origin is
            tr.rotation = bend;
            tr.translation = follow(v.seat);
        }
        let nod = v.pitch * -0.7 + (felt.z * 0.004).clamp(-0.18, 0.18) + act.map_or(0.22 * fist_up, |a| a.head.y) - if ready > 0. { 0.04 * ready * (now * 23.).sin() } else { 0. };
        let dizzy = if k.spin_t > 0. { 0.35 } else { 0. };
        if let Ok((mut h, ..)) = parts.get_mut(v.head) {
            let whirl = if k.spin_t > 0. && man.daze == Daze::Whirl { now * 15. } else { 0. };
            let r = Quat::from_rotation_y(v.look + whirl)
                * Quat::from_rotation_z(k.steer * -0.14 + 0.12 * fist_up + act.map_or(0., |a| a.head.z) + dizzy * (now * 14.).sin())
                * Quat::from_rotation_x(nod + dizzy * (now * 11.).cos());
            h.rotation = h.rotation.slerp(r, (dt * if whirl != 0. { 40. } else { 12. }).min(1.));
            // A little breathing room in the neck
            h.translation = follow(HEAD) + Vec3::Y * (0.008 * (now * 2.6 + k.slot as f32).sin() - v.heave.x * 0.6 + bounce * 0.18);
        }
        v.blink -= dt;
        if v.blink < -0.13 {
            v.blink = 1.4 + 3.1 * hash2(k.slot as i32, (now * 60.) as i32);
        }
        let shut = v.blink < 0. || k.ev.hit || (k.spin_t > 0. && k.spin_t < 0.9 && man.daze != Daze::Eyes) || (lost && man.sulk == Sulk::Stall && v.done > 2.3);
        if let Some(Ok((_, mut vis, ..))) = v.lids.map(|e| parts.get_mut(e)) {
            put(&mut vis, if shut { Visibility::Inherited } else { Visibility::Hidden });
        }

        // --- Face ---
        let alarmed = k.spin_t > 0. || k.respawn_t > 0. || k.slow_t > 1.8 || (!k.grounded && !k.glide && k.vy < -11.);
        let glad = won || hello || greet || gloat || k.boosting() || k.glide || k.trick_spin > 0. || k.throw_t < 0.7 || k.chain > 1;
        let mood = if alarmed { 2 } else if glad && !lost { 1 } else { 0 };
        // Eyes lead the head: into the bend, at whoever is alongside, or about the room
        let look = if menu {
            Vec2::new((now * 0.6 + (now * 0.23).sin() * 3.).sin() * 0.8, (now * 0.37).sin() * 0.4)
        } else if lost {
            Vec2::new(0., -0.9)
        } else if k.spin_t > 0. {
            Vec2::new((now * 17.).cos(), (now * 17.).sin())
        } else {
            Vec2::new((k.steer * 0.9 - glance * 1.2).clamp(-1., 1.), if k.grounded { -0.1 } else { -0.6 })
        };
        v.gaze = v.gaze.lerp(look, 1. - (-16. * dt).exp());
        for (i, (e, rest)) in v.iris.into_iter().enumerate().filter_map(|(i, e)| e.map(|e| (i, e))) {
            if let Ok((mut tr, ..)) = parts.get_mut(e) {
                let mut gaze = v.gaze;
                if man.daze == Daze::Eyes && (k.spin_t > 0. || i == 2) {
                    // Each at its own pace. The spare one is never quite on the job.
                    let p = now * if k.spin_t > 0. { [15., -21., 9.][i] } else { 0.9 } + i as f32 * 2.;
                    gaze = Vec2::from_angle(p) * if k.spin_t > 0. { 1. } else { 0.7 };
                }
                tr.translation = rest;
                tr.rotation = Quat::from_rotation_y(-gaze.x * 0.19) * Quat::from_rotation_x(gaze.y * 0.15);
            }
        }
        let brow = match mood {
            2 => 1.,
            _ if k.boosting() || k.drift_dir != 0. => -0.7,
            _ if lost => 0.5,
            1 => 0.45,
            _ => 0.12 * (now * 0.9 + k.slot as f32).sin(),
        };
        v.brow = damp(v.brow, brow, 14., dt);
        if let Some(Ok((mut tr, ..))) = v.brows.map(|e| parts.get_mut(e)) {
            tr.translation = Vec3::new(0., v.brow * 0.02, -0.003 * v.brow.abs());
        }
        for (i, e) in v.mouths.iter().enumerate() {
            if let Some(Ok((_, mut vis, ..))) = e.map(|e| parts.get_mut(e)) {
                put(&mut vis, if i == mood { Visibility::Inherited } else { Visibility::Hidden });
            }
        }
        let open = [0.03, 0.30 + 0.12 * (now * 13.).sin(), 0.46][mood];
        v.chat = damp(v.chat, open, 18., dt);
        if let Some(Ok((mut tr, ..))) = v.jaw.map(|e| parts.get_mut(e)) {
            tr.rotation = Quat::from_rotation_x(-v.chat);
        }

        v.fright = damp(v.fright, if alarmed { 1. } else { 0. }, if alarmed { 24. } else { 5. }, dt);
        // Ears and tail trail behind the motion
        let push = Vec2::new(felt.z * 0.9 + felt.y * 0.5 - k.speed * 0.55, -felt.x * 0.7) * 0.5;
        v.floppy[0].step(push, 130., dt);
        v.floppy[1].step(push * 0.8 + Vec2::new(0., (now * 3.1 + k.slot as f32).sin() * 9.), 60., dt);
        v.floppy[2].step(push * 0.7 + Vec2::new((now * 5.3 + k.slot as f32).sin(), (now * 4.1).sin()) * 3., 90., dt);
        if let Some(Ok((mut e, ..))) = v.topper.map(|e| parts.get_mut(e)) {
            let f = v.floppy[2].a;
            e.rotation = Quat::from_euler(EulerRot::XYZ, (-f.x * 0.8).clamp(-0.7, 0.7), 0., f.y * 0.8);
        }
        for (i, e) in v.ears.iter().enumerate() {
            if let Some(Ok((mut e, ..))) = e.map(|e| parts.get_mut(e)) {
                let f = v.floppy[0].a;
                let perk = if menu { 0.1 * (now * 1.7 + i as f32 * 2.).sin().max(0.) } else { 0. };
                let s = if i == 0 { 1. } else { -1. };
                // Pinned back in a fright and drooping in defeat, or standing right out
                let (back, wide) = match man.daze {
                    Daze::Flare => (0., v.fright * (0.42 + 0.16 * (now * 34.).sin())),
                    _ => (v.fright * 0.75, v.fright * 0.2),
                };
                let droop = if lost { 0.45 } else { 0. };
                e.rotation = Quat::from_euler(EulerRot::XYZ, -f.x + perk + back + droop, 0., f.y + s * (0.05 + wide + droop * 0.5));
            }
        }
        if let Some(Ok((mut e, ..))) = v.tail.map(|e| parts.get_mut(e)) {
            let f = v.floppy[1].a;
            e.rotation = Quat::from_euler(EulerRot::YXZ, f.y * 1.2 - k.steer * 0.25, f.x * 0.45, 0.);
        }

        // --- Hands ---
        let turn = Quat::from_rotation_x(TILT) * Quat::from_rotation_z(-k.steer * 1.15 - v.slide * -1.2);
        if let Ok((mut w, ..)) = parts.get_mut(v.wheel) {
            w.rotation = turn;
        }
        for i in 0..2 {
            let s = if i == 0 { -1f32 } else { 1. };
            let shoulder = follow(SHOULDER * Vec3::new(s, 1., 1.));
            let mut hand = WHEEL + turn * Vec3::new(0.158 * s, 0., 0.02);
            let mut elbow = Vec3::new(s * 0.8, -1., 0.2);
            let wave = |r: f32, k: f32| Vec3::new(s * (0.36 + 0.07 * (now * r + k).sin()), 1.20 + 0.05 * (now * r * 0.5).cos(), -0.05);
            // Arms grow for a gesture that has to read from the chase camera
            let (mut big, mut reach) = (1., 1.);
            if let Some(a) = act {
                (hand, elbow) = (a.hand[i], a.elbow[i]);
                if !lost {
                    (big, reach) = (1.18, 1.3);
                }
            } else if k.spin_t > 0. {
                hand = Vec3::new(s * 0.45, 1.05 + 0.14 * (now * 23. + s).sin(), -0.1 + 0.12 * (now * 19. + s).cos());
            } else if k.trick_spin > 0. {
                match trick_of(k) {
                    // Arms wide, one hand up, or both thrown back
                    0 | 4 => hand = Vec3::new(s * 0.44, 1.02, 0.06),
                    2 if i == 0 => {}
                    3 => hand = Vec3::new(s * 0.32, 1.14, 0.36),
                    _ => hand = Vec3::new(s * 0.34, 1.27, 0.0),
                }
                elbow = Vec3::new(s, 0., 0.);
            } else if i == 1 && k.throw_t < 0.45 {
                // Wind up, then fling: over the bonnet, or over the shoulder
                let u = k.throw_t / 0.45;
                let (from, to) = (Vec3::new(0.34, 1.12, 0.25), Vec3::new(0.24, 1.0, -0.32));
                let (from, to) = if k.input.look_back || k.input.aim < 0 { (to, from) } else { (from, to) };
                hand = from.lerp(to, smooth(0.25, 0.6, u));
                elbow = Vec3::new(1., 0.3, 0.4);
            } else if i == 1 && gloat {
                // Well out to the side, so it shows past the widest head from behind
                hand = hand.lerp(Vec3::new(0.44, 0.76, 0.2).lerp(Vec3::new(0.68, 1.70, 0.02), fist), off);
                elbow = Vec3::new(1., -0.5, 0.5);
                big = 1. + 0.7 * off;
                reach = 1. + 0.55 * fist_up;
            } else if i == 0 && greet {
                hand = wave(12., 0.);
                elbow = Vec3::new(-1., -0.3, 0.2);
            } else if i == 0 && k.input.look_back && !menu {
                // An arm over the seat
                hand = Vec3::new(-0.3, 0.9, 0.42);
                elbow = Vec3::new(-1., 0.2, 0.);
            }
            v.grip[i] = v.grip[i].lerp(hand, 1. - (-if big > 1. { 45. } else { 22. } * dt).exp());
            v.grown[i] = v.grown[i].lerp(Vec2::new(big, reach), 1. - (-40. * dt).exp());
            let (big, reach) = v.grown[i].into();
            let (a, b) = (0.21 * big * reach, 0.232 * big);
            let to = v.grip[i] - shoulder;
            let d = to.length().clamp(0.06, a + b - 0.002);
            let dir = to.normalize_or(Vec3::NEG_Z);
            let x = (a * a - b * b + d * d) / (2. * d);
            let side = (elbow - dir * elbow.dot(dir)).normalize_or(Vec3::NEG_Y);
            let joint = shoulder + dir * x + side * (a * a - x * x).max(0.).sqrt();
            let end = shoulder + dir * d;
            if let Ok((mut u, ..)) = parts.get_mut(v.arms[i]) {
                *u = Transform::from_translation(shoulder).looking_at(joint, Vec3::Y).with_scale(Vec3::new(big, big, big * reach));
            }
            if let Ok((mut f, ..)) = parts.get_mut(v.hands[i]) {
                *f = Transform::from_translation(joint).looking_at(end, Vec3::Y).with_scale(Vec3::splat(big));
            }
        }
    }
    if any_aura && let Some(mut m) = mats.get_mut(&art.aura) {
        m.base_color = Color::hsla((now * 400.) % 360., 1., 0.55, 0.10);
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn a_fist_pump_leaves_the_wheel_punches_twice_and_returns() {
        assert_eq!(pump(0.).1, 0.);
        assert_eq!(pump(PUMP).1, 0.);
        let ups: Vec<f32> = (0..=135).map(|i| pump(i as f32 * 0.01)).map(|(up, off)| up * off).collect();
        let punches = ups.windows(2).filter(|w| w[0] <= 0.6 && w[1] > 0.6).count();
        assert_eq!(punches, 2);
    }
}
