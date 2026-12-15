#!/usr/bin/env node
// Godking Clash 1v1 grid: every hero of a roster against every hero of another, through the site's own engine on the
// Godking stage (copy type 16; docs/mechanics-notes.md, "Godking Clash"; sim/scenario.mjs mode "godking").
//
//   node sim/godking.mjs --roster experiments/godking/roster.json [--vs FILE] [--tier 30m] [--copy 22] [--season N]
//        [--seeds 8] [--first-seed 0] [--power equal] [--out results/godking/x.jsonl] [--report]
//   node sim/godking.mjs --heroes artemis,athena,loki --power equal ...      (site builds, quick look)
//
// A roster file is a list of fighters: [{ "name": "Artemis (mine)", "hero": "artemis", "power": 3500000,
//   "subclass": "Ranger", "gear": {...}, "np": {...}, "wyrm": { "id": "...", "artifacts": [...] } }, ...]: a hero entry
// as in team files plus its CP ("power", as the game shows it for the fight) and optionally the side's wyrm (only its
// artifacts count in this stage). "queue": [hero entries] in place of "hero" makes a tag team (first entry fights first).
// --power equal ignores every "power" and sets both sides to 10M, so CP plays no part (the CP formula then only sees
// the unit levels, which the tier sets equal).
// Every pair runs both ways (left = the side that enters first, CampId 1) on the same seeds; the report gives, per
// pair, the row fighter's win rate over both ways, and a ranking by mean win rate with its standard error.
// The engine plays out each seed deterministically; seeds vary the battle's random rolls (crit, dodge, procs).
import fs from 'node:fs';
import path from 'node:path';
import { runAll, defaultWorkers } from './run.mjs';
import { readRows, latestRows, printWarnings } from './provenance.mjs';
import { GODKING_COPIES, npAvailability } from './scenario.mjs';
import { catalog } from './catalog.mjs';

const args = process.argv.slice(2);
const opt = (k, d) => { const i = args.indexOf(k); return i >= 0 ? args.splice(i, 2)[1] : d; };
const flag = k => { const i = args.indexOf(k); return i >= 0 ? (args.splice(i, 1), true) : false; };

const fromFile = f => JSON.parse(fs.readFileSync(f, 'utf8')).map(x => ({ name: x.name || x.hero || x.queue.map(q => q.hero).join('+'), ...x }));
const fromList = s => s.split(',').filter(Boolean).map(h => ({ name: h, hero: h }));
const rosterArg = opt('--roster', null), heroesArg = opt('--heroes', null);
const roster = rosterArg ? fromFile(rosterArg) : heroesArg ? fromList(heroesArg) : null;
if (!roster?.length) throw new Error('--roster FILE or --heroes a,b,c is required');
const vsArg = opt('--vs', null), vsHeroes = opt('--vs-heroes', null);
const opponents = vsArg ? fromFile(vsArg) : vsHeroes ? fromList(vsHeroes) : roster;
const tier = opt('--tier', '30m');
const copy = Number(opt('--copy', 22));
if (!(copy in GODKING_COPIES)) throw new Error(`--copy must be ${Object.keys(GODKING_COPIES).join(' or ')}`);
const seasonArg = opt('--season', null);
const season = seasonArg === null ? null : Number(seasonArg);
const seeds = Number(opt('--seeds', 8)), firstSeed = Number(opt('--first-seed', 0));
const powerMode = opt('--power', 'roster');
if (!['roster', 'equal'].includes(powerMode)) throw new Error('--power must be "roster" (each fighter\'s own power) or "equal"');
const workers = Number(opt('--workers', defaultWorkers()));
const mirror = flag('--mirror');
// --no-np: every fighter without its Noble Phantasm (generic class relic, non-NP Divinity). Only fighters whose NP is out
// on global change; they get " (no NP)" in their name, the others keep theirs, so pointing --out at the NP run's file
// reuses every battle between two unchanged fighters.
const noNp = flag('--no-np');
const mdOut = opt('--md', null);
const reportOnly = flag('--report');
const out = opt('--out', `results/godking/godking-${tier}-c${copy}${season ? `-s${season}` : ''}.jsonl`);
if (args.length) throw new Error(`unknown arguments: ${args.join(' ')}`);

