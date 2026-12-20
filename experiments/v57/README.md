# Round v57 (2026-12-20, cloud): Thorns of Rejection on the user's tanks

User (2026-12-20): "I don't mind testing this out on pompey and kotori quickly just to get a feel for it, I'm not sure
it will be good but could be interesting."

## What Thorns is

Gear set 501 (one piece, accessory 660012 Thorns of Rejection): prop 402 Armor_Percent +24 and prop 711
Reflect_Percent +8. Prop 711 is the prop Reflect Aura gives, and only the reflect / lifesteal step reads it, so the
"Counter Damage" in its text is reflect (`docs/mechanics-notes.md`, "Thorns set"). Behind a UR Reflect Aura the wearer
reflects 30% of the HP it loses instead of 22%. Measured at battle start (`thorns_stats.mjs`):

| Tank | Reflect | PDef | Max HP |
|---|---|---|---|
| Pompey, Dark (Blessing of the Sacred Tree) | 22 -> 30 | +13% | -6% |
| Pompey, Green | 22 -> 30 | +12% | -6% |
| Kotori, Otherworld (Spirit Turtle Talisman) | 22 -> 30 | +14% | -12% |

## Hypothesis

Thorns pays where the tank loses a lot of HP (front, focused, few shields) and where its accessory adds little; the
lost HP from the old accessory may cancel it.

## Files

`python3 -I experiments/v57/make.py` writes `teams/`: per team `base` and `thorns` (the tank's accessory only).

| Prefix | Team | Tank |
|---|---|---|
| d57 | the user's Dark (`experiments/v39/base/dark39-user.json`) | Pompey 1 |
| g57 | the user's Green, Kurumi Diamond (`experiments/v50/base/green-d50.json`) | Pompey 1 |
| o57 | the user's current Otherworld (`experiments/ow-compare/teams/owc-cur.json`) | Kotori 1 (Martyr) |

## Run (cloud)

    node sim/league.mjs compare experiments/v57/teams --field teams-global --tier 30m --seeds 6 --out results/v57-global.jsonl
    node sim/league.mjs compare experiments/v57/teams --field teams-tw-field --tier 30m --seeds 6 --out results/v57-tw.jsonl

6 files x both sides x seeds 0-5: global 432 battles, TW 504 (~40 battles a minute per worker in the cloud).

## Results

See `reports/v57.md`. Pompey: no effect on either team (the Dark loses too often to show anything). Kotori: global +6 pts
(±8), unclear, alive at the end 18% -> 31%; TW no effect.
