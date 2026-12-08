# Round v24: Tohka in global Green Kurumi

Round v23 found that Tohka (haste build) lifts global Green Kurumi by +0.27 to +0.34 in three different slots
(Arachne, Chiron, Lilith) while dealing only 9-13% of the team's damage. The gain came mostly against Blue Tohka
(+0.40 to +0.64) and Otherworld (+0.43 to +0.80), and Kurumi was alive at the end more often (83-88% vs 71%).
Round v23 left out Green vs Green (a variant never plays its own original), so the mirror wasn't tested.

User's hypothesis (2026-12-08): she wins as utility: her barrier blocks projectiles, and she cheats death.

What the data says her kit does (checked 2026-12-08):
- Spiritual Power Barrier (`ASkill` 46145001, cd 14 s, first cast 4 s): a 5 s field (projectile 46145303) whose
  in-logic destroys enemy projectiles that enter it (action 5, type 8 Prj_Destroy); a second field gives allies a
  Morale or Fervor and +10% PDef / MDef (buff 46145501).
- Saves (`PSkill` 46145002, on fatal damage to her or an ally, at most twice per battle): the dying unit gets
  1.5 s of undying (buff 46145202, add flag 28) and Tohka a counter stack (buff 46145201).
- Talent L7 (`PSkill` 46141008, condition `S.Buff_N_46145201>=2`): once both saves are spent, her own fatal hit
  gives her 6 s of undying (buff 46141207) with a free Overdrive (`80;-99`) and her Overdrive cooldown reset.
- Probe (2 battles vs Blue Tohka): 2 saves per battle, almost all on Tohka herself; her talent L7 fired in half the
  battles.

Ablation patches (`overrides/`, both sides) were checked with `probe.mjs`: no-saves gives 0 saves and 0 L7,
no-l7 keeps the 2 saves and gives 0 L7. The no-intercept patch delays the field's in-logic past its 5 s life; the same
edit on Kurumi's Zayin projectile took her damage from 94.5M to 17.4M, so a delayed in-logic never fires.

Files: `make.py` writes `tohka-green/` (builds and subclasses) and `ablate/`; plan in `experiments/overnight-plan.txt`.
Report: `python3 -I experiments/v23/tohka_report.py results/v24-builds.jsonl` (and each `v24-abl-*.jsonl`,
`v24-confirm.jsonl`).
