import sys; import os; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from damage_model import *
tot=lambda d: sum(d.values())
def cmp(label, **kw):
    out=[]
    for T in (15,30,60):
        a=tot(kurumi(T,sub='scout',**kw)); b=tot(kurumi(T,sub='sharpshooter',**kw))
        out.append('%+.0f%%'%(100*(b/a-1)))
    print('%-55s Sharpshooter vs Scout (15/30/60s): %s'%(label,' / '.join(out)))
for mx in (True,False):
    print('=== howlkins', 'MAX' if mx else 'MIN')
    cmp('baseline (frames on)', maxed=mx)
    cmp('baseline, continuous time (old model)', maxed=mx, frames=False)
    cmp('~100% crit (crit +1500)', maxed=mx, crit_add=1500)
    cmp('~50% crit', maxed=mx, crit_add=750-(450 if mx else 100)+200)
    cmp('no AS cap', maxed=mx, as_cap=10000)
    cmp('no Wild Advance (well under cap)', maxed=mx, wild_adv=False)
    cmp('no Wild Advance, no Agility', maxed=mx, wild_adv=False, agility=False)
    cmp('no Wild Advance + ~100% crit', maxed=mx, wild_adv=False, crit_add=1500)
    cmp('single target', maxed=mx, tz=1)
    cmp('Zayin pierces 4', maxed=mx, tz=4)
    cmp('PvE-like: enemy crit res 0', maxed=mx, crit_res=0)
