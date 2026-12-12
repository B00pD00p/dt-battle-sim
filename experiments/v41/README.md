# Round v41: the user's Dark and Otherworld: wyrmspells, more TW swaps, Crassus's slot, gear / substats / relics (30M)

User requests (2026-12-12): try roars and specials other than Punishing Roar + Ultimate Punishment for the Dark; TW
swaps for the Otherworld not tested before; Crassus moved to other slots (the back row for a cheaper Overdrive and a
safer spot); gear, substats and relics (for units without a usable NP) for both teams. Generator: `make.py` (all
choices in its docstring).

**Setup change**: from this round, global sides run without Crassus's Molten Gold Crown and Lilith's Embrace of
Rebirth (user: TW meta, not global; dtwiki marks the Crown global, the Embrace not), except in the Gaia + Hypnos
Dark, a TW-meta forecast, where both stay on (user, 2026-12-12). Every global result before
(rounds v16-v40 with Crassus or Lilith: the field Dark and Green, the user's Dark and Green Kurumi) ran with them on.

| Block | Teams | Field | Seeds | Battles |
|---|---|---|---|---|
| A. Roar x special, both Dark versions (`wyrmspells/`) | 64 | global | 3 | 2,304 |
| B. Otherworld TW swaps (`ow-swaps/`): Gaia / Hypnos / Tohka in the Lupin version; every TW unit as a second swap on top of Hera for Loki | 58 | global + TW | 2 | 3,016 |
| C. Crassus's slot, both Dark versions (`crassus/`) | 12 | global + TW | 4 | 1,248 |
| D. Gear / substat / relic / subclass screens (`screen-dark/`, `screen-ow/`) | 241 + 241 | global | 2 | 11,568 |

About 18,140 battles: about 2.5 hours at the planning pace (global field 125 a minute, TW field 107), about 1 hour 55
minutes at round v39's measured 159 a minute. Runs after round v40 (about 20 minutes).

## Reading the results

    python3 -I analysis/screen_fit.py results/v41-screen-dark.jsonl experiments/v41/screen-dark --pairs 8
    python3 -I analysis/screen_fit.py results/v41-screen-ow.jsonl experiments/v41/screen-ow --pairs 8

A / B / C: paired difference to each folder's base, per field (as rounds v34 / v39). Leads get fresh seeds next round.
