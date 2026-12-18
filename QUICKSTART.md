# Quick start: simulate your own team

This project runs the battle engine from the [hideoutgacha.com Dragon Traveler battle simulator](https://www.hideoutgacha.com/games/dragon-traveler/battle-simulator) on your own computer, so you can play a team against a whole field of meta teams many times over instead of clicking through single fights. Setup takes about 10 minutes, once.

## 1. Install Node.js

Download the **LTS** version from https://nodejs.org and install it with the default options. (Mac: the same, or `brew install node`.)

## 2. Get the project

- **Easiest:** on the GitHub page, click the green **Code** button > **Download ZIP**, then unzip it somewhere, e.g. `Documents\dt-battle-sim`.
- **With git** (easy updates later with `git pull`): `git clone https://github.com/B00pD00p/dt-battle-sim`

## 3. First run

**Windows:** double-click `run.cmd` in the project folder. **Mac / Linux:** open a terminal in the folder and run `./run.sh`.

The first run downloads the battle engine and game data (about 3.5 MB) from hideoutgacha.com into `local\site`, the same files your browser loads when you open the simulator page. Then it runs a 30-second self-test and plays the example team (`my-teams\example-team.json`) against the global field. Seeing a results table means everything works.

The engine and data belong to hideoutgacha.com. Everyone downloads their own copy this way: please don't upload or share the `local` folder.

## 4. Make your own team

1. Copy `my-teams\example-team.json` to a new name, e.g. `my-teams\my-dark.json`, and open it in any text editor (Notepad works; [VS Code](https://code.visualstudio.com) is nicer).
2. Edit it. Each hero entry:

   ```json
   { "hero": "artemis", "pos": 6, "order": 0, "subclass": "Ranger" }
   ```

   | Field | Meaning |
   |---|---|
   | `hero` | the hero's name as the simulator spells it |
   | `pos` | slot: 0-2 front row, 3-5 middle, 6-8 back. The game's rules apply: guardians front only; warriors front or middle; assassins anywhere; priests, archers and mages middle or back. |
   | `order` | Overdrive (ultimate) order: 0 goes first |
   | `subclass`, `gear` | optional; left out, the hero uses the site's default build. `"gear": { "armor": "Haste", "weapon": "Last Whisper", "accessory": "Eagle Warrior Portrait" }` |

   The `wyrm` block holds the dragon (`id`), its four wyrmspells (`spells`, matching the wyrm's faction) and its `artifacts`.
3. To look up names, run this in a terminal opened in the project folder (Windows: click the folder's address bar, type `cmd` and press Enter):

   ```
   node tools/list_ids.mjs heroes          (all heroes, with class and allowed slots)
   node tools/list_ids.mjs heroes mage     (filter by any word)
   node tools/list_ids.mjs wyrms
   node tools/list_ids.mjs wyrmspells
   node tools/list_ids.mjs artifacts
   node tools/list_ids.mjs subclasses archer
   node tools/list_ids.mjs gear
   ```
4. Run it: double-click `run.cmd` and type the file name when asked, or from a terminal:

   ```
   run.cmd my-teams\my-dark.json global 8      (Windows)
   ./run.sh my-teams/my-dark.json global 8     (Mac / Linux)
   ```

   `global` plays your team against `teams-global\`, the global-server meta field; `tw` uses `teams-tw-field\`, the Taiwan-server field. The last number is the number of seeds (battles per matchup per side): 8 is a quick look, 16+ for numbers you want to rely on.

## 5. Reading the results

```
│ team      │ n  │ own HP margin │ win % │ att win % │ def hold % │ blue-tohka │ green-kurumi │ ...
│ 'my-dark' │ 96 │ -0.12         │ 44    │ 38        │ 50         │ -0.62      │ 0.31         │ ...
```

- **win %**: share of all battles won. **att win %**: your team attacking (arena rule: the attacker must wipe the defender; a time-out counts as a loss). **def hold %**: your team defending.
- **own HP margin** and the opponent columns go from -1 to +1: your team's HP left at the end minus theirs. Above 0 means you're ahead in that matchup. This moves more smoothly than win % and tells you more with few seeds.
- Every battle is saved in `results\`. Running the same command again only plays battles that haven't run yet, so you can stop it any time and add seeds later.
- Accounts are modeled at about **30M power** on both sides (`sim/tiers.json`, tier `30m`): equal power, so the result shows the team, not the account.

## Going further

- **Change one thing at a time:** `node sim/league.mjs impact my-teams/my-dark.json --field teams-global --tier 30m --seeds 4` tries every one-step change to your team (artifacts off, wyrmspell swaps, other subclasses, the swaps listed in the file's `"pool"`) and ranks them.
- **Many variants side by side:** put them in one folder and run `node sim/league.mjs compare my-teams/variants --field teams-global --tier 30m --seeds 8`.
- **Long batches overnight:** `overnight.cmd` runs every line of `experiments\overnight-plan.txt` in order (see `PC-SETUP.md`).
- **What's been learned so far** about the game's mechanics and teams: `docs/mechanics-notes.md` and `docs/findings.md`.
- **Using Claude with this project:** see `docs/claude-instructions-shared.md`.

## When something goes wrong

- **"Node.js is not installed"**: install it (step 1), then close and reopen the terminal or double-click again.
- **"could not reach hideoutgacha.com"**: check your internet connection; some work or school networks block the site.
- **"the site has newer files than the project's snapshot"**: hideoutgacha updated the game data. Battles still run, but numbers can differ from the project's notes and the self-test may report changed stats until the project catches up. Tell the project owner (or open an issue).
- **"unknown hero"** (or wyrm, spell, artifact) or **"can't stand in the ... row"**: check the spelling with `tools/list_ids.mjs` and the row rules in step 4.
- **The site updated and you want the new files:** run `node tools/fetch_site.mjs` again; it moves the old files aside.
