#!/usr/bin/env node
// Batch runner. Runs scenarios (and variants of them) over many seeds in parallel worker threads.
//   node sim/run.mjs scenarios/example.json [--seeds 20] [--workers 2] [--seconds 120] [--out results/x.jsonl]
// A scenario file holds one scenario, or { "base": {...}, "variants": [{ "name": ..., "set": { "left.heroes.0.subclass": "Lord" } }] }.
import { fileURLToPath } from 'node:url';
import { Worker, isMainThread, parentPort, workerData } from 'node:worker_threads';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';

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
      const [r] = await eng.run(match, [job.seed], { maxFrames: job.maxFrames, record: !!job.drill });
      parentPort.postMessage({ id: job.id, ok: true, summary: job.drill ? drillSummary(r.result, job.drill) : summarize(r.result) });
    } catch (e) {
      parentPort.postMessage({ id: job.id, ok: false, error: String(e && e.stack || e) });
    }
  });
  parentPort.postMessage({ ready: true });
}

export async function runAll(cases, { seeds = 10, workers = defaultWorkers(), seconds = 120, onResult = () => {}, skip = new Set(), deadline = Infinity } = {}) {
  // skip: Set of `${name}|${seed}` already done (resume). deadline: ms timestamp after which no new battles start.
  const jobs = [];
  for (let s = 0; s < seeds; s++) for (const c of cases) if (!skip.has(`${c.name}|${s}`)) jobs.push({ id: jobs.length, name: c.name, scenario: c.scenario, seed: s, maxFrames: Math.round(seconds * 1000 / 40), drill: c.drill });
  if (!jobs.length) return [];
  const results = new Array(jobs.length);
  let next = 0, done = 0;
  await new Promise((resolve, reject) => {
    const pool = [];
    const n = Math.max(1, Math.min(workers, jobs.length));
    for (let i = 0; i < n; i++) {
      const w = new Worker(new URL(import.meta.url), { workerData: {} });
      pool.push(w);
      const finish = () => { if (pool.every(p => p.__idle)) { pool.forEach(p => p.terminate()); resolve(); } };
      const feed = () => {
        if (next >= jobs.length || Date.now() > deadline) { w.__idle = true; finish(); return; }
        const j = jobs[next++];
        w.postMessage({ id: j.id, scenario: j.scenario, seed: j.seed, maxFrames: j.maxFrames, drill: j.drill });
      };
      w.on('message', m => {
        if (m.ready) return feed();
        const j = jobs[m.id];
        if (!m.ok) { reject(new Error(`${j.name} seed ${j.seed}: ${m.error}`)); pool.forEach(p => p.terminate()); return; }
        results[m.id] = { name: j.name, seed: j.seed, ...m.summary };
        onResult(results[m.id], ++done, jobs.length);
        feed();
      });
      w.on('error', reject);
    }
  });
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
