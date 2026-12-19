# Round v53: Guild Conquest, the four teams of four next to the user's Otherworld (planned 2026-12-18)

**Mode** (`docs/mechanics-notes.md`, "Guild Conquest and Union Conquer"): the account's five teams fight one boss
together for 120 s, and the score is the damage dealt. The five teams are one main team of six with the wyrm and four
teams of four with no wyrm. No hero is used twice; no class appears twice within a team of four. Global units only
(user, 2026-12-18).
**Main team:** the user's global Otherworld (`experiments/ruins/teams/ow-gullveig.json`). Kotori 1, Asmodeus 3, Faust 4 (Overdrive
off), Spimo 6, Gullveig 7, Loki 8; nethercrypt wyrm, Summoning March. The user says it's a very good main team.

## What's already known (cloud, 2026-12-18)
- `make_probe.py` / `probe.json`: each global unit with three weak partners (Drasill, Asteros, Caligula) as the only
  team of four (seeds 0-1, bosses 99009 and 99016; `results/v53/probe-cloud.*`). Those teams were wiped every time and
  dealt 0.01-0.26B against the Otherworld's 4.2-4.4B, so the differences were noise (SD 0.22B). Lesson: a team of four
  needs a guardian and a priest to stay alive long enough to matter.
- `check-l0.json` (seeds 0-3, both bosses; `results/v53/check-l0-cloud.*`):
  - Main team alone: 4.39B.
  - L0 (below): 6.97B, +2.58B (±0.15).
  - The user's own units split into four teams: 6.42B, -0.55B (±0.09) against L0.
  - In L0 the teams of four deal 1.8B themselves and the Otherworld gains 0.77B (it loses 0.3 heroes instead of 2.1).
  - Spimo is 30% of all damage, Loki 21-22%, Asmodeus 11%. Aibell and Hel deal 5-6% each.

## This round (PC): one-change screen around L0
L0 (judgment, a guardian and a priest in every team of four):

| Team | Units (slot, Overdrive order) |
|---|---|
| T2 | Xuan Wu 1 (3rd), Tohka 4 (2nd), Artemis 6 Ranger (1st), Ophelia 8 (4th) |
| T3 | Pompey 1 (4th), Lilith 3 (2nd), Kurumi 7 (1st), Atanith 8 (3rd) |
| T4 | Salome 1 (4th), Saad 3 (3rd), Aibell 6 (1st), Morgana 8 (2nd) |
| T5 | Caesar 1 (4th), Azure Dragon 4 (2nd), Poseidon 6 (1st), Hel 8 (3rd) |

`make.py` writes `screen.json`, 193 cases:
- every global unit not in the lineup swapped into each same-class slot of a team of four;
- each of the 16 units taken out.

Bosses 99009 (copy 9200201: sets 2, 4, 5) and 99016 (9200301: set 3), no round theme, 30m, seeds 0-3: 1,544 battles.
Read-out: `node sim/conquest.mjs experiments/v53/screen.json --seeds 4 --out results/v53/screen.jsonl --report` (paired against L0).

## Not tested / known limits
- The four teams of four stand on the main team's formation slots in the model, not in their own sectors as in game.
  Boss area hits reach more of them than they would (`docs/mechanics-notes.md`).
- No round theme, no "Today's Meta" faction boost, no mercenaries.
- Two of the 15 bosses only. The main team stays as it is, and the formations of the teams of four are set by class.

## Files on the PC
The boss rows are in `local\site\Copy.4.json.gz`, `Copy.5.json.gz`, `CopyEnemy.4.json.gz` and `Monsters.6.json.gz`. On the
PC these are reduced files holding only the Guild Conquest rows (with `.note` files). The PowerShell line in
`docs/data-sources.md` replaces them with the site's real files, which hold the same rows.
