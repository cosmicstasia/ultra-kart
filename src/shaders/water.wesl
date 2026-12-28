import bevy_pbr::render::{
    pbr_fragment::pbr_input_from_standard_material,
    mesh_view_bindings::globals,
    forward_io::{VertexOutput, FragmentOutput},
    pbr_functions::{apply_pbr_lighting, main_pass_post_lighting_processing},
};

@group(constants::MATERIAL_BIND_GROUP) @binding(100) var normals: texture_2d<f32>;
@group(constants::MATERIAL_BIND_GROUP) @binding(101) var normals_sampler: sampler;
@group(constants::MATERIAL_BIND_GROUP) @binding(102) var<uniform> deep: vec4<f32>;
@group(constants::MATERIAL_BIND_GROUP) @binding(103) var<uniform> reef: vec4<f32>;

fn wave(uv: vec2<f32>) -> vec2<f32> {
    return textureSample(normals, normals_sampler, uv).xy * 2.0 - 1.0;
}

@fragment
fn fragment(in: VertexOutput, @builtin(front_facing) is_front: bool) -> FragmentOutput {
    var pbr = pbr_input_from_standard_material(in, is_front);
    let p = in.world_position.xz;
    let t = globals.time;
    let n = wave(p * 0.045 + vec2(t * 0.021, t * 0.013)) * 0.5
          + wave(p * 0.017 - vec2(t * 0.008, t * 0.011)) * 0.45
          + wave(p * 0.13 + vec2(-t * 0.04, t * 0.03)) * 0.22;
    pbr.N = normalize(vec3(n.x * 0.22, 1.0, n.y * 0.22));

    // Vertex alpha carries shallowness: 1 at the shore, 0 in deep water.
@if(VERTEX_COLORS) {
    let shallow = in.color.a;
    var col = mix(deep.rgb, reef.rgb, smoothstep(0.0, 0.85, shallow));
    let surge = sin(t * 0.9 - shallow * 14.0 + n.x * 3.0) * 0.5 + 0.5;
    let foam = smoothstep(0.80, 0.97, shallow + n.y * 0.09) * 0.75
             + smoothstep(0.62, 0.8, shallow) * smoothstep(0.86, 1.0, surge + n.x * 0.15) * 0.5;
    col = mix(col, vec3(0.92), clamp(foam, 0.0, 1.0));
    pbr.material.base_color = vec4(col, mix(0.97, 0.55, smoothstep(0.55, 1.0, shallow) * (1.0 - foam)));
    pbr.material.perceptual_roughness = mix(0.09, 0.7, clamp(foam, 0.0, 1.0));
}
    var out: FragmentOutput;
    out.color = apply_pbr_lighting(pbr);
    out.color = main_pass_post_lighting_processing(pbr, out.color);
    return out;
}
