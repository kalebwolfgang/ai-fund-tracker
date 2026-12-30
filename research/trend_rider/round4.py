from eng import *
import pickle,gc
V=np.load(B+'V.npy',mmap_mode='r'); a0=day('2012-01-03'); D_=sorted(set(t for o in range(0,21,3) for t in range(a0+o,N-2,21)))
T1={}; 
for t in D_:
    v=np.nan_to_num(V[t],nan=-1); js=np.argpartition(-v,1000)[:1000]; T1[t]=js[v[js]>0]
use=np.unique(np.concatenate(list(T1.values()))); mp=np.full(M,-1); mp[use]=np.arange(len(use)); PX=np.isfinite(PRICE[:,use]); R=np.nan_to_num(np.load(B+'R.npy',mmap_mode='r')[:,use]).astype(np.float32); SYM=CO.symbol.astype(str).values[use]; SIC=CO.sic.fillna(0).astype(int).values[use]; TEC=np.isin(SIC//100,[35,36,73])
L_=np.cumsum(np.log1p(R),0,dtype=np.float64).astype(np.float32); S_=np.cumsum(np.log1p(SPY)); c_=np.cumsum(np.exp(L_),0,dtype=np.float64); ABV=np.zeros(R.shape,bool); ABV[200:]=np.exp(L_[200:])>(c_[200:]-c_[:-200])/200; del c_; gc.collect()
def nbs(t):
    js=mp[T1[t]]; x=L_[t-242:t+1][:,js]-L_[t-252:t-9][:,js]; x=np.clip(x-x.mean(1,keepdims=True),-.4,.4); x-=x.mean(0); x/=np.maximum(np.sqrt((x**2).sum(0)),1e-6); C=x.T@x; np.fill_diagonal(C,-9); return js,np.argpartition(-C,5,axis=1)[:,:5]
def pre(t):
    js,nb=nbs(t); l1=(L_[t]-L_[t-126])[js]-(S_[t]-S_[t-126]); l2=(L_[t]-L_[t-252])[js]-(S_[t]-S_[t-252]); up=ABV[t,js]; r=lambda x:np.argsort(np.argsort(x))/len(x); s=np.where(up,r(l1)+r(l2),np.nan); hot=(l1>np.log(1.1))&up; return js,s,hot[nb].sum(1),hot,nb
PR={}
for t in D_:
    p=pre(t); PR[t]=(p[0],p[1].astype(np.float32),p[2].astype(np.int8),p[3],p[4].astype(np.int16))
pickle.dump((PR,use,R,PX,TEC,a0,N,SPY,DATES,YEAR,SYM),open(B+'pr.pkl','wb'),4)
