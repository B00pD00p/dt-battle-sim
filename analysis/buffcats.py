import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import paths as DTP
import sys,json,re; sys.path.insert(0,HERE)
from dt import *
B=D['Buff']; c=B['cols']; rows={dict(zip(c,r))['id']:dict(zip(c,r)) for r in B['rows']}
# map buff -> who adds it (UniversalAction type 5/43 owners by id prefix)
UA=D['UniversalAction']; uc=UA['cols']
adders={}
for r in UA['rows']:
    d=dict(zip(uc,r))
    if d['action_type']==5: adders.setdefault(d['action_param_id'],[]).append(d['id'])
    if d['action_type']==43:
        for m in re.findall(r'(\d+)_\d+',str(d.get('action_param'))): adders.setdefault(int(m),[]).append(d['id'])
def show(prefixes, label):
    print('==',label)
    for bid,b in rows.items():
        srcs=adders.get(bid,[])
        if str(bid).startswith(prefixes) or any(str(s).startswith(prefixes) for s in srcs):
            print(' buff',bid,'gain_debuff',b['gain_debuff'],'life',ints(b['__BIN__life_circle']),'tag',b.get('buff_tag'),'disp',b.get('display_info'),'added by',srcs[:4])
show(('4614','94614'),'Tohka')
show(('1607','91607'),'Xuan Wu')
show(('2603','92603'),'Ophelia')
for g in (2002,2004,2006,2007,2008,2009,107,118,121,105,20010):
    b=rows.get(g); print('generic',g, b and (b['gain_debuff'],ints(b['__BIN__life_circle']),b.get('buff_tag')))
