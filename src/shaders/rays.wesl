// Reflections found by tracing rays. Ground says how strong a mirror it is with a negative alpha.
import bevy_render::view::View;

enable wgpu_ray_query;

const RAYS = 8;

struct Thing { first: u32, kind: u32, colours: array<vec4<f32>, 4> }
struct Air {
    sun: vec4<f32>,
    light: vec4<f32>,
    top: vec4<f32>,
    horizon: vec4<f32>,
    ground: vec4<f32>,
    fog: vec4<f32>,
    water: vec4<f32>,
}
@group(0) @binding(0) var picture: texture_2d<f32>;
@group(0) @binding(1) var depths: texture_depth_2d;
@group(0) @binding(2) var<uniform> view: View;
@group(0) @binding(3) var world: acceleration_structure;
@group(0) @binding(4) var<storage, read> triangles: array<vec2<u32>>;
@group(0) @binding(5) var<storage, read> things: array<Thing>;
@group(0) @binding(6) var<uniform> air: Air;

fn place(px: vec2<i32>, size: vec2<f32>) -> vec3<f32> {
    let d = max(textureLoad(depths, clamp(px, vec2(0), vec2<i32>(size) - 1), 0), 1e-7);
    let uv = (vec2<f32>(px) + 0.5) / size;
    let w = view.world_from_clip * vec4(uv.x * 2.0 - 1.0, 1.0 - uv.y * 2.0, d, 1.0);
    return w.xyz / w.w;
}

// Which way the surface faces, from whichever neighbours lie on it
fn facing(px: vec2<i32>, p: vec3<f32>, size: vec2<f32>) -> vec3<f32> {
    let l = p - place(px - vec2(1, 0), size);
    let r = place(px + vec2(1, 0), size) - p;
    let u = p - place(px - vec2(0, 1), size);
    let d = place(px + vec2(0, 1), size) - p;
    let x = select(r, l, dot(l, l) < dot(r, r));
    let y = select(d, u, dot(u, u) < dot(d, d));
    return normalize(cross(y, x));
}

fn sky(d: vec3<f32>) -> vec3<f32> {
    let up = mix(air.horizon.rgb, air.top.rgb, pow(clamp(d.y, 0.0, 1.0), 0.55));
    return mix(up, air.ground.rgb, smoothstep(0.0, -0.25, d.y));
}

// The light coming back along a ray, and how far it went. Below zero if it met only sky.
fn look(from0: vec3<f32>, d: vec3<f32>, away: f32) -> vec4<f32> {
    var q: ray_query;
    rayQueryInitialize(&q, world, RayDesc(RAY_FLAG_NONE, 0xffu, 0.01, 500.0, from0, d));
    while rayQueryProceed(&q) {}
    let hit = rayQueryGetCommittedIntersection(&q);
    if hit.kind == RAY_QUERY_INTERSECTION_NONE {
        return vec4(0.0, 0.0, 0.0, -1.0);
    }
    let thing = things[hit.instance_custom_data];
    let t = triangles[thing.first + hit.primitive_index];
    let raw = unpack4x8unorm(t.x);
    let face = unpack4x8unorm(t.y);
    let finish = t.y >> 24u;
    let m = hit.object_to_world;
    var n = normalize(mat3x3<f32>(m[0], m[1], m[2]) * (face.xyz * 2.0 - 1.0));
    n = select(n, -n, dot(n, d) > 0.0);
    var c = raw.rgb;
    var lit = vec3(0.0);
    if thing.kind == 1u {
        let last = max(1.0 - raw.r - raw.g - raw.b, 0.0);
        c = vec3(0.0);
        for (var i = 0; i < 4; i++) {
            let w = select(last, raw[i], i < 3);
            c += thing.colours[i].rgb * w;
            lit += thing.colours[i].rgb * w * thing.colours[i].a * 0.5;
        }
    } else if finish == 9u {
        lit = c * 8.0;
        c = vec3(0.0);
    } else if finish > 0u {
        c *= thing.colours[finish - 1u].rgb;
    }
    let p = from0 + d * hit.t;
    var sun = max(dot(n, air.sun.xyz), 0.0);
    if sun > 0.0 {
        // A second ray finds out whether it stands in the shade
        var s: ray_query;
        rayQueryInitialize(&s, world, RayDesc(RAY_FLAG_TERMINATE_ON_FIRST_HIT, 0xffu, 0.05, 300.0, p + n * 0.03, air.sun.xyz));
        while rayQueryProceed(&s) {}
        sun *= select(0.0, 1.0, rayQueryGetCommittedIntersection(&s).kind == RAY_QUERY_INTERSECTION_NONE);
    }
    c = c * (air.light.rgb * sun + sky(n) * air.ground.a) * view.exposure + lit;
    // The same haze as the rest of the picture
    let h = (hit.t + away) / air.water.w;
    return vec4(mix(air.fog.rgb, c, exp(-h * h * 3.9)), hit.t);
}

