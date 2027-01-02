#!/usr/bin/env node
// Round v60: how strong the 8 EX Noble Phantasms are (owner: SSR EX unit), at rank 1, 30M.
//   node experiments/v60/run.mjs owner|transplant --plan plan.json --seeds N [--first-seed K] --out results/x.jsonl [--workers 2] [--budget S]
// Arms. owner: own = the owner's NP; gen = the class's generic relic (sim/np-availability.json classFallback) at the same
// Divinity 3; stats = the NP at rank 0 (its stats, every effect off: same battle as gating all three parts away).
// transplant: the NP on a unit that doesn't own it. The engine then gives only its stats (GameHero.propertySkills checks
// Property.HeroID); experiments/v60/overrides/<wearer>.json makes the wearer the owner, so the effects work too (test only).
// h: in-battle ATK% and Max HP% (props 120 / 320) added to all six heroes of the tested side: the handicap that makes the
// matchups about even, and the yardstick ("the NP is worth +X% ATK and HP on the whole team"; analysis.py).
import fs from 'node:fs';
import path from 'node:path';
import { runAll, defaultWorkers } from '../../sim/run.mjs';
import { readRows, latestRows } from '../../sim/provenance.mjs';

const args = process.argv.slice(2);
const opt = (k, d) => { const i = args.indexOf(k); return i >= 0 ? args.splice(i, 2)[1] : d; };
const load = f => JSON.parse(fs.readFileSync(f, 'utf8')).side;
export const EX = {
  ares: ['fist_of_destruction', 'star_crystal_greatsword'], thor: ['thunderforged_armament', 'star_crystal_greatsword'],
  hades: ['sighing_spear', 'star_crystal_greatsword'], loki: ['horned_helm_of_trickery', 'star_crystal_greatsword'],
  poseidon: ['trident_of_the_seven_seas', 'star_crystal_greatsword'], apollo: ['sacred_solarflare_bow', 'dwarven_musket'],
  athena: ['aegis_shield', 'elven_greatshield'], venus: ['cradle_of_eros', 'star_crystal_greathammer'],
};
// natural team: [file, unit replaced (or the owner itself)]; common shell: Claude's Reflect with the owner in Drake's slot
const NATURAL = {
  ares: ['teams-global/dark-global.json', 'crassus'], thor: ['teams-global/red-poseidon.json', 'saad'],
  hades: ['teams-global/ow-global.json', 'lupin'], loki: ['teams-tw-field/otherworld.json', 'loki'],
  poseidon: ['teams-global/red-poseidon.json', 'poseidon'], apollo: ['teams-tw-field/light.json', 'tohka-yatogami'],
  athena: ['teams-tw-field/light.json', 'athena'], venus: ['teams-global/ow-global.json', 'venus'],
};
const SHELL = 'teams-tw-field/gaia-hypnos.json';
const PANEL = ['blue-tohka', 'dark-global', 'green-kurumi', 'ow-global', 'red-poseidon', 'xw-carry'].map(x => `teams-global/${x}.json`)
  .concat(['blue', 'dark', 'otherworld'].map(x => `teams-tw-field/${x}.json`));

function host(owner, kind) {
  const [file, out] = kind === 'shell' ? [SHELL, 'drake'] : NATURAL[owner];
  const s = load(file);
  const h = s.heroes.find(x => x.hero === out);
  if (out !== owner) { delete h.gear; delete h.subclass; delete h.np; h.hero = owner; if (kind === 'shell' && owner === 'athena') h.pos = 0; }
  return { file, s, h };
}
function withH(s, h) {
  if (h) s.account = { ...(s.account || {}), patch: { ...(s.account?.patch || {}), __dtExtraAttrs: { 120: h, 320: h } } };
  return s;
}
const mode = args.shift();
const plan = JSON.parse(fs.readFileSync(opt('--plan'), 'utf8'));  // [{ unit, kind, arms, h: [..], sides: ['A','D'] , wearer, nps }]
const cases = [];
for (const p of plan) for (const h of p.h) for (const arm of p.arms) {
  let file, s, x;
  if (mode === 'owner') {
    ({ file, s, h: x } = host(p.unit, p.kind));
    const [np, gen] = EX[p.unit];
    x.awake = 3; x.npOut = true;
    x.np = arm === 'own' ? { id: np } : arm === 'stats' ? { id: np, rank: 0 } : { id: gen };
  } else {
    file = SHELL; s = load(file);
    x = s.heroes.find(q => q.hero === p.unit);
    x.awake = 3;
    // ctl: EX-level stats with every effect off (rank 0). Effects reach a non-owner only with DT_OVERRIDES=...,overrides/<wearer>.json
    if (arm === 'ctl') x.np = { id: EX.poseidon[0], rank: 0 }; else if (arm !== 'base') x.np = { id: EX[arm][0] };
  }
  withH(s, h);
  for (const o of PANEL) {
    if (o === file) continue;
    if (p.noExNp && ['dark-global', 'ow-global', 'otherworld'].includes(path.basename(o, '.json'))) continue;  // they field Venus / Loki with their NPs, which the override takes away
    const opp = path.basename(o, '.json') + (o.includes('tw') ? '-tw' : ''), os = load(o);
    for (const sd of p.sides || ['A', 'D']) cases.push({ name: `${mode}|${p.unit}|${p.kind || 'shell'}|${arm}|h${h}|${opp}|${sd}`,
      meta: { mode, unit: p.unit, kind: p.kind || 'shell', arm, h, opp, side: sd, sign: sd === 'A' ? 1 : -1 },
      scenario: { tier: '30m', left: sd === 'A' ? s : os, right: sd === 'A' ? os : s } });
  }
}
const out = opt('--out'), budget = Number(opt('--budget', 0));
fs.mkdirSync(path.dirname(out), { recursive: true });
const done = fs.existsSync(out) ? latestRows(readRows(out)) : [];
const meta = new Map(cases.map(c => [c.name, c.meta]));
const st = fs.createWriteStream(out, { flags: 'a' }), t0 = Date.now();
await runAll(cases, { seeds: Number(opt('--seeds', 1)), firstSeed: Number(opt('--first-seed', 0)), workers: Number(opt('--workers', defaultWorkers())),
  done, deadline: budget ? t0 + budget * 1000 : Infinity,
  onResult: (r, d, n) => {
    const { units, ...slim } = r;
    st.write(JSON.stringify({ ...slim, pu: units.map(u => [u.side, u.hero, u.dmg, u.heal, u.taken, u.fellAt ?? null]), meta: meta.get(r.name) }) + '\n');
    if (d % 10 === 0 || d === n) process.stderr.write(`\r${d}/${n} battles, ${((Date.now() - t0) / 1000).toFixed(0)} s`);
  } });
st.end();
