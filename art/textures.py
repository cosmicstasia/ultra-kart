"""blender -b --factory-startup -P art/textures.py -- [NAME...]


Fetch CC0 surfaces from Poly Haven and pack them for the ground shader. Each becomes two pictures:
  NAME_c.jpg  colour divided by its own average, so the game's palette decides the hue
  NAME_n.jpg  normal x, normal y, roughness
Run by Blender for its numpy. Needs ImageMagick. Downloads are kept in art/.cache.
"""
import json, os, subprocess, sys, urllib.request
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
CACHE, OUT = f'{HERE}/.cache', f'{HERE}/../assets/textures'
# game name: Poly Haven name, how strongly its detail shows, how much of its own colour is kept
SURFACES = {
    'sand': ('aerial_beach_01', 1.7, 0.5),
    'grass': ('leafy_grass', 1.0, 0.35),
    'rock': ('cliff_side', 0.9, 0.3),
    'asphalt': ('asphalt_track', 0.8, 0.0),
    'planks': ('weathered_planks', 0.95, 0.6),
    'stone': ('cobblestone_pavement', 0.95, 0.5),
    'snow': ('snow_02', 1.3, 0.1),
    'dirt': ('dirt', 1.0, 0.35),
    'metal': ('metal_plate', 0.9, 0.0),
    'lava': ('mud_cracked_dry_03', 1.0, 0.1),
    'tiles': ('marble_tiles', 0.9, 0.2),
    'moss': ('mossy_cobblestone', 0.95, 0.7),
    'leaves': ('forest_leaves_02', 0.95, 1.0),
    'brick': ('brick_pavement_02', 0.95, 0.4),
    'slate': ('slate_floor', 0.95, 0.2),
    'concrete': ('concrete_floor_worn_001', 1.0, 0.1),
}
# Drawn rather than photographed: height and brightness for each point of a 1024 grid
DRAWN = ('circuit', 'wafer', 'paving')


def get(url, path=None):
    req = urllib.request.Request(url, headers={'User-Agent': 'asset-fetch'})
    data = urllib.request.urlopen(req, timeout=60).read()
    if path:
        open(path, 'wb').write(data)
    return data


def magick(*a):
    return subprocess.run(['magick', *map(str, a)], check=True, capture_output=True, text=True).stdout


os.makedirs(CACHE, exist_ok=True)
os.makedirs(OUT, exist_ok=True)


