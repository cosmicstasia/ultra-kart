//! Custom shaders and generated textures.
use crate::util::*;
use bevy::{
    asset::{RenderAssetUsages, embedded_asset},
    image::{ImageAddressMode, ImageFilterMode, ImageSampler, ImageSamplerDescriptor},
    pbr::{ExtendedMaterial, MaterialExtension},
    prelude::*,
    render::render_resource::*,
    shader::ShaderRef,
};

#[derive(Asset, TypePath, AsBindGroup, Clone)]
pub struct SkyMaterial {
    #[uniform(0)]
    pub sky: Sky,
}
#[derive(ShaderType, Clone, Copy)]
pub struct Sky {
    pub top: Vec4,
    pub horizon: Vec4,
    pub ground: Vec4,
    pub sun: Vec4,
    pub sun_color: Vec4,
    pub cloud: Vec4,
    pub extra: Vec4,
}
impl Material for SkyMaterial {
    fn fragment_shader() -> ShaderRef {
        "embedded://ultra_kart/shaders/sky.wesl".into()
    }
    fn enable_prepass() -> bool {
        false
    }
    fn enable_shadows() -> bool {
        false
    }
}

/// Land and roads: four surfaces blended by vertex colour.
#[derive(Asset, TypePath, AsBindGroup, Clone)]
pub struct Ground {
    #[texture(100, dimension = "2d_array")]
    #[sampler(101)]
    pub colours: Handle<Image>,
    #[texture(102, dimension = "2d_array")]
    #[sampler(103)]
    pub bumps: Handle<Image>,
    #[texture(104)]
    #[sampler(105)]
    pub area: Handle<Image>,
    #[uniform(106)]
    pub look: GroundLook,
}
#[derive(ShaderType, Clone, Copy, Default)]
pub struct GroundLook {
    /// Colour, and which surface.
    pub tint: [Vec4; 4],
    /// Colour it varies towards, and metres per repeat.
    pub tint2: [Vec4; 4],
    /// Light from each surface, and how dark its joints are.
    pub glow: Vec4,
    pub joint: Vec4,
    /// Paint: side lines, and dashes.
    pub line: Vec4,
    pub dash: Vec4,
    /// Sea level, whether there is water, whether this is road, how much blows onto it.
    pub tide: Vec4,
    /// Corner and 1 / size of the area map.
    pub area: Vec4,
    /// Bands in the rock, brightness of lit lanes, share of roughness, metal.
    pub extra: Vec4,
}
impl MaterialExtension for Ground {
    fn fragment_shader() -> ShaderRef {
        "embedded://ultra_kart/shaders/ground.wesl".into()
    }
    fn enable_prepass() -> bool {
        false
    }
}
pub type GroundMaterial = ExtendedMaterial<StandardMaterial, Ground>;

#[derive(Asset, TypePath, AsBindGroup, Clone)]
pub struct Sea {
    #[texture(100)]
    #[sampler(101)]
    pub normals: Handle<Image>,
    #[texture(102)]
    #[sampler(103)]
    pub area: Handle<Image>,
    #[uniform(104)]
    pub look: SeaLook,
}
#[derive(ShaderType, Clone, Copy)]
pub struct SeaLook {
    /// Colour, and what kind of liquid it is.
    pub deep: Vec4,
    pub reef: Vec4,
    pub area: Vec4,
}
impl MaterialExtension for Sea {
    fn fragment_shader() -> ShaderRef {
        "embedded://ultra_kart/shaders/sea.wesl".into()
    }
    fn enable_prepass() -> bool {
        false
    }
    fn enable_shadows() -> bool {
        false
    }
}
pub type SeaMaterial = ExtendedMaterial<StandardMaterial, Sea>;

