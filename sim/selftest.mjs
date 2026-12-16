#!/usr/bin/env node
// Checks to run before a batch of battles (overnight.cmd runs it first and stops on a failure). Each check targets a
// kind of mistake that has cost this project reruns before: a config change that silently changes every stat
// (the howlkin EffectLevel bug), an equipped item that does nothing (the wyrmspell-quality bug that disabled the
// Master auras), a practice dummy that kills units (the Blazing Dragon bug), a unit or artifact that isn't legal on
// the server its team is for (Galahad in global Red), an engine patch that changes results.
//
//   node sim/selftest.mjs [--quick] [--static] [--update] [--tier 30m] [--dirs teams,teams-global,...] [--workers N]
//   (default folders: teams, teams-global, teams-tw-meta, teams-tw-field where they exist)
//
//   static (always): every team file in the team folders builds at the tier; heroes, positions and Overdrive orders
//     are valid; units, Noble Phantasms and artifacts are legal for the team's server (sim/servers.json,
//     np-availability.json, artifacts.json); no common (quality 2) artifacts; wyrmspells match the wyrm's faction.
//   engine (skipped with --static):
//     determinism   same battle twice -> identical result; seeds share one input hash; a build-only probe gives the
//                   same input hash as the battle (sim/provenance.mjs)
//     speedups      the engine speed patches leave results unchanged (sim/check_speedups.mjs, short battle)
//     snapshot      start-of-battle stats of reference setups (the teams in teams-global and teams at the tier, plus
//                   the calibration unit, the user's Artemis setup, at 30m / 55m / max) against
//                   sim/selftest-snapshot.json, which stores each setup's side, so team-file edits don't matter. Any
//                   difference fails: if the change is intended (a tier fix, a new override), rerun with --update and say why
//                   in the commit. Prints the calibration unit next to the in-game values.
//   full only (skipped with --quick):
//     liveness      each artifact and wyrmspell of every global team is taken off in turn; if the 30 s battle and
//                   all start stats stay identical the item does nothing. Items already known to be inert (stored in
//                   the snapshot file, with --update) are listed; a newly inert item fails.
//     dummy         each global team hits the practice dummy for 30 s (sim/drill.mjs offense): none of its units may
//                   fall (a falling unit means the dummy is dealing damage).
// Exit code 1 if anything failed. --update rewrites the snapshot (stats and known-inert list) from this run.
process.env.DT_EXPOSE_BATTLE = '1';
import fs from 'node:fs';
import path from 'node:path';
import { execFileSync } from 'node:child_process';
import { fileURLToPath } from 'node:url';

const HERE = path.dirname(fileURLToPath(import.meta.url));
const REPO = path.join(HERE, '..');
const args = process.argv.slice(2);
const opt = (k, d) => { const i = args.indexOf(k); return i >= 0 ? args.splice(i, 2)[1] : d; };
const flag = k => { const i = args.indexOf(k); if (i >= 0) { args.splice(i, 1); return true; } return false; };
const quick = flag('--quick'), staticOnly = flag('--static'), update = flag('--update');
const tier = opt('--tier', '30m');
const SNAP_FILE = path.join(HERE, 'selftest-snapshot.json');
const dirsArg = opt('--dirs', null);

const { catalog } = await import('./catalog.mjs');
const { buildMatch, resolveSide, npAvailability, lookup } = await import('./scenario.mjs');
const { isGlobal } = await import('./grid.mjs');
const { loadTeams } = await import('./league.mjs');
const { runAll, probeInputs, defaultWorkers } = await import('./run.mjs');
const { envInfo } = await import('./provenance.mjs');
const workers = Number(opt('--workers', Math.min(defaultWorkers(), 4)));

let fails = 0, warns = 0;
const say = (kind, msg) => {
  if (kind === 'FAIL') fails++;
  if (kind === 'WARN') warns++;
  console.log(`${kind.padEnd(4)} ${msg}`);
};
const section = s => console.log(`\n== ${s}`);
const rel = f => path.relative(REPO, f).split(path.sep).join('/');

