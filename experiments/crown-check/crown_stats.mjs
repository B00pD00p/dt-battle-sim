// Dragon Crown check (2026-12-18): start-of-battle stats with the max Crown (engine max preset: core 100, every
// faction 50) vs systems.crown = false, for the global Blue Tohka vs global Green at 30M. Prints each unit's Max HP and
// ATK change and the wyrm's. Run from the repo root: node experiments/crown-check/crown_stats.mjs
process.env.DT_EXPOSE_BATTLE = '1';
import fs from 'node:fs';
const { buildMatch, installHook } = await import('../../sim/scenario.mjs');
const { startEngine } = await import('../../sim/engine_host.mjs');
const blue = JSON.parse(fs.readFileSync('teams-global/blue-tohka.json', 'utf8')).side;
const green = JSON.parse(fs.readFileSync('teams-global/green-kurumi.json', 'utf8')).side;
const eng = await startEngine(); installHook();
async function stats(crown) {
  const left = { ...blue, systems: { ...(blue.systems || {}), crown } };  // true = the engine's max Crown, false = none
  const [r] = await eng.run(buildMatch({ tier: '30m', left, right: green }), [0], { maxFrames: 4 });
  const a = globalThis.__dtBattle, num = globalThis.__dtNum, out = {};
  for (const u of r.result.units) {
    if (!u.self) continue;
    const cp = a.GetE(u.uid).GetCompProp();
    const p = id => +num(cp.GetProp__World_EnumProp(a, id));
    out[u.formate === 9 ? 'wyrm' : u.hero] = { hp: p(2), atk: p(61), armor: p(62), p110: p(110), p310: p(310), p320: p(320) };
  }
  return out;
}
const on = await stats(true), off = await stats(false);
for (const k of Object.keys(on)) {
  const a = on[k], b = off[k], pc = (x, y) => (100 * (x / y - 1)).toFixed(1) + '%';
  console.log(String(k).padEnd(6), 'MaxHP', (a.hp / 1e6).toFixed(2) + 'M vs', (b.hp / 1e6).toFixed(2) + 'M', pc(a.hp, b.hp),
    '| ATK', pc(a.atk, b.atk), '| Armor', pc(a.armor, b.armor), '| 110', a.p110.toFixed(1), b.p110.toFixed(1), '| 310', a.p310.toFixed(1), b.p310.toFixed(1), '| 320', a.p320, b.p320);
}
process.exit(0);
