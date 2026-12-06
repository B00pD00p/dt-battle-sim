#!/bin/bash
# After the red screen: Otherworld screen (id collision fixed), then fresh-seed confirm in Claude's Reflect
# (D'Artagnan vs Drake vs base in Ningrose's slot; seeds 3-5 fresh for the screened variants).
cd "$(dirname "$0")/../.."
while pgrep -f "league.mjs compare experiments/v9/dart/red" > /dev/null; do sleep 10; done
node sim/league.mjs compare experiments/v9/dart/otherworld-improved --field teams --tier 30m --seeds 3 --race --workers 2 \
  --out results/v9-dart-otherworld-improved-30m.jsonl > results/v9-dart-otherworld-improved-30m.txt 2> results/v9-dart-otherworld-improved-30m.err
node sim/league.mjs compare experiments/v9/confirm-claude --field teams --tier 30m --seeds 6 --workers 2 \
  --out results/v9-confirm-claude-30m.jsonl > results/v9-confirm-claude-30m.txt 2> results/v9-confirm-claude-30m.err
echo done > results/v9-rest.done
