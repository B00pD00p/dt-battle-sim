# Builds of the user's teams in the sims

Policy (user, 2026-12-13; docs/reporting.md): the user's teams run on the best-known builds. A build the user gives is
the default until a better one is confirmed on fresh seeds; otherwise the site's default (hideoutgacha) is the start.
Every change here is announced in that round's report ("Builds changed"). Field teams and other suboptimized teams
stay on site defaults. "Site default" means the build `sim/scenario.mjs` gives a hero with no gear / subclass / relic
set; with an NP not out on global (sim/np-availability.json) the relic falls back to the class's generic one.

Last changed: 2026-12-20 (rounds v57-v58: Thorns of Rejection on Pompey, Kotori, Gaia, no build change. Earlier: round v47, no build change; every team's wyrmspells kept. Earlier: round v42, Kotori back to Martyr; Spimo AS lines and Loki ATK lines worth doing).

## Dark (today): `experiments/v39/base/dark39-user.json`

Formation and Overdrive order: Pompey 1 (4th), Crassus 3 (2nd), Arachne 4 (6th), Lilith 6 (1st), Atanith 7 (3rd),
Poseidon 8 (5th). Shadowbane: Agility Aura, Reflect Aura, Punishing Roar, Ultimate Punishment (kept: rounds v41, v42; Reflect over the other auras: round v47).
Artifacts: Heimdall's Horn, Solomon's Ring, Necromancer's Codex, Spear of Longinus, Midas's Hand, Elysian Cup, Sea
God's Trident, Holy Grail, Eye of Horus, Orpheus Lyre (round v39 screen; v40 found no confirmed improvement).

| Unit | Sim build | Source | Open leads |
|---|---|---|---|
| Pompey | Templar; HP armor; Flamelord's Sword + Blessing of the Sacred Tree; Axe of Judgment (NP) | site default | Thorns of Rejection for Blessing: no effect (round v57) |
| Crassus | Potion Master; Haste armor; Touch of the Undying Flame + Eagle Warrior Portrait; generic relic (NP off on global) | site default | Grand Archmage / Rune Mage subclass (round v41 lead; v42 drill + future-Dark screen) |
| Arachne | Astrologer; Haste armor; Touch + Eagle; Star Crystal Greatsword | site default | none above +0.02 margin (round v41) |
| Lilith | Forest Bandit; Haste armor; Tome of Stars + Starlight Magisterium; generic relic (NP off on global) | site default | none |
| Atanith | High Priest; Haste armor; Tome + Starlight; Star Crystal Greathammer | site default | avoid Dwarven Codex (round v41) |
| Poseidon | Elementalist; Attack armor; Touch + Dragonblood Seal; generic relic (NP off on global) | site default | avoid Grand Archmage (round v41) |

## Dark with Gaia + Hypnos (forecast): `experiments/v40/swaps-future/d39f--base.json`

As today's Dark with Gaia in Pompey's slot and Hypnos in Atanith's; Crassus's and Lilith's NPs on (TW-meta forecast,
user 2026-12-12). Gaia: HP armor, Tome + Starlight, Elven Greatshield (site default); Hypnos: Haste armor, Tome +
Starlight, Star Crystal Greathammer (site default). Thorns of Rejection for Gaia's Starlight is worse (round v58: breaks the Arcane set; TW -5 ±8 here, -10 ±6 in the proposed Otherworld). Screened in round v42 (2 seeds): keep Hypnos's subclass and relic (alternatives -4 to -13 pts); leads Gaia PDef lines +9 pts and HP lines +6 (need fresh seeds); avoid Gaia's Magic accessory, Lilith's Infinite + Eagle and Shadow Dancer.

## Otherworld (Lupin version, forecast for 2026-12-31): `experiments/v39/base/ow39-lupin.json`

