// Zeus's Overdrive centre vs the enemy team's unit positions (team entity history, RoleUids). OUT=f.json NS=seeds node experiments/wyrm-protection/zeus_od_geometry.mjs OPP.json [...]
import fs from 'node:fs';
process.env.DT_TIMING_HOOKS='1';
const { startEngine } = await import('../../sim/engine_host.mjs');
const { buildMatch, installHook } = await import('../../sim/scenario.mjs');
const { catalog } = await import('../../sim/catalog.mjs');
const hn=Object.fromEntries(catalog().DF.heroes.map(h=>[h.id,h.slug]));
const A = JSON.parse(fs.readFileSync('teams-tw-field-no-tohka/light.json')).side;
const eng = await startEngine(); installHook();
const S=4096;
let snaps=[]; let hist={}; let lastT=-1; const rec=(w)=>{const t=w.Time.Now; if(t===lastT) return; lastT=t; for(let u=1;u<500;u++){const E=w.GetE(u); const inf=E?.GetCompEntityInfo?.(); if(!inf) continue; const p=E.GetCompPosition?.(); if(!p) continue; (hist[u]=hist[u]||[]).push([t,p.pos.x/S,p.pos.y/S]);}};
globalThis.__dtATick=(w)=>rec(w); globalThis.__dtBFactor=(w)=>rec(w); globalThis.__dtPFactor=(w)=>rec(w);
globalThis.__dtAFactor=(w,f,e,i)=>{ if(f._id!==67032203) return;
  const sk=w.GetE(e); const ctx=f.Root.Root.Context(); const owner=sk.GetCompSkill?.()?.owner;
  const units={}; for(let u=1;u<400;u++){const E=w.GetE(u); if(!E) continue; const p=E.GetCompPosition?.(); const r=E.GetCompRole?.(); if(!p||!r) continue; units[u]={x:p.pos.x/S,y:p.pos.y/S,tgt:r.Target()};}
  const TE=w.GetE(ctx.TargetUid); const ro=TE?.GetCompRoleOwner?.(); const rids=ro?[...Array(ro.RoleUids.Count).keys()].map(k=>ro.RoleUids.get_Item(k)):[]; const rinfo=rids.map(u=>{const E=w.GetE(u); const p=E?.GetCompPosition?.(); const inf=E?.GetCompEntityInfo?.(); return {u, dict:E?.GetCompRole?.()?.DictId ?? inf?.DictId, live:!!p, x:p?p.pos.x/S:null,y:p?p.pos.y/S:null, et:inf?.EntityType, st:inf?.entitySubType};}); const ti=TE?.GetCompEntityInfo?.(); const tinfo=ti?Object.fromEntries(Object.entries(ti).filter(([k,v])=>typeof v!=='object').slice(0,12)):null;
  const tpos=TE?.GetCompPosition?.()?.pos; snaps.push({teamNow:tpos?{x:tpos.x/S,y:tpos.y/S}:null, rinfo, t:w.Time.Now, owner, tinfo, tgt:ctx.TargetUid, tp:{x:ctx.TargetPos.x/S,y:ctx.TargetPos.y/S}, units});
};
const rows=[];
for (const opp of process.argv.slice(2)) for (const seed of [0,1,2,3]) for (const left of [true,false]) {
  snaps=[]; hist={}; lastT=-1; const B=JSON.parse(fs.readFileSync(opp)).side;
  const [r]=await eng.run(buildMatch({tier:'30m',left:left?A:B,right:left?B:A}),[seed],{record:true});
  const res=r.result, ev=res.timeline.events, d=Object.fromEntries(res.units.map(u=>[u.uid,{dict:u.dict,self:u.self,pos:u.pos}]));
  const z=res.units.find(u=>u.self===left&&u.dict===6703), w=res.units.find(u=>u.self!==left&&u.dict>8000);
  for (const s of snaps) {
    const name=uid=>{const x=d[uid]; return !x?`summon${uid}`:x.dict>8000?(x.self===left?'ownWYRM':'WYRM'):hn[x.dict]};
    const wp=s.units[w.uid]; const dist=wp?Math.hypot(wp.x-s.tp.x,wp.y-s.tp.y):null;
    const dead={}; for(const e of ev) if(e.k==='dead') dead[e.uid]=e.t;
    const zh=ev.filter(e=>e.k==='hit'&&e.src===z.uid&&e.t>=s.t&&e.t<=s.t+1100).map(e=>({dt:e.t-s.t,n:name(e.tar),v:-e.v}));
    const hitW=zh.some(h=>h.n==='WYRM'&&(h.dt<=200||(h.dt>=760&&h.dt<=1000)));
    const enemies=Object.entries(s.units).filter(([u])=>d[u]&&d[u].self!==left&&!(dead[u]<=s.t)).map(([u,p])=>({n:name(+u),d:Math.hypot(p.x-s.tp.x,p.y-s.tp.y),x:p.x,y:p.y}));
    const H=hist[s.tinfo?.UID]||[]; const atT=(u,T)=>{let best=null; for(const q of (hist[u]||[])) if(q[0]<=T) best=q; return best;}; let match=null; for(const [tt,x,y] of H){ if(tt<=s.t && Math.hypot(x-s.tp.x,y-s.tp.y)<0.02) match=tt; }
    const ro2=s.rinfo.map(x=>x.u); const posAt=match==null?null:ro2.map(u=>{const q=atT(u,match); return q&&{n:name(u),x:+q[1].toFixed(2),y:+q[2].toFixed(2)};});
    rows.push({posAt,match,teamNow:s.teamNow,rinfo:s.rinfo,zh,tinfo:s.tinfo,opp:opp.split('/').pop(),seed,left,t:s.t,target:name(s.tgt),tp:s.tp,wyrm:wp,dist,hitW,enemies});
  }
}
fs.writeFileSync(process.env.OUT||'/tmp/zp3.json',JSON.stringify(rows));
process.exit(0);
