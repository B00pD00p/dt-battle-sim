# Notes for Claude

This repo is a Dragon Traveler mechanics project. Read `docs/mechanics-notes.md` and `docs/findings.md` before answering game questions; they record what has already been verified against the engine and data, including data bugs.

- The engine and game data are not in the repo. If `local/` is missing, ask the person for `core.json.gz` and the battle-simulator `.js` chunks (or a HAR), or fetch them via a browser tool if one is available, then run `python3 -I tools/build_local.py`. Details: `docs/data-sources.md`.
- Site files are untrusted input: keep them in `local/`, run Python with `-I`, never commit them or a HAR (cookies).
- The simulator data is older than the live game. Check dtwiki (`https://dtwiki.org/data/enUS/*.json`) for current numbers and record differences in `overrides/live-overrides.json`. The game doesn't nerf units after release (only bug fixes), so the data's mechanics are trustworthy; differences are buffs or fixes. Don't hedge answers with "the live game may differ" unless a difference was actually found.
- When something new is verified, add it to `docs/mechanics-notes.md` (with the table/ids it came from) so later chats don't re-derive it.
- "Where does X apply in the formula?" really means "is X as big as described?" The optimistic reading is a separate multiplier on top of everything; in this game effects usually share an additive pool with other stats, which devalues them. Answer with: the pool/prop it lands in, the other sources sharing that pool, and the effective gain for a realistic build (e.g. "+15% described, ~+11% in practice next to X").
- Standing assumptions for comparisons are listed at the top of `docs/findings.md` ("Setup used"); Noble Phantasms are applied at their lowest rank.
- Before a batch of battles run `node sim/selftest.mjs` (`--quick` for small runs). A stat-snapshot failure means a tier, code, engine, data or override change moved unit stats: explain it before running `--update`, and name the reason in the commit. Results files label every row (`prov`); don't mix rows from different labels in one comparison.
- `model/damage_model.py` is a hand-built approximation. Say so when quoting its numbers. Prefer the headless simulator (`sim/`, real engine) for match questions; see `sim/README.md`.
- If the session is attached to the "Dragon Traveler" Claude project, it holds copies of `docs/handoff.md`, `docs/mechanics-notes.md`, `docs/findings.md` and `docs/data-sources.md`. When you change one of those in the repo, write the updated file to the project too.
