import json,sys,re,collections
s=open(sys.argv[1],encoding='utf-8',errors='replace').read()
dec=json.JSONDecoder()
found=collections.Counter(); where=collections.defaultdict(set)
for m in re.finditer(r'"([A-Za-z_0-9]+)":\{"cols"',s):
    name=m.group(1)
    try: obj,_=dec.raw_decode(s,m.end()-7)
    except Exception: print('partial',name); continue
    cols=obj['cols']
    for r in obj['rows']:
        for c,v in zip(cols,r):
            if isinstance(v,str) and re.search(r'[A-Za-z_]+\(|[*/+]',v) and not v.endswith('=') and '$' not in v and '.png' not in v:
                found[v]+=1; where[v].add(f'{name}.{c}')
for v,n in found.most_common(int(sys.argv[2])):
    print(n, sorted(where[v])[:3], v[:300])
