import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import paths as DTP
import sys; sys.path.insert(0,HERE)
exec(open(os.path.join(HERE,'graph.py')).read())
# extra owner tables
for r in rows('JobTree'):
    if r['Skill']>0: OWN[r['Skill']].add(('Subclass/job tree',''))
for r in rows('CountryJobLevel'):
    if r['Skill']>0: OWN[r['Skill']].add(('Country job level',''))
for r in rows('Myths'):
    if r.get('MythSkill',0)>0: OWN[r['MythSkill']].add((f'Myth {r["id"]}',''))
for r in rows('MythsSkill'):
    for s in I(r['__BIN__Skill']): OWN[s].add((f'Myth {r["id"]//100}','skill'))
    if r['TalentSkill']>0: OWN[r['TalentSkill']].add((f'Myth {r["id"]//100}','talent'))
for r in rows('AvBOSS'):
    for s in I(r['__BIN__BattleSkill']): OWN[s].add(('Enemy/monster',''))
for r in rows('NewExpeditionElf'):
    if r['Skill']>0: OWN[r['Skill']].add(('Expedition elf',''))
for r in rows('SeasonThemeType'):
    for s in I(r['__BIN__MasterySkill']): OWN[s].add(('Season theme effect',''))
for r in rows('Treasure'):
    for s in I(r['__BIN__BattleLogic']): OWN[s].add((f'Treasure {r["id"]}',''))
def owner_of_skill(s):
    if s in OWN: return OWN[s], ''
    t=s
    while t>=100:
        t//=10
        if t in OWN: return OWN[t], f' (variant {s} of {t})'
    return set(), ''
t=D['UniversalAction']; c=t['cols']
sel=[dict(zip(c,r)) for r in t['rows'] if r[c.index('action_type')]==2 and r[c.index('epu_flag')]==0 and r[c.index('other_param')] in (1,2)]
TYPE={1:'Phys',2:'Magic'}
for r in sel:
    o=owners(('UA',r['id']))
    lab=set()
    for a,b,s in o:
        if a=='(unlinked skill)':
            oo,v=owner_of_skill(s)
            for x,y in oo: lab.add(f'{x} | {y}{v}')
            if not oo: lab.add(f'?skill {s}')
        else: lab.add(f'{a} | {b}')
    ult=' ULT' if r['other_param2'] in (7,8) else ''
    print(f"{r['id']}\t{TYPE[r['other_param']]}{ult}\t{r['action_param'][:60]}\t{'; '.join(sorted(lab))[:300] or '-'}")
