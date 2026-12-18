// Turns a readable scenario (names, gear sets, artifact levels...) into the simulator's match object, and applies
// per-side account settings (artifact levels, howlkins, wyrmspell quality) through the engine hook.
import fs from 'node:fs';
import path from 'node:path';
import zlib from 'node:zlib';
import { fileURLToPath } from 'node:url';
import { catalog, tables } from './catalog.mjs';
import { packLoadout, sizeOf, fits, isGlobal } from './grid.mjs';
import { inputHash } from './provenance.mjs';

const ARMOR_PARTS = [1, 2, 3, 4];

export function lookup(kind, q) {
  const c = catalog();
  const r = c[kind](q);
  if (!r) throw new Error(`unknown ${kind}: ${JSON.stringify(q)}`);
  return r;
}

// gear: array of 6 template ids, or { armor: 'Haste' | ['Haste','Crit Damage'], weapon: 'Last Whisper', accessory: 'Eagle Warrior Portrait' }
function buildGear(spec, heroDefault) {
  if (spec == null) return heroDefault;
  if (Array.isArray(spec)) return spec;
  const c = catalog();
  const out = heroDefault.slice();
  if (spec.armor) {
    const names = Array.isArray(spec.armor) ? spec.armor : [spec.armor];
    ARMOR_PARTS.forEach((part, i) => {
      const set = lookup('gearSet', names[Math.floor(i * names.length / ARMOR_PARTS.length)]);
      const p = set.pieces[String(part)];
      if (!p) throw new Error(`set ${set.name} has no armor piece ${part}`);
      out[part - 1] = p.id;
    });
  }
  for (const [key, part] of [['weapon', 5], ['accessory', 6]]) {
    if (!spec[key]) continue;
    const piece = c.gearPiece(spec[key]);
    if (piece && piece.part === part) { out[part - 1] = piece.id; continue; }
    const set = c.gearSet(spec[key]);
    if (set && set.pieces[String(part)]) { out[part - 1] = set.pieces[String(part)].id; continue; }
    throw new Error(`no ${key} called ${spec[key]}`);
  }
  return out;
}

let _npAvail;
export function npAvailability() {
  return _npAvail ??= JSON.parse(fs.readFileSync(new URL('./np-availability.json', import.meta.url), 'utf8'));
}

function buildHero(h, i, defaults = {}, server = 'global', anyPos = false) {
  const c = catalog();
  const meta = lookup('hero', h.hero ?? h.id);
  // tier hero investment (star, promotion, topJob, awake; npAwake for heroes that own a Noble Phantasm), unless the hero sets it
  // Owning a Noble Phantasm decides Divinity, not which relic is equipped.
  const ownNp = c.DF.relics.find(r => r.owner === meta.id);
  // NP not out on global (sim/np-availability.json); a side with server 'tw' (side.server or DT_SERVER) keeps them,
  // and so does a hero with "npOut": true (a forecast: that one hero's NP treated as released on global; round v35)
  // "noNp": true plays the hero without its Noble Phantasm (as a player who doesn't own it): the class's generic relic and
  // the tier's non-NP Divinity, as for an NP not out on global (Godking tier list, round v46)
  const npOff = !!ownNp && (!!h.noNp || (server !== 'tw' && !h.npOut && npAvailability().notGlobal.includes(ownNp.slug)));
  const hasNp = !!ownNp && !npOff;
  const d = { ...defaults };
  if (hasNp && d.npAwake !== undefined) d.awake = d.npAwake;
  delete d.npAwake;
  // merge NP settings so a hero naming only its NP id keeps the tier's rank / star / level
  const npMerged = h.np === false || h.np === null ? h.np : (d.np || h.np) ? { ...(d.np || {}), ...(h.np || {}) } : undefined;
  h = { ...d, ...h };
  if (npMerged !== undefined) h.np = npMerged;
  // pos: formation slot 0-8 in scenarios (0-2 front, 3-5 middle, 6-8 back); the engine's FormateIndex is 1-based
  // and silently drops a hero at 0.
  const slot = h.pos ?? i;
  if (!(slot >= 0 && slot <= 8)) throw new Error(`hero ${meta.slug}: pos must be 0-8`);
  // Placement rules (user, 2026-12-10; the engine accepts any slot, the game doesn't): guardians front only; warriors
  // front or middle; assassins anywhere; priests, archers and mages middle or back. DT_ANY_POS=1 or side.anyPos skips
  // (probes and the practice dummy only).
  const cls = meta.cls ?? { 1: 'guardian', 2: 'priest', 3: 'assassin', 4: 'warrior', 5: 'archer', 6: 'mage' }[meta.post];
  const allowedRows = { guardian: [0], warrior: [0, 1], assassin: [0, 1, 2], priest: [1, 2], archer: [1, 2], mage: [1, 2] }[cls];
  if (allowedRows && !allowedRows.includes(Math.floor(slot / 3)) && !anyPos && !process.env.DT_ANY_POS)
    throw new Error(`hero ${meta.slug}: a ${cls} can't stand in the ${['front', 'middle', 'back'][Math.floor(slot / 3)]} row (pos ${slot}; placement rules, docs/mechanics-notes.md)`);
  const out = { id: meta.id, pos: slot + 1, order: h.order ?? i };
  for (const k of ['star', 'level', 'promotion', 'awake', 'awakeSkills', 'odOff', 'topJob']) if (h[k] !== undefined) out[k] = h[k];
  // a tier's star / Divinity never exceeds what the hero can reach (low-rarity heroes cap below star 19 and have
  // no Divinity); past the cap the engine finds no skill row for that star and the hero casts nothing (2026-12-08)
  if (out.star !== undefined && meta.starMax !== undefined) out.star = Math.min(out.star, meta.starMax);
  if (out.awake !== undefined && meta.awakeMax !== undefined) out.awake = Math.min(out.awake, meta.awakeMax);
  if (h.subclass !== undefined) out.subJob = typeof h.subclass === 'number' ? h.subclass : lookup('subclass', h.subclass).id;
  out.gear = buildGear(h.gear, meta.gear);
  if (h.gems) out.gems = h.gems;
  // Noble Phantasm: lowest rank unless told otherwise (standing assumption).
  if (h.np === false || h.np === null) out.relic = null;
  else {
    const np = h.np || {};
    // Default: the hero's own Noble Phantasm when it has one (always its best relic, user 2026-12-06; hideoutgacha's
    // builds sometimes predate the NP), otherwise the site's generic relic.
    const own = hasNp ? ownNp : null;
    // site default, unless that is an NP the hero can't have on global: then a generic relic by class
    const siteDefault = npOff && meta.relic === ownNp.id ? lookup('relic', npAvailability().classFallback[meta.cls]).id : meta.relic;
    const relicId = np.id !== undefined ? lookup('relic', np.id).id : (own && !h.siteRelic ? own.id : siteDefault);
    if (relicId) {
      out.relic = { id: relicId, rank: np.rank ?? 1, star: np.star ?? c.caps.relicStar, level: np.level ?? c.caps.relicLevel };
    }
  }
  return out;
}

