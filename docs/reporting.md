# How round results are reported (user, 2026-12-13)

The user's answers when asked how findings should be presented. CLAUDE.md points here; follow it for every round
read-out (overnight results, cloud checks).

## In chat

1. **Verdict per question first.** One line for each thing the user asked: change X / keep Y / not worth it /
   lead, being confirmed. Then anything new the round turned up.
2. **Team summaries next**, in CLAUDE.md's report format: each team's units with their slots, **Overdrive order**
   (user, 2026-12-13), damage carry with its %, difference maker, best / worst matchups.
3. **Effect sizes as win rate plus who lives and dies**: "+19 pts win rate (±11); Arachne, Lilith and Crassus alive
   in 25% of fights instead of 6%, Gaia survives 41 s". The HP margin can follow in brackets. Units' survival comes
   from `analysis/paired.py --units` (share of battles alive at the end, average seconds alive) and their damage share
   from `analysis/team_units.py`.
4. **Leads are shown, marked as leads** ("lead: 2-seed screen, confirming next round"), never presented as results.
5. End with the next round proposed (or queued, if asked).

## The kept doc: `reports/vNN.md`

A short markdown file per round (or pair of rounds read together), **not an artifact**: committed in `reports/`,
copied to the user's PC (`Documents\dt-battle-sim\reports\`) and sent in chat. It doesn't have to hold everything;
its job is to show **what was and wasn't tested, and how**. Sections:

1. **Asked**: the user's questions, in his words where short.
2. **Verdicts**: the chat verdicts, one line each.
3. **What was tested**: one table row per block: teams and variants (by unit / item, not file ids), field (global /
   TW), tier, seeds (fresh or screen), battles.
4. **What was not tested**: options left out and why, assumptions that could change the answer (builds, NPs off,
   which Otherworld version), and where a block can't see an effect (e.g. a team that loses 96% squeezes a screen).
5. **Results**: the relevant tables only, with labels and ranges (below). Units' survival for unit swaps.
6. **Builds changed**: any default build that moved in the sims this round (see Builds below), or "none".
7. **Next**: what the next round confirms or tests.

## Labels and ranges

Every number in a report has a label and a likely range (±2 SE of the paired difference):

| Label | Meaning |
|---|---|
| confirmed | \|t\| >= 2 on seeds the variant had never run (fresh seeds) |
| lead | \|t\| >= 2 on a screen's seeds; needs fresh seeds before it's a result (CLAUDE.md) |
| unclear | 1 <= \|t\| < 2 |
| no effect | \|t\| < 1 |

t is the HP-margin difference over its SE (the margin is more sensitive than wins). Add "(worse)" for negatives.

## Gear and other small changes

Win rate is blunt for gear (user, 2026-12-13): a real improvement can show as 0-3 points when the unit isn't pivotal
or the matchup is decided elsewhere, and most gear changes sit within 0-20 points. So there is **no fixed win-rate
threshold**: gear results are worked as leads, backed by the unit's own output in drills (`sim/drill.mjs`: damage,
healing, Overdrives against the practice dummy, or time alive in a defense drill) and by fresh-seed battles. A gear
change is "worth doing" when the confirmation battles don't show a loss and the drill shows the unit doing its job
better; say which.

## Builds in the sims (user, 2026-12-13)

- **The user's teams run on the best-known builds.** A build the user gives is the default until a better one is
  confirmed; a site default is the starting point otherwise. When a confirmed result changes a unit's build in the
  user's team files, say so in the report ("Builds changed") and update `docs/builds.md`.
- **Suboptimized teams** (field teams and others not yet optimized) run on hideoutgacha's default builds.
- `docs/builds.md` lists every unit of the user's teams with its sim build and where it came from.

## Tools

    python3 -I analysis/paired.py global=G.jsonl tw=T.jsonl [--seeds 2-7 --fresh] --units --md   # swaps, positions, confirmations
    python3 -I analysis/screen_fit.py R.jsonl DESIGN_DIR --md                                     # screens, per unit / slot
    python3 -I analysis/team_units.py R.jsonl                                                     # carries and survival
    node sim/drill.mjs SPEC.json --report --out R.jsonl                                           # drills
    node sim/league.mjs compare DIR ... --seeds 8 --first-seed 2                                  # fresh seeds after a 2-seed screen
