# Round v52: Godking Clash 1v1, every tier-list entry at Red 1 (planned 2026-12-18)

The user: run Red 1 versions of each unit to see which are significantly worse at that level; mark the ones with
unusually large Red 1 losses on the tier list the way the NP gains are marked (no new entries on the chart), and give
the average loss.

## Design

- Each of round v46's 153 entries (106 units; the 47 NP owners with and without their own NP) gets a Red 1 copy
  (`red1.json`, from `make.mjs`): star 13, Divinity 0 (Divinity needs Diamond; user, 2026-12-09). Everything else as
  in v46: 30m tier, site builds, copy 22 (120 s).
- The Red 1 copies fight only round v46's **Diamond** entries (`experiments/v46/spots.json`), both ways, 2 seeds, so
  the chart's field stays as it is. 153 x 153 x 2 x 2 = 93,636 fights.
- Red 1 loss of an entry = its win rate against the Diamond field at Diamond (block A, same seeds) minus
  at Red 1 (this round), against the same opponents, each unit weighted once (an NP owner's two entries averaged), its
  own unit left out. About 600 fights per entry, so the noise on one entry's loss is about 2-3 points.
- At Red 1 a Noble Phantasm keeps its Purple 6 part (star 12) and loses its Red 6 (star 18) and Divinity 3 parts; the
  hero's star-19 talent tier (e.g. Tohka's and Kurumi's L7) and every Divinity effect are gone.
- **CP** (user, 2026-12-18): a Red 1 unit has about 10% less CP than at Diamond, so the Red 1 copies fight at 9M CP
  against the Diamond entries at 10M (`--power roster`, `diamond.json`). Godking scales every hit by the CP gap (CP
  formula 901; at 9M vs 10M about -12% on the Red 1 unit's hits and +14% on the hits it takes, by the formula), so the
  loss measured is kit and stats plus that CP gap. Block A (the baseline) is Diamond vs Diamond at equal CP, as in v46.

## Seasons off (user, 2026-12-18)

No season theme: the user judged their effect too small to matter (round v46: a unit moves at most a few points between
themes). Round v46 has no season-less grid, so block A first plays the 153 Diamond entries against each other without a
season (46,512 fights, the baseline; also a season-neutral version of the tier list), then block B the Red 1 copies
against them (93,636 fights). About 140,000 fights, ~3 hours on 2 workers at round v46's ~800 a minute.

## Pilot (cloud, 2026-12-15 code, 1 seed)

Kurumi and Loki (NP) at Red 1 against Artemis, Kurumi and Loki (NP) at Diamond: both beat Artemis, lose to the
Diamond Kurumi and Loki; Red 1 Kurumi's Max HP 5.56M vs 6.46M at Diamond (-14%, as measured before).

## Read-out

`analysis/godking_red1.py` (written for the results): per entry the Red 1 loss, the average over all entries, and marks
for unusually large losses, then the tier-list canvas and the searchable page get the marks and a Red 1 column.

CP check (cloud, 1 seed): Red 1 Kurumi at 9M vs 10M against Artemis and Tohka gives different fights from the same
matchups at equal CP (the gap is applied).