// ---------- static: team files ----------
const servers = JSON.parse(fs.readFileSync(path.join(HERE, 'servers.json'), 'utf8'));
const today = new Date().toISOString().slice(0, 10);
// Default: the current fields. Older experiment folders (teams-global-q2, teams-red-only...) are left as they were run;
// name them with --dirs to check them too.
const DEFAULT_DIRS = ['teams', 'teams-global', 'teams-tw-meta', 'teams-tw-field', 'teams-tw-field-no-tohka'];
const teamDirs = (dirsArg ? dirsArg.split(',') : DEFAULT_DIRS)
  .map(d => path.join(REPO, d)).filter(d => fs.existsSync(d) && fs.statSync(d).isDirectory());

function lintTeams() {
  section(`team files (${teamDirs.map(rel).join(', ')}) at tier ${tier}`);
  const c = catalog();
  const notGlobalNp = new Set(npAvailability().notGlobal);
  const later = new Map();  // unit -> teams (scheduled, not out yet): one line per unit
  let n = 0;
  for (const dir of teamDirs) {
    let teams;
    try { teams = loadTeams(dir); } catch (e) { say('FAIL', `${rel(dir)}: ${e.message}`); continue; }
    const ids = new Map();
    for (const t of teams) {
      n++;
      const where = rel(t.file);
      if (ids.has(t.id)) say('FAIL', `${where}: team id "${t.id}" also used by ${rel(ids.get(t.id))} (results are keyed by id)`);
      ids.set(t.id, t.file);
      const side = t.side;
      if (!side || !Array.isArray(side.heroes)) { say('FAIL', `${where}: no side.heroes`); continue; }
      const server = side.server ?? process.env.DT_SERVER ?? 'global';
      if (side.heroes.length < 1 || side.heroes.length > 6) say('FAIL', `${where}: ${side.heroes.length} heroes`);
      const pos = side.heroes.map((h, i) => h.pos ?? i), ord = side.heroes.map((h, i) => h.order ?? i);
      if (new Set(pos).size !== pos.length) say('FAIL', `${where}: two heroes share a formation slot (${pos.join(', ')})`);
      if (new Set(ord).size !== ord.length) say('WARN', `${where}: two heroes share an Overdrive order (${ord.join(', ')})`);
      let resolved;
      try { buildMatch({ tier, left: side, right: side }); resolved = resolveSide(side, tier); }
      catch (e) { say('FAIL', `${where}: doesn't build at ${tier}: ${e.message}`); continue; }
      for (const h of side.heroes) {
        let slug;
        try { slug = lookup('hero', h.hero ?? h.id).slug; } catch { continue; }
        if (server !== 'global') continue;
        if (servers.notGlobal[slug]) say('FAIL', `${where}: ${slug} is not on global (${servers.notGlobal[slug]}); mark the team "server": "tw" or swap the unit`);
        else if (servers.unconfirmed[slug]) say('WARN', `${where}: ${slug} may not be on global (${servers.unconfirmed[slug]})`);
        else if (servers.scheduled[slug] && servers.scheduled[slug] > today) {
          if (!later.has(slug)) later.set(slug, []);
          later.get(slug).push(where);
        }
        if (h.np && typeof h.np === 'object' && h.np.id !== undefined) {
          const np = lookup('relic', h.np.id);
          if (notGlobalNp.has(np.slug)) say('FAIL', `${where}: ${slug} names the Noble Phantasm ${np.slug}, which isn't out on global (np-availability.json)`);
        }
      }
      const arts = resolved.wyrm?.artifacts || [];
      for (const a of arts) {
        const art = c.artifact(a);
        if (!art) { say('FAIL', `${where}: unknown artifact ${a}`); continue; }
        if (art.quality === 2) say('FAIL', `${where}: common artifact ${art.name} in the loadout (rule 2026-12-07: no commons)`);
        if (server === 'global' && !isGlobal(a)) say('FAIL', `${where}: ${art.name} is not on global (artifacts.json)`);
      }
      const wyrm = c.wyrm(resolved.wyrm?.id ?? side.wyrm?.id);
      if (wyrm) {
        const spells = (side.wyrm?.spells || wyrm.spells || []).filter(s => s !== 0 && s !== null).map(s => c.spell(s));
        for (const s of spells) if (s && s.faction !== 0 && !(wyrm.factions || []).includes(s.faction))
          say('FAIL', `${where}: wyrmspell ${s.name} needs faction ${s.faction}, wyrm ${wyrm.slug ?? wyrm.id} is ${(wyrm.factions || []).join('/') || 'none'} (wyrmspells are faction-locked)`);
      }
    }
  }
  for (const [slug, where] of later) say('WARN', `${slug} reaches global on ${servers.scheduled[slug]} (dtwiki); used in ${where.length} global team(s): ${where.slice(0, 4).join(', ')}${where.length > 4 ? ', ...' : ''}`);
  say('ok', `${n} team files checked`);
}

