import json,sys,math,collections
res=collections.defaultdict(lambda: collections.defaultdict(list))  # variant -> opp -> [(w20,w40,team40)]
for f in sys.argv[1:]:
    opp=f.split('drill-')[-1].replace('.jsonl','')
    for l in open(f):
        r=json.loads(l)
        k=[u for u in r['units'] if u['side']=='L' and u['hero']==5611][0]
        team=sum(u['dmg'][-1] for u in r['units'] if u['side']=='L')
        res[r['name']][opp].append((r['seed'],k['dmg'][1],k['dmg'][-1],team))
base=res['base']
out=[]
for v,d in res.items():
    if v=='base': continue
    per={}; allr=[]; allt=[]; all20=[]
    for opp,L in d.items():
        b={s:(w20,w40,t) for s,w20,w40,t in base[opp]}
        r=[math.log(w40/b[s][1]) for s,w20,w40,t in L]; r20=[math.log(w20/b[s][0]) for s,w20,w40,t in L]
        rt=[math.log(t/b[s][2]) for s,w20,w40,t in L]
        per[opp]=100*(math.exp(sum(r)/len(r))-1); allr+=r; allt+=rt; all20+=r20
    n=len(allr); m=sum(allr)/n; se=(sum((x-m)**2 for x in allr)/(n-1))**.5/n**.5
    out.append((m,v,se,per,sum(all20)/n,sum(allt)/n))
for m,v,se,per,m20,mt in sorted(out,reverse=True):
    print(f"{v:22s} Kurumi 40s {100*(math.exp(m)-1):+6.1f}% ±{100*se:3.1f} | 20s {100*(math.exp(m20)-1):+6.1f}% | team {100*(math.exp(mt)-1):+5.1f}% | " + '  '.join(f"{o.split('-')[0]} {p:+5.1f}" for o,p in sorted(per.items())))
for opp,L in base.items(): print('base', opp, 'Kurumi 40s M', round(sum(x[2] for x in L)/len(L)/1e6), 'share', round(100*sum(x[2] for x in L)/sum(x[3] for x in L)),'%')
