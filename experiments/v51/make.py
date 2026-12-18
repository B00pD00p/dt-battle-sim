"""Round v51 (planned 2026-12-15): a new Otherworld with Gaia, and which sixth unit.

User (2026-12-15): "set up a test in overnight for a new otherworld team: Gaia, Kotori, Asmo (np), Spimo (np),
Loki (np), Poseidon/Faust/Gulveig/Drake with nps if available, using the current best in slot otherworld wyrmspells
and quick testing different overdrive orders, positions and artifacts against both global and tw."

Starting point: round v42's best Lupin Otherworld, Gaia for Faust (`experiments/v42/ow-swaps/o41l--gaia-for-faust.json`:
Gaia 0, Kotori 1, Asmodeus 3, Spimo 6, Lupin 7, Loki 8; +35 pts global, +15 TW over the Lupin team). Its Lupin slot is
the flex. Choices made here (stated in the README):
- NPs: Asmodeus's and Loki's on (`npOut`, user), Spimo's (on global). Flex NPs where the unit has one: Poseidon's
  Trident (`npOut`: not on global, but the team is already a forecast with Gaia and two TW NPs), Faust's Bottled
  Homunculus and Gullveig's own (global). Drake and Gaia own none.
- Builds: best known (`docs/builds.md`): Kotori Martyr (her real build), Spimo Attack Speed lines and Loki ATK lines
  ("worth doing", round v42), Faust Elementalist; the rest site defaults.
- Wyrm: nethercrypt with Agility, Reflect, Soulguard Roar, Summoning March (kept in round v47); artifacts the Lupin
  Otherworld's (Dreamcatcher, Sealed Magic Bottle, Holy Grail settled in rounds v39-v40).
- Flex slot and Overdrive: mages (Poseidon, Faust, Gullveig) take Lupin's slot 7; Drake (warrior: front or middle)
  takes slot 4. Overdrive order Spimo, Asmodeus, flex, Loki, Kotori, Gaia (the Lupin team's, flex in Lupin's place);
  Faust's and Poseidon's Overdrives off as in the user's Otherworld (round v31), Gullveig's and Drake's on.

Folders:
- flex/: the four bases plus the Lupin version as a reference (5 files), 6 seeds.
- screen/: per flex, one change at a time (2 seeds, leads only): Overdrive order (each unit first; the flex's
  Overdrive switched on / off), positions (legal moves only), artifacts (one-for-one swaps of the same size, the ones
  not settled in rounds v39-v40).

    python3 -I experiments/v51/make.py
"""
import copy, json, os

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
HERE = os.path.join(ROOT, 'experiments/v51')
SRC = 'experiments/v42/ow-swaps/o41l--gaia-for-faust.json'

FLEX = {  # hero entry, short name
    'poseidon': ({'hero': 'poseidon', 'pos': 7, 'order': 2, 'odOff': True, 'npOut': True}, 'pos'),
    'faust': ({'hero': 'faust', 'pos': 7, 'order': 2, 'odOff': True, 'subclass': 'Elementalist'}, 'fau'),
    'gullveig': ({'hero': 'gullveig', 'pos': 7, 'order': 2}, 'gul'),
    'drake': ({'hero': 'drake', 'pos': 4, 'order': 2}, 'drk'),
}
REF = {'lupin': ({'hero': 'lupin', 'pos': 7, 'order': 2}, 'lup')}

# artifacts: one-for-one swaps of the same size not settled in rounds v39-v40 (Dreamcatcher, Sealed Magic Bottle and
# Holy Grail were; the Sage's Stone lead for Zeus's Thunder didn't hold but is offered again for the new team)
ARTIFACT_SWAPS = [('golden_fleece', 'heimdalls_horn'), ('golden_fleece', 'midass_hand'),
                  ('anubis_scales', 'flame_of_olympus'), ('anubis_scales', 'traders_scepter'),
                  ('zeuss_thunder', 'sages_stone'), ('zeuss_thunder', 'dagdas_cauldron'),
                  ('cupids_arrow', 'eye_of_horus'), ('cupids_arrow', 'vajra'),
                  ('anka_rune', 'necromancers_codex'), ('spear_of_longinus', 'sword_of_damocles')]

src = json.load(open(os.path.join(ROOT, SRC)))['side']
assert [h['hero'] for h in src['heroes']] == ['kotori-itsuka', 'asmodeus', 'gaia', 'spimo', 'lupin', 'loki']
assert src['wyrm']['spells'] == ['agility_aura', 'reflect_aura', 'soulguard_roar', 'summoning_march']


