# Noble Phantasms at their lowest rank (Night Tale Lamp rank 1: Peerless 25 per blessing, Wish 30%).
# Energy-limited comparison. Tohka team: Tohka > Artemis (Arcane set + haste, free Overdrive) > Xuan Wu > Ally A > Ally B >
# Scheherazade (Night Tale Lamp rank 6, High Priest). Kurumi team: Kurumi > Artemis (free) > Lilith > Chiron > Ally A > Ally B
# on the green wyrm. Both teams have a High Priest and face an Executor unless noted. Tohka: 4 Haste, Last Whisper + Eagle.
import os, sys, random; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import damage_model as M, team_energy as E
bands=[(15,30),(31,60),(61,90)]
N = int(os.environ.get('SEEDS', 40))
def band(f, seeds, mk_sched, **kw):
    acc=[0.0]*3; cnt=[0.0]*3
    for sd in range(seeds):
        extra = mk_sched(sd)
        random.seed(sd); M.TL=[]; f(91, **kw, **extra); tl=M.TL; M.TL=None
        for i,(lo,hi) in enumerate(bands): acc[i]+=sum(tl[T]/T for T in range(lo,hi+1))/(hi-lo+1)/seeds
    return acc
def odcount(ev, name): return len(ev['casts'][ev['names'].index(name)])
for HP_EX in ((True, True), (False, False)):
    hp, ex = HP_EX
    print('=== High Priest:', hp, '| enemy Executor:', ex, '| howlkins/artifacts MAX')
    kev = lambda sd: E.run(team=E.kurumi_team(), wyrm='green', high_priest=hp, enemy_executor=ex, seed=sd)
    ks = [kev(sd) for sd in range(8)]
    print('  Kurumi team ODs/90 s: %.1f, Kurumi %.1f' % (sum(sum(len(c) for c in e['casts']) for e in ks)/8, sum(odcount(e,'Kurumi') for e in ks)/8))
    def ksched(sd):
        e = ks[sd % 8]; return dict(od_times=e['casts'][e['names'].index('Kurumi')], art_times=e['casts'][e['names'].index('Artemis')])
    K = band(M.kurumi, 8, ksched, maxed=True, sub='sharpshooter', team=('lilith','artemis','chiron'))
    K0 = band(M.kurumi, 1, lambda sd: {}, maxed=True, sub='sharpshooter', team=('lilith','artemis','chiron'))
    print('  Kurumi energy-limited vs cooldown-limited: %s' % ' '.join('%.0f%%' % (100*K[i]/K0[i]) for i in range(3)))
    for wy, dc, wc in (('gold','radiant','rallying'), ('blue','efficiency','aether'), ('blue','efficiency','blessed')):
        evs = [E.run(team=E.tohka_team(), wyrm=wy, blessed=(wc=='blessed'), high_priest=hp, enemy_executor=ex, seed=sd) for sd in range(N)]
        tot = sum(sum(len(c) for c in e['casts']) for e in evs)/N; to = sum(odcount(e,'Tohka') for e in evs)/N
        for peer in (25, 0):
            v = band(M.tohka, N, lambda sd: dict(sched=evs[sd]), maxed=True, sub='duelist', gear='haste', wa='pj',
                     dcall=dc, wcry=wc, team=('xuanwu','scheherazade'), np_peerless=peer)
            print('  %-4s %-10s %-8s team ODs %4.1f Tohka %3.1f  Peerless %2d  %s' % (wy, dc, wc, tot, to, peer,
                  ' '.join('%5.0f%%' % (100*v[i]/K[i]) for i in range(3))))
