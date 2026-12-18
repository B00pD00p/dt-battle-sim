"""Round v55 (planned 2026-12-18): slot 2 (defense aura) for keeping the wyrm alive, even and against stronger enemies.

User (2026-12-18): "the greatest difficulty in fighting higher power enemies is how aggressively they kill your
dragon/wyrm. Since wyrmspells are lost anyway when the dragon dies I wonder if a physical resist/anticrit aura could be
worth it over reflect aura (doubtful as reflect aura is very good, and we'll have to compare with equal inlays for the
sake of a balanced comparison). Anything that protects dragon reliably is now of interest to me."

Defense auras at UR (Lv 5; every ally, the wyrm included): Reflect = 22% Reflect + 34% healing received; Physical
Resistance = Crit Resist B +340 + PDef +34%; Magic Block = Block B +340 + MDef +34%; Drain = 22% leech + 340 Dodge.
In a 30M sub-slot an aura gives x0.3 of that. SSR Crit Resist Aura (+440 Crit Resist) can't host inlays, so it only
appears as an inlay here.

Variants per team (the 30M defense host carries two inlays, Master Damage Reduction always one of them):
  base           Reflect host + the team's current second inlay (Green: Drain; Blue: Shield Resistance)
  physres-refl   Physical Resistance host + Master Reduction + Reflect   (Reflect kept as an inlay, as in round v47)
  physres-same   Physical Resistance host + Master Reduction + the base's second inlay   (same inlays as base)
  magic-refl     Magic Block host + Master Reduction + Reflect
  magic-same     Magic Block host + Master Reduction + the base's second inlay
  drain-refl     Drain host + Master Reduction + Reflect (round v47's swap)
  critres-inlay  Reflect host + Master Reduction + Crit Resist Aura (the cheap anti-crit option)
each at equal power ("even": both sides 10M) and against 1.3x stronger enemies ("gap": the user's side 7.7M; arena CP
formula 901 makes that about -25% damage dealt, +32% taken).

Teams: the user's Green (experiments/v50/base/green-d50.json: Pompey 1, Lilith 3, Arachne 4, Poseidon 6 Overdrive off,
Kurumi 7 Diamond 1, Atanith 8; jade) and Blue Tohka default (experiments/v49/blue/b49--aether+frenzy.json).

    python3 -I experiments/v55/make.py
"""
import copy, json, os

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
HERE = os.path.join(ROOT, 'experiments/v55')
AGILITY = ['brutality_aura', 'crit_aura', 'swiftstorm_aura', 'master_damage_boost_aura']  # the 30M tier's
MR = 'master_damage_reduction_aura'
TEAMS = {'green': ('g55', 'experiments/v50/base/green-d50.json', 'drain_aura'),
         'blue': ('b55', 'experiments/v49/blue/b49--aether+frenzy.json', 'shield_resistance_aura')}
POWER = {'even': None, 'gap': 7700000}

n = 0
for folder, (prefix, src, second) in TEAMS.items():
    out = os.path.join(HERE, folder)
    os.makedirs(out, exist_ok=True)
    for f in os.listdir(out):
        os.remove(os.path.join(out, f))
    base = json.load(open(os.path.join(ROOT, src)))['side']
    assert base['wyrm']['spells'][1] == 'reflect_aura', src
    variants = {
        'base': ('reflect_aura', [MR, second]),
        'physres-refl': ('physical_resistance_aura', [MR, 'reflect_aura']),
        'physres-same': ('physical_resistance_aura', [MR, second]),
        'magic-refl': ('magic_block_aura', [MR, 'reflect_aura']),
        'magic-same': ('magic_block_aura', [MR, second]),
        'drain-refl': ('drain_aura', [MR, 'reflect_aura']),
        'critres-inlay': ('reflect_aura', [MR, 'crit_resist_aura']),
    }
    for pw, power in POWER.items():
        for name, (host, subs) in variants.items():
            s = copy.deepcopy(base)
            s['wyrm']['spells'][1] = host
            acct = s.setdefault('account', {})
            sub = dict(acct.get('subSpells') or {'agility_aura': AGILITY})
            sub.pop('reflect_aura', None)
            sub[host] = subs
            acct['subSpells'] = sub
            if power:
                s['power'] = power
            tid = f'{prefix}{pw}--{name}'
            with open(os.path.join(out, tid + '.json'), 'w') as f:
                json.dump({'id': tid, 'base': f'{prefix}{pw}', 'name': tid,
                           'notes': f'{src}; defense host {host}, inlays {", ".join(subs)}; '
                                    f'{"power " + str(power) + " (enemies 10M = 1.3x)" if power else "equal power"}.',
                           'side': s}, f, indent=1)
                f.write('\n')
            n += 1
print(n, 'teams')
