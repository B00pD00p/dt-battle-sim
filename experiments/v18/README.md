# Round v18: units never given a fair trial (planned 2026-12-07)

**Question.** Which global and TW units have never been tested properly, and do any of them beat what the teams use now?

**Why a new screen.** Round v7 dropped every quality 6-7 unit into two hosts, but each class always replaced the same unit, and most of those units were the ones the teams can't do without:

| Class | Replaced in Red host | Replaced in Dark Gaia host | Fair slots |
|---|---|---|---|
| Warrior / assassin | Saad (load-bearing then) | Crassus (weakest slot) | 1 |
| Archer | Hera (Red synergy) | Ningrose (35% of Dark's damage) | 0 |
| Mage | Aibell (47% of Red's damage) | Arachne (core) | 0 |
| Guardian | Galahad | Gaia (irreplaceable) | 1 |
| Priest | Morgana (load-bearing) | Hypnos (irreplaceable) | 0 |

So mages, priests and archers lost by construction, and every unit had at most one slot where it could look good. The screen also ran before the howlkin fix (effects 6-11x too strong), before the Master auras, live overrides and the mirror fix, so all its numbers are provisional. Quality 5 (SSR) units were never tested at all (now dropped except Atanith and Chiron).

## How v18 avoids the wrong swap

1. **Swap out soft slots only, chosen from measurements.** Per-hero results of rounds v13-v16 (current setup, global field), averaged over 116-332 battles per team:

| Host (global field) | Soft slot | Evidence | Protected (not swapped) |
|---|---|---|---|
| Dark (global) | Crassus | 7% of the team's damage, first to fall (14.7 s) | Artemis, Ningrose (35% each), Arachne |
| Dark (global) | Pompey | tank stand-in for Gaia, 4% damage | |
| Dark (global) | Venus | stand-in for Hypnos, 1% damage, 38M healing | |
| Green Kurumi | Hitomi | 5.5% damage; Arachne for Hitomi +0.19 / +0.25 (v16) | Kurumi (55%), Artemis, Lilith |
| Green Kurumi | Prometheus | 2.7% damage; Caesar +0.21 better (v16) | |
| Green Kurumi | Chiron | support swap only (Arachne for Chiron was worse) | |
| Otherworld (global) | Lupin | softest damage slot; Drake +0.86 vs +0.63 there (v7) | Venus (173M healing), Spimo, Urd, Asmodeus (136M healing) |
| Otherworld (global) | Salome | tank stand-in for Gaia | |
| Red | Galahad | 4% damage, Overdrive off was +0.12 (v5) | Aibell (47%), Hera, Poseidon, Morgana, Saad |
| Blue Tohka | Azure Dragon | 3% damage, below 2% in drills | Tohka, Artemis, Xuan Wu |
| Blue Tohka | Ophelia | priest swap | |

2. **Every candidate gets 2-4 role-matched slots in different hosts** (different wyrm factions), so one bad fit can't sink it.
3. **Controls** in some slots (Azure Dragon and Caesar in Dark, Arachne in Green, Ningrose in Otherworld, Caesar in Red, Drake in the TW hosts) show whether a slot is hard or the candidate is weak.
4. **Global units play the global field (`teams-global/`), TW-only units the TW field (`teams/`).** Units with a dtwiki global date (Yekaterina 2027-01-14, Siegrid 2027-02-11) play the global field.
5. Hosts are built at run time from the current team files (`make_hosts.mjs`), so the base stays identical to its field team and the mirror stays excluded even if the field changes before the run.

## The units

Server: dtwiki `characters.json` (fetched 2026-12-07). dtwiki's flag is known to be wrong for some units (Crassus; also Urd, Lupin, Hera, Galahad and Aibell are in the global field although dtwiki says not global), so treat "TW" as "dtwiki says not global". Full table with factions, own NP and planned slots: `units.json`.

### SSR (quality 5) - block C

Dropped (user, 2026-12-07: too weak to be worth considering), except Atanith and Chiron. Atanith was never tested: Dark (global) Venus slot and Green Kurumi Chiron slot. Chiron is already in Green Kurumi and gets a re-trial in block D.

Not tested: Lorilin, Van Helsing, Fenrir, Lancelot, Nemesis, Asteros, Beowulf, Guna, Cerberus, Melina, Nanalie, Telperion, Drasill, Goren, Gudong, Herman, Oberonnie, Caligula.

### Only in the v7 screen (31) - blocks A and B

| Unit | Class | Server | v7 mean Δ | v18 slots |
|---|---|---|---|---|
| Andvari, Arthur, Brynhild, Marylis, Siegfried, Tyrfing | warrior | global | -0.10 to -0.16 | Dark Crassus, Green Hitomi, Blue Azure Dragon |
| Ares, Thor | warrior (EX) | global | -0.08 / -0.14 | same |
| Hermes | assassin (EX) | global (2026-11-26) | -0.15 | same |
| Jormungandr, Mordred, Pan Junbao, Rin, White Tiger, Zagreus | assassin | global | -0.01 to -0.19 | same |
| Siegrid (sim: Sigurd) | assassin | TW, global 2027-02-11 | -0.02 | same |
| Himiko, Huginn & Muninn, Medusa, Orion | archer | global | -0.19 to -0.29 | Dark Crassus, Green Hitomi, Otherworld Lupin |
| Gullveig, Tamamo-no-Mae, Vermilion Bird | mage | global | -0.18 to -0.31 | same |
| Yekaterina (sim: Catherine) | mage | TW, global 2027-01-14 | -0.27 | same |
| Anubis, Dvalin | guardian | global | -0.37 / -0.42 | Dark Pompey, Green Prometheus, Otherworld Salome, Red Galahad |
| Titania | priest | global | -0.65 | Dark Venus, Green Chiron, Blue Ophelia |
| Hercules | warrior (EX) | TW | +0.06 | TW Dark Gaia Crassus, TW Blue Azure Dragon |
| Pinocchio | assassin | TW | -0.06 | same |
| Cleopatra | mage | TW | -0.24 | TW Dark Gaia Crassus, TW Otherworld Lupin |
| Erato | priest | TW | -0.33 | TW Blue Ophelia, TW Red Morgana (her faction's wyrm), TW Light Scheherazade |

### Re-trials (block D, lower priority)

Tested on purpose, but only before the howlkin fix or only in one slot: Drake and D'Artagnan (TW, in block B), Hades, Jing, Apollo, Talos, Loki, Faust, Mimir (Dark Crassus, Otherworld Lupin); the tanks the v7 screen only put in Gaia's / Galahad's slot or v16 only in Green (Caesar, Heidrun, Xuan Wu, Kotori, Athena without her NP, Salome, Pompey, Prometheus, Galahad) in Dark Pompey, Otherworld Salome, Red Galahad; the priests only ever measured against Hypnos / Morgana (Hel, Ophelia, Scheherazade, Vivienne, Morgana, Spimo, Chiron, Venus) in Dark Venus and Green Chiron.

### Left out

- Powercrept (user, 2026-12-06): Ifrit, Gabriele, Quetzal, Bice (sim: Biqisi), Helveil.
- SSR (quality 5) units other than Atanith and Chiron (user, 2026-12-07).
- DoA collab (user): Honoka, Kasumi, Marie Rose.
- Not in the simulator data: Asteros SSR+ (global since 2026-07-09; the sim only has the SSR version), Caligula SSR+ (TW). They need a newer data capture.
- SR / R / N units.

## Schedule

`overnight-plan.txt` lines (30M, 2 seeds = 12 battles per variant in the global field, 24 in the TW field, mirror excluded, no racing so every unit gets its full sample):

| Block | Hosts | Battles | Purpose |
|---|---|---|---|
| A | g-dark, g-green, g-ow, g-red, g-blue | 1,188 | global units from the v7 screen |
| B | t-dark, t-ow, t-blue, t-red, t-light | 456 | TW units (+ Drake, D'Artagnan) |
| C | g-dark-q5, g-green-q5 | 48 | Atanith, the only SSR kept |
| D | g-dark-re, g-ow-re, g-red-re, g-green-re | 648 | re-trials |

About 2,350 battles, roughly 5 CPU-hours. A and B first.

## After the run

- Read each host against its own base (`analysis/screen_report.py results/v18-<host>.jsonl`), never across hosts.
- A unit is a lead if it beats its host base by +0.15 or more in one slot, or is above base in two hosts. Confirm leads on fresh seeds 3-5 (`compare ... --seeds 5` resumes and adds them), then in a third host that matches the unit's faction.
- Before ranking a lead, check its Noble Phantasm is out on global (`sim/np-availability.json`; Athena's case in v16: her NP was the whole gain).
- Log hypothesis / result / lesson in `experiments/LOG.md`, numbers in `docs/findings.md`.
