from v2 import *
import pickle
O=pickle.load(open('/home/claude/own/o.pkl','rb'))[3]['active']; ok=pickle.load(open('match.pkl','rb')); ix=np.load('sml_base.npz')['ix']; sy=q_[1]; S_=[sy[i] for i in ix]; best={}
for k,s in ok.items(): best.setdefault(s,[]).append(k)
mo=[pd.Period(c[:7],'M') for c in cal]; mi=np.clip(np.array([p.ordinal for p in mo])-3-O.index[0].ordinal,2,len(O)-1)
Ac=np.stack([O[best[s]].values.max(1) for s in S_],1); ab=np.array([all(k[0].isalpha() for k in best[s]) for s in S_]); print('registered abroad',ab.sum(),'in the universe today',(ab&U[-1]).sum(), 'pass today',(ab&U[-1]&many[-1]).sum())
base=QQQ_['old'].copy(); r_=lambda x:pd.DataFrame(np.where(U,x,np.nan)).rank(axis=1,pct=True).values-.5
for f in(1,2,3,4):
    A2=Ac*np.where(ab,f,1.); mk=np.nan_to_num(r_(np.log1p(A2)[mi]))>=0; Q=rk(np.where(mk,SIG+NEW/2,-9)); QQQ_['old']=Q; clus.cache_clear(); L=[]
    for T in((A,Z),T1,T2,T3): p=np.mean([pv(*T,V[i]['N'],V[i]['keep'],V[i]['cap'],sched(i,'spread out'),Q=Q) for i in range(24)],0); s=st(p,*T); L.append(f"{s[0]-s[1]:+.1f}")
    t=n-1; print(f'count x{f}: pass today {(ab&U[-1]&mk[-1]).sum()}; ahead of SPY all/20-23/24-25/26',L,'best 25 now',[S_[i] for i in np.argsort(-Q[t])[:25]],'| abroad in top 60',[S_[i] for i in np.argsort(-Q[t])[:60] if ab[i]],flush=True)
