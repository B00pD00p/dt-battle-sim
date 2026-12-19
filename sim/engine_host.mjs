// Runs the hideoutgacha battle-simulator engine (a Web Worker bundle) headless in Node.
// Usage: import { startEngine } from './engine_host.mjs'; const eng = await startEngine(); await eng.run(match, seeds, opts)
// Site files are read from $DT_LOCAL/site (engine chunks) and $DT_LOCAL/site (data/*.json.gz); see docs/data-sources.md.
import fs from 'node:fs';
import { fileURLToPath } from 'node:url';
import path from 'node:path';
import vm from 'node:vm';
import zlib from 'node:zlib';

const LOCAL = process.env.DT_LOCAL || path.join(path.dirname(fileURLToPath(import.meta.url)), '..', 'local');

function findFile(dir, re) {
  const f = fs.readdirSync(dir).find(n => re.test(n));
  if (!f) throw new Error(`no file matching ${re} in ${dir}`);
  return path.join(dir, f);
}

// Speed patches. Each one leaves the battle logic untouched (checked by sim/check_speedups.mjs: results must be
// identical with DT_NO_SPEEDUPS=1). They remove garbage the transpiled C# containers create:
// - HashSet<int>.Clear rebuilt every slot of the backing array (new struct per slot) on every clear, even when
//   nothing had been added. Slots at index >= count are never read before Add overwrites them, so only the used
//   slots are reset, and an empty set skips the work.
// - Lookups copied each hash entry (a C# struct copy, `_cp()`) just to read it. Read-only loops now read in place.
const SPEEDUPS = [
  ['Clear(){this._num=0,this._count=0,this._freeLink=-1,ew(this._buckets,0,this._buckets.length,0),ew(this._link,0,this._link.length,()=>new dQ),this._operation=this._operation+1|0}',
   'Clear(){let c=this._count;this._num=0,this._count=0,this._freeLink=-1,0!==c&&(ew(this._buckets,0,this._buckets.length,0),ew(this._link,0,c,()=>new dQ)),this._operation=this._operation+1|0}'],
  ['if((_=this._link[l]._cp()).hash_===i&&this._KeyEquals(', 'if((_=this._link[l]).hash_===i&&this._KeyEquals('],
  ['if((l=this._link[o]._cp()).hash_===e&&this._KeyEquals(tJ(l.key),tJ(t)))return o;', 'if((l=this._link[o]).hash_===e&&this._KeyEquals(tJ(l.key),tJ(t)))return o;'],
  ['if((o=this._link[e]._cp()).next_>=-1&&', 'if((o=this._link[e]).next_>=-1&&'],
  ['if((l=this._link[o]._cp()).hash_===e&&l.key===t)return!0;', 'if((l=this._link[o]).hash_===e&&l.key===t)return!0;'],
  ['if((l=this._link[o]._cp()).hash_===e&&l.key===t)return!1;', 'if((l=this._link[o]).hash_===e&&l.key===t)return!1;'],
];
function applySpeedups(src) {
  for (const [a, b] of SPEEDUPS) {
    const n = src.split(a).length - 1;
    if (n !== 1) throw new Error(`speedup patch matched ${n} times (engine changed?); run with DT_NO_SPEEDUPS=1 or update sim/engine_host.mjs: ${a.slice(0, 60)}`);
    src = src.replace(a, b);
  }
  return src;
}

