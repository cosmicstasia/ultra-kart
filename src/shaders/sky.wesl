import bevy_pbr::render::{
    mesh_view_bindings::{globals, view},
    forward_io::VertexOutput,
};

struct Sky {
    top: vec4<f32>,
    horizon: vec4<f32>,
    ground: vec4<f32>,
    // xyz direction, w disc size
    sun: vec4<f32>,
    sun_color: vec4<f32>,
    // rgb colour, a coverage
    cloud: vec4<f32>,
    // x stars, y aurora
    extra: vec4<f32>,
}
@group(constants::MATERIAL_BIND_GROUP) @binding(0) var<uniform> sky: Sky;

fn hash(p: vec2<f32>) -> f32 {
    var q = fract(vec3(p.xyx) * 0.1031);
    q += dot(q, q.yzx + 33.33);
    return fract((q.x + q.y) * q.z);
}
fn noise(p: vec2<f32>) -> f32 {
    let i = floor(p);
    let f = fract(p);
    let u = f * f * (3.0 - 2.0 * f);
    return mix(mix(hash(i), hash(i + vec2(1.0, 0.0)), u.x),
               mix(hash(i + vec2(0.0, 1.0)), hash(i + vec2(1.0, 1.0)), u.x), u.y);
}
fn fbm(p0: vec2<f32>) -> f32 {
    var p = p0;
    var a = 0.5;
    var s = 0.0;
    for (var i = 0; i < 5; i++) {
        s += a * noise(p);
        p = mat2x2<f32>(1.6, 1.2, -1.2, 1.6) * p;
        a *= 0.5;
    }
    return s;
}

@fragment
fn fragment(in: VertexOutput) -> @location(0) vec4<f32> {
    let d = normalize(in.world_position.xyz - view.world_position);
    let up = max(d.y, 0.0);
    var c = mix(sky.horizon.rgb, sky.top.rgb, pow(smoothstep(0.0, 0.75, up), 0.62));
    c = mix(c, sky.ground.rgb, smoothstep(0.0, -0.12, d.y));

    let sd = max(dot(d, sky.sun.xyz), 0.0);
    let disc = smoothstep(sky.sun.w - 0.0006, sky.sun.w + 0.0006, sd);
    let glow = pow(sd, 380.0) * 0.9 + pow(sd, 28.0) * 0.22 + pow(sd, 5.0) * 0.1;

    if sky.extra.x > 0.0 && d.y > 0.0 {
        let g = d * 190.0;
        let cell = floor(g);
        let r = hash(cell.xy + cell.z * 17.3);
        let q = fract(g) - 0.5;
        let tw = 0.65 + 0.35 * sin(globals.time * 2.0 + r * 400.0);
        c += vec3(0.8, 0.9, 1.0) * step(0.991, r) * smoothstep(0.4, 0.0, length(q)) * tw * sky.extra.x * smoothstep(0.02, 0.3, d.y);
        let round = normalize(d.xz + vec2(0.0001)) * 3.2;
        let band = fbm(round + vec2(globals.time * 0.03, d.y * 1.5));
        let ribbon = smoothstep(0.42, 0.75, band) * smoothstep(0.03, 0.2, d.y) * smoothstep(0.75, 0.25, d.y);
        c += mix(vec3(0.05, 0.9, 0.65), vec3(0.75, 0.15, 0.95), smoothstep(0.1, 0.5, d.y)) * ribbon * sky.extra.y;
    }
    c += sky.sun_color.rgb * (disc * 6.0 + glow);

    if d.y > 0.012 {
        let p = d.xz / (d.y + 0.16) * 1.35 + globals.time * vec2(0.006, 0.0025);
        let n = fbm(p);
        let cov = 1.0 - sky.cloud.a;
        let a = smoothstep(cov, cov + 0.22, n);
        // Cheap relief: compare density a little way towards the sun
        let lit = fbm(p + normalize(sky.sun.xz + vec2(0.001)) * 0.14);
        let shade = clamp(0.80 + (n - lit) * 1.9, 0.52, 1.1);
        let col = sky.cloud.rgb * shade + sky.sun_color.rgb * pow(sd, 10.0) * 0.5;
        c = mix(c, col, a * smoothstep(0.012, 0.16, d.y) * 0.93);
    }
    return vec4(c, 1.0);
}
