import sys; import os; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from damage_model import *
tot=lambda d: sum(d.values())
base=tot(kurumi(15,maxed=False))/15
subs=['scout','sharpshooter','hunter','lightranger','sniper','tracker','ranger','guerrilla','arrowslinger','bloodhunter']
for mx in (False,True):
  print('==== Kurumi subclasses', 'MAX' if mx else 'MIN')
  for T in (15,30,60):
    print(' T=%d '%T + ' '.join('%s %.0f'%(sb[:8],tot(kurumi(T,maxed=mx,sub=sb))/T/base*100) for sb in subs))
  print(' bloodhunter w/ 10 ext buff gains per 10s:', ' '.join('%d:%.0f'%(T,tot(kurumi(T,maxed=mx,sub='bloodhunter',ext_buffs=10))/T/base*100) for T in (15,30,60)))
  print('==== Tohka gear (duelist solo / swordmaster)', 'MAX' if mx else 'MIN')
  for T in (15,30,60,90):
    print(' T=%d '%T + ' '.join('%s/%s %.0f'%(sb[:6],g,tot(avg(tohka,30,T=T,maxed=mx,sub=sb,gear=g))/T/base*100) for sb in ('duelist','swordmaster') for g in ('haste','mix','cd')))
