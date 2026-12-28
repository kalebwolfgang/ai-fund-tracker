import collections
exec(open('/home/claude/long/nx1.py').read().split("if __name__")[0])
sys.path.insert(0,'/home/claude/topics'); os.chdir('/home/claude/topics'); from fin import F,L,SU,SF
rows=json.load(open('rows.json')); prev={r_['topic']:r_ for r_ in json.load(open('out.json'))}
P0=(1+rT.clip(-.6,2)).cumprod()
use={r_[1]:[x for x in F[r_[1]]['main'] if x in rT.columns] for r_ in rows}
X=pd.DataFrame({n:rT[m_].clip(-.5,1).mean(axis=1) for n,m_ in use.items()}).fillna(0); P=(1+X).cumprod(); order=(P.iloc[-1]/P.iloc[-127]).sort_values().index
os.chdir('/home/claude/long'); V=pd.concat([vote(X[list(b)],'') for b in(order[::2],order[1::2])],axis=1); print(V.index[-1])
out=[]; pairs=[]
hold=lambda s:len({h['company'] for h in s['holders']})
def g1(t,k):
    if t not in T.columns: return None
    s=T[t].dropna(); return round(float(s.iloc[-1]/s.iloc[-1-k]-1),3) if len(s)>k else None
import re
def cl(n): 
    n=re.sub(r'\s+(Class [A-C]|Common|Ordinary|American Dep|Series [A-C]|Depositary|Subordinate|ADS\b|Shares|\(DE\)|\(Holding).*$','',n).strip(); return n
MK={'JP':'Japan','JT':'Japan','KS':'South Korea','TT':'Taiwan','HK':'Hong Kong','C1':'China','C2':'China','CH':'China','CG':'China','GR':'Germany','GY':'Germany','LN':'UK','FP':'France','SW':'Switzerland','IM':'Italy','NA':'Netherlands','SS':'Sweden','SE':'Switzerland','NO':'Norway','DC':'Denmark','FH':'Finland','AU':'Australia','CN':'Canada','CT':'Canada','IT':'Israel','LI':'UK (Kazakhstan)','SM':'Spain','BB':'Belgium','BZ':'Brazil','PW':'Poland','IS':'India','SP':'Singapore','UH':'UAE','TI':'Turkey'}
for r_ in rows:
    n=r_[1]; f=F[n]; v=V[n]; a,b=float(v.iloc[-1]),float(v.iloc[-22]); st_='On' if a>=.4 else('Off' if a<.1 else('Warming up' if a>=b else 'Fading')); p=P[n]
    allU=f['main']+f['rel']; own={h['company'] for t in allU if t in SU for h in SU[t]['holders']}|{h['company'] for t in f['foreign'] for h in SF[t]['holders']}
    out.append(dict(area=r_[0],topic=n,what=r_[2],status=st_,score=round(a,2),month_ago=round(b,2),r3=round(float(p.iloc[-1]/p.iloc[-64]-1),3),r12=round(float(p.iloc[-1]/p.iloc[-251]-1),3),main=f['main'],rel=f['rel'],foreign=f['foreign'],scored=len(use[n]),companies=len(own),notheld=[t for t in allU if t not in SU]))
    for k,ts in(('Main',f['main']),('Related',f['rel'])):
        for t in ts:
            d=L.get(t); nm_=cl(d['name']) if d else SU[t]['name']; pairs.append([n,r_[0],t,nm_,k,'US',hold(SU[t]) if t in SU else 0,round(float(d['marketCap'] or 0)/1e9,2) or None if d else None,g1(t,63),g1(t,250)])
    for t in f['foreign']:
        s=SF[t]; pairs.append([n,r_[0],t,s['name'].title(),'Foreign',MK.get(t.split()[-1],t.split()[-1]),hold(s),None,None,None])
json.dump([out,pairs],open('/home/claude/topics/out2.json','w')); D=pd.DataFrame(out); print(D.status.value_counts().to_dict(),len(pairs)); 
print('changed',[(o['topic'],prev[o['topic']]['status'],prev[o['topic']]['score'],'->',o['status'],o['score']) for o in out if o['status']!=prev[o['topic']]['status']])
print('few scored',[(o['topic'],o['scored']) for o in out if o['scored']<4]); print('unscored main not in funds',sorted({t for o in out for t in o['main'] if t not in rT.columns})); 
al={t for o in out for t in o['main']+o['rel']}; print(len(al),'US',len({t for o in out for t in o['foreign']}),'foreign',len([t for t in al if t not in SU]),'not held'); D['n']=[len(o['main'])+len(o['rel'])+len(o['foreign']) for o in out]; print('per topic median',D.n.median(),D.n.min(),D.n.max(),D.sort_values('n')[['topic','n']].head(8).values.tolist())
print(D.groupby('area').agg(n=('n','sum'),on=('status',lambda s:(s=='On').sum()),t=('topic','size'))); mult=collections.Counter(t for o in out for t in o['main']+o['rel']); print(mult.most_common(12)); print(D[['topic','status','score','month_ago','r3','r12','scored','n']].to_string())
unk={p_[5] for p_ in pairs}; print(unk)
