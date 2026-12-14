"""Blue Tohka with Hypnos for a priest (cloud check, 2026-12-14; user: can Hypnos improve Blue Tohka swapping with
either priest?). Base: the user's Blue (experiments/v34/accounts/acct-blue--base.json; Azure Dragon 0, Xuan Wu 1,
Tohka 4, Artemis 6, Scheherazade 7, Ophelia 8; nymph). Hypnos (priest, Arcane Wisdom like the team) takes the
replaced priest's slot and Overdrive order, on the simulator's default build. Hypnos isn't on global yet (forecast).
Run: node sim/league.mjs compare experiments/blue-hypnos/teams --field experiments/v31/field --tier 30m --seeds 4
     node sim/league.mjs compare experiments/blue-hypnos/teams --field teams-tw-field --tier 30m --seeds 4
"""
import copy, json, os
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
base = json.load(open(os.path.join(ROOT, 'experiments/v34/accounts/acct-blue--base.json')))
OUT = os.path.join(HERE, 'teams')
def write(tid, side, note):
    json.dump({'id': tid, 'base': 'bh--base', 'name': tid, 'notes': note, 'side': side}, open(os.path.join(OUT, tid + '.json'), 'w'), indent=1)
write('bh--base', copy.deepcopy(base['side']), "the user's Blue Tohka (round v34 account file)")
for out in ['ophelia', 'scheherazade']:
    side = copy.deepcopy(base['side'])
    for h in side['heroes']:
        if h['hero'] == out:
            pos, order, off = h['pos'], h.get('order'), h.get('odOff')
            h.clear(); h.update({'hero': 'hypnos', 'pos': pos, 'order': order})
            if off: h['odOff'] = off
    write(f'bh--hypnos-for-{out}', side, f'Hypnos for {out.capitalize()} (same slot and Overdrive order)')
print('written', sorted(os.listdir(OUT)))
