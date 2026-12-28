//! Mesh builder for roads, terrain and effects, and the home of loaded Blender models.
use bevy::{
    asset::RenderAssetUsages,
    mesh::{Indices, PrimitiveTopology},
    prelude::*,
};
use std::f32::consts::{PI, TAU};

pub type Col = [f32; 4];

#[derive(Default, Clone)]
pub struct Mb {
    pub pos: Vec<[f32; 3]>,
    pub nor: Vec<[f32; 3]>,
    pub uv: Vec<[f32; 2]>,
    pub col: Vec<Col>,
    pub idx: Vec<u32>,
}

impl Mb {
    pub fn new() -> Self {
        Self::default()
    }
    pub fn len(&self) -> usize {
        self.pos.len()
    }
    pub fn vert(&mut self, p: Vec3, n: Vec3, uv: [f32; 2], c: Col) -> u32 {
        self.pos.push(p.into());
        self.nor.push(n.normalize_or(Vec3::Y).into());
        self.uv.push(uv);
        self.col.push(c);
        self.pos.len() as u32 - 1
    }
    /// Grid of (rows+1)*(cols+1) vertices already pushed starting at `base`.
    fn grid(&mut self, base: u32, rows: u32, cols: u32, flip: bool) {
        for r in 0..rows {
            for c in 0..cols {
                let a = base + r * (cols + 1) + c;
                let (b, d, e) = (a + 1, a + cols + 1, a + cols + 2);
                if flip {
                    self.idx.extend([a, d, b, b, d, e]);
                } else {
                    self.idx.extend([a, b, d, b, e, d]);
                }
            }
        }
    }

    /// Superellipsoid: exponent 1 is a sphere, towards 0 is a rounded box.
    pub fn sq(&mut self, c: Vec3, r: Vec3, e: (f32, f32), rot: Quat, col: Col, seg: u32) -> &mut Self {
        let p = |v: f32, e: f32| v.signum() * v.abs().powf(e);
        let base = self.len() as u32;
        let rows = (seg / 2).max(4);
        for i in 0..=rows {
            let v = -PI / 2. + PI * i as f32 / rows as f32;
            let (sv, cv) = v.sin_cos();
            for j in 0..=seg {
                let u = TAU * j as f32 / seg as f32;
                let (su, cu) = u.sin_cos();
                let cv0 = cv.max(0.);
                let q = Vec3::new(p(cv0, e.0) * p(cu, e.1), p(sv, e.0), p(cv0, e.0) * p(su, e.1));
                let cn = cv0.max(1e-3);
                let n = Vec3::new(
                    p(cn, 2. - e.0) * p(cu, 2. - e.1) / r.x,
                    p(sv, 2. - e.0) / r.y,
                    p(cn, 2. - e.0) * p(su, 2. - e.1) / r.z,
                );
                self.vert(c + rot * (q * r), rot * n, [j as f32 / seg as f32, i as f32 / rows as f32], col);
            }
        }
        self.grid(base, rows, seg, true);
        self
    }

