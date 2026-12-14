"""Round v42 (planned 2026-12-13): fresh seeds for round v41's leads, where Gaia should go, gear on the future Dark.

Run from the repo root after `python3 -I tools/pack_results.py unpack`: python3 -I experiments/v42/make.py

User (2026-12-13): queue the confirmations, the Gaia account plans, and a gear screen on the Gaia + Hypnos Dark
(today's Dark loses ~96%, which squeezes its screen). Win rate is blunt for gear (user), so gear leads also get
drills: each unit's own damage / healing against the practice dummy, where a few % shows (sim/README.md, Drills).

A. ow-swaps/: copies of round v41's Otherworld swap leads with the same ids, run on seeds 2-7 only
   (`--first-seed 2`): every battle new. Lupin OW: Gaia for Kotori / Faust / Asmodeus / Lupin, Hypnos for Loki.
   Hera OW: Urd for Asmodeus / Faust / Kotori / Lupin, Catherine for Asmodeus, Gaia for Kotori.
B. plans/: where Gaia goes once she and Hypnos are out (TW-meta forecast: Crassus's and Lilith's NPs on, user
   2026-12-12). Plan A (now planned): Dark with Gaia + Hypnos, Lupin OW. Plan B: Dark with Hypnos only (Pompey
   stays), Lupin OW with Gaia for Kotori. Account result = Dark change + OW change. 8 seeds, both fields.
C. confirm-ow-gear/: the Otherworld screen's substat / gear leads one at a time and together (screen_confirm), 8 seeds.
D. drills/: offense drills (30 s against the dummy, 60 seeds) for the gear leads of both teams.
E. screen-dark-future/: gear, subclass, relic and substat screen of the Gaia + Hypnos Dark (240 combinations,
   2 seeds, global field), as round v41's.
F. kotori/ (user, 2026-12-13): Kotori on Lionheart Knight (ATK +8%, PDEF +16%; a control she applies also cuts the
   target's ATK 21% for 10 s) against her real build (Martyr: HP armor, Invincible Meow-Meow Fist, Spirit Turtle
   Talisman, Star Crystal Greathammer) in the Lupin Otherworld; Guardian (what rounds v33-v41 ran) for reference.
   8 seeds, both fields, plus a defense drill (her survival against the global Green and Otherworld, 40 seeds).
G. wyrmspells/: every Dark-only roar x Dark-only special (user, 2026-12-13: slots 3 and 4 test the faction's own
   wyrmspells, and all of them): roars Punishing, Dominating, Temporal, Purging; specials Ultimate Punishment, Costly
   Bane, Prey on the Weak, Disruptive Exhaustion, Punishing Frenzy. 20 combinations in both Dark versions, 6 new seeds
   (round v41 ran 12 of them on 3 seeds and left out Purging Roar and Punishing Frenzy).
H. drills/crassus-position.json (written by hand, 2026-12-13): Crassus in slot 3 vs the back row, with and without Eye
   of Horus (middle row only) and Holy Grail (back-row Overdrive cost 4+ -1), to see why round v41's back-row moves
   didn't gain.
"""
import copy, json, os, shutil, subprocess, sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
HERE = os.path.join(ROOT, 'experiments/v42')
run = lambda *a: subprocess.run([sys.executable, '-I', *a], cwd=ROOT, check=True)


def clean(folder):
    os.makedirs(folder, exist_ok=True)
    for f in os.listdir(folder):
        if f.endswith('.json'):
            os.remove(os.path.join(folder, f))


def write(folder, tid, side, note, base):
    with open(os.path.join(folder, tid + '.json'), 'w') as f:
        json.dump({'id': tid, 'base': base, 'name': tid, 'notes': note, 'side': side}, f, indent=1)
        f.write('\n')


n = {}
# ---- A. Otherworld swap leads, fresh seeds
A = os.path.join(HERE, 'ow-swaps'); clean(A)
V41 = os.path.join(ROOT, 'experiments/v41/ow-swaps')
for i in ['o41l--base'] + [f'o41l--gaia-for-{x}' for x in ['kotori', 'faust', 'asmodeus', 'lupin']] + ['o41l--hypnos-for-loki',
          'o41h--base'] + [f'o41h--urd-for-{x}' for x in ['asmodeus', 'faust', 'kotori', 'lupin']] + ['o41h--catherine-for-asmodeus', 'o41h--gaia-for-kotori']:
    shutil.copy(os.path.join(V41, i + '.json'), A)
