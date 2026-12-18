# Win rate and wyrm survival per team file (rows of league.mjs compare): wyrm died %, died by 15 s %, median death time.
# python3 -I experiments/v55/wyrm_stats.py results/v55-green-global.jsonl.gz [...]
import gzip,json,sys,collections,statistics as st
for f in sys.argv[1:]:
    rows=[json.loads(l) for l in gzip.open(f)]
    agg=collections.defaultdict(lambda: dict(n=0,win=0,wd=0,wt=[],early=0))
    for r in rows:
        m=r['meta']; side='left' if m['sign']==1 else 'right'
        a=agg[m['team']]; a['n']+=1
        won = r['win'] if side=='left' else (not r['win'] and not r['timeUp'])
        a['win']+=won
        w=[p for p in r['pu'] if p[0]==side and p[1]>8000]
        if w and w[0][5] is not None:
            a['wd']+=1; a['wt'].append(w[0][5]/1000); a['early']+= w[0][5]<=15000
    print('==',f)
    base=agg.get(next(k for k in agg if k.endswith('--base')))
    for k,a in sorted(agg.items()):
        print(f"  {k:28} n={a['n']:4} win {100*a['win']/a['n']:5.1f}%  wyrm died {100*a['wd']/a['n']:5.1f}%  by15s {100*a['early']/a['n']:5.1f}%  median death {st.median(a['wt']) if a['wt'] else 0:5.1f}s")
