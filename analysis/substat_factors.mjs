// Per-line stat gains (HP, Armor, Magic Resist) for every unit of the teams in teams/ at the 30m tier, plus the
// start-of-battle stats the EHP estimate needs. Run from the repo root: node analysis/substat_factors.mjs
// Writes results/substat-factors-30m.json (read by analysis/substat_ehp.mjs).
process.env.DT_EXPOSE_BATTLE = '1';
import fsx from 'node:fs'; fsx.mkdirSync('results', { recursive: true });

const { startEngine } = await import('../sim/engine_host.mjs');
const { buildMatch, installHook } = await import('../sim/scenario.mjs');
import fs from 'node:fs';
const ids = JSON.parse(fs.readFileSync(new URL('../local/heroes.json', import.meta.url)));
const eng = await startEngine(); installHook();
const P = {hp:2, def:62, mdef:63, crit:66, cres:67, blk:70, brk:71, cresA:602, blkA:621, cdmg:603, cdmgB:607, defct:623, pen:64, ign:430, hpPct:302};
const T = 'teams/';
const out = {};
for (const f of fs.readdirSync(T).filter(f=>f.endsWith('.json'))) {
  const team = f.replace('.json','');
  async function dump(lines) {
    const L = JSON.parse(fs.readFileSync(T+f));
    if (lines) L.side.heroes.forEach(h => h.lines = lines);
    const [r] = await eng.run(buildMatch({ tier: '30m', left: L.side, right: L.side }), [0], { maxFrames: 2 });
    const a = globalThis.__dtBattle, Da = globalThis.__dtNum; const o = {};
    for (const u of r.result.units) { if (!u.self || u.formate===9) continue;
      const cp = a.GetE(u.uid).GetCompProp(); o[ids[u.hero]] = Object.fromEntries(Object.entries(P).map(([k,id]) => [k, Da(cp.GetProp__World_EnumProp(a,id))])); }
    return o;
  }
  const b = await dump(null), h = await dump({hp:1}), p = await dump({pdef:1}), m = await dump({mdef:1});
  for (const k of Object.keys(b)) out[`${team}|${k}`] = { ...b[k], hpGain: h[k].hp/b[k].hp-1, defGain: p[k].def/b[k].def-1, mdefGain: m[k].mdef/b[k].mdef-1 };
}
fs.writeFileSync('results/substat-factors-30m.json', JSON.stringify(out, null, 1));
for (const [k,v] of Object.entries(out)) console.log(k.padEnd(36), (v.hpGain*100).toFixed(2), (v.defGain*100).toFixed(2), (v.mdefGain*100).toFixed(2), 'cdmg', v.cdmg, v.cdmgB, 'defct', v.defct, 'pen', v.pen, 'ign', v.ign);
process.exit(0);
