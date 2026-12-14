// Spimo Overdrive clone probe (docs/mechanics-notes.md, "Spimo's Overdrive clone").
// Usage: [OPP=opponent.json] node sim/spimo_clone_probe.mjs SIMDIR TEAM.json [TEAM2.json ...] SEEDS
// Per team: Role_Clone actions ("casts": 2 per Overdrive, the one gated off by her talent is empty), the summons copied (Minion ids) and the allied summons alive at each cast; for seed 0 on
// the left also the cast log, Overdrive times, Drake detonation hits and the fate of every bomb. Default opponent: TW Dark.
import vm from 'node:vm';
import fs from 'node:fs';
const [simdir, ...rest] = process.argv.slice(2);
const nseeds = Number(rest.pop()); const files = rest;
const orig = vm.runInThisContext;
vm.runInThisContext = (src, opts) => {
  if (opts && opts.filename === 'engine.js') {
    const a = 'Execute(t,e,i){let o,l,_,r,s,n,a,u,c,h;if(null==(o=t.GetE(e.logicUid)))return[i];for(l=o.GetCompEntityInfo(),_=0,r=e.Targets.Count';
    const b = '_=_+1|0;return[i]}u__LoadCreatePosDir';
    if (src.split(a).length !== 2 || src.split(b).length !== 2) throw new Error('anchor');
    src = src.replace(a, 'Execute(t,e,i){globalThis.__dtClone&&globalThis.__dtClone(t,e,0);let o,l,_,r,s,n,a,u,c,h;if(null==(o=t.GetE(e.logicUid)))return[i];for(l=o.GetCompEntityInfo(),_=0,r=e.Targets.Count');
    src = src.replace(b, '_=_+1|0;globalThis.__dtClone&&globalThis.__dtClone(t,e,1);return[i]}u__LoadCreatePosDir');
  }
  return orig.call(vm, src, opts);
};
process.env.DT_EXPOSE_BATTLE = '1'; process.env.DT_HIT_HOOK = '1'; process.env.DT_TIMING_HOOKS = '1';
const { startEngine } = await import(simdir + '/sim/engine_host.mjs');
const { buildMatch, installHook } = await import(simdir + '/sim/scenario.mjs');
const eng = await startEngine(); installHook();
const opp = JSON.parse(fs.readFileSync(process.env.OPP || (simdir + '/teams-tw-field/dark.json'))).side;
function minions(w) {
  const out = [];
  for (let uid = 1; uid < 20000; uid++) {
    const ent = w.GetE(uid); if (!ent) continue;
    const m = ent.GetCompMinion && ent.GetCompMinion(); if (!m) continue;
    const r = ent.GetCompRole(), info = ent.GetCompEntityInfo();
    out.push({ uid, dict: m.dictId, creator: m.createrRoleUid, camp: info.campId, sub: info.entitySubType, live: r ? r.IsCurOrWaitLive() : null });
  }
  return out;
}
let log, hits, casts;
globalThis.__dtCast = (w, uid, id) => { if (String(id).startsWith('2605')) casts.push(['spimo', Math.round(w.Time.Now/100)/10, id]); if (/^\d{4}2001$/.test(String(id))) casts.push([Math.round(w.Time.Now/100)/10, id, uid]); };
let track = {};
globalThis.__dtHit = (w, e, h, p, g, s) => { for (const u in track) { if (track[u].dead == null) { const en = w.GetE(+u); const r = en && en.GetCompRole(); if (!r || !r.IsCurOrWaitLive()) track[u].dead = w.Time.Now; } } if (String(p).startsWith('4613')) hits.push({ t: w.Time.Now, act: p, src: s, logic: e.logicUid, v: 0 }); };
globalThis.__dtClone = (w, e, post) => {
  const T = []; for (let k = 0; k < e.Targets.Count; k++) T.push(e.Targets.get_Item(k));
  const src = e.srcRoleEntity;
  const ms = minions(w);
  const srcCamp = w.GetE(src).GetCompEntityInfo().campId;
  if (!post) log.push({ t: w.Time.Now, src, targets: T.map(u => { const m = ms.find(x => x.uid === u); return m ? m.dict : 'nonminion:' + u; }),
    allyMinionsAlive: ms.filter(m => m.camp === srcCamp && m.live).map(m => m.dict) });
  else { log[log.length - 1].clonesNowBySpimo = ms.filter(m => m.creator === src && m.live).map(m => m.dict); log[log.length-1].bombClones = ms.filter(m => m.creator === src && m.dict===46139001).map(m=>m.uid); log[log.length-1].allBombs = ms.filter(m => m.dict===46139001 && m.live).map(m=>[m.uid,m.creator]); for (const m of ms) if (m.dict===46139001 && m.live && !track[m.uid]) track[m.uid] = { creator: m.creator, seen: w.Time.Now }; }
};
for (const f of files) {
  const A = JSON.parse(fs.readFileSync(f)).side;
  const agg = { casts: 0, targets: {}, candidates: {}, emptyCasts: 0 };
  for (let s = 0; s < nseeds; s++) for (const left of [true, false]) {
    log = []; hits = []; casts = []; track = {};
    const [r] = await eng.run(buildMatch({ tier: '30m', left: left ? A : opp, right: left ? opp : A }), [s]);
    const w = globalThis.__dtBattle;
    const end = minions(w);
    for (const L of log) {
      agg.casts++; if (!L.targets.length) agg.emptyCasts++;
      for (const d of L.targets) agg.targets[d] = (agg.targets[d] || 0) + 1;
      for (const d of new Set(L.allyMinionsAlive)) agg.candidates[d] = (agg.candidates[d] || 0) + 1;
    }
    if (s === 0 && left) { console.log(f.split('/').pop(), 'seed0 log:'); for (const L of log) console.log(' ', JSON.stringify(L));
      const spimoUids = new Set(log.map(L => L.src));
      const bySrc = {}; for (const H of hits) { const k = H.act + ' src ' + H.src; bySrc[k] = (bySrc[k]||0)+1; } console.log('  units:', JSON.stringify(r.result.units.filter(u=>u.self===left).map(u=>u.hero===2605?u:u.hero)));
      { const L = new Set(r.result.units.filter(u=>u.self===left).map(u=>String(u.hero))), R = new Set(r.result.units.filter(u=>u.self!==left).map(u=>String(u.hero))); { const g={}; for (const H of hits) if (H.act===46139905||H.act===46139202) { const k=(Math.round(H.t/40)*0.04).toFixed(2)+' '+H.act+' src'+H.src; g[k]=(g[k]||0)+1; } console.log('  detonation hits by time:', JSON.stringify(g)); }
      console.log('  bomb fates:', JSON.stringify(track)); console.log('  own Overdrives:', JSON.stringify(casts.filter(c=>c[0]!=='spimo').map(c=>[c[0],String(c[1]).slice(0,4)]).filter(c=>L.has(c[1])).map(c=>[c[0],c[1]+(R.has(c[1])?'(both)':'')]))); }
      console.log('  Drake hits by action/logic uid:', JSON.stringify(bySrc));
      console.log('  end-of-battle minions made by Spimo:', JSON.stringify(end.filter(m => spimoUids.has(m.creator))), 'ms', r.result.ms); }
  }
  console.log(f.split('/').pop(), JSON.stringify(agg));
}
process.exit(0);
