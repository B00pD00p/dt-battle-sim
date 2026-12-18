#!/usr/bin/env python3
"""Godking Clash 1v1 tier list from sim/godking.mjs grid results (round v46).

    python3 -I analysis/godking_tiers.py --units experiments/v46/units.json --spots experiments/v46/spots.json \
        wild=results/godking/v46-wild.jsonl [elemental=results/godking/v46-elemental.jsonl ...] [--md out.md]

Theme labels: season 1 = sanctum, 2 = elemental, 3 = arcane, 4 = wild, 5 = otherworld, 6 = illusion (measured; the
result files are named by theme since 2026-12-15).

A spot is one fighter of the grid: units that own a Noble Phantasm have two ("X" with it, "X (no NP)" without), the
others one. Each THEME=FILE is one grid (every spot against every other, both ways).

Win rate of a spot = its mean result against the 97 other units, each unit weighted once: against a unit with two
spots, the average of the two (a field where half the NP owners have their NP). "vs NP field" uses only the opponents'
with-NP spots. Also: opponents beaten (> 50%), HP left after its wins (what it carries into the next fight of a top-8
queue), its worst matchups. Tiers by win rate: S >= 85%, A >= 70%, B >= 55%, C >= 40%, D >= 25%, E below.

With several THEME=FILE grids the tier list is the average over the seasons (user, 2026-12-15: a generic list,
regardless of season); a season standout is a spot whose result in that season is 5+ points off its average. NP
dependence = average with its NP minus average without (same field): flagged ‡ at 15+ points, † at 8-14.

Elo: a Bradley-Terry fit over every fight of every season (P(i beats j) = 1 / (1 + 10^((Ej - Ei) / 400)), centred
on 1500, a light prior of 0.5 win and 0.5 loss against a 1500 reference so near-unbeaten spots stay finite). It ranks
by who each spot beats, so it separates the 95%+ spots by their results against each other. Counterpicks: a spot that
beats a stronger (higher-Elo) spot at 75%+ when the ratings expect much less; "into" columns: win rate against
guardians, and against slow opponents (the third of the field with the longest fights), minus overall. The tier list
leaves out factions, classes, the vs-NP-field rate and HP left (user, 2026-12-15).
--json writes everything for analysis/godking_page.py.
"""
DEP_HEAVY, DEP_SOME, STANDOUT = .15, .08, .05
COUNTER_MIN, TOP_FOR_COUNTERS = .75, 30
import argparse, gzip, json, math, os, sys
import numpy as np
from collections import defaultdict

TIERS = [('S', .85), ('A', .70), ('B', .55), ('C', .40), ('D', .25), ('E', -1)]
tier_of = lambda m: next(t for t, lo in TIERS if m >= lo)
NO = ' (no NP)'
base = lambda s: s[:-len(NO)] if s.endswith(NO) else s
pct = lambda x: f'{round(100 * x)}%'


def read_rows(path):
    op = gzip.open if path.endswith('.gz') else open
    if not os.path.exists(path) and os.path.exists(path + '.gz'):
        path, op = path + '.gz', gzip.open
    latest = {}
    with op(path, 'rt') as f:
        for line in f:
            if line.strip():
                r = json.loads(line)
                latest[(r['name'], r['seed'])] = r
    return list(latest.values())


def grid(rows, names):
    """g[me][op] = [wins, n, hp left on wins (sum), timeouts, ms]"""
    names = set(names)
    g = defaultdict(lambda: defaultdict(lambda: [0, 0, 0.0, 0, 0]))
    envs = set()
    for r in rows:
        left, right = r['name'].split('|')[:2]
        if left not in names or right not in names:
            continue
        envs.add(r.get('prov', {}).get('env'))
        hp = {u['side']: (u['hpEnd'] / u['hpMax'] if u['hpMax'] else 0) for u in r['units'] if u.get('formate') != 9}
        for me, op, won, side in ((left, right, r['win'], 'left'), (right, left, not r['win'], 'right')):
            c = g[me][op]
            c[0] += won; c[1] += 1; c[3] += r['timeUp']; c[4] += r['ms']
            if won:
                c[2] += hp.get(side, 0)
    return g, envs


