"""Round v60: what each EX NP's effects do on a unit that doesn't own it (same stats, effects on vs off).
    python3 -I experiments/v60/effects.py results/v60-effects-*.jsonl
'fired' = share of battles that differ at all from the effects-off twin (same seed): below 100% means the effects often do nothing."""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from analysis import load, own, unit, team, ms, ORDER
W = dict(artemis=5702, gaia=1703, urd=3703, hypnos=2703)
T = {}
for f in sys.argv[1:]:
    for r in load(f):
        m = r['meta']; T[m['unit'], m['arm'], m['opp'], m['side'], r['seed']] = r
def prs(np, w=None): return [(r, T[(k[0], 'ctl') + k[2:]], W[k[0]]) for k, r in T.items() if k[1] == np and (w is None or k[0] == w) and (k[0], 'ctl') + k[2:] in T]
def cell(ps):
    same = sum(a['ms'] == b['ms'] and abs(a['margin'] - b['margin']) < .02 and abs(a['leftDmg'] / b['leftDmg'] - 1) < .02 for a, b, _ in ps)
    d, se = ms([own(a) - own(b) for a, b, _ in ps]); w, ws = ms([100 * ((own(a) > 0) - (own(b) > 0)) for a, b, _ in ps])
    U = [(unit(a, h), unit(b, h), team(a), team(b)) for a, b, h in ps]
    s = lambda f: sum(f(u) for u in U)
    dm, ds = ms([(u[0][0] - u[1][0]) / 1e6 for u in U]); li, ls = ms([u[0][3] - u[1][3] for u in U]); he, hs = ms([(u[2][1] - u[3][1]) / 1e6 for u in U])
    return (d, f"{len(ps)} | {100 - 100 * same / len(ps):.0f}% | {100 * sum(own(b) > 0 for _, b, _ in ps) / len(ps):.0f}% | {w:+.0f} (±{2 * ws:.0f}) | {d:+.2f} (±{2 * se:.2f}) | {100 * (s(lambda u: u[0][0]) / s(lambda u: u[1][0]) - 1):+.0f}% ({dm:+.0f}M ±{2 * ds:.0f}) | {li:+.1f} s ±{2 * ls:.1f} | {100 * (s(lambda u: u[2][0]) / s(lambda u: u[3][0]) - 1):+.0f}% | {he:+.0f}M ±{2 * hs:.0f}")
H = '| NP | battles | fired | base win | win pts | margin | wearer damage | wearer lives | team damage | team healing |\n|' + '---|' * 10
for w in [None] + list(W):
    rows = sorted(((cell(p), np) for np in ORDER if len(p := prs(np, w)) > 1), reverse=True)
    if rows: print(f'\n### {w or "all four wearers"}\n\n{H}'); [print(f'| {n} | {c[1]} |') for c, n in rows]
