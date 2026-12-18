// Zeus's Overdrive blasts (ASkillFactor 67032203 start) and what each hits. OUT=f.json node experiments/wyrm-protection/zeus_od_targets.mjs OPP.json [...]
import fs from 'node:fs';
process.env.DT_TIMING_HOOKS='1';
const { startEngine } = await import('../../sim/engine_host.mjs');
const { buildMatch, installHook } = await import('../../sim/scenario.mjs');
const { catalog } = await import('../../sim/catalog.mjs');
const hn=Object.fromEntries(catalog().DF.heroes.map(h=>[h.id,h.slug]));
const A = JSON.parse(fs.readFileSync('teams-tw-field-no-tohka/light.json')).side;
const eng = await startEngine(); installHook();
let af=[];
globalThis.__dtAFactor=(w,f,e,i)=>{const id=f._id??f.dictId??f.id; if(String(id).startsWith('67032')) af.push({t:w.Time.Now,id});};
const rows=[];
const [nseeds]=[+process.env.NS||4];
for (const opp of process.argv.slice(2)) for (let seed=0;seed<nseeds;seed++) for (const left of [true,false]) {
  af=[];
  const B=JSON.parse(fs.readFileSync(opp)).side;
  const [r]=await eng.run(buildMatch({tier:'30m',left:left?A:B,right:left?B:A}),[seed],{record:true});
  const res=r.result,ev=res.timeline.events, d=Object.fromEntries(res.units.map(u=>[u.uid,u.dict]));
  const z=res.units.find(u=>u.self===left&&u.dict===6703), w=res.units.find(u=>u.self!==left&&u.dict>8000);
  const wdead=ev.find(e=>e.k==='dead'&&e.uid===w.uid)?.t;
  const starts=af.filter(a=>a.id===67032203).map(a=>a.t);
  const ods=starts.map(t0=>{const hs=ev.filter(e=>e.k==='hit'&&e.src===z.uid&&e.t>=t0&&e.t<=t0+1600&&e.v<0);
     return {t:t0, tg:hs.map(e=>({n:d[e.tar]>8000?'WYRM':hn[d[e.tar]],v:-e.v,c:e.crit,h:e.hit}))};});
  rows.push({opp:opp.split('/').pop(),seed,left,wdead,ods,end:res.ms});
}
fs.writeFileSync(process.env.OUT||'/tmp/zo3.json',JSON.stringify(rows));
process.exit(0);