n['ow-swaps'] = len(os.listdir(A))

# ---- B. Gaia account plans (future: Gaia and Hypnos out; Crassus's / Lilith's NPs on, as in the future Dark)
B = os.path.join(HERE, 'plans'); clean(B)
dark_a = json.load(open(os.path.join(ROOT, 'experiments/v40/swaps-future/d39f--base.json')))['side']
dark_b = copy.deepcopy(dark_a)
for h in dark_b['heroes']:
    if h['hero'] == 'gaia':
        h['hero'] = 'pompey'  # Pompey back in Gaia's slot (front, Overdrive order kept)
ow_a = json.load(open(os.path.join(V41, 'o41l--base.json')))['side']
ow_b = json.load(open(os.path.join(V41, 'o41l--gaia-for-kotori.json')))['side']
write(B, 'p42d--base', dark_a, 'Plan A Dark: Gaia + Hypnos (round v39 future Dark).', 'p42d')
write(B, 'p42d--pompey-for-gaia', dark_b, 'Plan B Dark: Hypnos only, Pompey stays (Gaia goes to the Otherworld).', 'p42d')
write(B, 'p42o--base', ow_a, 'Plan A Otherworld: Lupin version (round v39).', 'p42o')
write(B, 'p42o--gaia-for-kotori', ow_b, 'Plan B Otherworld: Gaia for Kotori.', 'p42o')
n['plans'] = len(os.listdir(B))

# ---- C. Otherworld gear leads (round v41 screen), one at a time and together
run('analysis/screen_confirm.py', 'results/v41-screen-ow.jsonl', 'experiments/v41/screen-ow', 'experiments/v42/confirm-ow-gear',
    '--top', '4', '--min-t', '2', '--also', 'loki-lines=loki-lines-as', '--also', 'loki-lines=loki-lines-haste')
n['confirm-ow-gear'] = len([f for f in os.listdir(os.path.join(HERE, 'confirm-ow-gear')) if f.endswith('.json')])

# ---- D. drills: each lead's effect on the units' own output (30 s against the practice dummy)
D = os.path.join(HERE, 'drills'); os.makedirs(D, exist_ok=True)
lines = lambda h, k: {'name': f'{h}-lines-{k}', 'set': {f'{h}.lines': {k: 6}}}
ow_drill = {'tier': '30m', 'mode': 'offense', 'seconds': 30, 'team': 'experiments/v41/ow-swaps/o41l--base.json', 'windows': [10, 20, 30],
            'variants': [lines('spimo', 'as'), lines('spimo', 'haste'),
                         {'name': 'spimo-mana+mana', 'set': {'spimo.gear': {'weapon': "Mana's Tide", 'accessory': "Mana's Tear"}}},
                         lines('loki', 'atk'), lines('loki', 'as'), lines('loki', 'haste'), lines('loki', 'crit'),
                         lines('lupin', 'critdmg'), lines('lupin', 'crit'), lines('faust', 'as'),
                         lines('asmodeus', 'haste'), lines('asmodeus', 'atk'),
                         {'name': 'asmodeus-lord', 'set': {'asmodeus.subclass': 'Lord'}}]}
dark_drill = {'tier': '30m', 'mode': 'offense', 'seconds': 30, 'team': 'experiments/v40/swaps-future/d39f--base.json', 'windows': [10, 20, 30],
              'variants': [{'name': f'crassus-{s.lower().replace(" ", "-")}', 'set': {'crassus.subclass': s}}
                           for s in ['Grand Archmage', 'Rune Mage', 'Elementalist', 'Astrologer']]
              + [{'name': f'arachne-{s.lower().replace(" ", "-")}', 'set': {'arachne.subclass': s}} for s in ['Grand Archmage', 'Elementalist']]
              + [{'name': 'poseidon-grand-archmage', 'set': {'poseidon.subclass': 'Grand Archmage'}},
                 lines('poseidon', 'atk'), lines('poseidon', 'haste'), lines('lilith', 'atk'), lines('lilith', 'critdmg'),
                 lines('arachne', 'hp'), lines('arachne', 'atk'), lines('crassus', 'crit')]}
