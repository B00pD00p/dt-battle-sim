#!/usr/bin/env python3
"""Round v29 (planned 2026-12-10): Xuan Wu's survival in global Blue Tohka, her own build only.

User (2026-12-10): Xuan Wu falls at about 23 s in Blue vs Green (round v27 base: alive at the end 19%, fights 35 s),
earlier than Green's Caesar (25 s, alive 42%) although she takes less damage (37M vs 52M). Test her build: other
subclasses (she stays on Guardian unless one is clearly better: "it suits her very well"), gear sets, substat lines
and the defense aura's sub-slot inlays. Nothing else in Blue changes (the inlays are team-wide by nature).

Every variant changes one thing in teams-global/blue-tohka.json and plays only global Green (both sides, 24 seeds =
48 battles). Report: python3 -I experiments/v29/xw_report.py results/v29-<block>.jsonl (Xuan Wu's time on the field
and survival next to the margin). Start-of-battle stats per variant: node experiments/v29/xw_stats.mjs.

  sub/    x29s--*: the other 10 guardian subclasses (base = Guardian, the site default she already runs)
  gear/   x29g--*: armor sets, weapons, accessories, 2-piece weapon + accessory sets, the 11 other generic relics
  lines/  x29l--*: gear substat lines on her (6 and 12 of HP / PDef / MDef / Crit Resist / Block, two mixes)
  inlay/  x29i--*: the second sub-slot of the defense aura (Reflect Aura host; Master Damage Reduction stays in the first)
Run from the repo root: python3 -I experiments/v29/make.py
"""
import copy, json, os

ROOT = "experiments/v29"
HOST = "teams-global/blue-tohka.json"
GREEN = "teams-global/green-kurumi.json"
XW = "xuanwu"

SUBCLASSES = ["Shield Guard", "Royal Guard", "Standard Bearer", "Centurion", "Veteran", "Martyr",
              "Vanguard Warrior", "Templar", "Lionheart Knight", "Avenger"]
# base: armor HP (4 x +10% HP), weapon Flamelord's Sword (HP set, +10% HP), accessory Spirit Turtle Talisman
# (Longevity: +40% HP, -16% ATK), relic Dwarven Warhammer
ARMOR = {
    "armor-pdef": "Physical Defense", "armor-mdef": "Magic Defense",
    "armor-hp+pdef": ["HP", "Physical Defense"], "armor-hp+mdef": ["HP", "Magic Defense"],
    "armor-critres": "Crit Resist", "armor-hp+critres": ["HP", "Crit Resist"],
    "armor-block": "Block", "armor-hp+block": ["HP", "Block"],
}
WEAPON = {
    "weapon-quenched-warblade": "Quenched Warblade",     # PDef set piece, +10% PDef
    "weapon-sages-staff": "Sage's Staff",                # MDef set piece, +10% MDef
    "weapon-curseblade": "Curseblade",                   # Demon Slayer: +24% MDef, +8% AS
    "weapon-meow-meow-fist": "Invincible Meow-Meow Fist",  # Swift Strike: +32% AS, -20% ATK (user's earlier pick)
    "weapon-bloodseeker": "Bloodseeker Sword",           # Bloodthirst: +20% ATK, +8% Lifesteal
}
ACCESSORY = {
    "acc-flamelords-proof": "Flamelord's Proof",         # HP set piece, +10% HP
    "acc-thorns": "Thorns of Rejection",                 # +24% PDef, +8% Counter Damage
    "acc-sacred-tree": "Blessing of the Sacred Tree",    # +20% HP, +120 Dodge
    "acc-dragon-scale": "Ancient Dragon Scale",          # +240 Block, +12% Shield Efficiency
    "acc-moonlight-flask": "Moonlight Flask",            # +24% MDef, +12% healing received
    "acc-braves-medal": "Brave's Medal",                 # +16% Healing, +16% Shield Efficiency
    "acc-box-of-pain": "Box of Pain",                    # +48% PDef, -16% MDef
    "acc-magic-mirror": "Magic Mirror of the Soul",      # +48% MDef, -16% PDef
}
PAIR = {  # 2-piece sets in weapon + accessory
    "set-energy": "Energy",    # +20% HP, +1 initial Overdrive Point
    "set-arcane": "Arcane",    # +15% HP, Overdrive cost -1
    "set-wild": "Wild",        # +10% HP, 1.5% Max HP per second
    "set-order": "Order",      # +24% PDef / MDef, debuff duration -24%
}
RELICS = ["star_crystal_greatsword", "star_crystal_spear", "star_crystal_bow", "star_crystal_greathammer",
          "dwarven_musket", "dwarven_axe", "dwarven_codex", "elven_quiver", "elven_shortsword", "elven_greatshield",
          "sword_of_the_elf_king"]
