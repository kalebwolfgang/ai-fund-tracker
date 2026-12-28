import numpy as np,pandas as pd,pickle,sys
def panel(X,name,minp,need=252,step=21,k=10,liq=None,first=0):
    r=X.pct_change(fill_method=None); r=r.where(r.abs()<1.5); V=np.nan_to_num(r.values); lr=np.log1p(V).cumsum(0); ok=X.notna().values; px=X.values; N=len(X); out=[]
    for t in range(need+first,N-22,step):
        u=np.where(ok[t-need:t+2].all(0)&(px[t]>minp)&(liq.values[t]>5e6 if liq is not None else True))[0]
        if len(u)<80: continue
        W=np.clip(V[t-need+1:t+1][:,u],-.15,.15); mk=W.mean(1); b=((W-W.mean(0))*(mk-mk.mean())[:,None]).mean(0)/mk.var(); Z=(W-b*mk[:,None])[-min(need,252):]; Z=Z-Z.mean(0); Z/=np.sqrt((Z**2).sum(0))+1e-12; C=Z.T@Z; np.fill_diagonal(C,-9); nb=np.argsort(-C,axis=1)[:,:k]; tie=np.take_along_axis(C,nb,1).mean(1)
        L=lr[:,u]; g=lambda n,a=0:np.exp(L[t-a]-L[t-a-n])-1; pr=lambda a:pd.Series(a).rank(pct=True).values; sm=lambda a:np.clip(a,-1,2)
        a6,a3,a1=g(126),g(63),g(21); a12=g(min(need-1,250)); H6,H3,H1,H12=[sm(a)[nb].mean(1) for a in(a6,a3,a1,a12)]; ex=V[t-125:t+1][:,u]-mk[-126:,None]; hx=ex[:,nb].mean(2); d=dict(date=X.index[t],t=t,s=u,own6=pr(a6),own3=pr(a3),own1=pr(a1),own12=pr(a12),herd6=pr(H6),herd3=pr(H3),herd1=pr(H1),herd12=pr(H12),steady=pr((ex>0).mean(0)),hsteady=pr((hx>0).mean(0)),tie=pr(tie),vol=pr(ex.std(0)),beta=pr(b),hjolt=hx[-63:].max(0)/hx.std(0),hbr=(pr(a3)[nb]>.5).mean(1),ojolt=ex[-63:].max(0)/ex.std(0))
        for h in(21,63,126):
            if t+1+h<N: f=np.exp(lr[t+1+h][u]-lr[t+1][u])-1; d[f'x{h}']=f-f.mean(); d[f'f{h}']=f
            else: d[f'x{h}']=np.full(len(u),np.nan); d[f'f{h}']=d[f'x{h}']
        out.append(pd.DataFrame(d))
    D=pd.concat(out,ignore_index=True); pickle.dump(D,open(f'H_{name}.pkl','wb')); print(name,len(D),D.date.min(),D.date.max()); return D
def line(D,m,h,step=21,cost=.002):
    x=D[m].groupby('date')[f'x{h}'].agg(['mean','size']); x=x[x['size']>=3]['mean'].dropna()-cost
    if len(x)<4: return (np.nan,np.nan)
    n=max(len(x)*step/h,1); return round(x.mean()*100*21/h,2),round(x.mean()/x.std()*n**.5,1)
def rules(D):
    o,o12,h,h12,h3=D.own6>.8,D.own12>.8,D.herd6>.8,D.herd12>.8,D.herd3>.8
    return {'strong stock (6mo)':o,'strong stock, strong herd':o&h,'strong stock, herd not strong':o&(D.herd6<.6),'weak stock, strong herd':(D.own6<.5)&h,'strong herd (any stock)':h,'strong herd 12mo':h12,'strong stock+herd 12mo':o12&h12,'strong+herd both 6 & 12mo':o&h&o12&h12,'strong+herd, steady herd':o&h&(D.hsteady>.7),'strong+herd, steady stock':o&h&(D.steady>.7),'strong+herd, no herd jolt':o&h&(D.hjolt<3),'strong+herd, herd jolt':o&h&(D.hjolt>=3),'strong+herd, wide herd':o&h&(D.hbr>=.8),'strong+herd, tight tie':o&h&(D.tie>.6),'strong+herd, resting this month':o&h&(D.own1<.5),'strong+herd, herd resting':o&h&(D.herd1<.5),'strong+herd, calmer half':o&h&(D.vol<.6),'strong+herd, jumpy':o&h&(D.vol>.8),'strong 12mo+herd, resting this month':o12&h12&(D.own1<.4),'strong 12mo+herd, not stretched 3mo':o12&h12&(D.own3<.7),'own over herd (leader of herd)':o&h&(D.own6>D.herd6+.05),'herd pulling (stock behind herd)':(D.own6<D.herd6-.15)&h}
if __name__=='__main__':
    X,_=pickle.load(open('SP.pkl','rb')); X=X[X.index>19750101]; A=panel(X,'SP',1)
    Y=pd.read_csv('skf/datasets/nasdaq_dataset.csv.gz',index_col=0); B=panel(Y,'NQ',3)
    T,_=pickle.load(open('KB_T.pkl','rb')); K=panel(T*100,'KB',0,need=200)
    S1=A[A.date<20000101]; S2=A[A.date>=20000101]
    for h in(21,63,126):
        R=[]
        for q in rules(A): R.append((q,*line(S1,rules(S1)[q],h),*line(S2,rules(S2)[q],h),*line(B,rules(B)[q],h),*line(K,rules(K)[q],h),round(rules(K)[q].groupby(K.date).sum().mean())))
        print('\nHOLD',h,'extra % a month over the average stock after costs'); print(pd.DataFrame(R,columns='rule S&P75-99 t S&P00-15 t2 Nasd18-23 t3 YOURS t4 n'.split()).to_string(index=False))
