# do certain pairs count for more than the sum of their parts? same question in both periods, plus how many would by luck
from w2 import *
lvG=np.load('lvG.npy'); h=42; x=np.full((NG,W),np.nan); x[:,:W-h-1]=lvG[:,h+1:]-lvG[:,1:W-h]; 
def prep(lo,hi):
    m=win&np.isfinite(x)&(tday>=lo)&(tday+h+1<=hi)&((tday-lo)%7==0); gi_,ti=np.where(m); y=x[m]; day=tday[m]; mu=np.bincount(day,y,n)/np.maximum(np.bincount(day,minlength=n),1); y=y-mu[day]; XX=A[gi][:,m].T.astype(np.float32); return XX,y,day
def syn(XX,y,day,perm=None):
    if perm is not None: # shuffle groups inside each day
        o=np.lexsort((perm,day)); o0=np.lexsort((np.arange(len(day)),day)); y=y.copy(); y[o0]=y[o]
    B=np.linalg.lstsq(np.column_stack([np.ones(len(y)),XX]),y,rcond=None)[0]; res=y-np.column_stack([np.ones(len(y)),XX])@B
    N=XX.T@XX; both=(XX*res[:,None]).T@XX/np.maximum(N,1); return both,N,B[1:],res
E_=prep(D0,D1); L2=prep(E0,E1); be,Ne,b1,re_=syn(*E_); bl,Nl,b2,rl=syn(*L2); k=len(gi)
# standard error by blocks of 42 trading days
def tt(XX,res,day):
    bl_=day//42; u=np.unique(bl_); S=[]; 
    for q in u: m=bl_==q; Z_=XX[m]; S.append((Z_*res[m][:,None]).T@Z_)
    S=np.array(S); return S.sum(0)/np.sqrt((S**2).sum(0)+1e-12)
te,tl=tt(E_[0],re_,E_[2]),tt(L2[0],rl,L2[2]); iu=np.triu_indices(k,1); ok_=(Ne[iu]>400)&(Nl[iu]>400); a,b=te[iu][ok_],tl[iu][ok_]; print('pairs tested',len(a),'| early vs later agreement (correlation) %.2f'%np.corrcoef(a,b)[0,1]); both=((a>2)&(b>2)).sum(); print('bonus pairs early t>2:',(a>2).sum(),'; of those still >2 later:',both)
rng=np.random.default_rng(0); q=[]
for _ in range(20):
    r1,r2=syn(*E_,perm=rng.random(len(E_[1])))[3],syn(*L2,perm=rng.random(len(L2[1])))[3]; q.append(((tt(E_[0],r1,E_[2])[iu][ok_]>2)&(tt(L2[0],r2,L2[2])[iu][ok_]>2)).sum())
print('by luck alone:',np.mean(q),max(q)); lab=[names_[i] for i in gi]; I=np.where(ok_)[0]; o=np.argsort(-np.minimum(a,b))[:12]
for z in o: i,j=iu[0][I[z]],iu[1][I[z]]; print(f'  {lab[i]} + {lab[j]}: bonus early {be[i,j]*100:+.1f} (t{a[z]:.1f}) later {bl[i,j]*100:+.1f} (t{b[z]:.1f}) n{int(Ne[i,j])}/{int(Nl[i,j])}')
print('early winners later:'); 
for z in np.argsort(-a)[:8]: i,j=iu[0][I[z]],iu[1][I[z]]; print(f'  {lab[i]} + {lab[j]}: early t{a[z]:.1f} later t{b[z]:.1f}')
