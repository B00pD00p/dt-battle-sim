# Round v35: the user's future teams against the TW field (30M)

User request (2026-12-11): how weak will the Otherworld be once Asmodeus's and Loki's NPs come out, and the Dark with
Gaia and Hypnos? Compare to TW teams, since these are in the future.

Teams (`teams/`, rebuild with `python3 -I experiments/v35/make.py`; details in its docstring): the user's Otherworld
with Lupin, with Asmodeus's NP, Loki's NP or both out (`"npOut": true`, new in `sim/scenario.mjs`: that hero's NP treated
as released on global, with the Divinity owning an NP gives); Hera for Loki with and without Asmodeus's NP; the user's
Dark now and with Gaia + Hypnos (neither owns an NP in the data, so no NP assumption there); Green Kurumi (user's units)
and Blue Tohka for reference.

Runs:
1. `league teams-tw-field`, 8 seeds: the TW field's own round robin (336 battles). Places the TW teams on the same
   scale as the user's teams, and is the first TW league since Claude's Reflect and TW Blue were moved to legal slots.
2. `compare teams/ --field teams-tw-field`, 12 seeds (1,680 battles): the user's teams against the TW field.
3. `compare teams/ --field experiments/v31/field`, 8 seeds (944 battles; Blue skips its mirror): the same teams
   against today's global field.

About 2,960 battles, about 21 minutes at 144 battles a minute (the PC's pace with the default mode, 2026-12-11), a
little more because TW fights run longer: about 25 minutes with the self-test.

Reading: a TW team's league margin is its average against the other six; a user team's margin is its average against
all seven. Report with `python3 -I analysis/team_units.py results/v35-vs-tw.jsonl`.
