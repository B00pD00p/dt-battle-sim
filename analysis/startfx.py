import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import paths as DTP
import sys,json,collections,re; sys.path.insert(0,HERE)
from dt import *
H=json.load(open(DTP.HEROES))
def T(t): c=D[t]['cols']; return {dict(zip(c,r))['id']:dict(zip(c,r)) for r in D[t]['rows']}
PS,PF,UA,BF,BU,AS,AI,AF,BS=T('PSkill'),T('PSkillFactor'),T('UniversalAction'),T('BuffFactor'),T('Buff'),T('ASkill'),T('ASkillItem'),T('ASkillFactor'),T('BattleSkill')
def L(d,k):
    v=d.get('__BIN__'+k)
    try: return ints(v) if v else []
    except Exception: return []
# owners
owner={}
def setown(bs,label):
    B=BS.get(bs)
    if not B: return
    for p in L(B,'pskill_id'): owner.setdefault(('p',p),label)
    for a in L(B,'askill_id'): owner.setdefault(('a',a),label)
NPN={}
pg=open(DTP.PAGE_JS,encoding='utf-8').read()
for m in re.finditer(r'\{"id":(\d+),"owner":(\d+),"quality":\d+,"name":"([^"]+)"',pg): NPN[int(m.group(1))]=(m.group(3),int(m.group(2)))
SJ={int(m.group(1)):m.group(2) for m in re.finditer(r'\{"id":(\d+),"name":"([^"]+)","cls"',pg)}
SETN={int(m.group(1)):m.group(2) for m in re.finditer(r'\{"id":(\d+),"name":"([^"]+)","need"',pg)}
for pid,P in T('Property').items():
    nm=NPN.get(pid,(str(pid),0))[0]
    for key,tag in (('BattleLogic',''),('SpBattleLogic',', owner bonus')):
        rank=None
        for x in L(P,key):
            if 0<x<=10: rank=x; continue
            if x: setown(x,f'NP {nm} (from rank {rank}{tag})')
for j,nm in SJ.items(): setown(j,f'Subclass {nm}')
for e,E in T('EquipmentsExSkill').items(): setown(E['SuitSkill'],f'Gear set {SETN.get(e,e)}')
def own(kind,i):
    if (kind,i) in owner: return owner[(kind,i)]
    s=str(i)
    if len(s) in (8,9) and s[:4] in H: return 'Hero '+H[s[:4]]
    return None
EV={1:'BattlefieldBegin',4:'BattleBegin',30:'CreateRole',24:'Timer'}
ACTN={2:'stat/damage',5:'buff',7:'projectile',20:'skill add',29:'play skill',4:'attack state',16:'move',40:'force HP',43:'random buff',6:'buff remove',3:'prop mod',27:'?27',41:'skill point',33:'minion?'}
def summarize(F):
    out=[]
    for a in L(F,'action'):
        A=UA.get(a)
        if not A: continue
        t=A['action_type']; out.append((t,A['action_param_id']))
    return out
res=[]
for p,P in PS.items():
    ev=P['trigger_event']
    if ev not in (1,4,30): continue
    o=own('p',p)
    if not o: continue
    facs=[]
    for f in L(P,'pskill_factor'):
        F=PF.get(f)
        if not F: continue
        facs.append((f,F.get('delay_time') or 0,summarize(F)))
    res.append(dict(p=p,owner=o,ev=EV[ev],order=P['trigger_order'],cond=P['conditions'],rel=L(P,'trigger_limit_relation'),facs=facs))
json.dump(res,open(os.path.join(DTP.OUT,'startfx.json'),'w'),default=str)
c=collections.Counter((r['ev']) for r in res); print(c)
print(collections.Counter(r['owner'].split(' ')[0] for r in res))
