"""Arena calibration, step 2 (testing plan item 3): simulator predictions vs logged arena results.

Usage: python3 -I analysis/arena_calibration.py
For each fight in experiments/arena/fights.csv with results/arena-<id>.jsonl: the share of simulated battles your side
won in the role you had (attack / defense), the logged result, and the simulated vs logged fight length and damage
shares. Overall: accuracy of the favourite, Brier score (0.25 = coin flip) and predicted vs actual win share by bin.
"""
import csv, json, os, sys
from collections import defaultdict

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from results import read_rows  # noqa: E402


def main():
    rows = [r for r in csv.DictReader(open('experiments/arena/fights.csv')) if not r['notes'].strip().upper().startswith('EXAMPLE')]
    out = []
    for f in rows:
        path = f'results/arena-{f["id"]}.jsonl'
        if not os.path.exists(path):
            continue
        want = 'ATT' if f['mode'] == 'attack' else 'DEF'
        bs = [r for r in read_rows(path) if r['name'].split()[1] == want]
        if not bs:
            continue
        p = sum((r['win'] if r['meta']['sign'] == 1 else not r['win']) for r in bs) / len(bs)  # win = attacker (left) won
        won = f['result'].strip().lower() == 'win'
        length = sum(r['ms'] for r in bs) / len(bs) / 1000
        out.append((f['id'], f['mode'], p, won, length, f['length_s'], len(bs)))
        print(f'{f["id"]} {f["mode"]:7s} sim win {100 * p:4.0f}% ({len(bs)} battles)  logged {"win " if won else "loss"}  '
              f'length sim {length:.0f}s / game {f["length_s"] or "?"}s')
    if not out:
        sys.exit('no fights with results yet')
    n = len(out)
    brier = sum((p - w) ** 2 for _, _, p, w, *_ in out) / n
    acc = sum((p >= 0.5) == w for _, _, p, w, *_ in out) / n
    rate = sum(w for _, _, _, w, *_ in out) / n
    print(f'\n{n} fights: favourite right {100 * acc:.0f}%, Brier {brier:.3f} (coin flip 0.250; always predicting your '
          f'overall win rate {rate * (1 - rate):.3f})')
    bins = defaultdict(list)
    for _, _, p, w, *_ in out:
        bins[min(4, int(p * 5))].append((p, w))
    print('predicted -> actual win share by bin:')
    for b in sorted(bins):
        v = bins[b]
        print(f'  {20 * b:3d}-{20 * b + 20:3d}%: {len(v):3d} fights, predicted {100 * sum(p for p, _ in v) / len(v):3.0f}%, actual {100 * sum(w for _, w in v) / len(v):3.0f}%')


if __name__ == '__main__':
    main()
