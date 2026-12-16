"""Round v48 (planned 2026-12-15): how much Haste is worth for Kurumi, at Red 1 and at Diamond 1.

User (2026-12-15): a very quick rerun of the Green Kurumi gear test, mainly how valuable Haste is; also Red 1 vs
Diamond 1 Kurumi. Base: the user's Green as in the cloud gear check (experiments/v48/base/green-user.json = that
check's kg--base: Pompey 1, Lilith 3, Arachne 4, Poseidon 6 Overdrive off, Kurumi 7, Atanith 8; jade). Kurumi on the
site build: Sharpshooter, Crit armor, Last Whisper + Eagle Warrior Portrait (the only Haste in the base, +12), Bow.

Each variant is one change to Kurumi, run at Red 1 (star 13, Divinity 0; prefix r48) and Diamond 1 (star 19,
Divinity 1; prefix d48). Haste ladder: no Eagle (Dragonblood Seal, Haste 0), base (+12), Haste lines (+18 -> 30),
Haste armor (+20 -> 32), both (+38 -> 50); plus Attack armor and Attack armor + ATK lines (the cloud check's
suggested build, never run together), as the non-Haste comparison.
Writes experiments/v48/green/{r48,d48}--*.json. Run (overnight-plan.txt):
  node sim/league.mjs compare experiments/v48/green --field experiments/v31/field --tier 30m --seeds 12 --first-seed 4
Seeds 4-15: new for these files and past the cloud check's seeds 0-3.
"""
import copy, json, os
HERE = os.path.dirname(os.path.abspath(__file__))
base = json.load(open(os.path.join(HERE, 'base', 'green-user.json')))
OUT = os.path.join(HERE, 'green')
os.makedirs(OUT, exist_ok=True)

V = {
    'base': {},
    'no-eagle': {'gear': {'weapon': 'Last Whisper', 'accessory': 'Dragonblood Seal'}},
    'haste-lines': {'lines': {'haste': 6}},
    'haste-armor': {'gear': {'armor': 'Haste', 'weapon': 'Last Whisper', 'accessory': 'Eagle Warrior Portrait'}},
    'haste-armor+lines': {'gear': {'armor': 'Haste', 'weapon': 'Last Whisper', 'accessory': 'Eagle Warrior Portrait'},
                          'lines': {'haste': 6}},
    'attack-armor': {'gear': {'armor': 'Attack', 'weapon': 'Last Whisper', 'accessory': 'Eagle Warrior Portrait'}},
    'attack-armor+atk-lines': {'gear': {'armor': 'Attack', 'weapon': 'Last Whisper', 'accessory': 'Eagle Warrior Portrait'},
                               'lines': {'atk': 6}},
}
STARS = {'r48': ('Red 1', 13, 0), 'd48': ('Diamond 1', 19, 1)}
n = 0
for prefix, (label, star, awake) in STARS.items():
    for name, change in V.items():
        t = copy.deepcopy(base)
        t['id'] = f'{prefix}--{name}'
        t['base'] = f'{prefix}--base'
        t['name'] = f"User's Green, Kurumi {label}: {name}"
        for h in t['side']['heroes']:
            if h['hero'] == 'kurumi-tokisaki':
                h['star'], h['awake'] = star, awake
                h.pop('gear', None); h.pop('lines', None)
                h.update(copy.deepcopy(change))
        json.dump(t, open(os.path.join(OUT, t['id'] + '.json'), 'w'), indent=1)
        n += 1
print(n, 'team files in', OUT)
