#!/usr/bin/env node
// Projectile blocking in real battles: which enemy projectiles the interceptors destroy, and how many of each kind
// the enemy fired.
//   node sim/prj_block_probe.mjs [--tier 30m] [--seeds 1] [--out results/prj-block.json]
// Each interceptor team (Tohka, Caesar, Honoka, Pan Junbao) plays every team of the global field and the current TW
// field, both sides. Per enemy projectile id: created, destroyed by an interceptor (and by whom), tags.
// Needs DT_PRJ_HOOK (set here) for the hooks in sim/engine_host.mjs.
import fs from 'node:fs';

process.env.DT_PRJ_HOOK = '1';
const { startEngine } = await import('./engine_host.mjs');
const { buildMatch, installHook } = await import('./scenario.mjs');

const args = process.argv.slice(2);
const opt = (k, d) => { const i = args.indexOf(k); return i >= 0 ? args[i + 1] : d; };
const tier = opt('--tier', '30m'), seeds = +opt('--seeds', 1), out = opt('--out', 'results/prj-block.json');
const load = f => { const d = JSON.parse(fs.readFileSync(f, 'utf8')); return d.side || d; };
const dir = d => fs.readdirSync(d).filter(f => f.endsWith('.json')).map(f => [`${d}/${f}`, load(`${d}/${f}`)]);

// Pan Junbao isn't in any field team: put him in the global Dark for Ningrose (assassin, same slot).
const dark = load('teams-global/dark-global.json');
const panDark = { ...dark, heroes: dark.heroes.map(h => h.hero === 'ningrose' ? { hero: 'pan-junbao', pos: h.pos, order: h.order } : h) };
const BLOCKERS = [
  ['tohka', 4614, load('teams-global/blue-tohka.json')],
  ['caesar', 1605, load('teams-global/green-kurumi.json')],
  ['honoka', 2610, load('teams-tw-field-no-tohka/blue.json')],
  ['pan-junbao', 3601, panDark],
];
const OPPS = [...dir('teams-global'), ...dir('teams-tw-field-no-tohka')];

const eng = await startEngine(); installHook();
let created, destroyed, roleOf;
globalThis.__dtPrjNew = (w, p, row) => { created.push({ uid: p.UID ?? null, dict: row.id, role: p.createRoleUid, tags: [...row.prj_tags] }); };
globalThis.__dtPrjDestroy = (w, e, p) => {
  // e.propEntity is the projectile / halo whose logic runs the destroy (a projectile's own clean-up names itself)
  let by = 'other';
  try { const ent = w.GetE(e.propEntity); const cp = ent && ent.GetCompProjectile && ent.GetCompProjectile(); by = cp ? cp.dictId : 'nonprj'; } catch { by = 'err'; }
  destroyed.push({ uid: p.UID, dict: p.dictId, role: p.createRoleUid, by, self: e.propEntity === p.UID, tags: [...row(p)] });
};
function row(p) { const t = []; for (const x of [1, 2]) if (p.prjTags.Contains__i(x)) t.push(x); return t; }

const agg = {};   // blocker -> projectile dict -> { created, destroyed, tags }
const battles = [];
for (const [bname, bhero, bside] of BLOCKERS) {
  agg[bname] = {};
  for (const [of, oside] of OPPS) {
    if (JSON.stringify(oside) === JSON.stringify(bside)) continue;
    for (let seed = 0; seed < seeds; seed++) for (const left of [true, false]) {
      created = []; destroyed = [];
      const m = buildMatch({ tier, left: left ? bside : oside, right: left ? oside : bside });
      const [r] = await eng.run(m, [seed]);
      const units = r.result.units;                       // { uid, hero, self (left side) }
      const side = new Map(units.map(u => [u.uid, u.self === left ? 'own' : 'enemy']));
      const hero = new Map(units.map(u => [u.uid, u.hero]));
      const blockerUids = new Set(units.filter(u => u.hero === bhero && u.self === left).map(u => u.uid));
      let n = 0;
      const INTERCEPT = new Set([46145303, 16052303, 26102303, 'nonprj']);
      const seenUid = new Set();
      for (const c of created) {
        if (side.get(c.role) !== 'enemy') continue;
        const a = agg[bname][c.dict] ??= { created: 0, destroyed: 0, tags: c.tags, hero: hero.get(c.role) };
        a.created++;
      }
      for (const d of destroyed) {
        if (side.get(d.role) !== 'enemy') continue;     // own clean-ups (e.g. Caesar removing his own shield)
        if (d.self || seenUid.has(d.uid)) continue;      // a projectile ending itself; one count per projectile
        seenUid.add(d.uid);
        const a = agg[bname][d.dict] ??= { created: 0, destroyed: 0, tags: d.tags, hero: hero.get(d.role) };
        a.destroyed++; n++;
        a.by ??= {}; a.by[d.by] = (a.by[d.by] || 0) + 1;
      }
      battles.push({ blocker: bname, opp: of, seed, left, destroyed: n });
      process.stderr.write(`${bname} vs ${of} seed ${seed} ${left ? 'L' : 'R'}: ${n} destroyed\n`);
    }
  }
}
fs.writeFileSync(out, JSON.stringify({ tier, seeds, agg, battles }, null, 1));
console.log('wrote', out);
process.exit(0);
