import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import paths as DTP
import sys,collections,re; sys.path.insert(0,HERE)
from dt import *
# build reverse index over BIN int lists and ints across ALL tables (including factor tables)
rev=collections.defaultdict(list)
for t,tb in D.items():
    c=tb['cols']
    if 'id' not in c: continue
    k=c.index('id')
    for r in tb['rows']:
        for col,v in zip(c,r):
            if col=='id': continue
            vals=[]
            if col.startswith('__BIN__') and isinstance(v,str):
                try: vals=ints(v)
                except Exception: vals=[]
            elif isinstance(v,int) and col in ('action_param_id','factor_param','ultraskill_id'):
                vals=[v]
            elif isinstance(v,str) and col in ('action_param','factor_param'):
                vals=[int(x) for x in re.findall(r'\d+',v)] if re.fullmatch(r'[\d,;|_]+',v or '') else []
            for x in vals: rev[(x)].append((t,col,r[k]))
def up(x,depth=0,seen=None):
    seen=seen or set()
    if depth>7 or x in seen: return
    seen.add(x)
    ps=[p for p in rev.get(x,[]) if p[0] in ('ASkillFactor','PSkillFactor','BuffFactor','BuffHaloLogic','ProjectileLogic','ASkillItem','ASkill','ASkillJump','PSkill','BattleSkill','Buff','BuffHalo','Projectile','UniversalAction','Heroes','HeroesSkill','MonsterSkill','Property','MythMagic','EquipmentsExSkill','Equipments','Minion','Mastery','MasteryFactor','Treasure','Blessing','Rune')]
    for p in ps[:4]:
        print('  '*depth, x,'<-',p)
        if p[0] in ('Heroes','HeroesSkill','MonsterSkill','Property','MythMagic','EquipmentsExSkill','Minion','Treasure','Blessing','Rune','MasteryFactor'): continue
        up(p[2],depth+1,seen)
for a in map(int,sys.argv[1:]):
    print('== action',a); up(a)
