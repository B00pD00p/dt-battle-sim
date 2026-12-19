// Run from the repo root: node experiments/wyrm-protection/wyrm_death_props.mjs (props of the user's Green before / after its wyrm dies, 5x enemy power).
import fs from 'node:fs';
process.env.DT_EXPOSE_BATTLE='1';
const { startEngine } = await import('../../sim/engine_host.mjs');
const { buildMatch, installHook } = await import('../../sim/scenario.mjs');
const A = JSON.parse(fs.readFileSync('experiments/v50/base/green-d50.json')).side, B = JSON.parse(fs.readFileSync('teams-global/blue-tohka.json')).side;
const eng = await startEngine(); installHook();
const m = buildMatch({ tier: '30m', left: A, right: {...B, power: 50000000} });
for (const f of [200, 245, 252, 300]) {
  const [r] = await eng.run(m, [0], {maxFrames: f});
  const b = globalThis.__dtBattle, N = globalThis.__dtNum;
  const me = r.result.units.filter(u=>u.self);
  const out = [];
  for (const u of me) { const e=b.GetE(u.uid); if(!e) {out.push(`${u.dict}:gone`); continue;}
    const P=p=>{try{return Math.round(N(e.GetCompProp().GetProp__World_EnumProp(b,p))*10)/10}catch{return 'x'}};
    out.push(`${u.dict} hp ${P(1)} haste ${P(730)} bd801 ${P(801)} dr901 ${P(901)} refl711 ${P(711)} as151 ${P(151)}`); }
  console.log('frame', f, (f*40)+'ms'); out.forEach(x=>console.log('  ',x));
}
process.exit(0);
