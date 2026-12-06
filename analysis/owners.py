import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import paths as DTP
import sys,collections,json,re; sys.path.insert(0,HERE)
from dt import *
skip={'UniversalAction','BattleSkill','PSkill','PSkillFactor','ASkill','ASkillItem','ASkillFactor','BuffFactor','UniversalFunction','UniversalCondition'}
targets=set(int(x) for x in sys.argv[1:])
ref=collections.defaultdict(list)
for t,tb in D.items():
    if t in skip: continue
    c=tb['cols']; 
    if 'id' not in c: continue
    k=c.index('id')
    for r in tb['rows']:
        for col,v in zip(c,r):
            vals=[]
            if isinstance(v,int): vals=[v]
            elif isinstance(v,str) and col.startswith('__BIN__'):
                try: vals=ints(v)
                except Exception: vals=[]
                # also string-encoded lists
                try: vals+= [int(x) for s in strs(v) for x in re.findall(r'\d+',s)]
                except Exception: pass
            elif isinstance(v,str):
                vals=[int(x) for x in re.findall(r'\d{3,}',v)]
            for x in vals:
                if x in targets: ref[x].append((t,col,r[k]))
for x in sorted(targets): print(x, ref.get(x,[])[:6])
