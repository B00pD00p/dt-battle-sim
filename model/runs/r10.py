# Tohka wyrmspell / gear combinations vs Kurumi (Sharpshooter). Band-averaged damage per second.
import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import random, damage_model as M
def band(f, seeds, bands, **kw):
    acc = [0.0]*len(bands)
    for sd in range(seeds):
        random.seed(sd); M.TL = []; f(91, **kw); tl = M.TL; M.TL = None
        for i,(lo,hi) in enumerate(bands):
            acc[i] += sum(tl[T]/T for T in range(lo,hi+1))/(hi-lo+1)/seeds
    return acc
bands=[(15,30),(31,60),(61,90)]
for mx in (True, False):
    K = band(M.kurumi, 1, bands, maxed=mx, sub='sharpshooter')
    print('=== howlkins/artifacts', 'MAX' if mx else 'MIN', '| Tohka (Arcane Duelist) damage as % of Kurumi (Sharpshooter), fights 15-30 / 31-60 / 61-90 s')
    rows=[]
    for dc in ('radiant','efficiency','legacy'):
        for wc in ('rallying','aether','blessed'):
            for g in ('haste','mix','cd'):
                v = band(M.tohka, 40, bands, maxed=mx, sub='duelist', dcall=dc, wcry=wc, gear=g)
                rows.append((dc,wc,g,[100*v[i]/K[i] for i in range(3)]))
    for dc,wc,g,r in rows:
        print('  %-10s %-9s %-5s %5.0f%% %5.0f%% %5.0f%%' % (dc,wc,g,*r))
