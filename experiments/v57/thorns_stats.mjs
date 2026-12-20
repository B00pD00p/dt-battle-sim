// Round v57: the tank's start-of-battle stats with and without Thorns (checks the set lands: prop 711 +8, PDef +24%).
// Run from the repo root: node experiments/v57/thorns_stats.mjs
process.env.DT_EXPOSE_BATTLE = '1';
import fs from 'node:fs';
const { buildMatch, installHook } = await import('../../sim/scenario.mjs');
const { startEngine } = await import('../../sim/engine_host.mjs');
const PROPS = { armor: 62, reflect: 711, leech: 713, beHeal: 701 };
const TANKS = { d57: 'pompey', g57: 'pompey', o57: 'kotori-itsuka' };
const foe = JSON.parse(fs.readFileSync('teams-global/' + fs.readdirSync('teams-global').filter(f => f.endsWith('.json'))[0], 'utf8')).side;
const eng = await startEngine(); installHook();
for (const [p, tank] of Object.entries(TANKS)) {
  for (const v of ['base', 'thorns']) {
    const side = JSON.parse(fs.readFileSync(`experiments/v57/teams/${p}--${v}.json`, 'utf8')).side;
    const m = buildMatch({ tier: '30m', left: side, right: foe });
    const h = m.left ? null : null;
    const [r] = await eng.run(m, [0], { maxFrames: 4 });
    const a = globalThis.__dtBattle, num = globalThis.__dtNum;
    const pos = side.heroes.find(h => h.hero === tank).pos;
    const u = r.result.units.find(u => u.self && u.formate === pos);
    const cp = a.GetE(u.uid).GetCompProp(), s = { hero: u.hero, hp: u.hpMax };
    for (const [k, id] of Object.entries(PROPS)) s[k] = +num(cp.GetProp__World_EnumProp(a, id));
    console.log(p, v, JSON.stringify(s));
  }
}
process.exit(0);
