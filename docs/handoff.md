# Where things stand (handoff for new chats)

Last updated 2026-12-06. Read `CLAUDE.md`, then `docs/mechanics-notes.md` (verified mechanics) and `docs/findings.md` (results and standing assumptions). This file is the short version plus the open threads.

## What exists

- **Verified mechanics** (`docs/mechanics-notes.md`): engine timing and attack-speed frames, haste, the damage formulas (normal / Overdrive / true), crit-dodge-block, stat formulas (ATK, Max HP) and their % pools, crit pools A/B, buff categories, Overdrive cost system and cost buffs, team energy and the auto Overdrive AI, wyrms and wyrmspells, subclasses, Noble Phantasm and artifact effects that came up, unit kits (Kurumi, Tohka, Kotori, Lilith, Artemis, Chiron, Xuan Wu, Scheherazade, Azure Dragon), and data bugs.
- **Damage model** (`model/damage_model.py`): hand-built expected-value model of Kurumi and Tohka with gear, wyrm, wyrmspell, subclass and ally options. Not the real engine.
- **Team energy model** (`model/team_energy.py`): team Overdrive energy, regen, wyrm start energy, priority-order AI, High Priest / Executor, Blessed Boon, Tohka's talent. Produces Overdrive schedules that feed the damage model.
- **Runs** (`model/runs/r3`-`r16`): each script reproduces one set of findings. `r15` (full teams, energy-limited) and `r16` (Spiritual Power ramp) are the current baseline.
- **Headless simulator** (`sim/`, see `sim/README.md`): runs the website's own battle engine in Node. Scenario files describe both teams (heroes, slots, Overdrive order, subclasses, gear sets, NP rank, wyrm, wyrmspells, artifact levels, wyrmspell quality, howlkins, account systems). `sim/run.mjs` runs scenarios and variants over many seeds; `sim/sweep.mjs` changes one setting at a time and ranks settings by impact. About 8 s of CPU per 120 s battle (this cloud machine has 2 cores, so roughly 25 minutes per 220 battles).

## Current baseline (r15, maxed accounts)

Tohka (Arcane Duelist, 4 Haste, Last Whisper + Eagle, gold wyrm Radiant + Rallying, allies Artemis / Xuan Wu / Scheherazade) vs Kurumi (Sharpshooter, allies Lilith / Artemis / Chiron), both energy-limited: Tohka about 2x Kurumi at 15-30 s, 3.8x at 31-60 s, 5.4x past 60 s. Gold wyrm beats blue for Tohka. Tohka reaches 1,000 Spiritual Power at about 35 s.

## Open threads

1. **Realistic baselines for the simulator.** Max-vs-max teams end at time-up with few deaths, so single settings are hard to separate from noise (baseline HP-margin sd about 0.38 per battle). Next: the person's real account levels for both teams, more seeds (baseline 12+, variants 8+), and possibly shorter fights. Not yet in the input format: individual gear substat lines, gem choices by name, per-howlkin levels.
2. **Kurumi's team energy**: uses generic "Ally A/B" slots and the green wyrm; name the real allies to tighten it.
3. **Generic ally slots** on Tohka's team (Ally A/B) decide how much energy competes with her.
4. **Untested assumptions** worth checking in game: Kurumi's D6 marker buff lasts only 4 s in the data; Lord's Overdrive bonus is 100x smaller than described; whether all of Tohka's Enhanced Basic Attacks deal damage; Lilith's talent L7 has no Echo-of-Pain check in the data.
5. **Earlier Tohka subclass and stat-priority results** (before the 2026-12-06 skill-priority fix) understate her and should be rerun.

## How the person likes answers

- Questions like "where does X apply?" mean "is X as big as described?": give the pool, what shares it, and the real gain on a realistic build.
- The game doesn't nerf after release; trust the data's mechanics, and only mention live differences that were actually found.
- Noble Phantasms at their lowest rank unless told otherwise.
