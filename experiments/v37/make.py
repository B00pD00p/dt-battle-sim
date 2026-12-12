"""Round v37 (2026-12-12, cloud check): which relic makes Xuan Wu tankiest?

User: "a small check on Xuan Wu to see which relic makes her tankiest." Xuan Wu (hero 1607) has no Noble Phantasm of
her own, so the candidates are the 12 generic SSR relics (855001-855012). The site's default for her is the Dwarven
Codex (855008, +28 Bonus Damage on her area hits), which does nothing for survival.

Team: the user's Blue Tohka (Tohka slot 4, Azure Dragon slot 0, Xuan Wu slot 1, round v30 loadout; the same team as
experiments/v30/opp-blue, v34 acct-blue--base and v35 blue35--base). Only Xuan Wu's relic changes, at the tier's rank /
star (30M: rank 1, 4 stars). All variants have base "blue-tohka", so none plays the field's own Blue.

Run from the repo root: python3 -I experiments/v37/make.py   (writes experiments/v37/relics/)
Battles (cloud): node sim/league.mjs compare experiments/v37/relics --field teams-global --tier 30m --seeds 6, then the
base, Greatsword, Warhammer, Greatshield and Axe to 18 seeds. Analysis: experiments/v37/xw_survival.py, xw_stats.mjs.
"""
import copy, json, os

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(ROOT, 'experiments/v37/relics')
SRC = 'experiments/v30/opp-blue/blue-tohka.json'
RELICS = ['star_crystal_greatsword', 'star_crystal_spear', 'star_crystal_bow', 'star_crystal_greathammer', 'dwarven_musket',
          'dwarven_warhammer', 'dwarven_axe', 'dwarven_codex', 'elven_quiver', 'elven_shortsword', 'elven_greatshield',
          'sword_of_the_elf_king']

os.makedirs(OUT, exist_ok=True)
for f in os.listdir(OUT):
    if f.endswith('.json'):
        os.remove(os.path.join(OUT, f))
base = json.load(open(os.path.join(ROOT, SRC)))
for slug in RELICS:
    side = copy.deepcopy(base['side'])
    xw = [h for h in side['heroes'] if h['hero'] == 'xuanwu']
    assert len(xw) == 1
    xw[0]['np'] = {'id': slug}
    tid = 'blue37--' + ('base-' if slug == 'dwarven_codex' else '') + slug.replace('_', '-')
    team = {'id': tid, 'base': 'blue-tohka', 'name': tid,
            'notes': f"User's Blue Tohka (slot-4 Tohka, round v30 loadout) with Xuan Wu on {slug}" + (' (her site default)' if slug == 'dwarven_codex' else '') + f'. From {SRC}.',
            'side': side}
    with open(os.path.join(OUT, tid + '.json'), 'w') as fh:
        json.dump(team, fh, indent=1)
        fh.write('\n')
print(len(RELICS), 'teams')
