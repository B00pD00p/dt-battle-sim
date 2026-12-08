# Round v22: TW refresh, Honoka, Red, Green after the piercing round (planned 2026-12-07)

User requests this round: the agreed TW batch (TW Green with the global upgrades, TW Blue with Galahad, Red's Venus lead on new seeds, Claude's Reflect retune), a quick Honoka test in the TW meta (DoA units are likely never coming to global, but Honoka defines the live TW meta), work on Red (user: "I don't know much about red", left to Claude), and a more realistic Kurumi Green including the clumping results.

Field changes first: the TW field has one Otherworld team (`teams/otherworld.json`, the Drake version; Loki and Lupin versions are its variants, in `experiments/tw-variants/`), so the TW field is 7 teams; global Red uses Salome instead of Galahad (Galahad is TW-only).

| Host | Field | Variants | Question |
|---|---|---|---|
| tw-otherworld | TW | Loki / Lupin for Drake, Honoka for Venus / Spimo | Drake vs Loki inside one team; Honoka |
| tw-claude | TW | Loki / Drake / Lupin / D'Artagnan for Ningrose, Venus / Honoka for Spimo, Honoka for Hypnos | Claude's Reflect's Ningrose slot was never retested after the howlkin fix or with Loki's NP |
| tw-green (pierce probe) | TW | Caesar, Arachne, both, + Kurumi back-middle, + Venus, + Honoka | Does the global Green's tuning carry to TW? |
| tw-blue | TW | Galahad for Xuan Wu, Honoka for Scheherazade / Ophelia | Galahad lead (+0.18 vs the global field) where it's legal |
| tw-red, tw-dark, tw-light | TW | Venus / Honoka for Morgana, Honoka for Hypnos, Honoka for Ophelia / Scheherazade | Red's Venus lead on a new field; Honoka |
| g-red | global | Morgana slot: Venus, Erato, Titania; Saad slot: Thor, Siegfried, Mordred, Zagreus, Hermes; Poseidon slot: Vermilion Bird, Gullveig, Catherine; Charging Roar, Winter's Wrath, Drain Aura; Aibell Overdrive first | First real Red build screen. Candidates share the Elemental Echo faction, so they keep Hera's faction-wide immunity to Overdrive-cost-up layers |
| g-green (pierce probe) | global | Kurumi back-middle / back-bottom, Ares, Venus and their combinations, back-middle + Azure Dragon | Turn round v21's leads into a team; positioning was the only lever that raised hits per Zayin |

Realism (rule of 2026-12-07): Venus is a premium unit (about 10% of 30M players) and is reported next to the accessible version; Azure Dragon is Blue's, so that combination is a three-team conflict.

Size: 48 battles per variant (TW field 4 seeds, global 6 seeds), about 2,800 battles, plus the new TW league (7 teams) and global league (Salome Red). About 20 minutes at full speed, about an hour in background mode.

## Revision 2026-12-08

- The user read out 20 live TW compositions (pre-DoA: no Kurumi, Kotori or Tohka). They are built in `teams-tw-meta/` from `experiments/v22/tw-meta.json` (`build_tw.mjs`), as variations of seven archetypes: Dark (Gaia, Hypnos, Honoka core), Light (Zeus + Vivian), Otherworld, Gaia-Hypnos (Claude's Reflect-like), Red, Blue (Gaia, Hypnos, Honoka, Drake, Artemis), Green. Three TW Kurumi Greens are added (Kurumi in the user's Green, and the global Green's best version). Positions follow the user's back / mid / front lists, with one tank front-middle and warriors on the front sides (user). Two compositions were partly guessed and are marked in tw-meta.json.
- Block A plays all 29 TW teams (these + this project's TW teams) against each other; `pick_field.mjs` ranks every team within its archetype (archetype-weighted, so the five Otherworld variations count as one opponent) into `results/v22-tw-variations.md` and writes the best of each archetype to `teams-tw-field/`, the TW field for the single-change tests.
- The user's lining-up idea (Crassus in a back corner, Kurumi back-middle; both corners because "right" depends on the view) is added to both Greens.
