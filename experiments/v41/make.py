"""Round v41 (planned 2026-12-12): the user's Dark and Otherworld, four questions (user, 2026-12-12).

Run from the repo root: python3 -I experiments/v41/make.py

Global sides run without Crassus's and Lilith's NPs from this round on (user, 2026-12-12: TW-only;
sim/np-availability.json), like Poseidon's, Asmodeus's and Loki's, except the Gaia + Hypnos Dark, a TW-meta forecast,
where both stay on (npOut; user, 2026-12-12).

A. wyrmspells/: the Dark's roar x special, every combination (one team each, so interactions such as Ultimate
   Punishment needing punishment procs are measured directly). Roars: Punishing (now), Dominating, Temporal, Mana,
   Pulsing, Pactbound, Vital, Desperate (Mighty left out: it boosts physical damage and the Dark deals under 1%
   physical, round v41 damage probe). Specials: Ultimate Punishment (now), Costly Bane, Prey on the Weak, Disruptive
   Exhaustion. Both Dark versions (today; with Gaia + Hypnos). 64 teams.
B. ow-swaps/: TW units in the Otherworld not tested in round v34: Gaia, Hypnos and Tohka in each slot of the Lupin
   version (they're planned for the Dark / Blue, so this shows what they'd be worth here instead), and every TW
   candidate (Galahad, Drake, Hercules, D'Artagnan, Erato, Zeus, Catherine, Gaia, Hypnos, Tohka, Urd) as a second swap
   on top of Hera for Loki, in Kotori's, Asmodeus's, Faust's and Lupin's slots (Spimo is never worth replacing,
   round v34). Placement as rounds v34 / v39.
C. crassus/: Crassus moved within both Dark versions: to the back row (trading places with Lilith, with Atanith /
   Hypnos, with Poseidon), to the empty middle slot 5, and trading with Arachne. His Overdrive costs 4, so in the back
   row the Holy Grail (cost 4+ back-row units -1) makes it 3; a priest moved to the middle loses that discount.
D. Gear, substats and relics (multi-change screens, 240 combinations each, global field):
   screen-dark/ (today's Dark) and screen-ow/ (the Lupin Otherworld). Per unit: armor set, weapon + accessory, relic
   for units without a usable NP (Arachne, Atanith, Poseidon; Asmodeus, Lupin, Loki), and 6 substat lines of one kind
   (units carry no substat lines by default, so a group's options rank the lines for that unit), and subclasses for
   the damage dealers (Arachne, Crassus, Lilith, Poseidon; Asmodeus, Lupin; the user expects Arachne's build to have
   room). Kotori keeps the
   user's build; only her lines are screened. Faust's and Loki's sets were screened in rounds v31 / v32, so only their
   lines (and Loki's relic) are.
"""
import copy, json, os, subprocess, sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
HERE = os.path.join(ROOT, 'experiments/v41')
CLS = json.load(open(os.path.join(ROOT, 'analysis/hero-classes.json')))
CLS = {s: k for k, l in CLS.items() if not k.startswith('_') for s in l}
ROWS = {'guardian': [0], 'warrior': [0, 1], 'assassin': [0, 1, 2], 'priest': [1, 2], 'archer': [1, 2], 'mage': [1, 2]}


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
            return None
        used = {h['pos'] for j, h in enumerate(heroes) if j != i}
        free = sorted((q for q in range(9) if q not in used and q // 3 in rows),
                      key=lambda q: (q % 3 != p % 3, abs(q // 3 - p // 3), q))
        p = free[0]
    heroes[i] = {'hero': cand, 'pos': p, 'order': old.get('order', 5)}
    return s


dark = load('experiments/v39/base/dark39-user.json')
dark_f = load('experiments/v39/swaps-future/d39f--base.json')
for h in dark_f['heroes']:  # TW-meta forecast: Crassus's and Lilith's NPs on (user, 2026-12-12)
    if h['hero'] in ('crassus', 'lilith'):
        h['npOut'] = True
ow = load('experiments/v39/base/ow39-lupin.json')
hera = load('experiments/v34/ow-swaps/ow34--hera-for-loki.json')
n = {}

# ---- A. roar x special
A = os.path.join(HERE, 'wyrmspells'); clean(A)
ROARS = ['punishing_roar', 'dominating_roar', 'temporal_roar', 'mana_roar', 'pulsing_roar', 'pactbound_roar', 'vital_roar', 'desperate_roar']
SPECIALS = ['ultimate_punishment', 'costly_bane', 'prey_on_the_weak', 'disruptive_exhaustion']
for tag, base in [('w41n', dark), ('w41f', dark_f)]:
    for r in ROARS:
        for sp in SPECIALS:
            s = copy.deepcopy(base)
            s['wyrm']['spells'][2], s['wyrm']['spells'][3] = r, sp
            name = 'base' if (r, sp) == ('punishing_roar', 'ultimate_punishment') else f'{r.replace("_roar", "")}+{sp}'
            write(A, f'{tag}--{name}', s, f'{"Dark today" if tag == "w41n" else "Dark with Gaia + Hypnos"}: {r} + {sp}.', base=tag)
n['wyrmspells'] = len(os.listdir(A))

# ---- B. Otherworld swaps not tested before
B = os.path.join(HERE, 'ow-swaps'); clean(B)
write(B, 'o41l--base', copy.deepcopy(ow), "User's Otherworld with Lupin (rounds v34 / v39 base).", base='o41l')
for out in [h['hero'] for h in ow['heroes']]:
    for c in ['gaia', 'hypnos', 'tohka-yatogami']:
        s = place(ow, out, c)
        if s:
            write(B, f'o41l--{c.split("-")[0]}-for-{out.split("-")[0]}', s, f'{c} for {out}.', base='o41l')
write(B, 'o41h--base', copy.deepcopy(hera), 'Otherworld with Hera for Loki (round v34 lead).', base='o41h')
for out in ['kotori-itsuka', 'asmodeus', 'faust', 'lupin']:
    for c in ['galahad', 'drake', 'hercules', 'dartagnan', 'erato', 'zeus', 'catherine', 'gaia', 'hypnos', 'tohka-yatogami', 'urd']:
        s = place(hera, out, c)
        if s:
            write(B, f'o41h--{c.split("-")[0]}-for-{out.split("-")[0]}', s, f'Hera for Loki, then {c} for {out}.', base='o41h')
n['ow-swaps'] = len(os.listdir(B))

# ---- C. Crassus's position
C = os.path.join(HERE, 'crassus'); clean(C)
for tag, base, priest in [('c41n', dark, 'atanith'), ('c41f', dark_f, 'hypnos')]:
    write(C, f'{tag}--base', copy.deepcopy(base), 'Crassus in slot 3 (middle, top).', base=tag)
    for other in ['lilith', priest, 'poseidon', 'arachne']:
        s = copy.deepcopy(base)
        a = next(h for h in s['heroes'] if h['hero'] == 'crassus'); b = next(h for h in s['heroes'] if h['hero'] == other)
        a['pos'], b['pos'] = b['pos'], a['pos']
        write(C, f'{tag}--crassus-swaps-with-{other}', s, f'Crassus to slot {a["pos"]}, {other} to slot {b["pos"]}.', base=tag)
    s = copy.deepcopy(base)
    next(h for h in s['heroes'] if h['hero'] == 'crassus')['pos'] = 5
    write(C, f'{tag}--crassus-to-slot5', s, 'Crassus to slot 5 (middle, bottom; empty before).', base=tag)
n['crassus'] = len(os.listdir(C))

# ---- D. gear / substats / relics
B6 = 6  # substat lines per option


def opt(name, hero, **fields):
    return {'name': name, 'hero': {hero: fields}}


def armor(h, *sets):
    return [opt(f'{h}-{x.lower().replace(" ", "-")}', h, gear={'armor': x}) for x in sets]


def wa(h, *pairs):
    out = []
    for w, a in pairs:
        g = {}
        if w: g['weapon'] = w
        if a: g['accessory'] = a
        tag = '+'.join(x.split()[0].lower().replace("'s", '') for x in (w, a) if x)
        out.append(opt(f'{h}-{tag}', h, gear=g))
    return out


def relic(h, *ids):
    return [opt(f'{h}-{x}', h, np={'id': x}) for x in ids]


def sub(h, *names):
    return [opt(f'{h}-{x.lower().replace(" ", "-")}', h, subclass=x) for x in names]


def lines(h, *kinds):
    return [opt(f'{h}-lines-{k}', h, lines={k: B6}) for k in kinds]


LW, EAG, TOUCH, HOLY, SEAL = 'Last Whisper', 'Eagle Warrior Portrait', 'Touch of the Undying Flame', 'Infinite Holy Sword', 'Dragonblood Seal'
ARC = ('Tome of Stars', 'Starlight Magisterium')
dark_groups = {
    'crassus-armor': armor('crassus', 'Crit', 'Crit Damage', 'Attack'),
    'crassus-wa': wa('crassus', (LW, EAG), (HOLY, EAG), ARC, (TOUCH, SEAL)),
    'crassus-sub': sub('crassus', 'Elementalist', 'Astrologer', 'Grand Archmage', 'Rune Mage'),
    'crassus-lines': lines('crassus', 'crit', 'critdmg', 'atk', 'haste', 'as', 'hp'),
    'arachne-armor': armor('arachne', 'Crit', 'Crit Damage', 'Attack'),
    'arachne-wa': wa('arachne', (LW, EAG), (HOLY, EAG), ARC),
    'arachne-relic': relic('arachne', 'star_crystal_bow', 'star_crystal_greathammer', 'dwarven_codex'),
    'arachne-sub': sub('arachne', 'Elementalist', 'Grand Archmage', 'Rune Mage', 'Potion Master'),
    'arachne-lines': lines('arachne', 'crit', 'critdmg', 'atk', 'haste', 'hp'),
    'lilith-armor': armor('lilith', 'Crit', 'Crit Damage', 'Attack'),
    'lilith-wa': wa('lilith', (TOUCH, EAG), (LW, EAG), (HOLY, EAG)),
    'lilith-sub': sub('lilith', 'Masked Thief', 'Executioner', 'Shadow Dancer', 'Outlaw'),
    'lilith-lines': lines('lilith', 'crit', 'critdmg', 'atk', 'haste', 'hp'),
    'poseidon-armor': armor('poseidon', 'Crit Damage', 'Crit', 'Haste'),
    'poseidon-wa': wa('poseidon', (TOUCH, EAG), ARC, (LW, EAG)),
    'poseidon-relic': relic('poseidon', 'star_crystal_greathammer', 'star_crystal_bow', 'dwarven_codex'),
    'poseidon-sub': sub('poseidon', 'Astrologer', 'Grand Archmage', 'Rune Mage'),
    'poseidon-lines': lines('poseidon', 'crit', 'critdmg', 'atk', 'haste', 'hp'),
    'pompey-armor': armor('pompey', 'Magic Defense', 'Physical Defense', 'Block'),
    'pompey-acc': wa('pompey', (None, 'Spirit Turtle Talisman'), (None, 'Ancient Dragon Scale'), (None, 'Magic Mirror of the Soul')),
    'pompey-lines': lines('pompey', 'hp', 'mdef', 'pdef', 'block', 'critres'),
    'atanith-armor': armor('atanith', 'HP', 'Magic Defense', 'Healing'),
    'atanith-wa': wa('atanith', ("Mana's Tide", "Mana's Tear"), (TOUCH, EAG)),
    'atanith-relic': relic('atanith', 'star_crystal_greatsword', 'elven_greatshield', 'dwarven_codex'),
    'atanith-lines': lines('atanith', 'hp', 'haste', 'mdef', 'critres'),
}
ow_groups = {
    'kotori-lines': lines('kotori-itsuka', 'hp', 'pdef', 'mdef', 'block', 'critres'),
    'asmodeus-armor': armor('asmodeus', 'Crit', 'Crit Damage', 'Attack'),
    'asmodeus-wa': wa('asmodeus', (LW, EAG), (HOLY, EAG), ('Sword of the Overlord', "Overlord's Proof")),
    'asmodeus-relic': relic('asmodeus', 'star_crystal_greatsword', 'dwarven_axe', 'sword_of_the_elf_king'),
    'asmodeus-sub': sub('asmodeus', 'Vanguard', 'Berserker', 'Lord'),
    'asmodeus-lines': lines('asmodeus', 'crit', 'critdmg', 'atk', 'as', 'haste', 'hp'),
    'faust-lines': lines('faust', 'crit', 'critdmg', 'atk', 'haste', 'as', 'hp'),
    'spimo-armor': armor('spimo', 'Haste', 'HP', 'Healing'),
    'spimo-wa': wa('spimo', ("Mana's Tide", "Mana's Tear"), (LW, EAG)),
    'spimo-lines': lines('spimo', 'hp', 'haste', 'as', 'critres'),
    'lupin-armor': armor('lupin', 'Crit', 'Crit Damage', 'Attack', 'Attack Speed'),
    'lupin-wa': wa('lupin', (LW, EAG), (HOLY, EAG), ('Silver Sword of Demon Hunting', "Wolf's Will")),
    'lupin-relic': relic('lupin', 'star_crystal_bow', 'elven_quiver', 'dwarven_musket'),
    'lupin-sub': sub('lupin', 'Sniper', 'Light Ranger', 'Bounty Hunter'),
    'lupin-lines': lines('lupin', 'crit', 'critdmg', 'atk', 'as', 'haste'),
    'loki-relic': relic('loki', 'star_crystal_greatsword', 'star_crystal_bow', 'dwarven_codex'),
    'loki-lines': lines('loki', 'crit', 'critdmg', 'atk', 'haste', 'as'),
}
for name, base_file, prefix, groups in [('dark', 'experiments/v39/base/dark39-user.json', 's41d', dark_groups),
                                        ('ow', 'experiments/v39/base/ow39-lupin.json', 's41o', ow_groups)]:
    spec = {'_about': f"Round v41 D: gear, substat and relic screen of the user's {'Dark' if name == 'dark' else 'Otherworld'} (make.py).",
            'base': base_file, 'prefix': prefix, 'variants': 240, 'seed': 41, 'tier': '30m', 'groups': groups}
    sp = os.path.join(HERE, f'spec-{name}.json')
    with open(sp, 'w') as f:
        json.dump(spec, f, indent=1); f.write('\n')
    r = subprocess.run([sys.executable, '-I', os.path.join(ROOT, 'analysis/screen_design.py'), sp, os.path.join(HERE, f'screen-{name}')],
                       cwd=ROOT, capture_output=True, text=True)
    if r.returncode:
        sys.exit(r.stdout + r.stderr)
    n[f'screen-{name}'] = len([f for f in os.listdir(os.path.join(HERE, f'screen-{name}')) if f.endswith('.json')])
print(n)
