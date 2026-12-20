#!/usr/bin/env node
// When Zeus's Overdrive starts, when its blasts land, and when Talos's Overdrive-cooldown throws go out (see mechanics-notes "Zeus's Overdrive timing").
//   DT_TIMING_HOOKS=1 DT_HIT_HOOK=1 node sim/zeus_od_timing_probe.mjs <zeusTeam.json>... --vs <opp.json>,... [--seeds 2] [--tier 30m]
import fs from 'node:fs';
import { startEngine } from './engine_host.mjs';
import { buildMatch, installHook } from './scenario.mjs';
const args = process.argv.slice(2);
const opt = (k, d) => { const i = args.indexOf(k); return i >= 0 ? args.splice(i, 2)[1] : d; };
const tier = opt('--tier', '30m'), seeds = Number(opt('--seeds', 2)), vs = opt('--vs', '').split(',').filter(Boolean);
const teams = args;
const ZEUS_OD = 67032001, ZEUS_HIT = 67032605, TALOS_OPENER = 66044002, TALOS_SKILL = 66044001, TALOS_THROW = new Set([66044201, 66044202]);
const eng = await startEngine(); installHook();
let ev = [];
globalThis.__dtCast = (w, uid, id) => { if (id === ZEUS_OD || id === TALOS_OPENER || id === TALOS_SKILL) ev.push({ k: 'cast', t: w.Time.Now, uid, id }); };
globalThis.__dtHit = (w, req, tar, act) => { if (act === ZEUS_HIT) ev.push({ k: 'hit', t: w.Time.Now, tar }); };
globalThis.__dtAFactor = (w, f) => { if (TALOS_THROW.has(f._id)) ev.push({ k: 'throw', t: w.Time.Now }); };
for (const ft of teams) {
  const T = JSON.parse(fs.readFileSync(ft)).side;
  const rows = [];
  for (const fo of vs) {
    const O = JSON.parse(fs.readFileSync(fo)).side;
    for (let s = 0; s < seeds; s++) {
      const left = s % 2 === 0; ev = [];
      const [r] = await eng.run(buildMatch({ tier, left: left ? T : O, right: left ? O : T }), [s], { maxFrames: 750 });
      const casts = ev.filter(e => e.k === 'cast' && e.id === ZEUS_OD).map(e => e.t);
      const hits = ev.filter(e => e.k === 'hit').map(e => e.t);
      const firstHitAfter = c => { const h = hits.filter(x => x >= c); return h.length ? [h[0], h[h.length ? h.findIndex(x => x > h[0]) : 0]] : []; };
      const od = casts.map(c => { const after = [...new Set(hits.filter(x => x >= c && x < c + 4000))]; return { cast: c, blasts: after }; });
      const talos = ev.filter(e => e.k === 'cast' && e.id !== ZEUS_OD).map(e => `${e.id === TALOS_OPENER ? 'opener' : 'skill'}@${e.t}`);
      const throws = ev.filter(e => e.k === 'throw').map(e => e.t);
      rows.push({ vs: fo.split('/').pop(), seed: s, od, talos, throws });
      process.stderr.write('.');
    }
  }
  console.log(`\n== ${ft}`);
  for (const r of rows) console.log(`${r.vs.padEnd(18)} s${r.seed}  Zeus OD: ${r.od.map(o => `cast ${o.cast} -> blasts ${o.blasts.join('/')}`).join('; ')}  | Talos ${r.talos.join(' ')} throws ${r.throws.join(' ')}`);
}
