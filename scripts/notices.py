#!/usr/bin/env python3
"""Write THIRD-PARTY.txt: the licence texts of every library built into the game.

Run it again after changing dependencies. With --check it only says whether the file is up to date.
"""
import json, os, subprocess, sys

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
OUT = os.path.join(ROOT, 'THIRD-PARTY.txt')
TARGET = 'x86_64-unknown-linux-gnu'
NAMES = ('LICENSE', 'LICENCE', 'COPYING', 'NOTICE', 'UNLICENSE', 'COPYRIGHT')
MIT = '''Permission is hereby granted, free of charge, to any person obtaining a copy of this software and associated
documentation files (the "Software"), to deal in the Software without restriction, including without limitation the
rights to use, copy, modify, merge, publish, distribute, sublicense, and/or sell copies of the Software, and to permit
persons to whom the Software is furnished to do so{condition}

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR IMPLIED, INCLUDING BUT NOT LIMITED TO THE
WARRANTIES OF MERCHANTABILITY, FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE AUTHORS OR
COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR
OTHERWISE, ARISING FROM, OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE SOFTWARE.'''
KEEP = ''', subject to the following conditions:

The above copyright notice and this permission notice shall be included in all copies or substantial portions of the
Software.'''


def cargo(*args):
    return subprocess.run(['cargo', *args, '--locked'], cwd=ROOT, check=True, capture_output=True, text=True).stdout


def files(package):
    """Licence texts that came with a library, tidied so that equal ones match."""
    folder = os.path.dirname(package['manifest_path'])
    found = {f for f in os.listdir(folder) if f.upper().startswith(NAMES)}
    if package.get('license_file'):
        found.add(package['license_file'])
    out = []
    for f in sorted(found):
        path = os.path.join(folder, f)
        inner = [os.path.join(path, g) for g in sorted(os.listdir(path))] if os.path.isdir(path) else [path]
        for g in inner:
            with open(g, encoding='utf-8', errors='replace') as h:
                text = '\n'.join(l.rstrip() for l in h.read().replace('\r', '').strip('\n').split('\n'))
            if text:
                out.append(text)
    return out


def build():
    used = {tuple(l.split()[:2]) for l in cargo('tree', '-e', 'normal', '--target', TARGET, '--prefix', 'none', '--no-dedupe').splitlines() if l}
    every = json.loads(cargo('metadata', '--format-version', '1', '--filter-platform', TARGET))['packages']
    packages = sorted((p for p in every if (p['name'], 'v' + p['version']) in used and p['source']), key=lambda p: (p['name'], p['version']))
    texts = {p['id']: files(p) for p in packages}
    apache = next(t for p in packages for t in texts[p['id']] if 'Apache License' in t and 'END OF TERMS' in t and p['name'] == 'bevy')
    by_text = {}
    for p in packages:
        got = texts[p['id']]
        if not got:
            # Some libraries name their licence without including it
            licence = p['license'] or ''
            who = ', '.join(p['authors']) or f'the {p["name"]} authors'
            if 'Apache-2.0' in licence:
                got = [apache]
            elif licence in ('MIT', 'MIT-0'):
                got = [f'Copyright (c) {who}\n\n' + MIT.format(condition=KEEP if licence == 'MIT' else '.')]
            else:
                sys.exit(f'{p["name"]} has no licence text, and {licence!r} is not one this script knows')
        for t in got:
            by_text.setdefault(t, []).append(f'{p["name"]} {p["version"]}')
    rule = '=' * 100
    out = ['Ultra Kart is free software under the GNU General Public License. It is built with the libraries below.',
           'Each keeps its own licence. Where a library offers a choice, all of its licences are shown.',
           'Written by scripts/notices.py.', '', rule, '']
    out += [f'{p["name"]} {p["version"]}: {p["license"] or "see its text"}' for p in packages]
    for text, users in sorted(by_text.items(), key=lambda x: (-len(x[1]), x[1])):
        out += ['', rule, 'For ' + ', '.join(users), rule, '', text]
    return '\n'.join(out) + '\n', len(packages), len(by_text)


if __name__ == '__main__':
    text, libraries, licences = build()
    if '--check' in sys.argv:
        old = open(OUT, encoding='utf-8').read() if os.path.exists(OUT) else ''
        if old != text:
            sys.exit('THIRD-PARTY.txt is out of date: run scripts/notices.py')
        print('THIRD-PARTY.txt is up to date')
    else:
        with open(OUT, 'w', encoding='utf-8') as f:
            f.write(text)
        print(f'{libraries} libraries, {licences} different texts')
