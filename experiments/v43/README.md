# Round v43 (cloud check): Wyrmbone Ruins, first look at the user's account plans (2026-12-14)

User request (2026-12-14): simulations for pushing Wyrmbone Ruins, especially past floor 2000, with Blue Tohka, Dark and
the Otherworld, and how much deeper Green Kurumi goes (Artemis in Green or in Blue). Team CP 30M by default; at the 55M
and 80M tiers, 55M and 80M CP. The user is on floor 1567.

Setup: base teams in `experiments/ruins/` (`make.py`, reused by later ruins rounds). `sim/ruins.mjs` (the site's engine, checked identical to the site on 12 fights; `docs/mechanics-notes.md`,
"Wyrmbone Ruins"). Teams from `experiments/ruins/make.py` (sources in its docstring): `dark`, `blue-artemis`, `blue-poseidon` /
`blue-atanith` / `blue-crassus` (Blue with that unit for Artemis), `ow-gullveig`, `green-poseidon`, `green-artemis`
(Kurumi Red 1). Each team ran every battle of every floor; `analysis/ruins_plans.py` then picks, per plan and floor, the
best assignment of the plan's three teams to the three battles. Plans: A Blue Artemis + Dark + OW; B Green Poseidon +
Blue Artemis + OW; C1-C3 Green Artemis + Blue Poseidon / Atanith / Crassus + OW. 2 seeds per fight: a battle "won at
least once" is a weak signal, and floors between the ones run weren't checked.

Runs (`results/ruins/`): `sweep30-*` floors 1800-2500 every 50 at 30M; `fine30-*` floors 2002-2040 every 2 at 30M;
`tier55m-*` / `tier80m-*` floors 2000-2120 every 5 at the 55M / 80M tier and CP. Floors below 1800 need table shards
the cloud copy doesn't have yet (`docs/data-sources.md`).

Not tested: floors below 1800 (so no check yet against the user's real floor, 1567); Kurumi at other ranks; other
Otherworld flex picks; Gaia / Hypnos; builds tuned for the ruins.
