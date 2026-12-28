import w2; from w2 import *
import k13
from k13 import QQQ_,U,SIG,NEW,fa,f_
S=np.load('sml_base.npz')['ix']; Q=QQQ_['old']; nS=len(S); jof={x:i for i,x in enumerate(S)}
rs=np.clip(np.nan_to_num(R[:,S]),-.9,1.5).astype(float); LVs=np.ascontiguousarray(np.cumprod(1+rs,0).T); lss=np.log(LVs); css=np.cumsum(LVs,1); big=(fa>=0)&U
# which wave group is each stock in today, and how is that group doing
gid=np.full((nS,n),-1,np.int32)
for j,x in enumerate(mem):
    a,b=q0[vt[j]],end[vt[j]]
    for s in x:
        if s in jof: gid[jof[s],a:b]=j
tt=np.arange(n)
def gfeat(M): return np.where(gid>=0,M[gid,tt[None]],np.nan)
g={k:gfeat(o[k]) for k in('l21','l63','l126','p50','p200','score','fits','br50','brspy','hr30','rank63','hi252')}; g['r63']=gfeat(r63)
ovS=np.eye(nS,dtype=np.uint8); q=Q.T; ok=(q>=0)&big.T; s63=np.expm1(lss-np.concatenate([np.full((nS,63),np.nan),lss[:,:-63]],1)); s21=np.expm1(lss-np.concatenate([np.full((nS,21),np.nan),lss[:,:-21]],1)); s5=np.expm1(lss-np.concatenate([np.full((nS,5),np.nan),lss[:,:-5]],1))
sma=lambda k:(css-np.concatenate([np.zeros((nS,k)),css[:,:-k]],1))/k
def simS(e,x=None,T=ALL,K=40,tgt=0,trail=0,stop=0,maxd=0,cool=5,cost=.0015):
    e=np.ascontiguousarray(np.nan_to_num(e),np.float32); out=np.zeros(n); tr=np.zeros((60000,6)); xm=None if x is None else np.ascontiguousarray(x,np.uint8)
    k=W_(nS,n,P(LVs),P(e),None if xm is None else P(xm),P(ovS),P(SP),T[0],T[1],K,D(tgt),D(trail),D(stop),maxd,cool,D(cost),P(out),P(tr),60000); return out[T[0]:T[1]+1],tr[:k]
def stS(e,x=None,**k):
    o_=[]
    for T in SPLIT: p,_=simS(e,x,T,**k); s=SP[T[0]:T[1]+1]/SP[T[0]]; o_.append(ann(p)-ann(s))
    p,tr=simS(e,x,ALL,**k); r=tr[tr[:,5]!=9]; yr=(ALL[1]-ALL[0])/252
    return dict(x1=o_[0],x2=o_[1],dd=dd(p),yr=len(tr)/yr,win=np.mean(r[:,3]>0)*100,p10=np.mean(r[:,3]>=.095)*100,avg=r[:,3].mean()*100,vs=(r[:,3]-r[:,4]).mean()*100,days=np.mean(r[:,2]-r[:,1]))
def topn(mask,key,k):    # best k stocks of each wave today
    v=np.where(mask&(gid>=0),key,-1.); e=np.zeros_like(v,np.float32)
    for t in range(ALL[0]-1,n):
        c=v[:,t]; i=np.argsort(-c); i=i[c[i]>0]; gg=gid[i,t]; cnt={}
        for a,b in zip(i,gg):
            if cnt.get(b,0)<k: cnt[b]=cnt.get(b,0)+1; e[a,t]=c[a]
    return e
WAVE={'group up 15%+ in 3mo':g['r63']>.15,'group beat SPY 1mo, most stocks up':(g['l21']>.04)&(g['br50']>.7),'group trend score 60+':(g['score']>=.6)&(g['fits']>0),'group top fifth 3mo':g['rank63']>.8,'any group':gid>=0}
bad={'wave over':None}
if __name__=='__main__':
    rows=[]; xw=(g['score']<.4)&(gid>=0); m50s=LVs<sma(50); weak=q<.7
    EXS={'+10 or -10':dict(tgt=.1,stop=.1),'+10, else 3mo':dict(tgt=.1,maxd=63),'+20, trail 15':dict(tgt=.2,trail=.15),'trail 15':dict(trail=.15),'trail 25':dict(trail=.25),'under 50 day':dict(x=m50s),'wave over (score<40)':dict(x=xw),'stock leaves top 30%':dict(x=weak),'stock leaves top 30% or wave over':dict(x=weak|xw),'hold 3mo':dict(maxd=63)}
    for a,w in WAVE.items():
        for kn,key,mk in(('best by 24-vote score',q,ok&(q>=.8)),('fastest 3mo',s63,ok&(s63>0)),('fastest 3mo, any stock',s63,(q>=-1)&U.T&(s63>0))):
            for k in(2,):
                e=topn(w&mk,key,k)
                for b,x in EXS.items():
                    for K in(20,50): rows.append(dict(wave=a,stock=kn,exit=b,K=K,**stS(e,**x,K=K)))
        print(a,flush=True)
    d=pd.DataFrame(rows); d['x']=(d.x1*3.9+d.x2*3)/6.9; d.to_pickle('w3.pkl'); c=['x1','x2','x','dd','yr','win','p10','avg','vs','days']
    for k in('wave','stock','exit','K'): print(d.groupby(k)[c].mean().round(1).sort_values('x').to_string())
    print(d.sort_values('x',ascending=False).head(20).round(1).to_string())
