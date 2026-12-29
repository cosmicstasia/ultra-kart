#!/usr/bin/env python3
"""Sum up races between karts put together at random, run by tune-vms.sh with KARTS set.
    scripts/balance.py NAME loose|mixed|stacked

Times are in percent of the race, against the rest of the same race. Below zero is faster."""
import collections, glob, os, re, statistics as st, sys

ROOT = os.path.join(os.path.dirname(__file__), '..')
src = lambda f: open(f'{ROOT}/src/{f}').read()
STATS = ('speed', 'accel', 'handling', 'weight', 'offroad')
SLOTS = {'body': 'BODIES', 'tires': 'WHEEL_SETS', 'wing': 'WINGS'}
text = src('racers.rs')
NAMES = {k: re.findall(r'part\("([^"]+)"', re.search(rf'{n}: \[Part; \d+\] = \[(.*?)\n\];', text, re.S)[1]) for k, n in SLOTS.items()}
NAMES['racer'] = re.findall(r'^    r\("\w+", "(\w+)"', text, re.M)
TRACKS = re.findall(r'^    \w+::(\w+),', src('tracks.rs'), re.M)
SKILLS = (0.15, 0.6, 1.0)
# The ends of the bars in the garage
BARS = {s: tuple(map(float, r)) for s, r in zip(STATS, re.findall(r'f\(([\d.]+), ([\d.]+), s\.\w+\)', text))}


def load(name):
    races = collections.defaultdict(list)
    for f in glob.glob(f'{ROOT}/target/tune/{name}/*.log'):
        for line in open(f, errors='replace'):
            w = line.split()
            if w and w[0] == 'K':
                kv = {k: float(v) for k, v in (x.split('=') for x in w[6:])}
                kv['track'] = int(w[1])
                races[f, *w[1:6]].append(kv)
    out = []
    for ks in races.values():
        m = st.fmean(k['time'] for k in ks)
        for k in ks:
            k['y'] = 100 * (k['time'] / m - 1)
            k['race'] = ks
            out.append(k)
    return out


def solve(rows, ys):
    """Least squares, and the standard error of each answer."""
    n = len(rows[0])
    a = [[sum(r[i] * r[j] for r in rows) for j in range(n)] + [sum(r[i] * y for r, y in zip(rows, ys))] + [float(i == j) for j in range(n)] for i in range(n)]
    for i in range(n):
        p = max(range(i, n), key=lambda r: abs(a[r][i]))
        a[i], a[p] = a[p], a[i]
        a[i] = [x / a[i][i] for x in a[i]]
        for r in range(n):
            if r != i:
                a[r] = [x - a[r][i] * y for x, y in zip(a[r], a[i])]
    b = [a[i][n] for i in range(n)]
    s2 = sum((y - sum(p * q for p, q in zip(b, r))) ** 2 for r, y in zip(rows, ys)) / (len(ys) - n)
    return b, [(s2 * a[i][n + 1 + i]) ** 0.5 for i in range(n)]


def worth(ks, curve=False):
    """What a whole bar of each stat is worth, all else equal."""
    bar = lambda k, s: (k[s] - BARS[s][0]) / (BARS[s][1] - BARS[s][0]) - 0.5
    f = lambda k: [bar(k, s) for s in STATS] + ([bar(k, s) ** 2 for s in STATS] if curve else []) + [k['level'] == 0.6, k['level'] == 1.0]
    rows, ys = [], []
    for k in ks:
        own = k.setdefault('f%d' % curve, f(k))
        mid = k['race'][0].get('m%d' % curve)
        if not mid:
            mid = [st.fmean(c) for c in zip(*map(f, k['race']))]
            k['race'][0]['m%d' % curve] = mid
        rows.append([a - b for a, b in zip(own, mid)])
        ys.append(k['y'])
    return solve(rows, ys)


def loose(ks):
    print(f'\nwhat a full bar is worth, %{"":10}' + ''.join(f'{s:>10}' for s in STATS))
    b, e = worth(ks, True)
    for what, v in (('everyone', b[:5]), ('  give or take', e[:5]), ('  curve', b[5:10])):
        print(f'  {what:34}' + ''.join(f'{x:10.2f}' for x in v))
    for s in SKILLS:
        print(f'  {"skill " + str(s):34}' + ''.join(f'{x:10.2f}' for x in worth([k for k in ks if k['level'] == s])[0][:5]))
    for i, n in enumerate(TRACKS):
        print(f'  {n:34}' + ''.join(f'{x:10.2f}' for x in worth([k for k in ks if k['track'] == i])[0][:5]))


def mixed(ks):
    for slot, names in NAMES.items():
        by = collections.defaultdict(list)
        for k in ks:
            by[int(k[slot])].append(k)
        print(f'\n{slot:14}{"time":>8}{"+/-":>7}{"wins %":>8}' + ''.join(f'{"skill " + str(s):>11}' for s in SKILLS))
        for i, v in sorted(by.items(), key=lambda x: st.fmean(k['y'] for k in x[1])):
            mine = [k['y'] for k in v]
            print(f'{names[i]:14}{st.fmean(mine):8.2f}{st.stdev(mine) / len(mine) ** 0.5:7.2f}{100 * st.fmean(k["rank"] == 1 for k in v):8.1f}'
                  + ''.join(f'{st.fmean(k["y"] for k in v if k["level"] == s):11.2f}' for s in SKILLS))


def stacked(ks):
    # Whoever is furthest past the middle of a bar counts as its specialist
    first = [k for k in ks if k['grid'] <= 5]
    builds = collections.Counter((k['body'], k['tires'], k['wing']) for k in first).most_common(5)
    names = {}
    for b, _ in builds:
        own = [k for k in first if (k['body'], k['tires'], k['wing']) == b]
        names[b] = ' '.join(NAMES[s][int(i)] for s, i in zip(SLOTS, b))
        v = [k['y'] for k in own]
        print(f'\n{names[b]:32}{st.fmean(v):7.2f} +/-{st.stdev(v) / len(v) ** 0.5:5.2f}   wins {100 * st.fmean(k["rank"] == 1 for k in own):.1f}%   by skill '
              + ' '.join(f'{st.fmean(k["y"] for k in own if k["level"] == s):6.2f}' for s in SKILLS))
        t = sorted((st.fmean(k['y'] for k in own if k['track'] == i), n) for i, n in enumerate(TRACKS))
        print('   best at ' + ', '.join(f'{n} {x:.1f}' for x, n in t[:5]) + '\n   worst at ' + ', '.join(f'{n} {x:.1f}' for x, n in t[-5:]))
    wins = collections.Counter()
    for i in range(len(TRACKS)):
        wins[min(names, key=lambda b: st.fmean(k['y'] for k in first if k['track'] == i and (k['body'], k['tires'], k['wing']) == b))] += 1
    print('\ntracks each is best at: ' + ', '.join(f'{names[b]} {n}' for b, n in wins.most_common()))


if __name__ == '__main__':
    name, kind = sys.argv[1:]
    ks = load(name)
    print(f'{len(ks) // 8} races, {kind} karts')
    {'loose': loose, 'mixed': mixed, 'stacked': stacked}[kind](ks)
