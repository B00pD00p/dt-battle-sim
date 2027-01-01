#!/usr/bin/env node
// Kotori's knockback (Scarlet Flame Rondo, ASkill 16103001): how often she casts it, how many enemy heroes each cast
// shoves, slams and interrupts, per team variant over full battles against a field. 2026-12-28, round v59.
//   node sim/rondo_probe.mjs <variant dir | team.json>... --field teams-global [--tier 30m] [--seeds 4] [--seed-start 0] --out results/x.jsonl [--workers N]
// Ids (docs/mechanics-notes.md "Kotori"): swings = damage action 16103301; shove = UniversalMove 16103402 (12 pulses while
// she dashes); slam = damage 16103305 + attack state 16103304 (heavy knockback, stops the target's running skill; control
// immune targets take the damage only). Resumes from --out. Analysis: analysis/rondo_report.py.
import fs from 'node:fs';
import path from 'node:path';
import { fork } from 'node:child_process';
import { fileURLToPath } from 'node:url';

const KOTORI = 1610, RONDO = 16103001, OD = 16102001, PUSH = 16103402, STATE = 16103304, SWING = 16103301, SLAM = 16103305;
const REBIRTH = new Set([16101203, 16101211, 16101213]);
const args = process.argv.slice(2);
const opt = (k, d) => { const i = args.indexOf(k); return i >= 0 ? args.splice(i, 2)[1] : d; };

if (process.env.DT_PROBE_CHILD) {
  const { startEngine } = await import('./engine_host.mjs');
  const { buildMatch, installHook } = await import('./scenario.mjs');
  const { summarize } = await import('./run.mjs');
  const { envInfo, shortHash } = await import('./provenance.mjs');
  const eng = await startEngine(); installHook();
  const { env } = envInfo(), at = new Date().toISOString().slice(0, 10);
  let ev = [], uids = new Set();
  const xy = (w, uid) => { const p = w.GetE(uid)?.GetCompPosition()?.pos; return p ? [p.x, p.y] : null; };
  // the hook passes the skill's own entity; its owner is the caster
  globalThis.__dtCast = (w, skill, id) => {
    if (id !== RONDO && id !== OD) return;
    const uid = w.GetE(skill)?.GetCompASkill()?.OwnerUid;
    const pos = {};
    for (const u of uids) { const p = xy(w, u); if (p) pos[u] = p; }
    ev.push({ k: 'cast', id, t: w.Time.Now, src: uid, pos });
  };
  globalThis.__dtMove = (w, row, src, tar) => { uids.add(src); uids.add(tar); if (row?.id === PUSH) ev.push({ k: 'push', t: w.Time.Now, src, tar }); };
  globalThis.__dtAState = (w, row, src, tar) => {
    if (row.id !== STATE) return;
    const own = tar.GetCompSkillOwner?.();
    const sk = own?.PlayingSkill() ? own.GetPlayingASkill(w) : null;
    const c = sk?.GetCompASkill?.() ?? sk;
    ev.push({ k: 'state', t: w.Time.Now, src, tar: tar.UID, sk: c?.DictId ?? null, type: c?.SkillType ?? null });
  };
  globalThis.__dtHit = (w, req, tar, action) => { uids.add(tar); if (action === SWING || action === SLAM) ev.push({ k: action === SLAM ? 'slam' : 'swing', t: w.Time.Now, src: req.srcRoleEntity, tar }); };
  globalThis.__dtBuffAdd = (w, e, b, t) => { uids.add(e.UID); if (REBIRTH.has(+b.id)) ev.push({ k: 'reb', t: w.Time.Now, tar: e.UID }); };
  const { cases, tier } = await new Promise(res => process.once('message', res));
  for (const c of cases) {
    ev = []; uids = new Set();
    const m = buildMatch({ tier, left: c.left, right: c.right });
    const [r] = await eng.run(m, [c.seed]);
    const s = summarize(r.result), N = globalThis.__dtNum, ownLeft = c.own === 'left';
    const U = r.result.units, hero = Object.fromEntries(U.map(u => [u.uid, u.hero]));
    const kU = U.find(u => u.hero === KOTORI && u.self === ownLeft)?.uid;
    const foes = new Set(U.filter(u => u.self !== ownLeft && u.formate !== 9).map(u => u.uid));
    const isFoe = u => foes.has(u);
    const casts = ev.filter(e => e.k === 'cast' && e.id === RONDO && e.src === kU);
    const near = (e, d) => { const k = e.pos[kU]; if (!k) return null; let n = 0; for (const f of foes) { const p = e.pos[f]; if (p && Math.hypot(N(p[0]) - N(k[0]), N(p[1]) - N(k[1])) <= d) n++; } return n; };
    const rondos = casts.map((e, i) => {
      const end = Math.min(casts[i + 1]?.t ?? Infinity, e.t + 3500);
      const w = ev.filter(x => x.src === kU && x.t >= e.t && x.t < end && x.k !== 'cast' && isFoe(x.tar));
      const set = k => new Set(w.filter(x => x.k === k).map(x => x.tar));
      const st = w.filter(x => x.k === 'state');
      const all = ev.some(x => x.k === 'slam' && x.src === kU && x.t >= e.t && x.t < end);
      return { t: e.t, near: near(e, 1.5), near3: near(e, 3), pushed: set('push').size, pulses: w.filter(x => x.k === 'push').length,
        swung: set('swing').size, swings: w.filter(x => x.k === 'swing').length, slam: set('slam').size, stag: new Set(st.map(x => x.tar)).size, slamAny: all,
        int: st.map(x => [hero[x.tar], x.type, x.sk]) , who: [...set('push')].map(u => hero[u]) };
    });
    const kot = s.units.find(u => u.hero === KOTORI && (u.side === 'left') === ownLeft);
    process.stdout.write(JSON.stringify({
      name: c.name, team: c.team, base: c.base, opp: c.opp, seed: c.seed, own: c.own, ms: s.ms, timeUp: s.timeUp,
      margin: ownLeft ? s.margin : -s.margin, win: ownLeft ? !!s.win : !s.win,
      kDmg: kot?.dmg, kTaken: kot?.taken, kHeal: kot?.heal, kFellAt: kot?.fellAt ?? null,
      rebirthAt: ev.filter(e => e.k === 'reb' && e.tar === kU).map(e => e.t),
      ods: ev.filter(e => e.k === 'cast' && e.id === OD && e.src === kU).map(e => e.t), rondos,
      pu: s.units.map(u => [u.side, u.hero, u.dmg, u.heal, u.taken, u.fellAt]),
      prov: { env, input: shortHash(globalThis.__dtLastInput + '|10000'), at },
    }) + '\n');
  }
  process.disconnect?.();
  process.exit(0);
}

