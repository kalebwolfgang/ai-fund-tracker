import json
from collections import defaultdict
old={s['id']:s for s in json.load(open('/tmp/base/docs/data/stocks.json'))}; new={s['id']:s for s in json.load(open('docs/data/stocks.json'))}
c=defaultdict(list)
for i in old:
    if i in new and old[i]['theme']!=new[i]['theme']: c[(old[i]['theme'],new[i]['theme'])].append(new[i]['ticker'])
for k,v in sorted(c.items(),key=lambda x:-len(x[1])): print(k,len(v),v[:40])
