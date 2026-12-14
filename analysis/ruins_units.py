"""Who carries each team in Wyrmbone Ruins runs: damage share and time alive per unit (sim/ruins.mjs rows).

Usage: python3 -I analysis/ruins_units.py RESULTS.jsonl [...] [--floors 2000-2010]
Hero names from local/heroes.json (id -> slug); the wyrm is listed as 'wyrm'.
"""
import collections, gzip, json, os, re, sys

args = sys.argv[1:]
fl = None
if '--floors' in args:
    i = args.index('--floors'); a, b = map(int, args[i + 1].split('-')); fl = (a, b); del args[i:i + 2]
names = json.load(open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'local', 'heroes.json')))
latest = {}
for f in args:
    for line in (gzip.open if f.endswith('.gz') else open)(f, 'rt'):
        if line.strip():
            r = json.loads(line); latest[(r['name'], r['seed'])] = r
by = collections.defaultdict(lambda: collections.defaultdict(lambda: [0.0, 0.0, 0]))  # team -> unit -> [dmg, alive s, n]
fights = collections.Counter()
for r in latest.values():
    m = re.match(r'f(\d+)\|b\d+\|([^|]+)\|', r['name'])
    if fl and not (fl[0] <= int(m[1]) <= fl[1]):
        continue
    team = m[2]; fights[team] += 1
    for u in r['units']:
        if u['side'] != 'left':
            continue
        key = 'wyrm' if u['formate'] == 9 else f"{names.get(str(u['hero']), u['hero'])}@{u['formate']}"
        s = by[team][key]
        s[0] += u['dmg']; s[1] += (u['fellAt'] if u['fellAt'] is not None else r['ms']) / 1000; s[2] += 1
for team in sorted(by):
    tot = sum(v[0] for v in by[team].values()) or 1
    parts = sorted(by[team].items(), key=lambda kv: -kv[1][0])
    print(f"{team} ({fights[team]} fights): " + ', '.join(f"{k} {v[0] / tot:.0%} ({v[1] / v[2]:.0f} s alive)" for k, v in parts))
