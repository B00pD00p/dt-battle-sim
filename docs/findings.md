# Findings so far

Results from `model/damage_model.py`, a hand-built expected-value model (not the real engine). Ratios use live dtwiki values; timings and formulas come from the simulator data. Treat numbers as comparisons between setups, not real damage.

## Setup used

- Both units: Last Whisper, Eagle Warrior Portrait, 4 Haste armor pieces, UR Agility Aura, max skills, talent 7, D6, level 1000, star 19.
- Kurumi: Wild Advance (UR), Sharpshooter or Scout. Tohka: Radiant Smite (UR), Rallying Roar (UR), Arcane Duelist unless noted.
- Howlkins and artifacts either "maxed" (flat ATK, ATK%, Crit, PvP Physical Damage, Penetration from maxed howlkins plus artifact class treasures) or "minimized" (none; PvP Justice penalty 0.87).
- Enemy: estimated near-max unit. Physical Defense 140k, 55 damage-reduction points (20 DR + 35 PvP Physical Damage Immunity), Crit Resist 200, Dodge 300, Block 200, Max HP 1.5M, Holy Res 0.
- 6v6: Zayin pierces 2 targets, Halvanhelev hits 4, Twin Slash and Enhanced Basic Attacks hit 2. Overdrives fire whenever off cooldown (team energy not modeled).

## Kurumi vs Tohka

- Kurumi reaches full output about 4 s in (Wild); Tohka ramps with Spiritual Power (about 300 at 15 s, 620 at 30 s, cap 1,000 at about 50 s).
- Tohka's total damage overtakes Kurumi's at roughly 18-30 s in 6v6 and 30-50 s single target, then ends up about 2.4-3x ahead past 60 s.
- Damage sources: Kurumi about 90% Castle Zayins, 4% Zayin bullets, 3-10% clones; Tohka 67-90% Halvanhelev, rest Enhanced Basic Attacks. Normal basic attacks are about 0% for both with 66 Haste.
- Enemy damage reduction hurts Tohka far more (her bonus factor is about 0.65-0.84 vs Kurumi's about 2.3).

## Subclasses

- Kurumi: Sharpshooter beats Scout by about 15-25% at normal crit chance (about 17%). At about 100% crit Scout is equal or slightly ahead; below the AS cap with high crit, Scout is about 8-11% ahead. Others (Hunter, Sniper, Light Ranger, Guerrilla, Bloodhunter, Tracker, Ranger, Arrowslinger) are 7-30% behind Scout.
- Tohka: Arcane Duelist best (about +10-16% over Sword Master solo, +24-28% with Xuan Wu and Ophelia buffs). Lord is effectively +8% ATK only because of the data bug. Swordsman and Champion about +9%, Vanguard nothing.

## Tohka wyrmspell and gear combinations (model r10/r11)

Tohka (Arcane Duelist) damage as % of Kurumi (Sharpshooter), maxed accounts, fights 15-30 / 31-60 / 61-90 s:

| Dragon's Call + Wildcry | Gear (4 armor pieces) | % of Kurumi |
|---|---|---|
| Radiant Smite + Rallying Roar | 4 Haste | 79 / 164 / 271 |
| Efficiency Mastery + Aether Roar | 4 Haste | 57 / 126 / 335 |
| Efficiency Mastery + Aether Roar | 2 Haste + 2 Crit Damage | 50 / 116 / 343 |
| Arcane Legacy + Rallying Roar | 4 Haste | 60 / 112 / 194 |
| **Efficiency Mastery + Aether Roar** | **2 Arcane + 2 Haste** | **120 / 214 / 399** |
| Efficiency Mastery + Aether Roar | 2 Arcane + 2 Crit Damage | 102 / 164 / 351 |

- Without the Arcane set, Efficiency Mastery and Aether Roar only switch on after about 40 s (Tohka's talent L4 needs 800 Spiritual Power). The Arcane set makes every Overdrive count as cheaper from the start.
- Arcane Legacy only boosts Tohka's Twin Slash hit: worst Dragon's Call for her.
- Blessed Roar's extra Overdrives break Grace / Radiant Smite timing in the model: about neutral to negative.
- Full Crit Damage gear is never the best option; full Haste wins up to about 60 s, 2+2 splits win in longer fights.

## Stat priorities (per gear substat line)

- Kurumi (Sharpshooter): Bonus/Physical Damage > Crit > Attack Speed ~ ATK > Break > Haste > Crit Damage. Overdrive Damage, Defense Ignore (she's at the 40% cap) and Accuracy are near worthless.
- Kurumi (Scout): Crit first, then Bonus Damage, Haste ~ ATK, Break.
- Tohka: Bonus/Physical Damage > Defense Ignore > Overdrive Damage > ATK; Crit and Accuracy early, Haste and Crit Damage late. Attack Speed and Break do nothing.
- Crit Damage gear for Tohka only pays off past about 50 s, and only as a 2 Haste + 2 Crit Damage split.

## Open questions to test in game

- Does Kurumi's D6 bonus last past 4 s?
- Does Lord give its described Overdrive bonus?
- Do all of Tohka's Enhanced Basic Attacks deal damage?
- Real Overdrive frequency under team energy.
