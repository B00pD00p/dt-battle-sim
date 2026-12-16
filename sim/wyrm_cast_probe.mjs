#!/usr/bin/env node
// How often a team's wyrm casts Dragonmight (round v47, 2026-12-15). Dragonmight = skill id <wyrm dict> * 10000 + 1001.
//   DT_TIMING_HOOKS=1 node sim/wyrm_cast_probe.mjs <team.json> <field dir> <seeds>   (V=1 prints every battle)
import fs from 'node:fs';
const ROOT = new URL('./', import.meta.url).href;
const { startEngine } = await import(ROOT + 'engine_host.mjs');
const { buildMatch, installHook } = await import(ROOT + 'scenario.mjs');
const [teamF, fieldDir, seedsS] = process.argv.slice(2);
const team = JSON.parse(fs.readFileSync(teamF)).side;
const eng = await startEngine(); installHook();
let casts;
globalThis.__dtCast = (w, uid, id) => casts.push({ t: w.Time.Now, uid: String(uid), id });
const tot = { battles: 0, none: 0 };
for (const f of fs.readdirSync(fieldDir)) {
  const opp = JSON.parse(fs.readFileSync(fieldDir + '/' + f)).side;
  for (const att of [true, false]) for (let s = 0; s < Number(seedsS); s++) {
    casts = [];
    const m = buildMatch({ tier: '30m', left: att ? team : opp, right: att ? opp : team });
    const [r] = await eng.run(m, [s]);
    const units = r.result.units;
    const mine = units.filter(u => att ? u.self : !u.self);
    const wy = mine.find(u => u.hero >= 8000 && u.hero < 9000) || mine.find(u => String(u.hero).startsWith('85'));
    const wc = wy ? casts.filter(c => c.id === wy.hero * 10000 + 1001) : [];
    const heroC = 0;
    tot.battles++; if (!wc.length) tot.none++;
    tot.casts=(tot.casts||0)+wc.length; tot.secs=(tot.secs||0)+r.result.ms/1000; if(wc.length) (tot.first ||= []).push(wc[0].t/1000);
    if (process.env.V) console.log(`${f} ${att ? 'ATT' : 'DEF'} s${s} len ${(r.ms ?? r.result.ms ?? 0) / 1000}s wyrm casts ${wc.length} at ${wc.map(c => (c.t / 1000).toFixed(1)).join(',')} | own hero casts ${heroC}`);
  }
}
tot.first?.sort((a,b)=>a-b); const fm=tot.first?tot.first[Math.floor(tot.first.length/2)]:null; console.log(JSON.stringify({battles:tot.battles, noDragonmight:tot.none, castsPerBattle:(tot.casts/tot.battles).toFixed(2), avgLen:(tot.secs/tot.battles).toFixed(1), castsPerMin:(tot.casts/tot.secs*60).toFixed(2), medianFirst:fm}));
