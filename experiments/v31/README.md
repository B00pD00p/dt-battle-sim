# Round v31: the user's global Otherworld against the optimized global field (30M)

Question (user, 2026-12-10): how does the Otherworld team the user is building on global do against the current global
lineup, using the best version of each team, and which artifacts, Overdrive order and wyrmspells suit it? Also: Loki
on Crit Damage gear, Poseidon's weapon and accessory, lots of gear on Faust. Test several changes at once.

## The team (default, `base/`)

| Slot | Unit | Build | Noble Phantasm | Overdrive |
|---|---|---|---|---|
| 1 (front) | Kotori | HP armor, Invincible Meow-Meow Fist, Spirit Turtle Talisman, Martyr | Star Crystal Greathammer | 5th |
| 3 (middle) | Asmodeus | site (Haste armor, Arcane set, Sword Master) | not on global: Star Crystal Greatsword | 1st |
| 4 (middle centre) | Faust | site (Attack armor, Energy set, Astrologer) | Bottled Homunculus | off |
| 6 (back) | Spimo | site (Attack Speed armor, Arcane set, Executor) | Ring City Insignia | 2nd |
| 7 (back) | Poseidon / Gullveig | site (Poseidon: Attack armor, Touch of the Undying Flame + Dragonblood Seal, Elementalist; Gullveig: Haste armor, Arcane set, Elementalist) | Poseidon's isn't on global (user, 2026-12-10): Star Crystal Greatsword; Gullveig: Lich Soul Box | Poseidon off; Gullveig 3rd |
| 8 (back) | Loki | site (Haste armor, Last Whisper + Eagle Warrior Portrait, Astrologer) | not on global: Dwarven Musket | 4th |

Wyrm, wyrmspells, inlays and artifacts as `teams-global/ow-global.json`: Nethercrypt; Agility Aura (Brutality,
Crit, Swiftstorm, Master Damage Boost), Reflect Aura (Master Damage Reduction, Drain), Soulguard Roar, Summoning
March; Golden Fleece, Cupid's Arrow, Sealed Magic Bottle, Anubis Scales, Zeus's Thunder, Anka Rune, Elysian Cup, Sea
God's Trident, Holy Grail, Spear of Longinus.

## The field (`field/`): the best measured realistic version of each global team

| File | Team | Change from `teams-global/` | Source |
|---|---|---|---|
| blue-opt | Blue Tohka | Tohka slot 4, Azure Dragon slot 0; Dreamcatcher, Golden Fleece, Solomon's Ring, Anka Rune for Damocles / Codex / Flame; Reflect + Shield Resistance inlay; Xuan Wu 6 PDef + 6 Crit Resist lines | v29 follow-up (+1.11 vs Green) |
| green-opt | Green Kurumi | Kurumi back middle (swap with Artemis), Ares for Arachne | v22 |
| red-opt | Red Poseidon | Drain Aura as the defense host (Poseidon now without his NP) | v22 lead |
| dark-opt | Dark | Ares for Crassus | v19 |
| xw-opt | XW carry | Azure Dragon on Crusader (40302), Artemis for Scheherazade | v25 leads, first time together |
| ow-opt | Global Otherworld | Loki for Lupin (Lupin reaches global 2026-12-31) | v19 |

Field teams still carrying unreleased units: Blue (Tohka, 2026-12-17), Red (Hera, 2027-02-04).

## Blocks

- **A. Multi-change screens** (`screen-poseidon/`, `screen-gullveig/`; specs `spec-*.json`): 120 random balanced
  combinations of the options below + the base each, against the 6 field teams, attack and defense, 2 seeds = 24
  battles per file, 2,904 per screen. `analysis/screen_fit.py` fits one effect per option (±0.03-0.05 each, checked
  with `--synthetic`).
  - defense aura (6): Reflect host with Shield Resistance or Shield Heal for Drain; Drain host (Master Reduction +
    Reflect); Physical Resistance host + Drain or + Shield Resistance; Magic Block host + Drain
  - roar: Reincarnation Roar for Soulguard Roar; special: Graveyard Guardian for Summoning March
  - artifacts: Dreamcatcher, or Solomon's Ring + Sage's Stone, for Sea God's Trident (it scales with debuffs; a red
    item); Midas's Hand + Dagda's Cauldron for Spear of Longinus; Orpheus Lyre or Necromancer's Codex for Cupid's Arrow
  - Overdrive order: Spimo, Loki or Kotori first; Asmodeus last; Faust's on, first or last; Poseidon's on / Gullveig's off
  - Loki: Crit Damage, Crit or Attack armor; Touch of the Undying Flame + Eagle, Infinite Holy Sword + Eagle,
    Last Whisper + Dragonblood Seal
  - Faust: Crit Damage, Crit, Haste or Attack Speed armor; Last Whisper + Eagle, Touch + Eagle, Holy Sword + Eagle,
    Arcane set, Last Whisper + Dragonblood Seal; Elementalist, Rune Mage or Arcane Master
  - Poseidon: Crit Damage, Haste or Crit armor; Last Whisper + Eagle, Arcane set, Touch + Eagle, Holy Sword +
    Dragonblood Seal, Energy set. Gullveig: Crit Damage or Attack armor; Last Whisper + Eagle, Touch + Eagle
  - Kotori: Guardian, Templar, Shield Guard, Standard Bearer, Lionheart Knight or Avenger for Martyr; Elven
    Greatshield for Greathammer
- **B. Anchor** (`base/`): both default teams vs the field, 8 seeds (96 battles each): the team's standing, Poseidon
  vs Gullveig, and the matchup table.

About 6,000 battles. Rebuild with `python3 -I experiments/v31/make.py` (the screens are reproducible: seed 31).

## Reading the results

    python3 -I analysis/screen_fit.py results/v31-screen-poseidon.jsonl experiments/v31/screen-poseidon --pairs 10
    python3 -I analysis/screen_fit.py results/v31-screen-gullveig.jsonl experiments/v31/screen-gullveig --pairs 10
    node sim/league.mjs compare experiments/v31/base --field experiments/v31/field --tier 30m --seeds 8 --out results/v31-base.jsonl --report
    python3 -I analysis/team_units.py results/v31-base.jsonl

A screen ranks options; it doesn't prove them. Round v27's block D showed screens mislead when options interact or
some are strongly negative, so the leaders (and the best combination) get a one-at-a-time confirmation on fresh seeds
next round. Options in the same group never meet, so a "best" pick per group is only valid if no pair term between
groups is large (`--pairs`).
