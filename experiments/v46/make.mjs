#!/usr/bin/env node
// Round v46 generator: the Godking Clash 1v1 tier list roster and the overnight-plan block.
//
//   node experiments/v46/make.mjs        writes experiments/v46/roster.json and prints the plan block
//
// Two spots per NP owner and a season-average tier list (user, 2026-12-15, revisions below the first plan).
// Choices (user, 2026-12-15): every unit in the data (first plan: global units only; the user, 15:04: add the TW-only
// ones too, marked TW in the report; units with a scheduled global date are marked as forecasts), hideoutgacha's default build for every unit (most players
// don't regear for Godking), the 30m tier (Diamond, Divinity 1 / 3 with a Noble Phantasm), no wyrm and no artifacts
// (the user: artifact effects are off in Godking; the account-wide Courage / Intelligence / Justice / Hope values stay,
// as in the engine), equal CP on both sides (a tier list at equal investment; the game's CP per unit isn't in the data),
// copy 22 (120 s, seen in the user's video). Seasons: the current one (wild = ThemeType 104 = ArenaKingGlobalSeason 4;
// first planned as season 2, which turned out to be the elemental theme, see THEMES below)
// with and without Noble Phantasms, then the other five faction themes with them.
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { catalog } from '../../sim/catalog.mjs';

const HERE = path.dirname(fileURLToPath(import.meta.url));
const servers = JSON.parse(fs.readFileSync(path.join(HERE, '../../sim/servers.json'), 'utf8'));
const tw = new Set([...Object.keys(servers.notGlobal), ...Object.keys(servers.unconfirmed)]);
const c = catalog();
const heroes = c.DF.heroes; // all units (user, 2026-12-15); TW-only ones are marked in units.json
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
    npOwner: !!own, npVault: !!own && !!npAvail.seenInGlobalVault?.[own.slug], npGlobal: !!own && !npAvail.notGlobal.includes(own.slug), npName: own ? own.name ?? own.slug : null,
    npNote: own ? (npAvail.notGlobalNotes?.[own.slug] ?? npAvail.confirmedGlobal?.[own.slug] ?? null) : null, globalDate: servers.scheduled[h.slug] ?? null, twOnly: tw.has(h.slug) };
}
fs.writeFileSync(path.join(HERE, 'units.json'), JSON.stringify(units, null, 1) + '\n');

// Two spots for every unit that owns a Noble Phantasm (user, 2026-12-15): "X" with its NP (whether or not it is out on
// global: npOut), "X (no NP)" without (class generic relic, non-NP Divinity). Units without an NP have one spot. Names
// match blocks A / B of the first plan, so their fights are reused where the build is the same.
const owner = h => c.DF.relics.find(r => r.owner === h.id);
const spots = [];
for (const f of roster) {
  const h = c.DF.heroes.find(x => x.id === f.hero);
  if (owner(h)) spots.push({ name: f.name, hero: f.hero, npOut: true }, { name: `${f.name} (no NP)`, hero: f.hero, noNp: true });
  else spots.push(f);
}
fs.writeFileSync(path.join(HERE, 'spots.json'), JSON.stringify(spots, null, 1) + '\n');
const pairs = roster.length * (roster.length - 1);
const np = JSON.parse(fs.readFileSync(path.join(HERE, '../../sim/np-availability.json'), 'utf8'));
const withNp = heroes.filter(h => { const r = c.DF.relics.find(x => x.owner === h.id); return r && !np.notGlobal.includes(r.slug); }).length;
const noNpPairs = pairs - (roster.length - withNp) * (roster.length - withNp - 1);
const seeds = 2;
const run = (season, extra, tag) => `node sim\\godking.mjs --roster experiments\\v46\\roster.json --tier 30m --copy 22 --season ${season} --power equal --seeds ${seeds}${extra} > results\\v46-godking-${tag}.txt`;
// Which faction each season theme favours. Not named in the data (BattleSkill 79101-79106 trigger on events, not on
// factions); measured from round v46's grids (2026-12-15, average win-rate shift per faction over 46,512 fights a theme):
// ThemeType 101 sanctum +1.3, 102 elemental +2.0, 103 arcane +0.9, 104 wild +1.0, 105 otherworld +0.6, 106 illusion +0.6.
// Round v46 first labelled them in faction order (101 elemental, 102 wild, 104 sanctum): wrong for 101, 102 and 104.
const SEASONS = [[1, 'sanctum'], [2, 'elemental'], [3, 'arcane'], [4, 'wild'], [5, 'otherworld'], [6, 'illusion']];
const nSpots = spots.length, spotPairs = nSpots * (nSpots - 1);
const per = spotPairs * seeds;
const runS = (season, n) => `node sim\\godking.mjs --workers 2 --roster experiments\\v46\\spots.json --tier 30m --copy 22 --season ${season} --power equal --seeds ${seeds} --out results\\godking\\v46-${n}.jsonl > results\\v46-godking-${n}.txt`;
const lines = [
  `# ===== Round v46 (planned 2026-12-15, revised the same day): Godking Clash 1v1 tier list with two spots per NP unit.`,
  `# See experiments\\v46\\README.md. ${roster.length} units = ${nSpots} spots (${spots.length - roster.length} units own a Noble Phantasm: with it and without it), every spot`,
  `# against every other, both ways, ${seeds} seeds: ${per} fights per theme. 30m tier, site builds, equal CP, copy 22 (120 s).`,
  `# The tier list is the average over the six seasons (user, 2026-12-15); each season's standouts are listed apart.`,
  `# Pace: ~1,250 fights a minute (measured on this PC, 2026-12-15: the first plan's six grids, 1,000-1,500 by block). Fights`,
  `# from the first plan are reused where names and builds match (wild ~25,000 of ${per}, each other season ~15,000).`,
  `# Wild (current season): about 17,000 new fights, ~14 min.`,
  runS(4, 'wild'),
  `# The other five seasons: about 26,800 new fights each, ~21 min each, ~1.8 h in all.`,
  ...SEASONS.filter(([x]) => x !== 4).map(([x, n]) => runS(x, n)),
];
console.log(lines.join('\n'));
console.error(`roster: ${roster.length} units, ${spots.length} spots (${withNp} with a Noble Phantasm out on global); ${spots.length * (spots.length - 1) * seeds} fights per theme`);
