import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import paths as DTP
import sys,re,base64,struct,collections,json; sys.path.insert(0,HERE)
from dt import *
WANT={601:'Crit A',605:'Crit B',602:'AntiCrit A',606:'AntiCrit B',603:'CritDmg A',607:'CritDmg B',
      611:'Dodge A',613:'Dodge B',612:'Accuracy A',614:'Accuracy B',621:'Block A',624:'Block B',622:'BlockPen A',625:'BlockPen B'}
def B(s): return base64.b64decode(s)
def p_idmap(b):
    n=struct.unpack_from('<i',b,0)[0]
    if n<0 or len(b)!=4+12*n: return None
    return [(struct.unpack_from('<i',b,4+12*i)[0], struct.unpack_from('<d',b,8+12*i)[0]) for i in range(n)]
def p_dtrip(b):
    n=struct.unpack_from('<i',b,0)[0]
    if n<=0 or n%3 or len(b)!=4+8*n: return None
    d=struct.unpack_from('<%dd'%n,b,4); out=[]
    for k in range(0,n,3):
        if d[k]!=int(d[k]) or not 0<d[k]<20000: return None
        out.append((int(d[k]), f'{d[k+1]:g} (+{d[k+2]:g}/lv)'))
    return out
def p_kvstr(b):
    n=struct.unpack_from('<i',b,0)[0]; o=4; out=[]
    if n<0 or n>500: return None
    for _ in range(n):
        if o+8>len(b): return None
        k=struct.unpack_from('<i',b,o)[0]; L=struct.unpack_from('<i',b,o+4)[0]
        if L<0 or o+8+L>len(b): return None
        out.append((k, b[o+8:o+8+L].decode(errors='replace'))); o+=8+L
    return out if o==len(b) else None
def p_strs(b):
    n=struct.unpack_from('<i',b,0)[0]; o=4; out=[]
    if n<0 or n>2000: return None
    for _ in range(n):
        if o+4>len(b): return None
        L=struct.unpack_from('<i',b,o)[0]
        if L<0 or o+4+L>len(b): return None
        out.append(b[o+4:o+4+L].decode(errors='replace')); o+=4+L
    if o!=len(b): return None
    res=[]
    for s in out:
        for a,v in re.findall(r'(?:^|&)(\d+)[-_]([-\d.]+(?:-[\d.]+)?)',s): res.append((int(a),v))
    return res
def decode(v):
    try: b=B(v)
    except Exception: return []
    if len(b)<4: return []
    for f in (p_idmap,p_dtrip,p_kvstr,p_strs):
        try: r=f(b)
        except Exception: r=None
        if r: return r
    return []
def scan():
    found=collections.defaultdict(lambda: collections.defaultdict(list))  # prop -> (table.col) -> [(rowid,val)]
    for t,tb in D.items():
        cols=tb['cols']; k=cols.index('id') if 'id' in cols else None
        for ci,col in enumerate(cols):
            if not col.startswith('__BIN__'): continue
            for r in tb['rows']:
                v=r[ci]
                if not v: continue
                for p,val in decode(v):
                    if p in WANT: found[p][f'{t}.{col[7:]}'].append((r[k] if k is not None else None,val))
            # plain string columns with k-v
        for ci,col in enumerate(cols):
            if col.startswith('__BIN__'): continue
            for r in tb['rows']:
                v=r[ci]
                if isinstance(v,str) and re.search(r'(?:^|&)6[0-2]\d-',v):
                    for a,val in re.findall(r'(?:^|&)(\d+)-([-\d.]+)',v):
                        if int(a) in WANT: found[int(a)][f'{t}.{col}'].append((r[k] if k is not None else None,val))
    return found
if __name__=='__main__':
    f=scan()
    for p in WANT:
        print('==',WANT[p])
        for src,lst in sorted(f[p].items()):
            vals=[x[1] for x in lst]
            print('   ',src,len(lst),'rows; e.g.',vals[:3])
