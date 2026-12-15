#!/usr/bin/env python3
"""Godking Clash 1v1 tier list from sim/godking.mjs grid results (round v46).

    python3 -I analysis/godking_tiers.py --units experiments/v46/units.json --nonp wild \
        wild=results/godking/v46-wild.jsonl elemental=results/godking/v46-elemental.jsonl ... [--md out.md]

Each THEME=FILE is one grid (every unit against every other, both ways). --nonp THEME: that file also holds the
no-NP grid (sim/godking.mjs --no-np): units whose Noble Phantasm is out on global appear as "NAME (no NP)" there, and
fights between two unchanged units are shared by both grids.

Per unit: mean win rate against the field (each opponent weighted equally, both ways), its standard error, opponents
beaten (> 50%), HP left after its wins (what it brings into the next fight of a top-8 queue), its worst matchups.
Tiers by mean win rate: S >= 85%, A >= 70%, B >= 55%, C >= 40%, D >= 25%, E below.
"""
import argparse, gzip, json, math, os, sys
from collections import defaultdict

TIERS = [('S', .85), ('A', .70), ('B', .55), ('C', .40), ('D', .25), ('E', -1)]
tier_of = lambda m: next(t for t, lo in TIERS if m >= lo)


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
    """Per fighter: per opponent [wins, n, hp left on wins (sum), wins counted for hp, timeouts, ms]."""
    names = set(names)
    g = defaultdict(lambda: defaultdict(lambda: [0, 0, 0.0, 0, 0, 0]))
    envs = set()
    for r in rows:
        left, right = r['name'].split('|')[:2]
        if left not in names or right not in names:
            continue
        envs.add(r.get('prov', {}).get('env'))
        hp = {u['side']: (u['hpEnd'] / u['hpMax'] if u['hpMax'] else 0) for u in r['units'] if u.get('formate') != 9}
        for me, op, won, side in ((left, right, r['win'], 'left'), (right, left, not r['win'], 'right')):
            c = g[me][op]
            c[0] += won; c[1] += 1; c[4] += r['timeUp']; c[5] += r['ms']
            if won:
                c[2] += hp.get(side, 0); c[3] += 1
    return g, envs


def summary(g, field):
    out = {}
    for x in field:
        ops = [(y, c) for y, c in g.get(x, {}).items()]
        if not ops:
            continue
        rates = [c[0] / c[1] for _, c in ops]
        n = sum(c[1] for _, c in ops)
        m = sum(rates) / len(rates)
        se = math.sqrt(max(m * (1 - m), .01) / n)
        hp_n = sum(c[3] for _, c in ops)
        out[x] = dict(m=m, se=se, n=n, beaten=sum(r > .5 for r in rates), of=len(rates),
                      hp=(sum(c[2] for _, c in ops) / hp_n) if hp_n else 0,
                      to=sum(c[4] for _, c in ops) / n, sec=sum(c[5] for _, c in ops) / n / 1000,
                      worst=sorted(((c[0] / c[1], y) for y, c in ops))[:3],
                      rates={y: c[0] / c[1] for y, c in ops})
    return out


