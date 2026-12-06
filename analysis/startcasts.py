import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import paths as DTP
exec(open(os.path.join(HERE,'startfx.py')).read().split('res=[]')[0])
import json
COND={dict(zip(D['UniversalCondition']['cols'],r))['id']:dict(zip(D['UniversalCondition']['cols'],r)) for r in D['UniversalCondition']['rows']}
def timeline(a):
    A=AS[a]; t=0; events=[]
    for it in L(A,'step_list'):
        I=AI.get(it)
        if not I: continue
        for f in L(I,'askill_factor_id'):
            F=AF.get(f)
            if not F: continue
            acts=[(UA[x]['action_type'],UA[x]['action_param_id']) for x in L(F,'action') if x in UA]
            if acts: events.append((t+(F.get('delay_time') or 0),acts,it))
        t+=I.get('duration') or 0
    events.sort(key=lambda e:e[0])
    return events,t
out=[]
for a,A in AS.items():
    s=str(a)
    if len(s)!=8 or s[:4] not in H: continue
    if A['skill_type'] not in (2,5,6): continue
    cb=L(A,'cd_begin'); cd=L(A,'cd_duration')
    if not cb or cb[0]!=0: continue
    ev,total=timeline(a)
    cond=A['conditions']
    out.append(dict(hero=H[s[:4]],a=a,type=A['skill_type'],cd=cd[:1],team_cd=A['team_cd'],asflag=A['attack_speed_flag'],prio=A['priority'],rel=A['release_distance'],cond=cond,condf=' & '.join(str(COND.get(int(c),{}).get('func','')) for c in re.findall(r'\d+',cond or '')),first=ev[0][0] if ev else None,firstacts=ev[0][1][:3] if ev else None,events=[(e[0],e[1][:2]) for e in ev[:4]],total=total))
json.dump(out,open(os.path.join(DTP.OUT,'startcasts.json'),'w'))
for o in sorted(out,key=lambda o:(o['cond']!='',o['hero'])):
    print(o['hero'].ljust(14),o['a'],'t',o['type'],'cd',o['cd'],'tcd',o['team_cd'],'AS',o['asflag'],'pr',o['prio'],'rng',o['rel'],'|first',o['first'],o['firstacts'],'| total',o['total'],'| cond',o['condf'][:60])
