"""Blanket relic test report: per relic, mean Δ margin vs each team's default (team-matched), plus per-team cells.
Usage: python3 -I analysis/relic_report.py results/v10-relics-30m.jsonl"""
import json, sys, collections, math
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from results import read_rows
by = collections.defaultdict(lambda: collections.defaultdict(list))
for r in read_rows(sys.argv[1]):
    team, relic = r['meta']['team'].split('--relic-')
    by[relic][team].append(r['meta']['sign'] * r['margin'])
teams = sorted(by['default'])
base = {t: sum(v) / len(v) for t, v in by['default'].items()}
rows = []
for relic, d in by.items():
    deltas = [sum(v) / len(v) - base[t] for t, v in d.items()]
    # SE from per-battle values paired against the team default mean
    allv = [x - base[t] for t, v in d.items() for x in v]
    m = sum(allv) / len(allv); se = math.sqrt(sum((x - m) ** 2 for x in allv) / (len(allv) - 1) / len(allv))
    rows.append((m, relic, se, len(allv), {t: sum(v) / len(v) - base[t] for t, v in d.items()}))
print('team defaults:', ' '.join(f'{t[:10]} {base[t]:+.2f}' for t in teams))
print(f"{'relic':26} {'n':>3} {'meanΔ':>6} {'±se':>5}  " + ' '.join(f'{t[:8]:>8}' for t in teams))
for m, relic, se, n, cells in sorted(rows, reverse=True):
    print(f'{relic:26} {n:3} {m:+6.2f} {se:5.2f}  ' + ' '.join(f'{cells.get(t, float("nan")):+8.2f}' for t in teams))