def base(name):
    return name.replace(' (no NP)', '')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--units', required=True)
    ap.add_argument('--nonp', default=None)
    ap.add_argument('--md', default=None)
    ap.add_argument('grids', nargs='+', help='THEME=FILE')
    a = ap.parse_args()
    units = json.load(open(a.units))
    roster = list(units)
    files = dict(g.split('=', 1) for g in a.grids)
    out = []
    say = out.append
    fmt_pct = lambda x: f'{round(100 * x)}%'

    def unit_cell(x):
        u = units[base(x)]
        mark = f' (forecast, {u["globalDate"]})' if u['globalDate'] else ''
        return f'{base(x)}{mark}'

    def tier_table(s, title, extra=None):
        say(f'### {title}\n')
        say('| Tier | Rank | Unit | Class | Factions | Win rate | ± | Beaten | HP left on wins | Worst matchups |')
        say('|---|---|---|---|---|---|---|---|---|---|')
        for i, (x, v) in enumerate(sorted(s.items(), key=lambda kv: -kv[1]['m'])):
            u = units[base(x)]
            worst = ', '.join(f'{base(y)} {fmt_pct(r)}' for r, y in v['worst'])
            say(f'| {tier_of(v["m"])} | {i + 1} | {unit_cell(x)} | {u["cls"]} | {" / ".join(u["factions"])} | {fmt_pct(v["m"])} | '
                f'{round(100 * v["se"])} | {v["beaten"]} / {v["of"]} | {fmt_pct(v["hp"])} | {worst} |')
        say('')

    def tier_lines(s):
        by = defaultdict(list)
        for x, v in sorted(s.items(), key=lambda kv: -kv[1]['m']):
            by[tier_of(v['m'])].append(f'{base(x)} {fmt_pct(v["m"])}')
        return [f'- **{t}**: ' + ', '.join(by[t]) for t, _ in TIERS if by[t]]

    summaries = {}
    for theme, path in files.items():
        rows = read_rows(path)
        g, envs = grid(rows, roster)
        summaries[theme] = summary(g, roster)
        if len(envs) > 1:
            print(f'WARNING: {theme}: rows from {len(envs)} engine / data labels: {envs}', file=sys.stderr)

    first = list(files)[0]
    say(f'# Godking Clash 1v1 tier list ({len(roster)} units)\n')
    say('Every unit against every other, both ways, equal CP, site builds, 30m tier, copy 22 (120 s), no artifacts. '
        f'Tiers by mean win rate against the field: {", ".join(f"{t} >= {round(100 * lo)}%" for t, lo in TIERS[:-1])}, E below.\n')
    for theme in files:
        say(f'## {theme}: tiers\n')
        say('\n'.join(tier_lines(summaries[theme])) + '\n')

    if a.nonp and a.nonp in files:
        rows = read_rows(files[a.nonp])
        nonp_names = [f'{x} (no NP)' if units[x]['npGlobal'] else x for x in roster]
        g, _ = grid(rows, nonp_names)
        s_no = summary(g, nonp_names)
        say(f'## {a.nonp}: without Noble Phantasms\n')
        say('\n'.join(tier_lines(s_no)) + '\n')
        s_np = summaries[a.nonp]
        rank_np = {x: i + 1 for i, (x, _) in enumerate(sorted(s_np.items(), key=lambda kv: -kv[1]['m']))}
        rank_no = {base(x): i + 1 for i, (x, _) in enumerate(sorted(s_no.items(), key=lambda kv: -kv[1]['m']))}
        say(f'### What each Noble Phantasm is worth ({a.nonp}; units whose NP is out on global)\n')
        say('| Unit | With NP | Without | Change (pts) | Rank with / without |')
        say('|---|---|---|---|---|')
        movers = [x for x in roster if units[x]['npGlobal'] and x in s_np and f'{x} (no NP)' in s_no]
        for x in sorted(movers, key=lambda x: s_no[f'{x} (no NP)']['m'] - s_np[x]['m']):
            w, wo = s_np[x]['m'], s_no[f'{x} (no NP)']['m']
            say(f'| {unit_cell(x)} | {fmt_pct(w)} | {fmt_pct(wo)} | {round(100 * (w - wo)):+d} | {rank_np[x]} / {rank_no[x]} |')
        say('')

    if len(files) > 1:
        say('## Themes side by side (win rate; rank)\n')
        ths = list(files)
        say('| Unit | Factions | ' + ' | '.join(ths) + ' | Best theme |')
        say('|---|---|' + '---|' * len(ths) + '---|')
        ranks = {t: {x: i + 1 for i, (x, _) in enumerate(sorted(summaries[t].items(), key=lambda kv: -kv[1]['m']))} for t in ths}
        for x in sorted(roster, key=lambda x: -summaries[first].get(x, {'m': 0})['m']):
            cells = [f'{fmt_pct(summaries[t][x]["m"])} ({ranks[t][x]})' if x in summaries[t] else '-' for t in ths]
            best = max((t for t in ths if x in summaries[t]), key=lambda t: summaries[t][x]['m'], default='-')
            say(f'| {x} | {" / ".join(units[x]["factions"])} | ' + ' | '.join(cells) + f' | {best} |')
        say('')

    for theme in files:
        tier_table(summaries[theme], f'{theme}: details')

    text = '\n'.join(out) + '\n'
    if a.md:
        open(a.md, 'w').write(text)
    sys.stdout.write(text)


if __name__ == '__main__':
    main()
