#!/usr/bin/env node
// Kotori's Ignite engine: how often she rebirths, how much Ignite she lands and how far her diamond shred stacks, per
// team variant, over full battles against a field. Written for round v28 (2026-12-10); same runner as pierce_probe.mjs.
//   node sim/kotori_probe.mjs <variant dir | team.json> [more...] --field teams-global [--tier 30m] [--seeds 4] [--seed-start 0] --out results/x.jsonl [--workers N] [--report]
//
// Kit ids (data 2026-11-28, checked 2026-12-10; docs/mechanics-notes.md "Kotori"):
//   16101203 / 16101211 / 16101213  Regeneration Form (rebirth; talent L1 / L2 / L4+ versions): fatal hit with full
//             Spiritual Power, 3.2 s, heal + area magic damage + Ignite
//   16105201  Flame Shroud (special): 10 s at battle start and after each Regeneration Form; basics hit an area + Ignite
//   tag 4     Ignite (Burn, buff 4); her diamond talent (L7, PSkill 16101006) adds a shred stack on every Ignite she applies
//   16101217  shred stack: -2% PDef / MDef, -1% Healing Received, 50 stacks, permanent
//   10204301  Martyr's -10% ATK on all enemies (8 s), fires on every fatal hit (HPEmptyBefore), rebirths included
// Per battle: own HP margin and win, Kotori's damage / taken / final fall time, rebirths, Flame Shrouds, Ignite
// applications by her, shred stacks per enemy hero (adds capped at 50), Martyr triggers, plus the league's compact per-hero
// rows (pu: side, hero id, damage, healing, taken, fellAt) so the analysis scripts can read the file.
// Every team plays every field team (both sides per seed; the mirror, a field team equal to the variant's base, is left
// out, as in `league.mjs compare`). Resumes from --out. Runs in child processes (DT_WORKERS / --workers).
import fs from 'node:fs';
import path from 'node:path';
import { fork } from 'node:child_process';
import { fileURLToPath } from 'node:url';

const KOTORI = 1610, REBIRTH = new Set([16101203, 16101211, 16101213]), SHROUD = 16105201, IGNITE_TAG = 4, SHRED = 16101217, MARTYR = 10204301;
const args = process.argv.slice(2);
const opt = (k, d) => { const i = args.indexOf(k); return i >= 0 ? args.splice(i, 2)[1] : d; };
const flag = k => { const i = args.indexOf(k); return i >= 0 ? (args.splice(i, 1), true) : false; };
const canon = s => JSON.stringify(s);

if (process.env.DT_PROBE_CHILD) {
  const { startEngine } = await import('./engine_host.mjs');
  const { buildMatch, installHook } = await import('./scenario.mjs');
  const { summarize } = await import('./run.mjs');
  const { envInfo, shortHash } = await import('./provenance.mjs');
  const eng = await startEngine(); installHook();
  const { env } = envInfo(), at = new Date().toISOString().slice(0, 10);
  let ev = null;
  globalThis.__dtBuffAdd = (w, e, b, t) => {
    if (!ev) return;
    const id = +b.id, tag = +b.buff_tag;
    if (REBIRTH.has(id) || id === SHROUD || id === SHRED || id === MARTYR || tag === IGNITE_TAG)
      ev.push({ t: w.Time.Now, tar: String(e.UID), src: String(t.createRoleUid), id, tag });
  };
  const { cases, tier } = await new Promise(res => process.once('message', res));
  for (const c of cases) {
    ev = [];
    const m = buildMatch({ tier, left: c.left, right: c.right });
    const [r] = await eng.run(m, [c.seed]);
    const s = summarize(r.result);
    const ownLeft = c.own === 'left';
    const kU = r.result.units.filter(u => u.hero === KOTORI && u.self === ownLeft).map(u => String(u.uid));
    const enemyHeroes = new Set(r.result.units.filter(u => u.self !== ownLeft && u.formate !== 9).map(u => String(u.uid)));
    const mine = e => kU.includes(e.src);
    const onK = e => kU.includes(e.tar);
    const shred = new Map();
    for (const e of ev) if (e.id === SHRED && mine(e) && enemyHeroes.has(e.tar)) shred.set(e.tar, Math.min(50, (shred.get(e.tar) || 0) + 1));
    const rebirthAt = ev.filter(e => REBIRTH.has(e.id) && onK(e)).map(e => e.t);
    const kot = s.units.filter(u => u.hero === KOTORI && (u.side === 'left') === ownLeft);
    const ownDmg = s.units.filter(u => (u.side === 'left') === ownLeft).reduce((a, u) => a + u.dmg, 0);
    process.stdout.write(JSON.stringify({
      name: c.name, team: c.team, opp: c.opp, seed: c.seed, own: c.own, ms: s.ms, timeUp: s.timeUp,
      margin: ownLeft ? s.margin : -s.margin, win: ownLeft ? !!s.win : !s.win,
      kotori: kU.length > 0,
      kDmg: kot.reduce((a, u) => a + u.dmg, 0), kTaken: kot.reduce((a, u) => a + u.taken, 0), kFellAt: kot[0]?.fellAt ?? null,
      ownDmg,
      rebirths: rebirthAt.length, rebirthAt,
      shrouds: ev.filter(e => e.id === SHROUD && onK(e)).length,
      ignites: ev.filter(e => e.tag === IGNITE_TAG && mine(e) && !kU.includes(e.tar)).length,
      shredMean: enemyHeroes.size ? [...enemyHeroes].reduce((a, u) => a + (shred.get(u) || 0), 0) / enemyHeroes.size : 0,
      shredMax: Math.max(0, ...shred.values()),
      martyr: new Set(ev.filter(e => e.id === MARTYR && mine(e)).map(e => e.t)).size,
      pu: s.units.map(u => [u.side, u.hero, u.dmg, u.heal, u.taken, u.fellAt]),
      prov: { env, input: shortHash(globalThis.__dtLastInput + '|10000'), at },
    }) + '\n');
  }
  process.disconnect?.();
  process.exit(0);
}

