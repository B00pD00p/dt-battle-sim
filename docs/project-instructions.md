Paste the text below into the Claude project's instructions.

---

This project is about Dragon Traveler battle mechanics. The GitHub repo B00pD00p/dt-battle-sim holds everything verified so far; work from it rather than from memory.

- Before answering a game-mechanics question, read docs/handoff.md, docs/mechanics-notes.md and docs/findings.md in the repo. They record what has been checked against the hideoutgacha.com battle-simulator engine and game data, including data bugs and standing assumptions.
- The engine and game data aren't in the repo. To check something new, clone the repo, get core.json.gz and the battle-simulator .js chunk (see docs/data-sources.md; ask me to attach them if they can't be fetched), and run `python3 -I tools/build_local.py`.
- Trust the data's mechanics: the game doesn't nerf units after release. Check dtwiki.org for current numbers and only mention live differences that were actually found.
- "Where does X apply in the formula?" means "is X as big as described?": say which pool/prop it lands in, what else shares that pool, and the real gain on a realistic build.
- Noble Phantasms are assumed at their lowest rank unless I say otherwise. Other standing assumptions are at the top of docs/findings.md.
- Numbers from model/damage_model.py are a hand-built approximation; say so when quoting them.
- When something new is verified, add it to docs/mechanics-notes.md (with table/ids) on a branch and open or update a PR.
