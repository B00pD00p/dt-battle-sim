"""Paired differences to a base team, for `league.mjs compare` result files: the standard read-out for one-change
rounds (unit swaps, wyrmspells, positions, confirmations). Report format: docs/reporting.md.

Every team id is PREFIX--VARIANT; each variant is compared with PREFIX--base on the same opponent, side and seed, so
opponent and seed noise cancels. One column per result file (e.g. the global and TW fields).

    python3 -I analysis/paired.py global=results/v41-crassus-global.jsonl tw=results/v41-crassus-tw.jsonl
    python3 -I analysis/paired.py results/v40-swaps-now-global.jsonl --seeds 2-5 --fresh --units --md
    options: --seeds A-B (only these seeds)   --fresh (these seeds are new for every variant: label 'confirmed'
             instead of 'lead')   --sort LABEL (sort by that column)   --md (markdown)   --units (who lives / dies and
             who deals the damage, first column: % of battles alive at the end
             and average seconds alive)   --opps (per-opponent margin change, first column)
             --base ID (a base other than PREFIX--base)   --only A,B (variant names to show)

Per variant and column: the change in win rate in points with a likely range (+-2 SE of the paired difference) and a
label from the HP-margin difference (more sensitive than wins; -1..+1, own HP left minus the opponent's):
  confirmed / lead   |t| >= 2 on fresh seeds / on a screen's seeds (a lead needs fresh seeds: CLAUDE.md)
  unclear            1 <= |t| < 2
  no effect          |t| < 1
SE treats each opponent x side x seed battle as independent, which is close: the field changes battle to battle.
"""
import argparse, json, math, os, sys
from collections import defaultdict
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from results import read_rows

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
try:
    NAMES = json.load(open(os.path.join(HERE, 'local', 'heroes.json')))
except OSError:
    NAMES = {}


def unit_name(h):
    h = str(h)
    return 'wyrm' if h.startswith('85') else NAMES.get(h, h).split('-')[0]


def load(path, seeds):
    """team -> (opp, side, seed) -> (own margin, won, {unit: (damage, alive at the end, seconds alive)})"""
    out = defaultdict(dict)
    for r in read_rows([path]):
        if seeds and r['seed'] not in seeds:
            continue
        m = r['meta']
        side = 'ATT' if m['sign'] > 0 else 'DEF'
        mine = 'left' if m['sign'] > 0 else 'right'
        mar = r['margin'] * m['sign']
        ms = r.get('ms') or 1
        units = {unit_name(h): (dmg, fell is None, (ms if fell is None else min(fell, ms)) / 1000) for s, h, dmg, _heal, _t, fell in r.get('pu', []) if s == mine}
        out[m['team']][(m['opp'], side, r['seed'])] = (mar, mar > 0, units)
    return out


def sd_se(d):
    n = len(d)
    mean = sum(d) / n
    sd = math.sqrt(sum((x - mean) ** 2 for x in d) / (n - 1)) if n > 1 else 0
    return mean, sd / math.sqrt(n) if n else 0


def stats(base, var):
    keys = sorted(set(base) & set(var))
    if len(keys) < 2:
        return None
    d, se = sd_se([var[k][0] - base[k][0] for k in keys])
    w, wse = sd_se([100 * (var[k][1] - base[k][1]) for k in keys])
    t = d / se if se else (0 if d == 0 else 99)
    return dict(n=len(keys), d=d, se=se, t=t, win=w, wse=wse, keys=keys)


def label(s, fresh):
    a = abs(s['t'])
    if a >= 2:
        return ('confirmed' if fresh else 'lead') + (' (worse)' if s['d'] < 0 else '')
    return 'unclear' if a >= 1 else 'no effect'


