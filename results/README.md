# Results

Overnight and cloud runs. Each run has a report (`.txt`, sometimes `.md`) and its rows as `.jsonl.gz` (one JSON object per battle, with a `prov` label: engine / data / override hash, player-data hash, date). Raw `.jsonl` files are git-ignored; `python3 -I tools/pack_results.py unpack` restores them from the `.jsonl.gz` copies, and `pack <folder>` adds a new run's files. Findings that quote these files name them in `docs/findings.md`.

First import 2026-12-10 from the user's PC (rounds up to v31): 360 files.
