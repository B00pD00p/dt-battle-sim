#!/usr/bin/env python3
"""Three-team search: players field three teams side by side and a unit can only be used once across them. Takes
battle results against one field (league.mjs compare and league outputs), each team's mean own HP margin, its units
and its budget (sim/budget.mjs), and ranks the sets of three teams that share no unit.

  python3 -I analysis/three_team.py --teams DIR... --results FILE.jsonl... [--top 15] [--min-reach 0.5]
         [--max-cost 45] [--min-n 24] [--score sum|min]

A team's score is its mean own HP margin over every battle it played (attack and defense) against the field; teams
from different compare runs are comparable when they faced the same field with the same seeds. Variants of one host
(files "<host>--<name>.json") count as different teams. Budgets come from `node sim/budget.mjs --json` (cost in SSR+
copies, reach = share of players owning every unit, from sim/unit-costs.json)."""
import json, sys, os, math, itertools, subprocess
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from results import read_rows
from collections import defaultdict

args = sys.argv[1:]
def multi(flag):
    out, on = [], False
    for a in args:
        if a.startswith('--'): on = (a == flag); continue
        if on: out.append(a)
    return out
def opt(flag, d):
    return args[args.index(flag) + 1] if flag in args else d
team_dirs, result_files = multi('--teams'), multi('--results')
top, min_reach, max_cost = int(opt('--top', 15)), float(opt('--min-reach', 0)), float(opt('--max-cost', 1e9))
min_n, score_kind = int(opt('--min-n', 24)), opt('--score', 'sum')

margins = defaultdict(list)
for f in result_files:
    for r in read_rows(f):
        m = r.get('meta', {})
        if 'team' in m: margins[m['team']].append(r['margin'] * m['sign'])           # compare row
        elif 'attacker' in m:                                                         # league row (left = attacker)
            margins[m['attacker']].append(r['margin']); margins[m['defender']].append(-r['margin'])

root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
bud = json.loads(subprocess.run(['node', os.path.join(root, 'sim', 'budget.mjs'), *team_dirs, '--json'],
                                capture_output=True, text=True, check=True).stdout)
teams = {}
ids = {b['id'] for b in bud}
for b in bud:
    if b['id'].endswith('--base') and b['id'][:-6] in ids: continue   # the host's base copy duplicates the field team
    if b['id'] not in margins or len(margins[b['id']]) < min_n: continue
    if b['reach'] < min_reach or b['cost'] > max_cost: continue
    v = margins[b['id']]; mu = sum(v) / len(v); se = math.sqrt(sum((x - mu) ** 2 for x in v) / (len(v) - 1) / len(v))
    teams[b['id']] = dict(score=mu, se=se, n=len(v), units=frozenset(u['slug'] for u in b['units']), cost=b['cost'], reach=b['reach'])

print(f'{len(teams)} teams with results (n >= {min_n}); best single teams:')
for k, t in sorted(teams.items(), key=lambda x: -x[1]['score'])[:12]:
    print(f"  {k:44} {t['score']:+.2f} ±{t['se']:.2f} (n={t['n']})  cost {t['cost']:5.2f}  reach {t['reach']:.0%}")
sets = []
for a, b, c in itertools.combinations(teams, 3):
    A, B, C = teams[a], teams[b], teams[c]
    if A['units'] & B['units'] or A['units'] & C['units'] or B['units'] & C['units']: continue
    hosts = {x.split('--')[0] for x in (a, b, c)}
    if len(hosts) < 3: continue                      # two variants of one host can't both be fielded as built
    s = [A['score'], B['score'], C['score']]
    sets.append(((sum(s) if score_kind == 'sum' else min(s)), a, b, c, A['cost'] + B['cost'] + C['cost'], A['reach'] * B['reach'] * C['reach'],
                 math.sqrt(A['se'] ** 2 + B['se'] ** 2 + C['se'] ** 2)))
sets.sort(key=lambda x: -x[0])
print(f'\n{len(sets)} unit-disjoint sets of three; top {top} by {score_kind} of margins:')
for sc, a, b, c, cost, reach, se in sets[:top]:
    print(f"  {sc:+.2f} ±{se:.2f}  cost {cost:5.2f}  reach {reach:4.0%}   {a} | {b} | {c}")
