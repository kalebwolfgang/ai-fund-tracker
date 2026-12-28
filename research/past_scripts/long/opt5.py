import opt1
from opt2 import *
import opt3
def cov(P,iv,k,ba,T0=21):
    n=len(P); out=np.empty(n); out[0]=1.; hit=0; m=0
    def sell(t,v): K=P[t]*(1+k); c=bs(P[t],K,T0*DT,iv[t])[0]; q=v/P[t]; return K,q,q*c*(1-ba)
    T=T0; K,q,cash=sell(0,1.)
    for t in range(1,n):
        T-=1; c=bs(P[t],K,T*DT,iv[t])[0] if T>0 else max(P[t]-K,0); out[t]=q*P[t]+cash-q*c*(1+(ba if t==n-1 and T>0 else 0))
        if T==0 and t<n-1: T=T0; K,q,cash=sell(t,out[t])
    return out
KS=[0,.05,.10,.15,.20,.30]
for k in KS: ST['cc %02d%%'%(k*100)]=lambda P,v,b,k=k:cov(P,v,k,b)
use2=['stock']+['cc %02d%%'%(k*100) for k in KS]
fl=names.index('Flash and hard drives')
def job5(a):
    if a[0]=='old': return a,opt3.job(a[1:])[1]
    _,nm,mku,ba,take,drop=a; IV=ivol(RR,mku); f=ST[nm]; memo={}; E2=E.copy()
    if drop: E2[:,fl]=False
    def path(g,x,y):
        if (g,x,y) not in memo: p=np.mean([f(PX[x:y+1,j],IV[x:y+1,j],ba) for j in us[g] if np.isfinite(PX[x,j])],axis=0); p[-1]*=.997; memo[g,x,y]=p
        return memo[g,x,y]
    o=[];w=[]
    for s in range(b0,b0+40,4):
        p,r=account(events(E2,K,XX,Pt,s,ar,take),s,len(S),mk,path); o.append((p[-1]*100-100,(p/np.maximum.accumulate(p)-1).min()*100)); w+=[z[3] for z in r]
    o=np.array(o); return a,(o[:,0].mean(),o[:,0].min(),o[:,0].max(),o[:,1].mean(),np.mean(w)*100,(np.array(w)>0).mean()*100)
if __name__=='__main__':
    J=[('t',n,m,b,t,d) for t,d in((.3,0),(9,0),(9,1)) for m,b in((1.0,.03),(1.1,.03),(1.1,.10),(1.25,.03)) for n in use2 if n!='stock' or (m,b)==(1.1,.03)]+[('old',nm,n,m,.03,t) for nm in('IND1 1930-76','IND2 1977-2025','SP groups 1987-2015','Your stocks, blind groups') for t in(.3,9) for m in(1.0,1.1,1.25) for n in use2 if n!='stock' or m==1.1]
    with mp.Pool(2) as p: Z=p.map(job5,J,chunksize=2)
    for a,o in Z:
        if a[0]=='t': print(a[4],'noflash' if a[5] else 'all',a[2],a[3],a[1],'acct %.0f (%.0f to %.0f) drop %.0f | trade %.1f win %.0f'%o)
    D=pd.DataFrame([(a[1][:12],a[5],a[3],a[2],o) for a,o in Z if a[0]=='old'],columns='bed take iv st y'.split()); print(D.pivot_table(index=['take','iv','st'],columns='bed',values='y',sort=False).round(1).to_string())
    # premium collected per month and share of months the stock ran past the strike
    IV=ivol(RR,1.1); on=S.values>=.6; 
    for k in KS[1:]:
        pr=[];h=[];lost=[]
        for g in range(len(names)):
            for t in range(b0,len(S)-21,5):
                if on[t,g]:
                    for j in us[g]:
                        a,b=PX[t,j],PX[t+21,j]
                        if np.isfinite(a) and np.isfinite(b): pr.append(bs(a,a*(1+k),21*DT,IV[t,j])[0]/a); h.append(b>a*(1+k)); lost.append(max(b/a-1-k,0))
        print(k,'premium %.2f%% a month, median %.2f, ran past %.0f%%, given up %.2f%%'%(np.mean(pr)*100,np.median(pr)*100,np.mean(h)*100,np.mean(lost)*100))
