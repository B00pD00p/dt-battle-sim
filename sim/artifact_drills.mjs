#!/usr/bin/env node
// Builds artifact drill specs for a team: its current loadout at a tier (commons removed), then one variant per
// artifact added (if it fits the grid) and one per artifact dropped. Writes an offense spec and, with --opponent,
// a defense spec. Only non-common, global artifacts the tier owns are candidates.
//   node sim/artifact_drills.mjs <team.json> --out <dir> [--tier 30m] [--opponent teams-global/red-poseidon.json]
//        [--base a,b,c] (use this loadout instead of the team's)
import fs from 'node:fs';
import path from 'node:path';
import { catalog } from './catalog.mjs';
import { resolveSide, artifactLevel, tiers } from './scenario.mjs';
import { fits, sizeOf, isGlobal } from './grid.mjs';

const args = process.argv.slice(2);
const opt = (k, d) => { const i = args.indexOf(k); return i >= 0 ? args[i + 1] : d; };
const teamFile = args[0];
const tier = opt('--tier', '30m');
const outDir = opt('--out', 'experiments/drills');
const opponent = opt('--opponent');
const c = catalog();
const t = tiers()[tier];
const team = JSON.parse(fs.readFileSync(teamFile, 'utf8'));
const slug = a => c.artifact(a).slug ?? c.artifact(a).id;
const all = (Array.isArray(c.DF.artifacts) ? c.DF.artifacts : Object.values(c.DF.artifacts));
const lvl = a => artifactLevel(t.account.artifacts, a);
const usable = a => { const l = lvl(a); return c.artifact(a).quality > 2 && isGlobal(a) && l !== 'none' && l > 0; };

let base;
if (opt('--base')) base = opt('--base').split(',');
else {
  const side = structuredClone(team.side);
  const resolved = resolveSide(side, tier);
  base = resolved.wyrm.artifacts.map(slug);
}
const dropped = base.filter(a => !usable(a));
base = base.filter(usable);
const ids = l => l.map(a => c.artifact(a).id);
const ok = l => fits(ids(l).map(sizeOf), t.grid.pages, t.grid);
if (!ok(base)) throw new Error('base does not fit');
const variants = [];
for (const a of all) {
  const s = slug(a.id);
  if (base.includes(s) || !usable(a.id)) continue;
  const l = [...base, s];
  if (ok(l)) variants.push({ name: `add-${s}`, set: { 'wyrm.artifacts': l } });
  else variants.push({ name: `add-${s}`, unfit: true });
}
for (const s of base) variants.push({ name: `drop-${s}`, set: { 'wyrm.artifacts': base.filter(x => x !== s) } });
const fitting = variants.filter(v => !v.unfit);
const name = path.basename(teamFile, '.json');
fs.mkdirSync(outDir, { recursive: true });
const teamOut = path.join(outDir, `${name}-artbase.json`);
const t2 = structuredClone(team);
t2.side.wyrm = { ...(t2.side.wyrm || {}), artifacts: base };
fs.writeFileSync(teamOut, JSON.stringify(t2, null, 1));
const off = { tier, mode: 'offense', seconds: 30, windows: [10, 20, 30], team: teamOut, variants: fitting };
fs.writeFileSync(path.join(outDir, `${name}-art-off.json`), JSON.stringify(off, null, 1));
if (opponent) {
  const def = { tier, mode: 'defense', seconds: 60, windows: [60], team: teamOut, opponent, variants: fitting };
  fs.writeFileSync(path.join(outDir, `${name}-art-def.json`), JSON.stringify(def, null, 1));
}
console.log(JSON.stringify({ team: name, base, removed: dropped, variants: fitting.length,
  unfit: variants.filter(v => v.unfit).map(v => v.name), levels: Object.fromEntries(base.map(a => [a, lvl(a)])) }));
