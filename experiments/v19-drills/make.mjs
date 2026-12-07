#!/usr/bin/env node
// Round v19 drills: small-change tests on the global field (teams-global/), 30M. Writes drill specs to
// experiments/v19-drills/specs/. Run from the repo root: node experiments/v19-drills/make.mjs
//
// Which drill judges what (the rule behind every spec, see README.md):
// - A pure ADDITION (an artifact in free space, a buff with no trade-off) can only change the metric its effect
//   touches. It is judged in that mode only; a change in the other mode is RNG noise, not a cost.
// - A SWAP (subclass, wyrmspell, unit) trades one effect for another, so both modes count: offense drill (team damage on
//   the practice dummy, 30 s) and defense drill (survival with the team's own damage cancelled, 60 s, against two
//   attackers so no single damage type decides).
// - Gear substat lines are a CHOICE among lines (a piece holds a fixed number), so offensive lines are compared with
//   each other on the unit that carries them (its own damage), not against "no line".
// Known blind spots: the dummy never attacks (no "when hit" / "below X% HP" triggers, no Cupid's Arrow floor), and in
// defense drills the team deals no damage (no lifesteal, reflect, "on kill" or damage-scaled healing). Effects that
// depend on those (Loki's healing if it is damage-based, Drain / Reflect auras) need battles.
import fs from 'node:fs';
import path from 'node:path';
import { catalog } from '../../sim/catalog.mjs';

const c = catalog();
const OUT = 'experiments/v19-drills/specs';
fs.mkdirSync(OUT, { recursive: true });
for (const f of fs.readdirSync(OUT)) fs.unlinkSync(path.join(OUT, f));
const TEAMS = ['dark-global', 'green-kurumi', 'ow-global', 'red-poseidon', 'blue-tohka'];
const team = id => JSON.parse(fs.readFileSync(`teams-global/${id}.json`, 'utf8'));
const hero = slug => c.DF.heroes.find(h => h.slug === slug);
// defense attackers: two teams with different damage mixes, never the team itself
const attackers = id => ['red-poseidon', 'green-kurumi', 'dark-global'].filter(a => a !== id).slice(0, 2);
const OFF = { tier: '30m', mode: 'offense', seconds: 30, windows: [10, 20, 30] };
const DEF = { tier: '30m', mode: 'defense', seconds: 60, windows: [60] };
const specs = [];
function write(name, base, variants, modes) {
  for (const m of modes) {
    if (m === 'offense') specs.push([`${name}-off`, { ...OFF, team: base, variants }]);
    else for (const a of attackers(path.basename(base, '.json')))
      specs.push([`${name}-def-${a}`, { ...DEF, team: base, opponent: `teams-global/${a}.json`, variants }]);
  }
}
// a hero swap: drop the old hero's build so the new one gets its default build
const swap = (from, to) => ({ [`${from}.gear`]: '__delete__', [`${from}.subclass`]: '__delete__', [`${from}.np`]: '__delete__', [`${from}.lines`]: '__delete__', [`${from}.hero`]: to });

// S1 Loki (swap): Otherworld's Lupin slot, Green's Arachne and Chiron slots; global (no NP) and TW (his NP).
write('loki-ow', 'teams-global/ow-global.json', [
  { name: 'lupin-loki', purpose: 'swap', set: swap('lupin', 'loki') },
  { name: 'lupin-loki-twNP', purpose: 'swap', set: { ...swap('lupin', 'loki'), server: 'tw' } },
], ['offense', 'defense']);
write('loki-green', 'teams-global/green-kurumi.json', [
  { name: 'arachne-loki', purpose: 'swap', set: swap('arachne', 'loki') },
  { name: 'arachne-loki-twNP', purpose: 'swap', set: { ...swap('arachne', 'loki'), server: 'tw' } },
  { name: 'chiron-loki', purpose: 'swap', set: swap('chiron', 'loki') },
  { name: 'chiron-loki-twNP', purpose: 'swap', set: { ...swap('chiron', 'loki'), server: 'tw' } },
], ['offense', 'defense']);

