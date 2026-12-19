# Cloud check (2026-12-17, 30M): Elysian Cup at +0 vs a +20 common artifact

## Asked

- Which is better, the Elysian Cup at +0 or a common artifact at +20? (user)

## Verdict

- **No clear difference in either team; if anything the commons are a little ahead in Blue Tohka.** The 30M Cup (level 1,
  the same effect as +0) gives its buff about once per fight, and the fights are short.

| Team | Base (Cup) | Wings of Icarus for the Cup | Sisyphus Monolith for the Cup | Nothing in its place |
|---|---|---|---|---|
| The user's Blue Tohka (Arcane Frenzy) | 72% wins (+0.39) | +7 pts (±9), unclear [+0.10] | +7 pts (±8), lead [+0.16]; Azure Dragon alive 62% -> 74% | +4 pts (±9), unclear [+0.09] |
| The user's Green (Kurumi Diamond) | 47% wins (-0.03) | -1 pts (±12), no effect | +6 pts (±13), no effect | +1 pts (±12), no effect |

## What was tested

- Teams: `experiments/v49/blue/b49--aether+frenzy.json` (Azure Dragon 0, Xuan Wu 1, Tohka 4, Artemis 6, Scheherazade 7,
  Ophelia 8; nymph, Arcane Frenzy) and `experiments/v50/base/green-d50.json` (Pompey 1, Lilith 3, Arachne 4, Poseidon 6,
  Kurumi 7 Diamond 1, Atanith 8; jade). Each with the Cup, with Wings of Icarus (+20) or Sisyphus Monolith (+20) in its
  2x2 slot, or with the slot empty.
- Field `teams-global`, both sides, seeds 0-5: 576 battles (cloud, ~11 min). The Cup is live (1 of 72 battles identical
  with and without it).
- Cup at level 0-1 (data: Mastery 36131 -> BattleSkill 76131): from 3 s, every 30 s, the lowest-HP % ally gets a 10 s buff
  (76131202): +40% ATK, +40% PDef / MDef, +9999 Crit Resist. Fights here last 28 s (Green) and 37 s (Blue), so it lands
  about once.

## What was not tested

- Fresh seeds; the TW field (longer fights give the Cup more casts); higher Cup levels; other teams.
- Earlier single-drop drills (round v16 / v17) had the Cup carrying -12 to -18% damage or 12 s survival; those were
  drills on the practice dummy and older setups, and these battles don't bear them out.
