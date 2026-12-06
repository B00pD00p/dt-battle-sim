import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import paths as DTP
import sys; sys.path.insert(0,HERE)
from dt import *
seen=set()
def act(a,ind):
    if a in seen: return
    seen.add(a)
    A=row('UniversalAction',a)
    if not A: return
    t=A['action_type']
    if t==2:
        print(ind,'DMG',a,'type',A.get('other_param'),'|',A.get('action_param'),'| lim',A.get('action_param_limit'), '| tag',A.get('damage_tag') if 'damage_tag' in A else '')
    elif t in (5,43):
        ids=[A['action_param_id']] if t==5 else []
        print(ind,'BUFF+' if t==5 else 'RANDBUFF',a,A.get('action_param_id'),A.get('action_param'))
        if t==5: buf(A['action_param_id'],ind+'  ')
    elif t==7:
        print(ind,'PRJ',a,A.get('action_param_id')); prj(A['action_param_id'],ind+'  ')
    else:
        print(ind,'ACT',a,'t',t,A.get('action_param_id'),str(A.get('action_param'))[:80])
def buf(bid,ind):
    B=row('Buff',bid)
    if not B or ('b',bid) in seen: return
    seen.add(('b',bid))
    print(ind,'Buff',bid,'life',ints(B['__BIN__life_circle']),'ovl',ints(B['__BIN__overlay_num_max']))
    for f in ints(B['__BIN__buff_factor']):
        F=row('BuffFactor',f)
        if not F: continue
        print(ind,' BF',f,'type',F['factor_type'],'exe_time',F.get('exe_time'),'loop',F.get('exe_loop_time') if 'exe_loop_time' in F else '', '|',str(F.get('factor_param'))[:160])
        for k in F:
            if k.startswith('__BIN__') and 'action' in k:
                for x in ints(F[k]): act(x,ind+'   ')
def prj(pid,ind):
    P=row('Projectile',pid) or row('Prj',pid)
    if not P: print(ind,'(no prj row)'); return
    print(ind,'prj dur',ints(P['__BIN__prj_duration']),'tags',ints(P['__BIN__prj_tags']))
    for k in ('__BIN__logic_create','__BIN__logic_in','__BIN__logic_out','__BIN__logic_trigger','__BIN__logic_destroy'):
        for l in ints(P[k]):
            Lg=row('ProjectileLogic',l)
            if not Lg: continue
            print(ind,k[13:],l,'delay',Lg['exe_delay'],'loop',Lg['exe_loop_circle'],'n',Lg['exe_loop_num_max'])
            for x in ints(Lg['__BIN__action']): act(x,ind+'  ')
def askill(a):
    A=row('ASkill',a); 
    if not A: return
    tot=0; 
    print(' ASkill',a,'type',A.get('skill_type'),'cd',ints(A['__BIN__cd_duration']),'cd_begin',ints(A['__BIN__cd_begin']),'asflag',A.get('attack_speed_flag'),'cost',A.get('cost'))
    for it in ints(A['__BIN__step_list']):
        I=row('ASkillItem',it); tot+=I.get('duration') or 0
        for f in ints(I['__BIN__askill_factor_id']):
            F=row('ASkillFactor',f)
            print('   factor',f,'delay',F.get('delay_time'),'loop',F.get('loop_circle_time'),'n',F.get('exe_num_max'))
            for x in ints(F['__BIN__action']): act(x,'     ')
    print('   total duration',tot)
def pskill(p):
    P=row('PSkill',p)
    if not P: return
    print(' PSkill',p,'ev',P['trigger_event'],'cond',P.get('conditions'),'cd',ints(P['__BIN__cd_time']),'prob',P.get('__BIN__probability'))
    for f in ints(P['__BIN__pskill_factor']):
        F=row('PSkillFactor',f)
        print('   pfactor',f,'delay',F.get('delay_time'),'n',F.get('exe_num_max'),'sel',F.get('select_target'))
        for x in ints(F['__BIN__action']): act(x,'     ')
for bs in map(int,sys.argv[1:]):
    B=row('BattleSkill',bs)
    if not B: print('no',bs); continue
    print('=== BattleSkill',bs)
    for a in ints(B['__BIN__askill_id']): askill(a)
    for p in ints(B['__BIN__pskill_id']): pskill(p)
