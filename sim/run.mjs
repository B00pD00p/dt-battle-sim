#!/usr/bin/env node
// Batch runner. Runs scenarios (and variants of them) over many seeds in parallel worker threads.
//   node sim/run.mjs scenarios/example.json [--seeds 20] [--workers 2] [--seconds 120] [--out results/x.jsonl]
// A scenario file holds one scenario, or { "base": {...}, "variants": [{ "name": ..., "set": { "left.heroes.0.subclass": "Lord" } }] }.
import { fileURLToPath } from 'node:url';
import { Worker, isMainThread, parentPort, workerData } from 'node:worker_threads';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { envInfo, shortHash, latestRows } from './provenance.mjs';

const HERE = path.dirname(fileURLToPath(import.meta.url));

// One battle engine per worker uses about 0.4 GB, so don't start more workers than free memory allows.
// Leaves two cores free, and runs at low priority (below), so the PC stays usable while a batch runs.
// DT_WORKERS=N sets the default for every tool (overnight.cmd uses it for its background mode); --workers N still wins.
export function defaultWorkers() {
  const env = Math.floor(Number(process.env.DT_WORKERS));
  if (env >= 1) return env;
  return Math.max(1, Math.min(os.cpus().length - 2, Math.floor(os.freemem() / 0.5e9)));
}
function lowPriority() {
  if (process.env.DT_NORMAL_PRIORITY) return;
  try { os.setPriority(0, os.constants.priority.PRIORITY_LOW); } catch { /* not allowed here: ignore */ }
}
lowPriority();

// Guild Conquest boss: damage per team (the account's players in order: main team, then the teams of four), boss HP
// lost, and who fell when. Units of the boss's player are the boss; every other player is one of ours.
export function summarizeConquest(result) {
  const boss = result.units.find(u => u.dict >= 9299000 && u.dict < 9300000) ?? result.units.find(u => !u.self);
  const owners = [];
  for (const u of result.units) if (u.owner !== boss.owner && !owners.includes(u.owner)) owners.push(u.owner);
  const teams = owners.map(() => ({ dmg: 0, dead: 0, n: 0 }));
  const units = [];
  for (const u of result.units) {
    if (u.owner === boss.owner) continue;
    const t = result.totals[u.uid], k = owners.indexOf(u.owner);
    teams[k].dmg += t.damage;
    if (u.formate !== 9) { teams[k].n++; if (t.fellAt !== null) teams[k].dead++; }
    units.push({ team: k, hero: u.hero, formate: u.formate, dmg: Math.round(t.damage), heal: Math.round(t.heal), fellAt: t.fellAt, hpEnd: t.hpEnd, hpMax: u.hpMax });
  }
  const bt = result.totals[boss.uid];
  return { ms: result.ms, timeUp: result.timeUp, boss: boss.hero, bossDmg: Math.round(boss.hpMax - bt.hpEnd), bossHpMax: boss.hpMax,
    teams: teams.map(t => ({ ...t, dmg: Math.round(t.dmg) })), units };
}

export function summarize(result) {
  const sides = { left: { hp: 0, hpMax: 0, dmg: 0, dead: 0, n: 0 }, right: { hp: 0, hpMax: 0, dmg: 0, dead: 0, n: 0 } };
  const units = [];
  for (const u of result.units) {
    const t = result.totals[u.uid];
    const side = u.self ? 'left' : 'right';
    const isWyrm = u.formate === 9;
    units.push({ side, hero: u.hero, formate: u.formate, dmg: Math.round(t.damage), taken: Math.round(t.behit), heal: Math.round(t.heal), kills: t.kills, fellAt: t.fellAt, hpEnd: t.hpEnd, hpMax: u.hpMax });
    const s = sides[side];
    s.dmg += t.damage;
    if (isWyrm) continue;
    s.n++; s.hp += t.hpEnd; s.hpMax += u.hpMax; if (t.fellAt !== null) s.dead++;
  }
  const frac = s => s.hpMax ? s.hp / s.hpMax : 0;
  if (!result.units.some(u => u.self && u.formate !== 9) || !result.units.some(u => !u.self && u.formate !== 9)) throw new Error('a side has no heroes in the battle');
  return {
    win: result.win, ms: result.ms, timeUp: result.timeUp,
    leftHp: +frac(sides.left).toFixed(4), rightHp: +frac(sides.right).toFixed(4),
    margin: +(frac(sides.left) - frac(sides.right)).toFixed(4),
    leftDead: sides.left.dead, rightDead: sides.right.dead,
    leftDmg: Math.round(sides.left.dmg), rightDmg: Math.round(sides.right.dmg),
    units,
  };
}

