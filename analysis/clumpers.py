"""Units whose kits move or hold enemies in place: pulls / pushes (UniversalAction type 16 -> UniversalMove with
move_type 9 Traction / 10 knockback, or any move applied to enemies) and taunts (ForceTarget: action types 17 / 18,
buff factor types 10 / 11). For choosing Kurumi teammates that line enemies up for her piercing Zayins.
Usage: python3 -I analysis/clumpers.py [--all]   (--all also lists self-moves such as dashes)"""
import os, sys, json
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from dt import *

names = {int(k): v for k, v in json.load(open(os.path.join(HERE, '..', 'local', 'heroes.json'))).items()}
SHOW_ALL = '--all' in sys.argv
MOVE_TYPES = {9: 'pull (Traction)', 10: 'push'}


def walk(bs):
    """Yield (kind, detail, path) for every relevant action / factor reachable from battle skill bs."""
    seen = set()
    out = []

    def act(a, path, sel=None):
        if ('a', a) in seen: return
        seen.add(('a', a))
        A = row('UniversalAction', a)
        if not A: return
        t = A['action_type']
        if t == 16:
            M = row('UniversalMove', A.get('action_param_id')) or {}
            out.append(('move', dict(move=A.get('action_param_id'), move_type=M.get('move_type'), dist=M.get('distance'),
                                     time=M.get('time'), speed=M.get('speed'), sel=sel), path))
        elif t in (17, 18):
            out.append(('taunt-action', dict(action=a, type=t, param=A.get('action_param_id'), sel=sel), path))
        elif t == 5:
            buf(A.get('action_param_id'), path + [f'buff {A.get("action_param_id")}'], sel)
        elif t == 7:
            prj(A.get('action_param_id'), path + [f'prj {A.get("action_param_id")}'])

    def buf(b, path, sel=None):
        if ('b', b) in seen: return
        seen.add(('b', b))
        B = row('Buff', b)
        if not B: return
        life = ints(B['__BIN__life_circle'])
        for f in ints(B['__BIN__buff_factor']):
            F = row('BuffFactor', f)
            if not F: continue
            if F['factor_type'] in (10, 11):
                out.append(('taunt-buff', dict(buff=b, factor=f, type=F['factor_type'], life=life, sel=sel), path))
            for k in F:
                if k.startswith('__BIN__') and 'action' in k:
                    for x in ints(F[k]): act(x, path + [f'bf {f}'], F.get('select_target'))
            if F['factor_type'] == 16:   # BuffTrigger: param is a trigger id; follow its buffs if present
                pass

    def prj(p, path):
        P = row('Projectile', p)
        if not P: return
        for k in ('__BIN__logic_create', '__BIN__logic_in', '__BIN__logic_out', '__BIN__logic_trigger', '__BIN__logic_destroy'):
            for l in ints(P[k]):
                Lg = row('ProjectileLogic', l)
                if Lg:
                    for x in ints(Lg['__BIN__action']): act(x, path + [f'prj-logic {l}'], Lg.get('select_target'))

    B = row('BattleSkill', bs)
    if not B: return out
    for a in ints(B['__BIN__askill_id']):
        A = row('ASkill', a)
        if not A: continue
        for it in ints(A['__BIN__step_list']):
            I = row('ASkillItem', it)
            for f in ints(I['__BIN__askill_factor_id']):
                F = row('ASkillFactor', f)
                for x in ints(F['__BIN__action']): act(x, [f'askill {a} (type {A.get("skill_type")})'], F.get('select_target'))
    for p in ints(B['__BIN__pskill_id']):
        P = row('PSkill', p)
        if not P: continue
        for f in ints(P['__BIN__pskill_factor']):
            F = row('PSkillFactor', f)
            for x in ints(F['__BIN__action']): act(x, [f'pskill {p} (event {P["trigger_event"]})'], F.get('select_target'))
    return out


for hid, nm in sorted(names.items(), key=lambda x: x[1]):
    found = []
    for k in range(10):
        for bs in (hid * 10 + k, 90000 + hid * 10 + k):   # kit skills; 9xxxx = Divinity skills
            found += [(bs, *f) for f in walk(bs)]
    keep = [f for f in found if f[1] != 'move' or SHOW_ALL or f[2]['move_type'] in MOVE_TYPES]
    if not keep: continue
    print(f'## {nm} ({hid})')
    for bs, kind, d, path in keep:
        tag = MOVE_TYPES.get(d.get('move_type'), f"move_type {d.get('move_type')}") if kind == 'move' else kind
        print(f'   {tag:16s} skill {bs}: {d}  via {" > ".join(path)}')
