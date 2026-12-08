// Round v22: builds the live TW team compositions (tw-meta.json) as team files in teams-tw-meta/, and the league pool
// experiments/v22/tw-league/ = those + the current TW teams (teams/) + the TW variants (experiments/tw-variants/).
//   node experiments/v22/build_tw.mjs
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { catalog } from '../../sim/catalog.mjs';

const here = path.dirname(fileURLToPath(import.meta.url));
const root = path.join(here, '..', '..');
const spec = JSON.parse(fs.readFileSync(path.join(here, 'tw-meta.json'), 'utf8'));
const cat = catalog();
const slug = h => cat.hero(h)?.slug ?? h;
const read = f => JSON.parse(fs.readFileSync(path.join(root, f), 'utf8'));
const listDir = d => fs.readdirSync(path.join(root, d)).filter(f => f.endsWith('.json')).map(f => path.join(d, f));

// per-unit builds the project settled on (Artemis Ranger, Zeus / Tohka gear...): first entry found in the team files
const STANDING = new Set(['artemis', 'zeus', 'kurumi-tokisaki', 'tohka-yatogami']);   // Artemis Ranger; Zeus / Tohka gear; Kurumi's bow
const extras = new Map();
for (const f of [...listDir('teams'), ...listDir('teams-global')]) {
  for (const h of read(f).side.heroes) {
    const { hero, pos, order, ...rest } = h;
    // only the standing per-unit rules, not team-specific tuning (e.g. Blue's Arcane sets on Ophelia / Azure Dragon)
    if (STANDING.has(slug(hero)) && Object.keys(rest).length && !extras.has(slug(hero))) extras.set(slug(hero), rest);
  }
}

const outDir = path.join(root, 'teams-tw-meta');
fs.mkdirSync(outDir, { recursive: true });
for (const f of fs.readdirSync(outDir)) if (f.endsWith('.json')) fs.unlinkSync(path.join(outDir, f));
for (const [id, t] of Object.entries(spec.teams)) {
  const archFile = spec.archetypes[t.arch].wyrmFrom;
  const arch = read(archFile);
  const archOrder = new Map(arch.side.heroes.map(h => [slug(h.hero), h.order ?? 99]));
  const units = Object.entries(t.slots).map(([u, pos], i) => {
    if (!cat.hero(u)) throw new Error(`${id}: unknown hero ${u}`);
    return { u: slug(u), pos, i };
  });
  if (units.length !== 6) throw new Error(`${id}: ${units.length} units`);
  if (new Set(units.map(x => x.pos)).size !== units.length) throw new Error(`${id}: two units in one slot`);
  units.sort((a, b) => ((archOrder.get(a.u) ?? 50) - (archOrder.get(b.u) ?? 50)) || a.i - b.i);
  const heroes = units.map((x, order) => ({ hero: x.u, pos: x.pos, order, ...(extras.get(x.u) || {}) }));
  const side = { ...structuredClone(arch.side), heroes, server: 'tw' };
  fs.writeFileSync(path.join(outDir, id + '.json'), JSON.stringify({
    name: `TW ${id}`, archetype: t.arch,
    notes: `Live TW composition read out by the user (2026-12-08): ${t.user}. Wyrm, wyrmspells and artifacts from ${archFile}.`,
    side }, null, 1) + '\n');
}
console.log(`${Object.keys(spec.teams).length} TW meta teams -> teams-tw-meta/`);

// league pool
const pool = path.join(here, 'tw-league');
fs.mkdirSync(pool, { recursive: true });
for (const f of fs.readdirSync(pool)) if (f.endsWith('.json')) fs.unlinkSync(path.join(pool, f));
const ours = { 'blue-tohka': 'blue', 'claude-dark-reflect': 'gaia-hypnos', 'dark-gaia': 'dark', 'green-kurumi': 'green',
  'light-zeus': 'light', 'otherworld': 'otherworld', 'red-poseidon': 'red', 'otherworld-loki': 'otherworld', 'otherworld-lupin': 'otherworld' };
let n = 0;
for (const f of [...listDir('teams-tw-meta'), ...listDir('teams'), ...listDir('experiments/tw-variants')]) {
  const id = path.basename(f, '.json');
  const t = read(f);
  const archetype = t.archetype ?? ours[id];
  if (!archetype) throw new Error(`no archetype for ${f}`);
  const outId = f.startsWith('teams-tw-meta') ? id : `ours--${archetype}--${id}`;
  fs.writeFileSync(path.join(pool, outId + '.json'), JSON.stringify({ name: t.name, archetype, from: f, side: { ...t.side, server: 'tw' } }, null, 1) + '\n');
  n++;
}
console.log(`${n} teams -> experiments/v22/tw-league/`);
