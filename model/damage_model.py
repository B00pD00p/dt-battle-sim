BUFFSTAT=[]
# Kurumi (Scout) vs Tohka (subclass variants), 6v6, vs a high-end enemy profile.
# Expected-value model. Ratios: live DTWiki. Timings/mechanics/formulas: simulator game data.
import random
DT = 0.01
STARMAG = 2.12                 # star 19
K_FLOOR = 125 * STARMAG * 118.8078   # attacker DefenseRate*125 (L1000, star 19) = 31.5k

ENEMY = dict(armor=140_000, dr=20, phys_imm=35, crit_res=200, dodge=300, block=200,
             hp=1_500_000, cur=0.70, holy_res=0, justice_saturated=True)

HASTE_GEAR = 20 + 12
X = {}   # extra stats for marginal tests
TL = None
SPTL = None   # Tohka Spiritual Power per second, when a list
OD_BOOST = 20

def atk_stats(unit, maxed, job_atk, pen_set=True):
    base = {'K': 34454 * 1.215, 'T': 29702 * 1.22}[unit] * STARMAG
    # pen_set: Last Whisper (Penetration, +20% ATK). False when the Arcane 2 pc takes the weapon/accessory slots.
    flat = 3560; pct = (0.20 if pen_set else 0) + (0.12 if unit == 'K' else 0)
    crit, phys, arp, brk = 100, 0, 0, (150 if unit == 'T' else 0)
    courage = 1.0
    if maxed:
        flat += 12240 + {'K': 5186, 'T': 4756}[unit]
        pct += 0.76 + {'K': 0.175, 'T': 0.187}[unit]
        crit += 200 + {'K': 150, 'T': 50}[unit]
        phys += 35 + (8 if unit == 'K' else 0) + 1
        arp = 5960
        brk += 50 if unit == 'K' else 150
    else:
        courage = 0.87 if ENEMY['justice_saturated'] else 1.0
    pct += X.get('atk', 0) / 100; flat += X.get('flat', 0)
    crit += X.get('crit', 0); arp += X.get('arp', 0); brk += X.get('brk', 0)
    atk = (base * (1 + job_atk) + flat) * (1 + pct)
    return dict(atk=atk, crit=crit, phys=phys + X.get('bonus', 0), arp=arp, brk=brk, courage=courage)

def def_factor(st, ignore, shred):
    A = ENEMY['armor'] / (1 + shred)
    ign = min(ignore, 40) / 100
    E = (A - K_FLOOR) * (1 - ign) + K_FLOOR if A >= K_FLOOR else A
    E = max(E - st['arp'], K_FLOOR)
    return K_FLOOR / E

def bonus_factor(points):
    x = points - ENEMY['dr'] - ENEMY['phys_imm']
    return 1 + x / 100 if x >= 0 else 1 / (1 - x / 100)

def hit_mult(st, crit_chance, crit_dmg, sure_crit, accuracy=0):
    if sure_crit: return 1 + crit_dmg            # note 8: guaranteed crit, cannot be dodged
    d = ENEMY['dodge'] - accuracy
    dodge = max(0, d) / (max(0, d) + 3000)
    blk = max(0, ENEMY['block'] - st['brk']) / 1500
    return (1 - dodge) * (1 + crit_chance * crit_dmg) * (1 - 0.3 * blk)

class Log(dict):
    def add(s, k, v): s[k] = s.get(k, 0) + v

