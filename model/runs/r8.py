import sys; import os; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import damage_model, random
from damage_model import *
def band(f, seeds, bands, **kw):
    acc = [0.0]*len(bands)
    for sd in range(seeds):
        random.seed(sd); damage_model.TL = []; f(91, **kw); tl = damage_model.TL; damage_model.TL = None
        for i,(lo,hi) in enumerate(bands):
            acc[i] += sum(tl[T]/T for T in range(lo,hi+1))/(hi-lo+1)/seeds
    return acc
bands = [(15,30),(31,60),(61,90)]
lines = {  # one top-quality gear substat line each, plus other stat sources
 '+6% ATK (substat)': {'atk':6}, '+6% Attack Speed (substat)': {'as':6}, '+60 Crit (substat)': {'crit':60},
 '+6% Crit Damage (substat)': {'cdmg':6}, '+3 Haste (substat)': {'haste':3},
 '+1000 Penetration': {'arp':1000}, '+10% Defense Ignore': {'ign':10}, '+10 Bonus Damage': {'bonus':10},
 '+10% Overdrive Damage': {'od':10}, '+150 Accuracy': {'acc':150}, '+150 Break': {'brk':150}, '+150 Crit': {'crit':150},
}
units = [('Kurumi (Sharpshooter)', kurumi, 1, {'sub':'sharpshooter'}), ('Kurumi (Scout)', kurumi, 1, {'sub':'scout'}),
         ('Tohka (Arcane Duelist)', tohka, 80, {'sub':'duelist'})]
for name, f, sd, kw in units:
    damage_model.X = {}; base = band(f, sd, bands, maxed=True, **kw)
    print('==', name)
    res=[]
    for lab, x in lines.items():
        damage_model.X = dict(x); v = band(f, sd, bands, maxed=True, **kw); damage_model.X = {}
        res.append((lab, [100*(v[i]/base[i]-1) for i in range(3)]))
    for lab, g in sorted(res, key=lambda r: -sum(r[1])):
        print('  %-28s %+5.1f%% %+5.1f%% %+5.1f%%' % (lab, *g))
