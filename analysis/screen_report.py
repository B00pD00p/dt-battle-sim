"""Report a drop-in screen: per team file, mean own HP margin (with SE), delta vs the host base, and the swapped-in
unit's own damage / healing / survival. Usage: python3 -I analysis/screen_report.py <results.jsonl>... [--heroes heroes.json] [--mirror]
Rows against the host's own original (the mirror) are left out unless --mirror."""
import json, sys, os, collections, math, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from results import read_rows
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import paths as DTP
from mirror import drop_mirror

def load_heroes(f):
    # [{id, slug, q, cls}] (catalog dump) or local/heroes.json {"id": "slug"}
    d = json.load(open(f or DTP.HEROES))
    return {int(k): {'id': int(k), 'slug': v} for k, v in d.items()} if isinstance(d, dict) else {h['id']: h for h in d}
argv = sys.argv[1:]
if '--heroes' in argv: i = argv.index('--heroes'); hfile = argv[i + 1]; del argv[i:i + 2]
else: hfile = None
keep_mirror = '--mirror' in argv
args = [a for a in argv if a != '--mirror']
H = {k: h['slug'] for k, h in load_heroes(hfile).items()}
rows = read_rows(args)
rows, MIRROR = drop_mirror(rows, keep_mirror)  # the base copy vs its own original is 0 by construction
by = collections.defaultdict(list)
for r in rows: by[r['meta']['team']].append(r)
SLUGS = set(H.values())
def unit_of(team):  # 'red-screen--saad-hades' -> ('saad', 'hades'); slugs may contain '-' (azure-dragon)
    ch = team.split('--', 1)[1]
    if ch == 'base': return None, None
    return split_change(ch)
def split_change(ch):
    # first try a split where both halves are hero slugs, else fall back to the first '-'
    for i in [m.start() for m in re.finditer('-', ch)]:
        if ch[:i] in SLUGS and ch[i + 1:] in SLUGS: return ch[:i], ch[i + 1:]
    return tuple(ch.split('-', 1))
base = [t for t in by if t.endswith('--base')]
bm = sum(r['meta']['sign'] * r['margin'] for t in base for r in by[t]) / max(1, sum(len(by[t]) for t in base))
out = []
for t, rs in by.items():
    own = [r['meta']['sign'] * r['margin'] for r in rs]
    m = sum(own) / len(own); sd = math.sqrt(sum((x - m) ** 2 for x in own) / max(1, len(own) - 1))
    slot, cand = unit_of(t)
    d = h = alive = 0; k = 0
    for r in rs:
        side = 'left' if r['meta']['sign'] > 0 else 'right'
        if slot is None: continue  # base row: no swapped-in unit
        for s, hid, dmg, heal, taken, fell in r.get('pu', []):
            if s == side and H.get(hid) == cand:
                d += dmg; h += heal; alive += (fell if fell is not None else r['ms']); k += 1
    win = sum(1 for r in rs if (r['win'] if r['meta']['sign'] > 0 else not r['win'])) / len(rs)
    out.append((m, t, len(rs), sd / math.sqrt(len(rs)), win, slot or 'base', cand or '-', d / max(k, 1) / 1e6, h / max(k, 1) / 1e6, alive / max(k, 1) / 1000))
print(f'host base margin {bm:+.3f}' + (f"  (left out the mirror vs {', '.join(sorted(MIRROR))}; --mirror keeps it)" if MIRROR else ''))
print(f"{'slot':8} {'unit':18} {'n':>3} {'margin':>7} {'±se':>5} {'Δbase':>6} {'win':>4} {'dmg M':>6} {'heal M':>6} {'alive s':>7}")
for m, t, n, se, win, slot, cand, d, h, al in sorted(out, reverse=True):
    print(f"{slot:8} {cand:18} {n:3} {m:+7.2f} {se:5.2f} {m - bm:+6.2f} {win:4.0%} {d:6.0f} {h:6.0f} {al:7.1f}")
