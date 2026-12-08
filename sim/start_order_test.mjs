#!/usr/bin/env node
// Start-of-battle ordering test. Runs short battles with the engine's timing hooks (DT_TIMING_HOOKS, see
// sim/engine_host.mjs) and checks the rules in docs/mechanics-notes.md ("Start-of-battle ordering"), the key finding
// in docs/findings.md ("site entry is at 120 ms") and the rows of the start-of-battle priority list (Claude Doc).
//
// Engine-level rules (every passive / skill / buff in the battles):
//   R1  units enter the site (_SiteEnterBattle) at 120 ms
//   R2  a passive on CreateRole / BattlefieldBegin (events 30 / 1) with data delay d first runs at
//       40 + 40 * max(0, ceil(d / 40) - 1) ms (0 -> 40, 33 -> 40, 100 -> 120, 167 -> 200, 250 -> 280);
//       a repeating passive (exe_num_max < 0) runs at once, at 40
//   R3  a passive on site entry (BattleBegin, event 4): the same from 160 ms (0 -> 160, 33 -> 160, 167 -> 320)
//   R4  no active skill starts before 160 ms
//   R5  in the 160 ms frame every start passive (events 30 / 1 / 4) runs before the first skill starts
//   R6  the opening skills (all starting at 160 ms) start in creation order (unit uid); later frames are listed
//   R7a a skill flagged attack_speed_flag advances each frame by ceil(40 x Main_AS x AS_Random x (1 + AS%/100)) ms
//       (AS% clamped to +-400; / (1 - AS%/100) when negative); 40 ms when the flag is off
//   R7b a factor of the skill's first item fires on the first frame after its accumulated time reaches its delay d:
//       begin + 40 * ceil(d / delta) when delta is constant (d = 0: the start frame)
//   R9a in a frame, passives triggered in that frame with no delay run before delayed passives coming due
//   R9b battle start (CreateRole, raised unit by unit): the attacker's team runs all its passives first
//   R9c site entry: passives run by trigger_order, then unit creation order (the doc's tie-break rule)
//   R12 the doc's note: Holy Sword Fragment (trigger_order 0) runs before Ophelia's order-100 battle-start passives
//   R10 a buff's timed factor (exe_begin_time b) first runs at the frame the buff was added + 40 * ceil(b / 40), or one
//       frame later when the buff was added after the buff system's pass in that frame (by a delayed passive, or by a
//       reaction to another buff's timer); Drasill's pulse loop (added at site entry) first heals at 280 ms
// Doc rows (start-of-battle priority list and NP list, at the times written there):
//   R8  each doc cast row: the hero has a skill whose first item has a factor with the doc's wind-up d; when that skill
//       opens the fight (starts at 160) the factor lands where the accumulated per-frame deltas reach d. At delta 40
//       throughout (equal Attack Speed, jitter 1.0) that is 160 + 40 * ceil(d / 40), the doc's time
//   R11 each doc passive row: the hero's buff lands at the doc's time
//
//   node sim/start_order_test.mjs [--tier 30m] [--seeds 0,1] [--verbose] [--dump hero,hero]
// Exit code 1 if a rule fails. Battles run 10.8 s so the 10 s rows are included (about 2 s of CPU each).
process.env.DT_TIMING_HOOKS = '1';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const HERE = path.dirname(fileURLToPath(import.meta.url));
const args = process.argv.slice(2);
const opt = (k, d) => { const i = args.indexOf(k); return i >= 0 ? args[i + 1] : d; };
const tier = opt('--tier', '30m');
const seeds = opt('--seeds', '0,1').split(',').map(Number);
const verbose = args.includes('--verbose');
const dump = (opt('--dump', '') || '').split(',').filter(Boolean); // hero slugs: print their passive runs and buff adds

const { startEngine } = await import('./engine_host.mjs');
const { buildMatch, installHook } = await import('./scenario.mjs');
const { catalog, tables } = await import('./catalog.mjs');

