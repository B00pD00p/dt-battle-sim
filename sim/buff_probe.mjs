#!/usr/bin/env node
// Which debuffs team B puts on team A, which land and which immunities block, and whether a landed one hit a unit
// holding Ophelia's Sanctuary (buff 26032301, tracked from its add time for its listed duration).
//   node sim/buff_probe.mjs <teamA.json> <teamB.json> [--tier 30m] [--seeds 6]
import fs from 'node:fs';
import { startEngine } from './engine_host.mjs';
import { buildMatch, installHook } from './scenario.mjs';
import { catalog } from './catalog.mjs';
const args = process.argv.slice(2);
const opt = (k, d) => { const i = args.indexOf(k); return i >= 0 ? args.splice(i, 2)[1] : d; };
const tier = opt('--tier', '30m'), seeds = Number(opt('--seeds', 6));
const [fa, fb] = args;
const A = JSON.parse(fs.readFileSync(fa)).side, B = JSON.parse(fs.readFileSync(fb)).side;
const eng = await startEngine(); installHook();
const heroName = Object.fromEntries(catalog().DF.heroes.map(h => [h.id, h.slug]));
const SANCT = 26032301, SANCT_MS = 6000;
let ev = [];
globalThis.__dtBuffAdd = (w, e, b, t) => ev.push({ k: 'add', t: w.Time.Now, tar: e.UID, src: t.createRoleUid, buff: b.id, tag: b.buff_tag, cat: b.gain_debuff });
globalThis.__dtImmune = (w, e, b, t) => ev.push({ k: 'blocked', t: w.Time.Now, tar: e.UID, src: t.createRoleUid, buff: b.id, tag: b.buff_tag, cat: b.gain_debuff });
const stat = new Map(); let n = 0;
for (let s = 0; s < seeds; s++) {
  const aLeft = s % 2 === 0;
  ev = [];
  const [r] = await eng.run(buildMatch({ tier, left: aLeft ? A : B, right: aLeft ? B : A }), [s]);
  const res = r.result; n++;
  const unit = Object.fromEntries(res.units.map(u => [u.uid, u]));
  const onA = uid => unit[uid] && unit[uid].self === aLeft;
  const fromB = uid => unit[uid] && unit[uid].self !== aLeft;
  const sanct = new Map(); // uid -> until (ms)
  for (const e of ev.sort((x, y) => x.t - y.t)) {
    if (e.k === 'add' && e.buff === SANCT) { sanct.set(e.tar, Math.max(sanct.get(e.tar) || 0, e.t + SANCT_MS)); continue; }
    if (!onA(e.tar) || !fromB(e.src) || !(e.cat === 3 || e.cat === 6)) continue;
    const inS = (sanct.get(e.tar) || 0) >= e.t;
    const key = `${e.buff} (tag ${e.tag}, from ${heroName[unit[e.src].hero] || unit[e.src].hero})`;
    if (!stat.has(key)) stat.set(key, { landedOut: 0, landedInSanct: 0, blocked: 0 });
    const m = stat.get(key);
    if (e.k === 'blocked') m.blocked++; else if (inS) m.landedInSanct++; else m.landedOut++;
  }
  process.stderr.write(`\rbattle ${s + 1}/${seeds}`);
}
process.stderr.write('\n');
console.log(`debuffs from B (${fb}) on A (${fa}), per battle (${n} battles): landed outside Sanctuary / landed on a unit holding Sanctuary / blocked`);
for (const [k, m] of [...stat].sort((a, b) => (b[1].landedOut + b[1].landedInSanct + b[1].blocked) - (a[1].landedOut + a[1].landedInSanct + a[1].blocked)))
  console.log(`  ${k.padEnd(44)} ${(m.landedOut / n).toFixed(1).padStart(5)} ${(m.landedInSanct / n).toFixed(1).padStart(5)} ${(m.blocked / n).toFixed(1).padStart(5)}`);
