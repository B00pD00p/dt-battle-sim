# Round v56: how much the collected relics move battles

**Question (user, 2026-12-18):** before the simulator models the collected relics (the engine's "goddess rooms",
probably the archaeology pulls from the Temporal Rift), how much do they decide real battles?

**What the engine does** (hero attr step 16, every mode, when `PlayerDetail.Rooms` is sent; data `GoddessArtifact`,
`GoddessRoomStar`): 99 relics in 9 slots over 4 series; each gives ATK% / HP% / PDef% / MDef% to every hero (the
UR versions in the second % pools 110 / 310 / 410 / 510) and the best ones a flat stat to one class. Value =
(base + (grade - 1) x base / 10) x star scale (star 0-7: x1.0-4.2). Neither the simulator nor hideoutgacha sends
`Rooms`, so every result so far has no relics. Whether the game sends them into arena fights is not known.

**Setup** (`make.py`): each of the 6 global teams with no relics and with the best relic in all 9 slots
(the ones in `make.py`'s docstring) at three levels, given through `side.account.patch.Rooms`:

| Level | Slot grade, star | Pool 110 / 310 / 410 / 510 | Hero stats (start of battle, `relic_stats.mjs`) |
|---|---|---|---|
| low | 1, 0 (x1.0) | +22 / +22 / +10 / +10 | about +2% HP, ATK, PDef, MDef |
| mid | 5, 3 (x3.08) | +68 / +68 / +31 / +31 | +5-7% HP, +5-9% ATK, +5-12% defenses |
| high | 10, 7 (x7.98) | +176 / +176 / +80 / +80 | +12-18% HP, +13-25% ATK, +13-32% defenses |

The max grade isn't in the data; 10 is a guess. Run against the global field with `--mirror`, so each team also
meets its own no-relic copy (the cleanest one-sided test). Only the side with relics changes (checked).

**Runs:** seeds 0-1 in the cloud (576 battles, `results/v56-cloud-global.*`), seeds 2-5 on the PC
(1,152 battles, `results/v56-global.*`). Tier 30m as on the branch: if PR #90 (no Dragon Crown at 30M) is merged
before the PC run, the two halves differ in the Crown; compare levels within one half.

**Read-out:** win rate and margin of low / mid / high against none, per team and pooled (`analysis/paired.py`).
