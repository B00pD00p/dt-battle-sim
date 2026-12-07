"""D'Artagnan drop-in variants: for each team in teams/, D'Artagnan replaces each middle/back-row unit
(pos >= 3), keeping that unit's position and Overdrive order; builds default (hideoutgacha). Skips slots
already known to be load-bearing (Hypnos, Zeus). Writes experiments/v9/dart/<team>/ with the base team too."""
import json, os, sys, copy
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SKIP = {'hypnos', 'zeus'}
out = os.path.join(ROOT, 'experiments', 'v9', 'dart')
for f in sorted(os.listdir(os.path.join(ROOT, 'teams'))):
    if not f.endswith('.json'): continue
    tid = f[:-5]; t = json.load(open(os.path.join(ROOT, 'teams', f)))
    d = os.path.join(out, tid); os.makedirs(d, exist_ok=True)
    base = copy.deepcopy(t); base.pop('pool', None); base.pop('id', None); base['base'] = tid
    json.dump(base, open(os.path.join(d, f'{tid}--base.json'), 'w'), indent=1)
    for i, h in enumerate(t['side']['heroes']):
        if h['pos'] < 3 or h['hero'] in SKIP: continue
        v = copy.deepcopy(base)
        v['side']['heroes'][i] = {'hero': 'dartagnan', 'pos': h['pos'], 'order': h.get('order')}
        v.pop('id', None); v['base'] = tid; v['name'] = f"{t['name']}: {h['hero']} -> dartagnan"
        json.dump(v, open(os.path.join(d, f"{tid}--{h['hero']}-dartagnan.json"), 'w'), indent=1)
        print(tid, h['hero'])
