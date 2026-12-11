#!/usr/bin/env python3
"""Round v31 (planned 2026-12-10, after round v30): the user's global Otherworld against the optimized global field. 30M, global.

User (2026-12-10): Kotori (front), Asmodeus (middle row), Faust (center), Spimo and Loki (back), and Poseidon or
Gullveig in the last slot. Default: Asmodeus's Overdrive first, Faust's and Poseidon's off; Asmodeus's, Loki's and
Poseidon's NPs aren't on global; Kotori on the user's build (HP armor, Meow-Meow Fist, Spirit Turtle Talisman, Martyr,
Greathammer); everyone else on the simulator's default build; wyrm, wyrmspells, inlays and artifacts as the global
Otherworld. Asked for: artifacts, Overdrive orders and wyrmspells; Loki on Crit Damage gear; Poseidon's weapon and
accessory; lots of gear on Faust; tested several changes at once (the multi-change screen).

  field/      the optimized global field (the best measured realistic version of each team; see README).
  base/       the two default teams (Poseidon, Gullveig): the anchor, 8 seeds against the field.
  screen-poseidon/, screen-gullveig/   multi-change screens written by analysis/screen_design.py from
              spec-poseidon.json / spec-gullveig.json (120 random combinations + the base each).
Run from the repo root: python3 -I experiments/v31/make.py
"""
import copy, json, os, subprocess, sys

ROOT = "experiments/v31"
OW = json.load(open("teams-global/ow-global.json"))["side"]
KOTORI = {"gear": {"armor": "HP", "weapon": "Invincible Meow-Meow Fist", "accessory": "Spirit Turtle Talisman"},
          "subclass": "Martyr", "np": {"id": "star_crystal_greathammer"}}
SUBSPELLS = {"agility_aura": ["brutality_aura", "crit_aura", "swiftstorm_aura", "master_damage_boost_aura"]}


def team(flex):
    heroes = [
        {"hero": "kotori-itsuka", "pos": 1, "order": 4, **copy.deepcopy(KOTORI)},
        {"hero": "asmodeus", "pos": 3, "order": 0},
        {"hero": "faust", "pos": 4, "order": 5, "odOff": True},
        {"hero": "spimo", "pos": 6, "order": 1},
        {"hero": flex, "pos": 7, "order": 2},
        {"hero": "loki", "pos": 8, "order": 3},
    ]
    if flex == "poseidon":
        heroes[4]["odOff"] = True
    return {"wyrm": copy.deepcopy(OW["wyrm"]), "heroes": heroes}


def write(d, tid, base, name, side, notes=None):
    os.makedirs(d, exist_ok=True)
    doc = {"id": tid, "base": base, "name": name}
    if notes:
        doc["notes"] = notes
    doc["side"] = side
    with open(os.path.join(d, tid + ".json"), "w") as f:
        json.dump(doc, f, indent=1)
        f.write("\n")


def load(path):
    return json.load(open(path))["side"]


def field():
    d = os.path.join(ROOT, "field")
    if os.path.isdir(d):
        for f in os.listdir(d):
            os.remove(os.path.join(d, f))
    # Blue: round v29 follow-up's best (Tohka 4 / Azure Dragon 0, artifact loadout, Shield Resistance inlay, Xuan Wu lines)
    blue = load("experiments/v29/combined/variants/xc29--pos-swap.json")
    write(d, "blue-opt", "blue-tohka", "Blue Tohka, round v29 best (+1.00 vs Green, +0.26 vs the field)", blue)
    # Green: Kurumi back-middle (swap with Artemis) + Ares for Arachne (round v22, +0.34)
    g = load("teams-global/green-kurumi.json")
    k = next(h for h in g["heroes"] if h["hero"] == "kurumi-tokisaki"); a = next(h for h in g["heroes"] if h["hero"] == "artemis")
    k["pos"], a["pos"] = a["pos"], k["pos"]
    i = next(i for i, h in enumerate(g["heroes"]) if h["hero"] == "arachne")
    g["heroes"][i] = {"hero": "ares", "pos": g["heroes"][i]["pos"], "order": g["heroes"][i]["order"]}
    write(d, "green-opt", "green-kurumi", "Green Kurumi: Kurumi back-middle + Ares for Arachne (round v22)", g)
    # Red: Drain Aura as the defense host (round v22 lead, +0.15); Poseidon without his NP (not on global)
    r = load("teams-global/red-poseidon.json")
    r["wyrm"]["spells"][1] = "drain_aura"
    write(d, "red-opt", "red-poseidon", "Red: Drain Aura host (round v22 lead)", r)
    # Dark: Ares for Crassus (round v19, +0.24)
    dk = load("teams-global/dark-global.json")
    i = next(i for i, h in enumerate(dk["heroes"]) if h["hero"] == "crassus")
    dk["heroes"][i] = {"hero": "ares", "pos": dk["heroes"][i]["pos"], "order": dk["heroes"][i]["order"]}
    write(d, "dark-opt", "dark-global", "Dark: Ares for Crassus (round v19)", dk)
    # XW carry: Azure Dragon on Crusader + Artemis for Scheherazade (round v25 leads, not yet tested together)
    x = load("teams-global/xw-carry.json")
    next(h for h in x["heroes"] if h["hero"] == "azure-dragon")["subclass"] = 40302  # Crusader (unnamed in the site's catalog)
    i = next(i for i, h in enumerate(x["heroes"]) if h["hero"] == "scheherazade")
    x["heroes"][i] = {"hero": "artemis", "pos": x["heroes"][i]["pos"], "order": x["heroes"][i]["order"]}  # as round v25's ophelia+artemis
    write(d, "xw-opt", "xw-carry", "XW carry: Azure Dragon Crusader + Artemis for Scheherazade (round v25 leads)", x)
    # Otherworld: Loki for Lupin (Lupin isn't out on global until 2026-12-31; round v19 +0.10)
    o = load("teams-global/ow-global.json")
    i = next(i for i, h in enumerate(o["heroes"]) if h["hero"] == "lupin")
    o["heroes"][i] = {"hero": "loki", "pos": o["heroes"][i]["pos"], "order": o["heroes"][i]["order"]}
    write(d, "ow-opt", "ow-global", "Global Otherworld: Loki for Lupin (round v19)", o)


