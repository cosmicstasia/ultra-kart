// Every Blender model uses this. The first UV holds (roughness, finish code):
// 0-100 metal percent, 110 kart paint, 120 kart trim, 130 wheel rims, 135 skin, 140 fur, 145 cloth,
// 200 glow, 240 haze.
import bevy_pbr::render::{
    mesh_functions,
    mesh_view_bindings::{view, globals},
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
    } else if kind == 18 {
        // Brickwork, pointed in trim
        let b = brick(vec2(q.x * 4.0, q.y * 8.6));
        return max(smoothstep(0.455 - w * 4.0, 0.455 + w * 4.0, abs(b.x)), smoothstep(0.41 - w * 8.6, 0.41 + w * 8.6, abs(b.y)));
    } else if kind == 19 {
        // Plaid: broad and narrow stripes both ways, darker where they cross
        let g = abs(fract(q * 3.1) - 0.5);
        let e = w * 3.1;
        let broad = smoothstep(vec2(0.17 + e), vec2(0.17 - e), g);
        let fine = smoothstep(vec2(0.028 + e), vec2(0.028 - e), abs(g - 0.34));
        return min(dot(broad, vec2(0.38)) + max(fine.x, fine.y) * 0.75, 1.0);
    } else if kind == 20 {
        // Rays rising from low on the flank
        let d = q - vec2(0.05, 0.02);
        let s = abs(fract(atan2(d.y, d.x) * 2.8647889) - 0.5) - 0.25;
        let e = w * 0.5 / max(length(d), 0.05);
        return smoothstep(-e * 1.6, e * 1.6, s);
    } else if kind == 21 {
        // Dazzle: slabs of stripes that disagree about which way they run
        let g = vec2(q.x * 1.9 + q.y * 0.9, q.y * 2.3 - q.x * 0.55);
        let c = floor(g);
        let f = fract(g);
        let k = hash(c + select(0.0, 17.0, f.x + f.y > 1.0));
        let a = k * 3.14159;
        let t = 5.0 + 5.0 * fract(k * 9.1);
        let s = abs(fract(dot(q, vec2(cos(a), sin(a))) * t) - 0.5) - 0.25;
        return smoothstep(-w * t, w * t, s);
    } else if kind == 22 {
        // Comets streaming back from the nose
        let b = brick(vec2(q.x * 1.7, q.y * 6.4));
        let jog = (hash(b.zw) - 0.5) * 0.5;
        let d = vec2((b.x - jog * 0.4 + 0.28) / 1.7, b.y / 6.4);
        let back = clamp(d.x / 0.34, 0.0, 1.0);
        let tail = smoothstep(w, -w, abs(d.y) - 0.024 * (1.0 - back)) * step(0.0, d.x) * step(d.x, 0.34);
        return max(smoothstep(w, -w, length(d) - 0.036), tail * (1.0 - 0.45 * back));
    } else if kind == 23 {
        // A web spun from behind the door
        let d = q - vec2(0.28, 0.10);
        let a = atan2(d.y, d.x) * 2.2281692;
        let f = abs(fract(a) - 0.5);
        let r = length(d);
        let spoke = (0.5 - f) * r / 2.2281692;
        // Threads sag between the spokes
        let ring = abs(fract(r * (6.2 + 2.2 * (0.25 - f * f) * 4.0 * 0.35)) - 0.5) / 6.2;
        return max(smoothstep(0.006 + w, 0.006 - w, spoke), smoothstep(0.006 + w, 0.006 - w, ring));
    }
    return 0.0;
}