for name, spec in [('ow-offense', ow_drill), ('dark-future-offense', dark_drill)]:
    with open(os.path.join(D, name + '.json'), 'w') as f:
        json.dump(spec, f, indent=1); f.write('\n')
n['drills'] = len(ow_drill['variants']) + len(dark_drill['variants']) + 2


# ---- E. gear screen on the Gaia + Hypnos Dark (as round v41 D)
def opt(name, hero, **fields):
    return {'name': name, 'hero': {hero: fields}}


def armor(h, *sets):
    return [opt(f'{h}-{x.lower().replace(" ", "-")}', h, gear={'armor': x}) for x in sets]


def wa(h, *pairs):
    out = []
    for w, a in pairs:
        g = {k: v for k, v in (('weapon', w), ('accessory', a)) if v}
        tag = '+'.join(x.split()[0].lower().replace("'s", '') for x in (w, a) if x)
        out.append(opt(f'{h}-{tag}', h, gear=g))
    return out


def relic(h, *ids):
    return [opt(f'{h}-{x}', h, np={'id': x}) for x in ids]


def sub(h, *names):
    return [opt(f'{h}-{x.lower().replace(" ", "-")}', h, subclass=x) for x in names]


def lines6(h, *kinds):
    return [opt(f'{h}-lines-{k}', h, lines={k: 6}) for k in kinds]


LW, EAG, TOUCH, HOLY, SEAL = 'Last Whisper', 'Eagle Warrior Portrait', 'Touch of the Undying Flame', 'Infinite Holy Sword', 'Dragonblood Seal'
ARC, MANA = ('Tome of Stars', 'Starlight Magisterium'), ("Mana's Tide", "Mana's Tear")
groups = {
    # Gaia (guardian; site default HP armor, Tome + Starlight, Elven Greatshield) and Hypnos (priest; Haste armor,
    # Tome + Starlight, Star Crystal Greathammer): neither has an NP, so relics are screened.
    'gaia-armor': armor('gaia', 'Magic Defense', 'Physical Defense', 'Block'),
    'gaia-acc': wa('gaia', (None, 'Spirit Turtle Talisman'), (None, 'Ancient Dragon Scale'), (None, 'Magic Mirror of the Soul')),
    'gaia-relic': relic('gaia', 'star_crystal_spear', 'dwarven_warhammer', 'sword_of_the_elf_king'),
    'gaia-sub': sub('gaia', 'Templar', 'Lionheart Knight', 'Guardian', 'Avenger'),
    'gaia-lines': lines6('gaia', 'hp', 'mdef', 'pdef', 'block', 'critres'),
    'hypnos-armor': armor('hypnos', 'HP', 'Magic Defense', 'Healing'),
    'hypnos-wa': wa('hypnos', MANA, (TOUCH, EAG)),
    'hypnos-relic': relic('hypnos', 'star_crystal_greatsword', 'elven_greatshield', 'dwarven_codex'),
    'hypnos-sub': sub('hypnos', 'High Priest', 'Bishop', 'Executor', 'Divine Officer'),
    'hypnos-lines': lines6('hypnos', 'hp', 'haste', 'mdef', 'critres'),
    # Crassus and Lilith keep their NPs here (TW-meta forecast), so no relic groups for them.
    'crassus-armor': armor('crassus', 'Crit', 'Crit Damage', 'Attack'),
    'crassus-wa': wa('crassus', (LW, EAG), (HOLY, EAG), ARC, (TOUCH, SEAL)),
    'crassus-sub': sub('crassus', 'Elementalist', 'Astrologer', 'Grand Archmage', 'Rune Mage'),
    'crassus-lines': lines6('crassus', 'crit', 'critdmg', 'atk', 'haste', 'as', 'hp'),
    'arachne-armor': armor('arachne', 'Crit', 'Crit Damage', 'Attack'),
    'arachne-wa': wa('arachne', (LW, EAG), (HOLY, EAG), ARC),
    'arachne-relic': relic('arachne', 'star_crystal_bow', 'star_crystal_greathammer', 'dwarven_codex'),
    'arachne-sub': sub('arachne', 'Elementalist', 'Grand Archmage', 'Rune Mage', 'Potion Master'),
    'arachne-lines': lines6('arachne', 'crit', 'critdmg', 'atk', 'haste', 'hp'),
    'lilith-armor': armor('lilith', 'Crit', 'Crit Damage', 'Attack'),
    'lilith-wa': wa('lilith', (TOUCH, EAG), (LW, EAG), (HOLY, EAG)),
    'lilith-sub': sub('lilith', 'Masked Thief', 'Executioner', 'Shadow Dancer', 'Outlaw'),
    'lilith-lines': lines6('lilith', 'crit', 'critdmg', 'atk', 'haste', 'hp'),
    'poseidon-armor': armor('poseidon', 'Crit Damage', 'Crit', 'Haste'),
    'poseidon-wa': wa('poseidon', (TOUCH, EAG), ARC, (LW, EAG)),
    'poseidon-relic': relic('poseidon', 'star_crystal_greathammer', 'star_crystal_bow', 'dwarven_codex'),
    'poseidon-sub': sub('poseidon', 'Astrologer', 'Grand Archmage', 'Rune Mage'),
    'poseidon-lines': lines6('poseidon', 'crit', 'critdmg', 'atk', 'haste', 'hp'),
}
spec = {'_about': "Round v42 E: gear, subclass, relic and substat screen of the Gaia + Hypnos Dark (make.py).",
        'base': 'experiments/v40/swaps-future/d39f--base.json', 'prefix': 's42f', 'variants': 240, 'seed': 42, 'tier': '30m',
        'groups': groups}
