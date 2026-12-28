#!/usr/bin/env python3
"""art/sounds.py [NAME...]

Fetch public domain (CC0) recordings from OpenGameArt and cut them for the game, into assets/sounds.
Needs ffmpeg. Downloads are kept in art/.cache/sounds. CREDITS.md lists the pages they come from.
"""
import os, subprocess, sys, urllib.parse, urllib.request, zipfile
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
CACHE, OUT = f'{HERE}/.cache/sounds', f'{HERE}/../assets/sounds'
SITE = 'https://opengameart.org/sites/default/files/'
BANG, WATER, HITS, WOOD, MORE, STEAM, LOOPS, SCIFI = (
    '25-CC0-bang-sfx.zip', 'water-splash-slime-sfx.zip', 'sfx_breaking_and_falling.zip', '100-CC0-wood-metal-SFX.zip',
    'sfx_100_v2.zip', 'steam_hisses.zip', 'sfx_loops.zip', 'sci-fi-sfx.zip')

# Short effects: name, what is mixed together (archive, file), longest length in seconds
EFFECTS = {
    'boom0': ([(BANG, 'bang_06.ogg'), (BANG, 'cannon_02.ogg')], 1.6),
    'boom1': ([(BANG, 'bang_10.ogg'), (BANG, 'cannon_01.ogg')], 1.4),
    'bump0': ([(HITS, 'bfh1_metal_hit_02.ogg'), (HITS, 'bfh1_wood_hit_02.ogg')], 0.5),
    'bump1': ([(HITS, 'bfh1_metal_hit_04.ogg'), (HITS, 'bfh1_wood_hit_01.ogg')], 0.4),
    'bump2': ([(HITS, 'bfh1_metal_hit_06.ogg'), (HITS, 'bfh1_wood_hit_03.ogg')], 0.4),
    'crash0': ([(WOOD, 'metal_sheet_03.ogg'), (HITS, 'bfh1_glass_breaking_06.ogg')], 0.9),
    'crash1': ([(WOOD, 'metal_sheet_06.ogg'), (HITS, 'bfh1_glass_breaking_01.ogg')], 0.8),
    'splat0': ([(WATER, 'slime_09.ogg')], 0.7),
    'splat1': ([(WATER, 'slime_15.ogg')], 0.6),
    'splat2': ([(WATER, 'slime_16.ogg')], 0.6),
    'splash0': ([(WATER, 'splash_04.ogg')], 1.1),
    'splash1': ([(WATER, 'splash_07.ogg')], 1.3),
    'splash2': ([(WATER, 'splash_08.ogg')], 0.8),
    'slam0': ([(WOOD, 'metal_slam_01.ogg'), (BANG, 'bang_07.ogg')], 1.0),
    'slam1': ([(WOOD, 'metal_slam_01.ogg'), (BANG, 'bang_01.ogg')], 1.0),
    'steam0': ([(STEAM, 'steam hisses - Marker #1.wav')], 1.3),
    'steam1': ([(STEAM, 'steam hisses - Marker #4.wav')], 1.3),
    'zap0': ([(MORE, 'sfx100v2_thunder_01.ogg'), (BANG, 'bang_03.ogg')], 2.8),
    'rocket0': ([(BANG, 'fw_01.ogg')], 1.3),
    'rocket1': ([(BANG, 'fw_02.ogg')], 1.3),
    'rocket2': ([(BANG, 'fw_03.ogg')], 1.4),
    'rocket3': ([(BANG, 'fw_06.ogg')], 1.4),
    'cheer0': ([(None, 'applause-clapping-church-crowd-immersive.wav')], 7.0),
}
# Loops: name, file, start, length before the ends are blended, blend
LOOPING = {
    'waves': ((None, 'wave_0*_cc0-18363__jasinski__alkaibeach.flac'), 0, 16, 1.5),
    'birds': ((None, 'amb_morning_0.ogg'), 0, 34, 3),
    'crickets': ((None, 'crickets_1.mp3'), 0, 11.4, 1.5),
    'wind': ((None, 'wind background noise 2.wav'), 2, 28, 4),
    'crowd': ((None, 'crowd_shouting_0.ogg'), 1, 24, 3),
    'rain': ((WATER, 'loop_rain.ogg'), 0, 6.8, 0.8),
    'stream': ((WATER, 'loop_water_02.ogg'), 0, 7, 0.8),
    'bubbles': ((WATER, 'loop_bubbles_02.ogg'), 0, 7.3, 0.8),
    'lava': ((LOOPS, 'water_boiling.ogg'), 0, 4.4, 0.6),
    'works': ((LOOPS, 'machine_08.ogg'), 0, 4.5, 0.5),
    'hum': ((SCIFI, 'loop_ambient_01.ogg'), 0, 60, 0.5),
}


