// Provenance labels for result rows, so results made with different inputs never get mixed silently.
//
// Every battle row gets `prov: { env, input, at }`:
//   env   - hash of what every battle shares: the engine chunks, the game data (core.json.gz, Copy shards) and the
//           override files in use (DT_OVERRIDES). Changes when the site redeploys or an override is added.
//   input - hash of the exact player data the engine received for that battle, taken after the account hook
//           (sim/scenario.mjs installHook). It covers the team files, tiers.json, np-availability.json, the
//           artifact packing and the hook's own code (applyAccount), because all of them end up in that data.
//           Seeds don't enter it, so every seed of one matchup has the same input hash.
//   at    - when the battle ran (ISO date).
// Engine-side analysis hooks (DT_HIT_HOOK, DT_EXPOSE_BATTLE) and the speed patches (checked identical by
// sim/check_speedups.mjs) don't change results and are not part of either hash.
//
// Resuming (sim/run.mjs runAll with `done`): a finished row is reused only if its env and input match the current
// ones; otherwise that battle runs again and the new row is appended. Readers take the last row per name|seed
// (latestRows), so a rerun supersedes the old row. Rows from before these labels (no `prov`) are reused with a
// warning, since their inputs can't be checked.
import crypto from 'node:crypto';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { overrideFiles } from './engine_host.mjs';

const LOCAL = process.env.DT_LOCAL || path.join(path.dirname(fileURLToPath(import.meta.url)), '..', 'local');

export const shortHash = buf => crypto.createHash('sha256').update(buf).digest('hex').slice(0, 12);

// PvE stage data (Wyrmbone Ruins): stages.json.gz and the table shards other than Copy.0. Arena battles never read
// them, so they stay out of the arena label: saving them didn't change any arena row's env (2026-12-14). Rows of PvE
// battles get envInfo({ pve: true }), which includes them.
export const isPveData = n => n === 'stages.json.gz' || (/^[A-Za-z]+\.\d+\.json\.gz$/.test(n) && n !== 'Copy.0.json.gz');

const _env = {};
// Hash of the engine, the game data and the overrides in use. parts: per-component hashes (for messages).
// mode: a battle mode whose rows must never mix with arena rows although it reads the same files (Godking Clash 1v1,
// sim/godking.mjs): it enters the hash, so its rows carry their own env.
export function envInfo({ pve = false, mode = null } = {}) {
  const key = `${pve}|${mode ?? ''}`;
  if (_env[key]) return _env[key];
  const site = path.join(LOCAL, 'site');
  const files = fs.existsSync(site) ? fs.readdirSync(site).filter(n => /\.(js|gz)$/.test(n) && (pve || !isPveData(n))).sort() : [];
  const parts = {};
  for (const n of files) parts[n.replace(/\.[0-9a-f]{12,}\./, '.')] = shortHash(fs.readFileSync(path.join(site, n)));
  for (const f of overrideFiles()) parts['override:' + path.basename(f)] = shortHash(fs.readFileSync(f));
  if (mode) parts.mode = mode;
  const env = shortHash(JSON.stringify(parts));
  return (_env[key] = { env, parts });
}

// Stable JSON (sorted keys) so that key order in team files doesn't change a hash.
export function stableJson(v) {
  if (Array.isArray(v)) return '[' + v.map(stableJson).join(',') + ']';
  if (v && typeof v === 'object') return '{' + Object.keys(v).sort().map(k => JSON.stringify(k) + ':' + stableJson(v[k])).join(',') + '}';
  return JSON.stringify(v ?? null);
}
export const inputHash = players => shortHash(stableJson(players));

export function readRows(file) {
  return fs.existsSync(file) ? fs.readFileSync(file, 'utf8').split('\n').filter(Boolean).map(l => JSON.parse(l)) : [];
}

// Last row per name|seed (reruns are appended after the rows they replace).
export function latestRows(rows) {
  const m = new Map();
  for (const r of rows) { const k = `${r.name}|${r.seed}`; m.delete(k); m.set(k, r); }
  return [...m.values()];
}

// Problems worth printing above a report: rows from another engine / data / overrides, matchups whose seeds ran with
// different inputs, rows without labels. Works without running anything (it can't see whether team files or tiers
// changed since the rows were made: a rerun of the run command checks that, see runAll).
export function provWarnings(rows) {
  const out = [];
  const envOf = r => envInfo({ pve: !!r.pve, mode: r.mode ?? null }).env;
  const legacy = rows.filter(r => !r.prov).length;
  if (legacy) out.push(`${legacy} of ${rows.length} rows have no provenance label (made before 2026-12-08); their inputs can't be checked.`);
  const otherEnv = rows.filter(r => r.prov && r.prov.env !== envOf(r));
  if (otherEnv.length) {
    const envs = [...new Set(otherEnv.map(r => r.prov.env))];
    out.push(`${otherEnv.length} rows ran on another engine / game data / overrides (${envs.join(', ')}; now ${[...new Set(otherEnv.map(envOf))].join(', ')}). Rerun the command to replace them.`);
  }
  const byName = new Map();
  for (const r of rows) if (r.prov) { if (!byName.has(r.name)) byName.set(r.name, new Set()); byName.get(r.name).add(r.prov.input); }
  const mixed = [...byName].filter(([, s]) => s.size > 1).map(([n]) => n);
  if (mixed.length) out.push(`${mixed.length} matchups mix seeds run with different inputs (team files / tiers changed between runs), e.g. ${mixed.slice(0, 3).join('; ')}. Rerun the command to bring them up to date.`);
  return out;
}

export function printWarnings(rows, stream = process.stderr) {
  for (const w of provWarnings(rows)) stream.write(`WARNING: ${w}\n`);
}
