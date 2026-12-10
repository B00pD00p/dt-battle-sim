#!/usr/bin/env node
// Mechanics as tests, engine part (testing plan item 4): rules from docs/mechanics-notes.md checked on recorded
// battles of the real engine. The data part is tools/mechtests.py; start-of-battle timing has its own test
// (sim/start_order_test.mjs). Run after a new engine chunk or game data, or after changing sim/engine_host.mjs.
//   node sim/mechtests.mjs [--seeds 2]
import fs from 'node:fs';
import { startEngine } from './engine_host.mjs';
import { buildMatch, installHook } from './scenario.mjs';

const args = process.argv.slice(2);
const seeds = Number(args.includes('--seeds') ? args[args.indexOf('--seeds') + 1] : 2);
const side = f => JSON.parse(fs.readFileSync(f, 'utf8')).side;
const eng = await startEngine(); installHook();
const results = [];
const check = (name, ref, ok, detail = '') => results.push({ name, ref, ok, detail });

// Recorded battles: every hit / heal with time, crit, block, dodge and damage type.
const pairs = [['teams-global/green-kurumi.json', 'teams-global/blue-tohka.json'], ['teams-global/red-poseidon.json', 'teams-global/ow-global.json']];
const events = [];
for (const [a, b] of pairs) for (let s = 0; s < seeds; s++) {
  const [r] = await eng.run(buildMatch({ tier: '30m', left: side(a), right: side(b) }), [s], { record: true });
  events.push(...r.result.timeline.events.filter(e => e.k === 'hit'));
}
const dmg = events.filter(e => e.dmgType !== 4);
const offGrid = events.filter(e => e.t % 40 !== 0);
check('every hit and heal lands on a 40 ms frame', 'Engine basics', offGrid.length === 0, `${events.length} events, ${offGrid.length} off the grid`);
const early = dmg.filter(e => e.t < 160);
check('no damage before 160 ms (opening casts start at 160 ms)', 'Start-of-battle ordering', early.length === 0, `first damage at ${Math.min(...dmg.map(e => e.t))} ms`);
const dodged = dmg.filter(e => !e.hit);
check('a dodged hit deals 0', 'Crit, dodge, block', dodged.length > 0 && dodged.every(e => e.v === 0), `${dodged.length} dodged hits, max value ${Math.max(0, ...dodged.map(e => e.v))}`);
const trueDmg = dmg.filter(e => e.dmgType === 6);
check('true damage never crits, is never dodged or blocked', 'Damage formula (true)', trueDmg.length > 0 && trueDmg.every(e => !e.crit && !e.blc && e.hit), `${trueDmg.length} true-damage hits`);
const types = new Set(dmg.map(e => e.dmgType));
check('damage types seen are 1 / 2 / 6 / 7 / 8 (physical, magic, true, physical and magic Overdrive)', 'Crit, dodge, block',
  [...types].every(t => [1, 2, 6, 7, 8].includes(t)) && types.has(1) && types.has(2), `seen: ${[...types].sort().join(', ')}`);
const blockedCrit = dmg.filter(e => e.crit && e.blc).length;
check('blocked crits occur (block can apply to a crit)', 'Crit, dodge, block', blockedCrit > 0, `${blockedCrit} blocked crits`);

// Star gating, Kurumi: the star-19 talent marker (561111201, gates +50 Attack Speed on her cheat death) only at Diamond;
// the Bonus-Damage-from-Attack-Speed buff (561113201, talent from star 9) at both stars.
const L7 = 561111201, ASBD = 561113201;
const seen = { 19: new Set(), 13: new Set() };
for (const star of [19, 13]) {
  const g = side('teams-global/green-kurumi.json');
  g.heroes = g.heroes.map(h => h.hero === 'kurumi-tokisaki' ? { ...h, star, awake: star === 19 ? 1 : 0 } : h);
  globalThis.__dtBuffAdd = (w, e, b) => { if (b.id === L7 || b.id === ASBD) seen[star].add(b.id); };
  await eng.run(buildMatch({ tier: '30m', left: g, right: side('teams-global/blue-tohka.json') }), [0], { maxFrames: 10 });
}
globalThis.__dtBuffAdd = undefined;
check("Kurumi's talent L7 marker at Diamond only; her Attack Speed -> Bonus Damage talent at both", 'Unit notes, Kurumi; Round v26',
  seen[19].has(L7) && !seen[13].has(L7) && seen[19].has(ASBD) && seen[13].has(ASBD),
  `star 19: ${[...seen[19]].join(', ')}; star 13: ${[...seen[13]].join(', ')}`);

let bad = 0;
for (const r of results) { bad += !r.ok; console.log(`${r.ok ? 'ok  ' : 'FAIL'} ${r.name}  [${r.ref}]  ${r.detail}`); }
console.log(`\n${results.length - bad} of ${results.length} engine checks pass`);
process.exit(bad ? 1 : 0);
