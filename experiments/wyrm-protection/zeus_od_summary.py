# Summary of zeus_od_order.mjs rows: python3 -I experiments/wyrm-protection/zeus_od_summary.py base talos talosfirst
import json,sys,os
for f in sys.argv[1:]:
    p=f'experiments/wyrm-protection/zeus-od/zt-{f}.json.gz'
    if not os.path.exists(p): continue
    R=json.load(__import__('gzip').open(p))
    tot=dict(w=0,od=0,hit=0,dead=0,early=0,n=0)
    print('==',f)
    for o in sorted({r['opp'] for r in R}):
        rs=[r for r in R if r['opp']==o]; ods=[x for r in rs for x in r['ods']]
        first=sorted(r['ods'][0]['t']/1000 for r in rs if r['ods'])
        early=sum(1 for r in rs if r['wdead'] and r['wdead']<=15000)
        print(f"  {o:20} wins {sum(r['win'] for r in rs)}/8  firstOD {first[len(first)//2] if first else '-':>6}  OD hit wyrm {sum(x['hitW'] for x in ods)}/{len(ods)}  wyrm died {sum(1 for r in rs if r['wdead'])} (by 15s {early})  zeus->wyrm {sum(r['wdmg'] for r in rs)/len(rs)/1e6:.1f}M")
        tot['w']+=sum(r['win'] for r in rs); tot['od']+=len(ods); tot['hit']+=sum(x['hitW'] for x in ods); tot['dead']+=sum(1 for r in rs if r['wdead']); tot['early']+=early; tot['n']+=len(rs)
    print('  TOTAL',tot)
