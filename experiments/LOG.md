# Test log

One line per round: why it was run, what happened, what it taught. A round that teaches nothing is a sign to change direction. Details and numbers go in `docs/findings.md`; raw results are the `results/*.jsonl` files on the PC (named in each round).

## 2026-12-06 Otherworld at 30M

| Round | Hypothesis | Result | Learned |
|---|---|---|---|
| 1 | Otherworld lacks damage; screen every single change | Reflect Aura +0.95, Gaia +0.23, Lupin +0.12, Hel +0.10, rest under 0.17 | The empty defense-aura slot matters more than any unit or subclass |
| 2 | The four winners act on different slots, so they should stack | -0.70 -> +0.34 with Reflect + Gaia + Lupin; Hel hurts vs Dark | Gains mostly add up; Hel trades Dark for Green |
| 3 | Reflect is generic: give it to the field too | Otherworld still +0.37; Light collapses (-0.84) | Reflect punishes burst teams; it's a meta-level change, not an Otherworld trick |
| 4 | Loki deals least and dies first: replace him | Urd +0.71, Ningrose +0.60; Apollo, Hades, Jing nothing | Otherworld needs a durable damage dealer in Loki's slot |
| 5 | Urd and Ningrose stack | +0.78 replacing Lupin; replacing Venus collapses vs Dark | Venus is load-bearing |
| 6 | Re-run round 4 with the corrected 30M tier, racing | Urd + Lupin +0.87 now beats Urd + Ningrose +0.74 | Close calls flip with account settings: re-check winners after a tier change |

## 2026-12-06 Light Zeus defense aura at 30M (field: Dark + Green with Reflect, improved Otherworld)

| Round | Hypothesis | Result | Learned |
|---|---|---|---|
| 1 | Drain Aura (22% lifesteal) cancels Reflect (22%), so it should save Zeus | Drain -0.63 (17% wins), empty slot -0.73, Reflect -0.76; still -1 vs Dark and improved Otherworld, +0.13 vs Green | Drain neutralises reflect damage but Light still loses those matchups on raw strength; Reflect isn't Light's only problem (`results/v3-drain-test-30m.jsonl`) |

## 2026-12-06 Round v4 at 30M (field `experiments/field-v4`: every team at its current best, all with Reflect except Light on Drain)

| Round | Hypothesis | Result | Learned |
|---|---|---|---|
| Kotori in Otherworld | Kotori (guardian, Otherworld/red) could replace a weak slot | Kotori for Asmodeus +0.79 vs base +0.70 (gain is vs Red: +0.81 vs +0.47); for Lupin +0.63; for Gaia +0.52 | Gaia stays the tank; Kotori as a second front-liner helps against Red only; 2 battles per side, so treat +0.09 as a lead, not a result (`results/v4-ow-30m.jsonl`) |
| Light Zeus flex slots | Core Zeus / Vivian / Poseidon / Ophelia; the two flex picks decide survival | All six setups -0.38 to -0.70; every one loses ~-1 to Dark and improved Otherworld; Hitomi worst (-0.70) | Flex picks don't fix Light: Zeus dies at 10-14 s vs Dark / Otherworld before his Overdrives (`results/v4-light-30m.jsonl`) |
| Zeus vs Poseidon damage | Is Poseidon still out-damaging Zeus? | In the fast losses yes (Poseidon 128-415M, Zeus 2-103M, dead by 10-19 s); when Zeus lives (Green, Red) he deals 358M-1.1B vs Poseidon's 42-99M | Light's problem is Zeus surviving to his Overdrives, not his damage |
| Red team (new) | Poseidon / Hera / Galahad / Aibell + Saad + Morgana, red wyrm | Base +0.06 (50% wins): beats Green (+0.66), loses to Otherworld (-0.47); Charging Roar +0.13, Winter's Wrath +0.11 (noise); Zeus for Saad -0.31, Zeus for Morgana -0.75 | Mid-pack team; Morgana is load-bearing; Zeus doesn't fit (`results/v4-red-30m.jsonl`) |

## 2026-12-06 Round v5 at 30M (field `experiments/field-v4`)

