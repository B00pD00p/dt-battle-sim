#!/usr/bin/env node
// Round v24 probe: what Tohka's barrier does for her team in battles.
//   DT_HIT_HOOK=1 node experiments/v24/probe.mjs <team.json> <opponent.json> [--tier 30m] [--seeds 4]
// Per battle (team attacks on even seeds, defends on odd): ally saves (buff 46145202, 1.5 s undying, by unit),
// Tohka's own cheat death (buff 46141207, talent L7), units entering her barrier (buff 46145501), and hits /
// damage the team takes. Run under DT_OVERRIDES with experiments/v24/overrides/*.json to check an ablation.
import fs from 'node:fs';
import { startEngine } from '../../sim/engine_host.mjs';
import { buildMatch, installHook } from '../../sim/scenario.mjs';
import { catalog } from '../../sim/catalog.mjs';
const args = process.argv.slice(2);
const opt = (k, d) => { const i = args.indexOf(k); return i >= 0 ? args.splice(i, 2)[1] : d; };
const tier = opt('--tier', '30m'), seeds = Number(opt('--seeds', 4));
const [fa, fb] = args;
const A = JSON.parse(fs.readFileSync(fa)).side, B = JSON.parse(fs.readFileSync(fb)).side;
if (!process.env.DT_HIT_HOOK) throw new Error('set DT_HIT_HOOK=1');
const eng = await startEngine(); installHook();
const slug = Object.fromEntries(catalog().DF.heroes.map(h => [h.id, h.slug]));
const SAVE = 46145202, L7 = 46141207, FIELD = 46145501;
let ev = [], hits = [];
globalThis.__dtBuffAdd = (w, e, b) => { if (b.id === SAVE || b.id === L7 || b.id === FIELD) ev.push({ t: w.Time.Now, tar: e.UID, buff: b.id }); };
globalThis.__dtHit = (w, req, tar, act, v) => hits.push({ tar, v: Number(v) });
const tot = { save: 0, l7: 0, field: 0, hitsTaken: 0, win: 0, margin: 0, saved: {} };
for (let s = 0; s < seeds; s++) {
  const aLeft = s % 2 === 0;
  ev = []; hits = [];
  const [r] = await eng.run(buildMatch({ tier, left: aLeft ? A : B, right: aLeft ? B : A }), [s]);
  const res = r.result;
  const unit = Object.fromEntries(res.units.map(u => [u.uid, u]));
  const mine = uid => unit[uid] && unit[uid].self === aLeft;
  for (const e of ev) {
    if (!mine(e.tar)) continue;
    if (e.buff === SAVE) { tot.save++; const n = slug[unit[e.tar].hero] || unit[e.tar].hero; tot.saved[n] = (tot.saved[n] || 0) + 1; }
    if (e.buff === L7) tot.l7++;
    if (e.buff === FIELD) tot.field++;
  }
  tot.hitsTaken += hits.filter(h => mine(h.tar) && h.v > 0).length;
  tot.margin += (aLeft ? 1 : -1) * res.margin;
  process.stderr.write(`\rbattle ${s + 1}/${seeds}`);
}
process.stderr.write('\n');
const n = seeds;
console.log(`${fa} vs ${fb}, ${n} battles, overrides: ${process.env.DT_OVERRIDES ?? '(default)'}`);
console.log(`  per battle: ally / self saves ${(tot.save / n).toFixed(2)}, Tohka cheat death ${(tot.l7 / n).toFixed(2)}, barrier entries ${(tot.field / n).toFixed(1)}, hits taken ${(tot.hitsTaken / n).toFixed(0)}; own margin ${(tot.margin / n).toFixed(2)}`);
console.log(`  saved: ${JSON.stringify(tot.saved)}`);
