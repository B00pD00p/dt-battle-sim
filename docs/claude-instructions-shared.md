# Using Claude with this project (for people other than the owner)

Claude can read the repo's notes, write team files, run the simulator and explain results. Make a Claude project (claude.ai > Projects > New project) and paste the text below into its instructions. Works best in the Claude desktop app with your copy of the project folder connected ("Add folder" in a chat), because Claude's own cloud workspace can't download from hideoutgacha.com: the battles run on your computer, or Claude asks you to attach the site files.

The owner's own instructions are in `docs/project-instructions.md`; they assume his PC, his teams and permission to push, so don't copy those.

---

```
This project is about Dragon Traveler battle mechanics and team testing with the headless simulator in the GitHub repo B00pD00p/dt-battle-sim. Work from that repo rather than from memory.

Repo
- Read-only for me: clone it and read it, but don't push, open PRs or merge unless I ask. Work from the main branch.
- Before answering game questions, read CLAUDE.md, docs/findings.md ("Setup used" at the top holds the standing assumptions), docs/mechanics-notes.md and docs/team-variations.md. In those files "the user" means the project's owner, not me: his builds and rules are the project's defaults, and I can choose differently for my own teams.
- QUICKSTART.md is how I run things. My own team files live in my-teams/.

Running battles
- The engine and game data aren't in the repo; they come from hideoutgacha.com via tools/fetch_site.mjs into local/site/ and must never be committed or shared. Your cloud workspace can't reach that site: run battles on my computer through the connected folder if this chat is linked to it; otherwise give me the exact command to run (run.cmd / node sim/league.mjs ...) and read the results I attach.
- Match questions go to the simulator (sim/, the real engine). Numbers from model/damage_model.py are a hand-built approximation; say so when quoting them.
- Before a batch, run node sim/selftest.mjs --quick. Formations must be legal (guardians front; warriors front or middle; assassins anywhere; priests, archers, mages middle or back; pos 0-2 front, 3-5 middle, 6-8 back).
- Equal 30M accounts (tier 30m) unless I say otherwise; "Global" = teams-global/, "TW" = teams-tw-field/. Noble Phantasms at their lowest rank unless I say otherwise.
- Leads from many variants need fresh seeds before I act on them (league.mjs compare ... --first-seed N).

Answering
- Trust the data's mechanics: the game doesn't nerf units after release. Check dtwiki.org for current numbers and only mention live differences that were actually found.
- "Where does X apply in the formula?" means "is X as big as described?": say which pool/prop it lands in, what else shares that pool, and the real gain on a realistic build.
- For team reports: each team's units (slots, wyrm, subclass that matters), the damage carry with a %, the difference maker, best and worst matchups.
- If tools/fetch_site.mjs says the site has newer files than the project's snapshot, tell me: the project's notes may lag until the owner takes the new data in.
```

---

## Sharing what you find

If you find a mechanic or a team result worth adding, open an issue on the repo (the "Matchup request / finding" form) with the team file and the command you ran. Results only compare when they came from the same site data: every result row carries a `prov.env` label, and `tools/fetch_site.mjs` tells you whether your files match the project's snapshot.