const npChanges = h => { const c = catalog(); const meta = c.hero(h.hero ?? h.id); const own = meta && c.DF.relics.find(r => r.owner === meta.id); return !!own && !npAvailability().notGlobal.includes(own.slug); };
if (noNp) for (const f of new Set([...roster, ...opponents])) {
  const hs = f.queue ?? [f];
  if (hs.some(npChanges)) f.name = `${f.name} (no NP)`;
  if (f.queue) f.queue = f.queue.map(h => ({ ...h, noNp: true })); else f.noNp = true;
}
const sideOf = f => {
  const { name, power, wyrm, queue, ...hero } = f;
  if (powerMode === 'roster' && !(Number(power) > 0)) throw new Error(`${name}: no "power" (its CP for the fight); give one or run with --power equal`);
  return { heroes: queue ?? [hero], power: powerMode === 'equal' ? 'equal' : Number(power), ...(wyrm !== undefined ? { wyrm } : {}) };
};
const cases = [];
const seen = new Set();
for (const a of roster) for (const b of opponents) {
  if (a.name === b.name && !mirror) continue;
  for (const [l, r] of [[a, b], [b, a]]) {
    const name = `${l.name}|${r.name}|c${copy}|${tier}${season ? `|s${season}` : ''}${powerMode === 'equal' ? '|cp equal' : ''}`;
    if (seen.has(name)) continue;
    seen.add(name);
    cases.push({ name, left: l.name, right: r.name, scenario: { mode: 'godking', copy, tier, season, left: sideOf(l), right: sideOf(r) } });
  }
}

const done = readRows(out);
if (!reportOnly) {
  fs.mkdirSync(path.dirname(out), { recursive: true });
  const t0 = Date.now();
  await runAll(cases, { seeds, firstSeed, workers, seconds: GODKING_COPIES[copy] + 5, done,
    onResult: (r, d, n) => { fs.appendFileSync(out, JSON.stringify(r) + '\n'); process.stderr.write(`\r${d}/${n} battles, ${((Date.now() - t0) / 1000).toFixed(0)} s`); } });
  process.stderr.write('\n');
}

// ---------- report ----------
const rows = latestRows(readRows(out)).filter(r => r.seed >= firstSeed && r.seed < seeds && seen.has(r.name));
printWarnings(rows);
const byCase = new Map();
for (const r of rows) { if (!byCase.has(r.name)) byCase.set(r.name, []); byCase.get(r.name).push(r); }
const caseOf = new Map(cases.map(c => [c.name, c]));
// result of fighter x against y: wins / battles over both ways
const pair = new Map();
const add = (x, y, win, r) => {
  const k = `${x}|${y}`;
  if (!pair.has(k)) pair.set(k, { w: 0, n: 0, to: 0, ms: 0, hp: 0 });
  const p = pair.get(k); p.n++; p.w += win ? 1 : 0; p.to += r.timeUp ? 1 : 0; p.ms += r.ms;
};
for (const [name, rs] of byCase) {
  const c = caseOf.get(name);
  for (const r of rs) { add(c.left, c.right, r.win, r); add(c.right, c.left, !r.win, r); }
}
const pct = x => `${Math.round(100 * x)}%`;
const lines = [`Godking Clash 1v1, copy ${copy} (${GODKING_COPIES[copy]} s), tier ${tier}, ${season ? `season ${season}` : 'no season theme'}, CP ${powerMode === 'equal' ? 'equal (10M each)' : 'from the roster'}, seeds ${firstSeed}-${seeds - 1}, both ways (${out})`, ''];
const names = [...new Set(roster.map(f => f.name))], oppNames = [...new Set(opponents.map(f => f.name))];
lines.push(`Win rate of the row fighter against the column fighter (both ways, ${2 * (seeds - firstSeed)} battles a cell; t = time-outs):`, '');
lines.push(`| | ${oppNames.join(' | ')} |`, `|---|${oppNames.map(() => '---').join('|')}|`);
for (const x of names) lines.push(`| ${x} | ${oppNames.map(y => { const p = pair.get(`${x}|${y}`); return p ? `${pct(p.w / p.n)}${p.to ? ` (${p.to}t)` : ''}` : (x === y ? '-' : 'not run'); }).join(' | ')} |`);
const rank = names.map(x => {
  const ps = oppNames.filter(y => y !== x || mirror).map(y => pair.get(`${x}|${y}`)).filter(Boolean);
  const rates = ps.map(p => p.w / p.n);
  const m = rates.reduce((a, b) => a + b, 0) / (rates.length || 1);
  const n = ps.reduce((a, p) => a + p.n, 0);
  const se = Math.sqrt(Math.max(m * (1 - m), 0.01) / Math.max(n, 1));
  const len = ps.reduce((a, p) => a + p.ms, 0) / Math.max(n, 1) / 1000;
  const beats = ps.filter(p => p.w / p.n > 0.5).length;
  return { x, m, se, n, len, beats, of: ps.length };
}).sort((a, b) => b.m - a.m);
lines.push('', '| Rank | Fighter | Mean win rate | ± SE | Opponents beaten (> 50%) | Mean fight (s) |', '|---|---|---|---|---|---|');
rank.forEach((r, i) => lines.push(`| ${i + 1} | ${r.x} | ${pct(r.m)} | ${Math.round(100 * r.se)} | ${r.beats} / ${r.of} | ${r.len.toFixed(0)} |`));
const text = lines.join('\n') + '\n';
fs.writeFileSync(mdOut ?? out.replace(/\.jsonl$/, '.md'), text);
process.stdout.write(text);
