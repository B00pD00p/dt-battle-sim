# Headless battle simulator

Runs the hideoutgacha.com battle-simulator engine (the game's own battle logic, transpiled to JS) in Node, so whole matches can be run in batches from scenario files instead of clicking through the website.

Needs Node 18+ and the site files in `local/site/` (`97801.<hash>.js` engine, `92619.<hash>.js` runtime chunk, `core.json.gz`; see `docs/data-sources.md`). Point elsewhere with `DT_LOCAL=/path`.

## Before a batch: self-test (`sim/selftest.mjs`)

    node sim/selftest.mjs            # full, about 3 minutes on 2 cores
    node sim/selftest.mjs --quick    # no liveness / dummy checks, about 25 s
    node sim/selftest.mjs --static   # team files only, under a second
    node sim/selftest.mjs --update   # rewrite sim/selftest-snapshot.json after an intended change

`overnight.cmd` runs it first and stops on a failure (`set DT_SKIP_SELFTEST=1` skips it). Checks:
- **Team files** (`teams`, `teams-global`, `teams-tw-meta`, `teams-tw-field`; others with `--dirs`): each builds at the tier; slots unique; units, Noble Phantasms and artifacts legal for the team's server (`sim/servers.json`, `np-availability.json`, `artifacts.json`); no common artifacts; wyrmspells match the wyrm's faction. Units with a scheduled global date still ahead get a warning.
- **Determinism and provenance**: the same battle twice gives the same result; seeds and the build-only probe share one input hash.
- **Speed patches** leave results unchanged (`check_speedups.mjs`, one short battle).
- **Stat snapshot**: start-of-battle stats (HP, ATK, Armor, Magic Resist, Penetration, Crit, Crit Resist, Block, Break, Dodge, Haste, AS%, Bonus Damage, Damage Reduction...) of every hero in `teams-global` and `teams` at 30m, plus the calibration unit (the user's Artemis: IV 83, no gear / relic, Ranger, no wyrm) at 30m / 55m / max, against `sim/selftest-snapshot.json`. The snapshot stores each setup's side, so editing a team file doesn't trip it: it catches changes to the tiers, the scenario code, the engine, the game data and the overrides (the howlkin EffectLevel bug would have failed here). The calibration unit is printed next to its in-game values (now +10% HP, +9% ATK, Break and Dodge exact).
- **Liveness** (full only): each artifact and wyrmspell of every global team is taken off in turn; if a 30 s battle and every start stat stay identical, the item is inert. Known-inert items are stored with `--update`; a newly inert item fails (the wyrmspell-quality bug that disabled the Master auras would have failed here).
- **Practice dummy** (full only): no unit of a global team may fall in a 30 s offense drill (the Blazing Dragon dummy bug would have failed here).

A failure means: find out why before running battles. If the change is intended (a tier fix, a new override, a site redeploy), rerun with `--update` and give the reason in the commit message.

## Start-of-battle ordering test (`sim/start_order_test.mjs`)

    node sim/start_order_test.mjs                 # 12 battles (3 lineups x both sides x seeds 0,1), about 25 s
    node sim/start_order_test.mjs --verbose       # every check, plus passives that first ran late (conditions)
    node sim/start_order_test.mjs --dump hera,gaia   # those heroes' passive runs and buff adds

Checks the start-of-battle rules in `docs/mechanics-notes.md` and the rows of the start-of-battle priority list against the engine, through timing hooks that `sim/engine_host.mjs` adds when `DT_TIMING_HOOKS=1` (site entry, skill start, active-skill factor ticks and firing, passive factor runs, buff timer runs). Engine-wide rules (every passive and skill in the battles): R1 site entry at 120 ms; R2 / R3 battle-start passives at 40 ms + delay, site-entry passives at 160 ms + delay; R4-R6 no skill before 160 ms, start passives before skills in that frame, opening skills in creation order; R7 per-frame skill delta = ceil(40 x speed) in the engine's fixed-point arithmetic, and a factor fires on the frame after its accumulated delta reaches its delay; R9 instant before delayed passives, attacker first at battle start, creation order at site entry; R10 buff timers. Doc rows: R8 (casts) and R11 (passives) at the times the doc gives; R12 the doc's Holy Sword Fragment note. Lineups use slots 0-2, 4, 6, 8 so every lane holds a hero (column-targeted openers need one). Exit code 1 when a rule fails: a failure means the doc (or a rule in mechanics-notes) is wrong, not the engine.

## Result labels (`sim/provenance.mjs`)

Every result row carries `prov: { env, input, at }`. `env` hashes the engine chunks, the game data and the override files in use; `input` hashes the exact player data the engine got (after the account hook) plus the battle length, so it covers team files, tiers, NP availability, the artifact packing and the hook code; `at` is the run date. When a command resumes from its results file, a finished battle is reused only if both hashes match; otherwise it runs again and the new row is appended. Readers (`league`, `sweep`, `drill`, `pierce_probe`, `analysis/results.py` for the Python reports) take the latest row per name and seed, and warn about rows without a label (made before 2026-12-08: reused unchecked), rows from another engine / data / override version, and matchups whose seeds ran with different inputs. `--report` alone can't see team-file or tier changes (that needs a run); rerunning the command checks them.

## Run a scenario

    node sim/run.mjs scenarios/tohka-vs-kurumi.json --seeds 20 [--seconds 120] [--workers 2] [--out results/x.jsonl]

A scenario file is either one scenario or `{ "base": {...}, "variants": [{ "name": "...", "set": { "left.heroes.1.subclass": "Lord" } }] }` (dotted paths into the base). Output: one row per variant with left win rate, mean HP margin (left HP% left minus right HP% left, -1 to +1), deaths, damage.

## Meta teams: league and impact

Team files in `teams/` hold one side each (`{ name, notes, side, pool }`). `pool` lists replacements per slot (`{ "xuanwu": ["athena", "caesar"] }`) or for every slot (a plain list).

    node sim/league.mjs league teams --tier max --seeds 16
    node sim/league.mjs impact teams/light-zeus.json --tier max --seeds 4 [--defense]

`league` plays every team against every other as attacker (left) and defender. Arena rule: the attacker must wipe the defender; at time-out the defender wins. It reports attack win %, time-outs and HP margin per matchup, then per team. `impact` makes one change at a time to one team (artifact taken off, wyrmspell removed or swapped for another the wyrm can use, NP rank 6 / none, each other subclass, pool swaps, other account tiers for both sides) and plays each against every other team; baselines get 3x the seeds. It ranks changes by the change in own HP margin averaged over the field, with the worst and best opponent. Add `--report` to print what has run so far; rerunning resumes.

`"tier": "max" | "high" | "mid"` in a scenario applies `sim/tiers.json` to both sides. Tiers set artifact levels and howlkin caps by rarity (`byQuality`), since accounts max the low rarities first.

On Windows: see `PC-SETUP.md` and `overnight.cmd`.

## Godking Clash 1v1 (`sim/godking.mjs`)

    node sim/godking.mjs --roster experiments/godking/roster.json --tier 30m --copy 22 --seeds 8 [--season N] [--power equal]
    node sim/godking.mjs --heroes artemis,loki,athena --power equal --seeds 4      # quick look, site builds

Runs the Godking Clash stage (copy type 16: copy 21 = 60 s, copy 22 = 120 s; one slot, no wyrm) through the engine. Every fighter of the roster meets every fighter of `--vs` (default: the roster itself) both ways on the same seeds; the report is a win-rate matrix and a ranking. A roster entry is a hero entry as in team files plus `power` (its CP for the fight) and optionally `wyrm` (only its artifacts count here) or `queue` (a tag team: one hero fights at a time, the next steps in when it falls). `--power equal` sets both sides to 10M so CP plays no part; real results need the game's CP figures, since every hit runs through CP formula 901. `--season` adds an `ArenaKingGlobalSeason` theme. Scenario files can use `"mode": "godking"` with `sim/run.mjs` too (`sim/scenario.mjs`). Rows are labelled apart from arena rows. Mechanics: `docs/mechanics-notes.md`, "Godking Clash".

## Which settings matter most

    node sim/sweep.mjs scenarios/tohka-vs-kurumi.json --seeds 8 [--side left] [--budget 540]

Builds the variants for you. Changes to one side: each equipped artifact taken off, each wyrmspell removed, and per hero NP rank 6, no NP, each alternative subclass, and a swap for each unit listed in the scenario's `"pool": {"left": [...], "right": [...]}`. Changes to both sides at once, so the teams stay at equal power (`--no-power` skips them): each other account tier, wyrmspells SSR, and with `--systems` each account system (howlkins, artifacts, job trees, atlas...) off; these show which team scales better with account level. Wyrmspells are also swapped for each other one the wyrm can use in that slot. The baseline runs on 3x the seeds; the table ranks changes by effect on the HP margin and on the damage ratio, from the changed side's point of view (the left's for "both"). `--budget` stops starting new battles after N seconds; rerun the same command to resume from `results/<name>.sweep.jsonl`.

Speed: about 6-7 s of CPU per 120 s battle after the engine patches in `engine_host.mjs` (1.35x; results unchanged, check with `node sim/check_speedups.mjs`; `DT_NO_SPEEDUPS=1` turns them off). Battles that end early cost less.

## Scenario format

```json
{
  "preset": "max",                       // "max" (everything maxed unless set) or "fresh"
  "wyrm": { "id": "heavenglow_dragon", "spells": ["agility_aura", 0, "rallying_roar", "radiant_smite"],
            "artifacts": ["wings_of_icarus", "eye_of_horus"] },        // optional; default = simulator's pick
  "account": {
    "artifacts": { "default": 20, "dreamcatcher": 10, "byQuality": { "6": 15 } },  // levels 0-20; name > rarity > default
    "spellQuality": { "default": 8 },                                   // wyrmspell quality (8 = UR, 5 = SSR)
    "howlkins": "none" | { "star": 3, "level": 50, "effect": 2 }      // caps on howlkin star/level/effect
              | { "byQuality": { "6": { "star": 9 }, "8": "none", "5": "max" } },   // per howlkin rarity
    "patch": { }                                                        // raw account fields (advanced)
  },
  "systems": { "atlas": false },          // switch whole account systems off
  "heroes": [
    { "hero": "tohka-yatogami", "pos": 3, "order": 0, "subclass": "Arcane Duelist",
      "gear": { "armor": "Haste", "weapon": "Last Whisper", "accessory": "Eagle Warrior Portrait" },
      "np": { "rank": 1 }, "star": 19, "awake": 6 }
  ]
}
```

- `pos`: formation slot 0-8 (0-2 front, 3-5 middle, 6-8 back). `order`: Overdrive priority (0 first).
- `np`: Noble Phantasm; lowest rank (1) unless set; `false` for none.
- Names match the simulator's lists (slugs or display names, case and punctuation ignored).
- Gear substat lines aren't in the website's input format, but the engine reads them: a hero's `"lines": { "hp": 6, "pdef": 2 }` adds that many top-quality lines (spread over its gear pieces). Names: `atk`, `as`, `hp`, `pdef`, `mdef`, `crit`, `critres`, `critdmg`, `block`, `haste` (values in docs/mechanics-notes.md). Gem choices beyond `gems` ids are not modeled.
- `DT_EXPOSE_BATTLE=1` lets analysis scripts read unit stats after a run (see `sim/engine_host.mjs`, `analysis/substat_factors.mjs`).

## Notes

- The engine is the website's own code, so results match the website for the same inputs. `sim/engine_host.mjs` patches one line to let `account` settings edit each side's account data before the battle is built.
- About 8 s of CPU per 120 s battle; battles run in parallel across cores.
- Max vs max teams often end at time-up with few deaths, so single seeds are noisy: use 8+ seeds and read the margin together with the damage ratio.

## Drills (`sim/drill.mjs`): small changes without full battles

A full battle turns any change into a re-roll (one extra hit draws a different random number and the fight diverges), so a 1% improvement disappears in win/loss noise. A drill fixes the environment and measures the team's own output per unit.

- `offense`: the team hits the practice dummy (`sim/dummy.json`: six ATK-only units, Overdrives off, no wyrmspells, HP pools +100000% / +1000000%, outgoing damage cancelled via Bonus Damage / Holy -100000) for `seconds` (default 30). Reports damage per unit (by window), healing, Overdrive count and first-Overdrive time, with SE and deltas vs base.
- `defense`: the team faces a real opponent at full strength while its own damage is cancelled, so the opponent never dies. Reports how long each unit survives, healing, Overdrives.
- Spec: `{ "tier", "mode", "seconds", "team", "opponent", "windows", "account", "variants": [{ "name", "set": { "xuanwu.gear.weapon": "Requiem" } }] }`. A hero slug as the first `set` key picks that hero.
- Engine hook: a side's `account.patch.__dtExtraAttrs = { attrId: value }` adds attributes to all its heroes in the howlkin attribute step (`sim/engine_host.mjs`).
- Reading results: a change that doesn't alter the random sequence (e.g. a weapon whose only difference is an on-hit debuff) gives an exact paired comparison: every other unit's numbers are identical and the delta is the change's own effect. A change that alters crits, timing or targets diverges like a battle, but per-unit output over 30 s is still far less noisy than a win margin; use 30-100 seeds (about 1.3 s of CPU each).
- Caveats: target-HP effects hit their caps against the dummy; the dummy's CC, shields and heals stay; in defense drills, healing that scales with damage dealt (lifesteal) is lost.

Artifact drills: `node sim/artifact_drills.mjs <team.json> --out <dir> [--opponent t.json]` writes the team's tier loadout (commons removed) and one variant per artifact dropped or added (if it fits the grid); `node sim/artifact_swaps.mjs <artbase.json> --drop a,b --add x,y [--pairs]` writes swap variants. Summarize a drill at team level with `python3 -I analysis/drill_team.py results/x.jsonl` (total damage, or unit-seconds alive and last unit's survival time, as paired deltas vs base).

## Immunity counts (`sim/immune_count.mjs`)

Counts buffs blocked by buff-tag immunities (engine hook `globalThis.__dtImmune`), per target and buff, over full battles between two teams: `node sim/immune_count.mjs <teamA.json> <teamB.json> [--tier 30m] [--seeds 8] [--tags ...]` (default tags: Ophelia's Sanctuary list).

`sim/buff_probe.mjs <teamA> <teamB>`: every debuff team B puts on team A, split into landed outside Sanctuary / landed on a unit holding Sanctuary / blocked (engine hooks `__dtBuffAdd`, `__dtImmune`).

## Server and team budgets

- `side.server`: `"global"` (default) leaves out Noble Phantasms listed in `sim/np-availability.json` (Divinity as without an NP, generic relic); `"tw"` keeps them. The TW field (`teams/`) sets `"tw"`; `DT_SERVER=tw` sets it for a whole run.
- `node sim/budget.mjs <team.json | dir>...`: rough acquisition cost per team in SSR+ copies (`sim/unit-costs.json`: SSR 0.25, SSR+ 1, EX 4, own NP +1, per-unit overrides), EX count, own NPs used, and units shared with the other listed teams. For three-team play: cheaper teams with fewer shared units can sit next to the strongest one.
- `node sim/rondo_probe.mjs <dirs|files> --field teams-global --out results/x.jsonl [--seeds 4]`: Kotori's knockback per battle (Rondo casts, enemies shoved / slammed, skills cancelled); read it with `analysis/rondo_report.py`.
- `node sim/kotori_probe.mjs <dirs|files> --field teams-global --out results/x.jsonl [--seeds 4] [--report]`: like `pierce_probe.mjs`, for Kotori (round v28): per battle the margin plus her rebirths, Flame Shrouds, Ignites applied, diamond shred stacks per enemy hero and Martyr triggers, and the league's compact per-hero rows (`pu`).