LINES = {f"{k}{n}": {k: n} for k in ("hp", "pdef", "mdef", "critres", "block") for n in (6, 12)}
LINES.update({"hp6+pdef6": {"hp": 6, "pdef": 6}, "hp6+mdef6": {"hp": 6, "mdef": 6}})
# defense aura sub-slots at 30M: 2 open; Master Damage Reduction in the first (user's standing assumption), Drain Aura
# in the second (tier default). Every other defense aura in the second, and the second left empty.
AGILITY_SUBS = ["brutality_aura", "crit_aura", "swiftstorm_aura", "master_damage_boost_aura"]  # the 30M tier's
INLAYS = ["physical_defense_aura", "magic_defense_aura", "dodge_aura", "block_aura", "crit_resist_aura", "healing_aura",
          "shield_aura", "physical_resistance_aura", "magic_block_aura", "parry_aura", "shield_resistance_aura",
          "shield_heal_aura", "drain_block_aura", "dodge_resist_aura", "shield_block_aura", "flash_heal_aura",
          "magic_resistance_aura", "bulwark_aura", "evasive_shield_aura", "vitality_aura", "shield_drain_aura"]


def clear(d):
    os.makedirs(d, exist_ok=True)
    for f in os.listdir(d):
        if f.endswith(".json"):
            os.remove(os.path.join(d, f))


def write(d, tid, name, side):
    with open(os.path.join(d, tid + ".json"), "w") as f:
        json.dump({"id": tid, "base": "blue-tohka", "name": name, "side": side}, f, indent=1)
        f.write("\n")


def xw(side, **change):
    """Copy of the side with Xuan Wu's entry changed; gear keys merge into her gear."""
    s = copy.deepcopy(side)
    h = next(h for h in s["heroes"] if h["hero"] == XW)
    for k, v in change.items():
        if k == "gear":
            h["gear"] = {**h.get("gear", {}), **v}
        else:
            h[k] = v
    return s


def main():
    side = json.load(open(HOST))["side"]
    h = next(h for h in side["heroes"] if h["hero"] == XW)
    assert "subclass" not in h and h["gear"] == {"armor": "HP", "weapon": "Flamelord's Sword", "accessory": "Spirit Turtle Talisman"}, h
    assert side["wyrm"]["spells"][1] == "reflect_aura", side["wyrm"]["spells"]
    os.makedirs(os.path.join(ROOT, "field-green"), exist_ok=True)
    with open(os.path.join(ROOT, "field-green", "green-kurumi.json"), "w") as f:
        f.write(open(GREEN).read())
    counts = {}

    d = os.path.join(ROOT, "sub"); clear(d)
    write(d, "x29s--base", "Blue Tohka (base; Xuan Wu on Guardian)", side)
    for name in SUBCLASSES:
        write(d, "x29s--" + name.lower().replace(" ", "-"), f"Blue Tohka: Xuan Wu on {name}", xw(side, subclass=name))
    counts["sub"] = len(SUBCLASSES)

    d = os.path.join(ROOT, "gear"); clear(d)
    write(d, "x29g--base", "Blue Tohka (base; Xuan Wu HP armor, Flamelord's Sword, Spirit Turtle Talisman, Dwarven Warhammer)", side)
    for k, v in ARMOR.items():
        write(d, "x29g--" + k, f"Blue Tohka: Xuan Wu armor {v}", xw(side, gear={"armor": v}))
    for k, v in WEAPON.items():
        write(d, "x29g--" + k, f"Blue Tohka: Xuan Wu weapon {v}", xw(side, gear={"weapon": v}))
    for k, v in ACCESSORY.items():
        write(d, "x29g--" + k, f"Blue Tohka: Xuan Wu accessory {v}", xw(side, gear={"accessory": v}))
    for k, v in PAIR.items():
        write(d, "x29g--" + k, f"Blue Tohka: Xuan Wu weapon + accessory {v} set", xw(side, gear={"weapon": v, "accessory": v}))
    for r in RELICS:
        write(d, "x29g--relic-" + r.replace("_", "-"), f"Blue Tohka: Xuan Wu relic {r}", xw(side, np={"id": r}))
    counts["gear"] = len(ARMOR) + len(WEAPON) + len(ACCESSORY) + len(PAIR) + len(RELICS)

    d = os.path.join(ROOT, "lines"); clear(d)
    write(d, "x29l--base", "Blue Tohka (base; no substat lines, like every other unit)", side)
    for k, v in LINES.items():
        write(d, "x29l--" + k, f"Blue Tohka: Xuan Wu substat lines {v}", xw(side, lines=v))
    counts["lines"] = len(LINES)

    d = os.path.join(ROOT, "inlay"); clear(d)
    write(d, "x29i--base", "Blue Tohka (base; Reflect Aura with Master Damage Reduction + Drain Aura inlaid)", side)
    for a in INLAYS + [None]:
        s = copy.deepcopy(side)
        s["account"] = {"subSpells": {"agility_aura": AGILITY_SUBS,
                                      "reflect_aura": ["master_damage_reduction_aura"] + ([a] if a else [])}}
        k = a.replace("_aura", "").replace("_", "-") if a else "master-only"
        write(d, "x29i--" + k, f"Blue Tohka: Reflect Aura with Master Damage Reduction + {a or 'nothing'} inlaid", s)
    counts["inlay"] = len(INLAYS) + 1
    print(counts, "variants;", sum(counts.values()) * 48, "battles at 24 seeds")


if __name__ == "__main__":
    main()