// ---- data ----
const T = tables();
const dec = b => { if (!b) return []; const x = Buffer.from(b, 'base64'); const n = x.readInt32LE(0); return Array.from({ length: n }, (_, i) => x.readInt32LE(4 + 4 * i)); };
const byId = name => new Map(T.rows(name).map(r => [r.id, r]));
const ASK = byId('ASkill'), JUMP = byId('ASkillJump'), ITEM = byId('ASkillItem'), AF = byId('ASkillFactor'), PS = byId('PSkill');
const BUFF = byId('Buff'), BF = byId('BuffFactor');
const heroes = catalog().DF.heroes;
const heroSlug = Object.fromEntries(heroes.map(h => [h.id, h.slug]));
const heroId = Object.fromEntries(heroes.map(h => [h.slug, h.id]));
// an active skill's step_list holds its items in order (ASkillItem), or a jump node (ASkillJump) holding them;
// the factors of the first item count their delays from the skill's start
function firstItemFactors(askillId) {
  const a = ASK.get(askillId); if (!a) return [];
  const first = dec(a.__BIN__step_list)[0];
  const item = ITEM.get(first) ?? ITEM.get(dec(JUMP.get(first)?.__BIN__step_list)[0]);
  return item ? dec(item.__BIN__askill_factor_id).map(id => AF.get(id)).filter(f => f && f.exe_time !== 2) : [];
}
// the hero's active skill whose first item has a factor with delay d (how the doc's cast rows are found)
function docSkill(slug, d) {
  const pre = String(heroId[slug]);
  for (const [id] of ASK) if (String(id).startsWith(pre) && firstItemFactors(id).some(f => f.delay_time === d)) return id;
  return null;
}
const buffOfFactor = new Map();
for (const [id, b] of BUFF) for (const f of dec(b.__BIN__buff_factor)) if (!buffOfFactor.has(f)) buffOfFactor.set(f, id);

// ---- scenarios: the heroes of the priority-list doc and the NP list, both orientations. Slots 0-2 (front row), 4, 6, 8
// put heroes in all three lanes, so column-targeted openers (Faust, Ningrose) find a target. ----
const tmpl = JSON.parse(fs.readFileSync(path.join(HERE, '..', 'teams', 'dark-gaia.json'))).side;
const mk = hs => ({ ...structuredClone(tmpl), heroes: hs.map((h, k) => ({ hero: h, pos: [0, 1, 2, 4, 6, 8][k], order: k })) });
const LINEUPS = [
  [['urd', 'poseidon', 'lilith', 'talos', 'thor', 'quetzal'], ['vivian', 'gabriell', 'azure-dragon', 'hel', 'pinocchio', 'anubis']],
  [['pan-junbao', 'caligula', 'salome', 'xuanwu', 'ophelia', 'drasill'], ['faust', 'ningrose', 'artemis', 'apollo', 'mimir', 'gullveig']],
  [['pompey', 'hypnos', 'hera', 'gaia', 'orion', 'lupin'], ['rin', 'jormungandr', 'scheherazade', 'morgana', 'hades', 'zeus']],
];
// doc cast rows: hero -> wind-ups d (ms) of the effects the doc times (old doc time = 40 + d rounded; new = 160 + d rounded)
const DOC_CASTS = {
  urd: [0], anubis: [100], caligula: [267], lilith: [300, 1018], poseidon: [300], talos: [400], thor: [480], quetzal: [533],
  vivian: [600], gabriell: [800], 'azure-dragon': [830], hel: [920], pinocchio: [1040], 'pan-junbao': [1200],
};
// doc passive rows: [ms, hero, what, label, mode]. what: a buff id (null = any buff from that hero) or {pd: d} = the
// hero's start passive with data delay d runs then (for effects that add no buff). mode 'first' (default): the hero's
// first add of that buff is at ms; 'any': one of its adds is at ms (the buff also comes from another source)
const DOC_PASSIVES = [
  [40, 'pompey', 16031301, 'Axe of Judgment: Commander\'s Intimidation'],
  [40, 'ophelia', 260391202, 'Holy Sword Fragment: Magic Defense +20%'],
  [40, 'xuanwu', 16071305, 'Xuan Wu: 3 Mystic Sun on allies'],
  [80, 'xuanwu', 2004, 'Xuan Wu: Fervor'],
  [120, 'xuanwu', 16074301, 'Xuan Wu: Morale and buff'],
  [120, 'hypnos', 27034201, 'Hypnos: follow-up'],
  [120, 'hera', null, 'Hera (doc row at 120)'],
  [120, 'gaia', null, 'Gaia (doc row at 120)'],
  [120, 'orion', 56031202, 'Orion: energy'],
  [120, 'gullveig', 660292201, 'Lich Soul Box marker'],
  [160, 'faust', 660393202, 'Bottled Homunculus: Stun'],
  [160, 'salome', 160691201, 'Seven Veils: Dodge +900'],
  [160, 'pan-junbao', 36011300, 'Pan Junbao: opener buff'],
  [160, 'scheherazade', 260196301, 'Night Tale Lamp (site-entry part)', 'any'],
  [160, 'drasill', 15014301, 'Drasill: pulse loop buff'],
  [160, 'ningrose', 560595601, 'Ningrose: site-entry debuff'],
  [200, 'apollo', 2004, 'Apollo: Fervor to back row'],
  [200, 'artemis', 570212201, 'Artemis: Darkmoon'],
  [200, 'ningrose', 56052302, 'Scarlet Poison Stamen: Withering Thorn'],
  [200, 'mimir', 560696201, 'Flask of the Well of Wisdom'],
  [240, 'ophelia', 26032301, 'Holy Sword Fragment: Sanctuary'],
  [280, 'artemis', { pd: 250 }, 'Artemis: second buff (CreateRole + 250)'],
  [280, 'hera', 57035203, 'Hera: special (correction to the 120 row)'],
  [320, 'lupin', null, 'Lupin: Prismatic Mechanism (card mark, colour rolled)'],
  [320, 'rin', 2004, 'Rockflow Cut: Fervor'],
  [520, 'artemis', 570213203, 'Artemis: third effect'],
  [800, 'talos', 66041501, 'Talos: Mech Sphere passive (CreateRole + 800)', 'any'],
  [1000, 'jormungandr', 360492201, 'Ringbound Demonblade'],
  [4000, 'pinocchio', { pd: 4000 }, 'Pinocchio: delayed projectile (CreateRole + 4000)'],
  [4520, 'hades', { pd: 4500 }, 'Hades (CreateRole + 4500)'],
  [5000, 'morgana', { pd: 5000 }, 'Morgana: energy top-up (CreateRole + 5000)'],
  [10000, 'ophelia', 26032301, 'Ophelia: first kit Sanctuary', 'any'],
];

