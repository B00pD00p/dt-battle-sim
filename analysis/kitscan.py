"""Static kit scan over dtwiki character text (live numbers): per unit, the biggest skill ratios and utility flags.

Usage: python3 -I analysis/kitscan.py [--csv out.csv]
Reads local/wiki/characters.json. Ratios use the top of each range ("162-258%" -> 258). A ratio multiplied by
"N times" / "N instances" in the same sentence is multiplied out. This is a triage tool for picking units to test,
not a damage model: it ignores cast frequency, targets hit and conditions.
"""
import os, sys, re, json, csv
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import paths as DTP

W = json.load(open(DTP.WIKI_CHARS))
RANK = {'UR': 5, 'SSR EX': 4, 'SSR+': 3, 'SSR': 2, 'SR': 1, 'R': 0}
STAT = r"(Attack|ATK|Max HP|MDEF|PDEF|Physical Defense|Magic Defense|current shield value|shield value|HP lost|current HP)"
PCT = re.compile(r"(?:(\d+)\s+times\s+)?(\d+(?:\.\d+)?)(?:-(\d+(?:\.\d+)?))?%\s+of\s+(?:the\s+)?(?:caster's\s+|own\s+|its\s+|target's\s+|their\s+)?" + STAT, re.I)
FLAGS = {
    'dispel': r"dispel|remove[sd]? \w* ?buff|purif",
    'cleanse': r"remove[sd]? (all )?(of own )?debuff|cleanse",
    'cc': r"\b(stun|freez|petrif|silenc|taunt|knock|airborne|fear|charm|sleep|imprison|bind|root)",
    'cc_immune': r"immune to control|control immunity|unstoppable",
    'od_gain': r"overdrive point|energy|overdrive cooldown|cooldown of \[",
    'team_buff': r"(all allies|allied luminaries|all allied)",
    'revive': r"reviv|resurrect|return to life",
    'invuln': r"invincib|immune to (all )?damage|cannot die|undying",
    'dmg_reduction': r"damage reduction|reduces damage taken",
    'shield': r"shield",
    'summon': r"summon",
    'true_dmg': r"true damage",
    'enemy_maxhp': r"of (the )?target's max hp|of their max hp|of max hp of",
    'stat_steal': r"steal",
    'debuff_enemy': r"reduc\w+ (the )?(enemy|target)|vulnerab|{\w*_down}",
}

def texts(c):
    out = []
    t = c.get('talent') or {}
    lv = (t.get('talent_levels') or [])[-1:]
    for l in lv: out.append(('talent', l.get('effect', '')))
    for s in c.get('skills') or []: out.append((s.get('type', ''), s.get('description', '')))
    for dv in c.get('divinity') or []:
        if dv.get('level', 0) <= 3:
            for ch in dv.get('choices', []): out.append((f"div{dv['level']}", ch.get('description', '')))
    return out

def scan(c):
    row = {'slug': c['slug'], 'quality': c.get('quality'), 'class': c.get('character_class'), 'factions': '/'.join(c.get('factions') or [])}
    best = {}
    allt = ''
    for kind, tx in texts(c):
        allt += ' ' + tx
        tot = 0.0
        for m in PCT.finditer(tx):
            n = int(m.group(1) or 1); hi = float(m.group(3) or m.group(2)); stat = m.group(4).lower()
            key = 'atk' if stat in ('attack', 'atk') else 'hp' if 'max hp' in stat else 'shield' if 'shield' in stat else 'def' if ('def' in stat or 'defense' in stat) else 'other'
            if key == 'atk': tot += n * hi
            best[key] = max(best.get(key, 0), n * hi)
        if tot: row['atk%_' + kind.split()[0].lower()] = round(tot)
    row['max_atk%'] = best.get('atk', 0); row['max_hp%'] = best.get('hp', 0)
    row['max_def%'] = best.get('def', 0); row['max_shield%'] = best.get('shield', 0)
    low = allt.lower()
    for k, rx in FLAGS.items(): row[k] = len(re.findall(rx, low))
    return row

def main():
    by = {}
    for c in W:
        base = re.sub(r'_(ssr_plus|ssr_ex|ssr|sr|r|ur)$', '', c['slug'])
        if base not in by or RANK.get(c.get('quality'), 0) > RANK.get(by[base].get('quality'), 0): by[base] = c
    rows = [scan(c) for c in by.values() if RANK.get(c.get('quality'), 0) >= 3]
    cols = sorted({k for r in rows for k in r}, key=lambda k: (k not in ('slug', 'quality', 'class', 'factions'), k))
    if '--csv' in sys.argv:
        with open(sys.argv[sys.argv.index('--csv') + 1], 'w', newline='') as f:
            w = csv.DictWriter(f, cols); w.writeheader(); [w.writerow(r) for r in rows]
    # outliers: top 12 by each ratio column, and units with many utility hits
    for k in ('atk%_overdrive', 'atk%_ultimate', 'atk%_special', 'atk%_secret', 'atk%_talent', 'max_hp%', 'max_def%', 'max_shield%'):
        top = sorted((r for r in rows if r.get(k)), key=lambda r: -r[k])[:12]
        print(f'== {k}:', ', '.join(f"{r['slug']} {r[k]}" for r in top))
    util = ['dispel', 'cleanse', 'cc', 'cc_immune', 'od_gain', 'team_buff', 'revive', 'invuln', 'dmg_reduction', 'summon', 'true_dmg', 'enemy_maxhp', 'stat_steal', 'debuff_enemy']
    print('== utility (keyword hits):')
    for r in sorted(rows, key=lambda r: -sum(min(r[k], 3) for k in util))[:30]:
        print(f"  {r['slug']:28}", ' '.join(f"{k}{r[k]}" for k in util if r[k]))

if __name__ == '__main__':
    main()