/// Surfaces packed by `art/textures.py`, with a number for each.
macro_rules! surfaces {
    ($($id:ident $n:literal),* $(,)?) => {
        static SURFACES: &[[&[u8]; 2]] = &[$([include_bytes!(concat!("../assets/textures/", $n, "_c.jpg")), include_bytes!(concat!("../assets/textures/", $n, "_n.jpg"))]),*];
        #[allow(non_camel_case_types, clippy::upper_case_acronyms)]
        enum Number { $($id),* }
        $(pub const $id: usize = Number::$id as usize;)*
    };
}
surfaces!(
    SAND "sand", GRASS "grass", ROCK "rock", ASPHALT "asphalt", PLANKS "planks", STONE "stone", SNOW "snow", DIRT "dirt",
    METAL "metal", LAVA "lava", TILES "tiles", MOSS "moss", LEAVES "leaves", BRICK "brick", SLATE "slate", CONCRETE "concrete",
    CIRCUIT "circuit", WAFER "wafer", PAVING "paving",
);

/// Stack the colour (0) or bump (1) pictures of some surfaces into one texture array.
pub fn stack(which: usize, layers: &[usize]) -> Image {
    let layers = par(layers.len(), |i| {
        let img = Image::from_buffer(
            SURFACES[layers[i]][which],
            bevy::image::ImageType::Extension("jpg"),
            bevy::image::CompressedImageFormats::NONE,
            false,
            ImageSampler::Default,
            RenderAssetUsages::all(),
        )
        .expect("bad surface picture");
        let (w, h) = (img.width() as usize, img.height() as usize);
        let mut level = img.data.expect("empty surface picture");
        let (mut n, mut out) = (w, level.clone());
        assert!(w == h && level.len() == w * h * 4, "surfaces are square, with four channels");
        while n > 1 {
            let half = n / 2;
            level = (0..half * half * 4)
                .map(|i| {
                    let (x, y, k) = (i / 4 % half * 2, i / 4 / half * 2, i % 4);
                    let g = |a: usize, b: usize| level[((y + b) * n + x + a) * 4 + k] as u32;
                    ((g(0, 0) + g(1, 0) + g(0, 1) + g(1, 1) + 2) / 4) as u8
                })
                .collect();
            n = half;
            out.extend(&level);
        }
        (w, out)
    });
    let w = layers[0].0;
    let mut img = Image::new_uninit(
        Extent3d { width: w as u32, height: w as u32, depth_or_array_layers: layers.len() as u32 },
        TextureDimension::D2,
        TextureFormat::Rgba8Unorm,
        RenderAssetUsages::RENDER_WORLD,
    );
    img.texture_descriptor.mip_level_count = w.ilog2() + 1;
    img.data = Some(layers.into_iter().flat_map(|l| l.1).collect());
    img.sampler = tiling();
    img.texture_view_descriptor = Some(TextureViewDescriptor { dimension: Some(TextureViewDimension::D2Array), ..default() });
    img
}

/// Two numbers per texel over an area of the map, smoothly interpolated.
pub fn area_map(n: usize, v: &[[f32; 2]]) -> Image {
    let mut img = Image::new_uninit(
        Extent3d { width: n as u32, height: n as u32, depth_or_array_layers: 1 },
        TextureDimension::D2,
        TextureFormat::Rg16Float,
        RenderAssetUsages::RENDER_WORLD,
    );
    img.data = Some(v.iter().flatten().flat_map(|x| signed_f16(*x).to_le_bytes()).collect());
    img.sampler = ImageSampler::linear();
    img
}
fn signed_f16(v: f32) -> u16 {
    f16_bits(v.abs()) | if v < 0. { 0x8000 } else { 0 }
}

/// Colours and pattern of one kart. Meshes pick theirs with a `MeshTag`.
#[derive(ShaderType, Clone, Copy, Default)]
pub struct Livery {
    pub paint: Vec4,
    pub trim: Vec4,
    /// Wheel colour, and 1 if they are bare chrome instead.
    pub rims: Vec4,
    /// Pattern and finish.
    pub style: Vec4,
}
#[derive(Asset, TypePath, AsBindGroup, Clone, Default)]
pub struct Model {
    #[uniform(100)]
    pub liveries: [Livery; 9],
}
impl MaterialExtension for Model {
    fn vertex_shader() -> ShaderRef {
        "embedded://ultra_kart/shaders/sway.wesl".into()
    }
    fn fragment_shader() -> ShaderRef {
        "embedded://ultra_kart/shaders/model.wesl".into()
    }
    fn enable_prepass() -> bool {
        false
    }
}
pub type ModelMaterial = ExtendedMaterial<StandardMaterial, Model>;

