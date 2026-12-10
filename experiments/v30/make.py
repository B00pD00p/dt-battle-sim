#!/usr/bin/env python3
"""Round v30 (planned 2026-12-10): can global Green Kurumi be tuned to beat the new Blue Tohka formation? 30M.

User (2026-12-10): Blue Tohka with Tohka in the middle row is the target (Tohka slot 4, Azure Dragon slot 0; less focus
on Tohka carrying, and Eye of Horus favours the middle row). Optimize global Green a bit and see whether it can beat it.
Realistic options only: released global units, not powercrept (sim/candidates.json), no Venus or Hel (user: not
realistic for most global players), no Tohka (unreleased and Blue's). Master inlays stay in.

Opponent: `opp-blue/blue-tohka.json` = Blue Tohka with the new formation (see README). Every variant changes one thing in
teams-global/green-kurumi.json and plays that Blue on both sides over 24 seeds = 48 battles.

  form/   g30f--: formation (Kurumi to every other legal slot, Artemis / Lilith / Caesar / Chiron moves)
  units/  g30u--: one unit swapped in the Arachne, Chiron, Lilith or Caesar slot
  kit/    g30k--: Kurumi's subclass, relic and substat lines
  art/    g30a--: each artifact dropped; each owned artifact added or swapped in where it fits the 8x8 grid
  wyrm/   g30w--: the defense aura's second inlay
  od/     g30o--: each unit's Overdrive off or first
Run from the repo root: python3 -I experiments/v30/make.py
"""
import copy, importlib.util, json, os

ROOT = "experiments/v30"
GREEN = "teams-global/green-kurumi.json"
spec = importlib.util.spec_from_file_location("v27", "experiments/v27/make.py")
v27 = importlib.util.module_from_spec(spec); spec.loader.exec_module(v27)
fits = v27.fits

# class rules (user): guardians front only; warriors front / middle; assassins anywhere; priests, archers, mages middle / back
CLASS = {"caesar": 1, "lilith": 3, "arachne": 6, "kurumi-tokisaki": 5, "artemis": 5, "chiron": 2}
FRONT, MID, BACK = {0, 1, 2}, {3, 4, 5}, {6, 7, 8}
OK = {1: FRONT, 2: MID | BACK, 3: FRONT | MID | BACK, 4: FRONT | MID, 5: MID | BACK, 6: MID | BACK}
UNITS = {  # slot (unit replaced) -> candidates (global, released, not powercrept)
    "arachne": ["ares", "thor", "vermilion-bird", "hitomi", "saad", "rin", "apollo"],
    "chiron": ["ophelia", "atanith", "spimo", "morgana", "scheherazade", "erato"],
    "lilith": ["ares", "saad", "rin"],
    "caesar": ["salome", "heidren", "pompey", "athena"],
}
# candidates from round v27 / v17 (survival, energy, anti-carry) swapped into Green's flex artifacts only; every current
# artifact is also dropped once. Load-bearing for Green (rounds v16 / v17): Elysian Cup, Cupid's Arrow, Sage's Stone.
ADDS = ["sealed_magic_bottle", "solomons_ring", "anka_rune", "heimdalls_horn", "midass_hand", "necromancers_codex"]
FLEX = ["orpheus_lyre", "spear_of_longinus", "dagdas_cauldron", "vajra"]
AGI = ["brutality_aura", "crit_aura", "swiftstorm_aura", "master_damage_boost_aura"]
MDR = "master_damage_reduction_aura"


def clear(d):
    os.makedirs(d, exist_ok=True)
    for f in os.listdir(d):
        if f.endswith(".json"):
            os.remove(os.path.join(d, f))


def write(d, tid, name, side):
    with open(os.path.join(d, tid + ".json"), "w") as f:
        json.dump({"id": tid, "base": "green-kurumi", "name": name, "side": side}, f, indent=1)
        f.write("\n")


def H(s, slug):
    return next(h for h in s["heroes"] if h["hero"] == slug)


def move(side, slug, pos):
    """Move a unit to pos; whoever stands there takes its old slot. None if any class rule breaks."""
    s = copy.deepcopy(side)
    h = H(s, slug); old = h["pos"]
    other = next((x for x in s["heroes"] if x["pos"] == pos), None)
    h["pos"] = pos
    if other:
        other["pos"] = old
    for x in s["heroes"]:
        if x["pos"] not in OK[CLASS.get(x["hero"], 3)]:
            return None
    return s