// S2 Subclasses (swap): every tier-3 subclass of the hero's class instead of the current one. Artemis stays Ranger
// (user rule); Kurumi and Tohka were measured before (stat priorities in findings) but their subclasses are cheap to add.
const tier3 = cls => c.DF.subclasses.filter(s => s.cls === cls && s.tier === 3 && s.name);
for (const id of TEAMS) {
  const t = team(id);
  const variants = [];
  for (const h of t.side.heroes) {
    if (h.hero === 'artemis') continue;
    const m = hero(h.hero);
    const cur = h.subclass ?? m.subclass;
    const curId = typeof cur === 'number' ? cur : c.DF.subclasses.find(s => s.name === cur)?.id;
    for (const s of tier3(m.cls)) if (s.id !== curId)
      variants.push({ name: `${h.hero}-${s.name.toLowerCase().replace(/[^a-z]+/g, '-')}`, purpose: 'swap', set: { [`${h.hero}.subclass`]: s.id } });
  }
  write(`subclass-${id}`, `teams-global/${id}.json`, variants, ['offense', 'defense']);
}

// S3 Offensive substat lines: 6 lines (one per piece) of each offensive line on one damage dealer at a time; the
// lines are compared with each other on that unit's own damage. Kurumi and Tohka have priorities already.
const CARRIES = { 'dark-global': ['ningrose', 'artemis', 'arachne', 'crassus'], 'green-kurumi': ['lilith', 'arachne'],
  'red-poseidon': ['aibell', 'hera', 'poseidon', 'saad'], 'ow-global': ['urd', 'asmodeus', 'lupin'], 'blue-tohka': ['azure-dragon'] };
for (const [id, units] of Object.entries(CARRIES)) {
  const variants = [];
  for (const u of units) for (const line of ['atk', 'as', 'crit', 'critdmg', 'haste'])
    variants.push({ name: `${u}-${line}6`, purpose: 'choice', unit: u, set: { [`${u}.lines`]: { [line]: 6 } } });
  write(`lines-${id}`, `teams-global/${id}.json`, variants, ['offense']);
}

// S4 Wyrmspells (swap): the other UR roar and the other UR ultimate of the wyrm's faction, and both.
const URS = c.DF.spells.filter(s => s.qualities.includes(8));
for (const id of TEAMS) {
  const t = team(id);
  const w = c.DF.wyrms.find(x => x.slug === t.side.wyrm.id);
  const fac = w.factions[0];
  const sp = t.side.wyrm.spells;
  const roar = URS.find(s => s.type === 3 && s.faction === fac && s.slug !== sp[2]);
  const ult = URS.find(s => s.type === 4 && s.faction === fac && s.slug !== sp[3]);
  const variants = [];
  if (roar) variants.push({ name: `roar-${roar.slug}`, purpose: 'swap', set: { 'wyrm.spells': [sp[0], sp[1], roar.slug, sp[3]] } });
  if (ult) variants.push({ name: `ult-${ult.slug}`, purpose: 'swap', set: { 'wyrm.spells': [sp[0], sp[1], sp[2], ult.slug] } });
  if (roar && ult) variants.push({ name: `both-${roar.slug}+${ult.slug}`, purpose: 'swap', set: { 'wyrm.spells': [sp[0], sp[1], roar.slug, ult.slug] } });
  write(`spells-${id}`, `teams-global/${id}.json`, variants, ['offense', 'defense']);
}

let n = { offense: 0, defense: 0 };
for (const [name, spec] of specs) {
  fs.writeFileSync(path.join(OUT, `${name}.json`), JSON.stringify(spec, null, 1));
  n[spec.mode] += spec.variants.length + 1;
}
console.log(`${specs.length} specs; cases (variants + base): offense ${n.offense}, defense ${n.defense}`);
console.log(specs.map(([k, s]) => `${k}:${s.variants.length}`).join(' '));
