"""Round v11 report: each team's +N substat variants vs its base, same opponents and seeds (paired).
Usage (repo root): python3 experiments/v11-substats/report.py [results/v11-substats-30m.jsonl]
Own margin = own HP left minus enemy HP left (attack and defense averaged). Own deaths = own heroes dead at the end.
Alive-seconds = sum over own heroes of the time each stayed alive (fight length if it survived), per battle.
The mirror (a variant playing its own original team) is left out, as in `league.mjs compare` (add --mirror to keep it)."""
import json, sys, collections, math
mirror = '--mirror' in sys.argv
sys.argv = [a for a in sys.argv if a != '--mirror']
rows = [r for r in (json.loads(l) for l in open(sys.argv[1] if len(sys.argv) > 1 else 'results/v11-substats-30m.jsonl')) if '.' in r['meta'].get('team', '') and (mirror or r['meta']['opp'] != r['meta']['team'].split('.')[0])]
def own(r):
    side = 'left' if r['meta']['sign'] == 1 else 'right'
    hs = [p for p in r['pu'] if p[0] == side and p[1] < 8000]  # 8xxx = wyrm
    dead = sum(1 for p in hs if p[5] is not None)
    alive_s = sum((p[5] if p[5] is not None else r['ms']) for p in hs) / 1000
    win = r['win'] if r['meta']['sign'] == 1 else not r['win']
    return dict(m=r['meta']['sign'] * r['margin'], dead=dead, alive=alive_s, win=win, taken=sum(p[4] for p in hs) / 1e6)
by = collections.defaultdict(dict)
for r in rows:
    team, var = r['meta']['team'].split('.', 1)
    by[(team, r['meta']['opp'], r['name'].split(' ')[1], r['seed'])][var] = own(r)
stats = sorted({v for d in by.values() for v in d if v != 'base'})
teams = sorted({k[0] for k in by})
diff = collections.defaultdict(list)
print('Δ vs base (paired): own margin / own deaths per battle / hero alive-seconds per battle')
for t in teams:
    line = f'{t:22s}'
    for s in stats:
        d = [(v[s]['m'] - v['base']['m'], v[s]['dead'] - v['base']['dead'], v[s]['alive'] - v['base']['alive']) for k, v in by.items() if k[0] == t and s in v and 'base' in v]
        for x in d: diff[s].append(x)
        if d: line += f' | {s}: {sum(x[0] for x in d)/len(d):+.2f} {sum(x[1] for x in d)/len(d):+.2f} {sum(x[2] for x in d)/len(d):+5.0f}'
    print(line)
print('\nAll teams (n battles, mean Δ ± standard error):')
for s in stats:
    d = diff[s]; n = len(d)
    for i, lab in enumerate(['margin', 'deaths', 'alive-s']):
        xs = [x[i] for x in d]; mu = sum(xs) / n; se = math.sqrt(sum((x - mu) ** 2 for x in xs) / (n - 1) / n)
        print(f'  {s:9s} {lab:8s} n={n:3d}  {mu:+.3f} ± {se:.3f}')
base = [v['base'] for v in by.values() if 'base' in v]
print(f"\nbase: own margin {sum(b['m'] for b in base)/len(base):+.2f}, deaths {sum(b['dead'] for b in base)/len(base):.2f}, alive-s {sum(b['alive'] for b in base)/len(base):.0f}")