// Compact per-unit output for drills (sim/drill.mjs): damage dealt by time window, healing, Overdrive cast times, fall time.
export function drillSummary(result, { windows = [10, 20, 30, 60] } = {}) {
  const tl = result.timeline, ms = windows.map(w => w * 1000);
  const units = {};
  for (const u of result.units) units[u.uid] = { side: u.self ? 'L' : 'R', hero: u.hero, slot: u.formate, dmg: ms.map(() => 0), heal: 0, ods: [], fellAt: result.totals[u.uid].fellAt, hpMax: Math.round(u.hpMax) };
  for (const e of tl.events) {
    if (e.k !== 'hit' || !(e.src in units)) continue;
    const u = units[e.src];
    if (e.v < 0 && e.src !== e.tar) ms.forEach((m, i) => { if (e.t <= m) u.dmg[i] -= e.v; });
    else if (e.v > 0 && e.dmgType === 4) u.heal += e.v;
  }
  for (const o of tl.ults) if (o.uid in units) units[o.uid].ods.push(o.t);
  return { ms: result.ms, windows, units: Object.values(units).map(u => ({ ...u, dmg: u.dmg.map(Math.round), heal: Math.round(u.heal) })) };
}

function setPath(obj, dotted, value) {
  const keys = dotted.split('.');
  let o = obj;
  for (let i = 0; i < keys.length - 1; i++) {
    const k = /^\d+$/.test(keys[i]) ? Number(keys[i]) : keys[i];
    if (o[k] === undefined) o[k] = /^\d+$/.test(keys[i + 1]) ? [] : {};
    o = o[k];
  }
  const last = /^\d+$/.test(keys.at(-1)) ? Number(keys.at(-1)) : keys.at(-1);
  if (value === '__delete__') delete o[last]; else o[last] = value;
}

export function expand(file) {
  const doc = JSON.parse(fs.readFileSync(file, 'utf8'));
  if (!doc.base) return [{ name: doc.name || path.basename(file, '.json'), scenario: doc }];
  const out = [{ name: doc.base.name || 'baseline', scenario: doc.base }];
  for (const v of doc.variants || []) {
    const sc = structuredClone(doc.base);
    for (const [k, val] of Object.entries(v.set || {})) setPath(sc, k, val);
    out.push({ name: v.name, scenario: sc });
  }
  return out;
}

if (!isMainThread) {
  const { startEngine } = await import('./engine_host.mjs');
  const { buildMatch, installHook } = await import('./scenario.mjs');
  const eng = await startEngine();
  installHook();
  parentPort.on('message', async job => {
    try {
      const match = buildMatch(job.scenario);
      // Wyrmbone Ruins with "power": "theirs": the team's CP set to the enemy's (the site's default), read from a
      // build-only run (enemy units carry their team's CP as `power`)
      if (match.copy !== undefined && match.left.power === 'theirs') {
        const [p] = await eng.run({ ...match, left: { ...match.left, power: 1e7 } }, [0], { maxFrames: 1 });
        match.left.power = p.result.units.find(u => !u.self).power;
      }
      // probe: build the battle without running it, to learn its input hash (sim/provenance.mjs)
      if (job.probe) { await eng.run(match, [0], { maxFrames: 0 }); parentPort.postMessage({ id: job.id, ok: true, input: globalThis.__dtLastInput }); return; }
      const [r] = await eng.run(match, [job.seed], { maxFrames: job.maxFrames, record: !!job.drill });
      const input = globalThis.__dtLastInput;
      const summary = job.drill ? drillSummary(r.result, job.drill) : match.mode === 'conquest' ? summarizeConquest(r.result) : summarize(r.result);
      // Godking Clash (1v1 PvP): its own provenance label (sim/provenance.mjs), the stage and both CPs
      if (match.mode === 'godking') { summary.mode = 'godking'; summary.godking = { copy: match.copy, power: match.left.power, enemyPower: match.right.power, season: match.addition?.msg?.SeasonId ?? null }; }
      // Guild Conquest PvP stage (copy 27): its own provenance label too; energy / HP left per side when set
      else if (match.mode === 'conquest-pvp') { summary.mode = 'conquest-pvp'; summary.conquest = { copy: match.copy, teamData: match.teamData ?? null }; }
      // Guild Conquest boss: damage to the boss is the score (per team in summary.teams)
      else if (match.mode === 'conquest') { summary.mode = 'conquest'; summary.conquest = { copy: match.copy, round: match.addition?.msg?.ConquerCopyId ?? null }; }
      // PvE: the stage and both CPs, so reports can show the CP gap
      else if (match.copy !== undefined) summary.pve = { copy: match.copy, power: match.left.power, enemyPower: r.result.units.find(u => !u.self)?.power ?? null };
      parentPort.postMessage({ id: job.id, ok: true, input, summary });
    } catch (e) {
      parentPort.postMessage({ id: job.id, ok: false, error: String(e && e.stack || e) });
    }
  });
  parentPort.postMessage({ ready: true });
}