def hero(slug, **fields):
    return {"hero": {slug: fields}}


def gear(slug, **g):
    return hero(slug, gear=g)


def common_groups():
    return {
        "defense-aura": [
            {"name": "reflect+shield-res", "account": {"subSpells": {**SUBSPELLS, "reflect_aura": ["master_damage_reduction_aura", "shield_resistance_aura"]}}},
            {"name": "reflect+shield-heal", "account": {"subSpells": {**SUBSPELLS, "reflect_aura": ["master_damage_reduction_aura", "shield_heal_aura"]}}},
            {"name": "drain-host", "spells": {"1": "drain_aura"}},
            {"name": "physres-host+drain", "spells": {"1": "physical_resistance_aura"}, "account": {"subSpells": {**SUBSPELLS, "physical_resistance_aura": ["master_damage_reduction_aura", "drain_aura"]}}},
            {"name": "magicblock-host+drain", "spells": {"1": "magic_block_aura"}, "account": {"subSpells": {**SUBSPELLS, "magic_block_aura": ["master_damage_reduction_aura", "drain_aura"]}}},
            {"name": "physres-host+shield-res", "spells": {"1": "physical_resistance_aura"}, "account": {"subSpells": {**SUBSPELLS, "physical_resistance_aura": ["master_damage_reduction_aura", "shield_resistance_aura"]}}},
        ],
        "roar": [{"name": "reincarnation-roar", "spells": {"2": "reincarnation_roar"}}],
        "special": [{"name": "graveyard-guardian", "spells": {"3": "graveyard_guardian"}}],
        "trident-slot": [
            {"name": "trident>dreamcatcher", "artifacts": {"drop": ["sea_gods_trident"], "add": ["dreamcatcher"]}},
            {"name": "trident>solomon+sages", "artifacts": {"drop": ["sea_gods_trident"], "add": ["solomons_ring", "sages_stone"]}},
        ],
        "spear-slot": [{"name": "spear>midas+dagda", "artifacts": {"drop": ["spear_of_longinus"], "add": ["midass_hand", "dagdas_cauldron"]}}],
        "cupid-slot": [
            {"name": "cupid>orpheus", "artifacts": {"drop": ["cupids_arrow"], "add": ["orpheus_lyre"]}},
            {"name": "cupid>codex", "artifacts": {"drop": ["cupids_arrow"], "add": ["necromancers_codex"]}},
        ],
        "od-order": [
            {"name": "spimo-first", **hero("spimo", order=-1)},
            {"name": "loki-first", **hero("loki", order=-1)},
            {"name": "kotori-first", **hero("kotori-itsuka", order=-1)},
            {"name": "asmo-last", **hero("asmodeus", order=9)},
        ],
        "faust-od": [
            {"name": "faust-od-first", **hero("faust", odOff=False, order=-2)},
            {"name": "faust-od-last", **hero("faust", odOff=False, order=10)},
        ],
        "loki-armor": [{"name": f"loki-{a.lower().replace(' ', '-')}", **gear("loki", armor=a)} for a in ("Crit Damage", "Crit", "Attack")],
        "loki-wa": [
            {"name": "loki-touch+eagle", **gear("loki", weapon="Touch of the Undying Flame", accessory="Eagle Warrior Portrait")},
            {"name": "loki-holysword+eagle", **gear("loki", weapon="Infinite Holy Sword", accessory="Eagle Warrior Portrait")},
            {"name": "loki-lastwhisper+seal", **gear("loki", weapon="Last Whisper", accessory="Dragonblood Seal")},
        ],
        "faust-armor": [{"name": f"faust-{a.lower().replace(' ', '-')}", **gear("faust", armor=a)} for a in ("Crit Damage", "Crit", "Haste", "Attack Speed")],
        "faust-wa": [
            {"name": "faust-lastwhisper+eagle", **gear("faust", weapon="Last Whisper", accessory="Eagle Warrior Portrait")},
            {"name": "faust-touch+eagle", **gear("faust", weapon="Touch of the Undying Flame", accessory="Eagle Warrior Portrait")},
            {"name": "faust-holysword+eagle", **gear("faust", weapon="Infinite Holy Sword", accessory="Eagle Warrior Portrait")},
            {"name": "faust-arcane", **gear("faust", weapon="Arcane", accessory="Arcane")},
            {"name": "faust-lastwhisper+seal", **gear("faust", weapon="Last Whisper", accessory="Dragonblood Seal")},
        ],
        "faust-sub": [{"name": f"faust-{s.lower().replace(' ', '-')}", **hero("faust", subclass=s)} for s in ("Elementalist", "Rune Mage", "Arcane Master")],
        "kotori-sub": [{"name": f"kotori-{s.lower()}", **hero("kotori-itsuka", subclass=s)} for s in ("Guardian", "Templar", "Shield Guard", "Standard Bearer", "Lionheart Knight", "Avenger")],
        "kotori-relic": [{"name": "kotori-greatshield", **hero("kotori-itsuka", np={"id": "elven_greatshield"})}],
    }


