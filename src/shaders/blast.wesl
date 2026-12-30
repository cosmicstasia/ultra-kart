// Shock walls, rings on the ground, domes and the target under a victim. Drawn over the scene: alpha covers, colour adds.
import bevy_pbr::render::{
    mesh_view_bindings::view,
    forward_io::VertexOutput,
};

struct Blast {
    // colour at the edge, and overall strength
    col: vec4<f32>,
    // colour at the heart
    hot: vec4<f32>,
    // progress 0 to 1, shape, seconds, and size in metres
    how: vec4<f32>,
}
@group(constants::MATERIAL_BIND_GROUP) @binding(0) var<uniform> g: Blast;

const TAU: f32 = 6.2831853;

// 1 within `w` of zero, with a soft edge
fn line(d: f32, w: f32) -> f32 {
    let aa = fwidth(d) + 1e-4;
    return smoothstep(w + aa, w - aa, abs(d));
}

@fragment
fn fragment(in: VertexOutput) -> @location(0) vec4<f32> {
    let u = g.how.x;
    let t = g.how.z;
    let shape = i32(g.how.y + 0.5);
    let fade = g.col.a;
    var glow = 0.0;
    var heat = 0.0;
    var cover = 0.0;
    if shape == 0 {
        // Sound wave: a wall of bars that jump like a level meter
        let x = in.uv.x * 72.0;
        let id = floor(x);
        let jump = abs(sin(id * 2.399 + t * 23.0)) * 0.55 + abs(sin(id * 0.87 - t * 31.0)) * 0.45;
        let high = 0.22 + 0.78 * jump;
        let bar = smoothstep(0.46, 0.34, abs(fract(x) - 0.5)) * smoothstep(high, high - 0.10, in.uv.y);
        let cap = line(in.uv.y - high, 0.035) * smoothstep(0.46, 0.34, abs(fract(x) - 0.5));
        let foot = smoothstep(0.20, 0.0, in.uv.y);
        glow = bar * mix(0.9, 0.35, in.uv.y) + foot * 0.9;
        heat = cap + foot * 0.6;
        cover = bar * 0.45 + foot * 0.35;
    } else if shape == 1 {
        // Ring racing out over the ground, with ripples behind it
        let r = length(in.uv * 2.0 - 1.0);
        let front = smoothstep(1.0, 0.97, r) * smoothstep(0.78, 0.97, r);
        let wake = smoothstep(0.1, 0.9, r) * smoothstep(0.98, 0.9, r) * pow(0.5 + 0.5 * cos((r - u) * 44.0), 4.0);
        glow = front + wake * 0.35;
        heat = pow(front, 3.0);
        cover = front * 0.5;
    } else if shape == 2 {
        // Dome, seen mostly at its rim
        let V = normalize(view.world_position - in.world_position.xyz);
        let rim = pow(1.0 - abs(dot(normalize(in.world_normal), V)), 2.6);
        let bands = 0.7 + 0.3 * sin(in.uv.y * 60.0 - t * 30.0);
        // Thin when it is right around the camera, so nobody nearby is blinded
        let close = smoothstep(1.0, 7.0, distance(in.world_position.xyz, view.world_position));
        glow = rim * bands * mix(0.3, 1.0, close);
        heat = rim * rim * 0.7;
        cover = rim * 0.18 * close;
    } else {
        // Target: how far the blast will reach, and brackets that close in on whoever is in the middle
        let p = in.uv * 2.0 - 1.0;
        let r = length(p);
        let a = atan2(p.y, p.x);
        let px = 1.0 / g.how.w;
        let dash = smoothstep(0.44, 0.40, abs(fract(a / TAU * 28.0 + t * 0.6) - 0.5));
        let reach = line(r - 0.955, 0.07 * px) * dash;
        let field = smoothstep(0.2, 0.95, r) * step(r, 0.955) * (0.10 + 0.22 * u);
        // Closing brackets
        let c = mix(0.86, 0.27, smoothstep(0.0, 1.0, u));
        let turn = a + t * 2.6;
        let arm = smoothstep(0.34, 0.30, abs(fract(turn / TAU * 4.0) - 0.5));
        let bracket = line(r - c, 0.13 * px) * arm;
        // An arrowhead between each pair of brackets, pointing in
        let q = (fract(turn / TAU * 4.0 + 0.5) - 0.5) * TAU / 4.0 * r;
        let tip = r - c + 0.02;
        let arrow = step(0.0, tip) * smoothstep(0.5 * px, 0.42 * px, tip) * smoothstep(0.02 * px, 0.0, abs(q) - tip * 0.62);
        // Flashes faster and faster
        let beat = 0.62 + 0.38 * cos(TAU * (2.0 * u + 5.0 * u * u));
        glow = reach * 0.8 + field + (bracket + arrow) * (0.7 + 0.6 * beat);
        heat = (bracket + arrow) * beat * 0.6;
        cover = reach * 0.5 + field * 0.5 + (bracket + arrow) * 0.8;
    }
    let c = mix(g.col.rgb, g.hot.rgb, clamp(heat, 0.0, 1.0)) * glow;
    return vec4(c * fade, clamp(cover * fade, 0.0, 0.9));
}
