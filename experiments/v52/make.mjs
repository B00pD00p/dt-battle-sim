// Round v52: Godking Clash 1v1, every tier-list entry at Red 1 (user, 2026-12-18).
// Each of round v46's 153 entries (106 units; the 47 NP owners with and without their NP) gets a Red 1 copy: star 13,
// Divinity 0 (Divinity needs Diamond, user 2026-12-09), everything else as in v46 (30m tier, site builds, equal CP,
// copy 22). The Red 1 copies fight round v46's Diamond entries only, both ways, so the chart's field doesn't change:
// a unit's Red 1 loss = its win rate against the Diamond field at Diamond (v46) minus at Red 1 (this round), same
// opponents, same season, same seeds. At Red 1 an NP keeps its Purple 6 part (star 12) and loses its Red 6 (star 18)
// and Divinity 3 parts.
//   node experiments/v52/make.mjs   writes experiments/v52/red1.json and prints the plan block
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
const HERE = path.dirname(fileURLToPath(import.meta.url));
const spots = JSON.parse(fs.readFileSync(path.join(HERE, '../v46/spots.json'), 'utf8'));
const red1 = spots.map(s => (typeof s === 'string' ? { name: s, hero: s } : s)).map(s => ({ ...s, name: `${s.name} (Red 1)`, star: 13, awake: 0 }));
fs.writeFileSync(path.join(HERE, 'red1.json'), JSON.stringify(red1, null, 1) + '\n');
const seeds = 2, per = red1.length * spots.length * 2 * seeds;
// season themes (measured, round v46): 1 sanctum, 2 elemental, 3 arcane, 4 wild, 5 otherworld, 6 illusion
const SEASONS = [[4, 'wild'], [1, 'sanctum'], [2, 'elemental'], [3, 'arcane'], [5, 'otherworld'], [6, 'illusion']];
const line = ([n, t]) => `node sim\\godking.mjs --workers 2 --roster experiments\\v52\\red1.json --vs experiments\\v46\\spots.json --tier 30m --copy 22 --season ${n} --power equal --seeds ${seeds} --out results\\godking\\v52-red1-${t}.jsonl > results\\v52-red1-${t}.txt`;
console.log([
  `# ===== Round v52 (planned 2026-12-18): Godking Clash 1v1, every tier-list entry at Red 1. See experiments\\v52\\README.md.`,
  `# ${red1.length} Red 1 copies (star 13, Divinity 0) against round v46's ${spots.length} Diamond entries, both ways, ${seeds} seeds:`,
  `# ${per.toLocaleString('en-US')} fights a season. 2 battle workers (Godking lines, user 2026-12-15), ~800 fights a minute (round v46).`,
  `# Wild (season 4, the current one): ~${Math.round(per / 800 / 60 * 10) / 10} h plus a few minutes of setup.`,
  line(SEASONS[0]),
  `# The other five seasons (not queued; ~${Math.round(per / 800 / 60)} h each, ~${Math.round(5 * per / 800 / 60)} h in all): uncomment to run them.`,
  ...SEASONS.slice(1).map(s => '# ' + line(s)),
].join('\n'));
