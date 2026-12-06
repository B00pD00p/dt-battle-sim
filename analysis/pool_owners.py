import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import paths as DTP
import sys,collections,re; sys.path.insert(0,HERE)
exec(open(os.path.join(HERE,'report.py')).read().split("t=D['UniversalAction']")[0])
exec(open(os.path.join(HERE,'pools.py')).read().split('if __name__')[0])
js=open(DTP.ENGINE_JS).read()
mm={int(m.group(1)):m.group(2) for m in re.finditer(r'\{"id":(\d+),"type":\d+,"faction":\d+,"qualities":\[[\d,]*\],"name":"([^"]+)"',js)}
for r in rows('MythMagic'):
    for k in ('__BIN__Skill','__BIN__ChildSkill'):
        for s in I(r[k]): OWN[s]={(f'Myth Magic: {mm.get(r["id"],r["id"])}','')}
# awakening generic names
def label(s):
    o,v=owner_of_skill(s)
    if o: return sorted(f'{a}|{b}' for a,b in o)
    return [f'?skill {s}']
out=collections.defaultdict(lambda: collections.defaultdict(set))
for r in rows('BattleSkill'):
    if not r['__BIN__attribute']: continue
    for p,val in (p_strs(B(r['__BIN__attribute'])) or []):
        if p in WANT:
            for l in label(r['id']): out[WANT[p]][l].add(val)
for p in WANT.values():
    print('==',p)
    for l,v in sorted(out[p].items()): print('   ',l,'|',sorted(v,key=lambda x:float(x.split('-')[0]))[:6])

print('\n\n######## COMPACT')
FIX={'catherine':'Yekaterina','sigurd':'Siegrid','saad':'Sade','lupin':'Arsène Robin','hel':'Hela','gabriell':'Gabriel','oberonnie':'Oberonnie'}
def nice(s): return FIX.get(s, s.replace('-',' ').title())
for p in WANT.values():
    aw=collections.Counter(); others=collections.defaultdict(set)
    for l,v in out[p].items():
        who,slot=l.split('|',1) if '|' in l else (l,'')
        if slot.startswith('Awakening'): aw[(slot,tuple(sorted(v)))]+=1
        elif who.startswith('Relic'):
            others[re.sub(r'\|rank.*','',who)].update(v)
        else: others[f'{nice(who)} ({slot.strip() or "-"})'].update(v)
    print('==',p, '| awakenings:',dict(aw))
    for k,v in sorted(others.items()):
        vs=sorted(v,key=lambda x:float(x.split('-')[0])); print('   ',k, vs[0] if len(vs)==1 else f'{vs[0]}–{vs[-1]}')
