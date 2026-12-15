# Cloud check: Green Kurumi (Red 1 and Diamond) vs the user's Dark (2026-12-15)

Arena battles at 30M on the 2026-12-11 data, 4 new seeds against the optimized global field (`experiments/v31/field`) and the TW field, plus 12 seeds head-to-head against the Dark. The Dark's NPs are as the user gave them: Pompey and Crassus with their NPs (Crassus through `npOut`), Lilith and Poseidon without. Green is the version with Poseidon (Artemis stays in Blue), with Lilith's and Poseidon's NPs off. Labels and ranges follow `docs/reporting.md`.

## Asked

How does the Green Kurumi with Poseidon, with a Red 1 Kurumi and with a Diamond (Divinity 1) Kurumi, compare to the user's Dark (Pompey NP, Lilith no NP, Arachne, Poseidon no NP, Atanith, Crassus NP)?

## Verdicts

- **Both Greens beat the Dark (confirmed).** Head-to-head, each Green won all 24 fights (12 attacking, 12 defending) at about +0.85 margin, in 13-18 s.
- **Against the global field:**
  - The Dark wins 2%.
  - Green with a Red 1 Kurumi wins 12% (+10 pts ±9, confirmed).
  - Green with a Diamond Kurumi wins 44% (+42 pts ±14, confirmed).
  - Going from Red 1 to Diamond is worth about +32 pts.
- **Against TW:** all three lose almost everything (0%, 0%, 2%).
- **What Kurumi's star changes:**
  - At Red 1 she does 61% of the damage, lives 17 s and is alive at the end of 12% of fights.
  - At Diamond she does 79%, lives 24 s and is alive at the end of 44%. The rest of Green lives longer with her: Arachne alive at the end 25% of fights, Lilith 17%.
- **The Dark dies together at about 14 s.** Nobody is alive at the end in 98% of fights. Crassus (23%) and Lilith (21%) do most of its damage.

## Teams

| Team | Units (slot) | Overdrive order | Carry | Global | TW | Best / worst (global) |
|---|---|---|---|---|---|---|
| Dark (user) | Pompey 1 (NP), Crassus 3 (NP), Arachne 4, Lilith 6, Atanith 7, Poseidon 8; shadowbane, Punishing Roar + Ultimate Punishment | Lilith, Crassus, Atanith, Pompey, Poseidon, Arachne | Crassus 23%, Lilith 21% | 2% | 0% | XW −0.54 / Otherworld −0.99, Blue −0.96 |
| Green Kurumi, Red 1 | Pompey 1, Lilith 3, Arachne 4, Poseidon 6, Kurumi 7 (star 13, Divinity 0), Chiron 8; jade, Invigorating Roar + Wild Advance | Kurumi, Poseidon, Lilith, Chiron, Pompey, Arachne | Kurumi 61%, Lilith 17% | 12% | 0% | XW −0.03, Red −0.18 / Otherworld −0.99, Blue −0.93 |
| Green Kurumi, Diamond | same, Kurumi star 19, Divinity 1 | same | Kurumi 79%, Lilith 10% | 44% | 2% | XW +0.37, Red +0.20 / Blue −0.85, Otherworld −0.35 |

## What was tested

| Block | Teams | Field | Seeds | Battles |
|---|---|---|---|---|
| Against the fields | Dark, Green Red 1, Green Diamond | global + TW | 4 | 144 + 168 |
| Head-to-head | Green Red 1, Green Diamond vs the Dark | the Dark, both sides | 12 | 48 |

## What was not tested

- Green with Artemis (she stays in Blue: `reports/artemis-check.md`).
- Kurumi at Divinity 3 or 6.
- Overdrive orders of either team.
- Green on the Dark's shadowbane wyrm. Round v38 found jade +0.19 better.
- Wyrmbone Ruins: round v44 found the Green plans about 18 floors deeper than the Dark plan, with a Red 1 Kurumi.

## Results


| vs the Dark | global: win-rate change, label [margin] | tw: win-rate change, label [margin] | who lives / dies |
|---|---|---|---|
| (base) | 2% wins (margin -0.85, 48 battles) | 0% wins (margin -0.96, 56 battles) |  |
| green-kurumi-diamond | +42 pts (±14), confirmed [+0.66] | +2 pts (±4), confirmed [+0.14] | new kurumi: 44% alive at end, 24 s, 79% dmg; lilith 0%->17% alive, 14->14 s; arachne 2%->25% alive, 15->15 s; poseidon 2%->21% alive, 14->16 s; new chiron: 15% alive at end, 15 s, 1% dmg; out: crassus (23% dmg, 0% alive, 14 s), atanith (3% dmg, 0% alive, 14 s) |
| green-kurumi-red1 | +10 pts (±9), confirmed [+0.27] | +0 pts (±0), confirmed [+0.05] | new kurumi: 12% alive at end, 17 s, 61% dmg; new chiron: 6% alive at end, 15 s, 1% dmg; out: crassus (23% dmg, 0% alive, 14 s), atanith (3% dmg, 0% alive, 14 s) |