fn ripple(p: vec2<f32>, t: f32) -> vec2<f32> {
    var n = vec2(0.0);
    n += vec2(cos(p.x * 0.9 + p.y * 0.4 + t * 1.1), cos(p.y * 0.8 - p.x * 0.5 + t * 0.9)) * 0.5;
    n += vec2(cos(p.x * 2.3 - p.y * 1.7 + t * 1.9), cos(p.y * 2.6 + p.x * 1.2 - t * 1.6)) * 0.35;
    n += vec2(cos(p.x * 5.3 + p.y * 3.1 - t * 2.7), cos(p.y * 4.7 - p.x * 3.9 + t * 2.3)) * 0.2;
    return n;
}

@fragment
fn fragment(@builtin(position) at: vec4<f32>) -> @location(0) vec4<f32> {
    let px = vec2<i32>(at.xy);
    let was = textureLoad(picture, px, 0);
    let size = vec2<f32>(textureDimensions(depths));
    let eye = view.world_position;
    var p = place(px, size);
    var away = distance(p, eye);
    var strong = clamp(-was.a, 0.0, 1.0);
    var spread = 0.018;
    var n = vec3(0.0, 1.0, 0.0);
    let level = air.water.x;
    if air.water.y > 0.5 && eye.y > level && p.y < level - 0.03 {
        // Water is drawn over the sea bed without leaving a depth of its own
        let sunk = level - p.y;
        let d = (p - eye) / away;
        away = (eye.y - level) / max(-d.y, 1e-4);
        p = eye + d * away;
        n = normalize(vec3(ripple(p.xz, air.water.z) * 0.012 * smoothstep(160.0, 5.0, away), 1.0).xzy);
        spread = 0.014;
        strong = (0.03 + 0.97 * pow(1.0 - clamp(dot(n, -d), 0.0, 1.0), 5.0)) * smoothstep(0.0, 0.5, sunk);
    } else if strong > 0.004 {
        n = facing(px, p, size);
    }
    var c = was.rgb;
    if strong > 0.004 && away < 700.0 {
        // Several rays, spread by how rough the surface is: sharp close by, softer with distance
        let d = reflect((p - eye) / max(away, 1e-3), n);
        let side = normalize(cross(d, vec3(0.0, 1.0, 0.001)));
        let up = cross(side, d);
        let from0 = p + n * (0.02 + away * 0.0012);
        let grain = fract(52.9829189 * fract(dot(at.xy, vec2(0.06711056, 0.00583715))));
        var more = vec3(0.0);
        for (var i = 0; i < RAYS; i++) {
            let r = sqrt((f32(i) + grain) / f32(RAYS)) * spread;
            let a = f32(i) * 2.39996 + grain * 6.28318;
            var e = normalize(d + (side * cos(a) + up * sin(a)) * r);
            e = normalize(e + n * max(0.01 - dot(e, n), 0.0));
            let seen = look(from0, e, away);
            if seen.a > 0.0 {
                // The sky is already in the picture, so what stands before it takes its place
                more += min(seen.rgb, vec3(6.0)) - sky(e) * air.ground.a * view.exposure;
            }
        }
        c += strong * more / f32(RAYS);
    }
    return vec4(max(c, was.rgb * 0.25), 1.0);
}
