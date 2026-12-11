# Where things stand (handoff for new chats)

Last updated 2026-12-10 (chain merged into `main`; results in git; findings split into current state + archive). **Work from `main`** (since 2026-12-10 the round chain is merged and every round branches off `main`; see CLAUDE.md). Read `CLAUDE.md`, then `docs/findings.md` (standing assumptions and the current state), `docs/mechanics-notes.md` (verified mechanics) and, when a question needs a round's numbers, `docs/findings-archive.md`. This file is the short version plus the open threads.

## What exists

- **Verified mechanics** (`docs/mechanics-notes.md`): engine timing and attack-speed frames, haste, the damage formulas (normal / Overdrive / true), crit-dodge-block, stat formulas (ATK, Max HP) and their % pools, crit pools A/B, buff categories, Overdrive cost system and cost buffs, team energy and the auto Overdrive AI, wyrms and wyrmspells, subclasses, Noble Phantasm and artifact effects that came up, unit kits (Kurumi, Tohka, Kotori, Lilith, Artemis, Chiron, Xuan Wu, Scheherazade, Azure Dragon), and data bugs.
- **Damage model** (`model/damage_model.py`): hand-built expected-value model of Kurumi and Tohka with gear, wyrm, wyrmspell, subclass and ally options. Not the real engine.
- **Team energy model** (`model/team_energy.py`): team Overdrive energy, regen, wyrm start energy, priority-order AI, High Priest / Executor, Blessed Boon, Tohka's talent. Produces Overdrive schedules that feed the damage model.
- **Runs** (`model/runs/r3`-`r16`): each script reproduces one set of findings. `r15` (full teams, energy-limited) and `r16` (Spiritual Power ramp) are the current baseline.
- **Results** (`results/`): every run's report and rows (`.jsonl.gz`) since 2026-12-10; `tools/pack_results.py` adds new ones.
- **Headless simulator** (`sim/`, see `sim/README.md`): runs the website's own battle engine in Node. Scenario files describe both teams (heroes, slots, Overdrive order, subclasses, gear sets, NP rank, wyrm, wyrmspells, artifact levels, wyrmspell quality, howlkins, account systems). `sim/run.mjs` runs scenarios and variants over many seeds; `sim/sweep.mjs` changes one setting at a time and ranks settings by impact. About 8 s of CPU per 120 s battle (this cloud machine has 2 cores, so roughly 25 minutes per 220 battles).

## Open threads (2026-12-10)

1. **Global Blue's new formation** (Tohka slot 4, Azure Dragon slot 0; findings-archive "Round v29 follow-up"): +1.11 vs Green, +0.19 vs the field. Confirm on fresh seeds and screen its Overdrive order, then promote into `teams-global/blue-tohka.json` (ask the user). A projectile-per-lane probe would show why it works.
2. **Green against the new Blue** (findings-archive "Round v30"): the global-legal route is Caesar to slot 2 + Atanith for Chiron (+1.19). Fresh seeds and the rest of the field still to run; Ares needs a rerun without his NP (not on global).
3. **Round v32** (planned, in the overnight plan; `experiments/v32/`): one-change confirmations of round v31's screen leaders for the user's global Otherworld (findings-archive "Round v31 results"), 96 battles each. After it: the user's Otherworld is far behind the field's Otherworld (-0.98 head to head); the units, not the builds, are the gap, so the next useful test is unit swaps (Salome / Urd / Venus for Kotori / Faust / Poseidon) if the user owns them. Kotori in Red for Salome (round v28 block B) was checked on fresh seeds: +0.09 ±0.08 (first seeds +0.28), so Red's file stays as is. Round v33 (cloud): Lupin for Poseidon in the optimized team +0.19 on fresh seeds (-0.19, 44% wins); a Lupin-flex screen (Lupin's build, Overdrive position) is the natural next step once v32 is in.
4. **TW field rerun**: the TW tier list is still round v25's. Claude's Reflect (Drake 3 / Hypnos 7) and TW Blue (Tohka 5) were moved to legal slots on 2026-12-10 and haven't been played since.
5. **Testing plan** (`docs/TODO.md`): arena calibration is waiting for the user's logged fights (`experiments/arena/`); multi-change screens miss interactions for unit swaps, so use them for small independent changes and confirm leaders one at a time; team weights by how often they're met need the user's numbers.
6. **Account realism**: the 80M tier's guesses (star chart step 1, one 8x8 artifact page, Divinity 4) need the user's check; runestones and the power score aren't modelled.
7. **Assumptions to check in game**: Kurumi's D6 marker lasts 4 s in the data; Lord's Overdrive bonus is 100x smaller than described; whether all of Tohka's Enhanced Basic Attacks deal damage; Lilith's talent L7 has no Echo-of-Pain check in the data; whether Faust's NP strike hits the dragon (candidate fix in `overrides/candidate-overrides.json`).
8. **The user's PC copy** (`Documents\dt-battle-sim`) is not a git clone. Sessions place new files there through the device bridge, as a sync archive (`vNN-sync.tgz`) with a backup of what they replace (`pre-vNN-backup.tgz`). `overnight.cmd` reads the plan once at start, so a plan placed during a run needs a restart.

**How tests reach the user**: he runs batches on his PC with `overnight.cmd`, which runs the self-test and then every line of `experiments/overnight-plan.txt`. A request for tests means: write the next round (`experiments/vN/`, generator script + README), replace the plan with that round's block once the previous round's results are in findings, log it in `experiments/LOG.md`, push a branch off `main`, open a PR to `main` and merge it once the results are in findings.

## How the person likes answers

- Questions like "where does X apply?" mean "is X as big as described?": give the pool, what shares it, and the real gain on a realistic build.
- The game doesn't nerf after release; trust the data's mechanics, and only mention live differences that were actually found.
- Noble Phantasms at their lowest rank unless told otherwise.
- Tier lists and league reports always list each team's actual units, its primary damage carry with a quick damage %, its biggest difference maker, and its best / worst matchups (no healing shares); a team name alone is not enough (user, 2026-12-08). Answer the question asked first, then the follow-ups.
