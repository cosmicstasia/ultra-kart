// Every Blender model uses this. The first UV holds (roughness, finish code):
// 0-100 metal percent, 110 kart paint, 120 kart trim, 130 wheel rims, 200 glow, 240 haze.
import bevy_pbr::render::{
    mesh_functions,
    mesh_view_bindings::view,
    pbr_fragment::pbr_input_from_standard_material,
    forward_io::{VertexOutput, FragmentOutput},
    pbr_functions::{apply_pbr_lighting, main_pass_post_lighting_processing},
};

struct Livery {
    paint: vec4<f32>,
    trim: vec4<f32>,
    // The last part is 1 for bare chrome
    rims: vec4<f32>,
    // x pattern, y finish
    style: vec4<f32>,
}
@group(constants::MATERIAL_BIND_GROUP) @binding(100) var<uniform> liveries: array<Livery, 9>;

fn hash(p: vec2<f32>) -> f32 {
    var q = fract(vec3(p.xyx) * 0.1031);
    q += dot(q, q.yzx + 33.33);
    return fract((q.x + q.y) * q.z);
}
fn band(x: f32, half: f32, w: f32) -> f32 {
    return smoothstep(half + w, half - w, abs(x));
}

fn noise(p: vec2<f32>) -> f32 {
    let i = floor(p);
    let f = p - i;
    let u = f * f * (3.0 - 2.0 * f);
    return mix(mix(hash(i), hash(i + vec2(1.0, 0.0)), u.x), mix(hash(i + vec2(0.0, 1.0)), hash(i + vec2(1.0, 1.0)), u.x), u.y);
}
// Which cell of an offset grid `q` is in, and where in it, -0.5 to 0.5.
fn brick(q: vec2<f32>) -> vec4<f32> {
    let row = floor(q.y);
    let x = q.x + 0.5 * (row - 2.0 * floor(row * 0.5));
    return vec4(fract(x) - 0.5, fract(q.y) - 0.5, floor(x), row);
}

