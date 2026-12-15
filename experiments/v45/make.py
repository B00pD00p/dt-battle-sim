"""Round v45 (planned 2026-12-15): Green Kurumi from the user's roster.

User (2026-12-15): "I don't have Caesar, Athena, Prometheus, Dvalin, what options to run the green team do I have?
(Also assume I have no EX units other than those mentioned.) Try different team comps." Owned EX units are only the
ones named before (Loki and the units of his Blue / Otherworld / Dark); any non-EX unit (SSR+ and below) is assumed
available. Blue Tohka and the Otherworld keep their units, so the Green draws on Kurumi (Red 1), Lilith, Arachne,
Chiron, the Dark's units it replaces (Pompey, Poseidon, Crassus, Atanith) and non-EX Wild Spirit units, powercrept ones
included (this is a less-optimal-comps test, so sim/candidates.json's powercrept list doesn't apply).

Base: Green with Poseidon, Kurumi Red 1 (experiments/ruins/teams/green-poseidon.json): Pompey 1, Lilith 3, Arachne 4,
Poseidon 6, Kurumi 7, Chiron 8; jade, Invigorating Roar + Wild Advance. One change per variant (unit swaps one at a time,
rounds v27 / v30); the newcomer takes the replaced unit's slot and Overdrive place, or the nearest legal slot.

    python3 -I experiments/v45/make.py
"""
import copy, json, os

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(ROOT, 'experiments/v45/green')
os.makedirs(OUT, exist_ok=True)
for f in os.listdir(OUT):
    os.remove(os.path.join(OUT, f))
base = json.load(open(os.path.join(ROOT, 'experiments/ruins/teams/green-poseidon.json')))['side']


def write(name, side, note):
    tid = f'g45--{name}'
    with open(os.path.join(OUT, tid + '.json'), 'w') as f:
        json.dump({'id': tid, 'base': 'g45', 'name': tid, 'notes': note, 'side': side}, f, indent=1)
        f.write('\n')


def swap(old, new, pos=None):
    s = copy.deepcopy(base)
    h = next(h for h in s['heroes'] if h['hero'] == old)
    keep = {'pos': h['pos'] if pos is None else pos, 'order': h.get('order')}
    h.clear(); h.update({'hero': new, **{k: v for k, v in keep.items() if v is not None}})
    return s


write('base', copy.deepcopy(base), 'Green with Poseidon, Kurumi Red 1 (user, round v44 / artemis check).')
n = 1
# Tank (Pompey, slot 1): Wild Spirit guardians that aren't EX (Dvalin: not owned).
for t in ['heidren', 'drasill', 'oberonnie']:
    write(f'{t}-for-pompey', swap('pompey', t), f'{t} as tank.'); n += 1
# Flex (Poseidon, slot 6, back): archers, mages, priests; Atanith / Crassus from the Dark.
for u in ['atanith', 'crassus', 'jing', 'himiko', 'huginn-and-muninn', 'talos', 'tamamo', 'nanalie', 'caligula', 'titania']:
    write(f'{u}-for-poseidon', swap('poseidon', u), f'{u} in Poseidon\'s back slot.'); n += 1
# Warriors can't stand in the back: Poseidon out, the warrior in the middle row (slot 5).
for u in ['hitomi', 'asteros', 'marylis', 'siegfried', 'tyrfing']:
    write(f'{u}-for-poseidon', swap('poseidon', u, pos=5), f'{u} (warrior) in slot 5 for Poseidon.'); n += 1
# A second guardian in front instead of Poseidon.
write('heidren-front-for-poseidon', swap('poseidon', 'heidren', pos=0), 'Heidren in slot 0 for Poseidon: two tanks.'); n += 1
# Lilith (slot 3): other Wild Spirit assassins.
for u in ['pan-junbao', 'white-tiger']:
    write(f'{u}-for-lilith', swap('lilith', u), f'{u} for Lilith.'); n += 1
# Arachne (slot 4, mage).
for u in ['talos', 'tamamo']:
    write(f'{u}-for-arachne', swap('arachne', u), f'{u} for Arachne.'); n += 1
# Chiron (slot 8, priest).
for u in ['caligula', 'titania', 'atanith']:
    write(f'{u}-for-chiron', swap('chiron', u), f'{u} for Chiron.'); n += 1
print(n, 'teams')
