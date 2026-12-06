# Arcane 2 pc in the weapon/accessory slots (replaces Last Whisper + Eagle Warrior Portrait), wyrmspells tied to their wyrm,
# and enemy Overdrive cost-up stacks. Tohka (Arcane Duelist) as % of Kurumi (Sharpshooter), fights 15-30 / 31-60 / 61-90 s.
import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'r10.py')).read().split('bands=[')[0])
bands=[(15,30),(31,60),(61,90)]
N = int(os.environ.get('SEEDS', 40))
def line(tag, K, **kw):
    v = band(M.tohka, N, bands, maxed=MX, sub='duelist', **kw)
    print('  %-58s %5.0f%% %5.0f%% %5.0f%%' % (tag, *[100*v[i]/K[i] for i in range(3)]))
for MX in (True, False):
    K = band(M.kurumi, 1, bands, maxed=MX, sub='sharpshooter')
    print('=== howlkins/artifacts', 'MAX' if MX else 'MIN')
    print(' -- gold wyrm (Sanctum Glory): Radiant Smite + Rallying Roar')
    for g in ('haste','mix','cd'):
        line(f'radiant+rallying  LW+Eagle  armor {g}', K, dcall='radiant', wcry='rallying', gear=g, wa='pj')
    print(' -- blue wyrm (Arcane Wisdom, Nymph): no Dragonmight Fervor, orbs cut OD cd')
    for dc,wc in (('efficiency','aether'),('efficiency','blessed')):
        for wa in ('pj','arcane'):
            for g in ('haste','mix','cd'):
                line(f'{dc}+{wc}  {"LW+Eagle" if wa=="pj" else "Arcane 2pc"}  armor {g}', K, dcall=dc, wcry=wc, gear=g, wa=wa)
    print(' -- reference: Efficiency+Aether if they could sit on the gold wyrm (keeps Fervor)')
    for wa in ('pj','arcane'):
        line(f'efficiency+aether  {"LW+Eagle" if wa=="pj" else "Arcane 2pc"}  armor haste  [gold]', K, dcall='efficiency', wcry='aether', gear='haste', wa=wa, wyrm='gold')
    print(' -- enemy cost-up stacks on Tohka at each Overdrive (armor haste)')
    for tax in (1,2):
        for cb in (False, True):
            sfx = f'  tax +{tax}' + ('  + enemy Costly Bane' if cb else '')
            line('radiant+rallying  LW+Eagle' + sfx, K, dcall='radiant', wcry='rallying', gear='haste', wa='pj', cost_tax=tax, costly_bane=cb)
            for wa in ('pj','arcane'):
                line(f'efficiency+aether  {"LW+Eagle" if wa=="pj" else "Arcane 2pc"}' + sfx, K, dcall='efficiency', wcry='aether', gear='haste', wa=wa, cost_tax=tax, costly_bane=cb)