def summarize(g, spots, units):
    out = {}
    for x in spots:
        ops = g.get(x, {})
        if not ops:
            continue
        by_unit = defaultdict(list)
        for y, c in ops.items():
            if base(y) != base(x):
                by_unit[base(y)].append((y, c[0] / c[1]))
        if not by_unit:
            continue
        unit_rate = {u: sum(r for _, r in v) / len(v) for u, v in by_unit.items()}
        np_rate = {u: next((r for y, r in v if y == u), sum(r for _, r in v) / len(v)) for u, v in by_unit.items()}
        m = sum(unit_rate.values()) / len(unit_rate)
        n = sum(c[1] for y, c in ops.items() if base(y) != base(x))
        wins = sum(c[0] for y, c in ops.items() if base(y) != base(x))
        hp = sum(c[2] for y, c in ops.items() if base(y) != base(x))
        out[x] = dict(m=m, m_np=sum(np_rate.values()) / len(np_rate), se=math.sqrt(max(m * (1 - m), .01) / max(n, 1)), n=n,
                      beaten=sum(r > .5 for r in unit_rate.values()), of=len(unit_rate), hp=hp / wins if wins else 0,
                      worst=sorted((r, u) for u, r in unit_rate.items())[:3], unit_rate=unit_rate)
    return out


