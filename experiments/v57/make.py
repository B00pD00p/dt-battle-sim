"""Round v57 (planned 2026-12-20): Thorns of Rejection on the user's tanks, a quick first look.

User (2026-12-20): "I don't mind testing this out on pompey and kotori quickly just to get a feel for it, I'm not sure it
will be good but could be interesting."

Thorns (gear set 501, accessory 660012 Thorns of Rejection, one piece) = prop 402 Armor_Percent +24 and prop 711
Reflect_Percent +8: the same prop as Reflect Aura (mechanics-notes, "Damage reflect and lifesteal"), so on a wearer
behind a UR Reflect Aura it is 22 + 8 = 30% of the HP it loses, returned to the attacker. It costs the accessory slot.

Variants per team (one change each):
  base     the team as the user runs it
  thorns   the tank's accessory -> Thorns of Rejection (rest of the tank's gear unchanged)

Teams:
  d57  the user's Dark (experiments/v39/base/dark39-user.json): Pompey 1 on Blessing of the Sacred Tree (site default)
  g57  the user's Green, Kurumi Diamond (experiments/v50/base/green-d50.json): Pompey 1, same
  o57  the user's current Otherworld (experiments/ow-compare/teams/owc-cur.json): Kotori 1 on Martyr, HP armor,
       Invincible Meow-Meow Fist + Spirit Turtle Talisman

    python3 -I experiments/v57/make.py
"""
import copy, json, os

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(ROOT, 'experiments/v57/teams')
TEAMS = {'d57': ('experiments/v39/base/dark39-user.json', 'pompey'),
         'g57': ('experiments/v50/base/green-d50.json', 'pompey'),
         'o57': ('experiments/ow-compare/teams/owc-cur.json', 'kotori-itsuka')}

os.makedirs(OUT, exist_ok=True)
for f in os.listdir(OUT):
    os.remove(os.path.join(OUT, f))
n = 0
for prefix, (src, tank) in TEAMS.items():
    team = json.load(open(os.path.join(ROOT, src)))
    for name in ('base', 'thorns'):
        t = copy.deepcopy(team)
        h = next(h for h in t['side']['heroes'] if h['hero'] == tank)
        if name == 'thorns':
            gear = dict(h.get('gear') or {})
            gear['accessory'] = 'Thorns'
            h['gear'] = gear
        fid = f'{prefix}--{name}'
        t.update(id=fid, name=fid, base=team.get('base', team.get('id')),
                 notes=f'{src}; {name}' + (f': {tank} accessory -> Thorns of Rejection' if name == 'thorns' else ''))
        json.dump(t, open(os.path.join(OUT, fid + '.json'), 'w'), indent=1)
        n += 1
print(n, 'files in', OUT)
