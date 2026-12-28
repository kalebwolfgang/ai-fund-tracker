import json,pandas as pd,numpy as np,glob
S=json.load(open('docs/data/stocks.json')); by={s['id']:s for s in S}
for f in ('LYTE',):
    hs=sorted([(h['weight'],s['ticker'],s['name'],s['theme'],s['funds'],s['companies']) for s in S for h in s['holders'] if h['fund']==f],reverse=True); print(f); [print('  ',x) for x in hs]
a=pd.read_csv(sorted(glob.glob('data/holdings/LYTE/*'))[-1]); print(a.to_string()[:3000])
print(sorted(glob.glob('data/holdings/LYTE/*')))
# similar funds: co-held names
co={}
for s in S:
    if s['theme'] in('Components and optics','Connectivity'): print(s['ticker'],s['name'][:30],s['theme'],s['funds'],s['companies'],'in',s['moved_in'],'out',s['moved_out'])
