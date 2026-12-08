// Round v25 (planned 2026-12-08): the TW league with our updated teams, and the first optimization pass (subclasses,
// Overdrive order, flex picks), Light Zeus and XW carry first. User: assume every team carries some setup error; compare
// the optimized versions, not the originals.
//   node experiments/v25/make.mjs
// Writes:
//   experiments/v25/tw-pool/   the 7 TW field teams plus the leads found since round v22 (each tagged with its archetype)
//   experiments/v25/opt-light/ TW Light: every unit on every tier-2 / tier-3 subclass of its class
//   experiments/v25/opt-xw/    global XW carry: same subclass screen, Overdrive off / first per unit, and the 15 flex pairs
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { catalog } from '../../sim/catalog.mjs';

const here = path.dirname(fileURLToPath(import.meta.url));
const root = path.join(here, '..', '..');
const read = p => JSON.parse(fs.readFileSync(path.join(root, p), 'utf8'));
const clean = d => { fs.mkdirSync(d, { recursive: true }); for (const f of fs.readdirSync(d)) if (f.endsWith('.json')) fs.unlinkSync(path.join(d, f)); };
const swap = (side, from, to) => { const s = structuredClone(side); const h = s.heroes.find(x => x.hero === from); if (!h) throw new Error(`no ${from}`); Object.assign(h, { hero: to }); for (const k of ['gear', 'np', 'subclass', 'lines']) delete h[k]; Object.assign(h, to === 'tohka-yatogami' ? { gear: { armor: 'Haste', weapon: 'Last Whisper', accessory: 'Eagle Warrior Portrait' } } : {}); return s; };

// ---- TW pool league ----
const pool = path.join(here, 'tw-pool');
clean(pool);
const putPool = (id, archetype, name, side, from) => fs.writeFileSync(path.join(pool, `${id}.json`), JSON.stringify({ id, name, archetype, from, side }, null, 1) + '\n');
for (const f of fs.readdirSync(path.join(root, 'teams-tw-field')).filter(f => f.endsWith('.json'))) {
  const t = read(`teams-tw-field/${f}`); const a = path.basename(f, '.json');
  putPool(`${a}--field`, a, `${a} (current field)`, t.side, `teams-tw-field/${f}`);
}
const leads = [
  // [id, archetype, name, side, from] -- leads measured against the current TW field (rounds v22 / v23)
  ['blue--spimo-for-honoka', 'blue', 'Blue, Spimo for Honoka (v23 +0.20)', read('experiments/v23/honoka/blue--honoka-spimo.json').side, 'experiments/v23/honoka'],
  ['blue--venus-for-honoka', 'blue', 'Blue, Venus for Honoka (v23 +0.12)', read('experiments/v23/honoka/blue--honoka-venus.json').side, 'experiments/v23/honoka'],
  ['blue--tohka-for-urd', 'blue', 'Blue, Tohka for Urd (v23 +0.13)', read('experiments/v23/tohka-tw/tw-blue--tohka-for-urd.json').side, 'experiments/v23/tohka-tw'],
  ['dark--tohka-for-arachne', 'dark', 'Dark, Tohka for Arachne (v23 +0.13)', read('experiments/v23/tohka-tw/tw-dark--tohka-for-arachne.json').side, 'experiments/v23/tohka-tw'],
  ['gaia-hypnos--tohka-for-venus', 'gaia-hypnos', 'Gaia-Hypnos, Tohka for Venus (v23 +0.10)', read('experiments/v23/tohka-tw/tw-gaia-hypnos--tohka-for-venus.json').side, 'experiments/v23/tohka-tw'],
  ['gaia-hypnos--tohka-for-azure', 'gaia-hypnos', 'Gaia-Hypnos, Tohka for Azure Dragon (v23 +0.10)', read('experiments/v23/tohka-tw/tw-gaia-hypnos--tohka-for-azure-dragon.json').side, 'experiments/v23/tohka-tw'],
  ['gaia-hypnos--claude-drake', 'gaia-hypnos', "Claude's Reflect, Drake for Ningrose (v22 +0.31)", swap(read('teams/claude-dark-reflect.json').side, 'ningrose', 'drake'), 'teams/claude-dark-reflect.json'],
  ['otherworld--loki-for-drake', 'otherworld', 'Otherworld, Loki for Drake (v22 +0.25)', swap(read('teams-tw-field/otherworld.json').side, 'drake', 'loki'), 'teams-tw-field/otherworld.json'],
  ['otherworld--tohka-for-asmodeus', 'otherworld', 'Otherworld, Tohka for Asmodeus (v23 +0.14)', read('experiments/v23/tohka-tw/tw-otherworld--tohka-for-asmodeus.json').side, 'experiments/v23/tohka-tw'],
  ['green--tohka-for-caesar', 'green', 'Green, Tohka for Caesar (v23 +0.25)', read('experiments/v23/tohka-tw/tw-green--tohka-for-caesar.json').side, 'experiments/v23/tohka-tw'],
  ['green--tohka-for-hera', 'green', 'Green, Tohka for Hera (v23 +0.15)', read('experiments/v23/tohka-tw/tw-green--tohka-for-hera.json').side, 'experiments/v23/tohka-tw'],
  ['light--tohka-for-vivian', 'light', 'Light, Tohka for Vivian (v23 +0.31)', read('experiments/v23/tohka-tw/tw-light--tohka-for-vivian.json').side, 'experiments/v23/tohka-tw'],
  ['light--tohka-for-poseidon', 'light', 'Light, Tohka for Poseidon (v23 +0.26)', read('experiments/v23/tohka-tw/tw-light--tohka-for-poseidon.json').side, 'experiments/v23/tohka-tw'],
];
for (const [id, a, name, side, from] of leads) putPool(id, a, name, { ...side, server: 'tw' }, from);

