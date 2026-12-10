# Arena calibration (testing plan item 3)

Log real arena fights in `fights.csv`; the simulator plays each one (same units and formation, both at the 30M tier)
and we check how often it predicts the winner, and whether damage shares look like the game's.

One row per fight (the first row is an example; replace it):
- `mode`: `attack` or `defense` (you attacking or defending). `result`: `win` / `loss`. `length_s`: fight length if shown.
- Your team: either `my_team_file` (a file in this repo, if your team matches it) or `my_units` + `my_wyrm`.
- Units: `slug@slot`, space separated. Slots 0-8: 0 / 1 / 2 = front column (top, middle, bottom), 3 / 4 / 5 = middle
  column, 6 / 7 / 8 = back column. Slugs as in the team files (e.g. `kurumi-tokisaki`, `azure-dragon`); unit names are
  fine too and get matched. Wyrm: `nymph_dragon`, `jade_dragon`, `heavenglow_dragon`, `blazing_dragon`,
  `nethercrypt_dragon`, `shadowbane_dragon`.
- Opponents use the site's default builds (gear, subclass, relic): their real builds aren't visible.
- Optional: power of both teams; end-of-fight damage share per hero (`slug:percent`), if the result screen shows it.
- Screenshots of the formation / result screens work too: Claude can fill the rows from them.

Then: `python3 -I analysis/arena_setup.py` writes one folder per fight and `experiments/arena/plan.txt` (paste its
lines into the overnight plan); after the run, `python3 -I analysis/arena_calibration.py` reports, per fight, the
simulator's win chance for your side in that role, and overall the Brier score and calibration (predicted vs actual
win share by bin). 20-30 fights give a first read.