// ---- hooks ----
const eng = await startEngine(); installHook();
let ev;
const raw = (w, uid, p) => { try { return Number(w.GetE(uid).GetCompProp().GetProp__World_EnumProp(w, p)); } catch { return NaN; } };
// the engine's GetDeltaMsBySpeed for one 40 ms frame, in its fixed-point arithmetic (values x 4096; 0.01 = 41/4096)
const mul = (a, b) => Math.floor(a * b / 4096), div = (a, b) => Math.floor(a * 4096 / b);
const deltaOf = (w, uid) => {
  const base = raw(w, uid, 1006), jit = raw(w, uid, 27);
  const pct = mul(Math.max(-400 * 4096, Math.min(400 * 4096, raw(w, uid, 151))), 41);
  const v = pct >= 0 ? mul(mul(40 * base, jit), 4096 + pct) : div(mul(40 * base, jit), 4096 - pct);
  return Math.ceil(v / 4096);
};
const LIMIT = 10800;
globalThis.__dtSite = w => ev.push({ k: 'site', t: w.Time.Now });
globalThis.__dtCast = (w, sk, id) => { if (w.Time.Now <= 2000) ev.push({ k: 'cast', t: w.Time.Now, sk, id }); };
globalThis.__dtAFactor = (w, f, sk, hero) => { if (w.Time.Now <= 2000) ev.push({ k: 'af', t: w.Time.Now, f: f._id, sk, hero }); };
globalThis.__dtATick = (w, f, sk, hero, d) => { if (w.Time.Now <= 2000) ev.push({ k: 'tick', t: w.Time.Now, f: f._id, sk, hero, d, want: deltaOf(w, hero) }); };
globalThis.__dtPFactor = (w, f, owner) => { if (w.Time.Now <= LIMIT) ev.push({ k: 'pf', t: w.Time.Now, ps: f.pskillDictId, f: f.dictId, d: f.delayTime, n: f.exeNumMax, owner }); };
globalThis.__dtBFactor = (w, f, b) => { if (w.Time.Now <= 2000) ev.push({ k: 'bf', t: w.Time.Now, f: f.dictId, tar: b.owner, buff: b.dictId, bu: b.UID }); };
globalThis.__dtBuffAdd = (w, tar, b, req) => { if (w.Time.Now <= LIMIT) ev.push({ k: 'add', t: w.Time.Now, tar: tar.UID, buff: b.id, src: req.createRoleUid }); };