function buildWyrm(w) {
  if (w === null) return null;
  if (w === undefined) return undefined;
  const meta = lookup('wyrm', w.id);
  const out = { id: meta.id };
  if (w.star !== undefined) out.star = w.star;
  if (w.level !== undefined) out.level = w.level;
  if (w.spells) out.spells = w.spells.map(s => (s === 0 || s === null) ? 0 : lookup('spell', s).id);
  if (w.artifacts) out.artifacts = w.artifacts.map(a => lookup('artifact', a).id);
  return out;
}

export function buildSide(side) {
  // builds: 'optimized' (default) uses the team file's per-hero builds; 'site' is the "badly built" setting most players
  // copy from the wiki/site: every hero on hideoutgacha's default gear, subclass and relic (even where the site predates
  // the hero's own Noble Phantasm). Set per side, or for a whole run with DT_BUILDS=site.
  const mode = side.builds ?? process.env.DT_BUILDS ?? 'optimized';
  if (!['optimized', 'site'].includes(mode)) throw new Error(`builds must be 'optimized' or 'site', got ${mode}`);
  const heroes = mode === 'site'
    ? side.heroes.map(h => { const { subclass, gear, np, ...rest } = h; return { ...rest, siteRelic: true, ...(np && typeof np === 'object' ? { np: { ...np, id: undefined } } : {}) }; })
    : side.heroes;
  const server = side.server ?? process.env.DT_SERVER ?? 'global';
  if (!['global', 'tw'].includes(server)) throw new Error(`server must be 'global' or 'tw', got ${server}`);
  const out = { preset: side.preset ?? 'max', heroes: heroes.map((h, i) => buildHero(h, i, side.heroDefaults, server, side.anyPos === true)) };
  if (side.power !== undefined) out.power = side.power;
  if (side.level !== undefined) out.level = side.level;
  if (side.systems) out.systems = side.systems;
  const w = buildWyrm(side.wyrm);
  if (w !== undefined) out.wyrm = w;
  if (side.account) out.account = side.account;  // read by the hook below, ignored by the engine
  // gear substat lines per hero ("lines": { "hp": 6, "pdef": 2 }), applied by the hook (see GEAR_LINES)
  const gearLines = {};
  side.heroes.forEach((h, i) => { if (h.lines) gearLines[out.heroes[i].id] = gearLineIds(h.lines); });
  if (Object.keys(gearLines).length) out.account = { ...(out.account || {}), gearLines };
  return out;
}

