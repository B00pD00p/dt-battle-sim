"""Round v50 (planned 2026-12-15): artifact loadout for the user's Green Kurumi with Kurumi at Diamond, against the
global field (teams-global/) and the TW field (teams-tw-field/), 30M.

User (2026-12-15): tests for green Kurumi's best artifact setup, against both TW and global, with his variation of the
Kurumi team, Kurumi at Diamond: Pompey, Lilith, Arachne, Atanith, Poseidon, Kurumi.

Run from the repo root: python3 -I experiments/v50/make.py
Writes base/green-d50.json, spec.json and the multi-change screen screen/ (through analysis/screen_design.py).

Base: the user's Green as in round v48 (experiments/v48/base/green-user.json: Pompey 1, Lilith 3, Arachne 4,
Poseidon 6 Overdrive off, Kurumi 7, Atanith 8; Overdrive order Kurumi, Lilith, Atanith, Pompey, Arachne; jade wyrm with
Agility Aura, Reflect Aura, Invigorating Roar, Wild Advance, kept in round v47) with Kurumi at Diamond 1 (star 19,
Divinity 1): the same team as v48's d48--base. Kurumi on her best-known build (docs/builds.md: site default,
Sharpshooter, Crit armor, Last Whisper + Eagle Warrior Portrait, Star Crystal Bow; Attack armor and ATK lines are
leads, not confirmed, so they stay out of the base). Other units on site defaults.

Current artifacts (62 of the 8x8 page's 64 cells): Spear of Longinus and Dreamcatcher (3x4); Dagda's Cauldron, Golden
Fleece, Sage's Stone (3x2); Cupid's Arrow, Eye of Horus, Elysian Cup, Vajra, Orpheus Lyre (2x2). The Elysian Cup stays
(the one UR a 30M account has). Every unused artifact a 30M global account has (quality 3-5, no commons, Golden Apple
isn't on global) is offered in one slot of the same size, so every option reads 'this artifact instead of that one'
and no combination holds an artifact twice (as round v39). Same-size swaps keep the grid's fit.
"""
import copy, json, os, subprocess, sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
HERE = os.path.join(ROOT, 'experiments/v50')

base = json.load(open(os.path.join(ROOT, 'experiments/v48/base/green-user.json')))
side = copy.deepcopy(base['side'])
for h in side['heroes']:
    if h['hero'] == 'kurumi-tokisaki':
        h['star'], h['awake'] = 19, 1
B = os.path.join(HERE, 'base')
os.makedirs(B, exist_ok=True)
with open(os.path.join(B, 'green-d50.json'), 'w') as f:
    json.dump({'id': 'green-d50', 'base': 'green-d50', 'name': "User's Green, Kurumi Diamond 1",
               'notes': "Pompey 1, Lilith 3, Arachne 4, Poseidon 6 (Overdrive off), Kurumi 7 (Diamond 1, site build), "
                        "Atanith 8; jade. Same team as round v48's d48--base.",
               'side': side}, f, indent=1)
    f.write('\n')


def swap(x, *alts):
    return [{'name': f'{x}>{a}', 'artifacts': {'drop': [x], 'add': [a]}} for a in alts]


groups = {
    # 3x4: the two unused 3x4 artifacts, one per slot
    'spear-slot': swap('spear_of_longinus', 'sea_gods_trident'),
    'dreamcatcher-slot': swap('dreamcatcher', 'sword_of_damocles'),
    # 3x2: nine unused, three per slot
    'dagda-slot': swap('dagdas_cauldron', 'holy_grail', 'anubis_scales', 'traders_scepter'),
    'fleece-slot': swap('golden_fleece', 'heimdalls_horn', 'solomons_ring', 'midass_hand'),
    'sage-slot': swap('sages_stone', 'zeuss_thunder', 'aladdins_lamp', 'flame_of_olympus'),
    # 2x2: four unused, one per slot (the Elysian Cup stays)
    'cupid-slot': swap('cupids_arrow', 'sealed_magic_bottle'),
    'horus-slot': swap('eye_of_horus', 'sun_gods_cloak'),
    'vajra-slot': swap('vajra', 'necromancers_codex'),
    'orpheus-slot': swap('orpheus_lyre', 'anka_rune'),
}
spec = {'_about': "Round v50: multi-change artifact screen of the user's Green, Kurumi Diamond 1 (make.py).",
        'base': 'experiments/v50/base/green-d50.json', 'prefix': 's50', 'variants': 120, 'seed': 50, 'tier': '30m',
        'groups': groups}
sp = os.path.join(HERE, 'spec.json')
with open(sp, 'w') as f:
    json.dump(spec, f, indent=1)
    f.write('\n')
r = subprocess.run([sys.executable, '-I', os.path.join(ROOT, 'analysis/screen_design.py'), sp,
                    os.path.join(HERE, 'screen')], cwd=ROOT, capture_output=True, text=True)
if r.returncode:
    sys.exit(r.stdout + r.stderr)
print(r.stdout.strip())
