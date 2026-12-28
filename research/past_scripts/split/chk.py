from merge import *
A,keep,dup=load()
print(len(A))
d=collections.defaultdict(list)
for i,s in enumerate(S):
    if s['ticker'] and ' ' not in s['ticker']: d[s['ticker']].append(i)
print('same ticker twice:',{t:[(i,nm(S[i])) for i in v] for t,v in d.items() if len(v)>1})
# names that disagree with description names
def w(x): 
    x=re.sub(r'[^a-z0-9 ]',' ',x.lower()); return {q[:5] for q in x.split() if len(q)>2 and q not in('inc','corp','ltd','plc','the','group','holdings','holding','company','class','common','stock','limited','corporation','and','usd','reg','spon','sponsored','adr')}
bad=[]
for i,s in enumerate(S):
    p=P.get(s['id'])
    if not p or not p.get('n'): continue
    a,b=w(s['name']),w(p['n'])
    if a and b and not a&b: bad.append((i,s['ticker'],s['name'][:32],p['n'][:36],p.get('y'),p.get('c')))
print(len(bad)); [print(*b,sep=' | ') for b in bad]
