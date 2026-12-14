# Round v42: fresh seeds for round v41's leads, where Gaia should go, gear on the Gaia + Hypnos Dark (30M)

User (2026-12-13): queue new seeds for the Otherworld leads (Gaia, Urd, Catherine) and the substat leads (Spimo,
Loki, Crassus's subclass), the Gaia-in-Dark vs Gaia-in-Otherworld account plans, and a gear screen on the Gaia +
Hypnos Dark. Win rate is blunt for gear (user), so the gear leads also get drills. Generator: `make.py` (choices in
its docstring). Report format: docs/reporting.md.

| Block | Teams | Field | Seeds | Battles |
|---|---|---|---|---|
| A. Otherworld swap leads (`ow-swaps/`, round v41's files and ids) | 13 | global + TW | 2-7 (`--first-seed 2`: all new) | ~2,030 |
| B. Gaia account plans (`plans/`): Dark Gaia + Hypnos vs Hypnos only; Lupin OW vs Gaia for Kotori | 4 | global + TW | 8 | ~830 |
| C. Otherworld gear leads (`confirm-ow-gear/`, screen_confirm): Spimo Attack Speed substats, Loki ATK / Attack Speed / Haste substats, together | 6 | global | 8 | ~580 |
| D. Drills (`drills/`): 30 s against the practice dummy, each lead's effect on the units' own damage / healing | 33 variants | dummy | 60 | ~1,980 drills |
| F. Kotori's subclass (`kotori/`): Lionheart Knight and Guardian vs her real build (Martyr), Lupin OW; defense drills vs global Green / Otherworld (user, 2026-12-13) | 3 | global + TW; drills | 8; drills 40 | ~620 + 240 drills |
| G. Every Dark-only roar (Punishing, Dominating, Temporal, Purging) x special (Ultimate Punishment, Costly Bane, Prey on the Weak, Disruptive Exhaustion, Punishing Frenzy), both Dark versions (`wyrmspells/`) | 40 | global | 6 | ~2,880 |
| H. Crassus's position (`drills/crassus-position.json`): slot 3 vs back row, with / without Eye of Horus and Holy Grail; drills (user, 2026-12-13) | 7 variants | dummy | 60 | 420 drills |
| E. Gear screen of the Gaia + Hypnos Dark (`screen-dark-future/`): per unit armor, weapon + accessory, relic (Gaia, Hypnos, Arachne, Poseidon), subclass, substats | 241 | global | 2 | ~5,780 |

About 11,200 battles and 2,640 drills: about 2 hours at rounds v40-v41's measured paces.

## Reading the results

    python3 -I analysis/paired.py global=results/v42-ow-swaps-global.jsonl tw=results/v42-ow-swaps-tw.jsonl --fresh --units --md
    python3 -I analysis/paired.py global=results/v42-plans-global.jsonl tw=results/v42-plans-tw.jsonl --fresh --units --md
    python3 -I analysis/paired.py results/v42-confirm-ow-gear.jsonl --fresh --units --md
    node sim/drill.mjs experiments/v42/drills/ow-offense.json --report --out results/v42-drill-ow.jsonl
    python3 -I analysis/screen_fit.py results/v42-screen-dark-future.jsonl experiments/v42/screen-dark-future --md

Account plans: Plan B minus Plan A = (p42d pompey-for-gaia vs base) + (p42o gaia-for-kotori vs base), per field.