def bradley_terry(g, spots, prior=0.5, iters=2000):
    idx = {x: i for i, x in enumerate(spots)}
    n = len(spots)
    W = np.zeros((n, n)); N = np.zeros((n, n))
    for x, ops in g.items():
        for y, c in ops.items():
            if x in idx and y in idx:
                W[idx[x], idx[y]] += c[0]; N[idx[x], idx[y]] += c[1]
    p = np.ones(n)
    wins = W.sum(1) + prior
    for _ in range(iters):
        denom = (N / (p[:, None] + p[None, :])).sum(1) + 2 * prior / (p + 1.0)
        q = wins / denom
        q /= np.exp(np.mean(np.log(q)))
        if np.max(np.abs(q - p)) < 1e-10:
            p = q; break
        p = q
    elo = 1500 + 400 * np.log10(p)
    return {x: float(elo[i]) for x, i in idx.items()}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--units', required=True)
    ap.add_argument('--spots', required=True)
    ap.add_argument('--md', default=None)
    ap.add_argument('--json', default=None)
    ap.add_argument('--as-global', action='store_true', help='first-plan grids: a plain name of an NP owner whose NP is not out on global is that unit without it')
    ap.add_argument('grids', nargs='+', help='THEME=FILE')
    a = ap.parse_args()
    units = json.load(open(a.units))
    spots = [s['name'] if isinstance(s, dict) else s for s in json.load(open(a.spots))]
    files = dict(g.split('=', 1) for g in a.grids)
    out = []
    say = out.append

    def label(x):
        u = units[base(x)]
        no = x.endswith(NO) or (a.as_global and not u.get('npGlobal'))
        name = base(x) + ((' (no NP)' if no else ' (NP)') if u.get('npOwner') else '')
        return name

    def np_status(x):
        u = units[base(x)]
        if not u.get('npOwner'):
            return ''
        if u.get('npGlobal'):
            return 'NP out on global'
        return 'NP in a global Vault store (limited)' if u.get('npVault') else 'NP not on global'

    S = {}
    pooled = defaultdict(lambda: defaultdict(lambda: [0, 0, 0.0, 0, 0]))
    for theme, path in files.items():
        g, envs = grid(read_rows(path), spots)
        S[theme] = summarize(g, spots, units)
        for x, ops in g.items():
            for y, c in ops.items():
                pc = pooled[x][y]
                for k in range(5):
                    pc[k] += c[k]
        if len(envs) > 1:
            print(f'WARNING: {theme}: rows from {len(envs)} engine / data labels: {envs}', file=sys.stderr)
        missing = [x for x in spots if x not in S[theme]]
        if missing:
            print(f'NOTE: {theme}: {len(missing)} spots have no fights yet ({", ".join(missing[:5])}...)', file=sys.stderr)
    order = lambda s: sorted(s.items(), key=lambda kv: -kv[1]['m'])
    ths = list(files)
    # worst matchups kept for the pages: every losing one (at least 3, at most 25), unit opponents (both versions averaged)
    lost = lambda w: [p for i, p in enumerate(w) if p[0] < .5 or i < 3][:25]
    # season average per spot (only spots present in every grid)
    A = {}
    for x in spots:
        if all(x in S[t] for t in ths):
            vs = [S[t][x] for t in ths]
            units_ = vs[0]['unit_rate'].keys()
            ur = {u: sum(v['unit_rate'].get(u, 0) for v in vs) / len(vs) for u in units_}
            A[x] = dict(m=sum(v['m'] for v in vs) / len(vs), m_np=sum(v['m_np'] for v in vs) / len(vs),
                        se=math.sqrt(sum(v['se'] ** 2 for v in vs)) / len(vs), hp=sum(v['hp'] for v in vs) / len(vs),
                        beaten=sum(r > .5 for r in ur.values()), of=len(ur), worst=lost(sorted((r, u) for u, r in ur.items())),
                        lo=min(v['m'] for v in vs), hi=max(v['m'] for v in vs))
    # NP dependence
    dep = {}
    for u, info in units.items():
        if info.get('npOwner') and u in A and u + NO in A:
            dep[u] = A[u]['m'] - A[u + NO]['m']
    flag = lambda x: ('‡' if dep.get(base(x), 0) >= DEP_HEAVY else '†' if dep.get(base(x), 0) >= DEP_SOME else '') if not x.endswith(NO) and base(x) in dep else ''
    rank = {x: i + 1 for i, (x, _) in enumerate(order(A))}

    present = [x for x in spots if x in A]
    elo = bradley_terry(pooled, present)
    rate = lambda x, y: (pooled[x][y][0] / pooled[x][y][1]) if pooled[x][y][1] else None
    exp_ = lambda x, y: 1 / (1 + 10 ** ((elo[y] - elo[x]) / 400))
    # opponents' typical fight length (s) over all their fights
    flen = {x: sum(c[4] for c in pooled[x].values()) / max(1, sum(c[1] for c in pooled[x].values())) / 1000 for x in present}
    slow_cut = sorted(flen.values())[2 * len(flen) // 3]
    def into(x, pred):
        rs = [rate(x, y) for y in present if base(y) != base(x) and pred(y) and rate(x, y) is not None]
        return (sum(rs) / len(rs) - A[x]['m']) if rs else 0
    for x in present:
        A[x]['elo'] = elo[x]
        A[x]['into_tanks'] = into(x, lambda y: units[base(y)]['cls'] == 'guardian')
        A[x]['into_slow'] = into(x, lambda y: flen[y] >= slow_cut)
        A[x]['fight_s'] = flen[x]
    top = sorted(present, key=lambda x: -elo[x])[:TOP_FOR_COUNTERS]
    counters = {}
    for y in top:
        cs = [(rate(x, y) - exp_(x, y), x, rate(x, y)) for x in present
              if base(x) != base(y) and elo[x] < elo[y] and rate(x, y) is not None and rate(x, y) >= COUNTER_MIN]
        counters[y] = sorted(cs, reverse=True)[:5]
    # hardest opponents of each top spot by head-to-head rate, any Elo (fallback when it has fewer than 2 counterpicks)
    hardest = {y: sorted(((rate(x, y), x) for x in present if base(x) != base(y) and rate(x, y) is not None), reverse=True)[:6] for y in top}
    erank = {x: i + 1 for i, x in enumerate(sorted(present, key=lambda x: -elo[x]))}
    say(f'# Godking Clash 1v1 tier list ({len(set(map(base, spots)))} units, {len(spots)} spots)\n')
    say('Every spot against every other, both ways; equal CP, site builds, 30m tier, copy 22 (120 s), no artifacts. '
        'Units that own a Noble Phantasm appear twice: with it (NP) and without (no NP: class generic relic, Divinity 1). '
        'Win rate = mean against the 97 other units, each weighted once (both versions of an NP owner averaged)'
        + (f', averaged over the {len(ths)} seasons ({", ".join(ths)}).' if len(ths) > 1 else '.')
        + f' Tiers: {", ".join(f"{t} >= {round(100 * lo)}%" for t, lo in TIERS[:-1])}, E below. '
        f'‡ = heavily NP-dependent (its NP is worth {round(100 * DEP_HEAVY)}+ points), † = {round(100 * DEP_SOME)}-{round(100 * DEP_HEAVY) - 1} points.\n')
    say('## Tier list' + (' (season average)' if len(ths) > 1 else f' ({ths[0]})') + '\n')
    by = defaultdict(list)
    for x, v in order(A):
        by[tier_of(v['m'])].append(f'{label(x)}{flag(x)} {pct(v["m"])}')
    say('\n'.join(f'- **{t}**: ' + ', '.join(by[t]) for t, _ in TIERS if by[t]) + '\n')

    say('## Elo (Bradley-Terry over every fight of every season)\n')
    say('| Elo rank | Spot | Elo | Win rate | Tier | Into tanks | Into slow fights |')
    say('|---|---|---|---|---|---|---|')
    for x in sorted(present, key=lambda x: -elo[x]):
        v = A[x]
        say(f'| {erank[x]} | {label(x)}{flag(x)} | {round(v["elo"])} | {pct(v["m"])} | {tier_of(v["m"])} | {round(100 * v["into_tanks"]):+d} | {round(100 * v["into_slow"]):+d} |')
    say('')
    say(f'## Counterpicks for the top {TOP_FOR_COUNTERS} by Elo (lower-rated spots that beat them {pct(COUNTER_MIN)}+)\n')
    for y in top:
        cs = counters[y]
        say(f'- **{label(y)}** (Elo {round(elo[y])}): ' + (', '.join(f'{label(x)} {pct(r)} (expected {pct(r - d)})' for d, x, r in cs) or 'none'))
    say('')
    say('## Noble Phantasm dependence\n')
    say('| Unit | NP | With NP | Without | NP worth (pts) | Tier with / without | Rank with / without |')
    say('|---|---|---|---|---|---|---|')
    for u in sorted(dep, key=lambda u: -dep[u]):
        w, wo = A[u]['m'], A[u + NO]['m']
        mark = ' ‡' if dep[u] >= DEP_HEAVY else ' †' if dep[u] >= DEP_SOME else ''
        say(f'| {u}{mark} | {np_status(u)} | {pct(w)} | {pct(wo)} | {round(100 * dep[u]):+d} | {tier_of(w)} / {tier_of(wo)} | {rank[u]} / {rank[u + NO]} |')
    say('')

    if len(ths) > 1:
        say(f'## Season standouts ({round(100 * STANDOUT)}+ points off the spot\'s average)\n')
        for t in ths:
            ups = sorted(((S[t][x]['m'] - A[x]['m'], x) for x in A if S[t][x]['m'] - A[x]['m'] >= STANDOUT), reverse=True)
            downs = sorted((S[t][x]['m'] - A[x]['m'], x) for x in A if A[x]['m'] - S[t][x]['m'] >= STANDOUT)
            f = lambda l: ', '.join(f'{label(x)} {round(100 * d):+d}' for d, x in l) or 'none'
            say(f'- **{t}**: up {f(ups)}; down {f(downs)}')
        say('')
        say('## Seasons side by side (win rate, rank)\n')
        say('| Spot | Average | ' + ' | '.join(ths) + ' |')
        say('|---|---|' + '---|' * len(ths))
        rk = {t: {x: i + 1 for i, (x, _) in enumerate(order(S[t]))} for t in ths}
        for x, v in order(A):
            cells = [f'{pct(S[t][x]["m"])} ({rk[t][x]})' for t in ths]
            say(f'| {label(x)}{flag(x)} | {pct(v["m"])} ({rank[x]}) | ' + ' | '.join(cells) + ' |')
        say('')

    say('## Details' + (' (season average)' if len(ths) > 1 else '') + '\n')
    say('| Tier | Rank | Elo | Spot | NP | Win rate | ± | Seasons low-high | Units beaten | Worst matchups |')
    say('|---|---|---|---|---|---|---|---|---|---|')
    for i, (x, v) in enumerate(order(A)):
        u = units[base(x)]
        worst = ', '.join(f'{y} {pct(r)}' for r, y in v['worst'][:3])
        say(f'| {tier_of(v["m"])} | {i + 1} | {round(v["elo"])} | {label(x)}{flag(x)} | {np_status(x)} | {pct(v["m"])} | '
            f'{round(100 * v["se"])} | {pct(v["lo"])}-{pct(v["hi"])} | {v["beaten"]} / {v["of"]} | {worst} |')
    say('')

    if a.json:
        json.dump(dict(seasons=ths, tiers=[[t, lo] for t, lo in TIERS], dep_heavy=DEP_HEAVY, dep_some=DEP_SOME,
                       spots={x: dict(label=label(x), base=base(x), noNp=x.endswith(NO) or (a.as_global and units[base(x)].get('npOwner') and not units[base(x)].get('npGlobal')),
                                      flag=flag(x), np=np_status(x), cls=units[base(x)]['cls'], factions=units[base(x)]['factions'],
                                      forecast=units[base(x)].get('globalDate'), tw=bool(units[base(x)].get('twOnly')), m=A[x]['m'], lo=A[x]['lo'], hi=A[x]['hi'], elo=A[x]['elo'],
                                      erank=erank[x], tier=tier_of(A[x]['m']), into_tanks=A[x]['into_tanks'], into_slow=A[x]['into_slow'],
                                      hp=A[x]['hp'], worst=[[u, r] for r, u in A[x]['worst']],
                                      seasons={t: S[t][x]['m'] for t in ths}) for x in present},
                       dep={u: dict(w=A[u]['m'], wo=A[u + NO]['m'], d=d) for u, d in dep.items()},
                       standouts={t: [[x, S[t][x]['m'] - A[x]['m']] for x in present if abs(S[t][x]['m'] - A[x]['m']) >= STANDOUT] for t in ths},
                       counters={y: [[x, r, r - d] for d, x, r in cs] for y, cs in counters.items()},
                       hardest={y: [[x, r] for r, x in hs] for y, hs in hardest.items()}), open(a.json, 'w'), indent=0)
    text = '\n'.join(out) + '\n'
    if a.md:
        open(a.md, 'w').write(text)
    sys.stdout.write(text)


if __name__ == '__main__':
    main()
