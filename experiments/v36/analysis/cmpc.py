# cmpc.py OLD NEW : same-seed comparison of `league.mjs compare` files: per team overall and per opponent, old/new +- paired SE
import json, sys, math, collections
def load(f): return {(r['name'], int(r['seed'])): r for r in map(json.loads, open(f))}
o, n = load(sys.argv[1]), load(sys.argv[2]); keys = sorted(set(o) & set(n))
T = collections.defaultdict(list); P = collections.defaultdict(list)
for k in keys:
    m = n[k]['meta']; s = m['sign']; a, b = s*o[k]['margin'], s*n[k]['margin']
    T[m['team']].append((a, b)); P[(m['team'], m['opp'])].append((a, b))
def st(v):
    d = [y-x for x, y in v]; mu = sum(d)/len(d); se = math.sqrt(sum((x-mu)**2 for x in d)/(len(d)-1)/len(d)) if len(d) > 1 else 0
    return sum(x for x, _ in v)/len(v), sum(y for _, y in v)/len(v), mu, se
print(f'{len(keys)} battles, {sum(abs(o[k]["margin"]-n[k]["margin"])<1e-9 for k in keys)} identical')
for t, v in T.items():
    a, b, d, s = st(v); print(f'{t:28s} all       {a:+.3f} -> {b:+.3f}  ({d:+.3f} +- {s:.3f})')
    for (tt, op), w in sorted(P.items()):
        if tt != t: continue
        a, b, d, s = st(w); print(f'{"":28s} {op:14s} {a:+.2f} -> {b:+.2f}  ({d:+.2f} +- {s:.2f})')
