#!/usr/bin/env node
// One-at-a-time impact sweep: starts from a baseline scenario, changes one setting at a time on each side, runs
// every variant over the same seeds, and ranks settings by how much they move the result.
//   node sim/sweep.mjs scenarios/tohka-vs-kurumi.json --seeds 8 [--seconds 120] [--side left|right|both]
//        [--out results/sweep.jsonl] [--budget 540] [--no-power]  (--budget: stop starting new battles after N seconds; rerun to resume)
// A scenario may list replacement candidates per side: "pool": { "left": ["hero", ...], "right": [...] }.
// Result per battle: margin = left team HP% left - right team HP% left (from -1 to +1). Ranking uses the change in mean
// margin vs the baseline, from the side's own point of view. 'Δ dmg ratio' = change in (own damage / enemy damage),
// geometric mean over seeds: a continuous signal when nobody dies before time-up.
import { fileURLToPath } from 'node:url';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { runAll, defaultWorkers } from './run.mjs';
import { catalog } from './catalog.mjs';
import { tiers, resolveSide, artifactLevel } from './scenario.mjs';
import { fits, sizeOf, isGlobal } from './grid.mjs';

const SYSTEMS = ['jobTrees', 'protagonist', 'atlas', 'relations', 'artifacts', 'friendship', 'towers', 'spells', 'howlkins', 'crown'];

