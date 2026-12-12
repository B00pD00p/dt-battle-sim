"""Round v37: Xuan Wu's survival per relic, from a `league.mjs compare` results file.

Usage: python3 -I experiments/v37/xw_survival.py RESULTS.jsonl
Per variant (all opponents, both sides): team margin and its paired difference to the base (Dwarven Codex) on the same
battles +- SE, Xuan Wu's time alive (fight length if she survives), share of battles she survives, damage she took
(HP lost), and the Blue team's total HP lost.
"""
import json, math, sys, collections
XW = 1607
rows = [json.loads(l) for l in open(sys.argv[1])]
by = collections.defaultdict(dict)
for r in rows:
    m = r['meta']
    side = 'left' if m['sign'] == 1 else 'right'
    xw = next(u for u in r['pu'] if u[0] == side and u[1] == XW)
    by[m['team']][(m['opp'], m['sign'], int(r['seed']))] = dict(
        margin=m['sign'] * r['margin'], alive=(xw[5] if xw[5] is not None else r['ms']) / 1000, survived=xw[5] is None,
        taken=xw[4] / 1e6, team_taken=sum(u[4] for u in r['pu'] if u[0] == side) / 1e6, ms=r['ms'] / 1000)
base = next(t for t in by if '--base-' in t)
def se(d):
    mu = sum(d) / len(d); return mu, math.sqrt(sum((x - mu) ** 2 for x in d) / (len(d) - 1) / len(d))
out = []
for t, v in by.items():
    k = sorted(v)
    n = len(k)
    d, s = se([v[x]['margin'] - by[base][x]['margin'] for x in k])
    da, sa = se([v[x]['alive'] - by[base][x]['alive'] for x in k])
    out.append((sum(v[x]['alive'] for x in k) / n, t, sum(v[x]['margin'] for x in k) / n, d, s, da, sa,
                sum(v[x]['survived'] for x in k) / n, sum(v[x]['taken'] for x in k) / n, sum(v[x]['ms'] for x in k) / n))
print(f'{len(rows)} battles; base = {base}\n')
# damage taken per second alive, paired ratio to the base on the same battles
print('damage Xuan Wu takes per second alive (HP lost / time alive), same battles as the base:')
for t, v in sorted(by.items()):
    k = sorted(set(v) & set(by[base]))
    if not k: continue
    rt = sum(v[x]['taken'] for x in k) / sum(v[x]['alive'] for x in k)
    rb = sum(by[base][x]['taken'] for x in k) / sum(by[base][x]['alive'] for x in k)
    dies = collections.Counter(x[0] for x in k if not v[x]['survived'])
    print(f'  {t:36s} {rt:5.2f}M/s ({(rt/rb-1)*100:+5.1f}% vs base)  battles {len(k)}  deaths by opponent {dict(dies)}')
print()
print(f'{"variant":36s} {"XW alive":>8s} {"vs base":>14s} {"survives":>8s} {"XW HP lost":>10s} {"fight":>6s} {"margin":>7s} {"vs base":>14s}')
for a, t, m, d, s, da, sa, sv, tk, ms in sorted(out, reverse=True):
    print(f'{t:36s} {a:7.1f}s {da:+6.1f}s+-{sa:4.1f} {sv*100:7.0f}% {tk:9.1f}M {ms:5.1f}s {m:+7.3f} {d:+6.3f}+-{s:.3f}')
