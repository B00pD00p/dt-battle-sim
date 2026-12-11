"""Who carries each team: per-unit damage and healing share from a league or compare results file.

Usage: python3 -I analysis/team_units.py RESULTS.jsonl [TEAM ...]

Averages the compact per-unit rows (`pu`) that league.mjs writes over every battle the team played (attack and
defence). For each unit: share of the team's damage, share of its healing, and share of battles it survived. The wyrm
(hero ids 85xx) is shown as "wyrm". With no TEAM names, every team in the file is listed.
Tier-list reports list these units for every team (CLAUDE.md, "Reports").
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


def sides(r):
    """(attacker, defender) of a row: league rows name them in meta; compare rows (league.mjs compare) carry
    meta.team / meta.opp and 'TEAM ATT opp' or 'TEAM DEF opp' as the name."""
    m = r['meta']
    if 'attacker' in m:
        return m['attacker'], m['defender']
    return (m['team'], m['opp']) if r['name'].split()[1] == 'ATT' else (m['opp'], m['team'])


def team_units(rows, team, names):
    acc = defaultdict(lambda: [0.0, 0.0, 0, 0])  # dmg, heal, survived, battles
    for r in rows:
        a, d = sides(r)
        if team not in (a, d):
            continue
        mine = 'left' if a == team else 'right'
        for side, hero, dmg, heal, _taken, fell in r.get('pu', []):
            if side != mine:
                continue
            h = str(hero)
            key = 'wyrm' if h.startswith('85') else names.get(h, h)
            s = acc[key]
            s[0] += dmg; s[1] += heal; s[2] += fell is None; s[3] += 1
    td = sum(s[0] for s in acc.values()) or 1
    th = sum(s[1] for s in acc.values()) or 1
    return sorted(((k, s[0] / td, s[1] / th, s[2] / s[3] if s[3] else 0) for k, s in acc.items()), key=lambda x: -x[1])


def main(argv):
    if not argv:
        print(__doc__)
        return 2
    rows = read_rows([argv[0]])
    teams = argv[1:] or sorted({r['meta'].get('team') or r['meta']['attacker'] for r in rows})
    names = hero_names()
    for t in teams:
        units = team_units(rows, t, names)
        print(t)
        print('  ' + ', '.join(f'{k} {d:.0%} dmg' + (f' / {h:.0%} heal' if h >= 0.05 else '') + f' ({s:.0%} alive)'
                               for k, d, h, s in units))
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
