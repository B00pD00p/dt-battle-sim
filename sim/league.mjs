#!/usr/bin/env node
// Team-level testing with team files (teams/*.json: { name, side, pool }).
//
//   node sim/league.mjs league teams/ [--tier max] [--seeds 4] [--seconds 120] [--budget S] [--out results/league-max.jsonl]
//     Every team attacks every other team (left = attacker). Arena rule: the attacker must wipe the defender; at
//     time-out the defender wins. Reports attack win rate, how often a fight timed out, and the HP margin.
//
//   node sim/league.mjs compare <team files or dirs...> [--field teams/] [--tier 30m] [--seeds 3] [--first-seed 0] [--race] [--mirror]
//     --first-seed N runs seeds N..seeds-1 only: fresh seeds for a screen's leads (2026-12-13).
//     Each team (e.g. variants of one team) attacks and defends against every field team except the original it was
//     made from (--mirror keeps that matchup); --race drops clear losers after each seed round instead of running
//     every variant to the full seed count. With --report, rows against the original are dropped unless --mirror.
//
//   node sim/league.mjs impact teams/light-zeus.json [--field teams/] [--tier max] [--seeds 4] [--defense] [--no-power]
//     One-at-a-time changes to one team (artifacts off, wyrmspells removed or swapped, NP rank 6 / none, every other
//     subclass, unit swaps from the team's "pool"), each played against every other team in the field. The team
//     attacks by default; --defense makes it defend. Account-tier changes apply to both sides (equal power).
//     Ranked by the change in mean HP margin (own point of view) averaged over the field. Baselines get 3x the seeds.
//
// Results are appended to a .jsonl file; rerunning the same command resumes. Both commands stop starting new battles
// after --budget seconds.
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { runAll, defaultWorkers } from './run.mjs';
import { variants } from './sweep.mjs';
import { readRows, latestRows, printWarnings } from './provenance.mjs';

export function loadTeams(arg) {
  const files = fs.statSync(arg).isDirectory()
    ? fs.readdirSync(arg).filter(f => f.endsWith('.json')).sort().map(f => path.join(arg, f))
    : [arg];
  return files.map(f => ({ file: f, id: path.basename(f, '.json'), ...JSON.parse(fs.readFileSync(f, 'utf8')) }));
}

const mean = a => a.length ? a.reduce((x, y) => x + y, 0) / a.length : NaN;
const vr = a => a.length > 1 ? a.reduce((x, y) => x + (y - mean(a)) ** 2, 0) / (a.length - 1) : 0;

// Finished rows, latest per name|seed (a rerun after an input change supersedes the old row; sim/provenance.mjs).
function readDone(out) { return latestRows(readRows(out)); }

// groups: [[cases, seeds], ...] run in order (e.g. baselines first, with more seeds)
async function execute(groups, { seconds, workers, budget, out, deadline: dl, firstSeed = 0 }) {
  fs.mkdirSync(path.dirname(out), { recursive: true });
  const done = readDone(out);
  const stream = fs.createWriteStream(out, { flags: 'a' });
  const t0 = Date.now();
  process.stderr.write(`${groups.reduce((n, [cs]) => n + cs.length, 0)} matchups on ${workers} workers\n`);
  for (const [cases, seeds] of groups) {
    const meta = new Map(cases.map(c => [c.name, c.meta]));
    await runAll(cases, {
      seeds, firstSeed, seconds, workers, done, deadline: dl ?? (budget ? t0 + budget * 1000 : Infinity),
      onResult: (r, d, n) => {
        // per-unit detail is large; keep side totals plus a compact row per hero: [side, hero id, damage, healing, taken, fellAt]
        const { units, ...slim } = r;
        const pu = (units || []).map(u => [u.side, u.hero, u.dmg, u.heal, u.taken, u.fellAt ?? null]);
        stream.write(JSON.stringify({ ...slim, pu, meta: meta.get(r.name) }) + '\n');
        process.stderr.write(`\r${d}/${n} battles, ${((Date.now() - t0) / 1000).toFixed(0)} s`);
      },
    });
  }
  await new Promise(r => stream.end(r));
  process.stderr.write('\n');
  const limit = new Map(groups.flatMap(([cs, sd]) => cs.map(c => [c.name, sd])));
  const rows = readDone(out).filter(r => r.seed >= firstSeed && r.seed < (limit.get(r.name) ?? 0));
  printWarnings(rows);
  return rows;
}

