#!/usr/bin/env python3
"""Searchable Godking Clash tier list (one HTML page to share by link, e.g. on Discord), from godking_tiers.py --json.

    python3 -I analysis/godking_search.py TIERS.json UNITS.json OUT.html [--title "..."] [--season-note "..."]

One row per unit: tier and win rate with its NP and without it side by side, the NP's gain, Elo and the matchups it
loses. Search by unit or NP name; filter by tier and NP owners; sort by win rate, name or NP gain. Names only.
"""
import argparse, html, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from godking_page import name

TIERS = ['S', 'A', 'B', 'C', 'D', 'E']


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('json'); ap.add_argument('units'); ap.add_argument('out')
    ap.add_argument('--title', default='Godking Clash 1v1 tier list')
    ap.add_argument('--season-note', default='')
    a = ap.parse_args()
    d = json.load(open(a.json)); units = json.load(open(a.units))
    spots = d['spots']
    red1 = d.get('red1', {})
    R1 = red1.get('entries', {})

    def disp(x):
        s = spots[x]
        return name(s['base']) + (' (no NP)' if s['noNp'] and s['np'] else (' (NP)' if s['np'] else ''))

    rows = {}
    for x, s in spots.items():
        b = s['base']
        r = rows.setdefault(b, {'n': name(b), 'np': units.get(b, {}).get('npName') or '', 'tw': bool(s.get('tw')),
                                'soon': s.get('forecast') or '', 'w': None, 'o': None})
        entry = {'t': s['tier'], 'm': round(100 * s['m']), 'e': round(s['elo']),
                 'l': [[name(y), round(100 * v)] for y, v in s['worst']]}
        if x in R1:
            entry['r'] = {'r': round(100 * R1[x]['red1']), 'd': round(100 * R1[x]['loss']), 'k': R1[x]['mark'], 'e': round(R1[x]['elo'])}
        if s['np'] and s['noNp']:
            r['o'] = entry
        else:
            r['w'] = entry
    data = []
    for b, r in rows.items():
        best = max([x for x in (r['w'], r['o']) if x], key=lambda x: x['m'])
        data.append({'n': r['n'], 'np': r['np'], 'tw': r['tw'], 'soon': r['soon'], 'w': r['w'], 'o': r['o'],
                     'g': (r['w']['m'] - r['o']['m']) if r['w'] and r['o'] else None, 'b': best['m'], 'e': best['e']})
    data.sort(key=lambda r: -r['b'])
    n_units, n_np = len(data), sum(1 for r in data if r['o'])
    js = json.dumps(data, separators=(',', ':')).replace('</', '<\\/')
    t = html.escape(a.title)
    note = html.escape(a.season_note)
    page = f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{t}</title>