// ---- checks ----
const res = {};
const R = (rule, ok, note) => { const r = res[rule] ??= { pass: 0, fail: 0, notes: [] }; ok ? r.pass++ : r.fail++; if (!ok || verbose) r.notes.push((ok ? 'ok   ' : 'FAIL ') + note); };
const info = (rule, note) => { (res[rule] ??= { pass: 0, fail: 0, notes: [] }).notes.push('info ' + note); };
const after = d => 40 * Math.max(0, Math.ceil(d / 40) - 1);
const docSeen = new Map(); // doc row -> observed

for (const [A, B] of LINEUPS) for (const [L, Rt] of [[A, B], [B, A]]) for (const seed of seeds) {
  ev = [];
  const [run] = await eng.run(buildMatch({ tier, left: mk(L), right: mk(Rt) }), [seed], { maxFrames: LIMIT / 40 });
  const units = run.result.units;
  const U = Object.fromEntries(units.map(u => [u.uid, u]));
  const name = uid => heroSlug[U[uid]?.hero] || `entity ${uid}`;
  const tag = `${L[0]}.. vs ${Rt[0]}.. seed ${seed}`;
  ev.forEach((e, i) => (e.i = i));
  const heroUids = new Set(units.filter(u => heroSlug[u.hero]).map(u => u.uid));
  const leftUids = new Set(units.filter(u => heroSlug[u.hero] && L.includes(heroSlug[u.hero])).map(u => u.uid));
  const startOwners = new Set(ev.filter(e => e.k === 'pf' && e.t === 40).map(e => e.owner));
  // a passive's owner is the passive's own entity, not the hero: map it to the hero whose id starts most of its
  // passive ids (hero skills and Noble Phantasm parts carry the hero id as their first four digits)
  const slugUid = {}; for (const u of units) if (heroSlug[u.hero]) (slugUid[heroSlug[u.hero]] ??= []).push(u.uid);
  const votes = new Map();
  for (const e of ev) if (e.k === 'pf') { const h = heroSlug[Math.floor(e.ps / 10 ** (String(e.ps).length - 4))]; if (h && slugUid[h]) { const v = votes.get(e.owner) ?? new Map(); v.set(h, (v.get(h) ?? 0) + 1); votes.set(e.owner, v); } }
  const ownerHero = new Map([...votes].map(([o, v]) => [o, [...v].sort((a, b) => b[1] - a[1])[0][0]]));

  for (const slug of dump) {
    const hs = units.filter(u => heroSlug[u.hero] === slug).map(u => u.uid);
    if (!hs.length) continue;
    console.log(`-- ${tag}: ${slug} (uid ${hs.join(',')})`);
    for (const e of ev) if ((e.k === 'pf' && ownerHero.get(e.owner) === slug) || (e.k === 'add' && hs.includes(e.src)))
      console.log(`   ${e.t} ${e.k === 'pf' ? `passive ${e.ps} factor ${e.f} delay ${e.d} event ${PS.get(e.ps)?.trigger_event}` : `buff ${e.buff} on ${name(e.tar)}`}`);
  }
  // R1
  const sites = ev.filter(e => e.k === 'site');
  R('R1 site entry at 120 ms', sites.length > 0 && sites.every(e => e.t === 120), `${tag}: site entry at ${sites.map(e => e.t).join(', ') || 'never'}`);

  // R2 / R3: first run of each start passive factor (per owner, pskill, factor). A later first run can be legitimate
  // (a condition not met yet), so only early or exact runs count; late ones are listed with --verbose.
  const firstPf = new Map();
  for (const e of ev) if (e.k === 'pf' && startOwners.has(e.owner)) { const key = `${e.owner}/${e.ps}/${e.f}`; if (!firstPf.has(key)) firstPf.set(key, e); }
  for (const e of firstPf.values()) {
    const evt = PS.get(e.ps)?.trigger_event;
    if (evt !== 30 && evt !== 1 && evt !== 4) continue;
    const want = (evt === 4 ? 160 : 40) + (e.n < 0 ? 0 : after(e.d));
    const rule = evt === 4 ? 'R3 site-entry passives: 160 ms + delay' : 'R2 battle-start passives: 40 ms + delay';
    const what = `${tag}: ${name(e.owner)} pskill ${e.ps} factor ${e.f} delay ${e.d}${e.n < 0 ? ' (repeating)' : ''} first ran at ${e.t}, expected ${want}`;
    if (e.t <= want) R(rule, e.t === want, what); else if (verbose) info(rule, 'late ' + what);
  }

  // R4 / R5 / R6
  const casts = ev.filter(e => e.k === 'cast');
  const skHero = new Map(ev.filter(e => e.k === 'af' || e.k === 'tick').map(e => [e.sk, e.hero]));
  R('R4 no skill starts before 160 ms', Math.min(...casts.map(c => c.t)) === 160, `${tag}: earliest skill start ${Math.min(...casts.map(c => c.t))}`);
  const startPf160 = ev.filter(e => e.k === 'pf' && e.t === 160 && [1, 4, 30].includes(PS.get(e.ps)?.trigger_event));
  const at160 = casts.filter(c => c.t === 160);
  const lastP = Math.max(...startPf160.map(e => e.i)), firstC = Math.min(...at160.map(c => c.i));
  R('R5 start passives before skills in the 160 ms frame', lastP < firstC,
    `${tag}: ${startPf160.length} start passives at 160 (last at event ${lastP}), first skill start at event ${firstC}` +
    (lastP > firstC ? `; after it: ${startPf160.filter(e => e.i > firstC).map(e => `${name(e.owner)} ${e.ps}`).join(', ')}` : ''));
  for (const t of [...new Set(casts.map(c => c.t))]) {
    const order = casts.filter(c => c.t === t).map(c => skHero.get(c.sk)).filter(h => heroUids.has(h));
    if (order.length < 2) continue;
    const ok = order.every((h, k) => k === 0 || h > order[k - 1]), what = `${tag}: frame ${t}: ${order.map(h => `${name(h)}(${h})`).join(' ')}`;
    if (t === 160) R('R6 opening skills (160 ms) start in creation order', ok, what);
    else if (!ok) info('R6 opening skills (160 ms) start in creation order', 'later frame, not in creation order: ' + what);
  }

  // R7: every skill started in the first 1.2 s: per-frame delta and first-item factor timing
  for (const c of casts.filter(c => c.t <= 1200)) {
    const hero = skHero.get(c.sk); if (!heroUids.has(hero)) continue;
    const flag = ASK.get(c.id)?.attack_speed_flag;
    const ticks = ev.filter(e => e.k === 'tick' && e.sk === c.sk && e.i > c.i);
    for (const f of firstItemFactors(c.id)) {
      const ft = ticks.filter(e => e.f === f.id);
      const fire = ev.find(e => e.k === 'af' && e.sk === c.sk && e.f === f.id && e.i > c.i);
      if (!fire || !ft.length) continue;
      if (ft[0].t !== c.t) { R('R7b first-item factor fires once its accumulated time reaches d', false, `${tag}: ${name(hero)} skill ${c.id} factor ${f.id}: first tick at ${ft[0].t}, skill started ${c.t}`); continue; }
      let acc = 0, firedAt = null;
      for (const e of ft) {
        if (e.t > fire.t) break;
        R('R7a per-frame delta = ceil(40 x speed)', e.d === (flag ? e.want : 40), `${tag}: ${name(hero)} skill ${c.id} at ${e.t}: delta ${e.d}, formula ${flag ? e.want : 40}`);
        if (acc >= f.delay_time) { firedAt = e.t; break; }
        acc += e.d;
      }
      if (firedAt == null && f.delay_time === 0) firedAt = c.t;
      R('R7b first-item factor fires once its accumulated time reaches d', fire.t === firedAt, `${tag}: ${name(hero)} skill ${c.id} factor ${f.id} d ${f.delay_time}: fired ${fire.t}, rule gives ${firedAt}`);
    }
  }

  // R8: doc cast rows
  for (const [slug, ds] of Object.entries(DOC_CASTS)) {
    if (!L.includes(slug) && !Rt.includes(slug)) continue;
    for (const d of ds) {
      const key = `${slug} d ${d}`;
      const id = docSkill(slug, d);
      if (!id) { R('R8 doc cast rows', false, `${slug}: no skill of hers/his has a first-item factor with delay ${d}`); continue; }
      const c = casts.find(c => c.id === id);
      if (!c || c.t !== 160) { if (!docSeen.has(key)) docSeen.set(key, null); if (verbose) info('R8 doc cast rows', `${tag}: ${slug} skill ${id} ${c ? 'starts at ' + c.t + ' (not the opener here)' : 'not cast'}`); continue; }
      const f = firstItemFactors(id).find(f => f.delay_time === d);
      const fire = ev.find(e => e.k === 'af' && e.sk === c.sk && e.f === f.id && e.i > c.i);
      const ds2 = ev.filter(e => e.k === 'tick' && e.sk === c.sk && e.f === f.id && e.i > c.i && e.t <= (fire?.t ?? 0)).map(e => e.d);
      let acc = 0, k = 0; while (k < ds2.length && acc < d) acc += ds2[k++];
      const want = 160 + 40 * k, atDoc = 160 + 40 * Math.ceil(d / 40);
      docSeen.set(key, true);
      R('R8 doc cast rows', fire?.t === want, `${tag}: ${slug} skill ${id} factor ${f.id} d ${d}: landed ${fire?.t ?? 'never'} (per-frame delta ${Math.min(...ds2)}-${Math.max(...ds2)}); at delta 40 throughout: ${atDoc}`);
    }
  }

  // R9: first runs of start passives. a) in one frame, instant ones (delay 0, triggered this frame) run before delayed
  // ones; b) within each kind and trigger, the attacker's (left) run first
  const groups = new Map(), seenRun = new Set(), kinds = new Map();
  for (const e of ev) {
    if (e.k !== 'pf' || !ownerHero.has(e.owner) || e.t > 400) continue;
    const evt = PS.get(e.ps)?.trigger_event; if (![1, 4, 30].includes(evt)) continue;
    const id = `${e.owner}/${e.ps}/${e.f}`; if (seenRun.has(id)) continue; seenRun.add(id);
    const kind = e.d > 0 && e.n >= 0 ? 'delayed' : 'instant';
    const key = `${e.t} ${evt === 4 ? 'site entry' : 'battle start'} ${kind}`;
    (groups.get(key) ?? groups.set(key, []).get(key)).push(e);
    ((kinds.get(e.t) ?? kinds.set(e.t, { instant: [], delayed: [] }).get(e.t))[kind]).push(e.i);
  }
  for (const [key, es] of groups) {
    const sides = es.map(e => L.includes(ownerHero.get(e.owner)) ? 'L' : 'R');
    const what = `${tag}: ${key}: ${es.map((e, k) => sides[k] + ':' + ownerHero.get(e.owner) + '/' + e.ps + '(order ' + PS.get(e.ps)?.trigger_order + ', entity ' + e.owner + ')').join(' ')}`;
    if (key.includes('battle start')) {
      // CreateRole is raised unit by unit, so the attacker's whole team runs its battle-start passives first
      if (sides.includes('L') && sides.includes('R')) R('R9b battle start: the attacker\'s team runs its passives first', sides.lastIndexOf('L') < sides.indexOf('R'), what);
    } else {
      // site entry: the doc says units go in creation order (attacker's units first), by trigger_order within a unit
      const uidOf = e => Math.min(...(slugUid[ownerHero.get(e.owner)] ?? [0]));
      const rank = es.map(e => (PS.get(e.ps)?.trigger_order ?? 0) * 2 ** 20 + uidOf(e));
      R('R9c site entry: passives run by trigger_order, then unit creation order', rank.every((r, k) => k === 0 || r >= rank[k - 1]), what);
    }
  }
  // R12: the doc's note that Holy Sword Fragment (trigger order 0) runs before Ophelia's order-100 battle-start passives
  if (L.includes('ophelia') || Rt.includes('ophelia')) {
    const runs = ev.filter(e => e.k === 'pf' && e.t === 40 && ownerHero.get(e.owner) === 'ophelia' && PS.get(e.ps)?.trigger_event === 30);
    const hsf = runs.filter(e => String(e.ps).startsWith('26039')), own = runs.filter(e => !String(e.ps).startsWith('26039') && PS.get(e.ps)?.trigger_order === 100);
    if (hsf.length && own.length) R('R12 Holy Sword Fragment (order 0) before Ophelia\'s order-100 passives', Math.max(...hsf.map(e => e.i)) < Math.min(...own.map(e => e.i)),
      `${tag}: ${runs.map(e => e.ps + '(order ' + PS.get(e.ps)?.trigger_order + ')').join(' ')}`);
  }
  for (const [t, k] of kinds) if (k.instant.length && k.delayed.length)
    R('R9a instant passives before delayed ones in a frame', Math.max(...k.instant) < Math.min(...k.delayed), `${tag}: frame ${t}: ${k.instant.length} instant, ${k.delayed.length} delayed`);

  // R10: buff timers
  const firstBf = new Map();
  for (const e of ev) if (e.k === 'bf') { const key = `${e.bu}/${e.f}`; if (!firstBf.has(key)) firstBf.set(key, e); }
  for (const e of firstBf.values()) {
    const fr = BF.get(e.f); if (!fr || !(fr.exe_begin_time > 0)) continue;
    const buff = e.buff;
    const add = ev.filter(a => a.k === 'add' && a.buff === buff && a.tar === e.tar && a.i < e.i).pop();
    if (!add) continue;
    // counting starts in the add frame when the buff system ticks after the add, else on the next frame (a buff added
    // by a delayed passive, or by a reaction to another buff's timer in the buff system's own pass)
    const base = add.t + 40 * Math.ceil(fr.exe_begin_time / 40);
    R('R10 buff timer = buff added + 40 ceil(b / 40), or one frame later (system order)', e.t === base || e.t === base + 40,
      `${tag}: buff ${buff} factor ${e.f} (b ${fr.exe_begin_time}) on ${name(e.tar)}: added ${add.t}, first ran ${e.t} (${e.t === base ? 'same-frame count' : e.t === base + 40 ? 'next-frame count' : 'neither'}; rule ${base} / ${base + 40})`);
    if (buff === 15014301) R('R10 Drasill first heal pulse at 280 ms', e.t === 280, `${tag}: Drasill loop buff added ${add.t}, first pulse ${e.t}`);
  }

  // R11: doc passive rows
  for (const [ms, slug, what, label, mode = 'first'] of DOC_PASSIVES) {
    if (!L.includes(slug) && !Rt.includes(slug)) continue;
    const hs = units.filter(u => heroSlug[u.hero] === slug).map(u => u.uid);
    if (what && what.pd != null) {
      const runs = ev.filter(e => e.k === 'pf' && ownerHero.get(e.owner) === slug && e.d === what.pd).map(e => e.t);
      R('R11 doc passive rows', runs.includes(ms), `${tag}: ${ms} ms ${label}: passive with delay ${what.pd} ran at ${runs.join(', ') || 'never'}`);
      continue;
    }
    const adds = ev.filter(e => e.k === 'add' && hs.includes(e.src) && (what == null || e.buff === what));
    const ok = what == null || mode === 'any' ? adds.some(e => e.t === ms) : adds[0]?.t === ms;
    const times = [...new Set(adds.map(e => e.t))];
    R('R11 doc passive rows', ok, `${tag}: ${ms} ms ${label}: ${what == null || mode === 'any' ? 'added at ' + (times.filter(t => t <= ms + 400).join(', ') || 'never') : 'first added at ' + (adds[0]?.t ?? 'never')}`);
  }
}
for (const [key, seen] of docSeen) if (seen === null) info('R8 doc cast rows', `${key}: never the opening skill in these battles (not checked)`);

// ---- report ----
let failed = 0;
for (const [rule, r] of Object.entries(res).sort()) {
  console.log(`${r.fail ? 'FAIL' : 'PASS'}  ${rule}: ${r.pass} ok, ${r.fail} failed`);
  if (r.fail) failed++;
  const shown = verbose ? r.notes : r.notes.filter(n => !n.startsWith('ok')).slice(0, 30);
  for (const n of shown) console.log('      ' + n);
}
process.exit(failed ? 1 : 0);
