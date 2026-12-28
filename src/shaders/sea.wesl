// The sea: colour by depth, foam that rolls up the sand, and a tide that rises. Lava, cloud and goo too.
import bevy_pbr::render::{
    pbr_fragment::pbr_input_from_standard_material,
    pbr_types::PbrInput,
    mesh_view_bindings::{globals, view},
    forward_io::{VertexOutput, FragmentOutput},
    pbr_functions::{apply_pbr_lighting, main_pass_post_lighting_processing},
};

struct Sea {
    // colour, and kind: 0 water, 1 lava, 2 cloud, 3 goo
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

fn hash(p: vec2<f32>) -> f32 {
    var q = fract(vec3(p.xyx) * 0.1031);
    q += dot(q, q.yzx + 33.33);
    return fract((q.x + q.y) * q.z);
}
fn noise(p: vec2<f32>) -> f32 {
    let i = floor(p);
    let f = fract(p);
    let u = f * f * (3.0 - 2.0 * f);
    return mix(mix(hash(i), hash(i + vec2(1.0, 0.0)), u.x), mix(hash(i + vec2(0.0, 1.0)), hash(i + vec2(1.0, 1.0)), u.x), u.y);
}
fn fbm(p0: vec2<f32>) -> f32 {
    var p = p0;
    var a = 0.5;
    var s = 0.0;
    for (var i = 0; i < 4; i++) {
        s += a * noise(p);
        p = mat2x2<f32>(1.6, 1.2, -1.2, 1.6) * p;
        a *= 0.5;
    }
    return s;
}

// Whatever else can fill a hollow
fn thick(in: VertexOutput, pbr0: PbrInput, land: f32) -> vec4<f32> {
    var pbr = pbr0;
    let p = in.world_position.xz;
    let t = globals.time;
    let depth = in.world_position.y - land;
    let away = distance(in.world_position.xyz, view.world_position);
    let kind = i32(sea.deep.a + 0.5);
    let near = smoothstep(260.0, 40.0, away);
    var lit = vec3(0.0);
    var col = sea.deep.rgb;
    var n = vec2(0.0);
    if kind == 1 {
        // Crust plates that drift and crack open
        let q = p * 0.055 + vec2(t * 0.018, t * 0.011);
        let warp = vec2(fbm(q * 1.7 + 3.0), fbm(q * 1.7 + 11.0));
        let a = fbm(q * 1.5 + warp * 1.6 + t * 0.012);
        let crack = 1.0 - smoothstep(0.0, 0.10, abs(a - 0.47));
        let pool = smoothstep(0.52, 0.72, fbm(q * 0.8 - warp));
        let shore = smoothstep(2.6, 0.2, depth);
        let heat = clamp(max(crack * 0.95, pool * 0.75) + shore * 0.6, 0.0, 1.0);
        col = sea.deep.rgb * (0.5 + 0.8 * a);
        lit = mix(vec3(1.0, 0.10, 0.012), sea.reef.rgb * 1.25, heat * heat) * heat * (2.3 + 0.6 * sin(t * 1.3 + p.x * 0.07));
        n = wave(p * 0.07 + warp * 0.4) * 0.5 * (1.0 - heat);
        pbr.material.perceptual_roughness = 0.75;
    } else if kind == 2 {
        // Slow banks of cloud
        let q = p * 0.012 + vec2(t * 0.010, t * 0.004);
        let a = fbm(q + fbm(q * 2.1) * 0.7);
        let e = 0.35;
        let b = fbm(q + vec2(e, 0.0) + fbm(q * 2.1) * 0.7);
        let c = fbm(q + vec2(0.0, e) + fbm(q * 2.1) * 0.7);
        n = vec2(a - b, a - c) * 3.2;
        col = mix(sea.deep.rgb, sea.reef.rgb, smoothstep(0.25, 0.75, a));
        pbr.material.perceptual_roughness = 1.0;
        pbr.material.reflectance = vec3(0.0);
    } else {
        // Thick folds with bubbles that swell and pop
        let q = p * 0.05 + vec2(t * 0.02, -t * 0.013);
        let a = fbm(q + fbm(q * 1.4 + t * 0.03) * 1.8);
        col = mix(sea.deep.rgb, sea.reef.rgb, smoothstep(0.3, 0.68, a));
        n = wave(q * 0.5 + a * 0.25) * 0.8;
        let g = p * 0.42;
        let id = floor(g);
        let r = hash(id);
        let life = fract(t * (0.14 + 0.2 * r) + r * 7.0);
        let c = (fract(g) - 0.5) - (vec2(hash(id + 3.0), hash(id + 9.0)) - 0.5) * 0.4;
        let size = 0.30 * smoothstep(0.0, 0.7, life) * step(life, 0.93) * step(0.62, r);
        let d = length(c);
        if d < size {
            n += c / size * 0.9 * near;
            col = mix(col, sea.reef.rgb * 1.25, 0.5);
        }
        lit = sea.reef.rgb * 0.10 * smoothstep(0.5, 0.7, a);
        pbr.material.perceptual_roughness = 0.12;
    }
    pbr.N = normalize(vec3(n.x, 1.0, n.y));
    let a = select(1.0, smoothstep(-0.2, 2.2, depth), kind == 2);
    pbr.material.base_color = vec4(col, a);
    var out = apply_pbr_lighting(pbr);
    out = vec4(out.rgb + lit, out.a);
    return main_pass_post_lighting_processing(pbr, out);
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
    if sea.deep.a > 0.5 {
        var o: FragmentOutput;
        o.color = thick(in, pbr, mix(-30.0, land, inside));
        return o;
    }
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
