"""After Zeus's first Overdrive: did the wyrm survive it, how long until the next one, and what happened in between.
python3 -I experiments/zeus-counter/stall.py OUT.json [...]"""
import json, sys
rows = [r for f in sys.argv[1:] for r in json.load(open(f))]
tot = dict(n=0, surv1=0)
print(f"{'opponent':20} seed side  1stOD  hit1 dmg1%  surv1  next OD (gap)   hit2  wyrm dies  Zeus dies  Darkmoon on wyrm in gap  win")
for r in rows:
    if not r['ods']: 
        print(f"{r['opp']:20} {r['seed']} {'L' if r['left'] else 'R'}   no Overdrive; Zeus dead {r['zeusDead']}  win {r['win']}"); continue
    o1 = r['ods'][0]; end1 = o1['t'] + 3200
    surv = r['wyrmDead'] is None or r['wyrmDead'] > end1
    o2 = r['ods'][1] if len(r['ods']) > 1 else None
    nxt = o2['t'] if o2 else None
    dm = [t for t in r['wyrmDarkmoon'] if end1 <= t <= (nxt + 3200 if nxt else r['ms'])]
    print(f"{r['opp']:20} {r['seed']}    {'L' if r['left'] else 'R'}  {o1['t']/1000:5.2f}  {o1['wyrmHits']}   {100*o1['wyrmDmg']/r['wyrmMax']:4.0f}  {'yes' if surv else 'no ':3}   "
          f"{(f'{nxt/1000:5.1f} ({(nxt-o1["t"])/1000:4.1f})') if nxt else '   -        '}   {o2['wyrmHits'] if o2 else '-'}    "
          f"{(r['wyrmDead'] or 0)/1000 if r['wyrmDead'] else '-':>6}     {(r['zeusDead'] or 0)/1000 if r['zeusDead'] else '-':>6}     {len(dm)}   {r['win']}")

# Aggregate: what killed the wyrm, and the gap between Overdrives.
def by_od(r, i):
    o = r['ods'][i] if len(r['ods']) > i else None
    return o and r['wyrmDead'] is not None and o['t'] + 1900 <= r['wyrmDead'] <= o['t'] + 3400
import statistics as st
agg = dict(n=0, noOD=0, k1=0, k2=0, later=0, lived=0, gaps=[], survWins=0, k1Wins=0, dm=0)
for r in rows:
    agg['n'] += 1
    if not r['ods']: agg['noOD'] += 1; continue
    if by_od(r, 0): agg['k1'] += 1; agg['k1Wins'] += r['win']; continue
    if r['wyrmDead'] is not None and r['wyrmDead'] < r['ods'][0]['t'] + 1900: agg['later'] += 1; continue
    agg['survWins'] += r['win']
    if len(r['ods']) > 1: agg['gaps'].append((r['ods'][1]['t'] - r['ods'][0]['t']) / 1000)
    if any(r['wyrmDarkmoon']): agg['dm'] += 1
    if by_od(r, 1): agg['k2'] += 1
    elif r['wyrmDead'] is not None: agg['later'] += 1
    else: agg['lived'] += 1
s = agg['n'] - agg['noOD'] - agg['k1']
print(f"\n{agg['n']} battles: no Zeus Overdrive {agg['noOD']}; wyrm killed by the 1st Overdrive {agg['k1']} (Light won {agg['k1Wins']}); "
      f"survived it {s} (Light won {agg['survWins']}): killed by the 2nd {agg['k2']}, died later to other damage {agg['later']}, lived {agg['lived']}; "
      f"Darkmoon on the wyrm in {agg['dm']} of those. Gap 1st -> 2nd Overdrive: median {st.median(agg['gaps']) if agg['gaps'] else 0:.1f} s, "
      f"{min(agg['gaps']) if agg['gaps'] else 0:.1f}-{max(agg['gaps']) if agg['gaps'] else 0:.1f} s ({len(agg['gaps'])} battles with a 2nd).")
