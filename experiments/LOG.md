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

## 2026-12-06 Round v4 at 30M (field `experiments/field-v4`: every team at its current best, all with Reflect except Light on Drain)

| Round | Hypothesis | Result | Learned |
|---|---|---|---|
| Kotori in Otherworld | Kotori (guardian, Otherworld/red) could replace a weak slot | Kotori for Asmodeus +0.79 vs base +0.70 (gain is vs Red: +0.81 vs +0.47); for Lupin +0.63; for Gaia +0.52 | Gaia stays the tank; Kotori as a second front-liner helps against Red only; 2 battles per side, so treat +0.09 as a lead, not a result (`results/v4-ow-30m.jsonl`) |
| Light Zeus flex slots | Core Zeus / Vivian / Poseidon / Ophelia; the two flex picks decide survival | All six setups -0.38 to -0.70; every one loses ~-1 to Dark and improved Otherworld; Hitomi worst (-0.70) | Flex picks don't fix Light: Zeus dies at 10-14 s vs Dark / Otherworld before his Overdrives (`results/v4-light-30m.jsonl`) |
| Zeus vs Poseidon damage | Is Poseidon still out-damaging Zeus? | In the fast losses yes (Poseidon 128-415M, Zeus 2-103M, dead by 10-19 s); when Zeus lives (Green, Red) he deals 358M-1.1B vs Poseidon's 42-99M | Light's problem is Zeus surviving to his Overdrives, not his damage |
| Red team (new) | Poseidon / Hera / Galahad / Aibell + Saad + Morgana, red wyrm | Base +0.06 (50% wins): beats Green (+0.66), loses to Otherworld (-0.47); Charging Roar +0.13, Winter's Wrath +0.11 (noise); Zeus for Saad -0.31, Zeus for Morgana -0.75 | Mid-pack team; Morgana is load-bearing; Zeus doesn't fit (`results/v4-red-30m.jsonl`) |

## 2026-12-06 Round v5 at 30M (field `experiments/field-v4`)

| Round | Hypothesis | Result | Learned |
|---|---|---|---|
| Red: Salome / Kotori / Zeus / Lupin in any slot (2-tank, no-tank), Overdrive off / first | Red has headroom in its slots or Overdrive order | Best: Morgana OD off +0.13, Galahad OD off +0.12, base +0.06; 2-tank (Saad -> Salome -0.20, Kotori -0.43) and no-tank (Galahad -> Zeus -0.07) worse; Poseidon OD off -0.06 | Red is near its best; the leader after 8 battles showed +0.40 and ended at +0.13: early leaders regress, so confirm winners on fresh battles (`results/v5-red-30m.jsonl` on the PC) |
| Blue Tohka (user's team, not on global) | Tohka with Xuan Wu, Azure Dragon, Artemis, Scheherazade, Ophelia | Blue wyrm -0.02, light wyrm -0.07, blue + Drain -0.06 (10 battles each): beats Green and Light, loses to Dark (-0.98) and Otherworld (-1.00) | A middle team; the wyrm choice barely matters (`results/v5-new-teams-30m.jsonl`) |
| Claude's team | Combine what the data favoured: Gaia tank, Artemis + Ningrose damage, Urd, Spimo healing, Hypnos, Reflect | Dark wyrm +0.75, Otherworld wyrm +0.81 (50 battles each, confirmed on fresh battles): ~90% wins, 100% holds, positive vs every team incl. Dark Gaia (+0.92) and improved Otherworld (+0.23); Venus for Hypnos +0.35 | A team built from measured parts beats every tuned team; caveat: it reuses findings from tuning the others (`results/v5-confirm-30m.jsonl`) |

## 2026-12-06 Round v6: Ningrose's slot in Claude's Reflect (30M, field `teams/`)

| Round | Hypothesis | Result | Learned |
|---|---|---|---|
| Replace Ningrose | She was picked for her damage on Dark Gaia; other damage units may do better here | Hades +0.93 (36 battles), Lupin +0.92 (28), Kurumi +0.87, base +0.84, Apollo +0.81; Arachne +0.90, Crassus +0.90, Hera +0.85, Lilith +0.84 (12-14 battles); Jing +0.75 | The slot is flexible; gains come almost entirely from the Otherworld matchup (Hades +0.89 vs Ningrose +0.27-0.40), the rest are near the ceiling (`results/v6-ningrose-*-30m.jsonl` on the PC) |
