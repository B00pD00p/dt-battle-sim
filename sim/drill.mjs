#!/usr/bin/env node
// Drills: low-noise measurements of small changes (a weapon, a relic, a subclass, attack speed) without full battles.
// A full battle turns any change into a re-roll: one extra hit uses a different random number and the rest of the
// fight diverges, so a 1% improvement drowns in win/loss noise. A drill keeps the environment fixed and measures the
// changed unit's (or team's) own output.
//
//   offense: the team hits the practice dummy (sim/dummy.json: huge HP, its damage cancelled) for `seconds`;
//            measures each unit's damage by time window, healing, Overdrive casts.
//   defense: the team faces a real opponent at full strength, but the team's own damage is cancelled, so the
//            opponent never dies; measures when each unit falls, healing done, Overdrives cast.
//
//   node sim/drill.mjs <spec.json> [--seeds 20] [--workers N] [--out results/drill-x.jsonl] [--report]
// spec: { "tier": "30m", "mode": "offense" | "defense", "seconds": 30, "team": "teams/x.json",
//         "opponent": "teams/y.json" (defense; offense uses sim/dummy.json unless given),
//         "windows": [10, 20, 30], "variants": [{ "name": "requiem", "set": { "xuanwu.gear.weapon": "Requiem" } }] }
// `set` paths start at the team's side; a hero slug as the first key picks that hero (else "heroes.1.gear...").
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { runAll, defaultWorkers } from './run.mjs';

const HERE = path.dirname(fileURLToPath(import.meta.url));
const NO_DAMAGE = { 801: -100000, 803: -100000 };

function setPath(side, dotted, value) {
  const keys = dotted.split('.');
  let o = side;
  const hi = side.heroes.findIndex(h => h.hero === keys[0]);
  if (hi >= 0) { o = side.heroes[hi]; keys.shift(); }
  for (let i = 0; i < keys.length - 1; i++) {
    const k = /^\d+$/.test(keys[i]) ? Number(keys[i]) : keys[i];
    if (o[k] === undefined || o[k] === null || typeof o[k] !== 'object') o[k] = {};
    o = o[k];
  }
  const last = keys.at(-1);
  if (value === '__delete__') delete o[last]; else o[last] = value;
}

function withAttrs(side, attrs) {
  const account = { ...(side.account || {}) };
  account.patch = { ...(account.patch || {}), __dtExtraAttrs: attrs };
  return { ...side, account };
}

export function drillCases(spec, base = process.cwd()) {
  const read = f => JSON.parse(fs.readFileSync(path.resolve(base, f), 'utf8'));
  const team = read(spec.team).side;
  const mode = spec.mode || 'offense';
  let opp;
  if (mode === 'offense') {
    const d = spec.opponent ? read(spec.opponent) : JSON.parse(fs.readFileSync(path.join(HERE, 'dummy.json'), 'utf8'));
    opp = withAttrs(d.side, d.attrs || JSON.parse(fs.readFileSync(path.join(HERE, 'dummy.json'), 'utf8')).attrs);
  } else if (mode === 'defense') {
    if (!spec.opponent) throw new Error('defense drills need an "opponent" team');
    opp = read(spec.opponent).side;
  } else throw new Error(`mode must be offense or defense, got ${mode}`);
  const variants = [{ name: 'base', set: {} }, ...(spec.variants || [])];
  const drill = { windows: spec.windows || [10, 20, 30] };
  return variants.map(v => {
    const left = structuredClone(team);
    for (const [k, val] of Object.entries(v.set || {})) setPath(left, k, val);
    // spec.account: extra account settings for both sides (e.g. { "howlkins": "none" }); the sides' own keys win
    const acc = s => spec.account ? { ...s, account: { ...spec.account, ...(s.account || {}) } } : s;
    return { name: v.name, drill, scenario: { tier: spec.tier, left: acc(mode === 'defense' ? withAttrs(left, NO_DAMAGE) : left), right: acc(opp) } };
  });
}

const mean = a => a.reduce((x, y) => x + y, 0) / a.length;
const se = a => a.length > 1 ? Math.sqrt(a.reduce((x, y) => x + (y - mean(a)) ** 2, 0) / (a.length - 1) / a.length) : NaN;

