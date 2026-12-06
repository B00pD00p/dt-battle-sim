import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import paths as DTP
import json,base64,struct
D=json.load(open(DTP.CORE))['tables']
def b(s): return base64.b64decode(s) if s else b''
def ints(s):
    x=b(s); 
    if len(x)<4: return []
    n=struct.unpack_from('<i',x,0)[0]; return list(struct.unpack_from('<%di'%n,x,4))
def dbls(s):
    x=b(s)
    if len(x)<4: return []
    n=struct.unpack_from('<i',x,0)[0]; return list(struct.unpack_from('<%dd'%n,x,4))
def idmap(s):
    x=b(s)
    if len(x)<4: return {}
    n=struct.unpack_from('<i',x,0)[0]; return {struct.unpack_from('<i',x,4+12*i)[0]:struct.unpack_from('<d',x,8+12*i)[0] for i in range(n)}
def strs(s):
    x=b(s); out=[]
    if len(x)<4: return out
    n=struct.unpack_from('<i',x,0)[0]; o=4
    for _ in range(n):
        L=struct.unpack_from('<i',x,o)[0]; out.append(x[o+4:o+4+L].decode()); o+=4+L
    return out
IDX={}
def row(t,i):
    if t not in IDX:
        c=D[t]['cols']; k=c.index('id'); IDX[t]={r[k]:dict(zip(c,r)) for r in D[t]['rows']}
    return IDX[t].get(i)
