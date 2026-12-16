# Round v50 (planned 2026-12-15): artifacts for the user's Green Kurumi, Kurumi at Diamond (30M)

User request (2026-12-15): tests for Green Kurumi's best artifact setup, against both the TW and the global field,
with his variation of the Kurumi team and Kurumi at Diamond: Pompey, Lilith, Arachne, Atanith, Poseidon, Kurumi.

Design: a multi-change screen (`make.py` -> `analysis/screen_design.py`), the method CLAUDE.md names for small, roughly
independent changes such as artifacts. Every unused artifact is offered in one slot of the same size, so every option
reads "this artifact instead of that one" and no combination holds an artifact twice (as round v39). Screen effects
are leads; the leaders get a one-change confirmation on fresh seeds next round (`analysis/screen_confirm.py`), since
round v40 found that artifact leads of 0.04-0.07 from a 2-seed screen were mostly chance.

## Team

`base/green-d50.json` = round v48's `d48--base`: Pompey 1, Lilith 3, Arachne 4, Poseidon 6 (Overdrive off), Kurumi 7
(Diamond 1: star 19, Divinity 1), Atanith 8. Overdrive order Kurumi, Lilith, Atanith, Pompey, Arachne (round v45
follow-up). Jade: Agility Aura, Reflect Aura, Invigorating Roar, Wild Advance (kept in round v47). Kurumi on her
best-known build (`docs/builds.md`: Sharpshooter, Crit armor, Last Whisper + Eagle Warrior Portrait, Star Crystal Bow;
Attack armor and ATK lines are unconfirmed leads, so they stay out); the others on site defaults.

Current artifacts (62 of 64 cells): Spear of Longinus, Dreamcatcher (3x4); Dagda's Cauldron, Golden Fleece, Sage's
Stone (3x2); Cupid's Arrow, Eye of Horus, Elysian Cup, Vajra, Orpheus Lyre (2x2). The Elysian Cup stays (the one UR a
30M account has).

| Slot (size) | Alternatives offered |
|---|---|
| Spear of Longinus (3x4) | Sea God's Trident |
| Dreamcatcher (3x4) | Sword of Damocles |
| Dagda's Cauldron (3x2) | Holy Grail, Anubis Scales, Trader's Scepter |
| Golden Fleece (3x2) | Heimdall's Horn, Solomon's Ring, Midas's Hand |
| Sage's Stone (3x2) | Zeus's Thunder, Aladdin's Lamp, Flame of Olympus |
| Cupid's Arrow (2x2) | Sealed Magic Bottle |
| Eye of Horus (2x2) | Sun God's Cloak |
| Vajra (2x2) | Necromancer's Codex |
| Orpheus Lyre (2x2) | Anka Rune |

120 combinations + base (each 3x2 alternative in 30 files, each 3x4 / 2x2 alternative in 60), all legal formations
and all fitting the 8x8 page (checked with `analysis/gridfit.py` and `analysis/placement_audit.py`).

## Battles

| Block | Teams | Field | Seeds | Battles | One core | `overnight.cmd full` |
|---|---|---|---|---|---|---|
| Global | 121 | `teams-global` (6 teams) | 0-1 | 2,904 | ~2.4 h | ~15 min |
| TW | 121 | `teams-tw-field` (7 teams) | 0-1 | 3,388 | ~2.8 h | ~30 min |

About 6,300 battles: ~5.2 h on one core at ~20 a minute (round v47's one-core estimate), ~2 h 10 min if round
v48's PC pace holds (672 battles in ~14 min, ~49 a minute, possibly one core); ~45 min with `overnight.cmd full`
(~190 a minute for ~25 s Green fights, round v45; ~120 against the TW field). Runs after round v49's block (Blue
wyrmspells + v48 seeds 8-11), which is ahead of it in the plan.

## Reading the results

    python3 -I analysis/screen_fit.py results/v50-screen-global.jsonl experiments/v50/screen --pairs 6 --md
    python3 -I analysis/screen_fit.py results/v50-screen-tw.jsonl experiments/v50/screen --pairs 6 --md
    python3 -I analysis/screen_confirm.py results/v50-screen-global.jsonl experiments/v50/screen experiments/v51/confirm

The TW field beat this Green in every fight at Red 1 (round v45, 0%), so there the read-out is HP margin, not wins.

## Not tested

- Swapping across sizes (two 3x2 for one 3x4, or a 2x2 in the two free cells' neighbourhood): kept to same-size swaps.
- The Elysian Cup's slot (the only UR at 30M) and higher tiers' second page.
- Kurumi's Attack armor / ATK lines (open leads) together with the artifacts.
- Drops on their own (an empty slot); each swap shows how much its slot's artifact carries against the alternatives.
