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
  const start = src.indexOf("let DF=JSON.parse('") + "let DF=JSON.parse('".length;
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
  _cat = {
    DF,
    hero: index(DF.heroes, 'slug'),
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
