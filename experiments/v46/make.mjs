#!/usr/bin/env node
// Round v46 generator: the Godking Clash 1v1 tier list roster and the overnight-plan block.
//
//   node experiments/v46/make.mjs        writes experiments/v46/roster.json and prints the plan block
//
// Choices (user, 2026-12-15): every unit that can be fielded on global (TW-only units left out; units with a scheduled
// global date are in, marked as forecasts in the report), hideoutgacha's default build for every unit (most players
// don't regear for Godking), the 30m tier (Diamond, Divinity 1 / 3 with a Noble Phantasm), no wyrm and no artifacts
// (the user: artifact effects are off in Godking; the account-wide Courage / Intelligence / Justice / Hope values stay,
// as in the engine), equal CP on both sides (a tier list at equal investment; the game's CP per unit isn't in the data),
// copy 22 (120 s, seen in the user's video). Seasons: the current one (wild, ThemeType 102 = ArenaKingGlobalSeason 2)
// with and without Noble Phantasms, then the other five faction themes with them.
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { catalog } from '../../sim/catalog.mjs';

const HERE = path.dirname(fileURLToPath(import.meta.url));
const servers = JSON.parse(fs.readFileSync(path.join(HERE, '../../sim/servers.json'), 'utf8'));
const tw = new Set([...Object.keys(servers.notGlobal), ...Object.keys(servers.unconfirmed)]);
const c = catalog();
const heroes = c.DF.heroes.filter(h => !tw.has(h.slug));
const slugCount = {};
for (const h of heroes) slugCount[h.slug] = (slugCount[h.slug] || 0) + 1;
// two versions share a slug (Cleopatra, Medusa, Oberonnie): the lower-rarity one is named by its id
const best = {};
for (const h of heroes) if (!best[h.slug] || h.quality > best[h.slug].quality) best[h.slug] = h;
const roster = heroes
  .map(h => ({ name: slugCount[h.slug] > 1 && best[h.slug] !== h ? `${h.slug}-${h.id}` : h.slug, hero: h.id }))
  .sort((a, b) => a.name.localeCompare(b.name));
fs.writeFileSync(path.join(HERE, 'roster.json'), JSON.stringify(roster, null, 1) + '\n');
// unit facts for the read-out (analysis/godking_tiers.py): class, factions, rarity, NP out on global, global date
const FACTION = { 101: 'elemental', 102: 'wild', 103: 'arcane', 104: 'sanctum', 105: 'otherworld', 106: 'illusion' };
const npAvail = JSON.parse(fs.readFileSync(path.join(HERE, '../../sim/np-availability.json'), 'utf8'));
const units = {};
for (const f of roster) {
  const h = c.DF.heroes.find(x => x.id === f.hero);
  const own = c.DF.relics.find(r => r.owner === h.id);
  units[f.name] = { id: h.id, cls: h.cls, factions: (h.factions || []).map(x => FACTION[x] ?? x), quality: h.quality,
    npGlobal: !!own && !npAvail.notGlobal.includes(own.slug), npName: own ? own.name ?? own.slug : null, globalDate: servers.scheduled[h.slug] ?? null };
}
fs.writeFileSync(path.join(HERE, 'units.json'), JSON.stringify(units, null, 1) + '\n');

const pairs = roster.length * (roster.length - 1);
const np = JSON.parse(fs.readFileSync(path.join(HERE, '../../sim/np-availability.json'), 'utf8'));
const withNp = heroes.filter(h => { const r = c.DF.relics.find(x => x.owner === h.id); return r && !np.notGlobal.includes(r.slug); }).length;
const noNpPairs = pairs - (roster.length - withNp) * (roster.length - withNp - 1);
const seeds = 2;
const run = (season, extra, tag) => `node sim\\godking.mjs --roster experiments\\v46\\roster.json --tier 30m --copy 22 --season ${season} --power equal --seeds ${seeds}${extra} > results\\v46-godking-${tag}.txt`;
const SEASONS = [[1, 'elemental'], [2, 'wild'], [3, 'arcane'], [4, 'sanctum'], [5, 'otherworld'], [6, 'illusion']];
const lines = [
  `# ===== Round v46 (planned 2026-12-15): Godking Clash 1v1 tier list, every global unit against every other, both ways.`,
  `# See experiments\\v46\\README.md. ${roster.length} units, ${pairs} ordered pairs x ${seeds} seeds; 30m tier, site builds, equal CP, copy 22 (120 s).`,
  `# First Godking run on this PC: pace guessed at ~1,500 a minute (1v1 fights of ~25 s; the cloud did 320 a minute on 2 cores,`,
  `# the PC runs 6v6 battles ~12x faster than the cloud): check it afterwards.`,
  `# A. Current season (wild), with Noble Phantasms: ${pairs * seeds} fights, ~${Math.round(pairs * seeds / 1500)} min.`,
  run(2, ' --out results\\godking\\v46-wild.jsonl', 'wild'),
  `# B. Wild, without Noble Phantasms (${withNp} units change; fights between two unchanged units are reused from A): ${noNpPairs * seeds} new fights, ~${Math.round(noNpPairs * seeds / 1500)} min.`,
  run(2, ' --no-np --out results\\godking\\v46-wild.jsonl --md results\\godking\\v46-wild-nonp.md', 'wild-nonp'),
  `# C. The other five faction themes, with Noble Phantasms: ${5 * pairs * seeds} fights, ~${Math.round(5 * pairs * seeds / 1500)} min.`,
  ...SEASONS.filter(([s]) => s !== 2).map(([s, n]) => run(s, ` --out results\\godking\\v46-${n}.jsonl`, n)),
];
console.log(lines.join('\n'));
console.error(`roster: ${roster.length} units (${withNp} with a Noble Phantasm out on global); total ${pairs * seeds * 6 + noNpPairs * seeds} fights`);
