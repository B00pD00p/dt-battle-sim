"""Multi-change screen, step 2: estimate every change's effect from battles of random combinations
(testing plan item 2; step 1 is analysis/screen_design.py).

Usage: python3 -I analysis/screen_fit.py RESULTS.jsonl DESIGN_DIR [--pairs K] [--synthetic] [--md]

Regression of each battle's own HP margin on: one indicator per option (level vs the group's base), plus fixed effects
for opponent x side and for seed. Each option's coefficient is its average effect over all the backgrounds it was
combined with; standard errors are heteroskedasticity-robust (HC1). With --pairs K, the K options with the largest
|t| also get pairwise interaction terms , so changes that help or hurt each other show up.
--synthetic: ignore RESULTS, simulate battles from known effects on the same design and check they come back
(a self-check of the method: prints true vs estimated).
--md: one markdown table per group (usually one unit's slot) for round reports (docs/reporting.md): each option's
change in win rate in points (a second fit, on wins) with a likely range (+-2 SE), its margin effect and a label
(lead: |t| >= 2 on the margin; unclear: 1-2; no effect: < 1). Effects are vs the group's base level (the team file's
build). Screen effects are leads until rechecked on fresh seeds.
"""
import argparse, json, math, os, random, sys
from collections import defaultdict

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from results import read_rows  # noqa: E402


def load(design_dir, results=None):
    d = json.load(open(os.path.join(design_dir, 'design.json.txt')))
    opts = [(g, o) for g, l in d['groups'].items() for o in l]
    rows = []
    for r in read_rows(results):
        m = r['meta']
        if m.get('team') not in d['files']:
            continue
        side = r['name'].split()[1]
        rows.append((d['files'][m['team']], f"{m['opp']}|{side}", r.get('seed', 0), r['margin'] * m['sign'],
                     100.0 * (r['margin'] * m['sign'] > 0)))
    return d, opts, rows


def design_matrix(opts, rows, pairs=()):
    fe1 = sorted({r[1] for r in rows}); fe2 = sorted({r[2] for r in rows})
    cols = [f'{g}={o}' for g, o in opts] + [f'{a} x {b}' for a, b in pairs]
    X = np.zeros((len(rows), len(cols) + len(fe1) + len(fe2) - 1))
    for i, (lv, f1, f2, *_y) in enumerate(rows):
        for j, (g, o) in enumerate(opts):
            X[i, j] = 1.0 if lv.get(g) == o else 0.0
        for j, (a, b) in enumerate(pairs):
            X[i, len(opts) + j] = X[i, a_idx(opts, a)] * X[i, a_idx(opts, b)]
        X[i, len(cols) + fe1.index(f1)] = 1
        k = fe2.index(f2)
        if k:
            X[i, len(cols) + len(fe1) + k - 1] = 1
    return X, cols


def a_idx(opts, label):
    return [f'{g}={o}' for g, o in opts].index(label)


def ols(X, y):
    inv = np.linalg.pinv(X.T @ X)
    b = inv @ X.T @ y
    e = y - X @ b
    n, k = X.shape
    meat = (X * e[:, None] ** 2).T @ X
    cov = inv @ meat @ inv * n / max(1, n - k)
    return b, np.sqrt(np.clip(np.diag(cov), 0, None)), float(np.sqrt(e @ e / max(1, n - k)))


