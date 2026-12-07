// Round v18: writes one host team file per entry of slots.json into experiments/v18/hosts/, built from the host's
// CURRENT team file (so field edits made after this round was planned are picked up, and the host's base stays
// identical to its field team, which keeps the mirror matchup excluded in `compare`).
//
//   node experiments/v18/make_hosts.mjs [block letters, e.g. AB]      (default: every block)
//
// It also writes each host's swap variants (plus the base copy) to experiments/v18/screen/<id>/. Then, per host:
//   node sim/league.mjs compare experiments/v18/screen/<id> --field <field> --tier 30m --seeds 2 --out results/v18-<id>.jsonl
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { catalog } from '../../sim/catalog.mjs';

const here = path.dirname(fileURLToPath(import.meta.url));
const root = path.join(here, '..', '..');
const { hosts } = JSON.parse(fs.readFileSync(path.join(here, 'slots.json'), 'utf8'));
const blocks = (process.argv[2] || '').toUpperCase();
const cat = catalog();
const outDir = path.join(here, 'hosts');
fs.mkdirSync(outDir, { recursive: true });

let problems = 0;
for (const [id, h] of Object.entries(hosts)) {
  if (blocks && !blocks.includes(h.block)) continue;
  const team = JSON.parse(fs.readFileSync(path.join(root, h.from), 'utf8'));
  const onTeam = new Set(team.side.heroes.map(x => cat.hero(x.hero)?.slug ?? x.hero));
  for (const [slot, cands] of Object.entries(h.pool)) {
    if (!onTeam.has(slot)) { console.error(`${id}: slot "${slot}" is not on ${h.from}`); problems++; }
    for (const c of cands) {
      const hc = cat.hero(c);
      if (!hc) { console.error(`${id}: unknown hero "${c}"`); problems++; }
      else if (onTeam.has(hc.slug)) { console.error(`${id}: "${c}" is already on the host`); problems++; }
    }
  }
  // no "id" key: a team file's own id would override the variant ids (see experiments/LOG.md, round v9 bug)
  const out = { name: `${team.name} (v18 ${id})`, notes: `v18 host built from ${h.from}; field ${h.field}; block ${h.block}`, side: team.side, pool: h.pool };
  fs.writeFileSync(path.join(outDir, id + '.json'), JSON.stringify(out, null, 1) + '\n');
  // The variant files, written the way `league.mjs variants --only pool` writes them (same ids, "base" and swap rule:
  // the candidate takes the slot's pos and Overdrive order, default build). Done here because `variants` also builds
  // every artifact-fit variant before filtering, which takes minutes per host.
  const dir = path.join(here, 'screen', id);
  fs.mkdirSync(dir, { recursive: true });
  for (const f of fs.readdirSync(dir)) if (f.endsWith('.json')) fs.unlinkSync(path.join(dir, f));
  const write = (vid, name, side) => fs.writeFileSync(path.join(dir, vid + '.json'), JSON.stringify({ id: vid, base: id, name, side }, null, 1) + '\n');
  write(id + '--base', out.name + ' (base)', team.side);
  let n = 0;
  team.side.heroes.forEach((hh, i) => {
    const slot = cat.hero(hh.hero)?.slug ?? hh.hero;
    for (const c of h.pool[slot] || []) {
      const cm = cat.hero(c); if (!cm || onTeam.has(cm.slug)) continue;
      const side = structuredClone(team.side);
      side.heroes[i] = { hero: cm.slug, pos: hh.pos, order: hh.order };
      write(`${id}--${slot}-${cm.slug}`, `${slot} -> ${cm.slug}`, side);
      n++;
    }
  });
  console.log(`${id}: ${n} swaps from ${h.from} (field ${h.field}) -> ${path.relative(root, dir)}`);
}
if (problems) { console.error(`${problems} problem(s); fix slots.json`); process.exit(1); }
