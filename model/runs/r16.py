# How fast Tohka reaches 1,000 Spiritual Power in the r15 team setup (Noble Phantasms at lowest rank).
import os, sys, random; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import damage_model as M, team_energy as E
N = int(os.environ.get('SEEDS', 100))
def sp_runs(wy, dc, wc, **ekw):
    first = []; curves = []
    for sd in range(N):
        ev = E.run(team=E.tohka_team(), wyrm=wy, blessed=(wc == 'blessed'), seed=sd, **ekw)
        random.seed(sd); M.SPTL = []
        M.tohka(91, maxed=True, sub='duelist', gear='haste', wa='pj', dcall=dc, wcry=wc, team=('xuanwu','scheherazade'),
                sched=ev, np_peerless=25, sch_wish=0.30)
        sp = M.SPTL; M.SPTL = None; curves.append(sp)
        first.append(next((i for i, v in enumerate(sp) if v >= 1000), None))
    hit = sorted(x for x in first if x is not None)
    med = hit[len(hit)//2] if hit else None
    avg = [sum(c[i] for c in curves)/N for i in range(0, 91)]
    return med, hit[len(hit)//10] if hit else None, hit[(9*len(hit))//10] if hit else None, len(hit)/N, avg
for tag, wy, dc, wc, ekw in (('gold Radiant+Rallying', 'gold', 'radiant', 'rallying', {}),
                             ('blue Efficiency+Aether', 'blue', 'efficiency', 'aether', {}),
                             ('gold, Tohka 5th in order', 'gold', 'radiant', 'rallying', dict(team=None)),):
    if tag.endswith('5th in order'):
        t = E.tohka_team(); ekw = dict(team=[t[1], t[2], t[3], t[4], t[0], t[5]])
        med, p10, p90, frac, avg = (lambda: None, None)[1] or (None,)*5
        first=[]; curves=[]
        for sd in range(N):
            ev = E.run(wyrm=wy, seed=sd, **ekw); random.seed(sd); M.SPTL = []
            M.tohka(91, maxed=True, sub='duelist', gear='haste', wa='pj', dcall=dc, wcry=wc, team=('xuanwu','scheherazade'), sched=ev, np_peerless=25)
            sp = M.SPTL; M.SPTL = None; curves.append(sp); first.append(next((i for i, v in enumerate(sp) if v >= 1000), None))
        hit = sorted(x for x in first if x is not None); med = hit[len(hit)//2]; p10 = hit[len(hit)//10]; p90 = hit[(9*len(hit))//10]; frac = len(hit)/N
        avg = [sum(c[i] for c in curves)/N for i in range(0, 91)]
    else:
        med, p10, p90, frac, avg = sp_runs(wy, dc, wc, **ekw)
    print('%-28s 1,000 SP at median %ss (10%%: %ss, 90%%: %ss, reached in %.0f%% of fights) | avg SP at 10/20/30/40/50 s: %s'
          % (tag, med, p10, p90, 100*frac, ' / '.join('%.0f' % avg[i] for i in (10, 20, 30, 40, 50))))
