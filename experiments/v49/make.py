"""Round v49 (planned 2026-12-15): the user's Blue Tohka, best wyrmspells in slots 3 and 4.

User (2026-12-15): "Let's check blue tohka team for best wyrmspells in slots 3 and 4 (set up in overnight)".

Round v47 tried each Arcane roar and special as one change at 6 seeds (0-5): Arcane Frenzy +7 (+-10), Arcane Legacy
+5 (+-10), Arcane Blessing +3, Blessed Roar +3, Arcane Roar +2: all unclear. Blue's wyrm casts about every 7 s
(4.96 Dragonmight a fight, none missed), so unlike the other teams its roar and special do get used. This round runs the
full grid: every Arcane roar x every Arcane special (3 x 4 = 12 files, the base among them) on fresh seeds, so a
pair that only works together (e.g. Blessed Roar's -3 s cooldown with a special that pays per Overdrive) shows up.

Slots 3 and 4 use only the wyrm's own faction (Arcane Wisdom) wyrmspells (user, 2026-12-13). Slot 1 (Agility Aura)
and slot 2 (Reflect host with Master Reduction + Shield Resistance inlaid) stay as in the base. SSR-only wyrmspells
(Blessed Roar, Arcane Legacy) run at their top quality, as in round v47.

    python3 -I experiments/v49/make.py
"""
import copy, json, os

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
HERE = os.path.join(ROOT, 'experiments/v49')
SRC = 'experiments/v34/accounts/acct-blue--base.json'  # the user's Blue (round v47's base)
ROARS = ['aether_roar', 'arcane_roar', 'blessed_roar']  # slot 3; base first
SPECIALS = ['efficiency_mastery', 'arcane_frenzy', 'arcane_blessing', 'arcane_legacy']  # slot 4; base first
SHORT = {'aether_roar': 'aether', 'arcane_roar': 'arcroar', 'blessed_roar': 'blessed',
         'efficiency_mastery': 'effmast', 'arcane_frenzy': 'frenzy', 'arcane_blessing': 'blessing',
         'arcane_legacy': 'legacy'}

base = json.load(open(os.path.join(ROOT, SRC)))['side']
assert base['wyrm']['spells'][2:] == ['aether_roar', 'efficiency_mastery'], base['wyrm']['spells']

out = os.path.join(HERE, 'blue')
os.makedirs(out, exist_ok=True)
for f in os.listdir(out):
    os.remove(os.path.join(out, f))
n = 0
for r in ROARS:
    for sp in SPECIALS:
        s = copy.deepcopy(base)
        s['wyrm']['spells'][2] = r
        s['wyrm']['spells'][3] = sp
        is_base = (r, sp) == (ROARS[0], SPECIALS[0])
        tid = 'b49--base' if is_base else f'b49--{SHORT[r]}+{SHORT[sp]}'
        note = 'Unchanged.' if is_base else f'Slot 3 {r}, slot 4 {sp}.'
        with open(os.path.join(out, tid + '.json'), 'w') as f:
            json.dump({'id': tid, 'base': 'b49', 'name': tid,
                       'notes': f'{SRC}; wyrmspells {", ".join(s["wyrm"]["spells"])}. {note}', 'side': s}, f, indent=1)
            f.write('\n')
        n += 1
print(n, 'teams')
