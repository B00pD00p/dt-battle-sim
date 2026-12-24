// Tohka's barrier save vs Poseidon's Frost Barrier on the same fatal hit (2026-12-24).
//   node experiments/save-overlap/save_probe.mjs [team.json] --opps teams-global,teams-tw-field [--seeds 2]
// Logs, per battle, every save buff added on the probe team's side: Tohka's 1.5 s undying (46145202) and her counter
// (46145201), her talent L7 cheat death (46141207), Poseidon's per-unit marker (67014301) and her 50 ms HP lock
// (67014302), with time and target, and flags fatal hits where both saves fired on the same unit in the same frame.
import fs from 'node:fs';
import { startEngine } from '../../sim/engine_host.mjs';
import { buildMatch, installHook } from '../../sim/scenario.mjs';
import { catalog } from '../../sim/catalog.mjs';
const args = process.argv.slice(2);
const opt = (k, d) => { const i = args.indexOf(k); return i >= 0 ? args.splice(i, 2)[1] : d; };
const seeds = Number(opt('--seeds', 2));
const opps = opt('--opps', 'teams-global').split(',').flatMap(p => fs.statSync(p).isDirectory() ? fs.readdirSync(p).filter(f => f.endsWith('.json')).map(f => `${p}/${f}`) : [p]);
const teamFile = args[0] || 'experiments/save-overlap/blue-tohka-poseidon.json';
const load = f => { const d = JSON.parse(fs.readFileSync(f, 'utf8')); return d.side || d; };
const name = Object.fromEntries(catalog().DF.heroes.map(h => [h.id, h.slug]));
const IDS = { 46145202: 'tohka-save', 46145201: 'tohka-count', 46141207: 'tohka-L7', 67014301: 'pos-mark', 67014302: 'pos-lock' };
const eng = await startEngine(); installHook();
let ev = [];
globalThis.__dtBuffAdd = (w, e, b) => { if (IDS[b.id]) ev.push({ t: w.Time.Now, tar: e.UID, k: IDS[b.id] }); };
const team = load(teamFile), tot = { battles: 0, tohkaSaves: 0, posSaves: 0, both: 0, L7: 0 };
for (const of of opps) for (let s = 0; s < seeds; s++) for (const left of [true, false]) {
  ev = [];
  const [r] = await eng.run(buildMatch({ tier: '30m', left: left ? team : load(of), right: left ? load(of) : team }), [s]);
  const units = r.result.units, by = Object.fromEntries(units.map(u => [u.uid, u]));
  const mine = ev.filter(e => by[e.tar] && by[e.tar].self === left);
  const ts = mine.filter(e => e.k === 'tohka-save'), ps = mine.filter(e => e.k === 'pos-lock');
  const both = ts.filter(a => ps.some(b => b.tar === a.tar && b.t === a.t));
  tot.battles++; tot.tohkaSaves += ts.length; tot.posSaves += ps.length; tot.both += both.length; tot.L7 += mine.filter(e => e.k === 'tohka-L7').length;
  const fmt = e => `${e.k}:${name[by[e.tar].hero] || by[e.tar].hero}@${(e.t / 1000).toFixed(2)}`;
  console.log(`${of.split('/').pop()} s${s} ${left ? 'L' : 'R'} (${(r.result.ms / 1000).toFixed(0)} s): ${mine.filter(e => e.k !== 'tohka-count' && e.k !== 'pos-mark').map(fmt).join(', ') || '-'}${both.length ? `  << both on the same hit x${both.length}` : ''}`);
}
console.log(JSON.stringify(tot));
process.exit(0);
