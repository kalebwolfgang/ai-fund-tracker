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
def port2(key,a,b,N=20,keep=.8,cap=99,scale=None,step=21,off=0,cost=.0015,iv=False,trail=None,lead=None):
    Q=QQQ_[key]; w=np.zeros(U.shape[1]); out=np.empty(b-a+1); out[0]=1; v=1.; hold=[]; spyw=1.; to=0; te=[]; base=np.zeros_like(w); peak={}
    for t in range(a,b):
        g=(w*r[t+1]).sum()+spyw*spr[t+1]; v*=1+g; w=w*(1+r[t+1])/(1+g); spyw=spyw*(1+spr[t+1])/(1+g)
        if (t-a-off)%step==0 and t-a>=off:
            q=Q[t]; cl=clus(t,key) if cap<99 else {}; k=[]; n_={}
            def put(i):
                c=cl.get(i,-i-1)
                if n_.get(c,0)<cap: n_[c]=n_.get(c,0)+1; k.append(i)
            for i in sorted((i for i in hold if q[i]>=keep),key=lambda i:-q[i]): put(i)
            for i in np.argsort(-q)[:TOP]:
                if len(k)>=N or q[i]<.85: break
                if i not in k: put(i)
            hold=k; h=np.array(k,int); z=1/sd[t,h] if iv else np.ones(len(h)); z=z/z.sum(); e=1.
            if scale: x=(r[t-62:t+1,h]*z).sum(1)-spr[t-62:t+1]; e=min(1.,scale/(x.std()*252**.5+1e-9))
            nw=np.zeros_like(w); nw[h]=z*e; ns=1-e; d=np.abs(nw-w).sum()+abs(ns-spyw); v*=1-cost*d; to+=d/2; w=nw; spyw=ns
        out[t+1-a]=v
    return out,to/((b-a)/252)
def ev(name,key,Ts=(T1,T2),offs=(0,5,10,15),pr=True,**o):
    L=[]; 
    for T in Ts: P=[port2(key,*T,off=s,**o) for s in offs]; p=np.mean([x[0] for x in P],0); s=st(p,*T); L+=[s[0]-s[1],s[2],s[3],np.mean([x[1] for x in P])]
    if pr: print(f"{name:52} 20-23 {L[0]:+5.1f} ({L[1]:+.2f}) dd {L[2]:.0f} | 24-25 {L[4]:+5.1f} ({L[5]:+.2f}) dd {L[6]:.0f} | turn {L[3]:.1f}",flush=True)
    return L
for k,S in {'old':no(SIG+NEW/2,~many),'steady':no(STEADY+NEW/2,~many),'steady all':STEADY+NEW/2,'steady no news':no(STEADY,~many),'steady veto':no(STEADY+NEW/2,~many|(fn>.3)),'steady no funds, no news':STEADY,'mix':no((SIG+STEADY)/2+NEW/2,~many)}.items(): QQQ_[k]=rk(S)
if __name__=='__main__':
    for k in('old','steady','mix'): ev(k,k)
    for c in(1,2,3,4,6): ev(f'steady, max {c} per group',k:='steady',cap=c)
    for c in(2,3): ev(f'old, max {c} per group','old',cap=c)
    for s in(.08,.12,.16,.2): ev(f'steady, shrink when wild ({s:.0%})','steady',scale=s)
    ev('steady, calmer stocks get more','steady',iv=True); ev('steady, max 3 + shrink 12%','steady',cap=3,scale=.12); ev('steady, max 3 + calmer more','steady',cap=3,iv=True); ev('steady, max 3 + calmer more + shrink 12%','steady',cap=3,iv=True,scale=.12)
    print('each bucket removed (max 3 per group)'); 
    for k in('steady','steady no news','steady all','steady no funds, no news','steady veto'): ev(k,k,cap=3)
    print('size and pace (steady, max 3)'); 
    for N in(10,30,40): ev(f'{N} stocks','steady',cap=3,N=N)
    for s in(10,42,63): ev(f'every {s} days','steady',cap=3,step=s)
