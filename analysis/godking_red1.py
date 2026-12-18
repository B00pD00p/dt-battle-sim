#!/usr/bin/env python3
"""Red 1 loss per Godking tier-list entry (round v52), from round v46's Diamond grids and round v52's Red 1 grids.

    python3 -I analysis/godking_red1.py --spots experiments/v46/spots.json \
        wild=results/godking/v46-wild.jsonl:results/godking/v52-red1-wild.jsonl [season=DIAMOND:RED1 ...] \
        [--tiers results/godking/v46-tiers.json] [--json out.json] [--md out.md]

For each entry x and season: Diamond rate = x's win rate against the Diamond entries (round v46's rows), Red 1 rate =
the win rate of "x (Red 1)" against the same Diamond entries (round v52's rows); opponents are weighted per unit (an NP
owner's two entries averaged) and x's own unit is left out, so both rates use the same field. Loss = Diamond - Red 1 (round v52: Red 1 at 9M CP against the Diamond field at 10M, so the loss includes the CP gap),
averaged over the seasons given. Marks (user, 2026-12-18: like the NP marks) go by the drop in strength on the Elo
scale, 400 x log10 of the odds (rates clamped to 1-99%), because win-rate points squeeze at both ends (a 98% unit can
lose at most a few points, a 5% one almost none): an entry whose Elo drop is at least the average + 1 standard
deviation gets the heavy mark, + 0.5 the light one (user, 2026-12-18: mark more readily; first cut 1.5 / 1). Only entries without their NP (user, 2026-12-18) at 20%+ at Diamond are marked
or enter that average (below 20%, the rates are too close to 0 to say). With --tiers, the result is merged into
that JSON (key "red1": per entry rate / loss / mark, plus the average) for analysis/godking_page.py and
godking_search.py.
"""
import argparse, json, math, sys
from collections import defaultdict

R1 = ' (Red 1)'
NO = ' (no NP)'
MARK_HEAVY, MARK_SOME = 1.0, 0.5  # standard deviations of the Elo drop above its average
MIN_DIAMOND = .2
ELO = 400 / math.log(10)


def logit(p):
    p = max(.01, min(.99, p))
    return math.log(p / (1 - p))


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
    raw = json.load(open(a.spots))
    spots = [s['name'] if isinstance(s, dict) else s for s in raw]
    with_np = {s['name'] for s in raw if isinstance(s, dict) and s.get('npOut')}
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
        v['elo'] = ELO * (logit(v['diamond']) - logit(v['red1']))
    # marks only for entries without their NP (user, 2026-12-18: an NP version loses its NP's Red 6 / Divinity 3 parts too,
    # about 11-14 points more, so it would dominate the marks); the average and spread are over those entries
    for x, v in res.items():
        v['np'] = x in with_np
    big = [v['elo'] for v in res.values() if v['diamond'] >= MIN_DIAMOND and not v['np']]
    eavg = sum(big) / len(big)
    esd = math.sqrt(sum((e - eavg) ** 2 for e in big) / max(1, len(big) - 1))
    avg_mid = sum(v['loss'] for v in res.values() if v['diamond'] >= MIN_DIAMOND and not v['np']) / len(big)
    mid_all = [v['loss'] for v in res.values() if v['diamond'] >= MIN_DIAMOND]
    mid_np = [v['loss'] for v in res.values() if v['diamond'] >= MIN_DIAMOND and v['np']]
    avg_all, avg_np = sum(mid_all) / len(mid_all), sum(mid_np) / len(mid_np)
    for v in res.values():
        z = (v['elo'] - eavg) / esd
        v['mark'] = '' if v['diamond'] < MIN_DIAMOND or v['np'] else '▼▼' if z >= MARK_HEAVY else '▼' if z >= MARK_SOME else ''
    out = []
    pct = lambda v: f'{round(100 * v)}%'
    out.append(f'# Godking Clash 1v1 at Red 1 ({len(res)} entries; seasons: {", ".join(ths)})\n')
    out.append(f'Average Red 1 loss (entries at {round(100 * MIN_DIAMOND)}%+ at Diamond): **{round(100 * avg_mid, 1)} points** of win rate '
               f'for the {len(big)} entries without their NP (units with no NP and NP owners without it), {round(100 * avg_np, 1)} with their NP, '
               f'{round(100 * avg_all, 1)} for all; {round(100 * avg, 1)} over every entry. Marks only for entries without their NP; their average drop '
               f'on the Elo scale is {round(eavg)} (spread {round(esd)}). Marks: ▼▼ at {round(eavg + MARK_HEAVY * esd)}+ Elo, '
               f'▼ at {round(eavg + MARK_SOME * esd)}+ (entries at {round(100 * MIN_DIAMOND)}%+ without their NP only).\n')
    out.append('| Entry | Diamond | Red 1 | Loss (points) | Drop (Elo) | Mark |')
    out.append('|---|---|---|---|---|---|')
    for x, v in sorted(res.items(), key=lambda kv: -kv[1]['elo']):
        out.append(f'| {x} | {pct(v["diamond"])} | {pct(v["red1"])} | {round(100 * v["loss"]):+d} | {round(v["elo"])} | {v["mark"]} |')
    text = '\n'.join(out) + '\n'
    if a.md:
        open(a.md, 'w').write(text)
    sys.stdout.write(text)
    blob = dict(seasons=ths, average=avg, sd=sd, average_mid=avg_mid, average_np=avg_np, average_all20=avg_all, marks_for='entries without their NP', min_diamond=MIN_DIAMOND, elo_average=eavg, elo_sd=esd,
                heavy=eavg + MARK_HEAVY * esd, some=eavg + MARK_SOME * esd, entries=res)
    if a.json:
        json.dump(blob, open(a.json, 'w'), indent=0)
    if a.tiers:
        t = json.load(open(a.tiers))
        t['red1'] = blob
        json.dump(t, open(a.tiers, 'w'), indent=0)


if __name__ == '__main__':
    main()
