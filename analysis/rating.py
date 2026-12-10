"""Team ratings with error bars from league / compare results (testing plan item 1).

Usage:
  python3 -I analysis/rating.py RESULTS.jsonl [MORE.jsonl ...] [--teams a,b,...] [--matrix] [--holdout]
  python3 -I analysis/rating.py --detect SD N        # smallest paired change N battles can show at 2 SE

Two models over every battle in the files (league rows: meta.attacker / meta.defender; compare rows: meta.team /
meta.opp / meta.sign):
  margin model   attacker's HP margin = r_att - r_def + h + noise  (least squares, ratings centred on the field mean;
                 h = attacker advantage). A rating is "own HP margin against an average team of this field".
  win model      P(attacker wins) = logistic(s_att - s_def + a)  (Bradley-Terry with an attacker term, fitted by
                 maximum likelihood with a small ridge so unbeaten teams stay finite). Reported as the chance to beat
                 an average team, attacking and defending averaged.
Both give a standard error per team from the fit, and predictions (with SE) for every pairing, including pairs that
never played. --holdout fits on even seeds and scores the odd seeds (margin error and win-probability Brier score
against a constant-rate baseline), to check the models predict battles they didn't see.
--detect: one battle's margin varies with SD about 0.5-0.8; a paired comparison over N battles detects about
2 x SD_diff / sqrt(N).
"""
import argparse, json, math, os, sys
from collections import defaultdict

import numpy as np
from scipy.optimize import minimize

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from results import read_rows  # noqa: E402


def battles(rows, keep=None):
    """-> list of (attacker, defender, attacker margin, attacker won, seed)."""
    out = []
    for r in rows:
        m = r.get('meta', {})
        if 'attacker' in m:
            a, d = m['attacker'], m['defender']
        elif 'team' in m:
            a, d = (m['team'], m['opp']) if m.get('sign', 1) == 1 else (m['opp'], m['team'])
        else:
            continue
        if keep and not (a in keep and d in keep):
            continue
        out.append((a, d, float(r['margin']), bool(r['win']), r.get('seed', 0)))
    return out


def fit_margin(bs, teams):
    idx = {t: i for i, t in enumerate(teams)}
    n, k = len(bs), len(teams)
    X = np.zeros((n, k + 1)); y = np.zeros(n)
    for j, (a, d, m, w, s) in enumerate(bs):
        X[j, idx[a]] += 1; X[j, idx[d]] -= 1; X[j, k] = 1; y[j] = m
    # sum-to-zero constraint: append a heavily weighted row
    C = np.zeros((1, k + 1)); C[0, :k] = 1
    A = np.vstack([X, C * 1e3]); b = np.concatenate([y, [0]])
    beta, *_ = np.linalg.lstsq(A, b, rcond=None)
    res = y - X @ beta
    dof = max(1, n - k)
    s2 = float(res @ res) / dof
    cov = s2 * np.linalg.pinv(A.T @ A)
    se = np.sqrt(np.clip(np.diag(cov), 0, None))
    return {'r': beta[:k], 'h': beta[k], 'se': se[:k], 'h_se': se[k], 'cov': cov, 'sd': math.sqrt(s2), 'n': n}


def fit_win(bs, teams, ridge=0.05):
    idx = {t: i for i, t in enumerate(teams)}
    k = len(teams)
    A = np.array([idx[a] for a, *_ in bs]); D = np.array([idx[d] for _, d, *_ in bs])
    W = np.array([1.0 if w else 0.0 for *_, w, _ in bs])

    def nll(p):
        s, a = p[:k], p[k]
        z = s[A] - s[D] + a
        return float(np.sum(np.logaddexp(0, z) - W * z) + ridge * np.sum(s ** 2))

    def grad(p):
        s, a = p[:k], p[k]
        z = s[A] - s[D] + a
        g = 1 / (1 + np.exp(-z)) - W
        gs = np.zeros(k)
        np.add.at(gs, A, g); np.add.at(gs, D, -g)
        return np.concatenate([gs + 2 * ridge * s, [g.sum()]])

    p = minimize(nll, np.zeros(k + 1), jac=grad, method='L-BFGS-B').x
    s, a = p[:k] - p[:k].mean(), p[k]
    z = s[A] - s[D] + a
    q = 1 / (1 + np.exp(-z)); wq = q * (1 - q)
    H = np.zeros((k + 1, k + 1))
    for i, j, v in zip(A, D, wq):
        x = np.zeros(k + 1); x[i] += 1; x[j] -= 1; x[k] = 1
        H += v * np.outer(x, x)
    H[:k, :k] += 2 * ridge * np.eye(k)
    cov = np.linalg.pinv(H + 1e-9 * np.eye(k + 1))
    return {'s': s, 'a': a, 'se': np.sqrt(np.clip(np.diag(cov)[:k], 0, None)), 'cov': cov}