/// Glassy ice, which ray traced frames reflect in.
#[derive(Asset, TypePath, AsBindGroup, Clone, Default)]
pub struct Ice {}
impl MaterialExtension for Ice {
    fn fragment_shader() -> ShaderRef {
        "embedded://ultra_kart/shaders/ice.wesl".into()
    }
    fn enable_prepass() -> bool {
        false
    }
}
pub type IceMaterial = ExtendedMaterial<StandardMaterial, Ice>;

/// The few materials that dress every model in the game, so they all batch together.
#[derive(Resource)]
pub struct Kit {
    pub solid: Handle<ModelMaterial>,
    /// Karts and hazards, which dissolve close to the camera.
    pub kart: Handle<ModelMaterial>,
    /// Two-sided, for leaves and grass.
    pub leafy: Handle<ModelMaterial>,
    /// Two-sided, and dissolves close to the camera.
    pub gust: Handle<ModelMaterial>,
    /// See-through, for phantoms.
    pub ghost: Handle<ModelMaterial>,
    /// The same for each ghost in a time trial, which fade by how near they are.
    pub shades: [Handle<ModelMaterial>; crate::trial::SHADES],
}
pub fn setup(mut c: Commands, mut m: ResMut<Assets<ModelMaterial>>) {
    let base = StandardMaterial { reflectance: 0.45, ..default() };
    c.insert_resource(Kit {
        solid: m.add(ModelMaterial { base: base.clone(), extension: default() }),
        kart: m.add(ModelMaterial { base: StandardMaterial { alpha_mode: AlphaMode::Mask(0.5), ..base.clone() }, extension: default() }),
        leafy: m.add(ModelMaterial { base: StandardMaterial { double_sided: true, cull_mode: None, reflectance: 0.25, ..default() }, extension: default() }),
        gust: m.add(ModelMaterial { base: StandardMaterial { double_sided: true, cull_mode: None, reflectance: 0.25, alpha_mode: AlphaMode::Mask(0.5), ..default() }, extension: default() }),
        shades: std::array::from_fn(|_| m.add(ModelMaterial { base: StandardMaterial { base_color: Color::srgba(0.7, 0.9, 1., 0.4), alpha_mode: AlphaMode::Blend, ..base.clone() }, extension: default() })),
        ghost: m.add(ModelMaterial { base: StandardMaterial { base_color: Color::srgba(0.7, 0.9, 1., 0.38), alpha_mode: AlphaMode::Blend, ..base }, extension: default() }),
    });
}

pub fn plugin(app: &mut App) {
    embedded_asset!(app, "shaders/sky.wesl");
    embedded_asset!(app, "shaders/ground.wesl");
    embedded_asset!(app, "shaders/sea.wesl");
    embedded_asset!(app, "shaders/sway.wesl");
    embedded_asset!(app, "shaders/model.wesl");
    embedded_asset!(app, "shaders/ice.wesl");
    embedded_asset!(app, "shaders/blast.wesl");
    app.add_plugins((
        MaterialPlugin::<SkyMaterial>::default(),
        MaterialPlugin::<ModelMaterial>::default(),
        MaterialPlugin::<GroundMaterial>::default(),
        MaterialPlugin::<SeaMaterial>::default(),
        MaterialPlugin::<IceMaterial>::default(),
        MaterialPlugin::<crate::blast::Glow>::default(),
    ));
}