const tier = opt('--tier', '30m'), seeds = Number(opt('--seeds', 4)), seed0 = Number(opt('--seed-start', 0)), fieldDir = opt('--field', 'teams-global');
const out = opt('--out', null);
const { defaultWorkers } = await import('./run.mjs');
const { loadTeams } = await import('./league.mjs');
const workers = Number(opt('--workers', defaultWorkers()));
if (!args.length || !out) { console.error('usage: node sim/rondo_probe.mjs <dir|team.json>... --field <dir> [--seeds 4] --out <file>'); process.exit(1); }
const teams = args.flatMap(a => loadTeams(a)), field = loadTeams(fieldDir);
const { readRows, latestRows } = await import('./provenance.mjs');
const done = new Set((fs.existsSync(out) ? latestRows(readRows(out)) : []).map(d => `${d.name}|${d.seed}`));
const cases = [];
for (let seed = seed0; seed < seed0 + seeds; seed++) for (const o of field) for (const own of ['left', 'right']) for (const t of teams) {
  const name = `${t.id} ${own === 'left' ? 'ATT' : 'DEF'} ${o.id}`;
  if (done.has(`${name}|${seed}`)) continue;
  cases.push({ name, team: t.id, base: t.base, opp: o.id, seed, own, left: own === 'left' ? t.side : o.side, right: own === 'left' ? o.side : t.side });
}
fs.mkdirSync(path.dirname(out), { recursive: true });
const stream = fs.createWriteStream(out, { flags: 'a' });
const n = Math.max(1, Math.min(workers, cases.length));
process.stderr.write(`${cases.length} battles on ${n} workers -> ${out}\n`);
let count = 0;
await Promise.all(Array.from({ length: n }, (_, k) => new Promise((resolve, reject) => {
  const child = fork(fileURLToPath(import.meta.url), [], { env: { ...process.env, DT_PROBE_CHILD: '1', DT_HIT_HOOK: '1', DT_TIMING_HOOKS: '1', DT_MOVE_HOOK: '1', DT_EXPOSE_BATTLE: '1' }, stdio: ['ignore', 'pipe', 'inherit', 'ipc'] });
  child.send({ cases: cases.filter((_, i) => i % n === k), tier });
  let buf = '';
  child.stdout.on('data', d => {
    buf += d; let i;
    while ((i = buf.indexOf('\n')) >= 0) {
      const line = buf.slice(0, i); buf = buf.slice(i + 1);
      if (!line.startsWith('{')) continue;
      stream.write(line + '\n');
      if (++count % 50 === 0) process.stderr.write(`${count}/${cases.length} ${new Date().toISOString().slice(11, 19)}\n`);
    }
  });
  child.on('exit', code => code === 0 ? resolve() : reject(new Error(`probe worker exited ${code}`)));
})));
stream.end();
