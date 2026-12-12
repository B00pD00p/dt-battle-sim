# Round v39: TW unit swaps for the user's Dark; loadout screens for the Dark and the Otherworld (30M)

User request (2026-12-12): check TW units as swap upgrades for the Dark, optimize the Dark's artifacts and wyrmspells
and the Otherworld's artifacts, overnight, with multi-change testing. Multi-change screens are used for the item
choices (artifacts, wyrmspells, Overdrive order: many small, roughly independent changes); unit swaps stay one at a time,
because multi-change screens missed interactions between unit swaps (rounds v27, v30). Generator: `make.py` (all
choices in its docstring). Runs on the 2026-12-11 site data.

| Block | Teams | Field | Seeds | Battles |
|---|---|---|---|---|
| A1. TW swaps, Dark today (`swaps-now/`) | 61 (base + 60) | global (`experiments/v31/field`) | 2 | 1,464 |
| A1. same | | TW (`teams-tw-field`) | 2 | 1,708 |
| A2. TW swaps, Dark with Gaia + Hypnos (`swaps-future/`) | 50 (base + 49) | global | 2 | 1,200 |
| A2. same | | TW | 2 | 1,400 |
| B. Dark loadout screen (`screen-dark/`): defense aura (5), roar (5), special (3), Overdrive order (5), 9 artifact slots (1-2 alternatives each) | 121 | global | 2 | 2,904 |
| C. Otherworld artifact screen (`screen-ow/`): 9 artifact slots (1-2 alternatives each) | 121 | global | 2 | 2,904 |

About 11,580 battles, about 1 hour 40 minutes at the PC's measured pace (global-field screens about 125 a minute,
TW field about 107 a minute, round v34 / v35), plus the self-test.

Swap candidates (TW side, in the simulator data, not used by the user's other teams, not Dead or Alive collab, not SSR):
Gaia and Hypnos (today's base only), Galahad, Drake, Hercules, D'Artagnan, Erato, Zeus, Catherine (Yekaterina), Hera,
and Urd (dtwiki: not on global, but the repo's global field uses her; to check). Hera is also the Otherworld's best TW
lead, so she can't fill both teams.

Artifacts: each unused artifact is offered in one slot of the same size (3x2, 2x2 or 3x4), so every option reads as
"this artifact instead of that one" and no combination holds an artifact twice (`analysis/screen_design.py` now also
rejects any design row that would). The Elysian Cup stays (the one UR at 30M). Wyrmspells: Purging Roar and Punishing
Frenzy aren't in the live game (not on dtwiki), so they're out.

## Reading the results

    python3 -I analysis/screen_fit.py results/v39-screen-dark.jsonl experiments/v39/screen-dark --pairs 8
    python3 -I analysis/screen_fit.py results/v39-screen-ow.jsonl experiments/v39/screen-ow --pairs 8
    python3 -I analysis/screen_confirm.py results/v39-screen-dark.jsonl experiments/v39/screen-dark experiments/v40/confirm-dark

Swaps: paired difference to each folder's base, per field (as round v34). Leaders of everything get a fresh-seed
confirmation round before they're reported as results.
