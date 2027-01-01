process.env.DT_EXPOSE_BATTLE='1';process.env.DT_ANY_INLAY='1';
const R='/home/claude/dt-battle-sim/';
const {startEngine}=await import(R+'sim/engine_host.mjs');const {buildMatch,installHook}=await import(R+'sim/scenario.mjs');const {loadTeams}=await import(R+'sim/league.mjs');
const eng=await startEngine();installHook();const fs=await import('node:fs');
const src=fs.readFileSync(R+'local/engine.pretty.js','utf8');
const sp=[...src.matchAll(/"id":(80[12]\d\d),"type":([12]),[^}]*?"name":"([^"]+)","slug":"([^"]+)"/g)].map(m=>[+m[1],+m[2],m[3],m[4]]);
const P=[1,2,61,62,63,64,65,66,67,68,69,70,71,120,151,320,402,420,430,502,520,530,603,605,606,607,612,613,614,621,624,625,701,703,711,713,722,730,801,804,805,810,901,904,905,910,998];
const base=loadTeams(R+'experiments/v57/teams/o57--base.json')[0],opp=loadTeams(R+'teams-global/dark-global.json')[0];
async function read(s1,s2){const side=structuredClone(base.side);side.wyrm.spells=[s1,s2,0,0];delete side.wyrm.inlays;delete side.inlays;
 const o={};const [r]=await eng.run(buildMatch({tier:'30m',left:side,right:opp.side}),[0],{maxFrames:5});
 const w=globalThis.__dtBattle,N=globalThis.__dtNum;
 for(const u of r.result.units.filter(u=>u.self)){const pr=w.GetE(u.uid).GetCompProp();o[u.formate===9?'WYRM':u.hero]=Object.fromEntries(P.map(p=>{let v=null;try{v=N(pr.GetProp__World_EnumProp(w,p))}catch{}return[p,v]}))}
 return o}
const z=await read(0,0);console.log('units',Object.keys(z));
const diff=(a,b)=>P.filter(p=>a[p]!=null&&Math.abs(a[p]-b[p])>0.01).map(p=>p+':'+(+(a[p]-b[p]).toFixed(1))+([61,62,63].includes(p)?' ('+(100*(a[p]/b[p]-1)).toFixed(0)+'%)':'')).join(' ');
for(const [id,t,n,slug] of sp){if(id%100===99)continue;let a;try{a=t===1?await read(id,0):await read(0,id)}catch(e){console.log(n,'ERR',e.message.slice(0,90));continue}
 console.log(`${t} ${n}\n    WYRM  ${diff(a.WYRM,z.WYRM)||'-'}\n    HERO  ${diff(a[1610],z[1610])||'-'}`)}
process.exit(0)
