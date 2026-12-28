import numpy as np,pandas as pd,pickle
def run(X,name,minp,step=5,need=260):
    r=X.pct_change(fill_method=None); r=r.where(r.abs()<1.5); V=np.nan_to_num(r.values); lr=np.log1p(V).cumsum(0); ok=X.notna().values; N=len(X); u0=ok[need:].mean(); mk=np.array([V[i][ok[i]&(np.abs(V[i])<.5)].mean() if ok[i].any() else 0 for i in range(N)]); ml=np.log1p(mk).cumsum(); M=pd.Series(np.exp(ml)); bl=(M<M.rolling(200,min_periods=150).mean()); near=(bl.rolling(63,min_periods=1).max()>0).values; sd=r.rolling(126,min_periods=100).std().values; jz=(r/r.rolling(126,min_periods=100).std().shift(1)).rolling(63,min_periods=40).max().values; rec=[]
    px=X.values
    for t in range(need,N-127,step):
        u=np.where(ok[max(t-250,0):t+1].all(0)&(px[t]>minp)&ok[t+1])[0]
        if len(u)<80: continue
        g=lambda k,a=0:lr[t-a][u]-lr[t-a-k][u]
        a6,a12,a3,a1=g(126),g(min(250,t)),g(63),g(21); q=lambda a:pd.Series(a).rank(pct=True).values; big=V[t-62:t+1][:,u].max(0); steady=(V[t-125:t+1][:,u]>mk[t-125:t+1,None]).mean(0); old=g(187,63)
        S={'leader 6mo (top 10%)':q(a6)>.9,'leader 12mo (top 10%)':q(a12)>.9,'leader 3mo (top 10%)':q(a3)>.9}
        for nm,b in list(S.items()):
            S[nm+' + quiet']=b&(jz[t][u]<2.5); S[nm+' + jolt']=b&(jz[t][u]>4); S[nm+' + steady']=b&(q(steady)>.7); S[nm+' + was behind before']=b&(old<np.median(old)); S[nm+' + dip this month']=b&(a1<np.median(a1)); S[nm+' + quiet + steady']=b&(jz[t][u]<2.5)&(q(steady)>.7)
        for H in(63,126):
            f=np.exp(lr[t+1+H][u]-lr[t+1][u])-1; av=f.mean()
            for nm,b in S.items():
                if b.sum()>=3: rec.append((X.index[t],bool(near[t]),H,nm,f[b].mean()-av-.002,b.sum()))
    D=pd.DataFrame(rec,columns='date slump H rule x n'.split()); out=[]
    for (H,nm),d in D.groupby(['H','rule']):
        o=[H,nm]
        for s in(None,True,False):
            e=d if s is None else d[d.slump==s]; n=max(len(e)*step/H,1); o+=[round(e.x.mean()*100*21/H,2),round(e.x.mean()/e.x.std()*n**.5,1) if len(e)>10 else np.nan]
        out.append(o)
    print('\n==',name,'share of time slump',round(near[need:].mean(),2)); print(pd.DataFrame(out,columns='H rule all t slump/after t2 calm t3'.split()).to_string(index=False)); return D
X,s=pickle.load(open('SP.pkl','rb')); run(X[X.index>19800101],'S&P members 1980-2015: extra % a month over the average stock',1)
Y=pd.read_csv('skf/datasets/nasdaq_dataset.csv.gz',index_col=0); run(Y,'Nasdaq 2018-2023',3)
T,_=pickle.load(open('KB_T.pkl','rb')); run(T*100,'YOUR 1,783 stocks 2025-26',0,need=200)
