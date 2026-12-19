#!/usr/bin/env node
// Prints the names a team file can use, from the site's catalog (needs local/site, see tools/fetch_site.mjs).
//
//   node tools/list_ids.mjs              everything
//   node tools/list_ids.mjs heroes       one list: heroes | wyrms | wyrmspells | artifacts | subclasses | gear | relics
//   node tools/list_ids.mjs heroes mage  filter any list by a word (class, faction, part of a name)
//
// Heroes show their class and the slots they may stand in (game rule, checked by sim/scenario.mjs):
// pos 0-2 front, 3-5 middle, 6-8 back.
import { catalog } from '../sim/catalog.mjs';

const { DF } = catalog();
const [what, filter] = process.argv.slice(2);
const faction = id => DF.factions[id]?.name ?? '';
const SLOTS = { guardian: '0-2 (front)', warrior: '0-5 (front, middle)', assassin: '0-8 (any)', priest: '3-8 (middle, back)', archer: '3-8 (middle, back)', mage: '3-8 (middle, back)' };
// same class lookup as the formation check in sim/scenario.mjs
const heroClass = h => h.cls ?? { 1: 'guardian', 2: 'priest', 3: 'assassin', 4: 'warrior', 5: 'archer', 6: 'mage' }[h.post] ?? '?';

const lists = {
  heroes: () => DF.heroes.map(h => [h.slug, heroClass(h), (h.factions || []).map(faction).join(' / '), `pos ${SLOTS[heroClass(h)] || '?'}`]),
  wyrms: () => DF.wyrms.filter(w => w.slug).map(w => [w.slug, (w.factions || []).map(faction).join(' / ')]),
  wyrmspells: () => DF.spells.filter(s => s.slug).map(s => [s.slug, s.name, s.faction ? faction(s.faction) : 'any wyrm']),
  artifacts: () => DF.artifacts.map(a => [a.slug, a.name]),
  subclasses: () => DF.subclasses.map(s => [s.name, s.cls, `tier ${s.tier}`, s.effect || '']),
  gear: () => DF.gear.sets.map(s => [s.name, s.text || '', Object.values(s.pieces).map(p => p.name).join(', ')]),
  relics: () => DF.relics.filter(r => r.slug).map(r => [r.slug, r.name]),
};

const pick = what ? [what] : Object.keys(lists);
for (const k of pick) {
  if (!lists[k]) { console.error(`unknown list ${k}; known: ${Object.keys(lists).join(', ')}`); process.exit(1); }
  const rows = lists[k]().filter(r => !filter || r.join(' ').toLowerCase().includes(filter.toLowerCase()));
  console.log(`\n== ${k} (${rows.length})`);
  const w = Math.max(...rows.map(r => String(r[0]).length), 4);
  for (const r of rows) console.log(String(r[0]).padEnd(w + 2) + r.slice(1).filter(Boolean).join('  |  '));
}
if (!what) console.log('\nGear in a team file: "gear": { "armor": "<set name>", "weapon": "<piece name>", "accessory": "<piece name>" }; wyrmspells must fit the wyrm\'s faction.');
