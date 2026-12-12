# Round v37 (cloud check): which relic makes Xuan Wu tankiest?

2026-12-12. User: "a small check on Xuan Wu to see which relic makes her tankiest." Xuan Wu has no Noble Phantasm, so
the candidates are the 12 generic SSR relics at the 30M tier's rank 1 / 4 stars; her site default is the Dwarven Codex
(+28 Bonus Damage on her area hits). Team: the user's Blue Tohka (Tohka slot 4, Azure Dragon slot 0, Xuan Wu slot 1,
round v30 loadout). Correction (2026-12-12): the user's team already runs Xuan Wu on the **Dwarven Warhammer** (user, 2026-12-07; in every Blue file since, set under `np`); the Codex row below is a variant with the site default put in for comparison, not the user's build. Field: `teams-global`, 30M, 2026-12-11 data. 6 seeds for all 12 (720 battles), then 18 seeds for
the base and the four best (1,320 battles in all). Files: `results/v37-xw-relics.*`, `results/v37-xw-stats.txt`.

**Start-of-battle stats** (`xw_stats.mjs`, vs the Codex): Warhammer +400 Block (prop 70: 803 -> 1,203), Axe +400 Crit
Resist, Elven Quiver +400 Dodge, Elven Greatshield +40 Damage Reduction (901: 79 -> 119; dtwiki: it drops by 2 per
active-skill hit taken, to 8) and +2.3% Max HP, Star Crystal Greatsword +7.4% armor / +6.9% magic resist (+4.4% more per
10 s survived, to +26.4%), Greathammer and Spear +2.3% Max HP. The relics' own base stats move Max HP by -0.8% to
+2.3% and ATK by up to -10%.

**Battles (18 seeds, 180 per relic, paired with the Codex on the same battles):**

| Relic | Xuan Wu alive | Damage she takes per second alive | Alive vs Otherworld | Team margin |
|---|---|---|---|---|
| Dwarven Warhammer (Block +400) | +1.9 s ±1.0 | **-10.9%** | +7.5 s ±3.8 | +0.524 (+0.01 ±0.02) |
| Elven Greatshield (Damage Reduction +40, decaying) | +1.4 s ±0.9 | -10.7% | +5.6 s ±3.2 | +0.519 (+0.00 ±0.02) |
| Star Crystal Greatsword (armor / MR +7%, growing) | +1.4 s ±0.8 | -6.8% | +4.1 s ±2.8 | +0.513 (-0.00 ±0.03) |
| Dwarven Axe (Crit Resist +400) | +0.8 s ±1.1 | -6.2% | -0.6 s ±3.5 | +0.474 (-0.04 ±0.03) |
| Dwarven Codex (site default) | 27.7 s | 1.03M/s | 34.3 s | +0.515 |

At 6 seeds the rest ranked lower on the damage rate (Musket -10.5%, Quiver -9.8%, Shortsword -8.6%, Bow -6.5%, Spear
-6.0%, Elf King -1.7%, Greathammer +1.6%); the -6% to -9% of relics with no defensive stat (Bow, Shortsword) is about
the noise floor of that measure.

**Answer: Dwarven Warhammer, the relic the user's team already has**, with the Elven Greatshield close behind and the Greatsword third. She dies almost only
against Otherworld (33-35 of 36 fights; 2-7 of 36 against each other team), and that's where the Warhammer gains most
(+7.5 s). None of them changes the team's result (all within ±0.04 of the Codex): Blue's wins and losses don't hinge on
Xuan Wu's relic. Why the Warhammer: her Block is already 803, and the +400 lands in uncapped pool B, so against
attackers with 30-410 Break her block chance rises by about 27 points; a blocked hit deals x0.7, a blocked crit
keeps only part of its bonus (mechanics-notes, "Crit, dodge, block").
