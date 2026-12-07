"""Find the mirror matchup in compare results: the field team identical to a host's base copy.

The base copy playing its own original is the same battle as attacker and defender (identical sides, same seed), so
its raw margin is the same in both rows and its own margin averages to exactly 0. Averaging that opponent in favours
any variant that beats the original head-to-head. sim/league.mjs compare skips it since 2026-12-06 (unless --mirror);
older results files still contain it."""
import collections

def mirror_opps(rows):
    """Opponent ids against which some '--base' team's ATT and DEF raw margins match for every seed."""
    by = collections.defaultdict(dict)
    for r in rows:
        t = r['meta']['team']
        if t.endswith('--base'): by[(t, r['meta']['opp'], r['seed'])][r['meta']['sign']] = r['margin']
    ok = collections.defaultdict(lambda: True); seen = set()
    for (t, o, s), m in by.items():
        if 1 in m and -1 in m:
            seen.add(o); ok[o] = ok[o] and abs(m[1] - m[-1]) < 1e-9
    return {o for o in seen if ok[o]}

def drop_mirror(rows, keep=False):
    if keep: return rows, set()
    mir = mirror_opps(rows)
    return [r for r in rows if r['meta']['opp'] not in mir], mir
