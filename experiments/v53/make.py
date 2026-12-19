"""Round v53 (planned 2026-12-18): Guild Conquest, the four teams of four next to the user's Otherworld.

Mode (docs/mechanics-notes.md, "Guild Conquest and Union Conquer"): the account's five teams fight one boss together
for 120 s, the score is the damage dealt. Main team: the user's global Otherworld with its wyrm (Kotori, Asmodeus,
Faust, Spimo, Gullveig, Loki; experiments/ruins/teams/ow-gullveig.json; user 2026-12-18: "otherworld is a very good main
team"). Four teams of four: no wyrm, no hero twice across the five teams, no class twice within a team of four, any
unit out on global (user 2026-12-18).

Baseline lineup (L0, a judgment from the cloud probe, experiments/v53/make_probe.py): every team of four has a guardian
and a priest, because the probe's teams with weak partners were wiped and dealt almost nothing.
  T2: Xuan Wu 1, Tohka 4, Artemis 6 (Ranger), Ophelia 8
  T3: Pompey 1, Lilith 3, Kurumi 7, Atanith 8
  T4: Salome 1, Saad 3, Aibell 6, Morgana 8
  T5: Caesar 1, Azure Dragon 4, Poseidon 6, Hel 8

Screen (one change at a time from L0):
  swap  every global unit not in the lineup, into the same-class slot of every team of four that has that class
        (a class a team lacks isn't offered there: it would need a second change);
  out   each of the 16 units of the teams of four taken out (its slot empty), to see what each one is worth.
Bosses 99009 (copy 9200201, sets 2 / 4 / 5) and 99016 (copy 9200301, set 3), no round theme, 30m, seeds 0-3.

    python3 -I experiments/v53/make.py   # writes experiments/v53/screen.json
"""
import json, os, copy
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
H = json.load(open(os.path.join(ROOT, 'experiments/v53/heroes.json')))
srv = json.load(open(os.path.join(ROOT, 'sim/servers.json')))
excl = set(srv['notGlobal']) | {k for k, d in srv['scheduled'].items() if d > '2026-12-18'} | {'urd', 'erato'}
main = json.load(open(os.path.join(ROOT, 'experiments/ruins/teams/ow-gullveig.json')))['side']
used_main = {h['hero'] for h in main['heroes']}
cls_of = {h['slug']: h['cls'] for h in H}

def U(hero, pos, order, **x):
    return {'hero': hero, 'pos': pos, 'order': order, **x}

L0 = [
    [U('xuanwu', 1, 2), U('tohka-yatogami', 4, 1), U('artemis', 6, 0, subclass='Ranger'), U('ophelia', 8, 3)],
    [U('pompey', 1, 3), U('lilith', 3, 1), U('kurumi-tokisaki', 7, 0), U('atanith', 8, 2)],
    [U('salome', 1, 3), U('saad', 3, 2), U('aibell', 6, 0), U('morgana', 8, 1)],
    [U('caesar', 1, 3), U('azure-dragon', 4, 1), U('poseidon', 6, 0), U('hel', 8, 2)],
]
for t in L0:
    cs = [cls_of[h['hero']] for h in t]
    assert len(set(cs)) == len(cs), t
used = used_main | {h['hero'] for t in L0 for h in t}
assert len(used) == 22

def lineup(teams):
    return [{'heroes': t, 'wyrm': None} for t in teams]

cases = [{'name': 'L0', 'allies': lineup(L0)}]
# out: each unit of the teams of four removed
for k, t in enumerate(L0):
    for h in t:
        teams = copy.deepcopy(L0)
        teams[k] = [x for x in teams[k] if x['hero'] != h['hero']]
        cases.append({'name': f'out {h["hero"]} (T{k + 2})', 'allies': lineup(teams)})
# swap: every other global unit into each same-class slot
seen = set()
for h in H:
    slug = h['slug']
    if slug in excl or slug in used: continue
    ref = slug if slug not in seen else f"hero-{h['id']}"
    label = slug if slug not in seen else f"{slug}-{h['id']}"
    seen.add(slug)
    for k, t in enumerate(L0):
        for i, x in enumerate(t):
            if cls_of[x['hero']] != h['cls']: continue
            teams = copy.deepcopy(L0)
            teams[k][i] = {**{kk: v for kk, v in x.items() if kk in ('pos', 'order')}, 'hero': ref}
            cases.append({'name': f'{label} for {x["hero"]} (T{k + 2})', 'allies': lineup(teams)})

doc = {'baseline': 'L0', 'tier': '30m', 'copies': [9200201, 9200301], 'left': main, 'cases': cases}
json.dump(doc, open(os.path.join(ROOT, 'experiments/v53/screen.json'), 'w'), indent=1)
print(len(cases), 'cases,', len(cases) * 2, 'battles a seed')