sp = os.path.join(HERE, 'spec-dark-future.json')
with open(sp, 'w') as f:
    json.dump(spec, f, indent=1); f.write('\n')
run('analysis/screen_design.py', sp, os.path.join(HERE, 'screen-dark-future'))
n['screen-dark-future'] = len([f for f in os.listdir(os.path.join(HERE, 'screen-dark-future')) if f.endswith('.json')])

# ---- F. Kotori's subclass (base: her real build, Martyr)
F = os.path.join(HERE, 'kotori'); clean(F)
ow_m = json.loads(json.dumps(ow_a))
for h in ow_m['heroes']:
    if h['hero'] == 'kotori-itsuka':
        h['subclass'] = 'Martyr'
write(F, 'k42--base', ow_m, "Lupin Otherworld, Kotori on the user's build (Martyr).", 'k42')
for sc in ['Lionheart Knight', 'Guardian']:
    s2 = json.loads(json.dumps(ow_m))
    next(h for h in s2['heroes'] if h['hero'] == 'kotori-itsuka')['subclass'] = sc
    write(F, f'k42--{sc.lower().replace(" ", "-")}', s2, f'Kotori on {sc}.', 'k42')
n['kotori'] = len(os.listdir(F))
for opp in ['green-opt', 'ow-opt']:
    spec = {'tier': '30m', 'mode': 'defense', 'seconds': 60, 'team': 'experiments/v42/kotori/k42--base.json',
            'opponent': f'experiments/v31/field/{opp}.json', 'windows': [20, 40, 60],
            'variants': [{'name': 'lionheart-knight', 'set': {'kotori-itsuka.subclass': 'Lionheart Knight'}},
                         {'name': 'guardian', 'set': {'kotori-itsuka.subclass': 'Guardian'}}]}
    with open(os.path.join(D, f'kotori-defense-{opp}.json'), 'w') as f:
        json.dump(spec, f, indent=1); f.write('\n')

# ---- G. every Dark-only roar x special, both Dark versions (base Punishing Roar + Ultimate Punishment)
G = os.path.join(HERE, 'wyrmspells'); clean(G)
dark_n = json.load(open(os.path.join(ROOT, 'experiments/v39/base/dark39-user.json')))['side']
for tag, base, label in [('w42n', dark_n, 'Dark today'), ('w42f', dark_a, 'Gaia + Hypnos Dark')]:
    for roar in ['punishing_roar', 'dominating_roar', 'temporal_roar', 'purging_roar']:
        for sp in ['ultimate_punishment', 'costly_bane', 'prey_on_the_weak', 'disruptive_exhaustion', 'punishing_frenzy']:
            s2 = copy.deepcopy(base)
            s2['wyrm']['spells'][2], s2['wyrm']['spells'][3] = roar, sp
            name = 'base' if (roar, sp) == ('punishing_roar', 'ultimate_punishment') else f'{roar.replace("_roar", "")}+{sp}'
            write(G, f'{tag}--{name}', s2, f'{label}: {roar} + {sp}.', tag)
n['wyrmspells'] = len(os.listdir(G))
print(n)