def base_side(flex_entry):
    s = copy.deepcopy(src)
    hs = []
    for h in s['heroes']:
        h = dict(h)
        if h['hero'] == 'lupin':
            h = dict(flex_entry)
        elif h['hero'] == 'kotori-itsuka':
            h['subclass'] = 'Martyr'  # her real build (docs/builds.md, round v43 on)
        elif h['hero'] == 'asmodeus':
            h['npOut'] = True
        elif h['hero'] == 'loki':
            h['npOut'] = True
            h['lines'] = {'atk': 6}
        elif h['hero'] == 'spimo':
            h['lines'] = {'as': 6}
        hs.append(h)
    s['heroes'] = hs
    return s


def hero(s, name):
    return next(h for h in s['heroes'] if h['hero'] == name)


ROW = {'guardian': {0}, 'warrior': {0, 1}, 'priest': {1, 2}, 'archer': {1, 2}, 'mage': {1, 2}, 'assassin': {0, 1, 2}}
CLS = {'gaia': 'guardian', 'kotori-itsuka': 'guardian', 'asmodeus': 'warrior', 'drake': 'warrior', 'spimo': 'priest',
       'loki': 'mage', 'poseidon': 'mage', 'faust': 'mage', 'gullveig': 'mage', 'lupin': 'archer'}


def legal(s):
    pos = [h['pos'] for h in s['heroes']]
    return len(set(pos)) == len(pos) and all(h['pos'] // 3 in ROW[CLS[h['hero']]] for h in s['heroes'])


def write(folder, tid, group, s, note):
    assert legal(s), tid
    os.makedirs(folder, exist_ok=True)
    with open(os.path.join(folder, tid + '.json'), 'w') as f:
        json.dump({'id': tid, 'base': group, 'name': tid, 'notes': note, 'side': s}, f, indent=1)
        f.write('\n')


for d in ['flex', 'screen']:
    p = os.path.join(HERE, d)
    os.makedirs(p, exist_ok=True)
    for f in os.listdir(p):
        os.remove(os.path.join(p, f))

n = {'flex': 0, 'screen': 0}
for name, (entry, short) in {**FLEX, **REF}.items():
    s = base_side(entry)
    write(os.path.join(HERE, 'flex'), f'o51-{short}', f'o51-{short}', s,
          f'{SRC} with {name} for Lupin; Asmodeus / Loki NPs on, Kotori Martyr, Spimo AS lines, Loki ATK lines.')
    n['flex'] += 1
    if name in REF:
        continue
    g = f's51{short}'
    out = os.path.join(HERE, 'screen')
    write(out, f'{g}--base', g, s, f'Base of the {name} screen (= flex/o51-{short}).')
    n['screen'] += 1
    variants = []
    # Overdrive order: each unit first; flex Overdrive toggled
    for who in ['asmodeus', 'loki', name, 'kotori-itsuka', 'gaia']:
        v = copy.deepcopy(s)
        h = hero(v, who)
        h['order'] = -2
        h.pop('odOff', None)
        variants.append((f'od-{who.split("-")[0]}-first', v, f'Overdrive order: {who} first (Overdrive on).'))
    v = copy.deepcopy(s)
    h = hero(v, name)
    if h.get('odOff'):
        h.pop('odOff')
        label, txt = f'od-{name}-on', f'{name} Overdrive on (3rd).'
    else:
        h['odOff'] = True
        label, txt = f'od-{name}-off', f'{name} Overdrive off.'
    variants.append((label, v, txt))
    # positions (legal moves; base Gaia 0, Kotori 1, Asmodeus 3, Spimo 6, flex 7 / Drake 4, Loki 8)
    moves = [('pos-gaia1-kotori0', {'gaia': 1, 'kotori-itsuka': 0}),
             ('pos-gaia2', {'gaia': 2}),
             ('pos-asmodeus4', {'asmodeus': 4}) if name != 'drake' else ('pos-asmodeus5', {'asmodeus': 5}),
             ('pos-asmodeus0-gaia2', {'asmodeus': 0, 'gaia': 2}),
             ('pos-loki7', {'loki': 7, name: 8}) if name != 'drake' else ('pos-loki7', {'loki': 7}),
             ('pos-spimo7', {'spimo': 7, name: 6}) if name != 'drake' else ('pos-spimo7', {'spimo': 7}),
             (f'pos-{name}4', {name: 4}) if name != 'drake' else ('pos-drake2', {'drake': 2})]
    for label, m in moves:
        v = copy.deepcopy(s)
        for who, p in m.items():
            hero(v, who)['pos'] = p
        if not legal(v):
            print('skip illegal', g, label)
            continue
        variants.append((label, v, 'Positions: ' + ', '.join(f'{k} {p}' for k, p in m.items()) + '.'))
    # artifacts
    for old, new in ARTIFACT_SWAPS:
        v = copy.deepcopy(s)
        arts = v['wyrm']['artifacts']
        arts[arts.index(old)] = new
        variants.append((f'art-{new}-for-{old}', v, f'Artifact: {new} for {old}.'))
    for label, v, txt in variants:
        write(out, f'{g}--{label}', g, v, txt)
        n['screen'] += 1
print(n)
