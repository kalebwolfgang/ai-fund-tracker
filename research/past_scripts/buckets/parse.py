import sys,re,collections,json,csv; sys.path.insert(0,'/tmp'); import os; os.chdir('/home/claude/ai-fund-tracker'); from un import S,T,B,short
X=dict(B='Banks',I='Insurance',V='Investment firms',E='Real estate',F='Food and drinks',G='Stores',H='Homes and building',O='Oil, coal and fuel',M='Metals and mining',R='Rare earths',C='Chemicals and packaging',T='Trucks, trains and planes',L='Restaurants, hotels and travel',P='Clothes and household brands',Y='Gadgets, screens and smart home',N='Phone and cable companies',Q='News and TV',J='Cancer drugs',D='Other new drugs',S='Hospitals and health insurers',K='Industrial supplies',A='Car parts and tires',W='Wind and other clean power',U='Services and schools',Z="Can't tell yet")
topic=[t['topic'] for t in T]; name=lambda c: topic[int(c)-1] if c.isdigit() else X[c]
odd=sorted([s for s in S if len(s['ticker'].split()) not in (1,2)],key=lambda s:s['id'])
H={}
for l in open('/home/claude/buckets/homes.txt'):
    c,r=l.rstrip('\n').split(':',1)
    for x in r.split():
        k=x.replace('_',' ')
        if k in H and H[k]!=name(c): print('TWICE',k,H[k],name(c))
        H[k]=name(c)
def cands(s):
    t=s['ticker'].strip(); out=[]
    m=re.match(r'^(\S+) TT \(',t); keys=[t]
    if m: keys=[m[1]+' TT']
    if re.search(r' (US|UQ)$',t): keys.append(t.split()[0])
    keys+=[l for l in s['listings']]
    for k in keys:
        for b,f in B.get(k,[]):
            if b not in [x for x,_ in out]: out.append((b,f))
    return out
def home(s):
    t=s['ticker'].strip(); c=cands(s); n=short(s['name'])
    if t=='COR': c=[]
    main=[b for b,f in c if f=='main']; h=None
    for k,v in H.items():
        if k.startswith('@') and n.startswith(k[1:]): h=v
    if s in odd: h=h or H.get('#%d'%odd.index(s))
    h=h or H.get(t)
    if main: h=main[0] if h not in main else h
    elif not h: h=next((b for b,f in c if f=='foreign'),None) or (c[0][0] if c else None)
    return h,('main' if main or not c else 'part'),[b for b,_ in c if b!=h]
if __name__=='__main__':
    R=[(s,)+home(s) for s in S]; no=[(s['ticker'],s['name']) for s,h,_,_ in R if not h]; print('no home',len(no),no[:60])
    used={s['ticker'].strip() for s in S}|{'#%d'%i for i in range(len(odd))}; print('typed but not owned',[k for k in H if k not in used and not k.startswith('@')])
    c=collections.Counter(h for _,h,_,_ in R); inn=sum(v for k,v in c.items() if k in topic); print('in the 100',inn,'outside',len(R)-inn); print([(k,v) for k,v in c.most_common() if k not in topic]); print('empty topics',[t for t in topic if not c[t]],'small',[(t,c[t]) for t in topic if 0<c[t]<4]); print('biggest',[(k,v) for k,v in c.most_common(12)])
    A=collections.defaultdict(list)
    for s,h,_,_ in R: A[re.sub(r'[^A-Z]','',short(s['name']))[:14]].append((s['ticker'],h))
    print('same name, different home',[(k,v) for k,v in A.items() if len({h for _,h in v})>1][:40])
