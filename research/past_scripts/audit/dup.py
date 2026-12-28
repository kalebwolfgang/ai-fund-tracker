from base import *
def norm(n):
    n=re.sub(r'[^A-Z0-9 ]',' ',n.upper()); 
    w=[x for x in n.split() if x not in {'INC','CORP','CO','LTD','PLC','AG','SA','SE','NV','THE','CLASS','CL','A','B','C','H','ADR','SPONSORED','GROUP','HOLDINGS','HOLDING','LIMITED','COMPANY','CORPORATION','ORD','SPA','AB','ASA','OYJ','KK','SHS','COM','UNSPON','SPON','REG','NEW','PREF','DR','GDR','N','S','V','P','L','AND','OF','PT','TBK','BHD','PCL','ADS','PJSC','KGAA','HLDGS','DEPOSITARY','RECEIPT','AMERICAN','TECHNOLOGIES','TECHNOLOGY','INTERNATIONAL'}]
    return ' '.join(w)
g=collections.defaultdict(list)
for s in S: g[norm(s['name'])].append(s)
print('same name, different trend')
for k,v in g.items():
    if len({x['trend'] for x in v})>1: print(k,[(x['ticker'],x['name'],x['trend']) for x in v])
print('same description, different trend')
g=collections.defaultdict(list)
for s in S:
    if s['id'] in P: g[(P[s['id']].get('d') or '')[:160]].append(s)
for k,v in g.items():
    if k and len({x['trend'] for x in v})>1: print([(x['ticker'],x['name'],x['trend']) for x in v])
print('name first word same diff trend')
g=collections.defaultdict(list)
for s in S:
    w=norm(s['name']).split()
    if w and len(w[0])>3: g[' '.join(w[:2])[:12]].append(s)
for k,v in g.items():
    if len({x['trend'] for x in v})>1: print('  ',[(x['ticker'],x['name'],x['trend']) for x in v])
# description name vs our name mismatch
import difflib
print('NAME MISMATCH')
for s in S:
    p=P.get(s['id'])
    if not p: continue
    a,b=norm(s['name']),norm(p.get('n') or '')
    if not set(a.split())&set(b.split()) and difflib.SequenceMatcher(None,a,b).ratio()<.6: print('  ',s['ticker'],'|',s['name'],'|',p['y'],'|',p['n'],'|',s['trend'])
