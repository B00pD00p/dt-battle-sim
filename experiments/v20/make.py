#!/usr/bin/env python3
"""Round v20 (planned 2026-12-07): writes variant teams from the CURRENT field files (base copy per host, so
league.mjs compare drops the mirror), new candidate teams, and the two TW Otherworld teams. Swapped-in heroes get
their default build; pos and Overdrive order stay. Usage (repo root): python3 experiments/v20/make.py"""
import json, os, copy
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
J = lambda p: json.load(open(os.path.join(ROOT, p)))
def dump(t, p):
    os.makedirs(os.path.dirname(p), exist_ok=True); json.dump(t, open(p, 'w'), indent=1, ensure_ascii=False)
def clear(d):
    if os.path.isdir(d):
        for f in os.listdir(d):
            if f.endswith('.json'): os.remove(os.path.join(d, f))
def swap(t, old, new):
    hs = t['side']['heroes']; i = [h['hero'] for h in hs].index(old)
    assert new not in [h['hero'] for h in hs], (new, 'already on the team')
    hs[i] = {k: v for k, v in hs[i].items() if k in ('pos', 'order', 'odOff')} | {'hero': new}

# --- 1. Swaps per global host (A Catherine anywhere, B Otherworld without Venus, C Blue) ---
CAT = lambda units: [(f'{u}-catherine', [(u, 'catherine')]) for u in units]
HOSTS = {
 'dark': ('teams-global/dark-global.json', CAT(['crassus', 'ningrose', 'arachne', 'artemis', 'venus'])),
 'green': ('teams-global/green-kurumi.json', CAT(['lilith', 'artemis', 'chiron', 'kurumi-tokisaki'])),
 'ow': ('teams-global/ow-global.json', CAT(['lupin', 'asmodeus', 'urd', 'spimo', 'venus'])
        + [(f'venus-{u}', [('venus', u)]) for u in ['hel', 'faust', 'chiron', 'ophelia', 'scheherazade', 'vivian', 'atanith', 'morgana']]
        + [('lupin-loki+venus-hel', [('lupin', 'loki'), ('venus', 'hel')]), ('lupin-loki+venus-faust', [('lupin', 'loki'), ('venus', 'faust')])]),
 'red': ('teams-global/red-poseidon.json', CAT(['hera', 'aibell', 'saad', 'morgana', 'poseidon'])),
 'blue': ('teams-global/blue-tohka.json', CAT(['azure-dragon', 'artemis', 'scheherazade', 'ophelia'])
        + [(f'xuanwu-{u}', [('xuanwu', u)]) for u in ['caesar', 'salome', 'pompey', 'heidren', 'prometheus', 'galahad', 'athena']]
        + [(f'scheherazade-{u}', [('scheherazade', u)]) for u in ['spimo', 'hel', 'chiron', 'vivian', 'atanith', 'morgana']]
        + [(f'ophelia-{u}', [('ophelia', u)]) for u in ['chiron', 'hel', 'vivian', 'atanith', 'morgana', 'spimo']]),
}
for host, (src, variants) in HOSTS.items():
    field = os.path.splitext(os.path.basename(src))[0]; base = J(src); base.pop('id', None)
    d = os.path.join(HERE, host); clear(d); dump(base, f'{d}/{field}--base.json')
    for name, swaps in variants:
        t = copy.deepcopy(base)
        for o, n in swaps: swap(t, o, n)
        t['name'] = f"{base.get('name', field)} / {name}"; t['notes'] = f'Round v20 variant of {src}: ' + ', '.join(f'{o} -> {n}' for o, n in swaps)
        dump(t, f'{d}/{field}--{name}.json')
    print(host, len(variants) + 1)
# Blue on the Light (gold) dragon with its UR roar and ultimate; artifacts and auras unchanged
t = J('teams-global/blue-tohka.json'); t.pop('id', None)
t['side']['wyrm']['id'] = 'heavenglow_dragon'; t['side']['wyrm']['spells'] = ['agility_aura', 'reflect_aura', 'rallying_roar', 'radiant_smite']
t['name'] += ' / light-dragon'; t['notes'] = 'Round v20: Blue on the Light dragon (Rallying Roar + Radiant Smite)'
dump(t, os.path.join(HERE, 'blue', 'blue-tohka--light-dragon.json'))

# --- 2. New global candidate teams (D): hideoutgacha's PvP team compositions and a community team (2026-12-07),
# powercrept units left out. pos: 0-2 front, 3-5 middle, 6-8 back (left, center, right); order = their Overdrive order.
W = {'illusion': ('shadowbane_dragon', ['agility_aura', 'reflect_aura', 'punishing_roar', 'ultimate_punishment']),
     'otherworld': ('nethercrypt_dragon', ['agility_aura', 'reflect_aura', 'soulguard_roar', 'summoning_march']),
     'echo': ('blazing_dragon', ['agility_aura', 'reflect_aura', 'surging_roar', 'scorching_devastation']),
     'sanctum': ('heavenglow_dragon', ['agility_aura', 'reflect_aura', 'rallying_roar', 'radiant_smite']),
     'arcane': ('nymph_dragon', ['agility_aura', 'reflect_aura', 'aether_roar', 'efficiency_mastery']),
     'wild': ('jade_dragon', ['agility_aura', 'reflect_aura', 'invigorating_roar', 'wild_advance'])}