// --report: rows as they are, with a warning for anything stale or mixed (inputs can't be re-checked without a run)
function reportRows(out) { const rows = readDone(out); printWarnings(rows); return rows; }

function leagueCases(teams, tier, mode = null) {
  const cases = [];
  for (const a of teams) for (const d of teams) {
    if (a.id === d.id) continue;
    cases.push({ name: `${a.id} -> ${d.id}`, meta: { attacker: a.id, defender: d.id }, scenario: { ...(mode ? { mode } : {}), tier, left: a.side, right: d.side } });
  }
  return cases;
}

export function leagueReport(rows, teams) {
  const table = [];
  for (const a of teams) for (const d of teams) {
    if (a.id === d.id) continue;
    const rs = rows.filter(r => r.meta?.attacker === a.id && r.meta?.defender === d.id);
    if (!rs.length) continue;
    table.push({ attacker: a.name, defender: d.name, n: rs.length,
      'attack win %': Math.round(100 * mean(rs.map(r => r.win ? 1 : 0))),
      'time-outs %': Math.round(100 * mean(rs.map(r => r.timeUp ? 1 : 0))),
      'HP margin': +mean(rs.map(r => r.margin)).toFixed(3),
      'avg s': +(mean(rs.map(r => r.ms)) / 1000).toFixed(0) });
  }
  console.table(table);
  const per = teams.map(t => {
    const att = rows.filter(r => r.meta?.attacker === t.id), def = rows.filter(r => r.meta?.defender === t.id);
    return { team: t.name, 'attack win %': Math.round(100 * mean(att.map(r => r.win ? 1 : 0))),
      'defense hold %': Math.round(100 * mean(def.map(r => r.win ? 0 : 1))),
      'avg HP margin': +mean([...att.map(r => r.margin), ...def.map(r => -r.margin)]).toFixed(3) };
  });
  per.sort((x, y) => y['avg HP margin'] - x['avg HP margin']);
  console.table(per);
  return { table, per };
}

function impactCases(team, field, tier, { defense, power }) {
  const side = defense ? 'right' : 'left';
  const cases = [];
  for (const opp of field) {
    if (opp.id === team.id) continue;
    const base = defense ? { tier, left: opp.side, right: team.side } : { tier, left: team.side, right: opp.side };
    const vs = [{ name: 'baseline', scenario: base, side: null }, ...variants(base, [side], { pool: { [side]: team.pool || [] }, power })];
    for (const v of vs) {
      const change = v.name.replace(/^(left|right|both): /, '');
      cases.push({ name: `${change} @ ${opp.id}`, meta: { change, opp: opp.id, sign: defense ? -1 : 1 }, scenario: v.scenario });
    }
  }
  return cases;
}

export function impactReport(rows) {
  const by = new Map();
  for (const r of rows) {
    const k = r.meta.change, o = r.meta.opp;
    if (!by.has(k)) by.set(k, new Map());
    if (!by.get(k).has(o)) by.get(k).set(o, []);
    by.get(k).get(o).push(r);
  }
  const base = by.get('baseline');
  if (!base) { console.log('no baseline results yet'); return []; }
  const own = r => r.meta.sign * r.margin;
  const ownWin = r => (r.meta.sign > 0 ? (r.win ? 1 : 0) : (r.win ? 0 : 1));
  const table = [];
  for (const [change, perOpp] of by) {
    if (change === 'baseline') continue;
    const dm = [], se2 = [], dw = [];
    for (const [opp, rs] of perOpp) {
      const b = base.get(opp); if (!b) continue;
      dm.push(mean(rs.map(own)) - mean(b.map(own)));
      se2.push(vr(rs.map(own)) / rs.length + vr(b.map(own)) / b.length);
      dw.push(mean(rs.map(ownWin)) - mean(b.map(ownWin)));
    }
    if (!dm.length) continue;
    table.push({ change, opponents: dm.length, 'Δ HP margin': +mean(dm).toFixed(3),
      '± se': +(Math.sqrt(se2.reduce((x, y) => x + y, 0)) / dm.length).toFixed(3),
      'Δ win %': Math.round(100 * mean(dw)),
      'worst opp Δ': +Math.min(...dm).toFixed(3), 'best opp Δ': +Math.max(...dm).toFixed(3) });
  }
  table.sort((a, b) => Math.abs(b['Δ HP margin']) - Math.abs(a['Δ HP margin']));
  const bAll = [...base.values()].flat();
  console.log(`baseline: ${bAll.length} battles, own HP margin ${mean(bAll.map(own)).toFixed(3)}, own win ${Math.round(100 * mean(bAll.map(ownWin)))}%`);
  console.table(table);
  return table;
}

