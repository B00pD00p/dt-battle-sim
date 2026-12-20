#!/usr/bin/env node
// Who Hypnos's talent Dream (buff 27031201) lands on: hero vs wyrm / summon, whether the target was already asleep,
// immunity blocks, timing, and the Ultimate follow-up debuff (27031203).
//   node sim/dream_probe.mjs <hypnosTeam.json> <opponent.json>... [--tier 30m] [--seeds 2]
import fs from 'node:fs';
import { startEngine } from './engine_host.mjs';
import { buildMatch, installHook } from './scenario.mjs';
import { catalog } from './catalog.mjs';
const args = process.argv.slice(2);
const opt = (k, d) => { const i = args.indexOf(k); return i >= 0 ? args.splice(i, 2)[1] : d; };
const tier = opt('--tier', '30m'), seeds = Number(opt('--seeds', 2));
const [fh, ...opps] = args;
const H = JSON.parse(fs.readFileSync(fh)).side;
const eng = await startEngine(); installHook();
const heroName = Object.fromEntries(catalog().DF.heroes.map(h => [h.id, h.slug]));
const DREAM = 27031201, WAKE = 27031203, DREAM_MS = 4000;
let ev = []; let lastPF = null;
const TALENT_FACTORS = new Set([27031101, 270313101]);
globalThis.__dtPFactor = (w, f) => { lastPF = TALENT_FACTORS.has(f.dictId) ? { id: f.dictId, t: w.Time.Now } : null; };
globalThis.__dtBuffAdd = (w, e, b, t) => {
  if (b.id !== DREAM && b.id !== WAKE) return;
  const talent = b.id === DREAM && lastPF && lastPF.t === w.Time.Now;
  if (b.id === DREAM) lastPF = null;
  ev.push({ k: 'add', t: w.Time.Now, tar: e.UID, buff: b.id, talent });
};
globalThis.__dtImmune = (w, e, b, t) => { if (b.id !== DREAM) return; const talent = lastPF && lastPF.t === w.Time.Now; lastPF = null; ev.push({ k: 'blocked', t: w.Time.Now, tar: e.UID, buff: b.id, talent }); };
const tot = { otherSourceDreams: 0, otherSourceOnWyrmOrSummon: 0, dreams: 0, blocked: 0, onHero: 0, onOther: 0, onAsleep: 0, sameFramePairs: 0, sameFrameDiff: 0, wakes: 0, battles: 0 };
const perTarget = {}; const firstTimes = new Set(); const gaps = new Map();
for (const fo of opps) {
  const O = JSON.parse(fs.readFileSync(fo)).side;
  for (let s = 0; s < seeds; s++) {
    const hLeft = s % 2 === 0;
    ev = [];
    const [r] = await eng.run(buildMatch({ tier, left: hLeft ? H : O, right: hLeft ? O : H }), [s]);
    const res = r.result; tot.battles++;
    const unit = Object.fromEntries(res.units.map(u => [u.uid, u]));
    const enemyHero = uid => unit[uid] && unit[uid].self !== hLeft;
    const asleepUntil = new Map();
    const dreamFrames = new Map();
    const counts = {};
    for (const e of ev.sort((x, y) => x.t - y.t)) {
      if (e.buff === WAKE) { if (e.k === 'add') { tot.wakes++; asleepUntil.delete(e.tar); } continue; }
      if (!e.talent) { if (e.k === 'add') { tot.otherSourceDreams++; if (!enemyHero(e.tar)) tot.otherSourceOnWyrmOrSummon++; asleepUntil.set(e.tar, e.t + DREAM_MS); } continue; }
      if (e.k === 'blocked') { tot.blocked++; continue; }
      tot.dreams++;
      { const awake = res.units.filter(u => u.self !== hLeft && !(u.diedAt >= 0 && u.diedAt <= e.t) && !((asleepUntil.get(u.uid) || -1) > e.t)); if (!enemyHero(e.tar)) console.log(`  talent Dream on a non-hero at ${e.t} ms; enemy heroes awake then (alive unknown): ${awake.length}`); }
      if (enemyHero(e.tar)) tot.onHero++; else tot.onOther++;
      if ((asleepUntil.get(e.tar) || -1) > e.t) tot.onAsleep++;
      asleepUntil.set(e.tar, e.t + DREAM_MS);
      if (!dreamFrames.has(e.t)) dreamFrames.set(e.t, []);
      dreamFrames.get(e.t).push(e.tar);
      const nm = unit[e.tar] ? (heroName[unit[e.tar].hero] || unit[e.tar].hero) : `uid${e.tar}`;
      counts[nm] = (counts[nm] || 0) + 1;
    }
    const frames = [...dreamFrames.keys()];
    if (frames.length) firstTimes.add(frames[0]);
    for (let i = 1; i < frames.length; i++) { const g = frames[i] - frames[i - 1]; gaps.set(g, (gaps.get(g) || 0) + 1); }
    for (const tars of dreamFrames.values()) if (tars.length >= 2) { tot.sameFramePairs++; if (new Set(tars).size === tars.length) tot.sameFrameDiff++; }
    const key = `${fo.split('/').pop()} seed ${s} (${hLeft ? 'Hypnos left' : 'Hypnos right'}, ${(res.ms / 1000).toFixed(1)} s)`;
    perTarget[key] = counts;
    process.stderr.write(`\r${tot.battles} battles`);
  }
}
process.stderr.write('\n');
console.log(JSON.stringify({ ...tot, firstDreamFrames: [...firstTimes], gapsBetweenDreamFrames: Object.fromEntries(gaps) }, null, 1));
for (const [k, c] of Object.entries(perTarget)) console.log(k.padEnd(52), Object.entries(c).map(([n, v]) => `${n} ${v}`).join(', '));
