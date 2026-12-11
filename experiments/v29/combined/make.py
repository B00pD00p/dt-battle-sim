#!/usr/bin/env python3
"""Round v29 follow-up (2026-12-10, user): Xuan Wu's survival in global Blue Tohka vs Green, the realistic pieces together.

  xc29--base              teams-global/blue-tohka.json
  xc29--L                 artifact loadout (round v27 follow-up): Dreamcatcher, Golden Fleece, Solomon's Ring, Anka Rune
                          in; Sword of Damocles, Necromancer's Codex, Flame of Olympus out
  xc29--L+sres            + Shield Resistance Aura in the defense aura's second sub-slot (Reflect host, Master Reduction kept)
  xc29--L+sheal           + Shield Heal Aura there instead
  xc29--L+sres+lines      + Xuan Wu 6 PDef + 6 Crit Resist substat lines
  positions (on L+sres+lines; current: Tohka 0 front, Xuan Wu 1 front, Azure Dragon 4 middle):
  xc29--pos-azure-front   Azure Dragon to 2 (front): three in front, all under Golden Fleece
  xc29--pos-swap          Tohka to 4 (middle), Azure Dragon to 0 (front)
  xc29--pos-tohka-mid     Tohka to 3 (middle), Azure stays in the middle: Xuan Wu alone in front
Master inlays stay in everywhere. Run from the repo root: python3 -I experiments/v29/combined/make.py
"""
import copy, json, os

D = "experiments/v29/combined/variants"
base = json.load(open("teams-global/blue-tohka.json"))["side"]
loadout = json.load(open("experiments/v27/followup/b27a--claude-loadout.json"))["side"]["wyrm"]["artifacts"]
AGI = ["brutality_aura", "crit_aura", "swiftstorm_aura", "master_damage_boost_aura"]
MDR = "master_damage_reduction_aura"


def H(s, slug):
    return next(h for h in s["heroes"] if h["hero"] == slug)


def inlay(s, aura):
    s["account"] = {**s.get("account", {}), "subSpells": {"agility_aura": AGI, "reflect_aura": [MDR, aura]}}


V = {}
V["base"] = copy.deepcopy(base)
s = copy.deepcopy(base); s["wyrm"]["artifacts"] = list(loadout); V["L"] = s
s = copy.deepcopy(V["L"]); inlay(s, "shield_resistance_aura"); V["L+sres"] = s
s = copy.deepcopy(V["L"]); inlay(s, "shield_heal_aura"); V["L+sheal"] = s
s = copy.deepcopy(V["L+sres"]); H(s, "xuanwu")["lines"] = {"pdef": 6, "critres": 6}; V["L+sres+lines"] = s
assert H(base, "tohka-yatogami")["pos"] == 0 and H(base, "xuanwu")["pos"] == 1 and H(base, "azure-dragon")["pos"] == 4
s = copy.deepcopy(V["L+sres+lines"]); H(s, "azure-dragon")["pos"] = 2; V["pos-azure-front"] = s
s = copy.deepcopy(V["L+sres+lines"]); H(s, "tohka-yatogami")["pos"] = 4; H(s, "azure-dragon")["pos"] = 0; V["pos-swap"] = s
s = copy.deepcopy(V["L+sres+lines"]); H(s, "tohka-yatogami")["pos"] = 3; V["pos-tohka-mid"] = s
os.makedirs(D, exist_ok=True)
for f in os.listdir(D):
    if f.endswith(".json"):
        os.remove(os.path.join(D, f))
for k, s in V.items():
    with open(os.path.join(D, f"xc29--{k}.json"), "w") as f:
        json.dump({"id": f"xc29--{k}", "base": "blue-tohka", "name": f"Blue Tohka: {k}", "side": s}, f, indent=1)
        f.write("\n")
print(sorted(os.listdir(D)))
