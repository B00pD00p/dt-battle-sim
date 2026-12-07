// Round v10: defensive gear substats. Writes, for every team in teams/, the base plus one variant per substat
// where every hero carries N extra top-quality lines of it (default 6, i.e. one line on each of the 6 gear pieces).
//   node experiments/v10-substats/make_variants.mjs [N]  -> experiments/v10-substats/teams/*.json
import fs from 'node:fs';
import path from 'node:path';
const N = Number(process.argv[2] || 6);
const STATS = ['hp', 'pdef', 'mdef', 'critres', 'block'];
const dir = 'experiments/v10-substats/teams';
fs.mkdirSync(dir, { recursive: true });
for (const f of fs.readdirSync('teams').filter(f => f.endsWith('.json'))) {
  const team = JSON.parse(fs.readFileSync(path.join('teams', f), 'utf8'));
  const id = f.replace('.json', '');
  fs.writeFileSync(path.join(dir, `${id}.base.json`), JSON.stringify({ ...team, id: `${id}.base`, name: `${team.name} (base)` }, null, 1));
  for (const s of STATS) {
    const v = structuredClone(team);
    v.id = `${id}.${s}${N}`;  // a team file's own id would otherwise give every variant the same id
    v.name = `${team.name} +${N} ${s}`;
    v.side.heroes.forEach(h => { h.lines = { ...(h.lines || {}), [s]: N }; });
    fs.writeFileSync(path.join(dir, `${id}.${s}${N}.json`), JSON.stringify(v, null, 1));
  }
}
