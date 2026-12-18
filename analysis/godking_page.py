#!/usr/bin/env python3
"""Godking Clash tier list as Design-canvas artboards, from analysis/godking_tiers.py --json.

    python3 -I analysis/godking_page.py TIERS.json OUT_ROOT [--title "..."] [--note "..."]

Writes OUT_ROOT/project/canvas.json, Main.dc.html (the tier list, for screenshots; every NP owner twice, with and without its NP, whether or
not the NP is out on global (user, 2026-12-15), when the results hold both spots) and Matchups.dc.html (Elo top,
counterpicks, matchup specialists, season standouts; NP dependence when the two-spot grids are in). Names only, no
unit art. Per the user (2026-12-15) the tier list shows no factions, classes, vs-NP-field rate or HP left.
"""
import argparse, html, json, math, os
from datetime import datetime, timezone

NAMES = {'kurumi-tokisaki': 'Kurumi', 'tohka-yatogami': 'Tohka', 'kotori-itsuka': 'Kotori', 'zagrus': 'Zagreus',
         'huginn-and-muninn': 'Huginn & Muninn', 'xuanwu': 'Xuan Wu', 'medusa-5503': 'Medusa (SSR)',
         'cleopatra-6503': 'Cleopatra (SSR)', 'oberonnie-1403': 'Oberonnie (SR)', 'pan-junbao': 'Pan Junbao',
         'van-helsing': 'Van Helsing', 'white-tiger': 'White Tiger', 'azure-dragon': 'Azure Dragon',
         'vermilion-bird': 'Vermilion Bird', 'dartagnan': "D'Artagnan", 'marie-rose': 'Marie Rose'}
TIER_COLOR = {'S': '#F87171', 'A': '#FB923C', 'B': '#FACC15', 'C': '#4ADE80', 'D': '#60A5FA', 'E': '#A1A1AA'}
TIER_NOTE = {'S': '85%+', 'A': '70-84%', 'B': '55-69%', 'C': '40-54%', 'D': '25-39%', 'E': 'under 25%'}
W, COLS = 1600, 6
FONT = '<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin><link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&amp;family=Space+Grotesk:wght@600;700&amp;display=swap" rel="stylesheet">'
e = lambda s: html.escape(str(s), quote=True)
pct = lambda x: f'{round(100 * x)}%'


def name(base):
    return NAMES.get(base, ' '.join(w.capitalize() for w in base.split('-')))


R1 = {}  # Red 1 results per entry (round v52), filled in main() when the JSON has them


def chip(s, x=None):
    np_badge = ''
    if s['np']:
        np_badge = ('<span style="font: 600 11px Inter, sans-serif; color: #9AA4B2; border: 1px solid #4A5468; border-radius: 4px; padding: 1px 5px; white-space: nowrap; flex-shrink: 0">no NP</span>'
                    if s['noNp'] else
                    f'<span style="font: 700 11px Inter, sans-serif; color: #1A1406; background: #E2B33C; border-radius: 4px; padding: 2px 6px; flex-shrink: 0">NP</span>')
    flag = f'<span title="NP-dependent" style="font: 700 15px Inter, sans-serif; color: #F59E0B">{e(s["flag"])}</span>' if s.get('flag') else ''
    m1 = R1.get(x, {}).get('mark', '') if x else ''
    if m1:
        flag += f'<span title="big drop at Red 1" style="font: 700 12px Inter, sans-serif; color: #F87171; letter-spacing: -1px">{m1}</span>'
    border = '1px solid #2E3648'
    soon = ''
    return (f'<div style="display: flex; align-items: center; gap: 7px; padding: 8px 9px; border-radius: 8px; background: #1F2633; border: {border}; min-width: 0">'
            f'<span style="font: 600 {13 if len(name(s["base"])) > 14 else 14 if len(name(s["base"])) > 12 else 15}px Inter, sans-serif; color: #F3F4F6; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; min-width: 0{"; letter-spacing: -0.3px" if len(name(s["base"])) > 12 else ""}">{e(name(s["base"]))}</span>'
            f'{np_badge}{flag}{soon}'
            f'<span style="margin-left: auto; flex-shrink: 0; font: 500 13px Inter, sans-serif; color: #B8C0CC">{pct(s["m"])}</span></div>')


