# Cloud check: Artemis in Blue Tohka or in Green Kurumi? (2026-12-15)

Arena battles at 30M on the 2026-12-11 data, against the optimized global field (`experiments/v31/field`) and the TW field, with 4 new seeds. Kurumi is Red 1 (star 13). Lilith's and Crassus's NPs are off (global). Teams are the user's latest files (`experiments/ruins/teams/`, copied to `experiments/artemis-check/teams/`). Labels and ranges follow `docs/reporting.md`.

## Asked

If both the intended Blue Tohka and a Green Kurumi are fielded, which team should Artemis go in? What does each team lose without her?

## Verdicts

- **Artemis goes in Blue (confirmed).**
  - Without her, Blue drops from 78% to 30-40% wins on global (−38 pts with Atanith in her slot, −48 with Crassus) and loses 15-17 pts against TW.
  - In Green she adds +21 pts on global (12% → 33%) and nothing against TW.
  - Account total on global: Blue with Artemis + Green with Poseidon is about 90 pts of win rate across the two teams. Green with Artemis + Blue with Atanith is about 73.
- **What Blue loses:** 22% of the damage, and the team's survival. Tohka, Xuan Wu, Ophelia and Scheherazade are alive at the end of 70% of fights with her and 30-40% without. The biggest losses are against Dark and Green (−0.6 to −1.4 margin); against Otherworld it barely matters (it loses that matchup anyway).
- **What Green loses:** a second damage dealer (Artemis does 25% of its damage, Poseidon only 5%). The gain is almost all against Dark (+0.83) and XW (+0.60). Against Blue, Green, Otherworld and Red, and the whole TW field, Green loses either way.
- **This Green is weak at the moment** (12% wins on global, 0% against TW) with a Red 1 Kurumi and Lilith's NP off. Round v34's +0.05 had a Diamond Kurumi and Lilith's NP on.

## Teams (Overdrive order in brackets)

| Team | Units (slot) | Overdrive order | Carry | Global | TW | Best / worst (global) |
|---|---|---|---|---|---|---|
| Blue Tohka, Artemis | Azure Dragon 0, Xuan Wu 1, Tohka 4, Artemis 6 (Ranger), Scheherazade 7, Ophelia 8; nymph | Artemis, Ophelia, Tohka, Xuan Wu, Azure Dragon, Scheherazade | Tohka 55%, Artemis 22%, Xuan Wu 20% | 78% | 19% | Dark +0.99, XW +0.98 / Otherworld −0.72 |
| Blue Tohka, Atanith for Artemis | same, Atanith 6 | same | Tohka 71%, Xuan Wu 23% | 40% | 4% | |
| Green Kurumi (Red 1), Poseidon | Pompey 1, Lilith 3, Arachne 4, Poseidon 6, Kurumi 7, Chiron 8; jade | Kurumi, Poseidon, Lilith, Chiron, Pompey, Arachne | Kurumi 61%, Lilith 17% | 12% | 0% | XW −0.03, Red −0.18 / Otherworld −0.99, Blue −0.93 |
| Green Kurumi (Red 1), Artemis for Poseidon | same, Artemis 6 (Ranger) | same | Kurumi 55%, Artemis 25% | 33% | 0% | |

## What was tested

| Block | Teams | Field | Seeds | Battles |
|---|---|---|---|---|
| Blue: Artemis vs Atanith / Crassus in her slot | 3 | global + TW | 4 (new teams) | 216 + 144 (Blue skips its global mirror) |
| Green: Poseidon vs Artemis in slot 6 | 2 | global + TW | 4 | 96 + 96 |

## What was not tested

- Other Green stand-ins (Atanith, Crassus: −0.25 / −0.28 below Poseidon in round v34).
- Blue with Poseidon (he's in Green in this plan).
- Moving Artemis to another slot in Green, or reordering Green's Overdrives with her in.
- Wyrmbone Ruins (PvE): round v44 found it nearly even there (floor 2003 with Artemis in Blue, 2001 with her in Green).
- 4 seeds is small. The Blue result is large enough to be clear; Green's +21 pts has a range of ±15.

## Results


| vs Blue Tohka with Artemis | global: win-rate change, label [margin] | tw: win-rate change, label [margin] | who lives / dies |
|---|---|---|---|
| (base) | 78% wins (margin +0.50, 40 battles) | 19% wins (margin -0.60, 48 battles) |  |
| atanith-for-artemis | -38 pts (±17), confirmed (worse) [-0.62] | -15 pts (±10), confirmed (worse) [-0.25] | tohka 72%->40% alive, 34->34 s; xuanwu 72%->40% alive, 32->36 s; azure 68%->35% alive, 31->36 s; new atanith: 35% alive at end, 35 s, 1% dmg; ophelia 70%->32% alive, 31->35 s; scheherazade 68%->38% alive, 33->37 s; out: artemis (22% dmg, 78% alive, 37 s) |
| crassus-for-artemis | -48 pts (±16), confirmed (worse) [-0.84] | -17 pts (±12), confirmed (worse) [-0.30] | tohka 72%->30% alive, 34->30 s; xuanwu 72%->28% alive, 32->29 s; new crassus: 25% alive at end, 26 s, 5% dmg; azure 68%->22% alive, 31->29 s; ophelia 70%->28% alive, 31->28 s; scheherazade 68%->28% alive, 33->28 s; out: artemis (22% dmg, 78% alive, 37 s) |

| vs Green Kurumi with Poseidon | global: win-rate change, label [margin] | tw: win-rate change, label [margin] | who lives / dies |
|---|---|---|---|
| (base) | 12% wins (margin -0.58, 48 battles) | 0% wins (margin -0.91, 48 battles) |  |
| artemis-for-poseidon | +21 pts (±15), confirmed [+0.24] | +0 pts (±0), no effect [+0.01] | kurumi 12%->33% alive, 17->26 s; new artemis: 31% alive at end, 27 s, 25% dmg; arachne 10%->23% alive, 16->20 s; lilith 6%->0% alive, 13->8 s; pompey 2%->0% alive, 12->7 s; chiron 6%->25% alive, 15->22 s; out: poseidon (5% dmg, 8% alive, 16 s) |

Margin change by global opponent: Blue with Atanith: Dark −1.41, Green −0.59, Otherworld −0.27, Red −0.48, XW −0.36; Blue with Crassus: Dark −0.95, Green −1.41, Otherworld −0.25, Red −0.51, XW −1.06; Green with Artemis: Blue −0.03, Dark +0.83, Green +0.03, Otherworld +0.06, Red −0.04, XW +0.60.

## Builds changed

None.
