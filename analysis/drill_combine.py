#!/usr/bin/env python3
"""Combine a drill family (offense + defense specs of one team) into one line per variant: offense team-damage delta
(%) and defense unit-seconds delta averaged over the attackers, each with SE (paired by seed vs base), plus own /
enemy deaths. Marks: ++ better on one side and not worse on the other (beyond 2 SE); -- worse on one, not better on
the other; +- trade-off. Usage: python3 -I analysis/drill_combine.py results/v19d-subclass-red-poseidon [--all]"""
import json, sys, math, glob, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from results import read_rows
from collections import defaultdict
stem = sys.argv[1]
def stats(xs):
    n = len(xs); m = sum(xs) / n
    return m, (math.sqrt(sum((x - m) ** 2 for x in xs) / (n - 1) / n) if n > 1 else float('nan'))
def load(path):
    rows = read_rows(path)
    mode = 'defense' if rows[0]['windows'][-1] > 30 else 'offense'
    d = defaultdict(dict)
    for r in rows:
        L = [u for u in r['units'] if u['side'] == 'L' and u['slot'] != 9]
        if mode == 'offense': v = sum(u['dmg'][-1] for u in L)
        else:
            T = r['windows'][-1] * 1000
            v = sum(min(u['fellAt'], T) if u['fellAt'] is not None else T for u in L) / 1000
        d[r['name']][r['seed']] = v
    return mode, d
off = {}; deff = defaultdict(list)
for p in sorted(glob.glob(stem + '-*.jsonl')):
    mode, d = load(p); b = d['base']
    for n, x in d.items():
        k = sorted(set(x) & set(b)); diffs = [x[s] - b[s] for s in k]
        if mode == 'offense':
            bm = sum(b[s] for s in k) / len(k); m, se = stats(diffs); off[n] = (100 * m / bm, 100 * se / bm)
        else: deff[n].append(diffs)
out = []
for n in sorted(set(off) | set(deff)):
    if n == 'base': continue
    o = off.get(n)
    if n in deff:
        parts = [stats(x) for x in deff[n]]
        dm = sum(p[0] for p in parts) / len(parts); dse = math.sqrt(sum(p[1] ** 2 for p in parts)) / len(parts)
    else: dm = dse = None
    # significant = beyond 2 SE AND big enough to matter (3% team damage, 5 unit-seconds): a tank's subclass moves
    # damage by +0.3% with SE 0.1 (paired exactness), which is real but irrelevant
    so = 0 if not o else (1 if o[0] > max(2 * o[1], 3) else -1 if o[0] < -max(2 * o[1], 3) else 0)
    sd = 0 if dm is None else (1 if dm > max(2 * dse, 5) else -1 if dm < -max(2 * dse, 5) else 0)
    mark = '++' if (so > 0 and sd >= 0) or (sd > 0 and so >= 0) else '--' if (so < 0 and sd <= 0) or (sd < 0 and so <= 0) else '+-' if so * sd < 0 else '  '
    out.append((mark, n, o, dm, dse))
order = {'++': 0, '+-': 1, '  ': 2, '--': 3}
for mark, n, o, dm, dse in sorted(out, key=lambda x: (order[x[0]], -(x[2][0] if x[2] else 0))):
    if mark == '  ' and '--all' not in sys.argv: continue
    so = f"off {o[0]:+6.1f}% ±{o[1]:4.1f}" if o else ' ' * 18
    sd = f"def {dm:+6.1f} ±{dse:4.1f} unit-s" if dm is not None else ''
    print(f"{mark} {n:34} {so}   {sd}")
