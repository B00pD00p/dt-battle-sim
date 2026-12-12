# Round v33 (cloud check, 2026-12-10): the user's optimized global Otherworld, and Lupin in it

Question (user): what does the optimal version of the team look like, and is it better with Lupin swapped in?

Teams (`teams/`, rebuild with `python3 -I experiments/v33/make.py`), Poseidon version (the better flex in round v31):
- `ow33--base`: round v31 default (Kotori Martyr, Asmodeus, Faust, Spimo, Poseidon, Loki).
- `ow33--opt`: round v31's screen leaders together: Kotori on Guardian, Faust on Elementalist, Dreamcatcher for Sea God's
  Trident, Spimo's Overdrive first (the same file as `experiments/v32/confirm-poseidon/s31pc--top.json`).
- `ow33--opt-lupin-for-{poseidon,loki,faust}`: Lupin (site build; he has no NP in the data, so the site's Star Crystal Greatsword; Overdrive on) in that unit's slot and
  Overdrive position. Lupin reaches global on 2026-12-31 (a forecast).

Against `experiments/v31/field/` at 30M (Ares without his NP), seeds 0-3 for all five, then fresh seeds 4-7 for base, opt
and Lupin for Poseidon. Rows: `results/v33-lupin.jsonl.gz`; report: `results/v33-lupin.txt` (seeds 0-3).
