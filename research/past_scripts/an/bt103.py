import pickle,pandas as pd,numpy as np
X,km,V,area,use=pickle.load(open('/tmp/v100.pkl','rb')); S=V.rolling(5,min_periods=1).mean(); T=pd.read_pickle('/tmp/T100.pkl'); X=X.reindex(km.index); P=(1+X).cumprod(); M=(1+km).cumprod(); ix=list(P.index)
f=T[~T['first']]; print('fresh',len(f),'beat SPY',(f.x>0).sum(),'closed',(~f.open).sum(),'closed beat',(f[~f.open].x>0).sum(),'open beat',(f[f.open].x>0).sum(),f.open.sum(),'median r',f.r.median(),'median m',f.m.median())
for lab,a,b in(('bought Jul-Dec 2025',0,20260101),('Jan-Mar 2026',20260101,20260401),('Apr-Jun 2026',20260401,20260701),('Jul-Sep 2026',20260701,20261001),('Oct-Dec 2026',20261001,20270101)):
    q=f[(f.buy>=a)&(f.buy<b)]; print(lab,len(q),'beat SPY',(q.x>0).sum(),'avg %.0f vs SPY %.0f'%(q.r.mean()*100,q.m.mean()*100),'beat avg topic',(q.r>q.a).sum())
# grouped by area-independent count: one vote per area per quarter
f=f.assign(area=f.g.map(area),q=f.buy//100//3); print('area averages: beat SPY',(f.groupby('area').x.mean()>0).sum(),'of',f.area.nunique())
# best and worst in plain dates, for the ones the user knows
for g in('Flash and hard drives','Memory chips','Optical transceivers','Finding weak spots','Device protection','Cloud and remote access security','Firewalls','Logins and identity','Quantum computers','Uranium','Rockets'): print(g,T[T.g==g][['buy','sell','r','m','open']].round(2).values.tolist())
# area-block luck test
rng=np.random.default_rng(5); d=list(S.index); pos={x:i for i,x in enumerate(ix)}; h=63; I=[pos[x]+1 for x in d if pos[x]+1+h<len(ix)]; Fw=np.array([(P.iloc[i+h]/P.iloc[i]-1).values for i in I]); Fw-=Fw.mean(1,keepdims=True); on=(S.values[:len(I)]>=.4); real=np.mean([Fw[t][on[t]].mean() for t in range(len(I)) if on[t].any()]); c=0;N=1000
for _ in range(N):
    k=int(rng.integers(40,len(I)-40)); r=int(rng.integers(5,95)); o=np.roll(np.roll(on,k,axis=0),r,axis=1); v=[Fw[t][o[t]].mean() for t in range(len(I)) if o[t].any()]; c+=np.mean(v)>=real
print('blocks kept together: chance by luck %.0f%%'%(c/N*100),real)
