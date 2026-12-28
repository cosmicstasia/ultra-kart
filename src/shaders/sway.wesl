// Wind for grass and foliage: vertex alpha is how freely a vertex moves.
import bevy_pbr::render::{
    mesh_functions,
    mesh_view_bindings::globals,
    forward_io::{Vertex, VertexOutput, decompress_vertex},
    view_transformations::position_world_to_clip,
};

@vertex
fn vertex(v0: Vertex) -> VertexOutput {
    var out: VertexOutput;
    let v = decompress_vertex(v0, v0.instance_index);
    let m = mesh_functions::get_world_from_local(v0.instance_index);
    out.world_normal = mesh_functions::mesh_normal_local_to_world(v.normal, v0.instance_index);
    var p = mesh_functions::mesh_position_local_to_world(m, vec4<f32>(v.position, 1.0));
@if(VERTEX_COLORS) {
    let sway = 1.0 - v.color.a;
    let t = globals.time;
    let gust = sin(p.x * 0.09 + p.z * 0.06 + t * 1.5) * 0.6 + sin(p.x * 0.7 + t * 3.7 + p.z * 0.4) * 0.25;
    p.x += gust * sway;
    p.z += gust * sway * 0.5;
    out.color = vec4(v.color.rgb, 1.0);
}
    out.world_position = p;
    out.position = position_world_to_clip(p.xyz);
@if(VERTEX_UVS_A)
    out.uv = v.uv;
@if(VERTEX_OUTPUT_INSTANCE_INDEX)
    out.instance_index = v0.instance_index;
    return out;
}
