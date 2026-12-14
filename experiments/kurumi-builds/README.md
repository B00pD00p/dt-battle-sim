# Kurumi build check (cloud, 2026-12-14, 30M)

User request (2026-12-14): how Kurumi's builds perform: gear, substats, artifacts. Earlier evidence: round v30 kit
block (vs the new Blue only: relics and 6 lines within ±0.03, Scout +0.21), the relic test in mechanics-notes (Bow /
Greathammer about +3-10% damage over Greatsword, ~1 SE), and model-based stat priorities (findings-archive "Stat
priorities"; hand-built model). Kurumi's gear sets had never been tested in the engine.

Base: `teams-global/green-kurumi.json` (Kurumi slot 6, Star Crystal Bow, Sharpshooter, site default gear 4 Crit armor
+ Last Whisper + Eagle Warrior Portrait, no lines). 32 one-change variants (`make.py`): 7 armor sets, 5 weapons, 4
weapon+accessory sets (Rage, Focus, Chaos, Arcane), 3 accessories, 6 lines each of 7 stats, Greathammer / Greatsword,
Scout, and dropping the Elysian Cup / Vajra / Sage's Stone.

1. Battles vs the global field (5 teams, both sides, seeds 0-1; 660 battles; `results/kurumi-builds-battles.*`):
   `python3 -I experiments/kurumi-builds/analysis/battle_kurumi.py results/kurumi-builds-battles.jsonl`
2. Offense drills, 40 s, against Blue Tohka / Dark / Otherworld with their damage cancelled (3 seeds; 297 drills;
   `results/kurumi-builds-drill-*`): `python3 -I experiments/kurumi-builds/analysis/drill_kurumi.py results/kurumi-builds-drill-*.jsonl`
3. Probes: `kurumi_stats.mjs` (start-of-battle stats per variant), `kurumi_wild.mjs` / `kurumi_timeline.mjs` (Castle
   and Wild times, Kurumi's hits / AS% / Bonus Damage per 2 s in a drill).

**Results.** Battles: base 95% wins (margin +0.61) and Kurumi alive at the end in 19 of 20, so the global field can't
show a build gain (ceiling); every variant within noise (margin +0.02 to -0.20, Kurumi damage +6% to -8%, ±5-7%), and
pure upgrades scattered as widely (6 ATK lines -4.8%). Drills: ATK lines +13.5% ±0.2 (a stat that doesn't move any
timing scales her damage in proportion: +13.9% ATK); HP / PDef lines 0. Anything that changes Haste or attack speed
reorders her bullet / Wild / Castle sequence and swings 40 s damage by -5% to +60% (accessories without Eagle's +12
Haste +40-60%; +18 Haste lines +12%), but the same changes do nothing in battles: in a drill nothing damages her, so
Rage comes only from her own bullet costs and the sequence is deterministic; in battles incoming damage feeds Rage.
Not settled: a battle set where Green doesn't win 95% (TW field, the new Blue) with more seeds.
