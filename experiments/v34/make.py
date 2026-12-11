"""Round v34 (planned 2026-12-10): which TW units to look out for in the user's global Otherworld, and is going Green
Kurumi (in place of Dark) worth it for the user's three-team account?

Run from the repo root: python3 -I experiments/v34/make.py   (writes ow-swaps/ and accounts/)

A. ow-swaps/: the user's Otherworld as it will be with Lupin (round v33: Kotori on Guardian, Asmodeus, Faust on
   Elementalist, Spimo first in the Overdrive order, Lupin, Loki; Dreamcatcher) and every one-unit swap of a candidate
   for one of its six units. Candidates: units out on TW but not yet on global that the simulator data has and the
   user's other two teams don't use (Galahad, Drake, Hercules, D'Artagnan, Erato, Zeus, Catherine (dtwiki: Yekaterina),
   Hera), plus the field Otherworld's units as yardsticks (Salome, Urd, Venus). A candidate takes the unit's slot when
   its class may stand there (placement rules, CLAUDE.md), otherwise a free slot in a row it may use (same column
   first, then the row nearest the unit's); Kotori's front slot only takes guardians, warriors and assassins. The candidate takes the unit's place in
   the Overdrive order with its Overdrive on, on the site's build with its own Noble Phantasm (as on TW).
B. accounts/: the teams of the user's three-team account plans, each its own group (so the mirror skip of the Blue
   copy, which equals the field's Blue, applies only to Blue):
   - acct-blue--base (field Blue, new formation) and acct-blue--{atanith,crassus,poseidon}: Artemis replaced, for the
     plan where Artemis moves to Green;
   - acct-dark--user (Pompey, Crassus, Arachne, Lilith, Atanith, Poseidon; the field Dark's wyrm and loadout) and
     acct-dark--future (Gaia for Pompey, Hypnos for Atanith);
   - acct-green--artemis (the field Green with the user's units: Pompey for Caesar, Arachne for Ares) and
     acct-green--{atanith,crassus,poseidon} (Artemis stays in Blue);
   - acct-ow--lupin (the Otherworld of block A).
"""
import copy, json, os

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
HERE = os.path.join(ROOT, 'experiments/v34')
FIELD = os.path.join(ROOT, 'experiments/v31/field')
CLS = json.load(open(os.path.join(ROOT, 'analysis/hero-classes.json')))
CLS = {s: k for k, l in CLS.items() if not k.startswith('_') for s in l}
ROWS = {'guardian': [0], 'warrior': [0, 1], 'assassin': [0, 1, 2], 'priest': [1, 2], 'archer': [1, 2], 'mage': [1, 2]}
CANDIDATES = ['galahad', 'drake', 'hercules', 'dartagnan', 'erato', 'zeus', 'catherine', 'hera']
YARDSTICKS = ['salome', 'urd', 'venus']


def load(p):
    return json.load(open(os.path.join(ROOT, p)))


def write(folder, tid, side, note, base=None):
    os.makedirs(folder, exist_ok=True)
    with open(os.path.join(folder, tid + '.json'), 'w') as f:
        json.dump({'id': tid, 'base': base or tid.split('--')[0], 'name': tid, 'notes': note, 'side': side}, f, indent=1)
        f.write('\n')


def clean(folder):
    if os.path.isdir(folder):
        for f in os.listdir(folder):
            if f.endswith('.json'):
                os.remove(os.path.join(folder, f))


