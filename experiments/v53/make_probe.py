"""Round v53 cloud probe (2026-12-18): what each global unit adds as a fifth team member in Guild Conquest.

Every global unit outside the user's main Otherworld is put in one team of four (the probe team) with three cheap
partners of other classes (guardian Drasill 1, warrior Asteros 3, priest Caligula 8; a partner of the unit's own
class is replaced by archer Lorillin 7). The probe team fights the boss together with the user's Otherworld (main team,
experiments/ruins/teams/ow-gullveig.json). Baseline: the same with only the three partners. Bosses 99016 (copy 9200301,
set 3) and 99009 (copy 9200201, set 2), no round theme, 30m. The unit's value = boss damage over the baseline (its
own damage plus what it adds to the others: debuffs on the boss, support), and its own damage.

    python3 -I experiments/v53/make_probe.py   # writes experiments/v53/probe.json
"""
import json, os
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
H = json.load(open(os.path.join(ROOT, 'experiments/v53/heroes.json')))
srv = json.load(open(os.path.join(ROOT, 'sim/servers.json')))
# not on global (servers.json notGlobal, scheduled after 2026-12-18; Urd and Erato: findings), Tohka is out (2026-12-17)
excl = set(srv['notGlobal']) | {k for k, d in srv['scheduled'].items() if d > '2026-12-18'} | {'urd', 'erato'}
main = json.load(open(os.path.join(ROOT, 'experiments/ruins/teams/ow-gullveig.json')))['side']
ow = {h['hero'] for h in main['heroes']}
POS = {'guardian': 1, 'warrior': 4, 'assassin': 4, 'archer': 7, 'mage': 6, 'priest': 8}
PARTNERS = {'guardian': ('drasill', 1), 'warrior': ('asteros', 3), 'priest': ('caligula', 8)}
FILL = ('lorillin', 7)
seen, cases = set(), []
def team(unit=None, cls=None):
    ps = [PARTNERS[c] for c in ('guardian', 'warrior', 'priest') if c != cls]
    if cls in PARTNERS: ps.append(FILL)
    hs = [{'hero': h, 'pos': p, 'order': i + 1} for i, (h, p) in enumerate(ps)]
    if unit: hs.insert(0, {'hero': unit, 'pos': POS[cls], 'order': 0})
    return {'heroes': hs, 'wyrm': None}
cases.append({'name': 'base', 'allies': [team()]})
for h in H:
    slug = h['slug']
    if slug in excl or slug in ow or slug in ('drasill', 'asteros', 'caligula', 'lorillin'): continue
    ref = slug if slug not in seen else f"hero-{h['id']}"
    name = slug if slug not in seen else f"{slug}-{h['id']}"
    seen.add(slug)
    cases.append({'name': name, 'allies': [team(ref, h['cls'])]})
doc = {'baseline': 'base', 'tier': '30m', 'copies': [9200301, 9200201], 'left': main, 'cases': cases}
json.dump(doc, open(os.path.join(ROOT, 'experiments/v53/probe.json'), 'w'), indent=1)
print(len(cases), 'cases')
