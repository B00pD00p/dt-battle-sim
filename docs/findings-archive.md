# Findings archive

Every round and study in full, oldest first after the placement audit. `docs/findings.md` holds the standing assumptions (Setup used) and the current state; read a section here when a question needs its numbers or method.

## Placement audit (2026-12-10): results that ran an illegal formation

Static check of every team file that went into a battle (`python3 -I analysis/placement_audit.py`): the committed files, plus the variant folders regenerated from their scripts (v9, v11-substats, v23, v24, v26, v27; the v21 / v22 swap specs emulated). The PC copy was audited too (2,589 team files, including the v18 screen variants as they were generated and run on 2026-12-07): 101 illegal, and every one beyond the table below is a warrior in the back row. Not audited: `league.mjs impact` runs (built in memory). Deaths weren't checked.

**What counts (user, 2026-12-10):** a result is invalid if a priest, archer or mage stood in front (and died there), or a guardian stood outside the front row. A warrior in the back row (61 files: Drake and Tohka in Claude's Reflect, TW Blue, TW Otherworld, the v23 / v24 / v25 Tohka drop-ins) likely doesn't change much, since warriors close the distance anyway; those results stand. The engine moves units by its own logic; no warrior-specific charge was checked.

| Result | Illegal unit | Status |
|---|---|---|
| v4 / v5 Red screens: Lupin or Zeus for Saad / Galahad (front); Kotori or Salome for Aibell, Hera, Morgana, Poseidon (middle / back) | squishy in front / guardian out of front | Invalid; the v5 "Red is near its best" conclusion doesn't rest on them |
| v7 Mimir in Red's Saad slot (front, both relics) | archer in front | Invalid; her Hera-slot result and the other hosts stand |
| v20 Catherine for Saad in Red (front, +0.10) | mage in front | Invalid; her other slots stand |
| v4 / v8 Kotori in Otherworld (Asmodeus / Lupin slot, middle / back) | guardian out of front | Invalid; the Kotori build test's Red (Galahad slot) and Dark Gaia (Gaia slot) hosts are legal, so "below average in every slot" rests on those two |
| v7 grace team (Caesar middle) | guardian out of front | Invalid (that team was dropped) |
| v27 Caesar for Azure Dragon (planned) | guardian in the middle | Dropped before the run |

- No current field team, no live TW comp and no result in use is affected. The TW tier list (Claude's Reflect with Drake first) and the forecast stand as measured; their warrior-in-back files were still moved to legal slots (Drake 3 / Hypnos 7; Tohka 5; Drake 5), so later rounds run legal formations.
- The v18 screen is clean: its pools only put guardians into guardian slots (Dark's Pompey) and its other slots (Crassus, a mage; Blue's Azure Dragon and Green's Hitomi, warriors, middle) got no guardians or front-row squishies; the one illegal file is Drake in the back row (`t-ow--lupin-drake`).
- Lesson: the engine is no check on game rules. Placement is now enforced in `sim/scenario.mjs` (any battle with an illegal formation refuses to build), and `sim/selftest.mjs` checks every team file in the folders the overnight plan runs, so an illegal variant stops the batch before it starts. Rule for all future formations (user): legality must be met (CLAUDE.md).

## Key finding: site entry is at 120 ms, so every opening cast starts at 160 ms (2026-12-08, real engine)

Engine hooks on `_SiteEnterBattle` and `NoteASkillPlay` (`/tmp/casts.mjs`, `/tmp/order160.mjs`, 30M tier, 7 battles, both sides) show that units enter the site at **120 ms**, not 40 ms, in every battle. The start-of-battle priority list (Claude Doc, rev 18) and earlier notes assumed 40 ms. Timeline on the engine clock (the same clock the doc's delayed rows already use):

- 40 ms: creation passives (CreateRole / BattlefieldBegin, no delay). The doc labels this frame 0 ms; delays still count from 0, so CreateRole + d lands at `40 * ceil(d / 40)` (Pompey's +33 ms is the same 40 ms frame, Darkmoon's +200 ms is 200 ms).
- 120 ms: site entry (`BattleBegin`, event 4).
- 160 ms: site-entry passives with no delay; then, in the same frame, every opening auto-cast begins. Inside that frame all passives (site-entry and CreateRole + 160 ones) resolve before the first cast, in both orientations.
- Site entry + d: counted from 120 ms, rounded up to a frame (Ningrose + 33 -> 160, Lupin + 167 -> 320).
- Casts: effect at `160 + 40 * ceil(d / (40 s))`. Every cast row moves +120 ms at equal attack speed; cast-vs-cast order, jitter spreads and the speed needed to gain a frame are unchanged (the formula's `T' - 40` becomes `T' - 160`). Fixed-speed casts measured exactly +120 (Vivian 760, Pan Junbao 1360, Urd 160).

Changes to the priority list (old -> new, ms):

| Row | Old | New |
|---|---|---|
| Battle-start passives (Zeus, Himiko, Hypnos mark, Urd immunity, Gaia, Kotori, energy starts, CreateRole NPs ...) | 0 | 40 (label only, order unchanged) |
| Site-entry passives: Pan Junbao opener buff, Salome, Spimo, Xuan Wu's second Mystic Sun, Seven Veils, Night Tale Lamp (BattleBegin part), Acolyte / Fanatic / High Priest / Executor | 40 | 160 |
| Ningrose debuff (BattleBegin + 33) | 80 | 160 |
| Lupin / Arsene Robin, Prismatic Mechanism (BattleBegin + 167) | 240 | 320 |
| Drasill first heal pulse (loop buff `15014301` added at site entry, first tick after 100 ms, then every 1 s) | 160 | 280 (loop buff measured at 160; pulse derived from the buff timer) |
| Urd, Shadow Shift | 40 | 160 |
| Anubis, Scale 1 (then 560, 960) | 160 | 280 (then 680, 1080) |
| Caligula | 320 (320-360) | 440 (440-480) |
| Lilith teleport; Poseidon blizzard | 360 | 480 |
| Talos launch | 440 (440-480) | 560 (560-600) |
| Thor throw | 520 (520-560) | 640 (640-680) |
| Quetzal | 600 (560-640) | 720 (680-760) |
| Vivian possession (fixed) | 640 | 760 |
| Gabriele | 840 (840-920) | 960 (960-1040) |
| Azure Dragon | 880 (840-920) | 1000 (960-1040) |
| Hela throw | 960 (920-1040) | 1080 (1040-1160) |
| Lilith missiles; Pinocchio hit | 1080 | 1200 |
| Pan Junbao taunt (fixed) | 1240 | 1360 |
| Animationstun column | as listed | +120 each |

Unchanged (CreateRole + delay, measured): Pompey 40, Xuan Wu 80 / 120 / 160, Hypnos / Hera / Gaia / Orion / Gullveig 120, Faust's Homunculus 160, Apollo, Darkmoon, Ningrose's Scarlet Poison, Mimir 200, Artemis 280 / 520, Rockflow Cut 320, Talos Mech Spheres 800, Jormungandr 1000, Pinocchio 4000, Hades 4520, Morgana 5000, Ophelia 10000.

Order flips this causes (casts vs fixed passives; cast-vs-cast order is unchanged):

1. Urd is no longer first. Every passive up to 160 ms now lands before Shadow Shift: Pompey's Intimidation and taunt, Xuan Wu's Fervor / Morale / buffs, Hypnos's follow-up, Hera, Gaia, Orion, Gullveig's Lich Soul Box, the Ningrose debuff, all site-entry passives, and (same frame, passives first) Faust's Homunculus stun and Drasill's loop buff. Urd still beats every 200 ms effect, including Darkmoon.
2. Anubis's first Scale moves from before to after Apollo's Fervor, Artemis's Darkmoon, Ningrose's Scarlet Poison and Mimir's Flask (200 ms), and shares the 280 ms frame with Artemis's second buff, which goes first.
3. Talos's launch (560) moves behind Artemis's third effect (520).
4. Jormungandr's Ringbound Demonblade (1000) moves ahead of Hela (1080) and ties Azure Dragon (passive first).
5. Lupin's Prismatic Mechanism (+20% Attack Speed) now lands 160 ms into every opening wind-up instead of 200 ms, so it covers slightly more of each. It still lands after Anubis and before Caligula.

Still true: passives before casts in the same frame; cast order among themselves; NP start effects are all passives. The old caveat "a walk-in to the first site would shift casts" stays: 120 ms is what the simulator's arena setup produced in every battle tried.

## Kurumi vs Tohka

- Kurumi reaches full output about 4 s in (Wild); Tohka ramps with Spiritual Power (about 300 at 15 s, 620 at 30 s, cap 1,000 at about 50 s).
- Tohka's total damage overtakes Kurumi's at roughly 18-30 s in 6v6 and 30-50 s single target, then ends up about 2.4-3x ahead past 60 s.
- Damage sources: Kurumi about 90% Castle Zayins, 4% Zayin bullets, 3-10% clones; Tohka 67-90% Halvanhelev, rest Enhanced Basic Attacks. Normal basic attacks are about 0% for both with 66 Haste.
- Enemy damage reduction hurts Tohka far more (her bonus factor is about 0.65-0.84 vs Kurumi's about 2.3).

## Subclasses

- Kurumi: Sharpshooter beats Scout by about 15-25% at normal crit chance (about 17%). At about 100% crit Scout is equal or slightly ahead; below the AS cap with high crit, Scout is about 8-11% ahead. Others (Hunter, Sniper, Light Ranger, Guerrilla, Bloodhunter, Tracker, Ranger, Arrowslinger) are 7-30% behind Scout.
- Tohka: Arcane Duelist best (about +10-16% over Sword Master solo, +24-28% with Xuan Wu and Ophelia buffs). Lord is effectively +8% ATK only because of the data bug. Swordsman and Champion about +9%, Vanguard nothing.

## Model fix 2026-12-06: Tohka's skill priority

The data's ASkill priorities are Overdrive 5 > Spiritual Power Barrier 4 > Twin Slash 3 > Enhanced Basic Attack 2 > basic 1. The model used to run Enhanced Basic Attacks before the barrier and Twin Slash, which delayed her blessings (Grace) and Twin Slash. Fixed (and Twin Slash now adds to remaining Enhanced Basic Attack stacks, up to 9). Tohka numbers from before this fix (Kurumi vs Tohka timings, Tohka subclass and stat-priority results below) understate her and need a rerun.

## Tohka wyrmspell and gear combinations (model r12, after the fix)

Wyrmspells are faction-locked (confirmed by the user): Radiant Smite / Rallying Roar need the gold wyrm; Efficiency Mastery / Aether Roar / Blessed Roar / Arcane Legacy need the blue wyrm (no Dragonmight Fervor; its orbs cut ally Overdrive cooldowns). The Arcane 2 pc takes the weapon/accessory slots (replaces Last Whisper + Eagle Warrior Portrait).

Tohka (Arcane Duelist, ally Overdrive every 6 s) as % of Kurumi (Sharpshooter, no team), maxed accounts, fights 15-30 / 31-60 / 61-90 s:

| Wyrm + wyrmspells | Weapon + accessory | Armor | % of Kurumi |
|---|---|---|---|
| Gold: Radiant Smite + Rallying Roar | Last Whisper + Eagle | 4 Haste | 132 / 192 / 360 |
| Blue: Efficiency Mastery + Aether Roar | Last Whisper + Eagle | 4 Haste | 55 / 123 / 304 |
| Blue: Efficiency Mastery + Aether Roar | Arcane 2 pc | 4 Haste | 92 / 143 / 256 |
| Blue: Efficiency Mastery + Blessed Roar | Last Whisper + Eagle | 2 Haste + 2 Crit Damage | 48 / 108 / 318 |

- One enemy cost-up layer per Overdrive (buff 121) cancels the Arcane set's -1 on early Overdrives; Radiant is unaffected unless the enemy also runs Costly Bane.
- Team energy is not modeled: cost changes only switch effects on and off.

## Kurumi with Lilith, Artemis and Chiron; Tohka with 2-3 ally Overdrives per own (model r13)

Kurumi (Sharpshooter) gain, maxed, % of Kurumi alone (15-30 / 31-60 / 61-90 s):

| Ally | Effect on Kurumi | Gain |
|---|---|---|
| Lilith | +50 Bonus Damage while Kurumi is in Wild (talent L7). Live text: only vs targets with Echo of Pain (assumed on 50% of hits); data: no Echo check | 110% (data rule: 120%) |
| Artemis | Overdrive (every 12 s assumed): ranged allies +25 Haste, +52 Bonus Damage for 9 s; Phantom Hunt 50% Physical Defense Down (-35%, 8 s) per volley | 133-140% |
| Chiron | Light orb on Kurumi (highest ATK): each enemy-targeted cast fires 170% of her ATK magic damage; +25 +25 AS in Wild | 127-131% |
| All three | | 194 / 197 / 200 (185-216 across Echo 25-75%, Artemis every 10-15 s) |

- Sharpshooter still beats Scout with this team (Scout 177-187%).

Tohka (no team support modeled) as % of Kurumi + all three, maxed:

| Build | Ally ODs per Tohka OD | % of Kurumi + team |
|---|---|---|
| Gold: Radiant + Rallying, Last Whisper + Eagle, 4 Haste | 2 | 73 / 96 / 170 |
| Gold: Radiant + Rallying, Last Whisper + Eagle, 4 Haste | 3 | 89 / 131 / 194 |
| Blue: Efficiency + Aether, Last Whisper + Eagle, 4 Haste | 2 | 28 / 67 / 159 |
| Blue: Efficiency + Aether, Last Whisper + Eagle, 4 Haste | 3 | 35 / 109 / 192 |
| Blue: Efficiency + Aether, Arcane 2 pc, 4 Haste | 3 | 54 / 93 / 143 |
| Blue: Efficiency + Blessed, Last Whisper + Eagle, 4 Haste | 3 | 35 / 106 / 191 |

## Tohka with Xuan Wu + Scheherazade, and subclasses on the blue wyrm (model r14)

Kurumi = Sharpshooter + Lilith/Artemis/Chiron. Tohka = 4 Haste, Last Whisper + Eagle. Maxed accounts, 15-30 / 31-60 / 61-90 s:

| Tohka build | 2 ally ODs | 3 ally ODs |
|---|---|---|
| Gold Radiant + Rallying, Duelist, Xuan Wu + Scheherazade | 84 / 153 / 269 | 103 / 201 / 300 |
| Blue Efficiency + Aether, Duelist, Xuan Wu + Scheherazade | 46 / 116 / 239 | 57 / 179 / 281 |
| Blue Efficiency + Blessed, Duelist, Xuan Wu + Scheherazade | 43 / 116 / 236 | 54 / 171 / 273 |

Subclasses, blue Efficiency + Aether, 2.5 ally ODs: Arcane Duelist 49 / 132 / 249; Swordsman 45 / 122 / 231; Champion 45 / 121 / 229; Lord (data) 42 / 113 / 215; Sword Master 41 / 112 / 212; Vanguard 41 / 111 / 210. Lord as described (39 Bonus Damage per buff) would be 70 / 192 / 366. Blessed Roar gives the same order, slightly lower.

- Assumptions that matter: Tohka shielded at half of Xuan Wu's 8 s ticks (25%: Duelist 44 / 109 / 209; 75%: 53 / 154 / 286); Scheherazade's Blessed Boon picks Tohka 1/3 of the time when she has no cost layer (never: 38 / 113 / 235; always: 75 / 159 / 267).

## Gold vs blue wyrm: team Overdrive count (model/team_energy.py)

Team: Tohka (cost 3, cd 18), Xuan Wu (3, 20), Scheherazade (6, 20), three cost-3 allies; AI fires any affordable Overdrive at once. Overdrives per 90 s (0-30 / 30-60 / 60-90 s):

| Wyrm | Team ODs | Tohka ODs | Ally ODs per Tohka OD |
|---|---|---|---|
| Gold | 7.9 / 9.4 / 9.6 = 26.9 | 6.9 | 2.9 |
| Blue (+0.15/s live) | 10.4 / 10.6 / 11.0 = 32.0 | 7.5 | 3.2 |
| Blue (+0.10/s data) | 30.8 | 7.3 | 3.2 |
| Blue + Blessed Roar | 32.2 | 7.6 | 3.2 |
| Gold, no cost cuts (no Scheherazade boon, no Tohka talent) | 19.0 | 4.3 | 3.4 |
| Blue, no cost cuts | 24.0 | 5.8 | 3.1 |

- Blue: +19% team Overdrives (+26% without cost cuts), mostly from regen +0.15/s and the 5 starting energy (gold 2). The orbs and Blessed Roar barely matter because the team is energy-limited, not cooldown-limited.
- Feeding these rates into the damage model (Tohka OD every 13.0 s gold / 12.0 s blue, 2.9 / 3.2 ally ODs, Xuan Wu + Scheherazade, maxed, % of Kurumi + team): gold Radiant 65 / 140 / 223; blue Efficiency + Aether 52 / 140 / 248. Kurumi's own Overdrives are still cooldown-limited in her model.

## Energy-limited comparison with full teams (model r15)

Tohka team (Overdrive order): Tohka > Artemis (haste gear + Arcane set, free Overdrive) > Xuan Wu > Ally A > Ally B > Scheherazade (Night Tale Lamp rank 1 = lowest; High Priest). Kurumi team: Kurumi > Artemis (free) > Lilith > Chiron > Ally A > Ally B, green wyrm. Both teams: High Priest, facing an Executor. Tohka: Arcane Duelist, 4 Haste, Last Whisper + Eagle. Maxed accounts, Tohka as % of energy-limited Kurumi + team, 15-30 / 31-60 / 61-90 s:

| Tohka setup | Team ODs / 90 s | Tohka ODs | NP Peerless (25/blessing) | NP Peerless off |
|---|---|---|---|---|
| Gold: Radiant + Rallying | 38.0 | 8.0 | 205 / 376 / 537 | 174 / 327 / 470 |
| Blue: Efficiency + Aether | 41.7 | 8.3 | 173 / 333 / 511 | 146 / 288 / 445 |
| Blue: Efficiency + Blessed | 42.6 | 8.7 | 155 / 328 / 484 | 130 / 282 / 420 |

- Kurumi's team: 33 team ODs, Kurumi 5; energy limits cut her to 75-77% of her cooldown-limited damage.
- Tohka's gain over r14 (gold, Peerless off): Artemis's free Overdrives (Awakening + Phantom Hunt Defense Down) about +17%, Scheherazade's Wish blessings +7%, boon cost cuts / shields +6%, the energy schedule itself about +20%.
- Tohka 5th in Overdrive order instead of 1st: 7.6 ODs instead of 8.0, about -10% damage.

- Arcane Legacy (SSR 102, re-checked 2026-12-06) in the same setup, blue wyrm: + Aether 121 / 211 / 306, + Blessed 111 / 209 / 290, vs Efficiency + Aether 173 / 333 / 511. Only her Twin Slash hit qualifies (1.5% of her damage); Halvanhelev (type 3) and Enhanced Basic Attacks (type 4) don't, and both Twin Slash and the barrier (both ASkill type 2) spend stacks.

## Spiritual Power ramp in the r15 setup (model r16)

1,000 SP (guaranteed crits) at a median of 35 s on gold (10-90%: 32-36 s) and 32 s on blue (31-34 s); average SP 238 / 521 / 847 at 10 / 20 / 30 s on gold, 271 / 598 / 912 on blue. Solo (ally OD every 6 s, no supports) it was about 50 s. Uses the live 40 SP per Awakening / 20 per blessing (the local wiki copy from 2026-11-30 still says 30 / 15; dtwiki now says 40 / 20).

## First impact sweep with the real engine (sim/sweep.mjs, 2026-12-06)

`scenarios/tohka-vs-kurumi.json`, both accounts maxed in the website's sense (all account systems max, artifacts level 20, UR wyrmspells, NP rank 1). Left: Xuan Wu, Hercules, Tohka (Arcane Duelist, 4 Haste, Last Whisper + Eagle), Artemis (Haste + Arcane), Scheherazade (High Priest), Ophelia; gold wyrm with Agility Aura, Rallying Roar, Radiant Smite. Right: Pompey, Azure Dragon, Lilith, Kurumi (Sharpshooter), Artemis, Chiron; green wyrm with Agility Aura, Wild Advance. 120 s, 4 seeds, left-side changes only.

- Every battle ran to time-up (no team wipe); baseline HP margin +0.23 with sd 0.38 per battle, so only large effects are clear at 4 seeds.
- Clear: howlkins off (left team wiped in about 16 s), all artifacts at level 10 instead of 20 (margin -1.06, own damage x0.15 relative to the enemy's), wyrmspell system off (-0.48).
- Next tier, each about -0.3 to -0.4 but within about 2 standard errors: Elysian Cup / Mjolnir / Vajra / Eternal Spear at level 0, Agility Aura removed, Tohka without NP, Scheherazade without NP or as Friar, wyrmspells SSR instead of UR.
- No measurable effect: Eye of Horus level 0 and Ophelia NP rank 6 gave battles identical to the baseline (for Eye of Horus, maxed accounts may already sit at the 1,500 Crit A cap; not checked).
- Needs a rerun with more seeds and realistic (non-max) accounts before ranking the middle of the table.

## First meta league (sim/league.mjs, 2026-12-06, preliminary)

Four teams from `teams/` (formations and Overdrive orders are first guesses, not checked against the game), hideoutgacha builds, 4 seeds per matchup, left = attacker, defender wins at time-out.

| Team | Tier max: attack win / defense hold / avg HP margin | Tier mid: same |
|---|---|---|
| Dark Gaia | 50% / 100% / +0.82 | 75% / 100% / +0.73 |
| Light Zeus | 17% / 67% / -0.00 | 17% / 17% / -0.51 |
| Green Kurumi | 8% / 92% / -0.24 | 50% / 42% / -0.20 |
| Otherworld Summons | 0% / 67% / -0.58 | 42% / 58% / -0.02 |

- Maxed accounts: most non-Dark fights time out (the defender holds). Mid tier: fights end in 20-55 s.
- Light Zeus vs Dark Gaia: Light is wiped in about 41-44 s at max. Zeus deals little (95-231M vs Poseidon's 718-878M) and dies at 21-33 s, so the Vivian possession or the formation may not be set up right. Check before trusting Light's results.

### Update: stalemates and the 30M tier (2026-12-06)

- The time-outs at max come from the max preset's howlkins (all 190 maxed), not from the teams: see mechanics-notes. Max-tier results aren't representative.
- 30M tier (user's description of artifacts; howlkins and hero investment still placeholders; 8x8 artifact grid; Agility Aura with 4 sub-slot auras; Light Zeus fixed to Zeus first in Overdrive order on Last Whisper + Eagle with Vivian directly in front of him), 2 seeds: Dark Gaia attack 83% / defense 100% / margin +0.83; Light Zeus 33% / 67% / +0.08; Green Kurumi 33% / 67% / -0.22; Otherworld 0% / 17% / -0.69. Almost no time-outs; fights end in 15-85 s.
- Light Zeus vs Dark Gaia at 30M: Light is wiped in 13-17 s and Zeus dies at about 10 s having dealt 26M, so Zeus never reaches his Overdrives. Whether Vivian's possession lands isn't checked yet.

## Otherworld improvement and Reflect Aura (2026-12-06, 30M tier, sim/league.mjs impact / compare)

Field: Dark Gaia, Green Kurumi, Light Zeus (teams/). Own HP margin averaged over attacking and defending; 2-3 battles per opponent per side, so differences under about 0.1 are noise.

- Diagnosis: Otherworld dealt 0.3-0.9B per fight vs 1.5-3.6B from opponents; Spimo and Venus out-heal (up to 6.4B) but nothing kills; Loki dies first (8-28 s).
- Round 1 (one change at a time, attacking): Reflect Aura in the empty defense-aura slot +0.95; Gaia for Heidren +0.23 (better vs every opponent); Lupin for Faust +0.12; Hel for Venus +0.10. Subclasses, NP on/off, roar/special swaps, artifacts: all within about 0.17.
- Round 2 (stacked): baseline -0.70 (17% wins) -> +Reflect +0.20 (56%) -> +Gaia +0.30 (67%) -> +Lupin +0.34 (67%) -> +Hel +0.29 (Hel worse vs Dark).
- Reflect Aura is generic, so the field was given it too: improved Otherworld still +0.37. League with Reflect on every team (30M): Dark Gaia 58% attack / 100% hold / +0.58; improved Otherworld 25% / 100% / +0.29; Otherworld baseline 25% / 92% / +0.15; Green 17% / 75% / -0.17; Light 0% / 8% / -0.84 (Light's burst gets reflected).
- Round 3 (Loki's slot, field with Reflect): Urd +0.71, Ningrose +0.60 vs ow3 +0.37; Apollo, Hades, Jing no gain.
- Round 4 (Urd plus Ningrose replacing a third unit): replacing Lupin +0.78 (83% wins, 67% attack, positive vs all three); replacing Asmodeus +0.72; replacing Venus +0.35 (Dark -0.79: Venus is essential).
- 55M check: baseline +0.12, ow3 +0.44, Urd + Ningrose +0.55 (Dark -0.07).
- Re-check after the 30M tier update (heroes Diamond, relics rank 1 / 4 stars, wyrm Red 4, codex 30%, parts at artifact level), racing 1-3 battles per opponent per side: Urd for Loki +0.87 (94% wins, 89% attack), ow3 (Loki) +0.78, Urd + Ningrose +0.74, Hades +0.68, Ningrose +0.62; Jing and Apollo dropped early. Conclusions shift with the account settings, so re-check winners when a tier changes.
- Result: `teams/otherworld-improved.json` (Gaia, Asmodeus, Urd, Spimo, Venus, Lupin; Reflect Aura). Variants and the Reflect field are in `experiments/ow-2026-12-06/`.
- Light Zeus with the new tiers and Zeus first in Overdrive order: Zeus now deals about 1.4B per fight at 30M (was 26-287M).

## Round v5: red slots, Blue Tohka, a designed team (2026-12-06, 30M)

Details per round in `experiments/LOG.md`.

- Red (Poseidon, Hera, Galahad, Aibell, Saad, Morgana): near its best as is; Overdrive off on Morgana or Galahad +0.06, two-tank and no-tank setups worse. Racing showed the winner's curse: the leader after 8 battles (+0.40) ended at +0.13.
- Blue Tohka (Xuan Wu, Tohka, Azure Dragon, Artemis, Scheherazade, Ophelia; Efficiency Mastery + Aether Roar): about 0 (beats Green and Light, loses to Dark and Otherworld); light wyrm and Drain change little.
- Claude's Reflect (Gaia, Hypnos, Urd, Artemis, Ningrose, Spimo; Otherworld wyrm, Reflect): +0.81, 88% wins, positive vs all five other teams (Dark +0.92, improved Otherworld +0.23), confirmed over 50 battles. Built from parts that measured well elsewhere, so it inherits their tuning.
- Bias control (user's concern): `experiments/overnight-plan.txt` gives every team the same standard screen before teams are compared again.

## Round v7: Mimir, and a screen of every unit (2026-12-06, 30M, real engine)

Field = `teams/` (7 teams). Margins are own HP margin averaged over attack and defense. Details and file names in `experiments/LOG.md`. Fix in this round: Lilith, Loki, Catherine and Mimir now get Divinity 3 (they own an NP but default to another relic; before, they ran at Divinity 1), so Dark Gaia and Green Kurumi in the field are a little stronger than in earlier rounds.

**Mimir**
- In existing teams she is worse than whoever she replaces: Light Zeus (base -0.65) -0.66 to -0.86 in Poseidon's or Scheherazade's slot; Blue Tohka (-0.17) -0.48 / -0.71 for Artemis; Red (+0.05) -0.26 to -0.68 for Saad or Hera (12 battles each). In Claude's Reflect, Ningrose's slot: +0.82 with her own NP, +0.78 with the site's Star Crystal Greatsword, vs Ningrose +0.84 (48 battles each): about equal, no gain.
- Her damage depends on staying alive: 435M per fight in Claude's Reflect (Ningrose 420M), 87-198M in Blue Tohka, 12-36M in Light and Red, where she dies at 12-23 s. Her kit ramps (shield stacks, Awakening Timewheels), so the big ratios only pay out behind a team that holds.
- Her own NP (Flask of the Well of Wisdom, rank 1) roughly doubles her damage over the site's recommended Star Crystal Greatsword (435M vs 221M in Claude's Reflect, 198M vs 87M in Blue). Use the Flask on her.
- Grace team (proposal built on her Morale + Fervor kit: Caesar's shield line, Gabriell's Morale, Apollo's Fervor, Scheherazade, Ophelia, gold wyrm, Reflect): -0.96 to -0.99, no wins; with Mimir in the back row -0.86, with Artemis for Apollo -0.60; Caesar for Hypnos in Claude's shell +0.21 (base +0.84). The enablers are weak units, and her damage didn't go up with them (119-272M). Mimir is a Ningrose-level damage dealer when protected, not a new core.

**Unit screen (method)**
1. Static triage (`analysis/kitscan.py`, dtwiki text): biggest ratios per skill type and utility keywords (dispel, CC, Overdrive energy, team buffs, anti-heal, summons). It finds unusual kits but not strength: of its ratio leaders (Loki 5,950% Overdrive, Himiko 5,570%, Hercules 4,640%, Prometheus 6,600% Ultimate, Arachne 5,855%, Vermilion Bird), only Hercules stood out in battles. Ratios ignore cast frequency, survival and targets.
2. Drop-in screen: each quality 6-7 unit (79, minus Honoka, Kasumi, Marie Rose, Tohka) replaces the class-matched slot of two host teams, 28 battles each (2 per opponent per side): Red (Saad for warriors/assassins, Galahad guardians, Aibell mages, Hera archers, Morgana priests) and Dark Gaia (Crassus, Gaia, Arachne, Ningrose, Hypnos). About 4,100 battles. `analysis/screen_report.py` and `screen_combine.py` give Δ vs the host's base and the unit's own damage / healing / survival. Full tables: `experiments/v7/v7-screen-combined.txt` (both hosts), `v7-screen-*-30m.report.txt` (per host, with damage / healing / survival), `kitscan-outliers.txt`.
3. Confirm the leaders on fresh seeds and in a third host (winner's curse).

**Unit screen (results)**
- Load-bearing in both hosts: Gaia and Hypnos (nothing comes close in their slots); in Red also Hera (her faction-wide immunity to +cost layers), Saad and Morgana. Hosts with synergies like Red's punish every swap, so a single host is not enough.
- Dark Gaia's Crassus slot is its weak spot: a second melee unit beats Crassus by +0.17 to +0.38 on fresh seeds (Drake +0.38, Azure Dragon +0.23, Hercules +0.22, Pinocchio +0.21, Saad / Sigurd / Hitomi +0.17); Kurumi for Ningrose +0.20. Without the mirror (all seeds of `v7-confirm-dark`, 48 battles; corrected 2026-12-06): Hercules +0.19, Drake +0.18, Kurumi (Ningrose slot) +0.17, Azure Dragon +0.17, Sigurd +0.16, Hitomi +0.14, Saad +0.13, Pinocchio +0.12 (±0.10-0.15). The slot is still weak; the order among the leaders is noise.
- **Drake** is the find, but in two teams, not three. Dark Gaia (Crassus slot) +0.27 over 56 battles (+0.18 over 48 without the mirror); improved Otherworld, Lupin's slot, +0.86 vs +0.63 (36 battles; Asmodeus's slot +0.76, Venus's -0.03; an impact run, no mirror); Claude's Reflect, Ningrose's slot, +0.85 vs +0.72 (70 battles; Hades +0.77) came almost entirely from the mirror: without it +0.88 vs +0.84 over 72 battles (round v9 confirm), i.e. no gain against the field, though the Drake version beats the original head-to-head (+0.84). Highest damage in that slot (673M vs Ningrose 444M). Only negative in Red's Saad slot (Saad is load-bearing). His kit is unusual on several axes at once: bombs that deal 40% of current HP (capped), stacking -30% Healing Received (up to -90%), buff dispels, team-wide guaranteed crits and a free Overdrive at high Gold. His gains come most against the heal-heavy mirror (opponent healing 1.1B vs 2.4B per fight), which fits the anti-heal but isn't isolated. Server: Drake is TW-only (user, 2026-12-08), so these are TW results.
- Hercules: big own numbers (365-537M damage, about 200M self-healing, alive at the end) but only helps in Dark Gaia (+0.27); in Claude's Reflect -0.04.
- Salome and Urd also screened positive in Red (+0.13, +0.14); Urd positive in both hosts.
- Weak as generic swaps in both hosts (drop from future searches unless testing their own synergy team): Vivian, Titania, Biqisi, Helveil, Xuan Wu, Kotori, Heidren, Dvalin, Quetzal, Ifrit, Gabriell, Pompey. Scheherazade and Ophelia also rank low as swaps but are synergy pieces for Light / Tohka.
- Caveats: about ±0.11-0.16 per unit per host; class-matched slots favour some units (e.g. warriors in a mage slot that wanted a front-liner); one tier (30M).

## Kotori build test (2026-12-06, 30M)

User's build: 4 Attack Speed armor, Invincible Meow-Meow Fist (Swift Strike, the "cat's paw"), Spirit Turtle Talisman (Longevity), Martyr, Star Crystal Greathammer. Versus her default build in the same slot, 36 battles each: Red for Galahad -0.38 vs -0.30; Dark Gaia for Gaia -0.36 vs -0.38; improved Otherworld for Asmodeus +0.45 vs +0.49 (Otherworld base about +0.63). No difference beyond noise (about ±0.1). The new build heals herself far more (54-209M vs 3-28M per fight) but deals and survives about the same. Kotori is still a below-average swap in every slot tried.

## Round v9: D'Artagnan in every team (2026-12-06, 30M, real engine)

D'Artagnan (default hideoutgacha build, Divinity 1, no own NP) replaced each middle/back-row unit of the 7 teams in `teams/` (keeping its position and Overdrive order; Hypnos and Zeus skipped as known load-bearing), raced over 3 seed rounds against the field (12-36 battles per variant). Δ = own HP margin vs the team's base on the same seeds, **without the mirror** (restated after the bug check: first reported with it); about ±0.1-0.15 is noise. "vs original" = the variant against the unchanged team, head-to-head. Her kit in the simulator is the data version (Bullet Mark = Crit Resist shred, not the live PDef shred; see mechanics-notes).

| Team (base) | Slot: Δ (battles), vs original | Her damage / alive |
|---|---|---|
| Claude's Reflect (+0.84) | Ningrose +0.05 (72, fresh-seed confirm; Drake there +0.03), vs original +0.57 (Drake +0.84); Urd -0.08; Artemis -0.10; Spimo -0.18 | 680M, dies at about 25 s |
| Improved Otherworld (+0.64) | Lupin +0.08, vs original -0.20; Asmodeus +0.02; Urd -0.22; Venus -0.34; Spimo -0.37 | 430-710M, 35-37 s |
| Dark Gaia (+0.22) | Arachne +0.03; Crassus 0.00, vs original +0.56; Artemis -0.14; Ningrose +0.10 (v7, 48) | about 210M, 22-27 s |
| Blue Tohka (-0.13) | Azure Dragon 0.00, vs original +0.33; Artemis -0.06; Ophelia -0.12; Scheherazade -0.12 | 250-310M, 24-31 s |
| Green Kurumi (-0.64) | Hitomi +0.07; Lilith -0.04; Chiron -0.07; Artemis -0.21; Kurumi -0.26 | 40-110M, 17-23 s |
| Light Zeus (-0.75) | Scheherazade +0.03; Vivian -0.06; Ophelia -0.08; Poseidon -0.10 | 20-50M, 12-18 s |
| Red (-0.17) | Poseidon -0.16; Morgana -0.43; Hera -0.45; Aibell -0.55 | 20-60M, 13-21 s |

- No slot shows a clear gain against the field: the best are +0.05 to +0.08 (Claude's Ningrose slot, Otherworld's Lupin slot, Green's Hitomi slot), all within noise. First reported as "+0.13 in Claude's Reflect, same as Drake"; that came from the mirror. Where she replaces a damage dealer the team often beats its original head-to-head (Claude's +0.57, Dark Gaia Crassus +0.56), but does no better against the other teams.
- The race dropped variants using averages that still included the mirror, so a few drops (e.g. Light's Poseidon slot, which was +0.36 against its original) were decided on biased numbers; none of them was close to a gain without it.
- She never replaces a support, healer or the team's own carry (Kurumi, Poseidon, Artemis), and Tohka's Awakening use (Royal Gunpowder's Crit Damage) didn't show up as a gain in Blue Tohka.
- Profile: a back-row damage dealer like Drake and Mimir. She does the most damage in her slot when the front holds (680M+ in Claude's Reflect and Otherworld), but dies early (12-37 s) and adds little behind a weak front. Her talent L7 gives her at least 75 Damage Reduction points, which doesn't keep her alive.
- Server: TW-only (user, 2026-12-08). Claude's Reflect is a TW-level team anyway (Gaia, Hypnos). A dedicated D'Artagnan team (the TW meta team) hasn't been built: needs its composition from the user.
- Files: `experiments/v9/` (variant generator, run scripts), results `results/v9-dart-*-30m.jsonl`, `results/v9-confirm-claude-30m.jsonl` (not in git; copy on the PC). `python3 -I analysis/screen_report.py <file>` reproduces the table (it leaves the mirror out).

## Generic relics (2026-12-06, 30M, rank 1 / 4 stars, field `teams/`)

Run on the 30M tier as it was before commit e4f1d68 (no Master auras inlaid, quality-9 spell fix not yet in). Relic-vs-relic comparisons should carry over; re-check if a relic ever looks decisive.

Rank 1 texts (dtwiki): Greatsword +8.8% ATK / PDef / MDef; Spear 65% chance per cast to dispel a debuff from self; Bow +400 Crit (pool B, past the 1,500 cap); Greathammer heals the lowest-HP ally or wyrm for 11% of the bearer's Max HP each time an enemy Overdrives; Musket +20% Crit Damage plus a stat-debuff proc; Codex +28 Bonus Damage on own area skills; Greatshield +40% Damage Reduction at battle start, decaying as the bearer's active skills deal damage; Warhammer / Axe / Quiver / Shortsword / Elf King +400 Block / Crit Resist / Dodge / Accuracy / Break.

Prediction before testing: Greathammer best (about 20+ enemy Overdrives per fight, each healing 11% of the bearer's HP; best on high-HP bearers), Greatshield next for tanks, Bow for crit carries, the +400 defensive stats weakest.

- Blanket test (every non-NP unit in a team on one relic, 7 teams, 84 battles per relic): every relic within 0.12 of the site's mixed defaults, ±0.07. Order: Greathammer +0.00, Shortsword -0.03, Spear -0.04, ... Quiver -0.12. No single relic beats the site's role-matched mix (Greatshield on tanks, Greathammer on priests, Greatsword / Musket on damage dealers); with the defaults the team dealt the most damage and fights lasted longest.
- Tank only (Greatshield replaced, 84 battles each): Greathammer, Warhammer, Greatsword +0.02, Axe +0.01 (±0.07-0.09). Damage dealer only: Bow +0.03, Greatsword +0.03, Greathammer -0.01, Musket -0.02, Codex -0.06.
- Conclusion: at rank 1 a generic relic moves a team's result by less than about 0.05 on average, below what 84 battles can separate. The order matches the prediction loosely (Greathammer top, Quiver bottom). Greathammer is the most team-dependent: Light Zeus gained in all three tests (+0.18 / +0.19 / +0.44), Red lost in all three (-0.18 / -0.25 / -0.32); not explained. Same seed + same setup reproduces a battle exactly, so cells where nothing changed show +0.00.
- Reports: `experiments/v10/relics-report.txt`, `experiments/v10/roles-report.txt`.

## Blue Tohka v2, user's build (2026-12-06, 30M, global field)

Build (`experiments/v11/blue-v2.json`): Tohka Star Crystal Greatsword; Xuan Wu HP armor + Invincible Meow-Meow Fist + Spirit Turtle Talisman + Dwarven Warhammer; Artemis Star Crystal Greathammer; Azure Dragon HP + Arcane; Ophelia Arcane instead of Energy; Holy Grail (priests in the back row), Vajra (for Necromancer's Codex), Sage's Stone. Global field (`teams-global/`): Green Kurumi, Red, Dark with Pompey + Venus for Gaia + Hypnos, improved Otherworld with Salome for Gaia. Tier setup as of e4f1d68 (Master auras inlaid).

- v2 +0.21 vs the previous build +0.08 (64 battles each): better mainly vs Dark (+0.86 vs +0.58).
- Matchups: beats Dark (global) and Green almost always (+0.86 to +0.97), Red is a coin flip (about 0), loses every fight to Otherworld (global) (-1.00, wiped in about 45 s). Otherworld outheals it: Spimo 2.0B + Venus 1.5B healing per fight vs about 0.4B total damage from Blue (Tohka 192M, dead at about 31 s, before her Spiritual Power ramp pays off).
- Tuning (race on 4 seeds, then fresh seeds 4-7; base +0.26 fresh / +0.21 over 64): Artemis Ranger +0.38 fresh (+0.33 over 64), Scheherazade Overdrive first +0.34 (+0.30), Arcane Frenzy for Efficiency Mastery +0.34 (+0.29), Azure Dragon Champion +0.30, Azure Dragon Overdrive off +0.29; Tohka Champion fell from +0.30 to +0.24 (winner's curse), stacking four changes +0.19, Drain for Reflect +0.09. All gains are within about one standard error (±0.11-0.16) and come from the Red matchup; none is confirmed. Removing Holy Grail (+0.11) or Vajra (+0.03) didn't help in the race either (16-24 battles).
- Xuan Wu's Meow-Meow Fist: his basic attacks and Mystic Beacon (the shield/Haste parasol) scale with Attack Speed; his Overdrive and Mortal Veil don't. His shields scale with his Max HP, so the -20% ATK only costs damage and the Turtle Talisman's +40% HP grows the shields. Race: Last Whisper + Eagle +0.00 (16), Meow-Meow + Eagle +0.08 (16), Last Whisper + Turtle -0.05 (8) vs the base: no measurable difference.

- Follow-up (24 battles each, opponents: Otherworld (global) with Hel or Faust for Venus, Red): with Hel the Otherworld team still wipes Blue every time (0/8 for every build); with Faust Blue wins 1-3 of 8. Spimo's healing, not Venus alone, carries Otherworld. Xuan Wu's weapon: Flamelord's Sword -0.47, Requiem (Grievous Wound, -24% healing received on basic hits) -0.49, Meow-Meow -0.55 (±0.15): no difference; Requiem stretched the Otherworld fights (54 s vs 49 s) without winning any. Azure Dragon Champion vs Vanguard (default): Champion ahead in all three independent samples (race +0.29 vs +0.17, fresh +0.30 vs +0.26, here -0.34 vs -0.55), about +0.1 over 88 battles, about 1.5 standard errors: suggestive, not settled.
- Champion vs Vanguard on Azure Dragon, why it can't be damage: Azure deals 14-23M per fight either way (under 2% of the team's). Champion (`40204`) fires on every damage event (event 8, skills included) and adds two 26%-ATK hits (physical and magic, "adaptive"). Its non-damage side effects: each extra hit rolls crit / dodge / block, which shifts every later random roll in the battle (the change acts like a re-seed), and each hit on a Reflect team reflects damage back to her. Her survival moved both ways (vs Red 33 s vs 27 s, vs Otherworld 24 s vs 32 s). Three positive samples in a row happen by chance 1 time in 8: treat it as noise; Vanguard stays.
- Champion vs Vanguard on Azure Dragon in drills (30M, after the howlkin fix): vs the practice dummy (40 seeds, 30 s) Azure deals +2.3M ±1.6M (13M base), team damage +4.5% ±9.2%; defense drill vs Red (30 seeds, 60 s) every unit survives about the same (Azure -1.0 s ±3.6 s). Champion's extra hits carry only damage (adaptive physical / magic, 26% ATK, can crit / be dodged / blocked) plus whatever reacts to a hit on either side (on-hit and on-being-hit passives that don't exclude them, Reflect, Leech). They can't trigger Punishment, which only named skills can. Keep Vanguard; Champion stays on the list for the next battle round (user).
- Sanctuary blocks, Blue v2 vs Red (`sim/immune_count.mjs`, 6 battles, 30M with the howlkin and oath fixes): Blue's units block about 45 debuffs per battle with Sanctuary-type immunity (tags 4, 8, 15, 25, 29, 30, 202-218). Most are Poseidon's 10 s set: -15% Healing Received (generic buff 5) 17.5, buff 4 12.8, -200 Crit Resist (buff 6) 4.8; then generic stat debuffs (ATK / Bonus Damage / Crit down) about 10 in all. Correction (buff probe, `sim/buff_probe.mjs`, 4 battles): the elemental debuffs that show on units are generic buffs, and two of the three families are on Sanctuary's list: Shock (buffs 92 / 94 / 97, tag 30, -150 / -450 Attack Speed; Saad's Hellreaver applies it) and buffs 82 / 84 (tag 29, likely Chill). Neither ever landed on a unit holding Sanctuary; they land about 1-2 times per battle in the gaps. What gets through Sanctuary are Red's healing cuts: buff 226 (-50% Healing Received, tag 226; from Saad and Aibell, about 5 per battle, half of them on units holding Sanctuary) and buff 230 (-100% Healing Received, tag 230), which aren't on its list. Buff 4 (tag 4, a 10 s effect from Red's wyrm) is blocked 15 times and lands about 5 times per battle. Ignite's markers (buffs 71-74, tag 28) are hidden and not on the list. This matches the user's in-game observation (2026-12-06): elemental debuffs rarely stick to Sanctuary holders, with some getting through in the gaps.
- Ophelia Overdrive first vs Red (hypothesis: her Overdrive earlier protects against Red's cost-up layers; her NP gives her immunity to Next Overdrive Cost Up and clears it from allies in grace who get Sanctuary): -0.07 vs base -0.03 over 24 battles each. No effect.
- Ophelia's Sanctuary (buff `26032301`, BuffFactor type 15) is applied by the engine: immunity to buff tags 4, 8, 15, 25, 29, 30 and the stat debuffs 202-218. Against Red it blocks Poseidon's -15% Healing Received (generic buff 5, tag 25) but not the +1 Overdrive cost layers (buff 121, tag 102) or the hidden custom debuffs of Galahad, Morgana, Aibell and Hera (tag 1). Red's matchup against Blue is about even in every sample.

## Round v13: Blue v2 on the corrected setup (2026-12-06, 30M with the howlkin, oath and Master-aura fixes; global field)

Blue v2 = Flamelord's Sword on Xuan Wu, Artemis on Ranger. 48 battles per version (6 per side per opponent; ±0.11-0.12, a difference needs about ±0.16):
- Base +0.04 (27/48 wins): Dark (global) +0.43, Green +0.56, Red +0.17, Otherworld (global) -0.99 (0/12; every version lost all 12).
- Scheherazade Overdrive first +0.17, Artemis Sharpshooter +0.15, Arcane Frenzy +0.14, Azure Overdrive off +0.10, Tohka Champion +0.10, Azure Champion +0.08, Xuan Wu Meow-Meow -0.03. All within noise of the base.
- Drill (practice dummy, 40 seeds, 30 s) on the same changes: Artemis Sharpshooter -10.1% team damage ±6.5 (Tohka's first Overdrive 1 s later, Tohka -113M, Artemis +21M); Scheherazade Overdrive first -16.4% damage ±6.3 (she casts 3 Overdrives and heals +154M, but Tohka's first Overdrive moves from 2.8 s to 8.5 s and she loses one); Arcane Frenzy 0.0% (damage moves from Tohka to Artemis, -34M / +34M); Azure Champion +1.3% ±7.8 (Azure +3M). So Scheherazade first trades damage for healing, which helped in battles; Ranger stays (damage), and Champion is noise in both tests.
- Tohka's first-Overdrive steps (2.84 / 3.84 / 4.84 s) are energy-gated: without Sage's Stone (team Overdrive Point recovery +10% at level 17, initial +0.5) her first Overdrive moves past 4.8 s; removing any other artifact, or Xuan Wu, changes nothing. Changes that move it by a whole second (Tohka's relic, Artemis's subclass, a Greatsword on Azure) probably change which unit the enemy's Overdrive-cost-up layers land on (picked by stats), shifting the energy Tohka needs. Not yet confirmed.

## Sanctuary fix and Red rematch (2026-12-06, 30M, live overrides now applied by default)

- The elemental debuffs are the generic 10 s buffs 4 / 5 / 6 (Ignite / Chill / Shock), not Poseidon-only effects as written above in round v12's notes: Sanctuary blocks them in the data, matching the user's in-game observation. Healing Down / Heal Block get through Sanctuary; the user has seen this in game (2026-12-07), so the data is right and the wiki's wording is loose. A candidate fix adding them was tested and reverted.
- Blue v2 vs Red only, 24 battles each: data Sanctuary base +0.18 (18/24), Artemis Overdrive first +0.14; with the candidate fix base +0.22 (16/24), Artemis first +0.18. The fix is worth about +0.04 here (within noise): Red's healing cuts were a small part of the matchup. Fights now last about 30 s (Tohka's live Spiritual Power numbers apply from this run on).

## Live vs site numbers for Tohka and Kurumi (2026-12-07, 30M)

`overrides/live-overrides.json` (dtwiki live values) vs the site's data (`DT_OVERRIDES=''`):
- Drill (practice dummy, 30 seeds, 30 s): Tohka 590M -> 795M (+35%), Blue team 1,014M -> 1,244M (+23%); Kurumi 192M -> 347M (+81%), Green team 310M -> 478M (+54%).
- Battles vs the global field: Green Kurumi -0.13 -> +0.07 (36 battles; Red -0.32 -> 0.00, Otherworld -0.73 -> -0.39, Dark +0.67 -> +0.60). Blue v2 +0.07 -> 0.00 (32 battles): Blue gains, but the Green Kurumi it faces gains more (Blue vs Green +0.59 -> +0.32); vs Red +0.22 / +0.23, vs Otherworld -1.00 either way.
- User (2026-12-07): the differences are probably limited to units still being released in TW alongside the data snapshot (the Date A Live collab: Tohka, Kurumi); TW-only units not being released simultaneously are stable. Live overrides stay on by default.

## Kurumi Divinity 6 (2026-12-07, 30M, drill, live overrides on)

Her D6 (`BattleSkill` 95611, PSkill 95611001 on CreateRole) is one effect: marker buff 95611201 on herself, which multiplies Time Shadow Clone damage by 1.3 (`1+R.Buff_N_95611201*0.3` in action 561142401, damage and cap). In the data the marker lasts 4 s. Green Kurumi vs the practice dummy, 40 seeds, 60 s, Kurumi's D2 / D4 picks at their first option (`experiments/drills/kurumi-d6*.json`, `results/drill-kurumi-d6*.jsonl`):
- D6 as in the data: identical to D5, hit for hit. Her clones need Wild and none spawn in the first 4 s, so the marker is gone before it can apply.
- D6 with the marker permanent (test override `experiments/drills/kurumi-d6-permanent.json`): Kurumi +81.8M ±9.7 over 60 s (+8.7%), team +7.1%; +8.9% / +7.2% / +8.1% / +8.7% for her by 15 / 30 / 45 / 60 s. That puts clones at about 29% of her damage (0.3 x clone damage = 82M of 940M); against the dummy every clone hit is at its 75%-ATK cap.
- For scale, D1 (the 30M tier default; she has no Noble Phantasm) to D5: Kurumi +87M (+10%), team +7.4%.
- So in the simulator D6 is worth nothing for her; if the live marker is permanent (as every comparable Divinity marker in the data is), it is worth about +9% of her damage. Untested in game.

## Round v16: Green Kurumi on global (2026-12-07, 30M, live numbers, global field Dark / Otherworld / Red)

Rules from the user this round: no common (quality 2) artifacts; Sea God's Trident is for red units (it scales with debuffs on the target); Noble Phantasms not out on global are off (`sim/np-availability.json`: Athena's Aegis Shield so far; hideoutgacha's 12 Nov 2026 global news lists it in that Vault's store, kept off per the user).
- Tanks for Prometheus (36 battles each, Kurumi on Bow, Trident out): Athena with her NP +0.38, Caesar +0.21, Salome +0.11, Heidren +0.07, Pompey -0.07, Xuan Wu -0.09, Prometheus -0.09; Athena without her NP -0.13. Her NP was the whole gain. Caesar's NP is on global (Sea Goddess Vault, Nov 2026). Salome's and Pompey's NP availability is unconfirmed (both used theirs).
- Arachne for Hitomi helped with every tank: Athena with NP +0.68 vs +0.49, Athena without +0.13 vs +0.09, Caesar +0.28 vs +0.03. In drills Hitomi dealt no damage and cast no Overdrive in 30 s (her subclass made no difference). Arachne for Chiron was worse each time (-0.16 to -0.29): keep Chiron on Executor.
- Best global Green so far: Caesar, Lilith, Arachne, Kurumi (Bow), Artemis (Ranger), Chiron: +0.28 (30/36): Dark +0.69, Red +0.37 (12/12), Otherworld -0.20 (6/12). `experiments/v16/green-global-best.json`.
- Artifact drills (Green, practice dummy 20 seeds and defense vs Red 12 seeds): Sage's Stone +10% damage (team Overdrive energy); dropping Elysian Cup -16% damage (its +40% ATK goes to the lowest-HP% allies, often Kurumi after her bullet costs), Cupid's Arrow -18% (HP floor; Kurumi spends HP); several SSR+ / SSR artifacts change nothing at 30M levels (SSR+ at 2, SSR at 5): Holy Grail, Heimdall's Horn, Zeus's Thunder, Sword of Damocles, Solomon's Ring, Sun God's Cloak gave identical battles when added (Holy Grail only acts on back-row units with Overdrive cost 4+). New set (above) vs the old one in battles: +0.14 with Athena, -0.07 with Caesar: noise.
- Blue artifacts (Wings and Trident out; drills 16 seeds offense / 10 defense vs Red): Sage's Stone is load-bearing (dropping it: -28% damage, -5 s survival), Elysian Cup (dropping it: -12 s survival); no addition clearly helps (offense noise ±13% from Tohka). Kept: Heimdall's Horn, Sage's Stone, Sword of Damocles, Holy Grail (Scheherazade's cost-6 Overdrive), Elysian Cup, Flame of Olympus, Vajra, Eye of Horus.
- Artifact affinities (dtwiki): Sea God's Trident: debuff stacking (red elemental teams); Sun God's Cloak: Scorching Sun (Vermilion Bird); Holy Grail: back-row Overdrive cost 4+; Flame of Olympus, Spear of Longinus, Golden Apple, Eye of Horus (base Crit), Trader's Scepter: middle row; Golden Fleece, Heimdall's Horn: front row / shields; Vajra, Aladdin's Lamp, Cupid's Arrow: back row; Dreamcatcher: Wild / wyrm; Elysian Cup, Orpheus Lyre: lowest-HP allies; Sage's Stone: team Overdrive energy. They can still be used out of faction.

## Healers: Venus vs Hypnos, Erato, Honoka, Quetzal (2026-12-07, 30M, real engine)

Each healer in Venus's slot of improved Otherworld and Hypnos's slot of Dark Gaia (same position and Overdrive order, own NP by default), 24 battles each vs the `teams/` field (mirror left out). "Heal" = the battle meter's healing by that unit (shields don't appear to count: Hypnos and Erato are mostly shield kits). Margin noise about ±0.15.

| Unit | Otherworld: heal / fight, per s alive, team heal, Δ margin | Dark Gaia: same |
|---|---|---|
| Venus (global) | 142M, 4.3M/s, 430M, base (+0.59) | 57M, 2.6M/s, 76M, -0.35 |
| Honoka | 196M, 5.7M/s, 384M, -0.29 | 106M, 2.8M/s, 124M, -0.21 |
| Quetzal (global 2027-02-25) | 154M, 4.4M/s, 387M, -0.17 | 52M, 2.2M/s, 68M, -0.42 |
| Hypnos | 37M, 1.0M/s, 269M, -0.26 | 83M, 2.7M/s, 100M, base (+0.25) |
| Erato | 35M, 1.0M/s, 263M, -0.23 | 26M, 0.8M/s, 43M, -0.38 |

- Honoka heals the most in both teams; Venus and Quetzal are close behind in Otherworld. Hypnos and Erato heal little directly (their value is shields, stat sharing and Hypnos's faction effects).
- Raw healing doesn't decide the fight: each team does best with its own healer (Venus in Otherworld, Hypnos in Dark Gaia), and every swap is worse (-0.17 to -0.42). Venus's team heals more in total (430M) than Honoka's (384M) although Honoka herself heals more, so Venus also raises the others' healing or keeps them alive longer.
- Third host, Red (elemental, Morgana's slot; base -0.48), 24 battles each: Venus 102M healing / fight, team +0.31 (dies at about 30 s, the longest); Hypnos 59M, +0.22; Quetzal 51M, -0.02; Honoka 47M, -0.03 (dead at about 16 s in every battle, so her bigger kit never pays out); Morgana 36M; Erato 23M, +0.03. Here Venus both heals the most and gives the best result (about 2 standard errors), and Hypnos is second. Red's front doesn't protect the back row, so survival decides healing: Morgana was load-bearing in the v7 screen (old tier), so the corrected tier and Master auras may have changed that.
- Files: `experiments/v17-healers/`, `results/v17-healers-*-30m.jsonl`.

## Round v17: artifact loadouts for every global team (2026-12-07, 30M, live numbers)

Method: drills first (`sim/artifact_drills.mjs`: each artifact dropped, each one that fits added; `sim/artifact_swaps.mjs`: one piece swapped for another; offense 16-20 seeds on the practice dummy, defense 10-12 seeds; team summary `analysis/drill_team.py`), then 96 battles per candidate (12 seeds, attack and defense vs the other four teams: `experiments/v17/field/`). The 30M grid is one 8x8 page without rotation; the default packing put a common in Red (Sisyphus Monolith) and Dark (Wings of Icarus), now removed.
- Red (Poseidon): Flame of Olympus does nothing here (identical runs with and without it; it needs a middle-row holder that buffs allies, see mechanics-notes). Replacements in battles vs base -0.075: Sage's Stone -0.016, Midas's Hand -0.071, Dagda's Cauldron -0.216, Aladdin's Lamp -0.215, Lamp + Sage's Stone for Anubis Scales -0.125. Kept Sage's Stone (best, within noise; free swap). Drops: Elysian Cup and Trader's Scepter carry damage (-18% / -11% when dropped), Spear of Longinus -2.7%.
- Dark (global): no drill change stood out; Orpheus Lyre in the free 2x2 +0.04 (noise), kept since it costs nothing. Solomon's Ring is defensive (no damage change, -13 unit-seconds alive when dropped). Dark stays weakest (-0.62).
- Otherworld (global): Anubis Scales (-59% damage when dropped), Holy Grail (-32%) and Sealed Magic Bottle (-23%) carry it; no swap of Trident, Spear, Golden Fleece, Anka Rune or Zeus's Thunder was better in both drills. Unchanged.
- Green (global best): + Orpheus Lyre in its free cells: +0.05 (0.287 -> 0.337, noise; defense drill +34 unit-seconds); Anka Rune +0.04. Kept Orpheus. Sealed Magic Bottle in the same space ties it: +0.05 in battles (0.337), every unit lived 1-8 s longer in the defense drill (team +22 ±15 unit-seconds). Its -19% dummy damage was a false positive: it only debuffs the enemy's strongest unit (less damage from it, Attack Speed and ATK Down), which can't lower Green's own damage. Within each team's drill set, about one variant in 20 lands past 2 SE by chance.
- Blue: 16 free cells. + Midas's Hand + Necromancer's Codex: dummy damage +22%, battles -0.138 -> -0.036 (+0.10, attack wins 42% -> 46%, holds 48% -> 52%); adding Sun God's Cloak too was worse (-0.096). `experiments/v17/blue-v17.json`.
- Lesson: practice-dummy damage overrates random or start-of-battle buffs. Aladdin's Lamp (two random buffs on a back-row unit at level 17) gave Red +33% dummy damage but -0.14 in battles (-0.4 vs Otherworld). Exact zeros in drills (an artifact that never acts) are the reliable drill result; gains under about 20% need battles.
- Loadouts now in `teams-global/red-poseidon.json`, `dark-global.json`, `ow-global.json` (written out), `experiments/v17/green-global-best.json`, `experiments/v17/blue-v17.json`.

## Overnight plan, first chunk (user's PC, 2026-12-07; TW field `teams/`, live numbers)

- Plan 1, league 30M, 6 seeds (252 battles, complete; `results/plan1-league-30m-cal.jsonl`): Claude's Reflect +0.87 (94% attack / 97% hold), Otherworld (improved) +0.63, Dark Gaia +0.22, Blue Tohka -0.32, Red Poseidon -0.39, Green Kurumi -0.42, Light Zeus -0.59. Same order as the 2-seed run, every team within 0.15 of it.
- Plan 2, league 55M, 4 seeds (168 battles, complete): Claude's Reflect +0.81, Otherworld +0.70, Dark Gaia +0.21, Green Kurumi -0.28, Red -0.40, Blue Tohka -0.42, Light Zeus -0.62. From 30M to 55M Green gains (+0.14) and Blue loses (-0.10); the rest hold.
- Plan 3, defensive substats (+6 lines per hero), 287 of 1,008 battles (Blue, Claude's Reflect, Dark Gaia done, Green partly), 11-14 battles per variant (SE about 0.15): HP +6 helped 3 of 4 teams (Blue +0.17, Dark +0.04, Green +0.19, Claude's Reflect +0.01); Crit Resist helped Blue (+0.29); Block hurt or did nothing everywhere; PDef was mixed (Blue +0.21, Dark -0.11, Claude's Reflect -0.31, which is at 100% and can only lose). Not conclusive yet; nothing so far backs the EHP estimate's small PDef lead over HP. The rest resumes when the plan is run again.

## Overnight plan, rest (user's PC, 2026-12-07): defensive substats complete, round v18 screen (planned in branch `v18-untested-units`)

Caveat: the PC's `teams-global/` predated round v17 (default artifacts with commons; Green = the old `green-kurumi.json` with Prometheus and Hitomi; no Blue in the global field), so the v18 global hosts are those versions. 12 battles per global variant (SE 0.1-0.2), 24 per TW variant; with 15-30 candidates per slot the top one is expected near +2 SE by chance, so every hit below needs a confirmation run.
- Defensive substats, 1,148 battles (24 per team and line, TW field): mean over 7 teams HP +0.059 ±0.037, PDef +0.062 ±0.032, Block +0.032 ±0.033, MDef -0.005 ±0.021, Crit Resist -0.014 ±0.038. HP and PDef tie, as the EHP estimate said (2.2 vs 1.9 per line); Crit Resist shows nothing (estimate: 1.3-1.5). Six extra lines on every hero move a team only about 0.06.
- **Loki (global since 2026-04-30) in Otherworld's Lupin slot: +0.96, 12/12 wins, +0.59 over base** (72M damage, 38M healing, 24 s alive). Biggest single result so far; v7 had him at -0.38 (wrong slots, before the howlkin fix). Needs confirmation and a kit audit before it's trusted.
- Drake in TW Otherworld's Lupin slot: +0.94, 24/24 (+0.35); D'Artagnan +0.08. Drake in Dark Gaia +0.07, in Blue -0.14.
- Green (old) Chiron slot: Spimo +0.36, Hel +0.36, Venus +0.24, Ophelia +0.22, Atanith +0.21, Vivian +0.10, Scheherazade 0, Morgana -0.14, Titania -0.19. Hitomi slot: White Tiger +0.36, Thor +0.25, Tyrfing +0.19, Catherine (Yekaterina) +0.18, Arachne (control) +0.09. Prometheus slot: Dvalin +0.16, Anubis -0.16.
- Dark (global, base -0.69) Crassus slot: Ares +0.32, Apollo +0.31, Rin +0.25, Catherine +0.21, Himiko +0.20; Venus slot: Ophelia +0.17, Morgana +0.13, Spimo +0.12, Atanith -0.06, Titania -0.10; Pompey slot: Salome +0.13, the rest within +-0.06. Still no Dark variant above -0.37.
- Otherworld (global): apart from Loki, nothing beats Lupin or Salome (Anubis +0.03, Kotori +0.04, Prometheus +0.03).
- Red: Galahad stays (Salome +0.05; Dvalin -0.12; every other tank -0.2 to -0.47).
- Blue: Azure Dragon is not a soft slot: all 17 swaps were worse (Ares -0.18 best). Titania for Ophelia -0.38.
- TW Erato: +0.00 for Ophelia (Blue), +0.03 for Morgana (Red), +0.08 for Scheherazade (Light). Hercules, Pinocchio, Cleopatra: nothing.

## Team budgets and the global field sync (2026-12-07)

- Global field synced (round v19 prep): `teams-global/` = Red, Dark, Otherworld (v17 artifacts), Green (Caesar, Lilith, Arachne, Kurumi on Bow, Artemis Ranger, Chiron; + Orpheus Lyre) and Blue Tohka (+ Midas's Hand, Necromancer's Codex). The TW field (`teams/`) is marked `server: "tw"`.
- Loki's NP (Horned Helm of Trickery) is TW-only (user): now in `sim/np-availability.json`. Round v18's global Loki trials (Otherworld +0.96) used it, so they are TW numbers; round v19 block A reruns him without it.
- Budgets (`node sim/budget.mjs`, SSR+ copies: EX 4, SSR+ 1, SSR 0.25, own NP +1; a first guess, user: EX costs several times an SSR+): global Dark 16, Otherworld 16, Red 13, Blue 12, Green 10.25 (cheapest, and the best global team so far, +0.28). TW: Claude's Reflect 20 (4 EX), Otherworld improved 18, Dark Gaia 17, Light Zeus 16, Red 13, Green Kurumi 12.25, Blue 12. Artemis is in three of five global teams (Dark, Green, Blue) and four of seven TW teams; Venus and Arachne in two global teams each.

## Drill fixes and Loki drills (2026-12-07)

- **Practice dummy bug (fixed):** with the dummy's Blazing Dragon, an effect scaled with the dummy's inflated HP (base value about 5.8e11) got past the damage cancellation and killed a unit outright every few seconds: Arachne fell in every Green offense drill at 10 s, Pompey in every Dark one, Galahad in every Red one, Urd in 17 of 20 Otherworld ones. `sim/dummy.json` now uses Heavenglow Dragon; no unit of the five global teams falls in 30 s. Team damage on the dummy changed: Otherworld 0.67B -> 1.32B (Urd lives), Red 0.45B -> 0.54B, Blue 1.40B -> 0.84B (the dummy's wyrm faction matters too). Offense drills before the fix (rounds v13-v17, incl. the v17 artifact drills) undercount teams whose units fell and over-reward anything that kept them alive (Otherworld "dropping Anubis Scales -59%"). The v17 loadouts were chosen in battles and stand. Drill summaries now print own deaths (offense) and enemy deaths (defense; Otherworld still kills about 1.5 Red units per 60 s through the cancellation, so its defense numbers vs Red are inflated).
- **Loki drills (fixed dummy, 20 seeds offense, 8 per attacker defense):** in global Otherworld's Lupin slot Loki deals 559M per 30 s without his NP and 879M with his TW-only NP, vs Lupin's 232M; team damage +37% ±8 without the NP, +78% ±10 with it. Defense vs Green: -24 unit-seconds (noise). In Green he deals only 34-63M (Arachne / Chiron slot): his damage comes with Otherworld, not on his own. So global Loki-Otherworld is a real damage upgrade, and about half of v18's result was the NP; battles (round v19 block A) decide the rest.

## Round v19 results (2026-12-07, 30M, synced global field; battles 48 per variant, drills 20 offense / 2x8 defense seeds)

- **Global league (5 teams, 6 seeds):** Otherworld +0.50 (83% attack wins, 67% holds), Green +0.31 (83 / 79), Red +0.03 (67 / 33), Blue -0.11 (50 / 29), Dark -0.73 (8 / 0).
- **Loki, global (no NP), Otherworld Lupin slot:** +0.60 vs base +0.50 (+0.10): much better vs Red (+0.65 vs -0.18), worse vs Green (-0.18 vs +0.23). In Green: -0.09 (Arachne slot), -0.23 (Chiron slot). **TW (with his NP), TW Otherworld:** +0.93, 98% wins, vs base +0.65; beats Claude's Reflect (+0.70 vs -0.41). Drake there: +0.83 (96%). So v18's +0.96 was mostly the TW-only NP; globally Loki is a modest upgrade for Otherworld only.
- **Green (current, Caesar / Arachne):** **Venus for Chiron +0.64 (+0.33, 96% wins, better vs every opponent, Otherworld -0.23 -> +0.57)**; Spimo for Chiron +0.51; Ophelia +0.32, Atanith +0.28, Hel +0.22. Catherine (Yekaterina, global 2027-01-14) for Arachne +0.46 (+0.15), Tyrfing +0.36, Thor +0.28, White Tiger +0.15. Venus and Spimo are both in global Otherworld, so in a three-team set Green's Venus competes with Otherworld's.
- **Artemis is load-bearing in Green and Blue, not in Dark:** without her (Himiko, Orion, Ningrose, Huginn & Muninn) Green drops to -0.05 / -0.28 (-0.36 to -0.59) and Blue to -0.60 / -0.79 (-0.49 to -0.68); Dark only -0.02 to -0.09 (it's at -0.73 anyway). Dark should give her up first.
- **Dark:** Ares for Crassus +0.24 (-0.49), Ophelia for Venus +0.20, Rin +0.13, the combos +0.12-0.14, Loki +0.04. Nothing lifts Dark near zero.
- **Drills that battles overturned:** Kurumi Bounty Hunter (drill: team damage +90%) was -0.26 in battles (Otherworld -0.68): its Frenzy (+160% Attack Speed for 10 s every 30 s) fits the 30 s dummy window, but its HP drain and self-Silence only cost in real fights. Morgana High Priest (drill: +18% damage, +10 unit-seconds) was -0.31 in battles. Blue's Arcane Roar + Arcane Blessing (drill: defense vs Red +73 unit-seconds) +0.04 (holds 29% -> 54%, noise). Together with Aladdin's Lamp (v17) that is 4 of 4 drill "gains" that didn't hold: drills are reliable for ranking substat lines, finding effects that do nothing, and confirming that a current choice is best, not for promoting a change. Promotions go to battles.
- **Drill results that stand:** every current subclass of the five teams is the best tier-3 option or tied (alternatives cost 4-29% damage or survival), and every current UR roar / ultimate is best or tied except Blue's (above). Offensive substat lines (6 lines on one unit, its own damage): ATK +12-16% (SE about 1) for every damage dealer except Aibell and Poseidon, where Crit Damage is first (+16% / +13%); Crit Damage +6-16%; Crit, Attack Speed and Haste are too noisy to rank at 20 seeds (they change the RNG path).
- **Fresh-seed check (seeds 6-11, 48 more battles each):** Venus for Chiron +0.55 vs base +0.32 (+0.22; 96 battles together +0.28), Spimo +0.47 (+0.15), Catherine for Arachne +0.37 (+0.05; together +0.10). Catherine's first +0.15 was mostly the winner's curse. Her own damage is tiny (6M per fight, falls at about 15 s), but opponents healed 121M per fight instead of 259M and fights were 4.5 s shorter: her Frost Vortex (enemy Attack Speed -45%, movement -90%, Freeze at talent 4) and Polar Sigil (Attack Speed Down on the fastest enemy) slow enemy healers. A small real effect at most; not a reason to play her over Arachne.
- **Realism rule (user, 2026-12-07):** a swap to a rare unit is reported next to the accessible version. Venus is owned by about a tenth of 30M players, so Green stays on Chiron by default and Venus is the premium variant. Ownership shares go in `sim/unit-costs.json` (`ownership`); `sim/budget.mjs` prints each team's reach (share of players who own all its units).
- Overnight runner: `overnight.cmd` ran each command with `call`, which ignored the `> results\*.txt` redirects (reports went to the console; the .jsonl results are complete). Now `cmd /c`. TW Otherworld (block B) failed on a duplicate team id and was rerun here.

## Round v20 planned (2026-12-07)

- Realism (user): Artemis, Gaia and Hypnos count as owned by nearly everyone at 30M; Venus is rare (about 10%), and Otherworld's Venus is a whale trend, so round v20 looks for the accessible Otherworld (eight priests and Loki combos for Venus) before the field changes.
- New candidate global teams for the three-team search (`experiments/v20/new/`, from hideoutgacha's PvP team compositions and one community team, powercrept units left out): Illusion Vermilion (Caesar, Lilith, Arachne, Morgana, Artemis, Vermilion Bird), Illusion Ningrose, Illusion Crassus, Otherworld Faust (no Venus), Otherworld Hades, Elemental Echo (Vermilion Bird, Morgana, Zagreus, Thor, Poseidon, Salome), Sanctum Mimir, Arcane Mimir, Wild Loki. hideoutgacha's lists are global-era; no TW meta source was found online, so the TW refresh starts from Loki- and Drake-Otherworld (now in `teams/`) until the user adds TW teams.
- Catherine (Yekaterina, global 2027-01-14) gets tried in every non-tank slot of all five global teams, any class (user: assassins / archers / mages blur).
- Three-team search: `analysis/three_team.py` ranks sets of three teams with no shared unit by summed margin against one field, with cost and reach. On round v19's data the best set is Red + Green (Catherine for Arachne) + Otherworld (Loki), +1.08 summed; the best all-accessible set waits on round v20's Otherworld without Venus.

## Round v21 results: Kurumi's piercing (2026-12-07, 30M, global Green vs the global field, 32 battles per variant, `results/v21-pierce.txt`)

Base: margin +0.32, 1.88 enemies per Zayin (49% of Zayins hit 2+, 24% hit 3+), Kurumi 135M per fight.
- **Clumping doesn't help in the engine.** No puller, taunter or pusher raised hits per Zayin; almost all lowered it: Azure Dragon -0.39, Thor -0.32, Hel -0.30, Athena -0.20 (with Saad -0.22, with Vermilion Bird -0.23), Ares -0.17, Salome -0.17, Rin -0.16, Poseidon -0.13, Saad -0.12, Tamamo -0.12, Pompey -0.11, Vermilion Bird -0.10, Crassus -0.07; Galahad +0.08 and Pan Junbao +0.01 are noise. Pulls and taunts gather enemies around the puller or taunter, which isn't on Kurumi's line of fire (she shoots from the back row at her target), and Saad / Vermilion Bird end their pulls with a knockback.
- **Positioning is the lever:** Kurumi in the back-middle slot (y = 0, the row enemy tanks usually stand in) raised hits per Zayin to 2.09 (+0.21; 53% of Zayins hit 2+, 31% hit 3+) and the margin +0.19. Back-bottom: hits -0.07 but margin +0.25; middle-middle: +0.06.
- **Margins (each about ±0.10; best of 23, so leads):** Venus for Chiron +0.27 (third time; Kurumi deals 41M less but the team wins more), Venus + Saad +0.29, Azure Dragon for Arachne +0.27 (Blue's unit), Kurumi back-bottom +0.25, back-middle +0.19, Ares +0.15, Vermilion Bird +0.08 (Kurumi +16M). Worst: Pan Junbao and Xuan Wu -0.45, Athena + Vermilion Bird -0.37.
- Kurumi's damage barely moves with any teammate (94-152M); the variants that win more mostly keep the team alive (Venus) rather than add damage. Round v22 turns the leads into combinations.

## Round v20 results (2026-12-07, 30M, global field 5 teams / TW field 9 teams, 48 battles per variant, 60 per new team)

- **Otherworld (global) without Venus:** best Hel for Venus +0.25 and Loki for Lupin + Hel +0.34, vs base +0.50; then Scheherazade +0.20, Faust +0.14, Atanith +0.10, Vivian +0.09, Morgana 0, Chiron -0.06, Ophelia -0.10. The whole gap is one matchup: against Blue, Dark and Red the Hel versions equal or beat the base (vs those three: base +0.59, Hel +0.59, Loki + Hel +0.69), but against Green every variant loses (-0.57 to -0.95) while the base holds +0.23.
- **That Green matchup is a knife edge, checked:** the base vs Green on fresh seeds 6-11 +0.09 (24 battles in all +0.16, 54% wins); Hel and Loki + Hel 0 wins in 24. Exact copies of the base (renamed, and with Lupin "swapped" for Lupin) reproduce +0.158 to the digit, so the comparison is sound. Every one of the 15 changes, in any slot (Catherine for Asmodeus, Urd, Spimo or Lupin too, not only Venus swaps), turns 54% into near 0%: the current Otherworld survives Kurumi's opening burst about half the time and anything that weakens it slightly doesn't. Green is Otherworld's counter; in battles vs Otherworld Kurumi's Zayins hit 2.7 enemies each (summons and a packed back line; round v21 probe), against 1.3-1.7 vs the other teams.
- **Accessible three-team sets:** an Otherworld with Hel (or Loki + Hel) for Venus is as good as the Venus version against everything except Green, so Venus's real job in Otherworld is the Green matchup.
- **Blue:** Galahad for Xuan Wu +0.07 vs base -0.11 (+0.18), the only variant that dents Otherworld (-0.50 vs -0.97); best of 24, so a lead to confirm on fresh seeds. **Galahad is TW-only (user, 2026-12-07; dtwiki agrees), Xuan Wu is global**, so this is a TW option for Blue, not a global one; it belongs in a TW Blue test. The same applies to the global Red team, whose tank is Galahad: global Red isn't global-legal as it stands (v18's tank screen in global Red's Galahad slot: Salome +0.05, Dvalin -0.12, the rest -0.2 to -0.47). Light dragon -0.12 (= base); Hel for Scheherazade -0.13; the other priest, tank and Catherine swaps -0.15 to -0.41.
- **Catherine (Yekaterina) everywhere:** no slot where she clearly helps. Green: Lilith slot +0.40 vs +0.31 (+0.09, noise; v19's Arachne-slot +0.15 had already shrunk to +0.05), Kurumi slot -0.47 (-0.78), Artemis / Chiron slots -0.09 / -0.13. Red: Aibell slot +0.15 vs +0.03, Saad slot +0.10; Hera / Morgana slots -0.36 / -0.38 (still load-bearing). Dark: Crassus slot -0.37 vs -0.73, Arachne slot -0.42, Ningrose -0.58 (Dark stays far below zero: a floor host). Otherworld: +0.05 to +0.29 vs base +0.50.
- **New global candidate teams (hideoutgacha PvP comps):** all clearly negative: Otherworld Faust -0.41 (30% wins; beats Dark +0.88), Sanctum Mimir -0.53 (beats Dark +0.97), Arcane Mimir -0.59, Wild Loki -0.68, Illusion Vermilion -0.71, Illusion Ningrose -0.73, Otherworld Hades -0.79, Illusion Crassus -0.81, Elemental Echo -0.85. None is a candidate for the three-team set.
- **TW league (9 teams, 4 seeds, 64 battles per team):** Otherworld Drake +0.75 (97% attack wins / 84% holds), Otherworld Loki (TW NP) +0.72 (91 / 88), Claude's Reflect +0.47, Otherworld improved +0.34, Dark Gaia -0.06, Blue -0.46, Red -0.54, Green -0.54, Light Zeus -0.67. Drake and Loki Otherworld both beat Claude's Reflect from either side; against each other the attacker won (Drake attacking +0.82, Loki attacking +0.31). The TW meta is now Otherworld-led.

## Faust: gear and subclass for early damage (2026-12-07, 30M, offense drills)

Setup: Otherworld Faust team (`experiments/v20/new/otherworld-faust.json`, global), practice dummy, 24 seeds, one change at a time; Faust's damage includes Krul's (credited to her by the recorder). Specs: `experiments/faust-early/specs/`; summary `analysis/drill_hero.py`. Base build is the site's: Astrologer, 4 Dragon Hunter (Attack) pieces, Mana's Tide + Mana's Tear (Energy set: +20% HP, +1 initial Overdrive point), Bottled Homunculus rank 1. Faust never cast her Overdrive in these drills (order 5 behind four Overdrives), so Krul comes from the NP alone. Numbers are Faust's damage vs base: strike only (3 s window) / first 5 s / 8-15 s.

- Subclass: every ATK subclass beats Astrologer early, because Astrologer's -20% skill damage hits the strike and Krul: Rune Mage and Elementalist +29% / +15% / +12-36%, Arcane Master and Magister (tier 2) about the same, Grand Archmage slightly lower, Potion Master +21% / +8% / +3-10%.
- Weapon and accessory (replacing the Energy set): Last Whisper + Eagle Warrior Portrait +40% / +27% / +29-32% (best from 5 s on); Touch of the Undying Flame + Eagle +53% / +24% / +18-21% (best strike); Infinite Holy Sword + Eagle +19-24% from 5 s; Ship Slayer, Bloodseeker or Chaos +7-21%. Only swapping Mana's Tear for the Eagle: +15% strike, +4-8% after.
- Armor: the default 4 Dragon Hunter pieces are right. 4 Crit Damage pieces are equal from 8 s (+1-2%) and worse on the strike (-10%); 4 Crit -8-9% from 8 s; Haste or Attack Speed -14%.
- Substat lines (6 lines, ranked against each other, 8-15 s): Crit Damage +18% > ATK +13% > Attack Speed +9-11% (helps the first Krul hits land earlier) > Crit +6-7% > Haste 0 (Haste only pays after about 15 s).
- Combined: Rune Mage or Elementalist + Last Whisper + Eagle Warrior Portrait (Dragon Hunter armor) +81% strike, +48% in 5 s, +46-69% at 8-15 s. Same with Touch of the Undying Flame: +89% / +43% / +33-45%. Last Whisper on Astrologer: +40% / +27% / +29-32%.
- Survival (defense drill vs Red, 16 seeds): no measurable cost from dropping the Energy set's 20% HP or Astrologer's 8% HP: Faust lasted 16.3 s vs 16.7 s (base), team unit-seconds +2.4 ±4.2.
- Not settled by drills: dropping the Energy set moved Spimo's first Overdrive from 4.6 s to 6.8 s and team damage on the dummy rose 30-55%, mostly Spimo, whose damage scales with the dummy's inflated HP. That is a team-energy interaction to judge in battles, not a Faust gain. Losing the +1 Overdrive point also matters if Faust's Overdrive is set early in the order.

- Faust's meta jobs in battles (user: opening burst on the enemy dragon, Stun to interrupt openers, Krul as a distraction; 30 battles per build, 5 global teams, both sides; `experiments/faust-early/role.mjs`). Default / Elementalist + Last Whisper + Eagle / Elementalist + Touch of the Undying Flame + Eagle / default + 4 HP pieces: strike 0.51 / 0.84 / 0.87 / 0.43M (6.7 / 11.2 / 11.6 / 5.7% of the target's HP); Stun landed 28/30 for every build; Krul lived 28.7 / 27.9 / 27.3 / 27.1 s and took 2.4 / 1.9 / 1.7 / 2.2% of enemy damage in the first 10 s; margins -0.43 / -0.40 / -0.44 / -0.47 (±0.14): no build changes the role. What decides it is the slot: the NP picks the farthest enemy hero in the column across from her, never the wyrm, and does nothing if that column is empty.

- Faust in the middle column with the wyrm-target candidate fix (30 battles each, 5 global teams, both sides): the strike hit the wyrm in 22 of 30 (the rest: no strike recorded vs Otherworld / Green), for 1.6-1.8% of its HP. Enemy wyrm killed 11/30 at 23.8 s on average (slot 7) vs 9/30 at 28-34 s without the fix (slots 7 / 8); margins -0.37 (fix, slot 7), -0.53 (fix, slot 4), -0.41 (data, slot 7), -0.43 (data, slot 8), all ±0.15: within noise. The opening burst alone can't threaten the wyrm at 30M; Krul parked on it brings the kill a few seconds earlier. With the fix the Stun goes to the wyrm too, so no hero opener is interrupted from the middle.

## Round v22 results (2026-12-08, 30M, user's PC, about 10,500 battles; `experiments/v22/`)

Margins are own HP margin; 48 battles per variant, so differences under about ±0.15 are noise.

- **TW pool league** (29 teams: the user's 20 live TW compositions plus ours, 1,624 battles; `results/v22-tw-variations.md`). Best per archetype, now the TW field `teams-tw-field/`: Gaia-Hypnos (user's: Azure Dragon, Gaia, Drake, Hypnos, Venus, Artemis) +0.77; Otherworld (ours, Drake) +0.76 (Loki version +0.75); Claude's Reflect (ours, same archetype as Gaia-Hypnos) +0.76; Blue (user's: Gaia, Drake, Artemis, Hypnos, Honoka, Urd) +0.69; Dark (user's, Lilith) +0.32; Green (user's, Kurumi for Arachne) +0.10; Light (user's, Athena + Venus) -0.31; Red (user's, Morgana + Lupin) -0.35. The user's live compositions beat ours in almost every archetype (our Blue Tohka -0.46 vs +0.69, our Dark Gaia -0.07 vs +0.32); Gaia-Hypnos teams are the wall (the worst matchup of almost every other archetype).
- **Single changes vs the TW field**: Claude's Reflect, Drake for Ningrose +0.31 (to +0.77; Otherworld matchup -0.61 -> +0.93), D'Artagnan for Ningrose +0.23; TW Otherworld, Loki for Drake +0.25 (to +0.63; better vs Dark and Gaia-Hypnos, worse vs Blue); TW Green, Caesar + Arachne + Venus with Kurumi back-middle +0.70 (to +0.06; Venus is the largest piece). Honoka as a drop-in lost every time (Spimo, Venus, Hypnos, Ophelia, Scheherazade, Morgana slots, -0.02 to -0.6). No effect: Galahad for Xuan Wu in Blue Tohka (+0.09), Venus for Morgana in Red (+0.01), the Crassus back-corner lining-up idea (hits per Zayin 2.07 -> 2.46, margin unchanged). **Caveat**: block B's Blue / Red / Dark / Light hosts were this project's older TW teams (the plan was written before block A picked the stronger versions), so those tests ran in weak shells.
- **Global Red build screen** (Salome tank, base +0.04): Drain Aura for Reflect +0.15 (Otherworld matchup -0.32 -> +0.10) is the only lead; Winter's Wrath, Charging Roar, Aibell's Overdrive first within ±0.02; every unit swap worse (Thor -0.06, Erato -0.03, Venus -0.14, Hermes -0.15, Siegfried -0.22, Catherine -0.24, Zagreus -0.24, Mordred -0.29, Gullveig -0.40, Vermilion Bird -0.43, Titania -0.45).
- **Global Green** (base +0.23, SE about 0.07): Kurumi back-middle +0.19, back-bottom +0.22, Ares +0.12, back-middle + Ares **+0.34 (to +0.57, 92% wins; best accessible)**, + Venus +0.44, Venus alone +0.40 (Venus wins through sustain: Kurumi deals up to 49M less). Crassus back-corner: 0.
- **Global league** (Salome Red, 6 seeds): Otherworld +0.63, Green +0.23, Red +0.04, Blue Tohka -0.23, Dark -0.67.
- **Overdrive orders** (block F; `results/v22-od-orders.md`): critical Overdrives (off costs): Kurumi -0.43, Urd (TW Otherworld) -0.44, Artemis -0.17 to -0.40 in most teams, Venus -0.34 / -0.25, Hypnos -0.29, Zeus -0.25, Drake (TW Blue) -0.22. Derived orders changed three teams; on new battles TW Dark +0.32 (see round v23: the gain comes from moving Arachne out of second place, not from switching her off), global Blue Tohka +0.17 (Artemis, Ophelia, Tohka first), TW Green +0.03 (noise). The user confirmed the orders match his experience, except Arachne (below). Results to keep: the validated orders are now in the field team files.

## Round v23, first part (2026-12-08, 30M, this workspace; `experiments/v23/`)

User statements this round: the Gaia-Hypnos wall was expected; the question is how much of it is Honoka (the core difference between our old Dark Gaia and the live TW Dark / Blue teams). Arachne's Overdrive is essential and must stay on: it is expensive, but left on at the back of the order it fires whenever her effect makes it free, without blocking the other Overdrives. Siegfried, Mordred and Titania are powercrept. The stronger (user's) TW versions must be the ones tested. Keep running Overdrive-order screens and keep their results.

**Honoka's share** (`results/v23-honoka.report.txt`; 48 battles per variant vs `teams-tw-field/`, Honoka replaced in place by each unit, same position and Overdrive order):

| Team | Honoka (base) | Ningrose | Spimo | Venus |
|---|---|---|---|---|
| TW Blue (Gaia, Drake, Artemis, Hypnos, Honoka, Urd) | +0.54 | +0.52 | **+0.74** | +0.67 |
| TW Dark (Gaia, Lilith, Arachne, Artemis, Honoka, Hypnos) | -0.07 | -0.18 | -0.05 | -0.01 |
| Dark with Crassus (user's) | -0.17 | **-0.40** | | |

- Honoka is not what makes these teams strong. In Blue both Spimo (+0.20; Gaia-Hypnos matchup -0.15 -> +0.52) and Venus (+0.12) beat her; in Dark every healer is about equal (within ±0.06).
- What the live teams have over our old Dark Gaia is a healer in that back slot: Ningrose there (our old composition) costs -0.12 to -0.23. Honoka's real edge is availability, not strength: she is an SSR+ (Spimo is too; Venus is premium).
- Neither Dark beats Gaia-Hypnos (-1.00 every time); Blue with Spimo does (+0.52).

**Arachne's Overdrive** (checked in data 2026-12-08): it costs 12 team energy (`ASkill` 66102001, cost 12 of the 20 maximum, cd 3 s). When her Ultimate's mark lands on an enemy (buff 66103500 added, PSkill 66102002), she gets buff 66102202 (`80;-99`: next Overdrive free); casting it removes the buff (PSkill 66102003). Second in the order (TW Dark's original), the auto AI spends 12 energy on her whenever the team has it. Battles (TW Dark, 48 each): original order -0.07; round v22's derived order with her Overdrive off +0.27; **derived order with her Overdrive on and last +0.32**. So the v22 "wasteful" verdict was the order, not the Overdrive. Rule from now on (user): Arachne's Overdrive stays on, last in the order. Applied to `teams-tw-field/dark.json` (validated) and `teams-global/dark-global.json` (rule only, not yet validated there).

**Overdrive orders as a standing test** (user): every new or changed team gets the per-unit off / first screen before it joins a field, and validated orders go into the team files. Done so far: TW Dark (Arachne last), global Blue Tohka (Artemis, Ophelia, Tohka first). The off / first screen can mislead for conditional Overdrives such as Arachne's; test "last" too before switching one off.

**Account tiers** (user: how much do 30M, 55M and max differ?). TW field league, 2 seeds (84 battles per tier, 24 per team, SE about 0.13; `results/v23-tiers2-*.jsonl`). 30M: Otherworld +0.62, Blue +0.52, Gaia-Hypnos +0.50, Dark +0.14, Green -0.46, Light -0.57, Red -0.75 (3 time-outs, fights 43 s). 55M: Gaia-Hypnos +0.58, Dark +0.55, Blue +0.36, Otherworld +0.20, Green -0.45, Light -0.49, Red -0.76 (8 time-outs, fights 53 s). 15 of 84 battles change winner. The bottom three hold; the top four reshuffle: Otherworld loses its Dark and Gaia-Hypnos matchups at 55M (Dark vs Otherworld -0.97 -> +0.34, Gaia-Hypnos vs Otherworld -0.54 -> +0.29). On the older TW field (round of 2026-12-07) every team stayed within 0.15 between 30M and 55M, so the tier matters more for the new field; confirmation queued (block K, 4 seeds). Max: with real-account howlkins (`max-hk1`, level 10, top star, EffectLevel 1) battles run 40-130 s of CPU each and often reach the 120 s limit (Blue: time-out vs Gaia-Hypnos, loses to Green and Otherworld, beats Light and Red, 5 battles only); the site's `max` preset multiplies howlkin effects by 11 and stalemates. Both paused (user, 2026-12-08) in favour of an extrapolated `80m` tier: 6 battles (Gaia-Hypnos, Blue, Green, 1 seed) ran at normal speed (about 9 s of CPU each), 4 ended (31-108 s), Blue vs Gaia-Hypnos timed out both ways. The 80M league (4 seeds) replaces max in block K.

**Swap candidates**: `sim/candidates.json` lists the powercrept units (Ifrit, Gabriell, Quetzal, Biqisi, Helveil; Siegfried, Mordred, Titania and then Tyrfing, White Tiger, Pan Junbao, Orion, Medusa, Marylis, Jormungandr, Huginn & Muninn, Dvalin, Cleopatra, Brynhild, Arthur, Andvari, Anubis added 2026-12-08; the pool is down to 34 global SSR+ plus Catherine, Lupin, Tohka, Galahad, Honoka, D'Artagnan, Drake (TW-only) and the SSR EX units), the DoA exclusions and the SSR+ candidate pool with each unit's server; rounds draw swap candidates from it.

**Why the TW tests ran on our weaker teams**: the TW field was this project's own builds (`teams/`) until the user's 20 live compositions arrived on 2026-12-08; round v22's block A picked the best version of each archetype into `teams-tw-field/`, but its single-change block had been planned on the old teams. From now on `teams-tw-field/` is the TW field and the source of TW hosts.

## Round v23 overnight results (2026-12-08, user's PC; 30M unless noted; `results/v23-tohka-*.jsonl`, `v23-tiers-*.jsonl`)

**Tohka drop-ins** (haste build; she takes each unit's slot, position and Overdrive order; 48 battles per variant, Δ vs the host's base on the same seeds, about ±0.1; 40-odd variants per field, so the top few carry a winner's curse until rerun on fresh seeds). "Long" = battles whose base version lasted over 60 s (17-22 per host in TW, 1-5 in global, too few there to read).
- **Global Green Kurumi is her best home:** for Arachne +0.34 (+0.49, 90% wins), for Chiron +0.32, for Lilith +0.27, for Caesar +0.17; for Artemis -0.06, for Kurumi -0.63. Three slots agree, so it's unlikely to be chance, but Tohka herself deals little there (20-33M per fight, 9-13% of the team's damage): the gain isn't her damage. Likely candidates: her Enhanced Basic Attacks' blessings on allies (Morale / Fervor for Kurumi) and a sturdier back row (she is alive at the end in 54-62% of battles). Not isolated yet.
- Breakdown of the Green gain (round v23 rows): vs Blue Tohka +0.40 to +0.64, vs Otherworld +0.43 to +0.80, vs Dark about +0.16, vs Red -0.26 to +0.18; Kurumi alive at the end 83-88% vs 71%. Green vs Green wasn't played (a variant never meets its original). User's hypothesis (2026-12-08): utility, as in projectile blocking and cheating death; her kit has both (mechanics-notes, Tohka). Round v24 (queued) confirms on fresh seeds and against Green, switches off each part of her kit in turn, and tries the user's support build (Arcane set + Star Crystal Greathammer) and the warrior subclasses closest to support.
- Global, other hosts: Otherworld for Salome +0.17 (+0.81, 94% wins); Dark for Arachne +0.22 / Crassus +0.18 (Dark stays at -0.5); Red: only Salome's slot is neutral (+0.07), the rest -0.25 to -0.42.
- **TW:** strong hosts gain a little, and more in long fights: Otherworld for Asmodeus +0.14 (long fights +0.50), Blue for Urd +0.13 (long +0.48), Dark for Arachne +0.13, Gaia-Hypnos for Venus / Azure Dragon +0.10 (long +0.23 / +0.33). There she deals 110-220M (19-33%) and lives to the end in 69-79%. Light gains the most (+0.22 to +0.31 for Vivian, Poseidon, Ophelia) but only from -0.65 to -0.34. Red: no slot helps. Replacing Gaia, Hypnos, Artemis, Venus (Otherworld), Urd (Otherworld) or Kurumi costs 0.3-0.8.
- **Tohka-built teams lose:** our TW Blue Tohka -0.78, gold Athena shell -0.67 (she dies early: alive in 4-11%), global gold Xuan Wu shell -0.30; global Blue Tohka -0.03 (a derived Overdrive order gave the same order, so identical battles). She works as a secondary carry in a team that already holds, not as the core.

**Tiers, TW field, 4 seeds (168 battles each):** 30M: Gaia-Hypnos +0.55, Blue +0.47, Otherworld +0.39, Dark +0.32, Green -0.36, Light -0.65, Red -0.73. 55M: Gaia-Hypnos +0.56, Dark +0.52, Blue +0.50, Otherworld +0.20, Green -0.48, Light -0.53, Red -0.76. 80M (extrapolated tier): Blue +0.64, Gaia-Hypnos +0.56, Dark +0.37, Otherworld +0.22, Green -0.41, Light -0.66, Red -0.73.
- No team moves more than 0.25 between tiers; the bottom three never move. The 2-seed run that suggested bigger swings (Otherworld +0.62 -> +0.20) was mostly noise: with 4 seeds Otherworld goes +0.39 -> +0.20.
- What does move: Dark vs Otherworld turns from even at 30M to Dark winning both ways from 55M (Otherworld attacking -0.88 / -0.96; Dark attacking +0.42 / +0.48); Gaia-Hypnos vs Blue goes from Gaia-Hypnos's favour at 30M to even or Blue's at 80M. 21 of 168 battles change winner 30M -> 55M, 18 55M -> 80M.
- Fights get longer with investment: time-outs 11 / 13 / 19 of 168, average 46 / 51 / 54 s. Tohka's long-fight edge was only tested at 30M, so higher tiers may suit her better.

## Round v24: Tohka in global Green Kurumi (2026-12-08, user's PC, 30M; `experiments/v24/`, `results/v24-*.jsonl`)

**Confirmation** (Tohka on her haste build replacing one unit; Δ vs Green's base on the same seeds, ±0.07-0.12):

| Tohka replaces | Seeds 0-5 (round v23) | Fresh seeds 6-11 | All 12 seeds, field only (96 battles) | Head-to-head vs original Green (24) |
|---|---|---|---|---|
| Arachne | +0.34 | -0.06 | +0.14 | +0.42 |
| Chiron | +0.32 | +0.07 | +0.19 | +0.04 |
| Lilith | +0.27 | +0.20 | **+0.24** (to +0.43, 81% wins) | -0.07 |

- The gain is real but about half the first estimate (winner's curse). The Lilith slot held up best. The part that holds on both seed sets is the Blue Tohka matchup (base +0.23 -> +0.50 to +0.71); vs Otherworld it is unstable (Arachne slot +0.20 on the first seeds, -0.53 on the fresh ones).

**What she brings** (same seeds 0-5; each patch switches one part of her kit off on both sides, and the base is rerun under it):

| Patch | Δ, Arachne slot | Δ, Chiron slot |
|---|---|---|
| none | +0.35 | +0.27 |
| no projectile blocking | +0.15 | +0.06 |
| no talent L7 (her 6 s undying after the two saves; also her free Overdrive and cooldown reset) | +0.09 | +0.03 |
| no saves (so no L7 either) | +0.03 | -0.17 |

- The user's hypothesis holds: the gain is utility. Removing her cheat death erases it, mostly through talent L7; removing projectile blocking takes away about half. Her damage (16-26M per fight) never mattered.
- Side finding: with projectile blocking off on both sides, Green's base does much better against Blue Tohka (+0.08 -> +0.39). Blue Tohka's barrier blocking Kurumi's Zayins and clone bullets is a large part of why Blue beats Green.

**Support build** (Arcane set + Star Crystal Greathammer, user's idea; 60 battles each, paired with the haste build on the same seeds): no gain anywhere. Arachne / Chiron slot: support -0.07 / -0.05, support with HP armor -0.10 / -0.12, Arcane set alone -0.13 / -0.03, Greathammer alone -0.02 / -0.08 (±0.07-0.09). Subclasses on the support build (Arachne slot, vs Sword Master's -0.07): Arcane Duelist +0.01, Gladiator -0.05, Vanguard / Berserker -0.06, Fighter -0.07, Knight -0.08: no warrior subclass helps. She stays on the haste build: her value is the barrier and the saves, which no build changes.

## XW carry in the global field (2026-12-08, 30M, this workspace, 2 seeds: 20 battles each; `results/xw-first.jsonl`, `results/xw-shield.jsonl`)

XW carry dominated the global meta for about five months; against the newer global teams it is expected to lose ground (user, 2026-12-08), and it does, though part of the gap may still be setup (subclasses, Overdrive order and the flex pair are untested):
- First setup (Rallying Roar, Drain Aura): -0.59 (3 of 20 wins); Xuan Wu 116M per fight, the team falls at about 25 s.
- Shield setup (user: Holy Shield Roar and shield efficiency in the auras, since the damage is Xuan Wu turning shields into damage with his Ultimate; Shield Aura with Master Damage Reduction and Shield Heal Aura in its sub-slots, 53.9 shield efficiency on every unit): -0.48 (Red -0.11, Dark -0.21, Blue -0.23, Green -0.83, Otherworld -1.00); Xuan Wu 125M, alive 26 s. This is the version in `teams-global/xw-carry.json`.
- Defense aura fixed (2026-12-10): the shield setup put Master Damage Reduction + Shield Heal into Shield Aura, which isn't UR and can't hold inlays. Legal versions vs the global field (cloud, 4 seeds, 40 battles each, paired with the old setup on the same seeds; `experiments/xw-aura/`, `results/xw-aura*.jsonl`): Reflect + Master Reduction + Shield Heal -0.54 (+0.09 ±0.08 over the old setup), Reflect + Shield -0.56, Physical Resistance + Shield -0.57, Drain + Shield / Shield Heal -0.61, Magic Block + Shield -0.62; the old (illegal) setup -0.63. All within noise, so the illegal inlays didn't flatter XW carry and its earlier results (bottom of the global league, round v25's screen) stand. `teams-global/xw-carry.json` now runs Reflect Aura with Master Damage Reduction + Shield Heal.
- Why it was dominant (user): power for its cost. It needed only Xuan Wu and Vivian at Red 1 (8 copies each; the dwarf is free) and could one-shot teams without enough protection. That is history, not something to test: no cheap-version runs (a Red 1 file, `experiments/xw/xw-carry--red1.json`, was run once at -0.83 and is not part of any plan).

## Dvalin as global Green's tank (2026-12-08, 30M, global field, 6 seeds, 60 battles per version; `experiments/dvalin/`)

Dvalin in Caesar's slot (same position and Overdrive order, her default build) vs the current global Green Kurumi: own HP margin +0.25 vs +0.29 (SE about 0.08 each), win rate 75% for both. By opponent: Blue Tohka -0.22 vs +0.08, Dark +0.74 vs +0.59, Otherworld -0.15 vs -0.23, Red +0.12 vs +0.15, Xuan Wu carry +0.74 vs +0.89. She heals herself more (14M vs 2M per fight) but takes less of the enemy's damage (29M vs 40M), falls about as often and as early (33 vs 27 of 60, at about 20.5 s), and Kurumi deals a little less (130M vs 146M). No gain over Caesar; the round v18 lead (+0.16 over Prometheus in the older Green, 12 battles) didn't carry over.

## Round v25: TW pool league, global league with XW carry, Light and XW carry optimization (2026-12-08, user's PC, 30M; `experiments/v25/`, `results/v25-*.jsonl`)

6,652 battles; every row carries the same provenance (engine / data / overrides `ba8f4c1aad0b`, the snapshot's). Margins are own HP margin.

**TW pool league** (20 teams: the 7 TW field teams plus the 13 leads found against them since round v22; 4 seeds, 1,520 battles). Each lead against its own field team on the same opponents, sides and seeds (every team of the other archetypes; ±0.04-0.08):

| Lead | Screen Δ (v22 / v23) | Pool Δ | Team margin |
|---|---|---|---|
| Gaia-Hypnos: Claude's Reflect with Drake | +0.31 | **+0.41** | +0.61 (84% wins) |
| Green: Tohka for Caesar | +0.25 | **+0.31** | -0.22 |
| Dark: Tohka for Arachne | +0.13 | **+0.27** | +0.24 |
| Blue: Tohka for Urd | +0.13 | **+0.26** | +0.55 |
| Otherworld: Loki for Drake | +0.25 | **+0.26** | +0.33 |
| Blue: Venus for Honoka | +0.12 | **+0.22** | +0.50 |
| Gaia-Hypnos: Tohka for Azure Dragon | +0.10 | **+0.22** | +0.42 |
| Blue: Spimo for Honoka | +0.20 | **+0.20** | +0.48 |
| Light: Tohka for Vivian | +0.31 | +0.18 | -0.59 |
| Light: Tohka for Poseidon | +0.26 | +0.15 | -0.62 |
| Otherworld: Tohka for Asmodeus | +0.14 | +0.15 | +0.22 |
| Green: Tohka for Hera | +0.15 | +0.11 (1.8 SE) | -0.43 |
| Gaia-Hypnos: Tohka for Venus | +0.10 | +0.09 (1.1 SE) | +0.29 |

- 11 of 13 leads held at 2 SE or more, and on average they didn't shrink (+0.19 in their screens, +0.22 here): these had already survived 48-battle screens. Only Light's two shrank, and they stay real. Field teams: Blue +0.28, Gaia-Hypnos +0.20, Otherworld +0.07, Dark -0.02, Green -0.54, Red -0.74, Light -0.77 (team margin = vs every team of another archetype, unweighted).
- `pick_field.mjs` (archetype-weighted) picks the new TW field (promoted to `teams-tw-field/` by the user, 2026-12-08): Claude's Reflect with Drake (Gaia-Hypnos), Blue with Tohka for Urd, Otherworld with Loki, Dark with Tohka for Arachne, Green with Tohka for Caesar, Light with Tohka for Vivian, Red unchanged. In Blue, Venus for Honoka ties Tohka for Urd (+0.22 vs +0.26 matched). Tohka is in five of the seven.
- Tohka adds +0.15 to +0.31 to every archetype except Gaia-Hypnos's Venus slot, but only lifts Green and Light from very bad to bad; Red still has no lead.

**Global league with XW carry** (6 teams, 6 seeds, 180 battles): Otherworld +0.71 (83% attack wins / 90% holds), Green +0.29 (77 / 73), Blue Tohka +0.08, Red -0.03, Dark -0.41, XW carry -0.63 (10 / 13). Leaving out the XW matchups, the others are where round v22 had them (Otherworld +0.63, Green +0.15, Blue -0.03, Red -0.07, Dark -0.68): XW carry joins at the bottom and loses to every team (vs it: Otherworld +1.00, Green +0.89, Dark +0.66, Blue +0.49, Red +0.14). Dark's only winning matchup is XW carry.

**XW carry optimization** (76 single changes, 40 battles each vs the global field; base -0.63; one difference has SE about 0.075, so the best of 76 lands near +0.16 by chance):
- Azure Dragon on **Crusader** (subclass 40302, unnamed in the site's catalog; mechanics-notes) +0.21 ±0.08, the only change past chance: vs Blue -0.49 -> +0.02, vs Green -0.91 -> -0.48. A lead to confirm on fresh seeds. Her other subclasses: Berserker / Sword Master / Gladiator +0.10, Arcane Duelist +0.08, Lord / Knight 0, Champion -0.05.
- Flex pair (the file has Ophelia + Scheherazade): Artemis in either slot is best (Ophelia + Artemis +0.17 ±0.11, Scheherazade + Artemis +0.13 ±0.12); Hel is worst (Scheherazade + Hel -0.22, Ophelia + Hel -0.15).
- Overdrive order: each unit off or first, all within ±0.08: not a lever. Other subclasses within ±0.10; the dwarf's subclasses change almost nothing (-0.01 to +0.06).
- If Crusader and the Artemis flex added up fully, XW carry would reach about -0.25, level with Dark: worth one combined test, but no single change brings it near the field.

**Light optimization** (51 subclass changes, every unit on every tier-2 / tier-3 option, 36 battles each vs the TW field; base -0.62; SE of a difference about 0.045, best of 51 expected near +0.10 by chance): nothing past chance. Best Venus Hermit +0.08, Athena Martyr +0.06, Vivian Bishop +0.05; clear losses Zeus Sorcerer -0.09, Ophelia Fanatic -0.08, Poseidon Rune Mage -0.07. Light's subclasses are as good as any; with every one of them it loses to every archetype except Red. Its only measured gain is Tohka for Vivian (+0.18), which leaves it at -0.59.

**Tier lists** (2026-12-08, from round v25's battles; margin = own HP margin, ±0.04-0.13; each TW list is a 7-team league taken from the pool league's battles among those teams, 48 battles per team).

TW, current meta (`teams-tw-field-no-tohka/`):

| Tier | Team | Margin | Attack wins / holds |
|---|---|---|---|
| S | Claude's Reflect with Drake (Gaia-Hypnos archetype; our build, not a live comp) | +0.80 | 96% / 96% |
| A | Blue (live: Gaia, Drake, Artemis, Hypnos, Honoka, Urd) | +0.40 | 71% / 71% |
| A | Dark (live, Arachne's Overdrive last) | +0.32 | 62% / 62% |
| A | Otherworld with Loki | +0.27 | 67% / 71% |
| C | Green | -0.43 | 38% / 29% |
| D | Light | -0.65 | 17% / 17% |
| D | Red | -0.72 | 0% / 4% |

- The three A teams are within noise of each other and form a cycle: Blue beats Otherworld (+0.47), Otherworld beats Dark (+0.24), Dark beats Blue (+0.25). Claude's Reflect beats all six (+0.56 to +1.00). The user's live Gaia-Hypnos comp (Azure Dragon, Gaia, Drake, Hypnos, Venus, Artemis) scored +0.55 in the old field, also first there. Green beats only Light and Red; Light beats only Red.

TW forecast with Tohka (`teams-tw-field/`): Blue with Tohka +0.66 (83% / 88%) and Claude's Reflect +0.60 (79% / 88%), even head-to-head (-0.07); Dark with Tohka +0.34; Otherworld with Loki +0.07 (the only top team without her, it drops from A to B); Green with Tohka -0.33; Light with Tohka -0.56; Red -0.79.

Global (round v25 league; forecast units marked): Otherworld (Lupin, out 2026-12-31) +0.71 (83% / 90%); Green Kurumi +0.29 (77% / 73%); Blue Tohka (Tohka, 2026-12-17) +0.08; Red (Hera, 2027-02-04) -0.03; Dark -0.41; XW carry -0.63. Only Green, Dark and XW carry use released units alone, so today's global meta among these teams is Green first; versions of Otherworld and Red without their unreleased units haven't been tested.

**Why Tohka carries in TW but not on global** (2026-12-08, from the round v25 rows; `analysis/unit_diff.py`; a reading of the data, the causes beyond fight length are untested):
- Fight length. Same 30M tier, but TW pool battles average 55-65 s for the top teams (about 40-53% go past 60 s) and global league battles 28-37 s (3-12% past 60 s). Tohka ramps with Spiritual Power (about 620 at 30 s, the 1,000 cap at 35-50 s). In TW Blue she deals 251M per battle (38% of the team's damage) and is up until about 50 s; in global Blue Tohka 131M and out at about 29 s. Within TW her damage follows fight length too: Light (38 s) 133M, Green (46 s, she's out at 27 s) 50M.
- Why TW fights run long: the TW-only sustain core (Gaia, Hypnos, Honoka; Drake as the main carry) that the top TW teams share. Teams deal 550-680M per battle in TW vs 115-220M on global, so each side absorbs far more. Global teams have none of these units.
- Host, not core. Round v23: Tohka-built teams lose; she adds on top of a team that already holds. TW Blue holds without her (+0.40, Drake 48% of damage); global Blue Tohka is built around her.
- Global splash results (rounds v23-v24): Green Kurumi for Lilith +0.24 (to +0.43, confirmed on fresh seeds) is the best, from her saves and projectile blocking, not her damage (16-26M); Otherworld for Salome +0.17 and Dark for Arachne +0.22 were first-pass only (Dark stays near -0.5); Red: no slot. None of these variants is in `teams-global/` yet, so the global league above has no Green with Tohka.
- Untested ideas: more Overdrives in the TW hosts (Hypnos and Honoka cost cuts) giving her Awakening faster; higher tiers (longer fights) suiting her more on both servers.

- Lesson: the subclass and Overdrive-order screens of two former meta teams found one lead in 127 variants. For Light and XW carry the setup errors that single changes can reach explain little of the loss; what is left to try is multi-unit changes (XW: Crusader + Artemis together).

## Round v26: Kurumi and Tohka at Red 1 instead of Diamond (2026-12-09, user's PC, 30M, global field of 6; `experiments/v26/`, `results/v26-*.jsonl`)

Red 1 = star 13 with Divinity 0 (Divinity 1 needs Diamond, user); everything else the 30M tier's. 120 battles per team (12 seeds, attack and defense vs the 5 other global teams, mirror left out); Δ = paired change in own HP margin on the same opponents, sides and seeds, ±1 SE. Every row carries env `ba8f4c1aad0b` (the round v25 engine / data / overrides). Green units: Caesar, Lilith, Arachne, Kurumi (Bow), Artemis (Ranger), Chiron, jade wyrm; Blue: Tohka, Xuan Wu, Azure Dragon, Artemis, Scheherazade, Ophelia, nymph wyrm.

**Global Green, Kurumi Diamond vs Red 1, by support** (margin, win %; Kurumi's damage per battle and share; Red 1's cost on the same seeds):

| Support (changes from the global team) | Kurumi Diamond | Kurumi Red 1 | Red 1 costs |
|---|---|---|---|
| Weak: Hitomi for Arachne | +0.15, 64% | -0.25, 35% | -0.40 ±0.06 |
| Current team | +0.34, 78% (Kurumi 141M, 67%) | -0.05, 52% (91M, 52%) | -0.39 ±0.07 |
| Venus for Chiron | +0.65, 93% | +0.47, 78% (82M, 45%) | -0.18 ±0.06 |
| Tohka for Lilith | +0.51, 85% | +0.28, 65% | -0.24 ±0.06 |
| Venus for Chiron + Tohka for Lilith | +0.76, 95% | +0.57, 82% (120M, 45%) | -0.20 ±0.06 |

- **Kurumi at Red 1 costs the current Green -0.39 ±0.07** (78% -> 52% wins). She deals 35% less (141M -> 91M per battle), is alive at the end in 48% of battles instead of 76%, fights run 5 s longer and the enemy deals 18% more. By opponent: Blue Tohka +0.23 -> -0.80, Otherworld -0.16 -> -0.69, Red +0.15 -> -0.07; Dark (+0.55 / +0.58) and XW carry (+0.93 / +0.74) hold.
- **Red 1 with good support beats Diamond without it:** Red 1 + Venus + Arachne + Tohka +0.57 vs Diamond with Hitomi for Arachne +0.15: **+0.42 ±0.07** (82% vs 64% wins). Without Tohka (Venus + Arachne) still +0.32 ±0.07. Good support also halves what Red 1 costs (-0.18 to -0.24 vs -0.39 / -0.40): the supports keep Kurumi alive (74% at the end with Venus + Tohka at Red 1) and carry more of the damage (Kurumi 45% of the team's).
- Support parts at Diamond: Venus for Chiron +0.31 ±0.06 (round v19 +0.28 / v22 +0.40: consistent), Tohka for Lilith +0.17 ±0.06 (round v24 +0.24), both +0.42 ±0.05, Hitomi for Arachne -0.19 ±0.07. Tohka adds about +0.10 on top of Venus at either star.
- Forecast and reach: Tohka isn't out on global until 2026-12-17, and Venus is owned by about a tenth of 30M players (round v19), so the "good" teams are premium / forecast versions.

**Global Blue Tohka, Tohka Diamond vs Red 1:** -0.01 (52% wins) -> -0.48 (20%): **-0.47 ±0.06**, the largest single-unit change measured on a global team. Tohka 112M -> 43M per battle (58% -> 34% of the team's), alive at the end 46% -> 10%, falls at 16 s instead of 24 s; the whole team is alive less (Artemis 51% -> 20%). Dark +0.70 -> +0.40, Green -0.23 -> -0.57, Red +0.04 -> -0.54, XW carry +0.42 -> -0.69, Otherworld -0.99 / -1.00.

**Why Tohka loses so much: talent L7 needs Diamond.** Probe (Tohka in Green's Lilith slot vs Blue Tohka, 8 battles each): saves 2.00 per battle at both stars, but her L7 cheat death 0.88 per battle at Diamond and 0 at Red 1. In Green, Tohka at Red 1 (Kurumi Diamond) is +0.06 ±0.07 over the current team, i.e. no better than Lilith, and -0.12 ±0.06 vs Diamond Tohka there (alive 19% vs 61%, 15M vs 34M damage): round v24 found her Green value is mostly L7, and this agrees.

**Drills, star only** (Kurumi in Green, Tohka in Blue; practice dummy 60 s, 30 seeds; defense 60 s, 12 seeds per attacker): Kurumi Red 1 -41% own damage at every window (15 / 30 / 45 / 60 s: -43 / -44 / -41 / -41%, ±3), team -12 to -26%; Max HP 7.12M -> 6.08M (-15%); survival vs Dark -25 ±12 unit-seconds, vs Red no change. Tohka Red 1 -5 to -23% own damage (±6-15, noisy: her ramp re-rolls), Max HP 6.72M -> 5.68M (-15%); survival vs Red and Green within noise (the dummy and drill attackers rarely bring her to her saves). Kurumi's -41% isn't her talent L7: L7 is +50 Attack Speed after her cheat death (mechanics-notes, Kurumi), which never fires on the dummy. What drops on the dummy is the star's StarMag (2.12 -> 1.64, -23% on base ATK and HP before the other pools) and Divinity 1 -> 0; the split between them isn't measured. Tohka's loss in battles is her L7 (above).

- Lesson: the star is worth more than any single support swap measured on global teams so far, for both carries; for Tohka it is a breakpoint (L7) rather than a stat step. Comparisons of "unit A at Red 1 vs unit B at Diamond" need the star set explicitly, since every tier runs Diamond.

## Round v27: can global Blue Tohka stall Green Kurumi? (2026-12-10, user's PC, 30M; `experiments/v27/`, `results/v27-*.jsonl`)

Blue Tohka (Tohka, Xuan Wu, Azure Dragon, Artemis Ranger, Scheherazade, Ophelia; nymph wyrm) with one change at a time, against global Green Kurumi only (Caesar, Lilith, Arachne, Kurumi on Bow, Artemis Ranger, Chiron; jade wyrm), attacking and defending, 24 seeds = 48 battles per variant; Δ = paired change in Blue's own HP margin on the same seeds, ±1 SE. 9,072 battles, all env `ba8f4c1aad0b`. Caesar for Azure Dragon ran but is an illegal placement (guardian in the middle row) and is left out.

- **Base:** Blue -0.26 vs Green (29% wins; 46% attacking, 13% holding; fights 37 s). Tohka deals 63% of Blue's damage (120M) and is alive at the end in 25%; Kurumi deals 72% of Green's (189M) and is alive in 69%.
- **Unit swaps (20; best of 20 lands near +0.25 by chance): a healer for Ophelia or Scheherazade turns the matchup.** Venus for Ophelia **+0.84 ±0.11** (to +0.59, 88% wins; Tohka 206M and alive 83%, Green's units alive 0-12%); Hel for Ophelia **+0.77 ±0.14** (to +0.51, 73%); Hel for Scheherazade **+0.61 ±0.13** (to +0.35, 65%); Erato for Ophelia +0.46 ±0.13; Venus for Azure Dragon +0.41 ±0.13; Caesar for Xuan Wu +0.27 ±0.14 (about chance level). The two kinds of win differ: Venus heals 136M per fight and Tohka carries more (68% of Blue's damage); with Hel Kurumi deals 40% less (113M vs 189M) and Artemis carries a third of Blue's damage. Worst: Morgana (-0.53), Atanith (-0.37 / -0.44) or Spimo (-0.34) for Scheherazade, Heidren (-0.36) or Pompey (-0.32) for Xuan Wu. Venus is premium (about 10% of 30M players own her); Hel and Erato are the accessible versions.
- **Artifacts (154; best of 154 lands near +0.3 by chance, so read the averages over many variants):** adding Golden Fleece (front-row shield) helps in every one of its 11 variants (+0.16 to +0.39, mean +0.27), Solomon's Ring (enemy energy regen -10%) in 11 of 11 (mean +0.24), Dreamcatcher in 6 of 6 (mean +0.31), Anka Rune mean +0.15. Cupid's Arrow hurts in all 11 (mean -0.25) and Aladdin's Lamp in 11 (mean -0.14), as in Green (round v16) and Red (round v17). Dropping any current artifact alone gives -0.01 to +0.13 (mean +0.06): none of the ten is load-bearing against Green, and about +0.05 of every Δ here may be the base's draw (any change re-rolls the battle). Best single swaps: Sword of Damocles to Golden Fleece or Dreamcatcher +0.39 / +0.38 ±0.13.
- **Wyrmspells (11): nothing past chance.** Arcane Roar for Aether Roar +0.19 ±0.10, Reflect host with Shield Heal inlaid +0.17 ±0.08, Shield Aura host +0.16 ±0.11 (not a legal setup: Shield Aura isn't UR, so its two inlays couldn't be there); the gold wyrm is worse (Rallying + Radiant -0.22 ±0.10), and Arcane Frenzy for Efficiency Mastery -0.22 ±0.10.
- **Combined artifact follow-up** (2026-12-10, cloud, same 24 seeds = 48 battles; `experiments/v27/followup/`): Sword of Damocles, Necromancer's Codex and Flame of Olympus out; Dreamcatcher, Golden Fleece, Solomon's Ring and Anka Rune in (fills the 8x8 grid, 64 cells). Blue **+0.42 vs Green, +0.67 ±0.12 over the base** (73% wins: 71% attacking, 75% holding), more than the best single swap (+0.39) and more than the predicted +0.4-0.5: the survival pieces didn't cancel out. Fights 48 s instead of 37 s; Tohka alive at the end 67% (25%), 153M damage (120M); Xuan Wu alive 58% (17%) and 54M; Kurumi 201M but alive at the end 25% (69%). The base battles reproduced the PC's to the digit (48 of 48), so the cloud and the PC runs are interchangeable. Not yet checked: the rest of the global field (Codex and Midas's Hand were chosen against it), and together with a healer for Ophelia.
- **Tiers** (2026-12-10, cloud, same 24 seeds, Blue vs Green; user's hypothesis: more durable units swing the matchup toward Tohka). Current Blue: 30M -0.26 (29% wins, 37 s), 55M -0.17 (35%, 49 s), 80M -0.41 (15%, 56 s): fights get longer but Kurumi scales too (189 / 242 / 283M, alive 69 / 65 / 83%), and Tohka is alive at the end only 25 / 29 / 12%. Not supported for the current team. With the combined artifact loadout Blue wins at every tier: +0.42 / +0.30 / +0.35 (Δ +0.67 ±0.12 / +0.47 ±0.15 / +0.75 ±0.12; 73 / 62 / 67% wins); Tohka alive 67 / 60 / 62% and 153 / 187 / 319M. Xuan Wu goes down at 22.7 / 35.6 / 37.7 s in the current team and 39.3 / 42.7 / 53.4 s with the loadout; Tohka's survival follows his (current: alive 25 / 29 / 12% vs Xuan Wu 17 / 29 / 12%). The lever is keeping Xuan Wu up, not the tier.
- Healer swaps (user, 2026-12-10): Hel and Venus aren't realistic options for the user or most global players, so they're not the route for Blue; and the Venus results were tested incorrectly for global (reason to be confirmed with the user). The focus is Xuan Wu's survival.
- Answer to the question: yes, but through sustain, not a slow or a stall artifact. A healer in Ophelia's slot keeps Tohka alive past her ramp (alive 25% -> 67-83%) and Blue wins 73-88%. Not yet checked: fresh seeds, the rest of the global field (Blue already loses every fight to Otherworld), and combinations (Hel for Ophelia + Golden Fleece / Solomon's Ring). Block D ran afterwards (next bullet); its design has Hel / Venus for Scheherazade and Erato for Ophelia but not Hel / Venus for Ophelia.

- **Block D, the same question as a multi-change screen** (2026-12-10, user's PC, 96 random combinations of 19 options x 2 sides x 10 seeds = 1,940 battles; `analysis/screen_fit.py results/v27-screen.jsonl experiments/screens/blue-stall`): **it doesn't reproduce the one-at-a-time effects well enough to replace them here.** Correlation with blocks A-C 0.59; sign agrees for 10 of the 15 options that were clear one at a time; 14 of 19 within 2 combined SE where about 18 would be expected from noise. The five misses: Hel for Scheherazade +0.14 (one at a time +0.61), Spimo for Scheherazade +0.05 (-0.34), Caesar for Xuan Wu -0.13 (+0.27), Flame of Olympus to Golden Fleece -0.06 (+0.27), Arcane Frenzy +0.06 (-0.22). Flame to Sealed Magic Bottle came out +0.21 (one at a time +0.09). The screen's ±0.03-0.04 SEs are far too small for these gaps: they are interactions, not noise (fitted pairs up to ±0.29, e.g. Atanith x Salome +0.26, Erato x Lupin -0.29). Every screen team carries about five changes, and several options are strongly negative (Lupin, Catherine, Salome, Atanith; -0.19 to -0.26), so the screen measures each option's average effect on a mostly weakened team, not on the base. Lesson (testing plan item 2): screens work for small, roughly independent changes on a good base (gear, substats, inlays, artifacts). For unit swaps, design the screen around a good base with only plausible options, and confirm its leaders one at a time.

## Round v29: Xuan Wu's survival in global Blue Tohka, her own build (2026-12-10, user's PC, 30M; `experiments/v29/`, `results/v29-*.jsonl`)

Blue Tohka (Tohka, Xuan Wu, Azure Dragon, Artemis Ranger, Scheherazade, Ophelia; nymph wyrm; damage carry Tohka, 63% of Blue's damage per round v27) against global Green Kurumi only. One change to Xuan Wu's build at a time; the defense-aura inlays are team-wide. 24 seeds x 2 sides = 48 battles per variant, 80 variants, 3,840 battles, env `ba8f4c1aad0b`. The base reproduced round v27's exactly (-0.26, 29% wins). Report: `python3 -I experiments/v29/xw_report.py results/v29-<block>.jsonl` (her time on the field, paired against the base on the same seeds). With 10-36 variants a block, the best one lands about +2 SE above the base by chance.

- **Base:** Xuan Wu (Guardian; HP armor, Flamelord's Sword, Spirit Turtle Talisman, Dwarven Warhammer; 11.66M HP) is on the field until 22.7 s on average, alive at the end in 17%, takes 37M. Fights last 37 s.
- **Her survival is worth about +0.02 margin per second** (slope over all 80 variants; correlation of her extra time with the margin change 0.69, of Tohka's extra time 0.69). A build change that keeps her up 3-5 s longer is worth +0.05 to +0.10: real, but small next to round v27's healer swaps (+0.46 to +0.84) or the combined artifact loadout (+0.67).
- **Subclass: keep Guardian.** None of the other ten beats it: margins -0.11 to +0.08, mean -0.04, 9 of 10 negative. She doesn't last longer without Guardian's self-cost (mean -0.4 s), so the 20%-of-current-HP ally shield isn't what drops her early. Templar is the only one level with it (+0.08 ±0.09, +3.4 s), within noise. Guardian is the only subclass with Damage Reduction (+12.5 at 30M); the others trade it for dual defenses.
- **Gear swaps: no clear winner, and the all-HP build isn't clearly best.** Swaps average +1.4 s and +0.03. The largest margins are Arcane set in weapon + accessory and Dwarven Axe as relic (both +0.14 ±0.10), Blessing of the Sacred Tree (+0.12 ±0.08), Crit Resist armor (+0.11 ±0.09, +4.6 s) and Star Crystal Greathammer (+0.11 ±0.08). Ancient Dragon Scale is the steadiest (+0.09 ±0.04). None clears the chance level for 36 variants. Crit Resist shows up in several of the better ones: Crit Resist armor, 6 Crit Resist lines (+0.14), and the Dwarven Axe (+400 Crit Resist for -400 Block). Whether that is real (and how it interacts with her Dodge through the shared crit / dodge roll, mechanics-notes) needs a confirm run.
- **Substat lines: all 12 setups help a little (mean +0.06, +2.5 s), and Physical Defense beats HP for her.** 12 PDef lines +5.1 ±1.5 s (+0.07); 6 HP + 6 PDef +5.0 ±1.2 s (+0.14 ±0.07); 6 Crit Resist +4.0 s (+0.14 ±0.09); 6 Block +3.8 s. 12 HP lines only +0.6 ±0.9 s (+0.05), and MDef lines +0.5 to +1.9 s. Why HP lines are weak on her: they go into the gear HP% pool (prop 302), which is already at 130% on her, so one line is +1.8% Max HP (measured). One PDef line is +4.7% Armor. That PDef lines help far more than MDef lines suggests most of the damage she takes is physical.
- **Defense-aura second sub-slot (team-wide).** Correction (2026-12-10): Vitality Aura and Evasive Shield Aura aren't in the live game (dtwiki), and Shield Drain (Shield Absorb) is TW-only, so of the leaders below only Shield Resistance, Shield Heal and Shield Aura are real options for global Blue. As measured: **Vitality Aura in place of Drain was the largest single change in the round, +0.29 ±0.10** (to +0.03, 48% wins). Xuan Wu +10.6 ±2.3 s (alive 40%), Tohka alive 44% (25%), fights 45 s. It gives every ally +9% Max HP and +9% healing received (mechanics-notes). The HP goes into prop 320, which is empty on four of Blue's six, so it's a near-full +9% Max HP for the team, unlike gear HP%. The shield auras come next: Shield Resistance +0.21 ±0.09, Shield Heal +0.17 ±0.08 (round v27 had +0.17 for the same change), Shield +0.16 ±0.09, Evasive Shield +0.15 ±0.07, Shield Drain +0.11 ±0.08. Drain itself is worth about nothing: an empty second sub-slot is -0.00 ±0.09. Defense-stat auras (PDef, MDef, Block, Dodge, Crit Resist, Bulwark, Parry) are within ±0.04 of the base.
- **Vitality as the host or as an inlay** (moot: Vitality isn't in the live game, and with no UR version it couldn't host inlays anyway; the two host versions below ran illegal inlays). (User's question, 2026-12-10, cloud; `experiments/v29/followup/make_vitality.py`, `results/v29-vit-*.jsonl`; the base and Reflect + Vitality reproduced the PC's v29 battles 48 of 48). Defense aura with Master Damage Reduction in the first sub-slot. At battle start (Tohka): Reflect host + Vitality inlay = +9% Max HP (prop 320), 43 healing received, 22% Reflect; Vitality host + Reflect inlay = +30% Max HP, 40.2 healing received, 6.6% Reflect; Vitality host + Drain = +30% Max HP, 30 healing received, no Reflect, 6.6% Leech, +102 Dodge. **Against Green, all three are the same: +0.29 ±0.10 / +0.28 ±0.11 / +0.28 ±0.10 over the base** (to +0.03). The host versions keep Xuan Wu up a little longer (+11.3 / +14.3 s vs +10.6 s), but the margin doesn't move: the extra 21% HP is matched by the Reflect it gives up. **Against the whole global field (4 seeds, 40 battles each) none beats the current Reflect + Drain:** base +0.10, Vitality host + Reflect +0.11, Reflect + Vitality inlay +0.09, Vitality host + Drain +0.01 (±0.09-0.11). By opponent (8 battles a cell, about ±0.25 each), Vitality gains against Green (+0.29 to +0.40) and, where Reflect is kept, Dark (+0.13 / +0.20), and every Vitality version loses ground against Red (-0.20 to -0.34) and XW carry (-0.20 to -0.31). That pattern is consistent but too thin to call. Answer: host or inlay doesn't matter; inlaying it on Reflect keeps the full 22% Reflect for the same gain. It's a Green-matchup pick, not a general upgrade yet.
- Answer: Xuan Wu dies early because Green's physical damage goes through her HP-stacked build. More PDef (lines, or PDef with HP) and a little Crit Resist keep her up 4-5 s longer. Guardian is the right subclass. Her own build is worth about +0.1 at most against Green. The team-wide inlay matters about as much: a shield aura (Shield Resistance +0.21, Shield Heal +0.17, Shield +0.16) in the second defense sub-slot instead of Drain (Vitality measured best, but isn't in the live game). Not yet checked: fresh seeds for Vitality and the top lines; the rest of the global field; Vitality together with the round v27 artifact loadout (Dreamcatcher also adds 320 +15, which cuts Vitality's +9 to about +7.8% effective) and a healer for Ophelia.

## Round v29 follow-up: Xuan Wu's survival, combined, and Blue's formation (2026-12-10, cloud, 30M; `experiments/v29/combined/`, `results/v29-comb-*.jsonl`, `results/v29-pos-*.jsonl`)

Global Blue Tohka (Tohka, Xuan Wu, Azure Dragon, Artemis Ranger, Scheherazade, Ophelia; nymph wyrm; Tohka the damage carry, 61% of Blue's damage vs Green and 53% vs the field) against global Green Kurumi (36 seeds, 72 battles per version; seeds 24-35 fresh) and the global field (4 seeds, 40 battles). Only realistic options (no Hel / Venus / Vitality; Master inlays kept). Δ = paired change in Blue's margin, ±1 SE. Formation now: Tohka 0 (front top), Xuan Wu 1 (front middle), Azure Dragon 4 (middle middle), Artemis 6, Scheherazade 7, Ophelia 8.

| Version | vs Green: Δ (fresh seeds only) | Xuan Wu / Tohka alive at the end | vs the field: Δ |
|---|---|---|---|
| Base | -0.22 (32% wins) | 18% / 28% | +0.16 (65%) |
| L: Dreamcatcher, Golden Fleece, Solomon's Ring, Anka Rune for Sword of Damocles, Necromancer's Codex, Flame of Olympus | +0.56 ±0.10 (+0.32 ±0.18) | 54% / 64% | +0.14 ±0.10 |
| L + Shield Heal in the defense aura's second sub-slot | +0.59 ±0.10 (+0.42) | 58% / 61% | +0.17 ±0.10 |
| L + Shield Resistance there | +0.61 ±0.10 (+0.59) | 61% / 65% | +0.21 ±0.10 |
| L + Shield Resistance + Xuan Wu 6 PDef + 6 Crit Resist lines | +0.62 ±0.09 (+0.78) | 64% / 64% | +0.15 ±0.08 |
| same, Azure Dragon to the front too (slot 2) | +0.26 ±0.10 | 36% / 40% | -0.06 ±0.09 |
| same, **Tohka to slot 4 (middle middle), Azure Dragon to slot 0 (front top)** | **+1.00 ±0.08** (+0.85), 92% wins | 90% / 90% | +0.26 ±0.10 |
| same, Tohka to slot 3 (middle top), Azure stays in slot 4 | +0.78 ±0.08 (+0.74) | 74% / 81% | +0.28 ±0.08 |
| **Current team, only Tohka 4 / Azure Dragon 0** | **+1.11 ±0.09** (to +0.85, 98% wins; 48 battles, seeds 0-23) | 96% / 96% | **+0.19 ±0.10** (75% wins) |
| Current team, only Tohka to slot 3 | +0.20 ±0.11 | 27% / 38% | -0.32 ±0.11 |

- **The formation is the largest single change found for Blue vs Green, and it's free.** With Tohka in the middle of the middle row and Azure Dragon front top, Kurumi deals 79M instead of 189M and is alive at the end in 2% of battles instead of 69%; fights end at 30 s instead of 37 s; Tohka still carries (63% of Blue's damage, 137M). Moving Tohka to the top of the middle row instead does nothing for Green's matchup on the current team (Kurumi 187M) and costs -0.32 against the field. So it's the slot, not "Tohka out of the front": slot 4 puts her in the middle lane, behind Xuan Wu, the lane Kurumi's piercing Zayins travel down (rows y = 1.8 / 0 / -1.8, mechanics-notes, Kurumi). Likely mechanism, not yet measured: her Spiritual Power Barrier destroys projectiles that enter it, and in that lane it sits in the Zayins' path (round v24: her projectile blocking is a large part of why Blue beats Green).
- On the field the swap is also positive (+0.19; Green +0.93, Dark +0.81, XW carry +0.83, Red +0.14, Otherworld -1.00), so it doesn't trade one matchup for the rest. Best matchups Green, Dark and XW carry; worst Otherworld (still lost every time).
- The artifact loadout and the shield inlay keep Xuan Wu up (alive 18% -> 54-64%) and add +0.56 to +0.62 vs Green and about +0.15 to +0.21 vs the field, at no cost elsewhere. On top of the swapped formation they add nothing more against Green (+1.00 vs +1.11 for the swap alone) and a little against the field (+0.26 vs +0.19). Three in front (Azure Dragon to slot 2 under Golden Fleece) is worse.
- Difference maker: Tohka's slot (judgment from these screens: the largest Δ). Not yet checked: why exactly (a probe of destroyed projectiles per lane), the swap on fresh seeds on the current team (the combined version held on fresh seeds: +0.85), Overdrive order after the swap (standing test for a changed team), and other teams' formations that put a projectile blocker in the carry's lane.

## Round v30: can global Green Kurumi beat the new Blue Tohka? (2026-12-10, user's PC + cloud, 30M; `experiments/v30/`, `results/v30-*.jsonl`)

Green (Caesar slot 1, Lilith 3, Arachne 4, Kurumi 6 on Bow, Artemis 7 Ranger, Chiron 8; jade wyrm) against the new Blue only (`experiments/v30/opp-blue/`: Azure Dragon 0 and Xuan Wu 1 in front, slot 2 empty; Tohka 4, alone in the middle row; Artemis 6, Scheherazade 7, Ophelia 8; the round v29 artifact loadout, Shield Resistance inlay and Xuan Wu's 6 PDef + 6 Crit Resist lines; Eye of Horus 11). 24 seeds x 2 sides = 48 battles per variant, Δ = paired change in Green's margin, ±1 SE; env `ba8f4c1aad0b` throughout. Blocks A-G on the PC (6,576 battles), then two stack batches in the cloud on the same seeds (`experiments/v30/stack/`, `stack2/`, 912 battles).

- **Base:** Green -0.79 (8% wins; fights 31 s). Kurumi deals 64% of Green's damage (89M) and is on the field 29 s; Tohka 57% of Blue's (124M), Blue's units alive at the end 92%.
- **Single changes that matter:** Ares for Arachne **+1.05 ±0.13** (to +0.26, 71% wins; the screen agrees, +0.91 ±0.04), Caesar to slot 2 (front bottom) **+0.96 ±0.13** (69%), Ares for Lilith +0.63, Caesar to slot 0 +0.62, Lilith's Overdrive first +0.35 ±0.13. Each one keeps Kurumi on the field 13-20 s longer and roughly doubles her damage (Ares: 208M, Caesar 2: 196M). Smaller: Hitomi for Arachne +0.27, Kurumi to slot 7 (= Artemis to 6, the same file) +0.27, Erato for Chiron +0.23, Kurumi on Scout +0.21, Saad for Lilith +0.18, Atanith for Chiron +0.16, Artemis's Overdrive first +0.15.
- **Nothing else moves this matchup.** Kurumi's relics and lines within ±0.08. Artifacts (35 variants): every drop and swap -0.14 to +0.02; most needed are Dreamcatcher and Sage's Stone (-0.14 dropped), then Cupid's Arrow and Golden Fleece; none of the six additions helps. The second defense inlay (6 options instead of Drain): -0.11 to -0.01. Overdrive order: only Lilith first and Artemis first help; Caesar's Overdrive never fires in these fights (off gives identical battles), and Kurumi's off changes nothing (+0.00 ±0.06).
- **Stacks:**

| Green version | Δ | Margin | Wins |
|---|---|---|---|
| **Caesar to slot 2 + Erato for Chiron** | **+1.38 ±0.11** | **+0.59** | **90%** |
| Ares + Spimo for Chiron | +1.28 ±0.10 | +0.50 | 85% |
| Ares + Atanith | +1.22 ±0.09 | +0.44 | 83% |
| Caesar to slot 2 + Atanith | +1.19 ±0.11 | +0.40 | 81% |
| Ares + Spimo + Lilith first | +1.17 ±0.10 | +0.38 | 85% |
| Ares alone | +1.05 ±0.13 | +0.26 | 71% |
| Caesar to slot 2 alone | +0.96 ±0.13 | +0.17 | 69% |
| Hitomi + Erato + Lilith first | +0.85 ±0.14 | +0.06 | 58% |
| Ares + Lilith first | +0.83 ±0.11 | +0.04 | 58% |
| Caesar 2 + Lilith first + Erato | +0.77 ±0.12 | -0.02 | 58% |
| Ares + Caesar 2 (+ Scout / Spimo / Atanith) | +0.65 to +0.82 | -0.14 to +0.04 | 46-56% |
| Caesar 2 + Lilith first | +0.60 ±0.14 | -0.18 | 46% |
| Caesar 2 + Hitomi | +0.13 ±0.11 | -0.66 | 15% |

- Two routes, each one big change plus a healer in Chiron's slot: Ares for Arachne, or Caesar to the empty front-bottom slot. The two big changes overlap (together worse than either alone), and Lilith's Overdrive first doesn't stack with either. The healer is what adds: Spimo, Atanith or Erato do little or nothing alone (-0.03 / +0.16 / +0.23) but +0.20 to +0.42 on top of either big change. Caesar 2 + Erato and Ares + Spimo are within noise of each other.
- Caesar 2 + Erato (all released on global, no Ares): Kurumi 50% of Green's damage and alive at the end 90%, Artemis 20%, Lilith and Arachne 12% each; the team takes 31M per fight instead of 58M.
- **Screen vs one at a time:** the screen found Ares and the Ares x Spimo pair, but its small effects didn't match (correlation 0.88 with Ares, 0.19 without): it rated the six artifact additions and Kurumi to slot 5 at +0.07 to +0.11, all slightly negative one at a time. Same lesson as round v27 block D.
- **Corrections (user, 2026-12-10):** Erato isn't on global, and Ares ran with his Noble Phantasm, which isn't either: the Erato rows and every Ares row overstate what a global player can field. What stands for global: Caesar to slot 2 + Atanith +1.19 (81% wins); Caesar to slot 2 alone +0.96. Ares needs a rerun without his NP. The user's view: like Venus / Hel for Blue, these are specific counters to a known lineup rather than general improvements.
- **Why Caesar in the front-bottom slot helps** (from the per-unit rows; cause not probed). With Caesar front middle, Green's middle and back units go down early: Artemis at 14 s, Chiron 14 s, Lilith 16 s, the wyrm 17 s, Arachne 18 s, all before Kurumi (29 s). With Caesar front bottom: Artemis 43 s, Lilith 42 s, Arachne 38 s, Chiron 32 s, the wyrm 45 s, Kurumi 49 s. Caesar himself takes about the same (47M vs 56M) and lasts longer (22 s vs 34 s), and Tohka deals less (124M vs 108M) although the fight is longer. So the move doesn't make Caesar tank more; it stops Blue's damage from reaching Green's centre and back early. In the base, Caesar, Arachne and Artemis stand in one lane (slots 1, 4, 7) facing Blue's Xuan Wu and Tohka in theirs (1, 4). Likely mechanism, untested: Tohka's area / multi-target skills (Halvanhelev hits up to 4) and her advance down the centre lane hit that whole column, and with the front middle empty she meets Green's front at an angle instead. Caesar to slot 0 (front top) does less (+0.62): Arachne and Lilith still fall at 21 s and 30 s. Ares in slot 4 works differently: he takes 108M himself (twice Caesar's), soaking Blue's damage in that lane.
- **Answer:** yes. Best found: Caesar (slot 2), Lilith (3), Arachne (4), Kurumi (6, Bow), Artemis (7, Ranger), Erato (8), +0.59 and 90% wins against the new Blue; Ares + Spimo (Caesar 1) is equal within noise. Damage carry Kurumi (50-52%); difference maker: Caesar's slot or Ares, whichever route (the largest single Δ in the screens). Matchups measured only vs this Blue. Not yet checked: fresh seeds, the rest of the global field, why Caesar's slot and Ares overlap (probably the lanes, as in Blue's formation; not probed), Overdrive order for the new versions.

## Round v28, core builds only: Kotori in the user's Otherworld (2026-12-10, cloud, 30M, global field; `experiments/v28/ow/`)

The overnight run didn't reach round v28, so its core block ran in the cloud: 8 Kotori builds in the user's Otherworld (Kotori, Asmodeus and Loki without their NPs, Faust, Spimo, Poseidon; nethercrypt wyrm) against the 6 global teams, both sides, 4 seeds = 48 battles each, `sim/kotori_probe.mjs` (XW carry still with its old defense aura; the fix was within noise for XW carry itself). Base = the common build (Guardian, HP armor, Flamelord's Sword, Spirit Turtle Talisman, Greathammer). Δ paired on the same battles, ±1 SE.

- **The team:** -0.38 (31% wins; fights 47 s). Beats Dark (+0.32) and Red (+0.10); loses to Blue (-0.27), XW carry (-0.59), Green (-0.86) and the global Otherworld (-0.97). Kotori deals 8-9% of its damage (10-13M per fight); damage carry not measured per unit here.
- **No build beats the common one.** User's build (Attack Speed armor, Meow-Meow Fist, Turtle Talisman, Martyr) -0.11 ±0.11; with Guardian -0.12 ±0.11; Fist + Martyr on HP armor +0.00 ±0.12; Attack Speed armor without the Fist -0.11 ±0.08; common + Martyr -0.04 ±0.10; common + Fist -0.04 ±0.11; site default (Templar, Elven Greatshield) -0.14 ±0.09.
- **Attack speed does raise Ignite, but the diamond shred stays small.** Ignites she applies per battle: 29 (common) -> 37 (user's) -> 40 (user's with Guardian), +8 ±4 / +11 ±3. Shred stacks per enemy hero: 4.2 -> 5.3 / 5.9 of 50, i.e. about -10% to -12% PDef / MDef on each enemy by the end. The Attack Speed armor and the Fist only pay together (Fist alone on HP armor +6, armor alone +2).
- **The cost is her survival.** Alive at the end: common 33%, user's 15%, Fist + Martyr on HP armor 27%; she is up until 39 s on the common build, 33 s on the user's. Regeneration Forms stay at 1.6-2.0 per battle whatever the build, so attack speed doesn't bring more rebirths, only more Ignites inside each Flame Shroud.
- **Martyr fires 2.4-2.7 times per battle** (each rebirth and the final death; -10% ATK on all enemies for 8 s each) and is worth -0.04 ±0.10 on the common build: no measurable gain.
- Answer so far: at 30M the fights end after about two rebirths, so the diamond shred never gets past about 6 of its 50 stacks; HP keeps her up longer, and nothing measured beats the common build. The best of the user's ideas is the Fist + Martyr on HP armor (equal to the common build, +6 Ignites); the user made it Kotori's default build for his teams, and the rest of round v28 uses it. Not yet run: the other subclasses and relics, the Azure Dragon / Gullveig flex, cross-faction, Overdrive order, higher tiers (longer fights should favour the shred).

## Stat priorities (per gear substat line)

- Kurumi (Sharpshooter): Bonus/Physical Damage > Crit > Attack Speed ~ ATK > Break > Haste > Crit Damage. Overdrive Damage, Defense Ignore (she's at the 40% cap) and Accuracy are near worthless.
- Kurumi (Scout): Crit first, then Bonus Damage, Haste ~ ATK, Break.
- Tohka: Bonus/Physical Damage > Defense Ignore > Overdrive Damage > ATK; Crit and Accuracy early, Haste and Crit Damage late. Attack Speed and Break do nothing.
- Crit Damage gear for Tohka only pays off past about 50 s, and only as a 2 Haste + 2 Crit Damage split.

## Defensive gear substats (round v11, 2026-12-06, 30M, real engine, corrected howlkins)

Question: which max-roll gear line adds the most survivability: HP% +6, PDef% +9, MDef% +9, Crit Resist +60 or Block +60? Method: every enemy hit in the 30M league (7 teams, both directions, 2 seeds, 84 battles) recomputed with one extra line on the target, using the attacker's and target's start-of-battle stats (`analysis/substat_factors.mjs`, `substat_ehp.mjs`, `substat_report.py`).

What one line does to the unit (engine, all 42 units):
- HP% +6 lands in pool 302 next to gear sets, gems, talents and Sisyphus Monolith, and other HP layers sit on top: **+1.7% to +2.3% Max HP**.
- PDef% / MDef% +9 land in pools 402 / 502 (units have about +10% there): **+2.8% to +5.1% Armor or Magic Resist**. Armor is far above the defense floor (K about 16k vs 0.2-0.8M), so damage falls almost in proportion.
- Crit Resist +60 (pool A): -4 points of enemy crit chance per line. Damage dealers have 118-148 Crit Resist, guardians and priests 406-506, attackers about 550-1,440 Crit, so no one is near the 1,500 cap.
- Block +60 (pool A): only works above the attacker's Break: 30 for guardians, priests and assassins, 174 for archers and mages, 410 for warriors (howlkins, see mechanics-notes). Damage dealers have 30 Block, so a line only blocks guardians, priests and assassins; guardians and priests (318-433 Block) block everyone but warriors.

Incoming damage at 30M: about 55% physical (incl. physical Overdrive), 27% magic, 17% true (true ignores Armor, Crit Resist and Block; only HP helps).

Effective HP per max line (averaged weighted by damage taken / HP):

| Unit group | HP% | PDef% | MDef% | Crit Resist | Block |
|---|---|---|---|---|---|
| Damage dealers (assassins, warriors, archers, mages; 23 units) | +1.9% | **+2.2%** | +1.1% | +1.3% | +0.5% |
| Guardians and priests (19 units) | +1.9% | **+2.3%** | +1.1% | +1.5% | +0.9% |

- PDef and HP are close: PDef is first for 25 of 42 units, HP for 16 (units taking a lot of magic or true damage: Spimo, Hypnos, Xuan Wu and Ophelia in Blue Tohka, Urd, Kurumi, Artemis in Claude's Reflect and Green Kurumi, Venus, Morgana, Chiron, Aibell), MDef for one (Gaia in Claude's Reflect, 39% magic). Crit Resist is third for most units and worth about 60-70% of a PDef line; Block is last except on some tanks against non-warrior teams (Venus, Prometheus +1.3-1.4%).
- Before the howlkin fix the same analysis said PDef +3.0, HP +2.2, Crit Resist 0 on supports (capped), Block ~0. The A/B battles from that run (`results/v11-substats-30m-premaster.jsonl`) used the inflated howlkins and are superseded; rerun queued in `experiments/overnight-plan.txt`.
- League with the corrected tier (2 seeds, 84 battles, no time-outs, fights 13-88 s): Claude's Reflect +0.78 (75% attack / 92% hold), improved Otherworld +0.69 (83% / 100%), Dark Gaia +0.30, Blue Tohka -0.36, Green Kurumi -0.37, Red -0.40, Light Zeus -0.64 (`results/league-30m-howlkinfix.jsonl`). The order is about the same as before the fix, so the inflated howlkins don't explain Light Zeus's weakness or the strength of the heal-heavy Otherworld teams; Zeus now crits about 60-70% of the time against supports and Light still loses.
- League rerun with the calibrated tier (oath promotions 0, Oath Values, Artemis on Ranger; 2 seeds, 84 battles, 2 time-outs, fights 35 s on average; `results/league-30m-cal.jsonl`): Claude's Reflect +0.92 (100% attack / 100% hold), improved Otherworld +0.59, Dark Gaia +0.27, Blue Tohka -0.26, Red -0.37, Green Kurumi -0.57, Light Zeus -0.59. Same order as before except Green and Red trading places; every team moved by 0.20 or less, about one standard error at 24 battles per team. 11 of 84 battles changed winner. The two pairings that swung: Claude's Reflect vs improved Otherworld +0.16 -> +0.86 and Blue Tohka vs Green Kurumi -0.21 -> +0.53 (4 battles each, not confirmed).
- Not counted: HP also scales heals and shields that are a % of Max HP, and loses value against %-of-current-HP damage (capped by ATK). In-battle Crit B buffs and Crit Resist B debuffs move crit chances but not the per-line step.

## Round v31 results: the user's global Otherworld vs the optimized global field (2026-12-10, user's PC)

Run on the PC the night of 2026-12-09/10; complete (screens 2,904 battles each, anchor 192). Rows: `results/v31-*.jsonl.gz`. Field: `experiments/v31/field/` (best measured version of each global team).

| Team | Units (wyrm) | Margin (96) | Win % | Carry (damage share) | Difference maker | Best / worst matchup |
|---|---|---|---|---|---|---|
| User's Otherworld, Poseidon | Kotori (Martyr, HP armor, Meow-Meow Fist, Greathammer), Asmodeus, Faust, Spimo, Poseidon, Loki (nethercrypt) | -0.50 | 24 | Loki 34% (Spimo 20%, Faust 18%) | no unit swap measured; the largest measured lever is Summoning March (-0.27 if replaced); judgment: Loki | Dark +0.31, XW -0.06 / field Otherworld -0.99, Green -0.82, Blue -0.76 |
| User's Otherworld, Gullveig | same with Gullveig for Poseidon | -0.64 | 18 | Loki 38% (Faust 16%, Spimo 15%) | as above | Dark +0.28 / field Otherworld -0.98, Blue -0.89, Green -0.89, XW -0.66 |

- Poseidon is the better flex (+0.13, almost all of it against XW carry: -0.06 vs -0.66). Gullveig deals 2% of the team's damage.
- The field's own Otherworld (Salome, Asmodeus, Urd, Spimo, Venus, Loki) beats the user's version almost every time (-0.98): the units that differ, Kotori / Faust / Poseidon for Salome / Urd / Venus, cost far more than any build change. Round v28 had the user's team at -0.38 against the plain global field; against the optimized field it is -0.50.
- **Screens** (`analysis/screen_fit.py ... --pairs 8`; ±0.02-0.05 per option). Settled (both screens, |t| > 2.5 where marked):
  - keep Summoning March: Graveyard Guardian -0.275 / -0.273 (t -14 / -16);
  - keep the Reflect Aura host: Drain host -0.13 / -0.06, Physical Resistance or Magic Block hosts -0.04 to -0.17;
  - Kotori's Overdrive first -0.11 / -0.07 (t -3.4 / -2.6); Loki's first -0.06 / -0.05;
  - Cupid's Arrow stays (Orpheus -0.02 / -0.03, Codex -0.04 / -0.03).
- Small leads (+0.03 to +0.09, each the best of about 50 options, so inflated): Kotori on Guardian +0.091 / +0.035; Faust on Attack Speed armor +0.018 / +0.087 or Haste +0.028 / +0.046; Loki on Crit Damage armor +0.034 / +0.038 (the user's question: same in both screens, small), Attack armor +0.027 / +0.046; Dreamcatcher for Sea God's Trident +0.044 / +0.010; Spimo's Overdrive first +0.041 / +0.001; Faust on Elementalist +0.048 / -0.030 and Loki on Last Whisper + Seal -0.024 / +0.053 flip sign between screens (noise). Round v32 confirms them one at a time.
- Interaction terms that came out significant all involve an option that is bad alone (the Drain hosts, Kotori first, Graveyard Guardian), so none changes a pick.

## Round v28 block B results: Kotori cross-faction in five global teams (2026-12-10, user's PC)

`sim/kotori_probe.mjs`, 40 battles per variant vs `teams-global/`, Δ against an exact copy of each team on the same battles (±0.10-0.15 is noise). Common = Guardian, HP armor, Flamelord's Sword, Turtle Talisman, Greathammer; default = the user's build (HP armor, Meow-Meow Fist, Turtle Talisman, Martyr, Greathammer). Rows: `results/v28-cross.jsonl.gz`.

| Host (Kotori replaces) | Base | Common | User's build |
|---|---|---|---|
| Red (Salome) | -0.39 | +0.22 | **+0.28** (43% wins vs 20%) |
| Blue (Xuan Wu) | +0.16 | -0.01 | +0.01 |
| Green (Caesar) | +0.51 | -0.05 | -0.03 |
| Dark (Pompey) | -0.35 | -0.09 | -0.21 |
| Otherworld (Salome) | +0.58 | -0.16 | -0.25 |

- Kotori is a real upgrade only for Red (Salome's slot), where the user's build beats the common one; she is neutral in Blue and Green and costs Dark and Otherworld. She applies 22-39 Ignites per battle and reaches 3-5 shred stacks per enemy hero, far below the 50-stack cap, so most of her diamond talent's value goes unused at these fight lengths (27-51 s). Lead for Red; fresh seeds below.

**Detail and fresh seeds** (2026-12-10, `python3 -I experiments/v28/cross_report.py results/v28-cross.jsonl`; fresh seeds 4-11 in the cloud, 80 battles per version, `results/v28-cross-red-fresh.jsonl.gz`; the cloud reproduced the PC's seed-0 Red battles 30 of 30).

| Red version (Saad, Salome or Kotori, Poseidon (no NP), Aibell, Hera, Morgana; blazing) | Seeds 0-3 (PC, 40) | Fresh seeds 4-11 (80) | All 12 seeds (120) | Wins | Fight length |
|---|---|---|---|---|---|
| Base (Salome) | -0.39 | -0.30 | -0.33 | 28% | 34 s |
| Kotori, common build | +0.22 ±0.11 | **+0.08 ±0.07** | +0.13 ±0.06 | 35% | 41 s |
| Kotori, user's build | +0.28 ±0.12 | **+0.09 ±0.08** | +0.15 ±0.07 | 41% | 47 s |

- **The Red lead shrank to about a third on fresh seeds** (winner's curse, as with Tohka and Catherine): +0.09 ±0.08 for the user's build, not past chance. Over all 12 seeds it is +0.15 ±0.07, about 2 SE. Not a reason to change Red's field file; a small plausible gain at most.
- On the first seeds the whole gain was on defense (+0.45 defending, +0.11 attacking: longer fights and time-outs favour the defender). On the fresh seeds it was the other way round (+0.18 attacking, -0.01 defending), so that split was chance too.
- How Kotori changes Red (12 seeds, user's build): she takes 90M per battle where Salome took 35M, is alive at the end in 36% (Salome 30%) and falls at 28 s (23 s); 1.8 rebirths, 36 Ignites, 5.0 shred stacks per enemy hero (max 16), 2.4 Martyr triggers. Red's damage +16% (140M -> 163M), mostly Saad (17M -> 27M) and Aibell (77M -> 80M); the enemy loses 3.5 units per battle instead of 2.6 but also deals more (168M -> 229M, most of it into Kotori's extra lives). Fights run 13 s longer. Damage carry: Aibell, 49-55% of Red's damage either way. By opponent (12 seeds, 24 battles a cell, about ±0.15): Blue -0.42 -> -0.08, Otherworld -0.67 -> -0.24, XW carry -0.42 -> -0.17, Dark +0.36 -> +0.26, Green -0.51 -> -0.68. Best matchup Dark, worst Green.
- The other hosts (seeds 0-3): Kotori replaces a tank that matters more. In Otherworld (-0.25) she replaces Salome, a taunt tank (likely the loss; not isolated), and its fights stay short (27-29 s, too short for her rebirths: 0.9 per battle). In Dark (-0.21) she soaks 129M yet the team deals less (159M -> 132M) and the enemy heals more. Blue (+0.01) and Green (-0.03) are unchanged; their carries (Tohka 56-60%, Kurumi 60-68%) are unaffected.
- Answer: Kotori is a neutral-to-small tank swap across the global field. Her diamond shred never gets past about 5 of 50 stacks at 30M fight lengths, in any host.

## Round v33 (cloud check): the user's optimized global Otherworld, and Lupin in it (2026-12-10)

`experiments/v33/`, against the v31 field (Ares without his NP) at 30M; paired differences on the same battles. Rows: `results/v33-lupin.jsonl.gz`.

| Team (Poseidon version) | Units | Margin, seeds 0-7 (96) | Wins | Fresh seeds 4-7 vs base | Carry |
|---|---|---|---|---|---|
| Base | Kotori (Martyr), Asmodeus, Faust (Astrologer), Spimo, Poseidon, Loki; nethercrypt, Sea God's Trident | -0.45 | 27% | | Loki 34% |
| Optimized | Kotori on Guardian, Faust on Elementalist, Dreamcatcher for the Trident, Spimo's Overdrive first | -0.36 | 32% | +0.09 ±0.09 | Loki 33% |
| Optimized + **Lupin for Poseidon** | Kotori, Asmodeus, Faust, Spimo, Lupin, Loki | **-0.19** | **44%** | +0.28 ±0.10 (+0.19 ±0.09 over optimized) | Loki 27%, Lupin 13% |

- The screen's four leaders together are worth about +0.09 (±0.06 over 96 battles), less than half of what the screen's estimates summed to (+0.22): the expected winner's curse.
- Lupin for Poseidon is the change: +0.16 ±0.10 over the optimized team on seeds 0-3 and +0.19 ±0.09 on fresh seeds 4-7 (+0.17 ±0.07 over all 96). It helps in every matchup but Green: Blue -0.52 -> -0.38, Dark +0.58 -> +0.71, Red -0.54 -> -0.33, XW +0.24 -> +0.64, field Otherworld -0.99 -> -0.89, Green -0.94 -> -0.88 (base -0.75). Poseidon dealt 4% of the team's damage; Lupin deals 13%. Why (judgment, not measured here): his talent opener dispels the enemy's start-of-battle buffs at 320 ms and gives allies +20% ATK / AS for 8 s (mechanics-notes).
- Lupin for Loki: -0.09 ±0.10 vs optimized (Loki stays the carry); Lupin for Faust: +0.02 ±0.09 (no change). Seeds 0-3 only.
- Even the Lupin version loses to Blue, Green, Red and the field's Otherworld; it wins against Dark and XW carry.

## Round v32 results: round v31's leads one at a time (2026-12-11, user's PC)

Each lead alone on the v31 base, 8 seeds against the v31 field (Ares without his NP), Δ against the base on the same 96 battles. Rows: `results/v32-confirm-*.jsonl.gz`.

| Change | Poseidon version | Gullveig version | Screen estimates (P / G) |
|---|---|---|---|
| Dreamcatcher for Sea God's Trident | +0.087 ±0.058 | | +0.044 / +0.010 |
| Faust on Elementalist | +0.063 ±0.043 | | +0.048 / -0.030 |
| Loki on Crit Damage armor | +0.046 ±0.057 | +0.052 ±0.044 | +0.034 / +0.038 |
| Faust on Attack Speed armor | +0.015 ±0.061 | +0.117 ±0.060 | +0.018 / +0.087 |
| Loki on Last Whisper + Dragonblood Seal | | +0.072 ±0.045 | -0.024 / +0.053 |
| Loki on Attack armor | | +0.030 ±0.049 | +0.027 / +0.046 |
| Spimo's Overdrive first | +0.031 ±0.056 | | +0.041 / +0.001 |
| Kotori on Guardian | -0.006 ±0.050 | +0.021 ±0.043 | +0.091 / +0.035 |
| Kotori on Avenger | -0.025 ±0.054 | | +0.061 / +0.007 |
| Shield Resistance inlay | | +0.019 ±0.054 | +0.018 / +0.038 |
| Leaders together | +0.089 ±0.060 | +0.165 ±0.056 | |

- Kept: Loki on Crit Damage armor (+0.05 in both versions, pooled about +0.05 ±0.035), Dreamcatcher for the Trident, Faust on Elementalist. Faust on Attack Speed armor is +0.12 with Gullveig but +0.02 with Poseidon; Loki's Last Whisper + Seal only measured with Gullveig.
- Gone: Kotori on Guardian (the Poseidon screen's top lead, +0.09) is 0 on new battles, the clearest winner's curse of the round; keep her on Martyr. Avenger too.

## Round v34 results: TW units for the user's Otherworld; Green Kurumi vs Dark in the user's account (2026-12-11)

User's PC (6,508 battles in 45 minutes after the self-test: about 144 battles a minute with the full-cores default) plus a cloud fresh-seed rerun of the swap leaders (seeds 2-3, 416 battles). Rows: `results/v34-*.jsonl.gz`.

**A. Swaps in the user's Otherworld** (base: Kotori (Martyr in this file: Guardian), Asmodeus, Faust (Elementalist), Spimo, Lupin, Loki; nethercrypt). Screen: 2 seeds against the global field (24 battles) and the TW field (28), Δ against the base on the same battles; leaders rerun on seeds 2-3.

| Swap | Global screen | Global fresh | Global, 4 seeds | TW field, 4 seeds |
|---|---|---|---|---|
| **Hera for Loki** (TW; global 2027-02-04) | +0.50 | +0.35 ±0.16 | **+0.42 ±0.10** | +0.05 ±0.04 |
| **Hera for Asmodeus** | +0.20 | +0.31 ±0.14 | **+0.25 ±0.07** | +0.00 ±0.03 |
| Catherine (Yekaterina, 2027-01-14) for Loki | +0.37 | +0.15 ±0.18 | +0.26 ±0.13 | +0.03 ±0.05 |
| Hera for Faust | +0.36 | -0.03 ±0.20 | +0.17 ±0.14 | +0.01 ±0.04 |
| Drake for Kotori (TW-only) | +0.30 | -0.12 ±0.11 | +0.09 ±0.08 | +0.03 ±0.04 |
| Urd for Asmodeus (yardstick) | +0.58 | +0.30 ±0.15 | **+0.44 ±0.10** | **+0.18 ±0.06** |
| Urd for Loki (yardstick) | +0.41 | +0.02 ±0.15 | +0.22 ±0.10 | **+0.29 ±0.08** |

- Base: -0.23 against the global field (4 seeds), -0.82 against the TW field.
- **Hera** is the TW unit to watch: in Loki's slot she becomes the carry (29% of the damage; Faust 20%, Lupin 16%) and the team lives longer (54-62% of units alive vs 27-38%). The gain is almost all against Blue (-0.73 -> +0.83), Red (-0.42 -> +0.31) and XW; Green and the field Otherworld still win. Against the TW field she adds little (+0.05). She has no Noble Phantasm in the data (of the TW candidates only Catherine has one), so the gain doesn't hang on an NP reaching global.
- **Urd** (global yardstick; not owned) is the best single unit in the screen and the only one that also helps against the TW field (+0.18 to +0.29). dtwiki marks Urd not-global; the repo treats her as global (she's in the global field's Otherworld): to check with the user.
- Settled from the screen (2 seeds, both fields): never replace Spimo (every swap -0.05 to -0.73); Galahad, Zeus and D'Artagnan make the team worse in every slot; Hercules and Erato are neutral at best; Salome only works in Kotori's slot (+0.15, small).
- Screen, not rerun: Venus for Loki (+0.39 global, -0.06 TW), Venus for Asmodeus (+0.31 / -0.03), Urd in other slots (+0.17 to +0.32 global).

**B. Account plans** (8 seeds against the global field, Blue skips its mirror; 4 against the TW field). Margins without the Blue opponent so every team faces the same five; paired Δ on the same battles.

| Team | Units | Global | TW field | Carry |
|---|---|---|---|---|
| Blue Tohka | Tohka (slot 4), Xuan Wu, Azure Dragon (slot 0), Artemis, Scheherazade, Ophelia; nymph | +0.34 | -0.63 | Tohka 52%, Artemis 23% |
| Blue, Crassus for Artemis | | -0.05 (Δ -0.39 ±0.08) | -0.83 (Δ -0.20) | Tohka 64% |
| Dark (user, now) | Pompey, Crassus, Arachne, Lilith, Atanith, Poseidon; shadowbane | **-0.70** (8% wins) | -0.93 | Crassus 26%, Lilith 23% |
| Dark with Gaia + Hypnos | Gaia, Crassus, Arachne, Lilith, Hypnos, Poseidon | **+0.23** (Δ +1.05 ±0.08) | -0.70 (Δ +0.23) | Crassus 25%, Lilith 24% |
| Green Kurumi + Artemis | Pompey, Lilith, Arachne, Kurumi, Artemis, Chiron; jade | +0.15 (vs Dark now +0.74 ±0.06) | -0.65 | Kurumi 70% |
| **Green Kurumi + Poseidon** | Pompey, Lilith, Arachne, Kurumi, Poseidon, Chiron | **+0.05** (vs Dark now **+0.65 ±0.06**, vs Dark future -0.40 ±0.10) | -0.71 (vs future Dark -0.01 ±0.08) | Kurumi 76% |
| Green + Atanith / + Crassus | | -0.20 / -0.23 | -0.76 / -0.70 | Kurumi 78-81% |
| Otherworld (Lupin) | v33 / v34 base | -0.15 | -0.82 | Loki 29% |

- **The user's Dark is the account's weak team** (-0.70, every unit dead in 92% of fights; Pompey is alive at the end of 6%). Gaia and Hypnos are what fix it (+1.05).
- **Green Kurumi in Dark's place, Artemis staying in Blue**: +0.65 for the account against the global field now. Once Gaia and Hypnos are out, the Dark is 0.40 better against the global field, and the two are even against the TW field (-0.01 ±0.08), so Kurumi doesn't age worse than that Dark against TW-strength teams in these tests.
- **Artemis belongs in Blue**: she's worth +0.39 to Blue (Crassus is the best stand-in) and +0.10 to Green (Poseidon the best stand-in).
- Account sums (Blue + third team + Otherworld, global field): current plan -0.52; with Kurumi (Poseidon) +0.23; with Gaia and Hypnos +0.41.
- Green's Pompey is alive at the end of 3% of fights: the tank slot is Green's weak point without Caesar. Overdrive orders of the new Green and of the user's Dark weren't screened.

## Round v36 results: Tohka, Green and Hera on the 2026-12-11 site data (2026-12-12, user's PC + cloud references)

Question (user): rerun the Tohka results the site update could move (Twin Slash -40 flat -> -40% armor, barrier fields centred on ally heroes only, saves not on the wyrm; Hera's faction cleanse; Xuan Wu's undispellable stacks; Hypnos's lighter Dream). 1,872 battles on the PC (15 minutes, 125 a minute; the TW league ran at about 84 a minute), plus the same commands on the old data (2026-11-28 files, main's code before #46) in the cloud on the same seeds, so every comparison below is paired. 30M. Files: `results/v36-*` (new), `results/v36-old-*` (old), `results/v35-tw-league*` (old TW); scripts `experiments/v36/analysis/` (`cmp.py` leagues, `cmpc.py` compares, `units.py` per-unit damage, `bw.py` best / worst, `tprobe.mjs` Tohka's buffs).

**Global league, `teams-global`, 12 seeds (A1).** 89 of 360 battles identical. Team margins old -> new (paired diff ± SE): Green Kurumi +0.54 -> +0.62 (+0.08 ±0.04), Otherworld +0.57 -> +0.57, Blue Tohka +0.12 -> +0.10 (-0.02 ±0.06), Red -0.33 -> -0.38 (-0.05 ±0.04), Dark -0.44 -> -0.41 (+0.03 ±0.02), XW carry -0.46 -> -0.49 (-0.04 ±0.03). Blue's total barely moved, but it is two moves that cancel: **Blue attacking Green -0.45 ±0.29 (8 -> 3 wins of 12)** and Green attacking Blue +0.17 ±0.11 (so Blue vs Green -0.31 ±0.15 over both sides), against Blue vs XW carry +0.23 ±0.14 (both sides). Tohka's damage in this Blue (Tohka slot 0): 115M -> 103M per battle (-10%), against Green 151M -> 112M (-25%), she falls at 32.7 s instead of 35.8 s; Green's Artemis deals +37% and Arachne +94% against her, and lives longer. Share of Blue's damage: Tohka 55% -> 51%, Artemis 28% -> 29%, Xuan Wu 11% -> 12%.

**Why (cloud checks).** Probe (`tprobe.mjs`, Blue vs Green, 6 seeds both ways, old / new data): blessings on Tohka 7.9 / 7.9 per battle, barrier buffs on her 4.4 / 4.3, Awakening 21.4 / 19.4; **Twin Slash's -40% armor lands on only about 2 enemies per battle** (2.25 / 2.0), so the shred is a small effect in these fights. The 8-seed revert runs of 2026-12-11 (`results/site-update-blue-green-revert-*`) put the loss on the barrier placement: with ASkillFactor 46145202 reverted to select 93, Tohka's damage when Blue attacks Green is 148M instead of 108M and Green's Artemis 7M instead of 20M (the projectile-destroying field now sits on ally heroes, not where it used to stop Green's shots). Reverting the shred, the saves limit, Xuan Wu's stacks or Kurumi's tag swap doesn't bring her damage back. Not settled at 8 seeds; consistent with everything above.

**Optimized global field, `experiments/v31/field`, 12 seeds (A2).** 90 of 360 identical. No team moved: Otherworld +0.59 -> +0.58, Blue (slot 4, loadout) +0.32 -> +0.29 (-0.03 ±0.05), Green +0.29 -> +0.29, Red +0.19 -> -0.18 (+0.01), Dark -0.43, XW -0.58 -> -0.56. The optimized Blue vs Green is unchanged (Blue attacking -0.41 -> -0.34, Green attacking -0.27 -> -0.26): the barrier change costs the slot-0 Blue, not the slot-4 one. Blue-opt loses ground to Red (-0.36 ±0.15 attacking, -0.21 ±0.13 defending) and gains on Otherworld (+0.23 ±0.14 attacking). Tohka's damage in Blue-opt 124M -> 117M (-6%); against Green-opt 141M -> 112M (-21%) but the margin held.

**Blue's slot-4 lead vs `teams-global`, 12 seeds (C1).** Old +0.50 -> new +0.51 (78% wins both); field Blue +0.12 -> +0.10. Lead minus field on the same seeds: +0.38 ±0.06 (old) / +0.41 ±0.06 (new). Per opponent (new): Dark +0.97, XW +0.93, Green +0.79 (unchanged, ±0.11), Red +0.65, Otherworld -0.79. The findings' earlier "+0.19 vs the field" (round v29 follow-up) predates later setup changes; on the current setup the lead is +0.5 on both data versions. Tohka in the lead: 122M -> 118M per battle, against Green 126M -> 127M.

**Green's counters to the lead Blue, 24 seeds (C2).** Base -0.79 -> -0.83 (-0.04 ±0.08); Caesar to slot 2 + Atanith **+0.40 -> +0.13 (-0.27 ±0.13)**, 81% -> 65% wins; Caesar 2 + Hitomi -0.66 -> -0.74. The counter still beats the lead Blue, by less.

**TW league with Tohka, `teams-tw-field`, 8 seeds (B), vs round v35's league (old data, same seeds).** 2 of 336 identical. Blue (Tohka, Drake, Artemis, Gaia, Hypnos, Honoka) +0.67 -> +0.54 (-0.12 ±0.08); Claude's Reflect (gaia-hypnos) +0.52 -> +0.46 (-0.06 ±0.06); Dark +0.37 -> +0.45 (+0.08 ±0.08); Otherworld +0.11 -> +0.13; Green -0.30 -> -0.42 (-0.12 ±0.06); Light -0.59 -> -0.49 (+0.11 ±0.05); Red -0.77 -> -0.68 (+0.09 ±0.04, Morgana's NP and Hera's cleanse; Hera +26%, Lupin +27% damage). Biggest single move: **Blue attacking Dark -0.95 ±0.35 (6 -> 3 wins of 8)**; Light attacking Green +0.63 ±0.23. Tohka's damage in TW didn't fall: Blue +1%, Dark +10%, Light +6%. Hypnos's lighter Dream shows only as Claude's Reflect -0.06 (not significant).

**Hera leads in the user's Otherworld vs the optimized global field, 12 seeds (D).** 169 of 432 identical. Hera for Loki +0.19 -> +0.18 (over base +0.38 ±0.05 -> +0.43 ±0.06), Hera for Asmodeus +0.02 -> +0.01 (+0.22 -> +0.25 over base); the base fell -0.19 -> -0.25 (-0.05 ±0.02), all of it against Blue-opt (-0.28 ±0.09). Hera's new faction cleanse changes nothing measurable here (Hera's damage +1%).

**Lessons.** A data update can leave a team's total unchanged while moving single matchups a lot (Blue vs Green -0.31, Blue vs XW +0.23): read the matchup table, not only the total. A formation change can switch a mechanic change on or off (the barrier placement costs the slot-0 Blue, not the slot-4 one). Same-seed old-data runs make data changes measurable at small seed counts (the identical battles show which matchups the change doesn't touch).

## Round v37 (cloud check): Xuan Wu's tankiest relic (2026-12-12)

See `experiments/v37/README.md` for the full table. Dwarven Warhammer (Block +400) is tankiest: -10.9% damage taken per second alive, +1.9 s ±1.0 alive overall and +7.5 s ±3.8 against Otherworld (where she dies in almost every fight), over the site default Dwarven Codex, 18 seeds against `teams-global` in the user's Blue Tohka. Elven Greatshield is close (-10.7%, +5.6 s against Otherworld), Star Crystal Greatsword third. The team's margin moves by no more than ±0.04 with any relic.

## Round v35 results: the user's future teams against the TW field (2026-12-12, user's PC)

`experiments/v35/`, 30M, **on the 2026-11-28 site data** (rows `env` ba8f4c1aad0b; the PC ran it a few hours before the 2026-12-11 update reached it). Round v36 reran the TW league and the Otherworld's Hera leads on the new data: TW league Blue +0.54, Claude's Reflect +0.46, Dark +0.45, Otherworld +0.13, Green -0.42, Light -0.49, Red -0.68; the user's Otherworld base -0.19 -> -0.25 against the global field (all of it against Blue), Hera for Loki +0.43 over it. The update changed none of the Otherworld's units or Asmodeus's / Loki's NPs, so the NP gains below are expected to carry over; not rerun. Against the TW field (`teams-tw-field`, with Tohka) 12 seeds (168 battles per team); against the v31 global field 8 seeds (96; Blue skips its mirror); the TW field's own league 8 seeds. Δ = paired, same battles. Rows: `results/v35-*.jsonl.gz`. Pace: 1,680 TW-field battles in 15.7 minutes (107 a minute), 944 global-field battles in 8.1 minutes (117 a minute).

**The user's Otherworld** (Kotori, Asmodeus, Faust, Spimo, Lupin, Loki; nethercrypt):

| Version | Global field | Δ | TW field | Δ | Carry (global) |
|---|---|---|---|---|---|
| Today (no Asmodeus / Loki NP) | -0.19 (44% wins) | | -0.81 (11%) | | Loki 29% |
| Asmodeus's NP | +0.03 (54%) | +0.21 ±0.06 | -0.78 | +0.03 ±0.01 | Loki 25% |
| Loki's NP | +0.04 (60%) | +0.23 ±0.06 | -0.78 | +0.02 ±0.01 | Loki 39% |
| **Both NPs** | **+0.20 (66%)** | **+0.38 ±0.06** | **-0.76 (14%)** | +0.04 ±0.02 | Loki 39% |
| Hera for Loki | +0.18 (65%) | +0.37 ±0.07 | -0.75 | +0.05 ±0.03 | Hera 31% |
| Hera for Loki + Asmodeus's NP | +0.19 (65%) | +0.37 ±0.06 | -0.77 | +0.04 ±0.03 | Hera 31% |

- The two NPs add up (+0.21 and +0.23 alone, +0.38 together) against the global field. With both, the team wins 66%: best against XW (+0.83), Dark (+0.82) and Blue (+0.77, from -0.38); even with Red (-0.03); still loses to Green (-0.49) and the field Otherworld (-0.73). More of the team survives (39-65% alive vs 13-41%), Loki's share rises from 29% to 39%.
- Hera for Loki is worth exactly as much as both NPs (+0.01 ±0.05 between them). Asmodeus's NP adds nothing once Hera replaces Loki (+0.00), so it pays off through Loki.
- Against the TW field every version loses almost everything (11-14% wins): it beats only Red (+0.18 today, +0.48 with both NPs) and loses -0.89 to -1.00 to Blue, Dark, Claude's Reflect, Light and the TW Otherworld. The NPs move it by +0.04.

**The rest of the account against the TW field**: Blue Tohka -0.61 (beats Light +0.17 and Red +0.13), Dark with Gaia + Hypnos -0.65 (even with Red), Green Kurumi -0.72, the user's Dark today -0.94 (no wins). Against the global field the numbers match round v34 (Blue +0.34, Dark future +0.31, Green -0.10, Dark today -0.74).

**TW field league** (old data; first since Claude's Reflect and TW Blue moved to legal slots; margin over the other six, win %; superseded by round v36's rerun on the new data, above):

| Team | Units | Margin | Wins |
|---|---|---|---|
| Blue (Tohka for Urd) | Gaia, Drake, Artemis, Hypnos, Honoka, Tohka | +0.67 | 84% |
| Claude's Reflect (Drake slot 3, Hypnos slot 7) | Gaia, Hypnos, Urd, Artemis, Drake, Spimo | +0.52 | 80% |
| Dark (Tohka for Arachne) | | +0.37 | 69% |
| Otherworld (Loki) | | +0.11 | 58% |
| Green (Tohka for Caesar) | | -0.30 | 40% |
| Light (Tohka for Vivian) | | -0.59 | 18% |
| Red | | -0.77 | 1% |

- On the old data Blue topped the TW field ahead of Claude's Reflect (round v25: Claude's Reflect +0.60, Blue +0.66 with Tohka, about even); on the new data (v36) Blue +0.54, Claude's Reflect +0.46 and Dark +0.45 are close. Units, carries and difference makers for this table weren't measured here (league rows don't keep per-unit damage); see round v25.
- On this scale the user's teams sit at the bottom: the Otherworld with both NPs (-0.76 against all seven) is level with TW Red (-0.77 against the other six), the best of them (Blue Tohka, -0.61) next to TW Light (-0.59).

## Round v38 (cloud check): Green Kurumi for the Dark with a Red 1 Kurumi, green vs dark wyrm (2026-12-12)

Full table in `experiments/v38/README.md`. The user's Green Kurumi alternative with Kurumi at Red 1 on the jade wyrm: -0.33 (35% wins) against `teams-global`, +0.24 ±0.06 over the user's Dark on the same battles (the Diamond version is +0.61). Red 1 costs 0.38 ±0.05 (Kurumi 122M -> 73M per battle). On the shadowbane wyrm with the Dark's wyrmspells the same team is -0.52, +0.04 ±0.04 over the Dark: the jade wyrm is worth +0.19 ±0.05 (Kurumi 45M per battle without Wild Advance), better against every opponent but XW carry.

## Round v39 results: TW swaps for the user's Dark; loadout screens for the Dark and the Otherworld (2026-12-12, user's PC)

2026-12-11 site data (env 788f90ecb393), 30M, 2 seeds per team (screens, first pass): leads go to round v40 on fresh seeds. **Ran with Crassus's and Lilith's NPs on**, which the user says aren't on global (2026-12-12); round v40 rechecks the leads without them. 11,580 battles in 73 minutes after the self-test (about 159 a minute; 95-247 by block, short fights fastest). Rows: `results/v39-*.jsonl.gz`.

**A. TW swaps into the user's Dark** (Δ paired against each base on the same battles; 24 global-field battles, 28 TW-field battles per swap):

| Base | Units | Global field | TW field | Carry | Best / worst (global) |
|---|---|---|---|---|---|
| Dark today | Pompey, Crassus, Arachne, Lilith, Atanith, Poseidon; shadowbane | -0.70 | -0.96 | Crassus 24%, Lilith 22%, Arachne 22% | XW +0.33 / Otherworld -0.98 |
| Dark with Gaia + Hypnos | Gaia, Crassus, Arachne, Lilith, Hypnos, Poseidon | +0.50 | -0.50 | Lilith 25%, Crassus 23% | Blue +1.00, XW +0.96, Red +0.87 / Otherworld -0.23, Green -0.11 |

- Today's Dark: **Gaia for Pompey +0.54 ±0.15** (the planned upgrade, and the biggest single swap; team survival 8% -> 38-42% of units alive), Hypnos for Atanith +0.27 ±0.12; Gaia or Hypnos also help in Crassus's or Lilith's slot (+0.27 to +0.35). Other TW units mostly in Crassus's slot: Urd +0.15, Drake +0.15, Hercules +0.14, Hera +0.09. Against the TW field nothing moves it (-0.96, it loses everything).
- With Gaia + Hypnos: **Crassus's slot is the only one worth replacing**: Urd +0.23 ±0.13 (TW +0.14), Catherine +0.20 ±0.16, D'Artagnan +0.17 ±0.19, Drake +0.16 ±0.20 (TW +0.16; Drake then deals 49% of the team's damage). Every swap for Gaia, Hypnos, Lilith or Poseidon loses against the global field (Gaia or Hypnos out: -0.43 to -1.15). Hera for Crassus +0.16 global but -0.31 TW.
- Worst: D'Artagnan or Zeus for Arachne or Atanith (-0.20 to -0.25).

**B. Dark loadout screen** (120 combinations + base, global field; base -0.70; main effects ±0.02):
- Leads (t >= 2): Sealed Magic Bottle for Eye of Horus +0.058, Reflect host with Shield Resistance as its second inlay +0.051, Dreamcatcher for Sea God's Trident +0.045, Sage's Stone for Solomon's Ring +0.036.
- Settled (t <= -2.5): keep Necromancer's Codex (Vajra -0.050, Cupid's Arrow -0.044), keep Solomon's Ring over Aladdin's Lamp (-0.046), not the Magic Block host (-0.057), not Pompey or Poseidon first in the Overdrive order (-0.070 each; Atanith first -0.046).
- Roars and specials: no clear winner (Temporal +0.028, Mana +0.018; Costly Bane -0.035); keep Punishing Roar + Ultimate Punishment. Every effect is small: the loadout the Dark has is close to right for these units.
- One interaction stands out (Poseidon first x Aladdin's Lamp +0.11 ±0.04), between two options that are bad alone.

**C. Otherworld artifact screen** (Lupin version, base -0.27; main effects ±0.02):
- Lead: **Sage's Stone for Zeus's Thunder +0.071 ±0.018** (Dagda's Cauldron for it +0.035).
- Settled: keep Dreamcatcher (Sea God's Trident for it -0.075, t -5.0), keep Sealed Magic Bottle (Orpheus Lyre -0.065, Sun God's Cloak -0.041), keep Holy Grail over Solomon's Ring (-0.042). The rest within ±0.03.

## Round v40 results: fresh seeds for round v39's leads (2026-12-12)

PC run, 2,424 battles in 16 minutes. Crassus's and Lilith's NPs off on global from this round (user); the Gaia + Hypnos Dark keeps them (TW-meta forecast). Tables: `reports/v40-v41.md`. Swap files ran 6 seeds; seeds 0-1 repeat round v39's battles, so confirmations use seeds 2-5 (48 global / 56 TW battles per variant).

- Today's Dark: base −0.76 on seeds 2-5 (−0.80 over all six; round v39 −0.70 with the two NPs). Gaia for Pompey +0.29 ±0.09 (+19 pts), Hypnos for Atanith +0.17 ±0.07 (+10), Poseidon's NP +0.15 ±0.05 (+4; Poseidon then deals 41% of the damage). Against TW the team loses every fight whatever changes. With Gaia every unit lives about twice as long (17 s -> 33-35 s) and is alive at the end of 20-25% of fights instead of 6%.
- Gaia + Hypnos Dark: base +0.46 (75% wins) global, −0.78 (9%) TW. For Crassus: Drake +0.33 ±0.10 / +0.23 ±0.10 (global / TW; Drake 47% of the damage), Urd +0.26 ±0.10 / +0.31 ±0.12 (Urd 28%), D'Artagnan +0.20 / +0.16 and Catherine +0.18 / +0.05 (unclear). Poseidon's NP +0.21 ±0.11 / +0.11 (unclear).
- Dark loadout leads (8 seeds, new team files): Sage's Stone for Solomon's Ring +0.10 ±0.05 (t 1.9), all four together +0.10 ±0.05; Sealed Magic Bottle for Eye of Horus +0.01, Dreamcatcher for Sea God's Trident +0.02, Reflect + Shield Res −0.02. Otherworld: Sage's Stone for Zeus's Thunder −0.08 ±0.05, Dagda's Cauldron −0.01. The screen's 0.04-0.07 leads were mostly winner's curse.

## Round v41 results: the user's Dark and Otherworld: wyrmspells, TW swaps, Crassus's slot, gear (2026-12-12)

PC run, 18,136 battles in 1 h 49 min (fights of today's Dark ~22 s ran at ~290 a minute, Otherworld fights ~35 s at ~115-140). Tables: `reports/v40-v41.md`; reports now follow `docs/reporting.md`.

- **A. Roar x special** (3 seeds, 36 battles each, global). Gaia + Hypnos Dark (base Punishing + Ultimate Punishment +0.59): no combination better (best Pactbound + UP +0.02); averaged over roars, Ultimate Punishment +0.51 vs Costly Bane +0.43, Disruptive Exhaustion +0.46, Prey on the Weak +0.39; roars Punishing / Mana +0.51 down to Pulsing +0.36. Today's Dark: any other special about +0.06 over UP (±0.04; fights end before UP pays off); roars all alike.
- **B. Otherworld TW swaps** (2 seeds; leads). Lupin OW (base −0.28 global, −0.93 TW): Gaia for Kotori +0.79 ±0.15 (+42 pts; TW +0.16), for Faust +0.66, Asmodeus +0.66, Lupin +0.63, Loki +0.48; Hypnos for Loki +0.39; Tohka small anywhere, −0.52 for Spimo. With Gaia, Spimo, Loki, Lupin, Asmodeus survive 33-46 s instead of 18-24 s; Gaia herself deals 7-10%. Hera-for-Loki OW (base +0.31 global, −0.82 TW): Urd for Asmodeus +0.48 ±0.14 / +0.31 (TW), Urd for Faust +0.31 / +0.33, Catherine for Asmodeus +0.31 / +0.26, Urd for Lupin +0.30 / +0.19, Gaia for Kotori +0.26 / +0.23, Urd for Kotori +0.25 / +0.26; Zeus, Drake, D'Artagnan, Hercules, Erato, Galahad, Tohka for Lupin −0.27 to −0.57.
- **C. Crassus's slot** (4 seeds). Gaia + Hypnos Dark: trading with Poseidon (back row) +0.05 / +0.19 (global / TW, unclear), Arachne −0.02 / −0.11, Lilith −0.07 / +0.02, Hypnos −0.16 / −0.04, slot 5 −0.17 / −0.09. Today's Dark: all within ±0.07.
- **D. Gear screens** (240 combinations, 2 seeds, 5,784 battles each, global; vs site defaults). Dark (residual SD 0.27): Crassus Grand Archmage +0.035 ±0.014, Rune Mage +0.034; worse: Atanith Dwarven Codex −0.041, Poseidon Grand Archmage −0.037, Crassus Infinite Holy Sword −0.029, Atanith Elven Greatshield −0.027, Lilith Infinite / Last Whisper −0.025 to −0.027; Arachne's best +0.023 (HP substats). Otherworld (SD 0.40): Spimo Attack Speed substats +0.083 ±0.018 (t 4.5), Loki ATK +0.047, Attack Speed +0.045, Haste +0.043 substats, Spimo Haste substats +0.037, Spimo Mana's Tide + Tear +0.033; worse: Asmodeus Haste substats −0.057, Lord −0.054, Vanguard −0.040. In win rate every option is within about ±5 pts.

## Round v42 results (2026-12-14, PC; ~11,200 battles + 2,640 drills, about 2 h 10 min incl. the self-test, as estimated)

Report with every table: `reports/v42.md`. Analysis: `analysis/paired.py ... --fresh --units --md`, `analysis/screen_fit.py`, paired drill differences (same seeds per variant).

- **A. Otherworld swaps, seeds 2-7 (fresh).** Lupin OW (base 44% / -0.19 global, 5% / -0.88 TW): Gaia for Kotori +35 pts (±12) [+0.67] / +7 (±6); Faust +35 (±13) [+0.63] / +15 (±9) [+0.24]; Asmodeus +33 [+0.54] / +4 (unclear); Lupin +31 [+0.54] / +4 (unclear); Hypnos for Loki +7 (±13) / +5 (±6), unclear. The whole team lives longer (Spimo 39% -> 76% alive, 23 -> 39-48 s). Hera OW (base 72% / +0.33 global, 10% / -0.82 TW): Urd for Asmodeus +24 (±12) [+0.42] / +15 (±10) [+0.32]; Faust +11 [+0.24] / +19 [+0.30]; Lupin +17 [+0.27] / +7 [+0.15]; Kotori +11 [+0.22] / +10 [+0.19]; Gaia for Kotori +15 [+0.34] / +7 [+0.13]; Catherine for Asmodeus +8 (±13, unclear) / +12 (±8) [+0.25]. Round v41's 2-seed sizes shrank by about a fifth (Gaia for Kotori +0.79 -> +0.67), as expected from the winner's curse.
- **B. Gaia account plans (8 seeds).** Dark Gaia + Hypnos (75% / +0.47 global, 13% / -0.71 TW): Pompey for Gaia -52 (±10) [-0.89] / -12 (±7) [-0.24]; Lilith and Arachne 68% -> 21% alive. Lupin OW: Gaia for Kotori +36 (±10) [+0.70] / +9 (±5) [+0.14]. Plan B - Plan A = -16 pts (±14) [-0.19] global, -3 (±9) [-0.10] TW; with Faust's slot (block A) -0.26 global, 0.00 TW. Gaia goes to the Dark.
- **C. Otherworld gear confirmations (8 seeds, global).** Loki ATK lines +5 (±7) [+0.07] unclear; Spimo AS lines -3 (±8), Loki AS lines -3, Haste lines -3, all together -2: no effect.
- **D. Drills (30 s, 60 seeds, paired).** Otherworld: Loki ATK lines Loki +13.8% (±1.8), team +7.2% (±1.5); Spimo AS lines Spimo healing +45% (±9), damage +20% (±14), team +12.6% (±11); Loki AS lines Loki +25% (±15), team +13% (±12), unclear; Haste lines on Loki / Spimo / Asmodeus, Lupin Crit / Crit Damage, Faust AS, Spimo Mana + Mana, Asmodeus Lord: within noise. Gaia + Hypnos Dark: ATK lines scale their unit (Arachne +15.7%, Poseidon +13.2%, Lilith +3.3%); subclass changes move every unit by ±15-30% with ±20-48% noise (timing chain, as with Kurumi), so the drill can't rank Crassus's subclass.
- **E. Gear screen of the Gaia + Hypnos Dark** (240 combinations, 2 seeds, 5,784 battles, global; screen_fit, leads at |t| >= 2): Gaia PDef lines +9 pts (±5) [+0.114], HP lines +6 (±5) [+0.088]; worse: Hypnos Bishop -13 [-0.229], Divine Officer -8 [-0.161], Executor -4 [-0.074], Touch + Eagle -5 [-0.092], Greatsword -5, Dwarven Codex -5, Magic Defense armor -4; Gaia Magic accessory -6 [-0.102], Sword of the Elf King -4 [-0.064]; Lilith Infinite + Eagle -4 [-0.076], Shadow Dancer -4 [-0.087]. Everything else unclear or no effect (Crassus's subclasses within ±0.02).
- **F. Kotori** (Lupin OW, 8 seeds; vs her real Martyr build): Lionheart Knight +1 (±8) / +1 (±4), no effect; Guardian 0 (±7) / -4 (±4) [-0.04], confirmed (worse) on TW. Defense drills (40 seeds, 60 s, vs global Green / Otherworld): she lives 20-21 s on every subclass.
- **G. Dark roars x specials (20 combinations, 6 seeds, global).** Gaia + Hypnos Dark (76% / +0.50): best Punishing + Punishing Frenzy +7 (±11) [+0.11], Purging + Punishing Frenzy +6, Punishing + Costly Bane +6; worst Temporal + Costly Bane -11 [-0.17], Dominating + Ultimate Punishment -11 [-0.15]. Today's Dark (4% / -0.80): all within +4 / -3 pts. Nothing confirmed; keep Punishing Roar + Ultimate Punishment.
- **H. Crassus's position** (offense drill, 45 s, 60 seeds, Gaia + Hypnos Dark, paired): Crassus to slot 6 with Lilith to 3: Crassus -22% (±38), Lilith -20% (±33), team -14% (±25), unclear; slot 8 with Poseidon to 3: Crassus -57% (±36), Lilith -49% (±35), team -37% (±26). Without Eye of Horus: +4% team (±26); without Holy Grail: +8% (±12); back row without either: within noise. So the artifacts don't explain the back-row loss; the slot itself does (mechanism not traced).

## Hypnos in Blue Tohka (cloud check, 2026-12-14)

User: can Hypnos improve Blue Tohka by replacing either priest? The user's Blue (round v34 account file); Hypnos in the replaced priest's slot and Overdrive order, default build; optimized global field + TW field, seeds 0-3 (288 battles; `experiments/blue-hypnos/`, `results/blue-hypnos-*`, `reports/blue-hypnos.md`). Base 78% (+0.50) global, 16% (-0.66) TW. Hypnos for Scheherazade: +8 pts (±8) [+0.14] / +20 (±14) [+0.36]; Tohka and Xuan Wu 72% -> 85% alive (global). Hypnos for Ophelia: +0 (±12) [+0.06] / +27 (±12) [+0.47]. On TW the base loses every fight to Blue and Dark (-1.00); with Hypnos its worst matchups become Otherworld and Gaia-Hypnos. Hypnos heals 52-65% of the team's healing.

## Round v43 (cloud check): Wyrmbone Ruins, first look at the user's account plans (2026-12-14)

Files: `experiments/v43/README.md`, teams `experiments/ruins/` (`make.py`), results `results/ruins/` (`plans-30m.md`,
`plans-55m.md`, `plans-80m.md`, `units-30m-2002-2008.txt`), report `reports/v43.md`. Summary in findings.md ("Wyrmbone
Ruins"). Per-team win counts (30M, floors 1800-2000 every 50, 30 battles each): Blue Artemis 28, Green Poseidon 27,
Green Artemis 23, Otherworld 11, Dark 7. Floors 2002-2012 (every 2, 36 battles each): Blue Artemis 14, Blue Atanith 11,
Blue Crassus 11, Green Artemis 10, Blue Poseidon 9, Green Poseidon 7, Otherworld 1, Dark 0. How teams lose at 2002-2008
(24 fights each): Blue 2-4 wipes, 9-11 time-outs; Green 14-15 wipes; Otherworld 8 wipes, 15 time-outs; Dark 18 wipes.

## Round v44 results: Wyrmbone Ruins frontier per account plan (2026-12-14, PC)

12,456 fights, about 3 h (about 70 a minute), data label `db443523c7c9`. Report `reports/v44.md`; tables
`results/ruins/v44-plans.md`, `v44-units-1980-2005.txt`. First floor not cleared at 30M: plan A 1985 (also 1995,
2001+), plan B 2003 (2001 at 5% per attempt), plan C2 2001. Expected attempts over 1940-1984: A 127, B 54, C2 55;
plan A over 1805-1935 (every 5): no floor stuck, 1925 5% and 1950 3% per attempt. Wins near the frontier (floors
1980-2005, 624 fights each): Blue Atanith 540, Blue Artemis 536, Green Poseidon 515, Green Artemis 503, Otherworld 334
(212 time-outs), Dark 190 (257 time-outs, 177 wipes). Carries: Tohka 79-87%, Kurumi 47-55% with Arachne 29-35%,
Spimo 41%, the Dark's Arachne 56%.

## Round v46: Godking Clash 1v1 tier list (2026-12-15)

## Asked

Which units are strongest and weakest in Godking Clash 1v1, with and without their Noble Phantasms, on default
builds; a season-independent list (average of the six season themes) with season standouts noted; units that lean on
their NP flagged; counterpicks; an Elo-type rating.

## How it was tested

- Real engine, headless (`sim/godking.mjs`): copy 22 (120 s), one hero a side, no wyrm, season theme 79101-79106 on
  both sides, base passive 79100, 30m tier, site default builds, **equal CP** (10M each; a CP gap matters a lot in
  this mode: at level 650 a 10% gap is about ±14% damage, mechanics-notes "Godking Clash").
- **106 units = every unit in the data** (the 8 TW-only ones added at the user's request), **153 entries**: each of
  the 47 units with its own NP once with it and once without it, global or not (user). Every entry against every
  other, both sides, 2 seeds, in each of the six themes: 46,512 fights a theme, 304,944 rows in all
  (`results/godking/v46-*.jsonl.gz`).
- Win rate = against every other unit, each unit weighted once (a unit's two entries averaged as an opponent).
  Tier by the six-theme average: S 85%+, A 70-84, B 55-69, C 40-54, D 25-39, E under 25. Each entry's rate rests on
  about 2,500 fights; its noise is under 1 point. Elo: Bradley-Terry fit over every fight (computed afterwards, no
  extra fights). Report: `analysis/godking_tiers.py` -> `results/godking/v46-tiers.md` / `.json`; pages:
  `analysis/godking_page.py` (tier-list canvas) and `analysis/godking_search.py` (searchable page).
- **Not tested**: real CP per unit (all at equal CP), Godking-specific builds, the 3-unit queues of the top-8 knockout,
  NPs above their lowest rank, and no check against a fight from the game yet.

## Verdicts

| Question | Answer | Label |
|---|---|---|
| Strongest in 1v1 | Kurumi 98%, Loki with NP 98%, Urd 97%, Aibell 96%, Himiko with NP 95%, Hercules 94%, Gaia 94% (S tier: 17 entries) | confirmed |
| Weakest | healers and supports: Chiron 0%, Caligula 2%, Scheherazade 2-3%, Titania 4%, Atanith 6%, Ophelia 6-9%, Venus 8% | confirmed |
| Does the season theme matter? | Barely: no entry moves more than 11 points in any theme; most move under 5 | confirmed |
| Most NP-dependent (with -> without) | Morgana 65 -> 16 (+49), Catherine 53 -> 11 (+42), Thor 83 -> 50 (+33), Biqisi 49 -> 20 (+29), Ningrose 89 -> 62 (+27), Helveil 52 -> 25 (+26), White Tiger 57 -> 35 (+21) | confirmed |
| NPs that barely matter | Asmodeus 72 / 71, Talos 48 / 47, Ifrit 43 / 42, Vermilion Bird 30 / 32, Venus 8 / 8 | confirmed |
| Counterpicks to the top | Aibell beats Kurumi 83%; Gaia beats Loki (NP) 79% and Himiko (NP) 88%; Hercules beats Urd 75%; Hades (NP), Loki (no NP) and Tohka beat Aibell 100% | confirmed (24 fights a pair) |
| Asmodeus into tanks / long fights (user's read) | +21-22 points against guardians, +22 against the slowest third of the field: the biggest tank specialist | confirmed |

Season standouts (5+ points off a unit's average): elemental: Telperion +11, Vermilion Bird +7-9, Poseidon +6-7, Thor
(no NP) +7; wild: Asteros +6; otherworld: Mordred (NP) +5; illusion: Ningrose (no NP) +6. Arcane and sanctum: none.

Theme labels corrected 2026-12-15: season 1 favours sanctum, 2 elemental, 3 arcane, 4 wild, 5 otherworld, 6 illusion
(measured; the runs were first labelled in faction order, wrong for seasons 1, 2 and 4). The current wild season is
season 4; the "wild season" preview list was the elemental theme. Averages unchanged.

## Tier list (six-theme average; "no NP" = the unit without its own NP)

- **S**: Kurumi 98, Loki 98, Urd 97, Aibell 96, Himiko 95, Hercules 94, Gaia 94, Ares 91, Ningrose 89, Rin 89,
  Artemis 88, Hera 87, Tohka 87, Kasumi 87, Loki (no NP) 87, Marie Rose 86, Zeus 86
- **A**: Pinocchio 84, Kotori 83, Thor 83, Lupin 82, Saad 82, Sigurd 79, Hermes 78, Hypnos 78, Jing 78, Drake 77,
  Salome 77, Tamamo 77, Rin (no NP) 77, Zagreus 77, Prometheus 77, Ares (no NP) 76, Himiko (no NP) 76, Zagreus (no NP)
  75, Dvalin 75, Orion 75, Arachne 75, Salome (no NP) 74, Athena 73, D'Artagnan 72, Asmodeus 72, Asmodeus (no NP) 71,
  Pompey 71
- **B**: Xuan Wu 70, Tyrfing 70, Galahad 70, Hitomi 68, Azure Dragon 66, Morgana 65, Lilith 65, Apollo 63, Azure
  Dragon (no NP) 63, Ningrose (no NP) 62, Hades 61, Orion (no NP) 60, Caesar 60, Jing (no NP) 60, Dvalin (no NP) 59,
  Athena (no NP) 58, Hades (no NP) 57, Spimo 57, White Tiger 57, Mimir 56, Marylis 56, Caesar (no NP) 55, Apollo
  (no NP) 55
- **C**: Heidren 55, Poseidon 54, Crassus 54, Catherine 53, Pompey (no NP) 53, Tyrfing (no NP) 52, Helveil 52,
  Marylis (no NP) 50, Thor (no NP) 50, Mordred 50, Spimo (no NP) 49, Brynhild 49, Biqisi 49, Crassus (no NP) 49, Talos
  48, Talos (no NP) 47, Andvari 47, Jormungandr 47, Mimir (no NP) 46, Gabriell 46, Fenrir 46, Jormungandr (no NP) 45,
  Lorillin 45, Lilith (no NP) 45, Poseidon (no NP) 45, Gabriell (no NP) 44, Ifrit 43, Ifrit (no NP) 42, Hel 42,
  Herman 42, Siegfried 41
- **D**: Nemesis 38, Faust 36, White Tiger (no NP) 35, Asteros 35, Gullveig (no NP) 34, Pan Junbao 34, Gullveig 34,
  Huginn & Muninn 33, Telperion 33, Beowulf 32, Faust (no NP) 32, Van Helsing 32, Vermilion Bird (no NP) 32, Mordred
  (no NP) 32, Vermilion Bird 30, Medusa 30, Brynhild (no NP) 30, Gudong 29, Lancelot 28, Helveil (no NP) 25, Guna 25
- **E**: Medusa (SSR) 24, Arthur 21, Huginn & Muninn (no NP) 20, Cleopatra 20, Arthur (no NP) 20, Biqisi (no NP) 20,
  Quetzal 18, Cerberus 18, Cleopatra (SSR) 17, Melina 17, Drasill 17, Goren 17, Vivian (no NP) 16, Oberonnie (SR) 16,
  Morgana (no NP) 16, Vivian 16, Oberonnie 15, Anubis 11, Catherine (no NP) 11, Nanalie 10, Anubis (no NP) 9, Ophelia
  9, Venus 8, Venus (no NP) 8, Honoka 8, Erato 7, Ophelia (no NP) 6, Atanith 6, Titania 4, Titania (no NP) 4,
  Scheherazade 3, Scheherazade (no NP) 2, Caligula 2, Chiron 0

Elo top 5: Kurumi 2950, Loki (NP) 2917, Urd 2871, Aibell 2732, Himiko (NP) 2727 (full table in `v46-tiers.md`).

## Delivered

Tier-list canvas (two boards: tier list; matchups, counterpicks, NP dependence, season standouts) with 3200 px
screenshots, and a searchable public page for Discord (one row per unit, with / without NP side by side).

## Pace

Two battle workers: about 47 minutes a theme (31,500 new fights plus an ~8 minute check of the fights already done),
about 800 fights a minute; one worker about 510 a minute.


## Round v47 results: wyrmspells for the user's teams (2026-12-15)

PC, 30M, env `788f90ecb393`; one change per team file; paired vs each team's base, ±2 SE (`analysis/paired.py`). Full tables: `reports/v47.md`.

- Green (Red 1 Kurumi, Atanith, Poseidon Overdrive off; 16 seeds global, 12 TW): Drain −5 (±5), Physical Resistance −6 (±5), Magic Block −7 (±5, lead worse), Furious Roar −1 (±3), Cleansing Roar −2 (±3), Drain + either roar −6. TW: Green wins 1%, every change within ±2. With Drain hosting, Pompey's damage share falls 5% → 2%, Atanith's 3% → 1%, the wyrm's 3% → 1% (reflected damage). 98-122 of 192 global battles with another roar were identical to the base.
- Dark (6 seeds global): Physical Resistance +3 (±4), Magic Block 0 (±6), Drain −3 (±6).
- Otherworld, Lupin version (6 seeds): Reincarnation / Boneclad / Soulbound / Soul Siphon Roar 0 (±0; 48-55 of 72 battles identical); Graveyard Guardian −11 (±12), Deathrattle Resonance −11, Wither −17, Shieldborn Rebirth −17, Whisper of the Deathless −17 (±9-10); Drain −10, Physical Resistance −15, Magic Block −12 (±10).
- Blue Tohka (6 seeds; global Blue skipped as a mirror): Drain +7 (±8), Arcane Frenzy +7 (±10), Arcane Legacy +5 (±10), Physical Resistance +5, Arcane Blessing +3, Blessed Roar +3, Arcane Roar +2, Magic Block −2.
- Dragonmight frequency (cast hook, 24 battles per team vs the global field): Green 0.83 a fight (none in 9), Dark 0.67 (11), Otherworld 0.54 (15), Blue 4.96 (0).


## Round v48 results (2026-12-15, PC): Haste for Kurumi, Red 1 and Diamond 1

The user's Green (Pompey 1, Lilith 3, Arachne 4, Poseidon 6 Overdrive off, Kurumi 7, Atanith 8; jade), 7 one-change Kurumi variants at Red 1 (star 13, Divinity 0) and Diamond 1 (star 19, Divinity 1), optimized global field, seeds 4-7 (672 battles; planned 8 seeds, but `--seeds 8 --first-seed 4` runs seeds 4-7). Bases: Red 1 35% (-0.29), Kurumi 58% of the damage, 17.6 s alive; Diamond 44% (-0.18), 72%, 21.9 s. Margin / Kurumi's damage per battle (±2 SE), Red 1 then Diamond: no Eagle (Haste 150, Dragonblood Seal +3.7% ATK) -0.19 / -5% (±15), -0.10 / +13% (±10); 6 Haste lines (180) -0.13 / +4%, +0.04 / +9%; Haste armor (182) -0.07 / +3%, +0.01 / +19% (±15); both (200) -0.10 / -12%, -0.07 / +5%; Attack armor -0.02 / -6%, +0.07 / +30% (±15); Attack armor + 6 ATK lines -0.03 / -8%, +0.06 / +31% (±16). Diamond 1 over Red 1: +8 pts (±12) [+0.11], Kurumi +72% (±24), +4.4 s alive. Extra Haste: no measurable value; Eagle's Haste: a lead; ATK at Diamond raises her damage clearly, the team only within noise. Report: `reports/v48.md`.

## Round v49 results: Blue Tohka wyrmspells, slots 3 and 4 (2026-12-16)

PC run, 1,440 battles in ~46 min (~32 a minute, one core, ~40 s Blue fights), plus round v48's seeds 8-11 (672 battles, ~13 min). Report: `reports/v49.md`; v48's 8-seed table appended to `reports/v48.md`.

- The user's Blue (Azure Dragon 0, Xuan Wu 1, Tohka 4, Artemis 6, Scheherazade 7, Ophelia 8; nymph; Agility / Reflect), every roar (Aether, Arcane, Blessed) x special (Efficiency Mastery, Arcane Frenzy, Arcane Blessing, Arcane Legacy), optimized global field, seeds 6-17. Win rates 68-76% (current Aether + Efficiency Mastery 69%, +0.36); roar means 70.2-73.3, special means 71.4-72.8. Paired vs base: +5 to -2 pts, all within ±6-8 (labels no effect / unclear).
- Pooled with round v47 (seeds 0-5; one change each from the base, 180 battles): Arcane Frenzy +6 pts (±6) [+0.056, t 1.4], Arcane Legacy +4 (±5) [+0.064, t 1.9], Arcane Blessing +4 (±5) [+0.064, t 2.0], Blessed Roar +4 (±5) [+0.041], Arcane Roar +4 (±6) [+0.013]. With Arcane or Blessed Roar, Efficiency Mastery is at 74%, so the current pair may be the weakest of the 12 by a few points.
- Carries: Tohka 38-54% of the damage, Artemis and Xuan Wu about 22-30% each; 57-75% of units alive at the end in every version.
- Round v48, seeds 4-11: Diamond Attack armor Kurumi +20% (±10) damage, team +3 pts (±6); + ATK lines +26% / +6 (±7); Haste variants -3 to +1 pts; no Eagle -8 (±9) at both stars; Diamond over Red 1 +16 pts (±9) [+0.19], Kurumi +86% (±19) damage.

## Round v50 results (2026-12-16, PC): artifacts for the user's Green Kurumi, Kurumi at Diamond

Plan and files: `experiments/v50/README.md`; report `reports/v50.md`. Read-out: `analysis/screen_fit.py ... --pairs 6 --md` per field.

### Verdicts

- **The current loadout is close to right; nothing beat it clearly.** Of the 15 alternatives, none was a clear gain
  on both fields. Three are leads, to confirm on fresh seeds:
  - **Midas's Hand for Golden Fleece**: +4 pts (±4) [+0.07] global, lead; +1 (±2) TW, no effect.
  - **Anka Rune for Orpheus Lyre**: +3 pts (±3) [+0.04] global, lead; +0 (±1) TW, unclear.
  - **Sealed Magic Bottle for Cupid's Arrow**: +3 pts (±3) [+0.03] global, unclear; +3 pts (±1) [+0.03] TW, lead.
- **Keep the two big pieces.** Sea God's Trident for Spear of Longinus (-4 pts global, -2 TW) and Sword of Damocles for
  Dreamcatcher (-4 / -2) were worse on both fields (leads, worse).
- **Keep Dagda's Cauldron.** Holy Grail and Anubis Scales in its place were worse against TW (-3 pts ±2 each, leads,
  worse); nothing gained globally (Holy Grail +3 ±4, no effect).
- **Sage's Stone, Eye of Horus, Vajra: no alternative mattered** (Zeus's Thunder, Aladdin's Lamp, Flame of Olympus;
  Sun God's Cloak; Necromancer's Codex: -4 to +1 pts, no effect / unclear).
- No pair of changes helped each other beyond chance (largest interaction global +0.04, t 1.1; TW one pair at t 2.2
  among 15 tested, Damocles x Flame of Olympus, two changes that are each neutral-to-worse).

### Team

The user's Green: Pompey 1, Lilith 3, Arachne 4, Poseidon 6 (Overdrive off), Kurumi 7 (Diamond 1), Atanith 8; jade,
Agility / Reflect / Invigorating Roar / Wild Advance. Overdrive order Kurumi > Lilith > Atanith > Pompey > Arachne.
Kurumi on Sharpshooter, Crit armor, Last Whisper + Eagle Warrior Portrait, Star Crystal Bow; others site defaults.
Artifacts: Spear of Longinus, Dreamcatcher, Dagda's Cauldron, Golden Fleece, Sage's Stone, Cupid's Arrow, Eye of Horus,
Elysian Cup, Vajra, Orpheus Lyre.

| Field | Wins (all 121 files) | Carry | Difference maker | Best / worst |
|---|---|---|---|---|
| Global (`teams-global`) | 48% (-0.09) | Kurumi 70% | Kurumi (judgment; round v45: Diamond is the only big lever) | Red 98%, XW 85% / Blue 16%, Green 15%, Otherworld 21% |
| TW (`teams-tw-field`) | 5% (-0.81) | Kurumi | same | Red 34% / 0% against Blue, Dark, Otherworld, Gaia-Hypnos, Green |

### What was tested

| Block | Variants | Field | Seeds | Battles |
|---|---|---|---|---|
| Global | multi-change screen: 120 combinations + base; each unused artifact offered in one same-size slot (table below) | `teams-global`, both sides | 0-1 (screen) | 2,904 |
| TW | same files | `teams-tw-field`, both sides | 0-1 (screen) | 3,388 |

### What was not tested

- Swaps across sizes (two 3x2 for one 3x4); the Elysian Cup's slot (the one UR at 30M); a second artifact page.
- Each alternative was tried in one slot only (e.g. Midas's Hand only for Golden Fleece, Solomon's Ring only for
  Golden Fleece), so "X for Y" doesn't say how X would do in another same-size slot.
- Kurumi's Attack armor / ATK lines (open leads) with the artifacts; other units' builds.
- Against TW this Green wins 5%, so win rate barely moves there (0% against five of seven teams); the TW numbers are
  mostly HP margin.
- Screen numbers are leads: the best of 15 options is inflated by chance (round v40's artifact leads of 0.04-0.07
  were mostly chance), so the three leads need fresh seeds before any change.

### Results

Win-rate change vs the current artifact in that slot, ±2 SE, label from the margin fit [margin].

| Slot | Alternative | Global | TW |
|---|---|---|---|
| Spear of Longinus (3x4) | Sea God's Trident | -4 (±3) lead, worse [-0.06] | -2 (±1) lead, worse [-0.03] |
| Dreamcatcher (3x4) | Sword of Damocles | -4 (±3) lead, worse [-0.06] | -2 (±1) lead, worse [-0.03] |
| Dagda's Cauldron (3x2) | Holy Grail | +3 (±4) no effect [-0.00] | -3 (±2) lead, worse [-0.02] |
| | Anubis Scales | -1 (±4) unclear [-0.04] | -3 (±2) lead, worse [-0.03] |
| | Trader's Scepter | -1 (±4) no effect [-0.02] | -1 (±2) no effect [-0.01] |
| Golden Fleece (3x2) | **Midas's Hand** | **+4 (±4) lead [+0.07]** | +1 (±2) no effect [-0.00] |
| | Solomon's Ring | +1 (±4) no effect [+0.01] | +1 (±2) no effect [-0.00] |
| | Heimdall's Horn | -0 (±4) unclear [-0.03] | +1 (±2) no effect [+0.00] |
| Sage's Stone (3x2) | Zeus's Thunder | -3 (±4) no effect [-0.02] | -1 (±2) no effect [-0.01] |
| | Aladdin's Lamp | -4 (±4) unclear [-0.03] | -0 (±2) no effect [+0.00] |
| | Flame of Olympus | -1 (±4) no effect [-0.01] | +1 (±2) unclear [+0.02] |
| Cupid's Arrow (2x2) | **Sealed Magic Bottle** | +3 (±3) unclear [+0.03] | **+3 (±1) lead [+0.03]** |
| Eye of Horus (2x2) | Sun God's Cloak | -1 (±3) no effect [-0.00] | -0 (±1) no effect [+0.00] |
| Vajra (2x2) | Necromancer's Codex | -2 (±3) no effect [-0.01] | +1 (±1) no effect [+0.00] |
| Orpheus Lyre (2x2) | **Anka Rune** | **+3 (±3) lead [+0.04]** | +0 (±1) unclear [+0.01] |

Pace (one core): global 2,904 battles in ~47 min (~62 a minute), TW 3,388 in ~76 min (~45 a minute); estimated
~20 a minute, so one-core runs are about 2-3 times faster than assumed.
## Round v52: Godking Clash 1v1 at Red 1 (2026-12-18)

## Asked

Run Red 1 versions of each unit to see which are significantly worse at that level; mark the ones with unusually large
Red 1 losses on the tier list the way the NP gains are marked, without adding entries; give the average loss. Seasons
off (user: low impact); a Red 1 unit has about 10% less CP (user).

## Verdicts

| Question | Answer | Label |
|---|---|---|
| Average Red 1 loss | Entries at 20%+ at Diamond: **18 points** without an NP (units with no NP 16, NP owners without it 19), **30** with their NP; 22 for all of them (19 over every entry, which includes units already near 0%) | confirmed |
| Where it comes from | Entries **with their NP lose 30 points on average**, without it 19, units with no NP 16: the NP's Red 6 and Divinity 3 parts are a big share of the drop | confirmed |
| Marks (only on entries without their NP: an NP unit is assumed at Divinity 3, user) ▼▼ | Aibell 96 -> 26% (-70), Jing (no NP) 60 -> 23, Poseidon (no NP) 44 -> 13, Pan Junbao 33 -> 9, Asteros 35 -> 11, Kurumi 98 -> 89 | confirmed |
| ▼ | Kotori 83 -> 55, Athena (no NP) 57 -> 29, Herman 42 -> 18, Medusa (SSR) 24 -> 8, Huginn & Muninn (no NP) 21 -> 6 | confirmed |
| NP versions hit hardest (not marked) | Morgana 64 -> 10, Jing 78 -> 19, Helveil 53 -> 9, Loki 98 -> 78, Poseidon 53 -> 11, Thor 82 -> 33, Ningrose 89 -> 51, Himiko 95 -> 71, Brynhild, Ares 92 -> 63, Tyrfing, Athena, Catherine | confirmed |
| Barely affected | Urd 98 -> 97 (no loss), Xuan Wu 70 -> 61, Arachne 75 -> 65, Pinocchio 84 -> 76, Zeus 85 -> 77, Hercules 94 -> 87, Kurumi 98 -> 89, Gaia 95 -> 86, Artemis 88 -> 79 | confirmed |

Aibell is the outlier: her Red 1 skill set differs from Diamond only in the talent tier (HeroesSkill 661113 has talent
661112 where 661119 has 661113), so her star-19 talent tier is most of her strength in 1v1.

## How it was tested

- Real engine, headless (`sim/godking.mjs`), copy 22 (120 s), 30m tier, site builds, 2 seeds, both sides, **no season
  theme**.
- Block A (baseline): round v46's 153 Diamond entries against each other without a season, equal CP: 46,512 fights.
  These rates match the six-season averages within 0.4 points on average (Telperion -4 at most).
- Block B: each entry as a Red 1 copy (star 13, Divinity 0; an NP keeps its Purple 6 part, loses its Red 6 and
  Divinity 3 parts) at **9M CP** against the Diamond entries at 10M: 93,636 fights. The CP gap alone makes the Red 1
  unit deal about 12% less and take about 14% more damage (CP formula 901).
- Loss = rate against the Diamond field at Diamond (A) minus at Red 1 (B), same opponents (each unit weighted once,
  own unit left out). About 600 fights per entry: noise about 2-3 points.
- Marks go by the drop on the Elo scale (400 x log10 of the odds), because win-rate points squeeze near 0% and 100%
  (Kurumi can lose at most a few points; a 5% unit almost nothing), and only on entries without their NP (user: an NP
  unit is assumed at Divinity 3, and its NP's Red 6 / Divinity 3 parts add 11-14 points to its loss). Those entries at
  20%+ at Diamond: average drop 162 Elo, spread 82; ▼▼ at 243+ (average + 1 spread), ▼ at 203+ (+0.5). Example: Loki (NP) 98 -> 78% is -20 points but a
  419 Elo drop, Brynhild 50 -> 12% is -37 points and 337 Elo.
- Pace: 140,148 fights in about 3 h on 2 workers (~780 a minute), as estimated.

## Not tested

Seasons (off by request); real CP per unit (Red 1 = 10% less is the user's estimate); Red 1 entries against each other
or against a Red 1 field; Godking builds; anything between Red 1 and Diamond.

## Builds changed

None: site default builds.

## Delivered

Tier-list canvas: ▼▼ / ▼ on the marked entries, legend with the average, an "At Red 1" section on the matchups board
(hit hardest, barely affected); searchable page: Red 1 rate and drop under each entry, a "Red 1 ▼" filter and a
"Red 1 drop" sort. Per-entry table: `results/godking/v52-red1.md`.

## Next

Red 1 against a Red 1 field (how Red 1 units rank among themselves), real CP figures, 3-unit queues for the top 8.


## Round v57 results (2026-12-20, cloud): Thorns of Rejection on Pompey and Kotori

Plan and files: `experiments/v57/README.md`; report `reports/v57.md`. Thorns (PDef +24%, Reflect +8 via prop 711, the
Reflect Aura's prop; mechanics-notes "Thorns set") for the tank's accessory, global + TW fields, seeds 0-5, 936 battles.

- Pompey: no effect in the user's Dark (+0 pts ±0 global and TW; the Dark wins 17% / 0% here, too few to show a gear
  change) or Green (+1 ±10 global, +0 ±5 TW). Keep Blessing of the Sacred Tree.
- Kotori (current Otherworld): global +6 pts (±8) [+0.09], unclear; alive at the end 18% -> 31%, damage taken -17%;
  TW +0 (±3), no effect. Fresh seeds needed before it's more than a lead.

## Round v58 results (2026-12-20, cloud): more Thorns of Rejection

Plan and files: `experiments/v58/README.md`; report `reports/v58.md`. 1,392 battles, 30M.

- Kotori (current Otherworld) on fresh seeds: global +3 pts (±5), no effect; TW +1 (±4), unclear. Round v57's +6 lead
  and survival gain didn't hold. Her healing -11% (36.4M -> 32.4M a fight; Spirit Turtle Talisman is Longevity, HP +40%).
- Proposed Otherworld (o51-pos): Gaia Thorns TW -10 pts (±6), lead (worse), global -1 (±5); Kotori Thorns no effect
  (global -4 ±6, TW +1 ±5); both -6 / -5 (±8), no effect.
- Gaia + Hypnos Dark: Gaia Thorns global +0 (±13), TW -5 (±8), unclear (worse).
- Gaia's Starlight Magisterium is half of the Arcane set (HP +15%, Overdrive cost -1), which Thorns breaks.

## Round v59 results (2026-12-28, cloud): Kotori's knockback and Haste

Plan and files: `experiments/v59/README.md`; report with every table `reports/v59.md`. 2,636 battles, 30M.

- Current Otherworld, fresh seeds 2-9 global (margin / win pts vs slot 1): slot 2 +0.31 ±0.15 / +18 ±9, confirmed; slot 0 +0.13 ±0.15 /
  +4 ±11; slot 2 + Haste gear +0.32 ±0.17 / +19 ±11; Haste gear +0.02 ±0.10 / -1 ±8; +63 Haste free +0.17 ±0.13 / +9 ±8;
  +99 free +0.14 ±0.15 / +7 ±9; 6 AS lines +0.19 ±0.14 / +8 ±11. TW (seeds 2-5) no variant gained; the team wins ~5%.
- Ablations: no knockback +0.16 ±0.14 / +5 ±9 (global, seeds 0-9), no slam knockback +0.02 ±0.11 / +2 ±7; Gaia Otherworld on TW
  without knockback -0.05 ±0.12 / -1 ±8.
- Screen only (seeds 0-1): Asmodeus in slot 0 / 2 / 4 / 5 and Loki in slot 5, no gain in knockbacks or wins; Gaia and Kotori's
  three other placements, no gain.

## Round v60 results (2027-01-02, cloud screen): EX Noble Phantasms compared

Plan and files: `experiments/v60/README.md`; report with every table `reports/v60.md`. 3,399 battles, 30M. Fresh seeds queued for the PC.

- Owner, NP vs generic relic (margin, both teams): Athena +0.16 ±0.15, Loki +0.13 ±0.12, Thor +0.13 ±0.14, Venus +0.10 ±0.10, Poseidon +0.04 ±0.11, Hades 0.00 ±0.08, Ares -0.01 ±0.15, Apollo -0.02 ±0.12.
- The first transplant block measured stats only: the engine drops an NP's effects on a non-owner. Caught because NPs with equal stats gave identical battles; rerun with a `Property.HeroID` override.
