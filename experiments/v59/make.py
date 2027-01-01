"""Round v59 (2026-12-28, cloud): Kotori's knockback (Scarlet Flame Rondo) by formation, and Haste on her.

User: "run some sims on kotori to see if we can make her knockback (ultimate I think) more effective and land on more
opponents over the course of a battle. (I think running her solo frontline vs having teammates in different positions
could be worth looking at) Also how much haste helps her".

form/   the user's current Otherworld (o57--base): only Kotori / Asmodeus / Faust / Loki move; units and builds stay
gaia/   the proposed Otherworld with Gaia beside her in front (p58--base): where the two guardians stand
haste/  current Otherworld: Haste alone added to Kotori (substat lines, +3 each, beyond what gear allows: a ruler,
        nothing given up) and the real gear trades (Haste armor, Eagle Warrior Portrait, 6 Haste lines)

    python3 -I experiments/v59/make.py
"""
import copy, json, os
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(ROOT, 'experiments/v59')
CUR, GAIA = 'experiments/v57/teams/o57--base.json', 'experiments/v58/teams/p58--base.json'
K, A, F, L, G = 'kotori-itsuka', 'asmodeus', 'faust', 'loki', 'gaia'
FORM = {'base': {}, 'k0': {K: 0}, 'k2': {K: 2}, 'asmo-front0': {A: 0}, 'asmo-front2': {A: 2},
        'asmo-behind': {A: 4, F: 3}, 'asmo-right': {A: 5}, 'mid-wall': {L: 5}}
GPOS = {'base': {}, 'k0g1': {K: 0, G: 1}, 'k0g2': {K: 0, G: 2}, 'k1g2': {G: 2}}
HA, EA = {'armor': 'Haste'}, {'accessory': 'Eagle Warrior Portrait'}
HASTE = {'base': ({}, 0), 'h21': ({}, 7), 'h42': ({}, 14), 'h63': ({}, 21), 'h99': ({}, 33),
         'armor': (HA, 0), 'eagle': (EA, 0), 'lines': ({}, 6), 'all': ({**HA, **EA}, 6)}


# fresh-seed round: the screen's leads (k0, k2), the Haste ruler's ends, the full Haste gear, Attack Speed lines
CONF = {'k2-hastegear': ({K: 2}, ({**HA, **EA}, 6), 0), 'as6': ({}, ({}, 0), 6)}


def write(folder, prefix, src, variants, change):
    d = os.path.join(OUT, folder); os.makedirs(d, exist_ok=True)
    for f in os.listdir(d): os.remove(os.path.join(d, f))
    team = json.load(open(os.path.join(ROOT, src)))
    for name, v in variants.items():
        t = copy.deepcopy(team)
        for h in t['side']['heroes']: change(h, v)
        pos = [h['pos'] for h in t['side']['heroes']]
        assert len(set(pos)) == 6, (name, pos)
        fid = f'{prefix}--{name}'
        t.update(id=fid, name=fid, base=prefix, notes=f'{src}; {name}')
        json.dump(t, open(os.path.join(d, fid + '.json'), 'w'), indent=1)


def move(h, v): h['pos'] = v.get(h['hero'], h['pos'])


def haste(h, v):
    if h['hero'] != K: return
    gear, lines = v
    h['gear'] = {**h['gear'], **gear}
    if lines: h['lines'] = {'haste': lines}


write('form', 'f59', CUR, FORM, move)
write('gaia', 'g59', GAIA, GPOS, move)
write('haste', 'h59', CUR, HASTE, haste)


def conf(h, v):
    move(h, v[0]); haste(h, v[1])
    if h['hero'] == K and v[2]: h['lines'] = {**h.get('lines', {}), 'as': v[2]}


write('confirm', 'c59', CUR, CONF, conf)
