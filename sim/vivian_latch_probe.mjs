#!/usr/bin/env node
// Who Vivian latches onto, and when (her possession; checked in data 2026-12-18, docs/mechanics-notes.md "Vivian").
//   node sim/vivian_latch_probe.mjs <team.json ...> --opps <dir or file>[,<dir or file>] [--tier 30m] [--seeds 1] [--frames N]
// For every team file with Vivian (hero 2604) and every opponent, both sides: the ally marked at creation (buff 26041305),
// each latch (possession buff 26041302 added on the host) with its time, and the units' start ATK in her lane.
import fs from 'node:fs';
import { startEngine } from './engine_host.mjs';
import { buildMatch, installHook } from './scenario.mjs';
import { catalog } from './catalog.mjs';

const args = process.argv.slice(2);
const opt = (k, d) => { const i = args.indexOf(k); return i >= 0 ? args.splice(i, 2)[1] : d; };
const tier = opt('--tier', '30m'), seeds = Number(opt('--seeds', 1)), frames = Number(opt('--frames', 0));
const opps = opt('--opps', 'teams-global').split(',').flatMap(p => fs.statSync(p).isDirectory()
  ? fs.readdirSync(p).filter(f => f.endsWith('.json')).map(f => `${p}/${f}`) : [p]);
const load = f => { const d = JSON.parse(fs.readFileSync(f, 'utf8')); return d.side || d; };
const name = Object.fromEntries(catalog().DF.heroes.map(h => [h.id, h.slug]));
const VIV = 2604, MARK = 26041305, HOST = 26041302;   // 26041302 = the possession marker on the host

const eng = await startEngine(); installHook();
let ev = [];
globalThis.__dtBuffAdd = (w, e, b, t) => { if (b.id === MARK || b.id === HOST) ev.push({ t: w.Time.Now, tar: e.UID, buff: b.id, src: t.createRoleUid }); };

const out = [];
for (const tf of args) {
  const team = load(tf);
  const counts = {};
  for (const of of opps) {
    const opp = load(of);
    for (let s = 0; s < seeds; s++) for (const left of [true, false]) {
      ev = [];
      const m = buildMatch({ tier, left: left ? team : opp, right: left ? opp : team });
      const [r] = await eng.run(m, [s], frames ? { maxFrames: frames } : undefined);
      const units = r.result.units, byUid = Object.fromEntries(units.map(u => [u.uid, u]));
      const viv = units.find(u => u.hero === VIV && u.self === left);
      if (!viv) continue;
      const mine = ev.filter(e => e.src === viv.uid);
      const mark = mine.find(e => e.buff === MARK);
      const latches = mine.filter(e => e.buff === HOST).map(e => `${name[byUid[e.tar]?.hero] || byUid[e.tar]?.hero}@${(e.t / 1000).toFixed(1)}s`);
      const first = latches[0] ? latches[0].split('@')[0] : 'none';
      counts[first] = (counts[first] || 0) + 1;
      out.push({ team: tf, opp: of, seed: s, left, mark: mark ? name[byUid[mark.tar]?.hero] : null, latches });
      console.log(`${tf.split('/').pop()} vs ${of.split('/').pop()} s${s} ${left ? 'L' : 'R'}: mark ${mark ? name[byUid[mark.tar]?.hero] : '-'}; latches ${latches.join(', ') || '-'}; fight ${(r.result.ms / 1000).toFixed(1)} s`);
    }
  }
  console.log(`== ${tf}: first latch ${JSON.stringify(counts)}`);
}
process.exit(0);
