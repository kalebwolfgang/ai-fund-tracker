import numpy as np,pickle,sys
from eng import *
V=np.load(B+'V.npy',mmap_mode='r'); R=np.load(B+'R.npy',mmap_mode='r'); sp=np.load(B+'speed.npy',mmap_mode='r'); nw=np.load(B+'news.npy',mmap_mode='r')
L_=np.cumsum(np.log1p(np.nan_to_num(np.array(R))),0,dtype=np.float32); S_=np.cumsum(np.log1p(SPY)); IDX=np.cumsum(np.where(np.isfinite(PRICE),0,0),0)
cs=np.cumsum(np.exp(L_),0,dtype=np.float64)
rng=np.random.default_rng(1)
def one(t,top):
    v=np.nan_to_num(V[t],nan=-1); js=np.argsort(-v)[:top]; js=js[v[js]>0]
    x=L_[t-242:t+1][:,js]-L_[t-252:t-9][:,js]-0; x=np.clip(x-x.mean(1,keepdims=True),-.4,.4); x-=x.mean(0); x/=np.maximum(np.sqrt((x**2).sum(0)),1e-6)
    C=x.T@x; ck=CIK[js]; np.fill_diagonal(C,-9)
    nb=np.argpartition(-C,5,axis=1)[:,:5]; co=np.take_along_axis(C,nb,1).mean(1)
    G=np.c_[np.arange(len(js)),nb]
    ab=np.exp(L_[t][js])>(cs[t][js]-cs[t-200][js])/200
    out={}
    for L in(63,126,252):
        ld=(L_[t]-L_[t-L])[js]-(S_[t]-S_[t-L]); med=np.median(ld[G],1); ok=((ld[G]>0).sum(1)>=5)&(ab[G].sum(1)>=5)
        o=np.where(ok)[0]; o=o[np.argsort(-med[o])]
        # random twins: seed + 5 random stocks with a similar own lead, also climbing
        r=np.argsort(-ld); r=r[(ld[r]>0)&ab[r]]; pos={j:i for i,j in enumerate(r)}; rg=[]
        for g in o[:150]:
            k=[pos[j] for j in G[g] if j in pos]; pick=[]
            for p in k[:6]:
                q=int(np.clip(p+rng.integers(-25,26),0,len(r)-1)); pick.append(r[q])
            rg.append((pick+[r[min(p,len(r)-1)]]*6)[:6])
        out[L]=dict(G=js[G[o[:400]]],med=med[o[:400]],co=co[o[:400]],rnd=js[np.array(rg,int)] if rg else np.zeros((0,6),int),own=js[r[:400]],speed=np.array(sp[t])[js][G[o[:400]]].sum(1),news=np.array(nw[t])[js][G[o[:400]]].sum(1))
    return out
if __name__=='__main__':
    a=day('2012-01-03'); OUT={}
    for top in(1000,3000):
        for off in(0,7,14):
            for t in range(a+off,N-2,21): OUT[top,t]=one(t,top)
        print(top,'done',flush=True)
    pickle.dump(OUT,open(B+'groups.pkl','wb'))
