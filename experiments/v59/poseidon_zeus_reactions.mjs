// Chill / Shock reactions in TW Light (Zeus + Poseidon), Poseidon's NP on vs off.
import { startEngine } from '../../sim/engine_host.mjs';
import { buildMatch, installHook } from '../../sim/scenario.mjs';
import { loadTeams } from '../../sim/league.mjs';
import { summarize } from '../../sim/run.mjs';
const [tag, np, seeds, fieldDir] = process.argv.slice(2);
const eng = await startEngine(); installHook(); const a = loadTeams('teams-tw-field/light.json')[0]; let B = [], H = {};
globalThis.__dtBuffAdd = (w, e, b, t) => { if ([4, 5, 6, 7, 8, 9].includes(+b.id)) B.push([+b.id, t?.createRoleUid, e.UID]); };
globalThis.__dtHit = (w, q, t, act, v) => { if ([4, 72, 75, 82, 85, 92, 95].includes(act)) (H[act] ??= []).push([t, Math.abs(Number(v)), v]); };
const C = {}, RD = {}; let n = 0, win = 0, mg = 0, ms = 0; const dm = {}; let team = 0;
for (const o of loadTeams(fieldDir)) { if (o.id === a.id || /light/.test(o.id)) continue; for (let s = 0; s < +seeds; s++) for (const left of [1, 0]) {
  const side = structuredClone(a.side); if (!+np) side.heroes.find(h => h.hero === 'poseidon').noNp = true; B = []; H = {};
  const [r] = await eng.run(buildMatch({ tier: '30m', left: left ? side : o.side, right: left ? o.side : side }), [s]); const S = summarize(r.result), N = globalThis.__dtNum, U = r.result.units;
  const nm = Object.fromEntries(U.map(u => [u.uid, u.hero])), foe = new Set(U.filter(u => u.self !== !!left).map(u => u.uid));
  for (const [id, src, tar] of B) if (foe.has(tar)) { const k = ({ 4: 'Ignite', 5: 'Chill', 6: 'Shock', 7: 'Ign+Shock', 8: 'Chill+Ign', 9: 'Chill+Shock' })[id] + '<' + (nm[src] ?? src); C[k] = (C[k] || 0) + 1; }
  for (const act in H) for (const [tar, , v] of H[act]) if (foe.has(tar)) { let x; try { x = Math.abs(N(v)); } catch { x = 0; } RD[act] = (RD[act] || 0) + x; }
  n++; win += left ? !!S.win : !S.win; mg += left ? S.margin : -S.margin; ms += S.ms;
  for (const u of S.units.filter(u => (u.side === 'left') === !!left)) { dm[u.hero] = (dm[u.hero] || 0) + u.dmg; team += u.dmg; } } }
console.log(fieldDir, tag, 'n', n, 'win', win, 'margin', (mg / n).toFixed(2), 's', (ms / n / 1e3).toFixed(1), 'team', (team / n / 1e6).toFixed(0) + 'M Zeus', (dm[6703] / n / 1e6).toFixed(0) + 'M Poseidon', (dm[6701] / n / 1e6).toFixed(0) + 'M\n  ', JSON.stringify(Object.fromEntries(Object.entries(C).map(([k, v]) => [k, +(v / n).toFixed(1)]))), 'reaction dmg/battle M', JSON.stringify(Object.fromEntries(Object.entries(RD).map(([k, v]) => [k, +(v / n / 1e6).toFixed(1)]))));
process.exit(0);
