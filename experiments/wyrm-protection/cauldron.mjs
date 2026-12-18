// Dagda's Cauldron shields vs Zeus: who gets the Cauldron buff (76142202) and Zeus's hits on the wyrm. node experiments/wyrm-protection/cauldron.mjs OPP.json [...]
import fs from 'node:fs';
const { startEngine } = await import('../../sim/engine_host.mjs');
const { buildMatch, installHook } = await import('../../sim/scenario.mjs');
const { catalog } = await import('../../sim/catalog.mjs');
const hn=Object.fromEntries(catalog().DF.heroes.map(h=>[h.id,h.slug]));
const A = JSON.parse(fs.readFileSync('teams-tw-field-no-tohka/light.json')).side;
const eng = await startEngine(); installHook();
let buffs=[]; globalThis.__dtBuffAdd=(w,e,b,t)=>{ if(b.id===76142202) buffs.push({t:w.Time.Now,tar:e.UID}); };
for (const opp of process.argv.slice(2)) for (const seed of [0,1]) for (const left of [true,false]) {
  buffs=[]; const B=JSON.parse(fs.readFileSync(opp)).side;
  const [r]=await eng.run(buildMatch({tier:'30m',left:left?A:B,right:left?B:A}),[seed],{record:true});
  const res=r.result,ev=res.timeline.events, d=Object.fromEntries(res.units.map(u=>[u.uid,u.dict]));
  const side=res.units.filter(u=>u.self!==left);
  const z=res.units.find(u=>u.self===left&&u.dict===6703), w=side.find(u=>u.dict>8000);
  const zh=ev.filter(e=>e.k==='hit'&&e.src===z.uid&&e.tar===w.uid);
  console.log(opp.split('/').pop(),seed,left?'att':'def','end',res.ms,'| cauldron:',buffs.filter(b=>side.some(u=>u.uid===b.tar)).map(b=>`${(b.t/1000).toFixed(1)}s→${d[b.tar]>8000?'WYRM':hn[d[b.tar]]}`).join(' '),
   '| zeus on wyrm:', zh.slice(0,8).map(e=>`${(e.t/1000).toFixed(1)}:${(-e.v/1e6).toFixed(1)}`).join(' '));
}
process.exit(0);
