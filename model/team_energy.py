# Team Overdrive energy model: how many Overdrives a 6-hero team gets with the gold vs blue wyrm.
# Engine facts used (see docs/mechanics-notes.md, "Team energy"):
#  - Team energy (prop 12 TeamPower) max = CopyModel.TeamPower = 20; start = wyrm Myths.PprMax (blue 5, gold 2) + attr 991.
#  - Regen per second = Common_TeamPowerRecover_Hero[live heroes] (6 -> 0.623) + team prop 11 (blue wyrm opening +0.1 in data,
#    +0.15 on dtwiki).
#  - An Overdrive needs energy >= cost + prop 80 (free if <= 0), its own cooldown, and the team public cooldown
#    (team_cd of the last Overdrive, ~1.0-1.12 s).
# Hand-built approximation: the AI is assumed to fire any Overdrive as soon as it can (random order among ready heroes).
import random

REGEN = [0.43, 0.462, 0.494, 0.526, 0.558, 0.59, 0.623]

def default_team():
    # name, cost, cooldown (s), haste %
    return [('Tohka', 3, 18, 66), ('Xuan Wu', 3, 20, 54), ('Scheherazade', 6, 20, 59),
            ('Ally A', 3, 20, 54), ('Ally B', 3, 20, 54), ('Ally C', 3, 20, 54)]

def run(T=90, wyrm='gold', blue_regen=0.15, blessed=False, sch_boon=True, tohka_talent=True, team=None,
        team_cd=1.1, first_cd=6.0, enemy_tax_every=0, seed=None):
    rnd = random.Random(seed)
    team = team or default_team()
    n = len(team)
    regen = REGEN[min(n, len(REGEN) - 1)] + (blue_regen if wyrm == 'blue' else 0)
    energy = 5.0 if wyrm == 'blue' else 2.0
    cd = [first_cd / (1 + h / 100) for _, _, _, h in team]
    layers = [0] * n                      # net cost layers (negative = cheaper), all spent on the next Overdrive
    last_pub = -99.0; last_od = None
    casts = [[] for _ in range(n)]
    dt = 0.02; t = 0.0
    next_wyrm = 6.0
    sch = next((i for i, x in enumerate(team) if x[0] == 'Scheherazade'), None)
    toh = next((i for i, x in enumerate(team) if x[0] == 'Tohka'), None)
    next_boon = 16 / 1.39 if sch is not None else 1e9
    next_ts = 3 / 1.66
    next_tax = enemy_tax_every or 1e9
    while t < T:
        energy = min(20.0, energy + regen * dt)
        if t >= next_wyrm:                # wyrm skill (cd 15 s, start 6 s)
            next_wyrm += 15
            if wyrm == 'blue':
                for _ in range(3): cd[rnd.randrange(n)] -= 1            # Nymph orbs: -1 s Overdrive cooldown each
                if blessed and last_od is not None: cd[last_od] -= 3    # Blessed Roar
        if sch_boon and t >= next_boon:   # Scheherazade Blessed Boon: self + highest-cost ally -1, repeated by Wish Fulfillment
            next_boon += 16 / 1.39
            reps = 1 + (rnd.random() < 0.76) + (rnd.random() < 0.30)
            others = [i for i in range(n) if i != sch]
            hi = max(team[i][1] + layers[i] for i in others)
            pick = rnd.choice([i for i in others if team[i][1] + layers[i] == hi])
            for _ in range(reps):
                layers[sch] = max(-10, layers[sch] - 1); layers[pick] = max(-10, layers[pick] - 1)
        if tohka_talent and toh is not None and t >= next_ts:    # Twin Slash every 12 s / haste; -1 layer once SP >= 800 (~40 s)
            next_ts += 12 / 1.66
            if t >= 40: layers[toh] = max(-10, layers[toh] - 1)
        if t >= next_tax:                 # enemy [Next Overdrive Energy Cost +1] on a random hero
            next_tax += enemy_tax_every; i = rnd.randrange(n); layers[i] = min(10, layers[i] + 1)
        if t - last_pub >= team_cd:
            order = list(range(n)); rnd.shuffle(order)
            for i in order:
                name, cost, cool, h = team[i]
                c = max(0, cost + layers[i])
                if t >= cd[i] and energy >= c:
                    energy -= c; layers[i] = 0; cd[i] = t + cool / (1 + h / 100)
                    casts[i].append(t); last_pub = t; last_od = i
                    break
        t = round(t + dt, 6)
    return team, casts

def summary(seeds=200, bands=((0, 30), (30, 60), (60, 90)), **kw):
    out = None
    for s in range(seeds):
        team, casts = run(seed=s, **kw)
        if out is None: out = {'team': [[0.0] * len(bands) for _ in team]}
        for i, cs in enumerate(casts):
            for b, (lo, hi) in enumerate(bands):
                out['team'][i][b] += sum(lo <= x < hi for x in cs) / seeds
    out['names'] = [x[0] for x in team]
    return out
