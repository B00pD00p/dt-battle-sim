# Cloud check (2026-12-18, 30M): what happens when the wyrm dies, and which units protect it

## Asked

- Players lose their wyrm early in matchups with a power gap. Which units protect the wyrm? (user)

## Verdicts

- **Losing the wyrm takes the whole wyrmspell kit with it** (engine, the user's Green at 5x enemy power, wyrm dead at
  9.9 s, props read just before and after): every ally loses its aura and inlay effects at once: Haste -44 (162 -> 118
  on Kurumi), Bonus Damage -32.5 and Damage Reduction -32.5 (the Master inlays), Reflect 22% -> 0, and Wild Advance
  (Kurumi Attack Speed 324% -> 215%, Lilith 204% -> 0). Dragonmight stops too. The heroes fight on; the battle ends when
  heroes and wyrm are all down (the wyrm can outlive the heroes by a few seconds).
- **The wyrm counts as an ally for many support effects**, so healers, shielders and some buffers already protect it
  without anything special. What reached the wyrm, per battle (census below):

| Kind | Units (heals as % of a 30M nymph wyrm's 22.7M HP per battle; counts = times per battle) |
|---|---|
| Heals | Honoka 108%, Biqisi 104%, Quetzal 60%, Venus 57%, Hypnos 57%, Nanalie 49%, Hel 45%, Scheherazade 29%, Morgana 21%, Ophelia 18%, Spimo 17%, Cleopatra 16%, Erato 12%, Artemis 9% |
| Shields | Erato 4.0, Honoka 3.5, Quetzal 3.0, Biqisi 2.5, **Azure Dragon 2.3** (19% / 38% of her Max HP), Hypnos 1.5, Drasill 0.5, Xuan Wu 0.1 |
| Damage reduction / defense | **Gaia 4.5** (pulses of Damage Reduction +50, PDef / MDef +50%, Block +800), Dvalin 4.5 (Major PDef Up +55%), Venus 3.5 (Damage Reduction +26 and up, heal-block immunity, Max HP), Quetzal 3.5 (Overdrive damage taken -80), Ophelia 2.4 (MDef Up; Sanctuary 1.3: stat-debuff immunity), Spimo NP 18 small stacks (+2.5), Mimir NP, Tohka's barrier, Hel / Scheherazade / Tohka Morale and Fervor |
| Avoidance | Artemis's Overdrive Darkmoon (untargetable 4 s, 0.6 per battle under pressure: it goes to the lowest-HP % ally), Salome NP (Dodge +900, 12 s), Helveil (Crit Resist) |
| Artifacts | Dreamcatcher: wyrm Max HP +30% at 30M (+15 at level 0-1, +45 at 20); the only artifact with a direct wyrm stat (data scan of MasteryFactor type 9). |

- Gaia was the one swap where the wyrm lived through both battles (fights ran 64 s instead of 41 s), but that is two
  battles and her whole-team effect; heal and shield totals also depend on how much the wyrm was hurt.

## Follow-up: artifacts after the wyrm dies (user)

- Most artifacts keep working: stat artifacts (Eye of Horus, Vajra, Spear's +15, Dreamcatcher's hero HP, commons) are hero stats; most skill artifacts run on the team's player entity (Elysian Cup still fired at 33 s, Dreamcatcher at 23 / 29 s after a wyrm death at 19.2 s), or on the heroes (Golden Fleece, Holy Grail, Aladdin's Lamp); Sage's Stone and Solomon's Ring are one-time permanent changes at the start.
- Lost: artifacts whose skill belongs to the wyrm (data type 10). Midas's Hand confirmed (fired at 5 s, not at 25 s). Same setup in the data, not run: Zeus's Thunder, Sea God's Trident, Eternal Spear, Sword of Damocles, Mjolnir, Necromancer's Codex's follow-up.

## Follow-up: how often Zeus kills the enemy wyrm (user)

`wyrm_kills.mjs`, TW Light (no Tohka: Athena 1, Venus 3, Vivian 5, Poseidon 6, Ophelia 7, Zeus 8; heavenglow) and, for
comparison, TW Blue (no Tohka), each vs `teams-tw-field-no-tohka` and `teams-global`, seeds 0-3, both sides, 104 battles
each, equal power.

- Light killed the enemy wyrm in 35 of 104 battles (34%), 20 of them more than 2 s before the fight ended; TW Blue in 86
  (83%). A wyrm kill mostly comes with the win (the winner has to clear it), so damage dealt to it says more.
- Damage to the enemy wyrm per battle: Light 14.7M (85% of an average 17.4M wyrm), **Zeus 64% of it (about 9.4M, half a
  wyrm)**, Poseidon 33%. TW Blue 23.7M (136%): Urd 49%, Drake 29%, Artemis 16%.
- **Zeus's opening Overdrive can one-shot a wyrm**: 6 kills at 6.6-9.8 s (global Dark 2 of 8, global Red 4 of 8), each
  16-27M from Zeus alone on a 15M wyrm. Against the TW top teams (Blue, Dark, Gaia-Hypnos, Otherworld) he never got it
  below 67% (3.8-6.1M a battle).
- Zeus's Thunder (the artifact) never hits a wyrm: its target filter (24) is enemy heroes only.

## What was tested

- Census (`experiments/wyrm-protection/census.mjs`, rows in `census-*.json.gz`): every unit in the data (106), swapped
  one at a time into the user's Blue Tohka by class (guardian for Xuan Wu, warrior / assassin for Tohka, archer / mage
  for Artemis, priest for Scheherazade; server TW so every NP is on), vs the global Green at 3x power (30M vs 10M), seeds
  0 (attack) and 1 (defend), 212 battles. Logged every buff an ally put on its own wyrm (`__dtBuffAdd`) and every heal on
  it (recorded hits, damage type 4). Host units (Azure Dragon, Xuan Wu, Tohka, Artemis, Scheherazade, Ophelia) are
  averaged over every battle they were in; swapped units over their 2 battles.
- Wyrm death (`wyrm_death_props.mjs`): the user's Green vs the global Blue at 5x power, props of every ally at 8.0 /
  9.8 / 10.1 / 12 s.

## What was not tested

- Whether any of this keeps the wyrm alive in the matchups players lose it in (needs those matchups and power gaps);
  per-unit numbers are 2 battles each and depend on the host team.
- Which enemy units kill wyrms fastest (in one probe Kurumi did 19M of 27M damage to the wyrm: her Zayins pierce).
- Whether the live game strips the wyrmspells the same way (engine behaviour, not checked in game).
- About 0.5M of healing per battle on the wyrm came from no unit (artifacts or wyrm talents; not identified).
