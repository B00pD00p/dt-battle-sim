"""Reading simulator result files (.jsonl) for the analysis scripts.

read_rows(paths) returns the latest row per (name, seed) in each file: when inputs change, sim/run.mjs reruns a battle
and appends the new row after the old one (see sim/provenance.mjs), so earlier rows with the same key are superseded.
It prints a warning to stderr for rows without a provenance label (made before 2026-12-08), for files mixing
several engine / data / override versions, and for matchups whose seeds ran with different inputs.
Usage: sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from results import read_rows
"""
import json, sys
from collections import defaultdict


def latest(rows):
    keep = {}
    for r in rows:
        k = (r.get('name'), r.get('seed'))
        keep.pop(k, None)
        keep[k] = r
    return list(keep.values())


def warnings(rows, label=''):
    out = []
    legacy = sum(1 for r in rows if 'prov' not in r)
    if legacy:
        out.append(f'{legacy} of {len(rows)} rows have no provenance label (made before 2026-12-08); their inputs can\'t be checked.')
    envs = {r['prov']['env'] for r in rows if 'prov' in r}
    if len(envs) > 1:
        out.append(f'rows come from {len(envs)} engine / game data / override versions ({", ".join(sorted(envs))}); rerun the command that made them.')
    inputs = defaultdict(set)
    for r in rows:
        if 'prov' in r:
            inputs[r.get('name')].add(r['prov']['input'])
    mixed = [n for n, s in inputs.items() if len(s) > 1]
    if mixed:
        out.append(f'{len(mixed)} matchups mix seeds run with different inputs (team files / tiers changed between runs), e.g. {"; ".join(mixed[:3])}.')
    return [f'WARNING{(" " + label) if label else ""}: {w}' for w in out]


def read_rows(paths, warn=True):
    if isinstance(paths, str):
        paths = [paths]
    rows = []
    for p in paths:
        with open(p) as f:
            mine = latest(json.loads(l) for l in f if l.strip())
        if warn:
            for w in warnings(mine, p):
                print(w, file=sys.stderr)
        rows.extend(mine)
    return rows
