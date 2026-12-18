#!/usr/bin/env python3
"""Red 1 loss per Godking tier-list entry (round v52), from round v46's Diamond grids and round v52's Red 1 grids.

    python3 -I analysis/godking_red1.py --spots experiments/v46/spots.json \
        wild=results/godking/v46-wild.jsonl:results/godking/v52-red1-wild.jsonl [season=DIAMOND:RED1 ...] \
        [--tiers results/godking/v46-tiers.json] [--json out.json] [--md out.md]

For each entry x and season: Diamond rate = x's win rate against the Diamond entries (round v46's rows), Red 1 rate =
the win rate of "x (Red 1)" against the same Diamond entries (round v52's rows); opponents are weighted per unit (an NP
owner's two entries averaged) and x's own unit is left out, so both rates use the same field. Loss = Diamond - Red 1 (round v52: Red 1 at 9M CP against the Diamond field at 10M, so the loss includes the CP gap),
averaged over the seasons given. Marks (user, 2026-12-18: like the NP marks): an entry losing at least MARK_HEAVY points
more than the average loss gets the heavy mark, MARK_SOME more the light one. With --tiers, the result is merged into
that JSON (key "red1": per entry rate / loss / mark, plus the average) for analysis/godking_page.py and
godking_search.py.
"""
import argparse, json, math, sys
from collections import defaultdict

R1 = ' (Red 1)'
NO = ' (no NP)'
MARK_HEAVY, MARK_SOME = .15, .08


def base(x):
    x = x[:-len(R1)] if x.endswith(R1) else x
    return x[:-len(NO)] if x.endswith(NO) else x


def rows(path):
    with open(path) as f:
        for l in f:
            l = l.strip()
            if l:
                yield json.loads(l)


def rates(paths, entries, diamond):
    """wins / fights of fighter x against opponent y over both ways, latest row per name+seed."""
    latest = {}
    for p in paths:
        for r in rows(p):
            latest[(r['name'], r.get('seed'))] = r
    c = defaultdict(lambda: [0, 0])
    for (name, _), r in latest.items():
        l, rr = name.split('|')[:2]
        lw = bool(r['win'])  # Godking rows: the engine's verdict, time-outs decided by HP (as godking_tiers.py reads them)
        rw = not lw
        for x, y, w in ((l, rr, lw), (rr, l, rw)):
            if x in entries and y in diamond:
                c[(x, y)][0] += w
                c[(x, y)][1] += 1
    return c


def field_rate(c, x, diamond):
    """mean over opponent units (entries of one unit averaged) of x's rate, own unit left out."""
    per = defaultdict(list)
    for y in diamond:
        if base(y) == base(x):
            continue
        w, n = c.get((x, y), (0, 0))
        if n:
            per[base(y)].append(w / n)
    us = [sum(v) / len(v) for v in per.values()]
    return (sum(us) / len(us), len(us)) if us else (None, 0)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--spots', required=True)
    ap.add_argument('--tiers')
    ap.add_argument('--json')
    ap.add_argument('--md')
    ap.add_argument('seasons', nargs='+', help='season=DIAMOND.jsonl:RED1.jsonl')
    a = ap.parse_args()
    spots = [s['name'] if isinstance(s, dict) else s for s in json.load(open(a.spots))]
    diamond = set(spots)
    red = {x + R1 for x in spots}
    per_season = {}
    for arg in a.seasons:
        t, files = arg.split('=', 1)
        dpath, rpath = files.split(':')
        cd = rates([dpath], diamond, diamond)
        cr = rates([rpath], red, diamond)
        per_season[t] = {}
        for x in spots:
            d, _ = field_rate(cd, x, diamond)
            r, n = field_rate(cr, x + R1, diamond)
            if d is not None and r is not None:
                per_season[t][x] = (d, r, n)
    ths = list(per_season)
    res = {}
    for x in spots:
        if all(x in per_season[t] for t in ths):
            d = sum(per_season[t][x][0] for t in ths) / len(ths)
            r = sum(per_season[t][x][1] for t in ths) / len(ths)
            res[x] = dict(diamond=d, red1=r, loss=d - r, seasons={t: per_season[t][x][1] for t in ths})
    if not res:
        sys.exit('no entry has both Diamond and Red 1 rows')
    losses = [v['loss'] for v in res.values()]
    avg = sum(losses) / len(losses)
    sd = math.sqrt(sum((l - avg) ** 2 for l in losses) / max(1, len(losses) - 1))
    for v in res.values():
        v['excess'] = v['loss'] - avg
        v['mark'] = '▼▼' if v['excess'] >= MARK_HEAVY else '▼' if v['excess'] >= MARK_SOME else ''
    out = []
    pct = lambda v: f'{round(100 * v)}%'
    out.append(f'# Godking Clash 1v1 at Red 1 ({len(res)} entries; seasons: {", ".join(ths)})\n')
    out.append(f'Average Red 1 loss: **{round(100 * avg, 1)} points** of win rate (spread {round(100 * sd, 1)}); marks: ▼▼ at '
               f'{round(100 * MARK_HEAVY)}+ points more than average, ▼ at {round(100 * MARK_SOME)}-{round(100 * MARK_HEAVY) - 1}.\n')
    out.append('| Entry | Diamond | Red 1 | Loss | vs average | Mark |')
    out.append('|---|---|---|---|---|---|')
    for x, v in sorted(res.items(), key=lambda kv: -kv[1]['loss']):
        out.append(f'| {x} | {pct(v["diamond"])} | {pct(v["red1"])} | {round(100 * v["loss"]):+d} | {round(100 * v["excess"]):+d} | {v["mark"]} |')
    text = '\n'.join(out) + '\n'
    if a.md:
        open(a.md, 'w').write(text)
    sys.stdout.write(text)
    blob = dict(seasons=ths, average=avg, sd=sd, heavy=MARK_HEAVY, some=MARK_SOME, entries=res)
    if a.json:
        json.dump(blob, open(a.json, 'w'), indent=0)
    if a.tiers:
        t = json.load(open(a.tiers))
        t['red1'] = blob
        json.dump(t, open(a.tiers, 'w'), indent=0)


if __name__ == '__main__':
    main()