    /// Swept tube through points with a radius at each point.
    pub fn tube(&mut self, pts: &[Vec3], rad: &[f32], col: Col, sides: u32) -> &mut Self {
        let base = self.len() as u32;
        let mut up = Vec3::Y;
        for i in 0..pts.len() {
            let t = (pts[(i + 1).min(pts.len() - 1)] - pts[i.saturating_sub(1)]).normalize_or(Vec3::Y);
            if t.dot(up).abs() > 0.95 {
                up = Vec3::X;
            }
            let x = up.cross(t).normalize_or(Vec3::X);
            let y = t.cross(x);
            up = y;
            for j in 0..=sides {
                let a = TAU * j as f32 / sides as f32;
                let n = x * a.cos() + y * a.sin();
                self.vert(pts[i] + n * rad[i.min(rad.len() - 1)], n, [j as f32 / sides as f32, i as f32], col);
            }
        }
        self.grid(base, pts.len() as u32 - 1, sides, false);
        for (i, s) in [(0usize, -1f32), (pts.len() - 1, 1.)] {
            let r = rad[i.min(rad.len() - 1)];
            if r < 0.005 {
                continue;
            }
            let n = (pts[(i + 1).min(pts.len() - 1)] - pts[i.saturating_sub(1)]).normalize_or(Vec3::Y) * s;
            let c = self.vert(pts[i], n, [0.5, 0.5], col);
            let ring = base + i as u32 * (sides + 1);
            let first = self.len() as u32;
            for j in 0..=sides {
                let p = Vec3::from(self.pos[(ring + j) as usize]);
                self.vert(p, n, [0., 0.], col);
            }
            for j in 0..sides {
                if s > 0. {
                    self.idx.extend([c, first + j, first + j + 1]);
                } else {
                    self.idx.extend([c, first + j + 1, first + j]);
                }
            }
        }
        self
    }
    pub fn cyl(&mut self, a: Vec3, b: Vec3, r: f32, col: Col, sides: u32) -> &mut Self {
        self.tube(&[a, b], &[r], col, sides)
    }
    pub fn torus(&mut self, c: Vec3, rot: Quat, big: f32, small: Vec2, sharp: f32, col: Col, seg: (u32, u32)) -> &mut Self {
        let p = |v: f32, e: f32| v.signum() * v.abs().powf(e);
        let base = self.len() as u32;
        for i in 0..=seg.0 {
            let (s, k) = (TAU * i as f32 / seg.0 as f32).sin_cos();
            let out = Vec3::new(k, 0., s);
            for j in 0..=seg.1 {
                let (sb, cb) = (TAU * j as f32 / seg.1 as f32).sin_cos();
                let q = out * (big + small.x * p(cb, sharp)) + Vec3::Y * small.y * p(sb, sharp);
                let n = out * p(cb, 2. - sharp) + Vec3::Y * p(sb, 2. - sharp);
                self.vert(c + rot * q, rot * n, [i as f32 / seg.0 as f32 * 8., j as f32 / seg.1 as f32], col);
            }
        }
        self.grid(base, seg.0, seg.1, false);
        self
    }