// Game-data overrides applied to core.json before the engine loads it. Default: overrides/live-overrides.json
// (live-game values from dtwiki that differ from the site's data). DT_OVERRIDES = comma-separated override files
// (paths relative to the repo, '' for none) replaces the default list; e.g. add overrides/candidate-overrides.json
// for unconfirmed fixes. Each override: { table, id, field, old, new }; `old` must match (else the data changed and
// the override is refused); a list value is written to the field's __BIN__ int-list form.
const REPO = path.join(path.dirname(fileURLToPath(import.meta.url)), '..');
export function overrideFiles() {
  const env = process.env.DT_OVERRIDES;
  return (env === undefined ? 'overrides/live-overrides.json' : env).split(',').map(s => s.trim()).filter(Boolean).map(f => path.resolve(REPO, f));
}
function encodeInts(list) {
  const b = Buffer.alloc(4 + 4 * list.length);
  b.writeInt32LE(list.length, 0);
  list.forEach((v, i) => b.writeInt32LE(v, 4 + 4 * i));
  return b.toString('base64');
}
function decodeInts(s) {
  const b = Buffer.from(s || '', 'base64');
  if (b.length < 4) return [];
  return Array.from({ length: b.readInt32LE(0) }, (_, i) => b.readInt32LE(4 + 4 * i));
}
let _core;
// Guild Conquest boss stage site 3301 (see conquestCopies): one search / battle position per player, so five players
// can stand on it. Only the Union Conquer stages use this site.
function conquestSite(data) {
  const t = data.tables.CopySite;
  const row = t.rows.find(r => r[t.cols.indexOf('id')] === 3301);
  if (!row) return;
  const strs = v => { const n = Buffer.alloc(4); n.writeInt32LE(v.length); return Buffer.concat([n, ...v.map(x => { const e = Buffer.from(x); const l = Buffer.alloc(4); l.writeInt32LE(e.length); return Buffer.concat([l, e]); })]).toString('base64'); };
  const five = strs([0, 1, 2, 3, 4].map(i => `${i}-3301`));
  for (const c of ['__BIN__battle_pos_array', '__BIN__search_pos_array']) row[t.cols.indexOf(c)] = five;
}
function patchedCore(file) {
  if (_core) return _core;
  const files = overrideFiles();
  const data = JSON.parse(zlib.gunzipSync(fs.readFileSync(file)).toString('utf8'));
  conquestSite(data);
  for (const f of files) for (const o of JSON.parse(fs.readFileSync(f, 'utf8')).overrides) {
    const t = data.tables[o.table];
    if (!t) throw new Error(`override ${o.what}: no table ${o.table} (it may be sharded; not supported)`);
    const idc = t.cols.indexOf('id');
    const row = t.rows.find(r => Number(r[idc]) === o.id);
    if (!row) throw new Error(`override ${o.what}: no ${o.table} row ${o.id}`);
    const bin = !t.cols.includes(o.field) && t.cols.includes('__BIN__' + o.field);
    const c = t.cols.indexOf(bin ? '__BIN__' + o.field : o.field);
    if (c < 0) throw new Error(`override ${o.what}: no field ${o.field} in ${o.table}`);
    const cur = bin ? decodeInts(row[c]) : row[c];
    if (JSON.stringify(cur) !== JSON.stringify(o.old)) throw new Error(`override ${o.what}: ${o.table} ${o.id} ${o.field} is ${JSON.stringify(cur)}, expected ${JSON.stringify(o.old)}`);
    row[c] = bin ? encodeInts(o.new) : o.new;
  }
  return (_core = zlib.gzipSync(Buffer.from(JSON.stringify(data))));
}

// Guild Conquest boss stages (copies 9200101-9200310, Copy shards 4 / 5): the data gives each stage one player slot
// (`player_search` ["0"], `player_birth` [3301]), but in game the account's five teams fight the boss together
// (user, 2026-12-18; docs/mechanics-notes.md). Modelling assumption: widen both to five entries, so the four teams of
// four join as extra players on the same formation (they stand where the main team's slots are, so boss area hits can
// reach more of them than in game). A one-team run builds exactly as before.
function conquestCopies(file) {
  const b = fs.readFileSync(file);
  const data = JSON.parse(zlib.gunzipSync(b).toString('utf8'));
  const id = data.cols.indexOf('id'), ps = data.cols.indexOf('__BIN__player_search'), pb = data.cols.indexOf('__BIN__player_birth');
  const strs = v => { const n = Buffer.alloc(4); n.writeInt32LE(v.length); return Buffer.concat([n, ...v.map(x => { const e = Buffer.from(x); const l = Buffer.alloc(4); l.writeInt32LE(e.length); return Buffer.concat([l, e]); })]).toString('base64'); };
  const ints = v => { const o = Buffer.alloc(4 * (v.length + 1)); o.writeInt32LE(v.length, 0); v.forEach((x, i) => o.writeInt32LE(x, 4 * (i + 1))); return o.toString('base64'); };
  for (const r of data.rows) {
    if (!(r[id] >= 9200101 && r[id] <= 9200310)) continue;
    r[ps] = strs(Array(5).fill('0'));
    const birth = Buffer.from(r[pb], 'base64');
    r[pb] = ints(Array(5).fill(birth.readInt32LE(4)));
  }
  return zlib.gzipSync(Buffer.from(JSON.stringify(data)));
}

