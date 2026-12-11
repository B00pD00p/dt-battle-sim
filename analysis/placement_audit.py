"""Formation placement audit (user, 2026-12-10).

Rules: guardians stand in front only; warriors front or middle; assassins anywhere; priests, archers and mages
middle or back. Team files use pos 0-8 (0-2 front, 3-5 middle, 6-8 back). The engine accepts any slot, so files
written before 2026-12-10 may break these rules; sim/scenario.mjs now refuses them.

    python3 -I analysis/placement_audit.py [GLOB ...]     (default: every team file in the repo)

Prints, per folder, how many team files are illegal and which hero / slot breaks which rule. Variant folders that
were generated on the PC and never committed are only checked if they are present.
"""
import collections, glob, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
CLASSES = {s: c for c, l in json.load(open(os.path.join(HERE, "hero-classes.json"))).items() if not c.startswith("_") for s in l}
ALLOWED = {"guardian": {0}, "warrior": {0, 1}, "assassin": {0, 1, 2}, "priest": {1, 2}, "archer": {1, 2}, "mage": {1, 2}}
ROWS = ["front", "middle", "back"]


def check(path):
    try:
        d = json.load(open(path))
    except Exception:
        return None
    side = d.get("side", d) if isinstance(d, dict) else None
    if not isinstance(side, dict) or not side.get("heroes"):
        return None
    bad, unknown = [], []
    for i, h in enumerate(side["heroes"]):
        if not isinstance(h, dict) or "hero" not in h:
            continue
        pos, cls = h.get("pos", i), CLASSES.get(h["hero"])
        if cls is None:
            unknown.append(h["hero"])
        elif pos // 3 not in ALLOWED[cls]:
            bad.append(f"{h['hero']} ({cls}) in the {ROWS[pos // 3]} row, pos {pos}")
    return bad, unknown


def main(patterns):
    folders = collections.OrderedDict()
    unknown = collections.Counter()
    for pat in patterns:
        for f in sorted(glob.glob(pat, recursive=True)):
            r = check(f)
            if r is None:
                continue
            folders.setdefault(os.path.dirname(f), []).append((os.path.basename(f), r[0]))
            unknown.update(r[1])
    total = 0
    for d, rows in folders.items():
        bad = [(f, b) for f, b in rows if b]
        total += len(bad)
        if bad:
            print(f"{d}: {len(bad)} of {len(rows)} illegal")
            for f, b in bad:
                print(f"    {f}: {'; '.join(b)}")
    print(f"{total} illegal team files in {sum(len(r) for r in folders.values())} checked")
    if unknown:
        print("class unknown (add to analysis/hero-classes.json):", ", ".join(sorted(unknown)))


if __name__ == "__main__":
    main(sys.argv[1:] or ["teams*/*.json", "experiments/**/*.json", "scenarios/**/*.json"])