// ---- optimization pass ----
const c = catalog();
function subclassScreen(dir, prefix, team) {
  const write = (vid, name, side) => fs.writeFileSync(path.join(dir, `${prefix}--${vid}.json`), JSON.stringify({ id: `${prefix}--${vid}`, base: prefix, name, side }, null, 1) + '\n');
  write('base', `${team.name} (base)`, team.side);
  let n = 0;
  for (const h of team.side.heroes) {
    const meta = c.hero(h.hero);
    const cur = h.subclass !== undefined ? (typeof h.subclass === 'number' ? h.subclass : c.subclass(h.subclass).id) : meta.subclass;
    for (const sc of c.DF.subclasses.filter(s => s.cls === meta.cls && s.tier >= 2 && s.id !== cur)) {
      const s = structuredClone(team.side);
      s.heroes.find(x => x.hero === h.hero).subclass = sc.id;
      write(`sub-${h.hero}-${(sc.name || sc.id).toString().toLowerCase().replace(/[^a-z0-9]+/g, '-')}`, `${h.hero} on ${sc.name || sc.id}`, s);
      n++;
    }
  }
  return { write, n };
}

const light = path.join(here, 'opt-light'); clean(light);
const L = subclassScreen(light, 'tw-light', read('teams-tw-field/light.json'));

const xw = path.join(here, 'opt-xw'); clean(xw);
const xwTeam = read('teams-global/xw-carry.json');
const X = subclassScreen(xw, 'g-xw', xwTeam);
// Overdrive order: off / first per unit (round v22 block F's screen)
const heroes = xwTeam.side.heroes.map((h, i) => ({ ...h, order: h.order ?? i }));
const byOrder = heroes.slice().sort((a, b) => a.order - b.order);
for (const h of heroes) {
  const off = structuredClone(xwTeam.side); off.heroes = heroes.map(x => x.hero === h.hero ? { ...x, odOff: true } : { ...x });
  X.write(`off-${h.hero}`, `${h.hero} Overdrive off`, off);
  if (h.order === byOrder[0].order) continue;
  const seq = [h, ...byOrder.filter(x => x.hero !== h.hero)];
  const first = structuredClone(xwTeam.side); first.heroes = heroes.map(x => ({ ...x, order: seq.findIndex(y => y.hero === x.hero) }));
  X.write(`first-${h.hero}`, `${h.hero} Overdrive first`, first);
}
// flex pairs (user: Ophelia, Scheherazade, Artemis, Poseidon, Hel, Atanith are the common picks for the last two slots)
const flex = ['ophelia', 'scheherazade', 'artemis', 'poseidon', 'hel', 'atanith'];
const slots = xwTeam.side.heroes.filter(h => ['ophelia', 'scheherazade'].includes(h.hero));
for (let i = 0; i < flex.length; i++) for (let j = i + 1; j < flex.length; j++) {
  if (flex[i] === 'ophelia' && flex[j] === 'scheherazade') continue;  // the base
  const s = structuredClone(xwTeam.side);
  const keep = h => !['ophelia', 'scheherazade'].includes(h.hero);
  s.heroes = [...s.heroes.filter(keep), { hero: flex[i], pos: slots[0].pos, order: slots[0].order }, { hero: flex[j], pos: slots[1].pos, order: slots[1].order }];
  X.write(`flex-${flex[i]}+${flex[j]}`, `flex pair ${flex[i]} + ${flex[j]}`, s);
}
const count = d => fs.readdirSync(d).filter(f => f.endsWith('.json')).length;
console.log(`tw-pool ${count(pool)} teams; opt-light ${count(light)} files (${L.n} subclass variants); opt-xw ${count(xw)} files`);
