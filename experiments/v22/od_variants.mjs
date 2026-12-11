// Round v22, block F: Overdrive-order screen. For each team writes experiments/v22/od/<id>/ with the base, one variant
// per unit with its Overdrive off ("off-<unit>") and one per unit moved to the front of the Overdrive order
// ("first-<unit>", the others keep their relative order).
//   node experiments/v22/od_variants.mjs
// Teams: the TW field (teams-tw-field/, written by pick_field.mjs) and the global field (teams-global/).
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const here = path.dirname(fileURLToPath(import.meta.url));
const root = path.join(here, '..', '..');
const sets = [['teams-tw-field', 'tw-'], ['teams-global', 'g-']];
const outRoot = path.join(here, 'od');
let n = 0;
for (const [dir, prefix] of sets) {
  const full = path.join(root, dir);
  if (!fs.existsSync(full)) { console.error(`skip ${dir}: missing (run pick_field.mjs first)`); continue; }
  for (const f of fs.readdirSync(full).filter(f => f.endsWith('.json'))) {
    const team = JSON.parse(fs.readFileSync(path.join(full, f), 'utf8'));
    const id = prefix + path.basename(f, '.json');
    const out = path.join(outRoot, id);
    fs.mkdirSync(out, { recursive: true });
    for (const g of fs.readdirSync(out)) if (g.endsWith('.json')) fs.unlinkSync(path.join(out, g));
    const write = (vid, name, side) => fs.writeFileSync(path.join(out, `${id}--${vid}.json`), JSON.stringify({ id: `${id}--${vid}`, base: id, name, side }, null, 1) + '\n');
    write('base', `${team.name} (base)`, team.side);
    const heroes = team.side.heroes.map((h, i) => ({ ...h, order: h.order ?? i }));
    const byOrder = heroes.slice().sort((a, b) => a.order - b.order);
    for (const h of heroes) {
      const off = structuredClone(team.side);
      off.heroes = heroes.map(x => x.hero === h.hero ? { ...x, odOff: true } : { ...x });
      write(`off-${h.hero}`, `${h.hero} Overdrive off`, off);
      if (h.order === byOrder[0].order) continue;
      const first = structuredClone(team.side);
      const seq = [h, ...byOrder.filter(x => x.hero !== h.hero)];
      first.heroes = heroes.map(x => ({ ...x, order: seq.findIndex(y => y.hero === x.hero) }));
      write(`first-${h.hero}`, `${h.hero} Overdrive first`, first);
    }
    n++;
  }
}
console.log(`${n} teams -> experiments/v22/od/<id>/ (base, off-<unit>, first-<unit>)`);
