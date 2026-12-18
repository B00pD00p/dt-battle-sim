"""Every hero skill traced to how its damage travels (direct, a projectile tagged 1 / 2 that interceptors stop, an untagged projectile).
   python3 -I analysis/prj_block_scan.py [out.json]   (needs local/; see docs/mechanics-notes.md, Projectiles)"""
import sys, json, collections
import os; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from dt import *
H = json.load(open(os.path.join(HERE, '..', 'local', 'heroes.json')))
UA = lambda i: row('UniversalAction', i)
KIND = {'__BIN__logic_create': 'create', '__BIN__logic_in': 'in', '__BIN__logic_out': 'out',
        '__BIN__logic_trigger': 'trigger', '__BIN__logic_destroy': 'destroy'}

def prj_info(pid):
    P = row('Projectile', pid)
    if not P: return None
    return dict(id=pid, tags=ints(P['__BIN__prj_tags']), type=P['prj_type'], filt=P['collide_target_filter'])

def walk_actions(acts, path, out, seen, depth):
    if depth > 14: return
    for a in acts:
        A = UA(a)
        if not A: continue
        t = A['action_type']
        key = (a, tuple(p['id'] for p in path))
        if key in seen: continue
        seen.add(key)
        if t == 2:
            out.append(dict(action=a, path=list(path), dtype=A.get('other_param'), epu=A.get('epu_flag')))
        elif t == 7:
            pi = prj_info(A['action_param_id'])
            if not pi: continue
            P = row('Projectile', pi['id'])
            for k, kind in KIND.items():
                for l in ints(P[k]):
                    Lg = row('ProjectileLogic', l)
                    if Lg: walk_actions(ints(Lg['__BIN__action']), path + [dict(pi, kind=kind)], out, seen, depth + 1)
        elif t in (5,):
            walk_buff(A['action_param_id'], path, out, seen, depth + 1)
        elif t == 43:
            for b in ints(A.get('__BIN__change_prop_ids') or '') or []: walk_buff(b, path, out, seen, depth + 1)
            for b in [int(x) for x in str(A.get('action_param') or '').replace('#', ',').replace(';', ',').split(',') if x.strip().isdigit()]:
                walk_buff(b, path, out, seen, depth + 1)
        elif t in (20, 29):
            walk_askill(A['action_param_id'], path, out, seen, depth + 1)

def walk_buff(bid, path, out, seen, depth):
    B = row('Buff', bid)
    if not B or ('b', bid, tuple(p['id'] for p in path)) in seen: return
    seen.add(('b', bid, tuple(p['id'] for p in path)))
    for f in ints(B['__BIN__buff_factor']):
        F = row('BuffFactor', f)
        if F: walk_actions(ints(F['__BIN__action']), path, out, seen, depth)
        if F and F['factor_type'] in (2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20):
            # some factors reference PSkills / halos via factor_param
            for x in str(F.get('factor_param') or '').replace('#', ',').replace(';', ',').split(','):
                x = x.strip()
                if x.isdigit():
                    v = int(x)
                    if row('PSkill', v): walk_pskill(v, path, out, seen, depth + 1)
                    Hh = row('BuffHalo', v)
                    if Hh:
                        for k in ('__BIN__logic_create', '__BIN__logic_in', '__BIN__logic_out'):
                            for l in ints(Hh[k]):
                                L = row('BuffHaloLogic', l)
                                if L: walk_actions(ints(L['__BIN__action']), path + [dict(id=v, tags=['halo'], type='halo', filt=Hh['collide_target_filter'], kind='halo')], out, seen, depth + 1)

def walk_askill(a, path, out, seen, depth):
    A = row('ASkill', a)
    if not A: return
    for it in ints(A['__BIN__step_list']):
        I = row('ASkillItem', it)
        if not I: continue
        for f in ints(I['__BIN__askill_factor_id']):
            F = row('ASkillFactor', f)
            if F: walk_actions(ints(F['__BIN__action']), path, out, seen, depth)

def walk_pskill(p, path, out, seen, depth):
    P = row('PSkill', p)
    if not P: return
    for f in ints(P['__BIN__pskill_factor']):
        F = row('PSkillFactor', f)
        if F: walk_actions(ints(F['__BIN__action']), path, out, seen, depth)

def classify(rec):
    """carrier = first projectile on the path (what travels from the caster)."""
    prjs = [p for p in rec['path'] if p.get('type') != 'halo']
    if not prjs: return 'direct'
    first = prjs[0]
    if any(t in (1, 2) for t in first['tags']):
        return 'tagged-destroy' if first['kind'] == 'destroy' else ('tagged-' + ('t2only' if first['tags'] == [2] or (2 in first['tags'] and 1 not in first['tags']) else 't1' if 1 in first['tags'] and 2 not in first['tags'] else 't12'))
    return 'untagged-prj'

SLOT = {0: 'basic', 1: 'talent', 2: 'overdrive', 3: 'skill3', 4: 'passive4', 5: 'skill5'}
rows_out = []
for hid, name in H.items():
    hid = int(hid)
    for k in range(10):
        B = row('BattleSkill', hid * 10 + k)
        if not B: continue
        slot = SLOT.get(B['Skill_Type'], str(B['Skill_Type']))
        roots = [('A', a) for a in ints(B['__BIN__askill_id'])] + [('P', p) for p in ints(B['__BIN__pskill_id']) if p > 1000]
        if B['ultraskill_id'] and B['ultraskill_id'] > 0: roots.append(('A', B['ultraskill_id']))
        for kind, r in roots:
            out, seen = [], set()
            (walk_askill if kind == 'A' else walk_pskill)(r, [], out, seen, 0)
            st = row('ASkill', r)['skill_type'] if kind == 'A' and row('ASkill', r) else None
            for rec in out:
                rows_out.append(dict(hero=name, hid=hid, slot=slot, root=r, rtype=kind, askill_type=st, cls=classify(rec),
                                     carrier=[(p['id'], p['tags'], p.get('type'), p['kind']) for p in rec['path']], action=rec['action'], dtype=rec['dtype']))
json.dump(rows_out, open(sys.argv[1] if len(sys.argv) > 1 else 'prj-block-scan.json', 'w'))
print(len(rows_out))
print(collections.Counter(r['cls'] for r in rows_out))
print(collections.Counter((r['slot'], r['cls']) for r in rows_out))
