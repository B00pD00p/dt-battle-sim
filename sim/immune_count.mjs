#!/usr/bin/env node
// Counts buffs blocked by buff-tag immunities, per target team and buff, over full battles.
//   node sim/immune_count.mjs <teamA.json> <teamB.json> [--tier 30m] [--seeds 8] [--tags 4,8,15,...]
// teamA attacks in even seeds, defends in odd ones. --tags limits the count to those buff tags
// (default: Ophelia's Sanctuary list 4, 8, 15, 25, 29, 30, 202-218).
import fs from 'node:fs';
import { startEngine } from './engine_host.mjs';
import { buildMatch, installHook } from './scenario.mjs';
import { catalog } from './catalog.mjs';
const args = process.argv.slice(2);
const opt = (k, d) => { const i = args.indexOf(k); return i >= 0 ? args.splice(i, 2)[1] : d; };
const tier = opt('--tier', '30m'), seeds = Number(opt('--seeds', 8));
const tags = new Set(opt('--tags', '4,8,15,25,29,30,202,206,208,210,212,214,216,218').split(',').map(Number));
const [fa, fb] = args;
const A = JSON.parse(fs.readFileSync(fa)).side, B = JSON.parse(fs.readFileSync(fb)).side;
const eng = await startEngine(); installHook();
const heroName = Object.fromEntries(catalog().DF.heroes.map(h => [h.id, h.slug]));
let log = [];
globalThis.__dtImmune = (world, target, buff, req) => log.push({ uid: target.UID, buff: buff.id, tag: buff.buff_tag });
const total = new Map(); let battles = 0;
for (let s = 0; s < seeds; s++) {
  const aLeft = s % 2 === 0;
  const m = buildMatch({ tier, left: aLeft ? A : B, right: aLeft ? B : A });
  log = [];
  const [r] = await eng.run(m, [s]);
  const res = r.result; battles++;
  const unit = Object.fromEntries(res.units.map(u => [u.uid, u]));
  for (const e of log) {
    if (!tags.has(e.tag)) continue;
    const u = unit[e.uid]; if (!u) continue;   // summons etc.
    const team = (u.self === aLeft) ? 'A' : 'B';
    const key = `${team} ${heroName[u.hero] || u.hero} blocked buff ${e.buff} (tag ${e.tag})`;
    total.set(key, (total.get(key) || 0) + 1);
  }
  process.stderr.write(`\rbattle ${s + 1}/${seeds}`);
}
process.stderr.write('\n');
console.log(`A = ${fa}, B = ${fb}, ${battles} battles (${tier}); blocks per battle:`);
for (const [k, v] of [...total].sort()) console.log(`  ${k}: ${(v / battles).toFixed(1)}`);
const by = (f) => { const m = new Map(); for (const [k, v] of total) { const g = f(k); m.set(g, (m.get(g) || 0) + v); } return [...m].sort((a, b) => b[1] - a[1]).map(([g, v]) => `${g} ${(v / battles).toFixed(1)}`).join(', '); };
console.log('per team:', by(k => k.split(' ')[0]));
console.log('per buff:', by(k => k.split(' ')[0] + ' buff ' + k.match(/buff (\d+)/)[1]));
