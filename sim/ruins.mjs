#!/usr/bin/env node
// Wyrmbone Ruins runner: the user's teams against ruins floors, through the site's own engine (sim/engine_host.mjs).
//
//   node sim/ruins.mjs --floors 2001-2010,2050 --teams teams/a.json,teams/b.json,teams/c.json \
//        --power 250000000,200000000,180000000 --tier 30m --seeds 4 [--seconds 400] [--out results/ruins/x.jsonl] [--report]
//
// Needs local/site/stages.json.gz and the table shards the floors use (docs/data-sources.md, "Wyrmbone Ruins").
// Floors from about 1300 have three battles, each fought by a different team: battle 1 by the first team in --teams,
// battle 2 by the second, battle 3 by the third (single-battle floors use the first). --power is each team's CP from
// the formation screen, in the same order ("theirs" = the enemy's CP, the site's default; use it only to look at the
// enemies, never for real results: in the ruins every hit is scaled by the two teams' CP).
// A team file is a team file as in teams/ ({ name, side }); its side runs on the tier's account settings like in the
// arena. --order 2,0,1 assigns teams to battles in another order without editing the list.
// Output: per floor and battle, win rate, fight length, the enemy's HP left and the CP ratio; a floor is cleared when
// every battle is won, so the report also gives the chance that all of them are won in one go and whether each battle
// was won at least once (a battle can be retried in game).
import fs from 'node:fs';
import path from 'node:path';
import { runAll, defaultWorkers } from './run.mjs';
import { readRows, latestRows, printWarnings } from './provenance.mjs';
import { ruinsFloor } from './scenario.mjs';

const args = process.argv.slice(2);
const opt = (k, d) => { const i = args.indexOf(k); return i >= 0 ? args.splice(i, 2)[1] : d; };
const flag = k => { const i = args.indexOf(k); return i >= 0 ? (args.splice(i, 1), true) : false; };

function parseFloors(s) {
  const out = [];
  for (const part of String(s).split(',')) {
    const m = part.match(/^(\d+)(?:-(\d+))?(?::(\d+))?$/);
    if (!m) throw new Error(`bad --floors part ${part} (e.g. 2001-2010, 2001-2500:50, 2050)`);
    const a = +m[1], b = +(m[2] ?? m[1]), step = +(m[3] ?? 1);
    for (let f = a; f <= b; f += step) out.push(f);
  }
  return [...new Set(out)];
}

const floors = parseFloors(opt('--floors', '2001'));
const teamFiles = opt('--teams', '').split(',').filter(Boolean);
if (!teamFiles.length) throw new Error('--teams a.json[,b.json,c.json] is required');
const powers = opt('--power', '').split(',').filter(Boolean).map(p => p === 'theirs' ? p : Number(p));
if (powers.length !== teamFiles.length || powers.some(p => p !== 'theirs' && !(p > 0)))
  throw new Error('--power needs one CP per team (numbers from the formation screen, or "theirs")');
const order = opt('--order', null)?.split(',').map(Number) ?? teamFiles.map((_, i) => i);
const tier = opt('--tier', '30m');
const seeds = Number(opt('--seeds', 4)), firstSeed = Number(opt('--first-seed', 0));
const seconds = Number(opt('--seconds', 400));  // the engine's own default (10,000 frames): the stage's time limit ends the fight first
const workers = Number(opt('--workers', defaultWorkers()));
const reportOnly = flag('--report');
const out = opt('--out', `results/ruins/ruins-${floors[0]}-${floors.at(-1)}.jsonl`);

const teams = teamFiles.map((f, i) => {
  const t = JSON.parse(fs.readFileSync(f, 'utf8'));
  return { name: t.name || path.basename(f, '.json'), side: t.side ?? t, power: powers[i] };
});

const cases = [];
for (const floor of floors) {
  const fl = ruinsFloor(floor);
  fl.copies.forEach((copy, b) => {
    const team = teams[order[b] ?? order[0]];
    if (!team) throw new Error(`floor ${floor} has ${fl.copies.length} battles but only ${teams.length} team(s) in --teams`);
    const cp = team.power === 'theirs' ? 'theirs' : `${+(team.power / 1e6).toFixed(1)}M`;
    cases.push({ name: `f${floor}|b${b + 1}|${team.name}|cp ${cp}|${tier}`, floor, battle: b, elite: fl.elite, team: team.name,
      scenario: { mode: 'ruins', floor, battle: b, tier, left: { ...team.side, power: team.power } } });
  });
}

