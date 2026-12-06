// Turns a readable scenario (names, gear sets, artifact levels...) into the simulator's match object, and applies
// per-side account settings (artifact levels, howlkins, wyrmspell quality) through the engine hook.
import fs from 'node:fs';
import { catalog, tables } from './catalog.mjs';

const ARMOR_PARTS = [1, 2, 3, 4];

function lookup(kind, q) {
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

function buildHero(h, i) {
  const c = catalog();
  const meta = lookup('hero', h.hero ?? h.id);
  // pos: formation slot 0-8 in scenarios (0-2 front, 3-5 middle, 6-8 back); the engine's FormateIndex is 1-based
  // and silently drops a hero at 0.
  const slot = h.pos ?? i;
  if (!(slot >= 0 && slot <= 8)) throw new Error(`hero ${meta.slug}: pos must be 0-8`);
  const out = { id: meta.id, pos: slot + 1, order: h.order ?? i };
  for (const k of ['star', 'level', 'promotion', 'awake', 'awakeSkills', 'odOff', 'topJob']) if (h[k] !== undefined) out[k] = h[k];
  if (h.subclass !== undefined) out.subJob = typeof h.subclass === 'number' ? h.subclass : lookup('subclass', h.subclass).id;
  out.gear = buildGear(h.gear, meta.gear);
  if (h.gems) out.gems = h.gems;
  // Noble Phantasm: lowest rank unless told otherwise (standing assumption).
  if (h.np === false || h.np === null) out.relic = null;
  else {
    const np = h.np || {};
    const relicId = np.id !== undefined ? lookup('relic', np.id).id : meta.relic;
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
  const out = { preset: side.preset ?? 'max', heroes: side.heroes.map(buildHero) };
  if (side.power !== undefined) out.power = side.power;
  if (side.level !== undefined) out.level = side.level;
  if (side.systems) out.systems = side.systems;
  const w = buildWyrm(side.wyrm);
  if (w !== undefined) out.wyrm = w;
  if (side.account) out.account = side.account;  // read by the hook below, ignored by the engine
  return out;
}

// Account tiers (sim/tiers.json) keep both teams at equal power: scenario "tier": "<name>" applies that tier's account
// settings to both sides; a side's own "account" keys override the tier's.
let _tiers;
export function tiers() {
  if (!_tiers) _tiers = JSON.parse(fs.readFileSync(new URL('./tiers.json', import.meta.url), 'utf8')).tiers;
  return _tiers;
}
function withTier(side, tier) {
  if (!tier) return side;
  const t = tiers()[tier];
  if (!t) throw new Error(`unknown tier ${tier}; tiers: ${Object.keys(tiers()).join(', ')}`);
  return { ...side, account: { ...structuredClone(t.account || {}), ...(side.account || {}) }, systems: { ...(t.systems || {}), ...(side.systems || {}) } };
}

export function buildMatch(sc) {
  return { left: buildSide(withTier(sc.left, sc.tier)), right: buildSide(withTier(sc.right, sc.tier)) };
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
    for (const t of player.TreasureList) {
      // precedence: named artifact > its rarity (byQuality, Treasure quality 2-9) > default
      let g = typeof spec === 'object' && spec[t.Tid] !== undefined ? spec[t.Tid] : byQ[c.artifact(t.Tid)?.quality];
      if (g === undefined) g = levelFor(spec, t.Tid);
      if (g !== undefined) t.Grade = Math.max(0, Math.min(20, g));
    }
  }
  if (account.artifactParts !== undefined && player.TreasurePartList) {
    for (const t of player.TreasurePartList) t.Grade = Math.min(t.Grade, account.artifactParts);
  }
  if (account.spellQuality !== undefined && player.MagicsList) {
    const stars = spellStars();
    const named = {};
    if (typeof account.spellQuality === 'object') for (const [k, v] of Object.entries(account.spellQuality)) {
      if (k === 'default') continue;
      named[lookup('spell', k).id] = v;
    }
    const spec = typeof account.spellQuality === 'object' ? { ...named, default: account.spellQuality.default } : account.spellQuality;
    for (const m of player.MagicsList) {
      const q = levelFor(spec, m.Tid);
      if (q === undefined) continue;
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
      for (const d of player.DemonList) {
        let cap = account.howlkins.byQuality?.[q.get(d.Tid)] ?? account.howlkins;
        if (cap === 'none') continue;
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
  if (account.patch) Object.assign(player, account.patch);
  return player;
}

export function installHook() {
  globalThis.__dtPlayers = (players, match) => {
    const sides = [match.left, match.right];
    // clone first: the engine shares its cached max-account lists (TreasureList etc.) between battles
    return players.map((p, i) => sides[i]?.account ? applyAccount(structuredClone(p), sides[i].account) : p);
  };
}
