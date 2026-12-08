# Round v25: TW league with our updated teams, and the first optimization pass

User (2026-12-08): assume most teams we run have some setup error; the question is how much. The league moved a lot once
the user's live TW compositions came in (round v22), so we compare the optimized versions, not the originals. Light Zeus
and XW carry go first in the optimization pass.

**L. TW pool league** (`tw-pool/`, written by `make.mjs`): the 7 current TW field teams plus every lead measured against
them since round v22:

| Archetype | Field team | Leads added |
|---|---|---|
| Blue | user's (Gaia, Drake, Artemis, Hypnos, Honoka, Urd) | Spimo for Honoka (v23 +0.20), Venus for Honoka (+0.12), Tohka for Urd (+0.13) |
| Dark | user's, Arachne's Overdrive last | Tohka for Arachne (+0.13) |
| Gaia-Hypnos | user's | Tohka for Venus / Azure Dragon (+0.10 each), Claude's Reflect with Drake for Ningrose (v22 +0.31) |
| Otherworld | ours (Drake) | Loki for Drake (v22 +0.25), Tohka for Asmodeus (+0.14) |
| Green | user's (already has Caesar, Venus, Kurumi back-middle) | Tohka for Caesar (+0.25), Tohka for Hera (+0.15) |
| Light | user's (Athena + Venus) | Tohka for Vivian (+0.31), Tohka for Poseidon (+0.26) |
| Red | user's (Morgana + Lupin) | none found |

The v22 single-change files on the PC (`experiments/v22/tw-*`) were built on this project's older TW teams for Blue, Red,
Dark and Light, so the leads here are rebuilt on the current field teams (or taken from round v23, which used them).
`pick_field.mjs` writes `results/v25-tw-pool.md` and the best of each archetype to `teams-tw-field-v25/`, a candidate
field to review before it replaces `teams-tw-field/`. Each lead was the best of many variants, so expect most to shrink.

**G. Global league** with XW carry added (6 teams).

**O. Optimization pass:** `opt-light/` (TW Light: every unit on every tier-2 / tier-3 subclass of its class, 51
variants) and `opt-xw/` (XW carry: the same subclass screen, Overdrive off / first per unit, 15 flex pairs; 76 variants).
The common dwarf's subclasses are included, though whether a common unit can take tier-3 subclasses in game isn't checked.