/// Build a tiling RGBA8 texture with a full mip chain.
pub fn texture(w: usize, h: usize, srgb: bool, f: impl Fn(usize, usize) -> [f32; 4] + Sync) -> Image {
    let mut level: Vec<[f32; 4]> = par(w * h, |i| f(i % w, i / w));
    let (mut lw, mut lh, mut data, mut mips) = (w, h, Vec::new(), 0);
    loop {
        for p in &level {
            data.extend(p.map(|v| (v.clamp(0., 1.) * 255. + 0.5) as u8));
        }
        mips += 1;
        if lw == 1 && lh == 1 {
            break;
        }
        let (nw, nh) = ((lw / 2).max(1), (lh / 2).max(1));
        level = (0..nw * nh)
            .map(|i| {
                let (x, y) = (i % nw * 2, i / nw * 2);
                let g = |a: usize, b: usize| level[(y + b).min(lh - 1) * lw + (x + a).min(lw - 1)];
                let (a, b, c, d) = (g(0, 0), g(1, 0), g(0, 1), g(1, 1));
                std::array::from_fn(|k| (a[k] + b[k] + c[k] + d[k]) / 4.)
            })
            .collect();
        (lw, lh) = (nw, nh);
    }
    let mut img = Image::new_uninit(
        Extent3d { width: w as u32, height: h as u32, depth_or_array_layers: 1 },
        TextureDimension::D2,
        if srgb { TextureFormat::Rgba8UnormSrgb } else { TextureFormat::Rgba8Unorm },
        RenderAssetUsages::RENDER_WORLD,
    );
    img.texture_descriptor.mip_level_count = mips;
    img.data = Some(data);
    img.sampler = tiling();
    img
}
fn tiling() -> ImageSampler {
    ImageSampler::Descriptor(ImageSamplerDescriptor {
        address_mode_u: ImageAddressMode::Repeat,
        address_mode_v: ImageAddressMode::Repeat,
        mag_filter: ImageFilterMode::Linear,
        min_filter: ImageFilterMode::Linear,
        mipmap_filter: ImageFilterMode::Linear,
        anisotropy_clamp: 16,
        ..default()
    })
}

/// Tangent-space normal map from a tiling height function.
pub fn normal_map(n: usize, strength: f32, h: impl Fn(f32, f32) -> f32 + Sync) -> Image {
    let hs: Vec<f32> = par(n * n, |i| h((i % n) as f32 / n as f32, (i / n) as f32 / n as f32));
    texture(n, n, false, |x, y| {
        let g = |x: usize, y: usize| hs[(y % n) * n + x % n];
        let dx = (g(x + 1, y) - g(x + n - 1, y)) * strength;
        let dy = (g(x, y + 1) - g(x, y + n - 1)) * strength;
        let v = Vec3::new(-dx, -dy, 1.).normalize() * 0.5 + 0.5;
        [v.x, v.y, v.z, 1.]
    })
}

pub fn grain(k: f32, oct: u32) -> impl Fn(f32, f32) -> f32 + Sync {
    move |u, v| fbm(u * k, v * k, oct, k as i32)
}

/// Soft round sprite for particles.
pub fn dot_image() -> Image {
    texture(64, 64, true, |x, y| {
        let d = Vec2::new(x as f32 - 31.5, y as f32 - 31.5).length() / 32.;
        [1., 1., 1., smooth(1., 0., d).powf(1.4)]
    })
}

fn f16_bits(v: f32) -> u16 {
    let v = v.clamp(0., 60000.);
    if v < 6.2e-5 {
        return 0;
    }
    let b = v.to_bits();
    ((((b >> 23) as i32 - 127 + 15) as u16) << 10) | ((b >> 13) & 0x3FF) as u16
}

fn face_dir(face: usize, x: usize, y: usize, n: usize) -> Vec3 {
    let a = (x as f32 + 0.5) / n as f32 * 2. - 1.;
    let b = 1. - (y as f32 + 0.5) / n as f32 * 2.;
    let d = match face {
        0 => Vec3::new(1., b, -a),
        1 => Vec3::new(-1., b, a),
        2 => Vec3::new(a, 1., -b),
        3 => Vec3::new(a, -1., b),
        4 => Vec3::new(a, b, 1.),
        _ => Vec3::new(-a, b, -1.),
    }
    .normalize();
    // Cubemaps are left-handed
    Vec3::new(d.x, d.y, -d.z)
}