# ---------------- Kurumi (Scout) ----------------
def kurumi(T, maxed=True, agility=True, wild_adv=True, sub='scout', tz=2, wild_entry=4.2,
           wild_up=0.9, punish=0.25, od_every=0, ext_buffs=0, crit_add=0, as_cap=400, frames=True, crit_res=None,
           team=(), lilith_echo=0.5, artemis_every=12.0, artemis_first=5.0, od_times=None, art_times=None):
    # od_times / art_times: Overdrive times from model/team_energy.py (energy-limited); None = cooldown-limited
    # team: allies whose effects on Kurumi are modeled: 'lilith', 'artemis', 'chiron'
    #  lilith  (talent L7, 360813001): +50 Bonus Damage (prop 801, per damage calc) while Kurumi is in Wild. Live text needs the
    #          target to carry [Echo of Pain]; the simulator data doesn't check it. lilith_echo = fraction of hits that qualify.
    #  artemis (Overdrive Darkmoon Embrace, live): ranged allies +25 Haste, +52 Bonus Damage for 6 s x1.5 (talent L4) = 9 s,
    #          every artemis_every s. Phantom Hunt volleys (darkmoon enter/exit: battle start 0/12 s, each Overdrive t/t+6 s)
    #          give each enemy a 50% chance of Physical Defense Down (-35%, 8 s).
    #  chiron  (talent 250313, Hero Mentor 25034): light orb on the highest-ATK ally: each enemy-targeted cast fires an arrow
    #          S.P_61*1.7 magic damage (Kurumi's own ATK, 500 ms later); +25 AS (bond target in Wild) +25 AS (Wild allies).
    scout = sub == 'scout'
    team = set(team)
    art_od = (list(art_times) if art_times is not None else [artemis_first + i * artemis_every for i in range(40)]) if 'artemis' in team else []
    od_q = sorted(od_times) if od_times is not None else None
    volleys = sorted(([0.0, 12.0] + [x for t0 in art_od for x in (t0, t0 + 6)]) if 'artemis' in team else [])
    def art_buff(): return any(t0 <= t < t0 + 9 for t0 in art_od)
    def pdd_prob():
        k = sum(1 for v in volleys if v <= t < v + 8)
        return 1 - 0.5 ** k
    job = {'scout': .11, 'hunter': .11, 'sharpshooter': .08, 'lightranger': .08, 'bloodhunter': .08,
           'tracker': 0, 'ranger': 0, 'guerrilla': 0, 'arrowslinger': .06, 'sniper': 0}[sub]
    st = atk_stats('K', maxed, job); A = st['atk']
    sub_as = {'scout': 83, 'sharpshooter': 16}.get(sub, 0)
    nhits = [0]; ncast = [0]; sharp_next = [False]; lr_ready = [0.0]; crits = [0.0]; ranger_until = [-1]; ranger_debuff = [-1]
    track = [0.0]
    cdf0 = 1 + (HASTE_GEAR + X.get('haste', 0) + (34 if agility else 0)) / 100
    t = 0; busy = 0; log = Log(); pend = []; aleph = []; castle_end = -1; trig = []
    def cdfn(): return cdf0 + (0.25 if art_buff() else 0)
    cdf = cdf0
    cd = {'z': 2 / cdf, 'a': 5 / cdf, 'd': 7 / cdf, 'od': 9 / cdf}; bi = 0
    wild = lambda: t >= wild_entry
    SN = sub == 'sniper'
    def asp():
        n = min(3, len([x for x in aleph if x > t]))
        a = (34 if agility else 0) + 10 + 8 + 48 * n + sub_as + (10.9 if SN else 0) + X.get('as', 0)
        if wild(): a += (170 if wild_adv else 0) * wild_up
        if wild() and 'chiron' in team: a += 50
        return a, n
    def mults(basic_type, sharp=False, magic=False):
        a, n = asp()
        atkp = 15 + 32 * n + 12 * 0.3
        if sub == 'hunter': atkp += 1.25 * min(20, nhits[0])
        if sub == 'bloodhunter': atkp += 4.8 * min(10, ext_buffs * t / 10)
        if sub == 'tracker': atkp += 1.4 * track[0]
        if sub == 'ranger' and ranger_until[0] > t: atkp += 47
        if SN: atkp += 7.3
        atk = A * (1 + atkp / 100)
        pts = 0.5 * a + (0 if magic else st['phys']) - (30 if (scout and basic_type) else 0) + (7.3 if SN else 0)
        if 'lilith' in team and wild(): pts += 50 * lilith_echo
        if art_buff(): pts += 52
        shred = punish
        if sub == 'ranger' and ranger_debuff[0] > t: pts += 7.5; shred += 0.0875
        crit = st['crit'] + (145 if SN else 0) + crit_add
        cr = ENEMY['crit_res'] if crit_res is None else crit_res
        cc = max(0, min(1, (crit - cr) / 1500))
        cdm = 0.98 + (0.109 if SN else 0) + X.get('cdmg', 0) / 100
        if sharp: cc, cdm = 1.0, cdm + 1.44
        ign = 12 + (27.2 if wild() else 0) + X.get('ign', 0)
        pd = pdd_prob() if volleys else 0
        dfa = (1 - pd) * def_factor(st, ign, shred) + pd * def_factor(st, ign, shred + 0.35)
        m = atk * bonus_factor(pts) * dfa * st['courage'] \
            * hit_mult(st, cc, cdm, False, accuracy=1020)
        return m, atk, cc
    def clone(n_t, atk):
        if wild():
            c = min(0.05 * ENEMY['hp'], 0.75 * atk) * (1 - ENEMY['holy_res'] / 100) * st['courage']
            log.add('clones (true dmg)', n_t * wild_up * c * 1.3)
    def on_hit(n_t, cc, basic_type):
        nhits[0] += n_t
        crits[0] += n_t * cc
        if sub == 'tracker': track[0] = min(15, crits[0]) if cc * 6 >= 0.34 else min(15, cc * 6 * 3)
        if sub == 'ranger':
            while crits[0] >= 15:
                crits[0] -= 15; ranger_until[0] = t + 3; ranger_debuff[0] = t + 8
        if sub == 'lightranger' and crits[0] >= 1 and t >= lr_ready[0]:
            crits[0] -= 1; lr_ready[0] = t + 0.3
            m, atk, _ = mults(False); log.add('subclass: Light Ranger arrows', 1.25 * m)
        if sub == 'guerrilla' and basic_type:
            m, atk, _ = mults(False)
            raw = min(0.134 * ENEMY['cur'] * ENEMY['hp'], 2.01 * atk)
            log.add('subclass: Guerrilla', n_t * raw * m / atk)
    while t < T:
        for p in [p for p in pend if p[0] <= t]:
            pend.remove(p); k, r, n_t, sharp = p[1:]
            if k == 'orb':
                m, atk, cc = mults(False, magic=True); log.add('ally: Chiron orb arrows', 1.7 * m); continue
            m, atk, cc = mults(True, sharp)
            log.add(k, r * n_t * m); clone(n_t, atk); on_hit(n_t, cc, True)
        for x in [x for x in trig if x <= t]: trig.remove(x); aleph.append(t + 6)
        if t >= busy:
            s = 1 + min(asp()[0], as_cap) / 100
            q = (lambda x: 0.04 * __import__('math').ceil(round(x / 0.04, 6))) if frames else (lambda x: x)
            def cast_basic(label, ratio, dl, dur, n_t):
                nonlocal busy
                sharp = sharp_next[0]; sharp_next[0] = False
                ncast[0] += 1
                if sub == 'sharpshooter' and not sharp and ncast[0] % 5 == 0: sharp_next[0] = True
                if sub == 'arrowslinger' and ncast[0] % 5 == 0:
                    m, atk, _ = mults(False); log.add('subclass: Arrowslinger', 1.05 * m)
                busy = t + q(dur / s); pend.append((t + q(dl / s), label, ratio, n_t, sharp))
                if 'chiron' in team: pend.append((t + 0.5, 'orb', 0, 1, False))
            if (t >= cd['od']) if od_q is None else (bool(od_q) and od_q[0] <= t):
                if od_q is not None: od_q.pop(0)
                cd['od'] = t + max(24 / cdfn(), od_every); busy = t + 1.833; castle_end = t + 11.833
                if wild(): aleph.append(t + 7.833)
                trig.append(t + 5.833)
            elif t < castle_end:
                cast_basic('overdrive: Castle Zayins', 4.80, 0.433, 1.333, tz)
            elif t >= cd['z']:
                cd['z'] = t + 4 / cdfn(); cast_basic('skill: Zayin bullet', 4.80, 1.2, 2.0, tz)
            elif t >= cd['a']:
                cd['a'] = t + 9 / cdfn(); busy = t + q(2.0 / s); aleph.append(t + q(1.4 / s) + 6)
            elif t >= cd['d']:
                cd['d'] = t + 12 / cdfn(); busy = t + q(2.0 / s)
            else:
                d, dl, r = [(1.333, 0.433, 0.667), (1.5, 0.5, 0.75)][bi % 2]; bi += 1
                cast_basic('basic attacks', r, dl, d, 1)
        if TL is not None and abs(t - round(t)) < 1e-9: TL.append(sum(log.values()))
        t = round(t + DT, 4)
    return log

