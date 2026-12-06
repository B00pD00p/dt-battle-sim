import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import paths as DTP
import sys,json,collections; sys.path.insert(0,HERE)
from dt import *
H=json.load(open(DTP.HEROES))
def T(t): c=D[t]['cols']; return {dict(zip(c,r))['id']:dict(zip(c,r)) for r in D[t]['rows']}
PS,PF,UA,BF,BU,AS=T('PSkill'),T('PSkillFactor'),T('UniversalAction'),T('BuffFactor'),T('Buff'),T('ASkill')
def L(d,k):
    v=d.get('__BIN__'+k)
    try: return ints(v) if v else []
    except Exception: return []
EV={1:'BattlefieldBegin',4:'BattleBegin',30:'CreateRole',36:'BirthFinish'}
def acts_from_factor(F,depth=0,seen=None):
    seen=seen or set(); out=[]
    for a in L(F,'action'):
        if a in seen: continue
        seen.add(a); A=UA.get(a)
        if not A: continue
        out.append(A)
        if A['action_type']==5 and A['action_param_id'] in BU and depth<2:
            for bf in L(BU[A['action_param_id']],'buff_factor'):
                G=BF.get(bf)
                if G and G.get('exe_time')==1 and G.get('factor_type')==1 and (G.get('exe_begin_time') or 0)<=1000:
                    out+=acts_from_factor(G,depth+1,seen)
    return out
rows=[]
for p,P in PS.items():
    if P['trigger_event'] not in EV: continue
    for f in L(P,'pskill_factor'):
        F=PF.get(f)
        if not F: continue
        for A in acts_from_factor(F):
            if A['action_type'] in (29,20):
                sk=A['action_param_id']; S=AS.get(sk)
                s=str(p); own=H.get(s[:4],'?'+s[:4])
                rows.append((own,p,EV[P['trigger_event']],A['action_type'],sk, S and S.get('attack_speed_flag'), S and S.get('skill_type'), F.get('exe_begin_time') if 'exe_begin_time' in F else F.get('delay')))
for r in sorted(set(rows),key=str): print(r)
print([k for k in PF[next(iter(PF))].keys()])
