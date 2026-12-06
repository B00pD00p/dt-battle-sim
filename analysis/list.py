import json,sys
h=json.load(open(sys.argv[1]))
for e in h['log']['entries']:
    r=e['response'];c=r.get('content',{})
    t=c.get('text') or ''
    print(r['status'], e['request']['method'], c.get('mimeType','')[:30], c.get('size'), len(t), c.get('encoding',''), e['request']['url'][:140])
