# Round v19 drills: small-change tests on the global field (30M)

Specs: `specs/` (rebuild with `node experiments/v19-drills/make.mjs`). Results: `results/v19d-<spec>.jsonl` / `.txt`.
Team-level summary: `python3 -I analysis/drill_team.py results/v19d-<spec>.jsonl`.

| Suite | What changes | Kind | Judged by |
|---|---|---|---|
| loki-ow, loki-green | Loki for Lupin / Arachne / Chiron, without and with his TW-only NP | swap | both drills |
| subclass-<team> | every tier-3 subclass instead of the current one, one hero at a time (Artemis stays Ranger) | swap | both drills |
| lines-<team> | 6 lines of ATK / AS / Crit / Crit Damage / Haste on one damage dealer | choice | offense: that unit's own damage, lines against each other |
| spells-<team> | the faction's other UR roar, other UR ultimate, both | swap | both drills |

Rules (why each test is judged the way it is):
- **Pure additions** (an artifact into free space, a buff with no trade-off) are judged only in the mode their effect touches (`analysis/artifact_purpose.json` for artifacts). A shift in the other mode is RNG noise, unless the own-deaths column moves too (see below). Round v17's "Sealed Magic Bottle costs Green 19% damage" was this mistake.
- **Swaps** remove one effect and add another, so both modes count: a defensive subclass on a damage dealer really does cost damage.
- **Substat lines** compete for the same gear slots, so lines are ranked against each other, not against "no line".
- Offense drill: 30 s on the practice dummy, team damage. Until 2026-12-07 the dummy's Blazing Dragon let an effect scaled with the dummy's inflated HP through, which killed a unit every few seconds (Arachne, Pompey, Crassus, Galahad, Saad, Urd), so older offense drills undercount those teams and over-reward anything that kept them alive (Otherworld's "Anubis Scales -59%"). The dummy now uses Heavenglow Dragon and no unit of the five global teams falls. `analysis/drill_team.py` prints own deaths so this stays visible; a defensive effect may only move offense results through a change in own deaths (self-costs such as Kurumi's bullets still apply).
- Defense drill: 60 s, the team's own damage cancelled, attacked by two different teams (8 seeds each). Blind spots: lifesteal, reflect, "on kill" and damage-scaled healing do nothing there. Some damage still leaks (Otherworld kills about 1.5 Red units per 60 s), which inflates survival; the summary prints enemy deaths, and a variant that changes them isn't comparable on survival.
- Effects that are random, start-of-battle or interact with enemy Overdrives (Aladdin's Lamp, Hand of Midas, Solomon's Ring) need battles; the dummy casts no Overdrives.
