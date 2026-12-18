// How often a team kills the enemy wyrm, and who does the damage to it. Run from the repo root:
//   node experiments/wyrm-protection/wyrm_kills.mjs TEAM.json OUT.json SEEDS FIELD_DIR [FIELD_DIR...]
import fs from 'node:fs';
import path from 'node:path';
import { startEngine } from '../../sim/engine_host.mjs';
import { buildMatch, installHook } from '../../sim/scenario.mjs';
const [fa, out, seeds, ...fields] = process.argv.slice(2);
const A = JSON.parse(fs.readFileSync(fa)).side;
const eng = await startEngine(); installHook();
const rows = [];
for (const dir of fields) for (const f of fs.readdirSync(dir).filter(x => x.endsWith('.json')).sort()) {
  const B = JSON.parse(fs.readFileSync(path.join(dir, f))).side;
  for (let s = 0; s < Number(seeds); s++) for (const left of [true, false]) {
    const [r] = await eng.run(buildMatch({ tier: '30m', left: left ? A : B, right: left ? B : A }), [s], { record: true });
    const res = r.result, ev = res.timeline.events;
    const mine = new Set(res.units.filter(u => u.self === left).map(u => u.uid));
    const ew = res.units.find(u => u.self !== left && u.dict > 8000), ow = res.units.find(u => u.self === left && u.dict > 8000);
    const dict = Object.fromEntries(res.units.map(u => [u.uid, u.dict]));
    const dmg = {}; for (const e of ev) if (e.k === 'hit' && e.tar === ew.uid && e.v < 0 && mine.has(e.src)) dmg[dict[e.src]] = (dmg[dict[e.src]] || 0) - e.v;
    const dead = uid => ev.find(e => e.k === 'dead' && e.uid === uid)?.t ?? null;
    rows.push({ opp: `${path.basename(dir)}/${f}`, seed: s, attack: left, win: left ? res.win : !res.win, ms: res.ms,
      enemyWyrmHp: ew.hpMax, enemyWyrmDead: dead(ew.uid), ownWyrmDead: dead(ow.uid), dmgToEnemyWyrm: dmg });
  }
  process.stderr.write('.');
}
fs.writeFileSync(out, JSON.stringify(rows)); process.exit(0);
