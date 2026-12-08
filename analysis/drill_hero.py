#!/usr/bin/env python3
# One hero's drill damage by window, paired by seed against base, plus the team total at the last window.
#   python3 -I analysis/drill_hero.py results/x.jsonl [hero_id]     (default 6603 Faust)
# Summons are credited to their summoner by the site's recorder, so Faust's numbers include Krul.
import json,sys,statistics as st
from collections import defaultdict
hero=int(sys.argv[2]) if len(sys.argv)>2 else 6603
rows=defaultdict(dict); W=None
for l in open(sys.argv[1]):
    r=json.loads(l); W=r['windows']
    f=[u for u in r['units'] if u['hero']==hero][0]
    tot=[sum(u['dmg'][i] for u in r['units'] if u['side']=='L') for i in range(len(W))]
    rows[r['name']][r['seed']]=(f['dmg'],tot,len(f['ods']))
base=rows['base']
show=[i for i,w in enumerate(W)]
print(f'hero {hero} damage; delta vs base in %, paired by seed (±1 SE). windows', W, f'| team at {W[-1]} s')
for v,d in rows.items():
    seeds=sorted(set(d)&set(base)); n=len(seeds)
    if v=='base':
        print(f"{'base':26s} n={n:2d} " + ' '.join(f"{sum(d[s][0][i] for s in seeds)/n/1e6:9.1f}M" for i in show)); continue
    out=[]
    for i in show+['team']:
        if i=='team': a=[d[s][1][-1] for s in seeds]; b=[base[s][1][-1] for s in seeds]
        else: a=[d[s][0][i] for s in seeds]; b=[base[s][0][i] for s in seeds]
        mb=sum(b)/n or 1; diffs=[x-y for x,y in zip(a,b)]
        se=st.stdev(diffs)/n**.5 if n>1 else 0
        out.append(f"{100*sum(diffs)/n/mb:+5.1f}±{100*se/mb:4.1f}")
    print(f"{v:26s} n={n:2d} "+' '.join(out))
