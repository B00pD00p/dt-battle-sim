# Tohka fixed to 4 Haste + Last Whisper + Eagle, with Xuan Wu + Scheherazade; Kurumi with Lilith + Artemis + Chiron.
# Both teams: UR Agility Aura. Subclass comparison on the blue wyrm.
import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'r10.py')).read().split('bands=[')[0])
bands=[(15,30),(31,60),(61,90)]
N = int(os.environ.get('SEEDS', 40))
TT = ('xuanwu','scheherazade')
base = dict(gear='haste', wa='pj', agility=True)
for MX in (True, False):
    K = band(M.kurumi, 4, bands, maxed=MX, sub='sharpshooter', team=('lilith','artemis','chiron'))
    print('=== howlkins/artifacts', 'MAX' if MX else 'MIN', '| % of Kurumi (Sharpshooter + Lilith/Artemis/Chiron)')
    for apo in (2, 3):
        print(f' -- {apo} ally Overdrives per Tohka Overdrive')
        for tag, kw in (('Gold Radiant+Rallying, no allies', dict(dcall='radiant', wcry='rallying')),
                        ('Gold Radiant+Rallying, Xuan Wu+Scheherazade', dict(dcall='radiant', wcry='rallying', team=TT)),
                        ('Blue Efficiency+Aether, no allies', dict(dcall='efficiency', wcry='aether')),
                        ('Blue Efficiency+Aether, Xuan Wu+Scheherazade', dict(dcall='efficiency', wcry='aether', team=TT)),
                        ('Blue Efficiency+Blessed, Xuan Wu+Scheherazade', dict(dcall='efficiency', wcry='blessed', team=TT))):
            v = band(M.tohka, N, bands, maxed=MX, sub='duelist', ally_per_od=apo, **base, **kw)
            print('  %-50s %5.0f%% %5.0f%% %5.0f%%' % (tag, *[100*v[i]/K[i] for i in range(3)]))
    print(' -- subclasses, blue Efficiency + Aether / + Blessed, Xuan Wu + Scheherazade, 2.5 ally ODs per Tohka OD')
    for wc in ('aether','blessed'):
        for sub, extra in (('duelist',{}),('lord',dict(lord_data=True)),('lord',dict(lord_data=False)),('swordsman',{}),('champion',{}),('swordmaster',{}),('vanguard',{})):
            tag = f'{wc:8s} {sub}' + ('' if sub != 'lord' else (' (data: 0.39/buff)' if extra['lord_data'] else ' (as described: 39/buff)'))
            v = band(M.tohka, N, bands, maxed=MX, sub=sub, dcall='efficiency', wcry=wc, team=TT, ally_per_od=2.5, **base, **extra)
            print('  %-50s %5.0f%% %5.0f%% %5.0f%%' % (tag, *[100*v[i]/K[i] for i in range(3)]))
