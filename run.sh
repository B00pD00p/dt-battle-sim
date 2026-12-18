#!/usr/bin/env bash
# Plays one team file against a field of meta teams (both attacking and defending) and prints the result.
#   ./run.sh my-teams/my-team.json [global|tw] [seeds] [cores]   (cores: 1 by default, light on the computer)
# Mac / Linux version of run.cmd; see QUICKSTART.md.
set -euo pipefail
cd "$(dirname "$0")"
command -v node >/dev/null || { echo "Node.js is not installed. Install the LTS version from https://nodejs.org"; exit 1; }
mkdir -p results
if [ ! -f local/site/core.json.gz ]; then
  echo "=== First run: downloading the battle engine and game data from hideoutgacha.com"
  node tools/fetch_site.mjs
fi
team="${1:-my-teams/example-team.json}"
[ -f "$team" ] || { [ -f "my-teams/$team" ] && team="my-teams/$team"; } || true
[ -f "$team" ] || { [ -f "my-teams/$team.json" ] && team="my-teams/$team.json"; } || true
[ -f "$team" ] || { echo "Team file $team not found. Copy my-teams/example-team.json and edit it."; exit 1; }
field=teams-global; [ "${2:-global}" = tw ] && field=teams-tw-field
seeds="${3:-8}"
export DT_WORKERS="${4:-${DT_WORKERS:-1}}"   # light by default: one core; more is faster but the computer may lag
name="$(basename "$team" .json)"
echo "=== Quick self-test (about 30 seconds)"
node sim/selftest.mjs --quick > results/selftest-quick.txt 2>&1 || { cat results/selftest-quick.txt; echo "Self-test failed; see above."; exit 1; }
echo "=== $team vs $field, 30M accounts, $seeds seeds per matchup, attacking and defending"
echo "Using $DT_WORKERS core(s). Faster: add the number of cores at the end, e.g. ./run.sh $team ${2:-global} $seeds 4 (the computer may lag)."
node sim/league.mjs compare "$team" --field "$field" --tier 30m --seeds "$seeds" --out "results/my-$name-$field.jsonl"
echo 'win % is over every battle; att win % attacking (you must wipe them), def hold % defending.'
echo 'own HP margin and the opponent columns run from -1 to +1: your HP left minus theirs at the end.'
