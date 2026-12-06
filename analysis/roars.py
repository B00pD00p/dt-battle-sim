import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import paths as DTP
exec(open(os.path.join(HERE,'graph.py')).read())
P2=dict(l.split(' ',1) for l in open(DTP.PROPS).read().splitlines())
js=open(DTP.ENGINE_JS,encoding='utf-8').read()
mm={int(m.group(1)):(m.group(5),int(m.group(3))) for m in re.finditer(r'\{"id":(\d+),"type":(\d+),"faction":(\d+),"qualities":\[([\d,]*)\],"name":"([^"]+)"',js)}
C=collections.defaultdict(set)
for ch,ps in P.items():
    for p in ps: C[p].add(ch)
def down(n,seen):
    if n in seen: return
    seen.add(n)
    for c in C.get(n,()): down(c,seen)
import sys
want_ids=[int(x) for x in sys.argv[1:]] if len(sys.argv)>1 else [k for k in mm if 80301<=k<=80328]
for mid in want_ids:
    r=row('MythMagic',mid)
    sk=set(I(r['__BIN__Skill']))|set(I(r['__BIN__ChildSkill']))
    seen=set()
    for s in sk: down(('BattleSkill',s),seen)
    acts=[row('UniversalAction',x[1]) for x in seen if x[0]=='UA']
    props=collections.defaultdict(set)
    for a in acts:
        if a['action_type'] in (2,3,28,44) and a['action_param_id']>0 and str(a['action_param_id']) in P2:
            props[P2[str(a['action_param_id'])]].add(a['action_param'][:40])
    # skill attributes
    for s in sk:
        b=row('BattleSkill',s)
        if b and b['__BIN__attribute']:
            for x in strs(b['__BIN__attribute']):
                for k,v in re.findall(r'(?:^|&)(\d+)[-_]([-\d.]+)',x): props['attr '+P2.get(k,k)].add(v)
    filt=set()
    for x in seen:
        if x[0] in ('PSkillFactor','ASkillFactor','BuffFactor'):
            f=row(x[0],x[1]); st=row('UniversalSelectTarget',f.get('select_target',0)) if f else None
            if st and st['filter']:
                fl=row('UniversalFilter',st['filter']); 
                if fl and fl['prop_func']: filt.add(fl['prop_func'])
    print(mid, mm.get(mid), '| filters:',sorted(filt)[:4])
    for k,v in sorted(props.items()): print('      ',k,'|',sorted(v)[:4])
