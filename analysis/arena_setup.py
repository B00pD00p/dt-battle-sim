"""Arena calibration, step 1 (testing plan item 3): turn experiments/arena/fights.csv into team files and plan lines.

Usage: python3 -I analysis/arena_setup.py [--seeds 20] [--tier 30m]
Writes experiments/arena/<id>/me/<id>--me.json and experiments/arena/<id>/opp/<id>-opp.json (opponent on the site's
default builds) and experiments/arena/plan.txt (one compare command per fight). Rows whose notes start with
"EXAMPLE" are skipped.
"""
import argparse, csv, json, os

ROOT = 'experiments/arena'


def side_from(units, wyrm, site=False):
    heroes = []
    for i, tok in enumerate(units.split()):
        slug, _, pos = tok.partition('@')
        heroes.append({'hero': slug, 'pos': int(pos), 'order': i})
    s = {'wyrm': {'id': wyrm}, 'heroes': heroes}
    if site:
        s['builds'] = 'site'
    return s


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--seeds', type=int, default=20); ap.add_argument('--tier', default='30m')
    o = ap.parse_args()
    lines = []
    for r in csv.DictReader(open(os.path.join(ROOT, 'fights.csv'))):
        if r['notes'].strip().upper().startswith('EXAMPLE'):
            continue
        fid = r['id']
        me = json.load(open(r['my_team_file']))['side'] if r['my_team_file'] else side_from(r['my_units'], r['my_wyrm'])
        opp = side_from(r['opp_units'], r['opp_wyrm'], site=True)
        for sub, tid, side in (('me', f'{fid}--me', me), ('opp', f'{fid}-opp', opp)):
            d = os.path.join(ROOT, fid, sub); os.makedirs(d, exist_ok=True)
            with open(os.path.join(d, tid + '.json'), 'w') as f:
                json.dump({'id': tid, 'name': tid, 'server': r['server'] or 'global', 'side': side}, f, indent=1)
        lines.append(f'node sim\\league.mjs compare {ROOT}\\{fid}\\me --field {ROOT}\\{fid}\\opp --tier {o.tier} --seeds {o.seeds} '
                     f'--out results\\arena-{fid}.jsonl > results\\arena-{fid}.txt'.replace('/', '\\'))
    with open(os.path.join(ROOT, 'plan.txt'), 'w') as f:
        f.write('\n'.join(lines) + '\n')
    print(f'{len(lines)} fights set up; plan lines in {ROOT}/plan.txt')


if __name__ == '__main__':
    main()