lintTeams();

// Placement (user, 2026-12-10): every team file in a folder that experiments/overnight-plan.txt runs must follow the
// game's formation rules, so an illegal variant fails here instead of stopping a batch mid-night. Placement only; the
// other lint rules stay limited to the field folders above.
function placementInPlan() {
  const plan = path.join(REPO, 'experiments', 'overnight-plan.txt');
  if (!fs.existsSync(plan)) return;
  const dirs = new Set();
  for (const line of fs.readFileSync(plan, 'utf8').split(/\r?\n/)) {
    if (!line.trim() || line.trim().startsWith('#')) continue;
    for (const tok of line.split(/\s+/)) {
      const p = path.join(REPO, tok.replace(/\\/g, '/'));
      if (!tok.startsWith('-') && fs.existsSync(p) && fs.statSync(p).isDirectory()) dirs.add(p);
    }
  }
  if (!dirs.size) return;
  section(`placement in the plan's folders (${[...dirs].map(rel).join(', ')})`);
  const ROWS = ['front', 'middle', 'back'];
  const ALLOWED = { guardian: [0], warrior: [0, 1], assassin: [0, 1, 2], priest: [1, 2], archer: [1, 2], mage: [1, 2] };
  const CLS = { 1: 'guardian', 2: 'priest', 3: 'assassin', 4: 'warrior', 5: 'archer', 6: 'mage' };
  let n = 0, bad = 0;
  for (const dir of dirs) {
    let teams;
    try { teams = loadTeams(dir); } catch (e) { say('FAIL', `${rel(dir)}: ${e.message}`); continue; }
    for (const t of teams) {
      n++;
      (t.side?.heroes || []).forEach((h, i) => {
        let meta;
        try { meta = lookup('hero', h.hero ?? h.id); } catch { return; }
        const cls = meta.cls ?? CLS[meta.post], pos = h.pos ?? i, row = Math.floor(pos / 3);
        if (ALLOWED[cls] && !ALLOWED[cls].includes(row)) { bad++; say('FAIL', `${rel(t.file)}: ${meta.slug} (${cls}) in the ${ROWS[row]} row (pos ${pos})`); }
      });
    }
  }
  if (!bad) say('ok', `${n} team files in the plan's folders follow the placement rules`);
}
placementInPlan();
if (staticOnly) finish();

// ---------- engine checks ----------
const readTeam = f => JSON.parse(fs.readFileSync(path.join(REPO, f), 'utf8'));
const snapshotTeams = ['teams-global', 'teams'].filter(d => fs.existsSync(path.join(REPO, d)));
const globalTeams = fs.existsSync(path.join(REPO, 'teams-global')) ? loadTeams(path.join(REPO, 'teams-global')) : [];
const strip = r => { const { name, prov, ...x } = r; return x; };

section('determinism and provenance');
{
  const t = globalTeams[0] ?? loadTeams(path.join(REPO, 'teams'))[0];
  const o = globalTeams[1] ?? t;
  const cases = [{ name: 'det', scenario: { tier, left: t.side, right: o.side } }];
  const a = await runAll(cases, { seeds: 2, seconds: 20, workers: 2, quiet: true });
  const b = await runAll(cases, { seeds: 1, seconds: 20, workers: 1, quiet: true });
  const probe = await probeInputs(cases, { workers: 1, seconds: 20 });
  const a0 = a.find(r => r.seed === 0), a1 = a.find(r => r.seed === 1);
  if (JSON.stringify(strip(a0)) !== JSON.stringify(strip(b[0]))) say('FAIL', 'the same battle run twice gave different results');
  else say('ok', `same battle, same result (${t.id} vs ${o.id}, 20 s)`);
  if (a0.prov.input !== a1.prov.input) say('FAIL', 'two seeds of one matchup have different input hashes');
  else if (probe.get('det') !== a0.prov.input) say('FAIL', 'the build-only probe and the battle give different input hashes (resume would rerun everything)');
  else say('ok', `input hash ${a0.prov.input} stable across seeds and probe; env ${envInfo().env}`);
}

