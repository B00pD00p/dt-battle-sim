#!/usr/bin/env python3
"""Godking Clash 1v1 tier list from sim/godking.mjs grid results (round v46).

    python3 -I analysis/godking_tiers.py --units experiments/v46/units.json --spots experiments/v46/spots.json \
        wild=results/godking/v46-wild.jsonl [elemental=results/godking/v46-elemental.jsonl ...] [--md out.md]

A spot is one fighter of the grid: units that own a Noble Phantasm have two ("X" with it, "X (no NP)" without), the
others one. Each THEME=FILE is one grid (every spot against every other, both ways).

Win rate of a spot = its mean result against the 97 other units, each unit weighted once: against a unit with two
spots, the average of the two (a field where half the NP owners have their NP). "vs NP field" uses only the opponents'
with-NP spots. Also: opponents beaten (> 50%), HP left after its wins (what it carries into the next fight of a top-8
queue), its worst matchups. Tiers by win rate: S >= 85%, A >= 70%, B >= 55%, C >= 40%, D >= 25%, E below.
"""
import argparse, gzip, json, math, os, sys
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


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--units', required=True)
    ap.add_argument('--spots', required=True)
    ap.add_argument('--md', default=None)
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
        return name + (f' (forecast, {u["globalDate"]})' if u.get('globalDate') else '')

    def np_status(x):
        u = units[base(x)]
        if not u.get('npOwner'):
            return ''
        if u.get('npGlobal'):
            return 'NP out on global'
        return 'NP in a global Vault store (limited)' if u.get('npVault') else 'NP not on global'

    S = {}
    for theme, path in files.items():
        g, envs = grid(read_rows(path), spots)
        S[theme] = summarize(g, spots, units)
        if len(envs) > 1:
            print(f'WARNING: {theme}: rows from {len(envs)} engine / data labels: {envs}', file=sys.stderr)
        missing = [x for x in spots if x not in S[theme]]
        if missing:
            print(f'NOTE: {theme}: {len(missing)} spots have no fights yet ({", ".join(missing[:5])}...)', file=sys.stderr)
    order = lambda s: sorted(s.items(), key=lambda kv: -kv[1]['m'])
    first = list(files)[0]

    say(f'# Godking Clash 1v1 tier list ({len(set(map(base, spots)))} units, {len(spots)} spots)\n')
    say('Every spot against every other, both ways; equal CP, site builds, 30m tier, copy 22 (120 s), no artifacts. '
        'Units that own a Noble Phantasm appear twice: with it (NP) and without (no NP: class generic relic, Divinity 1). '
        'Win rate = mean against the 97 other units, each weighted once (both versions of an NP owner averaged). '
        f'Tiers: {", ".join(f"{t} >= {round(100 * lo)}%" for t, lo in TIERS[:-1])}, E below.\n')

    for theme in files:
        say(f'## {theme}\n')
        by = defaultdict(list)
        for x, v in order(S[theme]):
            by[tier_of(v['m'])].append(f'{label(x)} {pct(v["m"])}')
        say('\n'.join(f'- **{t}**: ' + ', '.join(by[t]) for t, _ in TIERS if by[t]) + '\n')

    s0 = S[first]
    rank = {x: i + 1 for i, (x, _) in enumerate(order(s0))}
    say(f'## What each Noble Phantasm is worth ({first})\n')
    say('| Unit | NP | With NP | Without | Change (pts) | Rank with / without |')
    say('|---|---|---|---|---|---|')
    owners = [u for u in units if units[u].get('npOwner') and u in s0 and u + NO in s0]
    for u in sorted(owners, key=lambda u: s0[u + NO]['m'] - s0[u]['m']):
        w, wo = s0[u]['m'], s0[u + NO]['m']
        say(f'| {u} | {np_status(u)} | {pct(w)} | {pct(wo)} | {round(100 * (w - wo)):+d} | {rank[u]} / {rank[u + NO]} |')
    say('')

    if len(files) > 1:
        ths = list(files)
        say('## Themes side by side (win rate, rank)\n')
        say('| Spot | Factions | ' + ' | '.join(ths) + ' | Best theme |')
        say('|---|---|' + '---|' * len(ths) + '---|')
        rk = {t: {x: i + 1 for i, (x, _) in enumerate(order(S[t]))} for t in ths}
        for x, _ in order(s0):
            cells = [f'{pct(S[t][x]["m"])} ({rk[t][x]})' if x in S[t] else '-' for t in ths]
            best = max((t for t in ths if x in S[t]), key=lambda t: S[t][x]['m'])
            say(f'| {label(x)} | {" / ".join(units[base(x)]["factions"])} | ' + ' | '.join(cells) + f' | {best} |')
        say('')

    for theme in files:
        say(f'### {theme}: details\n')
        say('| Tier | Rank | Spot | Class | Factions | NP | Win rate | ± | vs NP field | Units beaten | HP left on wins | Worst matchups |')
        say('|---|---|---|---|---|---|---|---|---|---|---|---|')
        for i, (x, v) in enumerate(order(S[theme])):
            u = units[base(x)]
            worst = ', '.join(f'{y} {pct(r)}' for r, y in v['worst'])
            say(f'| {tier_of(v["m"])} | {i + 1} | {label(x)} | {u["cls"]} | {" / ".join(u["factions"])} | {np_status(x)} | {pct(v["m"])} | '
                f'{round(100 * v["se"])} | {pct(v["m_np"])} | {v["beaten"]} / {v["of"]} | {pct(v["hp"])} | {worst} |')
        say('')

    text = '\n'.join(out) + '\n'
    if a.md:
        open(a.md, 'w').write(text)
    sys.stdout.write(text)


if __name__ == '__main__':
    main()
