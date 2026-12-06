import sys; import os; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import damage_model
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'r8.py')).read().split("bands = [")[0])
bands=[(15,30),(31,60),(61,90)]
arts={'Eye of Horus L20 (mid-row): +300 Crit':{'crit':300},'Spear of Longinus L17+ (mid-row): +25 Physical Damage':{'bonus':25},
      'Holy Grail L17+: +20% Overdrive Damage (cd part ignored)':{'od':20},'Wings of Icarus L20: +13% ATK':{'atk':13},
      'Sword of Damocles (approx: target armor -36%)':{'ign':0,'shred':0.36}}
for name,f,sd,kw in [('Kurumi (Sharpshooter)',damage_model.kurumi,1,{'sub':'sharpshooter'}),('Tohka (Arcane Duelist)',damage_model.tohka,60,{'sub':'duelist'})]:
    damage_model.X={}; base=band(f,sd,bands,maxed=True,**kw); print('==',name)
    for lab,x in arts.items():
        if 'shred' in x:
            old=damage_model.ENEMY['armor']; damage_model.ENEMY['armor']=old/1.36
            v=band(f,sd,bands,maxed=True,**kw); damage_model.ENEMY['armor']=old
        else:
            damage_model.X=dict(x); v=band(f,sd,bands,maxed=True,**kw); damage_model.X={}
        print('  %-60s %s'%(lab,' '.join('%+5.1f%%'%(100*(v[i]/base[i]-1)) for i in range(3))))
