import sys; import os; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from damage_model import *
tot=lambda d: sum(d.values())
for mx in (False,True):
  for sb,kw in (('duelist',{}),('swordmaster',{}),('lord',{}),('lord',{'lord_data':True})):
    for single in (False,True):
      res=None
      for T in range(16,62,2):
        k=tot(kurumi(T,maxed=mx,tz=1 if single else 2))
        t=tot(avg(tohka,12,T=T,maxed=mx,sub=sb,**({'t_ts':1,'t_enh':1,'t_od':1} if single else {}),**kw))
        if t>=k: res=T; break
      print('MAX' if mx else 'MIN', sb+('(data)' if kw else ''), 'single' if single else '6v6', 'crossover', res or '>60')
