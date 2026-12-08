// Faust's meta jobs in real battles: opening strike (incl. the enemy wyrm), the NP stun, Krul as a distraction.
// node experiments/faust-early/role.mjs <buildsJSON> <seeds> [opponents...]   builds: {"name": {faust overrides}}
import fs from 'node:fs';
const root = '/home/claude/dt-battle-sim/'; process.chdir(root);
const { startEngine } = await import(root + 'sim/engine_host.mjs');
const { buildMatch, installHook } = await import(root + 'sim/scenario.mjs');
const { catalog } = await import(root + 'sim/catalog.mjs');
const H = Object.fromEntries(catalog().DF.heroes.map(h => [h.id, h.slug]));
const builds = JSON.parse(process.argv[2]), seeds = +process.argv[3];
const opps = process.argv.slice(4).length ? process.argv.slice(4) : ['red-poseidon', 'dark-global', 'ow-global', 'green-kurumi', 'blue-tohka'];
const team = JSON.parse(fs.readFileSync('experiments/v20/new/otherworld-faust.json')).side;
const eng = await startEngine(); installHook();
let st;
globalThis.__dtBuffAdd = (w, e, b, t) => {
  const ent = w.GetE(e.UID); const mc = ent && ent.GetCompMinion && ent.GetCompMinion();
  if (mc && (mc.dictId === 66039501 || mc.dictId === 66032501) && mc.createrRoleUid === st.faust && !st.krul.includes(e.UID)) { st.krul.push(e.UID); st.krulAt.push(w.Time.Now); }
  if (b.id === 660393202) st.stuns.push({ t: w.Time.Now, tar: e.UID });
};
const out = [];
for (const [bname, over] of Object.entries(builds)) for (const opp of opps) for (let s = 0; s < seeds; s++) for (const side of ['L', 'R']) {
  const me = structuredClone(team); const fh = me.heroes.find(h => h.hero === 'faust');
  if (over.pos !== undefined) { const o = me.heroes.find(h => h.pos === over.pos); if (o) o.pos = fh.pos; }
  Object.assign(fh, over);
  const op = JSON.parse(fs.readFileSync(`teams-global/${opp}.json`)).side;
  const sc = { tier: '30m', left: side === 'L' ? me : op, right: side === 'L' ? op : me };
  const [r0] = await eng.run(buildMatch(sc), [s], { maxFrames: 1 });
  st = { faust: r0.result.units.find(u => u.self === (side === 'L') && u.hero === 6603).uid, krul: [], krulAt: [], stuns: [] };
  const [r] = await eng.run(buildMatch(sc), [s], { maxFrames: 25 * 90, record: true });
  const res = r.result, U = Object.fromEntries(res.units.map(u => [u.uid, u]));
  const mine = u => u.self === (side === 'L');
  const ev = res.timeline.events;
  const strike = ev.filter(e => e.k === 'hit' && e.src === st.faust && e.t <= 200 && e.v < 0).map(e => ({ tar: U[e.tar] ? (U[e.tar].formate === 9 ? 'WYRM' : H[U[e.tar].hero]) : 'x', dmg: -e.v, pct: U[e.tar] ? -e.v / U[e.tar].hpMax : null, crit: e.crit }));
  const k = st.krul[0];
  const kDead = ev.find(e => e.k === 'dead' && e.uid === k);
  const onK = ev.filter(e => e.k === 'hit' && e.tar === k && e.v < 0 && U[e.src] && !mine(U[e.src]));
  const enemyDmg = ev.filter(e => e.k === 'hit' && e.v < 0 && U[e.src] && !mine(U[e.src]) && e.tar !== e.src);
  const w = t => ({ krul: onK.filter(e => e.t <= t).reduce((a, e) => a - e.v, 0), all: enemyDmg.filter(e => e.t <= t).reduce((a, e) => a - e.v, 0) });
  const wyrm = res.units.find(u => !mine(u) && u.formate === 9);
  const tot = res.totals;
  const fs_ = res.units.filter(u => mine(u) && u.formate !== 9), os_ = res.units.filter(u => !mine(u) && u.formate !== 9);
  const frac = L => L.reduce((a, u) => a + tot[u.uid].hpEnd, 0) / L.reduce((a, u) => a + u.hpMax, 0);
  out.push({ build: bname, opp, seed: s, side, win: (res.win === (side === 'L')), margin: +(frac(fs_) - frac(os_)).toFixed(3), ms: res.ms,
    strike, stuns: st.stuns.filter(x => U[x.tar] && !mine(U[x.tar])).map(x => ({ t: x.t, tar: U[x.tar].formate === 9 ? 'WYRM' : H[U[x.tar].hero] })),
    krulAt: st.krulAt[0] ?? null, krulDied: kDead ? kDead.t : null, krulHitsTaken: onK.length, absorb10: w(10000), absorb20: w(20000),
    wyrmHp: wyrm ? +(tot[wyrm.uid].hpEnd / wyrm.hpMax).toFixed(3) : null, wyrmFell: wyrm ? tot[wyrm.uid].fellAt : null, faustFell: tot[st.faust].fellAt });
  process.stderr.write('.');
}
fs.writeFileSync(process.env.OUT || '/tmp/faustopt/res/role.json', JSON.stringify(out));
