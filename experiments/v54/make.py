"""Round v54 (planned 2026-12-18): Vivian in the user's Blue Tohka, on the blue (nymph) and the gold (heavenglow) wyrm.

User (2026-12-18): "Let's look into trying out vivi on the tohka team. When positioning her bear in mind that she needs to
latch on to the carry (check to make sure she's in the right position to do this with tohka or xuan wu ...). We may
also need to try the team in sanctum/light as well as blue for this test."

How Vivian picks her host (data, checked 2026-12-18, docs/mechanics-notes.md "Vivian"): at creation (40 ms) PSkill
26041002 marks (buff 26041305) the ally HERO with the highest in-battle ATK inside a 10 x 0.5 box centred on her along
the battle axis (select 26041101, filter 25), i.e. in her own lane (same `pos % 3`), in front of or behind her. Her
possession (ASkill 26041001, conditioned on the mark in that box) then jumps onto the marked ally at about 1.8-2.4 s
and re-latches the same ally later. Probe (`sim/vivian_latch_probe.mjs`, 12 fights each, both sides): lane 1 with
Xuan Wu 1 and Tohka 4 -> Tohka every time (her ATK is higher); Tohka moved to 3 -> Xuan Wu every time.

Lineups (base = the user's Blue, `experiments/v49/blue/b49--aether+frenzy.json`: Azure Dragon 0, Xuan Wu 1, Tohka 4,
Artemis 6, Scheherazade 7, Ophelia 8):
  base   unchanged
  vsch   Vivian for Scheherazade (slot 7, her Overdrive slot)            -> latches Tohka
  voph   Vivian for Ophelia: Vivian 7, Scheherazade to 8 (Ophelia's slot in the Overdrive order) -> latches Tohka
  vxw    Vivian for Scheherazade at 4, Tohka to 3                        -> latches Xuan Wu (on the user's tank build)
Wyrms (slots 1-2 unchanged: Agility Aura, Reflect host with its inlays):
  nymph  Aether Roar + Arcane Frenzy (the user's default)
  gold   heavenglow, every Sanctum Glory roar x special: Holy Shield Roar / Rallying Roar x Radiant Smite / Holy Light
         Shield Bash (faction's own wyrmspells only, user 2026-12-13)
4 x 5 = 20 files. Vivian on site defaults with her own NP (Divinity 3, lowest rank).

    python3 -I experiments/v54/make.py
"""
import copy, json, os

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
HERE = os.path.join(ROOT, 'experiments/v54')
SRC = 'experiments/v49/blue/b49--aether+frenzy.json'
base = json.load(open(os.path.join(ROOT, SRC)))['side']
assert [(h['hero'], h['pos']) for h in base['heroes']] == [('tohka-yatogami', 4), ('xuanwu', 1), ('azure-dragon', 0), ('artemis', 6), ('scheherazade', 7), ('ophelia', 8)]
assert base['wyrm']['id'] == 'nymph_dragon' and base['wyrm']['spells'][2:] == ['aether_roar', 'arcane_frenzy']
order = {h['hero']: h['order'] for h in base['heroes']}

LINEUPS = {
    'base': ({}, None),
    'vsch': ({'scheherazade': None}, {'hero': 'vivian', 'pos': 7, 'order': order['scheherazade']}),
    'voph': ({'ophelia': None, 'scheherazade': {'pos': 8}}, {'hero': 'vivian', 'pos': 7, 'order': order['ophelia']}),
    'vxw': ({'scheherazade': None, 'tohka-yatogami': {'pos': 3}}, {'hero': 'vivian', 'pos': 4, 'order': order['scheherazade']}),
}
WYRMS = {
    'nymph': ('nymph_dragon', ['aether_roar', 'arcane_frenzy']),
    'gold-shield-smite': ('heavenglow_dragon', ['holy_shield_roar', 'radiant_smite']),
    'gold-shield-bash': ('heavenglow_dragon', ['holy_shield_roar', 'holy_light_shield_bash']),
    'gold-rally-smite': ('heavenglow_dragon', ['rallying_roar', 'radiant_smite']),
    'gold-rally-bash': ('heavenglow_dragon', ['rallying_roar', 'holy_light_shield_bash']),
}
ROW = {'guardian': {0}, 'warrior': {0, 1}, 'priest': {1, 2}, 'archer': {1, 2}}
CLS = {'azure-dragon': 'warrior', 'xuanwu': 'guardian', 'tohka-yatogami': 'warrior', 'artemis': 'archer',
       'scheherazade': 'priest', 'ophelia': 'priest', 'vivian': 'priest'}

out = os.path.join(HERE, 'teams')
os.makedirs(out, exist_ok=True)
for f in os.listdir(out):
    os.remove(os.path.join(out, f))
n = 0
for ln, (changes, add) in LINEUPS.items():
    for wn, (wid, spells) in WYRMS.items():
        s = copy.deepcopy(base)
        hs = []
        for h in s['heroes']:
            if h['hero'] in changes:
                if changes[h['hero']] is None:
                    continue
                h = {**h, **changes[h['hero']]}
            hs.append(h)
        if add:
            hs.append(dict(add))
        s['heroes'] = hs
        s['wyrm']['id'] = wid
        s['wyrm']['spells'] = s['wyrm']['spells'][:2] + spells
        pos = [h['pos'] for h in hs]
        assert len(set(pos)) == len(pos) and all(h['pos'] // 3 in ROW[CLS[h['hero']]] for h in hs), (ln, wn)
        tid = f'v54-{ln}-{wn}'
        with open(os.path.join(out, tid + '.json'), 'w') as f:
            json.dump({'id': tid, 'base': 'v54', 'name': tid, 'notes': f'{SRC}; lineup {ln}, wyrm {wn}.', 'side': s}, f, indent=1)
            f.write('\n')
        n += 1
print(n, 'teams')
