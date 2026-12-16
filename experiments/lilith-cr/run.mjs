// Runs the Crit Resist Lilith teams on the battles of floors 1980-2005 that the base teams won 1-7 times in 8 in round
// v44 (results/ruins/v44-a-<team>.jsonl), seeds 0-1, for a paired comparison with the v44 rows on the same seeds.
// Run: node experiments/lilith-cr/run.mjs   (writes results/ruins/lilith-cr-<team>.jsonl)
import fs from 'node:fs';
import { runAll, defaultWorkers } from '../../sim/run.mjs';
import { readRows } from '../../sim/provenance.mjs';
const SEEDS = 2;  // 4 planned; 2 to fit a 15-minute budget (user, 2026-12-15)
for (const t of ['dark', 'green-poseidon', 'green-artemis']) {
  const wins = new Map();
  for (const l of fs.readFileSync(`results/ruins/v44-a-${t}.jsonl`, 'utf8').split('\n').filter(Boolean)) {
    const r = JSON.parse(l); const [, f, b] = r.name.match(/^f(\d+)\|b(\d+)/).map(Number);
    if (f < 1980 || f > 2005) continue;
    const k = `${f}|${b}`; const w = wins.get(k) || [0, 0]; w[0] += r.win ? 1 : 0; w[1]++; wins.set(k, w);
  }
  const team = JSON.parse(fs.readFileSync(`experiments/lilith-cr/teams/${t}-lilith-cr.json`, 'utf8'));
  const cases = [...wins].filter(([, [w, n]]) => w > 0 && w < n).map(([k]) => {
    const [f, b] = k.split('|').map(Number);
    return { name: `f${f}|b${b}|${team.name}|cp 30M|30m`, scenario: { mode: 'ruins', floor: f, battle: b - 1, tier: '30m', left: { ...team.side, power: 30000000 } } };
  });
  const out = `results/ruins/lilith-cr-${t}.jsonl`;
  const t0 = Date.now();
  await runAll(cases, { seeds: SEEDS, workers: defaultWorkers(), seconds: 400, done: readRows(out),
    onResult: (r, d, n) => { fs.appendFileSync(out, JSON.stringify(r) + '\n'); process.stderr.write(`\r${t}: ${d}/${n}, ${((Date.now() - t0) / 1000).toFixed(0)} s`); } });
  process.stderr.write('\n');
}
