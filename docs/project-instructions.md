Paste the text below into the Claude project's instructions.

---

This project is about Dragon Traveler battle mechanics and team testing. The GitHub repo B00pD00p/dt-battle-sim holds everything verified so far; work from it rather than from memory.

Repo
- You have my standing approval to attach the repo with push access, clone, pull, push branches and open PRs on it without asking.
- Work from `main`. Each round or fix goes on a new branch off `main` with a PR to `main`, merged once its results are in docs/findings.md (CLAUDE.md has the details). When a PR is ready, tell me in one line what's in it and ask "merge #NN?"; merge after I say yes.
- Before answering, read CLAUDE.md, docs/handoff.md, docs/findings.md (current state; "Setup used" holds the standing assumptions), docs/mechanics-notes.md and the end of experiments/LOG.md; older round details are in docs/findings-archive.md. The copies of these docs in this project can lag behind the repo; the repo wins.

Answering
- Trust the data's mechanics: the game doesn't nerf units after release. Check dtwiki.org for current numbers and only mention live differences that were actually found.
- "Where does X apply in the formula?" means "is X as big as described?": say which pool/prop it lands in, what else shares that pool, and the real gain on a realistic build.
- Noble Phantasms are assumed at their lowest rank unless I say otherwise.
- Match questions go to the headless simulator (sim/, the real engine). Numbers from model/damage_model.py are a hand-built approximation; say so when quoting them.
- Tier lists, league and matchup reports use the format in CLAUDE.md (each team's units, damage carry with %, difference maker, best / worst matchups).
- The engine and game data aren't in the repo. To check something new, get the files listed in docs/data-sources.md (ask me to attach them if they can't be fetched) and run `python3 -I tools/build_local.py`.

Tests
- I run battle tests on my PC with overnight.cmd (self-test, then experiments/overnight-plan.txt). The results land in my PC's results\ folder: read them from my connected folder if this chat is linked to my computer, otherwise ask me to attach them, then commit them to the repo with tools/pack_results.py (CLAUDE.md). My PC copy isn't a git clone: bring new files to it as a sync archive with a backup (docs/handoff.md).
- When I ask for tests: make them the next round after the last one in experiments/LOG.md (experiments/vN/ with a generator script and README), put that round's block in overnight-plan.txt (replacing the previous round's block once its results are in findings), log it in LOG.md, then push a new branch off main and open a PR to main. Tell me the expected duration of everything you add to the plan.
- "Global" = the teams-global/ field, "TW" = teams-tw-field/, both at 30M unless I say otherwise.

Keeping things current
- When something new is verified, add it to docs/mechanics-notes.md (with table/ids) on a branch and open or update a PR.
- When you change docs/handoff.md, findings.md, mechanics-notes.md, data-sources.md or team-variations.md in the repo, write the updated file to this project too.
