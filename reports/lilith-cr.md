# Lilith in Crit Resist armor, Wyrmbone Ruins (cloud check, 2026-12-15)

Asked: Lilith in Crit Resist gear on the existing teams, a very quick test (15 minutes or less).

Change: Lilith's 4 Haste armor pieces (set 205) -> 4 Crit Resist pieces (set 203, 160007-460007); weapon and accessory
(Arcane, 560007 / 660007) kept. On her sheet (30M, start of battle): Crit Resist 118 -> 518 (+400, about 27 points
off the enemy's crit chance against her), Haste 170 -> 150; nothing else moves.

| Team (Lilith's slot) | Fights | Wins: Haste -> Crit Resist | Effect | Label | Lilith |
|---|---|---|---|---|---|
| Dark (slot 6, Overdrive 1st) | 74 | 36 -> 17 | **-26 pts** (±6); 21 wins lost, 2 gained | confirmed worse | damage share 19% -> 14%, alive 99 -> 94 s; enemy HP left 13% -> 25% |
| Green Kurumi + Poseidon (slot 3) | 58 | 34 -> 33 | -2 pts (±7) | no effect | share 13% -> 11%, alive 55 -> 52 s |
| Green Kurumi + Artemis (slot 3) | 52 | 31 -> 32 | +2 pts (±6) | no effect | share 5% -> 4%, alive 24 -> 25 s |

Verdict: keep Haste armor. In the Dark Lilith is a damage dealer who isn't dying (alive about 99 s of the fight), so the
20 Haste she loses costs damage and the extra Crit Resist protects nothing; in Green she dies at about the same time
either way.

How: round v44's teams (`experiments/ruins/teams/`), only the battles of floors 1980-2005 that the base team won 1-7
times in 8 in round v44 (37 / 29 / 26 battles), seeds 0-1, paired with the v44 rows on the same seeds (same data label
`db443523c7c9`). Files: `experiments/lilith-cr/` (make.mjs, run.mjs), `results/ruins/lilith-cr-*.jsonl.gz`.
Not tested: the arena, other floors, Crit Resist substat lines or accessory sets, the Gaia + Hypnos Dark.
