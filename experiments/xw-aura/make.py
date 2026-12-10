#!/usr/bin/env python3
"""XW carry's defense aura, legal versions (2026-12-10).

User: only UR wyrmspells can hold inlays. teams-global/xw-carry.json inlaid Master Damage Reduction + Shield Heal into
Shield Aura (not UR, so no sub-slots). User: test legal setups and keep the best; the Master inlays always stay in.
UR defense auras (simulator data and dtwiki agree): Reflect, Drain, Physical Resistance, Magic Block. Each variant:
that host with Master Damage Reduction + one shield-efficiency aura in its two 30M sub-slots; Agility Aura unchanged
(4 inlays incl. Master Damage Boost).
Run from the repo root: python3 -I experiments/xw-aura/make.py
"""
import copy, json, os

D = "experiments/xw-aura/variants"
src = json.load(open("teams-global/xw-carry.json"))
side0 = src["side"]
assert side0["wyrm"]["spells"][1] == "shield_aura"
AGI = side0["account"]["subSpells"]["agility_aura"]
assert "master_damage_boost_aura" in AGI
MDR = "master_damage_reduction_aura"
V = [("reflect", "shield"), ("reflect", "shield_heal"), ("drain", "shield"), ("drain", "shield_heal"),
     ("physical_resistance", "shield"), ("magic_block", "shield")]
os.makedirs(D, exist_ok=True)
for f in os.listdir(D):
    if f.endswith(".json"):
        os.remove(os.path.join(D, f))
for host, sub in V:
    s = copy.deepcopy(side0)
    h, x = host + "_aura", sub + "_aura"
    s["wyrm"]["spells"][1] = h
    s["account"]["subSpells"] = {"agility_aura": AGI, h: [MDR, x]}
    tid = f"xwa--{host.replace('_', '-')}+{sub.replace('_', '-')}"
    with open(os.path.join(D, tid + ".json"), "w") as f:
        json.dump({"id": tid, "base": "xw-carry", "name": f"XW carry: {h} host, Master Reduction + {x} inlaid", "side": s}, f, indent=1)
        f.write("\n")
print(sorted(os.listdir(D)))
