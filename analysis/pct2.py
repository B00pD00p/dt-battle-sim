import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import paths as DTP
import sys; sys.path.insert(0,HERE)
import pools
pools.WANT={110:'ATK G%',410:'Armor G%',510:'SPR G%',102:'ATK P%',402:'Armor P%',502:'SPR P%',120:'ATK skill%',420:'Armor skill%',520:'SPR skill%'}
f=pools.scan()
def num(v):
    try: return float(v)
    except: 
        try: return float(str(v).split('-')[0])
        except: return None
for p in pools.WANT:
    print('==',p,pools.WANT[p])
    for src,lst in sorted(f[p].items()):
        ns=[num(x[1]) for x in lst]; ns=[x for x in ns if x is not None]
        print('   %-55s %4d rows  min %-8s max %-8s e.g. %s'%(src,len(lst),min(ns) if ns else '',max(ns) if ns else '',[x[1] for x in lst[:3]]))
