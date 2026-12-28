// The sea: colour by depth, foam that rolls up the sand, and a tide that rises.
import bevy_pbr::render::{
    pbr_fragment::pbr_input_from_standard_material,
    mesh_view_bindings::{globals, view},
    forward_io::{VertexOutput, FragmentOutput},
    pbr_functions::{apply_pbr_lighting, main_pass_post_lighting_processing},
};

struct Sea {
    deep: vec4<f32>,
    reef: vec4<f32>,
    // corner x, z, 1 / size of the area map
    area: vec4<f32>,
}
@group(constants::MATERIAL_BIND_GROUP) @binding(100) var normals: texture_2d<f32>;
@group(constants::MATERIAL_BIND_GROUP) @binding(101) var normals_s: sampler;
@group(constants::MATERIAL_BIND_GROUP) @binding(102) var area: texture_2d<f32>;
@group(constants::MATERIAL_BIND_GROUP) @binding(103) var area_s: sampler;
@group(constants::MATERIAL_BIND_GROUP) @binding(104) var<uniform> sea: Sea;

fn wave(uv: vec2<f32>) -> vec2<f32> {
    return textureSample(normals, normals_s, uv).xy * 2.0 - 1.0;
}

@fragment
fn fragment(in: VertexOutput, @builtin(front_facing) is_front: bool) -> FragmentOutput {
    var pbr = pbr_input_from_standard_material(in, is_front);
    let p = in.world_position.xz;
    let t = globals.time;
    let away = distance(in.world_position.xyz, view.world_position);
    let big = wave(p * 0.012 - vec2(t * 0.007, t * 0.010));
    let mid = wave(p * 0.041 + vec2(t * 0.020, t * 0.013));
    let fine = wave(p * 0.16 + vec2(-t * 0.045, t * 0.036));

    let q = (p - sea.area.xy) * sea.area.z;
    let inside = step(0.0, q.x) * step(q.x, 1.0) * step(0.0, q.y) * step(q.y, 1.0);
    let land = textureSampleLevel(area, area_s, q, 0.0).x;
    let swash = 0.10 * sin(t * 0.7 + p.x * 0.05 + p.y * 0.04);
    let depth = mix(9.0, in.world_position.y + swash - land, inside);

    // Calm in the shallows, livelier further out
    let chop = mix(0.10, 0.26, smoothstep(0.3, 5.0, depth));
    let n = big * 0.55 + mid * 0.5 + fine * 0.35 * smoothstep(160.0, 20.0, away);
    pbr.N = normalize(vec3(n.x * chop, 1.0, n.y * chop));

    let sink = 1.0 - exp(-max(depth, 0.0) * 0.34);
    var col = mix(sea.reef.rgb, sea.deep.rgb, smoothstep(0.0, 1.0, sink));
    // Light shining through the crests
    col += sea.reef.rgb * 0.35 * smoothstep(0.25, 0.9, big.x + mid.y) * (1.0 - sink * 0.5);

    // Lace at the water's edge, then lines of surf rolling in
    let lace = 0.5 + 0.5 * (fine.x + mid.y * 0.8);
    let edge = smoothstep(0.20, 0.02, depth + (lace - 0.5) * 0.22);
    let roll = sin(depth * 5.2 + t * 1.15 + big.x * 3.5 + mid.x * 1.4);
    let surf = smoothstep(0.80, 0.98, roll) * smoothstep(1.9, 0.6, depth) * smoothstep(0.12, 0.45, depth) * smoothstep(0.42, 0.72, lace);
    let caps = smoothstep(0.86, 1.05, big.y * 0.8 + mid.x * 0.8 + fine.y * 0.3) * smoothstep(2.5, 6.0, depth) * smoothstep(420.0, 120.0, away) * 0.55;
    let foam = clamp(edge * 0.9 + surf * 0.8 + caps, 0.0, 1.0);

    let facing = clamp(dot(normalize(view.world_position - in.world_position.xyz), pbr.N), 0.0, 1.0);
    let sheen = pow(1.0 - facing, 5.0);
    var a = (1.0 - exp(-max(depth, 0.0) * 1.7)) * 0.94;
    a = max(max(a, sheen * 0.8 * smoothstep(0.0, 0.15, depth)), foam);
    a *= smoothstep(-0.10, 0.02, depth);
    if a < 0.004 {
        discard;
    }
    pbr.material.base_color = vec4(mix(col, vec3(0.93, 0.97, 0.98), foam), a);
    pbr.material.perceptual_roughness = mix(0.07 + 0.10 * smoothstep(30.0, 300.0, away), 0.75, foam);

    var out: FragmentOutput;
    out.color = apply_pbr_lighting(pbr);
    out.color = main_pass_post_lighting_processing(pbr, out.color);
    return out;
}
