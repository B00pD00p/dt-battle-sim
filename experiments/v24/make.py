"""Round v24: why Tohka helps global Green Kurumi, and a support build for her (user, 2026-12-08).

User's hypothesis: in Green she wins as utility, not damage: her Spiritual Power Barrier destroys enemy projectiles
and she cheats death (data: the barrier saves a dying ally or herself for 1.5 s, twice per battle; after both saves,
talent L7 makes her own fatal hit a 6 s undying window with a free Overdrive). Tests:
  tohka-green/  builds and subclasses in Green's Arachne and Chiron slots (vs teams-global, mirror kept);
  ablate/       base and the two haste drop-ins, run once per data patch in overrides/ (no-intercept, no-saves,
                no-l7) and once unpatched. A patch applies to both sides, so each is compared with the base under
                the same patch.
Run from the repo root: python3 -I experiments/v24/make.py
"""
import copy, json, os

ROOT = "experiments/v24"
HOST = "teams-global/green-kurumi.json"
HASTE = {"armor": "Haste", "weapon": "Last Whisper", "accessory": "Eagle Warrior Portrait"}
ARCANE = {"armor": "Haste", "weapon": "Arcane", "accessory": "Arcane"}
ARCANE_HP = {"armor": "HP", "weapon": "Arcane", "accessory": "Arcane"}
HAMMER = {"id": "Star Crystal Greathammer"}  # Tohka has no Noble Phantasm; her site default is the Greatsword

# name: (gear, relic or None for the site default, subclass or None for the site default: Sword Master)
BUILDS = {
    "haste": (HASTE, None, None),
    "haste-hammer": (HASTE, HAMMER, None),
    "arcane": (ARCANE, None, None),
    "support": (ARCANE, HAMMER, None),             # the user's support build: Arcane set + Greathammer
    "support-hp": (ARCANE_HP, HAMMER, None),       # same with HP armor
}
# warrior subclasses on the support build (no warrior subclass heals or buffs allies; these are the closest:
# Gladiator's team-wide defense shred, and the defensive ones that keep her and her barrier up)
SUBCLASSES = {"gladiator": 40202, "knight": 40203, "vanguard": 40301, "berserker": 40303, "fighter": 40101,
              "arcane-duelist": 40201}
SLOTS = ["arachne", "chiron"]


def load(p):
    with open(p) as f:
        return json.load(f)


def write(d, tid, name, side):
    os.makedirs(d, exist_ok=True)
    with open(os.path.join(d, tid + ".json"), "w") as f:
        json.dump({"id": tid, "base": "green-kurumi", "name": name, "side": side}, f, indent=1)
        f.write("\n")


def tohka(build, sub=None):
    gear, relic, sc = BUILDS[build]
    h = {"hero": "tohka-yatogami", "gear": dict(gear)}
    if relic:
        h["np"] = dict(relic)
    if sub or sc:
        h["subclass"] = sub or sc
    return h


def swap(side, slot, hero):
    s = copy.deepcopy(side)
    i = next(i for i, h in enumerate(s["heroes"]) if h["hero"] == slot)
    old = s["heroes"][i]
    s["heroes"][i] = {**hero, **{k: old[k] for k in ("pos", "order") if k in old}}
    return s


def main():
    side = load(HOST)["side"]
    out = os.path.join(ROOT, "tohka-green")
    write(out, "g24--base", "Green Kurumi (base)", side)
    for slot in SLOTS:
        for b in BUILDS:
            write(out, f"g24--{slot}--{b}", f"Tohka ({b}) for {slot}", swap(side, slot, tohka(b)))
    for name, sid in SUBCLASSES.items():
        write(out, f"g24--arachne--support--{name}", f"Tohka (support, {name}) for arachne",
              swap(side, "arachne", tohka("support", sid)))
    ab = os.path.join(ROOT, "ablate")
    write(ab, "a24--base", "Green Kurumi (base)", side)
    for slot in SLOTS:
        write(ab, f"a24--{slot}--haste", f"Tohka (haste) for {slot}", swap(side, slot, tohka("haste")))
    print("written", len(os.listdir(out)), "+", len(os.listdir(ab)))


if __name__ == "__main__":
    main()
