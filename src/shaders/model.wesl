// Every Blender model uses this. The first UV holds (roughness, finish code):
// 0-100 metal percent, 110 kart paint, 120 kart trim, 200 glow.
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
        let q = vec2(p.z, p.y + abs(p.x) * 0.9) * 5.2;
        let row = floor(q.y);
        let c = vec2(fract(q.x + 0.5 * (row - 2.0 * floor(row * 0.5))) - 0.5, fract(q.y) - 0.5);
        return smoothstep(0.27 + w * 5.0, 0.27 - w * 5.0, length(c));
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
    if code > 150.0 {
        out.color = vec4(in.color.rgb * in.uv.x * 12.0, alpha);
        return out;
    }
    pbr.material.perceptual_roughness = max(in.uv.x, 0.045);
    pbr.material.metallic = min(code, 100.0) * 0.01;
    if code > 105.0 {
        let l = liveries[mesh_functions::get_tag(in.instance_index)];
        var c = l.trim.rgb;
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
            }
        }
        pbr.material.base_color = vec4(in.color.rgb * c, alpha);
    }
    out.color = apply_pbr_lighting(pbr);
    out.color = main_pass_post_lighting_processing(pbr, out.color);
    return out;
}
