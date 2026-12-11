// Round v22: writes every host's variants from spec.json into experiments/v22/<host>/ (base copy included, so the
// mirror is left out), built from the CURRENT host files.   node experiments/v22/make.mjs
// Changes: ["swap", out, in] (keeps pos and Overdrive order), ["swappos", a, b] (exchange positions),
// ["swaporder", a, b] (exchange Overdrive order), ["odoff", unit], ["remove", unit], ["spell", old, new] (wyrmspell).
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { catalog } from '../../sim/catalog.mjs';

const here = path.dirname(fileURLToPath(import.meta.url));
const root = path.join(here, '..', '..');
const spec = JSON.parse(fs.readFileSync(path.join(here, 'spec.json'), 'utf8'));
const cat = catalog();
const slug = h => cat.hero(h)?.slug ?? h;
const spells = new Set(cat.DF.spells.map(s => s.slug));

for (const [host, h] of Object.entries(spec.hosts)) {
  const team = JSON.parse(fs.readFileSync(path.join(root, h.from), 'utf8'));
  const dir = path.join(here, host);
  fs.mkdirSync(dir, { recursive: true });
  for (const f of fs.readdirSync(dir)) if (f.endsWith('.json')) fs.unlinkSync(path.join(dir, f));
  const write = (vid, name, side) => fs.writeFileSync(path.join(dir, vid + '.json'), JSON.stringify({ id: vid, base: host, name, side }, null, 1) + '\n');
  write(`${host}--base`, `${team.name} (base)`, team.side);
  const find = (s, u, where) => { const i = s.heroes.findIndex(x => slug(x.hero) === slug(u)); if (i < 0) throw new Error(`${where}: ${u} not on the team`); return i; };
  for (const [v, changes] of Object.entries(h.variants)) {
    const where = `${host}/${v}`;
    const s = structuredClone(team.side);
    for (const [op, a, b] of changes) {
      if (op === 'spell') {
        const sp = s.wyrm.spells, i = sp.indexOf(a);
        if (i < 0) throw new Error(`${where}: spell ${a} not equipped`);
        if (!spells.has(b)) throw new Error(`${where}: unknown spell ${b}`);
        sp[i] = b; continue;
      }
      const i = find(s, a, where);
      if (op === 'swap') {
        if (!cat.hero(b)) throw new Error(`${where}: unknown hero ${b}`);
        if (s.heroes.some(x => slug(x.hero) === slug(b))) throw new Error(`${where}: ${b} already on the team`);
        s.heroes[i] = { hero: slug(b), pos: s.heroes[i].pos, order: s.heroes[i].order };
      } else if (op === 'swappos') { const j = find(s, b, where); [s.heroes[i].pos, s.heroes[j].pos] = [s.heroes[j].pos, s.heroes[i].pos]; }
      else if (op === 'swaporder') { const j = find(s, b, where); [s.heroes[i].order, s.heroes[j].order] = [s.heroes[j].order, s.heroes[i].order]; }
      else if (op === 'odoff') s.heroes[i] = { ...s.heroes[i], odOff: true };
      else if (op === 'remove') s.heroes.splice(i, 1);
      else throw new Error(`${where}: unknown change ${op}`);
    }
    write(`${host}--${v}`, changes.map(c => c.join(' ')).join(', '), s);
  }
  console.log(`${host}: ${Object.keys(h.variants).length} variants + base from ${h.from} (field ${h.field})`);
}
