# Round v47 (planned 2026-12-15): wyrmspells for the user's teams

User (2026-12-15): test alternative Green wyrmspells for slots 2-4, mainly Drain vs Reflect in slot 2 and the slot-3
options (Wild Advance is trusted for slot 4); quick wyrmspell checks for the other teams too.

Rules used: slots 3 and 4 take only the wyrm's own faction wyrmspells (user, 2026-12-13); slot 2 tries the UR Refuge
auras that are in the live game (Drain, Physical Resistance, Magic Block). A defense aura other than Reflect hosts
Master Damage Reduction + Reflect in its two 30M sub-slots (the tier's Reflect hosts Master Reduction + Drain), so the
swap is "which one is the host". SSR wyrmspells run at their top quality (SSR). One change per team file, except
Green's Drain x roar pairs. Generator: `python3 -I experiments/v47/make.py`.

| Block | Team (base file) | Variants | Field | Seeds | Battles |
|---|---|---|---|---|---|
| A | Green (`base/green-user.json`: Pompey 1, Lilith 3, Arachne 4, Poseidon 6 Overdrive off, Kurumi 7 Red 1, Atanith 8; jade, Agility / Reflect / Invigorating Roar / Wild Advance) | Drain, Physical Resistance, Magic Block; Furious Roar (UR), Cleansing Roar (SSR); Drain + each roar | global | 16 | 1,536 |
| A | same | same | TW | 12 | 1,344 |
| B | Dark (`v39/base/dark39-user.json`; Punishing Roar + Ultimate Punishment) | Drain, Physical Resistance, Magic Block (roars x specials: round v42) | global | 6 | 288 |
| C | Otherworld, Lupin version (`v39/base/ow39-lupin.json`; Soulguard Roar + Summoning March) | 3 auras; Reincarnation (UR), Boneclad, Soulbound, Soul Siphon Roar; Graveyard Guardian (UR), Whisper of the Deathless, Shieldborn Rebirth, Wither, Deathrattle Resonance | global | 6 | 936 |
| D | Blue Tohka (`v34/accounts/acct-blue--base.json`; Aether Roar + Efficiency Mastery) | 3 auras; Arcane Roar (UR), Blessed Roar; Arcane Frenzy, Arcane Blessing (UR), Arcane Legacy | global | 6 | 648 |

About 4,750 battles, ~35 min on the PC (pace in the overnight-plan block).

Not tested: Green slot 4 (Wild Advance trusted, user); other-faction roars / specials; Green slot 1 (Agility Aura);
different inlays; combinations for Dark / Otherworld / Blue beyond one change. Blocks B-D are 6-seed screens: a lead
there needs fresh seeds (`--first-seed 6`) before it changes a build.

Read-out: `python3 -I analysis/paired.py results/v47-green-global.jsonl --units` (and TW, Dark, OW, Blue the same way).