def fetch(name):
    path = f'{CACHE}/{name}'
    if not os.path.exists(path):
        req = urllib.request.Request(SITE + urllib.parse.quote(name), headers={'User-Agent': 'asset-fetch'})
        data = urllib.request.urlopen(req, timeout=300).read()
        with open(path + '.part', 'wb') as f:
            f.write(data)
        os.rename(path + '.part', path)
    return path


def source(archive, name):
    if not archive:
        return [fetch(name.replace('*', str(k))) for k in range(1, 5)] if '*' in name else [fetch(name)]
    into = f'{CACHE}/{archive[:-4]}'
    path = f'{into}/{name}'
    if not os.path.exists(path):
        os.makedirs(into, exist_ok=True)
        with zipfile.ZipFile(f'{CACHE}/{archive}') as z:
            member = next(m for m in z.namelist() if os.path.basename(m) == name)
            with open(path, 'wb') as f:
                f.write(z.read(member))
    return [path]


def ffmpeg(inputs, graph, out, channels, quality):
    args = [a for i in inputs for a in ('-i', i)]
    # Tags in the recordings are dropped
    subprocess.run(['ffmpeg', '-v', 'error', '-y', *args, '-filter_complex', graph, '-map', '[out]', '-map_metadata', '-1',
                    '-ar', '44100', '-ac', str(channels), '-c:a', 'libvorbis', '-q:a', str(quality), f'{OUT}/{out}.ogg'], check=True)


def level(graph_in, inputs, loud):
    """Decibels to add for a peak of -1.5, or for this loudness."""
    want = 'ebur128=peak=true'
    r = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', *[a for i in inputs for a in ('-i', i)], '-filter_complex',
                        f'{graph_in};[mix]{want}[o]', '-map', '[o]', '-f', 'null', '-'], capture_output=True, text=True, check=True).stderr
    tail = r[r.rindex('Summary:'):]
    peak = float(tail[tail.index('Peak:') + 5:].split()[0])
    if loud is None:
        return -1.5 - peak
    return min(loud - float(tail[tail.index('I:') + 2:].split()[0]), -1.5 - peak)


def effect(name):
    parts, longest = EFFECTS[name]
    inputs = [source(*p)[0] for p in parts]
    # Start on the sound itself, level the layers, then fade the end
    g = ';'.join(f'[{i}]silenceremove=start_periods=1:start_threshold=-42dB,dynaudnorm=f=500:g=3:p=0.8[a{i}]' for i in range(len(inputs)))
    g += ';' + ''.join(f'[a{i}]' for i in range(len(inputs))) + f'amix=inputs={len(inputs)}:normalize=0,aformat=channel_layouts=mono,'
    # Squeezed a little, so that it carries over engines and music
    g += 'acompressor=threshold=-26dB:ratio=4:attack=3:release=90,'
    g += f'atrim=0:{longest},afade=t=out:st={longest * 0.55}:d={longest * 0.45}[mix]'
    gain = level(g, inputs, None)
    ffmpeg(inputs, f'{g};[mix]volume={gain}dB,alimiter=limit=0.9:level=false[out]', name, 1, 4)


def loop(name):
    where, start, length, blend = LOOPING[name]
    inputs = source(*where)
    n = len(inputs)
    g = ''.join(f'[{i}]aformat=channel_layouts=stereo:sample_rates=44100[c{i}];' for i in range(n))
    if n > 1:
        for i in range(1, n):
            g += f'[{"c0" if i == 1 else f"j{i - 1}"}][c{i}]acrossfade=d=0.6[j{i}];'
        g += f'[j{n - 1}]anull[all];'
    else:
        g += '[c0]anull[all];'
    # The end runs into the beginning
    g += (f'[all]atrim={start}:{start + length},asetpts=PTS-STARTPTS,highpass=f=60,acompressor=threshold=-24dB:ratio=3:attack=10:release=300,asplit[x][y];[x]atrim={blend},asetpts=PTS-STARTPTS[late];'
          f'[y]atrim=0:{blend},asetpts=PTS-STARTPTS[early];[late][early]acrossfade=d={blend}:c1=qsin:c2=qsin[mix]')
    gain = level(g, inputs, -26)
    ffmpeg(inputs, f'{g};[mix]volume={gain}dB[out]', name, 2, 2)


if __name__ == '__main__':
    os.makedirs(CACHE, exist_ok=True)
    os.makedirs(OUT, exist_ok=True)
    names = sys.argv[1:] or [*EFFECTS, *LOOPING]
    for a in (BANG, WATER, HITS, WOOD, MORE, STEAM, LOOPS, SCIFI):
        fetch(a)
    with ThreadPoolExecutor(8) as pool:
        list(pool.map(lambda n: effect(n) if n in EFFECTS else loop(n), names))
