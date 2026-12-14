process.env.DT_HIT_HOOK = '1'; process.env.DT_EXPOSE_BATTLE = '1';
import fs from 'node:fs';
const simdir = process.argv[2], specf = process.argv[3], names = process.argv[4].split(','), seed = +process.argv[5];
const { startEngine } = await import(simdir + '/sim/engine_host.mjs');
const { buildMatch, installHook } = await import(simdir + '/sim/scenario.mjs');
const { drillCases } = await import(simdir + '/sim/drill.mjs');
const eng = await startEngine(); installHook();
const cases = drillCases(JSON.parse(fs.readFileSync(specf)), simdir).filter(c => names.includes(c.name));
let K = null, bins;
globalThis.__dtHit = (w, e, h, p, g, s) => {
  if (K === null && String(p).startsWith('5611')) K = s;
  if (s !== K) return;
  const sec = Math.floor(w.Time.Now / 2000) * 2;
  const cp = w.GetE(K).GetCompProp(), num = globalThis.__dtNum;
  const b = bins[sec] ??= { hits: 0, dmg: 0, as: 0, bonus: 0, acts: {} };
  b.hits++; b.dmg += +num(g); b.as += +num(cp.GetProp__World_EnumProp(w, 151)); b.bonus += +num(cp.GetProp__World_EnumProp(w, 801));
  b.acts[p] = (b.acts[p] || 0) + 1;
};
await eng.run(buildMatch(cases[0].scenario), [0], { maxFrames: 2 });
for (const c of cases) {
  K = null; bins = {};
  await eng.run(buildMatch(c.scenario), [seed], { maxFrames: 750 });
  console.log('==', c.name);
  for (const [s, b] of Object.entries(bins)) console.log(String(s).padStart(3), 'hits', String(b.hits).padStart(4), 'dmg', (b.dmg / 1e6).toFixed(1).padStart(6), 'M  AS%', (b.as / b.hits).toFixed(0).padStart(4), ' Bonus', (b.bonus / b.hits).toFixed(0).padStart(4), ' top acts', Object.entries(b.acts).sort((x, y) => y[1] - x[1]).slice(0, 3).map(x => x.join(':')).join(' '));
}
process.exit(0);