Formation and Overdrive order: Kotori 1 (5th), Asmodeus 3 (1st), Faust 4 (Overdrive off), Spimo 6 (first, order -1),
Lupin 7 (3rd), Loki 8 (4th). Nethercrypt: Agility Aura, Reflect Aura, Soulguard Roar, Summoning March (round v47: other specials −11 to −17 pts, roars inert, other auras worse). Artifacts:
Golden Fleece, Cupid's Arrow, Sealed Magic Bottle, Anubis Scales, Zeus's Thunder, Anka Rune, Elysian Cup, Holy Grail,
Spear of Longinus, Dreamcatcher (Dreamcatcher confirmed round v32; Zeus's Thunder kept, round v40).

| Unit | Sim build | Source | Open leads |
|---|---|---|---|
| Kotori | **Martyr** from round v43 (her real build); HP armor; Invincible Meow-Meow Fist + Spirit Turtle Talisman; Star Crystal Greathammer | user's build | Lionheart Knight and Guardian no better (round v42: +1 / 0 pts global, +1 / -4 TW; same survival in drills); Thorns of Rejection for Spirit Turtle Talisman no better (rounds v57-v58: fresh seeds +3 ±5 global, +1 ±4 TW; her healing -11%); Haste gear no better (round v59: -1 ±8 pts global); **slot 2 instead of 1: +18 pts (±9) global, confirmed in the Gullveig version (round v59)**, waiting for the user's yes |
| Asmodeus | Sword Master; Haste armor; Tome + Starlight; generic relic (NP off on global) | site default | avoid Lord / Vanguard and Haste substats (round v41) |
| Faust | Elementalist; Attack armor; Mana's Tide + Mana's Tear; Bottled Homunculus (NP) | Elementalist confirmed (round v32); rest site default | none |
| Spimo | Executor; Attack Speed armor; Tome + Starlight; Ring City Insignia (NP) | site default | **Attack Speed substats worth doing** (round v42: drill +45% healing / +20% damage, battles -3 ±8 pts); not in the sim file (no unit carries lines by default) |
| Lupin | Sharpshooter; Haste armor; Tome + Starlight; Star Crystal Greatsword | site default | Crit Damage / Crit substats (round v41, unclear) |
| Loki | Astrologer; Haste armor; Last Whisper + Eagle Warrior Portrait; Dwarven Musket (NP off on global) | site default | **ATK substats worth doing** (round v42: drill +14% Loki damage, battles +5 ±7 pts); Attack Speed / Haste substats no effect (v42); Crit Damage armor (round v32 lead, never confirmed) |

Units carry no gear substat lines unless a file sets `lines` (round v41's screens are the first to try them).

## Green Kurumi (Red 1): `experiments/v47/base/green-user.json`

Formation and Overdrive order: Pompey 1 (4th), Lilith 3 (2nd), Arachne 4 (5th), Poseidon 6 (Overdrive off), Kurumi 7
(1st, Red 1), Atanith 8 (3rd) (round v45 + follow-up). Jade: Agility Aura, Reflect Aura, Invigorating Roar, Wild Advance
(round v47: Drain / Physical Resistance / Magic Block hosts −5 to −7 pts, Furious / Cleansing Roar no effect).
Kurumi: Sharpshooter, Crit armor, Last Whisper + Eagle Warrior Portrait, Star Crystal Bow (site default); open leads
from the Kurumi gear check (PR #67): Attack armor (+10% her damage) and ATK substats (+12%, battles +12 ±10), not yet
confirmed together. Round v48 (8 seeds): at Diamond Attack armor +20% her damage (+3 pts), with ATK lines +26% (+6 pts, unclear); at Red 1 neither helps; Haste adds nothing. Other units: site defaults.

## Blue Tohka

The user's Blue Tohka (Azure Dragon 0, Xuan Wu 1, Tohka 4, Artemis 6, Scheherazade 7, Ophelia 8): `experiments/v49/blue/b49--aether+frenzy.json`. Nymph: Agility Aura, Reflect Aura, Aether Roar, **Arcane Frenzy** (default from 2026-12-16, user: rounds v47 + v49, 18 seeds, Arcane Frenzy +6 pts (±6) over Efficiency Mastery, a lead; earlier runs used `experiments/v34/accounts/acct-blue--base.json` with Efficiency Mastery). Its unit builds haven't been reviewed under this policy yet. Wyrmspells (round v47, 6 seeds): Drain host +7 (±8) is an unclear lead over Reflect.

**To do when new hideoutgacha data arrives** (user, 2026-12-16): Lord has reportedly been fixed in the live game. Read the new Lord rows (subclass 40304: PSkill 40304001, buff 40304201, BuffTrigger 40304301; value per buff, pool, buff clearing), then retest Lord on Tohka (vs Arcane Duelist, with Arcane Frenzy and with Efficiency Mastery: since the 2026-12-11 data Lord shares prop 810 with Efficiency Mastery, Frenzy is prop 801) and on Asmodeus.
