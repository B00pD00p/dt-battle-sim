# Round v60 (2027-01-01 / 02): how strong the 8 EX Noble Phantasms are

Report: `reports/v60.md`. EX NP = an NP whose owner is SSR EX (hero quality 7): Ares, Thor, Hades, Loki, Poseidon, Apollo, Athena, Venus.

    node experiments/v60/run.mjs owner --plan experiments/v60/plan-owner.json --seeds 1 --out results/v60-owner.jsonl
    DT_OVERRIDES=overrides/live-overrides.json,experiments/v60/overrides/artemis.json node experiments/v60/run.mjs transplant --plan experiments/v60/plan-effects-artemis.json --seeds 3 --out results/v60-effects-artemis.jsonl
    python3 -I experiments/v60/analysis.py results/v60-owner.jsonl
    python3 -I experiments/v60/effects.py results/v60-effects-*.jsonl

`plan-pilot.json` found the handicaps, `plan-stats.json` is the NP at rank 0 (stats only). `plan-transplant.json` (`results/v60-transplant.jsonl`) ran
without the owner override, so its NPs gave stats only: don't read it as effects. PC confirmation (fresh seeds): `plan-owner.json` and `plan-pc-effects-*.json`, in `experiments/overnight-plan.txt`.
