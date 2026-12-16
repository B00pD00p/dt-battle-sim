# Round v46: Godking Clash 1v1 tier list (30M)

**Revised again 2026-12-15 (user): the tier list is the average over the six seasons (each season's standouts listed apart, 5+ points off a spot's average), and units whose NP is worth 15+ points are flagged ‡ (8-14: †). All six seasons get the two-spot grid.**

**Revised 2026-12-15 (user): every unit that owns a Noble Phantasm gets two spots on the tier list, with and without it,
whether or not the NP is out on global (availability is a label: dtwiki's NP tags are not a source; evidence found
online is in `sim/np-availability.json`).** The grid is now 145 spots (98 units, 47 of them NP owners) against each
other, both ways, 2 seeds: 41,760 fights per theme, six themes (`spots.json`; the plan below). The first plan's blocks
(A: global NPs, B: no NPs) ran in part; their fights are reused where name and build match. A spot's win rate is its
mean against the 97 other units, each unit weighted once (an NP owner's two spots averaged). Report:
`python3 -I analysis/godking_tiers.py --units experiments/v46/units.json --spots experiments/v46/spots.json wild=results/godking/v46-wild.jsonl ...`

The first plan, kept for the record:

User (2026-12-15): a tier list of which units are strongest / weakest in Godking Clash 1v1, with and without Noble
Phantasms, on hideoutgacha's default builds (most players don't regear for Godking); test every faction theme (the
current season is wild). Godking specialised builds come after the tier list.

**Theme labels (corrected 2026-12-15)**: the data doesn't name the season themes. This round first labelled them in
faction order (season 1 elemental, 2 wild, 4 sanctum); measured from the grids, season 1 favours sanctum, 2 elemental,
3 arcane, 4 wild, 5 otherworld, 6 illusion. Where this README says "wild" for the first plan (blocks A and B, the
pilot, the NP check) it means season 2, the elemental theme. The result files were renamed by theme on 2026-12-15
(`v46-elemental.jsonl.gz` = season 2, `v46-sanctum` = season 1, `v46-wild` = season 4); the PC's copies keep the old names.

Format (user): 10 registered units fight a 10-round Swiss of single 1v1s in the order set (each unit once); the top 8
play single-elimination rounds where each side brings 3 units that enter one at a time (a strong first unit can sweep
all 3; screenshot: quarterfinal / semifinal / final lineups of 3 plus a substitute). Units can't be reused. The
simulator's Godking stage (copy type 16) runs both: a side is a queue (`docs/mechanics-notes.md`, "Godking Clash").

Setup (generator `make.mjs`, its header has the reasons):
- 98 units: every unit that can be fielded on global (TW-only left out; units with a scheduled global date are in, as
  forecasts). Lower-rarity versions that share a name: `cleopatra-6503`, `medusa-5503`, `oberonnie-1403`.
- 30m tier (Diamond, Divinity 1, Divinity 3 with a Noble Phantasm out on global, NP rank 1), site builds, no wyrm, no
  artifacts (user: their effects are off in Godking; the account-wide Courage / Intelligence / Justice / Hope values
  stay, as in the engine), copy 22 (120 s; the user's video shows a 2:00 timer).
- Equal CP on both sides (10M each): a tier list at equal investment. In game each unit shows its own CP (about 3.3-4.2M
  on the user's lineup) and every hit is scaled by CP formula 901 (10% CP gap = about ±14% damage at this level), so
  real fights between unequal units move from these numbers.
- Every pair both ways (the left side, CampId 1, enters first), 2 seeds: 4 fights per pair, 388 per unit.

Blocks (overnight plan): A. wild theme (season 2) with NPs, 19,012 fights; B. wild without NPs (`--no-np`: the 36
units whose NP is out on global get the class's generic relic and Divinity 1; fights between two unchanged units are
reused from A), 11,448 new fights; C. the other five themes (seasons 1, 3, 4, 5, 6) with NPs, 95,060 fights. About
125,500 fights; the pace on the PC is a guess (~1,500 a minute, so ~85 minutes).

What the cloud pilot showed (16 units, wild, 2 seeds; leads only): Urd 97%, Kurumi 92%, Tohka 78% ... Venus 0%.
Artemis's opening Darkmoon also covers herself in a 1v1: about 30 of the 97 units die to her in ~7 s without landing
a hit (they can't target her).

Read-out (cloud, after the results come back): tier list per theme from the win-rate grid (mean win rate against the
field, opponents beaten, ±SE), NP on vs off per unit, the theme moves per faction, best / worst matchups per unit, and
"sweep" value for the top-8 format (HP left after a win). Not tested here: real per-unit CP, the user's own builds,
3-unit queues (a follow-up on the top of the list).

Cloud check (2026-12-15, while the PC ran A-C): the five units whose NP the user ruled off global but dtwiki marks
global (Athena's Aegis Shield, Ares's Fist of Destruction, Asmodeus's Lust box, Crassus's Molten Gold Crown,
Poseidon's Trident; Loki's and Lilith's are marked not global there too) **with** their NP (`npOut`, roster
`np-extra.json`) against the whole field, wild, 2 seeds, both ways (1,940 fights, ~330 a minute in the cloud):
Ares 91% (89 of 98 beaten), Athena 74%, Asmodeus 74%, Poseidon 64%, Crassus 53%
(`results/godking/v46-np-extra-wild.md`). Athena was 18% without hers in the 16-unit pilot.

## Revision 3 (2026-12-15 15:04): every unit, two workers

The user: add every unit we have (Urd is in, and she came out after Gaia and Hypnos). The 8 TW-only units (D'Artagnan,
Drake, Gaia, Galahad, Honoka, Hypnos, Kasumi, Marie Rose; none has its own Noble Phantasm in the data) join the roster:
106 units, 153 spots, 46,512 fights per theme; `units.json` marks them `twOnly` and the report and page tag them "TW".
The six Godking lines run first and on 2 battle workers (`--workers 2`); the rest of the plan stays on one core.
