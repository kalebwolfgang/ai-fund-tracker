import numpy as np,pandas as pd,pickle,rdata,warnings,sys,os; warnings.filterwarnings('ignore')
def sp():
    p=rdata.parser.parse_file('qrmdata/data/SP500_const.rda'); o=p.object.value[0]; a=o.attributes; idx=None
    while a is not None:
        if getattr(a.tag.value,'value',a.tag.value)==b'index' or (a.tag.referenced_object is not None and a.tag.referenced_object.value.value==b'index'): idx=np.array(a.value[0].value)
        a=a.value[1] if len(a.value)>1 and a.value[1].info.type.name=='LIST' else None
    d=rdata.read_rda('qrmdata/data/SP500_const.rda'); A=d['SP500_const']; X=pd.DataFrame(A.values,pd.to_datetime(idx,unit='s').strftime('%Y%m%d').astype(int),[str(s) for s in A.coords['dim_1'].values]); i=d['SP500_const_info']; return X,dict(zip(i.Ticker.astype(str),i.Sector.astype(str)))
def nq(): X=pd.read_csv('skf/datasets/nasdaq_dataset.csv.gz',index_col=0); X.index=[int(x.replace('-','')) for x in X.index]; return X,{}
def flocks(X,name,need=252,size=10,ng=60,step=21,vol=None,minp=3.):
    r=X.pct_change(fill_method=None); r=r.where(r.abs()<1.5); V=r.values; N,S=V.shape; out=[]; lr=np.log1p(np.nan_to_num(V)).cumsum(0); have=np.isfinite(V)
    for t in range(need+5,N-5,step):
        u=np.where((have[t-need:t+1].mean(0)>.98)&(X.values[t]>minp)&have[t]&(vol.values[t]>5e6 if vol is not None else True))[0]
        if len(u)<60: continue
        W=np.clip(np.nan_to_num(V[t-need+1:t+1][:,u]),-.15,.15); mk=W.mean(1); b=((W-W.mean(0))*(mk-mk.mean())[:,None]).mean(0)/mk.var(); Z=W-b*mk[:,None]
        def cor(a): a=a-a.mean(0); a=a/(np.sqrt((a**2).sum(0))+1e-12); return a.T@a
        C=cor(Z[-126:]); C3=cor(Z[-63:]); Cold=cor(Z[:-126]) ; np.fill_diagonal(C,-1)
        nb=np.argsort(-C,axis=1)[:,:size-1]; G=np.concatenate([np.arange(len(u))[:,None],nb],1)
        np.fill_diagonal(C,0); 
        def coh(K,g): return np.array([(K[np.ix_(q,q)].sum()-np.trace(K[np.ix_(q,q)]))/(size*(size-1)) for q in g])
        ch=coh(C,G); used=np.zeros(len(u),bool); pick=[]
        for j in np.argsort(-ch):
            if used[G[j]].sum()<=2: pick.append(j); used[G[j]]=True
            if len(pick)>=ng: break
        G=G[pick]; c6=ch[pick]; c3=coh(C3,G); c0=coh(Cold,G); L=lr[:,u]; al=lambda k:np.log(np.exp(L[t]-L[t-k]).mean())
        A={k:np.log(np.exp(L[t]-L[t-k])[G].mean(1))-al(k) for k in(5,21,63,126,250)}; st={k:(L[t]-L[t-k]) for k in(21,63,126)}; Wx=W-mk[:,None]; gd=Wx[:,G].mean(2) # days x groups
        sd=gd[-126:].std(0); row=dict(t=t,date=X.index[t],n=len(u)); fw={}
        for H in(21,42,63):
            e=t+1+H
            if e<N: f=np.exp(lr[e][u]-lr[t+1][u])-1; fw[f'f{H}']=f[G].mean(1)-f.mean(); fw[f'm{H}']=np.full(len(G),f.mean())
            else: fw[f'f{H}']=np.full(len(G),np.nan); fw[f'm{H}']=fw[f'f{H}']
        ml=np.cumsum(mk); mx=np.maximum.accumulate(ml)[-1]
        out.append(pd.DataFrame(dict(row,coh=c6,coh_up=c3-c0,coh_new=c6-c0,a5=A[5],a21=A[21],a63=A[63],a126=A[126],a250=A[250],z126=gd[-126:].sum(0)/(sd*126**.5),br63=(st[63][G]>np.median(st[63])).mean(1),br21=(st[21][G]>np.median(st[21])).mean(1),steady=(gd[-126:]>0).mean(0),jolt=gd[-63:].max(0)/sd,down=gd[-126:][mk[-126:]<0].sum(0),up=gd[-126:][mk[-126:]>=0].sum(0),beta=b[G].mean(1),old=A[250]-A[63],wake=gd[-21:].std(0)/sd,slump=ml[-1]-mx,mk200=ml[-1]-ml[-200:].mean(),seed=[X.columns[u[g[0]]] for g in G],mem=[' '.join(X.columns[u[g]]) for g in G],**fw)))
    D=pd.concat(out,ignore_index=True); pickle.dump(D,open(f'F_{name}.pkl','wb')); print(name,len(D),D.date.min(),D.date.max(),'groups/date',D.groupby('date').size().median(),'stocks',D.n.min(),D.n.max(),'coh',D.coh.mean().round(2)); return D
if __name__=='__main__':
    X,s=sp(); pickle.dump((X,s),open('SP.pkl','wb')); print(X.index[0],X.index[-1]); flocks(X,'SP',size=8,ng=40,minp=.5)
    X,_=nq(); flocks(X,'NQ')
