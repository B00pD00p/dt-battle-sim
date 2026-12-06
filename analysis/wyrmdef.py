import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import paths as DTP
exec(open(os.path.join(HERE,'pool_owners.py')).read().split("out=collections.defaultdict")[0])
P2=dict(l.split(' ',1) for l in open(DTP.PROPS).read().splitlines())
js=open(DTP.PAGE_JS,encoding='utf-8').read()
wn={int(m.group(1)):m.group(2) for m in re.finditer(r'\{"id":(\d+),"quality":\d+,"factions":\[[\d,]*\],"name":"([^"]+)"',js)}
for r in rows('MythsSkill'):
    w=r['id']//100
    for s in I(r['__BIN__Skill']): OWN[s].add((f'Wyrm {wn.get(w,w)}','skill'))
    if r['TalentSkill']>0: OWN[r['TalentSkill']].add((f'Wyrm {wn.get(w,w)}','talent'))
for r in rows('Myths'):
    if r['MythSkill']>0: OWN[r['MythSkill']].add((f'Wyrm {wn.get(r["id"],r["id"])}','MythSkill'))
    for s in I(r['__BIN__GeneralAttack']): OWN[s].add((f'Wyrm {wn.get(r["id"],r["id"])}','basic'))
for r in rows('MythsRelation'):
    if r['RelationEffect']>0: OWN[r['RelationEffect']].add((f'Wyrm relation {r["id"]}',f'cond {r["ConditionType"]}'))
DEF={62,63,402,403,410,411,412,420,421,502,503,510,511,512,520,521}
res=collections.defaultdict(set)
for r in rows('UniversalAction'):
    p=r['action_param_id']
    if p in DEF and r['action_type'] not in (5,7):
        o=owners(('UA',r['id'])); lab=set()
        for a,b,s in o:
            if a=='(unlinked skill)':
                oo,v=owner_of_skill(s); lab|={f'{x}|{y}|{s}' for x,y in oo} or {f'?{s}'}
            else: lab.add(f'{a}|{b}|{s}')
        for l in lab:
            if 'Wyrm' in l or '?' in l: res[l].add((P2.get(str(p)),r['action_type'],r['action_param'][:60],r['id']))
for k,v in sorted(res.items()):
    print(k); [print('     ',x) for x in sorted(v)[:6]]
