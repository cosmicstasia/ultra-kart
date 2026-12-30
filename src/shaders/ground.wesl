// Land and road surfaces: four textures blended by vertex weights, painted lines, wet sand and caustics.
import bevy_pbr::render::{
    pbr_fragment::pbr_input_from_standard_material,
    mesh_view_bindings::{globals, view},
    forward_io::{VertexOutput, FragmentOutput},
    pbr_functions::{apply_pbr_lighting, main_pass_post_lighting_processing},
};

struct Ground {
    // rgb colour, a texture number
    tint: array<vec4<f32>, 4>,
    // rgb colour it drifts towards, a metres per repeat
    tint2: array<vec4<f32>, 4>,
    // light from each surface: out of its cracks if positive, off its raised parts if negative
    glow: vec4<f32>,
    // how dark the joints between stones are
    joint: vec4<f32>,
    // paint: side lines, and dashes
    line: vec4<f32>,
    dash: vec4<f32>,
    // water level, 1 if there is water, 1 for road, how much blows onto it
    tide: vec4<f32>,
    // corner x, z, 1 / size of the area map
    area: vec4<f32>,
    // bands in the rock, brightness of lit lanes, share of roughness, metal
    extra: vec4<f32>,
}
@group(constants::MATERIAL_BIND_GROUP) @binding(100) var colours: texture_2d_array<f32>;
@group(constants::MATERIAL_BIND_GROUP) @binding(101) var colours_s: sampler;
@group(constants::MATERIAL_BIND_GROUP) @binding(102) var bumps: texture_2d_array<f32>;
@group(constants::MATERIAL_BIND_GROUP) @binding(103) var bumps_s: sampler;
// Height of the land, and how open it is to the sky
@group(constants::MATERIAL_BIND_GROUP) @binding(104) var area: texture_2d<f32>;
@group(constants::MATERIAL_BIND_GROUP) @binding(105) var area_s: sampler;
@group(constants::MATERIAL_BIND_GROUP) @binding(106) var<uniform> g: Ground;

struct Layer { col: vec3<f32>, n: vec2<f32>, rough: f32 }

fn pick(i: i32, uv: vec2<f32>, dx: vec2<f32>, dy: vec2<f32>) -> Layer {
    let k = 1.0 / g.tint2[i].a;
    let l = i32(g.tint[i].a + 0.5);
    // Keep a little more detail than the default choice of mip, as edges are smoothed afterwards
    let gx = dx * k * 0.65;
    let gy = dy * k * 0.65;
    var c = textureSampleGrad(colours, colours_s, uv * k, l, gx, gy).rgb * 2.0;
    let b = textureSampleGrad(bumps, bumps_s, uv * k, l, gx, gy).rgb;
    var n = b.xy * 2.0 - 1.0;
    // Up close the picture runs out of pixels, so finer grain takes over
    let near = smoothstep(0.0026, 0.0009, max(length(dx), length(dy)) * k);
    if near > 0.01 {
        let q = uv.yx * 0.83;
        let fine = textureSampleGrad(bumps, bumps_s, q, 1, dx.yx * 0.83, dy.yx * 0.83).xy * 2.0 - 1.0;
        let grit = textureSampleGrad(colours, colours_s, q * 1.7, 1, dx.yx * 1.41, dy.yx * 1.41).g * 2.0;
        n += fine * 0.35 * near;
        c *= mix(1.0, grit, 0.30 * near);
    }
    return Layer(c, n, b.z);
}

fn caustic(p0: vec2<f32>, t: f32) -> f32 {
    var p = p0;
    var v = 0.0;
    for (var i = 0; i < 3; i++) {
        let a = f32(i) * 1.7;
        p += vec2(sin(p.y * 1.3 + t + a), cos(p.x * 1.2 - t * 0.8 + a)) * 0.55;
        v += abs(sin(p.x + p.y * 0.4) * cos(p.y - p.x * 0.3));
    }
    return pow(1.0 - v / 3.0, 5.0) * 3.0;
}

