# Round v55 (planned 2026-12-18): slot 2 for keeping the wyrm alive, even and against stronger enemies

User (2026-12-18): "the greatest difficulty in fighting higher power enemies is how aggressively they kill your
dragon/wyrm ... I wonder if a physical resist/anticrit aura could be worth it over reflect aura (doubtful as reflect aura
is very good, and we'll have to compare with equal inlays for the sake of a balanced comparison). Anything that protects
dragon reliably is now of interest to me."

What the defense auras give at UR (Lv 5, every ally and the wyrm; checked in data `BuffHalo` 8021x6401 and on the wyrm
in battle): Reflect 22% Reflect + 34% healing received; **Physical Resistance Crit Resist B +340 and PDef +34%** (the
anti-crit aura); Magic Block Block B +340 and MDef +34%; Drain 22% leech + 340 Dodge. A 30M sub-slot gives x0.3 of the
aura. SSR Crit Resist Aura (+440 Crit Resist at Lv 5) can't host inlays, so it only appears as an inlay.

| Variant | Defense host | Inlays |
|---|---|---|
| base | Reflect | Master Reduction + the team's second inlay (Green: Drain; Blue: Shield Resistance) |
| physres-refl | Physical Resistance | Master Reduction + Reflect (Reflect kept as an inlay, as in round v47) |
| physres-same | Physical Resistance | Master Reduction + the base's second inlay (same inlays as base) |
| magic-refl | Magic Block | Master Reduction + Reflect |
| magic-same | Magic Block | Master Reduction + the base's second inlay |
| drain-refl | Drain | Master Reduction + Reflect (round v47's swap) |
| critres-inlay | Reflect | Master Reduction + Crit Resist Aura |

Each at equal power (`even`, both sides 10M) and with the enemy 1.3x stronger (`gap`, the user's side `power` 7.7M; arena
CP formula 901: about -25% damage dealt, +32% taken).

Teams: the user's Green (`experiments/v50/base/green-d50.json`: Pompey 1, Lilith 3, Arachne 4, Poseidon 6 Overdrive off,
Kurumi 7 Diamond 1, Atanith 8; jade) and the user's Blue Tohka default (`experiments/v49/blue/b49--aether+frenzy.json`).
28 files, seeds 0-5 both sides: global 2,016 battles, TW 2,352.

Already known (round v47, equal power, Green with Kurumi Red 1; re-read for wyrm survival with `wyrm_stats.py`):
Physical Resistance halved the wyrm's deaths by 15 s (global 18.8% -> 9.9%, TW 35.7% -> 22.6%) but won less (global
29% -> 22%); Magic Block and Drain didn't move early deaths.

Read-out: wins `python3 -I analysis/paired.py results/v55-green-global.jsonl --units` (each variant vs its own base at
the same power); wyrm survival `python3 -I experiments/v55/wyrm_stats.py results/v55-*.jsonl.gz`.

Not tested: other teams (Dark, Otherworld), other gaps, slot 1 (Agility Aura) inlays, the SSR defense auras as hosts.

    python3 -I experiments/v55/make.py
