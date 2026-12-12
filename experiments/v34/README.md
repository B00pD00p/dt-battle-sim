# Round v34: TW units for the user's Otherworld, and Green Kurumi vs Dark in the user's account (30M)

User request (2026-12-10): run swaps on the Otherworld lineup with TW units ("it's going to stay a weak team for now, I
just need to know what's best to replace in the future and what units to be on the lookout for"), and how much the
account would improve by going Kurumi, given that Artemis is pulled between Green Kurumi and Blue Tohka and that
damage-only units age badly. The user's planned teams: Blue Tohka (Xuan Wu, Tohka, Azure Dragon, Artemis, Ophelia,
Scheherazade); Dark (Pompey -> Gaia later, Lilith, Arachne, Crassus, Atanith -> Hypnos later, Poseidon); Otherworld
(round v33). Green Kurumi would replace Dark (Lilith and Arachne move over); the user owns Chiron but not Caesar, and
can't build new units without heavy investment, so every team uses only units the user named.

Files: `python3 -I experiments/v34/make.py` (rules in its docstring).

**A. `ow-swaps/` (61 teams)**: the Otherworld with Lupin (round v33's best: Kotori on Guardian, Asmodeus, Faust on
Elementalist, Spimo, Lupin, Loki) and every swap of one unit for a candidate. Candidates, TW side (in the simulator data,
not used by the user's other teams, not Dead or Alive collab, not SSR): Galahad (guardian), Drake, Hercules (warriors),
D'Artagnan, Hera (archers), Erato (priest), Zeus, Catherine = dtwiki's Yekaterina (mages). Yardsticks: Salome, Urd,
Venus (the field Otherworld's units, global). Global dates (dtwiki 2026-12-10): Lupin 2026-12-31, Zeus 2027-01-07,
Yekaterina 2027-01-14, Hera 2027-02-04; Galahad, Drake, D'Artagnan, Erato and Hercules have none. Bice and Siegrid
(global 2027-02-11) are newer than the simulator data and can't be tested. Of the candidates only Catherine owns a Noble
Phantasm (Scepter of Deep Winter), which runs as on TW; Hera, Drake, Galahad, Zeus, D'Artagnan, Erato, Hercules, Urd
and Lupin have none in the data (checked 2026-12-11).
Screen: 2 seeds against the optimized global field (`experiments/v31/field`, 24 battles per team) and against the TW
field with Tohka (`teams-tw-field`, the likely future meta; 28 battles), 3,172 battles. Then confirm the leaders one at a
time on fresh seeds.

**B. `accounts/` (11 teams)**, each its own group: Blue (field version) and Blue with Atanith / Crassus / Poseidon for
Artemis; the user's Dark and its future version (Gaia, Hypnos); Green Kurumi from the user's units (Pompey, Lilith,
Arachne, Kurumi, Chiron + Artemis, or + Atanith / Crassus / Poseidon); the Otherworld. 8 seeds against the global
field (96 battles per team; Blue skips its mirror, 80) and 4 against the TW field (56), 1,672 battles. Account plans
compared: Blue + Dark + Otherworld (now / with Gaia and Hypnos) vs Green + Blue + Otherworld with Artemis in either
team; the score is the sum of the three teams' margins (`analysis/three_team.py`), the Otherworld being the same in
every plan.

About 4,850 battles; round v32 (about 1,730) runs after it.

## Reading the results

    python3 -I analysis/screen_report.py results/v34-ow-global.jsonl     (or compare reports in results/v34-*.txt)
    python3 -I analysis/team_units.py results/v34-acct-global.jsonl
    python3 -I analysis/three_team.py --teams experiments/v34/accounts --results results/v34-acct-global.jsonl
