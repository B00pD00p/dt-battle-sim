"""Kurumi build check (cloud, 2026-12-14): one change at a time to Kurumi's build in global Green Kurumi.

Base: teams-global/green-kurumi.json (Kurumi slot 6 on Star Crystal Bow, Sharpshooter, site default gear: 4 Crit
armor + Last Whisper + Eagle Warrior Portrait, no substat lines). Writes experiments/kurumi-builds/teams/kb--*.json.
Run:  node sim/league.mjs compare experiments/kurumi-builds/teams --field teams-global --tier 30m --seeds 3 \
        --out results/kurumi-builds.jsonl
"""
import copy, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
base = json.load(open(os.path.join(ROOT, 'teams-global', 'green-kurumi.json')))
OUT = os.path.join(HERE, 'teams')
os.makedirs(OUT, exist_ok=True)

DEFAULT_GEAR = {'armor': 'Crit', 'weapon': 'Last Whisper', 'accessory': 'Eagle Warrior Portrait'}
V = {'base': {}}
# armor (4 pieces)
for name, armor in [('armor-critdmg', 'Crit Damage'), ('armor-atkspd', 'Attack Speed'), ('armor-attack', 'Attack'),
                    ('armor-haste', 'Haste'), ('armor-hp', 'HP'), ('armor-crit2-critdmg2', ['Crit', 'Crit Damage']),
                    ('armor-crit2-atkspd2', ['Crit', 'Attack Speed'])]:
    V[name] = {'gear': {**DEFAULT_GEAR, 'armor': armor}}
# weapon (Penetration = Last Whisper is the base)
for name, w in [('weapon-frenzy', 'Frenzy'), ('weapon-endless', 'Endless'), ('weapon-bloodthirst', 'Bloodthirst'),
                ('weapon-swift-strike', 'Swift Strike'), ('weapon-impact', 'Impact')]:
    V[name] = {'gear': {**DEFAULT_GEAR, 'weapon': w}}
# weapon + accessory 2-piece sets (replace both)
for name, s in [('wa-rage', 'Rage'), ('wa-focus', 'Focus'), ('wa-chaos', 'Chaos'), ('wa-arcane', 'Arcane')]:
    V[name] = {'gear': {**DEFAULT_GEAR, 'weapon': s, 'accessory': s}}
# accessory (Judgment = Eagle Warrior Portrait is the base)
for name, a in [('acc-break', 'Break'), ('acc-evade', 'Evade'), ('acc-longevity', 'Longevity')]:
    V[name] = {'gear': {**DEFAULT_GEAR, 'accessory': a}}
# substat lines: 6 top-quality lines of one stat (base has none)
for st in ['atk', 'as', 'crit', 'critdmg', 'haste', 'hp', 'pdef']:
    V['lines-' + st] = {'lines': {st: 6}}
# relic and subclass
V['relic-greathammer'] = {'np': {'id': 'star_crystal_greathammer'}}
V['relic-greatsword'] = {'np': {'id': 'star_crystal_greatsword'}}
V['sub-scout'] = {'subclass': 'Scout'}
# artifacts that touch Kurumi (team-wide changes)
ART = {'art-drop-elysian-cup': ('the_elysian_cup', None), 'art-drop-vajra': ('vajra', None),
       'art-drop-sages-stone': ('sages_stone', None)}

n = 0
for name, change in list(V.items()) + [(k, None) for k in ART]:
    t = copy.deepcopy(base)
    t['name'] = f'Green Kurumi, Kurumi build check: {name}'
    if name in ART:
        drop, _ = ART[name]
        t['side']['wyrm']['artifacts'] = [a for a in t['side']['wyrm']['artifacts'] if a != drop]
    else:
        for h in t['side']['heroes']:
            if h['hero'] == 'kurumi-tokisaki':
                h.update(copy.deepcopy(change))
    t.pop('pool', None)
    json.dump(t, open(os.path.join(OUT, f'kb--{name}.json'), 'w'), indent=1)
    n += 1
print(n, 'teams written to', OUT)

# Drill specs (offense against real global teams whose damage is cancelled; Kurumi's own output over 40 s).
DRILLS = os.path.join(HERE, 'drills')
os.makedirs(DRILLS, exist_ok=True)
variants = []
for name, change in V.items():
    if name == 'base':
        continue
    variants.append({'name': name, 'set': {f'kurumi-tokisaki.{k}': v for k, v in change.items()}})
for name, (drop, _) in ART.items():
    variants.append({'name': name, 'set': {'wyrm.artifacts': [a for a in base['side']['wyrm']['artifacts'] if a != drop]}})
for opp in ['blue-tohka', 'dark-global', 'ow-global']:
    spec = {'tier': '30m', 'mode': 'offense', 'seconds': 40, 'team': 'teams-global/green-kurumi.json',
            'opponent': f'teams-global/{opp}.json', 'windows': [10, 20, 30, 40], 'variants': variants}
    json.dump(spec, open(os.path.join(DRILLS, f'offense-vs-{opp}.json'), 'w'), indent=1)
print(len(variants), 'drill variants x 3 opponents in', DRILLS)
