# Round v27: can global Blue Tohka stall Green Kurumi? (30M, Blue vs global Green only)

Question (user, 2026-12-10): Green Kurumi beats Blue Tohka (round v26: Green +0.23, 17/24; Green attacking 11/12,
Blue attacking 6/12; fights 33-36 s; Tohka alive at the end in 25%). Which unit swaps, artifacts and wyrmspells keep
Blue alive long enough for Tohka to outscale Kurumi?

Every variant changes one thing in `teams-global/blue-tohka.json` and plays only `teams-global/green-kurumi.json`
(copy in `field-green/`), attacking and defending, 24 seeds = 48 battles; Δ vs the base on the same seeds is about
±0.07. With 185 variants the best one lands near +0.2 by chance alone, so leaders get a fresh-seed and whole-field
check next round.

- `units/` (20): Spimo, Venus, Erato, Hel, Atanith, Morgana for Scheherazade and for Ophelia; Caesar (projectile
  interception), Salome (taunt), Heidren, Pompey for Xuan Wu; Catherine (Attack Speed down), Lupin (buff
  dispel), Venus (taunt), Arachne for Azure Dragon. (Caesar for Azure Dragon was dropped on 2026-12-10: a guardian
  can only stand in front and Azure Dragon is in the middle row.) Artemis and Tohka stay.
- `artifacts/` (154): each current artifact dropped (10); each owned 30M artifact added in the 6 free cells; every
  drop x add swap that fits the 8x8 grid. Candidates: Anubis Scales, Dagda's Cauldron, Dreamcatcher, Spear of Longinus,
  Trader's Scepter, Anka Rune, Cupid's Arrow, Zeus's Thunder, Aladdin's Lamp, Golden Fleece, Sun God's Cloak, Orpheus
  Lyre, Sealed Magic Bottle (debuffs the enemy's strongest unit), Solomon's Ring. Out: commons, Mjolnir / Eternal Spear
  (not owned at 30M), Sea God's Trident (red units), Golden Apple (not global).
- `wyrm/` (11): Arcane Roar or Blessed Roar for Aether Roar; Arcane Frenzy or Arcane Blessing for Efficiency Mastery;
  both pairs; Drain Aura as the defense host (Reflect inlaid); Shield Aura host with Master Reduction + Shield Heal
  inlaid; Reflect with Shield Heal inlaid instead of Drain; the gold wyrm with Rallying + Radiant or Holy Shield Roar +
  Holy Light Shield Bash.

Report: `python3 -I experiments/v23/tohka_report.py results/v27-units.jsonl` (same for artifacts / wyrm): margin vs
Green, Δ vs base, long fights, Tohka's damage, share and survival.
