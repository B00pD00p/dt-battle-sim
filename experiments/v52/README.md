# Round v52: Godking Clash 1v1, every tier-list entry at Red 1 (planned 2026-12-18)

The user: run Red 1 versions of each unit to see which are significantly worse at that level; mark the ones with
unusually large Red 1 losses on the tier list the way the NP gains are marked (no new entries on the chart), and give
the average loss.

## Design

- Each of round v46's 153 entries (106 units; the 47 NP owners with and without their own NP) gets a Red 1 copy
  (`red1.json`, from `make.mjs`): star 13, Divinity 0 (Divinity needs Diamond; user, 2026-12-09). Everything else as
  in v46: 30m tier, site builds, equal CP (10M each), copy 22 (120 s).
- The Red 1 copies fight only round v46's **Diamond** entries (`experiments/v46/spots.json`), both ways, 2 seeds, so
  the chart's field stays as it is. 153 x 153 x 2 x 2 = 93,636 fights a season.
- Red 1 loss of an entry = its win rate against the Diamond field at Diamond (round v46, same season, same seeds) minus
  at Red 1 (this round), against the same opponents, each unit weighted once (an NP owner's two entries averaged), its
  own unit left out. About 600 fights per entry per season, so the noise on one entry's loss is about 2-3 points.
- At Red 1 a Noble Phantasm keeps its Purple 6 part (star 12) and loses its Red 6 (star 18) and Divinity 3 parts; the
  hero's star-19 talent tier (e.g. Tohka's and Kurumi's L7) and every Divinity effect are gone.
- **Equal CP**: this measures what the unit's kit and stats lose. In the game a Red 1 unit also shows a lower CP, and
  Godking scales every hit by the CP gap (CP formula 901: a 10% gap is about ±14% damage at this level), so real Red 1
  fights lose more than these numbers. The game's CP formula isn't in the battle data.

## Seasons

The plan runs the current season (wild = season 4) first, about 2 hours on 2 workers at round v46's pace (~800 fights a
minute). The other five seasons are in the plan as commented lines (~2 h each, ~10 h in all): round v46 showed the
season moves a unit by at most a few points, so wild alone should rank the Red 1 losses; the others are there if the
user wants the six-season average.

## Pilot (cloud, 2026-12-15 code, 1 seed)

Kurumi and Loki (NP) at Red 1 against Artemis, Kurumi and Loki (NP) at Diamond: both beat Artemis, lose to the
Diamond Kurumi and Loki; Red 1 Kurumi's Max HP 5.56M vs 6.46M at Diamond (-14%, as measured before).

## Read-out

`analysis/godking_red1.py` (written for the results): per entry the Red 1 loss, the average over all entries, and marks
for unusually large losses, then the tier-list canvas and the searchable page get the marks and a Red 1 column.
