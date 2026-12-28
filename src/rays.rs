//! Ray traced reflections, for graphics cards that can. Off unless asked for.
//!
//! Every mesh gets a tree that rays can search, and one small record per triangle: its colour and
//! which way it faces. Each frame lists where everything stands, then a full-screen pass sends a
//! ray from every wet, polished or icy bit of ground, and from the water, and lights what it finds.
//! Materials tell that pass how strong their mirror is through the alpha of the picture.
use crate::{materials::*, models::GLOW, race::*, track::*, util::*, world::Shoreline};
use bevy::{
    asset::{AssetId, embedded_asset, load_embedded_asset},
    core_pipeline::{Core3d, Core3dSystems, FullscreenShader},
    mesh::{Indices, MeshTag, VertexAttributeValues},
    platform::collections::HashMap,
    prelude::*,
    render::{
        Extract, ExtractSchedule, Render, RenderApp, RenderStartup, RenderSystems,
        diagnostic::RecordDiagnostics,
        mesh::RenderMesh,
        render_asset::{ExtractedAssets, prepare_assets},
        render_resource::{binding_types::*, *},
        renderer::{RenderContext, RenderDevice, RenderGraph, RenderGraphSystems, RenderQueue, ViewQuery},
        settings::WgpuFeatures,
        view::{ViewDepthStencilTexture, ViewTarget, ViewUniform, ViewUniformOffset, ViewUniforms},
    },
};

/// Whether rays are being traced. They can only be switched on as the game starts.
#[derive(Resource, Clone, Copy, PartialEq, Debug, Default)]
pub enum Rays {
    #[default]
    Off,
    /// Asked for, but this graphics card cannot.
    Unable,
    On,
}

pub struct RaysPlugin {
    pub wanted: bool,
}

impl Plugin for RaysPlugin {
    fn build(&self, app: &mut App) {
        embedded_asset!(app, "shaders/rays.wesl");
        app.init_resource::<Rays>();
    }
    fn finish(&self, app: &mut App) {
        if !self.wanted {
            return;
        }
        let r = app.sub_app_mut(RenderApp);
        if !r.world().resource::<RenderDevice>().features().contains(WgpuFeatures::EXPERIMENTAL_RAY_QUERY) {
            warn!("this graphics card or its driver cannot trace rays");
            app.insert_resource(Rays::Unable);
            return;
        }
        r.init_resource::<Scene>()
            .init_resource::<Trees>()
            .add_systems(RenderStartup, pipeline)
            .add_systems(ExtractSchedule, extract)
            .add_systems(Render, (trees.in_set(RenderSystems::PrepareAssets).before(prepare_assets::<RenderMesh>), upload.in_set(RenderSystems::PrepareResources)))
            .add_systems(RenderGraph, stand.in_set(RenderGraphSystems::Begin))
            .add_systems(Core3d, trace.in_set(Core3dSystems::EarlyPostProcess));
        app.insert_resource(Rays::On);
    }
}

/// How a mesh is coloured: by its own vertices, or by mixing four kinds of ground.
#[derive(ShaderType, Clone, Copy)]
struct Thing {
    /// Its first triangle record, and 1 if its colours are weights.
    first: u32,
    kind: u32,
    // Paint and trim, or the four grounds
    colours: [Vec4; 4],
}

#[derive(ShaderType, Clone, Copy, Default)]
struct Air {
    sun: Vec4,
    /// Sunlight, in the units of the picture before exposure.
    light: Vec4,
    top: Vec4,
    horizon: Vec4,
    /// Below the horizon, and how brightly the sky lights things.
    ground: Vec4,
    fog: Vec4,
    /// Water level, whether there is any, seconds, how far one sees.
    water: Vec4,
}

/// This frame's list of what stands where.
#[derive(Resource, Default)]
struct Scene {
    list: Vec<(AssetId<Mesh>, [f32; 12], Thing)>,
    air: Air,
    things: Option<Buffer>,
    airs: Option<Buffer>,
    tlas: Option<(Tlas, usize)>,
}

/// What rays can hit, by mesh.
#[derive(Resource, Default)]
struct Trees {
    by: HashMap<AssetId<Mesh>, (Blas, Vec<[u32; 2]>)>,
    first: HashMap<AssetId<Mesh>, u32>,
    all: Option<Buffer>,
    stale: bool,
}

