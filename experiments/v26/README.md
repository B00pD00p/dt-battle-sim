# Round v26: Kurumi and Tohka at Red 1 instead of Diamond (global field, 30M)

User's questions (2026-12-09):
1. How much does global Green Kurumi lose if Kurumi is Red 1?
2. How much does global Blue Tohka lose if Tohka is Red 1?
3. Diamond Kurumi without good support (no Venus, no Arachne, no Tohka) vs Red 1 Kurumi with good support, with and
   without Tohka.

Setup: Red 1 = star 13 (`sim/tiers.json`), Divinity 0: Divinity 1 is only available from Diamond (user). The 30M tier
otherwise gives both Diamond (star 19) and Divinity 1. Everything else is the tier's. Lower stars also lose the
talent levels tied to star 19 (the engine picks the skill set by star), which for Tohka may include talent L7, the
part of her saves that round v24 found carries her value in Green; block D checks it directly.

| File (`kurumi/`) | Support | Kurumi |
|---|---|---|
| k26--base / k26--base-red1 | current global Green (Caesar, Lilith, Arachne, Artemis, Chiron) | Diamond / Red 1 |
| k26--weak-diamond / -red1 | Hitomi for Arachne (Green's pre-v16 slot): no Venus, Arachne or Tohka | Diamond / Red 1 |
| k26--good-no-tohka-diamond / -red1 | Venus for Chiron (+0.28, rounds v19 / v21) | Diamond / Red 1 |
| k26--tohka-diamond / -red1 | Tohka (haste build) for Lilith (+0.24, round v24) | Diamond / Red 1 |
| k26--good-diamond / -red1 | Venus for Chiron + Tohka for Lilith | Diamond / Red 1 |
| k26--tohka-red1t | Tohka at Red 1 for Lilith | Diamond |

`tohka/`: t26--base and t26--red1 (global Blue Tohka, Tohka Diamond / Red 1). `drills/`: the star change alone,
offense 60 s and defense vs two attackers. Tohka in the Kurumi teams stays Diamond except in `tohka-red1t`.

Reports: `python3 -I experiments/v23/tohka_report.py results/v26-kurumi.jsonl` (Δ vs k26--base on the same seeds),
`python3 -I analysis/team_units.py results/v26-kurumi.jsonl`, `python3 -I analysis/unit_diff.py results/v26-kurumi.jsonl
k26--base k26--base-red1`; drills `python3 -I analysis/drill_team.py results/v26d-*.jsonl`.
