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