// Variant kinds:
// - one side changed (item tests): an equipped artifact taken off, a wyrmspell removed, a hero's NP off or at rank 6,
//   each alternative subclass, and each hero swapped for each unit in the scenario's "pool" for that side.
// - both sides changed (power level): artifact levels, wyrmspell quality, howlkins, account systems. Teams stay at
//   equal power, so these show which team scales better, not which side is stronger. Reported from the left's view.
export function variants(base, sides = ['left', 'right'], { pool = {}, power = true, systems = false } = {}) {
  const c = catalog();
  const out = [];
  const add = (name, side, fn) => {
    const sc = structuredClone(base);
    if (side === 'both') { fn(sc.left, sc); fn(sc.right, sc); } else fn(sc[side], sc);
    out.push({ name: `${side}: ${name}`, side, scenario: sc });
  };
  for (const side of sides) {
    const s = base[side];
    const wyrm = c.wyrm(s.wyrm?.id);
    // the loadout actually used (a tier may pick it to fit its artifact grid)
    const res = resolveSide(s, base.tier);
    const equipped = (res.wyrm?.artifacts ?? wyrm?.artifacts ?? []).map(a => c.artifact(a).id);
    equipped.forEach((id, i) => {
      const a = c.artifact(id); if (!a) return;
      add(`artifact ${a.name} taken off`, side, x => {
        const w = x.wyrm = x.wyrm || { id: wyrm.id };
        w.artifacts = equipped.filter((_, j) => j !== i);
      });
    });
    // owned artifacts that would still fit next to the loadout
    const t = base.tier ? tiers()[base.tier] : null;
    if (t?.grid) for (const a of (Array.isArray(c.DF.artifacts) ? c.DF.artifacts : Object.values(c.DF.artifacts))) {
      if (equipped.includes(a.id) || !isGlobal(a.id)) continue;
      const lv = artifactLevel(res.account?.artifacts, a.id);
      if (lv === 'none' || lv <= 0) continue;
      if (!fits([...equipped, a.id].map(sizeOf), t.grid.pages, t.grid)) continue;
      add(`artifact ${a.name} added`, side, x => { const w = x.wyrm = x.wyrm || { id: wyrm.id }; w.artifacts = [...equipped, a.id]; });
    }
    const spells = s.wyrm?.spells ?? wyrm?.spells ?? [];
    spells.forEach((sp, i) => {
      const meta = sp ? c.spell(sp) : null;
      if (!meta) {
        // empty slot (slot i holds type i+1): try each wyrmspell the wyrm can put there; auras only the UR-capable ones
        const fac = new Set(wyrm.factions || []);
        for (const alt of c.DF.spells) {
          if (alt.type !== i + 1 || alt.qualities.includes(9)) continue;
          if (alt.faction && !fac.has(alt.faction)) continue;
          if (alt.type <= 2 && !alt.qualities.includes(8)) continue;
          add(`wyrmspell slot ${i + 1} + ${alt.name}`, side, x => { const w = x.wyrm = x.wyrm || { id: wyrm.id }; w.spells = (w.spells ?? spells).slice(); w.spells[i] = alt.id; });
        }
        return;
      }
      add(`wyrmspell ${meta.name} removed`, side, x => { const w = x.wyrm = x.wyrm || { id: wyrm.id }; w.spells = (w.spells ?? spells).slice(); w.spells[i] = 0; });
      // same-slot alternatives the wyrm can use (faction-locked: generic or the wyrm's own faction); auras (types 1-2)
      // only when the slot isn't Agility Aura, which is a standing assumption
      if (meta.type <= 2 && meta.slug === 'agility_aura') return;
      const fac = new Set(wyrm.factions || []);
      for (const alt of c.DF.spells) {
        if (alt.type !== meta.type || alt.id === meta.id || alt.qualities.includes(9)) continue;
        if (alt.faction && !fac.has(alt.faction)) continue;
        if (meta.type <= 2 && !alt.qualities.includes(8)) continue;  // auras: only the UR-capable ones
        if (spells.some(x => x && c.spell(x)?.id === alt.id)) continue;
        add(`wyrmspell ${meta.name} -> ${alt.name}`, side, x => { const w = x.wyrm = x.wyrm || { id: wyrm.id }; w.spells = (w.spells ?? spells).slice(); w.spells[i] = alt.id; });
      }
    });
    s.heroes.forEach((h, i) => {
      const meta = c.hero(h.hero ?? h.id);
      const nm = meta.slug;
      // Overdrive: this hero's Overdrive switched off, or moved to the front of the order
      add(`${nm} OD off`, side, x => { x.heroes[i].odOff = true; });
      if ((h.order ?? i) !== Math.min(...s.heroes.map((y, j) => y.order ?? j)))
        add(`${nm} OD first`, side, x => { const lo = Math.min(...x.heroes.map((y, j) => y.order ?? j)); x.heroes[i].order = lo - 1; });
      add(`${nm} NP rank 6`, side, x => { x.heroes[i].np = { ...(x.heroes[i].np || {}), rank: 6 }; });
      add(`${nm} no NP`, side, x => { x.heroes[i].np = false; });
      const cur = h.subclass !== undefined ? c.subclass(h.subclass)?.id : meta.subclass;
      const options = [...new Set([meta.subclass, ...(meta.subclasses || [])])].filter(id => id && id !== cur);
      for (const id of options) add(`${nm} subclass ${c.subclass(id)?.name ?? id}`, side, x => { x.heroes[i].subclass = id; });
      const onTeam = new Set(s.heroes.map(x => c.hero(x.hero ?? x.id).slug));
      // pool: a list (try each unit in every slot) or { "<hero on the team>": [replacements for that slot] }
      const pl = pool[side];
      const cands = Array.isArray(pl) ? pl : (pl && (pl[nm] || pl[h.hero] || pl[h.id])) || [];
      // a candidate is a slug, or an object with hero build fields, e.g. { "hero": "mimir", "np": { "id": "..." } }
      for (const cand of cands) {
        const spec = typeof cand === 'string' ? { hero: cand } : cand;
        const cm = c.hero(spec.hero); if (!cm || onTeam.has(cm.slug)) continue;
        const tag = spec.np === false ? ' no NP' : spec.np?.id ? ` + ${spec.np.id}` : '';
        add(`${nm} -> ${cm.slug}${tag}`, side, x => { x.heroes[i] = { ...spec, hero: cm.slug, pos: h.pos, order: h.order }; });
      }
    });
  }
  if (power) {
    for (const t of Object.keys(tiers())) if (t !== (base.tier ?? 'max')) add(`tier ${t}`, 'both', (x, sc) => { sc.tier = t; });
    add('wyrmspells SSR', 'both', x => { x.account = { ...(x.account || {}), spellQuality: { default: 5 } }; });
    if (systems) for (const sys of SYSTEMS) add(`account system ${sys} off`, 'both', x => { x.systems = { ...(x.systems || {}), [sys]: false }; });
  }
  return out;
}

