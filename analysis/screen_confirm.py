"""Multi-change screen, step 3: write the confirmation teams for a screen's leaders.

Usage: python3 -I analysis/screen_confirm.py RESULTS.jsonl DESIGN_DIR OUTDIR [--top 4] [--min-t 1.0] [--also GROUP=OPTION ...]

A screen estimates each change's average effect over random combinations of the other changes (step 2,
analysis/screen_fit.py). That estimate is only a lead: the best of many options is inflated by chance (winner's
curse), it is averaged over backgrounds that include bad options, and changes can help or hurt each other. So the
leaders are confirmed one at a time (CLAUDE.md, "Leads need fresh seeds"): this writes, from the screen's base team,

  OUTDIR/<prefix>c--base.json            the base, unchanged
  OUTDIR/<prefix>c--<group>-<option>.json  the base plus exactly one leading change (one file per leader)
  OUTDIR/<prefix>c--top.json             the base plus all the leaders together (leaders from different groups only)

Leaders: the --top options with the largest positive effect whose t (effect / SE) is at least --min-t. --also adds
chosen options as single-change files too (e.g. a lead from a sister screen, or an option the user asked about); they
stay out of the combined file. These are new
team files, so none of their battles were seen by the screen; run them with more seeds than the screen
(`node sim/league.mjs compare OUTDIR --field <the screen's field> --tier <tier> --seeds 8`) and report those numbers,
not the screen's. Every file is checked for the placement rules and the artifact grid.
"""
import argparse, copy, json, os, sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from screen_design import build, legal  # noqa: E402
from screen_fit import design_matrix, load, ols  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('results'); ap.add_argument('design'); ap.add_argument('out')
    ap.add_argument('--top', type=int, default=4); ap.add_argument('--min-t', type=float, default=1.0)
    ap.add_argument('--also', nargs='*', default=[])
    o = ap.parse_args()
    d, opts, rows = load(o.design, o.results)
    if not rows:
        sys.exit('no battles of this design in the results file')
    X, cols = design_matrix(opts, rows)
    b, se, _ = ols(X, np.array([r[3] for r in rows]))
    k = len(opts)
    ranked = sorted((j for j in range(k) if b[j] > 0 and se[j] and b[j] / se[j] >= o.min_t), key=lambda j: -b[j])[:o.top]
    if not ranked:
        sys.exit(f'no option has a positive effect with t >= {o.min_t}; nothing to confirm')
    spec = json.load(open(d['spec']))
    groups = spec['groups']
    base = json.load(open(d['base']))['side']
    pre = spec.get('prefix', 'scr') + 'c'
    basename = os.path.splitext(os.path.basename(d['base']))[0]
    os.makedirs(o.out, exist_ok=True)
    for f in os.listdir(o.out):
        if f.endswith('.json'):
            os.remove(os.path.join(o.out, f))

    def write(tid, side, note):
        with open(os.path.join(o.out, tid + '.json'), 'w') as f:
            json.dump({'id': tid, 'base': basename, 'name': tid, 'notes': note, 'side': side}, f, indent=1); f.write('\n')

    def level(label):
        g, name = label.split('=', 1)
        return g, next(i for i, x in enumerate(groups[g]) if x['name'] == name)

    write(f'{pre}--base', copy.deepcopy(base), 'Screen base, unchanged (confirmation control).')
    print(f'Leaders of {o.design} ({len(rows)} battles; screen estimates, inflated by selection):')
    combo, used = {}, set()
    for j in ranked:
        g, lv = level(cols[j])
        side, ok = build(base, groups, {g: lv})
        tag = f'{g}-{groups[g][lv]["name"]}'.replace('>', '-').replace(' ', '-')
        print(f'  {cols[j]:44s} {b[j]:+.3f} +-{se[j]:.3f}' + ('' if ok else '   (illegal alone: skipped)'))
        if ok:
            write(f'{pre}--{tag}', side, f'Screen base + {cols[j]} (screen estimate {b[j]:+.3f} +-{se[j]:.3f}).')
            if g not in used:
                combo[g] = lv; used.add(g)
    for label in o.also:
        if label in [cols[j] for j in ranked]:
            continue
        j = cols.index(label)
        g, lv = level(label)
        side, ok = build(base, groups, {g: lv})
        tag = f'{g}-{groups[g][lv]["name"]}'.replace('>', '-').replace(' ', '-')
        print(f'  {label:44s} {b[j]:+.3f} +-{se[j]:.3f}   (--also)' + ('' if ok else '   (illegal alone: skipped)'))
        if ok:
            write(f'{pre}--{tag}', side, f'Screen base + {label} (added with --also; screen estimate {b[j]:+.3f} +-{se[j]:.3f}).')
    if len(combo) > 1:
        side, ok = build(base, groups, combo)
        if ok:
            write(f'{pre}--top', side, 'Screen base + all leaders together: ' + ', '.join(f'{g}={groups[g][v]["name"]}' for g, v in combo.items()))
        else:
            print('  (the leaders together break a rule, so no combined file)')
    print(f'\nwrote {len(os.listdir(o.out))} files to {o.out}; run them on unseen battles with more seeds than the screen, e.g.\n'
          f'  node sim\\league.mjs compare {o.out.replace("/", chr(92))} --field <screen field> --tier {spec.get("tier", "30m")} --seeds 8 '
          f'--out results\\{"-".join(o.out.rstrip("/").split("/")[-2:])}.jsonl')


if __name__ == '__main__':
    main()
