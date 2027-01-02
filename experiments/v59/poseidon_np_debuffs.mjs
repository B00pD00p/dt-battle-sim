// Elemental debuffs Poseidon applies to enemy heroes, NP on vs off: DT_TIMING_HOOKS=1 DT_EXPOSE_BATTLE=1 node experiments/v59/poseidon_np_debuffs.mjs <team.json> <seeds>
import fs from 'node:fs';
import { startEngine } from '../../sim/engine_host.mjs';
import { buildMatch, installHook } from '../../sim/scenario.mjs';
import { loadTeams } from '../../sim/league.mjs';
import { summarize } from '../../sim/run.mjs';
const [file, seeds] = process.argv.slice(2);
const eng = await startEngine(); installHook(); let B = [];
globalThis.__dtBuffAdd = (w, e, b, t) => { if ([4, 5, 6, 7, 8, 9].includes(+b.id)) B.push([w.Time.Now, +b.id, t?.createRoleUid, e.UID]); };
const a = loadTeams(file)[0], field = loadTeams('teams-global');
for (const np of [0, 1]) {
  const T = {}; let n = 0, win = 0, sec = 0, tot = 0, hit = 0, src = 0;
  for (const o of field) { if (o.id === a.id) continue; for (let s = 0; s < +seeds; s++) for (const left of [1, 0]) {
    const side = structuredClone(a.side), p = side.heroes.find(h => h.hero === 'poseidon'); if (np) p.npOut = true; else p.noNp = true;
    B = []; const [r] = await eng.run(buildMatch({ tier: '30m', left: left ? side : o.side, right: left ? o.side : side }), [s]);
    const U = r.result.units, me = U.find(u => u.hero === 6701 && u.self === !!left), foe = new Set(U.filter(u => u.self !== !!left && u.formate !== 9).map(u => u.uid));
    const S = summarize(r.result), ku = S.units.find(u => u.hero === 6701 && (u.side === 'left') === !!left); n++; win += left ? !!S.win : !S.win; sec += (ku.fellAt ?? S.ms) / 1000;
    const m = B.filter(b => b[2] === me.uid && foe.has(b[3])); src += B.filter(b => b[2] == null).length; for (const b of m) T[b[1]] = (T[b[1]] || 0) + 1; tot += m.length; hit += new Set(m.map(b => b[3])).size;
  } }
  console.log(a.id, np ? 'NP ' : 'off', 'battles', n, 'per battle', (tot / n).toFixed(1), JSON.stringify(Object.fromEntries(Object.entries(T).map(([k, v]) => [k, +(v / n).toFixed(1)]))), 'per min alive', (60 * tot / sec).toFixed(1), 'heroes touched', (hit / n).toFixed(1), 'alive s', (sec / n).toFixed(1), 'win', win, 'nosrc', src);
}
process.exit(0);
