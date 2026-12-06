import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import paths as DTP
import sys; sys.path.insert(0,HERE)
from dt import *
import pools, base64, struct
def ints(b):
    b=base64.b64decode(b); n=struct.unpack_from('<i',b,0)[0]; return list(struct.unpack_from('<%di'%n,b,4))
def dbls(b):
    b=base64.b64decode(b); n=struct.unpack_from('<i',b,0)[0]; return list(struct.unpack_from('<%dd'%n,b,4))
tb=D['HeroesFriendshipTotal']; c=tb['cols']; print(c)
r=tb['rows'][-1]; print('friendship max id',r[c.index('id')], list(zip(ints(r[c.index('__BIN__AttrRewardType')]),dbls(r[c.index('__BIN__AttrRewardValue')]))))
for t in ['AlbumStar','Album','ExploreTower','MythMagicBuff','Property','PropertyStar','VegetealTechType']:
    if t in D: print(t, D[t]['cols'][:30], len(D[t]['rows']))
tb=D['MythMagicBuff']; c=tb['cols']; r=max(tb['rows'],key=lambda r:r[c.index('id')])
print('MagicBuff max id',r[c.index('id')],'Exp',r[c.index('Exp')],'Rate',dbls(r[c.index('__BIN__Rate')]) if '__BIN__Rate' in c else r[c.index('Rate')])
