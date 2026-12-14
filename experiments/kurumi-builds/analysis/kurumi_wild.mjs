process.env.DT_TIMING_HOOKS = '1';
import fs from 'node:fs';
const simdir = process.argv[2], specf = process.argv[3], names = process.argv[4].split(','), nseeds = +process.argv[5];
const { startEngine } = await import(simdir + '/sim/engine_host.mjs');
const { buildMatch, installHook } = await import(simdir + '/sim/scenario.mjs');
const { drillCases } = await import(simdir + '/sim/drill.mjs');
const eng = await startEngine(); installHook();
const spec = JSON.parse(fs.readFileSync(specf));
const cases = drillCases(spec, simdir).filter(c => names.includes(c.name));
let ev = [];
globalThis.__dtBuffAdd = (w, e, b, t) => ev.push({ t: w.Time.Now, tar: e.UID, buff: b.id, tag: b.buff_tag });
for (const c of cases) for (let s = 0; s < nseeds; s++) {
  ev = [];
  const [r] = await eng.run(buildMatch(c.scenario), [s], { maxFrames: 1000 });
  const k = r.result.units.find(u => u.self && u.hero === 5611);
  const mine = ev.filter(e => e.tar === k.uid);
  const first = {}; for (const e of mine) (first[e.buff] ??= []).push(Math.round(e.t / 100) / 10);
  if (process.env.LIST) { console.log(c.name, s, JSON.stringify(Object.fromEntries(Object.entries(first).map(([b, v]) => [b, v.slice(0, 6)])))); continue; }
  const W = (first[process.env.WILD] || []), C = (first[process.env.CASTLE] || []);
  console.log(c.name.padEnd(12), s, 'Castle at', JSON.stringify(C), ' Wild at', JSON.stringify(W));
}
process.exit(0);