section('Godking Clash 1v1 path (sim/godking.mjs)');
{
  // A duel on the Godking stage builds, has one hero a side and no wyrm, is deterministic, and is labelled apart from
  // the arena (its rows must never mix with arena rows).
  const duel = { mode: 'godking', copy: 22, tier, season: 1, left: { heroes: [{ hero: 'artemis' }], power: 'equal' }, right: { heroes: [{ hero: 'loki' }], power: 'equal' } };
  const cases = [{ name: 'gk', scenario: duel }];
  try {
    const a = await runAll(cases, { seeds: 1, seconds: 20, workers: 1, quiet: true });
    const b = await runAll(cases, { seeds: 1, seconds: 20, workers: 1, quiet: true });
    const units = a[0].units.map(u => `${u.side}:${u.formate}`).sort().join(',');
    if (units !== 'left:4,right:4') say('FAIL', `a Godking duel should have one hero a side in slot 4 and no wyrm, got ${units}`);
    else if (JSON.stringify(strip(a[0])) !== JSON.stringify(strip(b[0]))) say('FAIL', 'the same Godking duel run twice gave different results');
    else if (a[0].prov.env === envInfo().env) say('FAIL', 'Godking rows carry the arena label (sim/provenance.mjs mode)');
    else say('ok', `Artemis vs Loki on copy 22, season 1: deterministic, own label (env ${a[0].prov.env})`);
  } catch (e) { say('FAIL', `Godking duel: ${e.message.split('\n')[0]}`); }
}

section('engine speed patches');
try {
  const out = execFileSync(process.execPath, [path.join(HERE, 'check_speedups.mjs'), 'scenarios/tohka-vs-kurumi.json', '1', '20'], { cwd: REPO, encoding: 'utf8' });
  say('ok', out.trim());
} catch (e) { say('FAIL', `speed patches change results: ${(e.stdout || e.message).trim()}`); }

// start-of-battle stats of the left side's heroes: { hero slug: { prop: value } }
const PROPS = { hpMax: null, atk: 61, armor: 62, mres: 63, pen: 64, crit: 66, critRes: 67, block: 70, brk: 71, dodge: 68, haste: 730, asPct: 151, bonusDmg: 801, physDmg: 804, dmgRed: 901, physImm: 904, ignore: 430, critDmg: 603 };
const { startEngine } = await import('./engine_host.mjs');
const { installHook } = await import('./scenario.mjs');
const eng = await startEngine(); installHook();
const heroSlug = id => catalog().hero(id)?.slug ?? String(id);
async function startStats(scenario) {
  const [r] = await eng.run(buildMatch(scenario), [0], { maxFrames: 2 });
  const a = globalThis.__dtBattle, num = globalThis.__dtNum, out = {};
  for (const u of r.result.units) {
    if (!u.self || u.formate === 9) continue;
    const cp = a.GetE(u.uid).GetCompProp();
    const s = {};
    for (const [k, id] of Object.entries(PROPS)) s[k] = id === null ? Math.round(u.hpMax) : +num(cp.GetProp__World_EnumProp(a, id)).toFixed(3);
    out[heroSlug(u.hero)] = s;
  }
  return out;
}

