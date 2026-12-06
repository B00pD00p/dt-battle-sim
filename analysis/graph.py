import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import paths as DTP
import sys,collections,json,re; sys.path.insert(0,HERE)
from dt import *
P=collections.defaultdict(set)   # child node -> parent nodes
def rows(t):
    c=D[t]['cols']; return [dict(zip(c,r)) for r in D[t]['rows']]
def I(v):
    try: return ints(v)
    except Exception: return []
for t in ('ASkillFactor','PSkillFactor','BuffFactor','BuffHaloLogic','ProjectileLogic'):
    for r in rows(t):
        for a in I(r['__BIN__action']): P[('UA',a)].add((t,r['id']))
for t in ('ASkill','ASkillJump'):
    for r in rows(t):
        for a in I(r['__BIN__cost_action']): P[('UA',a)].add((t,r['id']))
        for it in I(r['__BIN__step_list']): P[('ASkillItem',it)].add((t,r['id']))
for r in rows('ASkill'):
    for j in I(r['__BIN__step_jump_info']):
        if row('ASkillJump',j): P[('ASkillJump',j)].add(('ASkill',r['id']))
for r in rows('ASkillItem'):
    for f in I(r['__BIN__askill_factor_id']): P[('ASkillFactor',f)].add(('ASkillItem',r['id']))
for r in rows('PSkill'):
    for f in I(r['__BIN__pskill_factor']): P[('PSkillFactor',f)].add(('PSkill',r['id']))
for r in rows('Buff'):
    for f in I(r['__BIN__buff_factor']): P[('BuffFactor',f)].add(('Buff',r['id']))
for r in rows('BuffHalo'):
    for k in ('__BIN__logic_create','__BIN__logic_in','__BIN__logic_out'):
        for f in I(r[k]): P[('BuffHaloLogic',f)].add(('BuffHalo',r['id']))
for r in rows('BuffFactor'):
    fp=r['factor_param']
    if isinstance(fp,str) and fp.isdigit() and row('BuffHalo',int(fp)): P[('BuffHalo',int(fp))].add(('BuffFactor',r['id']))
for r in rows('Projectile'):
    for k in ('__BIN__logic_create','__BIN__logic_destroy','__BIN__logic_in','__BIN__logic_out','__BIN__logic_trigger'):
        for f in I(r[k]): P[('ProjectileLogic',f)].add(('Projectile',r['id']))
for r in rows('UniversalAction'):
    if r['action_type']==5 and row('Buff',r['action_param_id']): P[('Buff',r['action_param_id'])].add(('UA',r['id']))
    if r['action_type']==7 and row('Projectile',r['action_param_id']): P[('Projectile',r['action_param_id'])].add(('UA',r['id']))
for r in rows('BattleSkill'):
    for a in I(r['__BIN__askill_id']): P[('ASkill',a)].add(('BattleSkill',r['id']))
    for a in I(r['__BIN__pskill_id']): P[('PSkill',a)].add(('BattleSkill',r['id']))
    if r['ultraskill_id'] and r['ultraskill_id']>0: P[('ASkill',r['ultraskill_id'])].add(('BattleSkill',r['id']))
# owners of BattleSkills
heroes={int(k):v for k,v in json.load(open(DTP.HEROES)).items()}
OWN=collections.defaultdict(set)
def nm(h): return heroes.get(h) or heroes.get(h%10000 if h>90000 else h) or f'hero{h}'
for r in rows('Heroes'):
    for s in I(r['__BIN__GeneralAttack']): OWN[s].add((nm(r['id']),'Basic attack'))
for r in rows('HeroesSkill'):
    h=r['id']//100
    for s in I(r['__BIN__Skill']): OWN[s].add((nm(h),'Skill'))
    if r['TalentSkill']>0: OWN[r['TalentSkill']].add((nm(h),'Talent'))
    if r['UltraSkill']>0: OWN[r['UltraSkill']].add((nm(h),'Ultimate'))
js=open(DTP.ENGINE_JS).read()
for m in re.finditer(r'\{"id":(\d+),"slug":"([a-z0-9_\-]+)","quality":\d+,"post".*?"awake":(\[\[.*?\]\]\]),',js):
    try: aw=json.loads(m.group(3))
    except Exception: continue
    for lvl,ids in aw:
        for s in ids: OWN[s].add((m.group(2),f'Awakening {lvl}'))
relics={}
for m in re.finditer(r'\{"id":(\d+),"owner":(\d+),"quality":\d+,"name":"((?:[^"\\]|\\.)*)"',js): relics[int(m.group(1))]=(m.group(3).replace("\\'","'"),int(m.group(2)))
for r in rows('Property'):
    for i,s in enumerate(I(r['__BIN__BattleLogic'])):
        if i%2==1 and s>0:
            n,o=relics.get(r['id'],(f'relic{r["id"]}',0)); OWN[s].add((f'Relic: {n}'+(f' ({nm(o)})' if o else ''),f'rank {(i+1)//2}'))
for r in rows('MythMagic'):
    for k in ('__BIN__Skill','__BIN__ChildSkill'):
        for s in I(r[k]): OWN[s].add((f'Myth Magic {r["id"]}','skill'))
for r in rows('MonsterSkill'):
    for k in ('__BIN__AddSkill','__BIN__GeneralAttack','__BIN__PostSkill','__BIN__Skill','__BIN__TalentSkill','__BIN__UltraSkill'):
        for s in I(r[k]): OWN[s].add(('Enemy/monster',''))
for r in rows('ASkillStrategy'):
    for s in I(r['__BIN__BattleSkillList']): OWN[s].add(('Enemy/monster',''))
for r in rows('Minion'):
    for s in I(r['__BIN__skills']): OWN[s].add(('Summon/minion',str(r['id'])))
for r in rows('Equipments'):
    if r['Skill']>0: OWN[r['Skill']].add(('Equipment',''))
for r in rows('EquipmentsExSkill'):
    if r['SuitSkill']>0: OWN[r['SuitSkill']].add(('Gear set',''))
def owners(node,seen=None):
    seen=seen if seen is not None else set()
    if node in seen: return set()
    seen.add(node)
    out=set()
    if node[0]=='BattleSkill':
        o=OWN.get(node[1])
        return {(a,b,node[1]) for a,b in o} if o else {('(unlinked skill)','',node[1])}
    for p in P.get(node,()): out|=owners(p,seen)
    return out