const tier = opt('--tier', '30m'), seeds = Number(opt('--seeds', 4)), seed0 = Number(opt('--seed-start', 0)), fieldDir = opt('--field', 'teams-global');
const out = opt('--out', null), report = flag('--report');
const { defaultWorkers } = await import('./run.mjs');
const { loadTeams } = await import('./league.mjs');
const workers = Number(opt('--workers', defaultWorkers()));
if (!args.length) { console.error('usage: node sim/kotori_probe.mjs <dir|team.json>... --field <dir> [--tier 30m] [--seeds 4] --out <file>'); process.exit(1); }
const teams = args.flatMap(a => loadTeams(a));
const field = loadTeams(fieldDir);
const baseSide = new Map(teams.filter(t => t.id.endsWith('--base')).map(t => [t.base ?? t.id.replace(/--base$/, ''), canon(t.side)]));
const outFile = out ?? path.join('results', `kotori-${path.basename(args[0], '.json')}.jsonl`);
const { readRows, latestRows, printWarnings, envInfo } = await import('./provenance.mjs');
const { probeInputs } = await import('./run.mjs');
// Resume: a finished battle counts only if it ran on the same engine / data / overrides and the same player data.
let done = latestRows(readRows(outFile));
if (done.length && !report) {
  const named = new Map();
  for (const t of teams) for (const o of field) for (const own of ['left', 'right'])
    named.set(`${t.id} ${own === 'left' ? 'ATT' : 'DEF'} ${o.id}`, { tier, left: own === 'left' ? t.side : o.side, right: own === 'left' ? o.side : t.side });
  const want = [...new Set(done.map(d => d.name))].filter(n => named.has(n)).map(n => ({ name: n, scenario: named.get(n) }));
  const inputs = await probeInputs(want, { workers, seconds: 400 });
  const { env } = envInfo();
  const before = done.length;
  done = done.filter(d => d.prov && d.prov.env === env && d.prov.input === inputs.get(d.name));
  if (done.length < before) process.stderr.write(`NOTE: ${before - done.length} finished battles ran with other inputs; running them again.\n`);
}

const cases = [];
for (const t of teams) {
  if (!t.side.heroes.some(h => String(h.hero).startsWith('kotori'))) console.error(`note: ${t.id} has no Kotori (margin only)`);
  const mine = baseSide.get(t.base) ?? canon(t.side);
  for (const o of field) {
    if (canon(o.side) === mine || o.id === t.base) continue;      // mirror
    for (let seed = seed0; seed < seed0 + seeds; seed++)
      for (const own of ['left', 'right']) {
        const name = `${t.id} ${own === 'left' ? 'ATT' : 'DEF'} ${o.id}`;
        if (done.some(d => d.name === name && d.seed === seed)) continue;
        cases.push({ name, team: t.id, opp: o.id, seed, own, left: own === 'left' ? t.side : o.side, right: own === 'left' ? o.side : t.side });
      }
  }
}

