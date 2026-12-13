# analysis scripts

Run from anywhere with `python3 -I analysis/<script>.py`. All read `local/` via `paths.py`.

- `dt.py`: loads `core.json`; helpers to decode binary fields (`ints`, `dbls`, `idmap`, `strs`) and `row(table, id)`.
- `kit.py <battle skill ids...>`: dumps active/passive skills, factors, actions, buffs and projectiles of battle skills (e.g. a hero's 5611x skills, subclass 50304).
- `trace.py`: lower-level `show` / `action` / `buff` / `pskill` tracers.
- `buffcats.py`: buff categories (`gain_debuff`) and which actions add each buff.
- `startfx.py`, `startfx2.py`, `passtime.py`, `startcasts.py`, `startcast.py`, `asstart.py`: start-of-battle effects, their owners (heroes, NPs, subclasses, sets), timings, and attack-speed-affected start casts. Outputs go to `local/out/`.
- `pools.py`, `pct2.py`, `maxg.py`, `misc410.py`, `pool_owners.py`, `pool_battle.py`, `report.py`, `graph.py`, `owners.py`, `parents.py`: stat-pool source scans (which props each source feeds).
- `roars.py`, `roars2.py`, `wyrmdef.py`: Dragonroar / wyrm stat scans.
- `dmgtypes.py`: damage types per action.
- `wiki.py`: reads dtwiki character data.
- `funcs.py`, `tables.py`, `list.py`: generic dumps of engine functions, tables and HAR listings.
- `kitscan.py [--csv out.csv]`: static triage of every unit's dtwiki text: biggest ratios per skill type (ATK / HP / DEF / shield, "N times" multiplied out) and utility keyword counts. For choosing what to test, not a strength ranking.
- `paired.py G=a.jsonl T=b.jsonl [--seeds 2-7 --fresh] [--units] [--md]`: the standard read-out for one-change rounds (`league.mjs compare`, ids PREFIX--VARIANT vs PREFIX--base): win-rate change in points with a likely range, label (confirmed / lead / unclear / no effect), margin, and with `--units` who lives / dies. Format: `docs/reporting.md`.
- `screen_fit.py ... --md`: a screen's options per group as win-rate points with labels, for round reports.
- `screen_report.py <results.jsonl> [--heroes <file>]`: one drop-in screen (`sim/league.mjs variants --only pool` + `compare`): margin, Δ vs the host base and the swapped unit's damage / healing / survival from the compact per-hero rows (`pu`).
- `screen_combine.py [--heroes <file>] <host1.jsonl> <host2.jsonl>`: Δ per unit per host and the mean. Hero names come from `local/heroes.json` unless `--heroes` gives a catalog dump `[{id, slug, q, cls}]` (adds rarity and class).
