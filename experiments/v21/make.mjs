// Round v21: writes the variant teams of spec.json into experiments/v21/green/ (base copy included, so the mirror is
// left out), built from the CURRENT host file.   node experiments/v21/make.mjs
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { catalog } from '../../sim/catalog.mjs';

const here = path.dirname(fileURLToPath(import.meta.url));
const root = path.join(here, '..', '..');
const spec = JSON.parse(fs.readFileSync(path.join(here, 'spec.json'), 'utf8'));
const cat = catalog();
const slug = h => cat.hero(h)?.slug ?? h;
const team = JSON.parse(fs.readFileSync(path.join(root, spec.host), 'utf8'));
const host = 'green';
const dir = path.join(here, host);
fs.mkdirSync(dir, { recursive: true });
for (const f of fs.readdirSync(dir)) if (f.endsWith('.json')) fs.unlinkSync(path.join(dir, f));
const write = (vid, name, side) => fs.writeFileSync(path.join(dir, vid + '.json'), JSON.stringify({ id: vid, base: host, name, side }, null, 1) + '\n');
write(`${host}--base`, `${team.name} (base)`, team.side);
const find = (s, h, where) => { const i = s.heroes.findIndex(x => slug(x.hero) === slug(h)); if (i < 0) throw new Error(`${where}: ${h} not on the team`); return i; };
for (const [v, changes] of Object.entries(spec.variants)) {
  const s = structuredClone(team.side);
  for (const [op, a, b] of changes) {
    const i = find(s, a, v);
    if (op === 'swap') {
      if (!cat.hero(b)) throw new Error(`${v}: unknown hero ${b}`);
      if (s.heroes.some(x => slug(x.hero) === slug(b))) throw new Error(`${v}: ${b} already on the team`);
      s.heroes[i] = { hero: slug(b), pos: s.heroes[i].pos, order: s.heroes[i].order };
    } else if (op === 'swappos') {
      const j = find(s, b, v);
      [s.heroes[i].pos, s.heroes[j].pos] = [s.heroes[j].pos, s.heroes[i].pos];
    } else throw new Error(`${v}: unknown change ${op}`);
  }
  write(`${host}--${v}`, changes.map(c => c.join(' ')).join(', '), s);
}
console.log(`${Object.keys(spec.variants).length} variants + base from ${spec.host} -> ${path.relative(root, dir)}`);
