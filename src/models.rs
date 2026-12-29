//! Loads the Blender models packed by `art/export.py`.
//!
//! Each vertex keeps its colour (with baked occlusion), and two finish numbers in the UV
//! slot that the model shader reads: roughness, and a code for metal, paint, trim or glow.
use crate::{geom::Mb, util::hex};
use bevy::{platform::collections::HashMap, prelude::*};

macro_rules! packs {
    ($($n:literal),*) => { &[$(($n, include_bytes!(concat!("../assets/models/", $n, ".ukm")))),*] };
}
static PACKS: &[(&str, &[u8])] = packs!(
    "ferris", "tux", "gopher", "konqi", "zero", "godette", "gnu", "wilber", "duke", "suzanne", "fennick", "cog", "zib", "lottie", "finley", "trixie",
    "karts", "items", "cups", "common", "rocks", "machines", "coast", "canyon", "neon", "frost", "jungle",
    "western", "metro", "polar", "swamp", "foundry", "sunken", "haunted", "volcano", "meadow", "candy", "space", "sakura", "desert", "sky", "circuit"
);

/// Finish codes shared with the shader.

pub const GLOW: f32 = 200.;
pub const HAZE: f32 = 240.;

#[derive(Default)]
pub struct Pack(HashMap<String, (Mb, Vec3)>);

impl Pack {
    pub fn load(names: &[&str]) -> Self {
        let parts = crate::util::par(names.len(), |i| read(names[i]));
        Self(parts.into_iter().flatten().collect())
    }
    /// The model and the point it hangs from.
    pub fn get(&self, name: &str) -> &(Mb, Vec3) {
        self.0.get(name).unwrap_or_else(|| panic!("no model called {name}"))
    }
    pub fn iter(&self) -> impl Iterator<Item = (&String, &(Mb, Vec3))> {
        self.0.iter()
    }
    pub fn has(&self, name: &str) -> bool {
        self.0.contains_key(name)
    }
}

fn read(name: &str) -> Vec<(String, (Mb, Vec3))> {
    let raw = PACKS.iter().find(|p| p.0 == name).expect("unknown model pack").1;
    let data = miniz_oxide::inflate::decompress_to_vec_zlib(raw).expect("corrupt model pack");
    let mut b = &data[..];
    let mut take = |n: usize| {
        let (a, r) = b.split_at(n);
        b = r;
        a
    };
    let u = |b: &[u8]| u32::from_le_bytes(b[..4].try_into().unwrap());
    let f = |b: &[u8]| f32::from_le_bytes(b[..4].try_into().unwrap());
    let s = |b: &[u8]| i16::from_le_bytes([b[0], b[1]]) as f32 / 32767.;
    let linear: Vec<f32> = (0..256).map(|i| hex(i)[2]).collect();
    (0..u(take(4)))
        .map(|_| {
            let n = take(1)[0] as usize;
            let name = String::from_utf8_lossy(take(n)).into_owned();
            let h = take(20);
            let pivot = Vec3::new(f(h), f(&h[4..]), f(&h[8..]));
            let (nv, ni) = (u(&h[12..]) as usize, u(&h[16..]) as usize);
            let mut m = Mb::default();
            for v in take(nv * 24).chunks_exact(24) {
                m.pos.push([f(v), f(&v[4..]), f(&v[8..])]);
                m.nor.push([s(&v[12..]), s(&v[14..]), s(&v[16..])]);
                m.col.push([linear[v[18] as usize], linear[v[19] as usize], linear[v[20] as usize], v[21] as f32 / 255.]);
                m.uv.push([v[22] as f32 / 255., v[23] as f32]);
            }
            m.idx = take(ni * 4).chunks_exact(4).map(u).collect();
            (name, (m, pivot))
        })
        .collect()
}

#[cfg(test)]
mod tests {
    use super::*;
    const PAINT: f32 = 110.;
    const TRIM: f32 = 120.;
    const SKIN: f32 = 135.;
    const FUR: f32 = 140.;
    const CLOTH: f32 = 145.;
    const RIM: f32 = 130.;
    #[test]
    fn every_pack_loads() {
        for (n, _) in PACKS {
            let p = Pack::load(&[n]);
            for (k, (m, _)) in p.iter() {
                assert!(m.idx.len() % 3 == 0 && m.idx.iter().all(|i| (*i as usize) < m.pos.len()), "{k}");
                assert!(m.pos.iter().flatten().all(|v| v.is_finite() && v.abs() < 200.), "{k}");
                assert!(m.uv.iter().all(|u| u[1] <= 100. || [PAINT, TRIM, RIM, SKIN, FUR, CLOTH, GLOW].contains(&u[1])), "{k} finish codes");
            }
        }
    }
}
