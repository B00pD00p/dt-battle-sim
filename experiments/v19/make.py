#!/usr/bin/env python3
"""Round v19: writes the variant teams (one folder per host, base copy included) from the CURRENT field files, so each
base equals its field team and league.mjs compare drops the mirror. Swapped-in heroes get their default build
(gear, subclass, relic: own NP if available on the team's server, else a generic relic); pos and Overdrive order stay.
Usage (repo root): python3 experiments/v19/make.py"""
import json, os, copy
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))

# host folder -> (field team file, [(name, {old hero: new hero}), ...])
PLAN = {
 'ow-global': ('teams-global/ow-global.json', [
   ('lupin-loki', {'lupin': 'loki'}),                 # v18: +0.96 with his TW-only NP; now without it
 ]),
 'tw-ow': ('teams/otherworld-improved.json', [
   ('lupin-loki', {'lupin': 'loki'}),                 # TW field: Loki with his NP
   ('lupin-drake', {'lupin': 'drake'}),               # v18: +0.94, 24/24
 ]),
 'green': ('teams-global/green-kurumi.json', [
   ('arachne-loki', {'arachne': 'loki'}),
   ('chiron-loki', {'chiron': 'loki'}),
   ('chiron-spimo', {'chiron': 'spimo'}), ('chiron-hel', {'chiron': 'hel'}), ('chiron-venus', {'chiron': 'venus'}),
   ('chiron-ophelia', {'chiron': 'ophelia'}), ('chiron-atanith', {'chiron': 'atanith'}),
   ('arachne-white-tiger', {'arachne': 'white-tiger'}), ('arachne-thor', {'arachne': 'thor'}),
   ('arachne-tyrfing', {'arachne': 'tyrfing'}), ('arachne-catherine', {'arachne': 'catherine'}),
   ('artemis-himiko', {'artemis': 'himiko'}), ('artemis-orion', {'artemis': 'orion'}),
   ('artemis-ningrose', {'artemis': 'ningrose'}), ('artemis-huginn-and-muninn', {'artemis': 'huginn-and-muninn'}),
 ]),
 'dark': ('teams-global/dark-global.json', [
   ('crassus-loki', {'crassus': 'loki'}),
   ('crassus-ares', {'crassus': 'ares'}), ('crassus-apollo', {'crassus': 'apollo'}), ('crassus-rin', {'crassus': 'rin'}),
   ('venus-ophelia', {'venus': 'ophelia'}),
   ('crassus+venus-ares+ophelia', {'crassus': 'ares', 'venus': 'ophelia'}),
   ('crassus+venus-apollo+ophelia', {'crassus': 'apollo', 'venus': 'ophelia'}),
   ('artemis-himiko', {'artemis': 'himiko'}), ('artemis-orion', {'artemis': 'orion'}),
   ('artemis-huginn-and-muninn', {'artemis': 'huginn-and-muninn'}),
 ]),
 'blue': ('teams-global/blue-tohka.json', [
   ('artemis-himiko', {'artemis': 'himiko'}), ('artemis-orion', {'artemis': 'orion'}),
   ('artemis-ningrose', {'artemis': 'ningrose'}), ('artemis-huginn-and-muninn', {'artemis': 'huginn-and-muninn'}),
 ]),
}
for host, (src, variants) in PLAN.items():
    field = os.path.splitext(os.path.basename(src))[0]
    base = json.load(open(os.path.join(ROOT, src)))
    d = os.path.join(HERE, host); os.makedirs(d, exist_ok=True)
    for f in os.listdir(d):
        if f.endswith('.json'): os.remove(os.path.join(d, f))
    base.pop('id', None)  # a copied team keeps its id field, which league.mjs rejects as a duplicate
    json.dump(base, open(os.path.join(d, f'{field}--base.json'), 'w'), indent=1, ensure_ascii=False)
    for name, swap in variants:
        t = copy.deepcopy(base)
        have = [h['hero'] for h in t['side']['heroes']]
        for old, new in swap.items():
            assert old in have, (host, old, have)
            assert new not in have, (host, new, 'already on the team')
            i = have.index(old); h = t['side']['heroes'][i]
            t['side']['heroes'][i] = {k: v for k, v in h.items() if k in ('pos', 'order', 'odOff')} | {'hero': new}
        t['name'] = f"{base.get('name', field)} / {name}"
        t['notes'] = f'Round v19 variant of {src}: ' + ', '.join(f'{o} -> {n}' for o, n in swap.items())
        json.dump(t, open(os.path.join(d, f'{field}--{name}.json'), 'w'), indent=1, ensure_ascii=False)
    print(host, len(variants) + 1)
