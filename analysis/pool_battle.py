import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import paths as DTP
exec(open(os.path.join(HERE,'pool_owners.py')).read().split("out=collections.defaultdict")[0])
FIX={'catherine':'Yekaterina','sigurd':'Siegrid','saad':'Sade','lupin':'Arsène Robin','hel':'Hela','gabriell':'Gabriel'}
def nice(s): return FIX.get(s, s.replace('-',' ').title())
def who(node, fallback_id):
    o=owners(node); lab=set()
    for a,b,s in o:
        if a=='(unlinked skill)':
            oo,v=owner_of_skill(s); lab|={f'{nice(x) if not x.startswith(("Relic","Myth","Enemy","Subclass","Equipment","Gear","Treasure","Summon","Season")) else x} ({y})' for x,y in oo}
        else: lab.add(f'{nice(a) if not a.startswith(("Relic","Myth","Enemy","Subclass","Equipment","Gear","Treasure","Summon","Season")) else a} ({b})')
    if not lab:
        for k in (fallback_id//1000, fallback_id//10000, fallback_id//100):
            oo,v=owner_of_skill(k)
            if oo: lab|={f'{nice(x)} ({y}, by id)' for x,y in oo}; break
    return sorted(lab) or ['(unknown)']
TYPE={2:'instant',3:'while buff lasts',28:'single hit',44:'scaled'}
res=collections.defaultdict(lambda: collections.defaultdict(set))
for r in rows('UniversalAction'):
    p=r['action_param_id']
    if p in WANT and r['action_type'] not in (5,7):
        for w in who(('UA',r['id']),r['id']):
            res[WANT[p]][w].add((TYPE.get(r['action_type'],f"type{r['action_type']}"), r['action_param'][:50]))
bt=D['BuffTrigger']; c=bt['cols']; print('BuffTrigger cols',c)
for rr in bt['rows']:
    d=dict(zip(c,rr))
    if d['prop_id'] in WANT:
        res[WANT[d['prop_id']]][f'BuffTrigger {d["id"]}'].add(('trigger', str({k:v for k,v in d.items() if k not in ('prop_id',)})[:110]))
for p in WANT.values():
    if res[p]:
        print('==',p)
        for w,v in sorted(res[p].items()):
            print('   ',w,'|',' ; '.join(f'{a}: {b}' for a,b in sorted(v))[:170])