// Per variant and unit (left side, by hero id): mean and SE of each metric; deltas vs base with combined SE.
export function report(rows, mode) {
  const by = new Map();
  for (const r of rows) { if (!by.has(r.name)) by.set(r.name, []); by.get(r.name).push(r); }
  const metrics = rs => {
    const out = new Map();
    for (const r of rs) for (const u of r.units.filter(u => u.side === 'L')) {
      const key = `${u.slot}:${u.hero}`;
      if (!out.has(key)) out.set(key, { dmg: [], heal: [], ods: [], firstOd: [], alive: [] });
      const m = out.get(key);
      m.dmg.push(u.dmg.at(-1)); m.heal.push(u.heal); m.ods.push(u.ods.length);
      if (u.ods.length) m.firstOd.push(u.ods[0]);
      m.alive.push(u.fellAt ?? r.ms);
    }
    return out;
  };
  const base = metrics(by.get('base') || []);
  const lines = [];
  for (const [name, rs] of by) {
    const ms = metrics(rs);
    lines.push(`== ${name} (${rs.length} seeds, window ${rs[0].windows.at(-1)} s)`);
    let tot = rs.map(r => r.units.filter(u => u.side === 'L').reduce((s, u) => s + u.dmg.at(-1), 0));
    const btot = (by.get('base') || []).map(r => r.units.filter(u => u.side === 'L').reduce((s, u) => s + u.dmg.at(-1), 0));
    if (mode !== 'defense') lines.push(`  team damage ${(mean(tot) / 1e6).toFixed(1)}M ±${(se(tot) / 1e6).toFixed(1)}` + (name !== 'base' && btot.length ? `  (${((mean(tot) / mean(btot) - 1) * 100).toFixed(1)}% vs base ±${(Math.hypot(se(tot), se(btot)) / mean(btot) * 100).toFixed(1)})` : ''));
    for (const [key, m] of ms) {
      const b = base.get(key);
      const d = (k, scale = 1e6, unit = 'M') => {
        const v = `${(mean(m[k]) / scale).toFixed(1)}${unit}`;
        if (name === 'base' || !b || !b[k].length || !m[k].length) return v;
        const delta = mean(m[k]) - mean(b[k]), err = Math.hypot(se(m[k]), se(b[k]));
        return `${v} (${delta >= 0 ? '+' : ''}${(delta / scale).toFixed(1)}${unit} ±${(err / scale).toFixed(1)})`;
      };
      const parts = mode === 'defense'
        ? [`alive ${d('alive', 1000, 's')}`, `heal ${d('heal')}`, `ODs ${d('ods', 1, '')}`]
        : [`dmg ${d('dmg')}`, `heal ${d('heal')}`, `ODs ${d('ods', 1, '')}`, m.firstOd.length ? `1st OD ${d('firstOd', 1000, 's')}` : ''];
      lines.push(`  ${key.padEnd(12)} ${parts.filter(Boolean).join('  ')}`);
    }
  }
  return lines.join('\n');
}

const isCli = process.argv[1] && path.resolve(process.argv[1]) === path.resolve(fileURLToPath(import.meta.url));
if (isCli) {
  const args = process.argv.slice(2);
  const opt = (k, d) => { const i = args.indexOf(k); return i >= 0 ? args.splice(i, 2)[1] : d; };
  const seeds = Number(opt('--seeds', 20)), workers = Number(opt('--workers', defaultWorkers()));
  const out = opt('--out', null);
  const reportOnly = args.includes('--report'); if (reportOnly) args.splice(args.indexOf('--report'), 1);
  const spec = JSON.parse(fs.readFileSync(args[0], 'utf8'));
  const cases = drillCases(spec);
  let rows = [];
  if (out && fs.existsSync(out)) rows = fs.readFileSync(out, 'utf8').trim().split('\n').filter(Boolean).map(l => JSON.parse(l));
  if (!reportOnly) {
    const skip = new Set(rows.map(r => `${r.name}|${r.seed}`));
    const stream = out ? fs.createWriteStream(out, { flags: 'a' }) : null;
    const t0 = Date.now();
    const fresh = await runAll(cases, { seeds, workers, seconds: spec.seconds || 30, skip,
      onResult: (r, d, n) => { stream?.write(JSON.stringify(r) + '\n'); process.stderr.write(`\r${d}/${n} drills, ${((Date.now() - t0) / 1000).toFixed(0)} s`); } });
    stream?.end();
    process.stderr.write('\n');
    rows = rows.concat(fresh);
  }
  console.log(report(rows, spec.mode || 'offense'));
}
