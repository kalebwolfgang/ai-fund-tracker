import pickle,numpy as np,pandas as pd,warnings; warnings.filterwarnings('ignore')
from scipy.cluster.hierarchy import linkage,fcluster; from scipy.spatial.distance import squareform
B=pickle.load(open('/tmp/swb.pkl','rb')); I=sorted([x for x in B if x[0]=='IND'],key=lambda x:x[1]); M=pd.concat([x[4].iloc[x[2]:] for x in I]); M=M[~M.index.duplicated()]; X=pd.concat([x[3].iloc[x[2]:] for x in I]); X=X[~X.index.duplicated()]
P,_=pickle.load(open('/home/claude/long/SP.pkl','rb')); print('S&P stocks',P.shape,P.index[0],P.index[-1],'priced',[int(P.loc[d:].iloc[0].notna().sum()) for d in(19700102,19900102,20100104)]); P=P[P.index>=19680101]
def run(R,mk,cal,N,cap,scale,step=21,nc=15,top=150,keep=.8,ent=.85,cost=.0015,mn=60):
    n,m=R.shape; al=np.isfinite(R); r=np.nan_to_num(np.clip(R,-.5,1)); rel=np.log1p(r)-np.log1p(mk)[:,None]; c=np.cumsum(rel,0); bk=lambda a,j:np.concatenate([np.full((j,m),np.nan),a[:-j]]); U=pd.DataFrame(al.astype(float)).rolling(252).mean().values>.98
    rr=lambda x:pd.DataFrame(np.where(U,x,np.nan)).rank(axis=1,pct=True).values; S=(rr(bk(c,21)-bk(c,252))+rr(c-bk(c,126))+rr(c-pd.DataFrame(c).rolling(200).mean().values))/3; Q=np.nan_to_num(pd.DataFrame(S).rank(axis=1,pct=True).values,nan=-1.); st=next(i for i in range(260,n) if U[i].sum()>=mn); paths=[]
    for off in(0,7,14):
        w=np.zeros(m); sw=1.; hold=[]; o=np.zeros(n)
        for t in range(st,n-1):
            g=(w*r[t+1]).sum()+sw*mk[t+1]; o[t+1]=g; w=w*(1+r[t+1])/(1+g); sw=sw*(1+mk[t+1])/(1+g)
            if (t-st-off)%step==0:
                q=Q[t]; k=[];cn={}; od=np.argsort(-q)[:top]; cl={}
                if cap<99: x=rel[t-251:t+1,od]; z=(x-x.mean(0))/(x.std(0)+1e-9); C=np.clip(z.T@z/len(z),-1,1); D=np.sqrt((1-C)/2); np.fill_diagonal(D,0); cl=dict(zip(od,fcluster(linkage(squareform(D,checks=False),'ward'),nc,'maxclust')))
                def put(i):
                    a=cl.get(i,-i-1)
                    if cn.get(a,0)<cap: cn[a]=cn.get(a,0)+1; k.append(i)
                for i in sorted((i for i in hold if q[i]>=keep),key=lambda i:-q[i]): put(i)
                for i in od:
                    if len(k)>=N or q[i]<ent: break
                    if i not in k: put(i)
                hold=k; e=1.; x=r[t-62:t+1,k].mean(1)-mk[t-62:t+1]
                if scale: e=min(1.,scale/(x.std()*252**.5+1e-9))
                nw=np.zeros(m); nw[k]=e/max(len(k),1); d=np.abs(nw-w).sum()+abs(1-e-sw); o[t+1]-=0; w=nw; sw=1-e; o[t]-=cost*d
        paths.append(o)
    ew=np.array([np.mean(r[t][U[t-1]]) if t>st else 0 for t in range(n)]); return np.array(paths),st,ew
def rep(nm,o,st,ew,mk,cal,cuts):
    L=[]
    for a,b in cuts:
        j=[i for i in range(st+1,len(cal)) if a<=cal[i]<=b]; 
        if len(j)<250: continue
        f=lambda x:(np.prod(1+x[j])**(252/len(j))-1)*100; p=np.mean([np.cumprod(1+x[j]) for x in o],0); dd=(p/np.maximum.accumulate(p)-1).min()*100; q=np.cumprod(1+mk[j]); L.append(f"{a//10000}-{b//10000}: rule {np.mean([f(x) for x in o]):.0f}% market {f(mk):.0f}% all-equal {f(ew):.0f}% drop {dd:.0f}/{(q/np.maximum.accumulate(q)-1).min()*100:.0f}")
    print(nm,*L,sep='\n   ',flush=True)