// Gear substat lines (EquipmentsExEntryValue): the website's input has no field for them, but the engine reads
// EquipsList[].EntryList[].ValueId and adds each line's Attr / AttrValue to the hero (same sum as the set stats).
// Top quality (8) values: ATK% +6 (102), AS% +6 (151), HP% +6 (302), PDef% +9 (402), MDef% +9 (502), Crit +60 (601),
// Crit Resist +60 (602), Crit Damage +6 (603), Block +60 (621), Haste +3 (730).
export const GEAR_LINES = { atk: 102, as: 151, hp: 302, pdef: 402, mdef: 502, crit: 601, critres: 602, critdmg: 603, block: 621, haste: 730 };
function gearLineIds(lines) {
  const rows = tables().rows('EquipmentsExEntryValue');
  const ids = [];
  for (const [k, n] of Object.entries(lines)) {
    const attr = GEAR_LINES[k] ?? Number(k);
    const top = rows.filter(r => r.Attr === attr).reduce((a, r) => (!a || r.Quality > a.Quality ? r : a), null);
    if (!top) throw new Error(`unknown gear line ${k}; known: ${Object.keys(GEAR_LINES).join(', ')}`);
    for (let j = 0; j < n; j++) ids.push(top.id);
  }
  return ids;
}

// Account tiers (sim/tiers.json) keep both teams at equal power: scenario "tier": "<name>" applies that tier's account
// settings to both sides; a side's own "account" keys override the tier's.
let _tiers;
export function tiers() {
  if (!_tiers) _tiers = JSON.parse(fs.readFileSync(new URL('./tiers.json', import.meta.url), 'utf8')).tiers;
  return _tiers;
}
// Level an account gives an artifact: named > rarity (byQuality) > default; undefined = engine's max (20).
export function artifactLevel(spec, art) {
  const c = catalog();
  const a = c.artifact(art);
  if (spec === undefined || spec === null) return 20;
  if (typeof spec === 'number') return spec;
  for (const [k, v] of Object.entries(spec)) if (k !== 'default' && k !== 'byQuality' && c.artifact(k)?.id === a.id) return v;
  if (spec.byQuality?.[a.quality] !== undefined) return spec.byQuality[a.quality];
  return spec.default ?? 20;
}

function withTier(side, tier) {
  if (!tier) return side;
  const t = tiers()[tier];
  if (!t) throw new Error(`unknown tier ${tier}; tiers: ${Object.keys(tiers()).join(', ')}`);
  const out = { ...side, account: { ...structuredClone(t.account || {}), ...(side.account || {}) }, systems: { ...(t.systems || {}), ...(side.systems || {}) }, heroDefaults: { ...(t.heroes || {}), ...(side.heroDefaults || {}) } };
  if (t.wyrm && side.wyrm !== null) out.wyrm = { ...(t.wyrm || {}), ...(side.wyrm || {}) };
  const owned = a => { const l = artifactLevel(out.account.artifacts, a); return l === 'none' ? -1 : l; };
  // artifact grid: pick (or check) the equipped artifacts so they fit the tier's grid pages
  if (t.grid) {
    const c = catalog();
    const wyrm = c.wyrm(side.wyrm?.id);
    const lvl = owned;
    const globalOnly = t.globalOnly !== false;
    if (side.wyrm?.artifacts) {
      const ids = side.wyrm.artifacts.map(a => c.artifact(a).id);
      if (!fits(ids.map(sizeOf), t.grid.pages, t.grid)) throw new Error(`artifacts don't fit the ${tier} grid: ${side.wyrm.artifacts.join(', ')}`);
    } else if (wyrm) {
      const all = (Array.isArray(c.DF.artifacts) ? c.DF.artifacts : Object.values(c.DF.artifacts)).slice().sort((x, y) => y.quality - x.quality);
      const cands = [...wyrm.artifacts, ...all.map(a => a.id)];
      out.wyrm = { ...(out.wyrm || side.wyrm || { id: wyrm.id }), artifacts: packLoadout(cands, { pages: t.grid.pages, rotate: t.grid.rotate, levelOf: lvl, globalOnly }) };
    }
  }
  return out;
}

export function resolveSide(side, tier) { return withTier(side, tier); }

export function buildMatch(sc) {
  if (sc.mode === 'ruins') return buildRuinsMatch(sc);
  if (sc.mode === 'godking') return buildGodkingMatch(sc);
  if (sc.mode === 'conquest-pvp') return buildConquestPvpMatch(sc);
  if (sc.mode === 'conquest') return buildConquestBossMatch(sc);
  if (sc.mode && sc.mode !== 'arena') throw new Error(`unknown mode ${sc.mode} (arena, ruins, godking, conquest, conquest-pvp)`);
  return { left: buildSide(withTier(sc.left, sc.tier)), right: buildSide(withTier(sc.right, sc.tier)) };
}

