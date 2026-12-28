from tidy import *
from prices import PX,SUF,days
import numpy as np
PX.pop(669,None)
wk=np.arange(len(days)-1,0,-5)[::-1]
ids=sorted(PX); R=np.full((len(ids),len(wk)-1),np.nan)
for k,i in enumerate(ids):
    a=np.log(PX[i][wk]); r=np.diff(a); r[r==0]=np.nan if np.mean(r==0)>.5 else 0; R[k]=np.clip(r,-.35,.35)
REGION=lambda s:{'US':'US','TO':'US','V':'US','T':'JP','SS':'CN','SZ':'CN','HK':'HK','KS':'KR','KQ':'KR','TW':'TW','TWO':'TW','NS':'IN','BO':'IN','AX':'AU'}.get(s,'EU')
reg=np.array([REGION(SUF[i]) for i in ids]); Z=np.full_like(R,np.nan)
for g in set(reg):
    m=reg==g; mk=np.nanmean(R[m],0)
    for k in np.where(m)[0]:
        ok=~np.isnan(R[k])
        if ok.sum()<25: continue
        b=np.polyfit(mk[ok],R[k,ok],1); e=R[k,ok]-np.polyval(b,mk[ok]); Z[k,ok]=e/(e.std()+1e-9)
row={i:k for k,i in enumerate(ids)}
OK=~np.isnan(Z); Z0=np.where(OK,Z,0)
N=OK.astype(np.float32)@OK.T.astype(np.float32); C=(Z0@Z0.T)/np.maximum(N,1); C[N<25]=np.nan
def ac(a,b):
    a=[row[i] for i in a if i in row]; b2=[row[i] for i in b if i in row]
    m=C[np.ix_(a,b2)].copy()
    if a==b2: np.fill_diagonal(m,np.nan)
    return np.nanmean(m) if np.isfinite(m).any() else np.nan
if __name__=='__main__':
    import warnings; warnings.filterwarnings('ignore')
    F=final(); T=groups(F)
    old=collections.defaultdict(lambda:collections.Counter())
    for i,x in F.items(): old[S[i]['trend']][x]+=1
    within={x:ac(v,v) for x,v in T.items()}
    for o,c in old.items():
        ps=[x for x,k in c.items() if k>=3]
        if len(ps)<2: continue
        print('\n##',o,'| whole', round(float(ac([i for i in F if S[i]['trend']==o],[i for i in F if S[i]['trend']==o])),2))
        for x in ps: print('  ',x[1][:44],len(T[x]),'within %.2f'%within[x],' vs others:',', '.join(f"{y[1][:18]} {ac(T[x],T[y]):.2f}" for y in ps if y!=x))
