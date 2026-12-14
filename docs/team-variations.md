# Team variations: what each option gains and costs

Each team is an archetype: a core plus slots with options. Players pick the options they own, so each option lists its measured effect, the matchups it moves and how rare the unit is. Numbers are own HP margin against the field at 30M (real engine); "Δ" is the change from the team's base on the same seeds. About ±0.10-0.15 per variant is noise; "lead" = one sample, not yet confirmed. Sources in `docs/findings.md` (round named in brackets).

Ownership (user, 2026-12-07): Artemis, Gaia and Hypnos are owned by nearly everyone at 30M; Venus by about a tenth (premium); Prometheus is rarer than Caesar and weaker. DoA units (Honoka, Kasumi, Marie Rose) are TW-only and likely never coming to global. Galahad is TW-only. A three-team set can't share units, so options that belong to another team are marked "(conflict: team)".

## Global

### Green Kurumi (base +0.31: Caesar, Lilith, Arachne, Kurumi, Artemis Ranger, Chiron; jade wyrm)

| Slot | Option | Effect | Notes |
|---|---|---|---|
| Healer (Chiron) | **Chiron** (base) | | accessible |
| | Venus | Δ +0.28 over 96 battles, better vs every opponent; vs Otherworld -0.23 -> +0.57 [v19, v21] | premium (~10% own); conflict: Otherworld |
| | Spimo | Δ +0.15-0.20 [v19] | conflict: Otherworld |
| | Ophelia / Atanith / Hel | about 0 / -0.03 / -0.09 [v19] | accessible alternatives, no gain |
| Tank (Caesar) | **Caesar** (base) | +0.21 over Prometheus [v16] | NP on global |
| | Athena | +0.38 with her NP, -0.13 without [v16] | her NP isn't on global |
| | Salome / Heidrun | +0.11 / +0.07 vs Prometheus [v16] | Salome conflict: Otherworld, Red |
| | Prometheus | the old pick; worse than Caesar | rarer (user) |
| Flex (Arachne) | **Arachne** (base) | | |
| | Ares | Δ +0.15 [v21] | lead |
| | Azure Dragon | Δ +0.27 [v21] | lead; conflict: Blue |
| | Catherine (Yekaterina, global 2027-01-14) | Δ +0.05 on fresh seeds [v19] | slows enemy healers; small |
| | Vermilion Bird / Tyrfing / Thor | +0.08 / +0.05 / -0.03 [v19, v21] | |
| Kurumi's position | back-top (base) | | |
| | back-middle | Δ +0.19, hits per Zayin 1.88 -> 2.09 [v21] | lead; the only change that lined enemies up |
| | back-bottom | Δ +0.25, hits per Zayin -0.07 [v21] | lead |
| Lining-up teammates | Saad, Vermilion Bird, Athena, Rin, Pan Junbao, Tamamo, Poseidon, Crassus, Thor, Hel, Pompey ... | none raised hits per Zayin; most lowered it [v21] | Crassus in a back corner with Kurumi back-middle: round v22 |

Matchups (base): beats Dark, Red and Blue; Otherworld is its swing matchup (the Venus version wins it).

### Otherworld (base +0.50: Salome, Asmodeus, Urd, Spimo, Venus, Lupin; nethercrypt wyrm)

| Slot | Option | Effect | Notes |
|---|---|---|---|
| Healer (Venus) | **Venus** (base) | holds the Green matchup about half the time (54%) | premium |
| | Hel | +0.25 overall: same as Venus vs Blue / Dark / Red, loses to Green (~0%) [v20] | accessible version |
| | Scheherazade / Faust / Atanith / Vivian | +0.20 / +0.14 / +0.10 / +0.09 [v20] | |
| Back damage (Lupin) | **Lupin** (base; global 2026-12-31) | | |
| | Loki (no NP on global) | +0.60 vs +0.50: much better vs Red, worse vs Green [v19] | |
| | Loki + Hel for Venus | +0.34; vs Blue / Dark / Red +0.69 [v20] | best accessible version |
| Tank (Salome) | **Salome** (base) | Anubis, Kotori, Prometheus about +0.03 [v18] | conflict: Red (now Salome too) |

