#!/usr/bin/env node
// Downloads the hideoutgacha.com battle-simulator files the headless simulator needs into local/site/
// (git-ignored; DT_LOCAL moves it). These files belong to hideoutgacha.com: every user downloads their own copy
// from the site, exactly as the browser does when the simulator page opens. Never commit or share them.
//
//   node tools/fetch_site.mjs                   engine, runtime chunk, core.json.gz, Copy.0.json.gz (~3.5 MB, once)
//   node tools/fetch_site.mjs --extra ruins     also the Wyrmbone Ruins shards for floors 1801-2500 (~420 KB)
//   node tools/fetch_site.mjs --extra ruins-low,guild    floors 1301-1800 / Guild Conquest boss shards
//   node tools/fetch_site.mjs --force           download again even when local/site already matches the site
//
// How it finds the files (docs/data-sources.md): the battle-simulator page lists Next.js's webpack runtime, whose
// chunk map gives the engine chunk 97801's hash; the engine names the runtime chunk 92619's hash and the data version.
// If the site already serves files newer than the project's snapshot (tools/site-snapshot.json), it says so: the
// simulator usually still runs, but results can differ from the project's and the self-test may flag it.
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const HERE = path.dirname(fileURLToPath(import.meta.url));
const LOCAL = process.env.DT_LOCAL || path.join(HERE, '..', 'local');
const SITE = path.join(LOCAL, 'site');
const SNAPSHOT = JSON.parse(fs.readFileSync(path.join(HERE, 'site-snapshot.json'), 'utf8'));
const PAGE = '/games/dragon-traveler/battle-simulator';

// Optional table shards (docs/data-sources.md: Wyrmbone Ruins, Guild Conquest)
const range = (a, b, t) => Array.from({ length: b - a + 1 }, (_, i) => `${t}.${a + i}`);
const EXTRAS = {
  ruins: ['stages', 'Copy.12', 'Copy.13', 'CopyEnemy.12', 'CopyEnemy.13', 'MonsterMyths.8', 'MonsterMyths.9', 'MonsterMyths.10', ...range(133, 145, 'Monsters')],
  'ruins-low': ['stages', 'Copy.10', 'Copy.11', 'CopyEnemy.0', 'CopyEnemy.10', 'CopyEnemy.11', 'MonsterMyths.0', 'MonsterMyths.5', 'MonsterMyths.6', 'MonsterMyths.7', ...range(12, 14, 'Monsters'), ...range(112, 132, 'Monsters')],
  guild: ['Copy.4', 'Copy.5', 'CopyEnemy.4', 'Monsters.6'],
};

const args = process.argv.slice(2);
const opt = (k, d) => { const i = args.indexOf(k); return i >= 0 ? args[i + 1] : d; };
const BASE = (opt('--base', 'https://www.hideoutgacha.com')).replace(/\/$/, '');
const force = args.includes('--force');
const extras = (opt('--extra', '') || '').split(',').filter(Boolean);
for (const e of extras) if (!EXTRAS[e]) die(`unknown --extra ${e}; known: ${Object.keys(EXTRAS).join(', ')}`);

function die(msg) { console.error(`\nfetch_site: ${msg}`); process.exit(1); }

async function get(url, kind = 'text') {
  let r;
  try {
    r = await fetch(url, { headers: { 'User-Agent': 'dt-battle-sim fetch_site (one-time setup download)' }, signal: AbortSignal.timeout(90_000) });
  } catch (e) {
    die(`could not reach ${url} (${e.cause?.code || e.message}). Check the internet connection; a work or school network may block the site.`);
  }
  if (!r.ok) die(`${url}: HTTP ${r.status}`);
  return kind === 'text' ? r.text() : Buffer.from(await r.arrayBuffer());
}

function save(name, buf) {
  const tmp = path.join(SITE, `.${name}.part`);
  fs.writeFileSync(tmp, buf);
  fs.renameSync(tmp, path.join(SITE, name));
}

const isGzip = b => b.length > 2 && b[0] === 0x1f && b[1] === 0x8b;
const kb = n => `${(n / 1024).toFixed(0)} KB`;