// How much trim colour shows at `p`, in the model's own space (nose at -Z).
fn pattern(kind: i32, p: vec3<f32>, w: f32) -> f32 {
    if kind == 1 {
        // Racing stripes
        return band(abs(p.x) - 0.105, 0.05, w);
    } else if kind == 2 {
        // Flames licking back from the nose
        let a = atan2(p.y - 0.35, abs(p.x) + 0.02) * 1.9;
        let t = abs(fract(a) - 0.5) * 2.0;
        let reach = -0.75 + 0.75 * t * t + 0.16 * sin(a * 2.4 + 1.0);
        return smoothstep(reach + w * 2.0, reach - w * 2.0, p.z);
    } else if kind == 3 {
        // Chequers over the back half
        let q = vec2(p.x, p.z + p.y) * 6.5;
        let s = sin(q.x * 3.14159) * sin(q.y * 3.14159);
        return smoothstep(-w * 9.0, w * 9.0, s) * smoothstep(0.02 - w, 0.02 + w, p.z);
    } else if kind == 4 {
        // Two-tone with a swoosh
        let line = 0.44 + 0.10 * sin(p.z * 2.4 + 0.6);
        return smoothstep(line + w, line - w, p.y);
    } else if kind == 5 {
        // Lightning down each flank
        let zig = abs(fract(p.z * 1.7) - 0.5) * 0.32;
        return band(p.y - 0.36 - zig, 0.05, w);
    } else if kind == 6 {
        // Polka dots, offset row by row
        let q = vec2(p.z, p.y - abs(p.x) * 0.9) * 5.2;
        let row = floor(q.y);
        let c = vec2(fract(q.x + 0.5 * (row - 2.0 * floor(row * 0.5))) - 0.5, fract(q.y) - 0.5);
        return smoothstep(0.27 + w * 5.0, 0.27 - w * 5.0, length(c));
    }
    // The rest are drawn flat along the kart's side, and carry on over the top to the middle
    let q = vec2(p.z, p.y - abs(p.x) * 0.9);
    if kind == 7 {
        // Fade from nose to tail
        return smoothstep(-1.15, 0.45, p.z);
    } else if kind == 8 {
        // Camouflage
        let n = noise(q * 4.6) * 0.65 + noise(q * 9.7 + 7.0) * 0.35;
        return smoothstep(0.53 - w * 3.0, 0.53 + w * 3.0, n);
    } else if kind == 9 {
        // Tiger stripes, thinning out as they come down
        let s = abs(fract(p.z * 3.1 + 0.28 * noise(q * 5.0) + 0.3 * p.y) - 0.5) * 2.0;
        let fat = 0.52 * smoothstep(0.28, 0.72, p.y + 0.10 * noise(vec2(p.z * 7.0, 3.0)));
        return smoothstep(fat + w * 6.0, fat - w * 6.0, s) * step(0.001, fat);
    } else if kind == 10 {
        // Honeycomb
        let g = q * 6.5;
        let r = vec2(1.0, 1.7320508);
        let a = g - r * floor(g / r) - r * 0.5;
        let g2 = g - r * 0.5;
        let b = g2 - r * floor(g2 / r) - r * 0.5;
        let c = abs(select(b, a, dot(a, a) < dot(b, b)));
        return smoothstep(0.42 - w * 7.0, 0.42 + w * 7.0, max(c.x, dot(c, vec2(0.5, 0.8660254))));
    } else if kind == 11 {
        // Circuit board: a trace along or across every tile, and a pad on some
        let g = q * 7.0;
        let c = fract(g) - 0.5;
        let h = hash(floor(g));
        var d = select(abs(c.y), abs(c.x), h > 0.5);
        if h > 0.7 {
            d = min(d, abs(c.y));
        }
        let pad = abs(length(c) - 0.2) - 0.03;
        d = select(d - 0.05, min(max(d - 0.05, 0.2 - length(c)), pad), fract(h * 7.3) > 0.55);
        return smoothstep(w * 6.0, -w * 6.0, d);
    } else if kind == 12 {
        // Stars, each at its own angle
        let b = brick(q * 4.4);
        let a = atan2(b.x, b.y) + hash(b.zw) * 6.28;
        let k = abs(fract(a * 0.7957747) - 0.5) * 2.0;
        return smoothstep(w * 4.0, -w * 4.0, length(b.xy) - mix(0.15, 0.36, k * k));
    } else if kind == 13 {
        // Hearts
        let b = brick(q * 4.6);
        let c = vec2(abs(b.x), b.y + 0.04) * 3.1;
        let e = c.y - 0.75 * sqrt(max(c.x, 0.0));
        return smoothstep(w * 16.0, -w * 16.0, c.x * c.x + e * e - 0.62);
    } else if kind == 14 {
        // Rolling waves
        let s = fract((q.y + 0.045 * sin(p.z * 9.0)) * 5.5) - 0.5;
        return band(s, 0.2, w * 6.0);
    } else if kind == 15 {
        // Halftone dots that swell towards the tail
        let b = brick(q * 10.0);
        let r = 0.16 + 0.48 * smoothstep(-1.1, 0.8, p.z);
        return smoothstep(r + w * 9.0, r - w * 9.0, length(b.xy));
    } else if kind == 16 {
        // Pixels breaking up towards the nose
        return step(hash(floor(q * 14.0)), smoothstep(-1.4, 0.5, p.z));
    } else if kind == 17 {
        // Fish scales, edged in trim
        let b = brick(vec2(q.x * 6.0, q.y * 9.0));
        let d = length(vec2(b.x, (b.y - 0.5) * 0.62));
        return smoothstep(0.44 - w * 7.0, 0.44 + w * 7.0, d);
    }
    return 0.0;
}

