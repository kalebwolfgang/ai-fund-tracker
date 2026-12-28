from mon import *; from scipy.cluster.hierarchy import linkage,fcluster
import sys
o=O['theme']; rows=[]
SP={s:spike(Z['HM'],NM,1,12,k=0.,sel=S[s]) for s in('all','big','stock sites')}; SP3=spike(Z['HM'],NM,3,12,k=0.,sel=S['all'])
kj=dict(zip(K,J))
for nk in(60,100,150):
  for t in range(24,len(idx)-1):
    ok=[k for k in K if o[k].iloc[t]>=1 and np.isfinite(px[k].iloc[t]) and px[k].iloc[t]>3]; W_=L[ok].iloc[t-23:t+1]; ok=[k for k,v in zip(ok,W_.notna().sum()>=20) if v]
    X=L[ok].iloc[t-23:t+1].fillna(0).clip(-.5,.5); X=X.sub(X.mean(axis=1),axis=0); X=((X-X.mean())/(X.std()+1e-9)).T.values; lab=fcluster(linkage(X,'ward'),nk,'maxclust')
    for g in np.unique(lab):
        m=[ok[i] for i in np.where(lab==g)[0]]
        if len(m)<4: continue
        q=[kj[k] for k in m]; r=lambda a,b:float((np.exp(c[m].iloc[b]-c[m].iloc[a])-1).mean()-(np.exp(spy.iloc[a+1:b+1].sum())-1)) if b<len(idx) else np.nan
        d=dict(nk=nk,t=t,m=idx[t],n=len(m),b1=r(t-1,t),b3=r(t-3,t),b6=r(t-6,t),b12=r(t-12,t),f1=r(t,t+1),f3=r(t,t+3),f6=r(t,t+6),net=float((MV['n_new'][m].iloc[t]+MV['n_up'][m].iloc[t]-MV['n_down'][m].iloc[t]-MV['n_out'][m].iloc[t]).sum()/max(o[m].iloc[t].sum(),1)))
        for s,(R,A,E) in SP.items(): a,e=A[t0+t][q],E[t0+t][q]; d[s+'_a']=a.sum(); d[s+'_e']=np.nansum(e); w=a.max() if len(a) else 0; d[s+'_br']=float((a>e+1).mean())
        a,e=SP3[1][t0+t][q],SP3[2][t0+t][q]; d['w3']=(np.nansum(a)+3)/(np.nansum(e)+3)
        rows.append(d)
G=pd.DataFrame(rows); G.to_pickle('GR.pkl'); print(len(G))
