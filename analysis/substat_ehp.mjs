// Effective-HP gain per top-quality gear line (HP%, PDef%, MDef%, Crit Resist, Block), from every enemy hit in
// the 30m league of teams/ (real engine hits; crit / block / defense recomputed with each line added, using the
// attacker's and target's start-of-battle stats). Run from the repo root after substat_factors.mjs:
//   node analysis/substat_ehp.mjs [seeds]   -> results/substat-ehp-30m.json; report: python3 analysis/substat_report.py
process.env.DT_EXPOSE_BATTLE = '1';
// Per-line effective-HP gain by substat, from every enemy hit recorded in the 30m league (real engine hits,
// start-of-battle stats of attacker and target). Output: ehp.json
import { Worker, isMainThread, parentPort } from 'node:worker_threads';
import fs from 'node:fs';
const TEAMS = 'teams/';
const PROPS = { hp:2, def:62, mdef:63, crit:66, cres:67, blk:70, brk:71, cresA:602, blkA:621, cdmg:603, cdmgB:607, defct:623, pen:64, ig:430, igL:431, mig:530, migL:531, rate:28, hpPct:302, defPct:402, mdefPct:502 };
if (!isMainThread) {
  
  const { startEngine } = await import('../sim/engine_host.mjs');
  const { buildMatch, installHook } = await import('../sim/scenario.mjs');
  const eng = await startEngine(); installHook();
  const ids = JSON.parse(fs.readFileSync(new URL('../local/heroes.json', import.meta.url)));
  const F = JSON.parse(fs.readFileSync('results/substat-factors-30m.json'));
  parentPort.on('message', async job => {
    const m = buildMatch(job.sc);
    const [r0] = await eng.run(m, [job.seed], { maxFrames: 2 });
    const a = globalThis.__dtBattle, Da = globalThis.__dtNum, st = {};
    for (const u of r0.result.units) { const cp = a.GetE(u.uid).GetCompProp(); st[u.uid] = Object.fromEntries(Object.entries(PROPS).map(([k, id]) => [k, Da(cp.GetProp__World_EnumProp(a, id))])); }
    const [r] = await eng.run(m, [job.seed], { maxFrames: 3000, record: true });
    const res = r.result, U = new Map(res.units.map(u => [u.uid, u]));
    const keyOf = u => `${u.self ? job.L : job.R}|${ids[u.hero] || u.hero}`;
    const agg = {};
    const G = k => agg[k] ??= { tot: 0, hits: 0, phys: 0, mag: 0, tru: 0, dDef: 0, dMdef: 0, dCres: 0, dBlk: 0, crits: 0, expCrits: 0, blks: 0, expBlks: 0, battles: 0, fell: 0, taken: 0, hpMax: 0 };
    for (const u of res.units) { if (u.formate === 9) continue; const g = G(keyOf(u)); g.battles++; g.hpMax += u.hpMax; if (res.totals[u.uid].fellAt !== null) g.fell++; }
    const Eclamp = x => Math.min(1, Math.max(0, x));
    for (const e of res.timeline.events) {
      if (e.k !== 'hit' || e.v >= 0) continue;
      const t = U.get(e.tar), s = U.get(e.src); if (!t || t.formate === 9 || !s || s.self === t.self) continue;
      const T = st[e.tar], S = st[e.src]; if (!T || !S) continue;
      const g = G(keyOf(t)), f = F[keyOf(t)], v = -e.v; g.tot += v; g.hits++;
      const ty = e.dmgType;
      const isP = ty === 1 || ty === 7, isM = ty === 2 || ty === 8;
      if (isP) g.phys += v; else if (isM) g.mag += v; else { g.tru += v; continue; }
      if (!e.hit) continue;
      // crit / block expectation
      const m = 1.5 + (S.cdmg + S.cdmgB) / 100, u = T.defct / 100;
      const p = Eclamp((S.crit - T.cres) / 1500), q = Eclamp((T.blk - S.brk) / 1500);
      const mult = (c, b) => c ? (b ? (Math.max(m - 1, 0) * 0.4 + 0.7) / (1 + u) : m) : (b ? 0.7 / (1 + u) : 1);
      const base = v / mult(e.crit, e.blc);
      const EV = (p, q) => (1 - p) * ((1 - q) * mult(0, 0) + q * mult(0, 1)) + p * ((1 - q) * mult(1, 0) + q * mult(1, 1));
      const forcedC = e.crit && p === 0, forcedB = e.blc && q === 0;
      if (e.crit) g.crits++; if (e.blc) g.blks++;
      g.expCrits += forcedC ? 1 : p; g.expBlks += forcedB ? 1 : q;
      const dR = Math.max(0, Math.min(60, 1500 - T.cresA)), dB = Math.max(0, Math.min(60, 1500 - T.blkA));
      const pp = forcedC ? 1 : p, qq = forcedB ? 1 : q;
      if (!forcedC) g.dCres += base * (EV(pp, qq) - EV(Eclamp((S.crit - T.cres - dR) / 1500), qq));
      if (!forcedB) g.dBlk += base * (EV(pp, qq) - EV(pp, Eclamp((T.blk + dB - S.brk) / 1500)));
      // defense: factor K/E, E = max((A-K)(1-ig)+K-pen, K)
      const K = 125 * T.rate;
      const Ef = (A, ig, igL) => { const i = Math.min(ig, igL) / 100; const e1 = A >= K ? (A - K) * (1 - i) + K : A; return Math.max(e1 - S.pen, K); };
      if (isP) { const e0 = Ef(T.def, S.ig, S.igL), e1 = Ef(T.def * (1 + f.defGain), S.ig, S.igL); g.dDef += v * (1 - e0 / e1); }
      if (isM) { const e0 = Ef(T.mdef, S.mig, S.migL), e1 = Ef(T.mdef * (1 + f.mdefGain), S.mig, S.migL); g.dMdef += v * (1 - e0 / e1); }
    }
    parentPort.postMessage({ id: job.id, agg });
  });
  parentPort.postMessage({ ready: true });
} else {
  const teams = fs.readdirSync(TEAMS).filter(f => f.endsWith('.json')).map(f => [f.replace('.json', ''), JSON.parse(fs.readFileSync(TEAMS + f)).side]);
  const seeds = Number(process.argv[2] || 1), W = 2;
  const jobs = [];
  for (let s = 0; s < seeds; s++) for (const [L, l] of teams) for (const [R, r] of teams) if (L !== R) jobs.push({ id: jobs.length, L, R, seed: s, sc: { tier: '30m', left: l, right: r } });
  const total = {}; let next = 0, done = 0;
  await new Promise(res => { let idle = 0; for (let w = 0; w < W; w++) { const wk = new Worker(new URL(import.meta.url)); const feed = () => { if (next >= jobs.length) { wk.terminate(); if (++idle === W) res(); return; } wk.postMessage(jobs[next++]); };
    wk.on('error', e => { console.error(e); process.exit(1); });
    wk.on('message', msg => { if (msg.ready) return feed(); for (const [k, g] of Object.entries(msg.agg)) { const t = total[k] ??= {}; for (const [f, v] of Object.entries(g)) t[f] = (t[f] || 0) + v; } process.stderr.write(`\r${++done}/${jobs.length}`); feed(); }); } });
  fs.writeFileSync('results/substat-ehp-30m.json', JSON.stringify(total, null, 1));
}