// ---------- Wyrmbone Ruins (PvE) ----------
// The site's stage list (/data/dt-sim/stages.json.gz, in local/site): ruins[floor - 1] = [floor, [copy id per battle],
// elite 0/1]. Floors from about 1300 have three battles, each fought by a different team.
let _stages;
export function stages() {
  if (_stages) return _stages;
  const file = path.join(process.env.DT_LOCAL || fileURLToPath(new URL('../local', import.meta.url)), 'site', 'stages.json.gz');
  if (!fs.existsSync(file)) throw new Error('local/site/stages.json.gz is missing: save it from the site (/data/dt-sim/stages.json.gz; docs/data-sources.md)');
  const b = fs.readFileSync(file);
  return (_stages = JSON.parse((b[0] === 31 && b[1] === 139 ? zlib.gunzipSync(b) : b).toString('utf8')));
}
export function ruinsFloor(floor) {
  const st = stages().ruins;
  const e = st[floor - 1];
  if (!e || e[0] !== floor) throw new Error(`no Wyrmbone Ruins floor ${floor} (the site has 1-${st.length})`);
  return { floor, copies: e[1], elite: e[2] === 1 };
}

// Scenario: { "mode": "ruins", "floor": 2001, "battle": 0, "tier": "30m", "left": { ...side, "power": 250000000 } }
// battle: 0-based index into the floor's battles (one team per battle). left.power is the team's CP from the formation
// screen: in the ruins every hit is scaled by the two teams' CP (up to x2 / down to x0.5; unit levels count too), so the
// engine needs the real number. "power": "theirs" sets it equal to the enemy's (the site's default; the CP gap starts
// even): sim/run.mjs resolves it with a build-only probe. The engine treats the side as the player's account, as in
// the arena (preset "max" unless the side says otherwise), with the tier's account settings applied by the hook.
function buildRuinsMatch(sc) {
  const fl = ruinsFloor(Number(sc.floor));
  const b = Number(sc.battle ?? 0);
  if (!(b >= 0 && b < fl.copies.length)) throw new Error(`floor ${fl.floor} has ${fl.copies.length} battle(s); battle must be 0-${fl.copies.length - 1}`);
  const power = sc.left.power;
  if (power === undefined) throw new Error(`ruins floor ${fl.floor}: set left.power (the team's CP from the formation screen) or "theirs"`);
  if (power !== 'theirs' && !(Number(power) > 0)) throw new Error(`left.power must be a positive number or "theirs", got ${JSON.stringify(power)}`);
  const left = buildSide(withTier({ ...sc.left, power: power === 'theirs' ? undefined : Number(power) }, sc.tier));
  if (power === 'theirs') left.power = 'theirs';
  return { copy: fl.copies[b], serverDay: sc.serverDay ?? 0, left };
}

// ---------- Godking Clash (1v1 PvP; docs/mechanics-notes.md, "Godking Clash") ----------
// Copy type 16 ("WorkOnOnePvP" in the engine), the Godking Clash stages (msgId 9530 / 10724 "arenaking"): copy 21
// (60 s) and copy 22 (120 s), stage site 4100 (formation 242: one slot, the middle one), squad type 42 (no wyrm). Each
// side is a queue: one hero fights, the next steps in when it falls (list order = entry order); a single hero per
// side is a plain duel. At the time limit the side with more live heroes wins, then the higher team HP %, then the
// higher remaining power. Every hit runs through CP formula 901 (both sides' "power" and level; Star Power 0).
//
// Scenario: { "mode": "godking", "copy": 22, "tier": "30m", "season": 1,
//             "left": { "heroes": [{ "hero": "artemis" }], "power": 3500000 }, "right": { ... } }
// power: the side's CP as the game shows it for this fight, or "equal" (both sides 10M: CP plays no part).
// season: an ArenaKingGlobalSeason id (1-36): adds that season's faction theme (SeasonThemeType 101-106, BattleSkill
// 79101-79106) as the engine does for a replay; omit for none. wyrm: optional; the engine drops the wyrm itself in
// these stages but keeps the account's artifacts, so a side with a wyrm carries its artifact loadout (null = none).
export const GODKING_COPIES = { 21: 60, 22: 120 };
const QUEUE_SLOTS = [4, 3, 5, 1, 7, 0, 2, 6, 8];  // the fighter stands in the middle slot; the rest wait (slot is cosmetic)
function buildGodkingMatch(sc) {
  const copy = Number(sc.copy ?? 22);
  if (!(copy in GODKING_COPIES)) throw new Error(`godking: copy must be ${Object.keys(GODKING_COPIES).join(' or ')} (${Object.entries(GODKING_COPIES).map(([c, s]) => `${c} = ${s} s`).join(', ')}), got ${sc.copy}`);
  const pw = [sc.left?.power, sc.right?.power];
  if (pw.some(p => p === undefined)) throw new Error('godking: set left.power and right.power (each side\'s CP from the game) or "equal" on both');
  if (pw.includes('equal') && !pw.every(p => p === 'equal')) throw new Error('godking: "equal" power must be set on both sides');
  const side = (s, k) => {
    if (!s?.heroes?.length) throw new Error(`godking: ${k} side needs at least one hero`);
    if (s.heroes.length > QUEUE_SLOTS.length) throw new Error(`godking: at most ${QUEUE_SLOTS.length} heroes per side`);
    const power = s.power === 'equal' ? 1e7 : Number(s.power);
    if (!(power > 0)) throw new Error(`godking: ${k}.power must be a positive number or "equal", got ${JSON.stringify(s.power)}`);
    const heroes = s.heroes.map((h, i) => ({ ...h, pos: QUEUE_SLOTS[i] }));
    return buildSide(withTier({ ...s, heroes, anyPos: true, wyrm: s.wyrm === undefined ? null : s.wyrm, power }, sc.tier));
  };
  const out = { mode: 'godking', copy, left: side(sc.left, 'left'), right: side(sc.right, 'right') };
  if (sc.season !== undefined && sc.season !== null) {
    const id = Number(sc.season);
    if (!tables().rows('ArenaKingGlobalSeason').some(r => r.id === id)) throw new Error(`godking: no ArenaKingGlobalSeason ${sc.season}`);
    out.addition = { msgId: 9530, msg: { SeasonId: id } };
  }
  return out;
}

