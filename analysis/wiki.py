import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import paths as DTP
import json,re,collections
W=json.load(open(DTP.WIKI_CHARS))
def texts(c):
    out=[]
    t=c.get('talent') or {}
    for lv in t.get('talent_levels',[]) or []: out.append(('Talent '+str(t.get('name')), f"L{lv['level']}", lv['effect']))
    for s in c.get('skills') or []: out.append((f"{s['type']}: {s['name']}", '', s.get('description','')))
    for dv in c.get('divinity') or []:
        for ch in dv.get('choices',[]): out.append((f"Divinity L{dv['level']}: {ch['name']}", '', ch.get('description','')))
    return out
