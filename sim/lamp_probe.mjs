#!/usr/bin/env node
// Aladdin's Lamp vs Faust's NP timing (user question 2026-12-10): with Faust in the back row, do the Lamp's buffs
// reach her before the Bottled Homunculus strike (120 ms) and Krul's summon (160 ms, when Krul copies her props)?
// Runs the team with and without the Lamp (it replaces the first artifact) and lists, per seed, the buffs that only
// appear with the Lamp, on which back-row ally and when, plus the NP strike's time and value.
//   DT_HIT_HOOK=1 node sim/lamp_probe.mjs <team.json> <opponent.json> [--faust-pos 7] [--seeds 20] [--tier 30m]
import fs from 'node:fs';
import { startEngine } from './engine_host.mjs';
import { buildMatch, installHook } from './scenario.mjs';
import { catalog } from './catalog.mjs';
const args = process.argv.slice(2);
const opt = (k, d) => { const i = args.indexOf(k); return i >= 0 ? args.splice(i, 2)[1] : d; };
const tier = opt('--tier', '30m'), seeds = Number(opt('--seeds', 20)), fpos = Number(opt('--faust-pos', 7));
const [fa, fb] = args;
const base = JSON.parse(fs.readFileSync(fa)).side, opp = JSON.parse(fs.readFileSync(fb)).side;
const side = structuredClone(base);
const f = side.heroes.find(h => h.hero === 'faust');
const other = side.heroes.find(h => h.pos === fpos);
if (other) other.pos = f.pos;
f.pos = fpos;
const noLamp = structuredClone(side);
const lamp = structuredClone(side);
lamp.wyrm.artifacts = ['aladdins_lamp', ...lamp.wyrm.artifacts.filter(a => a !== 'aladdins_lamp').slice(1)];
noLamp.wyrm.artifacts = noLamp.wyrm.artifacts.filter(a => a !== 'aladdins_lamp');
const STRIKE = 660393201;
const eng = await startEngine(); installHook();
const slug = Object.fromEntries(catalog().DF.heroes.map(h => [h.id, h.slug]));
let ev, hits;
globalThis.__dtBuffAdd = (w, e, b, t) => { if (w.Time.Now <= 2000) ev.push({ t: w.Time.Now, tar: String(e.UID), buff: b.id, src: String(t.createRoleUid) }); };
globalThis.__dtHit = (w, req, tar, act, val, src) => { if (act === STRIKE || (req && req.dictId === STRIKE)) hits.push({ t: w.Time.Now, val: Number(val) }); };
async function run(s, seed) {
  ev = []; hits = [];
  const [r] = await eng.run(buildMatch({ tier, left: s, right: opp }), [seed]);
  const units = r.result.units.filter(u => u.self);
  const name = Object.fromEntries(units.map(u => [String(u.uid), slug[u.hero] || String(u.hero)]));
  const back = new Set(units.filter(u => u.formate >= 6 && u.formate <= 8).map(u => String(u.uid)));
  return { ev: ev.filter(e => back.has(e.tar)).map(e => ({ ...e, who: name[e.tar] })), hits: [...hits] };
}
const ctrl = await run(noLamp, 0);
const ctrlIds = new Set(ctrl.ev.map(e => e.buff));
let onFaust = 0, beforeStrike = 0, beforeKrul = 0;
const ratios = { 201: [], 215: [], 213: [] };
for (let s = 0; s < seeds; s++) {
  const c = await run(noLamp, s);
  const r = await run(lamp, s);
  const sv = x => x.hits.reduce((a, h) => a + Math.abs(h.val), 0);
  const ratio = sv(c) ? sv(r) / sv(c) : NaN;
  const extra = r.ev.filter(e => !ctrlIds.has(e.buff));
  const fx = extra.filter(e => e.who === 'faust');
  if (fx.length) onFaust++;
  if (fx.some(e => e.t < 120)) beforeStrike++;
  if (fx.some(e => e.t <= 160)) beforeKrul++;
  const fb = fx.map(e => e.buff).sort().join('+');
  console.log(`seed ${s}: ` + (extra.map(e => `${e.who} ${e.buff} @${e.t}ms`).join(', ') || '(no extra buff on the back row)') +
    ` | strike ${r.hits.map(h => `@${h.t}ms`).join(' ') || 'none seen'}, x${ratio.toFixed(3)} vs no Lamp (Faust: ${fb})`);
}
console.log(`\nLamp buff on Faust in ${onFaust}/${seeds} seeds; before the strike (<120 ms) in ${beforeStrike}; by Krul's summon (<=160 ms) in ${beforeKrul}`);
console.log('control (no Lamp) strike:', ctrl.hits.map(h => `@${h.t}ms`).join(' ') || 'none seen');
