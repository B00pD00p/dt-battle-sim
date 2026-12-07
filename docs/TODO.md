# Later

Things deliberately postponed. Move an item up when it starts to matter.

- **Runestones** (user, 2026-12-06): they only multiply the four artifact attributes (strength / intellect / agility / versatility, about 1200 at 30M), which scale damage dealt and taken. The simulator has no runestone input; between equal-power teams these PvP factors cancel. Model the four end values directly when cross-tier matchups need them.
- **Power-relative strength**: the game's power score isn't in the battle data. Use tiers as power levels and play teams across tiers to find upsets.
- **Screenshot formations**: unit names for the TW teams the person posted (couldn't match icons).
- **Vivian's possession**: check it lands on the unit behind her.
- **Three-team balancing**: players run three teams side by side, so units can only be used once across them. Search for the best set of three teams instead of the best single team.
- **Radical steps against local optima**: generate teams from scratch (e.g. random valid teams from strong units, then hill-climb each), not only one-change tweaks of existing teams.
- **Drake on global?** He tested as the strongest new unit (round v7). dtwiki marks him not global (it was right about Gaia, Hypnos, Zeus, but its flag is wrong for some units, e.g. Crassus; see findings "dtwiki's global flag"), with no release date. Search for a global release, else ask the user before building teams around him.
- **Global-only re-run**: Gaia, Hypnos and Zeus are TW-only. Rebuild the best global team (Claude's Reflect without Gaia / Hypnos) and re-rank the field without them.
- **Unit screen, more hosts and tiers**: round v7 used two hosts (Red, Dark Gaia) at 30M. Add a third host without strong synergies, a 55M pass for the leaders, and Divinity 6 for units whose D6 is big (Mimir, Ophelia's Fervor).
- **Dark Gaia's Crassus slot**: a melee unit beats Crassus by about +0.2; update `teams/dark-gaia.json` (and the field) once the user agrees which one is realistic.
- **Animation speed for non-damage units** (user, 2026-12-06): test which units gain most from faster animations via attack speed (Meow-Meow Fist, Attack Speed set), i.e. support / tank skills whose cast scales (`ASkill.attack_speed_flag = 1`), not damage dealers scaling with attack speed. Start from units whose key utility skill has the flag (e.g. Xuan Wu's Mystic Beacon).
- **Evaluating small changes without full battles** (user, 2026-12-06; harness built as `sim/drill.mjs`, see sim/README.md; validate once the howlkin fix lands): small improvements add up but sit inside battle noise, and any change re-rolls the battle's random sequence. Plan: (1) stat-pool math first (which pool, what shares it, effective %); (2) a training-ground harness: the unit (or team) against a fixed dummy for a fixed time, measuring its own output (damage, shields, healing, Overdrives cast, time to cast key skills), and a fixed attacker for defensive changes (time to die, damage absorbed); near-deterministic, so 0.5% differences show; (3) full battles only when a hypothesis predicts a large effect in a specific matchup. The harness also answers the animation-speed question.
- **Site vs optimized builds**: compare each team with `builds: "site"` to measure what common wiki-copied builds cost.
- **Drill oddity to check**: in the first drill smoke run (howlkins off), Tohka on Star Crystal Bow instead of Greatsword delayed every unit's first Overdrive by about 1-2 s in every seed (Tohka 3.0 -> 4.0 s). Relics shouldn't touch team energy; find out why.
