"""Base teams for Wyrmbone Ruins runs (sim/ruins.mjs): the user's account plans, no hero in two teams of one plan.

Run: python3 -I experiments/ruins/make.py  (writes experiments/ruins/teams/*.json)
Sources: Dark = experiments/v39/base/dark39-user.json (best-known builds, docs/builds.md); Blue Tohka =
experiments/v34/accounts/acct-blue--base.json (+ its Artemis replacements); Otherworld = experiments/v39/base/ow39-lupin.json
with Gullveig in Lupin's slot (Lupin reaches global 2026-12-31; Poseidon is in the Dark or Green in every plan) and
Kotori on Martyr (the user's build); Green Kurumi = experiments/v38/teams/green38--jade-red1.json (Kurumi Red 1 = star 13,
Divinity 0, jade wyrm) and its Artemis version (experiments/v34/accounts/acct-green--artemis.json, Kurumi set to Red 1).
Plans (user, 2026-12-14): A Blue (Artemis) + Dark + Otherworld; B Green (Poseidon) + Blue (Artemis) + Otherworld;
C Green (Artemis) + Blue (Poseidon / Atanith / Crassus for Artemis) + Otherworld.
"""
import copy, json, os

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
load = lambda p: json.load(open(os.path.join(ROOT, p)))


def team(name, notes, side):
    os.makedirs(os.path.join(HERE, 'teams'), exist_ok=True)
    json.dump({'name': name, 'notes': notes, 'side': side}, open(os.path.join(HERE, 'teams', name + '.json'), 'w'), indent=1)


def swap(side, old, new, **extra):
    s = copy.deepcopy(side)
    h = next(h for h in s['heroes'] if h['hero'] == old)
    keep = {k: h[k] for k in ('pos', 'order') if k in h}
    h.clear(); h.update({'hero': new, **keep, **extra})
    return s


dark = load('experiments/v39/base/dark39-user.json')['side']
team('dark', "The user's Dark (best-known builds, docs/builds.md).", dark)

blue = load('experiments/v34/accounts/acct-blue--base.json')['side']
team('blue-artemis', 'Blue Tohka with Artemis (round v34 base).', blue)
for f in ('poseidon', 'atanith', 'crassus'):
    side = load(f'experiments/v34/accounts/acct-blue--{f}-for-artemis.json')['side']
    team(f'blue-{f}', f'Blue Tohka with {f.title()} in place of Artemis (round v34).', side)

ow = load('experiments/v39/base/ow39-lupin.json')['side']
ow = swap(ow, 'lupin', 'gullveig')
k = next(h for h in ow['heroes'] if h['hero'] == 'kotori-itsuka'); k['subclass'] = 'Martyr'
team('ow-gullveig', "The user's global Otherworld: Gullveig flex (Lupin's slot and order), Kotori on Martyr, loadout of ow39-lupin.", ow)

g = load('experiments/v38/teams/green38--jade-red1.json')['side']
team('green-poseidon', 'Green Kurumi, Kurumi Red 1 (star 13, Divinity 0), Poseidon, jade wyrm (round v38).', g)
ga = load('experiments/v34/accounts/acct-green--artemis.json')['side']
kk = next(h for h in ga['heroes'] if h['hero'] == 'kurumi-tokisaki'); kk.update({'star': 13, 'awake': 0})
team('green-artemis', 'Green Kurumi with Artemis (round v34), Kurumi Red 1 (star 13, Divinity 0), jade wyrm.', ga)
print(sorted(os.listdir(os.path.join(HERE, 'teams'))))
