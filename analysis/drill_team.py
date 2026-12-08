#!/usr/bin/env python3
# Team-level summary of drill results (sim/drill.mjs jsonl): per variant, the team's total damage (offense) or
# unit-seconds alive and wipe time (defense), as deltas vs base with paired-by-seed SE. Sorted by effect.
#   python3 -I analysis/drill_team.py results/x.jsonl [--mode offense|defense]
import json, sys, math
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from results import read_rows
from collections import defaultdict

path = sys.argv[1]
mode = sys.argv[sys.argv.index('--mode') + 1] if '--mode' in sys.argv else None
rows = read_rows(path)
if mode is None:
    mode = 'defense' if rows[0]['windows'][-1] > 30 else 'offense'
by = defaultdict(dict)
for r in rows:
    L = [u for u in r['units'] if u['side'] == 'L' and u['slot'] != 9]
    if mode == 'offense':
        v = sum(u['dmg'][-1] for u in L)
        # own units that fell: offense drills cancel the dummy's damage, but self-costs (HP-paid skills, Cupid's Arrow)
        # still kill units, so a defensive effect can legitimately raise damage; this column shows that mechanism
        by[r['name']][r['seed']] = (v, sum(1 for u in L if u['fellAt'] is not None))
    else:
        T = r['windows'][-1] * 1000
        alive = [min(u['fellAt'], T) if u['fellAt'] is not None else T for u in L]
        # enemy units that fell: a drill side's damage is cancelled, so this should stay 0; if not, survival is inflated
        by[r['name']][r['seed']] = (sum(alive) / 1000, max(alive) / 1000, sum(1 for u in r['units'] if u['side'] == 'R' and u['slot'] != 9 and u['fellAt'] is not None))

def stats(xs):
    n = len(xs); m = sum(xs) / n
    s = math.sqrt(sum((x - m) ** 2 for x in xs) / (n - 1) / n) if n > 1 else float('nan')
    return m, s

base = by['base']
out = []
for name, d in by.items():
    seeds = sorted(set(d) & set(base))
    if not seeds: continue
    k = 0
    m, _ = stats([d[s][k] for s in seeds])
    bm, _ = stats([base[s][k] for s in seeds])
    dm, ds = stats([d[s][k] - base[s][k] for s in seeds])
    line = {'name': name, 'n': len(seeds), 'mean': m, 'delta': dm, 'se': ds, 'pct': 100 * dm / bm, 'pctse': 100 * ds / bm}
    if mode == 'defense':
        wm, ws = stats([d[s][1] - base[s][1] for s in seeds])
        line.update(wipe=stats([d[s][1] for s in seeds])[0], wdelta=wm, wse=ws, edead=stats([d[s][2] for s in seeds])[0])
    else:
        line.update(dead=stats([d[s][1] for s in seeds])[0], ddelta=stats([d[s][1] - base[s][1] for s in seeds])[0])
    out.append(line)
out.sort(key=lambda x: -x['delta'])
for x in out:
    flag = '*' if x['name'] != 'base' and abs(x['delta']) > 2 * x['se'] else ' '
    if mode == 'offense':
        print(f"{flag} {x['name']:<28} dmg {x['mean']/1e6:8.1f}M  {x['pct']:+6.1f}% ±{x['pctse']:.1f}  own deaths {x['dead']:.1f} ({x['ddelta']:+.1f})  (n={x['n']})")
    else:
        print(f"{flag} {x['name']:<28} unit-s {x['mean']:6.1f} {x['delta']:+5.1f} ±{x['se']:.1f}   last-alive {x['wipe']:5.1f}s {x['wdelta']:+5.1f} ±{x['wse']:.1f}  enemy deaths {x['edead']:.1f}  (n={x['n']})")
