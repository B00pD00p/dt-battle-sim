# Data sources

None of these files are stored in the repo. They belong to other sites, change when those sites update, and some are large. Put them in `local/` (git-ignored) with `tools/build_local.py`.

| What | Where it comes from | Notes |
|---|---|---|
| Game data `core.json.gz` (about 1.2 MB, 11.7 MB unpacked) | `https://www.hideoutgacha.com/data/dt-sim/core.json.gz`, loaded by the battle simulator page | Download it directly (open the URL in a browser and save it). The copy inside a HAR export came out corrupted once. The file has no gzip end marker; `build_local.py` handles that. |
| Battle engine chunk (about 2 MB) | `https://www.hideoutgacha.com/_next/static/chunks/97801.<hash>.js` | The hash changes when the site redeploys. Find it in the browser's network tab on `/games/dragon-traveler/battle-simulator`, or save a HAR of that page. It's the large chunk containing `"Game.Table", "EnumProp"`. |
| Runtime chunk `92619.<hash>.js` (about 22 KB) | `.../_next/static/chunks/92619.<hash>.js` | Loaded by the engine worker; needed by the headless simulator (`sim/`). Only loads once a battle runs, so a HAR needs one fight; or take the hash from the engine chunk (`n.u=t=>"static/chunks/"+t+".<hash>.js"`) and open the URL directly. |
| Page chunk (subclass, set and NP lists) | `.../app/games/dragon-traveler/battle-simulator/page-<hash>.js` | Same page. |
| Extra data `Copy.0.json.gz` | `https://www.hideoutgacha.com/data/dt-sim/Copy.0.json.gz` | A data shard the engine loads on demand (Copy table). Keep it in `local/site/`. |
| Wyrmbone Ruins: `stages.json.gz` (75,560 bytes) and table shards `<Table>.<n>.json.gz` | `https://www.hideoutgacha.com/data/dt-sim/<name>?v=<r>` (`r` = the page's data version, `9ac37fabf80d3f92` on the 2026-12-11 deploy) | Floors and copy ids per battle; the shards hold the stages' Copy / CopyEnemy / Monsters / MonsterMyths rows (id ranges in `core.json` `shards`). Floors 1801-2500 need Copy 12-13, CopyEnemy 12-13, MonsterMyths 8-10, Monsters 133-145 (about 420 KB in all); floors 1301-1800 add Copy 10-11, CopyEnemy 10-11, MonsterMyths 5-7, Monsters 112-132 (scan 2026-12-14; the second command below also takes CopyEnemy 0, MonsterMyths 0, Monsters 12-14). Arena runs don't read them: they stay out of the arena provenance label (`sim/provenance.mjs` `isPveData`). How to get them: below. |
| Godking Clash 1v1 (copies 21 / 22) | nothing extra | The stages are in `core.json` and `Copy.0`; no shards. The `OneToOneArena*` 1v1 ladder (a different mode, copies 8000101 and up) needs shards that aren't saved yet. |
| Guild Conquest boss (Union Conquer, copies 9200101-9200310) | `Copy.4`, `Copy.5`, `CopyEnemy.4`, `Monsters.6` (same URL pattern as the ruins shards) | Read in the built-in browser on 2026-12-18 (the boss rows: CopyEnemy / Monsters 9299006-9299022). The cloud copy and the PC copy (placed for round v53) hold reduced files with only those rows (`local/site/*.note`, rebuilt from the browser read). The PowerShell line below replaces them with the site's real files, whose rows for these stages are the same. |
| Wiki data | `https://dtwiki.org/data/enUS/<name>.json`: `characters`, `wyrmspells`, `artifacts`, `howlkins`, `gear`, `gear-sets`, `subclasses`, `status-effects`, `noble-phantasm`, `golden-alliances`, `resources` | Live game text and numbers. Use this to spot values that changed since the simulator data was captured. Save `characters.json` to `local/wiki/`. |

## When the site updates

`overnight.cmd` checks this before each run (user, 2026-12-16): `tools/check_site.ps1` compares the size and Last-Modified date of `core.json.gz` on the site with our snapshot and prints "SITE DATA UPDATED" (also in `results\site-check.txt`) when they differ; it never stops the run. After taking in new data, set `$knownBytes` / `$knownDate` in the script to the new file, and update `tools/site-snapshot.json` (engine, runtime, data version, sizes): `tools/fetch_site.mjs` compares other users' downloads against it.

1. Save the new files (above) into a new folder; keep the old `local/site/` until the comparison is done (the user's PC copy has one in `Documents\dt-battle-sim\local\site`).
2. `python3 -I tools/diff_data.py OLD_SITE NEW_SITE` lists every changed table row (added / removed / changed fields, `__BIN__` lists decoded). For the engine, mask the short minified names and diff (2026-12-11 notes in `docs/mechanics-notes.md`, "Site update").
3. Build with `tools/build_local.py`, run `node sim/selftest.mjs`; if the engine fails to load, an anchor in `sim/engine_host.mjs` or `sim/catalog.mjs` points at a renamed variable (the minifier renames them on every build).
4. A stat-snapshot failure for every unit usually means new account content the max preset now owns (howlkins, codex heroes): exclude it in `sim/tiers.json` (`howlkins.exclude` / `excludeRelations`, `codexExclude`). New Noble Phantasms go into `sim/np-availability.json` until they reach global. Check `overrides/live-overrides.json` against the new data (an override whose `old` no longer matches is refused).
5. `python3 -I tools/mechtests.py`, `node sim/mechtests.mjs`, then `node sim/selftest.mjs --update` with the reasons in the commit.
6. Pending checks for the next data (user, 2026-12-16): **Lord** (subclass 40304), reportedly fixed in the live game: compare its rows with the description, update `docs/mechanics-notes.md` (Subclasses), and retest it on Tohka and Asmodeus (`docs/builds.md`, Blue Tohka).

## Downloading them on a PC: `tools/fetch_site.mjs` (2026-12-18)

`node tools/fetch_site.mjs` (Node 18+, no Python) reads the battle-simulator page, takes the engine chunk's hash from Next.js's webpack runtime (`webpack-<hash>.js`, chunk map entry `97801:"<hash>"`), then the runtime chunk's hash (`"static/chunks/"+t+".<hash>.js"`) and the data version (`JSON.parse('{"r":"<v>"}')`) from the engine, and saves the engine, runtime, `core.json.gz` and `Copy.0.json.gz` into `local/site/`. `--extra ruins,ruins-low,guild` adds the shard lists below. When the site has a new engine build, it moves every old file in `local/site/` into `local/site-old-<date>-<hash>/` (so the simulator can't pick up a stale chunk or shard) and says whether the download matches `tools/site-snapshot.json`. Checked 2026-12-18 against a local mirror of the 2026-12-11 files and the live page's webpack runtime (still `97801:"bdb62036f1720308"`); it needs a normal network (the sandboxed shells are blocked from the site). It's what `run.cmd` / `run.sh` (QUICKSTART.md) call on a first run. The same steps without Node: `tools/fetch_site.ps1` (Windows PowerShell, run by `get-site-files.cmd`; written to work on PowerShell 5.1, untested here) and `get-site-files.sh` (curl; tested against the mirror). These are the path for people who use the simulator through Claude: Claude's shells can't reach the site, so the person runs the script once and Claude works in the connected folder (`docs/claude-instructions-shared.md`). If the site renames chunk 97801, the script stops with a message; then get the files by hand as above.

## Getting the files into a Claude session

The session's shell can't reach these sites directly. Either:
1. Download the files yourself and attach them to the chat, then run `python3 -I tools/build_local.py --dir <folder with the files>`; or
2. Have Claude fetch them through the browser, if a browser tool is available in that session.

Wyrmbone Ruins files (2026-12-14): the shell on the user's PC and the cloud shell are both blocked from the site, and the built-in browser reads the files but doesn't save downloads. Use PowerShell on the PC (not the sandboxed shell), into `local\site`:

    $d="$HOME\Documents\dt-battle-sim\local\site"; $n=@('stages','Copy.12','Copy.13','CopyEnemy.12','CopyEnemy.13','MonsterMyths.8','MonsterMyths.9','MonsterMyths.10')+(133..145|%{"Monsters.$_"}); foreach($f in $n){Invoke-WebRequest -UseBasicParsing "https://www.hideoutgacha.com/data/dt-sim/$f.json.gz?v=9ac37fabf80d3f92" -OutFile "$d\$f.json.gz"}

Guild Conquest boss stages (same, with this list):

    $n=@('Copy.4','Copy.5','CopyEnemy.4','Monsters.6')

Floors 1301-1800 (same, with this list):

    $n=@('Copy.10','Copy.11','CopyEnemy.0','CopyEnemy.10','CopyEnemy.11','MonsterMyths.0','MonsterMyths.5','MonsterMyths.6','MonsterMyths.7')+(12..14|%{"Monsters.$_"})+(112..132|%{"Monsters.$_"})

The first list worked on 2026-12-14 (21 files, same bytes as the site served the browser). Then stage the new files from the PC's `local\site` into the cloud copy's `local/site/`.

To find which shards other floors need, run the site's engine worker in the page (a blob worker that wraps `fetch` and `importScripts('/_next/static/chunks/97801.<hash>.js')`) on each floor's copies with `maxFrames: 1` and list the files it fetches; `sim/engine_host.mjs` names any missing shard in its error.

A HAR file also contains your cookies and session tokens. `build_local.py --har` only reads response bodies of `.js` and `.gz` URLs, but never commit or share the HAR itself.

## Snapshot used for the notes

- **Current: captured 2026-12-11** (site redeployed that day, files modified 2026-12-11 17:25 UTC): engine `97801.bdb62036f1720308.js`, runtime `92619.20c3b0f747f8b57d.js` (unchanged), page `page-cfbd93184ef8635c.js`, `core.json.gz` 1,229,376 bytes, `Copy.0.json.gz` 25,938 bytes. What changed: `docs/mechanics-notes.md`, "Site update 2026-12-11".
- Previous: captured 2026-11-28 (engine `97801.3b587569870f27ce.js`, `core.json.gz` 1,221,998 bytes, `Copy.0.json.gz` 25,928 bytes); all results up to round v35 ran on it.
- dtwiki checked 2026-12-05. Known differences: `overrides/live-overrides.json` (all seven taken into the site data on 2026-12-11; none open).