async function main() {
  console.log(`Reading ${BASE}${PAGE} ...`);
  const html = await get(BASE + PAGE);
  const scripts = [...new Set([...html.matchAll(/\/_next\/static\/chunks\/[^"'\s\\]+\.js/g)].map(m => m[0]))];
  const wp = scripts.find(s => /\/webpack-[0-9a-f]+\.js$/.test(s));
  if (!wp) die('the page lists no webpack runtime; the site layout changed. Get the files by hand (docs/data-sources.md).');
  const wpSrc = await get(BASE + wp);
  const engineHash = (wpSrc.match(/\b97801:"([0-9a-f]{8,})"/) || [])[1];
  if (!engineHash) die('chunk 97801 (the battle engine) is not in the webpack chunk map; the site was rebuilt with new chunk ids. Get the files by hand (docs/data-sources.md) and tell the project owner.');
  const engineName = `97801.${engineHash}.js`;

  fs.mkdirSync(SITE, { recursive: true });
  const have = fs.readdirSync(SITE);
  const upToDate = have.includes(engineName) && have.includes('core.json.gz') && have.includes('Copy.0.json.gz') && have.some(n => /^92619\..*\.js$/.test(n));
  if (upToDate && !force && !extras.length) {
    console.log(`local/site already has the site's current engine (${engineName}); nothing to download (--force downloads again).`);
    report(engineName, null, null);
    return;
  }

  // A different engine build: move every old site file aside so the simulator can't pick up a stale chunk or shard.
  const stale = have.filter(n => !n.startsWith('.') && n !== engineName && fs.statSync(path.join(SITE, n)).isFile());
  const oldEngine = have.find(n => /^97801\..*\.js$/.test(n) && n !== engineName);
  if (oldEngine && stale.length) {
    const dir = path.join(LOCAL, `site-old-${new Date().toISOString().slice(0, 10)}-${engineHash.slice(0, 6)}`);
    fs.mkdirSync(dir, { recursive: true });
    for (const n of stale) fs.renameSync(path.join(SITE, n), path.join(dir, n));
    console.log(`The site has a new engine build; the old files (${oldEngine} and ${stale.length - 1} more) moved to ${path.relative(process.cwd(), dir) || dir}.`);
  }

  let engine;
  if (!force && fs.existsSync(path.join(SITE, engineName))) engine = fs.readFileSync(path.join(SITE, engineName), 'utf8');
  else {
    console.log(`Downloading the battle engine ${engineName} ...`);
    engine = await get(`${BASE}/_next/static/chunks/${engineName}`);
    if (!engine.includes('"Game.Table"') || !engine.includes('EnumProp')) die(`${engineName} doesn't look like the battle engine (no Game.Table / EnumProp); the site changed. Tell the project owner.`);
    save(engineName, engine);
  }
  const runtimeHash = (engine.match(/"static\/chunks\/"\+\w+\+"\.([0-9a-f]{8,})\.js"/) || [])[1];
  if (!runtimeHash || !engine.includes('92619')) die('the engine no longer names its runtime chunk 92619; the site changed. Tell the project owner.');
  const dataVersion = (engine.match(/JSON\.parse\('\{"r":"([0-9a-f]+)"\}'\)/) || [])[1];
  if (!dataVersion) die('the engine no longer names its data version; the site changed. Tell the project owner.');

  const want = [[`92619.${runtimeHash}.js`, `/_next/static/chunks/92619.${runtimeHash}.js`, 'js'],
    ['core.json.gz', `/data/dt-sim/core.json.gz?v=${dataVersion}`, 'gz'],
    ['Copy.0.json.gz', `/data/dt-sim/Copy.0.json.gz?v=${dataVersion}`, 'gz']];
  for (const n of new Set(extras.flatMap(e => EXTRAS[e]))) want.push([`${n}.json.gz`, `/data/dt-sim/${n}.json.gz?v=${dataVersion}`, 'gz']);
  for (const [name, url, kind] of want) {
    if (!force && fs.existsSync(path.join(SITE, name))) continue;
    const buf = await get(BASE + url, 'buffer');
    if (kind === 'gz' && !isGzip(buf)) die(`${name} is not a gzip file (the site answered with something else).`);
    if (kind === 'js' && buf.length < 1000) die(`${name} is too small (${buf.length} bytes); the site answered with something else.`);
    save(name, buf);
    console.log(`  saved ${name} (${kb(buf.length)})`);
  }
  report(engineName, `92619.${runtimeHash}.js`, dataVersion);
}

function report(engineName, runtimeName, dataVersion) {
  const core = fs.statSync(path.join(SITE, 'core.json.gz')).size;
  const same = engineName === SNAPSHOT.engine && core === SNAPSHOT.coreBytes && (!runtimeName || runtimeName === SNAPSHOT.runtime) && (!dataVersion || dataVersion === SNAPSHOT.dataVersion);
  console.log(`\nDone: the site files are in ${SITE}`);
  if (same) console.log(`They match the snapshot the project's notes and results use (captured ${SNAPSHOT.captured}).`);
  else console.log(`NOTE: the site has newer files than the project's snapshot (${SNAPSHOT.engine}, core.json.gz ${SNAPSHOT.coreBytes} bytes, ${SNAPSHOT.captured}).\n` +
    `Battles still run, but results can differ from the project's, and the self-test may report changed stats.\n` +
    `Tell the project owner the site updated (docs/data-sources.md, "When the site updates").`);
  console.log('Next: node sim/selftest.mjs --quick');
}

main().catch(e => die(e.stack || String(e)));
