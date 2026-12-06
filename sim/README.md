# Headless battle simulator

Runs the hideoutgacha.com battle-simulator engine (the game's own battle logic, transpiled to JS) in Node, so whole matches can be run in batches from scenario files instead of clicking through the website.

Needs Node 18+ and the site files in `local/site/` (`97801.<hash>.js` engine, `92619.<hash>.js` runtime chunk, `core.json.gz`; see `docs/data-sources.md`). Point elsewhere with `DT_LOCAL=/path`.

## Run a scenario

    node sim/run.mjs scenarios/tohka-vs-kurumi.json --seeds 20 [--seconds 120] [--workers 2] [--out results/x.jsonl]

A scenario file is either one scenario or `{ "base": {...}, "variants": [{ "name": "...", "set": { "left.heroes.1.subclass": "Lord" } }] }` (dotted paths into the base). Output: one row per variant with left win rate, mean HP margin (left HP% left minus right HP% left, -1 to +1), deaths, damage.

## Which settings matter most

    node sim/sweep.mjs scenarios/tohka-vs-kurumi.json --seeds 8 [--side left] [--budget 540]

Builds the variants for you: each equipped artifact at level 0, all artifacts at 10, each wyrmspell removed, wyrmspells SSR instead of UR, each account system (howlkins, artifacts, job trees, atlas...) off, and per hero NP rank 6, no NP and each alternative subclass. Every variant runs on the same seeds as the baseline; the table ranks changes by effect on the HP margin and on the damage ratio, from the changed side's point of view. `--budget` stops starting new battles after N seconds; rerun the same command to resume from `results/<name>.sweep.jsonl`.

## Scenario format

```json
{
  "preset": "max",                       // "max" (everything maxed unless set) or "fresh"
  "wyrm": { "id": "heavenglow_dragon", "spells": ["agility_aura", 0, "rallying_roar", "radiant_smite"],
            "artifacts": ["wings_of_icarus", "eye_of_horus"] },        // optional; default = simulator's pick
  "account": {
    "artifacts": { "default": 20, "dreamcatcher": 10 },               // artifact levels 0-20
    "spellQuality": { "default": 8 },                                   // wyrmspell quality (8 = UR, 5 = SSR)
    "howlkins": "none" | { "star": 3, "level": 50, "effect": 2 },     // caps on howlkin star/level/effect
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
- Not modeled by the website's input format: individual gear substat lines and gem choices beyond `gems` ids.

## Notes

- The engine is the website's own code, so results match the website for the same inputs. `sim/engine_host.mjs` patches one line to let `account` settings edit each side's account data before the battle is built.
- About 8 s of CPU per 120 s battle; battles run in parallel across cores.
- Max vs max teams often end at time-up with few deaths, so single seeds are noisy: use 8+ seeds and read the margin together with the damage ratio.
