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

## Follow-up: Zeus against teams without Gaia, crits, and keeping the wyrm alive (user)

`zeus_vs_wyrm.mjs` (Zeus's hits on the enemy wyrm, buffs on it), rows `zv1` / `zv2` / `rz1` / `rz2.json.gz`.

- Against the 9 teams without Gaia (72 battles): Light won 34, killed the enemy wyrm in 35 (8 by 15 s, 20 more than 2 s
  before the end); damage to the enemy wyrm 19.0M a battle (110% of a 17.2M wyrm), Zeus 13.1M (69%). All 35 kills came
  against these teams: TW Red 8/8, global Blue 7/8, Light mirror 4/8, global Dark 4/8, TW Green 2/8, global Otherworld
  1/8, XW carry 1/8, global Green 0/8.
- **Missed crits are rarely why the wyrm lives**: Zeus's first big hit on the wyrm crit in 75 of 82 bursts (91%). Without a
  crit it lived 4 of 7 times; with one, it lived when the second wave missed (10 of 10: Salome's NP gives the wyrm +900
  Dodge) or when his Overdrive didn't catch the wyrm early (global Dark: no Overdrive near it before 9 s in half the
  fights). Global Green's and XW's wyrms took 0 from his hits (XW: blocked, Ophelia's Sanctuary and defense on it; global
  Green: not identified).
- **Protection test** (global Red vs TW Light, seeds 0-7, both sides, one artifact swapped): base lost the wyrm by 15 s in
  13 of 16 (median death 7.4 s); **Dreamcatcher for Sea God's Trident 7 of 16 (median 17.4 s)**; Sealed Magic Bottle,
  Midas's Hand, Solomon's Ring no change (12-14). Red lost all 16 in every version, so the wyrm living longer didn't win.
  Over all 82 bursts: wyrm killed 49 of 66 without Dreamcatcher, 7 of 16 with it.
- **Why Zeus did 0 to global Green's wyrm: Dagda's Cauldron.** It shields the highest-HP ally (the wyrm) at 0, 12 and 24 s,
  each shield 28.5% of max HP (5.85M on a 20.5M wyrm) for 8 s, which covers his opening hits at 3-5 s and his later ones
  at 17-25 s. Green vs TW Light, seeds 0-7, both sides (`cauldron.mjs`, `cauldron/gc.json.gz`): with the Cauldron 115 of 140
  Zeus hits on the wyrm did 0; with Midas's Hand in its place 2 of 98 did, and Zeus's damage to the wyrm went 4.3M -> 6.0M a
  battle. Green won 15 of 16 either way and lost its wyrm 1 vs 2 times: the shield isn't what keeps it alive. That's
  because Zeus's big Overdrive hit rarely lands on Green's wyrm (biggest hit on it over 3M in 3 and 6 of 16) and Green
  kills him at 18-42 s.
- **Where Zeus's Overdrive goes** (`zeus_od_targets.mjs`, seeds 0-3 both sides): it's two radius-3 blasts that hit every
  enemy in the circle (3.6-5.9 targets each), so the wyrm is hit only when it stands near the blast. First Overdrive /
  Overdrives that caught the wyrm: global Green 15.0 s / 2 of 10, global Dark 13.6 s / 4 of 7 (none in 3 of 8 battles),
  global Red 6.5 s / 9 of 14, global Blue 6.5 s / 18 of 24, XW 6.5 s / 10 of 11, Otherworld 6.5 s / 11 of 18, TW Red 15
  of 16, TW Light 21 of 23, TW Green 9 of 11. Green and Dark push his first Overdrive back 7-9 s with +1 Overdrive cost
  layers (Artemis at 0.4 and 8.4 s, Caesar, Kurumi, Crassus, the shadowbane wyrm), and their wyrms were mostly outside
  the blasts.
- **How the blast centre is chosen**: on auto it's the enemy team's average position (every living hero, the wyrm and
  summons, each counted once) at the moment Zeus starts the cast. The wyrm is hit if it's within 3.5 of that point (radius 3
  + its 0.5 hit radius): 92 of 94 Overdrives at 3.5 or less hit it, 1 of 19 beyond. Units far forward push the centre
  away from the wyrm: in global Green, Lilith and Arachne dive into the enemy half, so the centre sits 3.4-4.5 from the
  wyrm (hit 3 of 10); global Red's six stay compact, 2.3-2.7 (9 of 9). Deaths at the front pull it back onto the wyrm.
- Overdrive order lead (Light with Poseidon's Overdrive before Zeus's, same 8 battles each): wyrm hits global Otherworld
  11 of 18 -> 17 of 21 (Zeus on the wyrm 11.3M -> 17.0M a battle), global Green 2 of 10 -> 3 of 8; global Dark 3 of 7 ->
  2 of 5 (first Overdrive 13.6 -> 19.5 s). Light's wins 1 -> 2, 0 -> 0, 4 -> 5 of 8. Too few battles to call; a lead.
- **How front-heavy a team must be (no divers)**: hero distances ahead of the wyrm at Zeus's first Overdrive (median,
  same probe): back row 2.0-2.2, middle mage / priest 3.5-3.8, middle warrior 3.9, front guardian 4.9, front warrior 5.3,
  middle assassin (Urd, Lilith) 8.3. The wyrm escapes when the sum over six heroes is above about 25 (distance = sum / 7
  > 3.5): 3 front + 3 middle warriors ~27 (3.9, usually a miss); 3 front + 2 middle + 1 back ~25 (borderline); 3 front +
  1 middle + 2 back ~23 (3.3, hit); 2 front + 1 middle + 3 back ~20 (2.9, hit). Without divers, at most one back-row unit.
- **Talos makes Zeus's Overdrive land at ~3 s** (Light with Talos in Poseidon's slot 6, Overdrive order Zeus, Talos, ...;
  `zeus_od_order.mjs`, 8 TW + global opponents without Gaia, seeds 0-3 both sides, 64 battles; `zeus_od_summary.py`):
  his first Overdrive comes at 3.0-3.1 s against every opponent (6.5 s base, 13.6-15 s against Green / Dark's cost-up
  layers), before divers have moved, so the formation can't dodge it. Wyrm caught 74 of 104 Overdrives (base 77 of 112);
  enemy wyrm dead by 15 s in 24 of 64 battles (base 8), dead at all 38 (31). Global Green: caught 8 of 12 (2 of 10),
  wyrm dead by 15 s 8 of 8 (0 of 8), Zeus 22.3M on it a battle (2.0M); Green still won 8 of 8. Light's wins 28 of 64
  (base with Poseidon 30): Talos's early wyrm kills didn't add wins here. With Talos first in the order instead, Zeus's
  first Overdrive moved to 7.7-17 s and Light won 15 of 64. Lead (one seed set), not a confirmed result.
- Global Red's Salome runs her NP, which isn't on global (user, 2026-12-16): without it the wyrm loses that +900 Dodge.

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
