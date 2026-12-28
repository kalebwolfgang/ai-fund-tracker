import pickle,numpy as np,pandas as pd,warnings,itertools; warnings.filterwarnings('ignore')
cal,sy,C,H,V,R=pickle.load(open('px.pkl','rb')); si={s:i for i,s in enumerate(sy)}; n=len(cal); spr=np.nan_to_num(R[:,si['SPY']]).astype(float); qqr=np.nan_to_num(R[:,si['QQQ']]).astype(float)
FN,G,vint=pickle.load(open('G.pkl','rb')); FF=np.load('F.npy',mmap_mode='r'); fi={k:i for i,k in enumerate(FN)}; qs=list(vint)
q0=np.array(qs)-1; end=np.append(q0[1:],n); m=len(G); vt=np.array([g[0] for g in G]); mem=[np.asarray(g[2]) for g in G]; ms=[set(x.tolist()) for x in mem]
# each group's own daily return for as long as we may hold it, equal weight, computed fresh
RR=np.clip(np.nan_to_num(R),-.5,1).astype(np.float32); ok_=np.isfinite(R)
gr=np.zeros((m,n),np.float32)
for j,ix in enumerate(mem): c=ok_[:,ix].sum(1); gr[j]=np.where(c>0,RR[:,ix].sum(1)/np.maximum(c,1),0)
lv=np.cumprod(1+gr.astype(float),1); SP=np.cumprod(1+spr); QQ=np.cumprod(1+qqr); ls=np.log(lv)
F=lambda k:np.asarray(FF[fi[k]],float)
def full(k):    # features on absolute days, only the days when the group is the current one
    o=np.full((m,n),np.nan,np.float32); x=F(k)
    for v in range(len(qs)): j=np.where(vt==v)[0]; a,b=q0[v],end[v]; o[j,a:b]=x[j,:b-a]
    return o
if __name__=='__main__':
    L=np.load('lvG.npy',mmap_mode='r'); j=1500; v=vt[j]; print(np.round(L[j,1:6]/L[j,:5]-1,4),np.round(gr[j,q0[v]+1:q0[v]+6],4))
    r63=np.full((m,n),np.nan); r63[:,63:]=lv[:,63:]/lv[:,:-63]-1; val=np.isfinite(full('l63')); w=r63[val]; print('group-days up 30%+ in 3 months',round(np.mean(w>.3)*100,1),'%; 20%+',round(np.mean(w>.2)*100,1),'; how many of ~108 groups on a typical day',np.round([np.sum(r63[:,t][val[:,t]]>.3) for t in range(600,n,150)]))
    a=full('l21'); c=ls-np.log(SP); d=np.full((m,n),np.nan); d[:,21:]=c[:,21:]-c[:,:-21]; k=np.isfinite(a); print('feature check',np.nanmax(np.abs(a[k]-d[k])),np.corrcoef(a[k],d[k])[0,1])
    print('cruise lines now'); 
    for s in('RCL','NCLH','VIK','CCL'):
        x=C[:,si[s]]; print(s,'3 months %+.0f%%'%((x[-1]/x[-64]-1)*100),'since low of last 126d %+.0f%%'%((x[-1]/np.nanmin(x[-126:])-1)*100),cal[n-126+int(np.nanargmin(x[-126:]))])
    ix=[si[s] for s in('RCL','NCLH','VIK')]; g=np.cumprod(1+RR[:,ix].mean(1)); 
    for i in range(n-130,n,10): print(cal[i],round(g[i]/g[n-130],2),end=' | ')
