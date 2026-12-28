from b import *; px,L,spy,O,MV=pickle.load(open('o.pkl','rb'))
o=O['theme']; exF={}
def sh(lab,mask,h,start='2020-12'):
    F,S=exF[h]; e=F.sub(S,axis=0).where(mask).loc[start:]; A=e.values; mo=e.mean(axis=1)[e.notna().sum(axis=1)>=3]; v=A[np.isfinite(A)]; raw=F.where(mask).loc[start:].values; raw=raw[np.isfinite(raw)]; yr=(mo.groupby(mo.index.year).mean()*100).round(0).astype(int)
    print(f'{lab:52s} n{len(v):6d} avg {mo.mean()*100:+5.1f} (t{mo.mean()/mo.std()*np.sqrt(len(mo)/h):4.1f}) typical {np.median(v)*100:+5.1f} beat SPY {np.mean(v>0)*100:.0f}% +50 or better {np.mean(raw>.5)*100:.0f}% lost half {np.mean(raw<-.5)*100:.0f}% yr',dict(yr))
for h in(6,12): exF[h]=fwd(h)
b6,s6=back(6); strong=b6.sub(s6,axis=0)>0; hot=b6.rank(axis=1,pct=True)>.8
old=o.shift(12).notna()
for h in(6,12):
    print('\nSTOCKS, hold',h,'months, against SPY'); sh('any owned by a theme fund',o>=1,h)
    for N in(1,2,3,5,10,20): sh(f'first reaches {N} theme funds',(o>=N)&(o.shift(1).rolling(12,min_periods=9).max()<N)&old,h)
    for N in(1,2,3,5,10,20):
        q=(o>=N)&(o.shift(1).rolling(12,min_periods=9).max()<N)&old; sh(f'  reaches {N} AND already beating SPY 6mo',q&strong,h); sh(f'  reaches {N} but behind SPY',q&~strong,h)
# trends without hindsight: groups by how stocks moved in the 24 months before
from scipy.cluster.hierarchy import linkage,fcluster
rows=[]; idx=px.index
for t in range(24,len(idx)-6):
    ok=[k for k in px.columns[(o.iloc[t]>=1).values&px.iloc[t].notna().values] if L[k].iloc[t-23:t+1].notna().sum()>=20 and px[k].iloc[t]>3]
    Z=L[ok].iloc[t-23:t+1].fillna(0).clip(-.5,.5); Z=Z.sub(Z.mean(axis=1),axis=0); Z=((Z-Z.mean())/(Z.std()+1e-9)).T.values
    lab=fcluster(linkage(Z,'ward'),100,'maxclust'); c=L[ok].fillna(0).cumsum(); 
    for g in np.unique(lab):
        m=[ok[i] for i in np.where(lab==g)[0]]
        if len(m)<4: continue
        own_=o[m].iloc[t]; r=lambda a,b:float((np.exp(c[m].iloc[b]-c[m].iloc[a])-1).mean()-(np.exp(spy.iloc[a+1:b+1].sum())-1))
        rows.append(dict(t=t,m=idx[t],n=len(m),own=own_.mean(),med=own_.median(),mx=own_.max(),chg=(own_.sum()/max(o[m].iloc[t-6].sum(),1)-1),net=float((MV['n_new'][m].iloc[t]+MV['n_up'][m].iloc[t]-MV['n_down'][m].iloc[t]-MV['n_out'][m].iloc[t]).sum()/max(own_.sum(),1)),b6=r(t-6,t),b3=r(t-3,t),f6=r(t,t+6),f12=r(t,t+12) if t+12<len(idx) else np.nan))
G=pd.DataFrame(rows); G.to_pickle('G.pkl'); print('\ntrend-months',len(G),'groups a month',len(G)/G.t.nunique(),G.m.min(),G.m.max())
def gl(lab,q,f,h):
    x=G[q].dropna(subset=[f]); mo=x.groupby('m')[f].mean()
    if len(mo)<10: print(lab,'few');return
    y=(mo.groupby(mo.index.year).mean()*100).round(0).astype(int); print(f'{lab:52s} n{len(x):5d} avg {mo.mean()*100:+5.1f} (t{mo.mean()/mo.std()*np.sqrt(len(mo)/h):4.1f}) typical {x[f].median()*100:+5.1f} beat SPY {np.mean(x[f]>0)*100:.0f}% yr',dict(y))
for f,h in(('f6',6),('f12',12)):
    print('\nTRENDS, next',h,'months against SPY'); gl('all trends',G.n>0,f,h)
    for a,b_ in((0,1.5),(1.5,2.5),(2.5,4),(4,7),(7,12),(12,20),(20,999)): gl(f'typical stock held by {a}-{b_} theme funds',(G.med>=a)&(G.med<b_),f,h)
    G['q']=G.groupby('m').b6.rank(pct=True); gl('trend beating SPY 6mo',G.b6>0,f,h); gl('trend in top fifth 6mo',G.q>.8,f,h); gl('behind SPY',G.b6<=0,f,h); gl('bottom fifth',G.q<.2,f,h)
    for a,b_ in((0,2.5),(2.5,7),(7,999)): gl(f'top fifth, held by {a}-{b_}',(G.q>.8)&(G.med>=a)&(G.med<b_),f,h)
    gl('ownership growing 25%+ in 6mo',G.chg>.25,f,h); gl('growing and beating',(G.chg>.25)&(G.b6>0),f,h); gl('growing, top fifth',(G.chg>.25)&(G.q>.8),f,h); gl('not growing, top fifth',(G.chg<=.25)&(G.q>.8),f,h); gl('growing but behind',(G.chg>.25)&(G.b6<=0),f,h)
    G['nq']=G.groupby('m').net.rank(pct=True); gl('most net buying (top fifth)',G.nq>.8,f,h); gl('most net selling',G.nq<.2,f,h); gl('net buying + top fifth',(G.nq>.7)&(G.q>.8),f,h)
