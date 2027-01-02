"""Round v60 read-out: EX Noble Phantasms.
    python3 -I experiments/v60/analysis.py results/v60-owner.jsonl results/v60-transplant.jsonl

Paired differences (same opponent, side, seed, handicap): own NP vs the class's generic relic, and stats-only (rank 0) vs
generic; on non-owners, each NP vs the wearer's usual relic. Ranges are +-2 SE of the paired difference.
Yardstick: margin = opponent x side x host effects + b * handicap (ATK% and HP% points on the whole team), from every
generic-relic row with two or more handicaps; "worth" = the NP's margin gain / b.
"""
import json, math, sys
from collections import defaultdict

NAMES = {1701: 'athena', 2701: 'venus', 3701: 'hades', 4701: 'ares', 4702: 'thor', 5701: 'apollo', 6701: 'poseidon', 6702: 'loki'}
IDS = {v: k for k, v in NAMES.items()}
ORDER = ['ares', 'thor', 'hades', 'loki', 'poseidon', 'apollo', 'athena', 'venus']


def load(path):
    rows = {}
    for l in open(path):
        r = json.loads(l)
        rows[r['name'], r['seed']] = r
    return list(rows.values())


def own(r):
    return r['margin'] * r['meta']['sign']


def unit(r, hid):
    side = 'left' if r['meta']['sign'] > 0 else 'right'
    for s, h, dmg, heal, taken, fell in r['pu']:
        if s == side and h == hid:
            return dmg, heal, taken, (fell if fell is not None else r['ms']) / 1000, fell is None
    return None


def team(r):
    side = 'left' if r['meta']['sign'] > 0 else 'right'
    us = [u for u in r['pu'] if u[0] == side]
    return sum(u[2] for u in us), sum(u[3] for u in us)


def ms(d):
    n = len(d)
    m = sum(d) / n
    return m, math.sqrt(sum((x - m) ** 2 for x in d) / (n - 1) / n) if n > 1 else float('nan')


def pairs(rows, a, b, **flt):
    """rows of arm a matched with arm b on everything else"""
    idx = defaultdict(dict)
    for r in rows:
        m = r['meta']
        if all(m[k] == v for k, v in flt.items()):
            idx[m['unit'], m['kind'], m['h'], m['opp'], m['side'], r['seed']][m['arm']] = r
    return [(x[a], x[b]) for x in idx.values() if a in x and b in x]


def slope(rows):
    g = defaultdict(list)
    for r in rows:
        m = r['meta']
        if m['arm'] in ('gen', 'own'):
            g[m['unit'], m['kind'], m['arm'], m['opp'], m['side']].append((m['h'], own(r)))
    sxy = sxx = 0
    res = []
    for v in g.values():
        if len({h for h, _ in v}) < 2:
            continue
        mh, my = sum(h for h, _ in v) / len(v), sum(y for _, y in v) / len(v)
        sxy += sum((h - mh) * (y - my) for h, y in v)
        sxx += sum((h - mh) ** 2 for h, _ in v)
        res.append((v, mh, my))
    b = sxy / sxx
    rss = sum((y - my - b * (h - mh)) ** 2 for v, mh, my in res for h, y in v)
    df = sum(len(v) - 1 for v, _, _ in res) - 1
    return b, math.sqrt(rss / df / sxx)


def line(ps, hid, b):
    d, se = ms([own(x) - own(y) for x, y in ps])
    w, wse = ms([100 * ((own(x) > 0) - (own(y) > 0)) for x, y in ps])
    ux, uy = [unit(x, hid) for x, _ in ps], [unit(y, hid) for _, y in ps]
    f = lambda us, i: sum(u[i] for u in us) / len(us)
    dps = lambda us: sum(u[0] for u in us) / sum(u[3] for u in us)
    tx, ty = [team(x) for x, _ in ps], [team(y) for _, y in ps]
    return dict(n=len(ps), d=d, se=se, t=d / se if se else 0, w=w, w2=2 * wse, base=100 * sum(own(y) > 0 for _, y in ps) / len(ps),
                eq=d / b, eq2=2 * se / b, dmg=100 * (f(ux, 0) / max(1, f(uy, 0)) - 1), dps=100 * (dps(ux) / max(1e-9, dps(uy)) - 1),
                dM=(f(ux, 0) - f(uy, 0)) / 1e6, live=f(ux, 3) - f(uy, 3), alive=100 * (f(ux, 4) - f(uy, 4)),
                dM2=2 * ms([a[0] - c[0] for a, c in zip(ux, uy)])[1] / 1e6, live2=2 * ms([a[3] - c[3] for a, c in zip(ux, uy)])[1], heal2=2 * ms([a[1] - c[1] for a, c in zip(ux, uy)])[1] / 1e6,
                heal=(f(ux, 1) - f(uy, 1)) / 1e6, tdmg=100 * (sum(t[0] for t in tx) / sum(t[0] for t in ty) - 1))