    /// Flat quad, counter-clockwise when seen from the front.
    pub fn quad(&mut self, q: [Vec3; 4], uv: [[f32; 2]; 4], col: Col) -> &mut Self {
        let n = (q[1] - q[0]).cross(q[3] - q[0]);
        let n = if n.length_squared() < 1e-9 { (q[2] - q[1]).cross(q[3] - q[1]) } else { n };
        let b = self.len() as u32;
        for k in 0..4 {
            self.vert(q[k], n, uv[k], col);
        }
        self.idx.extend([b, b + 1, b + 2, b, b + 2, b + 3]);
        self
    }
    /// Hard-edged box.
    pub fn cube(&mut self, c: Vec3, h: Vec3, rot: Quat, col: Col) -> &mut Self {
        for (n, u) in [
            (Vec3::X, Vec3::NEG_Z),
            (Vec3::NEG_X, Vec3::Z),
            (Vec3::Y, Vec3::X),
            (Vec3::NEG_Y, Vec3::NEG_X),
            (Vec3::Z, Vec3::X),
            (Vec3::NEG_Z, Vec3::NEG_X),
        ] {
            let v = n.cross(u);
            let (us, vs) = ((u.abs() * h).element_sum() * 2., (v.abs() * h).element_sum() * 2.);
            let f = |a: f32, b: f32| c + rot * ((n + u * a + v * b) * h);
            self.quad(
                [f(-1., -1.), f(1., -1.), f(1., 1.), f(-1., 1.)],
                [[0., vs], [us, vs], [us, 0.], [0., 0.]],
                col,
            );
        }
        self
    }
    /// Move vertices from `start` on through `f`, then rebuild smooth normals.
    pub fn deform(&mut self, start: usize, f: impl Fn(Vec3) -> Vec3) -> &mut Self {
        for p in &mut self.pos[start..] {
            *p = f(Vec3::from(*p)).into();
        }
        self.smooth_normals(start);
        self
    }
    pub fn smooth_normals(&mut self, start: usize) {
        use std::collections::HashMap;
        let key = |p: [f32; 3]| p.map(|v| (v * 2000.).round() as i32);
        let mut acc: HashMap<[i32; 3], Vec3> = HashMap::new();
        for t in self.idx.chunks(3) {
            if (t[0] as usize) < start {
                continue;
            }
            let [a, b, c] = [t[0], t[1], t[2]].map(|i| Vec3::from(self.pos[i as usize]));
            let n = (b - a).cross(c - a);
            for i in t {
                *acc.entry(key(self.pos[*i as usize])).or_default() += n;
            }
        }
        for i in start..self.pos.len() {
            if let Some(n) = acc.get(&key(self.pos[i])) {
                self.nor[i] = n.normalize_or(Vec3::Y).into();
            }
        }
    }
    pub fn tint(&mut self, start: usize, f: impl Fn(Vec3, Vec3, Col) -> Col) -> &mut Self {
        for i in start..self.pos.len() {
            self.col[i] = f(self.pos[i].into(), self.nor[i].into(), self.col[i]);
        }
        self
    }
    pub fn mesh(self) -> Mesh {
        Mesh::new(PrimitiveTopology::TriangleList, RenderAssetUsages::default())
            .with_inserted_attribute(Mesh::ATTRIBUTE_POSITION, self.pos)
            .with_inserted_attribute(Mesh::ATTRIBUTE_NORMAL, self.nor)
            .with_inserted_attribute(Mesh::ATTRIBUTE_UV_0, self.uv)
            .with_inserted_attribute(Mesh::ATTRIBUTE_COLOR, self.col)
            .with_inserted_indices(Indices::U32(self.idx))
    }
    /// Half-size vertices for the graphics card, kept there only.
    pub fn packed(self) -> Mesh {
        use bevy::mesh::{AttributeQuantization, MeshAttributeCompressionFlags as F, MeshCompressionArgs};
        let args = MeshCompressionArgs {
            compress_indices: true,
            // Half floats, since glowing colours go past 1
            quantize_attributes: vec![(Mesh::ATTRIBUTE_COLOR.id, AttributeQuantization::Float16)].into(),
            // Bevy 0.20 draws nothing when positions or UVs are packed as well
            compress_attributes: F::COMPRESS_NORMAL,
        };
        let mut m = self.mesh().compressed_mesh(&args).unwrap_or_else(|(m, _)| m);
        m.asset_usage = RenderAssetUsages::RENDER_WORLD;
        m
    }
    /// Append another model, moved by `t`.
    pub fn add(&mut self, o: &Mb, t: &Transform) -> &mut Self {
        let b = self.len() as u32;
        self.pos.extend(o.pos.iter().map(|p| t.transform_point((*p).into()).to_array()));
        self.nor.extend(o.nor.iter().map(|n| (t.rotation * (Vec3::from(*n) / t.scale)).normalize_or(Vec3::Y).to_array()));
        self.uv.extend(&o.uv);
        self.col.extend(&o.col);
        self.idx.extend(o.idx.iter().map(|i| i + b));
        self
    }
    /// Give everything one finish for the model shader: roughness and metal, 0..1.
    pub fn finish(&mut self, rough: f32, metal: f32) -> &mut Self {
        self.uv.fill([rough, metal * 100.]);
        self
    }
    /// Packed, with tangents for normal maps. Positions stay exact so neighbouring pieces meet.
    pub fn packed_nm(self) -> Mesh {
        use bevy::mesh::{AttributeQuantization, MeshAttributeCompressionFlags as F, MeshCompressionArgs};
        let mut m = self.mesh();
        let _ = m.generate_tangents();
        let args = MeshCompressionArgs {
            compress_indices: true,
            quantize_attributes: vec![(Mesh::ATTRIBUTE_COLOR.id, AttributeQuantization::Float16)].into(),
            compress_attributes: F::COMPRESS_NORMAL | F::COMPRESS_TANGENT,
        };
        let mut m = m.compressed_mesh(&args).unwrap_or_else(|(m, _)| m);
        m.asset_usage = RenderAssetUsages::RENDER_WORLD;
        m
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    /// Triangles must wind so that geometric and shading normals agree, or faces get culled.
    fn check(m: &Mb) {
        let (mut good, mut bad) = (0, 0);
        for t in m.idx.chunks(3) {
            let [a, b, c] = [t[0], t[1], t[2]].map(|i| Vec3::from(m.pos[i as usize]));
            let n = (b - a).cross(c - a);
            if n.length() < 1e-6 {
                continue;
            }
            if n.dot(m.nor[t[0] as usize].into()) > 0. { good += 1 } else { bad += 1 }
        }
        assert!(bad * 50 < good, "good {good} bad {bad}");
    }
    #[test]
    fn winding() {
        let w = [1.; 4];
        check(Mb::new().sq(Vec3::ZERO, Vec3::ONE, (1., 1.), Quat::IDENTITY, w, 18));
        check(Mb::new().cube(Vec3::ZERO, Vec3::ONE, Quat::IDENTITY, w));
        check(Mb::new().cyl(Vec3::ZERO, Vec3::Y, 1., w, 12));
        check(Mb::new().cyl(Vec3::ZERO, Vec3::X, 1., w, 12));
        check(Mb::new().torus(Vec3::ZERO, Quat::IDENTITY, 1., Vec2::splat(0.3), 1., w, (16, 8)));
    }
}