def place(side, out, cand):
    """Side with cand in out's place, or None if cand can't take that role (Kotori's front slot)."""
    s = copy.deepcopy(side)
    heroes = s['heroes']
    i = next(i for i, h in enumerate(heroes) if h['hero'] == out)
    old = heroes[i]
    p, rows = old['pos'], ROWS[CLS[cand]]
    if p // 3 not in rows:
        if p // 3 == 0:
            return None  # the tank slot: no squishy in front
        used = {h['pos'] for j, h in enumerate(heroes) if j != i}
        free = [q for q in range(9) if q not in used and q // 3 in rows]
        free.sort(key=lambda q: (q % 3 != p % 3, abs(q // 3 - p // 3), q))  # same column, then the nearest row
        p = free[0]
    heroes[i] = {'hero': cand, 'pos': p, 'order': old.get('order', 5)}
    return s


def swap_unit(side, out, cand):
    s = copy.deepcopy(side)
    h = next(h for h in s['heroes'] if h['hero'] == out)
    keep = {'pos': h['pos'], 'order': h.get('order', 5)}
    h.clear(); h.update({'hero': cand, **keep})
    return s


# ---- A. Otherworld swaps
ow = load('experiments/v33/teams/ow33--opt-lupin-for-poseidon.json')['side']
A = os.path.join(HERE, 'ow-swaps')
clean(A)
write(A, 'ow34--base', copy.deepcopy(ow), "User's Otherworld with Lupin (round v33 best): Kotori (Guardian), Asmodeus, Faust (Elementalist), Spimo, Lupin, Loki.")
n = 1
for out in [h['hero'] for h in ow['heroes']]:
    for cand in CANDIDATES + YARDSTICKS:
        s = place(ow, out, cand)
        if s is None:
            continue
        pos = next(h['pos'] for h in s['heroes'] if h['hero'] == cand)
        kind = 'yardstick (global)' if cand in YARDSTICKS else 'TW unit'
        write(A, f'ow34--{cand}-for-{out}', s, f'{cand} ({kind}) for {out}, at pos {pos}.', base='ow34')
        n += 1

# ---- B. account plans
B = os.path.join(HERE, 'accounts')
clean(B)
blue = load('experiments/v31/field/blue-opt.json')['side']
write(B, 'acct-blue--base', copy.deepcopy(blue), 'Blue Tohka as in the field (Tohka slot 4, Azure Dragon slot 0, loadout of round v30).')
for x in ['atanith', 'crassus', 'poseidon']:
    write(B, f'acct-blue--{x}-for-artemis', swap_unit(blue, 'artemis', x), f'Blue with {x} for Artemis (Artemis in Green).')

dark = copy.deepcopy(load('experiments/v31/field/dark-opt.json')['side'])
dark['heroes'] = [
    {'hero': 'pompey', 'pos': 1, 'order': 3},
    {'hero': 'crassus', 'pos': 3, 'order': 1},
    {'hero': 'arachne', 'pos': 4, 'order': 5},
    {'hero': 'lilith', 'pos': 6, 'order': 0},
    {'hero': 'atanith', 'pos': 7, 'order': 2},
    {'hero': 'poseidon', 'pos': 8, 'order': 4},
]
write(B, 'acct-dark--user', dark, "User's planned Dark: Pompey, Crassus, Arachne (Overdrive last), Lilith, Atanith, Poseidon; the field Dark's wyrm, wyrmspells and artifacts.")
fut = swap_unit(swap_unit(dark, 'pompey', 'gaia'), 'atanith', 'hypnos')
write(B, 'acct-dark--future', fut, "User's Dark with Gaia for Pompey and Hypnos for Atanith (both TW-only today).")

green = copy.deepcopy(load('experiments/v31/field/green-opt.json')['side'])
green = swap_unit(swap_unit(green, 'caesar', 'pompey'), 'ares', 'arachne')
for h in green['heroes']:  # Arachne's Overdrive always last (user, 2026-12-08)
    if h['hero'] == 'arachne': h['order'] = 6
write(B, 'acct-green--artemis', green, "Green Kurumi from the user's units: Pompey (for Caesar), Lilith, Arachne (for Ares), Kurumi, Artemis, Chiron.")
for x in ['atanith', 'crassus', 'poseidon']:
    write(B, f'acct-green--{x}-for-artemis', swap_unit(green, 'artemis', x), f'Green Kurumi with {x} for Artemis (Artemis stays in Blue).')
write(B, 'acct-ow--lupin', copy.deepcopy(ow), 'The Otherworld of block A (constant across the account plans).')
print(f'{n} files in ow-swaps/, {len(os.listdir(B))} in accounts/')
