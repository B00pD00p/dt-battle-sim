"""Round v39 (planned 2026-12-12): TW unit swaps for the user's Dark; artifacts, wyrmspells and Overdrive order for the
user's Dark; artifacts for the user's Otherworld. 30M, 2026-12-11 site data.

Run from the repo root: python3 -I experiments/v39/make.py
Writes base/, swaps-now/, swaps-future/, spec-dark.json, spec-ow.json, then the two screens (screen-dark/, screen-ow/)
through analysis/screen_design.py.

A. One-unit swaps (one at a time: multi-change screens miss interactions between unit swaps, rounds v27 / v30) into the
   user's Dark today (Pompey, Crassus, Arachne, Lilith, Atanith, Poseidon) and with Gaia + Hypnos (the planned version).
   Candidates: the TW-side units the simulator data has that the user's other teams don't use and that aren't Dead or
   Alive collab or SSR: Gaia and Hypnos (today's base only), Galahad, Drake, Hercules, D'Artagnan, Erato, Zeus,
   Catherine (Yekaterina), Hera; and Urd (dtwiki: not on global; the repo's global field uses her; to check with the
   user). Hera is also the Otherworld's best TW lead (round v34), so she can't go to both teams. Placement as round v34:
   the unit's slot when its class may stand there, otherwise a free legal slot (same column, nearest row); Pompey's /
   Gaia's front slot only takes guardians, warriors and assassins. The candidate takes the unit's Overdrive position,
   Overdrive on, site build with its own NP if it has one.
B. Multi-change screen of the user's Dark (today's units): defense aura (host and second inlay), roar, special, Overdrive
   order (Arachne stays last, user 2026-12-08) and each artifact slot against same-size alternatives; each unused
   artifact is offered in one slot only, so an option reads as 'this artifact instead of that one'.
C. Multi-change screen of the user's Otherworld (Lupin version, round v34's base): each artifact slot against same-size
   alternatives (its wyrmspells were screened in round v31).
Artifacts: quality 3-6 and the Elysian Cup (the one UR a 30M account has); no commons; Golden Apple isn't on global.
Wyrmspells: Purging Roar and Punishing Frenzy aren't on dtwiki (not in the live game), so they're left out.
"""
import copy, json, os, subprocess, sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
HERE = os.path.join(ROOT, 'experiments/v39')
CLS = json.load(open(os.path.join(ROOT, 'analysis/hero-classes.json')))
CLS = {s: k for k, l in CLS.items() if not k.startswith('_') for s in l}
ROWS = {'guardian': [0], 'warrior': [0, 1], 'assassin': [0, 1, 2], 'priest': [1, 2], 'archer': [1, 2], 'mage': [1, 2]}
TW = ['galahad', 'drake', 'hercules', 'dartagnan', 'erato', 'zeus', 'catherine', 'hera', 'urd']


