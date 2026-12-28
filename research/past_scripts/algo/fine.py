import sys; sys.argv=['x']
from panel import cal,sy,C,H,V,R,si,n,ok,own,spy,dv,W,HB,qs,T,back
import numpy as np,pandas as pd,pickle,time; from scipy.cluster.hierarchy import linkage,fcluster; from scipy.spatial.distance import squareform
from sim8 import _run,dd
LV=np.cumprod(1+np.nan_to_num(R).astype(np.float64),0); SP=np.cumprod(1+spy).astype(np.float64); d2=lambda s:int(np.searchsorted(cal,s))
def pool(q):
    p=pd.Period(cal[q][:7],'M')-2; p=max(min(p,own.index[-1]),own.index[2]); s=sorted({ok[k] for k in ok if own.at[p,k]>=1 and ok[k] in si}); ix=np.array([si[t] for t in s]); a=R[q-252:q,ix]
    g=(np.isfinite(a).sum(0)>=240)&(np.nan_to_num(C[q-1,ix])>5)&(np.nanmedian(np.nan_to_num(dv[q-60:q,ix]),0)>2e6); return ix[g]
def tree(ix,a,b):
    x=np.nan_to_num(np.clip(R[a:b][:,ix],-.15,.15)-spy[a:b,None]); z=(x-x.mean(0))/(x.std(0)+1e-9); d=np.sqrt(np.clip((1-z.T@z/len(z))/2,0,1)); np.fill_diagonal(d,0); return linkage(squareform(d,checks=False),'ward')
def cut(ix,Z,k,mn=3): lab=fcluster(Z,k,'maxclust'); return [ix[lab==g] for g in np.unique(lab) if (lab==g).sum()>=mn]
def sc_(gs,a,b):
    r=np.stack([np.nanmean(np.where(np.isfinite(R[a:b][:,g]),np.clip(R[a:b][:,g],-.5,1),np.nan),1) for g in gs],1); r=np.nan_to_num(r); r[0]=0; s=spy[a:b].copy(); s[0]=0; S,f,_=T.score(r,s); return S,f
def mk(vs,W_=W):
    """vs: list of (q,groups)"""
    G=[];S=[];F=[];first=[0]
    for q,gs in vs:
        a=max(0,q-HB);b=min(n,q+W_); s,f=sc_(gs,a,b); o=np.full((len(gs),W_),-9.); e=min(b-(q-1),W_); o[:,:e]=np.nan_to_num(s[q-1-a:q-1-a+e].T,nan=-9.); u=np.zeros((len(gs),W_),bool); u[:,:e]=np.nan_to_num(f[q-1-a:q-1-a+e].T)>0; S.append(o);F.append(u);G+=gs; first.append(len(G))
    ML=np.array([len(g) for g in G],np.int32); MEM=np.full((len(G),ML.max()),-1,np.int32); [MEM.__setitem__((i,slice(0,len(g))),g) for i,g in enumerate(G)]
    mb=np.zeros((len(G),len(sy)),np.float32); [mb.__setitem__((i,g),1) for i,g in enumerate(G)]; OV=((mb@mb.T)/np.minimum(ML[:,None],ML[None,:])).astype(np.float32); gvi=np.repeat(np.arange(len(vs)),np.diff(first)).astype(np.int64)
    return dict(S=np.concatenate(S),ok=np.concatenate(F),q0=np.array([q for q,_ in vs])-1,first=np.array(first),gvi=gvi,MEM=MEM,ML=ML,OV=OV)
def play(d,a,b,starts=range(0,40,4),cap=.3,spots=12):
    ok_=d['ok']&(d['S']>=.6); X=~(d['S']>=.4); o=[]
    for s in starts: p,tr=_run(d['S'],ok_,X,d['q0'],d['first'],d['gvi'],d['MEM'],d['ML'],d['OV'],LV,SP,a+s,b,spots,-1e9,cap,1.,0.,.0015,0.,5,.4,9999); m=SP[b]/SP[a+s]; yr=(b-a-s)/252; o.append((((p[-1]/p[0])**(1/yr)-1)*100,(m**(1/yr)-1)*100,dd(p),len(tr),p[-1]/p[0]-1,m-1))
    return np.array(o).mean(0)
if __name__=='__main__':
    t=time.time(); PZ=[(q,(ix:=pool(q)),tree(ix,q-252,q)) for q in qs]; pickle.dump(PZ,open('PZ.pkl','wb')); print('trees',round(time.time()-t))
    D=[(d2('2020-01-02'),d2('2022-12-30')),(d2('2022-12-30'),n-1),(d2('2025-07-01'),n-1),(d2('2025-12-31'),n-1)]
    for k in(25,50,110,200,300,450,650):
        vs=[(q,cut(ix,Z,k)) for q,ix,Z in PZ]; d=mk(vs); L=[len(g) for q,gs in vs[-4:] for g in gs]; print(f'{k} groups, typical {np.median(L):.0f} stocks |',' | '.join('%.1f vs %.1f dd %.0f n%.0f'%tuple(play(d,a,b,starts=range(0,40,4) if i<3 else range(0,20,2))[:4]) for i,(a,b) in enumerate(D)),flush=True)
        del d