// Starts `n` engine workers and feeds them jobs ({ ...message }); calls onDone(job, reply) per job.
function pool(jobs, n, { deadline = Infinity, onDone }) {
  if (!jobs.length) return Promise.resolve();
  let next = 0;
  return new Promise((resolve, reject) => {
    const ws = [];
    for (let i = 0; i < Math.max(1, Math.min(n, jobs.length)); i++) {
      const w = new Worker(new URL(import.meta.url), { workerData: {} });
      ws.push(w);
      const finish = () => { if (ws.every(p => p.__idle)) { ws.forEach(p => p.terminate()); resolve(); } };
      const feed = () => {
        if (next >= jobs.length || Date.now() > deadline) { w.__idle = true; finish(); return; }
        w.postMessage(jobs[next++]);
      };
      w.on('message', m => {
        if (m.ready) return feed();
        const j = jobs[m.id];
        if (!m.ok) { reject(new Error(`${j.name} seed ${j.seed ?? '-'}: ${m.error}`)); ws.forEach(p => p.terminate()); return; }
        onDone(j, m);
        feed();
      });
      w.on('error', reject);
    }
  });
}

// Input hash of each case (one build per case, no battle). Returns Map name -> hash of (player data, battle length).
export async function probeInputs(cases, { workers = defaultWorkers(), seconds = 120 } = {}) {
  const out = new Map();
  const maxFrames = Math.round(seconds * 1000 / 40);
  await pool(cases.map((c, id) => ({ id, name: c.name, scenario: c.scenario, probe: true })), workers,
    { onDone: (j, m) => out.set(j.name, shortHash(m.input + '|' + maxFrames)) });
  return out;
}

