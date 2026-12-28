import numpy as np,pickle,pandas as pd,numba as nb,warnings; warnings.filterwarnings('ignore')
cal,sy,C,H,V,R=pickle.load(open('/home/claude/algo/px.pkl','rb')); zz=np.load('/home/claude/algo/sml_base.npz'); U,ix=zz['U'],zz['ix']; nms,SS=pickle.load(open('/home/claude/algo/nms.pkl','rb')); n=len(cal); LV=np.cumprod(1+np.nan_to_num(np.clip(R[:,ix],-.95,1.5)).astype(float),0); spr=np.nan_to_num(R[:,sy.index('SPY')]).astype(float); SP=np.cumprod(1+spr); del C,H,V,R
d2=lambda s:next(i for i in range(n) if cal[i]>=s)
@nb.njit(cache=True)
def run(P,B,LV,SP,t0,t1,N,buy,sell,cap,trail,mxh,cost,step,cool):
    m=P.shape[1]; cash=np.full(N,1.0/N); at=np.full(N,t0); top=np.full(N,-1); pk=np.zeros(N); path=np.empty(t1-t0+1); ps=np.zeros(N,nb.boolean); pend=np.full(N,-1); np_=0; val=np.empty(N); held=np.zeros(m,nb.boolean); last=np.full(m,-999); TR=np.empty((20000,5)); nt=0
    for t in range(t0,t1+1):
        for k in range(N): val[k]=cash[k]*(LV[t,top[k]]/LV[at[k],top[k]] if top[k]>=0 else SP[t]/SP[at[k]])
        for k in range(N):
            if ps[k]:
                if nt<20000: TR[nt,0]=top[k];TR[nt,1]=at[k];TR[nt,2]=t;TR[nt,3]=val[k]/cash[k]*(1-cost)**2-1;TR[nt,4]=SP[t]/SP[at[k]]-1; nt+=1
                held[top[k]]=False; last[top[k]]=t; cash[k]=val[k]*(1-cost); val[k]=cash[k]; top[k]=-1; at[k]=t; pk[k]=0; ps[k]=False
        if np_>0:
            fr=0; pool=0.0
            for k in range(N):
                if top[k]<0: fr+=1; pool+=val[k]
            b=0
            for k in range(N):
                if top[k]<0:
                    cash[k]=pool/fr; at[k]=t
                    if b<np_: cash[k]*=(1-cost); top[k]=pend[b]; held[pend[b]]=True; b+=1
                    val[k]=cash[k]
            np_=0
        path[t-t0]=val.sum()
        if t==t1: break
        cnt=0
        for k in range(N):
            g=top[k]
            if g<0: continue
            x=val[k]/cash[k]-1; pk[k]=max(pk[k],x)
            if t-at[k]>=mxh or x>=cap or 1+x<(1+pk[k])*(1-trail) or not P[t,g]>=sell: ps[k]=True
            else: cnt+=1
        if N-cnt>0 and (t-t0)%step==0 and B[t]:
            o=np.argsort(-P[t])
            for g in o:
                if np_>=N-cnt or not P[t,g]>=buy: break
                if held[g] or t-last[g]<cool: continue
                pend[np_]=g; np_+=1
    return path,TR[:nt]
def pct(P): return np.nan_to_num(pd.DataFrame(np.where(U,P,np.nan)).rank(axis=1,pct=True).values,nan=-1.)
def ex(p,m): d=np.diff(np.log(p))-np.diff(np.log(m)); return d.mean()*252*100,d.mean()/d.std()*252**.5,(p/np.maximum.accumulate(p)-1).min()*100
ALL=np.ones(n,bool)
def test(P,a,b,N=20,buy=.98,sell=.5,cap=9.,trail=1.,mxh=9999,cost=.0015,starts=(0,5,10,15),step=1,B=ALL,cool=10):
    r=[]
    for s in starts: p,tr=run(P,B,LV,SP,a+s,b,N,buy,sell,cap,trail,mxh,cost,step,cool); r.append(ex(p,SP[a+s:b+1])+(len(tr),))
    return np.array(r).mean(0)