def load(p):
    return json.load(open(os.path.join(ROOT, p)))['side']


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
    s = copy.deepcopy(side)
    heroes = s['heroes']
    i = next(i for i, h in enumerate(heroes) if h['hero'] == out)
    old = heroes[i]
    p, rows = old['pos'], ROWS[CLS[cand]]
    if p // 3 not in rows:
        if p // 3 == 0:
            return None  # the tank slot: no squishy in front
        used = {h['pos'] for j, h in enumerate(heroes) if j != i}
        free = sorted((q for q in range(9) if q not in used and q // 3 in rows),
                      key=lambda q: (q % 3 != p % 3, abs(q // 3 - p // 3), q))
        p = free[0]
    heroes[i] = {'hero': cand, 'pos': p, 'order': old.get('order', 5)}
    return s


# ---- bases
dark = load('experiments/v35/teams/dark35--now.json')
dark_future = load('experiments/v35/teams/dark35--future.json')
ow = load('experiments/v34/ow-swaps/ow34--base.json')
B = os.path.join(HERE, 'base')
clean(B)
write(B, 'dark39-user', copy.deepcopy(dark), "User's Dark today: Pompey, Crassus, Arachne, Lilith, Atanith, Poseidon (shadowbane; the field Dark's loadout).")
write(B, 'ow39-lupin', copy.deepcopy(ow), "User's Otherworld with Lupin (round v34 base).")

# ---- A. unit swaps
counts = {}
for folder, base, tag, cands in [('swaps-now', dark, 'd39n', ['gaia', 'hypnos'] + TW), ('swaps-future', dark_future, 'd39f', TW)]:
    F = os.path.join(HERE, folder)
    clean(F)
    write(F, f'{tag}--base', copy.deepcopy(base), f'{folder} base.', base=tag)
    for out in [h['hero'] for h in base['heroes']]:
        for c in cands:
            s = place(base, out, c)
            if s is None:
                continue
            pos = next(h['pos'] for h in s['heroes'] if h['hero'] == c)
            write(F, f'{tag}--{c}-for-{out}', s, f'{c} for {out}, at pos {pos}.', base=tag)
    counts[folder] = len(os.listdir(F))

# ---- B / C. multi-change screens
AG = ['brutality_aura', 'crit_aura', 'swiftstorm_aura', 'master_damage_boost_aura']


def sub(host, second):
    return {'account': {'subSpells': {'agility_aura': AG, host: ['master_damage_reduction_aura', second]}}}


def swap(x, *alts):
    return [{'name': f'{x}>{"+".join(a) if isinstance(a, tuple) else a}', 'artifacts': {'drop': [x], 'add': list(a) if isinstance(a, tuple) else [a]}} for a in alts]


dark_groups = {
    'defense-aura': [
        {'name': 'reflect+shield-res', **sub('reflect_aura', 'shield_resistance_aura')},
        {'name': 'reflect+crit-resist', **sub('reflect_aura', 'crit_resist_aura')},
        {'name': 'drain-host', 'spells': {'1': 'drain_aura'}, **sub('drain_aura', 'reflect_aura')},
        {'name': 'physres-host+drain', 'spells': {'1': 'physical_resistance_aura'}, **sub('physical_resistance_aura', 'drain_aura')},
        {'name': 'magicblock-host+drain', 'spells': {'1': 'magic_block_aura'}, **sub('magic_block_aura', 'drain_aura')},
    ],
    'roar': [{'name': r, 'spells': {'2': r}} for r in ['dominating_roar', 'temporal_roar', 'mana_roar', 'pulsing_roar', 'pactbound_roar']],
    'special': [{'name': x, 'spells': {'3': x}} for x in ['costly_bane', 'prey_on_the_weak', 'disruptive_exhaustion']],
    'od-order': [{'name': f'{u}-first', 'hero': {u: {'order': -1}}} for u in ['crassus', 'atanith', 'pompey', 'poseidon']]
                + [{'name': 'poseidon-od-off', 'hero': {'poseidon': {'odOff': True}}}],
    # each alternative is offered in one slot only, so no combination can hold an artifact twice
    'heimdall-slot': swap('heimdalls_horn', 'golden_fleece', 'zeuss_thunder'),
    'solomon-slot': swap('solomons_ring', 'sages_stone', 'aladdins_lamp'),
    'midas-slot': swap('midass_hand', 'flame_of_olympus', 'traders_scepter'),
    'grail-slot': swap('holy_grail', 'anubis_scales', 'dagdas_cauldron'),
    'codex-slot': swap('necromancers_codex', 'vajra', 'cupids_arrow'),
    'horus-slot': swap('eye_of_horus', 'sealed_magic_bottle', 'sun_gods_cloak'),
    'orpheus-slot': swap('orpheus_lyre', 'anka_rune'),
    'spear-slot': swap('spear_of_longinus', 'sword_of_damocles'),
    'trident-slot': swap('sea_gods_trident', 'dreamcatcher'),
}
ow_groups = {
    # each alternative is offered in one slot only, so no combination can hold an artifact twice
    'fleece-slot': swap('golden_fleece', 'heimdalls_horn', 'midass_hand'),
    'anubis-slot': swap('anubis_scales', 'flame_of_olympus', 'traders_scepter'),
    'zeus-slot': swap('zeuss_thunder', 'sages_stone', 'dagdas_cauldron'),
    'grail-slot': swap('holy_grail', 'aladdins_lamp', 'solomons_ring'),
    'cupid-slot': swap('cupids_arrow', 'eye_of_horus', 'vajra'),
    'bottle-slot': swap('sealed_magic_bottle', 'sun_gods_cloak', 'orpheus_lyre'),
    'anka-slot': swap('anka_rune', 'necromancers_codex'),
    'spear-slot': swap('spear_of_longinus', 'sword_of_damocles'),
    'dreamcatcher-slot': swap('dreamcatcher', 'sea_gods_trident'),
}
for name, base_file, prefix, groups in [('dark', 'experiments/v39/base/dark39-user.json', 's39d', dark_groups),
                                        ('ow', 'experiments/v39/base/ow39-lupin.json', 's39o', ow_groups)]:
    spec = {'_about': f"Round v39: multi-change screen of the user's {'Dark' if name == 'dark' else 'Otherworld'} (make.py).",
            'base': base_file, 'prefix': prefix, 'variants': 120, 'seed': 39, 'tier': '30m', 'groups': groups}
    sp = os.path.join(HERE, f'spec-{name}.json')
    with open(sp, 'w') as f:
        json.dump(spec, f, indent=1); f.write('\n')
    out = os.path.join(HERE, f'screen-{name}')
    r = subprocess.run([sys.executable, '-I', os.path.join(ROOT, 'analysis/screen_design.py'), sp, out], cwd=ROOT,
                       capture_output=True, text=True)
    if r.returncode:
        sys.exit(r.stdout + r.stderr)
    counts[f'screen-{name}'] = len([f for f in os.listdir(out) if f.endswith('.json')])
print(counts)
