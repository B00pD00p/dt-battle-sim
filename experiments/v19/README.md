# Round v19: why the v18 finds work, whether they stack, and how the meta reacts (planned 2026-12-07)

No reruns of v18 variants on more seeds. Every run here is a new configuration that answers a question.

| Question | Variants (host: global team, field `teams-global`) | What would settle it |
|---|---|---|
| Is Hitomi a cost to Green Kurumi? (v18: units that deal ~0 and die at 5 s beat her) | Green: `no-hitomi` (5 units), `hitomi-odoff`, White Tiger / Thor with their Overdrive off | If 5 units or Hitomi without her Overdrive match White Tiger's +0.36, her Overdrive (energy taken from Kurumi / Artemis) or her presence is the cost, not the newcomers' kits |
| Do Green's two finds stack? | `hel`, `atanith`, `hel-thor`, `hel-white-tiger`, `hel-no-hitomi`, `hel-hitomi-odoff` | Sum of the singles (about +0.6) vs the combination |
| Is Otherworld's gain Loki, or Lupin being bad? | Otherworld: Loki for Lupin / Asmodeus / Urd, `no-lupin`, `lupin-odoff` | Loki helping in any slot = Loki; only in Lupin's = Lupin's slot (and 5 units or Lupin without Overdrive close to it = Lupin is a cost) |
| Can Dark (global) be rebuilt, or is it dead without Gaia / Hypnos? | Dark: Apollo alone, Apollo for Arachne, `no-crassus`, and 2-3 changes at once (Ares or Apollo for Crassus, Chiron for Venus, Dvalin for Pompey) | Any version that wins fights, not just loses by less |
| How does the global meta change? | League (`experiments/v19/league`): the four global teams, Blue Tohka, both Green v2s, Otherworld with Loki, Dark v2 (Apollo + Chiron + Dvalin), old and new versions together, at 30M and 55M | Who now beats whom, whether one team dominates, and whether 55M agrees with 30M |

Units are chosen so the three global teams share no one (Hel, Loki, Thor, White Tiger, Ares, Apollo, Dvalin are on no other global team; Chiron moves from Green to Dark). Spimo and Venus helped Green as much as Hel but belong to Otherworld.

Size: 4 seeds (24 battles per variant), about 600 screen battles plus 2 x 288 league battles: a few minutes on the PC.

`node experiments/v19/make.mjs` rebuilds the files from the current team files (first line of the plan).
