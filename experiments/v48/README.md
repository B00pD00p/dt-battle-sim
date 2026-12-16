# Round v48 (planned 2026-12-15): Haste for Kurumi, Red 1 and Diamond 1

User (2026-12-15): a very quick rerun of the Green Kurumi gear test, mainly to see how valuable Haste is; also Red 1
vs Diamond 1 Kurumi.

Earlier evidence: the cloud gear check on this Green (`reports/kurumi-gear.md`, PR #67; 4 seeds, drills vs the dummy):
Haste armor -6% of Kurumi's drill damage, Haste lines +7%, battles all within noise. The global Green check
(`experiments/kurumi-builds/`) showed why drills mislead here: Haste moves when her bullets and Castle land, which
decides whether her Wild chains (drill swings -5% to +60%), so this round uses battles only. Red 1 vs Diamond in the
user's Green (`reports/green-vs-dark.md`, with Chiron): Diamond +32 pts.

| Teams | Variants (one change to Kurumi; each at Red 1 `r48` and Diamond 1 `d48`) | Kurumi's Haste | Field | Seeds | Battles |
|---|---|---|---|---|---|
| The user's Green (`base/green-user.json`: Pompey 1, Lilith 3, Arachne 4, Poseidon 6 Overdrive off, Kurumi 7, Atanith 8; jade) | base (Crit armor, Last Whisper + Eagle) | 162 | optimized global (`experiments/v31/field`) | 4-7 (ran; 4-11 planned) | 672 |
| | no Eagle (Dragonblood Seal; also +3.7% ATK) | 150 | | | |
| | 6 Haste lines | 180 | | | |
| | Haste armor | 182 | | | |
| | Haste armor + 6 Haste lines | 200 | | | |
| | Attack armor (ATK +15% at Red 1) | 162 | | | |
| | Attack armor + 6 ATK lines (the cloud check's suggested build) | 162 | | | |

Stats checked at battle start (`kurumi_stats` probe): the Haste and ATK steps above; Haste and Attack armor drop the
Crit armor's 400 Crit (her Crit stays at 1,326 or more, near the cap against most targets). Diamond 1: +16.9% HP,
+23% ATK over Red 1.

Generator: `python3 -I experiments/v48/make.py`. Read-out: `analysis/paired.py results/v48-green-global.jsonl
--fresh --units --md` (variants vs their own star's base), and `--base r48--base --only base` style for Red 1 vs
Diamond (d48--base against r48--base); Kurumi's damage and seconds alive per battle from the result rows.

Not tested: the TW field (this Green wins about 0% there); Haste for other units; Haste with Scout; drills (misleading
for Kurumi's Haste, see above).
