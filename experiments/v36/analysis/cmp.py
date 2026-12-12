# cmp.py OLD.jsonl NEW.jsonl : same-seed league comparison. Per team: mean own margin (attacker margin, defender -margin)
# old / new, paired difference +- SE; per ordered matchup: mean margin old / new, wins, identical battles.
import json, sys, math, collections
def load(f): return {(r['name'], int(r['seed'])): r for r in map(json.loads, open(f))}
o, n = load(sys.argv[1]), load(sys.argv[2])
keys = sorted(set(o) & set(n))
team = collections.defaultdict(list)   # team -> list of (old own margin, new own margin)
pair = collections.defaultdict(list)
ident = 0
for k in keys:
    a, b = o[k], n[k]
    att, de = b['meta']['attacker'], b['meta']['defender']
    team[att].append((a['margin'], b['margin'])); team[de].append((-a['margin'], -b['margin']))
    pair[(att, de)].append((a['margin'], b['margin'], a['win'], b['win']))
    ident += abs(a['margin'] - b['margin']) < 1e-9 and a['ms'] == b['ms']
print(f'{len(keys)} battles on the same seeds, {ident} identical')
def se(d): m = sum(d)/len(d); return m, math.sqrt(sum((x-m)**2 for x in d)/(len(d)-1)/len(d))
print('\nteam                     old     new     diff +- SE')
for t, v in sorted(team.items(), key=lambda kv: -sum(x[1] for x in kv[1])):
    mo = sum(x[0] for x in v)/len(v); mn = sum(x[1] for x in v)/len(v); d, s = se([x[1]-x[0] for x in v])
    print(f'{t:24s} {mo:+.3f}  {mn:+.3f}  {d:+.3f} +- {s:.3f}')
print('\nmatchup (attacker -> defender)                 old    new    diff+-SE   wins old->new  identical')
for (a, d), v in sorted(pair.items(), key=lambda kv: sum(x[1]-x[0] for x in kv[1])/len(kv[1])):
    mo = sum(x[0] for x in v)/len(v); mn = sum(x[1] for x in v)/len(v); dd, s = se([x[1]-x[0] for x in v])
    idn = sum(abs(x[0]-x[1]) < 1e-9 for x in v)
    print(f'{a:20s} -> {d:20s} {mo:+.2f}  {mn:+.2f}  {dd:+.2f}+-{s:.2f}   {sum(x[2] for x in v):2d} -> {sum(x[3] for x in v):2d}       {idn}/{len(v)}')
