import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import paths as DTP
import sys; sys.path.insert(0,HERE)
from dt import *
def show(t,i,ind=0):
    r=row(t,i); p='  '*ind
    if r is None: print(p,t,i,'MISSING'); return r
    out={}
    for k,v in r.items():
        if k.startswith('__BIN__'):
            try: v=ints(v)
            except Exception: v='?'
        if v in ('',[],None,0,-1): continue
        out[k]=v
    print(p,t,i,{k:(str(v)[:160]) for k,v in out.items() if not k.startswith('Lang') and k not in ('SkillIcon','behitEffect','EffectDes')})
    return r
def action(i,ind):
    r=show('UniversalAction',i,ind)
    if not r: return
    at=r['action_type']
    if at==5:  # buff add
        bid=int(str(r['action_param']).split(',')[0]) if r['action_param'] else r.get('action_param_id')
        for cand in [r.get('action_param_id'), r['action_param']]:
            try:
                b=row('Buff',int(str(cand).split(',')[0]))
                if b: buff(int(str(cand).split(',')[0]),ind+1); break
            except Exception: pass
def buff(i,ind):
    r=show('Buff',i,ind)
    if not r: return
    for f in ints(r['__BIN__buff_factor']):
        bf=show('BuffFactor',f,ind+1)
        if bf:
            for a in ints(bf['__BIN__action']): action(a,ind+2)
def pskill(i,ind):
    r=show('PSkill',i,ind)
    if not r: return
    for f in ints(r['__BIN__pskill_factor']):
        pf=show('PSkillFactor',f,ind+1)
        if pf:
            for a in ints(pf['__BIN__action']): action(a,ind+2)
def bskill(i):
    r=show('BattleSkill',i)
    for p in ints(r['__BIN__pskill_id']): pskill(p,1)
for s in map(int,sys.argv[1:]): bskill(s)
