// tprobe.mjs SIMDIR TEAM_A TEAM_B SEEDS : Tohka's blessings, barrier buffs and Twin Slash shreds, per battle, A vs B both ways.
const [simdir, fa, fb, nseeds] = process.argv.slice(2);
const fs = await import('node:fs');
const { startEngine } = await import(simdir + '/sim/engine_host.mjs');
const { buildMatch, installHook } = await import(simdir + '/sim/scenario.mjs');
const A = JSON.parse(fs.readFileSync(fa)).side, B = JSON.parse(fs.readFileSync(fb)).side;
const eng = await startEngine(); installHook();
let ev = [];
globalThis.__dtBuffAdd = (w, e, b, t) => ev.push({ t: w.Time.Now, tar: e.UID, src: t.createRoleUid, buff: b.id });
const tot = {}; const add = (k, v = 1) => tot[k] = (tot[k] || 0) + v;
let n = 0;
for (let s = 0; s < Number(nseeds); s++) for (const aLeft of [true, false]) {
  ev = [];
  const [r] = await eng.run(buildMatch({ tier: '30m', left: aLeft ? A : B, right: aLeft ? B : A }), [s]);
  const res = r.result; n++;
  const unit = Object.fromEntries(res.units.map(u => [u.uid, u]));
  const tohka = res.units.find(u => u.hero === 4614 && u.self === aLeft);
  const blue = uid => unit[uid] && unit[uid].self === aLeft;
  for (const e of ev) {
    if (tohka && e.tar === tohka.uid && (e.buff === 2002 || e.buff === 2004)) add('blessing on Tohka');
    if (tohka && e.tar === tohka.uid && e.buff === 46145501) add('barrier buff on Tohka');
    if (blue(e.tar) && e.buff === 46145501) add('barrier buffs on Blue (any unit)');
    if (blue(e.tar) && (e.buff === 2002 || e.buff === 2004)) add('blessings on Blue (any unit)');
    if (!blue(e.tar) && e.buff === 46143304) add('Twin Slash shreds on enemies');
    if (tohka && e.tar === tohka.uid && e.buff === 107) add('Awakening on Tohka');
  }
  add('fight s', res.ms / 1000);
}
console.log(JSON.stringify(Object.fromEntries(Object.entries(tot).map(([k, v]) => [k, +(v / n).toFixed(2)]))));
process.exit(0);
