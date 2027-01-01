"""Kotori's knockback per team variant, from sim/rondo_probe.mjs rows (round v59).
Usage: python3 -I analysis/rondo_report.py LABEL=FILE.jsonl [LABEL=FILE...] [--base ID] [--teams substr,substr] [--seeds 2-5] [--opp]
Per battle: casts = Rondos started; slam% = share that reached the final slam; shove = enemy heroes shoved per cast;
KB = enemy heroes knocked back by slams per battle (the interrupting part); cut = skills / Overdrives those slams cut off;
d* = paired difference from the base on the same opponent, seed and side, +-2 SE."""
import json, sys, math
from collections import defaultdict
args = sys.argv[1:]
def opt(k, d=None):
    if k in args:
        i = args.index(k); v = args[i + 1]; del args[i:i + 2]; return v
    return d
base, teams, seeds = opt('--base'), opt('--teams'), opt('--seeds')
opp = '--opp' in args
args = [a for a in args if a != '--opp']
lo, hi = map(int, seeds.split('-')) if seeds else (0, 10**9)
def m(a): return sum(a) / len(a) if a else float('nan')
def se(a): return math.sqrt(sum((x - m(a)) ** 2 for x in a) / (len(a) - 1) / len(a)) if len(a) > 1 else float('nan')
def met(r):
    R = r['rondos']; end = r['kFellAt'] or r['ms']
    return dict(casts=len(R), slams=sum(x['slamAny'] for x in R), shove=sum(x['pushed'] for x in R), kb=sum(x['stag'] for x in R),
                cut=sum(1 for x in R for i in x['int'] if i[1] in (2, 3)), od=sum(1 for x in R for i in x['int'] if i[1] == 3),
                margin=r['margin'], win=100 * r['win'], sec=end / 1000, first=R[0]['t'] / 1000 if R else None,
                reb=len(r['rebirthAt']), dmg=r['kDmg'] / 1e6)
for a in args:
    label, f = a.split('=', 1)
    rows = {}
    for l in open(f):
        r = json.loads(l)
        if lo <= r['seed'] <= hi and (not teams or any(t in r['team'] for t in teams.split(','))): rows[(r['team'], r['opp'], r['seed'], r['own'])] = r
    by = defaultdict(dict)
    for (t, *k), r in rows.items(): by[t][tuple(k)] = met(r)
    print(f'## {label}: {len(rows)} battles')
    print('| team | n | win% | casts | slam% | shoved/cast | KB/cast | KB/battle | cut/battle (ODs) | alive s | reb | dKB/battle | dcut | dmargin | dwin pts |')
    print('|' + '---|' * 15)
    for t in sorted(by, key=lambda t: (t.split('--')[0], not t.endswith('--base'), t)):
        v = list(by[t].values()); s = {k: m([x[k] for x in v if x[k] is not None]) for k in v[0]}
        b = by.get(base or (t.split('--')[0] + '--base')) or by.get('f59--base')
        d = ''
        if b and b is not by[t]:
            ks = [k for k in by[t] if k in b]
            def df(q, p):
                x = [by[t][k][q] - b[k][q] for k in ks]; return f'{m(x):+.{p}f} ±{2 * se(x):.{p}f}'
            d = f"{df('kb', 2)} | {df('cut', 2)} | {df('margin', 2)} | {df('win', 0)}"
        c = s['casts'] or float('nan')
        print(f"| {t} | {len(v)} | {s['win']:.0f} | {s['casts']:.2f} | {100 * s['slams'] / c:.0f} | {s['shove'] / c:.2f} | {s['kb'] / c:.2f} | {s['kb']:.2f} | {s['cut']:.2f} ({s['od']:.2f}) | {s['sec']:.1f} | {s['reb']:.2f} | {d or '| | |'} |")
    if opp:
        for t in by:
            g = defaultdict(list)
            for k, x in by[t].items(): g[k[0]].append(x)
            print(t, {o: (round(m([x['kb'] for x in v]), 2), round(m([x['win'] for x in v]))) for o, v in g.items()})
