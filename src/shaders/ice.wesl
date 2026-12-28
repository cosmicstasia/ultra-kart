// Sheet ice: ordinary lighting, and a word to the ray tracing pass that it is a mirror.
import bevy_pbr::render::{
    pbr_fragment::pbr_input_from_standard_material,
    forward_io::{VertexOutput, FragmentOutput},
    pbr_functions::{apply_pbr_lighting, main_pass_post_lighting_processing},
};

@fragment
fn fragment(in: VertexOutput, @builtin(front_facing) is_front: bool) -> FragmentOutput {
    let pbr = pbr_input_from_standard_material(in, is_front);
    var out: FragmentOutput;
    out.color = main_pass_post_lighting_processing(pbr, apply_pbr_lighting(pbr));
    // See the end of `ground.wesl`
    @if(DISTANCE_FOG)
    if bevy_pbr::render::mesh_view_bindings::fog.directional_light_exponent > 14.5 {
        out.color.a = -(0.14 + 0.86 * pow(1.0 - clamp(dot(in.world_normal, pbr.V), 0.0, 1.0), 5.0));
    }
    return out;
}