def page(title, body, w, h):
    return f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>{e(title)}</title>
<script src="./support.js"></script>
</head>
<body>
<x-dc>
<helmet>
{FONT}
<style>
body{{margin:0}}
</style>
</helmet>
{body}
</x-dc>
<script type="text/x-dc" data-dc-script data-props='{{"$preview":{{"width":{w},"height":{h}}}}}'>
class Component extends DCLogic {{
renderVals() {{
return {{}};
}}
}}
</script>
</body>
</html>
'''


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('json')
    ap.add_argument('root')
    ap.add_argument('--title', default='Godking Clash 1v1 tier list')
    ap.add_argument('--note', default='')
    a = ap.parse_args()
    d = json.load(open(a.json))
    spots = d['spots']
    red1 = d.get('red1', {})
    R1.update(red1.get('entries', {}))
    order = sorted(spots, key=lambda x: -spots[x]['m'])
    seasons = d['seasons']
    os.makedirs(os.path.join(a.root, 'project'), exist_ok=True)

    # ---- Main: the tier list ----
    rows, height = [], 0
    for t, _ in d['tiers']:
        members = [spots[x] for x in order if spots[x]['tier'] == t]
        if not members:
            continue
        n = math.ceil(len(members) / COLS)
        hh = max(n * 37 + (n - 1) * 8 + 24, 96)
        height += hh + 10
        rows.append(f'''<div style="display: flex; gap: 12px; align-items: stretch">
<div style="width: 112px; flex-shrink: 0; border-radius: 10px; background: {TIER_COLOR[t]}; display: flex; flex-direction: column; align-items: center; justify-content: center; gap: 2px">
<span style="font: 700 44px 'Space Grotesk', sans-serif; color: #111318; line-height: 1">{t}</span>
<span style="font: 600 12px Inter, sans-serif; color: #111318">{TIER_NOTE[t]}</span>
</div>
<div style="flex: 1; min-width: 0; border-radius: 10px; background: #161B24; padding: 12px; display: grid; grid-template-columns: repeat({COLS}, minmax(0, 1fr)); gap: 8px; align-content: start">
{''.join(chip(spots[x], x) for x in order if spots[x]['tier'] == t)}
</div>
</div>''')
    season_txt = f'Average over the {len(seasons)} season themes' if len(seasons) > 1 else f'{seasons[0].capitalize()} season'
    nunits = len({s["base"] for s in spots.values()})
    legend = ('<div style="display: flex; flex-wrap: wrap; gap: 22px; align-items: center; font: 500 14px Inter, sans-serif; color: #C9D0DA">'
              '<span style="display: flex; gap: 8px; align-items: center"><span style="font: 700 11px Inter, sans-serif; color: #1A1406; background: #E2B33C; border-radius: 4px; padding: 2px 6px">NP</span>with its Noble Phantasm</span>'
              '<span style="display: flex; gap: 8px; align-items: center"><span style="font: 600 11px Inter, sans-serif; color: #9AA4B2; border: 1px solid #4A5468; border-radius: 4px; padding: 1px 5px">no NP</span>without it</span>'
              '<span><b style="color: #F59E0B">‡</b> heavily NP-dependent (15+ pts) &#160; <b style="color: #F59E0B">†</b> 8-14 pts</span>'
              + (f'<span><b style="color: #F87171">▼▼</b> / <b style="color: #F87171">▼</b> much / clearly bigger drop than usual at Red 1, marked on entries without their NP (average {round(100 * red1["average_mid"])} pts)</span>' if red1 else '')
              + '<span>% = win rate against every other unit</span></div>')
    header_h = 200
    footer = (f'<div style="font: 400 13px Inter, sans-serif; color: #9AA4B2; line-height: 1.5">{e(a.note)}</div>' if a.note else '')
    H = header_h + height + (56 if a.note else 16) + 48
    main_body = f'''<div style="width: {W}px; min-height: {H}px; box-sizing: border-box; padding: 48px 56px; background: #0F1218; display: flex; flex-direction: column; gap: 10px; font-family: Inter, sans-serif">