const done = readRows(out);
if (!reportOnly) {
  fs.mkdirSync(path.dirname(out), { recursive: true });
  const t0 = Date.now();
  await runAll(cases, { seeds, firstSeed, workers, seconds, done,
    onResult: (r, d, n) => { fs.appendFileSync(out, JSON.stringify(r) + '\n'); process.stderr.write(`\r${d}/${n} battles, ${((Date.now() - t0) / 1000).toFixed(0)} s`); } });
  process.stderr.write('\n');
}

const rows = latestRows(readRows(out)).filter(r => r.seed >= firstSeed && r.seed < seeds);
printWarnings(rows);
const byName = new Map();
for (const r of rows) { if (!byName.has(r.name)) byName.set(r.name, []); byName.get(r.name).push(r); }
const mean = a => a.length ? a.reduce((x, y) => x + y, 0) / a.length : NaN;
const pct = x => `${Math.round(100 * x)}%`;
const lines = [`Wyrmbone Ruins, tier ${tier}, seeds ${firstSeed}-${seeds - 1} (${out})`, '',
  '| Floor | Battle | Team | Wins | Won once | Fight (s) | Time-outs | Enemy HP left | Enemy wyrm HP left | Own dead | CP ratio (own / enemy) |', '|---|---|---|---|---|---|---|---|---|---|---|'];
// In the ruins the enemy wyrm (slot 9) has HP and must fall too (2026-12-14: floor 2000 battles timed out with every
// enemy hero dead and the wyrm at 28%), so HP left here counts it, unlike the arena summary's rightHp.
const enemyLeft = r => { const us = r.units.filter(u => u.side === 'right'); return us.reduce((a, u) => a + u.hpEnd, 0) / us.reduce((a, u) => a + u.hpMax, 0); };
const wyrmLeft = r => { const w = r.units.find(u => u.side === 'right' && u.formate === 9); return w ? w.hpEnd / w.hpMax : NaN; };
const floorRows = [];
for (const floor of floors) {
  const cs = cases.filter(c => c.floor === floor);
  let all = 1, every = true, missing = false;
  for (const c of cs) {
    const rs = byName.get(c.name) || [];
    if (!rs.length) { missing = true; lines.push(`| ${floor}${c.elite ? ' (elite)' : ''} | ${c.battle + 1} | ${c.team} | not run | | | | | | | |`); continue; }
    const w = mean(rs.map(r => r.win ? 1 : 0));
    all *= w; every &&= rs.some(r => r.win);
    const ratio = rs[0].pve && rs[0].pve.enemyPower ? (rs[0].pve.power / rs[0].pve.enemyPower).toFixed(2) : '?';
    lines.push(`| ${floor}${c.elite ? ' (elite)' : ''} | ${c.battle + 1} | ${c.team} | ${rs.filter(r => r.win).length}/${rs.length} | ${rs.some(r => r.win) ? 'yes' : 'no'} | ${mean(rs.map(r => r.ms / 1000)).toFixed(0)} | ${rs.filter(r => r.timeUp).length} | ${pct(mean(rs.map(enemyLeft)))} | ${pct(mean(rs.map(wyrmLeft)))} | ${mean(rs.map(r => r.leftDead)).toFixed(1)} | ${ratio} |`);
  }
  floorRows.push({ floor, all: missing ? null : all, every: missing ? null : every });
}
lines.push('', '| Floor | All battles won in one go | Every battle won at least once |', '|---|---|---|');
for (const f of floorRows) lines.push(`| ${f.floor} | ${f.all === null ? 'not run' : pct(f.all)} | ${f.every === null ? '' : f.every ? 'yes' : 'no'} |`);
const cleared = floorRows.filter(f => f.every).map(f => f.floor);
lines.push('', `Highest floor with every battle won at least once: ${cleared.length ? Math.max(...cleared) : 'none'}`);
const text = lines.join('\n') + '\n';
fs.writeFileSync(out.replace(/\.jsonl$/, '.md'), text);
process.stdout.write(text);
