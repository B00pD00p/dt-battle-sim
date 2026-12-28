// When Kotori's first Rondo starts and its slam lands, by Haste / Attack Speed substat lines on her (4.8 s battles).
//   DT_TIMING_HOOKS=1 DT_HIT_HOOK=1 DT_EXPOSE_BATTLE=1 node experiments/v59/first_cast.mjs
import { startEngine } from '../../sim/engine_host.mjs';
import { buildMatch, installHook } from '../../sim/scenario.mjs';
import { loadTeams } from '../../sim/league.mjs';
const eng = await startEngine(); installHook();
let c = [], sl = [], prop = null;
globalThis.__dtCast = (w, sk, id) => { if (id === 16103001) { c.push(w.Time.Now); const e = w.GetE(w.GetE(sk).GetCompASkill().OwnerUid); prop = [730, 151].map(p => e.GetCompProp().GetProp__World_EnumProp(w, p)); } };
globalThis.__dtHit = (w, q, t, a) => { if (a === 16103305) sl.push(w.Time.Now); };
const base = loadTeams('experiments/v57/teams/o57--base.json')[0], field = loadTeams('teams-global').filter(t => ['blue-tohka', 'xw-carry', 'green-kurumi'].includes(t.id));
const spec = [{}, ...[6, 12, 14, 15, 16, 17, 18, 19, 20, 21, 24, 28, 33].map(haste => ({ haste })), ...[2, 4, 6].map(as => ({ as })), { as: 6, haste: 14 }];
const gear = [null, { armor: 'Haste' }, { armor: 'Haste', accessory: 'Eagle Warrior Portrait' }, { armor: 'Attack Speed' }];
for (const g of gear) for (const lines of g ? [{}, { haste: 6 }, { as: 6 }] : spec) {
  const side = structuredClone(base.side); const k = side.heroes.find(h => h.hero === 'kotori-itsuka'); k.lines = lines; if (g) k.gear = { ...k.gear, ...g };
  const F = [], S = [];
  for (const o of field) { const m = buildMatch({ tier: '30m', left: side, right: o.side });
    for (let s = 0; s < 6; s++) { c = []; sl = []; await eng.run(m, [s], { maxFrames: 130 }); F.push(c[0] ?? 9999); S.push(sl[0] && c[0] ? sl[0] - c[0] : null); } }
  const N = globalThis.__dtNum; F.sort((a, b) => a - b); const w = S.filter(Boolean).sort((a, b) => a - b);
  console.log(JSON.stringify(g ?? {}), JSON.stringify(lines), 'Haste', N(prop[0]), 'AS%', N(prop[1]), '| first cast median', F[F.length >> 1], 'range', F[0], F.at(-1), 'share < 2.3 s', F.filter(x => x < 2300).length + '/' + F.length, '| slam after', w[w.length >> 1], 'slams', w.length);
}
process.exit(0);
