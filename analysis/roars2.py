import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import paths as DTP
exec(open(os.path.join(HERE,'roars.py')).read().split('import sys')[0])
s=open(DTP.ENGINE_PRETTY).read()
i=s.find('"Game.Table", "EnumEvent"'); j=s.find(']),',i); ev=dict(re.findall(r'\[(\d+),\s*"([^"]+)"\]',s[i:j]))
def targets_of_buff(bid):
    # factors that add this buff -> their select_target filter
    out=set()
    for ua in P.get(('Buff',bid),()):
        for f in P.get(ua,()):
            fr=row(f[0],f[1])
            if not fr: continue
            st=row('UniversalSelectTarget',fr.get('select_target',0))
            if st:
                fl=row('UniversalFilter',st['filter']) if st['filter'] else None
                out.add(f"src{st['source']}/iff{fl['iff'] if fl else '-'}/{fl['prop_func'] if fl and fl['prop_func'] else ''}")
            # trigger event
            for pp in P.get(f,()):
                if pp[0]=='PSkill':
                    out.add('on '+ev.get(str(row('PSkill',pp[1])['trigger_event']),'?'))
    return out
for mid in range(80301,80329):
    r=row('MythMagic',mid); sk=set(I(r['__BIN__Skill']))|set(I(r['__BIN__ChildSkill']))
    seen=set()
    for x in sk: down(('BattleSkill',x),seen)
    rows_=[]
    for x in seen:
        if x[0]=='BuffFactor':
            b=row('BuffFactor',x[1])
            if b['factor_type']==2:
                pid,val=str(b['factor_param']).split(';',1)
                bufs=[p[1] for p in P.get(x,()) if p[0]=='Buff']
                tg=set()
                for bb in bufs: tg|=targets_of_buff(bb)
                rows_.append((P2.get(pid,pid),val[:30],tuple(sorted(tg))[:3]))
    print(mid, mm[mid])
    for k in sorted(set(rows_))[:3]: print('     ',k)
