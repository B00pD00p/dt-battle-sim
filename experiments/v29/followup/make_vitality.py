#!/usr/bin/env python3
"""Round v29 follow-up (2026-12-10, user): is Vitality Aura better as the defense-aura host or as an inlay on Reflect?

Blue Tohka (teams-global/blue-tohka.json), only the defense aura changes. 30M has two defense sub-slots; Master Damage
Reduction stays in the first (standing assumption).
  xv29--base          Reflect host  [Master Reduction, Drain]      (tier default; = x29i--base)
  xv29--reflect-vit   Reflect host  [Master Reduction, Vitality]   (= x29i--vitality)
  xv29--vit-reflect   Vitality host [Master Reduction, Reflect]
  xv29--vit-drain     Vitality host [Master Reduction, Drain]
Run from the repo root: python3 -I experiments/v29/followup/make_vitality.py
"""
import copy, json, os

D = "experiments/v29/followup/vitality"
AGI = ["brutality_aura", "crit_aura", "swiftstorm_aura", "master_damage_boost_aura"]
MDR = "master_damage_reduction_aura"
side0 = json.load(open("teams-global/blue-tohka.json"))["side"]
assert side0["wyrm"]["spells"][1] == "reflect_aura"
os.makedirs(D, exist_ok=True)
for f in os.listdir(D):
    if f.endswith(".json"):
        os.remove(os.path.join(D, f))
V = {"base": None,
     "reflect-vit": ("reflect_aura", "vitality_aura"),
     "vit-reflect": ("vitality_aura", "reflect_aura"),
     "vit-drain": ("vitality_aura", "drain_aura")}
for k, v in V.items():
    s = copy.deepcopy(side0)
    if v:
        host, sub = v
        s["wyrm"]["spells"][1] = host
        s["account"] = {"subSpells": {"agility_aura": AGI, host: [MDR, sub]}}
    name = "Blue Tohka (base: Reflect host, Master Reduction + Drain)" if not v else f"Blue Tohka: {v[0]} host, Master Reduction + {v[1]} inlaid"
    with open(os.path.join(D, f"xv29--{k}.json"), "w") as f:
        json.dump({"id": f"xv29--{k}", "base": "blue-tohka", "name": name, "side": s}, f, indent=1)
        f.write("\n")
print(sorted(os.listdir(D)))