Matchups: beats Blue and Dark almost always; Red about even; Green is a knife edge: the base wins 54%, every variant tried loses it [v20]. Any weakening tips it.

### Red (base: Saad, Salome, Poseidon, Aibell, Hera, Morgana; blazing wyrm)

Salome replaced Galahad on 2026-12-07 (Galahad is TW-only). Aibell deals about 47% of the damage [v18]; Hera, Morgana and Aibell are load-bearing (every swap loses 0.36-0.55 [v20]). Leads: Venus for Morgana (+0.31 in the TW field [v17]). First full build screen in round v22: Elemental Echo priests and damage dealers (they keep Hera's faction-wide immunity to Overdrive-cost-up layers), the other UR roar and special, Drain Aura, Aibell's Overdrive first.

### Blue Tohka (base -0.11: Tohka, Xuan Wu, Azure Dragon, Artemis Ranger, Scheherazade, Ophelia; nymph wyrm)

Artemis is load-bearing (-0.49 to -0.68 without her [v19]). Hypnos (TW-only so far) for a priest, in the user's Blue (slot-4 Tohka): for Scheherazade +8 / +20 pts (global / TW), for Ophelia +0 / +27 [cloud check 2026-12-14]. Loses every fight to Otherworld. Azure Dragon's slot isn't soft (all 17 swaps worse [v18]). No global option has lifted it: light dragon, priest, tank and Catherine swaps all equal or worse [v20]. Galahad for Xuan Wu (+0.18) is TW-only. Against Green Kurumi only [v27]: a healer for Ophelia turns the matchup (Venus +0.84, Hel +0.77, Erato +0.46; Hel for Scheherazade +0.61; user: Hel and Venus aren't realistic for most global players, and the Venus runs were set up wrong for global), and Golden Fleece, Solomon's Ring or Dreamcatcher in the artifacts help (about +0.25 each; all three plus Anka Rune for Damocles, Codex and Flame of Olympus +0.67 ±0.12, 73% wins; also ahead at 55M +0.30 and 80M +0.35); not yet checked against the rest of the field. Xuan Wu's survival is the bottleneck (Tohka's survival tracks his). **Formation [v29 follow-up]: Tohka in slot 4 (middle middle) with Azure Dragon in slot 0 (front top) +1.11 vs Green (98% wins; Kurumi 79M instead of 189M) and +0.19 vs the field, no new units or items.** Artifact loadout + Shield Resistance inlay: +0.61 vs Green, +0.21 vs the field; nothing more vs Green on top of the formation. **Xuan Wu's relic [v37]**: the Dwarven Warhammer she already runs (user's build, Block +400) is the tankiest of the 12 generic relics (-11% damage taken per second, +7.5 s alive against Otherworld, compared with the site's Dwarven Codex), Elven Greatshield nearly as good; no relic changes the team's margin (±0.04).

### Dark (global, base -0.73: Pompey, Crassus, Arachne, Artemis, Ningrose, Venus)

A floor team without Gaia and Hypnos: it loses almost every fight, so swaps only change how badly. Ares or Catherine for Crassus help (+0.24 / +0.35) but leave it negative. In a three-team set it is the team that should give up Artemis first (Dark loses only 0.02-0.09 without her [v19]).

## TW

The live TW compositions (user, 2026-12-08, posted before the DoA collab) are in `experiments/v22/tw-meta.json` and `teams-tw-meta/`. Round v22's pool league plays them against each other and against this project's TW teams, then writes `results/v22-tw-variations.md`: every TW team as a variation of its archetype (Dark, Light, Otherworld, Gaia-Hypnos, Red, Blue, Green), archetype-weighted margin, and the archetypes it does best and worst against. That table replaces this section once it has run.
