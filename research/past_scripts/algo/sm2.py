import numpy as np,pickle,pandas as pd,warnings,time,gc; warnings.filterwarnings('ignore')
from sklearn.linear_model import Ridge; from sklearn.ensemble import HistGradientBoostingRegressor as HG
XR=np.load('XR.npy',mmap_mode='r'); U=np.load('sml_base.npz')['U']; nms=pickle.load(open('nms.pkl','rb'))[0]; cal=pickle.load(open('px.pkl','rb'))[0]; n,m,F=XR.shape
at=lambda d:next(i for i in range(n) if cal[i]>=d); s0=at('2020-01-06'); refits=[at(d) for d in('2021-07-01','2022-01-03','2022-07-01','2023-01-03','2023-07-03','2024-01-02','2024-07-01','2025-01-02','2025-07-01','2026-01-02','2026-07-01')]+[n]; t=time.time()
for h in(21,63,5):
    YR=pd.DataFrame(np.where(U,np.load(f'Y{h}.npy'),np.nan)).rank(axis=1,pct=True).values.astype(np.float32)-.5
    P={k:np.full((n,m),np.nan,np.float32) for k in('points','pairs','trees')}
    for a,b in zip(refits,refits[1:]):
        d=np.arange(s0,a-h-1,6); T_,J=np.where(U[d]&np.isfinite(YR[d])); tr=d[T_]; X=np.asarray(XR[tr,J],np.float32); y=YR[tr,J]; te=np.arange(a,b); TT,JJ=np.where(U[te]); XT=np.asarray(XR[te[TT],JJ],np.float32)
        w=Ridge(alpha=len(X)*.02).fit(X,y); P['points'][te[TT],JJ]=w.predict(XT)
        hi=(X>.3).astype(np.float32); hT=(XT>.3).astype(np.float32); res=y-w.predict(X); N=hi.T@hi; Sg=(hi*res[:,None]).T@hi; tt_=Sg/np.sqrt(np.maximum(N,1))/res.std(); iu=np.triu_indices(F,1); o=np.argsort(-np.abs(tt_[iu]))[:40]; pa=[(iu[0][q],iu[1][q]) for q in o]
        Q=np.column_stack([X,hi]+[hi[:,i]*hi[:,j] for i,j in pa]); w2=Ridge(alpha=len(X)*.02).fit(Q,y); del Q; QT=np.column_stack([XT,hT]+[hT[:,i]*hT[:,j] for i,j in pa]); P['pairs'][te[TT],JJ]=w2.predict(QT); del QT,hi,hT
        g=HG(max_iter=120,learning_rate=.05,max_leaf_nodes=16,min_samples_leaf=1500,l2_regularization=50,max_features=.4,random_state=0).fit(X,y); P['trees'][te[TT],JJ]=g.predict(XT)
        print(h,cal[a],len(X),round(time.time()-t),[nms[i]+'+'+nms[j] for i,j in pa[:4]],flush=True)
        if cal[a][:7]=='2024-01': print('  points learned on 2020-23:',sorted(zip(w.coef_.round(3).tolist(),nms),reverse=True),'\n  pairs:',[(nms[i]+' + '+nms[j],round(float(tt_[i,j]),1)) for i,j in pa[:12]],flush=True)
        del X,XT; gc.collect()
    pickle.dump(P,open(f'P{h}.pkl','wb'),protocol=5)
