import json,sys,math,collections
rows=[json.loads(l) for l in open(sys.argv[1])]
data=collections.defaultdict(dict)
for r in rows:
    team=r['meta']['team']; v=team.split('--',1)[1]
    side='left' if ' ATT ' in r['name'] else 'right'
    k=(r['meta']['opp'],side,r['seed'])
    ku=[p for p in r['pu'] if p[0]==side and p[1]==5611][0]
    alive=(ku[5] if ku[5] is not None else r['ms'])/1000
    data[v][k]=(ku[2],alive,r['margin']*(1 if side=='left' else -1),r['ms']/1000)
base=data['base']
out=[]
for v,d in data.items():
    if v=='base': continue
    lr=[math.log(d[k][0]/base[k][0]) for k in d if k in base]
    n=len(lr); m=sum(lr)/n; sd=(sum((x-m)**2 for x in lr)/(n-1))**.5; se=sd/n**.5
    dps=[math.log((d[k][0]/d[k][1])/(base[k][0]/base[k][1])) for k in d if k in base]; md=sum(dps)/n
    al=sum(d[k][1]-base[k][1] for k in d if k in base)/n
    mg=sum(d[k][2]-base[k][2] for k in d if k in base)/n
    out.append((m,v,se,md,al,mg,n))
for m,v,se,md,al,mg,n in sorted(out,reverse=True):
    print(f'{v:22s} Kurumi dmg {100*(math.exp(m)-1):+6.1f}% ±{100*se:4.1f}  per sec alive {100*(math.exp(md)-1):+6.1f}%  alive {al:+5.1f}s  margin {mg:+.2f}  n={n}')
print('base Kurumi dmg per battle (M):', round(sum(x[0] for x in base.values())/len(base)/1e6,1), 'alive', round(sum(x[1] for x in base.values())/len(base),1),'s', 'fight', round(sum(x[3] for x in base.values())/len(base),1))
