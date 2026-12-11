// Round v25 (copy of experiments/v22/pick_field.mjs): reads the TW pool league and (1) writes results/v25-tw-pool.md: every TW team as a variation of its
// archetype, with its archetype-weighted margin and its best / worst opponent archetypes; (2) writes teams-tw-field-v25/ (review before it replaces teams-tw-field/):
// the best variation of each archetype, the TW field for the rest of the round.
// "Archetype-weighted": a team's margins are averaged within each opposing archetype first, then across archetypes,
// so an archetype with five variations in the pool counts once (its own archetype is left out).
//   node experiments/v25/pick_field.mjs [results/v25-tw-pool.jsonl]
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { readRows, latestRows } from '../../sim/provenance.mjs';

const here = path.dirname(fileURLToPath(import.meta.url));
const root = path.join(here, '..', '..');
const resFile = path.join(root, process.argv[2] || 'results/v25-tw-pool.jsonl');
const pool = path.join(here, 'tw-pool');
const teams = Object.fromEntries(fs.readdirSync(pool).filter(f => f.endsWith('.json')).map(f => [path.basename(f, '.json'), JSON.parse(fs.readFileSync(path.join(pool, f), 'utf8'))]));
const rows = latestRows(readRows(resFile));
const mean = a => a.reduce((x, y) => x + y, 0) / a.length;

const own = {};   // own[team][oppArch] = [margins]
const wins = {};
for (const r of rows) {
  const [a, d] = r.name.split(' -> ');
  if (!teams[a] || !teams[d]) continue;
  for (const [me, opp, m, w] of [[a, d, r.margin, r.win], [d, a, -r.margin, !r.win]]) {
    const oa = teams[opp].archetype;
    if (oa === teams[me].archetype) continue;
    ((own[me] ??= {})[oa] ??= []).push(m);
    (wins[me] ??= []).push(w ? 1 : 0);
  }
}
const score = {};
for (const [t, byArch] of Object.entries(own)) {
  const per = Object.fromEntries(Object.entries(byArch).map(([k, v]) => [k, mean(v)]));
  score[t] = { m: mean(Object.values(per)), per, n: Object.values(byArch).flat().length, win: mean(wins[t]) };
}
const byArch = {};
for (const t of Object.keys(score)) (byArch[teams[t].archetype] ??= []).push(t);
const units = t => teams[t].side.heroes.slice().sort((a, b) => a.pos - b.pos).map(h => `${h.hero}@${h.pos}`).join(', ');
const f2 = x => (x >= 0 ? '+' : '') + x.toFixed(2);

let md = `# TW teams as variations of their archetypes (round v25 pool league, ${rows.length} battles)\n\n` +
  `Margin = own HP margin, archetype-weighted (each opposing archetype counts once; own archetype left out). ` +
  `Slots: 0-2 front, 3-5 middle, 6-8 back. "user" = a live TW composition the user read out; "ours" = a team built in this project.\n`;
const field = {};
const archOrder = Object.keys(byArch).sort((a, b) => Math.max(...byArch[b].map(t => score[t].m)) - Math.max(...byArch[a].map(t => score[t].m)));
for (const a of archOrder) {
  const ts = byArch[a].sort((x, y) => score[y].m - score[x].m);
  field[a] = ts[0];
  md += `\n## ${a}\n\n| Variation | Units | Margin | Win % | Battles | Best vs | Worst vs |\n|---|---|---|---|---|---|---|\n`;
  for (const t of ts) {
    const s = score[t], per = Object.entries(s.per).sort((x, y) => y[1] - x[1]);
    md += `| ${t}${t === ts[0] ? ' (field)' : ''} | ${units(t)} | ${f2(s.m)} | ${Math.round(100 * s.win)} | ${s.n} | ${per.slice(0, 2).map(([k, v]) => `${k} ${f2(v)}`).join(', ')} | ${per.slice(-2).reverse().map(([k, v]) => `${k} ${f2(v)}`).join(', ')} |\n`;
  }
}
fs.writeFileSync(path.join(root, 'results', 'v25-tw-pool.md'), md);

const fieldDir = path.join(root, 'teams-tw-field-v25');
fs.mkdirSync(fieldDir, { recursive: true });
for (const f of fs.readdirSync(fieldDir)) if (f.endsWith('.json')) fs.unlinkSync(path.join(fieldDir, f));
for (const [a, t] of Object.entries(field)) {
  const { name, archetype, from, side } = teams[t];
  fs.writeFileSync(path.join(fieldDir, `${a}.json`), JSON.stringify({ name: `${name} [TW field: ${a}]`, archetype, notes: `Best variation of ${a} in the round v25 pool league (${t}, from ${from ?? 'teams-tw-meta'}).`, side }, null, 1) + '\n');
}
console.log(md);
console.log(`candidate TW field -> teams-tw-field-v25/ (review before it replaces teams-tw-field/): ${Object.entries(field).map(([a, t]) => `${a}: ${t}`).join('; ')}`);
