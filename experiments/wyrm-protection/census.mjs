// Run from the repo root: node experiments/wyrm-protection/census.mjs PART PARTS OUT.json (two parts in parallel, ~6 min).
// Census: which units put buffs / heals on their own team's wyrm. Host = user's Blue Tohka (server tw: all NPs on),
// one unit swapped in by class; opponent global Green at 3x power so the wyrm takes damage. Seeds 0 (attack), 1 (defend).
import fs from 'node:fs';
import { startEngine } from '../../sim/engine_host.mjs';
import { buildMatch, installHook } from '../../sim/scenario.mjs';
import { catalog } from '../../sim/catalog.mjs';
const [part, parts, out] = process.argv.slice(2).map((x,i)=>i<2?Number(x):x);
const host = JSON.parse(fs.readFileSync('experiments/v49/blue/b49--aether+frenzy.json')).side;
const opp = { ...JSON.parse(fs.readFileSync('teams-global/green-kurumi.json')).side, power: 30000000 };
const C = catalog(); const heroes = C.DF.heroes.filter((h,i)=>i%parts===part);
const SLOT = {1:1, 4:4, 3:4, 5:6, 6:6, 2:7}; // post -> host pos to replace
const eng = await startEngine(); installHook();
let ev = [];
globalThis.__dtBuffAdd = (w, e, b, t) => ev.push({ t: w.Time.Now, tar: e.UID, src: t.createRoleUid, buff: b.id, cat: b.gain_debuff });
const rows = [];
for (const h of heroes) {
  const side = JSON.parse(JSON.stringify(host)); side.server = 'tw';
  const pos = SLOT[h.post];
  if (!side.heroes.some(x => x.hero === h.slug)) {
    const i = side.heroes.findIndex(x => x.pos === pos);
    side.heroes[i] = { hero: h.slug, pos, order: side.heroes[i].order };
  }
  for (const s of [0, 1]) {
    ev = [];
    const left = s === 0;
    let r;
    try { [r] = await eng.run(buildMatch({ tier: '30m', left: left ? side : opp, right: left ? opp : side }), [s], { record: true }); }
    catch (e) { rows.push({ hero: h.slug, seed: s, error: String(e).slice(0, 200) }); continue; }
    const res = r.result, evs = res.timeline.events;
    const me = res.units.filter(u => u.self === left), dict = Object.fromEntries(res.units.map(u => [u.uid, u.dict]));
    const w = me.find(u => u.dict > 8000), mine = new Set(me.map(u => u.uid));
    const dead = evs.find(e => e.k === 'dead' && e.uid === w.uid);
    const buffs = ev.filter(e => e.tar === w.uid && mine.has(e.src)).map(e => ({ src: dict[e.src], buff: e.buff, cat: e.cat, t: e.t }));
    const heals = {}; let dmg = 0;
    for (const e of evs) if (e.k === 'hit' && e.tar === w.uid) { if (e.dmgType === 4) heals[dict[e.src]] = (heals[dict[e.src]] || 0) + e.v; else if (e.v < 0) dmg -= e.v; }
    rows.push({ hero: h.slug, id: h.id, post: h.post, seed: s, ms: res.ms, wyrmDead: dead ? dead.t : null, wyrmHp: w.hpMax, dmg, heals, buffs });
  }
  process.stderr.write(`\r${part}: ${rows.length / 2}/${heroes.length}`);
}
fs.writeFileSync(out, JSON.stringify(rows));
process.exit(0);