fn hash3(p: vec3<f32>) -> f32 {
    var q = fract(p * 0.1031);
    q += dot(q, q.zyx + 31.32);
    return fract((q.x + q.y) * q.z);
}
fn noise3(p: vec3<f32>) -> f32 {
    let i = floor(p);
    let f = p - i;
    let u = f * f * (3.0 - 2.0 * f);
    let e = vec2(0.0, 1.0);
    return mix(
        mix(mix(hash3(i), hash3(i + e.yxx), u.x), mix(hash3(i + e.xyx), hash3(i + e.yyx), u.x), u.y),
        mix(mix(hash3(i + e.xxy), hash3(i + e.yxy), u.x), mix(hash3(i + e.xyy), hash3(i + e.yyy), u.x), u.y), u.z);
}
// Height of the nap at `p`: fur is combed down and back, cloth is woven.
fn nap(fur: bool, p: vec3<f32>) -> f32 {
    if fur {
        let comb = vec3(0.0, -0.64, 0.768);
        let q = p - comb * dot(p, comb) * 0.86;
        return noise3(q * 105.0) * 0.65 + noise3(q * 230.0 + 9.0) * 0.35;
    }
    let q = p * 420.0;
    return 0.5 + 0.25 * (sin(q.x + q.z) * sin(q.y) + sin(q.y + q.z) * sin(q.x));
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
    if code > 132.0 {
        // Living things and their clothes
        pbr.material.metallic = 0.0;
        let away = distance(in.world_position.xyz, view.world_position);
        let fur = code > 137.0 && code < 142.0;
        let near = smoothstep(select(6.0, 10.0, fur), 2.0, away);
        if code > 137.0 && near > 0.01 {
            let m = mesh_functions::get_local_from_world(in.instance_index);
            let p = (m * in.world_position).xyz;
            let dx = dpdx(in.world_position.xyz);
            let dy = dpdy(in.world_position.xyz);
            let h = nap(fur, p);
            let hx = nap(fur, p + (m * vec4(dx, 0.0)).xyz) - h;
            let hy = nap(fur, p + (m * vec4(dy, 0.0)).xyz) - h;
            let r1 = cross(dy, pbr.N);
            let r2 = cross(pbr.N, dx);
            let det = dot(dx, r1);
            let g = sign(det) * (hx * r1 + hy * r2) * select(0.0012, 0.0045, fur) * near;
            pbr.N = normalize(abs(det) * pbr.N - g);
            pbr.material.base_color = vec4(pbr.material.base_color.rgb * (1.0 + (h - 0.5) * near * select(0.12, 0.34, fur)), alpha);
        }
        // A touch of fill keeps faces readable with the sun behind them
        pbr.material.emissive = vec4(pbr.material.base_color.rgb * 0.05 * (0.35 + 0.65 * max(dot(pbr.N, pbr.V), 0.0)), 0.0);
        out.color = apply_pbr_lighting(pbr);
        // Light catches in the nap round the edges, and glows a little through skin
        let edge = 1.0 - max(dot(pbr.N, pbr.V), 0.0);
        let soft = pow(edge, 2.6);
        let k = select(select(0.55, 0.9, fur), 0.32, code < 137.0);
        out.color = vec4(out.color.rgb * (1.0 + k * soft), out.color.a);
        out.color = main_pass_post_lighting_processing(pbr, out.color);
        return out;
    }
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
                pbr.material.emissive = vec4(in.color.rgb * c * 0.3, 0.0);
                pbr.material.reflectance = vec3(0.1);
                pbr.material.perceptual_roughness = 0.7;
            } else if finish > 11 {
                let m = mesh_functions::get_local_from_world(in.instance_index);
                let p = (m * in.world_position).xyz;
                let far = smoothstep(26.0, 7.0, distance(in.world_position.xyz, view.world_position));
                let edge = 1.0 - facing;
                if finish == 12 {
                    // Frost: ferns of ice creeping in from the edges over cold paint
                    let bend = vec3(noise3(p * 6.0), noise3(p * 6.0 + 5.0), noise3(p * 6.0 + 11.0)) * 0.35;
                    let fern = 1.0 - smoothstep(0.0, 0.16, abs(noise3((p + bend) * 15.0) - 0.5));
                    let fine = 1.0 - smoothstep(0.0, 0.2, abs(noise3((p + bend) * 41.0) - 0.5));
                    let ice = clamp(0.22 + 0.55 * fern + 0.35 * fine * far + 0.8 * edge * edge, 0.0, 1.0);
                    c = mix(c * vec3(0.62, 0.8, 1.0), vec3(0.80, 0.93, 1.0), ice * 0.82);
                    pbr.material.perceptual_roughness = mix(0.12, 0.42, ice);
                    pbr.material.metallic = 0.15;
                } else if finish == 13 {
                    // Lava: black crust, with the paint colour molten in the cracks
                    let bend = vec3(noise3(p * 4.0), noise3(p * 4.0 + 7.0), noise3(p * 4.0 + 3.0));
                    let q3 = p * 5.5 + bend * 1.6;
                    let crack = min(abs(noise3(q3) - 0.5), abs(noise3(q3 * 1.9 + 4.0) - 0.5) * 1.6);
                    let beat = 0.72 + 0.28 * sin(globals.time * 1.7 + noise3(p * 3.0) * 9.0);
                    let melt = smoothstep(0.085, 0.01, crack);
                    let hot = c * c / max(max(c.r, max(c.g, c.b)), 0.05);
                    let core = mix(hot, vec3(1.0, 0.86, 0.45), smoothstep(0.03, 0.0, crack) * 0.55);
                    pbr.material.emissive = vec4(in.color.rgb * core * (melt * 1.7 + smoothstep(0.2, 0.02, crack) * 0.18) * beat, 0.0);
                    c = mix(vec3(0.035, 0.03, 0.032) * (0.6 + noise3(p * 60.0) * far), hot, melt);
                    pbr.material.perceptual_roughness = 0.72;
                } else if finish == 14 {
                    // Galaxy: looks deeper than the bodywork it is on
                    let deep = p - normalize((m * vec4(pbr.V, 0.0)).xyz) * 0.22;
                    let a = noise3(deep * 2.6 + 3.0) * 0.6 + noise3(deep * 6.5) * 0.4;
                    let b = noise3(deep * 3.4 + 19.0);
                    let dust = c * smoothstep(0.42, 0.78, a) * 0.85 + l.trim.rgb * smoothstep(0.55, 0.9, b) * 0.55;
                    let cell = floor(deep * 34.0);
                    let h = hash3(cell);
                    let near = length(fract(deep * 34.0) - 0.5);
                    let star = step(0.93, h) * smoothstep(0.42, 0.05, near) * (0.55 + 0.45 * sin(globals.time * (1.5 + 4.0 * fract(h * 77.0)) + h * 400.0));
                    pbr.material.emissive = vec4(in.color.rgb * (dust * 0.34 + vec3(0.9, 0.95, 1.0) * star * 2.6 * far), 0.0);
                    c = vec3(0.012, 0.012, 0.035) + dust * 0.3;
                    pbr.material.perceptual_roughness = 0.08;
                } else if finish == 15 {
                    // Aurora: slow curtains of light under dark lacquer
                    let t = globals.time * 0.35;
                    let sway = noise3(vec3(p.z * 1.7 + t, p.x * 1.4, t * 0.6)) * 2.2;
                    let fold = 0.5 + 0.5 * sin((p.z * 5.5 + sway * 3.2) + 0.8 * p.x);
                    let ray = 0.65 + 0.35 * noise(vec2((p.z + sway * 0.2) * 26.0, t));
                    let rise = smoothstep(0.05, 0.42, p.y) * (0.45 + 0.55 * smoothstep(1.3, 0.4, p.y));
                    let glow = mix(c, l.trim.rgb, smoothstep(0.38, 0.78, p.y + 0.12 * fold));
                    pbr.material.emissive = vec4(in.color.rgb * glow * (0.06 + 1.0 * fold * fold * ray * rise), 0.0);
                    c = c * 0.10;
                    pbr.material.perceptual_roughness = 0.12;
                } else if finish == 16 {
                    // Hologram: foil that throws a rainbow
                    let tile = floor(vec2(p.z, p.y - abs(p.x) * 0.9) * 9.0);
                    let hue = facing * 2.4 + p.z * 0.55 + p.y * 0.8 + 0.22 * hash(tile);
                    let rain = 0.55 + 0.45 * cos(6.28318 * (hue + vec3(0.0, 0.33, 0.67)));
                    c = mix(c, rain, 0.62) * 1.15;
                    pbr.material.metallic = 0.9;
                    pbr.material.perceptual_roughness = 0.2;
                } else {
                    // Solid gold. The colours are left as engraving
                    let lum = dot(c, vec3(0.3, 0.6, 0.1));
                    let paint = dot(l.paint.rgb, vec3(0.3, 0.6, 0.1));
                    let cut = clamp(abs(lum - paint) * 6.0, 0.0, 1.0);
                    c = mix(vec3(1.0, 0.52, 0.06), vec3(0.62, 0.24, 0.03), cut);
                    pbr.material.metallic = 0.85;
                    pbr.material.emissive = vec4(in.color.rgb * c * 0.10, 0.0);
                    pbr.material.perceptual_roughness = mix(0.13, 0.38, cut);
                }
            }
        }
        pbr.material.base_color = vec4(in.color.rgb * c, alpha);
    }
    out.color = apply_pbr_lighting(pbr);
    out.color = main_pass_post_lighting_processing(pbr, out.color);
    return out;
}
