// Do artifact effects outlive the wyrm? Run from the repo root:
//   node experiments/wyrm-protection/artifacts_after_death.mjs TEAM.json OPP.json OPP_POWER SEED
// Logs every artifact passive factor that runs (PSkill ids 73xxxxxx-76xxxxxx) and artifact stat props on the team's
// heroes a few frames before and after the wyrm dies.
import fs from 'node:fs';
process.env.DT_TIMING_HOOKS = '1'; process.env.DT_EXPOSE_BATTLE = '1';
const { startEngine } = await import('../../sim/engine_host.mjs');
const { buildMatch, installHook } = await import('../../sim/scenario.mjs');
const [fa, fb, pw, seed] = process.argv.slice(2);
const A = JSON.parse(fs.readFileSync(fa)).side, B = { ...JSON.parse(fs.readFileSync(fb)).side, power: Number(pw) };
const eng = await startEngine(); installHook();
const m = buildMatch({ tier: '30m', left: A, right: B });
let pf = [];
globalThis.__dtPFactor = (w, f, owner) => { const id = f.pskillDictId; if (id >= 73000000 && id < 77000000) pf.push({ t: w.Time.Now, id, owner }); };
const [r] = await eng.run(m, [Number(seed)], { record: true });
const res = r.result, ev = res.timeline.events;
const me = res.units.filter(u => u.self), w = me.find(u => u.dict > 8000);
const wd = ev.find(e => e.k === 'dead' && e.uid === w.uid)?.t;
console.log(`wyrm uid ${w.uid} died at ${wd} ms; battle ${res.ms} ms`);
const mine = new Set(me.map(u => u.uid)); const byId = {};
for (const p of pf) { const k = p.id; (byId[k] ??= []).push(`${p.t}${mine.has(p.owner) ? '' : '(enemy)'}${p.owner === w.uid ? 'W' : ''}`); }
for (const [k, v] of Object.entries(byId)) console.log(`  pskill ${k}: ${v.slice(0, 12).join(' ')}`);
pf = [];
const props = [[601, 'critA'], [602, 'critResA'], [761, 'buffGain'], [804, 'physDmg'], [320, 'hp%battle']];
for (const f of [Math.floor(wd / 40) - 5, Math.floor(wd / 40) + 5]) {
  const [rr] = await eng.run(m, [Number(seed)], { maxFrames: f });
  const b = globalThis.__dtBattle, N = globalThis.__dtNum;
  console.log(`frame ${f} (${f * 40} ms)`);
  for (const u of rr.result.units.filter(u => u.self)) {
    const e = b.GetE(u.uid); if (!e) { console.log(`   ${u.dict} gone`); continue; }
    console.log(`   ${u.dict} ` + props.map(([p, n]) => `${n} ${Math.round(N(e.GetCompProp().GetProp__World_EnumProp(b, p)) * 10) / 10}`).join('  '));
  }
}
process.exit(0);
