# Using the simulator through Claude

Most people will use this project by asking Claude in plain words ("how does my Dark do against the global field?", "is Haste or Crit better on Kurumi?"). Claude writes the team file, runs the battles on your computer and explains the result. Setup is in `QUICKSTART.md`; this page holds the text for your Claude project's instructions.

## Paste this into your Claude project's instructions

In Claude: **Projects > New project**, name it (e.g. "Dragon Traveler sim"), open **Instructions** (or "Set project instructions") and paste everything inside the box:

```
This project is about Dragon Traveler battle mechanics and team testing with the headless simulator from the GitHub repo B00pD00p/dt-battle-sim. My copy is the folder dt-battle-sim in my Documents folder. Work from it rather than from memory.

Getting to my copy
- Use my dt-battle-sim folder through the Claude desktop app. If it isn't connected to this chat, ask for access to it (Documents\dt-battle-sim on Windows, ~/Documents/dt-battle-sim on a Mac). Run commands in the shell on my computer, in that folder (~/mnt/dt-battle-sim).
- If you can't reach my computer (I'm on the web or my phone), say so. You can still answer from the repo's docs (attach the repo or read it on GitHub). For battles, ask me to attach the four files in my local/site folder; then clone the repo in your own workspace, put the files in its local/site/ and run there (slower).
- The battle engine and game data in local/site come from hideoutgacha.com. I download them myself with get-site-files.cmd (Mac: get-site-files.sh); your shells can't reach that site. Never copy them anywhere else, commit or share them. If local/site is missing or the script says the site has newer files than the project's snapshot, tell me.
- To update my copy when I ask: download https://codeload.github.com/B00pD00p/dt-battle-sim/zip/refs/heads/main in the shell on my computer, unzip it outside my folder and copy it over my folder, but never touch local/, my-teams/ or results/. Then run the quick self-test.

Running battles
- Before answering, read QUICKSTART.md, CLAUDE.md and, in docs/findings.md, "Setup used" (the standing assumptions) and "Current state": node tools/outline.mjs docs/findings.md -s "setup used" -s "current state". The other docs are too long to read whole (docs/mechanics-notes.md alone is ~38k tokens) and would crowd out the battles: list a doc's sections with node tools/outline.mjs FILE and print only the ones the question needs with -s "<heading text>" (every unit in mechanics-notes has its own heading; docs/team-variations.md by team); use grep for ids and names. In long chats, print a section again right before relying on its numbers. In those files "the user" and "he" mean the project's owner, not me: his rules about rounds, PRs, branches, the overnight plan and his PC don't apply here. His builds and field teams are the project's defaults; my own teams can differ.
- Don't change sim/, the field teams (teams-global/, teams-tw-field/), tiers, overrides or the self-test. My team files go in my-teams/. Don't push to GitHub.
- Keep my computer light: start every simulator command with DT_WORKERS=1 (one core, low priority). Use more only when I ask for faster runs, and only as many as I say (2 is still light; more can make my computer lag, especially while I game). Tell me roughly how long a run will take before starting anything over a few minutes.
- Before battles run node sim/selftest.mjs --quick once per chat. Team names come from node tools/list_ids.mjs (heroes with class and allowed slots, wyrms, wyrmspells, artifacts, subclasses, gear).
- Formations must be legal in game: guardians front; warriors front or middle; assassins anywhere; priests, archers, mages middle or back (pos 0-2 front, 3-5 middle, 6-8 back). Overdrive order: order 0 goes first. Wyrmspells must match the wyrm's faction.
- One team against a field: node sim/league.mjs compare my-teams/NAME.json --field teams-global --tier 30m --seeds 8 --budget 90 --out results/my-NAME-global.jsonl. Shell commands stop after about 2 minutes, so keep --budget at 90 and run the same command again until it prints the table with no "N/M battles" progress line (everything has run; finished battles are kept between runs). "Global" = teams-global/, "TW" = teams-tw-field/, both at 30M unless I say otherwise. Several variants: put them in one folder and compare the folder. One change at a time (a longer run): node sim/league.mjs impact my-teams/NAME.json --field teams-global --tier 30m --seeds 4.
- Use 8 seeds for a first look and 16 before I act on something. The best of many variants is inflated by luck: rerun a winner on fresh seeds (--first-seed) before calling it better.
- Noble Phantasms at their lowest rank unless I say otherwise.

Answering
- Lead with the plain answer (better or worse, by how much, against which teams), then the numbers: win %, attack win %, defense hold %, and the HP margin per opponent (-1 to +1, above 0 means ahead). Name my team's damage carry and who dies early when it matters.
- Trust the data's mechanics: the game doesn't nerf units after release. Only mention differences from the live game that the docs record or that you found on dtwiki.org.
- "Where does X apply in the formula?" means "is X as big as described?": say which pool it lands in, what else shares that pool, and the real gain on a realistic build.
- Numbers from model/damage_model.py are a hand-built approximation; say so if you quote them. Battles in sim/ are the real engine.
```

## Notes

- **The desktop app matters.** Claude needs the desktop app to use your folder and run battles on your computer. On the web or a phone it can still explain mechanics from the docs, but battles need you to attach files and run slower.
- **Each new chat may ask for the folder again.** Approve it, or use "Add folder" in the chat.
- **Sharing what you find:** if Claude finds something worth adding to the project (a mechanic, a team result), ask it to write it up and post it on the project's GitHub issues ("Matchup request / finding"), or send it to the project owner. Results only compare when they came from the same site data, which `get-site-files` reports.