Margin change by global opponent, against the Dark: Green Red 1: Blue +0.03, Dark +0.18, Green +0.23, Otherworld +0.00, Red +0.67, XW +0.51; Green Diamond: Blue +0.11, Dark +0.69, Green +0.57, Otherworld +0.64, Red +1.05, XW +0.91.

Head-to-head (12 seeds, each side): Green Red 1 wins 12 / 12 attacking (+0.83) and 12 / 12 defending (+0.87); Green Diamond 12 / 12 (+0.86) and 12 / 12 (+0.88).


## Rerun (2026-12-15): Atanith for Chiron, Poseidon's Overdrive off

The user asked for the same comparison with Atanith in Green instead of Chiron (round v45's only confirmed swap) and with Poseidon's Overdrive off in the Dark. Poseidon's Overdrive is also off in both Greens: round v45 found off and on equal there. Same fields, 4 seeds plus 12 head-to-head. Overdrive orders:
- Dark: Lilith, Crassus, Atanith, Pompey, Arachne; Poseidon off.
- Green: Kurumi, Lilith, Atanith, Pompey, Arachne; Poseidon off.

| Team | Global field | TW field | Head-to-head vs the Dark |
|---|---|---|---|
| Dark (Poseidon Overdrive off) | 2% wins (margin −0.85) | 0% | — |
| Green, Red 1 Kurumi, Atanith | **25%** (+23 pts ±14, confirmed) | 0% | won 24 of 24 (+0.87) |
| Green, Diamond Kurumi, Atanith | **44%** (+42 pts ±16, confirmed) | 7% (+7 ±7) | won 24 of 24 (+0.87) |

- **Atanith doubles the Red 1 Green: 12% → 25%** on global (the Chiron version, above, scored 12%). The gains come against Red (+0.40 margin) and XW (+0.31), now both won, and against Green (−0.49).
- **The Diamond Green stays at 44%** on global. Against TW it now wins 7%, up from 2%.
- **The Dark is unchanged: 2%.** Turning Poseidon's Overdrive off doesn't help it. It is still wiped at about 14 s: Crassus does 23% of the damage, Lilith 21%, and nobody is alive at the end in 98% of fights.
- **Best / worst on global:**
  - Green Red 1: Red +0.40, XW +0.31 / Otherworld −0.99, Blue −0.96.
  - Green Diamond: XW +0.59, Red +0.44 / Blue −0.84, Otherworld −0.73.
  - Dark: XW −0.54 / Otherworld −0.99.
- **Carries:** Kurumi does 61% of the damage at Red 1 and 74% at Diamond.


| vs the Dark (Poseidon Overdrive off) | global: win-rate change, label [margin] | tw: win-rate change, label [margin] | who lives / dies |
|---|---|---|---|
| (base) | 2% wins (margin -0.85, 48 battles) | 0% wins (margin -0.96, 56 battles) |  |
| green-kurumi-diamond | +42 pts (±16), confirmed [+0.67] | +7 pts (±7), confirmed [+0.21] | new kurumi: 44% alive at end, 23 s, 74% dmg; lilith 0%->25% alive, 14->15 s; arachne 2%->29% alive, 15->15 s; pompey 2%->27% alive, 14->15 s; poseidon 2%->15% alive, 14->14 s; atanith 0%->21% alive, 14->15 s; out: crassus (23% dmg, 0% alive, 14 s) |
| green-kurumi-red1 | +23 pts (±14), confirmed [+0.44] | +0 pts (±0), confirmed [+0.03] | new kurumi: 25% alive at end, 18 s, 61% dmg; lilith 0%->17% alive, 14->14 s; arachne 2%->21% alive, 15->16 s; pompey 2%->17% alive, 14->14 s; poseidon 2%->17% alive, 14->15 s; atanith 0%->15% alive, 14->15 s; out: crassus (23% dmg, 0% alive, 14 s) |


## Builds changed

None. The Dark's Crassus now runs with his NP, as the user has it.
