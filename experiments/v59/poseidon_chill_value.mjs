// Poseidon's damage and team margin, NP on / off; run with DT_OVERRIDES ablations of Chill's effects.
import { startEngine } from '../../sim/engine_host.mjs';
import { buildMatch, installHook } from '../../sim/scenario.mjs';
import { loadTeams } from '../../sim/league.mjs';
import { summarize } from '../../sim/run.mjs';
const [tag, np, seeds, ...files] = process.argv.slice(2);
const eng = await startEngine(); installHook(); const field = loadTeams('teams-global');
for (const f of files) { const a = loadTeams(f)[0]; let n = 0, win = 0, d = 0, t = 0, mg = 0, ms = 0;
  for (const o of field) { if (o.id === a.id) continue; for (let s = 0; s < +seeds; s++) for (const left of [1, 0]) {
    const side = structuredClone(a.side), p = side.heroes.find(h => h.hero === 'poseidon'); if (+np) p.npOut = true; else p.noNp = true;
    const [r] = await eng.run(buildMatch({ tier: '30m', left: left ? side : o.side, right: left ? o.side : side }), [s]); const S = summarize(r.result);
    const mine = S.units.filter(u => (u.side === 'left') === !!left); n++; win += left ? !!S.win : !S.win; mg += left ? S.margin : -S.margin; ms += S.ms;
    d += mine.find(u => u.hero === 6701).dmg; t += mine.reduce((x, u) => x + u.dmg, 0); } }
  console.log(a.id, tag, 'n', n, 'Poseidon dmg', (d / n / 1e6).toFixed(1) + 'M', 'team', (t / n / 1e6).toFixed(0) + 'M', 'win', win, 'margin', (mg / n).toFixed(2), 's', (ms / n / 1000).toFixed(1)); }
process.exit(0);