section('stat snapshot');
// Each entry stores the side it was built from, so editing a team file doesn't trip the check: it tests the tiers, the
// scenario code, the engine, the game data and the overrides. --update takes the sides from the current team files.
const snap = fs.existsSync(SNAP_FILE) ? JSON.parse(fs.readFileSync(SNAP_FILE, 'utf8')) : null;
const now = { _about: 'Written by node sim/selftest.mjs --update. Start-of-battle stats of reference setups (the side each was built from is stored with it, so team-file edits do not change the check) and items known to do nothing (liveness, global teams). Update only for intended changes, and say why in the commit.', env: envInfo(), setups: {}, inert: snap?.inert ?? {} };
// Calibration unit (docs/findings.md, "Stat check against the game"): the user's Artemis, grade IV level 83, no gear,
// no relic, Ranger, no wyrm. In game: HP 5.27M, ATK 667.5K, Break 174, Dodge 448. Back row (pos 6) since the placement
// rules (2026-12-10): archers can't stand in front; her start-of-battle stats don't depend on the slot.
const CAL = { name: 'calibration: Artemis (user, IV 83, no gear / relic, Ranger, no wyrm)', game: { hpMax: 5.27e6, atk: 667.5e3, brk: 174, dodge: 448 },
  side: { heroes: [{ hero: 'artemis', pos: 6, subclass: 'Ranger', level: 83, promotion: 533, gear: [0, 0, 0, 0, 0, 0], np: false }], wyrm: null } };
const setups = {};
if (update || !snap) {
  for (const t of ['30m', '55m', 'max']) setups[`${t}/calibration-artemis`] = { tier: t, side: CAL.side };
  for (const d of snapshotTeams) for (const t of loadTeams(path.join(REPO, d))) setups[`${tier}/${d}/${t.id}`] = { tier, side: t.side };
} else Object.assign(setups, Object.fromEntries(Object.entries(snap.setups).map(([k, v]) => [k, { tier: v.tier, side: v.side }])));
for (const [k, s] of Object.entries(setups)) {
  try { now.setups[k] = { ...s, stats: await startStats({ tier: s.tier, left: s.side, right: s.side }) }; }
  catch (e) { say('FAIL', `${k} doesn't build any more: ${e.message}`); }
}
{
  const cal = now.setups['30m/calibration-artemis']?.stats.artemis;
  if (cal) console.log(`info ${CAL.name} at 30m: ` + Object.entries(CAL.game).map(([k, g]) => `${k} ${fmt(cal[k])} (game ${fmt(g)}, ${cal[k] >= g ? '+' : ''}${(100 * (cal[k] / g - 1)).toFixed(0)}%)`).join(', '));
}
function fmt(x) { return Math.abs(x) >= 1e6 ? (x / 1e6).toFixed(2) + 'M' : Math.abs(x) >= 1e4 ? (x / 1e3).toFixed(1) + 'K' : String(x); }
if (!snap) say(update ? 'ok' : 'WARN', `no snapshot yet (${rel(SNAP_FILE)})${update ? '; writing one' : '; run with --update to create it'}`);
else if (!update) {
  const diffs = [];
  for (const [k, cur] of Object.entries(now.setups)) {
    const old = snap.setups[k].stats;
    for (const [h, s] of Object.entries(cur.stats)) for (const [p, v] of Object.entries(s)) {
      const w = old[h]?.[p];
      if (w === undefined) diffs.push(`${k} ${h}: not in the snapshot`);
      else if (Math.abs(v - w) > 1e-6 * Math.max(1, Math.abs(w))) diffs.push(`${k} ${h} ${p}: ${w} -> ${v} (${w ? ((v / w - 1) * 100).toFixed(2) + '%' : 'was 0'})`);
    }
  }
  if (diffs.length) {
    const envNote = snap.env?.env && snap.env.env !== envInfo().env ? ` The engine / game data / overrides changed too (snapshot ${snap.env.env}, now ${envInfo().env}: ${Object.keys(envInfo().parts).filter(k => snap.env.parts?.[k] !== envInfo().parts[k]).join(', ')}).` : '';
    say('FAIL', `${diffs.length} stat differences from the snapshot.${envNote} If intended (a tier fix, a new override), rerun with --update and give the reason in the commit; if this copy of the project is out of date, update it first:`);
    for (const d of diffs.slice(0, 15)) console.log(`       ${d}`);
    if (diffs.length > 15) console.log(`       ... ${diffs.length - 15} more`);
  } else say('ok', `${Object.keys(now.setups).length} setups match the snapshot (env ${envInfo().env})`);
} else say('ok', `${Object.keys(now.setups).length} setups recorded`);

