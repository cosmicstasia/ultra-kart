#!/usr/bin/env python3
"""Sum up the races run by tune-vms.sh. With two names, put them side by side."""
import collections, glob, os, re, statistics as st, sys

ROOT = os.path.join(os.path.dirname(__file__), '..')
src = lambda f: open(f'{ROOT}/src/{f}').read()
find = lambda rx, f: re.findall(rx, src(f), re.S)[0]
ITEMS = re.findall(r'\w+', find(r'ALL: \[Item; \d+\] =\s*\[(.*?)\]', 'items.rs'))
RACERS = re.findall(r'^    r\("\w+", "(\w+)"', src('racers.rs'), re.M)
CLASS, DIFF = ('50cc', '100cc', '150cc', '200cc'), ('Chill', 'Spicy', 'Ultra')
SLOTS = {0: 'body', 1: 'tires', 2: 'wing', 9: 'racer'}
TRACKS = re.findall(r'^    \w+::(\w+),', src('tracks.rs'), re.M)
PARTS = {k: re.findall(r'part\("([^"]+)"', find(rf'{n}: \[Part; \d+\] = \[(.*?)\n\];', 'racers.rs'))
         for k, n in ((0, 'BODIES'), (1, 'WHEEL_SETS'), (2, 'WINGS'))}
PARTS[9] = RACERS
nan = float('nan')
mean = lambda v: st.fmean(v) if v else nan


def load(name):
    d = collections.defaultdict(list)
    for f in glob.glob(f'{ROOT}/target/tune/{name}/*.log'):
        for line in open(f, errors='replace'):
            w = line.split()
            if not w or w[0] not in ('R', 'K', 'U', 'B', 'L', 'S', 'P'):
                continue
            if w[0] in 'RK':
                kv = {k: float(v) for k, v in (x.split('=') for x in w[6:])}
                kv.update(track=int(w[1]), cls=int(w[2]), diff=int(w[3]), skill=float(w[4]), seed=int(w[5]))
                d[w[0]].append(kv)
            elif w[0] == 'S':
                d['S'].append((int(w[1]), w[2], int(w[3])))
            else:
                d[w[0]].append([float(x) for x in w[1:]])
    return d


def report(d):
    out = collections.defaultdict(dict)
    R, K = d['R'], d['K']
    me = [k for k in K if k['grid'] == 6]
    out['races'] = {'run': len(R), 'karts that never finished': sum(k['time'] > 900 for k in K)}
    for dn in range(3):
        for s in (0.15, 0.6, 1.0):
            v = [r['me'] for r in R if r['diff'] == dn and r['skill'] == s]
            who = f'{DIFF[dn]:6} skill {s}'
            out['player: average place'][who] = mean(v)
            out['player: wins, %'][who] = 100 * mean([x == 1 for x in v])
            out['player: on the podium, %'][who] = 100 * mean([x <= 3 for x in v])
    c = out['closeness']
    for k, f in (('second behind, s', 'second'), ('fourth behind, s', 'fourth'), ('last behind, s', 'last'),
                 ('lead changes', 'leads'), ('in the last lap', 'late'), ('passes', 'passes')):
        c[k] = mean([r[f] for r in R])
    c['won by over 5 s, %'] = 100 * mean([r['second'] > 5 for r in R])
    c['never a change of leader, %'] = 100 * mean([r['leads'] == 0 for r in R])
    c = out["the player's race"]
    for k, f in (('hits taken', 'hits'), ('by items', 'struck'), ('blocked', 'blocks'), ('falls', 'falls'), ('seconds lost', 'lost'),
                 ('boosts', 'boosts'), ('drafts', 'drafts'), ('coins kept', 'coins')):
        c[k] = mean([k[f] for k in me])
    c['3+ hits within 12 s, %'] = 100 * mean([k['pile'] >= 3 for k in me])
    c['over 10% of the race lost, %'] = 100 * mean([k['lost'] > 0.1 * k['time'] for k in me])
    for i, n in enumerate(CLASS):
        v = [k for k in K if k['cls'] == i]
        out['hits for each kart, by class'][n] = mean([k['hits'] for k in v])
        out['falls for each kart, by class'][n] = mean([k['falls'] for k in v])
    for g in range(1, 9):
        out['average finish, by grid slot'][str(g)] = mean([k['rank'] for k in K if k['grid'] == g])
    for i, n in enumerate(RACERS):
        out['racers: average finish'][n] = mean([k['rank'] for k in K if k['racer'] == i and k['grid'] != 6])
    # What an item is worth, over what a kart in that place would have made up anyway
    base = collections.defaultdict(list)
    for r, g in d['B']:
        base[int(r)].append(g)
    base = {r: mean(v) for r, v in base.items()}
    use = collections.defaultdict(list)
    for i, r, g in d['U']:
        use[int(i)].append((r, g - base.get(int(r), 0)))
    landed = [sum(row[i] for row in d['L']) for i in range(len(ITEMS))]
    for i, n in enumerate(ITEMS):
        out['items: metres gained over 8 s'][n] = mean([g for _, g in use[i]])
        out['items: metres gained, from 6th back'][n] = mean([g for r, g in use[i] if r >= 6])
        out['items: share of uses, %'][n] = 100 * len(use[i]) / max(1, len(d['U']))
        out['items: hits for each use'][n] = landed[i] / max(1, len(use[i]))
    for i, n in enumerate(TRACKS):
        ks = [k for k in K if k['track'] == i]
        out['tracks: falls for each kart'][n] = mean([k['falls'] for k in ks])
        out['tracks: hit by the track, for each kart'][n] = mean([k['hits'] - k['struck'] for k in ks])
        out['tracks: hard bumps for each kart'][n] = mean([k['bumps'] for k in ks])
        out['tracks: passes in a race'][n] = mean([r['passes'] for r in R if r['track'] == i])
        out['tracks: second behind, s'][n] = mean([r['second'] for r in R if r['track'] == i])
        out['tracks: race time at 150cc'][n] = mean([r['time'] for r in R if r['track'] == i and r['cls'] == 2])
    for slot, what in SLOTS.items():
        laps, by = collections.defaultdict(dict), collections.defaultdict(list)
        for t, s, p, x in d['P']:
            if int(s) == slot:
                laps[t][int(p)] = x
        for row in laps.values():
            m = st.median(row.values())
            for p, x in row.items():
                by[p].append(100 * (x / m - 1))
        for p in sorted(by):
            out[f'{what}: lap time against the median, %'][PARTS[slot][p]] = mean(by[p])
    return out


def spots(d, n=14):
    count = collections.Counter(d['S'])
    print('\nworst spots (track, metres round, times)')
    for kind, what in (('f', 'falls'), ('b', 'hard bumps'), ('h', 'hits'), ('w', 'going nowhere')):
        v = sorted((-x, TRACKS[t], s) for (t, k, s), x in count.items() if k == kind)
        print(f'  {what}: ' + ', '.join(f'{t} {s} ({-x})' for x, t, s in v[:n]))


if __name__ == '__main__':
    names = sys.argv[1:] or ['now']
    data = [load(n) for n in names]
    reps = [report(d) for d in data]
    for sec, rows in reps[0].items():
        print(f'\n{sec}')
        keys = sorted(rows, key=lambda k: -rows[k]) if len(rows) > 9 else rows
        for k in keys:
            v = [r[sec].get(k, nan) for r in reps]
            print(f'  {k:32}' + ''.join(f'{x:10.2f}' for x in v) + (f'{v[1] - v[0]:+10.2f}' if len(v) == 2 else ''))
    spots(data[-1])
