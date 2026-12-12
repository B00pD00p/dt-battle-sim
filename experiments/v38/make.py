"""Round v38 (2026-12-12, cloud check): the user's Green Kurumi alternative with a Red 1 Kurumi, on the jade (green)
vs the shadowbane (dark) wyrm.

User: "I want to look at the alternative green kurumi team to dark with only red 1 kurumi. Also compare its performance
in green vs dark dragon."

The Green Kurumi alternative (round v34 / v35): the user's units only, Pompey, Lilith, Arachne, Kurumi (Star Crystal
Bow), Poseidon, Chiron, in place of the user's Dark. Red 1 = star 13, Divinity 0 (Divinity needs Diamond, user
2026-12-09; same as round v26). On the dark wyrm the wyrmspells follow the wyrm's faction (faction-locked, user): the
user's Dark spells (Agility Aura, Reflect Aura, Punishing Roar, Ultimate Punishment) replace Green's (Agility Aura,
Reflect Aura, Invigorating Roar, Wild Advance); the artifacts stay Green's, so only the wyrm and its spells change.

Teams (experiments/v38/teams/), each its own group so none is skipped against the global field:
  green38--jade-red1     Red 1 Kurumi, jade wyrm           (the question)
  green38--dark-red1     Red 1 Kurumi, shadowbane wyrm     (the question)
  green38--jade-diamond  Diamond Kurumi, jade wyrm         (reference: round v35's green35--kurumi, what Red 1 costs)
  dark38--now            the user's current Dark           (reference: the team it would replace)

Run from the repo root: python3 -I experiments/v38/make.py
Battles (cloud): node sim/league.mjs compare experiments/v38/teams --field teams-global --tier 30m --seeds 12
"""
import copy, json, os

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(ROOT, 'experiments/v38/teams')
GREEN = 'experiments/v35/teams/green35--kurumi.json'
DARK = 'experiments/v35/teams/dark35--now.json'
RED1 = {'star': 13, 'awake': 0}


def load(p):
    return json.load(open(os.path.join(ROOT, p)))


def write(tid, base, notes, side):
    with open(os.path.join(OUT, tid + '.json'), 'w') as f:
        json.dump({'id': tid, 'base': base, 'name': tid, 'notes': notes, 'side': side}, f, indent=1)
        f.write('\n')


os.makedirs(OUT, exist_ok=True)
for f in os.listdir(OUT):
    if f.endswith('.json'):
        os.remove(os.path.join(OUT, f))
green, dark = load(GREEN)['side'], load(DARK)['side']


def red1(side):
    s = copy.deepcopy(side)
    k = [h for h in s['heroes'] if h['hero'] == 'kurumi-tokisaki']
    assert len(k) == 1
    k[0].update(RED1)
    return s


s = red1(green)
write('green38--jade-red1', 'green38-jade-red1', f'Green Kurumi from the user\'s units, Kurumi Red 1 (star 13, Divinity 0), jade wyrm. From {GREEN}.', s)
s = red1(green)
s['wyrm'] = dict(copy.deepcopy(s['wyrm']), id=dark['wyrm']['id'], spells=copy.deepcopy(dark['wyrm']['spells']))
write('green38--dark-red1', 'green38-dark-red1', f'Green Kurumi from the user\'s units, Kurumi Red 1, on the shadowbane wyrm with the user\'s Dark wyrmspells; Green\'s artifacts. From {GREEN}, {DARK}.', s)
write('green38--jade-diamond', 'green38-jade-diamond', f'Reference: Green Kurumi from the user\'s units, Kurumi Diamond, jade wyrm (round v35). From {GREEN}.', copy.deepcopy(green))
write('dark38--now', 'dark38-now', f'Reference: the user\'s current Dark (Pompey, Crassus, Arachne, Lilith, Atanith, Poseidon). From {DARK}.', copy.deepcopy(dark))
print(len(os.listdir(OUT)), 'teams')
