import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import paths as DTP
import sys,json,re,collections; sys.path.insert(0,HERE)
from dt import *
H=json.load(open(DTP.HEROES))
def T(t): c=D[t]['cols']; return {dict(zip(c,r))['id']:dict(zip(c,r)) for r in D[t]['rows']}
PS,PF,UA,BF,BU=T('PSkill'),T('PSkillFactor'),T('UniversalAction'),T('BuffFactor'),T('Buff')
def L(d,k): 
    v=d.get('__BIN__'+k); 
    try: return ints(v) if v else []
    except Exception: return []
seen=set()
def buff_as(b,depth=0,path=()):
    """return list of (buff, value-expr) changing 151 within buff b (and buffs it adds)"""
    out=[]
    if b not in BU or (b,depth) in seen or depth>3: return out
    seen.add((b,depth))
    B=BU[b]
    for f in L(B,'buff_factor'):
        F=BF.get(f)
        if not F: continue
        fp=str(F.get('factor_param') or '')
        for m in re.finditer(r'(?:^|#)151;([^#]+)',fp): out.append((b,m.group(1),ints(B['__BIN__life_circle'])))
        for a in L(F,'action'): out+=act_as(a,depth+1,b)
    return out
def act_as(a,depth=0,ctx=None):
    A=UA.get(a); out=[]
    if not A: return out
    t=A['action_type']
    if t in (2,3) and A['action_param_id']==151: out.append(('action',A['action_param'],ctx))
    if t==5: out+=buff_as(A['action_param_id'],depth)
    if t==43:
        for x in str(A['action_param']).split('#'):
            try: out+=buff_as(int(x.split('_')[0]),depth)
            except: pass
    return out
EV={1:'BattlefieldBegin',4:'BattleBegin',30:'CreateRole',33:'CreateRole_Note',36:'Role_BirthFinish'}
res=collections.defaultdict(list)
for p,P in PS.items():
    if P['trigger_event'] not in EV: continue
    hits=[]
    for f in L(P,'pskill_factor'):
        F=PF.get(f)
        if not F: continue
        for a in L(F,'action'): hits+=act_as(a)
    if hits:
        s=str(p); owner=H.get(s[:4]) if len(s)==8 else None
        res[(owner or s)].append((p,EV[P['trigger_event']],P['conditions'],hits))
for k,v in sorted(res.items(),key=lambda x:str(x[0])):
    for p,ev,cond,h in v: print(k,'|',p,ev,'cond',cond,'|',h[:4])
