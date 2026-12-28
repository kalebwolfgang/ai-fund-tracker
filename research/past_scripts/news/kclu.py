from mon import *; from scipy.cluster.hierarchy import linkage,fcluster
o=O['theme']; ov=o[K].values; pv=px[K].values; cc=c[K].values
bad=[i for i,k in enumerate(K) if Z['MM'][:,J[i]].sum()>25000]
D_=np.maximum(Z['MM']-Z['HM'],0); print('left out as footer names:',[px.columns.get_loc(K[i]) for i in bad][:0],len(bad)); D_[:,J[bad]]=0
SP={('drop',s):spike(D_,NM,1,12,k=0.,sel=S[s]) for s in('all','big')}; SP['comp','all']=spike(Z['HM'],NM,1,12,k=0.,sel=S['all'])
out={k:[] for k in SP}
for nk in(60,100,150):
  B={k:{1:[],3:[]} for k in SP}; T_=[]
  for t in range(24,len(idx)-1):
    ok=np.where((ov[t]>=1)&(pv[t]>3)&(L[K].iloc[t-23:t+1].notna().sum().values>=20))[0]; X=L[K].iloc[t-23:t+1,ok].fillna(0).clip(-.5,.5); X=X.sub(X.mean(axis=1),axis=0); X=((X-X.mean())/(X.std()+1e-9)).T.values; lab=fcluster(linkage(X,'ward'),nk,'maxclust'); g=[ok[lab==q] for q in np.unique(lab) if (lab==q).sum()>=4]
    r=lambda a,b:np.array([np.log((np.exp(cc[b,q]-cc[a,q])).mean()) for q in g]) if b<len(idx) else None
    p1,p6=r(t-1,t),r(t-6,t); rk=lambda v:pd.Series(v).rank(pct=True).values-.5; T_.append(idx[t])
    for k,(R,A,E) in SP.items():
        a=np.array([A[t0+t,J[q]].sum() for q in g]); e=np.array([np.nansum(E[t0+t,J[q]]) for q in g]); m=e>=2; x=rk(np.where(m,(a+2)/(e+2),np.nan))
        for h in(1,3):
            y=r(t,t+h)
            if y is None or m.sum()<20: B[k][h].append(np.nan); continue
            Xx=np.column_stack([np.ones(m.sum()),x[m],rk(p1)[m],rk(p6)[m]]); B[k][h].append(np.linalg.lstsq(Xx,y[m],rcond=None)[0][1]*100)
  for k in SP:
    for h in(1,3): v=pd.Series(B[k][h],index=T_).dropna(); print(nk,'groups',k,f'{h}mo loudest minus quietest {v.mean():+.2f} t{v.mean()/v.std()*np.sqrt(len(v)/h):.1f}',v.groupby(v.index.year).mean().round(1).tolist())
