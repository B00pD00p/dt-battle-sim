# Cloud check (2026-12-20, 30M): countering Zeus

Planning for a "how to counter Zeus" infographic for global players. Zeus is scheduled for global on 2027-01-07 (`sim/servers.json`).

## Asked

- Zeus's own damage is beaten by many units; his main value is killing the enemy wyrm. Anything that stops that is effective, and some teams (Kurumi) win with a dead wyrm anyway.
- Do our tests really switch off a team's wyrmspells and artifacts when its wyrm dies?
- What makes his Overdrive miss the wyrm? The user's candidates were Lilith's "deep diving" and abilities like Faust's.
- Surviving his first Overdrive only buys time, because the wyrm often dies to the second. In that window, Artemis's Overdrive can protect the wyrm, Zeus can be attacked or controlled, and the wyrm can be healed. Test this against the Talos version first.

## Verdicts

1. **A dead wyrm switches off its team's wyrmspells, and some artifacts with them.** Confirmed: 12 wyrm deaths against 6 teams, with props read one frame before and two frames after each death (`wyrm_death_check.mjs`).
   - In the same frame every hero of that team lost the aura and inlay effects:
     - Haste −44
     - Bonus Damage and Damage Reduction −32.5 each (Master inlays)
     - Reflect 22 → 0, healing received +34 → 0, Leech 6.6 → 0, Dodge −102, Attack Speed −34 (Agility Aura)
     - Wild Advance (Kurumi's Attack Speed 284 → 80%)
     - Overdrive Damage Boost from the special (Scheherazade 55 → 5)
   - The wyrm never cast Dragonmight again.
   - Artifacts that live on the wyrm stopped: Sword of Damocles (6 → 0 triggers after a death at 13.5 s with 15 s of fight left) and Sea God's Trident (37 → 1).
   - The team's other artifacts kept running: Dagda's Cauldron (6-10 more shields), Dreamcatcher's loop, Orpheus Lyre, Vajra and Heimdall's Horn.
   - The simulator is the game's own engine, so every result we have has always played out this way. Our tests run with the maximum Dragon Crown, which raises the wyrm's HP. PR #90 removes it from the 30m tier: without it the wyrm has about 39% less Max HP, so Zeus kills it more easily than shown here.
2. **The Talos version fires at about 1 s and hits nearly every global team's wyrm.** Confirmed.
   - Zeus's Overdrive starts at 0.92-1.04 s in every battle where he isn't controlled. The blasts land 2.2 s and 3.0 s later.
   - At 1 s only divers have moved: Lilith is already 8.7 ahead of her wyrm, Urd 10.0.
   - The blast centre sat 2.3-2.7 from the wyrm for global Blue, Dark, Red and XW; 3.0-3.1 for Green (Lilith); 3.5 for Otherworld (Urd).
   - The first Overdrive caught the wyrm in 22 of 24 battles against the global field. It killed it in 7: Green 4 of 4 (at 3.96 s), Blue, Dark and Red 1 of 4 each.
   - Light still lost all 4 to Green.
3. **Faust stops the Talos version's opening.** Confirmed mechanism; 16 battles with Talos, 16 with Poseidon.
   - **The stun.** Her NP (Bottled Homunculus) stuns the farthest enemy hero in the column across from her for **3 s, from 0.16 s to 3.16 s**. That covers Zeus's ~1 s start.
     - It landed on Zeus in 16 of 16 battles: Faust stood in slot 6, facing his column (he is in slot 8).
     - While he is stunned, the auto Overdrive order skips him and spends the energy on Talos's own Overdrive (0.92 s), then Venus's. So Zeus waits for energy and his first Overdrive comes at **7.0-15.2 s instead of ~1 s**.
     - First Overdrive on the wyrm: 4 of 14 (2 battles had none) vs 14 of 16 for the same four teams without her. Wyrm killed by it: 1 of 16 vs 6 of 16.
   - **Krul.** She summons Krul at the stunned enemy, about 10 ahead of her own wyrm, and he counts in the blast centre like any unit.
     - Against the Poseidon version (cast at 4.44 s, after the stun has worn off), Krul alone moved the centre 0.6-1.0 further from the wyrm: Blue 3.1 → 4.1, Otherworld 3.0-3.5 → 3.6-4.3, Red 2.6-3.0 → 3.5-3.7.
     - First Overdrive on the wyrm: 3 of 16 vs 12 of 16 without her.
   - **Placement.** She must face Zeus's column. Her slot's column (slot mod 3) is mirrored: her 0 / 3 / 6 face enemy 2 / 5 / 8, her 1 / 4 / 7 face 1 / 4 / 7, her 2 / 5 / 8 face 0 / 3 / 6. Zeus must also be the farthest enemy hero in that column.
   - Win rates weren't measured: Faust replaced a unit in each team, which changes more than the counter (4 battles per matchup).
   - Among start-of-battle passives in the data (events 1 / 4 / 30), only Faust's NP and Hypnos's Dream put control on enemies before 1 s; openers cast as skills weren't scanned. Hypnos (not on global yet) delayed Zeus to 4.4-21 s when her random Dream landed on him (TW Blue and Dark, 5 of 8).
4. **Divers help, but one is not enough against the Talos version.** Confirmed arithmetic, lead for lineups.
   - The blast centre is the plain average of your living units, with the wyrm at 0. So each unit adds its distance ahead of the wyrm divided by the number of units, and the wyrm is safe when that average is above 3.5.
   - Distances measured at Zeus's ~1 s cast:

     | Unit type | Distance ahead of the wyrm |
     |---|---|
     | Back row | 1.4-1.9 |
     | Middle | 2.0-3.4 (melee middles already up to 4.7) |
     | Front | 4.6-5.0 (about 5.4 by 4.4 s) |
     | Lilith / Urd diving | 8.7-10 |
     | Krul | about 10 |

   - One diver plus a normal formation comes to about 3.0-3.5: Green and Otherworld were still hit 6 of 8. Two divers, or a diver plus Krul, should clear 3.5; Green with Faust was 4.3-4.7 and hit 0 of 4. Two-diver lineups weren't run.
5. **Surviving the first Overdrive buys about 11-13 s; the second kills the wyrm less often than expected.** Lead (small numbers).
   - Gap from the first to the second Overdrive: Talos version median 12.8 s (10.3-18.2), Poseidon version 11.1 s (10.3-16.1).
   - Talos version, wyrm survived the first Overdrive (17 battles vs the global field): the second killed it in 4, other damage killed it later in 5, it lived in 8.
   - Poseidon version (22 battles): 0, 8 and 14.
   - By the second Overdrive the formations have spread, so it caught the wyrm in about a quarter of casts (4 of 17 Talos, 4 of 16 Poseidon).
   - Artemis's Overdrive put Darkmoon on the wyrm in that window in 5 of the 17 (Talos) and 4 of the 22 (Poseidon). How much Darkmoon, heals and attacks on Zeus each save wasn't separated.
6. **A correction to the earlier wyrm-protection check.** Its "first Overdrive at 6.5 s / ~3 s / 13.6-15 s" were blast times, not casts. The casts are about 2 s earlier: 4.44 s, about 1 s, and 11.4-13 s.

## Teams

- **Light, Talos version** (`experiments/wyrm-protection/zeus-od/light--talos.json`)
  - Units: Athena 1, Venus 3, Vivian 5, Talos 6, Ophelia 7, Zeus 8; heavenglow wyrm.
  - Overdrive order: Zeus, Talos, Vivian, Ophelia, Athena, Venus.
  - Carry: Zeus, about 87% of recorded damage. Difference maker: Talos for the opening (judgment; wins 12 of 24 vs Poseidon's 10 of 24, noise).
  - Best matchups: global Blue, Red (4 of 4 wins). Worst: global Green, Otherworld (0 of 4), and the TW field (2 of 24).
- **Light, Poseidon version** (`teams-tw-field-no-tohka/light.json`): the same with Poseidon in slot 6, order Zeus, Poseidon, .... Zeus about 83% of damage; 10 of 24 wins vs global.
- **Opponents**
  - `teams-global/` as filed:
    - Blue Tohka: Tohka 0, Xuan Wu 1, Azure Dragon 4, Artemis 6, Scheherazade 7, Ophelia 8; nymph wyrm.
    - Dark: Pompey 1, Crassus 3, Arachne 4, Artemis 6, Ningrose 7, Venus 8; shadowbane wyrm.
    - Green Kurumi: Caesar 1, Lilith 3, Arachne 4, Kurumi 6, Artemis 7, Chiron 8; jade wyrm.
    - Otherworld: Salome 1, Asmodeus 3, Urd 4, Spimo 6, Venus 7, Lupin 8; nethercrypt wyrm.
    - Red: Saad 0, Salome 1, Poseidon 4, Aibell 6, Hera 7, Morgana 8; blazing wyrm.
    - XW carry: dwarf 0, Xuan Wu 1, Azure Dragon 2, Vivian 4, Ophelia 6, Scheherazade 8; heavenglow wyrm.
  - `teams-tw-field/` except Light.
  - Faust variants (`experiments/zeus-counter/teams/`):
    - Red: Faust for Aibell in slot 6.
    - Blue: Faust for Scheherazade in slot 6, Artemis to 7.
    - Green: Faust for Chiron in slot 6, Kurumi to 8.
    - Otherworld: Faust for Venus in slot 6, Spimo to 7.

## What was tested

- 30M, the branch's tier (max Dragon Crown on), seeds 0-1, both sides.
- Talos version vs 6 global + 6 TW teams (48 battles) and the 4 Faust variants (16). Poseidon version vs 6 global teams (24) and the Faust variants (16).
- Wyrm-death checks: 24 battles plus reruns at the death frame.
- Probes:
  - `experiments/zeus-counter/zeus_counter_probe.mjs`: per Overdrive, the cast time, the blast centre, every enemy unit's position at cast start, hits and damage on the wyrm, control and cost-up buffs on Zeus, Darkmoon on the wyrm, heals, deaths.
  - `wyrm_death_check.mjs`.
  - Read-outs: `summary.py`, `stall.py`. Rows are in `experiments/zeus-counter/out/`.

## What was not tested

- Win-rate effects of adding Faust or a second diver (the swaps change the teams); two-diver lineups; Zeus placed outside slot 8.
- How much Darkmoon, heals and attacks on Zeus each add during the window between Overdrives.
- Runs without the Dragon Crown.
- Hypnos on global.
