import pandas as pd,glob,csv,re,collections,json
R='/home/claude/ai-fund-tracker/data/'
S=pd.concat([pd.read_csv(f,keep_default_na=False) for f in sorted(glob.glob(R+'headlines/stories/*/*.csv'))]).drop_duplicates(['outlet','link']); C=pd.concat([pd.read_csv(f,keep_default_na=False) for f in sorted(glob.glob(R+'headlines/counts/*/*.csv'))])
T=[r for r in csv.DictReader(open(R+'labels/trends.csv')) if r['trend']!='Other']
g=C[(C.trend!='')&(C.source=='gdelt')].copy(); t=C[(C.trend=='')&(C.source=='gdelt')]
g['h']=g.trend_headlines.astype(int)+g.company_headlines.astype(int); last='2026-11-27'
tot=t.assign(n=t.all_stories.astype(int)); a=tot[tot.date>=last].groupby('outlet').n.sum(); b=tot[tot.date<last].groupby('outlet').n.sum()
w=S.trends_by_words.str.split('; '); k=S.trends_by_company.str.split('; ')
A=[]; B=[]
rank={o:i for i,o in enumerate(['Bloomberg','Financial Times','New York Times','CNBC','The Economist',"Barron's",'Fortune','Business Insider','Nikkei Asia',"Investor's Business Daily",'The Guardian','BBC','Forbes','TechCrunch','Los Angeles Times','CNN','The Verge','Morningstar','MarketWatch','Reuters','Washington Post'])}
W=collections.defaultdict(list); K=collections.defaultdict(list)
for i,(x,y) in enumerate(zip(w,k)):
    for q in x:
        if q: W[q].append(i)
    for q in y:
        if q: K[q].append(i)
D=S.reset_index(drop=True)
for r in T:
    n=r['trend']; x=g[g.trend==n]; now=x[x.date>=last]; old=x[x.date<last]
    o_=old.groupby('outlet').h.sum(); exp=sum(o_[o]*a.get(o,0)/b[o] for o in o_.index if b.get(o,0)); act=now.h.sum(); mon=x.groupby(x.date.str[:7]).h.sum()
    al=C[C.trend==n]; f=lambda c:int(al[c].astype(int).sum())
    A.append([r['area'],n,f('trend_headlines'),f('company_headlines'),f('name_drops'),int(act),round((act+2)/(exp+2),1),pd.Period(mon.idxmax()).strftime('%B') if len(mon) else ''])
    # pick up to 20: spread over months, outlets rotated, most specific first
    ids=[(i,'Trend') for i in W[n]]+[(i,'Company') for i in K[n]]; by=collections.defaultdict(list)
    for i,kind in ids:
        d=D.loc[i]; spec=len([q for q in (d.trends_by_words+'; '+d.trends_by_company).split('; ') if q]); by[d.date[:7]].append((kind!='Trend',spec,rank.get(d.outlet,30),i,kind))
    pick=[]; used=collections.Counter(); seen=set()
    for m in by: by[m].sort()
    for _ in range(12):
        for m in sorted(by,reverse=True):
            c=[z for z in by[m] if z[3] not in seen]
            if len(pick)>=20 or not c: continue
            z=min(c,key=lambda z:(used[D.loc[z[3]].outlet]//2,z[0],z[1],z[2])); seen.add(z[3]); h=D.loc[z[3]]
            if any(set(h.headline.lower().split())==q for q in ()): continue
            used[h.outlet]+=1; pick.append((h.date,n,z[4],h.outlet,h.headline,h.link))
    B+=[[r['area'],*p[1:2],p[0],p[2],p[3],p[4],p[5]] for p in sorted(pick,reverse=True)]
json.dump((A,B),open('/home/claude/news/sheet.json','w'),ensure_ascii=False)
print(len(A),len(B),len(D)); d=pd.DataFrame(A,columns='area trend T C M last30 x peak'.split()); print(d.sort_values('x',ascending=False).head(14).to_string()); print(d.sort_values('T',ascending=False).head(8).to_string()); print(d[d['T']+d['C']>20].sort_values('x').head(8).to_string())
for z in B[::190]: print(z[1:6])
