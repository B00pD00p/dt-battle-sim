import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import paths as DTP
import sys; sys.path.insert(0,HERE)
from dt import *
import struct, collections
P=(110,410,510)
def kvstr(s):
    x=b(s); out=[]
    if len(x)<4: return out
    n=struct.unpack_from('<i',x,0)[0]; o=4
    for _ in range(n):
        k=struct.unpack_from('<i',x,o)[0]; L=struct.unpack_from('<i',x,o+4)[0]; out.append((k,x[o+8:o+8+L].decode())); o+=8+L
    return out
def rows(t):
    c=D[t]['cols']; return [dict(zip(c,r)) for r in D[t]['rows']]
def mx(t,key='id'): return max(rows(t),key=lambda r:r[key])
def dtrip(s):
    d=dbls(s)
    if len(d)%3: return []
    return [(int(d[i]),d[i+1],d[i+2]) for i in range(0,len(d),3)]
src=collections.defaultdict(lambda: collections.defaultdict(float))  # source -> prop -> value
def add(name,p,v):
    if p in P: src[name][p]+=v
# --- Howlkin alliances (DemonRelation), cumulative tiers
for r in rows('DemonRelation'):
    for tier in strs(r['__BIN__Attr']):
        for kv in tier.split('&'):
            a,v=kv.split('-'); add('Howlkin alliances (DemonRelation, all tiers, all heroes)',int(a),float(v))
# --- Howlkin effects
DQ={r['id']:r for r in rows('DemonQuality')}; DS={r['id']:r for r in rows('DemonStar')}
eff=collections.defaultdict(lambda: collections.defaultdict(float)); effmeta={}
for d in rows('Demon'):
    if d['Effect']<=0: continue
    e=row('DemonEffect',d['Effect']); q=DQ.get(d['Quality'])
    if not e or not q: continue
    lvl=q['DemonLevelMax']; star=q['DemonStarMax']; el=len(ints(e['__BIN__MissionNum']))
    st=DS.get(100*d['Quality']+star)
    if not st or el==0: continue
    r_=st['EffectUp']*el
    for k,v in kvstr(e['__BIN__MissionAttr']):
        a,bb=v.split('-'); 
        if k in P: eff[d['Effect']][k]+=(float(a)+float(bb)*lvl)*r_
    effmeta[d['Effect']]=(e['AttrType'],ints(e['__BIN__AttrPost']),ints(e['__BIN__AttrDepartment']))
for e,m in sorted(eff.items()):
    add('Howlkin effects AttrType %d'%effmeta[e][0] if effmeta[e][1]==[] and effmeta[e][2]==[] else 'Howlkin effects filtered',list(m)[0],list(m.values())[0])
    0 and print('howlkin effect',e,'AttrType',effmeta[e][0],'post',effmeta[e][1],'camps',effmeta[e][2],dict(m))
# --- Relations (Oath)
lvl=mx('NewRelationLevel'); cls=mx('NewRelationClass'); score=ints(cls['__BIN__Range'])[0]
classes=[(ints(r['__BIN__Range']),r) for r in rows('NewRelationClass')]
def classfor(s):
    for rg,r in classes:
        if s<=rg[1] or rg[1]==-1: return r
prom=mx('NewRelationPromote'); pa=idmap(prom['__BIN__Attr'])
rel=collections.defaultdict(lambda: collections.defaultdict(float)); relg=collections.defaultdict(float)
for r in rows('NewRelation'):
    for k,v in idmap(r['__BIN__Buff']).items():
        o=v*score*(1+lvl['AttrAdd']); rel[r['Param']][k]+=o; relg[k]+=o*r['Spread']
    c=classfor(score)
    for k,v in idmap(c['__BIN__ClassBuff']).items(): rel[r['Param']][k]+=v
    for k,v in pa.items(): rel[r['Param']][k]+=v
print('Oath score',score,'level',lvl['id'],'AttrAdd',lvl['AttrAdd'],'class',cls['id'])
for p,m in sorted(rel.items()): print('  oath page Param',p,{k:round(v,2) for k,v in m.items() if k in P})
print('  oath global (spread)',{k:round(v,2) for k,v in relg.items() if k in P})
for k,v in relg.items(): add('Oath global spread',k,v)
# --- Wyrm account (myth_hero_attr)
default_up=row('BaseConstants',3001634)['Content_int']
for R in rows('MythMagicRelation'):
    ts=[t for t in rows('MythMagicRelationTask') if t['Relation']==R['id']]
    t1=[t for t in ts if t['Type']==1]; t2=[t for t in ts if t['Type']==2]
    if not t2: continue
    a=max(t1,key=lambda t:t['id']) if t1 else None; bt=max(t2,key=lambda t:t['id'])
    up=a['EffectUp'] if a else default_up
    for k,v in idmap(bt['__BIN__Effect']).items(): add('Wyrmspell bonds (MythMagicRelationTask)',k,v*up)
stars=rows('MythMagicStar')
for m in rows('MythMagic'):
    qmax=max(ints(m['__BIN__Quality'])); qq=max(s['Quality'] for s in stars if s['Quality']<=qmax)
    s=max([s for s in stars if s['Quality']==qq],key=lambda s:s['StarNum'])
    for k,v in idmap(s['__BIN__HeroAttrUp']).items(): add('Wyrmspell stars (HeroAttrUp)',k,v)
for k,v in idmap(mx('MythsTitle')['__BIN__TotalAttrUp']).items(): add('Wyrm title',k,v)
tl=rows('MythsTitleAttrLevel')
for ty in set(r['Type'] for r in tl):
    r=max([r for r in tl if r['Type']==ty],key=lambda r:r['id'])
    for k,v in idmap(r['__BIN__TotalAttrUp']).items(): add('Wyrm title attr levels',k,v)
# --- Crown core
for k,v in idmap(mx('MythsCrownCoreLevel')['__BIN__Attr']).items(): add('Dragon Crown core',k,v)
# --- Artifact parts
up=rows('TreasurePartUpgrade')
def g(q): return max([0]+[r['level'] for r in up if r['QualityType']==q])
unfold={r['id'] for r in rows('Treasure') if r.get('unfold')}
pp=collections.defaultdict(lambda: collections.defaultdict(float))
for t in rows('TreasurePart'):
    if t['Belong'] not in unfold: continue
    gr=g(t['Quality']); un=ints(t['__BIN__UnlockExtraAttr'])
    for i,s in enumerate(strs(t['__BIN__ExtraAttr'])):
        a,v=s.split('-')
        if gr>=(un[i] if i<len(un) else 0): pp[t['PostLimit']][int(a)]+=float(v)
    for k,o,l in dtrip(t['__BIN__BasicAttr']): add('Artifact parts basic',k,o+l*gr)
for p,m in sorted(pp.items()): print('  artifact part extra, post',p,{k:v for k,v in m.items() if k in P})
print()
for n,m in src.items(): print('%-55s'%n,{k:round(v,2) for k,v in m.items()})