def units_line(base, var, keys):
    """Who lives and dies, base -> variant: share of battles a unit is alive at the end and its average seconds alive,
    for units where either moved noticeably (10+ points, or 20% and 3+ s), plus units new to or gone from the variant
    with their damage share."""
    def agg(data):
        acc = defaultdict(lambda: [0.0, 0, 0.0, 0])
        for k in keys:
            for u, (dmg, alive, secs) in data[k][2].items():
                a = acc[u]; a[0] += dmg; a[1] += alive; a[2] += secs; a[3] += 1
        tot = sum(a[0] for a in acc.values()) or 1
        return {u: (a[0] / tot, a[1] / a[3], a[2] / a[3]) for u, a in acc.items()}
    b, v = agg(base), agg(var)
    parts = []
    for u in sorted(v, key=lambda u: -v[u][0]):
        if u == 'wyrm':
            continue
        if u not in b:
            parts.append(f'new {u}: {v[u][1]:.0%} alive at end, {v[u][2]:.0f} s, {v[u][0]:.0%} dmg')
            continue
        da, ds = v[u][1] - b[u][1], v[u][2] - b[u][2]
        if abs(da) >= 0.10 or (abs(ds) >= 3 and abs(ds) >= 0.2 * b[u][2]):
            parts.append(f'{u} {b[u][1]:.0%}->{v[u][1]:.0%} alive, {b[u][2]:.0f}->{v[u][2]:.0f} s')
    gone = [u for u in b if u not in v and u != 'wyrm']
    if gone:
        parts.append('out: ' + ', '.join(f'{u} ({b[u][0]:.0%} dmg, {b[u][1]:.0%} alive, {b[u][2]:.0f} s)' for u in gone))
    return '; '.join(parts)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('files', nargs='+')
    ap.add_argument('--seeds'); ap.add_argument('--sort'); ap.add_argument('--base'); ap.add_argument('--only')
    for f in ('--md', '--opps', '--units', '--fresh'):
        ap.add_argument(f, action='store_true')
    a = ap.parse_args()
    seeds = None
    if a.seeds:
        lo, hi = (a.seeds.split('-') + [a.seeds])[:2]
        seeds = set(range(int(lo), int(hi) + 1))
    cols = []
    for f in a.files:
        lab, path = f.split('=', 1) if '=' in f else (os.path.basename(f).replace('.jsonl', ''), f)
        cols.append((lab, load(path, seeds)))
    teams = sorted({t for _, data in cols for t in data})
    groups = defaultdict(list)
    for t in teams:
        groups[t.split('--')[0]].append(t)
    only = set(a.only.split(',')) if a.only else None
    for prefix, ts in groups.items():
        base_id = a.base or f'{prefix}--base'
        if not any(base_id in data for _, data in cols):
            print(f'{prefix}: no {base_id}, skipped')
            continue
        rows = []
        for t in ts:
            if t == base_id or (only and t.split('--', 1)[1] not in only):
                continue
            rows.append((t, [stats(data.get(base_id, {}), data[t]) if t in data else None for _, data in cols]))
        si = next((i for i, (l, _) in enumerate(cols) if l == a.sort), 0)
        rows.sort(key=lambda r: -(r[1][si]['d'] if r[1][si] else -9))
        basecells = []
        for _, data in cols:
            b = data.get(base_id)
            basecells.append(f'{100 * sum(v[1] for v in b.values()) / len(b):.0f}% wins (margin {sum(v[0] for v in b.values()) / len(b):+.2f}, {len(b)} battles)' if b else '-')
        fmt = lambda s: '-' if not s else f"{s['win']:+.0f} pts (±{2 * s['wse']:.0f}), {label(s, a.fresh)} [{s['d']:+.2f}]"
        print()
        if a.md:
            hdr = [f'vs {base_id}'] + [f'{l}: win-rate change, label [margin]' for l, _ in cols] + (['who lives / dies'] if a.units else [])
            print('| ' + ' | '.join(hdr) + ' |')
            print('|' + '---|' * len(hdr))
            print('| (base) | ' + ' | '.join(basecells) + (' |  |' if a.units else ' |'))
        else:
            print(f'{prefix} (base: ' + '; '.join(f'{l} {c}' for (l, _), c in zip(cols, basecells)) + ')')
        w = max([len(t) for t in ts]) - len(prefix)
        for t, cells in rows:
            u = ''
            if a.units and cells[0]:
                data = cols[0][1]
                u = units_line(data[base_id], data[t], cells[0]['keys'])
            if a.md:
                print(f"| {t.split('--', 1)[1]} | " + ' | '.join(fmt(c) for c in cells) + (f' | {u} |' if a.units else ' |'))
            else:
                print(f"  {t.split('--', 1)[1]:<{w}}  " + '   '.join(f'{fmt(c):<42}' for c in cells))
                if u:
                    print(f"  {'':<{w}}  {u}")
        if a.opps:
            lab, data = cols[0]
            b = data.get(base_id, {})
            opps = sorted({k[0] for k in b})
            print(f'  margin change per opponent ({lab}): ' + ' '.join(f'{o[:9]:>9}' for o in opps))
            for t, _ in rows:
                v = data.get(t, {})
                line = []
                for o in opps:
                    ks = [k for k in b if k[0] == o and k in v]
                    line.append(f'{sum(v[k][0] - b[k][0] for k in ks) / len(ks):+9.2f}' if ks else f'{"-":>9}')
                print(f"  {t.split('--', 1)[1][:30]:<30} " + ' '.join(line))


if __name__ == '__main__':
    main()
