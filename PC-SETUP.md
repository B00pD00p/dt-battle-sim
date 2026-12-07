# Running the simulator on your PC

The simulator runs the hideoutgacha battle engine under Node.js. On Windows it can use every core.

1. Install Node.js (the LTS version) from https://nodejs.org. Default options are fine.
2. Double-click `overnight.cmd` in this folder (background mode: a quarter of the cores, so you can keep working; run `overnight.cmd full` from a terminal for all cores but two when you're away). It runs the commands in `experiments\overnight-plan.txt` in order: a
   planned batch with a note on what each block should teach. Reports go to `results\*.txt`, raw results to
   `results\*.jsonl`. Stopping it is safe: run it again and it skips battles that already finished.
3. Keep the PC plugged in and set it not to sleep while it runs (Settings > System > Power).

Single runs, from a terminal in this folder:

    node sim\league.mjs league teams --tier max --seeds 16
    node sim\league.mjs impact teams\light-zeus.json --tier max --seeds 4 [--defense]
    node sim\league.mjs impact teams\light-zeus.json --report     (print the report of what has run so far)

Workers default to all cores but two, limited by free memory (about 0.4 GB each), and run at low priority so the PC stays usable; `--workers N` overrides, `set DT_WORKERS=N` sets the default for every command, `set DT_NORMAL_PRIORITY=1` turns low priority off.
`local\site\` holds the site's engine and data files; they stay on this PC and are not part of the repo.
