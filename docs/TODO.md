# Later

Things deliberately postponed. Move an item up when it starts to matter.

- **Calibrate the account systems against the game, one at a time** (user, 2026-12-06; after the howlkin fix, commit 550ad05). Same method as the howlkins: for each system, find how the engine scales it (level / star / quality multipliers), ask the user for one in-game number it should produce, and fix the tier until the simulator matches. Start with **artifacts** and the **wyrmspell system** (wyrmspell quality / star levels, sub-slot inlays, relation tracks, stellar titles), then oaths (relations) and Class Destinies (job trees). Reference point: the user's Artemis, grade IV level 83, no gear, no relic, shows HP 5.27M, ATK 667.5K, Crit Resist 124; the simulator (30m tier) gives HP 6.79M, ATK 1.27M (1.03M without the wyrm's aura buff), Crit Resist 118. Switching off howlkins, spells, relations or jobTrees each cuts her ATK by about 25-30%, so the overshoot is in one or more of those. Script: switch systems off and read props 1002 / 1001 / 67 with `DT_EXPOSE_BATTLE=1` (see mechanics-notes, Simulator input facts).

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
