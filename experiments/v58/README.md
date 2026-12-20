# Round v58 (2026-12-20, cloud): more Thorns of Rejection

User (2026-12-20), after round v57: "I don't mind doing a bit more thorns testing, those aren't bad results
(especially replacing kotoris turtle, I thought that might devalue greathammer healing)".

## What each swap gives up

Thorns (set 501, 1 piece) = PDef +24% (pool 402) and Reflect +8 (prop 711, the Reflect Aura's prop): 22% -> 30%
reflect on the wearer. What it replaces:

| Tank | Accessory replaced | That set's bonus | Tank at battle start with Thorns |
|---|---|---|---|
| Pompey | Blessing of the Sacred Tree | Evade (1 pc): HP +20%, Dodge +120 | Max HP -6%, PDef +13% (round v57) |
| Kotori | Spirit Turtle Talisman | Longevity (1 pc): HP +40%, ATK -16% | Max HP -12%, PDef +14%, ATK back up |
| Gaia | Starlight Magisterium | Arcane (2 pc with Tome of Stars): HP +15%, **Overdrive cost -1** | Max HP -4%, PDef +15%, loses the cost cut |

Gaia's swap breaks a two-piece set, so it also costs her Overdrive cost -1 (mechanics-notes, "Gear sets relevant to
damage"). Kotori's Greathammer heals scale with her Max HP, so her Thorns swap costs some healing (round v57: her share
of the Otherworld's healing 15% -> 11%).

## Blocks

| Block | Team | Variants | Field | Seeds | Battles |
|---|---|---|---|---|---|
| A | the user's current Otherworld (round v57's `o57` files) | base / Kotori Thorns | global, TW | 6-17 global, 6-11 TW (fresh) | 288 + 168 |
| B | proposed Otherworld (`experiments/ow-compare/h2h/o51-pos.json`: Gaia 0, Kotori 1 Martyr, Asmodeus 3 NP, Spimo 6, Poseidon 7 off, Loki 8 NP) | base / Gaia / Kotori / both | global, TW | 0-5 | 288 + 336 |
| C | Gaia + Hypnos Dark forecast (`experiments/v40/swaps-future/d39f--base.json`: Gaia 1, Crassus 3, Arachne 4, Lilith 6, Hypnos 7, Poseidon 8) | base / Gaia | global, TW | 0-5 | 144 + 168 |

    python3 -I experiments/v58/make.py
    node experiments/v58/thorns_stats.mjs
    node sim/league.mjs compare experiments/v58/teams --field teams-global --tier 30m --seeds 6 --out results/v58-global.jsonl
    node sim/league.mjs compare experiments/v58/teams --field teams-tw-field --tier 30m --seeds 6 --out results/v58-tw.jsonl
    node sim/league.mjs compare experiments/v57/teams/o57--base.json experiments/v57/teams/o57--thorns.json --field teams-global --tier 30m --seeds 18 --first-seed 6 --out results/v58-kotori-fresh-global.jsonl
    node sim/league.mjs compare experiments/v57/teams/o57--base.json experiments/v57/teams/o57--thorns.json --field teams-tw-field --tier 30m --seeds 12 --first-seed 6 --out results/v58-kotori-fresh-tw.jsonl

## Results

See `reports/v58.md`. Kotori: no effect on fresh seeds (global +3 ±5, TW +1 ±4), healing -11%. Gaia: worse (proposed
Otherworld TW -10 ±6, lead; Gaia + Hypnos Dark TW -5 ±8, unclear). No build change.