// ---------- Guild Conquest PvP stage (copy type 44, guild vs guild; docs/mechanics-notes.md, "Guild Conquest") ----------
// Copy 27 = CopyModel 50, copy type 44: auto only, 120 s, stage site 8 (the arena's two-team layout), wyrm allowed, no
// CP scaling (CopyType 44 ConstellationRatio -1), no mode theme. At the time limit the engine decides by live heroes,
// then team HP %, then remaining power (IsDrawConditionHp), not "defender wins" as in the arena. Each player's team
// data (msgId 11014) carries an Energy value (GuildConquestEnergy 1-100: a stat penalty that grows as energy falls)
// and each unit's HP left from earlier fights (units at 0 don't take part).
//
// Scenario: { "mode": "conquest-pvp", "tier": "30m", "left": { ...side, "energy": 100, "hp": { "4": 0.6 }, "wyrmHp": 1 },
//             "right": { ... } }
// energy: 1-100 (omit = no penalty: the engine's -1). hp: slot -> fraction of Max HP left (omit = full); wyrmHp the same
// for the wyrm.
export const CONQUEST_COPY = 27;
function buildConquestPvpMatch(sc) {
  const out = { mode: 'conquest-pvp', copy: CONQUEST_COPY, left: buildSide(withTier(sc.left, sc.tier)), right: buildSide(withTier(sc.right, sc.tier)) };
  const teamData = [];
  ['left', 'right'].forEach((k, player) => {
    const s = sc[k];
    if (s.energy === undefined && s.hp === undefined && s.wyrmHp === undefined) return;
    const msg = {};
    if (s.energy !== undefined) {
      const e = Number(s.energy);
      if (!(Number.isInteger(e) && e >= 1 && e <= 100)) throw new Error(`conquest: ${k}.energy must be 1-100, got ${JSON.stringify(s.energy)}`);
      msg.Energy = e;
    }
    msg.FighterHpLiftList = Object.entries(s.hp || {}).map(([slot, f]) => {
      if (!(f >= 0 && f <= 1)) throw new Error(`conquest: ${k}.hp.${slot} must be 0-1`);
      return { Index: Number(slot) + 1, HpRemain: Math.round(f * 10000) };
    });
    if (s.wyrmHp !== undefined) msg.GiantHpLift = { HpRemain: Math.round(Number(s.wyrmHp) * 10000) };
    teamData.push({ player, msgId: 11014, msg });
  });
  if (teamData.length) out.teamData = teamData;
  return out;
}

// ---------- Guild Conquest boss ("Union Conquer", copy type 47; docs/mechanics-notes.md) ----------
// Copies 9200101-9200310 (CopyModel 60, 120 s, one boss with 9.0B HP, no CP scaling). The account's five teams fight
// at once (user, 2026-12-18): the main team of six with the wyrm (`left`) and four teams of four without one
// (`allies`), each its own player on the left. `round`: a UnionConquerCopy id (1001-5010) for that round's theme
// (the engine's "union" replay context, msgId 11362); omit for no theme. The copy comes from the round when only
// `round` is set.
//
// Scenario: { "mode": "conquest", "copy": 9200301, "round": 3001, "tier": "30m", "left": { ...side },
//             "allies": [{ "heroes": [...], "wyrm": null }, ...] }
// The boss's shard rows (Copy 4 / 5, CopyEnemy 4, Monsters 6) must be in local/site (docs/data-sources.md).
export const UNION_SQUADS = { teams: 4, size: 4 };
function buildConquestBossMatch(sc) {
  let copy = sc.copy !== undefined ? Number(sc.copy) : null;
  let addition = null;
  if (sc.round !== undefined && sc.round !== null) {
    const r = tables().rows('UnionConquerCopy').find(x => x.id === Number(sc.round));
    if (!r) throw new Error(`conquest: no UnionConquerCopy ${sc.round}`);
    if (copy === null) copy = r.Copy;
    addition = { msgId: 11362, msg: { ConquerCopyId: r.id } };
  }
  if (!(copy >= 9200101 && copy <= 9200310)) throw new Error(`conquest: copy must be a Union Conquer stage (9200101-9200310), got ${sc.copy}`);
  const allies = (sc.allies || []).map((a, k) => {
    if (a.heroes.length > UNION_SQUADS.size) throw new Error(`conquest: team ${k + 2} has ${a.heroes.length} heroes (teams of four)`);
    return buildSide(withTier({ ...a, wyrm: a.wyrm === undefined ? null : a.wyrm }, sc.tier));
  });
  const out = { mode: 'conquest', copy, serverDay: 0, left: buildSide(withTier(sc.left, sc.tier)), allies };
  if (addition) out.addition = addition;
  return out;
}

