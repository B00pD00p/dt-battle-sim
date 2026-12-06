# Kurumi with Lilith / Artemis / Chiron effects; Tohka with 2-3 ally Overdrives per own Overdrive. Faction-locked wyrmspells.
import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'r10.py')).read().split('bands=[')[0])
bands=[(15,30),(31,60),(61,90)]
N = int(os.environ.get('SEEDS', 40))
def dps(f, seeds, **kw): return band(f, seeds, bands, **kw)
for MX in (True, False):
    print('=== howlkins/artifacts', 'MAX' if MX else 'MIN')
    K0 = dps(M.kurumi, 1, maxed=MX, sub='sharpshooter')
    print(' Kurumi (Sharpshooter) with allies, % of Kurumi alone:')
    KT = {}
    for tag, kw in (('Lilith (Echo on 50% of hits)', dict(team=('lilith',))),
                    ('Lilith (data: no Echo check)', dict(team=('lilith',), lilith_echo=1.0)),
                    ('Artemis (Overdrive every 12 s)', dict(team=('artemis',))),
                    ('Chiron', dict(team=('chiron',))),
                    ('All three (Echo 50%)', dict(team=('lilith','artemis','chiron'))),
                    ('All three (Echo 25%, Artemis every 15 s)', dict(team=('lilith','artemis','chiron'), lilith_echo=0.25, artemis_every=15.0)),
                    ('All three (Echo 75%, Artemis every 10 s)', dict(team=('lilith','artemis','chiron'), lilith_echo=0.75, artemis_every=10.0))):
        v = dps(M.kurumi, 4, maxed=MX, sub='sharpshooter', **kw); KT[tag] = v
        print('  %-44s %5.0f%% %5.0f%% %5.0f%%' % (tag, *[100*v[i]/K0[i] for i in range(3)]))
    for sc in (False, True):
        v = dps(M.kurumi, 4, maxed=MX, sub='scout', team=('lilith','artemis','chiron'))
    K = KT['All three (Echo 50%)']
    vs = dps(M.kurumi, 4, maxed=MX, sub='scout', team=('lilith','artemis','chiron'))
    print('  %-44s %5.0f%% %5.0f%% %5.0f%%' % ('Scout instead, all three (Echo 50%)', *[100*vs[i]/K0[i] for i in range(3)]))
    print(' Tohka (Arcane Duelist) as % of Kurumi + all three (Echo 50%):')
    for apo in (None, 2, 3):
        lab = 'ally OD every 6 s' if apo is None else f'{apo} ally ODs per Tohka OD'
        for tag, kw in (('Gold: Radiant+Rallying  LW+Eagle  haste', dict(dcall='radiant', wcry='rallying', wa='pj', gear='haste')),
                        ('Gold: Radiant+Rallying  LW+Eagle  mix', dict(dcall='radiant', wcry='rallying', wa='pj', gear='mix')),
                        ('Blue: Efficiency+Aether  LW+Eagle  haste', dict(dcall='efficiency', wcry='aether', wa='pj', gear='haste')),
                        ('Blue: Efficiency+Aether  Arcane  haste', dict(dcall='efficiency', wcry='aether', wa='arcane', gear='haste')),
                        ('Blue: Efficiency+Aether  Arcane  mix', dict(dcall='efficiency', wcry='aether', wa='arcane', gear='mix')),
                        ('Blue: Efficiency+Blessed  LW+Eagle  haste', dict(dcall='efficiency', wcry='blessed', wa='pj', gear='haste'))):
            v = dps(M.tohka, N, maxed=MX, sub='duelist', ally_per_od=apo, **kw)
            print('  %-44s %-24s %5.0f%% %5.0f%% %5.0f%%' % (tag, lab, *[100*v[i]/K[i] for i in range(3)]))
