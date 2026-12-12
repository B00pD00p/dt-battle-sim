"""Round v36 (planned 2026-12-11): rerun the Tohka, Green and Hera results on the 2026-12-11 site data.

User request: "We don't have to rerun all tohka results but the ones you mentioned would be good." The site update
(docs/mechanics-notes.md, "Site update 2026-12-11") changed Tohka's kit (Twin Slash shred -40 flat -> -40% armor,
barrier placement, saves), gave Hera's faction allies a debuff cleanse and changed Xuan Wu, Hypnos and Hel. A cloud
first look had Blue Tohka slipping against Green (4-8 seeds, not settled).

Run from the repo root: python3 -I experiments/v36/make.py   (writes blue/, opp/, green/, hera/)

The team files are copies of earlier rounds' files, renamed so their results don't mix with the old rows:
- blue/: global Blue Tohka as in teams-global (Tohka slot 0) and the round v29 lead (Tohka slot 4, Azure Dragon
  slot 0, artifact loadout, Shield Resistance inlay, Xuan Wu lines; experiments/v30/opp-blue). Both have base
  "blue-tohka", so neither plays the field's own Blue.
- opp/: that lead Blue alone, as the opponent for green/.
- green/: round v30's Green against the lead Blue: base, Caesar to slot 2 + Atanith, Caesar to slot 2 + Hitomi
  (the global-legal leads; Erato and Ares aren't on global).
- hera/: the user's Otherworld with Lupin (round v34 base) and its two Hera leads (for Loki, for Asmodeus).
"""
import copy, json, os

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
HERE = os.path.join(ROOT, 'experiments/v36')


def load(p):
    return json.load(open(os.path.join(ROOT, p)))


def write(folder, tid, src, base, note):
    out = os.path.join(HERE, folder)
    os.makedirs(out, exist_ok=True)
    t = load(src)
    team = {'id': tid, 'base': base, 'name': tid, 'notes': f'{note} Copied from {src}.', 'side': copy.deepcopy(t['side'])}
    if base is None:
        del team['base']
    if 'pool' in t:
        team['pool'] = t['pool']
    with open(os.path.join(out, tid + '.json'), 'w') as f:
        json.dump(team, f, indent=1)
        f.write('\n')


for folder in ('blue', 'opp', 'green', 'hera'):
    d = os.path.join(HERE, folder)
    for f in os.listdir(d) if os.path.isdir(d) else []:
        if f.endswith('.json'):
            os.remove(os.path.join(d, f))

write('blue', 'blue36--field', 'teams-global/blue-tohka.json', 'blue-tohka', 'Global Blue Tohka as in the field (Tohka slot 0).')
write('blue', 'blue36--lead', 'experiments/v30/opp-blue/blue-tohka.json', 'blue-tohka',
      'Round v29 lead: Tohka slot 4, Azure Dragon slot 0, artifact loadout, Shield Resistance inlay, Xuan Wu lines.')
write('opp', 'blue36-opp', 'experiments/v30/opp-blue/blue-tohka.json', None, 'The round v29 lead Blue, opponent for green/.')
for src, tid, note in [('t30--base', 'green36--base', 'Global Green Kurumi (round v30 base).'),
                       ('t30--caesar2+atanith', 'green36--caesar2+atanith', 'Caesar to slot 2, Atanith for Chiron (round v30: +1.19 vs the lead Blue).'),
                       ('t30--caesar2+hitomi', 'green36--caesar2+hitomi', 'Caesar to slot 2, Hitomi (round v30 stack).')]:
    write('green', tid, f'experiments/v30/stack2/{src}.json', 'green36', note)
for src, tid, note in [('ow34--base', 'ow36--base', "User's Otherworld with Lupin (round v34 base)."),
                       ('ow34--hera-for-loki', 'ow36--hera-for-loki', 'Hera for Loki (round v34: +0.42, fresh seeds +0.35 vs the global field).'),
                       ('ow34--hera-for-asmodeus', 'ow36--hera-for-asmodeus', 'Hera for Asmodeus (round v34: +0.25, fresh seeds +0.31).')]:
    write('hera', tid, f'experiments/v34/ow-swaps/{src}.json', 'ow36', note)
print(sum(len([f for f in os.listdir(os.path.join(HERE, d)) if f.endswith('.json')]) for d in ('blue', 'opp', 'green', 'hera')), 'teams')