def sig(x):
    return 1 / (1 + math.exp(-x))


def holdout(bs, teams):
    train = [b for b in bs if b[4] % 2 == 0]; test = [b for b in bs if b[4] % 2 == 1]
    if not train or not test:
        return None
    teams = sorted({b[0] for b in train} | {b[1] for b in train})
    test = [b for b in test if b[0] in teams and b[1] in teams]
    idx = {t: i for i, t in enumerate(teams)}
    M = fit_margin(train, teams); B = fit_win(train, teams)
    base_rate = sum(b[3] for b in train) / len(train)
    e_m, e_0, br, br0 = [], [], [], []
    mean_m = sum(b[2] for b in train) / len(train)
    for a, d, m, w, s in test:
        pm = M['r'][idx[a]] - M['r'][idx[d]] + M['h']
        pw = sig(B['s'][idx[a]] - B['s'][idx[d]] + B['a'])
        e_m.append((m - pm) ** 2); e_0.append((m - mean_m) ** 2)
        br.append((pw - w) ** 2); br0.append((base_rate - w) ** 2)
    return {'n_train': len(train), 'n_test': len(test), 'rmse': math.sqrt(np.mean(e_m)), 'rmse0': math.sqrt(np.mean(e_0)),
            'brier': float(np.mean(br)), 'brier0': float(np.mean(br0))}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('files', nargs='*')
    ap.add_argument('--teams', default='')
    ap.add_argument('--matrix', action='store_true')
    ap.add_argument('--holdout', action='store_true')
    ap.add_argument('--surprises', action='store_true', help='pairings whose average margin differs from the ratings by > 2 SE')
    ap.add_argument('--detect', nargs=2, type=float, metavar=('SD', 'N'))
    ap.add_argument('--weights', help='JSON {team: weight}: how often each team is met (testing plan item 5); adds each '
                    "team's expected margin and win chance against that mix")
    o = ap.parse_args()
    if o.detect:
        sd, n = o.detect
        print(f'paired change detectable at 2 SE with {int(n)} battles and per-battle SD {sd}: +-{2 * sd / math.sqrt(n):.3f}')
        print(f'battles needed for +-0.10: {math.ceil((2 * sd / 0.10) ** 2)}, for +-0.05: {math.ceil((2 * sd / 0.05) ** 2)}')
        return
    keep = set(o.teams.split(',')) if o.teams else None
    bs = battles(read_rows(o.files), keep)
    teams = sorted({b[0] for b in bs} | {b[1] for b in bs})
    if len(teams) < 2:
        sys.exit('need at least two teams')
    M = fit_margin(bs, teams); B = fit_win(bs, teams)
    games = defaultdict(int); wins = defaultdict(int)
    for a, d, m, w, s in bs:
        games[a] += 1; games[d] += 1; wins[a] += w; wins[d] += (not w)
    print(f'{len(bs)} battles, {len(teams)} teams. Margin model: per-battle SD {M["sd"]:.2f}, attacker advantage '
          f'{M["h"]:+.2f} +-{M["h_se"]:.2f}. Win model: attacker term {B["a"]:+.2f} (attacker wins {100 * sig(B["a"]):.0f}% between equal teams).')
    order = sorted(range(len(teams)), key=lambda i: -M['r'][i])
    w = max(len(t) for t in teams)
    print(f'\n{"team":{w}}  {"rating":>7} {"+-SE":>5}  {"P(beat avg)":>11} {"90% range":>11}  battles  win%')
    for i in order:
        s, se = B['s'][i], B['se'][i]
        p = (sig(s + B['a']) + sig(s - B['a'])) / 2
        lo = (sig(s - 1.645 * se + B['a']) + sig(s - 1.645 * se - B['a'])) / 2
        hi = (sig(s + 1.645 * se + B['a']) + sig(s + 1.645 * se - B['a'])) / 2
        t = teams[i]
        print(f'{t:{w}}  {M["r"][i]:+7.2f} {M["se"][i]:5.2f}  {100 * p:10.0f}% {100 * lo:4.0f}-{100 * hi:3.0f}%  {games[t]:7d}  {100 * wins[t] / games[t]:4.0f}')
    # pairs significantly apart
    print('\nAdjacent teams apart by more than 2 SE of their difference (margin model):')
    for x, y in zip(order, order[1:]):
        d = M['r'][x] - M['r'][y]
        v = M['cov'][x, x] + M['cov'][y, y] - 2 * M['cov'][x, y]
        print(f'  {teams[x]} vs {teams[y]}: {d:+.2f} +-{math.sqrt(max(v, 0)):.2f}{"  *" if d > 2 * math.sqrt(max(v, 0)) else ""}')
    if o.matrix:
        print('\nPredicted P(row attacker beats column defender), win model:')
        short = [t[:10] for t in teams]
        print(' ' * (w + 2) + ' '.join(f'{s:>10}' for s in [short[i] for i in order]))
        for i in order:
            print(f'{teams[i]:{w}}  ' + ' '.join(('         -' if i == j else f'{100 * sig(B["s"][i] - B["s"][j] + B["a"]):9.0f}%') for j in order))
    if o.weights:
        wts = json.load(open(o.weights))
        idx = {t: i for i, t in enumerate(teams)}
        known = {t: float(v) for t, v in wts.items() if t in idx}
        if known:
            print(f'\nAgainst the met-team mix ({", ".join(f"{t} {v:g}" for t, v in known.items())}); a team\'s own weight is left out:')
            rows = []
            for t in teams:
                i = idx[t]; mix = {u: v for u, v in known.items() if u != t}; tot = sum(mix.values())
                if not tot:
                    continue
                em = sum(v * (M['r'][i] - M['r'][idx[u]]) for u, v in mix.items()) / tot
                ep = sum(v * (sig(B['s'][i] - B['s'][idx[u]] + B['a']) + sig(B['s'][i] - B['s'][idx[u]] - B['a'])) / 2 for u, v in mix.items()) / tot
                rows.append((em, t, ep))
            for em, t, ep in sorted(rows, reverse=True):
                print(f'  {t:{w}}  expected margin {em:+.2f}, win chance {100 * ep:.0f}%')
    if o.surprises:
        idx = {t: i for i, t in enumerate(teams)}
        pair = defaultdict(list)
        for a, d, m, w, sd in bs:
            x, y = sorted((a, d)); sign = 1 if a == x else -1
            pred = M['r'][idx[a]] - M['r'][idx[d]] + M['h']
            pair[(x, y)].append(sign * (m - pred))
        rows = []
        for (x, y), v in pair.items():
            if len(v) < 4:
                continue
            mu = float(np.mean(v)); se = float(np.std(v, ddof=1)) / math.sqrt(len(v))
            if abs(mu) > 2 * se:
                rows.append((abs(mu), x, y, mu, se, len(v)))
        print(f'\nMatchups that break the ranking (actual minus predicted margin for the first team, > 2 SE; {len(rows)} of {len(pair)} pairings):')
        for _, x, y, mu, se, n in sorted(rows, reverse=True)[:25]:
            print(f'  {x} vs {y}: {mu:+.2f} +-{se:.2f} ({n} battles)')
    if o.holdout:
        h = holdout(bs, teams)
        if h:
            print(f'\nHoldout (fit on even seeds, score odd): {h["n_train"]} / {h["n_test"]} battles. Margin RMSE {h["rmse"]:.3f} '
                  f'(field mean alone {h["rmse0"]:.3f}); win Brier {h["brier"]:.3f} (constant rate {h["brier0"]:.3f}).')


if __name__ == '__main__':
    main()
