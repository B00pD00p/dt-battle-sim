#!/usr/bin/env node
// Team budgets: rough acquisition cost per team (sim/unit-costs.json), EX count, own NPs used, and how contested the
// team's units are (how many of the listed teams use each unit). For three-team play: cheaper teams with fewer contested
// units can be built next to the strongest one.
//   node sim/budget.mjs <team.json | dir>... [--json]
// A team's server ('tw' via side.server) decides whether TW-only NPs count (sim/np-availability.json).
import fs from 'node:fs';
import path from 'node:path';
import { catalog } from './catalog.mjs';
import { npAvailability, lookup } from './scenario.mjs';

const costs = JSON.parse(fs.readFileSync(new URL('./unit-costs.json', import.meta.url), 'utf8'));
const RARITY = { 4: 'SR', 5: 'SSR', 6: 'SSR+', 7: 'EX' };

export function teamBudget(team) {
  const c = catalog();
  const server = team.side.server ?? 'global';
  const units = team.side.heroes.map(h => {
    const meta = lookup('hero', h.hero ?? h.id);
    const slug = meta.slug ?? h.hero;
    const own = c.DF.relics.find(r => r.owner === meta.id);
    const npOff = own && server !== 'tw' && npAvailability().notGlobal.includes(own.slug);
    const named = h.np && typeof h.np === 'object' && h.np.id !== undefined ? lookup('relic', h.np.id) : null;
    const usesOwnNp = !!own && !npOff && h.np !== false && h.np !== null && (!named || named.id === own.id);
    const base = costs.override[slug] ?? costs.rarity[meta.quality] ?? 1;
    return { slug, rarity: RARITY[meta.quality] ?? `q${meta.quality}`, cost: base + (usesOwnNp ? costs.ownNp : 0), np: usesOwnNp, owned: costs.ownership?.[slug] };
  });
  // share of players who could field the whole team, if ownership is independent (only units with a known share count)
  const reach = units.reduce((a, u) => a * (u.owned ?? 1), 1);
  return { cost: units.reduce((a, u) => a + u.cost, 0), ex: units.filter(u => u.rarity === 'EX').length, nps: units.filter(u => u.np).length, reach, units };
}

if (import.meta.url === `file://${process.argv[1]}` || process.argv[1]?.endsWith('budget.mjs')) {
  const args = process.argv.slice(2).filter(a => !a.startsWith('--'));
  const files = args.flatMap(a => fs.statSync(a).isDirectory() ? fs.readdirSync(a).filter(f => f.endsWith('.json')).map(f => path.join(a, f)) : [a]);
  const teams = files.map(f => ({ id: path.basename(f, '.json'), t: JSON.parse(fs.readFileSync(f, 'utf8')) })).filter(x => x.t.side?.heroes);
  const rows = teams.map(({ id, t }) => ({ id, ...teamBudget(t) }));
  const use = {};
  for (const r of rows) for (const u of r.units) use[u.slug] = (use[u.slug] || 0) + 1;
  for (const r of rows) r.contested = r.units.filter(u => use[u.slug] > 1).map(u => `${u.slug}x${use[u.slug]}`);
  if (process.argv.includes('--json')) { console.log(JSON.stringify(rows, null, 1)); process.exit(0); }
  rows.sort((a, b) => b.cost - a.cost);
  for (const r of rows) console.log(`${r.id.padEnd(26)} cost ${String(r.cost).padStart(5)}  reach ${Math.round(r.reach * 100)}%  EX ${r.ex}  own NPs ${r.nps}  ` +
    r.units.map(u => `${u.slug}(${u.rarity}${u.np ? " +NP" : ""}${u.owned !== undefined ? `, ${Math.round(u.owned * 100)}% own` : ''})`).join(' ') + (r.contested.length ? `   shared: ${r.contested.join(' ')}` : ''));
}
