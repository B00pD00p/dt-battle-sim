// What makes Zeus's Overdrive miss the enemy wyrm, and what happens between his Overdrives.
// For every Overdrive of the Light side's Zeus: where the blasts centre (the enemy team's average position at cast start),
// the enemy wyrm's distance from it, each enemy unit's position at cast start, whether the blasts hit the wyrm and how
// hard; plus control buffs on Zeus, Darkmoon on the wyrm, heals on the wyrm, wyrm / Zeus deaths and the result.
// Run from the repo root:
//   node experiments/zeus-counter/zeus_counter_probe.mjs LIGHT.json OUT.json OPP.json [...]   (SEEDS=0,1; TIER=30m;
//   LIGHT_POWER=13000000 for a stronger Light side; EXTRA_CASTS=67013001,... to time other casts)
import fs from 'node:fs';
process.env.DT_TIMING_HOOKS = '1';
const { startEngine } = await import('../../sim/engine_host.mjs');
const { buildMatch, installHook } = await import('../../sim/scenario.mjs');
const { catalog } = await import('../../sim/catalog.mjs');
const hn = Object.fromEntries(catalog().DF.heroes.map(h => [h.id, h.slug]));
const [fa, out, ...opps] = process.argv.slice(2);
const seeds = (process.env.SEEDS || '0,1').split(',').map(Number), tier = process.env.TIER || '30m';
const A = JSON.parse(fs.readFileSync(fa)).side;
if (process.env.LIGHT_POWER) A.power = Number(process.env.LIGHT_POWER); // the Light side's CP (arena CP scaling, formula 901); default 10M
const EXTRA = new Set((process.env.EXTRA_CASTS || '').split(',').filter(Boolean).map(Number)); // more cast ids to time (any side)
const eng = await startEngine(); installHook();
const S = 4096, ZEUS_OD = 67032001, BLAST_FACTOR = 67032203;
let casts, blasts, buffs, lightCamp, extra;
const snap = w => { const o = {}; for (let u = 1; u < 900; u++) { const E = w.GetE(u); const p = E?.GetCompPosition?.(); const inf = E?.GetCompEntityInfo?.(); if (!p || !inf) continue; o[u] = { x: p.pos.x / S, y: p.pos.y / S, camp: inf.campId, et: inf.EntityType }; } return o; };
globalThis.__dtCast = (w, uid, id) => {
  if (EXTRA.has(id)) extra.push({ t: w.Time.Now, id, camp: w.GetE(uid)?.GetCompEntityInfo?.()?.campId });
  if (id !== ZEUS_OD) return;
  const camp = w.GetE(uid)?.GetCompEntityInfo?.()?.campId; if (camp !== lightCamp) return;
  casts.push({ t: w.Time.Now, pos: snap(w) });
};
globalThis.__dtAFactor = (w, f) => {
  if (f._id !== BLAST_FACTOR) return;
  const ctx = f.Root.Root.Context(); const TE = w.GetE(ctx.TargetUid); const ro = TE?.GetCompRoleOwner?.();
  const rids = ro ? [...Array(ro.RoleUids.Count).keys()].map(k => ro.RoleUids.get_Item(k)) : [];
  blasts.push({ t: w.Time.Now, tp: { x: ctx.TargetPos.x / S, y: ctx.TargetPos.y / S }, team: ctx.TargetUid, rids, pos: snap(w) });
};
globalThis.__dtBuffAdd = (w, e, b) => {
  if (b.gain_debuff === 8 || b.id === 121 || b.id === 57022301 || b.id === 76142202 || String(b.id).startsWith('6603932'))
    buffs.push({ t: w.Time.Now, tar: e.UID, id: b.id, cat: b.gain_debuff });
};
const rows = [];
for (const opp of opps) for (const seed of seeds) for (const left of [true, false]) {
  casts = []; blasts = []; buffs = []; extra = []; lightCamp = left ? 1 : 2;
  const B = JSON.parse(fs.readFileSync(opp)).side;
  const [r] = await eng.run(buildMatch({ tier, left: left ? A : B, right: left ? B : A }), [seed], { record: true });
  const res = r.result, ev = res.timeline.events;
  const U = Object.fromEntries(res.units.map(u => [u.uid, u]));
  const name = uid => { const x = U[uid]; return !x ? `summon${uid}` : x.dict > 8000 ? 'WYRM' : hn[x.dict] || x.dict; };
  const z = res.units.find(u => u.self === left && u.dict === 6703), w = res.units.find(u => u.self !== left && u.dict > 8000);
  const dead = {}; for (const e of ev) if (e.k === 'dead') dead[e.uid] ??= e.t;
  const ods = casts.map(c => {
    const bl = blasts.find(b => b.t > c.t && b.t < c.t + 2600);
    const wp = c.pos[w.uid];
    const roster = (bl?.rids || []).filter(u => !(dead[u] <= c.t)).map(u => ({ n: name(u), x: +(c.pos[u]?.x ?? NaN).toFixed(2), y: +(c.pos[u]?.y ?? NaN).toFixed(2) }));
    const zh = ev.filter(e => e.k === 'hit' && e.src === z.uid && e.tar === w.uid && e.t >= c.t + 2000 && e.t <= c.t + 3300 && e.v < 0);
    return { t: c.t, tp: bl?.tp, wyrm: wp && { x: +wp.x.toFixed(2), y: +wp.y.toFixed(2) }, dist: bl && wp ? +Math.hypot(wp.x - bl.tp.x, wp.y - bl.tp.y).toFixed(2) : null,
      wyrmAtBlast: bl?.pos?.[w.uid] && { x: +bl.pos[w.uid].x.toFixed(2), y: +bl.pos[w.uid].y.toFixed(2), dist: +Math.hypot(bl.pos[w.uid].x - bl.tp.x, bl.pos[w.uid].y - bl.tp.y).toFixed(2), t: bl.t },
      roster, wyrmHits: zh.length, wyrmDmg: -zh.reduce((a, e) => a + e.v, 0), wyrmAlive: !(dead[w.uid] <= c.t) };
  });
  const healsOnWyrm = ev.filter(e => e.k === 'hit' && e.tar === w.uid && e.v > 0).map(e => ({ t: e.t, v: e.v, src: name(e.src) }));
  rows.push({ opp: opp.split('/').pop(), seed, left, light: fa.split('/').pop(), lightPower: A.power ?? null, extraCasts: extra, win: left ? res.win : !res.win, ms: res.ms, timeUp: res.timeUp,
    wyrmMax: w.hpMax, wyrmDead: dead[w.uid] ?? null, zeusDead: dead[z.uid] ?? null, ods,
    zeusControl: buffs.filter(b => b.tar === z.uid && b.cat === 8).map(b => ({ t: b.t, id: b.id })),
    zeusCostUp: buffs.filter(b => b.tar === z.uid && b.id === 121).map(b => b.t),
    wyrmDarkmoon: buffs.filter(b => b.tar === w.uid && b.id === 57022301).map(b => b.t),
    wyrmCauldron: buffs.filter(b => b.tar === w.uid && b.id === 76142202).map(b => b.t),
    mjolnirStuns: buffs.filter(b => b.id === 76011203).map(b => ({ t: b.t, n: name(b.tar) })), // Mjolnir's stun on an Overdrive caster
    healsOnWyrm: healsOnWyrm.length, healOnWyrm: healsOnWyrm.reduce((a, e) => a + e.v, 0),
    healBy: Object.entries(healsOnWyrm.reduce((o, e) => (o[e.src] = (o[e.src] || 0) + e.v, o), {})).map(([k, v]) => [k, Math.round(v)]),
    zeusDmgTotal: -ev.filter(e => e.k === 'hit' && e.src === z.uid && e.v < 0 && U[e.tar]?.self !== left).reduce((a, e) => a + e.v, 0),
    lightDmgTotal: -ev.filter(e => e.k === 'hit' && U[e.src]?.self === left && e.v < 0 && U[e.tar]?.self !== left).reduce((a, e) => a + e.v, 0) });
  process.stderr.write('.');
}
fs.writeFileSync(out, JSON.stringify(rows));
process.exit(0);
