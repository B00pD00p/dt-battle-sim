# Round v29: Xuan Wu's survival in global Blue Tohka (30M, vs global Green only)

Question (user, 2026-12-10): Xuan Wu falls early in Blue vs Green. In round v27's base she is on the field until
23.1 s on average and alive at the end in 19% of battles (fights 35 s). Green's Caesar lasts until 25.3 s (alive 42%)
although he takes more damage (52M vs 37M). Which parts of *her own* build keep her up longer, and how much does that
help Blue? Only Xuan Wu changes. The exception is the defense-aura inlays, which are team-wide by nature and were asked
for explicitly.

She stays on **Guardian** (the site default she already runs; user: "it suits her very well"). The other subclasses
are run only to see what it costs or gains. Guardian's effect spends 20% of her *current* HP to shield an ally who
drops below 20% (up to 3 times), so part of her early fall may be self-inflicted. The subclass block measures how much.

Base build (`teams-global/blue-tohka.json`): HP armor (4 x +10% HP), Flamelord's Sword (+10% HP), Spirit Turtle Talisman
(+40% HP, -16% ATK), Dwarven Warhammer (+400 Block), Guardian, no substat lines (like every unit in every test). Defense
aura: Reflect Aura with Master Damage Reduction + Drain Aura in its two 30M sub-slots. 11.66M HP at 30M.

Each variant changes one thing and plays Green on both sides over 24 seeds, so 48 battles each. A difference vs the
base on the same seeds is good to about ±0.07 margin. Fall times are much less noisy than the margin.

| Block | Folder | Variants | What changes |
|---|---|---|---|
| A | `sub/` x29s-- | 10 | Shield Guard, Royal Guard, Standard Bearer, Centurion, Veteran, Martyr, Vanguard Warrior, Templar, Lionheart Knight, Avenger |
| B | `gear/` x29g-- | 36 | Armor: PDef, MDef, Crit Resist or Block (4 pieces, or 2 HP + 2 of them). Weapon: Quenched Warblade, Sage's Staff, Curseblade, Meow-Meow Fist, Bloodseeker. Accessory: Flamelord's Proof, Thorns, Sacred Tree, Ancient Dragon Scale, Moonlight Flask, Brave's Medal, Box of Pain, Magic Mirror. Weapon + accessory 2-piece sets: Energy, Arcane, Wild, Order. The 11 other generic relics |
| C | `lines/` x29l-- | 12 | Substat lines on her: 6 and 12 lines of HP, PDef, MDef, Crit Resist or Block; 6 HP + 6 PDef; 6 HP + 6 MDef |
| D | `inlay/` x29i-- | 22 | Second defense-aura sub-slot: each of the 21 other defense auras instead of Drain, or left empty. Master Damage Reduction stays in the first (standing assumption) |

80 variants, 3,840 battles; about 30 minutes at round v27's speed.

Start-of-battle stats per variant (cloud run, 2026-12-10; `node experiments/v29/xw_stats.mjs`, read at 160 ms, once the
auras have landed). Every variant changes what it should; none is inert. Highlights:
- Subclasses: Guardian is the only one with +12.5 Damage Reduction (her 79.3 at 160 ms). The others swap that for dual
  defenses: Vanguard Warrior +24% Armor / +37% MRes, Centurion +12% / +25%, Templar +14% / +14% and -6.6% HP.
- Gear: every swap away from HP pieces costs HP (-3% per weapon, -6% per 2 armor pieces, -9 to -12% for the
  accessory). Full PDef or MDef armor gives +31% Armor or MRes for -12% HP.
- Substat lines: one HP line = +1.8% HP; one PDef or MDef line = +4.7% Armor or MRes; Crit Resist and Block +60 each.
  Her Block is already 1,203, 400 of it from the Dwarven Warhammer.
- Inlays: in a sub-slot an aura works at x0.3. Drain gives +6.6% Leech and +102 Dodge; the PDef / MDef auras about
  +8% / +7% Armor / MRes for everyone; Shield Aura +13 Shield Efficiency; Shield Heal +9.9 Shield Efficiency and
  +9.9 Healing Received.

Report (Xuan Wu's time on the field and survival next to the margin, paired against the base on the same seeds):
`python3 -I experiments/v29/xw_report.py results/v29-sub.jsonl results/v29-gear.jsonl results/v29-lines.jsonl results/v29-inlay.jsonl`
(`--hero ID` for another unit, e.g. 4614 for Tohka). Related, from round v27's wyrmspell block: Shield Heal Aura in
place of Drain was -0.08 vs the base's -0.26 (48 battles). Block D repeats it next to every other inlay.

Rebuild: `python3 -I experiments/v29/make.py`.

Correction (2026-12-10): Vitality Aura and Evasive Shield Aura aren't in the live game (not on dtwiki), and Shield Drain
(dtwiki's Shield Absorb) is TW-only, so those three inlay results don't apply to global Blue.
