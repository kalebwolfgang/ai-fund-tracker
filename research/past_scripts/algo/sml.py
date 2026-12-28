# stock level: learned scores. linear (points), linear + pair bonuses, trees. walk forward, 21 and 63 day targets
from stk import *
import time; from sklearn.linear_model import Ridge; from sklearn.ensemble import HistGradientBoostingRegressor as HG
import gc,pickle as pk
use=np.where(U.any(0))[0]; print('ever tradable',len(use)); f4=lambda x:np.asarray(x[:,use],np.float32)
rel,lr,crel,cl,volx,adv,HN,DN,h2=[f4(x) for x in(rel,lr,crel,cl,volx,adv,HN,DN,h2)]; dvv=np.nan_to_num(f4(c*v)); lpx=np.log(np.nan_to_num(f4(c))+1); U=U[:,use]; S=[S[i] for i in use]; ix=ix[use]; m=len(use)
del R,C,H,V,c,v,r,dv,sd,zday,hs,h60,d2_,ow,L,spy_; gc.collect()
def rank(x): return pd.DataFrame(np.where(U,x,np.nan)).rank(axis=1,pct=True).values.astype(np.float32)-.5
D2=lambda x,k:pd.DataFrame(x).rolling(k,min_periods=max(2,k*2//3)); mn=lambda x,k:D2(x,k).mean().values.astype(np.float32); bk=lambda k:crel-back(crel,k); hh=np.cumsum(HN,0); hd=np.cumsum(DN,0); bb=lambda X,k:np.nan_to_num(X-back(X,k)); pr=np.exp(cl-cl[0])
ew=lambda x,k:pd.DataFrame(x).ewm(span=k).mean().values.astype(np.float32); md=(ew(pr,12)-ew(pr,26))/pr
def ratio(X,k,l,a): return np.log((bb(X,k)+a)/(np.nan_to_num(back(X,k)-back(X,k+126))*k/126+a))
net=(MV['n_new']+MV['n_up']-MV['n_down']-MV['n_out']); mi=np.clip(np.array([p.ordinal for p in mo])-3-own.index[0].ordinal,2,len(own)-1)
fund=lambda X:np.stack([X[best[s_]].values.max(1) for s_ in S],1); H_=fund(own); N_=fund(net); Ac=fund(O['active'])
FN,G,vint=pk.load(open('G.pkl','rb')); FF=np.load('F.npy',mmap_mode='r'); fi={k:i for i,k in enumerate(FN)}; j_of={x:j for j,x in enumerate(ix)}; q0=np.array(vint)-1
def grp(nm):
    a=np.full((n,m),np.nan,np.float32); src=np.asarray(FF[fi[nm]])
    for g_,(vv,q_,mem) in enumerate(G):
        t0=q0[vv]; t1=q0[vv+1] if vv+1<len(vint) else n; js=[j_of[x] for x in mem if x in j_of]; a[t0:t1,js]=src[g_,:t1-t0][:,None]
    return a
FE={'l5':lambda:bk(5),'l21':lambda:bk(21),'l63':lambda:bk(63),'l126':lambda:bk(126),'l12_1':lambda:back(bk(231),21),'g50':lambda:cl-mn(cl,50),'g200':lambda:cl-mn(cl,200),'hi252':lambda:cl-D2(cl,252).max().values,'hi63':lambda:cl-D2(cl,63).max().values,'macd':lambda:md,'macdh':lambda:md-ew(md,9),'vol21':lambda:D2(lr,21).std().values,'vol126':lambda:D2(lr,126).std().values,'maxday':lambda:D2(rel,21).max().values,'volx5':lambda:mn(np.log(np.maximum(volx,.01)),5),'volx21':lambda:mn(np.log(np.maximum(volx,.01)),21),'adv':lambda:np.log(adv),'price':lambda:lpx,'upv':lambda:D2((lr>0)*dvv,21).sum().values/D2(dvv,21).sum().values,
'head5':lambda:bb(hh,5),'head21':lambda:bb(hh,21),'headr21':lambda:ratio(hh,21,0,1),'headr5':lambda:ratio(hh,5,0,1),'drop21':lambda:bb(hd,21),'dropr21':lambda:ratio(hd,21,0,2),'dropr5':lambda:ratio(hd,5,0,1),'newsret':lambda:D2(np.where(h2>0,rel,0),21).sum().values,'quietret':lambda:D2(np.where(h2>0,0,rel),21).sum().values,'fnet':lambda:(N_/np.maximum(H_,1))[mi],'fown':lambda:np.log1p(H_)[mi],'fact':lambda:np.log1p(Ac)[mi],'fgr':lambda:np.log((H_+1)/(np.roll(H_,3,0)+1))[mi],'agr':lambda:np.log((Ac+1)/(np.roll(Ac,3,0)+1))[mi],
'grp_score':lambda:grp('score'),'grp_l63':lambda:grp('l63'),'grp_l126':lambda:grp('l126'),'grp_brspy':lambda:grp('brspy'),'grp_drops':lambda:grp('dr30')}
nms=list(FE); XR=np.lib.format.open_memmap('XR.npy','w+',np.float16,(n,m,len(nms)))
for i,k in enumerate(nms): XR[:,:,i]=np.nan_to_num(rank(FE[k]())); gc.collect()
XR.flush(); simple=np.exp(cl.astype(float)); sps=np.exp(cs)
def Fs(h): x=np.full((n,m),np.nan,np.float32); x[:-h-1]=simple[h+1:]/simple[1:-h]-(sps[h+1:]/sps[1:-h])[:,None]; return x
for h in(5,21,63): np.save(f'Y{h}.npy',Fs(h))
np.savez('sml_base.npz',U=U,ix=ix); pk.dump((nms,S),open('nms.pkl','wb')); print(len(nms),n,m)
