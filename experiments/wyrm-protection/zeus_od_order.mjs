// Zeus's Overdrive hits on the enemy wyrm for a Light variant. node experiments/wyrm-protection/zeus_od_order.mjs LIGHT.json OUT.json OPP.json [...]
import fs from 'node:fs';
process.env.DT_TIMING_HOOKS='1';
const { startEngine } = await import('../../sim/engine_host.mjs');
const { buildMatch, installHook } = await import('../../sim/scenario.mjs');
const [fa,out,...opps]=process.argv.slice(2);
const A = JSON.parse(fs.readFileSync(fa)).side;
const eng = await startEngine(); installHook();
let af=[]; globalThis.__dtAFactor=(w,f)=>{ if(f._id===67032203) af.push(w.Time.Now); };
const rows=[];
for (const opp of opps) for (let seed=0;seed<4;seed++) for (const left of [true,false]) {
  af=[]; const B=JSON.parse(fs.readFileSync(opp)).side;
  const [r]=await eng.run(buildMatch({tier:'30m',left:left?A:B,right:left?B:A}),[seed],{record:true});
  const res=r.result, ev=res.timeline.events;
  const z=res.units.find(u=>u.self===left&&u.dict===6703), w=res.units.find(u=>u.self!==left&&u.dict>8000);
  const zt=af.filter(t=>true); // both zeus in mirror ignored
  const ods=zt.map(t=>({t,hitW:ev.some(e=>e.k==='hit'&&e.src===z.uid&&e.tar===w.uid&&e.v<0&&(e.t-t===120||e.t-t===920))}));
  rows.push({opp:opp.split('/').pop(),seed,left,win:left?res.win:!res.win,ms:res.ms,wdead:ev.find(e=>e.k==='dead'&&e.uid===w.uid)?.t??null,ods,
    wdmg:-ev.filter(e=>e.k==='hit'&&e.src===z.uid&&e.tar===w.uid&&e.v<0).reduce((a,e)=>a+e.v,0)});
}
fs.writeFileSync(out,JSON.stringify(rows)); process.exit(0);
