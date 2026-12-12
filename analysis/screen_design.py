"""Multi-change screen, step 1: write team files that each carry a random combination of candidate changes
(testing plan item 2). Step 2 is analysis/screen_fit.py.

Usage: python3 -I analysis/screen_design.py SPEC.json OUTDIR

Instead of one battle set per change, every team file gets one level from every group (the base or one of the group's
options), so every battle informs every change. Levels are balanced: within a group each level appears equally often,
and the groups are shuffled independently, so the effects can be separated by regression. Options in one group are
mutually exclusive (one slot, one wyrmspell position); different groups are combined freely. Artifact loadouts that
don't fit the tier's grid, and swaps that would break the placement rules, are repaired by swapping that group's level with another file's.

Spec:
{ "base": "teams-global/blue-tohka.json", "prefix": "s28", "variants": 96, "seed": 1, "tier": "30m",
  "groups": {
    "scheherazade-slot": [ {"name": "spimo", "swap": ["scheherazade", "spimo"]}, ... ],
    "artifacts-a": [ {"name": "flame>bottle", "artifacts": {"drop": ["flame_of_olympus"], "add": ["sealed_magic_bottle"]}} ],
    "roar": [ {"name": "blessed", "spells": {"2": "blessed_roar"}} ],
    "tohka-sub": [ {"name": "champion", "hero": {"tohka-yatogami": {"subclass": "Champion"}}} ],
    "wyrm": [ {"name": "gold", "wyrm": "heavenglow_dragon", "spells": {"2": "rallying_roar", "3": "radiant_smite"}} ] } }
Ops in one option are applied together: swap [old hero, new hero] (+ optional "build": {...}), artifacts {drop, add},
spells {position: name}, hero {slug: {field: value}} (dict fields such as gear merge), wyrm (id), account (merged into side.account).
Writes OUTDIR/<prefix>--<n>.json, OUTDIR/<prefix>--base.json and OUTDIR/design.json.txt (levels per file; not .json, so league.mjs doesn't read it as a team).
"""
import copy, json, os, random, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gridfit import fits  # noqa: E402
from placement_audit import ALLOWED, CLASSES  # noqa: E402


def apply(side, opt):
    s = side
    if 'swap' in opt:
        old, new = opt['swap']
        i = next(i for i, h in enumerate(s['heroes']) if h['hero'] == old)
        keep = {k: s['heroes'][i][k] for k in ('pos', 'order') if k in s['heroes'][i]}
        s['heroes'][i] = {'hero': new, **opt.get('build', {}), **keep}
    if 'artifacts' in opt:
        a = [x for x in s['wyrm']['artifacts'] if x not in opt['artifacts'].get('drop', [])]
        s['wyrm']['artifacts'] = a + [x for x in opt['artifacts'].get('add', []) if x not in a]
    if 'wyrm' in opt:
        s['wyrm']['id'] = opt['wyrm']
    if 'spells' in opt:
        for k, v in opt['spells'].items():
            s['wyrm']['spells'][int(k)] = v
    if 'hero' in opt:
        for slug, fields in opt['hero'].items():
            h = next(h for h in s['heroes'] if h['hero'] == slug)
            for k, v in fields.items():  # dict fields (gear, lines, np) merge, so two groups can change one hero's gear
                h[k] = {**h[k], **v} if isinstance(v, dict) and isinstance(h.get(k), dict) else v
    if 'account' in opt:
        s['account'] = {**s.get('account', {}), **opt['account']}
    return s


def build(base, groups, levels):
    s = copy.deepcopy(base)
    for g, lv in levels.items():
        if lv is not None:
            apply(s, groups[g][lv])
    heroes = [h['hero'] for h in s['heroes']]
    ok = len(heroes) == len(set(heroes)) and fits(s['wyrm'].get('artifacts', [])) and legal(s) \
        and len(s['wyrm'].get('artifacts', [])) == expected_artifacts(base, groups, levels)
    return s, ok


def expected_artifacts(base, groups, levels):
    """Artifact count the chosen options should give; fewer means two options added the same artifact (one slot
    lost), so the row is redrawn (2026-12-12, loadout screens where one artifact is an option in several groups)."""
    have = list(base['wyrm'].get('artifacts', []))
    n = len(have)
    for g, lv in levels.items():
        if lv is None or 'artifacts' not in groups[g][lv]:
            continue
        a = groups[g][lv]['artifacts']
        n += len(a.get('add', [])) - sum(1 for x in a.get('drop', []) if x in have)
    return n


def legal(side):
    """Placement rules (user, 2026-12-10): a swap keeps the slot, so the new unit's class must fit its row."""
    return all(CLASSES.get(h['hero']) is None or h.get('pos', i) // 3 in ALLOWED[CLASSES[h['hero']]]
               for i, h in enumerate(side['heroes']))


def main(spec_path, out):
    spec = json.load(open(spec_path))
    base = json.load(open(spec['base']))['side']
    groups, n, rng = spec['groups'], spec.get('variants', 96), random.Random(spec.get('seed', 1))
    cols = {}
    for g, opts in groups.items():
        levels = [None] + list(range(len(opts)))
        col = [levels[i % len(levels)] for i in range(n)]
        rng.shuffle(col)
        cols[g] = col
    rows = [{g: cols[g][i] for g in groups} for i in range(n)]
    for g, opts in groups.items():  # an option that is illegal on its own can't be repaired by reshuffling
        for k, o in enumerate(opts):
            if not legal(build(base, groups, {g: k})[0]):
                sys.exit(f'option {g}={o["name"]} breaks the placement rules (a swap keeps the slot): drop it or move the unit in a "hero" op')
    # repair illegal rows (artifacts over the grid, a hero twice) by swapping one group's level with another row
    for _ in range(20000):
        bad = [i for i, r in enumerate(rows) if not build(base, groups, r)[1]]
        if not bad:
            break
        i = rng.choice(bad); g = rng.choice(list(groups)); j = rng.randrange(n)
        rows[i][g], rows[j][g] = rows[j][g], rows[i][g]
    else:
        sys.exit(f'could not make every combination legal; {len(bad)} still fail')
    os.makedirs(out, exist_ok=True)
    for f in os.listdir(out):
        if f.endswith('.json'):
            os.remove(os.path.join(out, f))
    pre, basename = spec.get('prefix', 'scr'), os.path.splitext(os.path.basename(spec['base']))[0]
    design = {'spec': spec_path, 'base': spec['base'], 'groups': {g: [o['name'] for o in opts] for g, opts in groups.items()}, 'files': {}}
    def write(tid, side, lv):
        with open(os.path.join(out, tid + '.json'), 'w') as f:
            json.dump({'id': tid, 'base': basename, 'name': tid, 'side': side}, f, indent=1); f.write('\n')
        design['files'][tid] = {g: (None if v is None else groups[g][v]['name']) for g, v in lv.items()}
    write(f'{pre}--base', copy.deepcopy(base), {g: None for g in groups})
    for i, r in enumerate(rows):
        write(f'{pre}--{i:03d}', build(base, groups, r)[0], r)
    with open(os.path.join(out, 'design.json.txt'), 'w') as f:
        json.dump(design, f, indent=1)
    share = {g: {('base' if v is None else groups[g][v]['name']): sum(1 for r in rows if r[g] == v) for v in [None] + list(range(len(groups[g])))} for g in groups}
    print(f'{n} combination files + base in {out}; level counts per group: {json.dumps(share)}')


if __name__ == '__main__':
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    main(sys.argv[1], sys.argv[2])
