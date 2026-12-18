# Round v54 (planned 2026-12-18): Vivian in the user's Blue Tohka, blue and gold wyrm

User (2026-12-18): try Vivian on the Tohka team, positioned so she latches onto the carry (Tohka or Xuan Wu), and try
the team on the Sanctum (gold / heavenglow) wyrm as well as the blue (nymph) one.

## Positioning (checked first, `sim/vivian_latch_probe.mjs`; rule in `docs/mechanics-notes.md`, "Vivian's possession")

She latches onto the **highest-ATK allied hero in her own lane** (same `pos % 3`, front or back of her), picked at
40 ms. In the user's Blue lane 1 holds Xuan Wu (1) and Tohka (4); Tohka's ATK is higher, so Vivian in slot 7 goes to
Tohka. Probe, 13 opponents (global and TW) x both sides: first latch Tohka in 240 of 260 fights within 4 s, Xuan Wu
when Tohka moves to slot 3, never anyone else. Caveats: against Otherworld, Gaia + Hypnos and TW Dark she was sometimes
held up past her 5 s mark and latched late or not at all; once her shield on the host breaks she drops off, and her
Overdrive re-latches by HP % (current host preferred), which can put her on Xuan Wu or Azure Dragon later in the fight.

## Teams (`make.py`, 20 files in `teams/`)

| Lineup | Slots | Latches |
|---|---|---|
| base | Azure Dragon 0, Xuan Wu 1, Tohka 4, Artemis 6 Ranger, Scheherazade 7, Ophelia 8 (`experiments/v49/blue/b49--aether+frenzy.json`) | - |
| vsch | Vivian for Scheherazade (7, last in the Overdrive order) | Tohka |
| voph | Vivian for Ophelia: Vivian 7 (2nd in the order), Scheherazade to 8 | Tohka |
| vxw | Vivian for Scheherazade at 4, Tohka to 3 | Xuan Wu (user's tank build) |

Each on 5 wyrm setups: nymph (Agility, Reflect, Aether Roar, Arcane Frenzy: the user's default) and heavenglow with
every Sanctum Glory roar x special (Holy Shield Roar / Rallying Roar x Radiant Smite / Holy Light Shield Bash; slots 1-2
unchanged). Vivian on site defaults with her own NP (Divinity 3, lowest rank). Factions: Tohka, Scheherazade arcane +
sanctum; Ophelia sanctum + illusion; Vivian elemental + sanctum. Placement audit: 0 illegal of 20.

## Battles

`teams-global` (6 teams) and `teams-tw-field` (7), both sides, seeds 0-5: 72 + 84 per file, 3,120 in all.
Pace (one core, tonight's measured ~32 a minute for Blue against the global field, ~25 assumed against TW): global
1,440 ~45 min, TW 1,680 ~67 min, **about 1 h 55 min**; ~20 min with `overnight.cmd full`.

Read-out: `analysis/paired.py global=results/v54-global.jsonl tw=results/v54-tw.jsonl --units --md` (each file vs
`v54-base-nymph` and vs the same lineup's nymph), `analysis/team_units.py` (Vivian's and Tohka's share), and the latch
probe on the same seeds for how often she latched as intended. Leads go to fresh seeds next round.

Not tested: Vivian's gear, NP or subclass; other slots for her (any slot outside lane 1 latches onto someone else:
lane 0 = Artemis or Azure Dragon, lane 2 = nobody once Ophelia leaves); Xuan Wu on a carry build.
