#!/usr/bin/env node
// Kurumi's piercing: how many enemies each Zayin hits, per team variant, over full battles against a field.
//   node sim/pierce_probe.mjs <variant dir | team.json> --field teams-global [--tier 30m] [--seeds 4] [--out results/x.jsonl] [--workers N] [--report]
// A Zayin (action 56113501, projectile 56113306) is a straight-line projectile (speed 20, 3 s, circle r 0.15) that hits
// every enemy it touches (hit radius 0.4), so its hit count measures how well enemies are lined up on Kurumi's line of
// fire. Every team plays every field team (both sides per seed; the mirror, a field team equal to the variant's base,
// is left out, as in `league.mjs compare`). Per battle: own HP margin and win, Kurumi's damage, Zayins fired and the
// histogram of hits per Zayin. Resumes from --out. Runs in child processes (DT_WORKERS / --workers).
import fs from 'node:fs';
import path from 'node:path';
import { fork } from 'node:child_process';
import { fileURLToPath } from 'node:url';

const ZAYIN_ACTION = 56113501, KURUMI = 5611;
const args = process.argv.slice(2);
const opt = (k, d) => { const i = args.indexOf(k); return i >= 0 ? args.splice(i, 2)[1] : d; };
const flag = k => { const i = args.indexOf(k); return i >= 0 ? (args.splice(i, 1), true) : false; };
const canon = s => JSON.stringify(s);

if (process.env.DT_PROBE_CHILD) {
  // child: run the cases it is given, one JSON line per battle on stdout
  process.env.DT_HIT_HOOK = '1';
  const { startEngine } = await import('./engine_host.mjs');
  const { buildMatch, installHook } = await import('./scenario.mjs');
  const { summarize } = await import('./run.mjs');
  const { envInfo, shortHash } = await import('./provenance.mjs');
  const eng = await startEngine(); installHook();
  const { env } = envInfo(), at = new Date().toISOString().slice(0, 10);
  let hits = null;
  globalThis.__dtHit = (t, e, target, action) => {
    if (action !== ZAYIN_ACTION || !hits) return;
    const key = `${e.srcRoleEntity}|${e.propEntity}`;          // one projectile = one entity
    hits.set(key, (hits.get(key) || 0) + 1);
  };
  // the battles come over IPC (an environment variable would hit Windows' 32K limit)
  const { cases, tier } = await new Promise(res => process.once('message', res));
  for (const c of cases) {
    hits = new Map();
    const m = buildMatch({ tier, left: c.left, right: c.right });
    const [r] = await eng.run(m, [c.seed]);
    const s = summarize(r.result);
    const ownLeft = c.own === 'left';
    const kur = s.units.filter(u => u.hero === KURUMI && (u.side === 'left') === ownLeft);
    const kUids = new Set(r.result.units.filter(u => u.hero === KURUMI && u.self === ownLeft).map(u => String(u.uid)));
    const hist = {};
    let zayins = 0, total = 0;
    for (const [k, n] of hits) {
      if (!kUids.has(k.split('|')[0])) continue;                // the opponent's Kurumi, if any
      zayins++; total += n; hist[n] = (hist[n] || 0) + 1;
    }
    process.stdout.write(JSON.stringify({
      name: c.name, team: c.team, opp: c.opp, seed: c.seed, own: c.own, ms: s.ms, timeUp: s.timeUp,
      margin: ownLeft ? s.margin : -s.margin, win: ownLeft ? !!s.win : !s.win,
      kurumiDmg: kur.reduce((a, u) => a + u.dmg, 0), kurumiFellAt: kur[0]?.fellAt ?? null,
      zayins, hits: total, hist,
      prov: { env, input: shortHash(globalThis.__dtLastInput + '|10000'), at },
    }) + '\n');
  }
  process.disconnect?.();
  process.exit(0);
}

