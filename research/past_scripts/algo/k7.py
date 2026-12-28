from k3 import *
from scipy.cluster.hierarchy import linkage,fcluster; from scipy.spatial.distance import squareform
import functools
qr=None; lr_=np.log1p(np.clip(r,-.5,1)); rel_=lr_-np.log1p(spr)[:,None]
v126=f_('vol126')
def raw(k):   # real numbers, not ranks
    c=np.cumsum(rel_,0); bk=lambda a,j:np.concatenate([np.zeros((j,a.shape[1])),a[:-j]]); return c-bk(c,k)
c_=np.cumsum(rel_,0); s2=np.cumsum(rel_**2,0); bk=lambda a,j:np.concatenate([np.full((j,a.shape[1]),np.nan),a[:-j]])
sd=np.sqrt(np.maximum((s2-bk(s2,126))/126,1e-6)); m12=(bk(c_,21)-bk(c_,252)); m6=c_-bk(c_,126)
rr=lambda x:np.nan_to_num(pd.DataFrame(np.where(U,x,np.nan)).rank(axis=1,pct=True).values-.5).astype(np.float32)
STEADY=(rr(m12/sd)+rr(m6/sd)+rr((c_-pd.DataFrame(c_).rolling(200,min_periods=150).mean().values)/sd))/3
NEWS=NEW; many=fa>=0
TOP=300
@functools.lru_cache(None)
def clus(t,key,nc=15):
    q=QQQ_[key][t]; o=np.argsort(-q)[:TOP]; x=rel_[t-251:t+1,o]; z=(x-x.mean(0))/(x.std(0)+1e-9); c=np.clip(z.T@z/len(z),-1,1); d=np.sqrt((1-c)/2); np.fill_diagonal(d,0); return dict(zip(o,fcluster(linkage(squareform(d,checks=False),'ward'),nc,'maxclust')))
QQQ_={}
MA={k:pd.DataFrame(LV).rolling(k,min_periods=k//2).mean().values for k in(50,100,200)}
def port2(key,a,b,N=20,keep=.8,cap=99,scale=None,step=21,off=0,cost=.0015,iv=False,exitr=None,bars=None,mk=None):
    Q=QQQ_[key]; w=np.zeros(U.shape[1]); out=np.empty(b-a+1); out[0]=1; v=1.; hold=[]; spyw=1.; to=0; te=[]; base=np.zeros_like(w); peak={}; pend=[]
    for t in range(a,b):
        g=(w*r[t+1]).sum()+spyw*spr[t+1]; v*=1+g; w=w*(1+r[t+1])/(1+g); spyw=spyw*(1+spr[t+1])/(1+g)
        for i in list(peak):
            if w[i]<=1e-9: del peak[i]
        for i in np.where(w>1e-9)[0]: peak[i]=max(peak.get(i,0),LV[t+1,i])
        if pend:      # decided at yesterday's close, sold at this one
            for i in pend: v*=1-2*cost*w[i]; to+=w[i]; spyw+=w[i]; w[i]=0
            hold=[i for i in hold if i not in pend]; pend=[]
        if exitr and not((t-a-off)%step==0 and t-a>=off):
            for i in np.where(w>1e-9)[0]:
                if (exitr[0]=='ma' and LV[t+1,i]<MA[exitr[1]][t+1,i]) or (exitr[0]=='stop' and LV[t+1,i]<peak[i]*(1-exitr[1])): pend.append(i)
        if (t-a-off)%step==0 and t-a>=off:
            pend=[]
            q=Q[t]; cl=clus(t,key) if cap<99 else {}; k=[]; n_={}
            def put(i):
                c=cl.get(i,-i-1)
                if exitr and exitr[0]=='ma' and LV[t,i]<MA[exitr[1]][t,i]: return
                if n_.get(c,0)<cap: n_[c]=n_.get(c,0)+1; k.append(i)
            for i in sorted((i for i in hold if q[i]>=keep),key=lambda i:-q[i]): put(i)
            for i in np.argsort(-q)[:TOP]:
                if len(k)>=N or q[i]<.85: break
                if i not in k: put(i)
            hold=k; h=np.array(k,int); z=1/sd[t,h] if iv else np.ones(len(h)); z=z/z.sum(); e=1.
            if scale: x=(r[t-62:t+1,h]*z).sum(1)-spr[t-62:t+1]; e=min(1.,scale/(x.std()*252**.5+1e-9))
            if mk and SP[t]<m200[t]: e*=mk
            nw=np.zeros_like(w); nw[h]=z*e; ns=1-e; d=np.abs(nw-w).sum()+abs(ns-spyw); v*=1-cost*d; to+=d/2; w=nw; spyw=ns
        out[t+1-a]=v
    return out,to/((b-a)/252)
def ev(name,key,Ts=(T1,T2),offs=(0,5,10,15),pr=True,**o):
    L=[]; 
    for T in Ts: P=[port2(key,*T,off=s,**o) for s in offs]; p=np.mean([x[0] for x in P],0); s=st(p,*T); L+=[s[0]-s[1],s[2],s[3],np.mean([x[1] for x in P])]
    if pr: print(f"{name:52} 20-23 {L[0]:+5.1f} ({L[1]:+.2f}) dd {L[2]:.0f} | 24-25 {L[4]:+5.1f} ({L[5]:+.2f}) dd {L[6]:.0f} | turn {L[3]:.1f}",flush=True)
    return L
for k,S in {'old':no(SIG+NEW/2,~many),'steady':no(STEADY+NEW/2,~many),'steady all':STEADY+NEW/2,'steady no news':no(STEADY,~many),'steady veto':no(STEADY+NEW/2,~many|(fn>.3)),'steady no funds, no news':STEADY,'mix':no((SIG+STEADY)/2+NEW/2,~many)}.items(): QQQ_[k]=rk(S)
QQQ_['old all']=rk(SIG+NEW/2); QQQ_['old veto']=rk(no(SIG+NEW/2,~many|(fn>.4))); QQQ_['old no news']=rk(no(SIG,~many))
if __name__=='__main__':
    k='old'; ev('max 3 per group',k,cap=3)
    for s in(.10,.15,.20,.25): ev(f'max 3 + shrink when wild ({s:.0%})',k,cap=3,scale=s)
    print('faster exits, checked every day'); 
    for x in(('ma',50),('ma',100),('ma',200),('stop',.15),('stop',.2),('stop',.3)): ev(f'max 3 + sell on {x}',k,cap=3,exitr=x)
    ev('max 3 + 100 day exit + shrink 15%',k,cap=3,exitr=('ma',100),scale=.15); ev('max 3 + 200 day exit + shrink 15%',k,cap=3,exitr=('ma',200),scale=.15)
    print('buckets, max 3 + shrink 15%'); 
    for q in('old','old no news','old all','old veto'): ev(q,q,cap=3,scale=.15)
    for N in(10,15,30,40): ev(f'{N} stocks',k,cap=3,scale=.15,N=N)
    for c in(2,4): ev(f'max {c}',k,cap=c,scale=.15)
