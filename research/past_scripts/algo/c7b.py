from c7 import *
ps=[path(x,T) for x in (O,Qn,Qm)]; pd.to_pickle(ps,'c7.pkl'); 
for k,z in(('24 votes',ps[0]),('fame',ps[1]),('managers',ps[2]),('THREE TEAMS corrected',mix(ps))): show(k,z); print('     ',years(z))
mgr0=[cal[t] for t in range(A,Z) if (Qm[t]>=.85).sum()>30][:1]; print('manager signals start',mgr0)