#[allow(clippy::type_complexity)]
fn extract(
    mut s: ResMut<Scene>,
    q: Extract<Query<(&Mesh3d, &GlobalTransform, &InheritedVisibility, Option<&MeshTag>, Option<&MeshMaterial3d<ModelMaterial>>, Option<&MeshMaterial3d<GroundMaterial>>), Or<(With<MeshMaterial3d<ModelMaterial>>, With<MeshMaterial3d<GroundMaterial>>)>>>,
    models: Extract<Res<Assets<ModelMaterial>>>,
    grounds: Extract<Res<Assets<GroundMaterial>>>,
    track: Extract<Option<Res<Track>>>,
    shore: Extract<Option<Res<Shoreline>>>,
    places: Extract<Query<&GlobalTransform>>,
    time: Extract<Res<Time>>,
    set: Extract<Res<Settings>>,
) {
    s.list.clear();
    let Some(t) = track.as_ref().filter(|_| set.quality == 3) else { return };
    for (mesh, at, seen, tag, model, ground) in &q {
        if !seen.get() {
            continue;
        }
        let m = at.affine();
        let (x, y, z, w) = (m.matrix3.x_axis, m.matrix3.y_axis, m.matrix3.z_axis, m.translation);
        let row = [x.x, y.x, z.x, w.x, x.y, y.y, z.y, w.y, x.z, y.z, z.z, w.z];
        let mut thing = Thing { first: 0, kind: 0, colours: [Vec4::ONE; 4] };
        if let Some(g) = ground.and_then(|g| grounds.get(&g.0)) {
            thing.kind = 1;
            let l = &g.extension.look;
            thing.colours = std::array::from_fn(|i| ((l.tint[i] + l.tint2[i]) * 0.5).with_w(l.glow[i].max(0.)));
        } else if let Some(p) = model.zip(tag).and_then(|(m, t)| models.get(&m.0)?.extension.liveries.get(t.value as usize)) {
            thing.colours[0] = p.paint;
            thing.colours[1] = p.trim;
            thing.colours[2] = p.rims;
        }
        s.list.push((mesh.0.id(), row, thing));
    }
    let (look, sky) = (t.def().look, t.def().look.sky());
    let c = |h: u32| Vec4::from_array(hex(h));
    let level = shore.as_ref().and_then(|x| places.get(x.sea).ok()).map(|g| g.translation().y);
    let wet = look.liquid.is_some_and(|l| l.kind == crate::look::Fluid::Water);
    s.air = Air {
        sun: sky.sun.xyz().normalize().extend(0.),
        light: c(look.light.1) * look.light.0 / std::f32::consts::PI,
        top: sky.top,
        horizon: sky.horizon,
        ground: sky.ground.xyz().extend(look.env),
        fog: c(look.fog),
        water: Vec4::new(level.unwrap_or(-1e4), (wet && level.is_some()) as i32 as f32, time.elapsed_secs_wrapped(), look.fog_far),
    };
}

/// One record per triangle: colour or weights, then facing and what kind of finish it has.
fn records(m: &Mesh, idx: &[u32]) -> Option<Vec<[u32; 2]>> {
    let Some(VertexAttributeValues::Float32x3(pos)) = m.attribute(Mesh::ATTRIBUTE_POSITION) else { return None };
    let Some(VertexAttributeValues::Float32x2(uv)) = m.attribute(Mesh::ATTRIBUTE_UV_0) else { return None };
    let col: Vec<[f32; 4]> = match m.attribute(Mesh::ATTRIBUTE_COLOR)? {
        VertexAttributeValues::Float32x4(v) => v.clone(),
        VertexAttributeValues::Float16x4(v) => v.iter().map(|c| c.map(|x| x.to_f32())).collect(),
        _ => return None,
    };
    let byte = |v: f32| (v.clamp(0., 1.) * 255. + 0.5) as u32;
    let list = idx.chunks_exact(3).map(|t| {
        let [a, b, c] = [t[0] as usize, t[1] as usize, t[2] as usize];
        let n = (Vec3::from(pos[b]) - Vec3::from(pos[a])).cross(Vec3::from(pos[c]) - Vec3::from(pos[a])).normalize_or(Vec3::Y);
        let mean: [f32; 4] = std::array::from_fn(|i| (col[a][i] + col[b][i] + col[c][i]) / 3.);
        let code = uv[a][1];
        let (finish, bright) = if code >= GLOW - 50. { (9, uv[a][0] * 12. / 8.) } else if code > 125. { (3, 1.) } else if code > 115. { (2, 1.) } else if code > 105. { (1, 1.) } else { (0, 1.) };
        let rgb = [mean[0] * bright, mean[1] * bright, mean[2] * bright].map(byte);
        [
            rgb[0] | rgb[1] << 8 | rgb[2] << 16 | byte(mean[3]) << 24,
            byte(n.x * 0.5 + 0.5) | byte(n.y * 0.5 + 0.5) << 8 | byte(n.z * 0.5 + 0.5) << 16 | finish << 24,
        ]
    });
    Some(list.collect())
}

