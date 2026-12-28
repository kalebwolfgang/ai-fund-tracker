import sys; sys.path.insert(0,'/home/claude/news')
from sim import *
import collections
c=collections.Counter(AREA); print(c)
r=ret[:ready+1]; sp=sr[:ready+1]
for lab,d in(('Jul25',START0),('2026',days.index('2025-12-31'))):
    S=np.prod(1+sp[d+1:])-1; print(lab,'SPY %.0f'%(S*100)); tot=np.prod(1+r[d+1:],0)-1
    for a in c: j=[i for i in range(len(names)) if AREA[i]==a]; print('  %-34s n%d avg topic %.0f%% beat SPY %d'%(a,len(j),tot[j].mean()*100,(tot[j]>S).sum()))