const isCli = process.argv[1] && path.resolve(process.argv[1]) === path.resolve(fileURLToPath(import.meta.url));
if (isCli) {
  const args = process.argv.slice(2);
  const opt = (k, d) => { const i = args.indexOf(k); return i >= 0 ? args.splice(i, 2)[1] : d; };
  const seeds = Number(opt('--seeds', 8)), seconds = Number(opt('--seconds', 120));
  const workers = Number(opt('--workers', defaultWorkers())), budget = Number(opt('--budget', 0));
  const sideOpt = opt('--side', 'both');
  const baseSeeds = Number(opt('--baseline-seeds', 0)) || seeds * 3;
  const file = args[0];
  const out = opt('--out', null) || path.join('results', path.basename(file, '.json') + '.sweep.jsonl');
  const doc = JSON.parse(fs.readFileSync(file, 'utf8'));
  const base = doc.base || doc;
  const sides = sideOpt === 'both' ? ['left', 'right'] : [sideOpt];
  const cases = [{ name: 'baseline', side: null, scenario: base }, ...variants(base, sides, { pool: doc.pool || {}, power: !args.includes('--no-power'), systems: args.includes('--systems') })];
  fs.mkdirSync(path.dirname(out), { recursive: true });
  const done = fs.existsSync(out) ? fs.readFileSync(out, 'utf8').split('\n').filter(Boolean).map(l => JSON.parse(l)) : [];
  const skip = new Set(done.map(r => `${r.name}|${r.seed}`));
  const t0 = Date.now();
  const stream = fs.createWriteStream(out, { flags: 'a' });
  const todo = cases.length * seeds - [...skip].filter(k => Number(k.split('|').pop()) < seeds).length;
  process.stderr.write(`${cases.length} cases x ${seeds} seeds; ${todo} battles to run\n`);
  const onResult = (r, d, n) => { stream.write(JSON.stringify(r) + '\n'); process.stderr.write(`\r${d}/${n} battles, ${((Date.now() - t0) / 1000).toFixed(0)} s`); };
  // the baseline gets extra seeds: every variant is compared with its mean, so its noise is shared by all rows
  await runAll(cases.slice(0, 1), { seeds: baseSeeds, seconds, workers, skip, deadline: budget ? t0 + budget * 1000 : Infinity, onResult });
  await runAll(cases.slice(1), {
    seeds, seconds, workers, skip,
    deadline: budget ? t0 + budget * 1000 : Infinity,
    onResult,
  });
  await new Promise(r => stream.end(r));
  process.stderr.write('\n');
  report(out, cases, seeds, baseSeeds);
}

export function report(file, cases, seeds, baseSeeds = seeds) {
  const rows = fs.readFileSync(file, 'utf8').split('\n').filter(Boolean).map(l => JSON.parse(l));
  const by = new Map();
  for (const r of rows) {
    if (r.seed >= (r.name === 'baseline' ? baseSeeds : seeds)) continue;
    if (!by.has(r.name)) by.set(r.name, []);
    by.get(r.name).push(r);
  }
  const mean = a => a.reduce((x, y) => x + y, 0) / a.length;
  const vr = a => a.length > 1 ? a.reduce((x, y) => x + (y - mean(a)) ** 2, 0) / (a.length - 1) : 0;
  const lr = r => Math.log2(Math.max(1, r.leftDmg) / Math.max(1, r.rightDmg));
  const base = by.get('baseline') || [];
  if (!base.length) { console.log('no baseline results yet'); return []; }
  const bm = base.map(r => r.margin), bd = base.map(lr);
  console.log(`baseline: ${base.length} seeds, mean margin ${mean(bm).toFixed(3)} (sd ${Math.sqrt(vr(bm)).toFixed(3)}), left win rate ${mean(base.map(r => r.win ? 1 : 0)).toFixed(2)}`);
  const table = [];
  for (const cs of cases) {
    if (cs.name === 'baseline') continue;
    const rs = by.get(cs.name); if (!rs || !rs.length) continue;
    const sign = cs.side === 'right' ? -1 : 1;  // from the changed side's point of view ('both': the left's)
    const m = rs.map(r => r.margin), d = rs.map(lr);
    const dm = sign * (mean(m) - mean(bm));
    const se = Math.sqrt(vr(m) / m.length + vr(bm) / bm.length);
    table.push({ change: cs.name, n: rs.length, 'Δ HP margin (own side)': +dm.toFixed(3), '± se': +se.toFixed(3),
      'Δ win rate': +(sign * (mean(rs.map(r => r.win ? 1 : 0)) - mean(base.map(r => r.win ? 1 : 0)))).toFixed(2),
      'Δ dmg ratio (x)': +(2 ** (sign * (mean(d) - mean(bd)))).toFixed(2) });
  }
  table.sort((a, b) => Math.abs(b['Δ HP margin (own side)']) - Math.abs(a['Δ HP margin (own side)']));
  console.table(table);
  return table;
}
