// Round v52: Godking Clash 1v1, every tier-list entry at Red 1 (user, 2026-12-18).
// Each of round v46's 153 entries (106 units; the 47 NP owners with and without their NP) gets a Red 1 copy: star 13,
// Divinity 0 (Divinity needs Diamond, user 2026-12-09) and 10% less CP (user, 2026-12-18), everything else as in v46
// (30m tier, site builds, copy 22). The Red 1 copies fight round v46's Diamond entries only, both ways, so the chart's field doesn't change:
// a unit's Red 1 loss = its win rate against the Diamond field at Diamond (v46) minus at Red 1 (this round), same
// opponents, same season, same seeds. At Red 1 an NP keeps its Purple 6 part (star 12) and loses its Red 6 (star 18)
// and Divinity 3 parts.
//   node experiments/v52/make.mjs   writes experiments/v52/red1.json and prints the plan block
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
const HERE = path.dirname(fileURLToPath(import.meta.url));
// CP (user, 2026-12-18): a Red 1 unit shows about 10% less CP than at Diamond, and Godking scales every hit by the CP gap
const DIAMOND_CP = 10000000, RED1_CP = 9000000;
const spots = JSON.parse(fs.readFileSync(path.join(HERE, '../v46/spots.json'), 'utf8'));
const red1 = spots.map(s => (typeof s === 'string' ? { name: s, hero: s } : s)).map(s => ({ ...s, name: `${s.name} (Red 1)`, star: 13, awake: 0, power: RED1_CP }));
// the Diamond entries for block B, each at 10M CP (the same as round v46's equal CP)
const diamond = spots.map(s => (typeof s === 'string' ? { name: s, hero: s } : s)).map(s => ({ ...s, power: DIAMOND_CP }));
fs.writeFileSync(path.join(HERE, 'diamond.json'), JSON.stringify(diamond, null, 1) + '\n');
fs.writeFileSync(path.join(HERE, 'red1.json'), JSON.stringify(red1, null, 1) + '\n');
const seeds = 2;
// Seasons off (user, 2026-12-18: their effect is small). Round v46 has no season-less grid, so this round plays the
// Diamond entries against each other without a season too (the baseline), then the Red 1 copies against them.
const nDia = spots.length * (spots.length - 1) * seeds, nRed = red1.length * spots.length * 2 * seeds;
const h = n => Math.round(n / 800 / 60 * 10) / 10;
console.log([
  `# ===== Round v52 (planned 2026-12-18): Godking Clash 1v1, every tier-list entry at Red 1, no season theme. See experiments\\v52\\README.md.`,
  `# A: the ${spots.length} Diamond entries of round v46 against each other without a season (the baseline): ${nDia.toLocaleString('en-US')} fights, ~${h(nDia)} h.`,
  `# B: ${red1.length} Red 1 copies (star 13, Divinity 0, 9M CP: about 10% less, user) against those Diamond entries (10M), both ways: ${nRed.toLocaleString('en-US')} fights, ~${h(nRed)} h.`,
  `# 2 seeds, copy 22, 30m. Pace ~800 fights a minute on 2 workers (round v46); ~${h(nDia + nRed)} h in all plus a few minutes of setup per line.`,
  `node sim\\godking.mjs --workers 2 --roster experiments\\v46\\spots.json --tier 30m --copy 22 --power equal --seeds ${seeds} --out results\\godking\\v52-diamond-noseason.jsonl > results\\v52-diamond-noseason.txt`,
  `node sim\\godking.mjs --workers 2 --roster experiments\\v52\\red1.json --vs experiments\\v52\\diamond.json --tier 30m --copy 22 --power roster --seeds ${seeds} --out results\\godking\\v52-red1-noseason.jsonl > results\\v52-red1-noseason.txt`,
].join('\n'));
