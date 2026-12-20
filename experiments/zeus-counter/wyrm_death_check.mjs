// Do the dead wyrm's wyrmspells and artifacts really switch off? Zeus kills the enemy wyrm; this reads the enemy heroes'
// props one frame before and two frames after its death, and lists which artifact passives run after it.
// Artifact passives are matched to the side by the owner's camp (artifacts run on the team's player entity or the wyrm).
// ART_ONLY=1 skips the prop reads.
// Run from the repo root:  node experiments/zeus-counter/wyrm_death_check.mjs LIGHT.json OUT.json OPP.json [...]   (SEEDS=0,1)
import fs from 'node:fs';
process.env.DT_TIMING_HOOKS = '1'; process.env.DT_EXPOSE_BATTLE = '1';
const { startEngine } = await import('../../sim/engine_host.mjs');
const { buildMatch, installHook } = await import('../../sim/scenario.mjs');
const [fa, out, ...opps] = process.argv.slice(2);
const seeds = (process.env.SEEDS || '0,1').split(',').map(Number);
const A = JSON.parse(fs.readFileSync(fa)).side;
const eng = await startEngine(); installHook();
// 730 Haste, 801 Bonus Damage, 901 Damage Reduction, 711 Reflect %, 713 Leech %, 151 Attack Speed %, 810 Overdrive Damage
// Boost, 722 shield efficiency, 701 healing received, 320 in-battle HP %, 613 flat Dodge, 120 in-battle ATK %
const PROPS = [730, 801, 901, 711, 713, 151, 810, 722, 701, 320, 613, 120];
let pf = [], casts = [];
globalThis.__dtPFactor = (w, f, owner) => { const id = f.pskillDictId; if (id >= 73000000 && id < 77000000) pf.push({ t: w.Time.Now, id, owner, camp: w.GetE(owner)?.GetCompEntityInfo?.()?.campId }); };
globalThis.__dtCast = (w, uid, id) => { casts.push({ t: w.Time.Now, uid, id }); };
const read = async (m, seed, frames, side) => {
  const [r] = await eng.run(m, [seed], { maxFrames: frames });
  const b = globalThis.__dtBattle, N = globalThis.__dtNum, o = {};
  for (const u of r.result.units.filter(u => u.self === side && u.dict < 8000)) {
    const e = b.GetE(u.uid); if (!e) continue;
    o[u.dict] = Object.fromEntries(PROPS.map(p => { try { return [p, Math.round(N(e.GetCompProp().GetProp__World_EnumProp(b, p)) * 10) / 10]; } catch { return [p, null]; } }));
  }
  return o;
};
const rows = [];
for (const opp of opps) for (const seed of seeds) for (const left of [true, false]) {
  const B = JSON.parse(fs.readFileSync(opp)).side;
  const m = buildMatch({ tier: '30m', left: left ? A : B, right: left ? B : A });
  pf = []; casts = [];
  const [r] = await eng.run(m, [seed], { record: true });
  const res = r.result, ev = res.timeline.events;
  const side = !left; // the opponent is on the other side
  const w = res.units.find(u => u.self === side && u.dict > 8000);
  const wd = ev.find(e => e.k === 'dead' && e.uid === w.uid)?.t ?? null;
  const row = { opp: opp.split('/').pop(), seed, left, ms: res.ms, wyrmDead: wd };
  process.stderr.write('.');
  if (wd != null && wd < res.ms - 200) {
    const camp = left ? 2 : 1; // the opponent's camp id (1 = left)
    const art = (from, to) => { const o = {}; for (const p of pf) if (p.camp === camp && p.t >= from && p.t < to) { const k = `${p.id}${p.owner === w.uid ? '@wyrm' : ''}`; o[k] = (o[k] || 0) + 1; } return o; };
    row.artBefore = art(0, wd); row.artAfter = art(wd, res.ms);
    row.wyrmCastsAfter = casts.filter(c => c.uid === w.uid && c.t > wd).length;
    if (process.env.ART_ONLY) { rows.push(row); continue; }
    const f0 = Math.floor(wd / 40);
    row.before = await read(m, seed, f0 - 1, side); row.after = await read(m, seed, f0 + 2, side);
  }
  rows.push(row);
}
fs.writeFileSync(out, JSON.stringify(rows));
process.exit(0);