# ---------------- Tohka ----------------
def tohka(T, maxed=True, sub='swordmaster', agility=True, radiant=True, roar=True,
          ally_od_every=6.0, t_ts=2, t_enh=2, t_od=4, dm_hit=0.5, od_every=0, buffs=None, extra_buffs=0, lord_data=False, gear='haste',
          dcall=None, wcry=None, wa='pj', wyrm=None, cost_tax=0, costly_bane=False, ally_per_od=None,
          team=(), xw_shield=0.5, sch_pick=1/3, sched=None, np_peerless=0, sch_wish=0.30):
    # dcall: Dragon's Call slot 'radiant' | 'efficiency' | 'legacy' | 'none'; wcry: Wildcry slot 'rallying' | 'aether' | 'blessed' | 'none'
    # gear: the 4 armor pieces, 'haste' (2x Haste set, +20) | 'cd' (2x Crit Damage set, +36%) | 'mix' (one of each)
    # wa: weapon + accessory. 'pj' = Last Whisper (Penetration: +20% ATK, 12% ignore) + Eagle Warrior Portrait
    #     (Judgment: +12 Haste, +20 Overdrive Damage Boost). 'arcane' = Arcane 2 pc (set 303): prop 80 -1 for the whole fight.
    # wyrm: 'gold' (Sanctum Glory: Dragonmight gives Fervor) | 'blue' (Arcane Wisdom, Myth 8503: 3 orbs to random allies,
    #     each -1 s Overdrive cooldown, no blessing). Default follows the wyrmspells (wiki exclusive_faction).
    # cost_tax: enemy [Next Overdrive Energy Cost +1] stacks (buff 121) on Tohka at each of her Overdrives.
    # costly_bane: enemy has UR Costly Bane (-100 Overdrive Damage Boost when her cost is above the original).
    if dcall is not None: radiant = dcall == 'radiant'
    if wcry is not None: roar = wcry == 'rallying'
    # team: 'xuanwu', 'scheherazade' (simulator data):
    #  xuanwu  Dance of Duality (16074): every 8 s each shielded ally gets the blessing it lacks (random if it has none or both);
    #          xw_shield = chance Tohka is shielded at a tick. Mystic Sun (category-2 buff, counts for Arcane Duelist):
    #          3 stacks to all at battle start (10 s, talent L7), then refreshed with his shields (same xw_shield uptime).
    #  scheherazade  Blessed Boon (26015, cd 16 s, 5% skill haste): next Overdrive cost -1 to the ally with the highest
    #          current cost; sch_pick = chance that's Tohka when she has no -1 layer yet.
    team = set(team)
    # sched: events from model/team_energy.run (team='tohka_team'): her Overdrive times, every ally Overdrive (Awakening),
    #  Blessed Boons on her (cost -reps, 35% Max HP shield 8 s), Scheherazade Overdrives (Wish Granted, NP rank 6: 45% per
    #  activation, 2-3 activations, Morale + Fervor to all), Artemis Overdrives (Phantom Hunt volleys at t, t+6: 50% Physical
    #  Defense Down -35% 8 s on each enemy). With sched, Scheherazade's boon comes from the schedule, not sch_pick.
    # np_peerless: Night Tale Lamp Peerless, Overdrive Damage Boost per Morale and per Fervor on her: 25 at rank 1 (260196402),
    #   35 at rank 6 (260198402); 0 = off. sch_wish: Wish Granted Morale+Fervor chance per activation (no NP 15%, rank 1 30%, rank 6 45%).
    od_q = ally_ev = boon_q = sch_q = None; volleys = []
    if sched is not None:
        nm_ = sched['names']; C = sched['casts']
        od_q = list(C[nm_.index('Tohka')])
        ally_ev = sorted(x for i, cs in enumerate(C) if nm_[i] != 'Tohka' for x in cs)
        boon_q = list(sched['boon_tohka'])
        sch_q = list(C[nm_.index('Scheherazade')]) if 'Scheherazade' in nm_ else []
        if 'Artemis' in nm_:
            volleys = sorted([0.0, 12.0] + [x for t0 in C[nm_.index('Artemis')] for x in (t0, t0 + 6)])
    def pdd_prob():
        k = sum(1 for v in volleys if v <= t < v + 8)
        return 1 - 0.5 ** k
    if wyrm is None:
        wyrm = 'blue' if (dcall in ('efficiency', 'legacy') or wcry in ('aether', 'blessed')) else 'gold'
    job = {'swordsman': .06, 'duelist': .11, 'champion': .11, 'vanguard': 0, 'lord': .08, 'swordmaster': 0, 'none': 0}[sub]
    pj = wa == 'pj'
    st = atk_stats('T', maxed, job, pen_set=pj); A = st['atk']
    gh, gcd = {'haste': (20, 0), 'cd': (0, 0.36), 'mix': (10, 0.18)}[gear]
    perm_cost = wa == 'arcane'
    od_set = 20 if pj else 0
    def net_cost(): return (-1 if perm_cost else 0) - st_['cost_layers'] + cost_tax   # prop 80 at that moment
    cdf = 1 + (gh + (12 if pj else 0) + X.get('haste', 0) + (34 if agility else 0)) / 100
    s = 1 + ((34 if agility else 0) + X.get('as', 0)) / 100
    gcd += X.get('cdmg', 0) / 100
    t = 0; busy = 0; SP = 0; log = Log(); pend = []
    cd = {'ts': 3 / cdf, 'bar': 4 / cdf, 'od': 6.5 / cdf}
    awk = enh = ei = bi = 0
    st_ = dict(morale=-1, fervor=-1, grace=False, roar=-1, arc=-1, radiant=False, pd40=-1, major=-1,
               cost_layers=0, legacy=0, last_od='A', aether=-1, _em=False, _cb=False, msun=False, shield=-1)
    # ally_per_od: ally Overdrives (each = 1 Awakening for her) per Tohka Overdrive. Before her first Overdrive they come at
    # her base rate; after each of her Overdrives, k of them (k = 2 or 3 at random for 2.5) spread over her next cooldown.
    ally_q = []
    if ally_per_od: ally_od_every = 18 / cdf / ally_per_od
    next_ally = 1e9 if sched is not None else (ally_od_every or 1e9)
    dm_every = 15 / cdf; next_dm = 6 / cdf
    next_xw = 8.0; next_sch = 16 / (1 + (5 + 34) / 100)
    def gain_sp(x):
        nonlocal SP; SP = min(1000, SP + x)
    def gain_awk(n=1):
        nonlocal awk; awk += n; gain_sp(40 * n); st_['arc'] = t + 2
    def blessing(kind):
        st_['morale' if kind == 'M' else 'fervor'] = t + 8; gain_sp(20)
        if not st_['grace'] and st_['morale'] > t and st_['fervor'] > t:
            st_['grace'] = True
            if radiant: st_['radiant'] = True
    def nbuffs():
        if buffs is not None: return buffs
        ms = ('xuanwu' in team) and (t < 10 or st_['msun'])
        return min(4, (st_['morale'] > t) + (st_['fervor'] > t) + extra_buffs + ms)
    def dmg(ratio, n_t, kind, wave=0):
        g = 2 if st_['grace'] else 1
        nb = nbuffs(); BUFFSTAT.append(nb)
        atkp = 10 + 0.096 * SP + (15 * g if st_['morale'] > t else 0) + (112 if roar and st_['roar'] > t else 0) \
               + (12 if st_['arc'] > t else 0) + (10.5 * nb if sub == 'duelist' else 0) \
               + (56 if st_['aether'] > t else 0)
        atk = A * (1 + atkp / 100)
        pts = (15 * g if st_['fervor'] > t else 0) + st['phys']
        if kind == 'od' and sub == 'lord': pts += nb * (0.39 if lord_data else 39)
        if kind == 'ts_legacy': pts += 102           # Arcane Legacy (SSR): Ultimate/Special skill damage only
        ign = (12 if pj else 0) + (24 if st_['grace'] else 0) + (10 if sub == 'swordsman' else 0) + X.get('ign', 0)
        # armor shred on the hit targets
        f_ts = min(1, t_enh / max(1, n_t)) if kind == 'od' else 1.0
        shred = (0.40 * f_ts if st_['pd40'] > t else 0) + (0.55 if (st_['major'] > t or (kind == 'od' and wave > 0)) else 0)
        sm = 0.27 / n_t if sub == 'swordmaster' else 0          # primary target only
        sure = SP >= 1000
        cc = max(0, min(1, (st['crit'] - ENEMY['crit_res']) / 1500))
        base_m = atk * bonus_factor(pts) * st['courage'] * hit_mult(st, cc, 0.5 + gcd, sure, accuracy=X.get('acc', 0))
        def _df(sh): return (1 - 1 / n_t) * def_factor(st, ign, sh) + (1 / n_t) * def_factor(st, ign, sh + sm)
        pd = pdd_prob() if volleys else 0
        dfac = (1 - pd) * _df(shred) + pd * _df(shred + 0.35)
        m = base_m * dfac
        if kind == 'od':
            peer = np_peerless * ((st_['morale'] > t) + (st_['fervor'] > t))
            m *= max(0.2, 1 + (od_set + peer + X.get('od', 0) + (162 if st_['_rs'] else 0) + (135 if st_['_em'] else 0)
                             - (100 if st_['_cb'] else 0)) / 100)
        v = ratio * n_t * m
        champ = 0
        if sub == 'champion':
            champ = 0.44 * n_t * atk * bonus_factor(pts - (0 if kind != 'od' else 0)) * st['courage'] \
                    * hit_mult(st, cc, 0.5 + gcd, sure) * dfac
        return v, atk, champ
    st_['_rs'] = False
    while t < T:
        if sched is not None:
            while ally_ev and ally_ev[0] <= t: ally_ev.pop(0); gain_awk(1); st_['last_od'] = 'A'
            while boon_q and boon_q[0][0] <= t:
                st_['cost_layers'] = min(10, st_['cost_layers'] + boon_q.pop(0)[1]); st_['shield'] = t + 8
            while sch_q and sch_q[0] <= t:
                sch_q.pop(0)
                if random.random() < 1 - (1 - sch_wish) ** (2 + (random.random() < 0.30)): blessing('M'); blessing('F')
        if ally_per_od:
            while ally_q and ally_q[0] <= t: ally_q.pop(0); gain_awk(1); st_['last_od'] = 'A'
        if t >= next_ally: gain_awk(1); next_ally += ally_od_every; st_['last_od'] = 'A'
        if 'xuanwu' in team and t >= next_xw:
            next_xw += 8.0
            st_['msun'] = st_['shield'] > t or random.random() < xw_shield
            if st_['msun']:
                hm, hf = st_['morale'] > t, st_['fervor'] > t
                blessing('F' if (hm and not hf) else 'M' if (hf and not hm) else random.choice('MF'))
        if 'scheherazade' in team and sched is None and t >= next_sch:
            next_sch += 16 / (1 + (5 + 34) / 100)
            if st_['cost_layers'] == 0 and random.random() < sch_pick: st_['cost_layers'] = 1
        if t >= next_dm:
            if wyrm == 'gold' and random.random() < dm_hit:
                if roar and st_['morale'] > t: st_['roar'] = t + 6
                blessing('F')
            if wyrm == 'blue':
                cd['od'] -= sum(random.random() < 1 / 6 for _ in range(3))
            if wcry == 'aether' and net_cost() < 0: st_['aether'] = t + 6   # condition T.P_79 <= 2 (cost 3 + prop 80)
            if wcry == 'blessed' and st_['last_od'] == 'T': cd['od'] -= 3             # last ally to Overdrive
            next_dm += dm_every
        for p in [p for p in pend if p[0] <= t]:
            pend.remove(p); k, r, n_t, kind, wave = p[1:]
            if kind == 'end_od':
                st_['grace'] = False; st_['_rs'] = False; st_['_em'] = False
                if sub == 'lord': st_['morale'] = st_['fervor'] = -1
                continue
            if kind == 'od':
                v, atk, ch = dmg(r * (1 + 0.007 * SP), n_t, 'od', wave)
                log.add('overdrive: Halvanhelev', v)
                if st_['grace']:
                    log.add('overdrive: Grace true dmg', n_t * min(0.07 * ENEMY['cur'] * ENEMY['hp'], 1.75 * atk) * st['courage'])
                st_['major'] = t + 8
            elif kind == 'enh':
                v, atk, ch = dmg(r * (1 + 0.002 * SP), n_t, 'enh')
                log.add('skill: Enhanced Basic Attacks', v)
                if wave == 0: st_['pd40'] = t + 8
            elif kind == 'ts':
                v, atk, ch = dmg(r, n_t, 'ts_legacy' if wave else 'ts'); log.add('skill: Twin Slash hit', v)
            else:
                v, atk, ch = dmg(r, n_t, 'basic'); log.add('basic attacks', v)
            if ch: log.add('subclass: Champion procs', ch)
        if t >= busy:
            if (t >= cd['od']) if od_q is None else (bool(od_q) and od_q[0] <= t):
                if od_q is not None: od_q.pop(0)
                cd['od'] = t + max(18 / cdf, od_every); busy = t + 4.633
                if ally_per_od:
                    next_ally = 1e9; I = cd['od'] - t
                    k = int(ally_per_od) + (random.random() < ally_per_od - int(ally_per_od))
                    ally_q = sorted(ally_q + [t + (i + 0.5) * I / k for i in range(k)])
                st_['_rs'] = st_['radiant']; st_['radiant'] = False
                nc = net_cost()
                st_['_em'] = dcall == 'efficiency' and nc < 0; st_['_cb'] = costly_bane and nc > 0; st_['cost_layers'] = 0
                st_['last_od'] = 'T'
                if dcall == 'legacy': st_['legacy'] = 3
                for w, dl in enumerate((1.067, 1.533, 2.133)): pend.append((t + dl, 'od', 9.60, t_od, 'od', w))
                pend.append((t + 4.633, 'end', 0, 1, 'end_od', 0))
                gain_awk(1)
            # ASkill priority (data): Overdrive 5 > barrier 4 > Twin Slash 3 > Enhanced Basic Attack 2 > basic 1
            elif t >= cd['bar']:
                cd['bar'] = t + 14 / cdf; busy = t + 1.0 / s; blessing(random.choice('MF'))
                if st_['legacy'] > 0: st_['legacy'] -= 1    # Special skill end also uses an Arcane Legacy stack
            elif t >= cd['ts']:
                cd['ts'] = t + 12 / cdf; busy = t + 1.0 / s
                pend.append((t + 0.267 / s, 'ts', 6.40, t_ts, 'ts', 1 if st_['legacy'] > 0 else 0))
                if st_['legacy'] > 0: st_['legacy'] -= 1
                gain_awk(2); enh = min(9, enh + awk); awk = 0; ei = 0
                if SP >= 800:                               # talent L4: next Overdrive cost -1 (stacks), Overdrive cd -1 s
                    st_['cost_layers'] = min(10, st_['cost_layers'] + 1); cd['od'] -= 1
            elif enh > 0:
                d = [1.2, 1.5][ei % 2]; busy = t + d / s
                pend.append((t + 0.533 / s, 'enh', 6.40, t_enh, 'enh', ei)); ei += 1; enh -= 1
            else:
                d, dl, r = [(1.0, 0.467, 0.5), (1.5, 0.467, 0.75)][bi % 2]; bi += 1
                busy = t + d / s; pend.append((t + dl / s, 'b', r, 1, 'basic', 0))
        if TL is not None and abs(t - round(t)) < 1e-9: TL.append(sum(log.values()))
        if SPTL is not None and abs(t - round(t)) < 1e-9: SPTL.append(SP)
        t = round(t + DT, 4)
    return log

def avg(f, n=30, **kw):
    acc = {}
    for i in range(n):
        random.seed(i)
        for k, v in f(**kw).items(): acc[k] = acc.get(k, 0) + v / n
    return acc