<div style="display: flex; flex-direction: column; gap: 10px; margin-bottom: 18px">
<h1 style="margin: 0; font: 700 52px 'Space Grotesk', sans-serif; color: #F9FAFB; letter-spacing: -0.5px">{e(a.title)}</h1>
<p style="margin: 0; font: 500 17px Inter, sans-serif; color: #C9D0DA">{e(season_txt)} &#183; {nunits} units, {len(spots)} spots &#183; every unit against every other, both sides &#183; 30M accounts, equal CP, default builds, 120 s</p>
{legend}
</div>
{''.join(rows)}
{footer}
</div>'''
    with open(os.path.join(a.root, 'project', 'Main.dc.html'), 'w') as f:
        f.write(page(a.title, main_body, W, H))

    # ---- Matchups ----
    elo_order = sorted(spots, key=lambda x: -spots[x]['elo'])
    top_n = 20
    elo_rows = ''.join(
        f'<div style="display: grid; grid-template-columns: 36px minmax(0, 1fr) 64px 54px; gap: 10px; padding: 7px 10px; border-radius: 6px; background: {"#1F2633" if i % 2 == 0 else "#19202B"}; font: 500 14px Inter, sans-serif; color: #E5E7EB">'
        f'<span style="color: #9AA4B2">{i + 1}</span><span style="font-weight: 600; white-space: nowrap; overflow: hidden; text-overflow: ellipsis">{e(name(spots[x]["base"]))}{" (no NP)" if spots[x]["noNp"] and spots[x]["np"] else (" (NP)" if spots[x]["np"] else "")}</span>'
        f'<span style="text-align: right">{round(spots[x]["elo"])}</span><span style="text-align: right; color: #B8C0CC">{pct(spots[x]["m"])}</span></div>'
        for i, x in enumerate(elo_order[:top_n]))
    disp = lambda x: name(spots[x]['base']) + (' (no NP)' if spots[x]['noNp'] and spots[x]['np'] else (' (NP)' if spots[x]['np'] else ''))
    counter_items = []
    for y in elo_order[:14]:
        cs = d['counters'].get(y, [])
        txt = ', '.join(f'{e(disp(x))} <span style="color: #9AA4B2">{pct(r)}</span>' for x, r, _ in cs[:5]) if cs else '<span style="color: #9AA4B2">none</span>'
        extra = ''
        if len(cs) < 2:
            # next hardest matchup (any rating), with every opponent tied at that rate (user, 2026-12-18)
            seen = {x for x, _, _ in cs}
            rest = [(x, r) for x, r in d.get('hardest', {}).get(y, []) if x not in seen and r > .5]
            if rest:
                r0 = rest[0][1]
                tied = [x for x, r in rest if abs(r - r0) < 1e-9][:4]
                extra = (f'<div style="font: 500 13px Inter, sans-serif; color: #9AA4B2; margin-top: 2px">next hardest: '
                         + ', '.join(e(disp(x)) for x in tied) + f' {pct(r0)}</div>')
        counter_items.append(f'<div style="padding: 9px 12px; border-radius: 6px; background: #1F2633; font: 500 14px Inter, sans-serif; color: #E5E7EB; line-height: 1.45"><b style="color: #F9FAFB">{e(disp(y))}</b> loses to {txt}{extra}</div>')
    def specialists(key, n=8):
        pool = [x for x in spots if spots[x]['m'] >= .4]
        best = sorted(pool, key=lambda x: -spots[x][key])[:n]
        return ''.join(f'<div style="display: flex; justify-content: space-between; padding: 7px 10px; border-radius: 6px; background: #1F2633; font: 500 14px Inter, sans-serif; color: #E5E7EB"><span style="font-weight: 600">{e(disp(x))}</span><span><span style="color: #4ADE80">{round(100 * spots[x][key]):+d}</span> <span style="color: #9AA4B2">({pct(spots[x]["m"])} overall)</span></span></div>' for x in best)
    stand = ''
    if len(seasons) > 1:
        for t in seasons:
            ups = sorted(d['standouts'].get(t, []), key=lambda r: -abs(r[1]))
            items = ', '.join(f'{e(disp(x))} <span style="color: {"#4ADE80" if v > 0 else "#F87171"}">{round(100 * v):+d}</span>' for x, v in ups[:6]) or '<span style="color: #9AA4B2">none</span>'
            stand += f'<div style="padding: 8px 12px; border-radius: 6px; background: #1F2633; font: 500 14px Inter, sans-serif; color: #E5E7EB; line-height: 1.45"><b style="color: #F9FAFB">{e(t.capitalize())}</b>: {items}</div>'
    dep = d.get('dep', {})
    dep_html = ''
    if dep:
        dl = sorted(dep.items(), key=lambda kv: -kv[1]['d'])[:16]
        dep_html = ('<div style="display: flex; flex-direction: column; gap: 6px"><h2 style="margin: 0 0 6px; font: 700 24px \'Space Grotesk\', sans-serif; color: #F9FAFB">Most NP-dependent</h2>'
                    + ''.join(f'<div style="display: flex; justify-content: space-between; padding: 7px 10px; border-radius: 6px; background: #1F2633; font: 500 14px Inter, sans-serif; color: #E5E7EB"><span style="font-weight: 600">{e(name(u))}</span><span>{pct(v["w"])} &#8594; {pct(v["wo"])} <span style="color: #F59E0B">{round(100 * v["d"]):+d}</span></span></div>' for u, v in dl)
                    + '</div>')
    col = lambda title, sub, inner: (f'<div style="display: flex; flex-direction: column; gap: 6px; min-width: 0"><h2 style="margin: 0; font: 700 24px \'Space Grotesk\', sans-serif; color: #F9FAFB">{title}</h2>'
                                     f'<p style="margin: 0 0 6px; font: 400 13px Inter, sans-serif; color: #9AA4B2; line-height: 1.45">{sub}</p>{inner}</div>')
    red1_html, red1_h = '', 0
    if red1:
        ent = red1['entries']
        row1 = lambda x, v: (f'<div style="display: flex; justify-content: space-between; gap: 10px; padding: 7px 10px; border-radius: 6px; background: #1F2633; font: 500 14px Inter, sans-serif; color: #E5E7EB">'
                             f'<span style="font-weight: 600">{e(disp(x))} <span style="color: #F87171">{v["mark"]}</span></span>'
                             f'<span>{pct(v["diamond"])} &#8594; {pct(v["red1"])} <span style="color: #F87171">{-round(100 * v["loss"]):+d}</span></span></div>')
        hard = sorted([(x, v) for x, v in ent.items() if v['mark']], key=lambda kv: -kv[1]['elo'])
        easy = sorted([(x, v) for x, v in ent.items() if v['diamond'] >= .6 and not v.get('np')], key=lambda kv: kv[1]['elo'])[:10]
        half = (len(hard) + 1) // 2
        red1_html = (f'<div style="display: flex; flex-direction: column; gap: 8px"><h2 style="margin: 0; font: 700 28px \'Space Grotesk\', sans-serif; color: #F9FAFB">At Red 1</h2>'
                     f'<p style="margin: 0 0 6px; font: 400 14px Inter, sans-serif; color: #9AA4B2; line-height: 1.45; max-width: 1200px">Each entry at Red 1 (no Divinity, no star-19 talent tier, the NP without its Red 6 and Divinity 3 parts) and 10% less CP, against the Diamond field, no season. '
                     f'Average drop (units at 20%+ at Diamond): <b style="color: #E5E7EB">{round(100 * red1["average_mid"])} points</b> of win rate without an NP, {round(100 * red1["average_np"])} with one (it loses its Red 6 and Divinity 3 parts too). '
                     f'Marks only on entries without their NP, since an NP unit is assumed at Divinity 3: a drop well above their average once the squeeze near 0% and 100% is taken out (Elo scale: ▼▼ {round(red1["heavy"])}+, ▼ {round(red1["some"])}+, average {round(red1["elo_average"])}).</p>'
                     f'<div style="display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 32px; align-items: start">'
                     + col('Hit hardest', 'Entries without their NP, Diamond &#8594; Red 1 win rate.', ''.join(row1(x, v) for x, v in hard[:half]))
                     + col('&#160;', '&#160;', ''.join(row1(x, v) for x, v in hard[half:]))
                     + col('Barely affected', 'Smallest drops among entries without their NP at 60%+ at Diamond.', ''.join(row1(x, v) for x, v in easy))
                     + '</div></div>')
        red1_h = 230 + max(half, len(easy)) * 38
    n_dep = min(len(dep), 16)
    col3 = 2 * (80 + 8 * 36) + (90 + n_dep * 36 if n_dep else 0) + 44
    n_lines = sum(2 if len(d['counters'].get(y, [])) < 2 else 1 for y in elo_order[:14]) + sum(len(d['counters'].get(y, [])) >= 4 for y in elo_order[:14])
    MH = red1_h + 200 + max(110 + top_n * 30, 110 + 14 * 48 + (n_lines - 14) * 21, col3) + (90 + 38 * len(seasons) if len(seasons) > 1 else 0)
    match_body = f'''<div style="width: {W}px; min-height: {MH}px; box-sizing: border-box; padding: 48px 56px; background: #0F1218; display: flex; flex-direction: column; gap: 28px; font-family: Inter, sans-serif">
