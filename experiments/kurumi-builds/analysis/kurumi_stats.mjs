process.env.DT_EXPOSE_BATTLE = '1';
import fs from 'node:fs';
const simdir = process.argv[2], dir = process.argv[3];
const { buildMatch, installHook } = await import(simdir + '/sim/scenario.mjs');
const { startEngine } = await import(simdir + '/sim/engine_host.mjs');
const eng = await startEngine(); installHook();
const opp = JSON.parse(fs.readFileSync(simdir + '/teams-global/red-poseidon.json')).side;
const P = { HP: 2, ATK: 61, 'AS%': 151, Crit: 66, CritDmg: 603, CritDmg2: 607, Ignore: 430, Haste: 730, Bonus: 801, PhysDmg: 804, Leech: 713 };
const rows = {};
for (const f of fs.readdirSync(dir).sort()) {
  const side = JSON.parse(fs.readFileSync(dir + '/' + f)).side;
  const [r] = await eng.run(buildMatch({ tier: '30m', left: side, right: opp }), [0], { maxFrames: 4 });
  const a = globalThis.__dtBattle, num = globalThis.__dtNum;
  const u = r.result.units.find(u => u.self && u.hero === 5611);
  const cp = a.GetE(u.uid).GetCompProp();
  rows[f.replace('kb--', '').replace('.json', '')] = Object.fromEntries(Object.entries(P).map(([k, p]) => [k, +num(cp.GetProp__World_EnumProp(a, p))]));
}
const b = rows.base;
console.log('base', JSON.stringify(Object.fromEntries(Object.entries(b).map(([k, v]) => [k, Math.round(v * 10) / 10]))));
for (const [n, s] of Object.entries(rows)) {
  if (n === 'base') continue;
  const d = Object.keys(P).filter(k => Math.abs(s[k] - b[k]) > 0.05).map(k => (k === 'HP' || k === 'ATK') ? `${k} ${((s[k] / b[k] - 1) * 100).toFixed(1)}%` : `${k} ${(s[k] - b[k] > 0 ? '+' : '')}${(s[k] - b[k]).toFixed(1)}`);
  console.log(n.padEnd(22), d.join(', '));
}
process.exit(0);
