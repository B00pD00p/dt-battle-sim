# Round v21: teammates that line enemies up for Kurumi's piercing (planned 2026-12-07)

**Question (user).** Kurumi's Zayins pierce. Do teammates that pull or group enemies (Saad, Crassus, taunters, ...) raise her output, and does her own position matter?

**How piercing works (engine, checked 2026-12-07).** A Zayin (action `56113501`, projectile `56113306`, used by both her Zayin skill and Castle basic attacks) is a straight-line projectile: speed 20, lives 3 s, circle hitbox r 0.15, `logic_in` with no hit limit, so it damages every enemy it touches on the way. Every unit's hit radius is 0.4, so an enemy is hit when its centre is within 0.55 of the flight line. Formation slots are 1.45 apart front-to-back and 1.8 apart side-to-side, so at rest a Zayin only finds enemies in its target's row; anything that moves enemies onto one line (pulls, units converging on a taunter, pushes along the firing axis) adds hits.

**Baseline (probe, 8 battles):** 1.9 enemies per Zayin on average; 1.3-1.7 against Dark, Red and Blue, 2.7 against Otherworld (summons and a packed back line, up to 7 per Zayin). So there is room.

**Candidates** (dtwiki skill text + `analysis/clumpers.py` data scan):

| Effect | Units (slot in Green) |
|---|---|
| Area pull | Saad (Strangling Vortex pulls for 6 hits, then knocks back), Vermilion Bird (tornado pulls with talent L5) - Arachne's slot |
| Area taunt (enemies converge) | Athena (8 s, large circle; NP off on global) - Caesar's slot; Rin (summon taunts a large circle 3 s) - Arachne's |
| Single taunt | Pan Junbao (start of battle + skill), Tamamo (data: taunt on her orb), Salome (data) - Arachne / Caesar |
| Single pull | Hel (drags the farthest enemy to her), Pompey (pulls one enemy into line), Thor (hammer drags the first enemy), Galahad (drags along her path) |
| Pushes along a line | Poseidon (21 knockbacks), Crassus (enhanced meteor), Azure Dragon (target knocked to a point), Ares |
| Knock-up control | Xuan Wu |
| Taunt in data, healer | Venus (Chiron's slot; v19 +0.33 there) |

Plus combinations (Athena + Saad, Athena + Vermilion Bird, Venus + Saad) and Kurumi's own position (back middle, back bottom, middle middle instead of back top).

Not tested: Marie Rose (DoA collab, user), Yekaterina (her vortex damages, doesn't pull), Hermes / Andvari (knockbacks, weak in v18).

**Measure.** `sim/pierce_probe.mjs`: each variant against the global field like `league.mjs compare` (both sides, mirror out), 4 seeds = 32 battles per variant, 768 in all. Per battle: own margin, Kurumi's damage, Zayins fired and the hits per Zayin. A clumper only matters if it raises hits per Zayin and the margin; hits per Zayin up with the margin flat means the unit costs elsewhere what the lining-up gains.

Three-team note: Saad, Poseidon, Galahad (Red), Crassus, Pompey (Dark), Salome, Venus (Otherworld) and Azure Dragon, Xuan Wu (Blue) are on other global teams; this round asks whether the effect exists first.
