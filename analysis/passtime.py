import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import paths as DTP
exec(open(os.path.join(HERE,'startfx.py')).read().split('res=[]')[0])
import json
res=json.load(open(os.path.join(DTP.OUT,'startfx.json')))
def buff_events(b,t0,depth=0):
    """visible events from adding buff b at time t0"""
    B=BU.get(b); ev=[]
    if not B: return ev
    life=(L(B,'life_circle') or [0])[0]
    tag=B['buff_tag']
    statonly=True
    for f in L(B,'buff_factor'):
        G=BF.get(f)
        if not G: continue
        ft=G['factor_type']
        if ft==1 and G.get('exe_time') in (1,2):
            bt=G.get('exe_begin_time') or 0
            for a in L(G,'action'):
                A=UA.get(a)
                if not A: continue
                ty=A['action_type']
                if ty==5 and depth<3: ev+=buff_events(A['action_param_id'],t0+bt,depth+1)
                elif ty in (2,3,7,16,4,40,20,29,43,6): ev.append((t0+bt,f'{ACTN.get(ty,ty)} {A["action_param_id"]}'))
            statonly=False
        elif ft not in (2,13,17): statonly=False
    if life>0 or not statonly: ev.append((t0,f'buff {b} (tag {tag}, life {life})'))
    return ev
out={}
for r in res:
    evs=[]
    for f,d,acts in r['facs']:
        for ty,pid in acts:
            if ty==5: evs+=buff_events(pid,d)
            elif ty in (2,3,7,16,4,40,20,29,43,6): evs.append((d,f'{ACTN.get(ty,ty)} {pid}'))
    evs.sort()
    out[r['p']]=dict(owner=r['owner'],ev=r['ev'],order=r['order'],cond=r['cond'],events=evs)
json.dump(out,open(os.path.join(DTP.OUT,'passtime.json'),'w'))
if __name__=='__main__':
    for p,o in out.items():
        if o['events'] and (len(sys.argv)<2 or any(w in o['owner'] for w in sys.argv[1:])):
            print(o['owner'][:34].ljust(34),p,o['ev'][:6],o['order'],'cond',(o['cond'] or '-')[:14],'|',o['events'][:4])
