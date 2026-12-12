// Round v37 (copied from experiments/v29/xw_stats.mjs): Kurumi's start-of-battle stats per variant (XW = Kurumi here, tohka = Lilith) (and Tohka's, for the team-wide inlays), against Green at 30M.
// Shows what each change does to the numbers before the battles say what it does to the fight, and flags variants
// that change nothing at battle start (an effect that triggers later, or one that doesn't load).
// Run from the repo root: node experiments/v37/xw_stats.mjs
process.env.DT_EXPOSE_BATTLE = '1';  // set before the engine loads (dynamic imports below)
import fs from 'node:fs';
import path from 'node:path';
const { buildMatch, installHook } = await import('../../sim/scenario.mjs');
const { startEngine } = await import('../../sim/engine_host.mjs');

const ROOT = 'experiments/v38';
const XW = 5611, TOHKA = 3608;
// engine prop ids (sim/selftest.mjs PROPS, docs/mechanics-notes.md): hpMax is read off the unit
const PROPS = { atk: 61, armor: 62, mres: 63, crit: 66, critRes: 67, dodge: 68, block: 70, as: 151, dmgRed: 901, physImm: 904, magImm: 905, hpPct: 320, beHeal: 701, reflect: 711, leech: 713, shieldEff: 722 };
const green = JSON.parse(fs.readFileSync('teams-global/green-kurumi.json', 'utf8')).side;
const eng = await startEngine(); installHook();

async function stats(side) {
  const [r] = await eng.run(buildMatch({ tier: '30m', left: side, right: green }), [0], { maxFrames: 4 })  // 160 ms: the auras and site-entry buffs have landed (80 ms is too early);
  const a = globalThis.__dtBattle, num = globalThis.__dtNum, out = {};
  for (const u of r.result.units) {
    if (!u.self || u.formate === 9 || (u.hero !== XW && u.hero !== TOHKA)) continue;
    const cp = a.GetE(u.uid).GetCompProp();
    const s = { hp: u.hpMax };
    for (const [k, id] of Object.entries(PROPS)) s[k] = +num(cp.GetProp__World_EnumProp(a, id));
    out[u.hero === XW ? 'xw' : 'tohka'] = s;
  }
  return out;
}

const fmt = (v, b, k) => {
  if (k === 'hp' || k === 'atk' || k === 'armor' || k === 'mres') {
    const p = b ? 100 * (v / b - 1) : 0;
    return Math.abs(p) < 0.05 ? '.' : `${p > 0 ? '+' : ''}${p.toFixed(1)}%`;
  }
  const dlt = v - b;
  return Math.abs(dlt) < 0.05 ? '.' : `${dlt > 0 ? '+' : ''}${+dlt.toFixed(1)}`;
};
const folders = process.argv.slice(2).length ? process.argv.slice(2) : ['teams'];
for (const f of folders) {
  const dir = path.join(ROOT, f);
  const files = fs.readdirSync(dir).filter(x => x.endsWith('.json')).sort((a, b) => (b.includes('--base') - a.includes('--base')) || a.localeCompare(b));
  let base;
  console.log(`\n== ${f} (Kurumi; change vs the first row; HP / ATK / Armor / MRes in %, the rest in points${f === 'inlay' ? '; Tohka shown for team-wide stats' : ''})`);
  const keys = ['hp', ...Object.keys(PROPS)];
  console.log('variant'.padEnd(34) + keys.map(k => k.padStart(9)).join(''));
  for (const file of files) {
    const t = JSON.parse(fs.readFileSync(path.join(dir, file), 'utf8'));
    const s = await stats(t.side);
    if (!s.xw) continue;  // teams without Kurumi (the reference Dark)
    if (!base) {
      base = s;
      console.log(t.id.padEnd(34) + keys.map(k => String(k === 'hp' ? (s.xw.hp / 1e6).toFixed(2) + 'M' : +s.xw[k].toFixed(1)).padStart(9)).join(''));
      continue;
    }
    const row = keys.map(k => fmt(s.xw[k], base.xw[k], k));
    const inert = row.every(x => x === '.') && (f !== 'inlay' || keys.every(k => fmt(s.tohka[k], base.tohka[k], k) === '.'));
    console.log(t.id.padEnd(34) + row.map(x => x.padStart(9)).join('') + (inert ? '   (no change at battle start)' : ''));
    if (f === 'inlay') console.log('  Tohka'.padEnd(34) + keys.map(k => fmt(s.tohka[k], base.tohka[k], k).padStart(9)).join(''));
  }
}
process.exit(0);