def main():
    side = json.load(open(GREEN))["side"]
    assert {h["hero"]: h["pos"] for h in side["heroes"]} == {"caesar": 1, "lilith": 3, "arachne": 4, "kurumi-tokisaki": 6, "artemis": 7, "chiron": 8}
    arts = side["wyrm"]["artifacts"]; assert fits(arts)
    counts = {}

    d = os.path.join(ROOT, "form"); clear(d); n = 0
    write(d, "g30f--base", "Green (base)", side)
    moves = [("kurumi-tokisaki", p) for p in (3, 4, 5, 7, 8)] + [("artemis", p) for p in (3, 4, 5, 6, 8)] + \
            [("caesar", 0), ("caesar", 2), ("lilith", 0), ("lilith", 2), ("lilith", 5), ("chiron", 5), ("arachne", 5)]
    for slug, p in moves:
        s = move(side, slug, p)
        if s:
            short = slug.split("-")[0]
            write(d, f"g30f--{short}-{p}", f"Green: {slug} to slot {p}", s); n += 1
        else:
            print("illegal, skipped:", slug, p)
    counts["form"] = n

    d = os.path.join(ROOT, "units"); clear(d); n = 0
    write(d, "g30u--base", "Green (base)", side)
    for slot, cands in UNITS.items():
        pos = H(side, slot)["pos"]
        for u in cands:
            s = v27.swap(side, slot, u)
            write(d, f"g30u--{slot}-{u}", f"Green: {u} for {slot}", s); n += 1
    counts["units"] = n

    d = os.path.join(ROOT, "kit"); clear(d); n = 0
    write(d, "g30k--base", "Green (base)", side)
    K = "kurumi-tokisaki"
    kit = {"scout": {"subclass": "Scout"}, "relic-greathammer": {"np": {"id": "star_crystal_greathammer"}},
           "relic-greatsword": {"np": {"id": "star_crystal_greatsword"}}, "relic-musket": {"np": {"id": "dwarven_musket"}},
           "lines-atk6": {"lines": {"atk": 6}}, "lines-critdmg6": {"lines": {"critdmg": 6}}, "lines-crit6": {"lines": {"crit": 6}},
           "lines-pdef6": {"lines": {"pdef": 6}}, "lines-hp6": {"lines": {"hp": 6}}}
    for k, ch in kit.items():
        s = copy.deepcopy(side); H(s, K).update(ch)
        write(d, f"g30k--kurumi-{k}", f"Green: Kurumi {k}", s); n += 1
    counts["kit"] = n

    d = os.path.join(ROOT, "art"); clear(d); n = 1; seen = set()
    write(d, "g30a--base", "Green (base)", side)
    for drop in [None] + arts:
        kept = [a for a in arts if a != drop]
        if drop:
            s = copy.deepcopy(side); s["wyrm"]["artifacts"] = kept
            write(d, f"g30a--drop-{drop}", f"Green: without {drop}", s); n += 1
        for add in (ADDS if drop in (None, *FLEX) else []):
            l = kept + [add]
            key = tuple(sorted(l))
            if key in seen or add in kept or not fits(l):
                continue
            seen.add(key)
            s = copy.deepcopy(side); s["wyrm"]["artifacts"] = l
            write(d, f"g30a--{drop}-to-{add}" if drop else f"g30a--add-{add}", f"Green: {add}" + (f" for {drop}" if drop else " added"), s); n += 1
    counts["art"] = n - 1

    d = os.path.join(ROOT, "wyrm"); clear(d); n = 0
    write(d, "g30w--base", "Green (base; Reflect + Master Reduction + Drain)", side)
    for a in ["shield_resistance_aura", "shield_heal_aura", "shield_aura", "crit_resist_aura", "physical_defense_aura", "magic_defense_aura"]:
        s = copy.deepcopy(side)
        s["account"] = {"subSpells": {"agility_aura": AGI, "reflect_aura": [MDR, a]}}
        write(d, "g30w--" + a.replace("_aura", "").replace("_", "-"), f"Green: Reflect + Master Reduction + {a}", s); n += 1
    counts["wyrm"] = n

    d = os.path.join(ROOT, "od"); clear(d); n = 0
    write(d, "g30o--base", "Green (base)", side)
    for h in side["heroes"]:
        s = copy.deepcopy(side); H(s, h["hero"])["odOff"] = True
        write(d, f"g30o--{h['hero'].split('-')[0]}-off", f"Green: {h['hero']} Overdrive off", s); n += 1
        if h["order"] != 0:
            s = copy.deepcopy(side)
            for x in s["heroes"]:
                if x["order"] < h["order"]:
                    x["order"] += 1
            H(s, h["hero"])["order"] = 0
            write(d, f"g30o--{h['hero'].split('-')[0]}-first", f"Green: {h['hero']} Overdrive first", s); n += 1
    counts["od"] = n
    print(counts, "variants;", sum(counts.values()) * 48, "battles at 24 seeds")


if __name__ == "__main__":
    main()