def report(opts, cols, b, se, sd, n, title):
    print(f'{title}: {n} battles, residual SD {sd:.2f}')
    print(f'  {"change":44s} {"effect":>7} {"+-SE":>5}  {"t":>5}')
    for j in sorted(range(len(cols)), key=lambda j: -b[j]):
        flag = '  *' if abs(b[j]) > 2 * se[j] else ''
        print(f'  {cols[j]:44s} {b[j]:+7.3f} {se[j]:5.3f}  {b[j] / se[j] if se[j] else 0:+5.1f}{flag}')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('results'); ap.add_argument('design')
    ap.add_argument('--pairs', type=int, default=0); ap.add_argument('--synthetic', action='store_true')
    ap.add_argument('--md', action='store_true')
    o = ap.parse_args()
    if o.synthetic:
        d = json.load(open(os.path.join(o.design, 'design.json.txt')))
        opts = [(g, x) for g, l in d['groups'].items() for x in l]
        rng = random.Random(7)
        truth = {f'{g}={x}': rng.choice([0, 0, 0, 0.05, -0.05, 0.15, -0.15]) for g, x in opts}
        opps = [f'opp{i}|{s}' for i in range(5) for s in ('ATT', 'DEF')]
        offs = {k: rng.uniform(-0.5, 0.5) for k in opps}
        rows = []
        for f, lv in d['files'].items():
            for k in opps:
                for seed in range(2):
                    y = offs[k] + sum(truth[f'{g}={x}'] for g, x in lv.items() if x is not None) + rng.gauss(0, 0.6)
                    rows.append((lv, k, seed, max(-1, min(1, y)), 100.0 * (y > 0)))
        X, cols = design_matrix(opts, rows)
        b, se, sd = ols(X, np.array([r[3] for r in rows]))
        print(f'synthetic: {len(rows)} battles, noise SD 0.6, margins clipped to [-1, 1]')
        err = [b[j] - truth[c] for j, c in enumerate(cols)]
        for j, c in enumerate(cols):
            print(f'  {c:44s} true {truth[c]:+.2f}  est {b[j]:+.3f} +-{se[j]:.3f}')
        cover = sum(abs(e) <= 2 * se[j] for j, e in enumerate(err)) / len(err)
        print(f'  mean |error| {np.mean(np.abs(err)):.3f}; true value within 2 SE for {100 * cover:.0f}% of options')
        return
    d, opts, rows = load(o.design, o.results)
    if not rows:
        sys.exit('no battles of this design in the results file')
    y = np.array([r[3] for r in rows])
    X, cols = design_matrix(opts, rows)
    b, se, sd = ols(X, y)
    k = len(opts)
    if o.md:
        bw, sew, _ = ols(X, np.array([r[4] for r in rows]))
        print(f'{len(rows)} battles. Effects vs the base build; labels from the margin fit (lead |t| >= 2, unclear 1-2, '
              f'no effect < 1).')
        for g in d['groups']:
            idx = [j for j, (gg, _) in enumerate(opts) if gg == g]
            print(f'\n| {g} | win-rate change | label [margin] |\n|---|---|---|')
            for j in sorted(idx, key=lambda j: -b[j]):
                t = b[j] / se[j] if se[j] else 0
                lab = ('lead' + (' (worse)' if b[j] < 0 else '')) if abs(t) >= 2 else 'unclear' if abs(t) >= 1 else 'no effect'
                print(f'| {opts[j][1]} | {bw[j]:+.0f} pts (±{2 * sew[j]:.0f}) | {lab} [{b[j]:+.3f}] |')
        return
    report(opts, cols[:k], b[:k], se[:k], sd, len(rows), 'Main effects (vs each group\'s base level)')
    if o.pairs:
        top = sorted(range(k), key=lambda j: -abs(b[j] / se[j]) if se[j] else 0)[:o.pairs]
        labels = [cols[j] for j in top]
        pairs = [(a, c) for i, a in enumerate(labels) for c in labels[i + 1:] if a.split('=')[0] != c.split('=')[0]]
        X2, cols2 = design_matrix(opts, rows, pairs)
        b2, se2, sd2 = ols(X2, y)
        print()
        report(opts, cols2[k:k + len(pairs)], b2[k:k + len(pairs)], se2[k:k + len(pairs)], sd2, len(rows),
               f'Interactions among the top {len(labels)} (extra effect when both are in)')


if __name__ == '__main__':
    main()
