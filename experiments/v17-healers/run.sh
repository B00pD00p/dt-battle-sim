#!/bin/bash
# Healer comparison: Venus / Hypnos / Erato / Honoka / Quetzal in Venus's slot (improved Otherworld) and Hypnos's slot (Dark Gaia), 30M, field teams/.
cd "$(dirname "$0")/../.."
for h in otherworld-improved dark-gaia; do
  node sim/league.mjs compare experiments/v17-healers/$h --field teams --tier 30m --seeds 2 --workers 2 \
    --out results/v17-healers-$h-30m.jsonl > results/v17-healers-$h-30m.txt 2> results/v17-healers-$h-30m.err
done
echo done > results/v17-healers.done
