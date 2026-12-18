# dt-battle-sim

Tools and notes for working out Dragon Traveler battle mechanics, and a damage model comparing units under realistic account setups. The longer-term goal is a headless battle simulator built on the hideoutgacha.com engine with custom artifact, howlkin and gear levels instead of only max/min.

**New here? Start with [QUICKSTART.md](QUICKSTART.md).** The easy way is through Claude: download the project, double-click `get-site-files.cmd`, paste [docs/claude-instructions-shared.md](docs/claude-instructions-shared.md) into a Claude project, and ask about your teams in plain words. Without Claude: install Node.js and double-click `run.cmd`.

The battle engine and game data come from hideoutgacha.com and are not part of this repository: each user downloads their own copy with `get-site-files.cmd` / `get-site-files.sh` (or `node tools/fetch_site.mjs`). The MIT license ([LICENSE](LICENSE)) covers this repository's code and notes only.

## What's here

| Path | Contents |
|---|---|
| `QUICKSTART.md`, `run.cmd` / `run.sh`, `my-teams/` | For other players: setup, one-click runs of a team against the global or TW field, team template. |
| `get-site-files.cmd` / `.sh`, `tools/fetch_site.mjs` / `.ps1`, `tools/list_ids.mjs` | Download the site files into `local/site/` (PowerShell or curl alone, or Node); lists hero, wyrm, wyrmspell, artifact, subclass and gear names for team files. |
| `docs/handoff.md` | Short status, current baseline and open threads. Read this first in a new chat. |
| `docs/project-instructions.md` | Text to paste into the Claude project's instructions. |
| `docs/mechanics-notes.md` | Everything learned about the engine: timing, attack speed, haste, stat and damage formulas, buffs, unit and subclass details, data bugs. Start here. |
| `docs/findings.md` | Results so far (Kurumi vs Tohka, subclasses, stat priorities) and open questions to test in game. |
| `docs/data-sources.md` | Where the engine and game data come from and how to get them. |
| `overrides/live-overrides.json` | Values that changed in the live game since the simulator data was captured, plus suspected data bugs. |
| `tools/build_local.py` | Builds `local/` (git-ignored) from the downloaded site files: game data, pretty-printed engine, prop and hero lists. |
| `analysis/` | Python scripts that read the game data (`dt.py` loader, `trace.py` / `kit.py` skill tracers, start-of-battle and stat-pool scans). |
| `model/damage_model.py` | Expected-value damage model for Kurumi and Tohka. `model/runs/` holds the comparison scripts used for the findings (`r15` / `r16` are the current baseline). |
| `model/team_energy.py` | Team Overdrive energy model (regen, wyrm start energy, priority-order AI, energy subclasses) that feeds Overdrive timings into the damage model. |

## Setup

For battles only (the simulator needs nothing but Node.js 18+): `node tools/fetch_site.mjs`, then `node sim/selftest.mjs --quick`. The steps below are for the Python analysis tools and the pretty-printed engine.

1. Get the source files (see `docs/data-sources.md`; `node tools/fetch_site.mjs` saves the main ones into `local/site/`): `core.json.gz` and the battle-simulator `.js` chunks, plus `characters.json` from dtwiki.
2. `python3 -I tools/build_local.py --dir <folder with those files>` (or `--har <file.har>`). Needs Python 3.10+; node + prettier for the pretty engine.
3. Put dtwiki's `characters.json` in `local/wiki/`.
4. Run scripts with `python3 -I`, e.g. `python3 -I analysis/kit.py 56113` (dump a battle skill) or `python3 -I model/runs/r7.py`.

`DT_LOCAL=/some/path` points everything at a different local folder.

## Rules

- Never commit the site's files, the game data or a HAR (HARs contain login cookies). `.gitignore` covers the usual names.
- Treat downloaded files as untrusted: run Python on them with `-I`, keep scripts outside `local/`.
