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

## Tohka wyrmspell and gear combinations (model r12)

Corrected setup: the Arcane 2 pc goes in the weapon/accessory slots (replaces Last Whisper + Eagle Warrior Portrait, losing +20% ATK, 12% defense ignore, +12 Haste and +20 Overdrive Damage Boost). Wyrmspells need their faction's wyrm (dtwiki `exclusive_faction`), so Efficiency Mastery / Aether Roar / Blessed Roar run on the blue wyrm, which gives no Dragonmight Fervor but cuts ally Overdrive cooldowns. The r11 table (Arcane set as armor) was wrong and is removed.

Tohka (Arcane Duelist) as % of Kurumi (Sharpshooter), maxed accounts, fights 15-30 / 31-60 / 61-90 s:

| Wyrm + wyrmspells | Weapon + accessory | Armor | % of Kurumi |
|---|---|---|---|
| Gold: Radiant Smite + Rallying Roar | Last Whisper + Eagle | 4 Haste | 79 / 164 / 271 |
| Gold: Radiant Smite + Rallying Roar | Last Whisper + Eagle | 2 Haste + 2 Crit Damage | 81 / 152 / 278 |
| Blue: Efficiency Mastery + Aether Roar | Last Whisper + Eagle | 4 Haste | 47 / 97 / 245 |
| Blue: Efficiency Mastery + Aether Roar | Arcane 2 pc | 4 Haste | 82 / 130 / 233 |
| Blue: Efficiency Mastery + Blessed Roar | Last Whisper + Eagle | 4 Haste | 47 / 108 / 249 |
| (if allowed) Gold + Efficiency + Aether | Arcane 2 pc | 4 Haste | 93 / 165 / 306 |

- The gold-wyrm Radiant build is best or tied in every band once the blue wyrm's missing Fervor is counted. The Arcane set helps the Efficiency build early (Efficiency/Aether on from the first Overdrive) but loses to Last Whisper + Eagle late, because talent L4 layers switch Efficiency on anyway after about 40 s.
- One enemy cost-up layer per Overdrive (buff 121): the Arcane-set Efficiency build drops to 31 / 64 / 176 (the +1 cancels the set's -1, so early Overdrives lose Efficiency and Aether). The Radiant build is unaffected unless the enemy also runs Costly Bane (then 40 / 103 / 230).
- Team energy is not modeled: cost changes here only switch effects on and off; they don't delay Overdrives.
- Arcane Legacy only boosts Tohka's Twin Slash hit: worst Dragon's Call for her (r10).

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
