#!/usr/bin/env node
// Swap variants for artifact drills: every (drop one of --out-of) x (add one or two of --in) combination that fits the
// tier's grid. Writes offense and defense specs next to the base team.
//   node sim/artifact_swaps.mjs <artbase-team.json> --drop a,b --add x,y [--pairs] [--opponent t.json] [--tier 30m]
//        [--name suffix]
import fs from 'node:fs';
import path from 'node:path';
import { catalog } from './catalog.mjs';
import { tiers } from './scenario.mjs';
import { fits, sizeOf } from './grid.mjs';

const args = process.argv.slice(2);
const opt = (k, d) => { const i = args.indexOf(k); return i >= 0 ? args[i + 1] : d; };
const teamFile = args[0];
const tier = opt('--tier', '30m');
const t = tiers()[tier];
const c = catalog();
const team = JSON.parse(fs.readFileSync(teamFile, 'utf8'));
const base = team.side.wyrm.artifacts;
const drops = opt('--drop', '').split(',').filter(Boolean);
const adds = opt('--add', '').split(',').filter(Boolean).filter(a => !base.includes(a));
const ok = l => fits(l.map(a => sizeOf(c.artifact(a).id)), t.grid.pages, t.grid);
const variants = [];
const push = (name, l) => { if (ok(l)) variants.push({ name, set: { 'wyrm.artifacts': l } }); };
for (const d of ['', ...drops]) {
  const kept = base.filter(a => a !== d);
  for (const a of adds) {
    push(`${d ? d + '>' : '+'}${a}`, [...kept, a]);
    if (args.includes('--pairs')) for (const b of adds) if (b > a) push(`${d ? d + '>' : '+'}${a}+${b}`, [...kept, a, b]);
  }
}
const seen = new Set();
const uniq = variants.filter(v => { const k = [...v.set['wyrm.artifacts']].sort().join(); if (seen.has(k)) return false; seen.add(k); return true; });
const stem = path.join(path.dirname(teamFile), path.basename(teamFile, '.json').replace(/-artbase$/, '') + '-swap' + (opt('--name') ? '-' + opt('--name') : ''));
fs.writeFileSync(stem + '-off.json', JSON.stringify({ tier, mode: 'offense', seconds: 30, windows: [10, 20, 30], team: teamFile, variants: uniq }, null, 1));
if (opt('--opponent')) fs.writeFileSync(stem + '-def.json', JSON.stringify({ tier, mode: 'defense', seconds: 60, windows: [60], team: teamFile, opponent: opt('--opponent'), variants: uniq }, null, 1));
console.log(stem, uniq.length, uniq.map(v => v.name).join(' '));
