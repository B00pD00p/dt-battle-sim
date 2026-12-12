# Round v36: Tohka, Green and Hera on the 2026-12-11 site data

Planned 2026-12-11. User: "We don't have to rerun all tohka results but the ones you mentioned would be good."

hideoutgacha redeployed on 2026-12-11 (`docs/mechanics-notes.md`, "Site update 2026-12-11"). Tohka's kit changed
(Twin Slash's debuff -40 flat armor -> -40% armor, barrier fields centred on ally heroes only, saves no longer
triggered by the wyrm), Hera's faction allies gained a debuff cleanse, Xuan Wu's starting stacks became undispellable,
Hypnos's Dream locks less, Hel can knock Vivian off. A cloud first look (4-8 seeds) had Blue Tohka slipping against
Green Kurumi; not settled. About 46,800 of the 104,500 stored battles had Tohka in them, all on the old data.

All at 30M. Rebuild the team copies with `python3 -I experiments/v36/make.py`. About 1,870 battles (~13 minutes at
144 a minute, ~18 with the self-test).

| Block | Command (overnight-plan.txt) | Battles | Old-data reference |
|---|---|---|---|
| A1 | league `teams-global`, 12 seeds | 360 | Same command on the old data in the cloud, 2026-12-11 (`results/v36-old-league-global*`); round v25 (6 seeds) |
| A2 | league `experiments/v31/field` (the optimized global field), 12 seeds | 360 | Same, cloud (`results/v36-old-league-v31field*`) |
| B | league `teams-tw-field`, 8 seeds | 336 | Round v35's TW league: same command and seeds on the old data (`results/v35-tw-league*`) |
| C1 | `blue/` (field Blue, Tohka slot 0; round v29 lead, Tohka slot 4 + loadout) vs `teams-global`, 12 seeds | 240 | Round v29 follow-up: lead +0.19 vs the field |
| C2 | `green/` (base, Caesar 2 + Atanith, Caesar 2 + Hitomi) vs the lead Blue (`opp/`), 24 seeds | 144 | Round v30: base -0.79, Caesar 2 + Atanith +1.19 over base, same 24 seeds |
| D | `hera/` (user's Otherworld with Lupin; Hera for Loki; Hera for Asmodeus) vs `experiments/v31/field`, 12 seeds | 432 | Round v34: Hera for Loki +0.42 (fresh +0.35), for Asmodeus +0.25 (fresh +0.31) |

Questions:
- Does Blue Tohka gain or lose on the new data, and in which matchups? (A1, A2, C1; per-unit damage with
  `analysis/team_units.py`.) Expected: the -40% shred raises her team's physical damage; the barrier placement change
  may cost survival. The first look leaned negative.
- Does the slot-4 lead still beat the field Blue, and do Green's counters still beat it? (C1, C2.)
- Does Hera's new cleanse make Red and the Hera Otherworld leads stronger? (A2's Red, D.)
- How far does the TW field move (Tohka in Blue / Dark / Green / Light, Hypnos's lighter Dream, Morgana's NP in Red)? (B vs v35.)

Results (2026-12-12; full write-up in `docs/findings-archive.md`, "Round v36 results"; old-data references on the same
seeds in `results/v36-old-*` and `results/v35-tw-league*`):

| Block | Old data -> new data (paired diff ± SE) |
|---|---|
| A1 global league | Green +0.54 -> +0.62 (+0.08 ±0.04); Blue +0.12 -> +0.10 (-0.02 ±0.06), but Blue vs Green -0.31 ±0.15 and Blue vs XW +0.23 ±0.14; others within ±0.05 |
| A2 optimized global league | nobody moved (all within ±0.05); slot-4 Blue vs Green unchanged |
| B TW league | Blue -0.12 ±0.08, Green -0.12 ±0.06, Light +0.11 ±0.05, Red +0.09 ±0.04, Dark +0.08 ±0.08; Blue attacking Dark -0.95 ±0.35 |
| C1 Blue lead vs field | +0.50 -> +0.51 (lead - field +0.41 ±0.06); the update didn't change it |
| C2 Green counters vs lead Blue | Caesar 2 + Atanith +0.40 -> +0.13 (-0.27 ±0.13); base and Hitomi -0.04 / -0.08 |
| D Hera leads | unchanged: for Loki +0.19 -> +0.18, for Asmodeus +0.02 -> +0.01; base -0.05 ±0.02 (vs Blue-opt) |

Why the slot-0 Blue lost to Green: Tohka -25% damage in that matchup; the 2026-12-11 revert runs point at the barrier
placement (her projectile-destroying field now centres on ally heroes). Twin Slash's -40% armor lands on about 2
enemies per battle (`analysis/tprobe.mjs`), so it is a small effect.

Pace: 1,872 battles in about 15 minutes (125 a minute; the TW league about 84 a minute), estimate was 13 + 3.
