"""Round v56: how much the collected relics (the engine's "goddess rooms", data GoddessArtifact /
GoddessRoomStar) move battles. Writes experiments/v56/teams/ (ids v56-<team>--base / --low / --mid / --high, for analysis/paired.py): each global field team (teams-global/) with no
relics and with the best relic in all 9 slots at three levels, given through account.patch.Rooms (the engine
reads PlayerDetail.Rooms.RoomList[].SlotsList / ArtifactsList; hero attr step 16, every mode).

Relics (one per slot, the UR versions that give the most ATK% / HP%; series 1 = slot 1, 2 = slots 2-3,
3 = slots 4-6, 4 = slots 7-9). Value = (base + (grade - 1) x base / 10) x StarScale (GoddessRoomStar: star 0
x1.0 ... star 7 x4.2), grade = the slot grade of the relic's series:
  slot 1 830551 ATK pool 110 +6     slot 2 830452 110 +6      slot 3 830453 HP pool 310 +6
  slot 4 830454 110 +5, archers +708 flat ATK   slot 5 830455 310 +5, guardians +6,424 flat HP
  slot 6 830456 PDef pool 410 +10, priests +5,138 HP   slot 7 830457 110 +5, mages +734 ATK
  slot 8 830458 310 +5, warriors +1,220 MDef   slot 9 830459 MDef pool 510 +10, assassins +976 PDef
So at grade 1, star 0: +22 in pool 110 (ATK%), +22 in 310 (HP%), +10 in 410 / 510 (PDef% / MDef%); the 30M
pools 110 / 310 are already about 720 / 575, so that is about +1.3% ATK and +3.5% HP.
Levels (the max grade isn't in the data; 10 is a guess): low = grade 1, star 0 (x1.0); mid = grade 5, star 3
(x3.08); high = grade 10, star 7 (x7.98).
Run from the repo root: python3 -I experiments/v56/make.py
"""
import json, os, glob
ROOT = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(ROOT, 'teams')
RELICS = [830551, 830452, 830453, 830454, 830455, 830456, 830457, 830458, 830459]
LEVELS = {'low': (1, 0), 'mid': (5, 3), 'high': (10, 7)}

def rooms(grade, star):
    return {'RoomList': [{'SlotsList': [{'SlotType': s, 'Grade': grade} for s in (1, 2, 3, 4)],
                          'ArtifactsList': [{'ArtifactId': a, 'ArtifactStar': star} for a in RELICS]}]}

os.makedirs(OUT, exist_ok=True)
for f in sorted(glob.glob('teams-global/*.json')):
    team = json.load(open(f))
    base = os.path.splitext(os.path.basename(f))[0]
    variants = {'none': None, **{k: rooms(*v) for k, v in LEVELS.items()}}
    for name, r in variants.items():
        t = json.loads(json.dumps(team))
        t['name'] = f"{team.get('name', base)} | relics {name}"
        vid = 'base' if name == 'none' else name
        t['id'] = f'v56-{base}--{vid}'
        if r is not None:
            t['side'].setdefault('account', {})['patch'] = {'Rooms': r}
        json.dump(t, open(os.path.join(OUT, f"{t['id']}.json"), 'w'), indent=1)
print(len(os.listdir(OUT)), 'files in', OUT)

# Part B (user, 2026-12-18): both sides with the same relics. sym/<level>/ holds the 6 global teams under their own
# file names (so league ids match across levels), each with that level's relics (none = no relics). A league per
# level on the same seeds shows whether equal relics change which team wins a matchup.
for level in ['none', *LEVELS]:
    d = os.path.join(ROOT, 'sym', level)
    os.makedirs(d, exist_ok=True)
    for f in sorted(glob.glob('teams-global/*.json')):
        t = json.load(open(f))
        if level != 'none':
            t['side'].setdefault('account', {})['patch'] = {'Rooms': rooms(*LEVELS[level])}
        json.dump(t, open(os.path.join(d, os.path.basename(f)), 'w'), indent=1)
print('sym leagues in', os.path.join(ROOT, 'sym'))