const isCli = process.argv[1] && path.resolve(process.argv[1]) === path.resolve(fileURLToPath(import.meta.url));
if (isCli) {
  const args = process.argv.slice(2);
  const opt = (k, d) => { const i = args.indexOf(k); return i >= 0 ? args.splice(i, 2)[1] : d; };
  const flag = k => { const i = args.indexOf(k); if (i >= 0) { args.splice(i, 1); return true; } return false; };
  const firstSeed = Number(opt('--first-seed', 0));
  const seeds = Number(opt('--seeds', 4)), seconds = Number(opt('--seconds', 120));
  const workers = Number(opt('--workers', defaultWorkers())), budget = Number(opt('--budget', 0));
  const tier = opt('--tier', 'max');
  // --mode conquest-pvp: the Guild Conquest PvP stage (copy 27; docs/mechanics-notes.md) instead of the arena; the engine decides time-outs
  const mode = opt('--mode', null);
  if (mode && !['arena', 'conquest-pvp'].includes(mode)) throw new Error(`--mode must be arena or conquest-pvp, got ${mode}`);
  const fieldArg = opt('--field', 'teams');
  let out = opt('--out', null);
  const defense = flag('--defense'), power = !flag('--no-power'), reportOnly = flag('--report'), race = flag('--race');
  const keepMirror = flag('--mirror');
  const [cmd, target] = args;
  if (cmd === 'league') {
    const teams = loadTeams(target || 'teams');
    out = out || path.join('results', `league-${tier}.jsonl`);
    const rows = reportOnly ? reportRows(out) : await execute([[leagueCases(teams, tier, mode), seeds]], { seconds, workers, budget, out });
    leagueReport(rows, teams);
  } else if (cmd === 'impact') {
    const [team] = loadTeams(target);
    const field = loadTeams(fieldArg);
    out = out || path.join('results', `impact-${team.id}-${defense ? 'def' : 'att'}-${tier}.jsonl`);
    // baselines get 3x the seeds: every change is compared with them
    const cases = impactCases(team, field, tier, { defense, power });
    const base = cases.filter(c => c.meta.change === 'baseline');
    const rows = reportOnly ? reportRows(out) : await execute([[base, seeds * 3], [cases.filter(c => c.meta.change !== 'baseline'), seeds]], { seconds, workers, budget, out });
    impactReport(rows);
  } else if (cmd === 'variants') {
    // variants <team file> --dir <out dir> [--only pool,od,subclass,np,spell,artifact]: writes one team file per
    // one-change variant (plus the base), ready for `compare --race`.
    const [team] = loadTeams(target);
    const dir = opt('--dir', path.join('experiments', 'variants', team.id));
    const only = (opt('--only', '') || '').split(',').filter(Boolean);
    const kinds = { pool: /^[a-z-]+ -> /, od: / OD (off|first)$/, subclass: / subclass /, np: / (no NP|NP rank 6)$/, spell: /^wyrmspell /, artifact: /^artifact / };
    const vs = variants({ tier, left: team.side, right: team.side }, ['left'], { pool: { left: team.pool || [] }, power: false })
      .map(v => ({ ...v, change: v.name.replace(/^left: /, '') }))
      .filter(v => !only.length || only.some(k => kinds[k].test(v.change)));
    fs.mkdirSync(dir, { recursive: true });
    const slug = x => x.toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '');
    const write = (id, name, side) => fs.writeFileSync(path.join(dir, id + '.json'), JSON.stringify({ id, base: team.id, name, side }, null, 1) + '\n');
    write(team.id + '--base', team.name + ' (base)', team.side);
    for (const v of vs) write(team.id + '--' + slug(v.change), v.change, v.scenario.left);
    console.log(`${vs.length + 1} team files in ${dir}`);
  } else if (cmd === 'compare') {
    // compare <team files...>: each team (variants of one team, say) attacks and defends against every field team
    // that isn't the same team id; same seeds for all, so the rows are directly comparable.
    const teams = args.slice(1).flatMap(a => loadTeams(a));
    const field = loadTeams(fieldArg);
    // Ids name the battles in the results file (resume skips by name), so two teams with one id would silently share
    // results. A team file's own "id" overrides its file name, so copies of a team file keep the original's id.
    const seen = new Map();
    for (const t of teams) {
      if (seen.has(t.id)) throw new Error(`two teams share the id "${t.id}": ${seen.get(t.id)} and ${t.file} (a copied team file keeps its "id" field; remove it)`);
      seen.set(t.id, t.file);
    }
    // Mirror: a variant playing the original team it was made from. The base copy then plays itself, which is the
    // same battle with attacker and defender identical, so its margin there is exactly 0 by construction; averaging
    // that row in favours any variant that beats the original head-to-head. Skip it unless --mirror. The original is
    // found by "base" (written by `variants`), or as the field team whose side is identical to the group's base copy.
    const canon = x => JSON.stringify(x, (k, v) => v && typeof v === 'object' && !Array.isArray(v) ? Object.fromEntries(Object.entries(v).sort(([a], [b]) => a < b ? -1 : 1)) : v);
    const groupOf = t => t.base ?? t.id.split('--')[0];
    const host = new Map();
    for (const t of teams) for (const o of field) if (canon(o.side) === canon(t.side)) host.set(groupOf(t), o.id);
    const cases = [];
    for (const t of teams) for (const o of field) {
      if (o.id === t.id) continue;
      if (!keepMirror && (o.id === groupOf(t) || host.get(groupOf(t)) === o.id)) continue;
      cases.push({ name: `${t.id} ATT ${o.id}`, meta: { team: t.id, opp: o.id, sign: 1 }, scenario: { ...(mode ? { mode } : {}), tier, left: t.side, right: o.side } });
      cases.push({ name: `${t.id} DEF ${o.id}`, meta: { team: t.id, opp: o.id, sign: -1 }, scenario: { ...(mode ? { mode } : {}), tier, left: o.side, right: t.side } });
    }
    out = out || path.join('results', `compare-${tier}.jsonl`);
    let rows;
    if (reportOnly) rows = reportRows(out);
    else if (race) {
      // Racing: one seed round at a time; after each round drop variants whose mean own margin is clearly below the
      // best (by more than 2.5 x 0.45 / sqrt(battles) after the first round, 2x after that; 0.45 is the typical
      // per-battle spread). Saves the battles that would only confirm a loser.
      const alive = new Set(teams.map(t => t.id));
      const raceDeadline = budget ? Date.now() + budget * 1000 : Infinity;
      const own = r => r.meta.sign * r.margin;
      for (let s = 1; s <= seeds; s++) {
        rows = await execute([[cases.filter(c => alive.has(c.meta.team)), s]], { seconds, workers, budget, out, deadline: raceDeadline });
        if (Date.now() > raceDeadline) break;
        if (alive.size <= 1) continue;
        const stat = [...alive].map(id => { const rs = rows.filter(r => r.meta.team === id); return { id, n: rs.length, m: mean(rs.map(own)) }; });
        const best = Math.max(...stat.map(x => x.m));
        const k = s < 2 ? 2.5 : 2;  // looser after the first round
        for (const x of stat) if (x.m < best - k * 0.45 / Math.sqrt(x.n)) { alive.delete(x.id); process.stderr.write(`race: dropped ${x.id} after ${x.n} battles (${x.m.toFixed(2)} vs best ${best.toFixed(2)})\n`); }
      }
      rows = readDone(out).filter(r => teams.some(t => t.id === r.meta.team));
    } else rows = await execute([[cases, seeds]], { seconds, workers, budget, out, firstSeed });
    const caseNames = new Set(cases.map(c => c.name));
    rows = rows.filter(r => caseNames.has(r.name) && r.seed >= firstSeed && r.seed < seeds);  // e.g. drops mirror rows from older runs
    const by = new Map();
    for (const r of rows) { const k = r.meta.team; if (!by.has(k)) by.set(k, []); by.get(k).push(r); }
    const table = [...by].map(([team, rs]) => {
      const own = r => r.meta.sign * r.margin, win = r => (r.meta.sign > 0 ? r.win : !r.win) ? 1 : 0;
      const row = { team, n: rs.length, 'own HP margin': +mean(rs.map(own)).toFixed(3), 'win %': Math.round(100 * mean(rs.map(win))),
        'att win %': Math.round(100 * mean(rs.filter(r => r.meta.sign > 0).map(win))), 'def hold %': Math.round(100 * mean(rs.filter(r => r.meta.sign < 0).map(win))) };
      for (const o of field) { const x = rs.filter(r => r.meta.opp === o.id); if (x.length) row[o.id] = +mean(x.map(own)).toFixed(2); }
      return row;
    });
    console.table(table);
  } else {
    console.error('usage: node sim/league.mjs league <teams dir> | impact <team file> [--field dir] [options]; see the top of this file');
    process.exit(2);
  }
}
