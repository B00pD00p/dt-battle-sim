// Round v56: the stat pools the relics land in, on the global field's heroes at 30M (start of battle).
// 102 / 302 / 402 / 502 = first % pools (gear, sets, talents, Class Destiny); 110 / 310 / 410 / 510 = second % pools
// (howlkins, artifact parts, oaths, crown...). Run from the repo root: node experiments/v56/pools.mjs
process.env.DT_EXPOSE_BATTLE = '1';
import fs from 'node:fs';
const { buildMatch, installHook } = await import('../../sim/scenario.mjs');
const { startEngine } = await import('../../sim/engine_host.mjs');
const eng = await startEngine(); installHook();
const P = [102, 110, 302, 310, 402, 410, 502, 510];
const all = Object.fromEntries(P.map(p => [p, []]));
for (const f of fs.readdirSync('teams-global')) {
  const side = JSON.parse(fs.readFileSync('teams-global/' + f, 'utf8')).side;
  const [r] = await eng.run(buildMatch({ tier: '30m', left: side, right: side }), [0], { maxFrames: 4 });
  const a = globalThis.__dtBattle, num = globalThis.__dtNum;
  for (const u of r.result.units) if (u.self && u.formate !== 9) {
    const cp = a.GetE(u.uid).GetCompProp();
    for (const p of P) all[p].push(+num(cp.GetProp__World_EnumProp(a, p)));
  }
}
for (const p of P) { const v = all[p].sort((x, y) => x - y); console.log(p, 'min', v[0].toFixed(0), 'median', v[v.length >> 1].toFixed(0), 'max', v[v.length - 1].toFixed(0)); }
process.exit(0);
