// Round v22, block F: derives an Overdrive order per team from the screen (results/v22-od-<id>.jsonl) and writes
// - results/v22-od-orders.md: per unit, Δ margin with its Overdrive off and with it first; verdict
// - experiments/v22/od-validate/<id>/: base + "derived" (the derived order), to check against the field.
// Rule: a unit whose team does better with its Overdrive off by more than THRESH gets odOff; units whose "first" gains more
// than THRESH move to the front (largest gain first); the rest keep their current relative order. Critical = Overdrive off costs more than THRESH.
//   node experiments/v22/derive_order.mjs
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { readRows, latestRows } from '../../sim/provenance.mjs';

const THRESH = 0.15;   // about 1.2 standard errors at 36 battles per variant
const here = path.dirname(fileURLToPath(import.meta.url));
const root = path.join(here, '..', '..');
const odRoot = path.join(here, 'od'), valRoot = path.join(here, 'od-validate');
const mean = a => a.reduce((x, y) => x + y, 0) / a.length;
const f2 = x => (x >= 0 ? '+' : '') + x.toFixed(2);
let md = '# Overdrive orders derived from the screen (round v22)\n\nΔ = own HP margin against the field vs the team\'s base on the same battles (mirror left out). ' +
  `"off" = this unit's Overdrive switched off; "first" = this unit moved to the front of the order. Critical: off costs more than ${THRESH}; wasteful: off gains more than ${THRESH}. Single samples, about ±0.1-0.15.\n`;

for (const id of fs.existsSync(odRoot) ? fs.readdirSync(odRoot).sort() : []) {
  const res = path.join(root, 'results', `v22-od-${id}.jsonl`);
  if (!fs.existsSync(res)) { console.error(`skip ${id}: no ${res}`); continue; }
  const rows = latestRows(readRows(res));
  const own = r => (r.name.includes(' ATT ') ? 1 : -1) * r.margin;          // compare rows: "<team> ATT|DEF <opp>"
  const by = {};
  for (const r of rows) ((by[r.meta.team] ??= new Map()).set(`${r.meta.opp}|${r.seed}|${r.name.includes(' ATT ')}`, own(r)));
  const baseId = `${id}--base`;
  if (!by[baseId]) continue;
  const delta = v => {
    const m = by[v]; if (!m) return null;
    const d = [...m].filter(([k]) => by[baseId].has(k)).map(([k, x]) => x - by[baseId].get(k));
    return d.length ? mean(d) : null;
  };
  const base = JSON.parse(fs.readFileSync(path.join(odRoot, id, `${baseId}.json`), 'utf8'));
  const heroes = base.side.heroes.map((h, i) => ({ ...h, order: h.order ?? i }));
  const firstNow = heroes.slice().sort((a, b) => a.order - b.order)[0].hero;
  const stats = heroes.map(h => ({ h, off: delta(`${id}--off-${h.hero}`), first: h.hero === firstNow ? 0 : delta(`${id}--first-${h.hero}`) }));
  // only clear gains move a unit up: units whose "first" gains more than THRESH go to the front (best first); the rest
  // keep their current relative order, so noise below the threshold can't reshuffle the order
  const keep = stats.filter(s => !(s.off !== null && s.off > THRESH));
  const promoted = keep.filter(s => (s.first ?? 0) > THRESH).sort((a, b) => b.first - a.first);
  const derived = [...promoted, ...keep.filter(s => !promoted.includes(s)).sort((a, b) => a.h.order - b.h.order)];
  const offUnits = stats.filter(s => s.off !== null && s.off > THRESH);
  const seq = [...derived, ...offUnits];
  const side = structuredClone(base.side);
  side.heroes = heroes.map(h => {
    const { odOff, ...rest } = h;
    const o = seq.findIndex(s => s.h.hero === h.hero);
    return { ...rest, order: o, ...(offUnits.some(s => s.h.hero === h.hero) ? { odOff: true } : {}) };
  });
  md += `\n## ${id} (base margin ${f2(mean([...by[baseId].values()]))}, ${by[baseId].size} battles)\n\n| Unit | Order now | Δ off | Δ first | Verdict | Derived order |\n|---|---|---|---|---|---|\n`;
  for (const s of stats.sort((a, b) => a.h.order - b.h.order)) {
    const verdict = s.off === null ? '?' : s.off < -THRESH ? 'critical' : s.off > THRESH ? 'wasteful (off)' : 'minor';
    const o = side.heroes.find(h => h.hero === s.h.hero);
    md += `| ${s.h.hero} | ${s.h.order} | ${s.off === null ? '-' : f2(s.off)} | ${s.h.hero === firstNow ? '(first)' : s.first === null ? '-' : f2(s.first)} | ${verdict} | ${o.odOff ? 'off' : o.order} |\n`;
  }
  const vdir = path.join(valRoot, id);
  fs.mkdirSync(vdir, { recursive: true });
  for (const g of fs.readdirSync(vdir)) if (g.endsWith('.json')) fs.unlinkSync(path.join(vdir, g));
  fs.writeFileSync(path.join(vdir, `${id}--base.json`), JSON.stringify({ id: baseId, base: id, name: base.name, side: base.side }, null, 1) + '\n');
  fs.writeFileSync(path.join(vdir, `${id}--derived.json`), JSON.stringify({ id: `${id}--derived`, base: id, name: `${base.name} (derived Overdrive order)`, side }, null, 1) + '\n');
}
fs.writeFileSync(path.join(root, 'results', 'v22-od-orders.md'), md);
console.log(md);
