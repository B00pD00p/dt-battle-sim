import sys; import os; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from damage_model import *
tot=lambda d: sum(d.values())
N=30
base=tot(kurumi(15,maxed=False))/15
ix=lambda d,T: tot(d)/T/base*100
pct=lambda a,b:'%+.0f%%'%(100*(tot(a)/tot(b)-1))
print('Lord data-value (0.39/buff):', {T:round(ix(avg(tohka,N,T=T,maxed=True,sub='lord',lord_data=True),T)) for T in (15,30,60,90)}, 'MIN', {T:round(ix(avg(tohka,N,T=T,maxed=False,sub='lord',lord_data=True),T)) for T in (15,30,60,90)})
for mx in (True,False):
  print('== shares / wyrm deltas', 'MAX' if mx else 'MIN')
  for T in (15,30,60):
    k=kurumi(T,maxed=mx)
    print(' T=%d K shares'%T,{a:'%.0f%%'%(100*b/tot(k)) for a,b in sorted(k.items())})
    print('   K -Agility %s -WildAdv %s -both %s'%(pct(kurumi(T,maxed=mx,agility=False),k),pct(kurumi(T,maxed=mx,wild_adv=False),k),pct(kurumi(T,maxed=mx,agility=False,wild_adv=False),k)))
    for sb in ('duelist','swordmaster'):
      t=avg(tohka,N,T=T,maxed=mx,sub=sb)
      print('   T[%s] shares'%sb,{a:'%.0f%%'%(100*b/tot(t)) for a,b in sorted(t.items())})
      print('   T[%s] -Agility %s -Radiant %s -Roar %s -all %s'%(sb,pct(avg(tohka,N,T=T,maxed=mx,sub=sb,agility=False),t),pct(avg(tohka,N,T=T,maxed=mx,sub=sb,radiant=False),t),pct(avg(tohka,N,T=T,maxed=mx,sub=sb,roar=False),t),pct(avg(tohka,N,T=T,maxed=mx,sub=sb,agility=False,radiant=False,roar=False),t)))
