#!/usr/bin/env python3
"""Round v27 (planned 2026-12-10): can global Blue Tohka stall Green Kurumi long enough for Tohka to outscale her?

User (2026-12-10): Green Kurumi beats Blue Tohka (+0.23 for Green, round v26: 11/12 when Green attacks, 6/12 when Blue
attacks; fights 33-36 s, Tohka alive at the end in 25%). Tohka ramps (Spiritual Power cap at about 35-50 s), so the
question is whether units, artifacts or wyrmspells keep Blue alive long enough. Earlier Blue screens (rounds v17-v20)
only had 12 battles each against Green, on older setups, and never screened artifacts or wyrmspells against Green.

Every variant changes one thing in teams-global/blue-tohka.json and plays only global Green (both sides, 24 seeds =
48 battles). Read with experiments/v23/tohka_report.py: margin, Δ vs base on the same seeds, long fights, Tohka's
damage and survival. Leaders go to a fresh-seed and whole-field check next round (one change helping vs Green can cost
elsewhere).

  units/     b27u--*: sustain, interception, taunt and slow candidates in the four non-core slots (Artemis and Tohka
             stay; Artemis is load-bearing in Blue, round v19)
  artifacts/ b27a--*: each current artifact dropped; each owned 30M artifact added in the free cells; each drop x add
             swap that fits the 8x8 grid (same packing rule as sim/grid.mjs, no rotation)
  wyrm/      b27w--*: the other Arcane roars / specials, other defense-aura hosts and inlays, the gold wyrm
Run from the repo root: python3 -I experiments/v27/make.py
"""
import copy, json, os, re

ROOT = "experiments/v27"
HOST = "teams-global/blue-tohka.json"
GREEN = "teams-global/green-kurumi.json"
SIZES = json.load(open("sim/artifacts.json"))["sizes"]
norm = lambda s: re.sub(r"[^a-z0-9]", "", s.lower())
SIZE = {norm(k): tuple(v) for k, v in SIZES.items()}
# Owned at 30M (tiers.json: quality 8 / 9 none except Elysian Cup), global, not common (quality 2), not Sea God's
# Trident (red units only, user 2026-12-07), not Golden Apple (not global).
ADDS = ["anubis_scales", "dagdas_cauldron", "dreamcatcher", "spear_of_longinus", "traders_scepter", "anka_rune",
        "cupids_arrow", "zeuss_thunder", "aladdins_lamp", "golden_fleece", "sun_gods_cloak", "orpheus_lyre",
        "sealed_magic_bottle", "solomons_ring"]
# name: (slot replaced, unit, reason)
UNITS = [(s, u) for s in ("scheherazade", "ophelia") for u in ("spimo", "venus", "erato", "hel", "atanith", "morgana")] + \
        [("xuanwu", u) for u in ("caesar", "salome", "heidren", "pompey")] + \
        [("azure-dragon", u) for u in ("catherine", "lupin", "venus", "arachne")]  # Caesar dropped 2026-12-10: guardians stand in front only (Azure Dragon is middle)
AGILITY_SUBS = ["brutality_aura", "crit_aura", "swiftstorm_aura", "master_damage_boost_aura"]  # the 30M tier's


def fits(names, w=8, h=8):
    """Port of sim/grid.mjs fits(): biggest first, backtracking, no rotation, one 8x8 page (30M)."""
    rects = [SIZE[norm(n.replace("the_", ""))] if norm(n.replace("the_", "")) in SIZE else SIZE[norm(n)] for n in names]
    if sum(a * b for a, b in rects) > w * h:
        return False
    order = sorted(range(len(rects)), key=lambda i: -rects[i][0] * rects[i][1])
    cells = [[0] * w for _ in range(h)]

    def can(x, y, rw, rh):
        return x + rw <= w and y + rh <= h and all(not cells[j][i] for j in range(y, y + rh) for i in range(x, x + rw))

    def put(x, y, rw, rh, v):
        for j in range(y, y + rh):
            for i in range(x, x + rw):
                cells[j][i] = v

    def place(k):
        if k == len(order):
            return True
        rw, rh = rects[order[k]]
        for y in range(h - rh + 1):
            for x in range(w - rw + 1):
                if can(x, y, rw, rh):
                    put(x, y, rw, rh, 1)
                    if place(k + 1):
                        return True
                    put(x, y, rw, rh, 0)
        return False
    return place(0)


def clear(d):
    os.makedirs(d, exist_ok=True)
    for f in os.listdir(d):
        if f.endswith(".json"):
            os.remove(os.path.join(d, f))


def write(d, tid, name, side):
    with open(os.path.join(d, tid + ".json"), "w") as f:
        json.dump({"id": tid, "base": "blue-tohka", "name": name, "side": side}, f, indent=1)
        f.write("\n")


