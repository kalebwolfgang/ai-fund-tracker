import sys,os; sys.path[:0]=['/home/claude/long']; import y26 as Y; from y26 import *
import csv,glob,collections
from scipy.cluster.hierarchy import linkage,fcluster
tl=[r for r in csv.DictReader(open(T.TOPICS))]; main={s for r in tl for s in r['main'].split()}; rel={s for r in tl for s in r['related'].split()}
allst={r['symbol'] for r in csv.DictReader(open('data/market/stocks/2026-12.csv')) if '.' not in r['symbol']}
L2=T.levels(allst); g=T.grid(L2,days); i0=days.index('2025-12-31'); j0=days.index('2026-01-02')
F={s:T._filled(a) for s,a in g.items()}; 
r26={s:F[s][ready]/F[s][j0]-1 for s in F if np.isfinite(F[s][j0]) and np.isfinite(g[s][ready])}
print('priced now',len(allst),'in main',len(allst&main),'only related',len((allst&rel)-main),'neither',len(allst-main-rel),'had price on Jan 2',len(r26),'new since',len([s for s in g if not np.isfinite(F[s][j0])]))
top=sorted(r26,key=r26.get,reverse=True)
for n in (25,50,100): print(n,'top 2026 winners in main',sum(s in main for s in top[:n]),'related only',sum(s in rel and s not in main for s in top[:n]),'missing',[(s,round(r26[s]*100)) for s in top[:n] if s not in main|rel][:15])
new=[s for s in g if not np.isfinite(F[s][j0])]; print('newly listed in 2026',len(new),'in main',sum(s in main for s in new),[s for s in new if s not in main|rel][:30])
# blind: groups made only from 2025 prices
def blind(ng,seed=0,sub=None):
    ok=[s for s in g if np.isfinite(g[s][1:i0+1]).sum()>=200 and (sub is None or s in sub)]
    R=np.array([np.r_[0,np.clip(F[s][1:]/F[s][:-1]-1,-.5,1)] for s in ok]); R=np.nan_to_num(R); Z=R[:,1:i0+1]-sr[1:i0+1]; Z=Z-Z.mean(1,keepdims=True); Z=Z/(Z.std(1,keepdims=True)+1e-9)
    lk=linkage(Z,'ward'); lab=fcluster(lk,ng,'maxclust'); sup=fcluster(lk,10,'maxclust'); tt=[]
    for k in range(1,lab.max()+1):
        m=[ok[i] for i in np.where(lab==k)[0]]
        if len(m)>=3: tt.append(dict(topic=f'g{k}',area=str(sup[np.where(lab==k)[0][0]]),main=m))
    rt=T.topic_returns(tt,g,len(days)); s2,f2,l2=T.score(rt[:ready+1],sr[:ready+1]); rows=[]
    for d in days[i0:ready+1]: rows+=[{"date":d,"known_at":d+'T23:30:00Z',"action":a,"topic":n,"reason":w,"score":0,"stocks":" ".join(ks)} for a,n,w,s,ks in T.decide(d,days,tt,s2,f2,l2,rows,g,b["SPY"])]
    p=T.replay(rows,days,g,b["SPY"],days[ready])[2]; v=np.array([x[1] for x in p]); return len(ok),len(tt),round(v[-1]/v[0]*100-100,1),round((v/np.maximum.accumulate(v)-1).min()*100),round((np.prod(1+rt[j0+1:ready+1].mean(1))-1)*100,1)
for ng in (60,80,100,130,160): print('blind groups',ng,'stocks, groups, plan, drop, average group',blind(ng))
