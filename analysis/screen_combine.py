"""Combine drop-in screens from several hosts: per unit, delta vs each host's base and the mean delta.
Usage: python3 -I analysis/screen_combine.py --heroes heroes.json host1.jsonl[,more.jsonl] host2.jsonl ... [--mirror]
Rows against each host's own original (the mirror) are left out unless --mirror."""
import json, sys, os, collections, math, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import paths as DTP
from mirror import drop_mirror

def load_heroes(f):
    # [{id, slug, q, cls}] (catalog dump) or local/heroes.json {"id": "slug"}
    d = json.load(open(f or DTP.HEROES))
    return {int(k): {'id': int(k), 'slug': v} for k, v in d.items()} if isinstance(d, dict) else {h['id']: h for h in d}
argv = sys.argv[1:]
hfile = None
keep_mirror = '--mirror' in argv
argv = [a for a in argv if a != '--mirror']
if '--heroes' in argv: i = argv.index('--heroes'); hfile = argv[i + 1]; del argv[i:i + 2]
H = load_heroes(hfile)
SLUG = {h['slug']: h for h in H.values()}
hosts = []
for spec in argv:
    rows = [json.loads(l) for f in spec.split(',') for l in open(f)]
    rows, _ = drop_mirror(rows, keep_mirror)  # the base copy vs its own original is 0 by construction
    by = collections.defaultdict(list)
    for r in rows: by[r['meta']['team']].append(r['meta']['sign'] * r['margin'])
    base = [v for t, v in by.items() if t.endswith('--base')][0]
    r0 = next(r for r in rows if r['meta']['team'].endswith('--base'))
    own = 'left' if r0['meta']['sign'] > 0 else 'right'
    members = {H[p[1]]['slug'] for p in r0.get('pu', []) if p[0] == own and p[1] in H}
    bm = sum(base) / len(base)
    d = {}
    for t, v in by.items():
        if t.endswith('--base'): continue
        ch = t.split('--', 1)[1]
        # slugs may contain '-' (azure-dragon): prefer a split where both halves are hero slugs
        cuts = [m.start() for m in re.finditer('-', ch) if ch[:m.start()] in SLUG and ch[m.start() + 1:] in SLUG]
        slot, cand = (ch[:cuts[0]], ch[cuts[0] + 1:]) if cuts else ch.split('-', 1)
        m = sum(v) / len(v); se = math.sqrt(sum((x - m) ** 2 for x in v) / (len(v) - 1) / len(v))
        d[cand] = (m - bm, se, slot)
    for u in members: d.setdefault(u, (0.0, 0.0, 'base'))
    hosts.append((spec.split('/')[-1].split(',')[0], bm, d))
units = sorted({u for _, _, d in hosts for u in d})
print('hosts:', ', '.join(f'{n} base {bm:+.2f}' for n, bm, _ in hosts))
res = []
for u in units:
    ds = [h[2].get(u) for h in hosts]
    got = [x for x in ds if x]
    mean = sum(x[0] for x in got) / len(got)
    res.append((mean, u, ds))
print(f"{'unit':18} {'q':>2} {'class':9} " + ' '.join(f"{'Δ host' + str(k + 1):>13}" for k in range(len(hosts))) + '   mean Δ')
for mean, u, ds in sorted(res, reverse=True):
    h = SLUG.get(u, {})
    cells = ' '.join(f"{x[0]:+6.2f}±{x[1]:.2f}({x[2][:3]})" if x else f"{'-':>13}" for x in ds)
    print(f"{u:18} {h.get('q', ''):>2} {h.get('cls', ''):9} {cells}   {mean:+.2f}")
