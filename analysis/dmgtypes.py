import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import paths as DTP
import sys; sys.path.insert(0,HERE)
exec(open(os.path.join(HERE,'report.py')).read().split("t=D['UniversalAction']")[0])
import collections
res=collections.defaultdict(list)
for r in rows('UniversalAction'):
    if r['action_type']!=2 or r['other_param'] not in (3,6): continue
    o=owners(('UA',r['id'])); lab=set()
    for a,b,s in o:
        if a=='(unlinked skill)':
            oo,v=owner_of_skill(s); lab|={(x,y) for x,y in oo}
        else: lab.add((a,b))
    if not lab:
        for k in (r['id']//1000, r['id']//10000, r['id']//100):
            oo,v=owner_of_skill(k)
            if oo: lab|={(x,y+' (by id)') for x,y in oo}; break
    if not lab: lab={('(unknown)','')}
    for a,b in lab: res[(r['other_param'],a)].append((b,r['id'],r['action_param'][:70],r['epu_flag']))
for (t,a),v in sorted(res.items(), key=lambda kv:(kv[0][0], kv[0][1])):
    print(f'TYPE{t} | {a} | ' + ' || '.join(f'{b}: {p} [id {i}, flag {e}]' for b,i,p,e in v[:4]) + (f' (+{len(v)-4} more)' if len(v)>4 else ''))
