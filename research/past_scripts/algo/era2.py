import sys; sys.path.insert(0,'/home/claude/news')
from sim import *
r=ret[:ready+1]; T_=np.prod(1+r[START0+1:],0)-1; S=np.prod(1+sr[START0+1:ready+1])-1; print('his topics beating SPY',(T_>S).mean(),'avg topic %.0f median %.0f SPY %.0f'%(T_.mean()*100,np.median(T_)*100,S*100))
# topics restricted: random halves of losers/winners balance to the honest share
rng=np.random.default_rng(0); w=np.where(T_>S)[0]; l=np.where(T_<=S)[0]
for sh in(.3,.35,.4,.45,.56):
    o=[]
    for i in range(20):
        k=int(round(len(l)*sh/(1-sh))); keep=set(np.r_[l,rng.choice(w,min(k,len(w)),False)]); o.append(np.mean([sim(cap(.3),START0+s,buy_ok=lambda i,j:j in keep)['ret'] for s in(0,20)]))
    print('if %.0f%% of topics were winners: %.0f%% (range %.0f to %.0f)'%(sh*100,np.mean(o)*100,min(o)*100,max(o)*100))