export async function runAll(cases, { seeds = 10, firstSeed = 0, workers = defaultWorkers(), seconds = 120, onResult = () => {}, skip = new Set(), done = null, deadline = Infinity, quiet = false } = {}) {
  // Resume: pass `done` (rows already in the results file). A row is reused only if its provenance (sim/provenance.mjs)
  // matches this run's engine / data / overrides and the case's input hash; else the battle runs again. Rows without
  // a label are reused with a warning. `skip` (a Set of `${name}|${seed}`) is the older form: reused unchecked.
  // deadline: ms timestamp after which no new battles start. firstSeed: run seeds firstSeed..seeds-1 only (fresh seeds for
  // a lead whose screen used the lower ones).
  const maxFrames = Math.round(seconds * 1000 / 40);
  // PvE cases (Wyrmbone Ruins) are labelled with the stage data too (sim/provenance.mjs isPveData)
  const isPve = c => ['ruins', 'conquest'].includes(c.scenario?.mode);
  const modeOf = c => ['godking', 'conquest', 'conquest-pvp'].includes(c.scenario?.mode) ? c.scenario.mode : null;
  const envOf = c => envInfo({ pve: isPve(c), mode: modeOf(c) }).env;
  const caseOf = new Map(cases.map(c => [c.name, c]));
  skip = new Set(skip);
  if (done && done.length) {
    const inputs = await probeInputs(cases, { workers, seconds });
    const want = new Set(cases.map(c => c.name));
    let legacy = 0, stale = 0;
    for (const r of latestRows(done)) {
      if (!want.has(r.name)) continue;
      if (!r.prov) { legacy++; skip.add(`${r.name}|${r.seed}`); continue; }
      if (r.prov.env === envOf(caseOf.get(r.name)) && r.prov.input === inputs.get(r.name)) skip.add(`${r.name}|${r.seed}`);
      else if (r.seed < seeds && r.seed >= firstSeed) stale++;
    }
    if (!quiet && legacy) process.stderr.write(`WARNING: reusing ${legacy} finished battles that have no provenance label (made before 2026-12-08); their inputs can't be checked. Delete the results file to rerun them.\n`);
    if (!quiet && stale) process.stderr.write(`NOTE: ${stale} finished battles ran with other inputs (team files, tiers, code, engine, data or overrides changed); running them again.\n`);
  }
  const jobs = [];
  for (let s = firstSeed; s < seeds; s++) for (const c of cases) if (!skip.has(`${c.name}|${s}`)) jobs.push({ id: jobs.length, name: c.name, scenario: c.scenario, seed: s, maxFrames, drill: c.drill });
  if (!jobs.length) return [];
  const results = new Array(jobs.length);
  let count = 0;
  const at = new Date().toISOString().slice(0, 10);
  await pool(jobs, workers, { deadline, onDone: (j, m) => {
    const c = caseOf.get(j.name);
    results[j.id] = { name: j.name, seed: j.seed, ...m.summary, prov: { env: envOf(c), input: shortHash(m.input + '|' + maxFrames), at } };
    onResult(results[j.id], ++count, jobs.length);
  } });
  return results.filter(Boolean);
}

export function aggregate(results) {
  const by = new Map();
  for (const r of results) { if (!by.has(r.name)) by.set(r.name, []); by.get(r.name).push(r); }
  const mean = a => a.reduce((x, y) => x + y, 0) / a.length;
  const sd = a => { const m = mean(a); return Math.sqrt(mean(a.map(x => (x - m) ** 2))); };
  const out = [];
  for (const [name, rs] of by) {
    out.push({
      name, n: rs.length,
      winRate: +mean(rs.map(r => r.win ? 1 : 0)).toFixed(3),
      margin: +mean(rs.map(r => r.margin)).toFixed(4), marginSd: +sd(rs.map(r => r.margin)).toFixed(4),
      leftHp: +mean(rs.map(r => r.leftHp)).toFixed(4), rightHp: +mean(rs.map(r => r.rightHp)).toFixed(4),
      leftDead: +mean(rs.map(r => r.leftDead)).toFixed(2), rightDead: +mean(rs.map(r => r.rightDead)).toFixed(2),
      seconds: +(mean(rs.map(r => r.ms)) / 1000).toFixed(1),
      leftDmgM: +(mean(rs.map(r => r.leftDmg)) / 1e6).toFixed(1), rightDmgM: +(mean(rs.map(r => r.rightDmg)) / 1e6).toFixed(1),
    });
  }
  return out;
}

const isCli = isMainThread && process.argv[1] && path.resolve(process.argv[1]) === path.resolve(fileURLToPath(import.meta.url));
if (isCli) {
  const args = process.argv.slice(2);
  const opt = (k, d) => { const i = args.indexOf(k); return i >= 0 ? args.splice(i, 2)[1] : d; };
  const seeds = Number(opt('--seeds', 10)), workers = Number(opt('--workers', defaultWorkers()));
  const seconds = Number(opt('--seconds', 120)), out = opt('--out', null);
  const cases = args.flatMap(expand);
  const t0 = Date.now();
  const results = await runAll(cases, { seeds, workers, seconds, onResult: (r, d, n) => process.stderr.write(`\r${d}/${n} battles, ${((Date.now() - t0) / 1000).toFixed(0)} s`) });
  process.stderr.write('\n');
  if (out) { fs.mkdirSync(path.dirname(out), { recursive: true }); fs.writeFileSync(out, results.map(r => JSON.stringify(r)).join('\n') + '\n'); }
  console.table(aggregate(results));
}