if (!report && cases.length) {
  fs.mkdirSync(path.dirname(outFile), { recursive: true });
  const stream = fs.createWriteStream(outFile, { flags: 'a' });
  const n = Math.max(1, Math.min(workers, cases.length));
  process.stderr.write(`${cases.length} battles on ${n} workers -> ${outFile}\n`);
  let count = 0;
  await Promise.all(Array.from({ length: n }, (_, k) => new Promise((resolve, reject) => {
    const mine = cases.filter((_, i) => i % n === k);
    const child = fork(fileURLToPath(import.meta.url), [], { env: { ...process.env, DT_PROBE_CHILD: '1' }, stdio: ['ignore', 'pipe', 'inherit', 'ipc'] });
    child.send({ cases: mine, tier });
    let buf = '';
    child.stdout.on('data', d => {
      buf += d; let i;
      while ((i = buf.indexOf('\n')) >= 0) {
        const line = buf.slice(0, i); buf = buf.slice(i + 1);
        if (!line.startsWith('{')) continue;
        stream.write(line + '\n'); count++;
        process.stderr.write(`\r${count}/${cases.length}`);
      }
    });
    child.on('exit', code => code === 0 ? resolve() : reject(new Error(`probe worker exited ${code}`)));
  })));
  stream.end();
  process.stderr.write('\n');
}

// Report: per team, with differences from its base (the team id up to "--", plus "--base") on the same battles.
const rows = latestRows(readRows(outFile)).filter(r => teams.some(t => t.id === r.team));
printWarnings(rows);
const mean = a => a.length ? a.reduce((x, y) => x + y, 0) / a.length : NaN;
const se = a => a.length > 1 ? Math.sqrt(a.reduce((x, y) => x + (y - mean(a)) ** 2, 0) / (a.length - 1) / a.length) : NaN;
const byTeam = new Map();
for (const r of rows) { if (!byTeam.has(r.team)) byTeam.set(r.team, []); byTeam.get(r.team).push(r); }
const stat = rs => ({
  n: rs.length, margin: mean(rs.map(r => r.margin)), win: mean(rs.map(r => +r.win)), sec: mean(rs.map(r => r.ms / 1000)),
  kdmg: mean(rs.map(r => r.kDmg)) / 1e6, share: mean(rs.map(r => r.ownDmg ? r.kDmg / r.ownDmg : 0)),
  alive: mean(rs.map(r => +(r.kFellAt === null))), reb: mean(rs.map(r => r.rebirths)), shr: mean(rs.map(r => r.shrouds)),
  ign: mean(rs.map(r => r.ignites)), shred: mean(rs.map(r => r.shredMean)), mart: mean(rs.map(r => r.martyr)),
});
const f = (x, d = 2) => Number.isFinite(x) ? x.toFixed(d) : '-';
const sg = (x, d = 2) => Number.isFinite(x) ? (x >= 0 ? '+' : '') + x.toFixed(d) : '-';
console.log(`${rows.length} battles. Per battle: Kotori damage (M) and share of her team's; alive = still standing at the end;`);
console.log('reb = Regeneration Forms, shr = Flame Shrouds (1 at the start + 1 per rebirth), ign = Ignites she applied,');
console.log('shred = her diamond shred stacks per enemy hero (cap 50), mart = Martyr triggers. d* = change vs the base on the same battles.');
console.log('team'.padEnd(46), '  n', 'margin', '  se ', 'win%', '  sec', ' Kot M', 'shr%', 'alive', ' reb', ' shr', '  ign', 'shred', 'mart', '| dMargin', '  dIgn', 'dShred');
const baseOf = id => { const k = id.split('--')[0] + '--base'; return byTeam.has(k) && k !== id ? k : null; };
const order = [...byTeam.keys()].sort((a, b) => a.split('--')[0].localeCompare(b.split('--')[0]) || (b.endsWith('--base') - a.endsWith('--base')) || a.localeCompare(b));
for (const id of order) {
  const rs = byTeam.get(id), s = stat(rs), base = baseOf(id);
  let d = '';
  if (base) {
    const key = r => `${r.opp}|${r.seed}|${r.own}`;
    const bmap = new Map(byTeam.get(base).map(r => [key(r), r]));
    const pairs = rs.filter(r => bmap.has(key(r)));
    if (pairs.length) {
      const sv = stat(pairs), sb = stat(pairs.map(r => bmap.get(key(r))));
      d = `| ${sg(sv.margin - sb.margin).padStart(7)} ${sg(sv.ign - sb.ign, 0).padStart(6)} ${sg(sv.shred - sb.shred, 1).padStart(6)}`;
    }
  }
  console.log(id.padEnd(46), String(s.n).padStart(3), sg(s.margin).padStart(6), f(se(rs.map(r => r.margin))).padStart(5), f(100 * s.win, 0).padStart(4),
    f(s.sec, 0).padStart(5), f(s.kdmg, 1).padStart(6), f(100 * s.share, 0).padStart(4), f(100 * s.alive, 0).padStart(5),
    f(s.reb, 1).padStart(4), f(s.shr, 1).padStart(4), f(s.ign, 0).padStart(5), f(s.shred, 1).padStart(5), f(s.mart, 1).padStart(4), d);
}
