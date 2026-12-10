#!/usr/bin/env python3
"""Round v28 (planned 2026-12-10): how to build Kotori to generate Ignite, in the user's Otherworld team and across
the global field. 30M, global field (teams-global/), read with sim/kotori_probe.mjs (margin plus the mechanism:
rebirths, Flame Shrouds, Ignites, diamond shred stacks, Martyr triggers).

User (2026-12-10): Kotori is a cheap tank whose value comes from her diamond talent (every Ignite she applies stacks
-2% PDef / MDef, -1% Healing Received on the target, 50 stacks, permanent). Her basics only Ignite during Flame Shroud
(10 s at the start and after each Regeneration Form), so she "wants to die": every rebirth restarts the Ignite window,
and Martyr fires on every fatal hit, rebirths included. Most players will run Guardian + full HP; the user expects
attack speed (Invincible Meow-Meow Fist, maybe Attack Speed armor with Spirit Turtle Talisman) + Martyr to be better,
with Star Crystal Greathammer as the relic. His Otherworld team: Kotori, Asmodeus (no global NP), Spimo, Loki (no
global NP), Faust, and one of Poseidon / Azure Dragon / Gullveig (Azure Dragon is needed most on other teams).

  ow/     k28o--*: the user's Otherworld (Poseidon flex) with Kotori's builds; base = the common build (Guardian, HP
          armor, Flamelord's Sword, Spirit Turtle Talisman, Greathammer). The user's build and the steps between the
          two, the site default, the other guardian subclasses and every generic relic on the user's build, and the
          Azure Dragon / Gullveig flex with both builds.
  od/     k28d--*: Overdrive-order screen of the same team on the user's build (each unit off / first; standing test for
          a new team). The order in the base is a guess.
  cross/  k28<team>--*: Kotori with the common and the user's build in each global team's front-line slot (Green for
          Caesar, Dark for Pompey, Red for Salome, Blue for Xuan Wu, Otherworld for Salome), next to an exact copy of
          the team (--base). XW carry is left out: its front line (Xuan Wu, the dwarf's Morale, Azure Dragon) is its core.
Run from the repo root: python3 -I experiments/v28/make.py
"""
import copy, json, os

ROOT = "experiments/v28"
OW = json.load(open("teams-global/ow-global.json"))["side"]

COMMON = {"gear": {"armor": "HP", "weapon": "Flamelord's Sword", "accessory": "Spirit Turtle Talisman"},
          "subclass": "Guardian", "np": {"id": "star_crystal_greathammer"}}
USER = {"gear": {"armor": "Attack Speed", "weapon": "Invincible Meow-Meow Fist", "accessory": "Spirit Turtle Talisman"},
        "subclass": "Martyr", "np": {"id": "star_crystal_greathammer"}}
DEFAULT = None  # set below: the user's standing Kotori build (2026-12-10)
SITE = {}  # simulator default: HP armor, Flamelord's Sword, Spirit Turtle Talisman, Templar, Elven Greatshield


def with_(build, **kw):
    b = copy.deepcopy(build)
    for k, v in kw.items():
        if k in ("armor", "weapon", "accessory"):
            b["gear"][k] = v
        else:
            b[k] = v
    return b


# User (2026-12-10, after the core block): Kotori's default build for his teams is HP armor, Invincible Meow-Meow Fist,
# Spirit Turtle Talisman, Martyr, Star Crystal Greathammer (more HP also means bigger Greathammer heals). The subclass,
# relic, flex, Overdrive-order and cross-faction blocks use it.
DEFAULT = with_(USER, armor="HP")

STEPS = {  # the steps between the common and the user's build, one change at a time from either end
    "user": USER,
    "user-guardian": with_(USER, subclass="Guardian"),
    "user-hp-armor": with_(USER, armor="HP"),                     # Meow-Meow Fist + Martyr on HP armor
    "user-no-paw": with_(USER, weapon="Flamelord's Sword"),       # Attack Speed armor + Martyr without the Fist
    "common-martyr": with_(COMMON, subclass="Martyr"),
    "common-paw": with_(COMMON, weapon="Invincible Meow-Meow Fist"),
    "site-default": SITE,
}
SUBCLASSES = ["Shield Guard", "Standard Bearer", "Templar", "Lionheart Knight", "Avenger"]  # Martyr / Guardian above
RELICS = ["star_crystal_greatsword", "star_crystal_spear", "star_crystal_bow", "dwarven_musket", "dwarven_warhammer",
          "dwarven_axe", "dwarven_codex", "elven_quiver", "elven_shortsword", "elven_greatshield", "sword_of_the_elf_king"]
CROSS = {"green": ("teams-global/green-kurumi.json", "caesar"), "dark": ("teams-global/dark-global.json", "pompey"),
         "red": ("teams-global/red-poseidon.json", "salome"), "blue": ("teams-global/blue-tohka.json", "xuanwu"),
         "ow": ("teams-global/ow-global.json", "salome")}