NEW = {
 'illusion-vermilion': ('illusion', 'hideoutgacha community "Illusion PvP Team" (Argonaut, 2026-12-03)', [('caesar', 1), ('lilith', 3), ('arachne', 5), ('morgana', 6), ('artemis', 7), ('vermilion-bird', 8)], ['artemis', 'vermilion-bird', 'morgana', 'lilith', 'arachne']),
 'illusion-ningrose': ('illusion', 'hideoutgacha Illusion Veil PvP team 7', [('caesar', 1), ('lilith', 3), ('ningrose', 4), ('artemis', 6), ('vermilion-bird', 7), ('ophelia', 8)], ['artemis', 'vermilion-bird', 'ningrose', 'ophelia', 'lilith']),
 'illusion-crassus': ('illusion', 'hideoutgacha Illusion Veil PvP team 1', [('pompey', 1), ('crassus', 3), ('lilith', 4), ('tyrfing', 5), ('artemis', 7), ('poseidon', 8)], ['crassus', 'artemis', 'lilith', 'tyrfing']),
 'otherworld-faust': ('otherworld', 'hideoutgacha Otherworld Return PvP team 1 (no Venus)', [('heidren', 1), ('azure-dragon', 3), ('asmodeus', 4), ('loki', 6), ('spimo', 7), ('faust', 8)], ['asmodeus', 'loki', 'spimo', 'heidren', 'azure-dragon', 'faust']),
 'otherworld-hades': ('otherworld', 'hideoutgacha Otherworld Return PvP team 2', [('anubis', 1), ('hades', 3), ('asmodeus', 4), ('azure-dragon', 5), ('loki', 6), ('spimo', 7)], ['asmodeus', 'loki', 'hades', 'spimo', 'anubis', 'azure-dragon']),
 'echo-vermilion': ('echo', 'hideoutgacha Elemental Echo PvP team 3', [('salome', 1), ('thor', 3), ('poseidon', 4), ('zagrus', 5), ('vermilion-bird', 6), ('morgana', 8)], ['vermilion-bird', 'morgana', 'zagrus', 'thor']),
 'sanctum-mimir': ('sanctum', 'hideoutgacha Sanctum Glory PvP team 6', [('caesar', 1), ('hitomi', 3), ('vivian', 4), ('mimir', 6), ('hel', 7), ('ophelia', 8)], ['mimir', 'vivian', 'hel', 'ophelia', 'hitomi']),
 'arcane-mimir': ('arcane', 'hideoutgacha Arcane Wisdom PvP team 2', [('xuanwu', 1), ('vivian', 3), ('azure-dragon', 4), ('artemis', 6), ('mimir', 7), ('scheherazade', 8)], ['artemis', 'xuanwu', 'vivian', 'mimir', 'scheherazade']),
 'wild-loki': ('wild', 'hideoutgacha Wild Spirit PvP team 3 (Athena without her TW-only NP)', [('athena', 1), ('jing', 3), ('asmodeus', 4), ('loki', 6), ('spimo', 7), ('scheherazade', 8)], ['asmodeus', 'loki', 'spimo', 'jing', 'scheherazade']),
}
d = os.path.join(HERE, 'new'); clear(d)
for name, (fac, src, units, od) in NEW.items():
    order = {u: i for i, u in enumerate(od)}; rest = len(od)
    heroes = []
    for u, pos in units:
        if u not in order: order[u] = rest; rest += 1
        heroes.append({'hero': u, 'pos': pos, 'order': order[u]})
    wy, sp = W[fac]
    dump({'name': name, 'notes': f'Round v20 candidate: {src}. Site default builds; wyrm and spells: our standard set for the faction.',
          'side': {'wyrm': {'id': wy, 'spells': sp}, 'heroes': heroes}}, f'{d}/{name}.json')
print('new', len(NEW))

# --- 3. TW field refresh (F): Otherworld with Loki (his NP on) and with Drake for Lupin, as their own TW teams ---
for who, file in [('loki', 'otherworld-loki'), ('drake', 'otherworld-drake')]:
    t = J('teams/otherworld-improved.json'); t.pop('id', None); swap(t, 'lupin', who)
    t['name'] = f'Otherworld {who.title()} (TW)'; t['notes'] = f'TW field since round v20: Otherworld (improved) with {who.title()} for Lupin (round v19: +0.93 / +0.83 vs the TW field).'
    dump(t, os.path.join(ROOT, 'teams', f'{file}.json'))
print('tw teams 2')
