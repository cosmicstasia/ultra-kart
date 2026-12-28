"""python3 art/textures.py

Fetch CC0 surfaces from Poly Haven and pack them for the ground shader. Each becomes two pictures:
  NAME_c.jpg  colour divided by its own average, so the game's palette decides the hue
  NAME_n.jpg  normal x, normal y, roughness
Needs ImageMagick. Downloads are kept in art/.cache.
"""
import json, os, subprocess, sys, urllib.request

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
}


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
for name, (src, gain, hue) in SURFACES.items():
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
