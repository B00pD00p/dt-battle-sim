#!/usr/bin/env node
// Guild Conquest boss runner (copy type 47, "Union Conquer"; docs/mechanics-notes.md, "Guild Conquest").
//
//   node sim/conquest.mjs <cases.json> [--seeds 2] [--first-seed 0] [--workers N] [--out results/x.jsonl] [--report]
//
// cases.json: { "baseline": "name", "copies": [9200301, ...], "tier": "30m",
//               "cases": [{ "name": "...", "left": { ...side }, "allies": [{ heroes }, ...] }, ...] }
// Every case runs against every boss copy listed (or its own "copies"), each its own battle of the account's teams
// together. The score is the boss's lost HP (damage of all teams together). The report gives, per case, the mean
// damage over copies and seeds, the change against the baseline on the same copy and seed (paired, ±1 SE), each
// team's share, and deaths. Results append to --out; a rerun resumes (rows carry provenance, sim/provenance.mjs).
import fs from 'node:fs';
import path from 'node:path';
import { runAll, defaultWorkers } from './run.mjs';
import { readRows, latestRows } from './provenance.mjs';

const args = process.argv.slice(2);
const opt = (k, d) => { const i = args.indexOf(k); return i >= 0 ? args.splice(i, 2)[1] : d; };
const flag = k => { const i = args.indexOf(k); if (i >= 0) { args.splice(i, 1); return true; } return false; };
const seeds = Number(opt('--seeds', 2)), firstSeed = Number(opt('--first-seed', 0));
const workers = Number(opt('--workers', defaultWorkers()));
const reportOnly = flag('--report');
const file = args[0];
if (!file) { console.error('usage: node sim/conquest.mjs <cases.json> [--seeds N] [--out file.jsonl] [--report]'); process.exit(2); }
const out = opt('--out', path.join('results', path.basename(file, '.json') + '.jsonl'));
const doc = JSON.parse(fs.readFileSync(file, 'utf8'));
const tier = doc.tier ?? '30m';

const cases = [];
for (const c of doc.cases) for (const copy of c.copies ?? doc.copies) {
  cases.push({ name: `${c.name}@${copy}`, base: c.name, copy, scenario: { mode: 'conquest', copy, tier, left: c.left ?? doc.left, allies: c.allies ?? [] } });
}

let rows = fs.existsSync(out) ? readRows(out) : [];
if (!reportOnly) {
  const fd = fs.openSync(out, 'a');
  const t0 = Date.now();
  await runAll(cases, { seeds, firstSeed, workers, done: rows, onResult: (r, n, total) => {
    fs.writeSync(fd, JSON.stringify(r) + '\n');
    if (n % 10 === 0 || n === total) process.stderr.write(`${n}/${total} battles, ${((Date.now() - t0) / 60000).toFixed(1)} min\n`);
  } });
  fs.closeSync(fd);
  rows = readRows(out);
}

// ---------- report ----------
const want = new Map(cases.map(c => [c.name, c]));
const got = latestRows(rows).filter(r => want.has(r.name) && r.seed >= firstSeed && r.seed < seeds);
const key = (base, copy, seed) => `${base}@${copy}|${seed}`;
const byKey = new Map(got.map(r => [`${r.name}|${r.seed}`, r]));
const mean = a => a.length ? a.reduce((x, y) => x + y, 0) / a.length : NaN;
const se = a => a.length > 1 ? Math.sqrt(a.reduce((x, y) => x + (y - mean(a)) ** 2, 0) / (a.length - 1) / a.length) : NaN;
const B = v => (v / 1e9).toFixed(2);
const lines = [`Guild Conquest boss damage (${path.basename(file)}), seeds ${firstSeed}-${seeds - 1}, tier ${tier}; damage in billions (B), boss HP lost by all teams together.`, ''];
const copies = [...new Set(cases.map(c => c.copy))];
lines.push('| Case | Damage | vs baseline (±1 SE) | ' + copies.map(c => `@${c}`).join(' | ') + ' | Team damage (main, 4s) | Deaths |');
lines.push('|---|---|---|' + copies.map(() => '---|').join('') + '---|---|');
const summary = [];
for (const c of doc.cases) {
  const rs = got.filter(r => want.get(r.name).base === c.name);
  if (!rs.length) continue;
  const diffs = [];
  if (doc.baseline && c.name !== doc.baseline) for (const r of rs) {
    const b = byKey.get(key(doc.baseline, want.get(r.name).copy, r.seed));
    if (b) diffs.push(r.bossDmg - b.bossDmg);
  }
  const perCopy = copies.map(cp => mean(rs.filter(r => want.get(r.name).copy === cp).map(r => r.bossDmg)));
  const nTeams = Math.max(...rs.map(r => r.teams.length));
  const teamDmg = Array.from({ length: nTeams }, (_, k) => mean(rs.map(r => r.teams[k]?.dmg ?? 0)));
  const deaths = Array.from({ length: nTeams }, (_, k) => mean(rs.map(r => r.teams[k]?.dead ?? 0)));
  const s = { name: c.name, n: rs.length, dmg: mean(rs.map(r => r.bossDmg)), diff: diffs.length ? mean(diffs) : null, diffSe: diffs.length ? se(diffs) : null, perCopy, teamDmg, deaths };
  summary.push(s);
}
summary.sort((a, b) => b.dmg - a.dmg);
for (const s of summary) lines.push(`| ${s.name} | ${B(s.dmg)} | ${s.diff === null ? '' : `${s.diff >= 0 ? '+' : ''}${B(s.diff)} (±${B(s.diffSe)})`} | ${s.perCopy.map(v => isNaN(v) ? '' : B(v)).join(' | ')} | ${s.teamDmg.map(B).join(' / ')} | ${s.deaths.map(d => d.toFixed(1)).join(' / ')} |`);
const report = lines.join('\n');
console.log(report);
fs.writeFileSync(out.replace(/\.jsonl$/, '.md'), report + '\n');
fs.writeFileSync(out.replace(/\.jsonl$/, '.summary.json'), JSON.stringify(summary, null, 1));
