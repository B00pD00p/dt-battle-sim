# Data sources

None of these files are stored in the repo. They belong to other sites, change when those sites update, and some are large. Put them in `local/` (git-ignored) with `tools/build_local.py`.

| What | Where it comes from | Notes |
|---|---|---|
| Game data `core.json.gz` (about 1.2 MB, 11.7 MB unpacked) | `https://www.hideoutgacha.com/data/dt-sim/core.json.gz`, loaded by the battle simulator page | Download it directly (open the URL in a browser and save it). The copy inside a HAR export came out corrupted once. The file has no gzip end marker; `build_local.py` handles that. |
| Battle engine chunk (about 2 MB) | `https://www.hideoutgacha.com/_next/static/chunks/97801.<hash>.js` | The hash changes when the site redeploys. Find it in the browser's network tab on `/games/dragon-traveler/battle-simulator`, or save a HAR of that page. It's the large chunk containing `"Game.Table", "EnumProp"`. |
| Runtime chunk `92619.<hash>.js` (about 22 KB) | `.../_next/static/chunks/92619.<hash>.js` | Loaded by the engine worker; needed by the headless simulator (`sim/`). In a HAR of the simulator page it's captured automatically. |
| Page chunk (subclass, set and NP lists) | `.../app/games/dragon-traveler/battle-simulator/page-<hash>.js` | Same page. |
| Extra data `Copy.0.json.gz` | `https://www.hideoutgacha.com/data/dt-sim/Copy.0.json.gz` | A data shard the engine loads on demand (Copy table). Keep it in `local/site/`. |
| Wiki data | `https://dtwiki.org/data/enUS/<name>.json`: `characters`, `wyrmspells`, `artifacts`, `howlkins`, `gear`, `gear-sets`, `subclasses`, `status-effects`, `noble-phantasm`, `golden-alliances`, `resources` | Live game text and numbers. Use this to spot values that changed since the simulator data was captured. Save `characters.json` to `local/wiki/`. |

## Getting the files into a Claude session

The session's shell can't reach these sites directly. Either:
1. Download the files yourself and attach them to the chat, then run `python3 -I tools/build_local.py --dir <folder with the files>`; or
2. Have Claude fetch them through the browser, if a browser tool is available in that session.

A HAR file also contains your cookies and session tokens. `build_local.py --har` only reads response bodies of `.js` and `.gz` URLs, but never commit or share the HAR itself.

## Snapshot used for the notes

- Simulator data and engine captured 2026-11-28 (engine chunk `97801.3b587569870f27ce.js`). Rechecked 2026-12-10 in a browser: same engine chunk, `core.json.gz` 1,221,998 bytes and `Copy.0.json.gz` 25,928 bytes, both last modified 2026-11-27, so the site hasn't redeployed.
- dtwiki checked 2026-12-05. Known differences: `overrides/live-overrides.json`.
