# Cloud check (2026-12-16, 30M): the proposed Otherworld vs the TW Otherworld vs the user's current one

## Asked

- How does the proposed Otherworld (round v51) compare to the TW Otherworld and the one the user runs now? Few tests.
- User (2026-12-16): the global field's Otherworld (`teams-global/ow-global.json`: Salome, Asmodeus, Urd, Spimo,
  Venus, Lupin) isn't legal on global: Salome's NP isn't out there, and Urd isn't on global (expected after Hypnos).

## Verdicts

- **Proposed (Poseidon flex) is far ahead of the current team**: global 89% wins (+0.60) vs 25% (-0.51); TW 31% (-0.45)
  vs 1% (-0.94). Head-to-head the proposed team wins 12 of 12 (+0.96).
- **The TW Otherworld is a level above both**: global 97% (+0.90), TW 58% (+0.11); it beats the proposed team 12 of 12
  (+0.95) and the current one 12 of 12 (+1.00). Its extra pieces are Urd (19-22% of the damage) and Venus (23-26% of
  the healing); the whole team is alive at the end of 96% of global fights.
- Without the illegal global Otherworld in the field: current 30% (-0.41), proposed 98% (+0.78), Lupin version 100%.

## What was tested

| Team | Units (slot, Overdrive order) | Field | Seeds | Battles |
|---|---|---|---|---|
| Current (`owc-cur`) | Kotori 1 (5th, Martyr), Asmodeus 3 (1st), Faust 4 (off), Spimo 6 (first), Gullveig 7 (3rd), Loki 8 (4th); global NPs only (no Asmodeus / Loki NP) | `teams-global`, `teams-tw-field`, proposed head-to-head | 0-5 | 168 |
| TW Otherworld (`owc-tw`) | `teams-tw-field/otherworld.json`: Gaia 1, Asmodeus 3, Urd 4, Spimo 6, Venus 7, Loki 8 (Urd first) | same (its own mirror skipped) | 0-5 | 156 |
| Proposed (`o51-pos`) | round v51: Gaia 0, Kotori 1, Asmodeus 3 (NP), Spimo 6 (NP, AS lines), Poseidon 7 (NP, Overdrive off), Loki 8 (NP, ATK lines) | rows from round v51 (PC, same engine and data hash `788f90ecb393`) | 0-5 | (v51) |

## What was not tested

- The current team with Poseidon (he's in the user's Dark) or with Lupin (2026-12-31; round v51's Lupin version is the
  proposed team with Lupin, not this one).
- The global field still holds the illegal Otherworld; replacing it needs a legal version (not done here).
- Fresh seeds for the proposed team (its seeds 0-5 were round v51's).

## Results

| Team | Global | Global without its OW | TW | Carry | Best / worst |
|---|---|---|---|---|---|
| Current | 25% (-0.51) | 30% (-0.41) | 1% (-0.94) | Loki 31-36% | Dark +0.25 / OW -0.99, Green -0.81 |
| Proposed (Poseidon) | 89% (+0.60) | 98% (+0.78) | 31% (-0.45) | Loki ~42% | Blue +0.91 / OW -0.29; TW: Red +0.63 / Dark, Gaia-Hypnos -0.96 |
| Proposed (Lupin) | 83% (+0.57) | 100% (+0.88) | 31% (-0.40) | Loki ~44% | OW -0.97 |
| TW Otherworld | 97% (+0.90) | 100% (+0.98) | 58% (+0.11) | Loki 32-33%, Urd 19-22% | Red +0.94 / Blue -0.85 |

## Next

- A legal global Otherworld for `teams-global` (user's call on its units).
