# Arcane set (2 pc, Overdrive cost -1) with Efficiency Mastery / Aether Roar, vs Kurumi (Sharpshooter).
import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'r10.py')).read().split('bands=[')[0])
bands=[(15,30),(31,60),(61,90)]
for mx in (True, False):
    K = band(M.kurumi, 1, bands, maxed=mx, sub='sharpshooter')
    print('===', 'MAX' if mx else 'MIN')
    for dc,wc in (('efficiency','aether'),('efficiency','rallying'),('efficiency','blessed'),('radiant','aether'),('radiant','rallying')):
        for g in ('arcane_haste','arcane_cd'):
            v = band(M.tohka, 40, bands, maxed=mx, sub='duelist', dcall=dc, wcry=wc, gear=g)
            print('  %-10s %-9s %-12s %5.0f%% %5.0f%% %5.0f%%' % (dc,wc,g,*[100*v[i]/K[i] for i in range(3)]))
