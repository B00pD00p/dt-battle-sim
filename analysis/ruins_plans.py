"""Wyrmbone Ruins: which account plan clears which floors (from sim/ruins.mjs result rows, one team per file).

Usage: python3 -I analysis/ruins_plans.py results/ruins/sweep30-*.jsonl [--plans A=blue-artemis,dark,ow-gullveig ...]

Each team file ran every battle of every floor (sim/ruins.mjs with one team). A plan is three teams with no hero in two
of them; on a three-battle floor each team takes one battle, so for each floor this picks the assignment of the plan's
teams to the battles that maximizes the chance of winning all three in one go (product of the win rates), and reports
whether every battle was won at least once under that assignment (a battle can be retried in game), with the expected
number of attempts (1 / chance of winning all three in one go). The frontier is the first floor in the run that the plan
can't clear, i.e. no assignment wins every battle at least once. With 2 seeds this is strict: floor 1800 looked
uncleared for the user's Dark at 2 seeds but was won 9 times in 16 (round v43), so judge frontiers on 8+ seeds.
"""
import gzip, itertools, json, re, sys

DEFAULT_PLANS = {
    'A (today): Blue Artemis + Dark + OW': ['blue-artemis', 'dark', 'ow-gullveig'],
    'B: Green Poseidon + Blue Artemis + OW': ['green-poseidon', 'blue-artemis', 'ow-gullveig'],
    'C1: Green Artemis + Blue Poseidon + OW': ['green-artemis', 'blue-poseidon', 'ow-gullveig'],
    'C2: Green Artemis + Blue Atanith + OW': ['green-artemis', 'blue-atanith', 'ow-gullveig'],
    'C3: Green Artemis + Blue Crassus + OW': ['green-artemis', 'blue-crassus', 'ow-gullveig'],
}


def rows(files):
    latest = {}
    for f in files:
        op = gzip.open if f.endswith('.gz') else open
        for line in op(f, 'rt'):
            if line.strip():
                r = json.loads(line)
                latest[(r['name'], r['seed'])] = r
    return latest.values()


def main(argv):
    files = [a for a in argv if not a.startswith('--') and '=' not in a]
    plans = dict(DEFAULT_PLANS)
    custom = [a for a in argv if '=' in a and not a.startswith('--')]
    if custom:
        plans = {k: v.split(',') for k, v in (a.split('=', 1) for a in custom)}
    stats = {}  # (floor, battle, team) -> [wins, n]
    for r in rows(files):
        m = re.match(r'f(\d+)\|b(\d+)\|([^|]+)\|', r['name'])
        floor, battle, team = int(m[1]), int(m[2]), m[3]
        s = stats.setdefault((floor, battle, team), [0, 0])
        s[0] += 1 if r['win'] else 0
        s[1] += 1
    floors = sorted({k[0] for k in stats})
    teams = sorted({k[2] for k in stats})
    print('Win rate per team, floor and battle (wins / fights):\n')
    print('| Floor | ' + ' | '.join(teams) + ' |')
    print('|---|' + '---|' * len(teams))
    for f in floors:
        nb = max(k[1] for k in stats if k[0] == f)
        cells = []
        for t in teams:
            cells.append(' '.join(f"{stats[(f, b, t)][0]}/{stats[(f, b, t)][1]}" if (f, b, t) in stats else '-' for b in range(1, nb + 1)))
        print(f'| {f} | ' + ' | '.join(cells) + ' |')
    print('\nPlans (best assignment of the plan\'s teams to battles 1-3 per floor):\n')
    for name, pt in plans.items():
        missing = [t for t in pt if t not in teams]
        if missing:
            print(f'**{name}**: not run ({", ".join(missing)} missing from these files)\n')
            continue
        frontier, out = None, []
        for f in floors:
            nb = max(k[1] for k in stats if k[0] == f)
            best = None
            for perm in itertools.permutations(pt, nb):
                if any((f, b + 1, t) not in stats for b, t in enumerate(perm)):
                    continue
                ps = [stats[(f, b + 1, t)][0] / stats[(f, b + 1, t)][1] for b, t in enumerate(perm)]
                once = all(stats[(f, b + 1, t)][0] > 0 for b, t in enumerate(perm))
                p = 1.0
                for x in ps:
                    p *= x
                key = (once, p)
                if best is None or key > best[0]:
                    best = (key, perm)
            if best is None:
                out.append(f'{f}: not run')
                continue
            (once, p), perm = best
            if not once and frontier is None:
                frontier = f
            tries = f'about {1 / p:.0f} tries' if p > 0 else 'no full clear seen'
            out.append(f"{f}: {'clear' if once else 'stuck'} ({p:.0%} per attempt, {tries}; " + ', '.join(f'b{b + 1} {t}' for b, t in enumerate(perm)) + ')')
        print(f'**{name}**: first floor it can\'t clear in this run: {frontier or "none (all cleared)"}')
        for line in out:
            print('  ' + line)
        print()


if __name__ == '__main__':
    main(sys.argv[1:])