@fragment
fn fragment(in: VertexOutput, @builtin(front_facing) is_front: bool) -> FragmentOutput {
    var pbr = pbr_input_from_standard_material(in, is_front);
    let p = in.world_position.xyz;
    let N = normalize(in.world_normal);
    let road = g.tide.z > 0.5;
    let dpx = dpdx(p);
    let dpy = dpdy(p);
    let away = distance(p, view.world_position);

    var uv = p.xz;
    var w = in.color;
    if road {
        uv = in.uv;
        w = vec4(in.color.rgb, max(1.0 - in.color.r - in.color.g - in.color.b, 0.0));
    }
    let dx = dpdx(uv);
    let dy = dpdy(uv);
    let pdx = dpx.xz;
    let pdy = dpy.xz;
    // Broad patches, so nothing repeats at a glance
    // (leaning with height, or cliffs would show the same streak from top to bottom)
    let lean = vec2(0.72, -0.66) * select(1.0, smoothstep(0.6, 0.4, abs(N.y)), road);
    let q0 = p.xz + p.y * lean;
    let qdx = pdx + dpx.y * lean;
    let qdy = pdy + dpy.y * lean;
    let m1 = textureSampleGrad(bumps, bumps_s, q0 * 0.011, 1, qdx * 0.011, qdy * 0.011).xy;
    let m2 = textureSampleGrad(bumps, bumps_s, q0.yx * 0.047, 0, qdx * 0.047, qdy * 0.047).xy;
    let broad = clamp(0.5 + (m1.x - 0.5) * 1.1 + (m2.y - 0.5) * 0.8, 0.0, 1.0);
    if road {
        // Sand, snow or moss gathers along the edges
        let e = abs(in.color.a - 0.5) * 2.0;
        let blown = smoothstep(0.98 - 0.22 * g.tide.w, 1.12, e + (broad - 0.5) * 0.75);
        w = mix(w, vec4(0.0, 0.0, 0.0, 1.0), blown * g.tide.w);
    }

    var col = vec3(0.0);
    var bump = vec3(0.0);
    var rough = 0.0;
    var total = 0.0;
    var lit = vec3(0.0);
    // Along the surface, for bending the normal
    var T = vec3(1.0, 0.0, 0.0);
    var B = vec3(0.0, 0.0, -1.0);
    if road {
        let det = dx.x * dy.y - dx.y * dy.x;
        let s = select(-1.0, 1.0, det > 0.0);
        T = normalize((dpx * dy.y - dpy * dx.y) * s + vec3(1e-6, 0.0, 0.0));
        B = -normalize((dpy * dx.x - dpx * dy.x) * s + vec3(0.0, 0.0, 1e-6));
    }
    for (var i = 0; i < 4; i++) {
        if w[i] < 0.015 {
            continue;
        }
        var l: Layer;
        var n = vec3(0.0);
        if i == 2 && !road {
            // Cliffs are textured from the side
            let a = pow(abs(N), vec3(5.0));
            let k = a / (a.x + a.y + a.z);
            l = Layer(vec3(0.0), vec2(0.0), 0.0);
            if k.x > 0.04 {
                let q = pick(i, vec2(p.z, -p.y), vec2(dpx.z, -dpx.y), vec2(dpy.z, -dpy.y));
                l.col += q.col * k.x; l.rough += q.rough * k.x;
                n += vec3(0.0, q.n.y, q.n.x) * k.x;
            }
            if k.y > 0.04 {
                let q = pick(i, p.xz, pdx, pdy);
                l.col += q.col * k.y; l.rough += q.rough * k.y;
                n += vec3(q.n.x, 0.0, -q.n.y) * k.y;
            }
            if k.z > 0.04 {
                let q = pick(i, vec2(p.x, -p.y), vec2(dpx.x, -dpx.y), vec2(dpy.x, -dpy.y));
                l.col += q.col * k.z; l.rough += q.rough * k.z;
                n += vec3(q.n.x, q.n.y, 0.0) * k.z;
            }
        } else {
            if road && i == 1 {
                // Boards lie across the way
                l = pick(i, uv.yx, dx.yx, dy.yx);
                n = T * l.n.y + B * l.n.x;
            } else {
                l = pick(i, uv, dx, dy);
                n = T * l.n.x + B * l.n.y;
            }
        }
        // The rougher surface pokes through where two meet
        let k = pow(w[i], 1.5) * (0.25 + l.col.g * l.col.g);
        let tint = mix(g.tint[i].rgb, g.tint2[i].rgb, smoothstep(0.25, 0.75, broad));
        var c = tint * l.col;
        // Deeper joints between the setts, and no two quite alike
        c *= mix(1.0, mix(0.45, 1.12, smoothstep(0.2, 0.62, l.col.g)), g.joint[i]);
        if i == 2 && !road && g.extra.x > 0.0 {
            // Bands laid down one over another
            let y = p.y * 0.34 + (broad - 0.5) * 2.4 + (m2.x - 0.5) * 0.7;
            let a = fract(sin(floor(y) * 12.9898) * 43758.547);
            let b = fract(sin((floor(y) + 1.0) * 12.9898) * 43758.547);
            let band = mix(a, b, smoothstep(0.72, 1.0, fract(y)));
            let side = 1.0 - smoothstep(0.75, 0.95, N.y);
            c *= mix(vec3(1.0), mix(vec3(0.66, 0.55, 0.52), vec3(1.42, 1.34, 1.2), band), g.extra.x * side);
        }
        if g.glow[i] > 0.0 {
            // Molten light in the cracks, breathing slowly
            let heat = smoothstep(0.80, 0.42, l.col.g) * smoothstep(0.35, 0.75, broad + 0.16 * sin(globals.time * 0.6 + p.x * 0.09 + p.z * 0.07));
            lit += g.tint2[i].rgb * heat * g.glow[i] * k;
        } else if g.glow[i] < 0.0 {
            // Pulses that run along the raised parts
            let run = pow(0.5 + 0.5 * sin((p.x + p.z) * 0.16 - globals.time * 2.2 + broad * 9.0), 8.0);
            let up = smoothstep(1.1, 1.6, l.col.g);
            lit -= g.tint2[i].rgb * up * (0.30 + run) * g.glow[i] * k;
            c = mix(c, g.tint2[i].rgb, up);
        }
        if road && i == 0 && g.extra.y > 0.0 {
            // Lanes that light up
            let u = in.color.a;
            let aa = fwidth(u) + 0.001;
            let lane = smoothstep(0.005 + aa, 0.005 - aa, abs(abs(u - 0.5) - 0.1667)) * step(fract(uv.y / 8.0), 0.5);
            c = mix(c, g.dash.rgb, lane);
            lit += g.dash.rgb * lane * g.extra.y * k;
        } else if road && i == 0 && g.dash.a > 0.0 {
            // Painted lines, chipped by the grain of the asphalt
            let u = in.color.a;
            let aa = fwidth(u) + 0.0015;
            let side = smoothstep(0.012 + aa, 0.012 - aa, abs(abs(u - 0.5) - 0.452));
            let mid = smoothstep(0.009 + aa, 0.009 - aa, abs(u - 0.5)) * step(fract(uv.y / 8.0), 0.5);
            let chip = smoothstep(0.55, 0.85, l.col.g + (broad - 0.35) * 0.5);
            c = mix(c, g.line.rgb, side * chip);
            c = mix(c, g.dash.rgb, mid * chip);
            // Darker where everybody drives
            let line = smoothstep(0.26, 0.05, abs(abs(u - 0.5) - 0.2));
            c *= 1.0 - 0.16 * line * broad;
        }
        col += c * k;
        bump += n * k;
        rough += l.rough * k;
        total += k;
    }
    // Models of rock carry their own shade: their weights add up to less than one
    let shade = select(min(w.x + w.y + w.z + w.a, 1.0), 1.0, road);
    let inv = 1.0 / max(total, 1e-4);
    col *= inv;
    rough *= inv * g.extra.z;
    lit *= inv;
    bump *= inv * smoothstep(140.0, 25.0, away);

    let map = textureSampleLevel(area, area_s, (p.xz - g.area.xy) * g.area.z, 0.0).xy;
    let open = mix(0.42, 1.0, map.y);
    var wet = 0.0;
    if g.tide.y > 0.5 {
        let t = globals.time;
        let swash = g.tide.x + 0.10 * sin(t * 0.7 + p.x * 0.05 + p.z * 0.04) + (m2.x - 0.5) * 0.16;
        let over = p.y - swash;
        wet = smoothstep(0.95, 0.08, over + (broad - 0.5) * 0.5) * mix(0.55, 1.0, smoothstep(0.5, 0.8, N.y));
        if over < 0.0 {
            let deep = min(-over, 6.0);
            col *= 1.0 + caustic(p.xz * 0.9, t * 1.1) * 0.75 * smoothstep(0.0, 0.35, deep) * exp(-deep * 0.4) * smoothstep(90.0, 30.0, away);
        }
    }
    col *= mix(1.0, 0.58, wet);
    pbr.N = normalize(N + bump * mix(0.85, 0.3, wet));
    pbr.material.base_color = vec4(col * mix(1.0, open, 0.55) * mix(1.0, shade, 0.5), 1.0);
    pbr.material.perceptual_roughness = clamp(mix(rough, 0.16, wet * 0.9), 0.08, 1.0);
    pbr.material.reflectance = vec3(mix(0.25, 0.5, wet));
    pbr.material.metallic = g.extra.w;
    pbr.diffuse_occlusion = vec3(open * mix(0.35, 1.0, shade));

    var out: FragmentOutput;
    out.color = apply_pbr_lighting(pbr);
    out.color = vec4(out.color.rgb + lit, out.color.a);
    out.color = main_pass_post_lighting_processing(pbr, out.color);
    // `view::apply_look` marks frames whose reflections are traced: tell that pass how strong they are here
    @if(DISTANCE_FOG)
    if bevy_pbr::render::mesh_view_bindings::fog.directional_light_exponent > 14.5 {
        let smooth_ = pow(clamp(1.12 - pbr.material.perceptual_roughness * 1.3, 0.0, 1.0), 2.0);
        let f0 = mix(0.045, 0.55, pbr.material.metallic);
        let edge = pow(1.0 - clamp(dot(N, pbr.V), 0.0, 1.0), 5.0);
        out.color.a = -smooth_ * (f0 + (1.0 - f0) * edge) * smoothstep(0.55, 0.9, N.y);
    }
    return out;
}
