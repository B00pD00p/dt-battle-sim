"""Round v56 part B: leagues with the same relics on both sides (none / low / mid / high), same seeds.
Per matchup (both orders pooled): the first team's win rate at each level; per team: league win rate; how many
matchups change favourite; how many single battles flip vs the no-relic league (a same-seed chaos baseline).
Run from the repo root: python3 -I experiments/v56/sym_compare.py"""
import json, math, itertools
LEVELS = ['none', 'low', 'mid', 'high']
def load(l):
    out = {}
    for line in open(f'results/v56-sym-{l}.jsonl'):
        r = json.loads(line)
        out[(r['meta']['attacker'], r['meta']['defender'], r['seed'])] = r['margin'] > 0  # attacker won
    return out
R = {l: load(l) for l in LEVELS}
teams = sorted({k[0] for k in R['none']})
short = {t: t.replace('-global', '').replace('-kurumi', '').replace('-tohka', '').replace('-poseidon', '') for t in teams}
print('Matchups: first team\'s win rate (attack + defence pooled, 16 battles each), none / low / mid / high')
moved = {l: 0 for l in LEVELS[1:]}; changed = {l: 0 for l in LEVELS[1:]}
for a, b in itertools.combinations(teams, 2):
    row = []
    for l in LEVELS:
        w = [R[l][(a, b, s)] for (x, y, s) in R[l] if (x, y) == (a, b)] + [not R[l][(b, a, s)] for (x, y, s) in R[l] if (x, y) == (b, a)]
        row.append(sum(w) / len(w))
    for i, l in enumerate(LEVELS[1:], 1):
        if (row[i] - 0.5) * (row[0] - 0.5) < 0: changed[l] += 1
        moved[l] = max(moved[l], abs(row[i] - row[0]))
    print(f'  {short[a]:>6} vs {short[b]:<6} ' + '  '.join(f'{100*x:3.0f}%' for x in row))
print('\nLeague win rate per team (60 battles each), none / low / mid / high')
for t in teams:
    row = []
    for l in LEVELS:
        w = [v for (x, y, s), v in R[l].items() if x == t] + [not v for (x, y, s), v in R[l].items() if y == t]
        row.append(sum(w) / len(w))
    print(f'  {short[t]:>6} ' + '  '.join(f'{100*x:3.0f}%' for x in row))
print('\nvs the no-relic league:')
for l in LEVELS[1:]:
    flips = sum(R[l][k] != R['none'][k] for k in R['none'])
    print(f'  {l:5}: {flips} of {len(R["none"])} single battles flip; {changed[l]} of 15 matchups change favourite; biggest matchup move {100*moved[l]:.0f} pts')