| Round | Hypothesis | Result | Learned |
|---|---|---|---|
| Red: Salome / Kotori / Zeus / Lupin in any slot (2-tank, no-tank), Overdrive off / first | Red has headroom in its slots or Overdrive order | Best: Morgana OD off +0.13, Galahad OD off +0.12, base +0.06; 2-tank (Saad -> Salome -0.20, Kotori -0.43) and no-tank (Galahad -> Zeus -0.07) worse; Poseidon OD off -0.06 | Red is near its best; the leader after 8 battles showed +0.40 and ended at +0.13: early leaders regress, so confirm winners on fresh battles (`results/v5-red-30m.jsonl` on the PC) |
| Blue Tohka (user's team, not on global) | Tohka with Xuan Wu, Azure Dragon, Artemis, Scheherazade, Ophelia | Blue wyrm -0.02, light wyrm -0.07, blue + Drain -0.06 (10 battles each): beats Green and Light, loses to Dark (-0.98) and Otherworld (-1.00) | A middle team; the wyrm choice barely matters (`results/v5-new-teams-30m.jsonl`) |
| Claude's team | Combine what the data favoured: Gaia tank, Artemis + Ningrose damage, Urd, Spimo healing, Hypnos, Reflect | Dark wyrm +0.75, Otherworld wyrm +0.81 (50 battles each, confirmed on fresh battles): ~90% wins, 100% holds, positive vs every team incl. Dark Gaia (+0.92) and improved Otherworld (+0.23); Venus for Hypnos +0.35 | A team built from measured parts beats every tuned team; caveat: it reuses findings from tuning the others (`results/v5-confirm-30m.jsonl`) |

## 2026-12-06 Round v6: Ningrose's slot in Claude's Reflect (30M, field `teams/`)

| Round | Hypothesis | Result | Learned |
|---|---|---|---|
| Replace Ningrose | She was picked for her damage on Dark Gaia; other damage units may do better here | Hades +0.93 (36 battles), Lupin +0.92 (28), Kurumi +0.87, base +0.84, Apollo +0.81; Arachne +0.90, Crassus +0.90, Hera +0.85, Lilith +0.84 (12-14 battles); Jing +0.75 | The slot is flexible; gains come almost entirely from the Otherworld matchup (Hades +0.89 vs Ningrose +0.27-0.40), the rest are near the ceiling (`results/v6-ningrose-*-30m.jsonl` on the PC) |

## 2026-12-06 Round v7 at 30M: Mimir, and a screen of every unit (field `teams/`; Lilith / Loki now Divinity 3)

| Round | Hypothesis | Result | Learned |
|---|---|---|---|
| Mimir in existing teams | Her ratios look huge; she may upgrade a damage slot | Worse in every slot of Light (-0.66 to -0.86 vs -0.65), Blue (-0.48 / -0.71 vs -0.17), Red (-0.26 to -0.68 vs +0.05); Claude's Reflect, Ningrose slot: Flask +0.82, Star Crystal +0.78 vs +0.84 (48 battles) | She ramps and needs protection: 435M when she lives (Claude's), 12-36M when she dies at 12-23 s (Light, Red). Her own NP doubles her damage vs the site's pick (`results/v7-mimir-hosts-30m.jsonl`; the race wrongly compared different hosts, so only base-vs-variant within a host is meaningful) |
| Mimir grace team | Caesar / Gabriell / Apollo / Scheherazade enable her {grace} | -0.96 to -0.99; variants -0.86 (back row), -0.60 (Artemis), Claude shell with Caesar for Hypnos +0.21 | Enablers are weak units and her damage didn't rise; not a new core (`v7-mimir-grace-30m`, `v7-grace-30m`) |
| Unit screen, 2 hosts | A class-matched drop-in across all 79 quality 6-7 units finds units we've overlooked | Red host: every swap loses to Hera / Saad / Morgana (synergy); Dark host: Crassus slot improves with any strong melee; Gaia / Hypnos irreplaceable | One host misleads (synergies); combine hosts and confirm on fresh seeds (`v7-screen-red-30m`, `v7-screen-dark-30m`, `experiments/v7/v7-screen-combined.txt`) |
| Confirm (fresh seeds) | Screen leaders regress (winner's curse) | Dark Gaia Crassus slot: Drake +0.38, Azure Dragon +0.23, Hercules +0.22 (seeds 2-3); Claude's Ningrose slot: Drake +0.85 vs +0.72 (70 battles), Hades +0.77, Hercules / Azure / Sigurd below base | Drake holds up; the others are host-specific (`v7-confirm-dark-30m`, `v7-confirm-claude2-30m`) |
| Drake in Otherworld | He's Otherworld faction with anti-heal; should fit | Lupin's slot +0.86 vs +0.63, Asmodeus's +0.76, Venus's -0.03 (36 battles) | Third team where Drake helps; Venus stays (`v7-ow-drake-30m`, PC) |

## 2026-12-06 Kotori build (30M, field `teams/`, own-NP defaults)

| Round | Hypothesis | Result | Learned |
|---|---|---|---|
| Kotori: Attack Speed armor, Meow-Meow Fist, Spirit Turtle Talisman, Martyr, Star Crystal Greathammer | Attack speed + Martyr makes her a better tank | Red (Galahad slot) -0.38 vs default -0.30; Dark Gaia (Gaia slot) -0.36 vs -0.38; Otherworld (Asmodeus slot) +0.45 vs +0.49 (36 battles each) | Same as the default within noise; more self-healing, no more survival (`results/v8-kotori-*`) |

## 2026-12-06 Round v9: D'Artagnan (30M, field `teams/`)

| Round | Hypothesis | Result | Learned |
|---|---|---|---|
| D'Artagnan in every middle/back-row slot of the 7 teams (29 variants, raced, 14-42 battles each) | A TW meta unit with a Crit Resist shred, Deathrattle-scaled Ultimate and team Crit Damage on Awakening should upgrade some damage slot | Only Claude's Reflect (Ningrose slot) screened clearly up (+0.90 vs +0.72); Dark Gaia Crassus +0.08, Otherworld Lupin +0.04, Blue Azure +0.05; Green, Light, Red worse in every slot | She is a protected back-row damage dealer (700M+ when the front holds, dies at 12-37 s); weak fronts waste her (`experiments/v9/`, `results/v9-dart-*-30m.jsonl`) |
| Confirm, Claude's Ningrose slot, fresh seeds 3-5, with Drake | The screen leader regresses | Fresh seeds: D'Artagnan +0.80, Drake +0.87, base +0.74; all 84: +0.85 / +0.87 / +0.72 | Real but small (+0.13), the same as Drake; her edge is vs Otherworld, Drake's in the mirror (`results/v9-confirm-claude-30m.jsonl`) |
| Bug found | Team files with a top-level `"id"` (teams/otherworld-improved.json) override the file name in `loadTeams`, so all its variants got the same id and skipped each other's battles | Fixed in the variant generator (drops `id`); rerun | Variant files must not carry the base team's `id` |

## 2026-12-06 Kurumi on Star Crystal Bow (30M)

| Round | Hypothesis | Result | Learned |
|---|---|---|---|
| Bow (Crit B +400) vs Greatsword on Kurumi, Green team | Crit past the 1,500 cap offsets enemy crit resist | -0.50 vs -0.60, Kurumi 306M vs 295M (24 battles each) | Small edge for the bow, within noise; her crit chance is likely already high (`results/v9-kurumi-bow-30m.jsonl`) |
| All 12 generic SSR relics on Kurumi (she has no own NP), Green team, 24 battles each, then the top 3 on fresh seeds 2-5 (48 each) | Some relic beats the Greatsword default | Screen: Kurumi 274-333M, margins -0.46 to -0.60, all within noise. Fresh seeds: Greathammer -0.49 (300M), Bow -0.50 (285M), Greatsword -0.60 (277M); over 72 battles 311M / 292M / 283M | Greathammer or Bow, about +0.1 margin and +3-10% damage over Greatsword; consistent but only about 1 standard error (`experiments/v9/kurumi-relics/`) |

## 2026-12-06 Bug check

| Round | Hypothesis | Result | Learned |
|---|---|---|---|
| Review of sim/, analysis/, model/, teams/, docs | Earlier rounds may rest on tooling bugs | Mirror bias (below); duplicate team ids silently shared results; screen reports split hyphenated slugs wrongly (azure-dragon, kurumi-tokisaki showed 0 damage) and showed the wyrm's numbers on the base row. No problems in scenario building, account patches, the engine host (speed patches still give identical results), team files (350 checked: positions, orders, heroes, subclasses, wyrmspell slot types and faction locks), the scenario file, or the model (r15 / r16 reproduce the findings) | Check how the comparison set is built, not only the battles |
| Mirror bias | Hand-made variant dirs (v7 screens via renamed hosts, v9) played their own original, where the base copy scores exactly 0 | Without it: Claude's Ningrose slot D'Artagnan +0.05, Drake +0.03 (were +0.13 / +0.15); Dark Gaia Crassus slot Drake +0.18 (was +0.27) | `compare` and the screen reports leave the mirror out (`--mirror` keeps it); v7 / v9 key numbers restated in findings |

## 2026-12-06 Master auras in every tier

| Round | Hypothesis | Result | Learned |
|---|---|---|---|
| Master Damage Boost / Reduction Aura as standing assumption (user) | They're quality 9 and inlay-only | The tiers' quality 8 gave them no skill (bug, fixed); in battle an inlaid Master aura gives +32.5 at star chart step 1 (incl. +0.2 inlay bonus from howlkin 819010), +77.5 at step 37; the star chart tracks also give about +13-15% HP / ATK from step 1 to 37 | Tiers now inlay both, star chart step 1 at 30M / 55M; read unit stats directly (a 30 s mirror was too noisy to show it) |

## 2026-12-06 Round v10: generic relics (30M, field `teams/`; tier setup before e4f1d68, ran in parallel with the Master-aura change)

| Round | Hypothesis | Result | Learned |
|---|---|---|---|
| Every non-NP unit on one relic, 12 relics x 7 teams, 1 seed | Greathammer best (heal 11% of bearer HP per enemy Overdrive), stat +400 relics worst | All within 0.12 of the site defaults (±0.07); Greathammer +0.00 top, Quiver -0.12 bottom | A single relic never beats the site's role-matched mix (`experiments/v10/relics-report.txt`) |
| Tank only / damage dealer only, 5 relics each | Greathammer or Greatshield on tanks, Bow on carries | All within -0.06 to +0.03 | Rank-1 generic relics are a minor lever (<0.05); Greathammer helps Light and hurts Red in every test (`experiments/v10/roles-report.txt`) |



## 2026-12-06 Round v11: defensive gear substats (30M, field `teams/`; EHP on the current tier setup, A/B battles on the setup before e4f1d68, mirror left out)

| Round | Hypothesis | Result | Learned |
|---|---|---|---|
| Per-line EHP from recorded hits (84 battles) | Crit Resist / Block compete with HP and PDef | PDef +3.1% (damage dealers) / +2.9% (capped units) per line, HP +2.2 / +2.1, Crit Resist +1.3 / 0, MDef +1.0 / +1.0, Block +0.14 / 0 | Pool A is at 1,500 on tanks and supports at 30M, so Crit Resist and Block lines do nothing there; Block also needs to exceed the attacker's Break (`analysis/substat_*`, `results/substat-*-30m.json`) |
| A/B battles, +6 lines on every hero of each of the 7 teams (168 battles per stat without the mirror, 2 seeds) | The EHP ranking shows up in battles | PDef and HP clearly positive (margin +0.05 / +0.06, deaths -0.23 / -0.16); Crit Resist, MDef ~0; Block small | Battles confirm the top pair but can't separate PDef from HP (`experiments/v11-substats/`, `results/v11-substats-30m-premaster.jsonl`) |
| Bug (again) | Team files with an `"id"` key override variant ids | Fixed in `make_variants.mjs` by setting each variant's `id`; Otherworld rerun | `compare` now stops on duplicate ids (bug-check commit), so this can't recur silently |

## 2026-12-06 Howlkin fix (commit 550ad05)

| Round | Hypothesis | Result | Learned |
|---|---|---|---|
| User check: Karakasa Spirit (SR, star 7, +6) shows Archer Break 144; Artemis has 174 Break | The sim's 894 Break is the formula, not the game | Engine: (a + b x Level) x EffectUp(star) x EffectLevel; 144 = (50 + 30) x 1.8 x 1. The tiers had "+N" as EffectLevel (x6-11) and SSR+ levels at 10 | "+N" = Level, EffectLevel = 1. Every howlkin stat was 6-11x too big at 30m / 55m; all earlier tier results are provisional |
| Substat EHP rerun | Uncapped Crit Resist / Block gain value | PDef +2.2 / +2.3, HP +1.9, Crit Resist +1.3 / +1.5, MDef +1.1, Block +0.5 / +0.9 (dealers / supports) | PDef and HP still lead but closer; Crit Resist now useful on everyone |
| League rerun, 2 seeds | The bug explains Zeus's weakness and stall strength | Claude's +0.78, Otherworld +0.69, Dark +0.30, Blue -0.36, Green -0.37, Red -0.40, Light -0.64 | Order barely moved; those explanations don't hold. Bigger reruns queued in the overnight plan |

## 2026-12-06 Round v12: Blue Tohka v2 vs a global-only field (30M; files in `experiments/v11/`, named before the parallel round v11 above; ran with the howlkin bug)

| Round | Hypothesis | Result | Learned |
|---|---|---|---|
| User's v2 build vs previous build, field `teams-global/` (no Gaia / Hypnos / Zeus / Tohka) | New relics / gear / artifacts improve it | v2 +0.21, old +0.08 (64 battles each) | v2 is better, mostly vs Dark (`experiments/v11/confirm-report.txt`) |
| 52 one-change variants raced (4 seeds), top 11 + a stacked build on fresh seeds 4-7 | Subclass / Overdrive / wyrmspell tweaks add more | Best fresh: Artemis Ranger +0.38, Scheherazade Overdrive first +0.34, Arcane Frenzy +0.34 vs base +0.26; stacked +0.19 | All within one SE; gains only vs Red. Otherworld (global) wipes it every time by outhealing (4.5B healing vs 0.4B damage) |
| Otherworld without Venus (Hel / Faust); Xuan Wu Flamelord's Sword / Requiem; Azure Champion again (24 battles each) | Venus is why Otherworld wins; Requiem's anti-heal helps | Hel version still 8/8 wipes; Faust version Blue wins 1-3/8. Weapons within noise. Champion ahead for the third time | Spimo carries Otherworld's healing; Champion vs Vanguard suggestive only. Sanctuary checked: blocks Poseidon's healing debuff, not cost layers |
| Ophelia Overdrive first vs Red only (24 battles each) | Earlier Sanctuary / cost-up protection turns the Red matchup | -0.07 vs -0.03 | No effect. Champion on Azure judged noise (her damage <2% of the team's; extra hits shift the random sequence) |

## 2026-12-06 Sanctuary block count (30M, after the howlkin / oath fixes)

| Round | Hypothesis | Result | Learned |
|---|---|---|---|
| Blue v2 vs Red, 6 battles, immunity hook | Sanctuary stops Red's elemental-reaction debuffs | 45 blocks per battle: Poseidon's 10 s debuffs 35, stat debuffs 10, elemental 0.2 | Sanctuary mostly blocks Poseidon's healing / Crit Resist debuffs; Red's Ignite / Chill / Shock are hidden custom buffs outside its list |

## 2026-12-06 Round v13: Blue v2 on the corrected setup (30M, `teams-global/`)

| Round | Hypothesis | Result | Learned |
|---|---|---|---|
| 8 versions x 48 battles; drill on 4 of them | Earlier small leads (Champion, Ranger, Scheherazade first) hold on the fixed setup | All within ±0.13 of base (+0.04); Otherworld wins 12/12 vs every version. Drill: Sharpshooter -10% damage, Scheherazade first -16% damage / +154M healing, Arcane Frenzy 0%, Champion +1% | Battles can't separate these; drills show what each trades. Tohka's first-Overdrive step is energy-gated (Sage's Stone) (`experiments/v13/report.txt`) |

## 2026-12-06 Round v14: Sanctuary fix, Red rematch (30M; live overrides on by default from here)

| Round | Hypothesis | Result | Learned |
|---|---|---|---|
| Blue v2 base / Artemis first vs Red, data vs candidate Sanctuary (24 battles each) | Letting Sanctuary block Healing Down / Heal Block turns the matchup | +0.18 -> +0.22 (base), +0.14 -> +0.18 (Artemis first) | Worth about +0.04; Blue now beats Red about 2 in 3 with Tohka's live numbers. The sim had never applied live-overrides.json before |

## 2026-12-07 Live vs site numbers (Tohka, Kurumi), Sanctuary revert

| Round | Hypothesis | Result | Learned |
|---|---|---|---|
| Drills and battles with and without live-overrides.json | The live Tohka / Kurumi numbers change results | Tohka +35% / Kurumi +81% damage per 30 s; Green -0.13 -> +0.07 vs the global field; Blue +0.07 -> 0.00 (its Green opponent gains more) | Live overrides matter for any team with or against them; keep them on. Sanctuary candidate reverted (user saw healing debuffs land in Sanctuary) |

## 2026-12-07 Round v16: Green on global (30M, global field)

| Round | Hypothesis | Result | Learned |
|---|---|---|---|
| Tank swaps for Prometheus | Most players lack Prometheus; others may do as well | Athena +0.38 only with her NP (not on global); without it -0.13. Caesar +0.21 best global | Check NP availability before ranking units (`sim/np-availability.json`) |
| Arachne for Hitomi / Chiron, with Athena (NP and not) and Caesar | Hitomi adds little | For Hitomi: +0.19 / +0.04 / +0.25 over base; for Chiron worse each time | Hitomi deals nothing in drills; Green global best +0.28 with Caesar |
| Artifact drills, Green and Blue | Loadouts were never tuned | Sage's Stone, Elysian Cup, Cupid's Arrow carry; several SSR+ / SSR artifacts inert at 30M levels | Drills rank artifacts cheaply; battle check within noise |


## 2026-12-07 Healer comparison

| Round | Hypothesis | Result | Learned |
|---|---|---|---|
| Venus / Hypnos / Erato / Honoka / Quetzal in Venus's slot (Otherworld) and Hypnos's slot (Dark Gaia), 24 battles each | A bigger healer is a better pick | Honoka heals most (196M / 106M per fight), Venus and Quetzal next in Otherworld, Hypnos and Erato little (shield kits); but each host is best with its own healer and every swap loses 0.17-0.42 | Raw healing is a poor proxy for a healer's value (`results/v17-healers-*-30m.jsonl`) |

## 2026-12-07 Round v17: artifacts for every global team (30M)

| Round | Hypothesis | Result | Learned |
|---|---|---|---|
| Add/drop drills, all five teams | Default loadouts carry dead pieces | Flame of Olympus inert in Red; commons in Red and Dark; Blue had 16 empty cells | Exact zeros are the drill's clearest signal |
| Swap drills (Red, Dark, Otherworld) | Free or dead space can hold Sage's Stone etc. | Many +10-33% dummy gains, all within 2 SE except Red's Aladdin's Lamp | Random start buffs look great on the dummy |
| Battles, 96 per candidate | Drill winners hold up | Blue + Midas + Codex +0.10; Red Flame -> Sage's Stone +0.06; Green / Dark + Orpheus +0.05 / +0.04; Red + Aladdin's Lamp -0.14 | Loadouts are near flat; only Blue's empty space was a real gain |


## 2026-12-07 Round v19 planned (overnight)

| Round | Hypothesis | Result | Learned |
|---|---|---|---|
| Field sync, Loki NP TW-only, budgets | v18's Loki result rode on a TW-only NP; cheap teams matter for three-team play | Loki global +0.10 in Otherworld; TW with NP +0.28 | Green is the cheapest global team (10.25) |
| Green slots, Artemis-less teams, Dark | v18 leads hold in the current Green | Venus for Chiron +0.33; Catherine for Arachne +0.15; Artemis needed by Green / Blue, not Dark | Venus is contested with Otherworld |
| Drills: subclasses, spells, substat lines | Small tests find build gains | Current builds best; ATK > Crit Damage per line; 2 drill gains reversed in battles | Drills eliminate, battles promote |

## 2026-12-07 Round v20 planned (overnight)

| Round | Hypothesis | Result | Learned |
|---|---|---|---|
| Otherworld without Venus, new candidate teams, Catherine anywhere, Blue shell / Light dragon, TW league with Loki / Drake Otherworld | An accessible Otherworld and new global teams make better three-team sets | Pending | |

## 2026-12-07 Round v20 results

| Round | Hypothesis | Result | Learned |
|---|---|---|---|
| Otherworld without Venus | An accessible priest replaces Venus | Hel +0.25, Loki + Hel +0.34 vs base +0.50; equal or better vs Blue / Dark / Red, every variant loses to Green (base 54%, variants ~0%, confirmed on fresh seeds and with exact base copies) | A team's average can hinge on one knife-edge matchup; read the columns, and check the base with copies before blaming every variant |
| Blue slots, Catherine anywhere, 9 new global teams, TW league | Blue's shell or slots hold it back; Catherine fits somewhere; hideoutgacha comps compete | Galahad for Xuan Wu +0.18 (lead, dents Otherworld); Catherine nowhere clear; every new team -0.41 or worse; TW league led by Drake / Loki Otherworld | Published PvP comps are no shortcut at 30M; the TW meta moved to Otherworld |

## 2026-12-07 Round v21 planned: Kurumi's piercing

| Round | Hypothesis | Result | Learned |
|---|---|---|---|
| Pierce probe + 23 Green variants (user) | Pulls, taunts and pushes line enemies up for Zayins and raise Kurumi's output | Pending (`results/v21-pierce.txt`). Engine: Zayins hit everything within 0.55 of their line; baseline 1.9 hits per Zayin, 2.7 vs Otherworld | Measure the mechanism (hits per Zayin) next to the margin, so a unit that lines enemies up but costs elsewhere shows as such |

## 2026-12-07 Round v21 results, v22 planned

| Round | Hypothesis | Result | Learned |
|---|---|---|---|
| v21 pierce probe, 23 Green variants (768 battles) | Pullers, taunters and pushers line enemies up for Zayins | None raised hits per Zayin (most -0.1 to -0.4); Kurumi in the back-middle slot did (+0.21, margin +0.19); Venus for Chiron again +0.27 | Measuring the mechanism next to the margin killed a plausible idea cheaply; her own position matters more than teammates |
| v22 planned (revised 2026-12-08) | The live TW meta (20 user compositions) reorders our TW picture; TW refresh + Honoka + Red build screen + Green combos | Pending (`experiments/v22/README.md`) | TW field now built from the user's compositions (best variation per archetype); global Red uses Salome |

## 2026-12-08 Self-test and result labels

| Round | Hypothesis | Result | Learned |
|---|---|---|---|
| Pre-run checks (`sim/selftest.mjs`) and row provenance (`sim/provenance.mjs`) | Most past corrections (howlkin EffectLevel, mirror, Master-aura quality, dummy wyrm, Galahad on global, stale PC teams) were silent config or data problems a check could catch | Negative tests: a howlkin effect x6 at 30m fails 365 snapshot stats; the Blazing Dragon dummy fails 8 drills; Holy Grail added to Green is reported inert. Static check found Galahad in three old global folders and commons in every TW team packed by the tier (packer fixed) | Check the setup before spending a night on it; keep labels on every row so stale rows rerun instead of mixing |

## 2026-12-07 Faust early-damage drills

| Round | Hypothesis | Result | Learned |
|---|---|---|---|
| Krul stat probe (engine) | Krul copies Faust | NP Krul: ATK / PDEF / MDEF x1.30, HP / Pen / AS x1.00, snapshot at the 160 ms summon; Crit Damage copied | Faust's stats at 160 ms set Krul's for the fight |
| 24 single changes on Faust, offense drill, windows 3-30 s | The site build (Astrologer + Energy set) is best | Astrologer costs 13-29% early (its -20% skill damage hits the strike and Krul); Last Whisper + Eagle +27-40%; Crit Damage lines > ATK lines | The strike counts as Overdrive damage for Judgment |
| Combined builds + defense drill | Gains add up without a survival cost | Rune Mage / Elementalist + Last Whisper + Eagle +46-81% in the first 15 s; Faust's survival vs Red unchanged | Dropping the Energy set shifts Spimo's Overdrive timing: judge in battles |


## 2026-12-08 Round v22 results, round v23 part 1

| Round | Hypothesis | Result | Learned |
|---|---|---|---|
| v22 TW pool league, single changes, Red screen, Green combos, Overdrive orders (about 10,500 battles, user's PC) | The user's live TW compositions reorder our TW picture; Red and Green have untried improvements; Overdrive orders can be derived from simulations | The user's versions top almost every archetype; Claude's Reflect +0.31 with Drake for Ningrose, Otherworld +0.25 with Loki; Red only gains from Drain Aura (+0.15); Green back-middle + Ares +0.34; derived orders: TW Dark +0.32, global Blue Tohka +0.17 | Test the strongest versions; single-change hosts must come from the field picked by the league (`teams-tw-field/`) |
| v23 Honoka out of TW Blue / Dark (48 battles per variant) | The Gaia-Hypnos teams' strength comes from Honoka | Spimo for Honoka +0.20 in Blue, Venus +0.12; any healer about equal in Dark; Ningrose (our old Dark) -0.12 to -0.23 | It's the healer slot, not Honoka |
| v23 Arachne's Overdrive on and last vs off (TW Dark) | The v22 "off" verdict came from her place in the order, not from the Overdrive (user) | On and last +0.32, off +0.27, original second place -0.07 | Conditional free Overdrives belong last; test "last" before switching one off |

### 2026-12-08 (later): 80M tier, max paused, swap pool pruned
- User: max always times out, so pause it and add an 80M tier. `sim/tiers.json` 80m continues the 30M -> 55M step to the data caps (stellar title 64 / level 640, NP star 6, promotion 700, howlkins level 10). Smoke test (Gaia-Hypnos, Blue, Green, 1 seed): about 9 s per battle, 4 of 6 ended, Blue vs Gaia-Hypnos timed out both ways. Block K now runs 30m / 55m / 80m.
- User pruned 14 more powercrept units from the swap pool (Tyrfing, White Tiger, Pan Junbao, Orion, Medusa, Marylis, Jormungandr, Huginn & Muninn, Dvalin, Cleopatra, Brynhild, Arthur, Andvari, Anubis); older units only on request.

### 2026-12-08 overnight (user's PC): round v23 blocks T and K
- Hypothesis: Tohka (haste build) adds most where fights run long, as a secondary carry. Result: in TW the strong hosts gain +0.10-0.14 overall and +0.23-0.50 in their long fights; Tohka-built shells lose. Surprise: global Green Kurumi gains +0.27-0.34 in three different slots while Tohka deals only 9-13% of the damage. Lesson: her value there is support (blessings / survival), not damage; isolate it with a drill before building on it.
- Tiers: 4 seeds shrink the 2-seed 30M -> 55M swings; no team moves more than 0.25 across 30M / 55M / 80M. Lesson: 2-seed tier comparisons overstate shifts.

### 2026-12-08 round v24 (user's PC): Tohka in global Green
- Hypothesis (user): Tohka helps Green as utility (projectile blocking, cheat death), not damage. Result: confirmed by ablation: switching off her saves / talent L7 erases the gain, switching off projectile blocking halves it. The gain itself is about half the first estimate on fresh seeds (+0.14 to +0.24 over 12 seeds; Lilith slot best). The support build (Arcane + Greathammer) and support-leaning warrior subclasses don't beat her haste build.
- Lesson: a +0.3 lead from one 6-seed screen with 30 variants shrank to about +0.15 on fresh seeds; confirm before calling a finding. Ablation patches (both sides, base rerun under each) are a clean way to name a mechanism.

## 2026-12-08 Dvalin for Caesar in global Green (quick check)
- Hypothesis: round v18 had Dvalin +0.16 over Prometheus as Green's tank; she might beat Caesar too.
- Result: +0.25 vs +0.29 over 60 battles each (6 seeds, global field): no gain. She absorbs less damage than Caesar (29M vs 40M taken) and Kurumi deals a little less.
- Lesson: a 12-battle lead in an older team version doesn't transfer; Caesar stays.

## 2026-12-08 Round v25 (user's PC): TW pool league, global league with XW carry, Light and XW carry optimization
- Hypothesis: the 13 leads found against the TW field since round v22 shrink when re-measured together (winner's curse); Light and XW carry lose partly through setup errors (subclasses, Overdrive order, flex picks) that a screen can find.
- Result: 11 of 13 leads held (+0.22 on average vs +0.19 in their screens); candidate TW field written (Tohka in five of seven teams). XW carry joins the global field last (-0.63) and loses to everyone. Its screen found one lead past chance (Crusader on Azure Dragon +0.21; Artemis as flex +0.13 to +0.17); Overdrive order isn't a lever. Light's 51 subclass variants: nothing past chance.
- Lesson: leads that already passed a 48-battle screen are trustworthy; wide single-change screens of former meta teams mostly confirm the current setup. Their remaining gap needs multi-unit changes, not tuning.

## 2026-12-09 Round v26 planned (overnight)

| Round | Hypothesis | Result | Learned |
|---|---|---|---|
| Kurumi and Tohka at Red 1 (star 13, Divinity 0) vs Diamond on the global field; Kurumi star x support (weak / current / Venus / Tohka / Venus + Tohka); star-only drills; Tohka's saves and L7 at Red 1 | Red 1 costs a carry its star stats and star-19 talents; premium supports may outweigh that for Kurumi | Kurumi Red 1: Green -0.39 ±0.07 (Kurumi -35% damage, alive 76% -> 48%); Red 1 + Venus + Arachne + Tohka beats Diamond with Hitomi +0.42 ±0.07 (+0.32 without Tohka); good support halves Red 1's cost. Tohka Red 1: Blue -0.47 ±0.06; L7 cheat death 0.88 -> 0 per battle (saves unchanged) | The star is a bigger lever than any single support swap; for Tohka it is a breakpoint: talent L7 needs Diamond |

## 2026-12-10 Round v27 planned (overnight)

| Round | Hypothesis | Result | Learned |
|---|---|---|---|
| Blue Tohka vs global Green only: 20 unit swaps (Caesar for Azure Dragon dropped: illegal placement), 154 artifact options, 11 wyrmspell setups, 48 battles each | Sustain, interception, slows or defensive artifacts / wyrmspells stretch the fight past Tohka's ramp and turn the matchup | Blocks A-C done (2026-12-10, 9,072 battles). Base Blue -0.26 vs Green. Healers turn it: Venus for Ophelia +0.84 ±0.11 (88% wins), Hel for Ophelia +0.77, Hel for Scheherazade +0.61, Erato for Ophelia +0.46, Venus for Azure Dragon +0.41. Artifacts: Golden Fleece, Solomon's Ring, Dreamcatcher help in every variant they're in (means +0.24 to +0.31); Cupid's Arrow and Aladdin's Lamp hurt. Wyrmspells: nothing past chance. Block D (multi-change screen, 1,940 battles) ran afterwards: correlation 0.59 with A-C, five options off by more than noise (Hel for Scheherazade, Spimo, Caesar for Xuan Wu, Golden Fleece, Arcane Frenzy) because of interactions on its mostly weakened combinations. Follow-up (cloud, 48): Dreamcatcher + Golden Fleece + Solomon's Ring + Anka Rune for Damocles / Codex / Flame +0.67 ±0.12 (73% wins); at 55M / 80M +0.47 / +0.75 over the base (base -0.17 / -0.41: tiers alone don't favour Tohka) | Sustain decides this matchup, not slows or interception: Tohka alive at the end 25% -> 67-83%. Read wide artifact screens by averages over many variants, not by the top swap |

## 2026-12-10 Round v28 planned: Kotori's Ignite builds (overnight, before v27)

| Round | Hypothesis | Result | Learned |
|---|---|---|---|
| Kotori builds in the user's Otherworld (Kotori, Asmodeus, Faust, Spimo, Poseidon / Azure Dragon / Gullveig, Loki; 28 variants), Overdrive order (12), Kotori cross-faction in five global teams (15); 30M, global field, `sim/kotori_probe.mjs` (margin + rebirths, Flame Shrouds, Ignites, shred stacks, Martyr triggers) | Attack speed (Meow-Meow Fist, Attack Speed armor) + Martyr lands more Ignite and shred than the common Guardian + full HP build, and Martyr adds value on every rebirth (user) | Core builds run in the cloud (2026-12-10, 384 battles): no build beats the common one (user's -0.11 ±0.11; Fist + Martyr on HP armor +0.00); attack speed +8-11 Ignites per battle but shred only 4 -> 6 of 50 stacks per enemy; she survives less (alive 33% -> 15%); Martyr -0.04. Rest of the round (subclasses, relics, flex, cross-faction, Overdrive order) still queued, now on the user's chosen default (HP armor, Fist, Turtle, Martyr, Greathammer) | Count the mechanism next to the margin: a build can raise Ignites without moving the fight |

## 2026-12-10 Placement audit

| Round | Hypothesis | Result | Learned |
|---|---|---|---|
| Static audit of every team file that went into a battle (user: guardians front only, warriors not in back, priests / archers / mages not in front) | Some team files break the game's placement rules, which the engine doesn't enforce | 83 illegal files: 61 with a warrior in the back row (fine by the user's criterion), 9 squishies in front and 13 guardians out of front, all in old Red / Otherworld screens (v4, v5, v7, v8, v20) plus one planned v27 variant. Nothing in use is affected | The engine is no check on game rules; placement now enforced in `sim/scenario.mjs`. Rerun the TW field |

## 2026-12-10 Round v29 planned: Xuan Wu's survival in global Blue Tohka (overnight, first in the plan)

| Round | Hypothesis | Result | Learned |
|---|---|---|---|
| Xuan Wu's own build only, Blue Tohka vs global Green, 24 seeds = 48 battles each: 10 other guardian subclasses (she stays on Guardian), 36 gear options (armor, weapon, accessory, 2-piece sets, relics), 12 substat-line setups, 22 options in the defense aura's second sub-slot (team-wide); 80 variants, 3,840 battles; `experiments/v29/xw_report.py` (her time on the field, paired vs base) | She falls at 23 s (alive 19%), before Green's Caesar (25 s, 42%), while taking less damage. Defense in place of raw HP, or survival effects (Wild regen, Shield Heal), may keep her up longer; Guardian's 20%-of-current-HP ally shield may cost her | Done (3,840 battles; base reproduced v27's). Her survival is worth about +0.02 margin per second. Guardian stays (other subclasses mean -0.04). Gear swaps: nothing past chance (best Arcane set / Dwarven Axe +0.14 ±0.10). Lines: all help a little, PDef >> HP for her (12 PDef +5.1 s, 12 HP +0.6 s). Inlays: Vitality Aura for Drain +0.29 ±0.10 (her +10.6 s, Tohka alive 44%); shield auras +0.11 to +0.21; Drain itself about 0 | Her own build moves Blue vs Green by about 0.1 at most. Vitality's +9% Max HP lands in prop 320, a multiplier that is empty on most units, unlike gear HP% (302, 130% on her). Read start stats after the auras land (frame 4) |

## 2026-12-10 Vitality Aura: host or inlay? (cloud, follow-up to round v29)

| Round | Hypothesis | Result | Learned |
|---|---|---|---|
| Blue Tohka's defense aura: Reflect host + Vitality inlay vs Vitality host + Reflect or Drain inlay (Master Reduction in the other sub-slot); vs Green 48 battles each (same seeds as v29), vs the global field 40 each | Vitality as host (+30% Max HP instead of +9%) should beat the inlay, if Reflect's 22% matters less than HP | Vs Green all three +0.28 to +0.29 over the base; vs the field none beats Reflect + Drain (base +0.10, +0.11 / +0.09 / +0.01). Vitality versions gain vs Green and Dark, lose vs Red and XW carry (8 battles a cell) | Host vs inlay makes no difference; the extra HP is offset by the Reflect given up. Vitality is a Green-matchup choice so far, not a general upgrade |

## 2026-12-10 Inlays need a UR host; XW carry's defense aura (cloud)

| Round | Hypothesis | Result | Learned |
|---|---|---|---|
| User: only UR wyrmspells take inlays. Checked every team / variant file: XW carry (field, and all of round v25's XW screen), v27's Shield-host variant and the Vitality-host follow-up inlaid into non-UR auras. Six legal XW defense auras (UR host + Master Reduction + a shield aura) vs the global field, 40 battles each, paired with the old setup | The illegal extra inlays flattered XW carry | All legal versions -0.54 to -0.62 vs -0.63 old (+0.01 to +0.09, noise). Field file now Reflect + Master Reduction + Shield Heal. Vitality and Evasive Shield aren't on dtwiki (likely not live) | The engine doesn't enforce game rules on wyrmspells either; `sim/scenario.mjs` now refuses non-UR hosts. Check new auras against dtwiki before testing them |

## 2026-12-10 Xuan Wu's survival, combined; Blue's formation (cloud, follow-up to round v29)

| Round | Hypothesis | Result | Learned |
|---|---|---|---|
| Blue Tohka vs Green (72 battles, 24 on fresh seeds) and the global field (40): artifact loadout, Shield Resistance / Shield Heal inlay, Xuan Wu PDef + Crit Resist lines, stacked; then three formations; then the best formation on the current team | The realistic survival pieces add up; Tohka / Azure Dragon front vs middle (user) changes little | Pieces stack to +0.62 vs Green (+0.15 to +0.21 vs the field). Tohka to slot 4 + Azure Dragon to slot 0 on the current team +1.11 vs Green (98% wins, Kurumi 189M -> 79M), +0.19 vs the field; Tohka to slot 3 does nothing vs Green and -0.32 vs the field | Formation can outweigh every item and build change. The lane matters: Tohka behind the tank in Kurumi's firing lane. Test formations early for every team (warrior / projectile-blocker lanes) |

## 2026-12-10 Eye of Horus at 11; round v30 planned: Green vs the new Blue formation

| Round | Hypothesis | Result | Learned |
|---|---|---|---|
| User: Eye of Horus runs about 6 levels above other SSR artifacts (30M: 11). It only buffs middle-row heroes (dtwiki, engine). Blue rechecked at 11 (cloud): current / formation / formation + package vs Green and the field. Round v30 planned: 97 one-change Green variants (formation, units, Kurumi's kit, artifacts, inlay, Overdrive order) vs that Blue | The formation result might depend on the Eye of Horus level | Current Blue vs Green -0.26 -> -0.05 at level 11; formation +0.90 (48/48), formation + package +0.79; field +0.32 / +0.39 | The formation holds; Eye of Horus is a mid-row artifact, which my notes had as team-wide |


## 2026-12-10 Round v31 planned: the user's global Otherworld vs the optimized global field (overnight, after round v30)

| Round | Hypothesis | Result | Learned |
|---|---|---|---|
| The user's Otherworld (Kotori front; Asmodeus, Faust middle; Spimo, Poseidon or Gullveig, Loki back; Asmodeus's Overdrive first, Faust's and Poseidon's off; Poseidon's NP now off on global) vs the best measured version of each global team (`experiments/v31/field/`). Two multi-change screens (120 random combinations each: defense aura and inlays, roar, special, three artifact slots, Overdrive order, Loki / Faust / flex gear, Faust subclass, Kotori subclass and relic; 24 battles each, 5,808 battles) + both defaults at 8 seeds (192) | Gear and wyrm options are small and roughly independent on a fixed lineup, so the screen can rank them in one night; Crit Damage gear suits Loki and Faust (crit carries), and Sea God's Trident is wasted without red units | Queued | |

## 2026-12-10 Round v30 results so far (user's PC, blocks G, A-C, D partly) and a stack check (cloud)

| Round | Hypothesis | Result | Learned |
|---|---|---|---|
| Global Green Kurumi vs the new Blue Tohka (formation swap + package), 48 battles per variant: screen (96 combos), formation, units, Kurumi's kit, artifacts (74%); then 10 stacks of the leaders in the cloud on the same seeds | Green needs several changes at once to beat the new Blue | Base -0.79 (8% wins). Ares for Arachne +1.05, Caesar to slot 2 +0.96, Ares for Lilith +0.63; kit and artifacts within ±0.14. Stacks: Ares + Spimo +1.28 (to +0.50, 85% wins), Ares + Atanith +1.22; Ares + Caesar 2 only +0.70 | One unit (Ares) does most of it; Spimo only helps next to him (screen interaction, confirmed). Two big single changes can be the same effect (both give Kurumi ~15 s more): stack before believing the sum. The screen found the big lever and its pair, not the small effects (correlation 0.19 without Ares) |

## 2026-12-10 Round v30 complete (blocks D-F) and a second stack batch without Ares (cloud)

| Round | Hypothesis | Result | Learned |
|---|---|---|---|
| Artifacts, inlay and Overdrive order finished on the PC; 8 combinations of the non-Ares leads (Caesar to slot 2, Lilith's Overdrive first, Hitomi, Erato, Atanith) and Lilith first on the Ares leaders, same 24 seeds | Caesar's move can replace Ares if it gets the same healer partner | Artifacts / inlay / order: nothing past Lilith first (+0.35). Caesar 2 + Erato +1.38 (to +0.59, 90% wins), Caesar 2 + Atanith +1.19; Lilith first lowers every stack it joins | The win needs one "keep Kurumi up" change (Ares, or Caesar in the empty front slot) plus a healer; healers that do nothing alone pay on top of it. Gains that come from the same effect don't add |

## 2026-12-10 Rounds v31 and v28 block B results (user's PC); round v32 planned

| Round | Hypothesis | Result | Learned |
|---|---|---|---|
| v31: the user's global Otherworld vs the optimized global field, two multi-change screens (2,904 battles each) + anchor (192) | Gear and wyrm options are small and roughly independent on a fixed lineup; Crit Damage gear suits Loki and Faust; the Trident is wasted without red units | Poseidon version -0.50 (24% wins), Gullveig -0.64; beats only Dark, -0.98 vs the field's Otherworld. Settled: keep Summoning March (-0.27 if replaced), the Reflect host, Cupid's Arrow; Kotori's Overdrive not first. Leads +0.03-0.09 (Kotori Guardian, Faust AS / Haste armor, Loki Crit Damage / Attack armor, Dreamcatcher) | Options were small, as expected; the lineup is the gap. Loki Crit Damage armor is about +0.035 in both screens. Faust Elementalist and Loki Last Whisper + Seal flip sign between the screens: noise |
| v28 block B: Kotori in the front slot of five global teams (40 battles per variant) | Kotori is a cheap tank that fits any front line | Red (for Salome) +0.28 with the user's build; Blue / Green within noise; Dark -0.21, Otherworld -0.25 | She helps the team with the weakest tank only. Shred reaches 3-5 stacks per enemy, far below the 50 cap |
| v32: v31's leaders one change at a time on the v31 base, 8 seeds (18 files, 1,728 battles), written by the new `analysis/screen_confirm.py` | The screen's leaders hold up at about half their screen size (winner's curse) | Dreamcatcher +0.09, Faust Elementalist +0.06, Loki Crit Damage armor +0.05 (both versions), Faust AS armor +0.12 (Gullveig) / +0.02 (Poseidon); Kotori Guardian 0 (screen +0.09) | Confirmed: about half the leads hold at about half their size; the top lead was the one that vanished |

## 2026-12-10 Round v28 block B in detail; Kotori in Red on fresh seeds (cloud)

| Round | Hypothesis | Result | Learned |
|---|---|---|---|
| Per-unit and per-opponent breakdown of v28 block B (`experiments/v28/cross_report.py`); Red base / common / user's build on fresh seeds 4-11 (240 battles; cloud reproduced the PC's seed 0 exactly) | Kotori's +0.28 in Red holds on fresh seeds | +0.09 ±0.08 fresh (+0.15 ±0.07 over 12 seeds); the first seeds' defense-only gain was chance. She soaks 90M vs Salome's 35M and stretches fights 13 s, Red's damage +16% | Winner's curse again: a +0.28 lead out of 10 variants fell to a third. Her shred stays at ~5 of 50 stacks in every host |

## 2026-12-10 Round v33 (cloud): the user's optimized Otherworld and Lupin

| Round | Hypothesis | Result | Learned |
|---|---|---|---|
| v31's Poseidon-screen leaders together, then Lupin for Poseidon / Loki / Faust, 48 battles each; base, optimized and Lupin-for-Poseidon again on fresh seeds 4-7 | The leaders stack to about the screen's sum; Lupin (forecast) could replace the weakest damage dealer | Optimized -0.36 (+0.09 ±0.06 over base); Lupin for Poseidon -0.19, 44% wins, +0.19 ±0.09 over optimized on fresh seeds; Lupin for Loki -0.09, for Faust +0.02 | Screen leaders together kept less than half their summed estimate (winner's curse). The flex slot is the team's weak spot: Poseidon deals 4% of the damage |

## 2026-12-10 Round v34 planned: TW units for the user's Otherworld; Green Kurumi vs Dark in the user's account

| Round | Hypothesis | Result | Learned |
|---|---|---|---|
| v34 A: one-unit swaps of 8 TW units (Galahad, Drake, Hercules, D'Artagnan, Erato, Zeus, Catherine, Hera) and 3 global yardsticks (Salome, Urd, Venus) into each of the Lupin Otherworld's six slots, vs the global and the TW field (61 teams, 3,172 battles) | The flex and the support slots (Faust, the flex, Kotori) are where a TW unit helps; Loki and Spimo are hard to replace | Hera for Loki +0.42 (fresh +0.35), Hera for Asmodeus +0.25 (fresh +0.31) against the global field, about 0 against the TW field; Drake for Kotori and Hera for Faust vanished on fresh seeds; Spimo can't be replaced; Urd (yardstick) best overall | Wrong about the slots: Loki's and Asmodeus's slots are where a unit helps, not Faust's or Kotori's. A screen's +0.3 can be 0 on new battles (Drake) |
| v34 B: the user's account plans: Blue / Dark / Otherworld vs Green Kurumi (Pompey tank, no Caesar) / Blue / Otherworld with Artemis in Green or in Blue (11 teams, 1,672 battles) | Green Kurumi beats the user's Dark now, but Dark with Gaia and Hypnos catches up; Artemis is worth more in Green than in Blue | Green (+Poseidon) +0.65 over the user's Dark; Dark with Gaia + Hypnos +1.05 (0.40 over Green on the global field, even on the TW field); Artemis +0.39 in Blue vs +0.10 in Green | Half right: Gaia and Hypnos overtake Green, but Artemis is worth far more in Blue |

## 2026-12-11 Round v35 planned: the user's future teams against the TW field

| Round | Hypothesis | Result | Learned |
|---|---|---|---|
| v35: the user's Otherworld with Asmodeus's / Loki's NPs (new per-hero `npOut`), Hera for Loki, the user's Dark now and with Gaia + Hypnos, Green Kurumi and Blue, against the TW field (12 seeds) and the global field (8); the TW field's own league (8 seeds). About 2,960 battles, ~25 minutes | Loki's NP is the bigger of the two and brings the Otherworld near Hera's level; the Gaia + Hypnos Dark sits in the TW field's lower half | Global field: Asmodeus NP +0.21, Loki NP +0.23, both +0.38 (to +0.20, 66% wins) = Hera for Loki; TW field: all versions -0.75 to -0.81, NPs +0.04; Gaia + Hypnos Dark -0.65 vs TW (bottom, with Red). TW league: Blue +0.67 over Claude's Reflect +0.52 | The NPs are about equal, not Loki's bigger, and they add up. Against TW-strength teams the user's account is bottom-tier whatever NPs arrive. (Ran on the 2026-11-28 data; v36 reran the league and Hera leads on the new data.) |

## 2026-12-11 Site update (hideoutgacha redeploy) and round v36 planned: Tohka, Green and Hera on the new data

| Round | Hypothesis | Result | Learned |
|---|---|---|---|
| Site update: new engine and data diffed against the 2026-11-28 snapshot (`tools/diff_data.py`), sim brought up to date (PR #46); cloud first look: global league old vs new data (4 seeds), Blue Tohka vs Green with each change reverted (8 seeds) | Mostly new content; the live overrides may have arrived | All seven overrides arrived; Tohka, Lord, Hera, Xuan Wu, Hypnos, Hel changed; new howlkins / hero / NPs raised every unit's stats through the max preset until excluded. Blue Tohka +0.16 -> +0.04, Green +0.52 -> +0.67; Blue attacking Green 3/4 -> 0/4 wins; the barrier placement change the most consistent single cause (about 1 SE) | Diff the data on every redeploy: new account content leaks into every tier through the max preset, and unit changes ride along with "new content" updates |
| v36: global leagues (teams-global, v31 field, 12 seeds each, with same-seed old-data runs in the cloud), TW league (repeats v35's on the new data), Blue's slot-4 lead vs the field, Green's counters vs that Blue (24 seeds), the Hera Otherworld leads vs the v31 field. About 1,870 battles, ~18 minutes | The -40% shred makes Tohka's teams stronger overall, but the barrier change costs her against Green; Hera's cleanse strengthens Red and the Hera leads | Partly. Totals barely moved (global Blue -0.02, optimized field all within ±0.05; TW Blue -0.12, Green -0.12, Light +0.11, Red +0.09), but the slot-0 Blue lost to Green (-0.31 ±0.15; Tohka -25% damage there, barrier placement) and gained on XW (+0.23); the slot-4 Blue lead held at +0.51 vs the field (+0.41 over the field Blue, same on old data); Green's Caesar 2 + Atanith counter fell +0.40 -> +0.13; Hera's cleanse changed nothing measurable. The shred lands on ~2 enemies per battle | Read the matchup table, not just totals; a formation can switch a mechanic change on or off; same-seed old-data runs make an update measurable |

## 2026-12-12 Round v37 (cloud check): Xuan Wu's tankiest relic

| Round | Hypothesis | Result | Learned |
|---|---|---|---|
| v37: Xuan Wu on each of the 12 generic relics in the user's Blue Tohka vs `teams-global`, 30M (720 battles at 6 seeds, the base and top four to 18 seeds; 1,320 in all) | A defensive relic (Greatshield's Damage Reduction or Greatsword's growing armor) beats the site's Dwarven Codex | Dwarven Warhammer is tankiest (Block +400: -10.9% damage taken per second, +1.9 s ±1.0 alive, +7.5 s ±3.8 against Otherworld), Elven Greatshield close (-10.7%, +1.4 s), Greatsword third (-6.8%); the team's margin doesn't move with any of them (±0.04) | The Warhammer is what the user's team already runs (set under `np` in the team files; Claude misread it as the Codex on 2026-12-12). Xuan Wu dies almost only against Otherworld; damage taken per second alive is a better tankiness measure than time alive when the unit usually survives |

## 2026-12-12 Round v38 (cloud check): Green Kurumi for the Dark with a Red 1 Kurumi, green vs dark wyrm

| Round | Hypothesis | Result | Learned |
|---|---|---|---|
| v38: the user's Green Kurumi alternative (Pompey, Lilith, Arachne, Poseidon, Kurumi, Chiron) with Kurumi Red 1 on the jade and on the shadowbane wyrm, plus Diamond Kurumi and the user's Dark as references, vs `teams-global`, 30M, 12 seeds (576 battles) | A Red 1 Kurumi still beats the Dark; the wyrm matters through Wild Advance | Red 1 jade -0.33, +0.24 ±0.06 over the Dark (Diamond would be +0.61); Red 1 costs 0.38; on the dark wyrm -0.52, only +0.04 over the Dark: jade is worth +0.19 ±0.05 (Kurumi 73M vs 45M per battle) | Keep Green on its own wyrm; a Red 1 Kurumi Green is a modest upgrade over the Dark, mostly against Red, Dark and Green |

## 2026-12-12 Round v39 planned: TW swaps for the user's Dark; loadout screens for the Dark and the Otherworld

| Round | Hypothesis | Result | Learned |
|---|---|---|---|
| v39 A: one-unit swaps of TW units (Gaia, Hypnos, Galahad, Drake, Hercules, D'Artagnan, Erato, Zeus, Catherine, Hera, Urd) into the user's Dark today and with Gaia + Hypnos, vs the global and TW fields, 2 seeds (111 teams, 5,772 battles) | Gaia is the bigger of the two planned upgrades; Hera or Urd may beat both | Gaia for Pompey +0.54, Hypnos for Atanith +0.27 (global); with both in, only Crassus's slot gains (Urd +0.23, Catherine +0.20, Drake +0.16); nothing moves today's Dark against the TW field | Gaia yes; Hera no (she helps the Otherworld, not the Dark). The replaceable slot is Crassus's, not the support slots |
| v39 B / C: multi-change screens (121 teams each, 2,904 battles each, global field) of the user's Dark (defense aura, roar, special, Overdrive order, 9 artifact slots) and Otherworld (9 artifact slots); each unused artifact offered in one same-size slot | The Dark's loadout, tuned for the field Dark's other units, has a few clear swaps; the Otherworld's is close to right | Both close to right: Dark leads +0.04-0.06, Otherworld Sage's Stone for Zeus's Thunder +0.07; keep Codex, Dreamcatcher, Sealed Magic Bottle; Pompey / Poseidon not first | Wrong about the Dark: its borrowed loadout already suits these units. Each unused artifact in one slot kept the design clean |

## 2026-12-12 Round v40 planned: fresh seeds for round v39's leads

| Round | Hypothesis | Result | Learned |
|---|---|---|---|
| v40: Dark loadout leads one at a time + together, Otherworld Sage's Stone / Dagda's Cauldron for Zeus's Thunder (8 seeds, global field); Gaia for Pompey, Hypnos for Atanith, and Urd / Drake / Catherine / D'Artagnan for Crassus in the Gaia + Hypnos Dark (seeds 2-5 fresh, both fields); both Dark bases with Poseidon's NP out. About 2,420 battles, ~20 minutes | The loadout leads hold at about half size; Gaia's lead holds; the Crassus-slot swaps shrink (winner's curse on noisy 2-seed numbers) | Queued | |

## 2026-12-12 Round v41 planned: the user's Dark and Otherworld, four questions; Crassus's and Lilith's NPs off on global

| Round | Hypothesis | Result | Learned |
|---|---|---|---|
| v41: Dark roar x special (64 teams), Otherworld TW swaps not tested before (58), Crassus's slot (12), gear / substat / relic / subclass screens for both teams (241 + 241); about 18,140 battles, ~2.5 hours. Global sides now run without Crassus's and Lilith's NPs (user: TW-only) | Mana Roar suits a 99%-magic team; Crassus in the back row gains from the Holy Grail and safety; Arachne's subclass (Astrologer, -20% skill damage) is the biggest build fix; crit lines matter most for the magic carries | Queued | |

## 2026-12-13 Rounds v40 and v41 results; round v42 planned

| Round | Hypothesis | Result | Learned |
|---|---|---|---|
| v40: fresh seeds (2-5) for round v39's Dark swaps; loadout leads one at a time (8 seeds); Crassus's and Lilith's NPs now off on global (2,424 battles, 16 min on the PC) | v39's leads hold | Today's Dark −0.80 (4% wins; −0.70 with the two NPs). Gaia for Pompey +0.29 (+19 pts), Hypnos for Atanith +0.17 (+10), Poseidon's NP +0.15: confirmed. Gaia + Hypnos Dark: Drake +0.33, Urd +0.26 for Crassus confirmed on both fields; D'Artagnan, Catherine unclear. Loadout leads gone except Sage's Stone for Solomon's Ring (+0.10, unclear); OW Sage's Stone for Zeus −0.08 | unit swaps held; artifact leads of 0.04-0.07 were mostly chance (winner's curse) |
| v41: roar x special (64), OW TW swaps (58, 2 seeds), Crassus's slot (12), gear screens of today's Dark and the Lupin OW (241 + 241) (18,136 battles, 1 h 49 min) | other wyrmspells, a back-row Crassus or better gear help | Keep Punishing Roar + Ultimate Punishment (best in the Gaia + Hypnos Dark). No Crassus move helps. Gaia in the Lupin OW +0.63 to +0.79 (+38 to +42 pts) in any of four slots; Hypnos for Loki +0.39; with Hera, Urd for Asmodeus +0.48, Catherine for Asmodeus +0.31 (leads). Gear: every option within ~±5 pts; leads Spimo Attack Speed substats +0.08, Loki ATK / AS / Haste substats ~+0.045, Crassus Grand Archmage / Rune Mage +0.035 | Gaia's value is survival (the whole OW lives about twice as long), larger in the OW than in the Dark; gear is small next to units; a team losing 96% squeezes a screen |
| v42 planned: fresh seeds (2-7) for the OW swap leads; Gaia account plans; OW gear confirmations; drills; gear screen of the Gaia + Hypnos Dark; added 2026-12-13: Kotori on Lionheart Knight vs Martyr / Guardian, every Dark-only roar x special (20) in both Dark versions, Crassus-position drills (~11,200 battles + 2,640 drills, ~2 h) | | | |
| cloud probe 2026-12-13: Crassus slot 3 vs back row, offense drill, Gaia + Hypnos Dark, 12 seeds, 45 s | the Holy Grail's back-row discount should make a back-row Crassus better | in slot 6 he casts 7.4 Overdrives instead of 6.8 (the discount works) but deals 69M instead of 98M; slots 7 / 8 (other lanes) 49M / 30M; the units moved forward lose their own discount or damage (Lilith 251M -> 208M) | the discount is real but small next to what the middle row gives him (Eye of Horus is middle-row only); 60-seed drills in v42 H separate the two |
| v42 run 2026-12-14 on the PC (~11,200 battles + 2,640 drills, ~2 h 10 min) | the OW swap leads hold; Gaia is worth more in the OW than in the Dark; substat leads hold | swap leads held at about 4/5 of their 2-seed size (Gaia +31 to +35 pts global, Urd for Asmodeus +24 / +15); Gaia goes to the Dark (Plan B -16 pts global); Loki ATK and Spimo AS lines worth doing (drills); Kotori keeps Martyr; keep Punishing + Ultimate Punishment; Crassus stays in slot 3 | report `reports/v42.md` |

## 2026-12-14 Hypnos in Blue Tohka (cloud check)

| Round | Hypothesis | Result | Learned |
|---|---|---|---|
| Hypnos for Scheherazade / Ophelia in the user's Blue (`experiments/blue-hypnos/`, 288 battles, global + TW, 4 seeds) | Hypnos (Arcane Wisdom, healer) can replace a priest | for Scheherazade +8 / +20 pts, for Ophelia +0 / +27 (global / TW), confirmed | Hypnos helps Blue most on TW; account trade-off with the Dark open |

## 2026-12-14 Wyrmbone Ruins in the simulator; round v43 (cloud check): first look at the user's account plans

| Round | Hypothesis | Result | Learned |
|---|---|---|---|
| Ruins match path: `sim/scenario.mjs` mode `ruins`, `sim/ruins.mjs`, shard preload, PvE provenance label; checked against the site's engine in the page (12 fights) | the page's PvE run message works headless | identical to the site to the frame; ruins = copy type 10 (CP formula 902), 120 s, time-out = loss; the enemy wyrm must be killed | the CP scaling is a data formula (UniversalFunction 902), ×0.5-×2; past floor 2000 the wall is enemy HP |
| v43: the user's teams (Dark, Blue Tohka with Artemis / Poseidon / Atanith / Crassus, Green Kurumi Red 1 with Poseidon / Artemis, Otherworld with Gullveig) on every battle of floors 1800-2500 (every 50), 2002-2040 (every 2) at 30M; 2000-2120 (every 5) at 55M and 80M; 2 seeds; 3,480 fights, ~75 min in the cloud | Green goes deeper than the Dark; Artemis matters more in one of the two | Green plans clear through ~2002 (stall 2004), the Dark plan already fails 1800 / 1950; Artemis placement makes no difference found; the Otherworld is the limiting team; 55M ~2005-2009, 80M ~2019 (2020 a gate, 2025-2045 clear) | Blue loses to the clock, Green and the Dark get wiped; floors differ (2020 harder than 2025), so the frontier isn't smooth. Report: `reports/v43.md` |
| v43 follow-up (cloud): floors 1500-1800 every 10 (Blue Artemis, Dark, Otherworld, Green Poseidon), floors around 1800 and 1950 every floor (Dark, Otherworld), floor 1800 at 16 seeds | plan A's limit is near 1800 | every battle of 1500-1790 won; 1800 is a one-floor spike: Dark 0/6 at 2 seeds but 9/16 on battle 2 at 16, plan A 42% per attempt; 1944-1956 already patchy for the Dark and Otherworld | judge frontiers on 8+ seeds; spike floors exist (1800 at 30M, 2020 at 80M) |
| v44 (planned): ruins frontier per plan on the PC, 30M, 8 seeds: floors 1940-2012 every floor for six teams, 1805-1935 every 5 for plan A; ~12,460 fights, ~2 h 45 min (guessed ~75 a minute) | the plans' real frontiers with retries counted | first floor not cleared: A 1985, B 2003, C2 2001; Green for the Dark about +18 floors and half the attempts; Artemis in Blue by a hair; the Otherworld limits B, the Dark limits A | 8 tries per battle settle frontiers; per-floor enemy lineups make the assignment matter. Report `reports/v44.md` |
| Lilith in Crit Resist armor (cloud check, 2026-12-15): Dark, Green Poseidon, Green Artemis on round v44's contested battles of floors 1980-2005, 2 seeds, paired with v44 | extra Crit Resist keeps Lilith alive longer | Dark -26 pts (±6), Greens no effect (±7) | Lilith in the Dark isn't dying (alive ~99 s); the 20 Haste she gives up is damage. Report `reports/lilith-cr.md` |

## 2026-12-15 Godking Clash 1v1 in the simulator

| Round | Hypothesis | Result | Learned |
|---|---|---|---|
| Godking match path: `sim/scenario.mjs` mode `godking`, `sim/godking.mjs` (grid, both ways), engine hook for PvP on other copies with a replay context (`addition`), own provenance label; self-test section | Godking Clash is the `OneToOneArena` ladder or a PvP 1v1 | It is copy type 16 (`arenaking`, "WorkOnOnePvP"): copies 21 / 22 (60 / 120 s), one slot, no wyrm, queue of heroes fighting one at a time, time-out by live heroes then HP %, CP formula 901. `OneToOneArena*` is a separate mode (copy types 17 / 42, staged NPC ladder: the Colosseum). Arena and ruins rows unchanged (env 788f90ecb393; floor 1500 rows identical). Full self-test passes | the engine's replay builder names every mode it knows (`gG` msgId map), a quick way to map game modes to copy types; the arena is copy 10 = CopyModel 5 (type 4), not model 10 |

## 2026-12-15 Round v46 planned: Godking Clash 1v1 tier list

| Round | Hypothesis | Result | Learned |
|---|---|---|---|
| v46: every global unit (98) against every other in Godking 1v1, both ways, 2 seeds, 30m, site builds, equal CP, copy 22; wild theme with and without NPs, then the other five themes (~125,500 fights, PC; pace guessed ~1,500 a minute) | 1v1 favours units with a strong opener or untargetable / sustain phases (Artemis's Darkmoon, Urd, Kurumi); pure supports and healers sink; themes move their own faction | Queued (cloud pilot of 16 units: Urd 97%, Kurumi 92%, Tohka 78%, Venus 0%; Artemis kills ~30 of 97 units in ~7 s before they can target her) | |
| v46 revised (user): two spots per NP owner (with / without, any server), 145 spots, every theme (41,760 fights a theme, ~250,000 in all, ~2.6 h at the measured ~1,500 a minute; wild reuses ~25,000 from the first plan). Cloud check: Athena / Ares / Asmodeus / Crassus / Poseidon with NPs vs the field: Ares 91%, Athena 74%, Asmodeus 74%, Poseidon 64%, Crassus 53% | the NPs of the units the community rates highest carry them | Queued | dtwiki's NP tags are not a source (user); Athena's and Ares's NPs were seen in global Vault stores |
| v46 final (user): every unit in the data (106, TW-only added), 153 entries (47 NP owners with / without), six themes, 46,512 fights a theme, 304,944 rows; Godking lines on 2 workers | as above | S: Kurumi 98, Loki (NP) 98, Urd 97, Aibell 96, Himiko (NP) 95, Hercules 94, Gaia 94; healers last; themes move units at most 11 points; NP-dependent Morgana +49, Catherine +42, Thor +33 (`reports/v46.md`) | Pace: ~800 Godking fights a minute on 2 workers (~47 min a theme incl. an ~8 min done-check), ~510 on 1 |
| v46 theme labels (user spotted elemental units gaining in "wild") | the runs were labelled in faction order | Measured per-faction shift: season 1 sanctum +1.3, 2 elemental +2.0, 3 arcane +0.9, 4 wild +1.0, 5 otherworld +0.6, 6 illusion +0.6; current wild = season 4; files renamed; averages unchanged | Theme names aren't in the data: label themes by what they measurably favour, not by id order |


## 2026-12-15 Kurumi's gear (cloud check)

| Round | Hypothesis | Result | Learned |
|---|---|---|---|
| cloud check 2026-12-15: Kurumi's gear on the user's Green (Red 1, Atanith), 17 one-change variants, 864 battles (4 seeds) + 288 drills (16 seeds), 33 min | Crit armor is wasted at the Crit cap | Attack armor +10% her damage, ATK lines +12% (+12 pts in battles); Last Whisper + Eagle best; Bow = Greatsword; Scout = Sharpshooter | battles can't rank gear at 4 seeds; drills do, and the cap explains the Crit results |

## 2026-12-15 Round v48 planned: Haste for Kurumi

| Round | Hypothesis | Result | Learned |
|---|---|---|---|
| v48 (planned): the user's Green, 7 one-change Kurumi variants (Haste ladder 150-200, Attack armor, Attack armor + ATK lines) at Red 1 and Diamond 1, global, 8 fresh seeds, 1,344 battles, ~7 min with "overnight.cmd full" (~65 min on one core) | Haste is worth little for Kurumi (cloud check: noise in battles; drills mislead); Diamond is worth about +30 pts | | |
| v48 run 2026-12-15 on the PC: 672 battles (4 seeds, not 8: `--first-seed N` runs seeds N..seeds-1) | as planned | extra Haste no effect (-0.13 to +0.04); no Eagle -0.19 / -0.10 (lead); Diamond Attack armor +30% Kurumi damage; Diamond over Red 1 +8 pts (±12) | Haste isn't worth building on Kurumi; `--seeds` is the last seed + 1, not a count, when `--first-seed` is set |

## 2026-12-15 Round v47: wyrmspells for the user's teams

| Round | Hypothesis | Result | Learned |
|---|---|---|---|
| v47: wyrmspells for the user's teams, 30M: Green slot 2 (Drain / Physical Resistance / Magic Block for Reflect) and slot 3 (Furious / Cleansing Roar), 16 seeds global + 12 TW; one-change screens of the Dark (slot 2), Otherworld and Blue (slot 2 and every faction roar / special), 6 seeds global; 4,644 battles (shared the PC with round v46) | Reflect and Invigorating Roar are Green's best (never tested on this lineup); the other teams' picks hold | Every current pick holds: Green Drain −5, other auras −6/−7, roars −1/−2; Otherworld roars inert, other specials −11 to −17; Blue Drain +7 / Arcane Frenzy +7 unclear. Dragonmight fires 0.5-0.8 times a fight outside Blue (the wyrm's own energy), ~5 in Blue | Roars only matter for a wyrm that gets to cast; Reflect as host is worth more than in a sub-slot |

## 2026-12-15 Round v49 planned: Blue Tohka wyrmspells, slots 3 and 4

| Round | Hypothesis | Result | Learned |
|---|---|---|---|
| v49 (planned): the user's Blue, every Arcane roar x special (3 x 4 = 12 files) vs the optimized global field, fresh seeds 6-17, 1,440 battles (~2 h on one core, ~12 min "full"); plus round v48's Kurumi files on seeds 8-11 (672, ~35 min) | Blue's wyrm casts ~5 times a fight, so slots 3-4 can matter; round v47's one-change leads (Arcane Frenzy +7, Arcane Legacy +5, ±10) may hold or may need a different roar with them | No pair clearly best (68-76% wins); every alternative special next to Aether Roar +4 to +6 pts over Efficiency Mastery across v47 + v49 (lead, t 1.4-2.0). v48 seeds 8-11: Diamond Attack armor +20% Kurumi damage, +3 pts; Diamond over Red 1 +16 pts | Blue's roar / special are worth a few points at most; 4-seed leads shrink with more seeds (v48 Attack armor +6 -> +3, +30% -> +20%) |

## 2026-12-15 Round v50 planned: artifacts for the user's Green Kurumi (Kurumi Diamond)

| Round | Hypothesis | Result | Learned |
|---|---|---|---|
| v50 (planned; first pushed as a second "v49", PR #74, closed): multi-change artifact screen of the user's Green (Pompey, Lilith, Arachne, Poseidon Overdrive off, Kurumi Diamond 1, Atanith; jade), 120 combinations + base, each unused artifact in one same-size slot (Trident, Damocles; Holy Grail, Anubis, Trader's Scepter, Heimdall, Solomon, Midas, Zeus, Aladdin, Flame; Bottle, Sun God's Cloak, Codex, Anka Rune), 2 seeds vs `teams-global` (2,904) and `teams-tw-field` (3,388); ~5.2 h on one core at ~20 a minute (~2 h 10 min at v48's ~49), ~45 min with "overnight.cmd full" | The current loadout is close to right (Dreamcatcher, Sage's Stone, Cupid's Arrow and Golden Fleece carried Green in rounds v16 / v30); Sealed Magic Bottle (+0.05 in round v17) and Solomon's Ring (energy denial) are the likeliest gains; Aladdin's Lamp and Flame of Olympus (inert in Green) won't help | | |

## 2026-12-15 Round v51 planned: a new Otherworld with Gaia

| Round | Hypothesis | Result | Learned |
|---|---|---|---|
| v51 (planned): Gaia 0, Kotori 1 (Martyr), Asmodeus 3 (NP), Spimo 6, flex, Loki 8 (NP); flex Poseidon (NP) / Faust / Gullveig / Drake + Lupin reference, 6 seeds global + TW (780); per flex a one-change screen of Overdrive order, positions and 10 artifact swaps, 2 seeds (4,992); ~3 h 50 min on one core, ~45 min "full" | Round v42's Gaia-for-Faust Otherworld (+35 pts global) gains again from the Asmodeus / Loki NPs; the flex decides the TW result (Drake strong in the Dark, round v40) | | |

## 2026-12-16 Round v50 results: artifacts for the user's Green Kurumi (Kurumi Diamond)

| Round | Hypothesis | Result | Learned |
|---|---|---|---|
| v50 (PC, 6,292 battles; global ~47 min, TW ~76 min on one core) | Current loadout close to right; Sealed Magic Bottle and Solomon's Ring likeliest gains; Aladdin's Lamp and Flame won't help | Nothing beat the loadout on both fields. Leads: Midas's Hand for Golden Fleece +4 (±4) global, Anka Rune for Orpheus +3 (±3) global, Bottle for Cupid's Arrow +3 (±1) TW. Solomon's Ring +1 (no effect). Trident / Damocles for Spear / Dreamcatcher -4 global, -2 TW; Holy Grail / Anubis for Dagda -3 TW. Aladdin / Flame no effect | Keep the loadout; confirm the three leads on fresh seeds. One-core pace is ~45-62 a minute for Green's fights, 2-3x the assumed 20. Report `reports/v50.md` |

## 2026-12-18 Round v54 planned: Vivian in the user's Blue Tohka

| Round | Hypothesis | Result | Learned |
|---|---|---|---|
| v54 (planned): Vivian for Scheherazade or Ophelia (latching Tohka) or latched onto Xuan Wu, each on nymph and 4 heavenglow roar x special pairs; 20 files vs global + TW, seeds 0-5, 3,120 battles (~1 h 55 min one core) | Vivian's shield and ATK share on Tohka beat a healer / support; the Sanctum wyrm suits a sanctum-heavy lineup | | Latch rule checked first: highest-ATK ally in her lane at 40 ms (Tohka in lane 1) |

## 2026-12-18 Round v55 planned: slot 2 for keeping the wyrm alive

| Round | Hypothesis | Result | Learned |
|---|---|---|---|
| v55 (planned): the user's Green (Kurumi Diamond) and Blue Tohka, defense host Reflect vs Physical Resistance (Crit Resist +340, PDef +34%) / Magic Block / Drain, with Reflect inlaid or with the same inlays as base, plus a Crit Resist inlay; equal power and enemies 1.3x; seeds 0-5, global + TW, 4,368 battles (~1 h 25 min one core) | Physical Resistance keeps the wyrm alive longer (round v47: early deaths halved at equal power) but Reflect still wins more; the gap may favour protection | | |


## 2026-12-18 Round v56 planned: how much the collected relics move battles

| Round | Hypothesis | Result | Learned |
|---|---|---|---|
| v56 (planned): the 6 global teams with no relics vs the best relic in all 9 slots at low (grade 1, star 0: ~+2% stats), mid (grade 5, star 3: ~+5-9%) and high (grade 10, star 7: ~+13-25%), through `account.patch.Rooms`; vs the global field with mirror; seeds 0-1 cloud (576), 2-5 PC (1,152, ~20-35 min one core) | Low relics change little; high relics are worth a clear win-rate gain, like a stat upgrade of that size | | |

## 2026-12-18 Round v52 planned: Godking Clash 1v1 at Red 1

| Round | Hypothesis | Result | Learned |
|---|---|---|---|
| v52: every v46 entry (153) as a Red 1 copy (star 13, Divinity 0) against the 153 Diamond entries, both ways, 2 seeds, Red 1 at 9M CP vs Diamond 10M (about 10% less, user), no season theme (user); Diamond baseline without season 46,512 fights + Red 1 93,636, ~3 h on 2 workers | Most units lose a similar amount at Red 1; units whose kit sits in the star-19 talent or Divinity (or the NP's Red 6 / Divinity 3 parts) lose much more | Average -22 pts (20%+ entries); with NP -30, without -19, no NP -16; ▼▼ Aibell -70, Morgana / Jing / Helveil / Poseidon / Thor / Ningrose / Himiko (NP), Loki (NP) 98 -> 78; Urd unaffected (`reports/v52.md`) | Win-rate points squeeze near 0 / 100%: rank drops on the Elo scale. Pace ~780 Godking fights a minute on 2 workers |

## 2026-12-20 Round v57 (cloud): Thorns of Rejection on Pompey and Kotori

| Round | Hypothesis | Result | Learned |
|---|---|---|---|
| v57 (cloud, 936 battles): Thorns (PDef +24%, Reflect +8 = prop 711, the Reflect Aura's prop) for the tank's accessory in the user's Dark and Green (Pompey) and current Otherworld (Kotori), global + TW, seeds 0-5 | A tank that soaks a lot gains from 30% reflect more than from its accessory | Pompey: no effect (Dark +0 ±0, Green +1 ±10 global; TW +0). Kotori: global +6 pts (±8), unclear, alive 18% -> 31%, 17% less damage taken; TW +0 (±3) | Thorns' "Counter Damage" is reflect and stacks with the aura; the extra 8% on one unit is small next to the HP the old accessory gave. Report `reports/v57.md` |

## 2026-12-20 Round v58 (cloud): more Thorns of Rejection (Kotori fresh seeds, Gaia)

| Round | Hypothesis | Result | Learned |
|---|---|---|---|
| v58 (cloud, 1,392 battles): Kotori's Thorns in the current Otherworld on fresh seeds (6-17 global, 6-11 TW); Thorns on Gaia / Kotori / both in the proposed Otherworld and on Gaia in the Gaia + Hypnos Dark, seeds 0-5, global + TW | Round v57's Kotori lead (+6 ±8) holds; Gaia, the tank that soaks most, gains too | Kotori fresh: +3 (±5) global, +1 (±4) TW, no effect; her healing -11% (the Turtle's HP feeds the Greathammer). Gaia: proposed Otherworld TW -10 (±6), lead (worse); Gaia + Hypnos Dark TW -5 (±8), unclear | Thorns on Gaia breaks the Arcane set (Overdrive cost -1 lost). 8% more reflect on one tank doesn't beat a set or HP accessory on any of the user's tanks. Report `reports/v58.md` |

## 2026-12-28 Round v59 (cloud): Kotori's knockback by formation, Haste on her

| Round | Hypothesis | Result | Learned |
|---|---|---|---|
| v59 (cloud, 2,636 battles): Kotori's Rondo knockback counted per battle by formation (solo front, Asmodeus / Gaia beside her, other slots) and by Haste, with knockback ablations; global + TW, screen seeds 0-1, fresh 2-9 global / 2-5 TW | Solo front pulls more enemies into the knockback, more Haste means more of them, and both win fights | No formation beat solo front on knockbacks; Haste gear +0.03 a battle (±0.73), -1 pts (±8); without any knockback +5 pts (±9). Slot 2 +18 pts (±9) global, confirmed, TW -4 (±5) | Count the effect and ablate it before optimizing for it: the knockback isn't worth wins here, and the gain found (slot 2) has another source. First Rondo has a Haste breakpoint at ~208-217 (she has 160). Report `reports/v59.md` |

## 2027-01-02 Round v60 (cloud screen, PC confirmation planned): EX Noble Phantasms compared

| Round | Hypothesis | Result | Learned |
|---|---|---|---|
| v60 (cloud, 3,399 battles): each of the 8 EX NPs on its owner vs the generic relic (shared team + own team), and its effects on Artemis / Gaia / Urd / Hypnos | EX NPs differ a lot, and part of each works without the owner's kit | Owner: Athena +10 pts (±10), Loki +7 (±8), Thor +6 (±11), Venus +4 (±5) lead; Poseidon only in Red; Ares / Hades / Apollo nothing measurable. Alone: Thor and Loki most, Venus healing, Poseidon exactly 0 | An NP's effects only load on its owner: check that a changed item changes battles before reading its effect. Fresh seeds on the PC: seeds 1-8 (owner), 3-8 (effects). Report `reports/v60.md` |
