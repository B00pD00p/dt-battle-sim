# Round v30: can global Green Kurumi be tuned to beat the new Blue Tohka? (planned 2026-12-10, 30M)

The opponent is `opp-blue/blue-tohka.json`: global Blue Tohka with the round v29 formation (Azure Dragon slot 0 front
top, Xuan Wu slot 1 front middle, Tohka slot 4 middle middle; Artemis 6, Scheherazade 7, Ophelia 8), the artifact
loadout (Dreamcatcher, Golden Fleece, Solomon's Ring, Anka Rune in; Sword of Damocles, Necromancer's Codex, Flame of
Olympus out), Shield Resistance Aura in the defense aura's second slot and 6 PDef + 6 Crit Resist lines on Xuan Wu.
Eye of Horus at level 11 (user: about 6 levels above other SSR artifacts; `sim/tiers.json`).

`blue-check/` (cloud, 2026-12-10, at Eye of Horus 11): current Blue vs Green -0.05; formation alone +0.90 (48 of 48
wins, +0.95 ±0.08); formation + package +0.79 (92%, +0.83 ±0.11). Global field: +0.03 / +0.32 / +0.39.

Green variants (`make.py`), one change each, vs that Blue only, both sides, 24 seeds = 48 battles:

| Block | Folder | Variants | What changes |
|---|---|---|---|
| A | `form/` g30f-- | 17 | Kurumi to slots 3/4/5/7/8, Artemis to 3/4/5/6/8, Caesar 0/2, Lilith 0/2/5, Chiron 5, Arachne 5 (the unit there takes the old slot; class rules kept) |
| B | `units/` g30u-- | 20 | Arachne slot: Ares, Thor, Vermilion Bird, Hitomi, Saad, Rin, Apollo; Chiron slot: Ophelia, Atanith, Spimo, Morgana, Scheherazade, Erato; Lilith slot: Ares, Saad, Rin; Caesar slot: Salome, Heidren, Pompey, Athena |
| C | `kit/` g30k-- | 9 | Kurumi: Scout; Greathammer / Greatsword / Musket for the Bow; 6 lines of ATK / Crit Damage / Crit / PDef / HP |
| D | `art/` g30a-- | 34 | each artifact dropped; Bottle, Solomon's Ring, Anka Rune, Heimdall's Horn, Midas's Hand, Necromancer's Codex for Orpheus Lyre / Spear / Dagda's Cauldron / Vajra |
| E | `wyrm/` g30w-- | 6 | second defense inlay: Shield Resistance, Shield Heal, Shield, Crit Resist, PDef, MDef (Master Reduction stays) |
| F | `od/` g30o-- | 11 | each unit's Overdrive off or first |

97 variants, 4,656 battles.

**Block G, combinations** (user, 2026-12-10: this kind of question needs several changes at once): `screen.json` ->
`screen/` (`python3 -I analysis/screen_design.py experiments/v30/screen.json experiments/v30/screen`), 96 files, each one
level from each of 9 groups: formation (Kurumi to 5, Kurumi 7 with Artemis 6, Artemis to 5), Arachne slot (Ares, Thor,
Vermilion Bird), Chiron slot (Ophelia, Atanith, Spimo), Caesar slot (Salome, Heidren), Kurumi's relic (Greathammer,
Greatsword), Kurumi's lines (6 ATK, 6 Crit Damage), Orpheus Lyre slot (Solomon's Ring, Sealed Magic Bottle, Anka Rune),
Spear slot (Midas's Hand, Necromancer's Codex, Heimdall's Horn), defense inlay (Shield Resistance, Shield Heal, Crit
Resist). 10 seeds x 2 sides = 1,920 battles. Fit: `python3 analysis/screen_fit.py results/v30-screen.jsonl experiments/v30/screen --pairs 6`.
Plausible, mostly independent options only (round v27 block D: strongly negative swaps in a screen distort the rest);
the leaders get confirmed one at a time and stacked. Excluded (user): Venus, Hel, Tohka; powercrept units (`sim/candidates.json`). Report:
`python3 -I experiments/v29/xw_report.py results/v30-<block>.jsonl --hero 5611` (Kurumi's time on the field) or
`python3 -I experiments/v23/tohka_report.py results/v30-<block>.jsonl`. Next: stack the leaders and check them against
the global field.

**Results so far (2026-12-10, findings "Round v30, partial"):** blocks G, A, B, C done; D 74%; E, F not run. Ares for Arachne
+1.05 (to +0.26), Caesar to slot 2 +0.96, Ares for Lilith +0.63; kit and artifacts nothing. **Stack check** (`stack/`,
cloud, `python3 -I experiments/v30/stack/make.py`, same 24 seeds, `results/v30-stack.jsonl`): Ares + Spimo for Chiron +1.28
(to +0.50, 85% wins), Ares + Atanith +1.22; Ares and Caesar's move overlap (together +0.70).
