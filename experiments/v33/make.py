"""Round v33 (cloud check, 2026-12-10): the user's global Otherworld, optimized (round v31's screen leaders together,
Poseidon version) and with Lupin swapped in. Lupin is a forecast on global (2026-12-31); site build (no NP of his own in the data: the site's generic relic).
Run from the repo root: python3 -I experiments/v33/make.py
"""
import copy, json, os
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SRC = os.path.join(ROOT, 'experiments/v32/confirm-poseidon')
OUT = os.path.join(ROOT, 'experiments/v33/teams')
base = json.load(open(os.path.join(SRC, 's31pc--base.json')))
top = json.load(open(os.path.join(SRC, 's31pc--top.json')))

def write(tid, side, note):
    with open(os.path.join(OUT, tid + '.json'), 'w') as f:
        json.dump({'id': tid, 'base': 'ow31-poseidon', 'name': tid, 'notes': note, 'side': side}, f, indent=1); f.write('\n')

def lupin_for(side, out):
    s = copy.deepcopy(side)
    i = next(i for i, h in enumerate(s['heroes']) if h['hero'] == out)
    old = s['heroes'][i]
    s['heroes'][i] = {'hero': 'lupin', 'pos': old['pos'], 'order': old.get('order', 5)}  # site build (no own NP), Overdrive on
    return s

write('ow33--base', copy.deepcopy(base['side']), 'User global Otherworld, Poseidon version (round v31 default).')
write('ow33--opt', copy.deepcopy(top['side']), top['notes'])
for out in ('poseidon', 'loki', 'faust'):
    write(f'ow33--opt-lupin-for-{out}', lupin_for(top['side'], out), f'Optimized version with Lupin for {out} (same slot and Overdrive position, Overdrive on).')
