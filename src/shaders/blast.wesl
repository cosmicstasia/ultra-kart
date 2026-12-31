// Shock walls, rings on the ground, domes, the target under a victim, fireballs, lightning and splats. Drawn over the scene: alpha covers, colour adds.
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

fn hash1(p: f32) -> f32 {
    return fract(sin(p * 127.1) * 43758.547);
}
fn hash(p: vec3<f32>) -> f32 {
    var q = fract(p * 0.1031);
    q += dot(q, q.zyx + 31.32);
    return fract((q.x + q.y) * q.z);
}
fn noise(p: vec3<f32>) -> f32 {
    let i = floor(p);
    let f = p - i;
    let u = f * f * (3.0 - 2.0 * f);
    let e = vec2(0.0, 1.0);
    return mix(
        mix(mix(hash(i), hash(i + e.yxx), u.x), mix(hash(i + e.xyx), hash(i + e.yyx), u.x), u.y),
        mix(mix(hash(i + e.xxy), hash(i + e.yxy), u.x), mix(hash(i + e.xyy), hash(i + e.yyy), u.x), u.y), u.z);
}
// Sideways wander of a bolt at height `y`, in straight kinks
fn kink(y: f32, seed: f32) -> f32 {
    let i = floor(y);
    return mix(hash1(i + seed), hash1(i + 1.0 + seed), y - i) - 0.5;
}

@fragment
fn fragment(in: VertexOutput, @builtin(front_facing) front: bool) -> @location(0) vec4<f32> {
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
    } else if shape == 4 {
        // Fireball: hot in the middle, and eaten away from the edges. Nothing at all from inside it
        let n = normalize(in.world_normal);
        let V = normalize(view.world_position - in.world_position.xyz);
        let p = n * 1.9 + vec3(0.0, -u * 1.6, g.how.w * 3.0);
        let f = noise(p) * 0.6 + noise(p * 2.7) * 0.4;
        let facing = max(dot(n, V), 0.0);
        let left = f + facing * 0.30 - mix(0.02, 1.15, smoothstep(0.12, 1.0, u));
        let close = smoothstep(2.0, 5.0, distance(in.world_position.xyz, view.world_position));
        let body = smoothstep(0.0, 0.05, left) * f32(front) * close;
        let warm = clamp(facing * 1.15 + (f - 0.5) * 1.1 - u * 0.95, 0.0, 1.0);
        glow = body * mix(0.10, 0.85, smoothstep(0.05, 0.6, warm)) + body * smoothstep(0.10, 0.0, left) * 0.5;
        heat = smoothstep(0.45, 0.9, warm);
        cover = body * 0.88;
    } else if shape == 5 {
        // Cage of lightning, which jumps to a new place many times a second
        let n = normalize(in.world_normal);
        let V = normalize(view.world_position - in.world_position.xyz);
        let j = floor(t * 16.0) * 7.3;
        let a = 1.0 - abs(noise(n * 2.6 + j) - 0.5) * 2.0;
        let b = 1.0 - abs(noise(n * 4.4 - j) - 0.5) * 2.0;
        let arc = smoothstep(0.90, 0.985, a) + 0.7 * smoothstep(0.92, 0.99, b);
        let rim = pow(1.0 - abs(dot(n, V)), 3.0);
        let behind = select(0.45, 1.0, front);
        glow = (arc + rim * 0.45 + 0.03) * behind;
        heat = smoothstep(0.5, 1.0, arc);
        cover = arc * 0.35 * behind;
    } else if shape == 6 {
        // Lightning from the sky to the ground
        let seed = floor(t * 24.0) * 3.7 + 5.0 * abs(in.world_normal.x);
        let y = in.uv.y;
        let x = in.uv.x * 2.0 - 1.0;
        let hold = smoothstep(0.0, 0.12, y);
        let a = abs(x - (kink(y * 9.0, seed) * 0.9 + kink(y * 23.0, seed + 40.0) * 0.3) * hold);
        let b = abs(x - (kink(y * 7.0, seed + 90.0) * 1.7 + kink(y * 21.0, seed + 70.0) * 0.4) * hold);
        let halo = exp(-a * 9.0) * smoothstep(1.0, 0.5, abs(x));
        let core = smoothstep(0.10, 0.04, a);
        let twig = smoothstep(0.06, 0.02, b) * smoothstep(0.15, 0.4, y);
        let top = smoothstep(1.0, 0.7, y) * smoothstep(1.0 - t * 16.0, 1.05 - t * 16.0, y);
        glow = (core + halo * 0.55 + twig * 0.6) * top;
        heat = core;
        cover = core * 0.7 * top;
    } else if shape == 7 {
        // Goo: uneven arms, with drops thrown clear of them
        let p = in.uv * 2.0 - 1.0;
        let r = length(p);
        let q = normalize(p + 1e-5);
        let arms = noise(vec3(q * 2.7, g.hot.w)) * 0.55 + noise(vec3(q * 6.0, 4.0)) * 0.35;
        let aa = fwidth(r) + 0.01;
        let edge = 0.28 + arms * 0.68;
        let body = smoothstep(edge + aa, edge - aa, r);
        let d = noise(vec3(p * 7.0, 9.0));
        let drops = smoothstep(0.74, 0.78, d) * smoothstep(1.0, 0.85, r);
        let wet = max(body, drops);
        let sheen = smoothstep(0.62, 0.72, noise(vec3(p * 5.0, 2.0))) * smoothstep(edge, edge - 0.2, r);
        glow = wet * mix(1.0, 0.6, smoothstep(edge - 0.14, edge, r) * body);
        heat = sheen * 0.8;
        cover = wet * 0.94;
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
