"""Round v58 (2026-12-20, cloud): more Thorns of Rejection (round v57 follow-up).

User (2026-12-20): "I don't mind doing a bit more thorns testing, those aren't bad results (especially replacing
kotoris turtle, I thought that might devalue greathammer healing)".

Thorns = PDef +24% (prop 402) and Reflect +8 (prop 711, the Reflect Aura's prop); mechanics-notes "Thorns set".

A  Kotori in the user's current Otherworld on fresh seeds: round v57's o57--base / o57--thorns files, seeds 6-17
   global and 6-11 TW (no new files).
B  The proposed Otherworld (experiments/ow-compare/h2h/o51-pos.json: Gaia 0, Kotori 1 Martyr, Asmodeus 3 NP, Spimo 6,
   Poseidon 7 Overdrive off, Loki 8 NP): base / gaia (Starlight Magisterium -> Thorns) / kotori (Spirit Turtle
   Talisman -> Thorns) / both.
C  The Gaia + Hypnos Dark forecast (experiments/v40/swaps-future/d39f--base.json: Gaia 1, Crassus 3, Arachne 4,
   Lilith 6, Hypnos 7, Poseidon 8; Crassus / Lilith NPs on): base / gaia.

    python3 -I experiments/v58/make.py
"""
import copy, json, os

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(ROOT, 'experiments/v58/teams')
TEAMS = {'p58': ('experiments/ow-compare/h2h/o51-pos.json',
                 {'base': [], 'gaia': ['gaia'], 'kotori': ['kotori-itsuka'], 'both': ['gaia', 'kotori-itsuka']}),
         'h58': ('experiments/v40/swaps-future/d39f--base.json', {'base': [], 'gaia': ['gaia']})}

os.makedirs(OUT, exist_ok=True)
for f in os.listdir(OUT):
    os.remove(os.path.join(OUT, f))
n = 0
for prefix, (src, variants) in TEAMS.items():
    team = json.load(open(os.path.join(ROOT, src)))
    for name, tanks in variants.items():
        t = copy.deepcopy(team)
        for h in t['side']['heroes']:
            if h['hero'] in tanks:
                h['gear'] = dict(h.get('gear') or {}, accessory='Thorns')
        fid = f'{prefix}--{name}'
        t.update(id=fid, name=fid, base=team.get('base', team.get('id')),
                 notes=f'{src}; ' + ('base' if not tanks else 'Thorns of Rejection on ' + ', '.join(tanks)))
        json.dump(t, open(os.path.join(OUT, fid + '.json'), 'w'), indent=1)
        n += 1
print(n, 'files in', OUT)
