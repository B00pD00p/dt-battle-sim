# Round v49 (planned 2026-12-15): Blue Tohka, best wyrmspells in slots 3 and 4

User (2026-12-15): check the Blue Tohka team for the best wyrmspells in slots 3 and 4, set up for the overnight run;
and look at the latest Kurumi gear findings (round v48), whose second half of seeds is queued here too.

Why: round v47 tried each Arcane roar and special as a single change at 6 seeds (0-5) and found only unclear leads
(Arcane Frenzy +7 ±10, Arcane Legacy +5 ±10, Arcane Blessing +3, Blessed Roar +3, Arcane Roar +2 pts). Blue's wyrm casts
Dragonmight about 5 times a fight (every ~7 s, never zero; round v47 cast hook), so unlike Green, Dark and Otherworld its
roar and special are used every fight and can matter. Pairs can interact (Blessed Roar's shield and -3 s Overdrive
cooldown on the last Overdriver; Arcane Legacy's stacks per Overdrive; Aether Roar and Efficiency Mastery fire only for
units whose Overdrive cost is cut: Azure Dragon and Ophelia on the Arcane set, Scheherazade's Blessed Boon target,
Tohka's talent layers), so this round runs the whole grid instead of one change at a time.

| Block | Team | Variants | Field | Seeds | Battles |
|---|---|---|---|---|---|
| A | The user's Blue (`experiments/v34/accounts/acct-blue--base.json`, as round v47: Azure Dragon 0, Xuan Wu 1, Tohka 4, Artemis 6 Ranger, Scheherazade 7, Ophelia 8; nymph; Agility / Reflect / Aether Roar / Efficiency Mastery; loadout of round v30) | every roar (Aether, Arcane, Blessed) x every special (Efficiency Mastery, Arcane Frenzy, Arcane Blessing, Arcane Legacy) = 12 files, the base among them | optimized global (`experiments/v31/field`; its Blue is the same team and is skipped as the mirror) | 6-17 (fresh: v47 used 0-5) | 1,440 |
| B | round v48's 14 Kurumi files (the user's Green, Red 1 / Diamond 1) | unchanged | same | 8-11 (v48 ran 4-7) | 672 |

Rules: slots 3 and 4 take only the wyrm's own faction wyrmspells (user, 2026-12-13); slots 1-2 unchanged; SSR-only
wyrmspells (Blessed Roar, Arcane Legacy) at SSR, the rest UR. Formations unchanged (placement audit: 0 illegal of 12).
Generator: `python3 -I experiments/v49/make.py`.

Read-out: `python3 -I analysis/paired.py results/v49-blue-global.jsonl --units --md` (each pair vs `b49--base`, same
seeds); a two-way table (roar x special) of win-rate change, to see whether the best roar depends on the special.
Block B: `analysis/paired.py results/v48-green-global.jsonl --units --md` over seeds 4-11 (rounds v48 + v49), each
variant against its own star's base; the questions are Attack armor at Diamond (+30% Kurumi damage, team +6 ±9 pts,
unclear) and no Eagle (-8 / -4 pts, lead).

Pace (one core, `overnight.cmd`): about 12 battles a minute for Blue's ~40 s fights (a tenth of the all-but-two-cores
~115-140, docs/handoff.md; round v48's one-core estimate was ~20 a minute for ~25 s fights): block A ~2 h, block B
~35 min, **about 2 h 35 min in all** (~16 min with `overnight.cmd full`). Round v48 wrote its 672 battles in ~14 min (02:27-02:40 UTC, ~49 a minute for ~25 s fights); if that was one core, the
one-core pace is about 2.5x the assumed one and this plan takes ~1 h. Check against the run and update the pace.

Not tested: other-faction roars / specials (user rule); slot 2 (Drain host, round v47 lead +7 ±8, stays Reflect here);
the TW field; trigger counts for Aether Roar's ATK and Efficiency Mastery (needs the engine locally; a cast-hook probe
like round v47's could follow if a pair wins).
