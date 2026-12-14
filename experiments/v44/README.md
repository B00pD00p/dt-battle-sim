# Round v44 (2026-12-14; results in reports/v44.md): Wyrmbone Ruins frontier per account plan, 8 seeds

User request (2026-12-14): push Wyrmbone Ruins past floor 2000 with Blue Tohka, Dark and the Otherworld, and see how much
deeper Green Kurumi goes (Artemis in Green or Blue). Team CP 30M (the 30m tier). "Just test the new blue team": Blue
Tohka, no calibration against today's pre-Tohka lineup (user is on floor 1567).

Why: round v43 (cloud check, 2 seeds) put the plans with Green at about floor 2002 and plan A (Blue, Dark, Otherworld)
at 1800, but 2 seeds are too few for battles that can be retried: floor 1800 looked closed for the Dark at 2 seeds and
was won 9 times in 16 (42% per attempt for plan A). This round gives every team 8 tries at every battle near the
frontier, so `analysis/ruins_plans.py` can give a per-attempt chance and the expected number of tries per floor.

Teams: `experiments/ruins/teams/` (make.py there): `blue-artemis`, `blue-atanith` (Blue with Atanith for Artemis),
`dark`, `ow-gullveig`, `green-poseidon`, `green-artemis` (Kurumi Red 1). Plans: A blue-artemis + dark + ow-gullveig;
B green-poseidon + blue-artemis + ow-gullveig; C2 green-artemis + blue-atanith + ow-gullveig.

Blocks (overnight-plan.txt):
- A. Floors 1940-2012, every floor, every battle, the six teams, 8 seeds: 10,512 fights.
- B. Floors 1805-1935 every 5, plan A's three teams, 8 seeds: 1,944 fights (where between 1800 and 1940 plan A thins out).

Read-out: `python3 -I analysis/ruins_plans.py results/ruins/v44-*.jsonl` (per floor: chance per attempt, tries, the
assignment) and `analysis/ruins_units.py` for carries. Questions: highest floor per plan with a reasonable number of
tries; Artemis in Green or Blue (B vs C2); which team is the limit at each plan's frontier.
