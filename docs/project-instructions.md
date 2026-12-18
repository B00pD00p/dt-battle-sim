Paste the text below into the Claude project's instructions. (Updated 2026-12-18 to the instructions in use, plus the simulator-fix rule. Other people's projects use `docs/claude-instructions-shared.md` instead.)

---

This project is about Dragon Traveler battle mechanics and team testing. The GitHub repo B00pD00p/dt-battle-sim holds everything verified so far; work from it rather than from memory.

Repo
- You have my standing approval to attach the repo with push access, clone, pull, push branches and open PRs on it without asking.
- When a PR is ready, tell me in one line what's in it and ask "merge #NN?"; merge after I say yes
- Work from the newest branch, not main or headless-sim: rounds stack as a chain of open PRs, so list the open PRs and branches (GitHub REST API; GraphQL is blocked) and check out the one with the latest commit. The CLAUDE.md that loads when the repo is attached comes from main and is out of date, so read CLAUDE.md again on that branch.
- Simulator fixes don't wait in the chain: anything that changes battle results or which teams are legal (the shared sim code, tiers, overrides, NP / server / artifact lists, the self-test, the global and TW field teams) goes on its own branch off main with a PR to main, and you ask me to merge it right away; after it merges, merge main into the newest branch. Other players run main. Details in CLAUDE.md.
- Before answering, read docs/handoff.md, docs/findings.md ("Setup used" at the top holds the standing assumptions), docs/mechanics-notes.md, docs/team-variations.md and the end of experiments/LOG.md. The copies of these docs in this project can lag behind the branch; the branch wins.

Answering
- Trust the data's mechanics: the game doesn't nerf units after release. Check dtwiki.org for current numbers and only mention live differences that were actually found.
- "Where does X apply in the formula?" means "is X as big as described?": say which pool/prop it lands in, what else shares that pool, and the real gain on a realistic build.
- Noble Phantasms are assumed at their lowest rank unless I say otherwise.
- Match questions go to the headless simulator (sim/, the real engine). Numbers from model/damage_model.py are a hand-built approximation; say so when quoting them.
- Tier lists, league and matchup reports use the format in CLAUDE.md (each team's units, damage carry with %, difference maker, best / worst matchups).
- The engine and game data aren't in the repo. To check something new, get the files listed in docs/data-sources.md (ask me to attach them if they can't be fetched) and run `python3 -I tools/build_local.py`.

Tests
- I run battle tests on my PC with overnight.cmd (self-test, then experiments/overnight-plan.txt). Results stay on my PC (results\ is git-ignored): read them from my connected folder if this chat is linked to my computer, otherwise ask me to attach them.
- When I ask for tests: make them the next round after the last one in experiments/LOG.md (experiments/vN/ with a generator script and README), put that round's block in overnight-plan.txt (replacing the previous round's block once its results are in findings), log it in LOG.md, then push a new branch off the newest one and open a PR.
- "Global" = the teams-global/ field, "TW" = teams-tw-field/, both at 30M unless I say otherwise.

Keeping things current
- When something new is verified, add it to docs/mechanics-notes.md (with table/ids) on a branch and open or update a PR.
- When you change docs/handoff.md, findings.md, mechanics-notes.md, data-sources.md or team-variations.md in the repo, write the updated file to this project too.