def swap(side, slot, hero):
    s = copy.deepcopy(side)
    i = next(i for i, h in enumerate(s["heroes"]) if h["hero"] == slot)
    old = s["heroes"][i]
    s["heroes"][i] = {"hero": hero, **{k: old[k] for k in ("pos", "order") if k in old}}
    return s


def main():
    side = json.load(open(HOST))["side"]
    arts = side["wyrm"]["artifacts"]
    assert fits(arts), "current loadout must fit"
    os.makedirs(os.path.join(ROOT, "field-green"), exist_ok=True)
    with open(os.path.join(ROOT, "field-green", "green-kurumi.json"), "w") as f:
        f.write(open(GREEN).read())

    d = os.path.join(ROOT, "units"); clear(d)
    write(d, "b27u--base", "Blue Tohka (base)", side)
    for slot, u in UNITS:
        write(d, f"b27u--{slot}-{u}", f"Blue Tohka: {u} for {slot}", swap(side, slot, u))
    print("units", len(UNITS) + 1)

    d = os.path.join(ROOT, "artifacts"); clear(d)
    write(d, "b27a--base", "Blue Tohka (base)", side)
    n, seen, skipped = 1, set(), 0
    for drop in [None] + arts:
        kept = [a for a in arts if a != drop]
        if drop:
            s = copy.deepcopy(side); s["wyrm"]["artifacts"] = kept
            write(d, f"b27a--drop-{drop}", f"Blue Tohka: without {drop}", s); n += 1
        for add in ADDS:
            l = kept + [add]
            key = tuple(sorted(l))
            if key in seen:
                continue
            seen.add(key)
            if not fits(l):
                skipped += 1
                continue
            s = copy.deepcopy(side); s["wyrm"]["artifacts"] = l
            tid = f"b27a--{drop}-to-{add}" if drop else f"b27a--add-{add}"
            write(d, tid, f"Blue Tohka: {add} {'for ' + drop if drop else 'added'}", s); n += 1
    print("artifacts", n, "(combinations that don't fit the grid:", skipped, ")")

    d = os.path.join(ROOT, "wyrm"); clear(d)
    write(d, "b27w--base", "Blue Tohka (base)", side)
    sp = side["wyrm"]["spells"]  # agility_aura, reflect_aura, aether_roar, efficiency_mastery
    W = {
        "roar-arcane": [sp[0], sp[1], "arcane_roar", sp[3]],
        "roar-blessed": [sp[0], sp[1], "blessed_roar", sp[3]],
        "special-arcane-frenzy": [sp[0], sp[1], sp[2], "arcane_frenzy"],
        "special-arcane-blessing": [sp[0], sp[1], sp[2], "arcane_blessing"],
        "arcane-roar+blessing": [sp[0], sp[1], "arcane_roar", "arcane_blessing"],
        "blessed-roar+blessing": [sp[0], sp[1], "blessed_roar", "arcane_blessing"],
        "drain-host": [sp[0], "drain_aura", sp[2], sp[3]],  # tier inlays Master Reduction + Reflect in it
    }
    for k, spells in W.items():
        s = copy.deepcopy(side); s["wyrm"]["spells"] = spells
        write(d, f"b27w--{k}", f"Blue Tohka: wyrmspells {spells}", s)
    # defense aura inlays (side.account replaces the tier's subSpells as a whole, so the Agility subs are repeated)
    for k, host, subs in [("shield-host", "shield_aura", ["master_damage_reduction_aura", "shield_heal_aura"]),
                          ("reflect+shield-heal", "reflect_aura", ["master_damage_reduction_aura", "shield_heal_aura"])]:
        s = copy.deepcopy(side); s["wyrm"]["spells"] = [sp[0], host, sp[2], sp[3]]
        s["account"] = {"subSpells": {"agility_aura": AGILITY_SUBS, host: subs}}
        write(d, f"b27w--{k}", f"Blue Tohka: {host} with {subs} inlaid", s)
    for k, spells in {"gold-rallying+radiant": ["agility_aura", "reflect_aura", "rallying_roar", "radiant_smite"],
                      "gold-holy-shield+shield-bash": ["agility_aura", "reflect_aura", "holy_shield_roar", "holy_light_shield_bash"]}.items():
        s = copy.deepcopy(side); s["wyrm"]["id"] = "heavenglow_dragon"; s["wyrm"]["spells"] = spells
        write(d, f"b27w--{k}", f"Blue Tohka: gold wyrm, {spells}", s)
    print("wyrm", len(os.listdir(d)))


if __name__ == "__main__":
    main()