@fragment
fn fragment(in: VertexOutput, @builtin(front_facing) is_front: bool) -> FragmentOutput {
    // Karts right up against the camera dissolve, so they never block the view
    @if(MAY_DISCARD)
    {
        let near = distance(in.world_position.xyz, view.world_position);
        let speck = fract(52.9829189 * fract(dot(floor(in.position.xy), vec2(0.06711056, 0.00583715))));
        if near < 3.0 && smoothstep(1.7, 3.0, near) < speck + 0.02 {
            discard;
        }
    }
    var pbr = pbr_input_from_standard_material(in, is_front);
    var out: FragmentOutput;
    let code = in.uv.y;
    let alpha = pbr.material.base_color.a;
    if code > 220.0 {
        // Light in the air: adds, and hides nothing
        // but fades close by, so that driving through it does not dazzle
        let near = distance(in.world_position.xyz, view.world_position);
        out.color = vec4(in.color.rgb * smoothstep(4.0, 17.0, near), 0.0);
        return out;
    }
    if code > 150.0 {
        out.color = vec4(in.color.rgb * in.uv.x * 12.0, alpha);
        return out;
    }
    pbr.material.perceptual_roughness = max(in.uv.x, 0.045);
    pbr.material.metallic = min(code, 100.0) * 0.01;
    if code > 105.0 {
        let l = liveries[mesh_functions::get_tag(in.instance_index)];
        var c = l.trim.rgb;
        if code > 125.0 {
            // Wheels: chrome, or a bright coloured metal
            c = l.rims.rgb;
            pbr.material.metallic = mix(0.45, 1.0, l.rims.a);
            pbr.material.base_color = vec4(in.color.rgb * c, alpha);
            out.color = apply_pbr_lighting(pbr);
            out.color = main_pass_post_lighting_processing(pbr, out.color);
            return out;
        }
        if code < 115.0 {
            c = l.paint.rgb;
            let kind = i32(l.style.x + 0.5);
            if kind > 0 {
                let p = (mesh_functions::get_local_from_world(in.instance_index) * in.world_position).xyz;
                let w = 0.004 + 0.0007 * distance(in.world_position.xyz, view.world_position);
                c = mix(c, l.trim.rgb, pattern(kind, p, w));
            }
        }
        pbr.material.metallic = 0.0;
        // Suits are cloth and keep their own roughness
        if in.uv.x < 0.5 {
            let finish = i32(l.style.y + 0.5);
            let facing = max(dot(pbr.N, pbr.V), 0.0);
            if finish == 1 {
                pbr.material.metallic = 0.8;
                pbr.material.perceptual_roughness = 0.3;
            } else if finish == 2 {
                pbr.material.perceptual_roughness = 0.8;
                pbr.material.reflectance = vec3(0.25);
            } else if finish == 3 {
                pbr.material.metallic = 1.0;
                pbr.material.perceptual_roughness = 0.08;
                c = mix(c, vec3(0.95), 0.35);
            } else if finish == 4 {
                // Pearl shifts hue towards the edges
                c = mix(c, c.gbr * 0.8 + 0.2, pow(1.0 - facing, 1.6) * 0.85);
                pbr.material.metallic = 0.35;
            } else if finish == 5 {
                // Glitter flecks
                let p = (mesh_functions::get_local_from_world(in.instance_index) * in.world_position).xyz * 95.0;
                let h = hash(floor(p.xz) + floor(p.y) * 7.3);
                pbr.N = normalize(pbr.N + (vec3(h, hash(vec2(h, p.y)), fract(h * 31.7)) - 0.5) * 0.55);
                pbr.material.metallic = 0.7;
                pbr.material.perceptual_roughness = 0.32;
            } else if finish == 6 {
                pbr.material.perceptual_roughness = 0.42;
            } else if finish == 7 {
                // Candy: deep colour under thick lacquer, darker towards the edges
                c = c * mix(0.35, 1.25, facing);
                pbr.material.metallic = 0.6;
                pbr.material.perceptual_roughness = 0.12;
            } else if finish == 8 {
                // Carbon fibre weave showing through the colour
                let p = (mesh_functions::get_local_from_world(in.instance_index) * in.world_position).xyz;
                let q = vec2(p.z, p.y - abs(p.x) * 0.9) * 26.0;
                let over = step(0.5, fract((floor(q.x) + floor(q.y)) * 0.5));
                let f = select(fract(q.x), fract(q.y), over > 0.5) - 0.5;
                let far = smoothstep(16.0, 5.0, distance(in.world_position.xyz, view.world_position));
                c = c * mix(0.42, mix(0.18, 0.62, over) * (1.0 - 2.4 * f * f), far);
                pbr.material.perceptual_roughness = 0.2;
            } else if finish == 9 {
                // Brushed metal, with the grain running front to back
                let p = (mesh_functions::get_local_from_world(in.instance_index) * in.world_position).xyz;
                let grain = noise(vec2(p.z * 5.0, (p.y + p.x) * 170.0)) - 0.5;
                pbr.N = normalize(pbr.N + vec3(grain * 0.14, grain * 0.14, 0.0));
                c *= 1.0 + grain * 0.35;
                pbr.material.metallic = 0.9;
                pbr.material.perceptual_roughness = 0.38;
            } else if finish == 10 {
                // Chameleon: paint face on, trim edge on
                c = mix(c, l.trim.rgb, smoothstep(0.75, 0.2, facing));
                pbr.material.metallic = 0.6;
                pbr.material.perceptual_roughness = 0.22;
            } else if finish == 11 {
                // Neon paint gives off a little light of its own
                c = c * c / max(max(c.r, max(c.g, c.b)), 0.05);
                pbr.material.emissive = vec4(in.color.rgb * c * 0.8, 1.0);
                pbr.material.reflectance = vec3(0.1);
                pbr.material.perceptual_roughness = 0.7;
            }
        }
        pbr.material.base_color = vec4(in.color.rgb * c, alpha);
    }
    out.color = apply_pbr_lighting(pbr);
    out.color = main_pass_post_lighting_processing(pbr, out.color);
    return out;
}
