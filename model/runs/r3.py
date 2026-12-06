import sys; import os; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from damage_model import *
tot=lambda d: sum(d.values())
N=30
base=tot(kurumi(15,maxed=False))/15
subs=['swordmaster','swordsman','duelist','champion','lord','vanguard']
for mx in (False,True):
  print('==== howlkins/artifacts','MAX' if mx else 'MIN','| K atk %.0f T atk %.0f'%(atk_stats('K',mx,.11)['atk'],atk_stats('T',mx,0)['atk']))
  for T in (15,30,60,90):
    k=kurumi(T,maxed=mx); line='T=%2d K %5.0f |'%(T,tot(k)/T/base*100)
    for sb in subs:
      t=avg(tohka,N,T=T,maxed=mx,sub=sb); line+=' %s %5.0f'%(sb[:6],tot(t)/T/base*100)
    print(line)
