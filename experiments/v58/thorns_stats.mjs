// Round v58: the tanks' start-of-battle stats with and without Thorns (checks the set lands: prop 711 +8, PDef +24%).
// Run from the repo root: node experiments/v58/thorns_stats.mjs
process.env.DT_EXPOSE_BATTLE = '1';
import fs from 'node:fs';
const { buildMatch, installHook } = await import('../../sim/scenario.mjs');
const { startEngine } = await import('../../sim/engine_host.mjs');
const PROPS = { armor: 62, reflect: 711, leech: 713, beHeal: 701 };
const TANKS = { 'p58--base': ['gaia','kotori-itsuka'], 'p58--both': ['gaia','kotori-itsuka'], 'h58--base': ['gaia'], 'h58--gaia': ['gaia'] };
const foe = JSON.parse(fs.readFileSync('teams-global/' + fs.readdirSync('teams-global').filter(f => f.endsWith('.json'))[0], 'utf8')).side;
const eng = await startEngine(); installHook();
for (const [fid, tanks] of Object.entries(TANKS)) {
  const side = JSON.parse(fs.readFileSync(`experiments/v58/teams/${fid}.json`, 'utf8')).side;
  const [r] = await eng.run(buildMatch({ tier: '30m', left: side, right: foe }), [0], { maxFrames: 4 });
  const a = globalThis.__dtBattle, num = globalThis.__dtNum;
  for (const tank of tanks) {
    const pos = side.heroes.find(h => h.hero === tank).pos;
    const u = r.result.units.find(u => u.self && u.formate === pos);
    const cp = a.GetE(u.uid).GetCompProp(), s = { tank, hp: u.hpMax };
    for (const [k, id] of Object.entries(PROPS)) s[k] = +num(cp.GetProp__World_EnumProp(a, id));
    console.log(fid, JSON.stringify(s));
  }
}
process.exit(0);
