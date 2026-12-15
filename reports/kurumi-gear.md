# Cloud check: Kurumi's gear (2026-12-15)

The user's Green: Pompey 1, Lilith 3, Arachne 4, Poseidon 6, Kurumi 7 (Red 1), Atanith 8; jade, Invigorating Roar + Wild Advance. Overdrive order: Kurumi, Lilith, Atanith, Pompey, Arachne, with Poseidon's off. 30M, 2026-12-11 data.

Kurumi's base build is the site's: Sharpshooter, Crit armor, Last Whisper + Eagle Warrior Portrait, Star Crystal Bow (the round v16 pick). Each variant makes one change. Labels and ranges follow `docs/reporting.md`.

## Asked

Which gear gives Kurumi the best results, both in small tests and in fights? Asked for the cloud, as long as it takes under an hour; it took 33 minutes.

## Verdicts

Win rate is blunt for gear, so the drills (her own damage against the practice dummy) carry most of the weight here. A change is worth making when the drill shows a gain and the battles show no loss.

- **Armor: Attack, not Crit (worth doing).** Her Crit sits at the cap (1,492 of 1,500 at Red 1 too), so Crit armor's crit is mostly wasted.
  - Attack armor: her damage +10% (±5); battles +4 pts (±6).
  - Attack Speed armor: +7% damage; battles +8 pts (±12). Close second.
  - Crit Damage armor: +3%, unclear. HP: −3%.
  - Haste armor: −6%.
- **Weapon and accessory: keep Last Whisper + Eagle Warrior Portrait.** Every alternative costs damage:
  - Touch of the Undying Flame + Eagle: −11% (±4).
  - Infinite Holy Sword + Eagle: −6%.
  - Last Whisper + Dragonblood Seal: −2%.
- **Substats: ATK first (lead).**
  - ATK lines: her damage +12% (±5) and +12 pts in battles (±10). Kurumi alive at the end 35% of fights instead of 25%.
  - Then Crit Damage +8%, Haste +7%, Attack Speed +6%. Each is about one SE.
  - Crit lines: +2%, near nothing, because of the cap.
  - HP lines: no damage gain.
- **Relic: Bow and Greatsword are equal (+2% for the Greatsword, noise).** Greathammer −7%. Keep the Bow, or use the Greatsword if that's what you have.
- **Subclass: Scout = Sharpshooter** (+1% damage, +2 pts in battles). Either works.
- **The battles (4 seeds, 17 variants) move by −6 to +12 pts, all within noise** except ATK lines. Read them as "no loss", not as a ranking.

Suggested build: Sharpshooter (or Scout), Attack armor, Last Whisper + Eagle Warrior Portrait, Star Crystal Bow, ATK substats, then Crit Damage. The combination wasn't run as one build: a lead to confirm.

## What was tested

| Block | Variants | Where | Seeds | Count |
|---|---|---|---|---|
| Battles | 17 one-change variants of Kurumi's build (table below) + base | global field (`experiments/v31/field`) | 4 | 864 battles |
| Drills | the same 17 + base; offense, 30 s against the practice dummy | dummy | 16 | 288 drills |

The variants:
- Armor sets: Haste, Attack, Attack Speed, Crit Damage, HP (base: Crit).
- Weapon + accessory: Infinite Holy Sword + Eagle, Touch of the Undying Flame + Eagle, Last Whisper + Dragonblood Seal.
- Subclass: Scout.
- Relic: Star Crystal Greathammer, Star Crystal Greatsword.
- 6 substat lines of one kind: ATK, Attack Speed, Haste, Crit Damage, Crit, HP.

## What was not tested

- Combinations, such as Attack armor + ATK lines together.
- Mixed substat lines.
- Other subclasses (round v19: Bounty Hunter lost in battles). Other generic relics (round v16: within noise).
- The TW field: this Green wins 0% there.
- Defense drills, i.e. Kurumi's survival: HP armor / lines didn't change her survival in battles either.

## Results

### Drills: Kurumi's damage (16 seeds; ± one SE)

| Kurumi change | Her damage, 30 s vs dummy (base 174M) | Team damage |
|---|---|---|
| armor-haste | -10.1M (-6% ±5) | -8.9% (±7.7) |
| armor-attack | +18.2M (+10% ±5) | +5.0% (±8.0) |
| armor-attack-speed | +12.5M (+7% ±5) | +5.1% (±6.7) |
| armor-crit-damage | +6.0M (+3% ±6) | -1.7% (±8.0) |
| armor-hp | -4.9M (-3% ±5) | -1.3% (±7.8) |
| wa-holy+eagle | -11.0M (-6% ±6) | -6.5% (±7.8) |
| wa-touch+eagle | -19.1M (-11% ±4) | -5.6% (±7.6) |
| wa-whisper+seal | -4.1M (-2% ±4) | -4.5% (±7.7) |
| scout | +2.3M (+1% ±5) | +1.0% (±7.8) |
| relic-greathammer | -11.7M (-7% ±5) | -3.3% (±7.7) |
| relic-greatsword | +3.4M (+2% ±5) | +1.1% (±7.9) |
| lines-atk | +21.3M (+12% ±5) | +6.0% (±8.0) |
| lines-as | +10.5M (+6% ±5) | +0.0% (±7.2) |
| lines-haste | +11.6M (+7% ±7) | -1.0% (±9.3) |
| lines-critdmg | +14.5M (+8% ±6) | +0.5% (±8.0) |
| lines-crit | +3.0M (+2% ±5) | +0.8% (±7.8) |
| lines-hp | -0.2M (-0% ±5) | +0.0% (±7.8) |

### Battles (4 seeds, global; leads)


| vs base (Sharpshooter, Crit armor, Last Whisper + Eagle, Bow) | global: win-rate change, label [margin] | who lives / dies |
|---|---|---|
| (base) | 25% wins (margin -0.41, 48 battles) |  |
| lines-critdmg | +8 pts (±10), unclear [+0.10] | atanith 15%->25% alive, 15->15 s |
| lines-atk | +12 pts (±10), lead [+0.09] | kurumi 25%->35% alive, 18->20 s; arachne 21%->31% alive, 16->16 s |
| armor-crit-damage | +6 pts (±9), unclear [+0.07] |  |
| armor-attack-speed | +8 pts (±12), unclear [+0.07] |  |
| lines-as | +4 pts (±10), no effect [+0.05] |  |
| wa-touch+eagle | +6 pts (±7), unclear [+0.04] |  |
| armor-attack | +4 pts (±6), no effect [+0.04] | atanith 15%->27% alive, 15->16 s |
| lines-haste | +2 pts (±11), no effect [+0.03] |  |
| lines-crit | +2 pts (±4), no effect [+0.03] |  |
| armor-hp | +2 pts (±9), no effect [+0.03] |  |
| relic-greatsword | +0 pts (±8), no effect [+0.02] |  |
| scout | +2 pts (±7), no effect [+0.02] |  |
| relic-greathammer | +4 pts (±10), no effect [+0.02] |  |
| lines-hp | +4 pts (±8), no effect [+0.01] |  |
| wa-holy+eagle | +2 pts (±7), no effect [+0.01] |  |
| armor-haste | +4 pts (±12), no effect [-0.03] |  |
| wa-whisper+seal | +0 pts (±8), unclear [-0.06] |  |

## Builds changed

None in the files yet. If you field this Green, the best-known build for Kurumi is Attack armor with ATK substats; a combined check comes next.
