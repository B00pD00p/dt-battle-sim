// Round v56: start-of-battle stats of each global team's heroes with relics none / low / mid / high (30M, vs global
// Green without relics). Prints Max HP / ATK / PDef / MDef change vs none per hero, and checks the enemy is unchanged.
// Run from the repo root: node experiments/v56/relic_stats.mjs [team ...]   (default: blue-tohka green-kurumi)
process.env.DT_EXPOSE_BATTLE = '1';
import fs from 'node:fs';
const { buildMatch, installHook } = await import('../../sim/scenario.mjs');
const { startEngine } = await import('../../sim/engine_host.mjs');
const { heroSlug } = await import('../../sim/catalog.mjs').catch(() => ({}));
const opp = JSON.parse(fs.readFileSync('teams-global/green-kurumi.json', 'utf8')).side;
const eng = await startEngine(); installHook();
const P = { hp: 2, atk: 61, pdef: 62, mdef: 63 };
async function stats(side) {
  const [r] = await eng.run(buildMatch({ tier: '30m', left: side, right: opp }), [0], { maxFrames: 4 });
  const a = globalThis.__dtBattle, num = globalThis.__dtNum, out = {};
  for (const u of r.result.units) {
    if (u.formate === 9) continue;
    const cp = a.GetE(u.uid).GetCompProp();
    out[(u.self ? 'L' : 'R') + u.hero] = Object.fromEntries(Object.entries(P).map(([k, id]) => [k, +num(cp.GetProp__World_EnumProp(a, id))]));
  }
  return out;
}
const teams = process.argv.slice(2).length ? process.argv.slice(2) : ['blue-tohka', 'green-kurumi'];
for (const t of teams) {
  const f = l => JSON.parse(fs.readFileSync(`experiments/v56/teams/v56-${t}--${l === 'none' ? 'base' : l}.json`, 'utf8')).side;
  const base = await stats(f('none'));
  console.log(`== ${t} (change vs no relics: Max HP / ATK / PDef / MDef)`);
  for (const l of ['low', 'mid', 'high']) {
    const s = await stats(f(l));
    const row = Object.keys(s).map(k => {
      const d = Object.keys(P).map(p => (100 * (s[k][p] / base[k][p] - 1)).toFixed(1)).join('/');
      return `${k}:${d}`;
    });
    console.log(l.padEnd(5), row.filter(x => x.startsWith('L')).join('  '));
    const enemyMoved = row.filter(x => x.startsWith('R') && !/^R\d+:(-?0\.0\/){3}-?0\.0$/.test(x));
    if (enemyMoved.length) console.log('      enemy changed!', enemyMoved.join(' '));
  }
}
process.exit(0);