// ---------- account patches (engine hook) ----------
function spellStars() {
  const best = new Map();
  for (const r of tables().rows('MythMagicStar')) {
    const cur = best.get(r.Quality);
    if (!cur || r.StarNum > cur.StarNum) best.set(r.Quality, r);
  }
  return best;
}

// MythMagic.Quality: little-endian int32 count, then int32 values (the table blob format)
function qualities(row) {
  const b = Buffer.from(row.__BIN__Quality, 'base64');
  const n = b.readInt32LE(0);
  return Array.from({ length: n }, (_, i) => b.readInt32LE(4 + 4 * i));
}

let _hq;
function howlkinQuality() {
  if (!_hq) _hq = new Map(tables().rows('Demon').map(r => [r.id, r.Quality]));
  return _hq;
}

function levelFor(spec, id, slug) {
  if (spec == null) return undefined;
  if (typeof spec === 'number') return spec;
  if (spec[id] !== undefined) return spec[id];
  if (slug && spec[slug] !== undefined) return spec[slug];
  return spec.default;
}

export function applyAccount(player, account) {
  if (!account) return player;
  const c = catalog();
  if (account.artifacts !== undefined && player.TreasureList) {
    const named = {};
    if (typeof account.artifacts === 'object') for (const [k, v] of Object.entries(account.artifacts)) {
      if (k === 'default' || k === 'byQuality') continue;
      named[lookup('artifact', k).id] = v;
    }
    const spec = typeof account.artifacts === 'object' ? { ...named, default: account.artifacts.default } : account.artifacts;
    const byQ = typeof account.artifacts === 'object' ? account.artifacts.byQuality || {} : {};
    const drop = new Set();
    for (const t of player.TreasureList) {
      // precedence: named artifact > its rarity (byQuality, Treasure quality 2-9) > default; "none" = not owned
      let g = typeof spec === 'object' && spec[t.Tid] !== undefined ? spec[t.Tid] : byQ[c.artifact(t.Tid)?.quality];
      if (g === undefined) g = levelFor(spec, t.Tid);
      if (g === 'none') drop.add(t.Tid);
      else if (g !== undefined) t.Grade = Math.max(0, Math.min(20, g));
    }
    if (drop.size) {
      player.TreasureList = player.TreasureList.filter(t => !drop.has(t.Tid));
      if (player.TreasurePartList) player.TreasurePartList = player.TreasurePartList.filter(t => !drop.has(tables().rows('TreasurePart').find(r => r.id === t.Tid)?.Belong));
    }
  }
  if (account.artifactParts !== undefined && player.TreasurePartList) {
    if (account.artifactParts === 'match') {
      // each artifact part at its artifact's level (user: parts are levelled with the artifacts)
      const belong = new Map(tables().rows('TreasurePart').map(r => [r.id, r.Belong]));
      const lv = new Map((player.TreasureList || []).map(t => [t.Tid, t.Grade]));
      for (const t of player.TreasurePartList) t.Grade = Math.min(t.Grade, lv.get(belong.get(t.Tid)) ?? 0);
    } else for (const t of player.TreasurePartList) t.Grade = Math.min(t.Grade, account.artifactParts);
  }
  // Luminary Codex (atlas) completion share: keep that share of codex entries (by hero id), drop the rest
  if (account.codex !== undefined && player.AlbumInfo?.FighterList) {
    // codexExclude: heroes the site's data has but the account can't (e.g. 4704, added 2026-12-11, out 2026-12-24),
    // dropped before the share is taken so the kept entries stay the same as before they appeared
    const skip = new Set(account.codexExclude || []);
    const list = player.AlbumInfo.FighterList.filter(x => !skip.has(x.FighterTid)).sort((a, b) => a.FighterTid - b.FighterTid);
    const keep = new Set(list.filter((x, k) => Math.floor((k + 1) * account.codex) > Math.floor(k * account.codex)).map(x => x.FighterTid));
    player.AlbumInfo = { ...player.AlbumInfo, FighterList: player.AlbumInfo.FighterList.filter(x => keep.has(x.FighterTid)) };
  }
  if (account.spellQuality !== undefined && player.MagicsList) {
    const stars = spellStars();
    const named = {};
    if (typeof account.spellQuality === 'object') for (const [k, v] of Object.entries(account.spellQuality)) {
      if (k === 'default') continue;
      named[lookup('spell', k).id] = v;
    }
    const spec = typeof account.spellQuality === 'object' ? { ...named, default: account.spellQuality.default } : account.spellQuality;
    const own = new Map(tables().rows('MythMagic').map(r => [r.id, qualities(r)]));
    for (const m of player.MagicsList) {
      let q = levelFor(spec, m.Tid);
      if (q === undefined) continue;
      // A spell only has skills at its own qualities (most 1-5 and 8 = UR; Master Damage Boost / Reduction Aura only
      // 9). The engine reads Skill[Quality-1] / ChildSkill[Quality-1], which is 0 (no skill) at a quality the spell
      // doesn't have, so "UR (8)" silently disabled the quality-9 Master auras. Use the spell's best quality <= q,
      // or its lowest one when it has nothing at or below q.
      const qs = own.get(m.Tid) || [];
      if (qs.length && !qs.includes(q)) q = qs.filter(x => x <= q).length ? Math.max(...qs.filter(x => x <= q)) : Math.min(...qs);
      // star rows exist per quality tier; use the best tier at or below q (as the engine's own max preset does)
      const tier = Math.max(...[...stars.keys()].filter(k => k <= q));
      const st = stars.get(tier);
      if (!st) throw new Error(`no wyrmspell star row for quality ${q}`);
      m.Quality = q; m.Star = st.id;
    }
  }
  if (account.howlkins !== undefined) {
    if (account.howlkins === 'none') { delete player.DemonList; delete player.DemonRelationLvList; }
    else if (typeof account.howlkins === 'object' && player.DemonList) {
      // caps for all howlkins ({star, level, effect}), or per rarity: byQuality { "<Demon.Quality>": caps | "max" | "none" }
      const q = howlkinQuality();
      const kept = [];
      // exclude: howlkin ids the account doesn't have (e.g. ones the site added after the tier was set up);
      // excludeRelations: howlkin bond ids (DemonRelation, player.DemonRelationLvList IKey) to drop with them.
      const skip = new Set(account.howlkins.exclude || []);
      const skipRel = new Set(account.howlkins.excludeRelations || []);
      if (skipRel.size && player.DemonRelationLvList) player.DemonRelationLvList = player.DemonRelationLvList.filter(r => !skipRel.has(r.IKey));
      // before the loop, so the per-rarity spreads below (unowned, star / level lists) count only the kept ones
      if (skip.size) player.DemonList = player.DemonList.filter(d => !skip.has(d.Tid));
      for (const d of player.DemonList) {
        let cap = account.howlkins.byQuality?.[q.get(d.Tid)] ?? account.howlkins;
        if (cap === 'none') continue;
        // a share of a rarity not unlocked yet: drop every n-th howlkin of that rarity (by id), e.g. unowned 0.2
        if (cap.unowned) {
          const same = player.DemonList.filter(x => q.get(x.Tid) === q.get(d.Tid)).map(x => x.Tid).sort((a, b) => a - b);
          const k = same.indexOf(d.Tid);
          if (Math.floor((k + 1) * cap.unowned) > Math.floor(k * cap.unowned)) continue;
        }
        // star / level / effect as a list: assign them in turn by id (e.g. level [6, 9] = half at +6, half at +9)
        for (const k of ['star', 'level', 'effect']) if (Array.isArray(cap[k])) {
          const same = player.DemonList.filter(x => q.get(x.Tid) === q.get(d.Tid)).map(x => x.Tid).sort((a, b) => a - b);
          cap = { ...cap, [k]: cap[k][same.indexOf(d.Tid) % cap[k].length] };
        }
        if (cap !== 'max') {
          if (cap.star !== undefined) d.Star = Math.min(d.Star, cap.star);
          if (cap.level !== undefined) d.Level = Math.min(d.Level, cap.level);
          if (cap.effect !== undefined) d.EffectLevel = Math.min(d.EffectLevel, cap.effect);
        }
        kept.push(d);
      }
      player.DemonList = kept;
    }
  }
  // Oaths (the "relations" system): page Level for the six class pages (NewRelation Param 1-6) and the six faction
  // pages (Param 101-106); promotions follow the level (highest NewRelationPromote with LevelMin <= level).
  // Oath Value per page (the sum of the 5 assigned heroes' oath ratings; engine NewRelationPageScoreList): picks the
  // rating tier (NewRelationClass: +5% ATK / HP per tier, 40% at 7,000-8,499, 50% from 10,000) for that class / faction
  if (account.oaths && player.NewRelationPageScoreList) {
    const { classValue, factionValue } = account.oaths;
    player.NewRelationPageScoreList = player.NewRelationPageScoreList.map(x => {
      const v = x.IKey >= 21 ? factionValue : classValue;
      return v === undefined ? x : { ...x, IValue: v };
    });
  }
  if (account.oaths && player.NewRelation?.PageList) {
    const rel = new Map(tables().rows('NewRelation').map(r => [r.id, r.Param]));
    const promos = tables().rows('NewRelationPromote');
    for (const pg of player.NewRelation.PageList) {
      const param = rel.get(pg.Id);
      const lv = param >= 100 ? account.oaths.factionLevel : account.oaths.classLevel;
      if (lv === undefined) continue;
      pg.Level = lv;
      let best = promos.filter(r => r.LevelMin <= lv).reduce((a, r) => (r.id > a ? r.id : a), 0);
      // promotions (NewRelationPromote) are a late-game sink most accounts barely touch (user, 2026-12-06):
      // oaths.promote caps the promotion level (0 = none)
      if (account.oaths.promote !== undefined) best = Math.min(best, account.oaths.promote);
      pg.AttrPromoteList = (pg.AttrPromoteList || []).map(a => ({ ...a, PromoteLv: Math.min(a.PromoteLv, best) })).filter(a => a.PromoteLv > 0);
    }
  }
  // Stellar power (user's name; the wyrm title system): MythsTitleId = title level, MythsAttrLvList = the three title
  // attribute tracks (1 ATK, 2 HP, 3 PDef+MDef), ids 10000/20000/30000 + level. Title 47 + level 477 = about 17,000
  // ATK / PDef / MDef and 170,000 HP.
  if (account.stellar) {
    if (account.stellar.title !== undefined) player.MythsTitleId = account.stellar.title;
    if (account.stellar.attrLevel !== undefined) player.MythsAttrLvList = [1, 2, 3].map(k => ({ IKey: k, IValue: k * 10000 + account.stellar.attrLevel }));
  }
  // Wyrmspell sub-slots: a UR wyrmspell can hold other wyrmspells of its slot type, which work at reduced effect
  // (their MythMagic.ChildSkill). { "agility_aura": ["brutality_aura", ...] } -> SlotMagicList on that spell.
  if (account.subSpells && player.MagicsList) {
    for (const [host, subs] of Object.entries(account.subSpells)) {
      const hmeta = lookup('spell', host), hid = hmeta.id;
      // Only UR wyrmspells (quality 8+) have sub-slots (user, 2026-12-10); the engine doesn't check. DT_ANY_INLAY=1 skips.
      if (!(hmeta.qualities || []).some(q => q >= 8) && !process.env.DT_ANY_INLAY)
        throw new Error(`wyrmspell ${host} has no UR version, so it can't hold inlays (only UR wyrmspells take sub-slots)`);
      const m = player.MagicsList.find(x => x.Tid === hid);
      if (!m) throw new Error(`account has no wyrmspell ${host}`);
      const ids = subs.map(x => lookup('spell', x).id);
      m.SlotMagicList = ids.map((id, i) => ({ IKey: i + 1, IValue: id }));
    }
  }
  // Magical Star Chart (user's name; the wyrmspell relation tracks MythMagicRelation 201 / 202, one per Master aura).
  // Each track's step n is task <relation>*1000 + n (1-37): ATK% / HP% (pools 110 / 310) and the inlaid Master aura's
  // inheritance bonus (SocketEffectUp 0.10 + 0.05 per step: +27.5 at step 1, +72.5 at step 37 for a quality-9 Master
  // aura). The engine's max preset sets step 37 and the top multiplier task (<relation>*1000 + 127).
  if (account.starChart !== undefined && player.RelationBattleList) {
    const step = Math.max(1, Math.min(37, Number(account.starChart)));
    player.RelationBattleList = player.RelationBattleList.map(r => r.RelaId === 201 || r.RelaId === 202
      ? { ...r, TaskIdList: [r.RelaId * 1000 + 100 + Math.min(step, 27), r.RelaId * 1000 + step] } : r);
  }
  if (account.gearLines) {
    // spread each hero's substat lines over its gear pieces (the engine just sums them)
    for (const squad of player.SquadDetailList || []) for (const f of squad.FightersList || []) {
      const ids = account.gearLines[Math.abs(f.Tid)];
      if (!ids || !f.EquipsList?.length) continue;
      f.EquipsList = f.EquipsList.map(e => ({ ...e, EntryList: [...(e.EntryList || [])] }));
      ids.forEach((v, j) => f.EquipsList[j % f.EquipsList.length].EntryList.push({ ValueId: v }));
    }
  }
  if (account.patch) Object.assign(player, account.patch);
  return player;
}

export function installHook() {
  globalThis.__dtPlayers = (players, match) => {
    const sides = match.right ? [match.left, match.right] : [match.left, ...(match.allies || [])];
    // clone first: the engine shares its cached max-account lists (TreasureList etc.) between battles
    const out = players.map((p, i) => sides[i]?.account ? applyAccount(structuredClone(p), sides[i].account) : p);
    // provenance: hash of the exact player data this battle gets (sim/provenance.mjs)
    // Guild Conquest team data (energy, HP left) changes the battle, so it joins the hash; other modes hash as before
    globalThis.__dtLastInput = inputHash(match.teamData ? [out, match.teamData] : out);
    return out;
  };
}
