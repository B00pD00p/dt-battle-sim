// Round v56: real stat gain of two relic picks for the 9 slots, at grade / star levels, on the global Blue and Green
// heroes at 30M (start of battle, change vs no relics). "second" = the UR relics in the second % pools (110 / 310 /
// 410 / 510; the pick round v56's battles used); "first" = the UR relics in the first % pools (102 / 302 / 402 / 502).
// Run from the repo root: node experiments/v56/relic_pick_stats.mjs
process.env.DT_EXPOSE_BATTLE = '1';
import fs from 'node:fs';
const { buildMatch, installHook } = await import('../../sim/scenario.mjs');
const { startEngine } = await import('../../sim/engine_host.mjs');
const eng = await startEngine(); installHook();
const PICKS = { second: [830551, 830452, 830453, 830454, 830455, 830456, 830457, 830458, 830459],
                first: [830151, 830152, 830153, 830254, 830155, 830156, 830157, 830158, 830159] };
const LEVELS = [[1, 0], [1, 3], [5, 3], [1, 7], [10, 7]];
const rooms = (ids, g, s) => ({ RoomList: [{ SlotsList: [1, 2, 3, 4].map(t => ({ SlotType: t, Grade: g })), ArtifactsList: ids.map(a => ({ ArtifactId: a, ArtifactStar: s })) }] });
const P = { hp: 2, atk: 61, pdef: 62, mdef: 63 };
const opp = JSON.parse(fs.readFileSync('teams-global/red-poseidon.json', 'utf8')).side;
async function stats(side) {
  const [r] = await eng.run(buildMatch({ tier: '30m', left: side, right: opp }), [0], { maxFrames: 4 });
  const a = globalThis.__dtBattle, num = globalThis.__dtNum, out = [];
  for (const u of r.result.units) if (u.self && u.formate !== 9) { const cp = a.GetE(u.uid).GetCompProp(); out.push(Object.fromEntries(Object.entries(P).map(([k, id]) => [k, +num(cp.GetProp__World_EnumProp(a, id))]))); }
  return out;
}
for (const team of ['blue-tohka', 'green-kurumi']) {
  const side = JSON.parse(fs.readFileSync(`teams-global/${team}.json`, 'utf8')).side;
  const base = await stats(side);
  console.log(`== ${team}: average change over the 6 heroes (HP / ATK / PDef / MDef)`);
  for (const [pick, ids] of Object.entries(PICKS)) for (const [g, s] of LEVELS) {
    const st = await stats({ ...side, account: { ...(side.account || {}), patch: { Rooms: rooms(ids, g, s) } } });
    const avg = k => (100 * st.reduce((t, u, i) => t + u[k] / base[i][k] - 1, 0) / st.length).toFixed(1);
    console.log(`${pick.padEnd(7)} grade ${String(g).padStart(2)} star ${s}: ${Object.keys(P).map(avg).join(' / ')}`);
  }
}
process.exit(0);
