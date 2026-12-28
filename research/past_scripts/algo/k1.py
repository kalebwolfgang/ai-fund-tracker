import numpy as np,pickle,pandas as pd,warnings; warnings.filterwarnings('ignore')
XR=np.load('XR.npy',mmap_mode='r'); U=np.load('sml_base.npz')['U']; nms=pickle.load(open('nms.pkl','rb'))[0]; cal=pickle.load(open('px.pkl','rb'))[0]; n,m,F=XR.shape
yr=np.array([c[:4] for c in cal]); at=lambda d:next(i for i in range(n) if cal[i]>=d)
P={h:pickle.load(open(f'P{h}.pkl','rb')) for h in(21,63)}
print('stocks tradable per day by year',{y:int(U[yr==y].sum(1).mean()) for y in sorted(set(yr))})
YS=['2020','2021','2022','2023','2024','2025']
for h in(21,63):
    Y=np.load(f'Y{h}.npy'); rows=[]
    def stat(name,get):
        ic={y:[] for y in YS}; sp={y:[] for y in YS}
        for t in range(at('2020-02-03'),at('2025-12-31')-h-1,10):
            o=U[t]&np.isfinite(Y[t]); x=get(t)[o]; y=Y[t][o]; g=np.isfinite(x)
            if g.sum()<100: continue
            rx=pd.Series(x[g]).rank(pct=True).values; ry=pd.Series(y[g]).rank(pct=True).values; ic[yr[t]].append(np.corrcoef(rx,ry)[0,1]); q=rx>.9; b=rx<=.1; yy=np.clip(y[g],-1,1.5); sp[yr[t]].append((yy[q].mean(),yy[b].mean(),yy.mean()))
        I=[np.mean(ic[y]) if ic[y] else np.nan for y in YS]; S=np.array([np.mean(sp[y],0) if sp[y] else (np.nan,)*3 for y in YS]); a=np.concatenate([ic[y] for y in YS if ic[y]]); rows.append((name,a.mean()*100,a.mean()/a.std()*np.sqrt(len(a)*10/h),*np.round(np.array(I)*100,1),*(np.nanmean(S,0)*100)))
    for i,k in enumerate(nms): stat(k,lambda t,i=i:np.where(XR[t,:,i]==0,np.nan,XR[t,:,i]).astype(float))
    for k in P[h]: stat('LEARNED '+k,lambda t,k=k:P[h][k][t].astype(float))
    d=pd.DataFrame(rows,columns=['what','IC','t']+YS+['top10%','bottom10%','avg']).sort_values('t'); print(f'\n== next {h} days, stock level, vs SPY'); print(d.round(1).to_string(index=False))
