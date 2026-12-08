"""Round v23 block T: look for strong Tohka teams in the TW and global fields (user, 2026-12-08).

Tohka is always on her haste build (4 Haste armor, Last Whisper, Eagle Warrior Portrait), default subclass.
Writes experiments/v23/tohka-tw/ (vs teams-tw-field) and experiments/v23/tohka-g/ (vs teams-global):
  - drop-in: Tohka replaces each hero of each field team in turn, keeping that slot's position and Overdrive order;
  - shells: dedicated Tohka teams (gold wyrm with Radiant Smite + Rallying Roar, and Blue Tohka with the derived
    Overdrive order from round v22).
Run with python3 -I experiments/v23/make_tohka.py from the repo root.
"""
import copy, glob, json, os

TOHKA = {"hero": "tohka-yatogami",
         "gear": {"armor": "Haste", "weapon": "Last Whisper", "accessory": "Eagle Warrior Portrait"}}
ROOT = "experiments/v23"


def load(p):
    with open(p) as f:
        return json.load(f)


def write(d, team_id, base, name, side):
    os.makedirs(d, exist_ok=True)
    with open(os.path.join(d, team_id + ".json"), "w") as f:
        json.dump({"id": team_id, "base": base, "name": name, "side": side}, f, indent=1)
        f.write("\n")


def drop_ins(field_dir, out_dir, prefix):
    n = 0
    for path in sorted(glob.glob(os.path.join(field_dir, "*.json"))):
        team = load(path)
        tid = os.path.splitext(os.path.basename(path))[0]
        side = team["side"]
        if any(h["hero"] == "tohka-yatogami" for h in side["heroes"]):
            continue
        # The unchanged host on the same seeds, so every drop-in has a baseline (its mirror row is skipped).
        write(out_dir, f"{prefix}{tid}--base", tid, f"{team.get('name', tid)} (base)", side)
        for i, h in enumerate(side["heroes"]):
            s = copy.deepcopy(side)
            new = copy.deepcopy(TOHKA)
            new["pos"], new["order"] = h["pos"], h.get("order", i)
            s["heroes"][i] = new
            write(out_dir, f"{prefix}{tid}--tohka-for-{h['hero']}", tid,
                  f"{team.get('name', tid)}: Tohka for {h['hero']}", s)
            n += 1
    return n


def gold_shell(tank):
    """Sanctum Glory shell: Tohka front, a tank, Mimir middle, Artemis / Scheherazade / Ophelia back."""
    heroes = [
        dict(copy.deepcopy(TOHKA), pos=0, order=0),
        {"hero": tank, "pos": 1, "order": 3},
        {"hero": "mimir", "pos": 4, "order": 2},
        {"hero": "artemis", "pos": 6, "order": 1, "subclass": "Ranger"},
        {"hero": "scheherazade", "pos": 7, "order": 5},
        {"hero": "ophelia", "pos": 8, "order": 4},
    ]
    return {"wyrm": {"id": "heavenglow_dragon",
                     "spells": ["agility_aura", "reflect_aura", "rallying_roar", "radiant_smite"]},
            "heroes": heroes}


def main():
    a = drop_ins("teams-tw-field", f"{ROOT}/tohka-tw", "tw-")
    b = drop_ins("teams-global", f"{ROOT}/tohka-g", "g-")
    # Shells. Global: Blue Tohka as in the field (its base) and with round v22's derived Overdrive order
    # (Artemis, Ophelia, Tohka, Xuan Wu, Azure Dragon, Scheherazade: +0.17 on new battles), and the gold shell.
    blue = load("teams-global/blue-tohka.json")
    write(f"{ROOT}/tohka-g", "g-blue-tohka--base", "blue-tohka", "Blue Tohka (global)", blue["side"])
    s = copy.deepcopy(blue["side"])
    order = {"artemis": 0, "ophelia": 1, "tohka-yatogami": 2, "xuanwu": 3, "azure-dragon": 4, "scheherazade": 5}
    for h in s["heroes"]:
        h["order"] = order[h["hero"]]
    write(f"{ROOT}/tohka-g", "g-blue-tohka--derived-order", "blue-tohka",
          "Blue Tohka (global), round v22 derived Overdrive order", s)
    write(f"{ROOT}/tohka-g", "g-gold-tohka--xuanwu", "g-gold-tohka",
          "Gold Tohka: Xuan Wu, Mimir, Artemis, Scheherazade, Ophelia; Radiant Smite + Rallying Roar", gold_shell("xuanwu"))
    # TW: our Blue Tohka (TW version) and the gold shell with Athena (her Noble Phantasm is TW-only).
    tw_blue = load("teams/blue-tohka.json")
    write(f"{ROOT}/tohka-tw", "tw-blue-tohka--ours", "tw-blue-tohka", "Blue Tohka (ours, TW)", tw_blue["side"])
    g = gold_shell("athena")
    g["server"] = "tw"
    write(f"{ROOT}/tohka-tw", "tw-gold-tohka--athena", "tw-gold-tohka", "Gold Tohka with Athena (TW)", g)
    print(f"drop-ins: TW {a}, global {b}; shells: 3 global, 2 TW")


if __name__ == "__main__":
    main()