def drawn(name):
    """Needs numpy. Raised parts are bright, so a surface can glow from them."""
    import numpy as np
    n = 1024
    rng = np.random.default_rng(5)
    y, x = np.mgrid[0:n, 0:n].astype(float)
    grain = sum(np.kron(rng.random((n // k, n // k)), np.ones((k, k))) for k in (1, 2, 4)) / 3 - 0.5
    if name == 'paving':
        # Hand-cut flags in courses, with soft worn edges and a tone each
        rows, h, tone, slope = 8, np.zeros((n, n)), np.zeros((n, n)), np.zeros((n, n))
        wob = lambda a, b, k: 3.0 * np.sin(2 * np.pi * (a * 3 / n) + k) + 1.8 * np.sin(2 * np.pi * (b * 5 / n) + 2.1 * k)
        for r in range(rows):
            count = int(rng.integers(4, 7))
            cut = np.cumsum(rng.uniform(0.75, 1.3, count))
            cut = cut / cut[-1] * n
            shift = rng.uniform(0, n)
            y0, y1 = r * n / rows, (r + 1) * n / rows
            for k in range(count):
                a, b = (cut[k - 1] if k else 0), cut[k]
                u = (x - shift + wob(y, x, r * 3 + k)) % n
                v = (y - y0 + wob(x, y, k + r * 5) + n / 2) % n - n / 2
                w_, h_ = (b - a) / 2, (y1 - y0) / 2
                du = np.abs((u - (a + b) / 2 + n / 2) % n - n / 2) - w_ + 26
                dv = np.abs(v - h_) - h_ + 26
                d = 26 - (np.hypot(np.maximum(du, 0), np.maximum(dv, 0)) + np.minimum(np.maximum(du, dv), 0))
                e = np.clip((d - 5) / 15, 0, 1)
                e = e * e * (3 - 2 * e)
                m = e > h
                h = np.where(m, e, h)
                tone = np.where(m, rng.uniform(-1, 1), tone)
                slope = np.where(m, rng.normal(0, 0.012) * (u - (a + b) / 2) + rng.normal(0, 0.02) * (v - h_), slope)
        soft = np.zeros((n, n))
        for f, amp in ((4, 1), (9, 0.6), (21, 0.4)):
            for _ in range(5):
                p, q = rng.integers(-f, f + 1, 2)
                soft += amp * np.sin(2 * np.pi * (p * x + q * y) / n + rng.uniform(0, 6.28)) / 5
        c = 0.13 + h * (0.35 + 0.075 * tone + 0.03 * soft) + 0.03 * grain
        bump, rough = h * 9 + slope * h + soft * 0.8 + grain * 0.5, 0.85 - 0.2 * h + 0.05 * grain
    elif name == 'wafer':
        # A waffle: deep squares between rounded ridges
        d = np.minimum(np.abs((x / 128) % 1 - 0.5), np.abs((y / 128) % 1 - 0.5)) * 2
        d = np.minimum(1 - np.abs((x / 128) % 1 * 2 - 1), 1 - np.abs((y / 128) % 1 * 2 - 1))
        h = 1 - np.clip((d - 0.10) / 0.22, 0, 1) ** 2 * (3 - 2 * np.clip((d - 0.10) / 0.22, 0, 1))
        c, bump, rough = 0.40 + 0.16 * h + 0.10 * grain, h * 9 + grain * 0.8, 0.62 + 0.1 * grain
    else:
        # Copper traces that run square and diagonal between round pads, and wrap at the edges
        h = np.zeros((n, n))
        def dot(px, py, r, v=1.0):
            r = int(r)
            a = np.arange(-r, r + 1)
            yy, xx = np.meshgrid(a, a, indexing='ij')
            m = yy * yy + xx * xx <= r * r
            h[(int(py) + yy[m]) % n, (int(px) + xx[m]) % n] = v
        free = np.zeros((32, 32), bool)
        for _ in range(900):
            gx, gy = rng.integers(0, 32, 2)
            if free[gy, gx]:
                continue
            d = rng.integers(0, 8)
            path = [(gx, gy)]
            for _ in range(rng.integers(3, 15)):
                if rng.random() < 0.22:
                    d = (d + rng.choice([-1, 1])) % 8
                a, b = path[-1]
                q = (a + (1, 1, 0, -1, -1, -1, 0, 1)[d], b + (0, 1, 1, 1, 0, -1, -1, -1)[d])
                if free[q[1] % 32, q[0] % 32] or (q[0] % 32, q[1] % 32) in [(u % 32, v % 32) for u, v in path]:
                    break
                path.append(q)
            if len(path) < 3:
                continue
            for a, b in path:
                free[b % 32, a % 32] = True
            for (a, b), (c_, d_) in zip(path, path[1:]):
                for t in np.linspace(0, 1, 34):
                    dot((a + (c_ - a) * t + 0.5) * 32, (b + (d_ - b) * t + 0.5) * 32, 4)
            for a, b in (path[0], path[-1]):
                dot((a + 0.5) * 32, (b + 0.5) * 32, 11)
                dot((a + 0.5) * 32, (b + 0.5) * 32, 4, 0.0)
        c, bump, rough = 0.36 + 0.5 * h + 0.05 * grain, h * 2.5 + grain * 0.5, 0.42 - 0.2 * h + 0.05 * grain
    gx = (np.roll(bump, -1, 1) - np.roll(bump, 1, 1)) / 2
    gy = (np.roll(bump, -1, 0) - np.roll(bump, 1, 0)) / 2
    l = np.sqrt(gx * gx + gy * gy + 1)
    byte = lambda v: np.clip(v * 255, 0, 255).astype(np.uint8)
    c = byte(np.stack([c] * 3, 2))
    m = byte(np.stack([0.5 - gx / l / 2, 0.5 + gy / l / 2, rough], 2))
    for part, a in (('c', c), ('n', m)):
        subprocess.run(['magick', '-size', f'{n}x{n}', '-depth', '8', 'rgb:-', '-set', 'colorspace', 'sRGB', '-quality', '92', '-sampling-factor', '4:4:4', f'{OUT}/{name}_{part}.jpg'], input=a.tobytes(), check=True)


def pack(name, src, gain, hue):
    f = {k: f'{CACHE}/{src}_{k}.jpg' for k in ('Diffuse', 'nor_gl', 'Rough')}
    if not all(os.path.exists(p) for p in f.values()):
        files = json.loads(get(f'https://api.polyhaven.com/files/{src}'))
        for k, p in f.items():
            get(files[k]['1k']['jpg']['url'], p)
    mean = magick(f['Diffuse'], '-resize', '1x1!', '-format', '%[fx:mean.r] %[fx:mean.g] %[fx:mean.b]', 'info:').split()
    mean = [max(float(m), 0.02) for m in mean]
    # Take out broad light and dark patches, which would show as a repeating grid
    flat = ['(', '+clone', '-virtual-pixel', 'tile', '-resize', '25%', '-blur', '0x26', '-resize', '1024x1024!', ')']
    grey = 100 * hue
    magick(f['Diffuse'], *flat, '-fx', f'0.5+{gain}*(u-v)*0.5/max(mean.g,0.04)', '-modulate', f'100,{grey}', '-quality', 90, '-sampling-factor', '4:4:4', f'{OUT}/{name}_c.jpg')
    magick(f['nor_gl'], '(', f['Rough'], '-colorspace', 'Gray', ')', '(', '-clone', 0, '-channel', 'R', '-separate', ')', '(', '-clone', 0, '-channel', 'G', '-separate', ')',
           '-delete', 0, '-swap', '0,1', '-swap', '1,2', '-set', 'colorspace', 'sRGB', '-combine', '-quality', 90, '-sampling-factor', '4:4:4', f'{OUT}/{name}_n.jpg')
    print(name, 'from', src)



args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
for name in DRAWN:
    if not args or name in args:
        drawn(name)
wanted = [a for a in args if a in SURFACES] if args else SURFACES
with ThreadPoolExecutor(6) as pool:
    list(pool.map(lambda n: pack(n, *SURFACES[n]), wanted))
