"""Per-unit comparison of two versions of a team against the same opponents.

Usage: python3 -I analysis/unit_diff.py RESULTS.jsonl TEAM_A TEAM_B [--exclude NAME ...]

Reads the compact per-unit rows (`pu`: side, hero id, damage, healing, taken, fellAt) that league.mjs writes and,
for each version of the team, averages over the opponents both versions faced (the two versions' own matchup and
any --exclude names are left out):
  - own units: damage dealt, healing done, damage taken, share of battles survived, mean fall time;
  - enemy units: the same, so a change that kills a key enemy sooner or soaks its damage shows up there;
  - battle length and margin, split into attack and defence.
"""
import json
import os
import sys
from collections import defaultdict

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from results import read_rows  # noqa: E402

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def hero_names():
    try:
        with open(os.path.join(HERE, 'local', 'heroes.json')) as f:
            return json.load(f)
    except OSError:
        return {}


def collect(rows, team, opponents):
    own = defaultdict(lambda: defaultdict(list))
    foe = defaultdict(lambda: defaultdict(list))
    games = {'att': [], 'def': []}
    for r in rows:
        a, d = r['meta']['attacker'], r['meta']['defender']
        if team not in (a, d):
            continue
        other = d if a == team else a
        if other not in opponents:
            continue
        mine = 'left' if a == team else 'right'
        margin = r['margin'] if mine == 'left' else -r['margin']
        games['att' if mine == 'left' else 'def'].append((margin, r['ms']))
        for side, hero, dmg, heal, taken, fell in r.get('pu', []):
            tgt = own if side == mine else foe
            key = str(hero) if side == mine else (other, str(hero))
            s = tgt[key]
            s['dmg'].append(dmg); s['heal'].append(heal); s['taken'].append(taken)
            s['alive'].append(fell is None); s['fell'].append(fell if fell is not None else r['ms'])
    return own, foe, games


def mean(xs):
    return sum(xs) / len(xs) if xs else 0.0


def main(argv):
    if len(argv) < 3:
        print(__doc__)
        return 2
    path, ta, tb, *rest = argv
    excl = set(rest[rest.index('--exclude') + 1:]) if '--exclude' in rest else set()
    rows = read_rows([path])
    names = hero_names()
    nm = lambda h: names.get(str(h), str(h))
    def opps(t):
        return {r['meta']['defender'] if r['meta']['attacker'] == t else r['meta']['attacker']
                for r in rows if t in (r['meta']['attacker'], r['meta']['defender'])}
    common = (opps(ta) & opps(tb)) - {ta, tb} - excl
    A = collect(rows, ta, common)
    B = collect(rows, tb, common)
    print(f'{len(common)} shared opponents\n')
    for label, (own, foe, games) in ((ta, A), (tb, B)):
        att = [m for m, _ in games['att']]; dfn = [m for m, _ in games['def']]
        allg = games['att'] + games['def']
        print(f'== {label}: margin attack {mean(att):+.2f}, defence {mean(dfn):+.2f}; '
              f'battle {mean([ms for _, ms in allg]) / 1000:.1f} s; n={len(allg)}')
        print(f'{"unit":<18}{"dmg (M)":>10}{"heal (M)":>10}{"taken (M)":>11}{"survive":>9}{"falls at s":>11}')
        for h, s in own.items():
            print(f'{nm(h):<18}{mean(s["dmg"]) / 1e6:>10.1f}{mean(s["heal"]) / 1e6:>10.1f}{mean(s["taken"]) / 1e6:>11.1f}'
                  f'{mean(s["alive"]):>9.0%}{mean(s["fell"]) / 1000:>11.1f}')
        tot = defaultdict(lambda: defaultdict(float))
        for (o, h), s in foe.items():
            for k in ('dmg', 'heal', 'taken'):
                tot[nm(h)][k] += sum(s[k])
            tot[nm(h)]['n'] += len(s['dmg'])
            tot[nm(h)]['alive'] += sum(s['alive'])
        print('enemies (totals over all battles that include the unit, per battle):')
        for h, t in sorted(tot.items(), key=lambda kv: -kv[1]['dmg'] / kv[1]['n']):
            print(f'  {h:<16}{t["dmg"] / t["n"] / 1e6:>10.1f}{t["heal"] / t["n"] / 1e6:>10.1f}{t["taken"] / t["n"] / 1e6:>11.1f}'
                  f'{t["alive"] / t["n"]:>9.0%}   (in {int(t["n"])} battles)')
        print()
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
