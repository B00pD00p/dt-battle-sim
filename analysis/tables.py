import json,sys,re
s=open(sys.argv[1],encoding='utf-8',errors='replace').read()
dec=json.JSONDecoder()
names=[m.group(1) for m in re.finditer(r'"([A-Za-z_0-9]+)":\{"cols"',s)]
print('tables:',len(names),'last:',names[-3:])
for want in sys.argv[2:]:
    i=s.find('"%s":{"cols"'%want)
    if i<0: print('MISSING',want); continue
    try:
        obj,_=dec.raw_decode(s,i+len(want)+3)
    except Exception as e: print('PARTIAL',want,e); continue
    print('==',want,obj['cols'],len(obj['rows']))
    for r in obj['rows'][:40]: print('  ',r)
