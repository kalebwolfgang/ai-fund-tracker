import sys; sys.path.insert(0,'/home/claude/long'); sys.path.insert(0,'/home/claude/audit')
import warnings; warnings.filterwarnings('ignore')
from y26 import T as TR,days,b,ready,sr
import os; sys.path.insert(0,'/home/claude/audit')
from base import *; import numpy as np
c=collections.Counter(s['ticker'] for s in S)
al={s['ticker'] for s in S if s['ticker'] and ' ' not in s['ticker'] and c[s['ticker']]==1}
lv=TR.levels(al); g=TR.grid(lv,days); E={}
for s,a in g.items():
    f=TR._filled(a); r=np.r_[0,f[1:]/f[:-1]-1][1:ready+1]; x=np.clip(r-sr[1:ready+1],-.15,.15); 
    if np.isfinite(x).sum()>100: E[s]=x
k=sorted(E); A=np.array([E[x] for x in k]); print(A.shape)
tr={s['ticker']:s['trend'] for s in S if s['ticker'] in E}; lab=np.array([tr[x] for x in k])
cnt=collections.Counter(lab); ts=[t for t in cnt if cnt[t]>=4 and t!='Other']; res={}
Z=np.where(np.isfinite(A),A,0)
sums={t:np.nansum(np.where(lab[:,None]==t,A,0),0) for t in ts}; num={t:np.isfinite(A[lab==t]).sum(0) for t in ts}
for i,x in enumerate(k):
    ok=np.isfinite(A[i]); o={}
    for t in ts:
        su,n=sums[t],num[t]
        if lab[i]==t: su=su-np.where(ok,A[i],0); n=n-ok
        m=su/np.maximum(n,1); q=ok&(n>=3)
        if q.sum()>100: o[t]=float(np.corrcoef(A[i][q],m[q])[0,1])
    bst=sorted(o,key=lambda t:-o[t])[:3]; res[x]=dict(own=o.get(lab[i]),best=[(t,round(o[t],2)) for t in bst],rank=(sorted(o.values(),reverse=True).index(o[lab[i]])+1 if lab[i] in o else None))
json.dump(res,open('/home/claude/audit/px.json','w'))
r=[v['rank'] for v in res.values() if v['rank']]; print(len(res),'own trend is top1',np.mean(np.array(r)==1),'top5',np.mean(np.array(r)<=5),'top15',np.mean(np.array(r)<=15),'n ranks',len(r))
w=[(v['best'][0][1]-(v['own'] or 0),x,tr[x],v['own'] and round(v['own'],2),v['best'][:2]) for x,v in res.items() if v['own'] is not None and v['best'][0][1]-v['own']>.25]
print(len(w)); [print(z[1:]) for z in sorted(w,reverse=True)]
