#!/bin/bash
# D'Artagnan drop-in screen, 30M, field = teams/, raced over 3 seed rounds.
cd "$(dirname "$0")/../.."
for d in experiments/v9/dart/*/; do
  t=$(basename "$d")
  node sim/league.mjs compare "$d" --field teams --tier 30m --seeds 3 --race --workers 2 \
    --out results/v9-dart-$t-30m.jsonl > results/v9-dart-$t-30m.txt 2> results/v9-dart-$t-30m.err
done
echo ALLDONE > results/v9-dart.done