<h1 style="margin: 0; font: 700 44px 'Space Grotesk', sans-serif; color: #F9FAFB">Matchups and counterpicks</h1>
<div style="display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 32px; align-items: start">
{col('Elo top 20', 'Bradley-Terry rating over every fight: separates the 95%+ units by how they do against each other.', elo_rows)}
{col('Counterpicks', 'Lower-rated units that beat a top unit 75%+ of the time (their win rate against it), up to 5; for a unit with only one, its next hardest matchup at any rating.', ''.join(counter_items))}
<div style="display: flex; flex-direction: column; gap: 22px; min-width: 0">
{col('Into tanks', 'Win rate against guardians minus overall (units at 40%+ overall).', specialists('into_tanks'))}
{col('Into long fights', 'Win rate against the slowest third of the field minus overall.', specialists('into_slow'))}
{dep_html}
</div>
</div>
{col('Season standouts', 'Units 5+ points above or below their average in one season theme.', stand) if stand else ''}
{red1_html}
</div>'''
    with open(os.path.join(a.root, 'project', 'Matchups.dc.html'), 'w') as f:
        f.write(page('Matchups and counterpicks', match_body, W, MH))

    canvas = {"v": 3, "createdOnFiles": {"v": 1, "at": datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')},
              "title": a.title, "launch": {"view": "canvas"}, "pages": [],
              "boards": {"Main.dc.html": {"x": 0, "y": 0, "w": W, "h": H, "title": "Tier list"},
                         "Matchups.dc.html": {"x": W + 80, "y": 0, "w": W, "h": MH, "title": "Matchups and counterpicks"}},
              "order": ["Main.dc.html", "Matchups.dc.html"], "notes": {}, "designSystems": []}
    with open(os.path.join(a.root, 'project', 'canvas.json'), 'w') as f:
        json.dump(canvas, f, indent=1)
    print(f'Main {W}x{H}, Matchups {W}x{MH}')


if __name__ == '__main__':
    main()
