# Round v51 (planned 2026-12-15): a new Otherworld with Gaia, and which sixth unit

User (2026-12-15): a new Otherworld: Gaia, Kotori, Asmodeus (NP), Spimo (NP), Loki (NP), plus Poseidon / Faust /
Gullveig / Drake with NPs where they have one; the current best Otherworld wyrmspells; quick tests of Overdrive orders,
positions and artifacts; against both the global and the TW field.

Start: round v42's best Lupin Otherworld, Gaia for Faust (`experiments/v42/ow-swaps/o41l--gaia-for-faust.json`; +35 pts
global, +15 TW over the Lupin team on fresh seeds), with the flex unit in Lupin's place. Generator: `make.py` (its
docstring lists every choice).

## Team (base)

| Slot | Unit | Build | Overdrive |
|---|---|---|---|
| 0 (front top) | Gaia | site default (HP armor, Tome + Starlight, Elven Greatshield; she owns no NP) | 6th |
| 1 (front middle) | Kotori | her real build: Martyr, HP armor, Meow-Meow Fist + Spirit Turtle Talisman, Star Crystal Greathammer | 5th |
| 3 (middle top) | Asmodeus | site default; **NP on** (Original Sin Blind Box: Lust, `npOut`: TW-only so far) | 2nd |
| 6 (back top) | Spimo | site default + 6 Attack Speed lines (round v42 "worth doing"); NP Ring City Insignia | 1st |
| 7 (back middle) | flex: Poseidon (NP Trident, `npOut`), Faust (Elementalist, NP Bottled Homunculus), Gullveig (own NP) | site default | 3rd; Poseidon and Faust off (as in the user's Otherworld, round v31) |
| 4 (middle middle) | flex: Drake (warrior, so not back row; owns no NP) | site default | 3rd |
| 8 (back bottom) | Loki | site default + 6 ATK lines (round v42); **NP on** (Horned Helm, `npOut`) | 4th |

Nethercrypt: Agility Aura, Reflect Aura, Soulguard Roar, Summoning March (round v47: nothing beats them). Artifacts:
Golden Fleece, Cupid's Arrow, Sealed Magic Bottle, Anubis Scales, Zeus's Thunder, Anka Rune, Elysian Cup, Holy Grail,
Spear of Longinus, Dreamcatcher. Relics checked on the PC with `buildSide`: own NPs on Asmodeus, Loki, Poseidon, Spimo,
Faust, Gullveig.

Server note: Gaia and the Asmodeus / Loki / Poseidon NPs aren't on global, and Drake is TW-only, so against the global
field this is a forecast team.

## Blocks

| Block | Teams | Field | Seeds | Battles |
|---|---|---|---|---|
| A. Which flex (`flex/`): the four bases + the Lupin version (reference: the global unit due 2026-12-31) | 5 | `teams-global` (6) and `teams-tw-field` (7) | 0-5 | 780 |
| B. Quick screen per flex (`screen/`, 4 x 24 files): Overdrive order (Asmodeus / Loki / flex / Kotori / Gaia first; flex Overdrive on or off), positions (Gaia and Kotori swapped; Gaia 2; Asmodeus 4 or 5; Asmodeus front with Gaia 2; Loki 7; Spimo 7; flex to the middle 4, Drake to the front 2), artifacts (10 same-size swaps not settled in rounds v39-v40: Heimdall's Horn / Midas's Hand for Golden Fleece, Flame of Olympus / Trader's Scepter for Anubis Scales, Sage's Stone / Dagda's Cauldron for Zeus's Thunder, Eye of Horus / Vajra for Cupid's Arrow, Necromancer's Codex for Anka Rune, Sword of Damocles for Spear of Longinus) | 96 | both | 0-1 | 4,992 |

All formations legal (placement audit: 0 illegal of 101). Block B is one change at a time on 2 seeds: its winners are
leads for a fresh-seed confirmation, not results (CLAUDE.md, winner's curse).

Pace: round v49 ran ~32 battles a minute on the PC tonight (Blue, ~40 s fights). Assumed ~30 a minute against the
global field and ~22 against TW (longer fights): block A ~30 min, block B ~3 h 20 min, **about 3 h 50 min**;
~45 min with `overnight.cmd full` (~125 a minute for 35-40 s fights).

Read-out: `python3 -I analysis/paired.py global=results/v51-flex-global.jsonl tw=results/v51-flex-tw.jsonl --units --md`
(flex versions against each other: `--base o51-lup` style), `analysis/paired.py global=results/v51-screen-global.jsonl
tw=results/v51-screen-tw.jsonl --units --md` (each variant vs its flex's base), `analysis/team_units.py` for carries.

Not tested: other flex units (Urd, Hera, Catherine: stronger in round v42, not asked); gear beyond the round v42 lines;
other wyrmspells; combinations of the screen's leads (next round, on fresh seeds).