def clear(d):
    os.makedirs(d, exist_ok=True)
    for f in os.listdir(d):
        if f.endswith(".json"):
            os.remove(os.path.join(d, f))


def write(d, tid, base, name, side, notes=None):
    doc = {"id": tid, "base": base, "name": name}
    if notes:
        doc["notes"] = notes
    doc["side"] = side
    with open(os.path.join(d, tid + ".json"), "w") as f:
        json.dump(doc, f, indent=1)
        f.write("\n")


def kotori(pos, order, build):
    return {"hero": "kotori-itsuka", "pos": pos, "order": order, **copy.deepcopy(build)}


def ow_team(build, flex="poseidon"):
    """The user's Otherworld. Slots follow ow-global (Kotori in Salome's front-middle slot, Asmodeus 3, Spimo 6) and
    the TW Otherworld (Loki back corner 8); Faust middle (her NP hits the enemy column across), flex back-middle.
    Azure Dragon (warrior) takes the middle slot and Faust moves back. Formation, Overdrive order and the common build confirmed by the user (2026-12-10)."""
    s = {"wyrm": copy.deepcopy(OW["wyrm"]), "heroes": [
        kotori(1, 5, build),
        {"hero": "asmodeus", "pos": 3, "order": 2},
        {"hero": "faust", "pos": 4, "order": 0},
        {"hero": "spimo", "pos": 6, "order": 1},
        {"hero": flex, "pos": 7, "order": 3},
        {"hero": "loki", "pos": 8, "order": 4},
    ]}
    if flex == "azure-dragon":
        s["heroes"][2]["pos"], s["heroes"][4]["pos"] = 7, 4
    return s


def main():
    notes = "User's Otherworld (2026-12-10): Kotori, Asmodeus and Loki (no global NPs: sim/np-availability.json), Spimo, Faust, flex."
    d = os.path.join(ROOT, "ow"); clear(d)
    write(d, "k28o--base", "ow-kotori", "User's Otherworld, Kotori common build (Guardian, full HP, Greathammer)", ow_team(COMMON), notes)
    n = 1
    for k, b in STEPS.items():
        write(d, f"k28o--{k}", "ow-kotori", f"User's Otherworld, Kotori {k}", ow_team(b)); n += 1
    for sc in SUBCLASSES:
        k = sc.lower().replace(" ", "-")
        write(d, f"k28o--default-{k}", "ow-kotori", f"User's Otherworld, Kotori default build with {sc}", ow_team(with_(DEFAULT, subclass=sc))); n += 1
    for r in RELICS:
        write(d, f"k28o--default-relic-{r.replace('_', '-')}", "ow-kotori", f"User's Otherworld, Kotori default build with {r}",
              ow_team(with_(DEFAULT, np={"id": r}))); n += 1
    for flex in ("azure-dragon", "gullveig"):
        for k, b in (("common", COMMON), ("default", DEFAULT)):
            write(d, f"k28o--{flex}-{k}", "ow-kotori", f"User's Otherworld with {flex}, Kotori {k} build", ow_team(b, flex)); n += 1
    print("ow", n)

    d = os.path.join(ROOT, "od"); clear(d)
    side = ow_team(DEFAULT)
    write(d, "k28d--base", "ow-kotori-default", "User's Otherworld, Kotori default build (HP armor, Fist, Turtle, Martyr, Greathammer)", side, notes)
    n = 1
    lo = min(h["order"] for h in side["heroes"])
    for i, h in enumerate(side["heroes"]):
        s = copy.deepcopy(side); s["heroes"][i]["odOff"] = True
        write(d, f"k28d--{h['hero']}-od-off", "ow-kotori-default", f"{h['hero']} OD off", s); n += 1
        if h["order"] != lo:
            s = copy.deepcopy(side); s["heroes"][i]["order"] = lo - 1
            write(d, f"k28d--{h['hero']}-od-first", "ow-kotori-default", f"{h['hero']} OD first", s); n += 1
    print("od", n)

    d = os.path.join(ROOT, "cross"); clear(d)
    n = 0
    for tag, (f, slot) in CROSS.items():
        host = os.path.basename(f)[:-5]
        side = json.load(open(f))["side"]
        write(d, f"k28{tag}--base", host, f"{host} (base)", side); n += 1
        i = next(i for i, h in enumerate(side["heroes"]) if h["hero"] == slot)
        for k, b in (("common", COMMON), ("default", DEFAULT)):
            s = copy.deepcopy(side)
            old = s["heroes"][i]
            s["heroes"][i] = kotori(old["pos"], old.get("order", i), b)
            write(d, f"k28{tag}--kotori-{k}", host, f"{host}: Kotori ({k} build) for {slot}", s); n += 1
    print("cross", n)


if __name__ == "__main__":
    main()