const tier = opt('--tier', '30m'), seeds = Number(opt('--seeds', 4)), fieldDir = opt('--field', 'teams-global');
const out = opt('--out', null), report = flag('--report');
const { defaultWorkers } = await import('./run.mjs');
const { loadTeams } = await import('./league.mjs');
const workers = Number(opt('--workers', defaultWorkers()));
const target = args[0];
if (!target) { console.error('usage: node sim/pierce_probe.mjs <dir|team.json> --field <dir> [--tier 30m] [--seeds 4] --out <file>'); process.exit(1); }
const teams = loadTeams(target);
const field = loadTeams(fieldDir);
const baseSide = new Map(teams.filter(t => t.id.endsWith('--base')).map(t => [t.base ?? t.id.replace(/--base$/, ''), canon(t.side)]));
const outFile = out ?? path.join('results', `pierce-${path.basename(target, '.json')}.jsonl`);
const { readRows, latestRows, printWarnings, envInfo } = await import('./provenance.mjs');
const { probeInputs } = await import('./run.mjs');
// Resume: a finished battle counts only if it ran on the same engine / data / overrides and the same player data
// (sim/provenance.mjs); rows from before the labels are reused with a warning.
let done = latestRows(readRows(outFile));
if (done.length && !report) {
  const named = new Map();
  for (const t of teams) for (const o of field) for (const own of ['left', 'right'])
    named.set(`${t.id} ${own === 'left' ? 'ATT' : 'DEF'} ${o.id}`, { tier, left: own === 'left' ? t.side : o.side, right: own === 'left' ? o.side : t.side });
  const want = [...new Set(done.map(d => d.name))].filter(n => named.has(n)).map(n => ({ name: n, scenario: named.get(n) }));
  const inputs = await probeInputs(want, { workers, seconds: 400 });
  const { env } = envInfo();
  const before = done.length;
  const legacy = done.filter(d => !d.prov).length;
  done = done.filter(d => !d.prov || (d.prov.env === env && d.prov.input === inputs.get(d.name)));
  if (legacy) process.stderr.write(`WARNING: reusing ${legacy} finished battles that have no provenance label (made before 2026-12-08); their inputs can't be checked.\n`);
  if (done.length < before) process.stderr.write(`NOTE: ${before - done.length} finished battles ran with other inputs; running them again.\n`);
}

const cases = [];
for (const t of teams) {
  if (!t.side.heroes.some(h => String(h.hero).startsWith('kurumi'))) console.error(`note: ${t.id} has no Kurumi`);
  const mine = baseSide.get(t.base) ?? canon(t.side);
  for (const o of field) {
    if (canon(o.side) === mine) continue;                         // mirror
    for (let seed = 0; seed < seeds; seed++)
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

// report: per team, with differences from its base on the same opponents and seeds
const rows = latestRows(readRows(outFile));
printWarnings(rows);
const mean = a => a.length ? a.reduce((x, y) => x + y, 0) / a.length : NaN;
const se = a => a.length > 1 ? Math.sqrt(a.reduce((x, y) => x + (y - mean(a)) ** 2, 0) / (a.length - 1) / a.length) : NaN;
const byTeam = new Map();
for (const r of rows) { if (!byTeam.has(r.team)) byTeam.set(r.team, []); byTeam.get(r.team).push(r); }
const stat = rs => {
  const z = rs.reduce((a, r) => a + r.zayins, 0), h = rs.reduce((a, r) => a + r.hits, 0);
  const ge = k => rs.reduce((a, r) => a + Object.entries(r.hist).filter(([n]) => +n >= k).reduce((x, [, c]) => x + c, 0), 0);
  return { n: rs.length, margin: mean(rs.map(r => r.margin)), se: se(rs.map(r => r.margin)), win: mean(rs.map(r => +r.win)),
    zpb: z / rs.length, hpz: h / z, ge2: ge(2) / z, ge3: ge(3) / z, kdmg: mean(rs.map(r => r.kurumiDmg)) / 1e6 };
};
const f = (x, d = 2) => Number.isFinite(x) ? x.toFixed(d) : '-';
console.log(`${outFile}: ${rows.length} battles. hits/Z = enemies hit per Zayin; 2+ / 3+ = share of Zayins hitting at least 2 / 3.`);
console.log('team'.padEnd(46), 'n'.padStart(4), 'margin', '  se ', 'win%', ' Z/btl', 'hits/Z', ' 2+ ', ' 3+ ', 'Kur M', '| dMargin', 'dHits/Z', 'dKur M');
const order = [...byTeam.keys()].sort((a, b) => (b.endsWith('--base') - a.endsWith('--base')) || a.localeCompare(b));
for (const id of order) {
  const rs = byTeam.get(id), s = stat(rs);
  const base = [...byTeam.keys()].find(k => k.endsWith('--base') && id.startsWith(k.replace(/--base$/, '') + '--'));
  let d = '';
  if (base && base !== id) {
    const key = r => `${r.opp}|${r.seed}|${r.own}`;
    const bmap = new Map(byTeam.get(base).map(r => [key(r), r]));
    const pairs = rs.filter(r => bmap.has(key(r)));
    if (pairs.length) {
      const sv = stat(pairs), sb = stat(pairs.map(r => bmap.get(key(r))));
      d = `| ${f(sv.margin - sb.margin).padStart(7)} ${f(sv.hpz - sb.hpz).padStart(7)} ${f(sv.kdmg - sb.kdmg, 0).padStart(6)}`;
    }
  }
  console.log(id.padEnd(46), String(s.n).padStart(4), f(s.margin).padStart(6), f(s.se).padStart(5), f(100 * s.win, 0).padStart(4),
    f(s.zpb, 1).padStart(6), f(s.hpz).padStart(6), f(100 * s.ge2, 0).padStart(4), f(100 * s.ge3, 0).padStart(4), f(s.kdmg, 0).padStart(5), d);
}
