# Test log

One line per round: why it was run, what happened, what it taught. A round that teaches nothing is a sign to change direction. Details and numbers go in `docs/findings.md`; raw results are the `results/*.jsonl` files on the PC (named in each round).

## 2026-12-06 Otherworld at 30M

| Round | Hypothesis | Result | Learned |
|---|---|---|---|
| 1 | Otherworld lacks damage; screen every single change | Reflect Aura +0.95, Gaia +0.23, Lupin +0.12, Hel +0.10, rest under 0.17 | The empty defense-aura slot matters more than any unit or subclass |
| 2 | The four winners act on different slots, so they should stack | -0.70 -> +0.34 with Reflect + Gaia + Lupin; Hel hurts vs Dark | Gains mostly add up; Hel trades Dark for Green |
| 3 | Reflect is generic: give it to the field too | Otherworld still +0.37; Light collapses (-0.84) | Reflect punishes burst teams; it's a meta-level change, not an Otherworld trick |
| 4 | Loki deals least and dies first: replace him | Urd +0.71, Ningrose +0.60; Apollo, Hades, Jing nothing | Otherworld needs a durable damage dealer in Loki's slot |
| 5 | Urd and Ningrose stack | +0.78 replacing Lupin; replacing Venus collapses vs Dark | Venus is load-bearing |
| 6 | Re-run round 4 with the corrected 30M tier, racing | Urd + Lupin +0.87 now beats Urd + Ningrose +0.74 | Close calls flip with account settings: re-check winners after a tier change |

## 2026-12-06 Light Zeus defense aura at 30M (field: Dark + Green with Reflect, improved Otherworld)

| Round | Hypothesis | Result | Learned |
|---|---|---|---|
| 1 | Drain Aura (22% lifesteal) cancels Reflect (22%), so it should save Zeus | Drain -0.63 (17% wins), empty slot -0.73, Reflect -0.76; still -1 vs Dark and improved Otherworld, +0.13 vs Green | Drain neutralises reflect damage but Light still loses those matchups on raw strength; Reflect isn't Light's only problem (`results/v3-drain-test-30m.jsonl`) |
