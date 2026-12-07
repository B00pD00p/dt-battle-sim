// Round v19: writes the variant files of spec.json into experiments/v19/screen/<host>/ (base copy included, so
// `compare` leaves the mirror out) and the league teams into experiments/v19/league/. Built from the CURRENT team
// files, like round v18.   node experiments/v19/make.mjs
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { catalog } from '../../sim/catalog.mjs';

const here = path.dirname(fileURLToPath(import.meta.url));
const root = path.join(here, '..', '..');
const spec = JSON.parse(fs.readFileSync(path.join(here, 'spec.json'), 'utf8'));
const cat = catalog();
const slug = h => cat.hero(h)?.slug ?? h;
const read = f => JSON.parse(fs.readFileSync(path.join(root, f), 'utf8'));
const fresh = dir => { fs.mkdirSync(dir, { recursive: true }); for (const f of fs.readdirSync(dir)) if (f.endsWith('.json')) fs.unlinkSync(path.join(dir, f)); };

function apply(side, changes, where) {
  const s = structuredClone(side);
  for (const [op, a, b] of changes) {
    const i = s.heroes.findIndex(h => slug(h.hero) === slug(a));
    if (i < 0) throw new Error(`${where}: ${a} is not on the team`);
    if (op === 'swap') {
      if (!cat.hero(b)) throw new Error(`${where}: unknown hero ${b}`);
      if (s.heroes.some(h => slug(h.hero) === slug(b))) throw new Error(`${where}: ${b} already on the team`);
      s.heroes[i] = { hero: slug(b), pos: s.heroes[i].pos, order: s.heroes[i].order };
    } else if (op === 'odoff') s.heroes[i] = { ...s.heroes[i], odOff: true };
    else if (op === 'remove') s.heroes.splice(i, 1);
    else throw new Error(`${where}: unknown change ${op}`);
  }
  return s;
}

const built = {};
for (const [host, h] of Object.entries(spec.hosts)) {
  const team = read(h.from);
  const dir = path.join(here, 'screen', host);
  fresh(dir);
  const write = (vid, name, side) => fs.writeFileSync(path.join(dir, vid + '.json'), JSON.stringify({ id: vid, base: host, name, side }, null, 1) + '\n');
  write(`${host}--base`, `${team.name} (base)`, team.side);
  built[host] = {};
  for (const [v, changes] of Object.entries(h.variants)) {
    const side = apply(team.side, changes, `${host}/${v}`);
    built[host][v] = side;
    write(`${host}--${v}`, changes.map(c => c.join(' ')).join(', '), side);
  }
  console.log(`${host}: ${Object.keys(h.variants).length} variants from ${h.from}`);
}

const ldir = path.join(here, 'league');
fresh(ldir);
for (const [id, src] of Object.entries(spec.league.teams)) {
  const side = Array.isArray(src) ? built[src[0]][src[1]] : read(src).side;
  const name = Array.isArray(src) ? `${src[0]} ${src[1]}` : read(src).name;
  fs.writeFileSync(path.join(ldir, id + '.json'), JSON.stringify({ name, side }, null, 1) + '\n');
}
console.log(`league: ${Object.keys(spec.league.teams).length} teams`);