def specs():
    out = {}
    g = common_groups()
    g["poseidon-od"] = [{"name": "poseidon-od-on", **hero("poseidon", odOff=False)}]
    g["poseidon-wa"] = [
        {"name": "poseidon-lastwhisper+eagle", **gear("poseidon", weapon="Last Whisper", accessory="Eagle Warrior Portrait")},
        {"name": "poseidon-arcane", **gear("poseidon", weapon="Arcane", accessory="Arcane")},
        {"name": "poseidon-touch+eagle", **gear("poseidon", weapon="Touch of the Undying Flame", accessory="Eagle Warrior Portrait")},
        {"name": "poseidon-holysword+seal", **gear("poseidon", weapon="Infinite Holy Sword", accessory="Dragonblood Seal")},
        {"name": "poseidon-energy", **gear("poseidon", weapon="Energy", accessory="Energy")},
    ]
    g["poseidon-armor"] = [{"name": f"poseidon-{a.lower().replace(' ', '-')}", **gear("poseidon", armor=a)} for a in ("Crit Damage", "Haste", "Crit")]
    out["poseidon"] = g
    g = common_groups()
    g["gullveig-od"] = [{"name": "gullveig-od-off", **hero("gullveig", odOff=True)}]
    g["gullveig-wa"] = [
        {"name": "gullveig-lastwhisper+eagle", **gear("gullveig", weapon="Last Whisper", accessory="Eagle Warrior Portrait")},
        {"name": "gullveig-touch+eagle", **gear("gullveig", weapon="Touch of the Undying Flame", accessory="Eagle Warrior Portrait")},
    ]
    g["gullveig-armor"] = [{"name": f"gullveig-{a.lower().replace(' ', '-')}", **gear("gullveig", armor=a)} for a in ("Crit Damage", "Attack")]
    out["gullveig"] = g
    return out


def main():
    field()
    d = os.path.join(ROOT, "base")
    os.makedirs(d, exist_ok=True)
    notes = "User's global Otherworld (2026-12-10). Default: Asmodeus Overdrive first, Faust's (and Poseidon's) off."
    for flex in ("poseidon", "gullveig"):
        write(d, f"ow31-{flex}", f"ow31-{flex}", f"User's Otherworld with {flex} (default)", team(flex), notes)
    for flex, groups in specs().items():
        spec = {"base": os.path.join(ROOT, "base", f"ow31-{flex}.json"), "prefix": f"s31{flex[0]}", "variants": 120, "seed": 31,
                "tier": "30m", "_about": f"Round v31: the user's Otherworld with {flex}, multi-change screen (make.py).", "groups": groups}
        p = os.path.join(ROOT, f"spec-{flex}.json")
        with open(p, "w") as f:
            json.dump(spec, f, indent=1)
            f.write("\n")
        subprocess.run([sys.executable, "-I", "analysis/screen_design.py", p, os.path.join(ROOT, f"screen-{flex}")], check=True)


if __name__ == "__main__":
    main()
