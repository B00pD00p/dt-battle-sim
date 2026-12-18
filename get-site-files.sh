#!/usr/bin/env bash
# Downloads the battle engine and game data from hideoutgacha.com into local/site (about 3.5 MB) with curl alone:
# no Node.js needed. Mac / Linux version of get-site-files.cmd (same steps as tools/fetch_site.mjs).
#   ./get-site-files.sh            the main files
#   ./get-site-files.sh --force    download again
# The files belong to hideoutgacha.com: everyone downloads their own copy. Don't share the local folder.
set -euo pipefail
cd "$(dirname "$0")"
BASE="${DT_SITE_BASE:-https://www.hideoutgacha.com}"
SITE="${DT_LOCAL:-local}/site"
FORCE=0; [ "${1:-}" = "--force" ] && FORCE=1
fail() { echo; echo "get-site-files: $*" >&2; exit 1; }
get() { curl -fsSL --max-time 90 -A 'dt-battle-sim fetch_site (one-time setup download)' "$@" || fail "could not get ${*: -1}. Check the internet connection."; }

echo "Reading $BASE/games/dragon-traveler/battle-simulator ..."
wp=$(get "$BASE/games/dragon-traveler/battle-simulator" | grep -oE '/_next/static/chunks/webpack-[0-9a-f]+\.js' | head -1)
[ -n "$wp" ] || fail "the page lists no webpack runtime; the site layout changed (docs/data-sources.md)."
hash=$(get "$BASE$wp" | grep -oE '97801:"[0-9a-f]{8,}"' | head -1 | sed -E 's/.*"([0-9a-f]+)"/\1/')
[ -n "$hash" ] || fail "chunk 97801 (the battle engine) is not in the webpack chunk map; tell the project owner."
engine="97801.$hash.js"
mkdir -p "$SITE"
if [ $FORCE = 0 ] && [ -f "$SITE/$engine" ] && [ -f "$SITE/core.json.gz" ] && [ -f "$SITE/Copy.0.json.gz" ] && ls "$SITE"/92619.*.js >/dev/null 2>&1; then
  echo "local/site already has the site's current engine ($engine); nothing to download (--force downloads again)."
else
  old=$(ls "$SITE" | grep -E '^97801\..*\.js$' | grep -v "^$engine$" | head -1 || true)
  if [ -n "$old" ]; then
    dir="${SITE%/site}/site-old-$(date +%F)-${hash:0:6}"; mkdir -p "$dir"
    for f in "$SITE"/*; do [ "$(basename "$f")" = "$engine" ] || mv "$f" "$dir/"; done
    echo "The site has a new engine build; the old files moved to $dir."
  fi
  if [ $FORCE = 1 ] || [ ! -f "$SITE/$engine" ]; then
    echo "Downloading the battle engine $engine ..."
    get -o "$SITE/.$engine.part" "$BASE/_next/static/chunks/$engine" && mv "$SITE/.$engine.part" "$SITE/$engine"
  fi
  grep -q '"Game.Table"' "$SITE/$engine" && grep -q 'EnumProp' "$SITE/$engine" || fail "$engine doesn't look like the battle engine; tell the project owner."
  rt=$(grep -oE '"static/chunks/"\+[A-Za-z_$]+\+"\.[0-9a-f]{8,}\.js"' "$SITE/$engine" | head -1 | sed -E 's/.*\.([0-9a-f]+)\.js"/\1/')
  v=$(grep -oE '\{"r":"[0-9a-f]{8,}"\}' "$SITE/$engine" | head -1 | sed -E 's/.*"([0-9a-f]+)".*/\1/')
  [ -n "$rt" ] && [ -n "$v" ] || fail "the engine no longer names its runtime chunk or data version; tell the project owner."
  while read -r name url; do
    [ $FORCE = 0 ] && [ -f "$SITE/$name" ] && continue
    get -o "$SITE/.$name.part" "$BASE$url" && mv "$SITE/.$name.part" "$SITE/$name"
    case "$name" in *.gz) [ "$(head -c2 "$SITE/$name" | od -An -tx1 | tr -d ' \n')" = 1f8b ] || fail "$name is not a gzip file.";; esac
    echo "  saved $name ($(( $(wc -c < "$SITE/$name") / 1024 )) KB)"
  done <<EOF
92619.$rt.js /_next/static/chunks/92619.$rt.js
core.json.gz /data/dt-sim/core.json.gz?v=$v
Copy.0.json.gz /data/dt-sim/Copy.0.json.gz?v=$v
EOF
fi
snap_engine=$(grep -oE '"engine": *"[^"]+"' tools/site-snapshot.json | sed -E 's/.*"([^"]+)"$/\1/')
snap_core=$(grep -oE '"coreBytes": *[0-9]+' tools/site-snapshot.json | grep -oE '[0-9]+$')
echo; echo "Done: the site files are in $SITE"
if [ "$engine" = "$snap_engine" ] && [ "$(wc -c < "$SITE/core.json.gz" | tr -d ' ')" = "$snap_core" ]; then
  echo "They match the snapshot the project's notes and results use."
else
  echo "NOTE: the site has newer files than the project's snapshot. Battles still run, but results can differ from the project's notes. Tell the project owner the site updated."
fi