// ---------- full only ----------
if (!quick) {
  section(`liveness: each artifact / wyrmspell of the global teams taken off (30 s, seed 0, tier ${tier})`);
  const c = catalog();
  const cases = [];
  for (const [i, t] of globalTeams.entries()) {
    const opp = globalTeams[(i + 1) % globalTeams.length];
    const resolved = resolveSide(t.side, tier);
    const wyrm = c.wyrm(resolved.wyrm?.id ?? t.side.wyrm?.id);
    const arts = resolved.wyrm?.artifacts || [];
    const spells = t.side.wyrm?.spells || wyrm?.spells || [];
    const mk = (name, side) => ({ name: `${t.id}|${name}`, team: t.id, scenario: { tier, left: side, right: opp.side } });
    const base = { ...t.side, wyrm: { ...(t.side.wyrm || { id: wyrm?.id }), artifacts: arts } };
    cases.push(mk('base', base));
    arts.forEach((a, j) => cases.push(mk(`artifact ${c.artifact(a)?.name ?? a}`, { ...base, wyrm: { ...base.wyrm, artifacts: arts.filter((_, k) => k !== j) } })));
    spells.forEach((s, j) => { if (s === 0 || s === null) return; const sp = spells.slice(); sp[j] = 0; cases.push(mk(`wyrmspell ${c.spell(s)?.name ?? s}`, { ...base, wyrm: { ...base.wyrm, spells: sp } })); });
  }
  const rows = await runAll(cases, { seeds: 1, seconds: 30, workers, quiet: true });
  const byName = new Map(rows.map(r => [r.name, r]));
  const stats = new Map();
  for (const cs of cases) stats.set(cs.name, JSON.stringify(await startStats(cs.scenario)));
  const inertNow = {};
  for (const cs of cases) {
    if (cs.name.endsWith('|base')) continue;
    const b = `${cs.team}|base`;
    const same = JSON.stringify(strip(byName.get(cs.name))) === JSON.stringify(strip(byName.get(b))) && stats.get(cs.name) === stats.get(b);
    if (!same) continue;
    const item = cs.name.split('|')[1];
    (inertNow[cs.team] ??= []).push(item);
    const known = (snap?.inert?.[cs.team] || []).includes(item);
    say(known || update ? 'info' : 'FAIL', `${cs.team}: ${item} changes nothing${known ? ' (known)' : update ? ' (recorded as known)' : ' - equipped but inert; if expected, rerun with --update'}`);
  }
  now.inert = inertNow;
  say('ok', `${cases.length - globalTeams.length} items checked in ${globalTeams.length} teams`);

  section('practice dummy: no unit of the attacking team may fall (offense drill, 30 s, 2 seeds)');
  const { drillCases } = await import('./drill.mjs');
  const dcases = globalTeams.flatMap(t => drillCases({ tier, mode: 'offense', seconds: 30, team: t.file }).map(x => ({ ...x, name: t.id })));
  const drows = await runAll(dcases, { seeds: 2, seconds: 30, workers, quiet: true });
  for (const r of drows) {
    const fell = r.units.filter(u => u.side === 'L' && u.slot !== 9 && u.fellAt !== null && u.fellAt !== undefined);
    if (fell.length) say('FAIL', `${r.name} seed ${r.seed}: ${fell.map(u => `${heroSlug(u.hero)} at ${(u.fellAt / 1000).toFixed(1)} s`).join(', ')} fell against the dummy`);
  }
  if (!drows.some(r => r.units.some(u => u.side === 'L' && u.slot !== 9 && u.fellAt != null))) say('ok', `${globalTeams.length} teams, no unit fell`);
}

if (update) {
  fs.writeFileSync(SNAP_FILE, JSON.stringify(now, null, 1) + '\n');
  console.log(`\nwrote ${rel(SNAP_FILE)}`);
}
finish();

function finish() {
  console.log(`\n${fails ? 'FAILED' : 'passed'}: ${fails} failure(s), ${warns} warning(s)`);
  process.exit(fails ? 1 : 0);
}
