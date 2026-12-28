# same idea in earlier years: how loud was the LAST WEEK of each month, then the next 1/3/6 months. groups with no hindsight, and single stocks
from mon import *; from scipy.cluster.hierarchy import linkage,fcluster
HD=Z['HD']; nd=len(days); ne=len(ents)
me=[int(np.where((days.year==p.year)&(days.month==p.month))[0][-1]) for p in idx]
def last(w,sel,b=252):
    s=set(S[sel]); q=HD[np.isin(HD[:,2],list(s))]; o_=np.argsort(q[:,0]); q=q[o_]; cn=np.concatenate([np.zeros((1,len(outs))),np.cumsum(ND,0,dtype=float)]); A=np.zeros((len(me),ne)); E=A.copy()
    for t,i in enumerate(me):
        hi,lo,b0=i+1,i+1-w,max(0,i+1-w-b); nb=cn[lo]-cn[b0]; nw=cn[hi]-cn[lo]; ok=(nw/w>.15*nb/(lo-b0))&(nb/(lo-b0)>.15*nw/w)&(nb>0); f=np.where(ok,nw/np.maximum(nb,1),0)
        x=q[np.searchsorted(q[:,0],lo):np.searchsorted(q[:,0],hi)]; np.add.at(A[t],x[:,1],x[:,3]*ok[x[:,2]]); x=q[np.searchsorted(q[:,0],b0):np.searchsorted(q[:,0],lo)]; np.add.at(E[t],x[:,1],x[:,3]*f[x[:,2]])
    return A[:,J],E[:,J]
N7={(w,s):last(w,s) for w in(7,14) for s in('all','big','stock sites')}; pickle.dump(N7,open('N7.pkl','wb'))
o=O['theme']; hold=own>=1; WIN=(r6>.3)&(r6.sub(s6,axis=0)>0)&hold
print('SINGLE STOCKS, last week(s) of the month loud: difference from the same kind of stock')
for (w,s),(A,E) in N7.items():
    A,E=pd.DataFrame(A,index=idx,columns=K),pd.DataFrame(E,index=idx,columns=K); R=(A+.5)/(E+.5)
    for lab,base in(('fund-owned',hold),('up 30%+ in 6mo',WIN)): line(f'{lab} {w}d {s} 2x+',base&(R>=2)&(A>=3),base)
rows=[]; n_=len(K); cc=c[K].values; pv=px[K].values; ov=o[K].values
for nk in(60,100,150):
  for t in range(24,len(idx)-1):
    ok=np.where((ov[t]>=1)&(pv[t]>3)&(L[K].iloc[t-23:t+1].notna().sum().values>=20))[0]
    X=L[K].iloc[t-23:t+1,ok].fillna(0).clip(-.5,.5); X=X.sub(X.mean(axis=1),axis=0); X=((X-X.mean())/(X.std()+1e-9)).T.values; lab=fcluster(linkage(X,'ward'),nk,'maxclust')
    for g in np.unique(lab):
        q=ok[lab==g]
        if len(q)<4: continue
        r=lambda a,b:float((np.exp(cc[b,q]-cc[a,q])-1).mean()-(np.exp(spy.iloc[a+1:b+1].sum())-1)) if b<len(idx) else np.nan
        d=dict(nk=nk,m=idx[t],b3=r(t-3,t),b6=r(t-6,t),b12=r(t-12,t),f1=r(t,t+1),f3=r(t,t+3),f6=r(t,t+6))
        for (w,s),(A,E) in N7.items(): d[f'{s} {w}d']=(A[t,q].sum()+3)/(E[t,q].sum()+3); d[f'{s} {w}d e']=E[t,q].sum()
        rows.append(d)
G=pd.DataFrame(rows); G.to_pickle('GR7.pkl'); G['lead']=G.groupby(['nk','m']).b6.rank(pct=True)
def ln(lab,q,ref):
    o_=f'{lab:34s}'
    for h in('f1','f3','f6'):
        H=int(h[1]); v=[];tt=[];
        for nk in(60,100,150):
            g=G[G.nk==nk]; d=(g[q&ref].groupby('m')[h].mean()-g[ref].groupby('m')[h].mean()).dropna(); v.append(d.mean()); tt.append(d.mean()/d.std()*np.sqrt(len(d)/H))
        x=G[q&ref][h].dropna(); o_+=f' | {h} {np.mean(v)*100:+5.1f} t{np.mean(tt):4.1f} beat {(x>0).mean()*100:.0f}%'
    print(o_,'n',int((q&ref).sum()/3))
print('GROUPS, no hindsight',G.m.min(),G.m.max())
for lab,ref in {'every group':G.b6>-9,'leaders (top fifth)':G.lead>.8,'ahead 15+ in 6mo':G.b6>.15,'ahead 30+ in 6mo':G.b6>.3,'just starting':(G.b3>.01)&(G.b3<.1)&(G.b12<0)}.items():
    print('##',lab,'next 1/3/6 mo vs SPY',(G[ref][['f1','f3','f6']].mean()*100).round(1).tolist())
    for w in(7,14):
        for s in('all','big','stock sites'):
            k=f'{s} {w}d'; cov=G[k+' e']>=2; ln(k+' quiet <.7',cov&(G[k]<.7),ref); ln(k+' 1.5x+',cov&(G[k]>=1.5),ref); ln(k+' 2x+',cov&(G[k]>=2),ref)