<meta name="claude:search" content="A searchable tier list for Dragon Traveler's Godking Clash 1v1 mode. Type a unit or Noble Phantasm name to find its tier and win rate with and without its NP, filter by tier, and see which matchups it loses. Dark list with coloured tier badges, like a tier list maker.">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=Space+Grotesk:wght@600;700&display=swap" rel="stylesheet">
<style>
:root{{color-scheme:dark;--bg:#0F1218;--card:#161B24;--row:#1F2633;--line:#2E3648;--ink:#F3F4F6;--dim:#A3ACB9;--gold:#E2B33C;--S:#F87171;--A:#FB923C;--B:#FACC15;--C:#4ADE80;--D:#60A5FA;--E:#A1A1AA}}
*{{box-sizing:border-box;min-width:0}}
body{{margin:0;background:var(--bg);color:var(--ink);font:16px/1.5 Inter,system-ui,sans-serif;overflow-x:clip}}
h1,h2{{font-family:'Space Grotesk',Inter,sans-serif;line-height:1.05;margin:0}}
main{{max-width:1240px;margin:0 auto;padding:28px 16px 48px}}
button,input,select{{font:inherit;color:inherit}}
:focus-visible{{outline:2px solid var(--gold);outline-offset:2px}}
@media (prefers-reduced-motion:reduce){{*,*::before,*::after{{animation:none!important;transition:none!important}}}}
</style>
</head>
<body>
<main>
<style>
header p{{color:var(--dim);margin:8px 0 0;max-width:72ch}}
.bar{{position:sticky;top:0;z-index:2;background:var(--bg);padding:14px 0 12px;display:flex;flex-wrap:wrap;gap:10px;align-items:center;border-bottom:1px solid var(--line)}}
#q{{flex:1 1 260px;height:46px;border-radius:10px;border:1px solid var(--line);background:var(--card);padding:0 14px;font-size:17px}}
.chips{{display:flex;flex-wrap:wrap;gap:6px}}
.chip{{min-height:44px;min-width:44px;padding:0 12px;border-radius:10px;border:1px solid var(--line);background:var(--card);cursor:pointer;font-weight:600}}
.chip[aria-pressed=true]{{background:var(--ink);color:#111318;border-color:var(--ink)}}
.chip.t[aria-pressed=true]{{color:#111318}}
select{{height:44px;border-radius:10px;border:1px solid var(--line);background:var(--card);padding:0 10px}}
#count{{color:var(--dim);font-size:14px;margin:12px 0 4px}}
</style>
<header>
<h1 style="font-size:clamp(32px,5vw,48px)">{t}</h1>
<p>{n_units} units. {n_np} of them have a Noble Phantasm and are listed with it and without it, global or not. Win rate is against every other unit, both sides, at equal CP with default builds, 120 s. {note}</p>
</header>
<div class="bar" role="search">
<label for="q" style="position:absolute;left:-9999px">Search units</label>
<input id="q" type="search" placeholder="Search a unit or NP name" autocomplete="off">
<div class="chips" id="tiers">{''.join(f'<button class="chip t" type="button" data-t="{x}" aria-pressed="false">{x}</button>' for x in TIERS)}</div>
<div class="chips"><button class="chip" type="button" id="fnp" aria-pressed="false">Has NP</button><button class="chip" type="button" id="fr1" aria-pressed="false">Red 1 ▼</button></div>
<label for="sort" style="position:absolute;left:-9999px">Sort</label>
<select id="sort"><option value="b">Best win rate</option><option value="g">NP gain</option><option value="r">Red 1 drop</option><option value="n">Name</option></select>
</div>
<p id="count" aria-live="polite"></p>
<style>
table{{width:100%;border-collapse:separate;border-spacing:0 6px}}
th{{text-align:left;font-size:13px;font-weight:600;color:var(--dim);padding:4px 10px}}
td{{background:var(--row);padding:10px;vertical-align:middle}}
td:first-child{{border-radius:10px 0 0 10px}}td:last-child{{border-radius:0 10px 10px 0}}
.nm{{font-weight:700;font-size:17px}}
.np{{color:var(--dim);font-size:13px}}
.tag{{display:inline-block;font:700 11px Inter,sans-serif;border-radius:4px;padding:1px 5px;margin-left:6px;vertical-align:2px}}

.tb{{display:inline-grid;place-items:center;width:30px;height:30px;border-radius:7px;font:700 17px 'Space Grotesk',sans-serif;color:#111318;margin-right:8px}}
.pc{{font-weight:600}}.el{{color:var(--dim);font-size:13px}}
.gain{{font-weight:700;color:var(--gold)}}
.r1{{font-size:13px;color:var(--dim);margin-top:4px}}.dn{{color:#F87171;font-weight:600}}.mk{{color:#F87171;letter-spacing:-1px}}
.loss{{font-size:14px;color:var(--dim)}}.loss b{{color:var(--ink);font-weight:600}}
summary{{display:inline-flex;align-items:center;min-height:44px;cursor:pointer;color:var(--gold);font-weight:600}}details[open] summary{{min-height:32px}}
.na{{color:var(--dim)}}
@media(max-width:760px){{table{{font-size:14px}}thead{{display:none}}tr{{display:grid;grid-template-columns:1fr 1fr;background:var(--row);border-radius:10px;margin-bottom:8px;padding:6px}}td{{background:none;padding:6px}}td:first-child,td.loss{{grid-column:1/-1}}td::before{{content:attr(data-l);display:block;font-size:12px;color:var(--dim)}}td:first-child::before{{display:none}}}}
</style>
<table>
<thead><tr><th>Unit</th><th>Win rate (with NP)</th><th>Without its NP</th><th>NP gain</th><th>Loses most to</th></tr></thead>
<tbody id="rows"></tbody>
</table>
<p style="color:var(--dim);font-size:14px;margin-top:20px">Tiers: S 85%+, A 70-84%, B 55-69%, C 40-54%, D 25-39%, E under 25%. "Loses most to" lists its worst matchups (its win rate in brackets; opponents with and without their NP averaged), for the NP version when it has one: the three hardest, and every other losing matchup under "more". Red 1: the unit at Red 1 (no Divinity, no star-19 talent tier, the NP without its Red 6 and Divinity 3 parts) with 10% less CP, against the Diamond field, no season{(f'; average drop (units at 20%+ at Diamond) {round(100 * red1["average_mid"])} points without an NP, {round(100 * red1["average_np"])} with one; ▼▼ / ▼, only on entries without their NP (an NP unit is assumed at Divinity 3) = a drop well above their average once the squeeze near 0% and 100% is taken out' if red1 else '')}. Simulated with the game's own battle engine.</p>
</main>
<script>
{{
const D={js};
const esc=s=>String(s).replace(/[&<>"']/g,c=>({{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}})[c]);
const norm=s=>s.toLowerCase().normalize('NFD').replace(/[\\u0300-\\u036f]/g,'').replace(/[^a-z0-9]/g,'');
const q=document.getElementById('q'),rows=document.getElementById('rows'),count=document.getElementById('count'),sort=document.getElementById('sort');
const tiers=new Set();let fnp=false,fr1=false;
const tb=t=>`<span class="tb" style="background:var(--${{t}})">${{t}}</span>`;
const r1=x=>x.r?`<div class="r1">Red 1: ${{x.r.r}}% <span class="dn">${{-x.r.d}}</span>${{x.r.k?` <b class="mk">${{x.r.k}}</b>`:''}}</div>`:'';
const cell=(x,l)=>x?`<td data-l="${{l}}">${{tb(x.t)}}<span class="pc">${{x.m}}%</span> <span class="el">Elo ${{x.e}}</span>${{r1(x)}}</td>`:`<td data-l="${{l}}" class="na">-</td>`;
function draw(){{
  const s=norm(q.value);
  let r=D.filter(u=>(!s||norm(u.n).includes(s)||norm(u.np).includes(s))&&(!fnp||u.o)&&(!fr1||[u.w,u.o].some(x=>x&&x.r&&x.r.k))&&(!tiers.size||[u.w,u.o].some(x=>x&&tiers.has(x.t))));
  const k=sort.value;
  const rd=u=>Math.max(...[u.w,u.o].filter(x=>x&&x.r).map(x=>x.r.e),-999);
  r=r.slice().sort(k==='n'?(a,b)=>a.n.localeCompare(b.n):k==='g'?(a,b)=>(b.g??-999)-(a.g??-999):k==='r'?(a,b)=>rd(b)-rd(a):(a,b)=>b.b-a.b);
  rows.innerHTML=r.map(u=>{{
    const L=(u.w||u.o).l,f=([n,p])=>`<b>${{esc(n)}}</b> (${{p}}%)`;
    const lose=L.slice(0,3).map(f).join(', ')+(L.length>3?`<details><summary>${{L.length-3}} more</summary>${{L.slice(3).map(f).join(', ')}}</details>`:'');
    return `<tr><td><span class="nm">${{esc(u.n)}}</span>${{u.np?`<div class="np">${{esc(u.np)}}</div>`:''}}</td>`+
      (u.o?cell(u.w,'With NP')+cell(u.o,'Without NP'):cell(u.w,'Win rate')+'<td data-l="Without NP" class="na">no NP to lose</td>')+
      `<td data-l="NP gain">${{u.g==null?'<span class="na">-</span>':`<span class="gain">${{u.g>0?'+':''}}${{u.g}}</span>`}}</td><td class="loss" data-l="Loses most to">${{lose}}</td></tr>`;
  }}).join('');
  count.textContent=`${{r.length}} of ${{D.length}} units`;
}}
q.addEventListener('input',draw);sort.addEventListener('change',draw);
document.getElementById('tiers').addEventListener('click',e=>{{const b=e.target.closest('[data-t]');if(!b)return;const t=b.dataset.t;tiers.has(t)?tiers.delete(t):tiers.add(t);b.setAttribute('aria-pressed',tiers.has(t));if(tiers.has(t))b.style.background=`var(--${{t}})`;else b.style.background='';draw()}});
document.getElementById('fnp').addEventListener('click',e=>{{fnp=!fnp;e.currentTarget.setAttribute('aria-pressed',fnp);draw()}});
document.getElementById('fr1').addEventListener('click',e=>{{fr1=!fr1;e.currentTarget.setAttribute('aria-pressed',fr1);draw()}});
draw();
}}
</script>
</body>
</html>
'''
    open(a.out, 'w').write(page)
    print(f'{n_units} units, {n_np} with NP, {len(page)} bytes')


if __name__ == '__main__':
    main()
