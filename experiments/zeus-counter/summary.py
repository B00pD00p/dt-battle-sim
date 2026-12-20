"""Summaries of zeus_counter_probe.mjs output. python3 -I experiments/zeus-counter/summary.py OUT.json [...]"""
import json, sys, statistics as st
rows = [r for f in sys.argv[1:] for r in json.load(open(f))]
by = {}
for r in rows: by.setdefault(r['opp'], []).append(r)
print(f"{'opponent':20} {'n':>2} {'LightW':>6} {'1stOD':>6} {'dist1':>10} {'hit1':>5} {'dmg1%':>6} {'wyrm dead':>9} {'2ndOD':>6} {'hit2':>5} {'ZeusCC<1st':>10}")
for k, rs in by.items():
    first = [r['ods'][0] for r in rs if r['ods']]
    second = [r['ods'][1] for r in rs if len(r['ods']) > 1]
    hit = lambda o: o['wyrmHits'] > 0
    d1 = [o['dist'] for o in first if o['dist'] is not None]
    dmg1 = [100 * o['wyrmDmg'] / r['wyrmMax'] for r in rs for o in r['ods'][:1]]
    cc = sum(1 for r in rs if r['ods'] and any(c['t'] < r['ods'][0]['t'] for c in r['zeusControl']))
    wd = sorted(r['wyrmDead'] / 1000 for r in rs if r['wyrmDead'] is not None)
    print(f"{k:20} {len(rs):>2} {sum(r['win'] for r in rs):>6} {st.median(o['t'] for o in first)/1000 if first else float('nan'):>6.2f} "
          f"{(min(d1) if d1 else 0):>4.1f}-{(max(d1) if d1 else 0):<4.1f} {sum(map(hit, first)):>2}/{len(first):<2} {st.median(dmg1) if dmg1 else 0:>6.0f} "
          f"{len(wd):>2} med {st.median(wd) if wd else 0:>4.1f} {st.median(o['t'] for o in second)/1000 if second else float('nan'):>6.2f} "
          f"{sum(map(hit, second)):>2}/{len(second):<2} {cc:>10}")
