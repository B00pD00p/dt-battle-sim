# Round v29 follow-up: Xuan Wu's survival, the realistic pieces together, and positions (2026-12-10, cloud)

`make.py` writes `variants/` (8 Blue Tohka versions: artifact loadout, Shield Resistance / Shield Heal inlay, Xuan Wu
6 PDef + 6 Crit Resist lines, and three formations on top of the combined setup). The same script's docstring lists
them. `pos-only/` holds the two formations on the current team (written inline in the session; see findings).

    node sim/league.mjs compare experiments/v29/combined/variants --field experiments/v29/field-green --tier 30m --seeds 36 --out results/v29-comb-green.jsonl
    node sim/league.mjs compare experiments/v29/combined/variants --field teams-global --tier 30m --seeds 4 --out results/v29-comb-field.jsonl
    node sim/league.mjs compare experiments/v29/combined/pos-only --field experiments/v29/field-green --tier 30m --seeds 24 --out results/v29-pos-green.jsonl
    node sim/league.mjs compare experiments/v29/combined/pos-only --field teams-global --tier 30m --seeds 4 --out results/v29-pos-field.jsonl
    python3 -I experiments/v29/xw_report.py results/v29-comb-green.jsonl results/v29-comb-field.jsonl results/v29-pos-*.jsonl

Seeds 0-23 vs Green are round v29's; 24-35 are fresh. Results: findings "Round v29 follow-up".