/// Grow a tree for every new mesh, and forget those that are gone.
fn trees(mut s: ResMut<Trees>, new: Res<ExtractedAssets<RenderMesh>>, dev: Res<RenderDevice>, queue: Res<RenderQueue>) {
    for id in new.removed.iter().chain(&new.modified) {
        s.stale |= s.by.remove(id).is_some();
    }
    // Particles are rebuilt every frame, and are left out
    let fresh: Vec<_> = new.extracted.iter().filter(|(id, _)| !new.modified.contains(id)).collect();
    let made: Vec<_> = par(fresh.len(), |i| {
        let (id, m) = fresh[i];
        let idx: Vec<u32> = match m.indices()? {
            Indices::U16(v) => v.iter().map(|i| *i as u32).collect(),
            Indices::U32(v) => v.clone(),
        };
        let rec = records(m, &idx).filter(|r| !r.is_empty())?;
        let Some(VertexAttributeValues::Float32x3(pos)) = m.attribute(Mesh::ATTRIBUTE_POSITION) else { return None };
        Some((*id, pos.clone(), idx, rec))
    })
    .into_iter()
    .flatten()
    .collect();
    if made.is_empty() {
        return;
    }
    let sizes: Vec<_> = made
        .iter()
        .map(|(_, pos, idx, _)| BlasTriangleGeometrySizeDescriptor {
            vertex_format: VertexFormat::Float32x3,
            vertex_count: pos.len() as u32,
            index_format: Some(IndexFormat::Uint32),
            index_count: Some(idx.len() as u32),
            flags: AccelerationStructureGeometryFlags::OPAQUE,
        })
        .collect();
    let buffer = |data: &[u8]| dev.create_buffer_with_data(&BufferInitDescriptor { label: Some("ray mesh"), contents: data, usage: BufferUsages::BLAS_INPUT });
    let parts: Vec<_> = made
        .iter()
        .zip(&sizes)
        .map(|((_, pos, idx, _), size)| {
            let blas = dev.wgpu_device().create_blas(
                &CreateBlasDescriptor { label: Some("ray mesh"), flags: AccelerationStructureFlags::PREFER_FAST_TRACE, update_mode: AccelerationStructureUpdateMode::Build },
                BlasGeometrySizeDescriptors::Triangles { descriptors: vec![size.clone()] },
            );
            (blas, buffer(bytemuck::cast_slice(pos)), buffer(bytemuck::cast_slice(idx)))
        })
        .collect();
    let entries: Vec<_> = parts
        .iter()
        .zip(&sizes)
        .map(|((blas, v, i), size)| BlasBuildEntry {
            blas,
            geometry: BlasGeometries::TriangleGeometries(vec![BlasTriangleGeometry { size, vertex_buffer: v, first_vertex: 0, vertex_stride: 12, index_buffer: Some(i), first_index: Some(0), transform_buffer: None, transform_buffer_offset: None }]),
        })
        .collect();
    let mut enc = dev.create_command_encoder(&CommandEncoderDescriptor { label: Some("ray meshes") });
    enc.build_acceleration_structures(&entries, &[]);
    queue.submit([enc.finish()]);
    for ((id, _, _, rec), (blas, ..)) in made.into_iter().zip(parts) {
        s.by.insert(id, (blas, rec));
    }
    s.stale = true;
}

fn upload(mut s: ResMut<Scene>, mut trees: ResMut<Trees>, dev: Res<RenderDevice>) {
    let trees = &mut *trees;
    if trees.stale || trees.all.is_none() {
        trees.stale = false;
        let mut all: Vec<[u32; 2]> = vec![];
        trees.first.clear();
        for (id, (_, rec)) in &trees.by {
            trees.first.insert(*id, all.len() as u32);
            all.extend(rec);
        }
        if all.is_empty() {
            return;
        }
        trees.all = Some(dev.create_buffer_with_data(&BufferInitDescriptor { label: Some("ray triangles"), contents: bytemuck::cast_slice(&all), usage: BufferUsages::STORAGE }));
    }
    let s = &mut *s;
    s.list.retain_mut(|(id, _, thing)| {
        let Some(first) = trees.first.get(id) else { return false };
        thing.first = *first;
        true
    });
    s.things = None;
    if s.list.is_empty() {
        return;
    }
    let mut b = encase::StorageBuffer::new(Vec::new());
    b.write(&s.list.iter().map(|l| l.2).collect::<Vec<_>>()).expect("ray list");
    s.things = Some(dev.create_buffer_with_data(&BufferInitDescriptor { label: Some("ray things"), contents: &b.into_inner(), usage: BufferUsages::STORAGE }));
    let mut b = encase::UniformBuffer::new(Vec::new());
    b.write(&s.air).expect("ray air");
    s.airs = Some(dev.create_buffer_with_data(&BufferInitDescriptor { label: Some("ray air"), contents: &b.into_inner(), usage: BufferUsages::UNIFORM }));
}

