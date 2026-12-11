#!/usr/bin/env python3
"""Round v28 block B (Kotori cross-faction) in detail, from sim/kotori_probe.mjs rows.

Usage: python3 -I experiments/v28/cross_report.py results/v28-cross.jsonl [HOST ...]

Per host (red, blue, green, dark, ow): for the base and each Kotori version
  - margin by opponent and side, paired against the base on the same battles;
  - each own unit: share of the team's damage, damage taken, alive at the end, average time it fell;
  - the enemy's damage dealt, healing done and units lost per battle;
  - Kotori's mechanism (rebirths, Ignites, shred stacks, Martyr) and when she falls.
The probe rows carry a compact per-unit list `pu`: [side, hero id, damage, healing, taken, fell at ms or null].
"""
import json
import os
import statistics as st
import sys
from collections import defaultdict

HERE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
try:
    NAMES = json.load(open(os.path.join(HERE, 'local', 'heroes.json')))
except OSError:
    NAMES = {}


def name(h):
    h = str(h)
    return 'wyrm' if h.startswith('85') else NAMES.get(h, h)


def se(xs):
    return st.stdev(xs) / len(xs) ** 0.5 if len(xs) > 1 else 0.0


def load(path):
    rows = []
    with open(path) as f:
        for line in f:
            if line.strip():
                rows.append(json.loads(line))
    return rows


def key(r):
    return (r['opp'], r['own'], r['seed'])


def units(rs):
    acc = defaultdict(lambda: [0.0, 0.0, 0, [], 0])  # dmg, taken, alive, fell times, n
    for r in rs:
        for side, hero, dmg, heal, taken, fell in r['pu']:
            if side != r['own']:
                continue
            a = acc[name(hero)]
            a[0] += dmg; a[1] += taken; a[2] += fell is None; a[4] += 1
            if fell is not None:
                a[3].append(fell / 1000)
    tot = sum(a[0] for a in acc.values()) or 1
    out = []
    for k, a in acc.items():
        out.append((k, a[0] / tot, a[0] / a[4] / 1e6, a[1] / a[4] / 1e6, a[2] / a[4], st.mean(a[3]) if a[3] else None))
    return sorted(out, key=lambda x: -x[1])


def enemy(rs):
    d = h = lost = 0
    for r in rs:
        for side, hero, dmg, heal, taken, fell in r['pu']:
            if side == r['own'] or str(hero).startswith('85'):
                continue
            d += dmg; h += heal; lost += fell is not None
    n = len(rs)
    return d / n / 1e6, h / n / 1e6, lost / n


def report(rows, host):
    teams = sorted({r['team'] for r in rows if r['team'].startswith(f'k28{host}--')}, key=lambda t: (not t.endswith('base'), t))
    by = {t: {key(r): r for r in rows if r['team'] == t} for t in teams}
    base = by[teams[0]]
    print(f'\n=== {host} ===')
    opps = sorted({k[0] for k in base})
    head = 'version'.ljust(26) + ''.join(o[:12].rjust(13) for o in opps) + '   all (se)   win%  sec'
    print(head)
    for t in teams:
        cells = []
        for o in opps:
            ks = [k for k in base if k[0] == o]
            m = st.mean(by[t][k]['margin'] for k in ks)
            cells.append(f'{m:+.2f}'.rjust(13))
        ms = [r['margin'] for r in by[t].values()]
        print(t.split('--')[1].ljust(26) + ''.join(cells) + f'   {st.mean(ms):+.2f} ({se(ms):.2f})  {100*st.mean(r["win"] for r in by[t].values()):3.0f}  {st.mean(r["ms"] for r in by[t].values())/1000:4.0f}')
    for t in teams[1:]:
        ks = [k for k in base if k in by[t]]
        d = [by[t][k]['margin'] - base[k]['margin'] for k in ks]
        att = [by[t][k]['margin'] - base[k]['margin'] for k in ks if k[1] == 'left']
        de = [by[t][k]['margin'] - base[k]['margin'] for k in ks if k[1] == 'right']
        flips = sum((by[t][k]['win'] and not base[k]['win']) for k in ks), sum((base[k]['win'] and not by[t][k]['win']) for k in ks)
        print(f'  {t.split("--")[1]}: delta {st.mean(d):+.2f} +-{se(d):.2f}; attacking {st.mean(att):+.2f}, defending {st.mean(de):+.2f}; battles won / lost vs base {flips[0]} / {flips[1]}')
    for t in teams:
        rs = list(by[t].values())
        ed, eh, el = enemy(rs)
        print(f'-- {t.split("--")[1]}: enemy deals {ed:.0f}M, heals {eh:.0f}M, loses {el:.1f} units per battle; own damage {st.mean(r["ownDmg"] for r in rs)/1e6:.0f}M')
        for k, sh, dm, tk, al, fell in units(rs):
            print(f'     {k:18s} {100*sh:5.1f}%  {dm:6.1f}M dealt  {tk:6.1f}M taken  alive {100*al:3.0f}%  falls at {fell:5.1f}s' if fell else
                  f'     {k:18s} {100*sh:5.1f}%  {dm:6.1f}M dealt  {tk:6.1f}M taken  alive {100*al:3.0f}%')
        if rs[0]['kotori']:
            print(f'     Kotori: rebirths {st.mean(r["rebirths"] for r in rs):.1f}, Ignites {st.mean(r["ignites"] for r in rs):.0f}, '
                  f'shred {st.mean(r["shredMean"] for r in rs):.1f} (max {st.mean(r["shredMax"] for r in rs):.1f}), Martyr {st.mean(r["martyr"] for r in rs):.1f}')


def main(argv):
    rows = load(argv[0])
    for host in argv[1:] or ['red', 'blue', 'green', 'dark', 'ow']:
        report(rows, host)


if __name__ == '__main__':
    main(sys.argv[1:])