// Table shards in the site folder (<Table>.<n>.json.gz, e.g. Copy.13.json.gz, Monsters.145.json.gz). PvE stages
// (Wyrmbone Ruins) need Copy / CopyEnemy / Monsters / MonsterMyths shards; the engine loads the ones a stage needs while
// building it, but a shard first needed mid-battle (a summon, say) makes the site's worker ask for a restart with that
// shard preloaded. Preloading every shard present avoids that; arena battles read none of them, so their results don't
// change (sim/check_speedups.mjs-style check: `node sim/selftest.mjs` stat snapshot and determinism).
export function shardFiles(siteDir = path.join(LOCAL, 'site')) {
  return fs.existsSync(siteDir) ? fs.readdirSync(siteDir).map(n => n.match(/^([A-Za-z]+\.\d+)\.json\.gz$/)).filter(Boolean).map(m => m[1]).sort() : [];
}

export async function startEngine({ preload = 'all', siteDir = path.join(LOCAL, 'site'), log = false } = {}) {
  if (preload === 'all') preload = shardFiles(siteDir);
  const listeners = [];
  const self = globalThis.self = globalThis;
  self.postMessage = msg => { for (const l of listeners.slice()) l(msg); };
  self.importScripts = (...urls) => {
    for (const u of urls) {
      const base = u.split('/').pop();
      const file = path.join(siteDir, base);
      vm.runInThisContext(fs.readFileSync(file, 'utf8'), { filename: base });
    }
  };
  const realFetch = globalThis.fetch;
  globalThis.fetch = async (url, ...rest) => {
    const m = String(url).match(/\/data\/dt-sim\/([^?]+)/);
    if (!m) return realFetch(url, ...rest);
    const file = path.join(siteDir, m[1]);
    if (!fs.existsSync(file)) {
      if (/^[A-Za-z]+\.\d+\.json\.gz$/.test(m[1])) throw new Error(`table shard ${m[1]} is not in ${siteDir} (save it from /data/dt-sim/${m[1]}; docs/data-sources.md)`);
      return new Response(null, { status: 404 });
    }
    if (m[1] === 'core.json.gz') return new Response(patchedCore(file));
    if (m[1] === 'Copy.4.json.gz' || m[1] === 'Copy.5.json.gz') return new Response(conquestCopies(file));
    return new Response(fs.readFileSync(file));
  };
  let src = fs.readFileSync(findFile(siteDir, /^97801\..*\.js$/), 'utf8');
  // Hook: lets us edit each side's account data (artifact levels, howlkins, wyrmspell quality...) after the
  // engine builds it from the match, before the battle is created. See sim/account.mjs.
  const anchor = '{copy:10,players:[t,DF(o.right,0x3b9aca02,2)]}';
  if (!src.includes(anchor)) throw new Error('engine changed: arena anchor not found; update sim/engine_host.mjs');
  src = src.replace(anchor, '{copy:10,players:globalThis.__dtPlayers([t,DF(o.right,0x3b9aca02,2)],o)}');
  // Same hook for PvE stages (Wyrmbone Ruins, Main Story, Trial Realms: match = { copy, serverDay, left }): only the
  // left side is a player; the enemies come from the stage's CopyEnemy / Monsters rows.
  const pve = ':{copy:o.copy,players:[t]})';
  if (src.split(pve).length !== 2) throw new Error('engine changed: PvE anchor not found; update sim/engine_host.mjs');
  // A copy other than 10 with a right side is a PvP stage of another mode (Godking Clash 1v1: copy 21 / 22, copy type
  // 16): both players go in, as in the arena. `addition` is the mode context the engine otherwise reads from a game
  // replay ({ msgId, msg }: e.g. 9530 "arenaking" with the season id, whose theme masteries go to the CampId 1 side);
  // without it the engine adds no season effects. Ruins / story matches have neither, so they build as before.
  // Guild Conquest (copy 27, copy type 44) also reads per-player team data ({ player, msgId: 11014, msg: { Energy,
  // FighterHpLiftList, GiantHpLift } }: the energy penalty and each unit's HP left from earlier fights); `teamData`
  // passes it through as the engine's own match field. Other modes leave it unset.
  // Guild Conquest's boss (copy type 47): the account's other teams fight in the same battle, each as one more player on
  // the left (`allies`: sides built like the left one, uids 0x3b9aca10 + k, CampId 1).
  src = src.replace(pve, ':{copy:o.copy,players:globalThis.__dtPlayers(o.right?[t,DF(o.right,0x3b9aca02,2)]:[t].concat((o.allies||[]).map((a,k)=>DF(a,0x3b9aca10+k,1))),o),addition:o.addition??null,teamData:o.teamData??null})');
  globalThis.__dtPlayers = globalThis.__dtPlayers || ((players) => players);
  // Result units carry their player entity (owner): Guild Conquest puts five teams of one account in one battle.
  const unitsAnchor = '{uid:t,self:i.self_,dict:o.createDictId,';
  if (src.split(unitsAnchor).length !== 2) throw new Error('engine changed: result units anchor not found; update sim/engine_host.mjs');
  src = src.replace(unitsAnchor, '{uid:t,self:i.self_,owner:i.ownerPCUid,dict:o.createDictId,');
  if (process.env.DT_DEBUG_STACK) src = src.replace('message:t instanceof Error?t.message:String(t)', 'message:t instanceof Error?t.stack:String(t)');
  // Hook: extra per-side attributes (practice dummies, sim/drill.mjs). A side's player data may carry
  // __dtExtraAttrs = { attrId: value } (set through account.patch); the engine adds them to every hero of that side
  // with the account (howlkin) attributes, i.e. into the same attribute pools (e.g. 310 HP%, 110 ATK%).
  for (const [a, b] of [
    ['let r=t||{},s=Object.keys(r).filter(t=>!gA.has(t))', 'let r=t||{},s=Object.keys(r).filter(t=>!gA.has(t)&&t!=="__dtExtraAttrs")'],
    ['this.initDemons(r.DemonList??null,r.DemonRelationLvList),', 'this.initDemons(r.DemonList??null,r.DemonRelationLvList),this.__dtExtra=r.__dtExtraAttrs||null,'],
    ['demonAttrs(t,e,i){for(let[t,e]of this.demon_base)i.add(t,e);', 'demonAttrs(t,e,i){if(this.__dtExtra)for(let[k,v]of Object.entries(this.__dtExtra))i.add(+k,v);for(let[t,e]of this.demon_base)i.add(t,e);'],
    // Hook: globalThis.__dtImmune(world, target, buffRow, addRequest) is called whenever a buff is blocked by a buff-tag
    // immunity (Sanctuary, control immunity, cost-up immunity...). Unset = no cost. Used by sim/immune_count.mjs.
    ['l.BuffTagImmuneCountKit.Immune(_.buff_tag)||', '(l.BuffTagImmuneCountKit.Immune(_.buff_tag)&&(globalThis.__dtImmune&&globalThis.__dtImmune(this,e,_,t),!0))||'],
    // Hook: globalThis.__dtBuffAdd(world, target, buffRow, addRequest) for every buff that passes the immunity checks.
    ['s.Exe(this,_,e,t)', '(globalThis.__dtBuffAdd&&globalThis.__dtBuffAdd(this,e,_,t),s.Exe(this,_,e,t))'],
  ]) {
    if (src.split(a).length !== 2) throw new Error('engine changed: extra-attribute / immunity / buff hook not found; update sim/engine_host.mjs');
    src = src.replace(a, b);
  }
  // Hit hook for analysis scripts (DT_HIT_HOOK=1): globalThis.__dtHit(world, request, targetUid, actionId, value,
  // srcRoleEntity) after each damage / heal value is computed (Action_Prop_Export_Hp), before shields and export.
  // Used by sim/pierce_probe.mjs to count how many enemies each Zayin hits.
  if (process.env.DT_HIT_HOOK) {
    const a = 'this._isAttack&&nn.CalcAttackAddAnger(t,r),fn.EventComputeAfter(t,e,h,g,P,d,m)';
    if (src.split(a).length !== 2) throw new Error('engine changed: hit hook anchor not found; update sim/engine_host.mjs');
    src = src.replace(a, 'this._isAttack&&nn.CalcAttackAddAnger(t,r),(globalThis.__dtHit&&globalThis.__dtHit(t,e,h,p,g,s)),fn.EventComputeAfter(t,e,h,g,P,d,m)');
  }
  // Timing hooks (DT_TIMING_HOOKS=1), used by sim/start_order_test.mjs to check start-of-battle ordering:
  //   __dtSite(world)                         a side enters the site (_SiteEnterBattle)
  //   __dtCast(world, casterUid, askillId)    an active skill starts (NoteASkillPlay)
  //   __dtAFactor(world, factor, e, i)        an active-skill factor fires (factor._id, its delay in the data)
  //   __dtPFactor(world, factor, ownerUid)    a passive-skill factor runs (factor.pskillDictId / dictId / delayTime)
  //   __dtATick(world, factor, skillUid, casterUid, deltaMs)  an active-skill factor advances by one frame's delta
  //   __dtBFactor(world, factor, e)            a buff's timed factor runs (factor.dictId = BuffFactor id)
  if (process.env.DT_TIMING_HOOKS) {
    for (const [a, b] of [
      ['t.Kit_Port().NoteASkillPlay(i,this.UID,this.DictId)', '(globalThis.__dtCast&&globalThis.__dtCast(t,this.UID,this.DictId),t.Kit_Port().NoteASkillPlay(i,this.UID,this.DictId))'],
      ['_SiteEnterBattle(t){let e,i;for(t.ChangeTo(1),', '_SiteEnterBattle(t){globalThis.__dtSite&&globalThis.__dtSite(this.W);let e,i;for(t.ChangeTo(1),'],
      ['u__NormalExe(t,e,i){let o,l,_,r;o=t.cache.listIntPool.Spawn()', 'u__NormalExe(t,e,i){globalThis.__dtAFactor&&globalThis.__dtAFactor(t,this,e,i);let o,l,_,r;o=t.cache.listIntPool.Spawn()'],
      ['RealExe(t,e,i,o,l){let _,r,s,n,a,u,c,h,d', 'RealExe(t,e,i,o,l){globalThis.__dtPFactor&&globalThis.__dtPFactor(t,this,e);let _,r,s,n,a,u,c,h,d'],
      ['u__NormalExe(t,e){let i,o,l,_,r,s,n;i=t.cache.listIntPool.Spawn()', 'u__NormalExe(t,e){globalThis.__dtBFactor&&globalThis.__dtBFactor(t,this,e);let i,o,l,_,r,s,n;i=t.cache.listIntPool.Spawn()'],
      ['Tick__World_i_i_i(t,e,i,o){if(this.IsEndless)', 'Tick__World_i_i_i(t,e,i,o){globalThis.__dtATick&&globalThis.__dtATick(t,this,e,i,o);if(this.IsEndless)'],
    ]) {
      if (src.split(a).length !== 2) throw new Error('engine changed: timing hook anchor not found; update sim/engine_host.mjs');
      src = src.replace(a, b);
    }
  }
  if (!process.env.DT_NO_SPEEDUPS) src = applySpeedups(src);
  // Probe hook for analysis scripts (DT_EXPOSE_BATTLE=1): after each run, globalThis.__dtBattle is the battle and
  // globalThis.__dtNum converts the engine's fixed-point values, so unit stats can be read with
  // __dtNum(__dtBattle.GetE(uid).GetCompProp().GetProp__World_EnumProp(__dtBattle, propId)).
  if (process.env.DT_EXPOSE_BATTLE) {
    const a = 'let S=a.Battlefield.copyInfo.battleTimeMilliseconds';
    if (src.split(a).length !== 2) throw new Error('engine changed: probe anchor not found; update sim/engine_host.mjs');
    src = src.replace(a, 'globalThis.__dtBattle=a;globalThis.__dtNum=Du;' + a);
  }
  vm.runInThisContext(src, { filename: 'engine.js' });
  await new Promise(r => setTimeout(r, 0));
  const send = data => self.onmessage({ data });
  const ready = new Promise((resolve, reject) => {
    const l = msg => {
      if (msg.type === 'ready') { listeners.splice(listeners.indexOf(l), 1); resolve(); }
      else if (msg.type === 'error' && msg.job === -1) { listeners.splice(listeners.indexOf(l), 1); reject(new Error(msg.message)); }
    };
    listeners.push(l);
  });
  send({ type: 'init', preload });
  await ready;
  let job = 0;
  async function run(match, seeds = [0], { record = false, meter = false, maxFrames = 10000 } = {}) {
    const id = ++job; const results = [];
    await new Promise((resolve, reject) => {
      const l = msg => {
        if (msg.job !== id) return;
        if (msg.type === 'result') results.push({ seed: msg.seed, result: msg.result });
        else if (msg.type === 'done') { listeners.splice(listeners.indexOf(l), 1); resolve(); }
        else if (msg.type === 'error') { listeners.splice(listeners.indexOf(l), 1); reject(new Error(msg.message)); }
        // the site restarts its worker with these shards preloaded; here every shard in the site folder is preloaded,
        // so this means a file is missing (docs/data-sources.md, "Wyrmbone Ruins")
        else if (msg.type === 'restart') { listeners.splice(listeners.indexOf(l), 1); reject(new Error(`the battle needs table shards that aren't in the site folder: ${msg.shards.filter(s => !preload.includes(s)).join(', ') || msg.shards.join(', ')} (save <name>.json.gz from /data/dt-sim/ into local/site; docs/data-sources.md)`)); }
        else if (log) console.error('engine:', msg.type, msg);
      };
      listeners.push(l);
      send({ type: 'run', job: id, match, seeds, record, meter, maxFrames });
    });
    return results;
  }
  return { run, self };
}