/// Put everything in its place for this frame.
fn stand(mut s: ResMut<Scene>, trees: Res<Trees>, dev: Res<RenderDevice>, mut ctx: RenderContext) {
    let s = &mut *s;
    let n = s.list.len();
    if n == 0 {
        return;
    }
    if s.tlas.as_ref().is_none_or(|t| t.1 < n) {
        let room = (n * 5 / 4).max(256);
        let tlas = dev.wgpu_device().create_tlas(&CreateTlasDescriptor {
            label: Some("ray scene"),
            max_instances: room as u32,
            flags: AccelerationStructureFlags::PREFER_FAST_TRACE,
            update_mode: AccelerationStructureUpdateMode::Build,
        });
        s.tlas = Some((tlas, room));
    }
    let Some((tlas, room)) = &mut s.tlas else { return };
    for (i, slot) in tlas[0..*room].iter_mut().enumerate() {
        *slot = s.list.get(i).and_then(|(id, at, _)| Some(TlasInstance::new(&trees.by.get(id)?.0, *at, i as u32, 0xff)));
    }
    ctx.command_encoder().build_acceleration_structures(&[], [&*tlas]);
}

#[derive(Resource)]
struct Pass {
    layout: BindGroupLayoutDescriptor,
    id: CachedRenderPipelineId,
}

fn pipeline(mut c: Commands, cache: Res<PipelineCache>, full: Res<FullscreenShader>, assets: Res<AssetServer>) {
    let layout = BindGroupLayoutDescriptor::new(
        "rays",
        &BindGroupLayoutEntries::sequential(
            ShaderStages::FRAGMENT,
            (
                texture_2d(TextureSampleType::Float { filterable: false }),
                texture_depth_2d(),
                uniform_buffer::<ViewUniform>(true),
                acceleration_structure(),
                storage_buffer_read_only_sized(false, None),
                storage_buffer_read_only_sized(false, None),
                uniform_buffer_sized(false, None),
            ),
        ),
    );
    let id = cache.queue_render_pipeline(RenderPipelineDescriptor {
        label: Some("rays".into()),
        layout: vec![layout.clone()],
        vertex: full.to_vertex_state(),
        fragment: Some(FragmentState {
            shader: load_embedded_asset!(assets.as_ref(), "shaders/rays.wesl"),
            targets: vec![Some(ColorTargetState { format: TextureFormat::Rgba16Float, blend: None, write_mask: ColorWrites::ALL })],
            ..default()
        }),
        ..default()
    });
    c.insert_resource(Pass { layout, id });
}

fn trace(
    view: ViewQuery<(&ViewTarget, &ViewDepthStencilTexture, &ViewUniformOffset)>,
    pass: Res<Pass>,
    cache: Res<PipelineCache>,
    views: Res<ViewUniforms>,
    s: Res<Scene>,
    trees: Res<Trees>,
    mut ctx: RenderContext,
) {
    let (target, depth, offset) = view.into_inner();
    let (Some(p), Some(views), Some((tlas, _)), Some(things), Some(all), Some(air)) =
        (cache.get_render_pipeline(pass.id), views.uniforms.binding(), &s.tlas, &s.things, &trees.all, &s.airs)
    else {
        return;
    };
    let Some(deep) = depth.attachment.depth_stencil_views().depth_only_view() else { return };
    let post = target.post_process_write();
    let group = ctx.render_device().create_bind_group(
        Some("rays"),
        &cache.get_bind_group_layout(&pass.layout),
        &BindGroupEntries::sequential((post.source, deep, views, tlas.as_binding(), all.as_entire_binding(), things.as_entire_binding(), air.as_entire_binding())),
    );
    let diag = ctx.diagnostic_recorder();
    let diag = diag.as_deref();
    let mut r = ctx.begin_tracked_render_pass(RenderPassDescriptor {
        label: Some("rays"),
        color_attachments: &[Some(RenderPassColorAttachment { view: post.destination, depth_slice: None, resolve_target: None, ops: Operations::default() })],
        depth_stencil_attachment: None,
        timestamp_writes: None,
        occlusion_query_set: None,
        multiview_mask: None,
    });
    let span = diag.pass_span(&mut r, "rays");
    r.set_render_pipeline(p);
    r.set_bind_group(0, &group, &[offset.offset]);
    r.draw(0..3, 0..1);
    span.end(&mut r);
}
