// Zeus's hits on the enemy wyrm, battle by battle: Overdrive casts, hits on the wyrm (crit / dodge / block), what
// protected it. Run from the repo root:
//   node experiments/wyrm-protection/zeus_vs_wyrm.mjs LIGHT.json OUT.json SEEDS OPP.json [OPP.json...]
import fs from 'node:fs';
import path from 'node:path';
process.env.DT_TIMING_HOOKS = '1';
const { startEngine } = await import('../../sim/engine_host.mjs');
const { buildMatch, installHook } = await import('../../sim/scenario.mjs');
const [fa, out, seeds, ...opps] = process.argv.slice(2);
const A = JSON.parse(fs.readFileSync(fa)).side;
const eng = await startEngine(); installHook();
let casts = [], buffs = [];
globalThis.__dtCast = (w, uid, id) => casts.push({ t: w.Time.Now, uid, id });
globalThis.__dtBuffAdd = (w, e, b, t) => buffs.push({ t: w.Time.Now, tar: e.UID, src: t.createRoleUid, id: b.id, cat: b.gain_debuff });
const rows = [];
for (const f of opps) {
  const B = JSON.parse(fs.readFileSync(f)).side;
  for (let s = 0; s < Number(seeds); s++) for (const left of [true, false]) {
    casts = []; buffs = [];
    const [r] = await eng.run(buildMatch({ tier: '30m', left: left ? A : B, right: left ? B : A }), [s], { record: true });
    const res = r.result, ev = res.timeline.events;
    const zeus = res.units.find(u => u.self === left && u.dict === 6703);
    const ew = res.units.find(u => u.self !== left && u.dict > 8000);
    const dict = Object.fromEntries(res.units.map(u => [u.uid, u.dict]));
    const zhits = ev.filter(e => e.k === 'hit' && e.src === zeus.uid && e.tar === ew.uid).map(e => ({ t: e.t, v: -e.v, crit: e.crit, hit: e.hit, blc: e.blc, type: e.dmgType }));
    const zcasts = casts.filter(c => c.uid === zeus.uid).map(c => ({ t: c.t, id: c.id }));
    const onWyrm = buffs.filter(b => b.tar === ew.uid && dict[b.src] && dict[b.src] < 8000 && res.units.find(u => u.uid === b.src)?.self !== left).map(b => ({ t: b.t, id: b.id, src: dict[b.src] }));
    const zdead = ev.find(e => e.k === 'dead' && e.uid === zeus.uid)?.t ?? null;
    rows.push({ opp: path.basename(f), seed: s, attack: left, win: left ? res.win : !res.win, ms: res.ms, wyrmHp: ew.hpMax,
      wyrmDead: ev.find(e => e.k === 'dead' && e.uid === ew.uid)?.t ?? null, zeusDead: zdead, zcasts, zhits, onWyrm });
  }
  process.stderr.write('.');
}
fs.writeFileSync(out, JSON.stringify(rows)); process.exit(0);
