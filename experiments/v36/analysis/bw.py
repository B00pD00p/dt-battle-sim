# bw.py LEAGUE.jsonl : per team, own margin against each opponent (both sides pooled), best and worst
import json, sys, collections
M = collections.defaultdict(list)
for r in map(json.loads, open(sys.argv[1])):
    a, d = r['meta']['attacker'], r['meta']['defender']
    M[(a, d)].append(r['margin']); M[(d, a)].append(-r['margin'])
teams = sorted({k[0] for k in M})
for t in teams:
    v = {o: sum(M[(t, o)])/len(M[(t, o)]) for o in teams if (t, o) in M}
    s = sorted(v.items(), key=lambda kv: -kv[1])
    print(f'{t:16s} ' + '  '.join(f'{o} {m:+.2f}' for o, m in s))
