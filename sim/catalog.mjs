// Name lookups (heroes, subclasses, wyrms, wyrmspells, artifacts, gear, Noble Phantasms) from the simulator's
// built-in catalog, plus the game tables the account patches need. Both come from the local site files.
import { fileURLToPath } from 'node:url';
import fs from 'node:fs';
import path from 'node:path';
import zlib from 'node:zlib';

const LOCAL = process.env.DT_LOCAL || path.join(path.dirname(fileURLToPath(import.meta.url)), '..', 'local');
const SITE = path.join(LOCAL, 'site');

function engineFile() {
  const f = fs.readdirSync(SITE).find(n => /^97801\..*\.js$/.test(n));
  if (!f) throw new Error(`engine chunk not found in ${SITE}`);
  return path.join(SITE, f);
}

let _cat = null;
export function catalog() {
  if (_cat) return _cat;
  const src = fs.readFileSync(engineFile(), 'utf8');
  // The catalog literal's variable name changes with each site build (DF until 2026-11-28, DT from 2026-12-11).
  const m = /let [\w$]+=JSON\.parse\('(?=\{"caps")/.exec(src);
  if (!m) throw new Error('engine changed: catalog literal not found; update sim/catalog.mjs');
  const start = m.index + m[0].length;
  const end = src.indexOf("')", start);
  const DF = JSON.parse(src.slice(start, end).replace(/\\'/g, "'"));
  const norm = s => String(s).toLowerCase().replace(/[^a-z0-9]+/g, '');
  const index = (list, ...keys) => {
    const m = new Map();
    for (const x of list) { m.set(String(x.id), x); for (const k of keys) if (x[k]) m.set(norm(x[k]), x); }
    return q => m.get(String(q)) || m.get(norm(q)) || null;
  };
  const sets = DF.gear.sets;
  const pieceByName = new Map();
  for (const s of sets) for (const [part, p] of Object.entries(s.pieces)) pieceByName.set(norm(p.name), { ...p, part: Number(part), set: s });
  const heroIdx = index(DF.heroes, 'slug');
  _cat = {
    DF,
    // Heroes missing from the site's catalog (it stops at SR; e.g. the common dwarf guardian 1301) resolve by game id,
    // or by "hero-<id>", from the game's Heroes table, with their class's most common site defaults (gear, subclass)
    // and the class's generic relic (sim/np-availability.json classFallback). Added 2026-12-08.
    hero: q => heroIdx(q) || coreHero(DF, q),
    subclass: index(DF.subclasses, 'name'),
    wyrm: index(DF.wyrms, 'slug', 'name'),
    spell: index(DF.spells, 'slug', 'name'),
    artifact: index(DF.artifacts, 'slug', 'name'),
    relic: index(DF.relics, 'slug', 'name'),
    gearSet: index(sets, 'name'),
    gearPiece: q => pieceByName.get(norm(q)) || null,
    caps: DF.caps,
  };
  return _cat;
}

let _tables = null;
export function tables() {
  if (_tables) return _tables;
  const raw = zlib.gunzipSync(fs.readFileSync(path.join(SITE, 'core.json.gz')), { finishFlush: zlib.constants.Z_SYNC_FLUSH });
  const core = JSON.parse(raw.toString('utf8'));
  const D = core.tables || core;
  const rows = name => {
    const t = D[name];
    if (!t || !t.cols) return [];
    return t.rows.map(r => Object.fromEntries(t.cols.map((c, i) => [c, r[i]])));
  };
  _tables = { rows };
  return _tables;
}

const CLS = { 1: 'guardian', 2: 'priest', 3: 'assassin', 4: 'warrior', 5: 'archer', 6: 'mage' };
const _coreHeroes = new Map();
function coreHero(DF, q) {
  const m = /^(?:hero-)?(\d+)$/.exec(String(q));
  if (!m) return null;
  const id = Number(m[1]);
  if (_coreHeroes.has(id)) return _coreHeroes.get(id);
  const row = tables().rows('Heroes').find(r => r.id === id);
  if (!row) return null;
  const same = DF.heroes.filter(h => h.post === row.Post);
  const mode = f => { const n = new Map(); for (const h of same) { const k = JSON.stringify(f(h)); n.set(k, (n.get(k) || 0) + 1); }
    return JSON.parse([...n].sort((a, b) => b[1] - a[1])[0][0]); };
  const cls = CLS[row.Post];
  const fallback = JSON.parse(fs.readFileSync(new URL('./np-availability.json', import.meta.url), 'utf8')).classFallback[cls];
  const relic = DF.relics.find(r => r.slug === fallback);
  // star cap = the highest star with a skill row (HeroesSkill id = hero id x 100 + star); commons stop at 9
  const stars = tables().rows('HeroesSkill').filter(r => Math.floor(r.id / 100) === id).map(r => r.Star);
  const meta = { id, slug: `hero-${id}`, quality: row.Quality, post: row.Post, cls, starMax: Math.max(...stars), awakeMax: 0, gear: mode(h => h.gear),
    subclass: mode(h => h.subclass), relic: relic ? relic.id : null, fromCore: true };
  _coreHeroes.set(id, meta);
  return meta;
}
