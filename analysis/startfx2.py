import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import paths as DTP
exec(open(os.path.join(HERE,'startfx.py')).read().split('res=[]')[0])
import json
res=json.load(open(os.path.join(DTP.OUT,'startfx.json')))
def buffinfo(b):
    B=BU.get(b)
    if not B: return None
    life=L(B,'life_circle'); fts=[BF[f]['factor_type'] for f in L(B,'buff_factor') if f in BF]
    return life[:1],fts
def visible(r):
    vis=[]
    for f,delay,acts in r['facs']:
        for t,pid in acts:
            if t==5:
                bi=buffinfo(pid)
                if bi and bi[0] and bi[0][0]>0: vis.append(('timed buff',pid,bi[0][0],delay))
                elif bi and any(ft in (1,) for ft in bi[1]):
                    # factor type1 = action-on-time; check exe_time 1 with begin 0
                    for fid in L(BU[pid],'buff_factor'):
                        G=BF.get(fid)
                        if G and G['factor_type']==1 and G.get('exe_time')==1:
                            sub=[(UA[a]['action_type'],UA[a]['action_param_id']) for a in L(G,'action') if a in UA]
                            if any(s[0] in (2,7,20,29,4,16,40,5,43) for s in sub): vis.append(('buff-runs',pid,G.get('exe_begin_time') or 0,G.get('exe_loop_circle'),sub[:3],delay))
            elif t in (7,20,29,4,16,40,43): vis.append((ACTN.get(t,t),pid,delay))
            elif t==2: vis.append(('prop',pid,delay))
    return vis
heroes=set(sys.argv[1:])
for r in res:
    v=visible(r)
    if not v: continue
    if heroes and not any(h in r['owner'] for h in heroes): continue
    print(r['owner'],'|',r['p'],r['ev'],'ord',r['order'],'cond',r['cond'] or '-','|',v[:5])
