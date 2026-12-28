# Round v59 (2026-12-28, cloud): Kotori's knockback by formation, Haste on her

Report: `reports/v59.md`. Teams: `python3 -I experiments/v59/make.py` (`form/`, `gaia/`, `haste/`, `confirm/`; the haste base is
`form/f59--base.json`). Ablations: `overrides/no-knockback.json`, `overrides/no-slam.json` (their rows carry their own `env`).

    node sim/rondo_probe.mjs experiments/v59/form experiments/v59/haste experiments/v59/gaia --field teams-global --seeds 2 --out results/v59-screen-global.jsonl
    DT_OVERRIDES=overrides/live-overrides.json,experiments/v59/overrides/no-knockback.json node sim/rondo_probe.mjs experiments/v59/form/f59--base.json --field teams-global --seeds 10 --out results/v59-no-knockback-global.jsonl
    DT_TIMING_HOOKS=1 DT_HIT_HOOK=1 DT_EXPOSE_BATTLE=1 node experiments/v59/first_cast.mjs
    python3 -I analysis/rondo_report.py global=results/v59-confirm-global.jsonl --base f59--base
