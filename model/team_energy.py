# Team Overdrive energy model (hand-built approximation of the engine's rules).
# Engine facts used (docs/mechanics-notes.md, "Team energy"):
#  - Team energy max 20; start = wyrm Myths.PprMax (blue 5, gold 2, green 3) + attr 991.
#  - Regen/s = Common_TeamPowerRecover_Hero[live heroes] (6 -> 0.623) + team prop 11 (blue wyrm +0.15 live, +0.1 data).
#  - Release needs energy >= cost + prop 80 (free if <= 0), own cooldown, and no team Overdrive within team_cd.
#  - Auto AI (NormalPlayerAutoKit): heroes are checked in their Overdrive priority order (uSkillOrder, set in the
#    simulator); the first one whose Overdrive can be released fires. A higher-priority hero that can't afford its
#    Overdrive is skipped (energy is not saved for it); energy is only reserved for a higher-priority hero that is
#    ready but busy (not modeled: heroes are assumed free to act).
import random

REGEN = [0.43, 0.462, 0.494, 0.526, 0.558, 0.59, 0.623]

def hero(name, cost, cd, haste, free=False):
    return dict(name=name, cost=cost, cd=cd, haste=haste, free=free)

def tohka_team():   # priority order = list order
    return [hero('Tohka', 3, 18, 66), hero('Artemis', 3, 18, 54, free=True), hero('Xuan Wu', 3, 20, 54),
            hero('Ally A', 3, 20, 54), hero('Ally B', 3, 20, 54), hero('Scheherazade', 6, 20, 59)]

def kurumi_team():
    return [hero('Kurumi', 3, 24, 66), hero('Artemis', 3, 18, 54, free=True), hero('Lilith', 2, 18, 54),
            hero('Chiron', 3, 20, 54), hero('Ally A', 3, 20, 54), hero('Ally B', 3, 20, 54)]

def run(T=90, team=None, wyrm='gold', blue_regen=0.15, blessed=False, high_priest=True, hp_every=6.8,
        enemy_executor=True, exec_rate=0.53, exec_time=8.0, sch_boon=True, np_extra_target=True, boon_atk_tohka=0.5,
        tohka_talent=True, team_cd=1.1, first_cd=6.0, enemy_tax_every=0, seed=None):
    rnd = random.Random(seed)
    team = team or tohka_team()
    n = len(team); idx = {h['name']: i for i, h in enumerate(team)}
    base = REGEN[min(n, len(REGEN) - 1)] + (blue_regen if wyrm == 'blue' else 0)
    energy = {'blue': 5.0, 'gold': 2.0, 'green': 3.0}[wyrm] + (1 if high_priest else 0)
    cd = [first_cd / (1 + h['haste'] / 100) for h in team]
    layers = [0] * n
    last_pub = -99.0; last_od = None
    ev = dict(casts=[[] for _ in range(n)], boon_tohka=[], names=[h['name'] for h in team])
    dt = 0.02; t = 0.0
    next_wyrm = 6.0; next_hp = hp_every
    sch = idx.get('Scheherazade'); toh = idx.get('Tohka')
    next_boon = 16 / 1.39 if (sch is not None and sch_boon) else 1e9
    next_ts = 3 / 1.66; next_tax = enemy_tax_every or 1e9
    while t < T:
        regen = base - (exec_rate if (enemy_executor and t < exec_time) else 0)
        energy = min(20.0, energy + max(0.0, regen) * dt)
        if high_priest and t >= next_hp: next_hp += hp_every; energy = min(20.0, energy + 1)
        if t >= next_wyrm:
            next_wyrm += 15
            if wyrm == 'blue':
                for _ in range(3): cd[rnd.randrange(n)] -= 1
                if blessed and last_od is not None: cd[last_od] -= 3
        if t >= next_boon:      # Blessed Boon: self + highest-cost ally (+ highest-ATK ally with Night Tale Lamp, any rank), repeated by Wish Fulfillment
            next_boon += 16 / 1.39
            reps = 1 + (rnd.random() < 0.76) + (rnd.random() < 0.30)
            others = [i for i in range(n) if i != sch and not team[i]['free']]
            hi = max(team[i]['cost'] + layers[i] for i in others)
            tg = {rnd.choice([i for i in others if team[i]['cost'] + layers[i] == hi])}
            if np_extra_target and toh is not None and rnd.random() < boon_atk_tohka: tg.add(toh)
            for _ in range(reps):
                for i in tg | {sch}: layers[i] = max(-10, layers[i] - 1)
            if toh in tg: ev['boon_tohka'].append((t, reps))
        if tohka_talent and toh is not None and t >= next_ts:
            next_ts += 12 / 1.66
            if t >= 40: layers[toh] = max(-10, layers[toh] - 1)
        if t >= next_tax:
            next_tax += enemy_tax_every; i = rnd.randrange(n); layers[i] = min(10, layers[i] + 1)
        if t - last_pub >= team_cd:
            for i, h in enumerate(team):          # priority order
                c = 0 if h['free'] else max(0, h['cost'] + layers[i])
                if t >= cd[i] and energy >= c:
                    energy -= c; layers[i] = 0; cd[i] = t + h['cd'] / (1 + h['haste'] / 100)
                    ev['casts'][i].append(t); last_pub = t; last_od = i
                    break
        t = round(t + dt, 6)
    return ev
