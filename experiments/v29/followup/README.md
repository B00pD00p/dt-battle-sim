# Round v29 follow-up: Vitality Aura as the defense-aura host or as an inlay (2026-12-10, cloud)

`make_vitality.py` writes four Blue Tohka files that differ only in the defense aura (Master Damage Reduction stays in
the first sub-slot): Reflect + Drain (base), Reflect + Vitality, Vitality + Reflect, Vitality + Drain.

    node sim/league.mjs compare experiments/v29/followup/vitality --field experiments/v29/field-green --tier 30m --seeds 24 --out results/v29-vit-green.jsonl
    node sim/league.mjs compare experiments/v29/followup/vitality --field teams-global --tier 30m --seeds 4 --out results/v29-vit-field.jsonl
    python3 -I experiments/v29/xw_report.py results/v29-vit-green.jsonl results/v29-vit-field.jsonl

Results: findings "Round v29" (Vitality as the host or as an inlay).

Correction (2026-12-10): only UR wyrmspells can host inlays and Vitality has no UR version, so the two Vitality-host
files are illegal (`sim/scenario.mjs` now refuses them; `DT_ANY_INLAY=1` re-runs them). Vitality isn't in the live game.
