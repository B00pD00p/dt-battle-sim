#!/usr/bin/env python3
"""Round v26 (planned 2026-12-09): Kurumi and Tohka at Red 1 instead of Diamond, global field, 30M.

Questions (user, 2026-12-09):
  1. How much does global Green lose if Kurumi is Red 1?
  2. How much does global Blue Tohka lose if Tohka is Red 1?
  3. Diamond Kurumi without good support (no Venus, no Arachne, no Tohka) vs Red 1 Kurumi with it.

Red 1 = star 13 (tiers.json; the 30M tier is star 19 = Diamond, Divinity 1 for units without an own NP on global,
which covers Kurumi and Tohka). Divinity 1 is only available from Diamond (user, 2026-12-09), so Red 1 = Divinity 0.

Support levels for Kurumi, from earlier rounds (docs/team-variations.md):
  weak  = Hitomi for Arachne (Green's slot before round v16), Chiron stays: no Venus, Arachne or Tohka
  base  = the global team (Caesar, Lilith, Arachne, Kurumi, Artemis, Chiron)
  good-no-tohka = Venus for Chiron (+0.28, rounds v19 / v21), Arachne stays
  tohka = Tohka (haste build) for Lilith (+0.24, round v24, confirmed on fresh seeds)
  good  = Venus for Chiron + Tohka for Lilith (Venus, Arachne and Tohka all in)
Each at Diamond and Red 1 on the same seeds. Tohka in the Kurumi teams stays Diamond, so tohka-* / good-* show
what Kurumi's star costs; t26 (Blue) and the k26 tohka-red1t rows show what Tohka's star costs.

Writes experiments/v26/kurumi/ (k26--*), experiments/v26/tohka/ (t26--*), experiments/v26/drills/.
Run from the repo root: python3 -I experiments/v26/make.py
"""
import copy, json, os

ROOT = "experiments/v26"
GREEN, BLUE = "teams-global/green-kurumi.json", "teams-global/blue-tohka.json"
KURUMI, TOHKA = "kurumi-tokisaki", "tohka-yatogami"
RED1 = {"star": 13, "awake": 0}
HASTE = {"armor": "Haste", "weapon": "Last Whisper", "accessory": "Eagle Warrior Portrait"}  # round v24's build


def load(p):
    with open(p) as f:
        return json.load(f)


def clear(d):
    if os.path.isdir(d):
        for f in os.listdir(d):
            if f.endswith(".json"):
                os.remove(os.path.join(d, f))


def write(d, tid, base, name, side):
    os.makedirs(d, exist_ok=True)
    with open(os.path.join(d, tid + ".json"), "w") as f:
        json.dump({"id": tid, "base": base, "name": name, "side": side}, f, indent=1)
        f.write("\n")


def swap(side, slot, hero):
    i = next(i for i, h in enumerate(side["heroes"]) if h["hero"] == slot)
    old = side["heroes"][i]
    side["heroes"][i] = {**hero, **{k: old[k] for k in ("pos", "order") if k in old}}


def set_hero(side, slug, **kv):
    next(h for h in side["heroes"] if h["hero"] == slug).update(kv)


SUPPORT = {
    "weak": ("Hitomi for Arachne", lambda s: swap(s, "arachne", {"hero": "hitomi"})),
    "base": ("current team", lambda s: None),
    "good-no-tohka": ("Venus for Chiron", lambda s: swap(s, "chiron", {"hero": "venus"})),
    "tohka": ("Tohka (haste) for Lilith", lambda s: swap(s, "lilith", {"hero": TOHKA, "gear": dict(HASTE)})),
}
SUPPORT["good"] = ("Venus for Chiron + Tohka for Lilith",
                   lambda s: (SUPPORT["good-no-tohka"][1](s), SUPPORT["tohka"][1](s)))


def main():
    green, blue = load(GREEN)["side"], load(BLUE)["side"]

    d = os.path.join(ROOT, "kurumi"); clear(d)
    n = 0
    for sup, (desc, fn) in SUPPORT.items():
        for star in ("diamond", "red1"):
            s = copy.deepcopy(green); fn(s)
            if star == "red1":
                set_hero(s, KURUMI, **RED1)
            tid = "k26--base" if (sup, star) == ("base", "diamond") else f"k26--{sup}-{star}"
            write(d, tid, "green-kurumi", f"Green: {desc}; Kurumi {'Red 1' if star == 'red1' else 'Diamond'}", s)
            n += 1
    # Tohka's star in her best global home (Lilith's slot): Kurumi Diamond, Tohka Red 1
    s = copy.deepcopy(green); SUPPORT["tohka"][1](s); set_hero(s, TOHKA, **RED1)
    write(d, "k26--tohka-red1t", "green-kurumi", "Green: Tohka (haste, Red 1) for Lilith; Kurumi Diamond", s); n += 1
    print("kurumi", n)

    d = os.path.join(ROOT, "tohka"); clear(d)
    write(d, "t26--base", "blue-tohka", "Blue Tohka (base)", copy.deepcopy(blue))
    s = copy.deepcopy(blue); set_hero(s, TOHKA, **RED1)
    write(d, "t26--red1", "blue-tohka", "Blue Tohka: Tohka Red 1", s)
    print("tohka", 2)

    # Drills (round v19 rules): the star change alone. Offense 60 s on the dummy (Tohka ramps past 30 s);
    # defense 60 s vs two attackers, the team's own damage cancelled.
    d = os.path.join(ROOT, "drills"); os.makedirs(d, exist_ok=True); clear(d)
    off = {"tier": "30m", "mode": "offense", "seconds": 60, "windows": [15, 30, 45, 60]}
    dfn = {"tier": "30m", "mode": "defense", "seconds": 60, "windows": [60]}
    for who, team, attackers in [(KURUMI, GREEN, ["red-poseidon", "dark-global"]),
                                 (TOHKA, BLUE, ["red-poseidon", "green-kurumi"])]:
        short = who.split("-")[0]
        vs = [{"name": "red1", "purpose": "swap", "set": {f"{who}.star": 13, f"{who}.awake": 0}}]
        specs = {f"{short}-star-off": {**off, "team": team, "variants": vs}}
        for a in attackers:
            specs[f"{short}-star-def-{a}"] = {**dfn, "team": team, "opponent": f"teams-global/{a}.json", "variants": vs}
        for name, spec in specs.items():
            with open(os.path.join(d, name + ".json"), "w") as f:
                json.dump(spec, f, indent=1)
                f.write("\n")
    print("drills", len(os.listdir(d)))


if __name__ == "__main__":
    main()