fn sky_colour(s: &Sky, d: Vec3) -> Vec3 {
    let up = d.y.max(0.);
    let mut c = s.horizon.xyz().lerp(s.top.xyz(), smooth(0., 0.75, up).powf(0.62));
    let cl = fbm(d.x / (up + 0.2) * 1.4 + 9., d.z / (up + 0.2) * 1.4 + 9., 4, 0);
    let cov = 1. - s.cloud.w;
    c = c.lerp(s.cloud.xyz() * 0.8, smooth(cov, cov + 0.2, cl) * smooth(0., 0.2, up) * 0.9);
    c = c.lerp(s.ground.xyz(), smooth(0.02, -0.1, d.y));
    let sd = d.dot(s.sun.xyz()).max(0.);
    c + s.sun_color.xyz() * (sd.powf(60.) * 1.5 + sd.powf(6.) * 0.12)
}

fn cubemap(n: usize, mips: usize, f: impl Fn(usize, Vec3) -> Vec3 + Sync) -> Image {
    let mut data = Vec::new();
    for face in 0..6 {
        for m in 0..mips {
            let k = n >> m;
            for c in par(k * k, |i| f(m, face_dir(face, i % k, i / k, k))) {
                for v in [c.x, c.y, c.z, 1.] {
                    data.extend(f16_bits(v).to_le_bytes());
                }
            }
        }
    }
    let mut img = Image::new_uninit(
        Extent3d { width: n as u32, height: n as u32, depth_or_array_layers: 6 },
        TextureDimension::D2,
        TextureFormat::Rgba16Float,
        RenderAssetUsages::RENDER_WORLD,
    );
    img.texture_descriptor.mip_level_count = mips as u32;
    img.data = Some(data);
    img.texture_view_descriptor =
        Some(TextureViewDescriptor { dimension: Some(TextureViewDimension::Cube), ..default() });
    img
}

/// Diffuse and specular environment maps matching the sky shader. Filtered once
/// here because the engine's own generator repeats the work every frame.
/// `fill`: a colour that light in the shade leans towards, as if bounced off walls and sand, and how far.
pub fn environment(s: &Sky, fill: (u32, f32)) -> (Image, Image) {
    let warm = Vec4::from_array(hex(fill.0)).xyz();
    let luma = Vec3::new(0.2126, 0.7152, 0.0722);
    let warm = warm / warm.dot(luma).max(1e-3);
    const N: usize = 12;
    let src: Vec<(Vec3, Vec3)> = (0..6 * N * N)
        .map(|i| {
            let d = face_dir(i / (N * N), i % N, i / N % N, N);
            // Weight by solid angle: corners of a cube face subtend less
            let m = d.abs().max_element();
            (d, sky_colour(s, d) * m * m * m)
        })
        .collect();
    let blur = |d: Vec3, power: f32| {
        let (mut c, mut w) = (Vec3::ZERO, 0.);
        for (q, col) in &src {
            let k = d.dot(*q);
            if k > 0. {
                let k = if power == 1. { k } else { k.powf(power) };
                let m = q.abs().max_element();
                c += *col * k;
                w += k * m * m * m;
            }
        }
        c / w.max(1e-6)
    };
    let diffuse = cubemap(8, 1, |_, d| {
        let c = blur(d, 1.);
        c.lerp(warm * c.dot(luma), fill.1)
    });
    let specular = cubemap(64, 7, |m, d| match m {
        0 | 1 => sky_colour(s, d),
        _ => {
            let rough = (m as f32 / 6.).max(0.05);
            blur(d, (2. / rough.powi(4)).clamp(1.5, 160.))
        }
    });
    (diffuse, specular)
}
