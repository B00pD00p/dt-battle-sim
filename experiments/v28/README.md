# Round v28: how to build Kotori for Ignite (30M, global field)

**Status (2026-12-10):** the core builds ran in the cloud (findings "Round v28, core builds only"). Blocks `ow/` (rest) and `od/` are superseded by round v30 (the user's new defaults: Asmodeus's Overdrive first, Faust's and Poseidon's off, Poseidon's NP not on global); only `cross/` stays in the overnight plan.

Question (user, 2026-12-10): Kotori is a cheap tank whose value is her diamond talent: every Ignite she applies stacks
-2% PDef / MDef and -1% Healing Received on the target (50 stacks, permanent). Her basics only Ignite during Flame
Shroud (10 s at the start and after each Regeneration Form), so she "wants to die" to restart it, and Martyr fires on
every fatal hit, rebirths included. Most players will run Guardian + full HP; is attack speed (Invincible Meow-Meow
Fist, Attack Speed armor with Spirit Turtle Talisman) + Martyr better? Greathammer should be the relic, but test the
others. How strong is she in the user's Otherworld (Kotori, Asmodeus and Loki without global NPs, Spimo, Faust, one of
Poseidon / Azure Dragon / Gullveig), and how strong cross-faction on global?

Earlier (round v8, 2026-12-06): the user's build against her site default in three TW hosts was within noise (±0.1), with far
more self-healing and no more survival; that ran on an older setup and didn't count Ignites. This round counts them.

Everything plays the global field (`teams-global/`, both sides) through `sim/kotori_probe.mjs`, which records the
margin and the mechanism per battle: rebirths, Flame Shrouds, Ignites she applied, shred stacks per enemy hero, Martyr
triggers, her damage and survival. Δ is against the block's base on the same battles. With 4 seeds a variant has 48
battles (40 in `cross/`), so about ±0.10-0.15 is noise; leaders get a fresh-seed check next round.

- `ow/` (28): the user's Otherworld with Poseidon. Base = the common build (Guardian, HP armor, Flamelord's Sword,
  Spirit Turtle Talisman, Greathammer). The user's build (Attack Speed armor, Meow-Meow Fist, Spirit Turtle Talisman,
  Martyr, Greathammer); one-change steps between the two (user build with Guardian / with HP armor / without the Fist;
  common build with Martyr / with the Fist); the site default (Templar, Elven Greatshield); the other guardian
  subclasses on the user build (Shield Guard, Standard Bearer, Templar, Lionheart Knight, Avenger); every generic
  relic on the user build (11); Azure Dragon and Gullveig as the flex with both builds.
- `od/` (12): Overdrive-order screen of the same team on the user build (each unit off / first), 2 seeds. The base
  order (confirmed by the user): Faust, Spimo, Asmodeus, flex, Loki, Kotori. The screen is the standing test for a new team.
- `cross/` (15): Kotori with the common and the user build in the front-line slot of five global teams (Green for
  Caesar, Dark for Pompey, Red for Salome, Blue for Xuan Wu, Otherworld for Salome), next to an exact copy of each team.
  XW carry is left out: its front line is its core.

Formation of the user's team (confirmed by the user, 2026-12-10, with the Overdrive order and the reading of "full HP" below): Kotori front-middle (1), Asmodeus 3, Faust middle (4),
Spimo 6, flex back-middle (7), Loki back corner (8); Azure Dragon takes the middle and Faust moves back. Wyrm,
wyrmspells and artifacts as the global Otherworld (`teams-global/ow-global.json`).

Setup change in this round: Asmodeus's NP (Original Sin Blind Box: Lust) is now off on global (user), so the global
Otherworld in the field changed too (self-test snapshot updated).

Rebuild: `python3 -I experiments/v28/make.py`. Report: `node sim/kotori_probe.mjs experiments/v28/ow --field
teams-global --out results/v28-ow.jsonl --report` (same for `od`, `cross`); the overnight run writes the reports to
`results/v28-*.txt`.

Smoke test (2026-12-10, cloud, base and user build vs Green and Red, 1 seed, 8 battles; not a result): one rebirth per
battle at 8-11 s, then she fell for good 4-5 s later, before her Spiritual Power refilled (the cap rises to 1,700 after a
rebirth, about 5.7 s at 300 per second); 10-16 Ignites and 2-3 shred stacks per enemy hero per battle; Martyr fired 2
times (the rebirth and the final death).
