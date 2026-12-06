# Where things stand (handoff for new chats)

Last updated 2026-12-06 (round v9). Read `CLAUDE.md`, then `docs/mechanics-notes.md` (verified mechanics) and `docs/findings.md` (results and standing assumptions). This file is the short version plus the open threads.

## What exists

- **Verified mechanics** (`docs/mechanics-notes.md`): engine timing and attack-speed frames, haste, the damage formulas (normal / Overdrive / true), crit-dodge-block, stat formulas (ATK, Max HP) and their % pools, crit pools A/B, buff categories, Overdrive cost system and cost buffs, team energy and the auto Overdrive AI, wyrms and wyrmspells, subclasses, Noble Phantasm and artifact effects that came up, unit kits (Kurumi, Tohka, Kotori, Lilith, Artemis, Chiron, Xuan Wu, Scheherazade, Azure Dragon), and data bugs.
- **Damage model** (`model/damage_model.py`): hand-built expected-value model of Kurumi and Tohka with gear, wyrm, wyrmspell, subclass and ally options. Not the real engine.
- **Team energy model** (`model/team_energy.py`): team Overdrive energy, regen, wyrm start energy, priority-order AI, High Priest / Executor, Blessed Boon, Tohka's talent. Produces Overdrive schedules that feed the damage model.
- **Runs** (`model/runs/r3`-`r16`): each script reproduces one set of findings. `r15` (full teams, energy-limited) and `r16` (Spiritual Power ramp) are the current baseline.
- **Headless simulator** (`sim/`, see `sim/README.md`): runs the website's own battle engine in Node. Scenario files describe both teams (heroes, slots, Overdrive order, subclasses, gear sets, NP rank, wyrm, wyrmspells, artifact levels, wyrmspell quality, howlkins, account systems). `sim/run.mjs` runs scenarios and variants over many seeds; `sim/sweep.mjs` changes one setting at a time and ranks settings by impact. About 8 s of CPU per 120 s battle (this cloud machine has 2 cores, so roughly 25 minutes per 220 battles).

## Current baseline (r15, maxed accounts)

Tohka (Arcane Duelist, 4 Haste, Last Whisper + Eagle, gold wyrm Radiant + Rallying, allies Artemis / Xuan Wu / Scheherazade) vs Kurumi (Sharpshooter, allies Lilith / Artemis / Chiron), both energy-limited: Tohka about 2x Kurumi at 15-30 s, 3.8x at 31-60 s, 5.4x past 60 s. Gold wyrm beats blue for Tohka. Tohka reaches 1,000 Spiritual Power at about 35 s.

## Open threads

1. **Meta testing with the simulator.** Four meta teams in `teams/`; `sim/league.mjs league` plays them against each other, `sim/league.mjs impact` ranks one team's items, builds and unit swaps against the field; `sim/tiers.json` sets equal-power account tiers by rarity. The person runs big batches on their PC (`overnight.cmd`, `PC-SETUP.md`, copy in their Documents\dt-battle-sim). Max-tier results are unrepresentative (howlkin stalemates); tiers are now `30m` (user's numbers), `55m` (extrapolated) and `max`. Reflect Aura in the defense-aura slot changes the meta (see findings); an improved Otherworld team is in `teams/`. `sim/league.mjs compare` compares team variants against a field (`--race` drops clear losers); `variants` writes one-change variant files (unit swaps, Overdrive off / first, subclasses, wyrmspells). `teams/` holds the current version of each team (7, including Red, Blue Tohka and Claude's Reflect); originals are in `experiments/originals/`. Test rounds are logged in `experiments/LOG.md`; `overnight.cmd` runs `experiments/overnight-plan.txt`, which is rewritten after each night's results. Postponed items: `docs/TODO.md`. Round v7 added a unit screen (static kit triage `analysis/kitscan.py`, then a class-matched drop-in of all 79 quality 6-7 units into two hosts, then fresh-seed confirmation): Drake is the standout (helps Dark Gaia, improved Otherworld and Claude's Reflect; global status unconfirmed), Mimir isn't a new core (use her own NP if played), Dark Gaia's Crassus slot is weak. League results now keep a compact per-hero row (`pu`: side, hero id, damage, healing, taken, fell-at). Round v9 dropped D'Artagnan into every team: only Claude's Reflect gains (Ningrose's slot, +0.13 over 84 battles, same as Drake); she's noise or worse elsewhere, and her simulator kit (Bullet Mark = Crit Resist shred) differs from the live text (PDef shred). dtwiki's `is_global` flag is usually right but not always (Crassus); check `release_date` and search for a unit's global release before calling it TW-only. Open: the TW D'Artagnan team itself (composition needed from the user), power-relative strength (the engine doesn't compute power: need power levels per tier from the game, then cross-tier matchups), tier details (howlkins, hero investment, sub-slot auras), formations from the person's screenshots, Vivian's possession check, more teams, and screening many changes at once instead of one at a time.
2. **Kurumi's team energy**: uses generic "Ally A/B" slots and the green wyrm; name the real allies to tighten it.
3. **Generic ally slots** on Tohka's team (Ally A/B) decide how much energy competes with her.
4. **Untested assumptions** worth checking in game: Kurumi's D6 marker buff lasts only 4 s in the data; Lord's Overdrive bonus is 100x smaller than described; whether all of Tohka's Enhanced Basic Attacks deal damage; Lilith's talent L7 has no Echo-of-Pain check in the data.
5. **Earlier Tohka subclass and stat-priority results** (before the 2026-12-06 skill-priority fix) understate her and should be rerun.

## How the person likes answers

- Questions like "where does X apply?" mean "is X as big as described?": give the pool, what shares it, and the real gain on a realistic build.
- The game doesn't nerf after release; trust the data's mechanics, and only mention live differences that were actually found.
- Noble Phantasms at their lowest rank unless told otherwise.