HEAD = '| {} | battles | base win | win pts (±) | margin (±, t) | worth, team ATK+HP% (±) | unit damage | unit dmg/s alive | unit lives | unit healing | team damage |'


def show(title, rows):
    print(f'\n### {title}\n\n' + HEAD.format('NP') + '\n|' + '---|' * 11)
    for name, r in rows:
        print(f"| {name} | {r['n']} | {r['base']:.0f}% | {r['w']:+.0f} (±{r['w2']:.0f}) | {r['d']:+.2f} (±{2 * r['se']:.2f}, t {r['t']:.1f}) | {r['eq']:+.0f} (±{r['eq2']:.0f}) | "
              f"{r['dmg']:+.0f}% ({r['dM']:+.0f}M ±{r['dM2']:.0f}) | {r['dps']:+.0f}% | {r['live']:+.1f} s ±{r['live2']:.1f}, {r['alive']:+.0f} pts alive | {r['heal']:+.0f}M ±{r['heal2']:.0f} | {r['tdmg']:+.0f}% |")


if __name__ == "__main__":
    O = load(sys.argv[1])
    b, bse = slope(O)
    print(f'yardstick: {b * 10:.3f} margin per +10% team ATK and HP (±{2 * bse * 10:.3f})')
    for kind in (None, 'shell', 'natural'):
        flt = {'kind': kind} if kind else {}
        rs = [(u, line(p, IDS[u], b)) for u in ORDER if (p := pairs(O, 'own', 'gen', unit=u, **flt))]
        show(f"Owner with its NP vs the generic relic ({kind or 'both teams'})", sorted(rs, key=lambda x: -x[1]['d']))
    rs = [(u, line(p, IDS[u], b)) for u in ORDER if (p := pairs(O, 'stats', 'gen', unit=u))]
    if rs:
        show('Stats only (rank 0) vs the generic relic', rs)
    if len(sys.argv) > 2:
        T = load(sys.argv[2])
        W = {'artemis': None, 'gaia': None, 'urd': None, 'hypnos': None}
        names = json.load(open('local/heroes.json'))
        for k, v in names.items():
            s = v if isinstance(v, str) else v.get('slug')
            if s in W:
                W[s] = int(k)
        allr = []
        for np in ORDER:
            ps = {w: pairs(T, np, 'base', unit=w) for w in W}
            d = [own(x) - own(y) for p in ps.values() for x, y in p]
            if not d:
                continue
            m, se = ms(d)
            w, wse = ms([100 * ((own(x) > 0) - (own(y) > 0)) for p in ps.values() for x, y in p])
            allr.append((m, np, se, w, wse, len(d), {k: ms([own(x) - own(y) for x, y in p]) for k, p in ps.items() if len(p) > 1}))
        print('\n### On units that do not own it (vs their usual relic)\n\n| NP | battles | win pts (±) | margin (±) | worth (±) | ' + ' | '.join(W) + ' |\n|' + '---|' * (5 + len(W)))
        for m, np, se, w, wse, n, per in sorted(allr, reverse=True):
            print(f"| {np} | {n} | {w:+.0f} (±{2 * wse:.0f}) | {m:+.2f} (±{2 * se:.2f}) | {m / b:+.0f} (±{2 * se / b:.0f}) | " + ' | '.join(f"{per[k][0]:+.2f} (±{2 * per[k][1]:.2f})" if k in per else '-' for k in W) + ' |')
        for w in W:
            show(f'On {w}', [(np, line(p, W[w], b)) for np in ORDER if (p := pairs(T, np, 'base', unit=w))])
