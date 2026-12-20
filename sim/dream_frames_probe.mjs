import fs from 'node:fs';
import { startEngine } from './engine_host.mjs';
import { buildMatch, installHook } from './scenario.mjs';
const H=JSON.parse(fs.readFileSync('teams-tw-field/gaia-hypnos.json')).side;
const opps=['blue-tohka','green-kurumi','red-poseidon','ow-global','dark-global','xw-carry'];
const eng=await startEngine(); installHook();
let lastPF=null, rows=[];
globalThis.__dtPFactor=(w,f)=>{ lastPF=[27031101,270313101].includes(f.dictId)?{id:f.dictId,t:w.Time.Now}:null; };
globalThis.__dtBuffAdd=(w,e,b,t)=>{ if(b.id!==27031201&&b.id!==27031203) return; const tal=b.id===27031201&&lastPF&&lastPF.t===w.Time.Now; if(b.id===27031201) lastPF=null; rows.push({t:w.Time.Now,tar:e.UID,b:b.id,tal}); };
const agg={talent:0,wyrm:0,summon:0,wyrmEarly:0,talentEarly:0,sameTarget:[],onAsleep:[]};
for(const o of opps){ const O=JSON.parse(fs.readFileSync(`teams-global/${o}.json`)).side;
 for(let s=0;s<2;s++){ const hL=s%2===0; rows=[];
  const [r]=await eng.run(buildMatch({tier:'30m',left:hL?H:O,right:hL?O:H}),[s]);
  const by=Object.fromEntries(r.result.units.map(u=>[u.uid,u]));
  const asleep=new Map(); const frames=new Map();
  for(const x of rows){ if(x.b===27031203){asleep.delete(x.tar);continue;}
    if(x.tal){ agg.talent++; const u=by[x.tar]; const isW=u&&String(u.hero).startsWith('8')&&String(u.hero).length===4; if(!u) agg.summon++; else if(isW){agg.wyrm++; if(x.t<12000) agg.wyrmEarly++;} if(x.t<12000) agg.talentEarly++;
      if((asleep.get(x.tar)||-1)>x.t) agg.onAsleep.push(`${o} s${s} ${x.t}ms ${u?u.hero:'summon'}`);
      if(!frames.has(x.t)) frames.set(x.t,[]); frames.get(x.t).push(x.tar); }
    asleep.set(x.tar,x.t+4000); }
  for(const [t,l] of frames) if(l.length===2&&l[0]===l[1]) agg.sameTarget.push(`${o} s${s} ${t}ms ${by[l[0]]?.hero} (fight ${(r.result.ms/1000).toFixed(1)} s)`);
 }}
console.log(JSON.stringify(agg,null,1)); process.exit(0);
