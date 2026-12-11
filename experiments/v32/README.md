# Round v32: confirm round v31's screen leaders, one change at a time (30M)

Question: which of the small gains round v31's screens found for the user's global Otherworld (Kotori, Asmodeus,
Faust, Spimo, Poseidon / Gullveig, Loki) are real? A screen's leader is the best of about 50 options, so its estimate
is inflated by chance (winner's curse), and it is averaged over backgrounds that include bad options. This round runs
each leader alone on the v31 base, on battles the screen never saw, with 8 seeds (96 battles per file).

Teams (written by `analysis/screen_confirm.py`, rebuild with `python3 -I experiments/v32/make.py`): per flex unit, the
v31 base, one file per change, and the top leaders together (`--top`). All against `experiments/v31/field/`.

| Change | Screen estimate (Poseidon / Gullveig screen) | In |
|---|---|---|
| Kotori on Guardian (for Martyr) | +0.091 / +0.035 | both |
| Kotori on Avenger | +0.061 / +0.007 | Poseidon |
| Faust on Elementalist (for Astrologer) | +0.048 / -0.030 | Poseidon |
| Dreamcatcher for Sea God's Trident | +0.044 / +0.010 | Poseidon |
| Spimo's Overdrive first | +0.041 / +0.001 | Poseidon |
| Faust on Attack Speed armor | +0.018 / +0.087 | both |
| Faust on Haste armor | +0.028 / +0.046 | Gullveig |
| Loki on Last Whisper + Dragonblood Seal | -0.024 / +0.053 | Gullveig |
| Loki on Attack armor | +0.027 / +0.046 | Gullveig |
| Loki on Crit Damage armor (user question) | +0.034 / +0.038 | both |
| Reflect host with Shield Resistance inlay (for Drain) | +0.018 / +0.038 | Gullveig |
| Top leaders together (`--top`) | | both |

Settled by v31 already (no confirmation needed; t beyond -2.5 in both screens): keep Summoning March (Graveyard
Guardian -0.27), keep the Reflect Aura host (other hosts -0.04 to -0.17), don't put Kotori's Overdrive first (-0.07 /
-0.11), and Loki's first is likely worse too (-0.05 / -0.06).

Field note: round v31 ran on the PC before Ares's Noble Phantasm was marked not-on-global (`sim/np-availability.json`), so v31's Dark and Green had it; v32 runs them without it. Compare v32's files with v32's own base, not with v31's anchor numbers.

About 1,730 battles (18 files x 6 opponents x attack and defense x 8 seeds).

## Reading the results

    node sim/league.mjs compare experiments/v32/confirm-poseidon --field experiments/v31/field --tier 30m --seeds 8 --out results/v32-confirm-poseidon.jsonl --report
    node sim/league.mjs compare experiments/v32/confirm-gullveig --field experiments/v31/field --tier 30m --seeds 8 --out results/v32-confirm-gullveig.jsonl --report
    python3 -I analysis/team_units.py results/v32-confirm-poseidon.jsonl

Compare each file with its own folder's base (same battles, paired). With 96 battles a change is about +-0.05; a real
+0.04 may still not separate, so "within noise" means "no reason to change", not "no effect".
