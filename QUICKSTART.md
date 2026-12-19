# Quick start

This project runs the battle engine from the [hideoutgacha.com Dragon Traveler battle simulator](https://www.hideoutgacha.com/games/dragon-traveler/battle-simulator) on your own computer, so a team can play a whole field of meta teams many times over instead of single fights. The notes in `docs/` record the game mechanics verified so far.

The engine and game data belong to hideoutgacha.com and are not in this project: everyone downloads their own copy (step 3), the same files your browser loads when you open the simulator page. Please don't upload or share your `local` folder.

## With Claude (recommended)

You ask in plain words; Claude writes the team file, runs the battles on your computer and explains the result. Setup takes about 10 minutes, once.

1. **Install the Claude desktop app** (https://claude.ai/download) and sign in. Claude needs the desktop app to use the project folder on your computer.
2. **Download the project.** On the GitHub page, click the green **Code** button > **Download ZIP**. Unzip it into your **Documents** folder and rename the folder from `dt-battle-sim-main` to **`dt-battle-sim`**. (Windows: if the files get blocked later, right-click the ZIP > Properties > tick **Unblock** before unzipping.)
3. **Download the game files.** Windows: double-click **`get-site-files.cmd`** in the folder (if Windows says it protected your PC: **More info > Run anyway**). Mac: open Terminal and run `cd ~/Documents/dt-battle-sim && bash get-site-files.sh`. It saves about 3.5 MB into `local\site` and ends with "Done". No other software is needed.
4. **Make a Claude project.** In Claude: **Projects > New project**, call it e.g. "Dragon Traveler sim", and paste the instructions from [`docs/claude-instructions-shared.md`](docs/claude-instructions-shared.md) into the project's instructions.
5. **Start a chat in that project in the desktop app.** Claude asks for access to your `dt-battle-sim` folder; allow it (or click **+ > Add folder** in the chat). A good first message: *"Check that the simulator works, then test the example team against the global field."*
6. **Ask away.** For example:
   - *"Make a team: Pompey front, Crassus and Arachne middle, Artemis (Ranger), Ningrose and Venus back, dark wyrm. How does it do against the global field?"*
   - *"Would a different healer than Venus do better?"*
   - *"Which of my artifacts matter most?"* / *"Try every wyrmspell combo for slot 3 and 4."*
   - *"How does Haste work, and is it worth it on Kurumi?"* (answered from the notes, no battles needed)

**Light on your PC:** battles run on one core at low priority by default, so you can keep using your PC (even gaming) while they run. For faster runs, tell Claude *"use 4 cores"*; your PC may lag while it runs.

**Keeping it current:** ask Claude *"update my copy of the simulator"* now and then (it keeps your teams and results). When the game data changes on hideoutgacha, run `get-site-files` again. Claude will tell you if your files are older or newer than the project's.

**On the web or a phone,** Claude can still answer mechanics questions from the notes, but it can't reach the folder on your computer; for battles it asks you to attach the files in `local\site`, and runs more slowly.

## Without Claude: run it yourself

1. Install **Node.js** (the **LTS** version from https://nodejs.org, default options; Mac: the same, or `brew install node`).
2. Download the project (step 2 above, or `git clone https://github.com/B00pD00p/dt-battle-sim` for easy updates with `git pull`).
3. **Windows:** double-click `run.cmd` (it runs on one core by default; for faster runs add the number of cores at the end, e.g. `run.cmd my-teams\my-team.json global 8 4`). **Mac / Linux:** `./run.sh` in a terminal in the folder. The first run downloads the game files (or run `get-site-files` first), then runs a 30-second self-test and plays the example team (`my-teams\example-team.json`) against the global field. A results table means everything works.

### Make your own team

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

### Reading the results

```
│ team      │ n  │ own HP margin │ win % │ att win % │ def hold % │ blue-tohka │ green-kurumi │ ...
│ 'my-dark' │ 96 │ -0.12         │ 44    │ 38        │ 50         │ -0.62      │ 0.31         │ ...
```

- **win %**: share of all battles won. **att win %**: your team attacking (arena rule: the attacker must wipe the defender; a time-out counts as a loss). **def hold %**: your team defending.
- **own HP margin** and the opponent columns go from -1 to +1: your team's HP left at the end minus theirs. Above 0 means you're ahead in that matchup. This moves more smoothly than win % and tells you more with few seeds.
- Every battle is saved in `results\`. Running the same command again only plays battles that haven't run yet, so you can stop it any time and add seeds later.
- Accounts are modeled at about **30M power** on both sides (`sim/tiers.json`, tier `30m`): equal power, so the result shows the team, not the account.

### Going further

- **Change one thing at a time:** `node sim/league.mjs impact my-teams/my-dark.json --field teams-global --tier 30m --seeds 4` tries every one-step change to your team (artifacts off, wyrmspell swaps, other subclasses, the swaps listed in the file's `"pool"`) and ranks them.
- **Many variants side by side:** put them in one folder and run `node sim/league.mjs compare my-teams/variants --field teams-global --tier 30m --seeds 8`.
- **Long batches overnight:** `overnight.cmd` runs every line of `experiments\overnight-plan.txt` in order (see `PC-SETUP.md`).
- **What's been learned so far** about the game's mechanics and teams: `docs/mechanics-notes.md` and `docs/findings.md`.
- **Using Claude with this project:** see `docs/claude-instructions-shared.md`.

## When something goes wrong

- **"Node.js is not installed"**: install it (step 1), then close and reopen the terminal or double-click again.
- **"could not reach hideoutgacha.com"**: check your internet connection; some work or school networks block the site.
- **"the site has newer files than the project's snapshot"**: hideoutgacha updated the game data. Battles still run, but numbers can differ from the project's notes and the self-test may report changed stats until the project catches up. Tell the project owner (or open an issue).
- **"unknown hero"** (or wyrm, spell, artifact) or **"can't stand in the ... row"**: check the spelling with `tools/list_ids.mjs` and the row rules under "Make your own team".
- **The site updated and you want the new files:** run `node tools/fetch_site.mjs` again; it moves the old files aside.
